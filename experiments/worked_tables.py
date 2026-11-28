"""Tables for the report's hand-worked appendix, built only from saved files (results/*.json, *.csv)."""

import json

import config
from core_gametheory import evolutionary
from simulator import load_data as ld

PICKED_DRIVERS = ["D002", "D005", "D001"]          # medium, seed 0: one Release, one Hold, one Fee aware driver


def show(value):
    """A saved value as table text; never-happened values are written NA (as in the files)."""
    return config.MISSING if value is None else str(value)


def working(v, fee):
    """The utility formula with this visit's numbers filled in."""
    t = config.TYPE_WEIGHTS[v["type"]]
    return (f"{t['v']}×{v['energy_kwh']} − {t['w']}×{v['waiting_slots']} + {t['h']}×{v['idle_slots']} − "
            f"{fee}×{v['idle_slots']} = {v['utility']}")


def visits_table(case):
    """One row per mini-case driver: times, energy, waiting, idle, and the utility worked out."""
    lines = ["| Driver | Type | Arrive → leave | Asks | Start | Finish | Release | kWh | Wait | Idle | "
             "Utility worked out |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for v in case["visits"]:
        lines.append(f"| {v['driver_id']} | {v['type']} | {v['arrival']} → {v['departure']} | "
                     f"{v['request_kwh']} kWh | "
                     f"{show(v['start'])} | {show(v['finish'])} | {show(v['release'])} | {v['energy_kwh']} | "
                     f"{v['waiting_slots']} | {v['idle_slots']} | {working(v, case['fee'])} |")
    return "\n".join(lines)


def slot_state(v, t):
    """What one driver is doing in slot t: charging, idle hold, waiting, or nothing."""
    end_charge = v["finish"] if v["finish"] is not None else v["release"]
    if v["start"] is not None and v["start"] <= t < end_charge:
        return "charging"
    if v["finish"] is not None and v["finish"] <= t < v["release"]:
        return "idle hold"
    stop = v["start"] if v["start"] is not None else v["departure"]
    if v["arrival"] <= t < stop:
        return "waiting"
    return ""


def trace_table(case, last_t=6):
    """Slot by slot (t to t+1): who is on the charger and who waits."""
    lines = ["| Slot | On the charger | Waiting in the queue |", "|---|---|---|"]
    for t in range(last_t):
        on, queue = [], []
        for v in case["visits"]:
            state = slot_state(v, t)
            if state in ("charging", "idle hold"):
                on.append(f"{v['driver_id']} ({state})")
            if state == "waiting":
                queue.append(v["driver_id"])
        lines.append(f"| {t} → {t + 1} | {', '.join(on) or 'empty'} | {', '.join(queue) or 'nobody'} |")
    return "\n".join(lines)


def toy_summary(cases):
    """The fee in miniature: the four scenarios side by side."""
    lines = ["| Case | A's rule | F | Waiting | kWh | Idle | Penalty | Utility before | Utility after | Lesson |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for name in ["a", "b", "c", "d"]:
        c, s = cases[name], cases[name]["totals"]
        lines.append(f"| ({name}) | {c['rule_A'].replace('_', ' ')} | {c['fee']} | {s['waiting']} | {s['energy']} | "
                     f"{s['idle']} | {s['penalty']} | {s['utility_before']} | {s['utility_after']} | {c['lesson']} |")
    return "\n".join(lines)


def seeds_table(values):
    """Medium demand, average waiting: the 5 matched seeds, then the mean and the range by hand."""
    rows = []
    for r in ld.read_csv(config.RESULTS_DIR / "paired_comparison.csv"):
        if r["demand"] == "medium" and r["metric"] == "overall.avg_waiting":
            rows.append(r)
    lines = ["| Seed | P0 | P1 | Change P1 − P0 | P1 better? |", "|---|---|---|---|---|"]
    deltas = []
    for r in rows:
        deltas.append(float(r["delta"]))
        better = "yes" if r["p1_better"] == "True" else "no"
        lines.append(f"| {r['seed']} | {r['p0']} | {r['p1']} | {r['delta']} | {better} |")
    values["hand.seeds_sum"] = " + ".join([f"({d})" for d in deltas])
    values["hand.seeds_mean"] = f"{sum(deltas) / len(deltas):.4f}"
    values["hand.seeds_min"], values["hand.seeds_max"] = f"{min(deltas)}", f"{max(deltas)}"
    return "\n".join(lines)


def driver_table():
    """Three drivers of medium demand, seed 0, each compared with itself (utility after penalty per visit)."""
    lines = ["| Driver | Type | Rule | Visits | P0 | P1 | Change | Verdict |", "|---|---|---|---|---|---|---|---|"]
    for r in ld.read_csv(config.RESULTS_DIR / "driver_changes.csv"):
        if r["demand"] == "medium" and r["seed"] == "0" and r["driver_id"] in PICKED_DRIVERS:
            verdict = "gains" if float(r["delta_utility_after"]) > 0 else "loses"
            lines.append(f"| {r['driver_id']} | {r['type']} | {r['rule'].replace('_', ' ')} | {r['n_visits']} | "
                         f"{r['utility_after_p0']} | {r['utility_after_p1']} | {r['delta_utility_after']} | "
                         f"{verdict} |")
    return "\n".join(lines)


def evo_table(steps=3):
    """The first updates of the 5A rule for both fees, from the saved path and the same fitness function."""
    lines = ["| F | Update | x | fC = 4x | fH | fC − fH | x next |", "|---|---|---|---|---|---|---|"]
    for r in ld.read_csv(config.RESULTS_DIR / "game_theory" / "evolutionary.csv"):
        step = int(r["step"])
        if step >= steps:
            continue
        for fee, column in [(0, "x_F0"), (2, "x_F2")]:
            x = float(r[column])
            f_c, f_h = evolutionary.fitness(x, fee)
            lines.append(f"| {fee} | {step} → {step + 1} | {x:.6f} | {f_c:.6f} | {f_h:.6f} | {f_c - f_h:+.6f} | "
                         f"{evolutionary.step(x, fee):.6f} |")
    return "\n".join(lines)


def add_values(values):
    """Put every worked table into the report's {{placeholders}}."""
    cases = json.loads((config.RESULTS_DIR / "toy_examples.json").read_text(encoding="utf-8"))
    values["table.trace_release"] = trace_table(cases["a"])
    values["table.trace_hold1"] = trace_table(cases["mini_hold1"])
    values["table.visits_release"] = visits_table(cases["a"])
    values["table.visits_hold1"] = visits_table(cases["mini_hold1"])
    values["table.visits_b"], values["table.visits_d"] = visits_table(cases["b"]), visits_table(cases["d"])
    values["table.toy"] = toy_summary(cases)
    values["table.seeds"] = seeds_table(values)
    values["table.drivers"], values["table.evo"] = driver_table(), evo_table()
    for name, case in cases.items():
        for key, number in case["totals"].items():
            values[f"toy.{name}.{key}"] = str(number)
