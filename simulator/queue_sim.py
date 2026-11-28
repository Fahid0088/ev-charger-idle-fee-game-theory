"""The charging queue: one day, and a 60-day run under one policy (brief p2-p3).

Run one configuration without the dashboard:
    python -m simulator.queue_sim --seed 0 --demand medium --policy P1

Event order at every boundary t (brief p2):
  1. Finish energy from the previous slot. Remove everyone whose departure time is t.
  2. Newly completed drivers who can stay choose Release / Hold 1 / Hold 2. Expired holds end.
  3. Arrivals join the queue. Free chargers go by (arrival, driver ID). Charge during slot t.
"""

import argparse

import config
from simulator import load_data as ld
from simulator import metrics
from simulator.payoff import score_visit
from simulator.rules import action_name, choose_hold, legal_holds


def new_visit(request, own):
    """Record of one visit; None means 'has not happened'."""
    return {
        "request_id": request["request_id"], "day": request["day"], "driver_id": request["driver_id"],
        "type": own["type"], "rule": own["rule"], "arrival": request["arrival"],
        "departure": request["departure"], "request_kwh": request["request_kwh"],
        "charger": None, "start": None, "finish": None, "release": None, "energy_kwh": 0,
        "waiting_slots": None, "action": None, "idle_slots": 0, "hold_end": None, "mode": "coming",
    }


def leave(chargers, visit, t):
    """The visit ends at boundary t; free its charger if it still holds one."""
    if visit["charger"] is not None and visit["release"] is None:
        chargers[visit["charger"]] = None
        visit["release"] = t
    visit["mode"] = "done"


def finish_energy(chargers, t):
    """Step 1a: deliver the energy of the slot that just ended (never during an idle hold)."""
    for visit in chargers.values():
        if visit is not None and visit["mode"] == "charging":
            visit["energy_kwh"] += min(config.KWH_PER_SLOT, visit["request_kwh"] - visit["energy_kwh"])
            if visit["energy_kwh"] == visit["request_kwh"]:
                visit["finish"] = t
                visit["mode"] = "completed"


def remove_departures(visits, chargers, queue, t):
    """Step 1b: everyone whose departure time is t leaves, including incomplete charges."""
    for visit in visits:
        if visit["departure"] == t and visit["mode"] != "done":
            if visit["mode"] == "completed":
                visit["action"] = "Release"   # completion exactly at departure forces release
            if visit["mode"] == "waiting":
                queue.remove(visit)
            leave(chargers, visit, t)


def decide_holds(visits, chargers, drivers, t, fee, memory, fixed_holds):
    """Step 2: each newly completed driver who can stay chooses Release, Hold 1 or Hold 2."""
    for visit in visits:
        if visit["mode"] != "completed":
            continue
        driver_id = visit["driver_id"]
        if driver_id in fixed_holds:          # only used by the mini-case check
            idle = fixed_holds[driver_id]
            assert idle in legal_holds(t, visit["departure"])
        else:                                 # privacy: pass ONLY this driver's own row
            idle = choose_hold(drivers[driver_id], memory.get(driver_id), t, visit["departure"], fee)
        visit["action"] = action_name(idle)
        visit["idle_slots"] = idle
        if idle == 0:
            leave(chargers, visit, t)
        else:
            visit["mode"] = "idle"
            visit["hold_end"] = t + idle


def end_holds(visits, chargers, t):
    """Step 2b: holds that expire now free their charger."""
    for visit in visits:
        if visit["mode"] == "idle" and visit["hold_end"] == t:
            leave(chargers, visit, t)


def allocate(visits, chargers, queue, t, last_t):
    """Step 3: arrivals join the queue; free chargers go by arrival time, then driver ID."""
    for visit in visits:
        if visit["arrival"] == t:
            visit["mode"] = "waiting"
            queue.append(visit)
    queue.sort(key=ld.sort_key)
    if t >= last_t:
        return                                # there is no slot after the last boundary
    for charger_id in chargers:
        if chargers[charger_id] is None and queue:
            visit = queue.pop(0)
            chargers[charger_id] = visit
            visit["charger"] = charger_id
            visit["start"] = t
            visit["mode"] = "charging"


def run_day(requests, drivers, fee, memory, n_chargers=config.N_CHARGERS, last_t=config.N_SLOTS,
            fixed_holds=None):
    """Simulate one day (fresh queue and chargers); update each driver's last-visit memory."""
    fixed_holds = fixed_holds or {}
    visits = [new_visit(r, drivers[r["driver_id"]]) for r in requests]
    chargers = {}
    for i in range(1, n_chargers + 1):
        chargers[f"C{i:02}"] = None
    queue = []
    for t in range(last_t + 1):
        finish_energy(chargers, t)
        remove_departures(visits, chargers, queue, t)
        decide_holds(visits, chargers, drivers, t, fee, memory, fixed_holds)
        end_holds(visits, chargers, t)
        allocate(visits, chargers, queue, t, last_t)
    for visit in visits:
        score_visit(visit, drivers[visit["driver_id"]], fee)
        memory[visit["driver_id"]] = {"fully_served": visit["fully_served"],
                                      "waiting_slots": visit["waiting_slots"]}
    return visits


def run_policy(seed, demand, policy, rule_override=None):
    """Run 60 days of one demand level under one policy; every run starts from fresh state."""
    folder = ld.seed_folder(seed)
    sessions = ld.load_sessions(folder, demand)
    drivers = ld.load_drivers(folder)
    if rule_override:                         # limit check: everyone uses the same fixed rule
        for own in drivers.values():
            own["rule"] = rule_override
    fee = ld.load_policies(folder)[policy]
    memory = {}                               # last visit per driver, kept across days of this run
    visits = []
    for day in range(config.FIRST_DAY, config.LAST_DAY + 1):
        today = [s for s in sessions if s["day"] == day]
        visits.extend(run_day(today, drivers, fee, memory))
    return visits, metrics.make_settings(seed, demand, policy, fee, rule_override, folder)


def main():
    """Command line: run one configuration, save it, print the overall summary."""
    parser = argparse.ArgumentParser(description="Run one charging-queue configuration and save it.")
    parser.add_argument("--seed", type=int, default=0, choices=config.SEEDS)
    parser.add_argument("--demand", default="medium", choices=config.DEMANDS)
    parser.add_argument("--policy", default="P0", choices=list(config.POLICIES))
    parser.add_argument("--rule-override", default=None, choices=config.RULES)
    args = parser.parse_args()
    visits, settings = run_policy(args.seed, args.demand, args.policy, args.rule_override)
    summary = metrics.summarise(visits)
    folder = metrics.run_folder(args.seed, args.demand, args.policy, args.rule_override)
    metrics.save_run(visits, settings, summary, folder)
    for key, value in summary["overall"].items():
        print(f"{key:30} {value}")
    print("saved ->", folder)


if __name__ == "__main__":
    main()
