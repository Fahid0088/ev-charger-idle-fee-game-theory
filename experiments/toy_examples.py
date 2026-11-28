"""The fee in miniature: the supplied mini case (1 charger, boundary 6) run by the REAL simulator in 4 scenarios.

Only driver A's rule and the fee change; B and C always release. Used by the report's hand-worked appendix.
Run: python -m experiments.toy_examples
"""

import json

import config
from simulator import load_data as ld
from simulator.mini_case import run_scenario
from simulator.queue_sim import run_day

# name -> (A's rule, fee F, the lesson of the row)
SCENARIOS = {
    "a": ("release", 0, "Baseline: nobody holds."),
    "b": ("fee_aware", 0, "No fee: (h - F) = 2 > 0, so A holds 2 slots and B and C wait longer."),
    "c": ("fee_aware", 2, "Fee 2: (h - F) = 0 is a tie, so A releases; the queue is the baseline again."),
    "d": ("hold", 2, "Fixed Hold ignores the fee: A still holds 2 slots and now also pays 4 points."),
}
FIELDS = ["driver_id", "type", "rule", "arrival", "departure", "request_kwh", "start", "finish", "release",
          "energy_kwh", "waiting_slots", "idle_slots", "penalty", "utility_before_penalty", "utility",
          "fully_served"]


def run_toy(rule_a, fee):
    """One day of the mini case with A on the given rule and the given fee."""
    public, private, expected = ld.load_mini_case()
    private["A"]["rule"] = rule_a
    cond = expected["conditions"]
    return run_day(public, private, fee, {}, n_chargers=cond["chargers"], last_t=cond["end_boundary"])


def rows_of(visits):
    """Keep only the fields the report shows."""
    rows = []
    for v in visits:
        rows.append({field: v[field] for field in FIELDS})
    return rows


def totals(visits):
    """The same totals the report uses, for three drivers."""
    return {
        "waiting": sum([v["waiting_slots"] for v in visits]),
        "energy": sum([v["energy_kwh"] for v in visits]),
        "idle": sum([v["idle_slots"] for v in visits]),
        "penalty": sum([v["penalty"] for v in visits]),
        "utility_before": sum([v["utility_before_penalty"] for v in visits]),
        "utility_after": sum([v["utility"] for v in visits]),
        "fully_served": len([v for v in visits if v["fully_served"]]),
    }


def main():
    """Run the 4 scenarios and save results/toy_examples.json."""
    out = {}
    for name, (rule_a, fee, lesson) in SCENARIOS.items():
        visits = run_toy(rule_a, fee)
        out[name] = {"rule_A": rule_a, "fee": fee, "lesson": lesson, "visits": rows_of(visits),
                     "totals": totals(visits)}
    hold_one = run_scenario({"A": 1})                    # the brief's own check: A holds exactly one slot (P0)
    out["mini_hold1"] = {"rule_A": "hold 1 (fixed)", "fee": 0, "lesson": "The brief's mini-case check.",
                         "visits": rows_of(hold_one), "totals": totals(hold_one)}
    (config.RESULTS_DIR / "toy_examples.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for name, case in out.items():
        print(name, case["rule_A"], "F =", case["fee"], case["totals"])
    return out


if __name__ == "__main__":
    main()
