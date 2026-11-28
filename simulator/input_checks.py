"""Input checks (brief checkpoint 1). Each check returns (name, passed, message).

Run: python -m simulator.input_checks
"""

import json

import config
from simulator import load_data as ld

NEEDED_FILES = ["sessions_public.csv", "drivers_private.csv", "chargers.csv", "policies.csv",
                "config.json", "benchmark_game.csv", "memory_tree.csv", "bayesian_types.csv"]


def check_files(folder):
    """All input files the brief names are present."""
    missing = [f for f in NEEDED_FILES if not (folder / f).exists()]
    return ("files present", not missing, "missing: " + ", ".join(missing) if missing else "8 of 8 files")


def check_counts(folder):
    """Each demand level has the brief's request count and days 1..60."""
    problems = []
    for demand, expected in config.DEMAND_REQUESTS.items():
        sessions = ld.load_sessions(folder, demand)
        days = {s["day"] for s in sessions}
        if len(sessions) != expected:
            problems.append(f"{demand}: {len(sessions)} rows, expected {expected}")
        if days != set(range(config.FIRST_DAY, config.LAST_DAY + 1)):
            problems.append(f"{demand}: days are not 1..60")
    return ("request counts 720/1440/2160, 60 days", not problems, "; ".join(problems) or "OK")


def check_slots(folder):
    """0 <= arrival < departure <= 16, request > 0 and the request fits before departure."""
    bad = 0
    for demand in config.DEMANDS:
        for s in ld.load_sessions(folder, demand):
            fits = s["request_kwh"] <= config.KWH_PER_SLOT * (s["departure"] - s["arrival"])
            if not (0 <= s["arrival"] < s["departure"] <= config.N_SLOTS and s["request_kwh"] > 0 and fits):
                bad += 1
    return ("slots and requests valid", bad == 0, f"{bad} bad rows")


def check_one_visit_per_day(folder):
    """A driver has at most one request per day within a demand level."""
    repeats = 0
    for demand in config.DEMANDS:
        seen = set()
        for s in ld.load_sessions(folder, demand):
            key = (s["day"], s["driver_id"])
            if key in seen:
                repeats += 1
            seen.add(key)
    return ("one visit per driver per day", repeats == 0, f"{repeats} repeats")


def check_drivers(folder):
    """40 drivers with valid types, rules and the brief's weights; every session driver is known."""
    drivers = ld.load_drivers(folder)
    problems = []
    if len(drivers) != config.N_DRIVERS:
        problems.append(f"{len(drivers)} drivers")
    for driver_id, d in drivers.items():
        weights = config.TYPE_WEIGHTS.get(d["type"])
        if weights is None or d["rule"] not in config.RULES:
            problems.append(f"{driver_id} bad type/rule")
        elif (d["v"], d["w"], d["h"]) != (weights["v"], weights["w"], weights["h"]):
            problems.append(f"{driver_id} weights differ from type table")
    for demand in config.DEMANDS:
        for s in ld.load_sessions(folder, demand):
            if s["driver_id"] not in drivers:
                problems.append(f"unknown driver {s['driver_id']}")
    return ("40 drivers, types, weights, rules", not problems, "; ".join(problems[:5]) or "OK")


def check_settings(folder):
    """Six 6 kW chargers; P0 fee 0 and P1 fee 2 in policies.csv."""
    chargers = ld.load_chargers(folder)
    fees = ld.load_policies(folder)
    ok = len(chargers) == config.N_CHARGERS and all(kw == config.CHARGER_KW for _, kw in chargers)
    ok = ok and fees == {"P0": 0, "P1": 2}
    return ("6 chargers x 6 kW, P0 F=0, P1 F=2", ok, f"{len(chargers)} chargers, fees {fees}")


def check_repeatable(folder):
    """Loading the same folder twice gives identical inputs (so P0 and P1 share inputs)."""
    first = [ld.load_sessions(folder, d) for d in config.DEMANDS]
    second = [ld.load_sessions(folder, d) for d in config.DEMANDS]
    return ("same inputs for both policies", first == second, "identical loads")


def check_benchmark(folder):
    """benchmark_game.csv equals the brief's C/H table."""
    table = {}
    for r in ld.read_csv(folder / "benchmark_game.csv"):
        table[(r["p1_action"], r["p2_action"])] = (int(r["p1_payoff"]), int(r["p2_payoff"]))
    return ("benchmark game = brief C/H table", table == config.CH_TABLE, str(table))


ALL_CHECKS = [check_files, check_counts, check_slots, check_one_visit_per_day,
              check_drivers, check_settings, check_repeatable, check_benchmark]


def run_checks(folder):
    """Run every check on one folder and return a list of result dicts."""
    results = []
    for check in ALL_CHECKS:
        name, passed, message = check(folder)
        results.append({"check": name, "passed": passed, "message": message})
    return results


def main():
    """Check the starter archive and the five seed folders, print a table, save JSON."""
    folders = {"starter": config.STARTER_DIR}
    for seed in config.SEEDS:
        folders[f"seed_{seed}"] = ld.seed_folder(seed)
    report = {}
    for label, folder in folders.items():
        report[label] = run_checks(folder)
        for r in report[label]:
            print(f"{label:9} {'PASS' if r['passed'] else 'FAIL'}  {r['check']:40} {r['message']}")
    config.RESULTS_DIR.mkdir(exist_ok=True)
    out = config.RESULTS_DIR / "input_checks.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    all_ok = all(r["passed"] for rows in report.values() for r in rows)
    print("ALL INPUT CHECKS PASS" if all_ok else "SOME INPUT CHECKS FAIL", "->", out)
    return all_ok


if __name__ == "__main__":
    main()
