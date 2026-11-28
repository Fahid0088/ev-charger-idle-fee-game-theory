"""Check the simulator on the supplied mini case: one charger, three drivers, P0 (brief p3).

Run: python -m simulator.mini_case
"""

import json

import config
from simulator import load_data as ld
from simulator.queue_sim import run_day

# Scenario name in mini_case_expected.json -> fixed hold choices (everyone else releases)
SCENARIOS = {"all_release": {}, "A_holds_one_slot": {"A": 1}}
DRIVER_FIELDS = {"start": "start", "finish": "finish", "release": "release",
                 "wait_slots": "waiting_slots", "utility": "utility"}


def run_scenario(fixed_holds):
    """Run the mini case with the expected JSON's conditions and the given fixed holds."""
    public, private, expected = ld.load_mini_case()
    cond = expected["conditions"]
    return run_day(public, private, cond["fee"], {}, n_chargers=cond["chargers"],
                   last_t=cond["end_boundary"], fixed_holds=fixed_holds)


def compare(visits, expected_case):
    """Compare every per-driver field and the three totals; return rows of (item, expected, got, ok)."""
    rows = []
    for visit in visits:
        expected_driver = expected_case[visit["driver_id"]]
        for json_key, visit_key in DRIVER_FIELDS.items():
            got = visit[visit_key]
            rows.append((f"{visit['driver_id']}.{json_key}", expected_driver[json_key], got,
                         got == expected_driver[json_key]))
    totals = {
        "total_utility": sum([v["utility"] for v in visits]),
        "total_wait_slots": sum([v["waiting_slots"] for v in visits]),
        "delivered_kwh": sum([v["energy_kwh"] for v in visits]),
    }
    for key, got in totals.items():
        rows.append((key, expected_case[key], got, got == expected_case[key]))
    return rows


def check_all():
    """Run both scenarios; return {scenario: {"passed", "rows", "visits"}}."""
    _, _, expected = ld.load_mini_case()
    report = {}
    for name, fixed_holds in SCENARIOS.items():
        visits = run_scenario(fixed_holds)
        rows = compare(visits, expected[name])
        report[name] = {
            "passed": all([row[3] for row in rows]),
            "rows": [{"item": r[0], "expected": r[1], "got": r[2], "ok": r[3]} for r in rows],
            "visits": visits,
        }
    return report


def main():
    """Print a PASS/FAIL table for both scenarios and save results/mini_case_check.json."""
    report = check_all()
    for name, result in report.items():
        print(f"\n{name}: {'PASS' if result['passed'] else 'FAIL'}")
        print(f"  {'item':18}{'expected':>10}{'got':>10}")
        for row in result["rows"]:
            mark = "ok" if row["ok"] else "<-- MISMATCH"
            print(f"  {row['item']:18}{row['expected']:>10}{row['got']:>10}  {mark}")
    config.RESULTS_DIR.mkdir(exist_ok=True)
    out = config.RESULTS_DIR / "mini_case_check.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    all_ok = all([r["passed"] for r in report.values()])
    print("\nMINI CASE:", "PASS" if all_ok else "FAIL", "->", out)
    return all_ok


if __name__ == "__main__":
    main()
