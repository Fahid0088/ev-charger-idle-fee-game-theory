"""Run every game-theory calculation, save the results and check every golden value of the brief.

Run: python -m core_gametheory.run_game_theory
"""

import json

import config
from core_gametheory import (bayesian, evolutionary, memory_tree, mixed_behavioral, normal_extensive,
                             repeated, trees_dot)

OUT_DIR = config.RESULTS_DIR / "game_theory"
FIGURES_DIR = config.ROOT / "docs" / "report" / "figures"


def run_all():
    """Results of all six topics in one dict."""
    return {
        "3A_normal_extensive": normal_extensive.results(),
        "3B_memory_tree": memory_tree.results(),
        "3C_mixed_behavioral": mixed_behavioral.results(),
        "4A_repeated": repeated.results(),
        "4B_bayesian": bayesian.results(),
        "5A_evolutionary": evolutionary.results(),
    }


def close(a, b, tolerance=1e-6):
    """Equal numbers up to rounding."""
    return abs(a - b) <= tolerance


def structure_checks(res):
    """3A and 3B golden values that must match exactly (lists, plans, paths)."""
    a, b = res["3A_normal_extensive"], res["3B_memory_tree"]
    rows = [
        ("3A pure Nash", ["HH"], a["pure_nash"]),
        ("3A Nash payoffs", [1, 1], a["nash_payoffs"]),
        ("3A best joint (C,C) total 8", ["CC", 8], [a["best_joint"], a["best_joint_total"]]),
        ("3A SPE: P2 plan", {"C": "H", "H": "H"}, a["sequential"]["p2_plan"]),
        ("3A SPE: P1, path, payoffs", ["H", ["H", "H"], [1, 1]],
         [a["sequential"]["p1"], a["sequential"]["path"], list(a["sequential"]["payoffs"])]),
        ("3B full-info path and payoffs (one tree)", [["L", "L", "R"], [8, 4]],
         [b["full_information"]["path"], b["full_information"]["payoffs"]]),
        ("3B info sets valid (full / first / stage)", [True, True, True],
         [s["valid"] for s in b["settings"].values()]),
        ("3B perfect recall (full / first / stage)", [True, False, False],
         [s["perfect_recall"] for s in b["settings"].values()]),
    ]
    return [(name, exp, got, exp == got) for name, exp, got in rows]


def number_checks(res):
    """3C, 4A, 4B and 5A golden numbers, compared within a tiny tolerance."""
    c, r = res["3C_mixed_behavioral"]["cases"], res["4A_repeated"]
    pay, e = res["4B_bayesian"]["expected_payoffs"], res["5A_evolutionary"]
    rep = {row["delta"]: row for row in r["comparisons"]}
    numbers = [
        ("3C mixed lottery expected", 1.5, c["mixed_lottery"]["expected_payoff"]),
        ("3C fresh draws expected", 4.25, c["fresh_draws_forgotten_stage"]["expected_payoff"]),
        ("3C recall behavioral expected", 1.5, c["recall_behavioral"]["expected_payoff"]),
        ("3C probability totals = 1 (x3)", 3.0, sum([case["total_probability"] for case in c.values()])),
        ("4A threshold delta", 0.4, r["threshold"]),
        ("4A d=0.2 cooperate", 5.0, rep[0.2]["cooperate"]), ("4A d=0.2 deviate", 6.25, rep[0.2]["deviate"]),
        ("4A d=0.5 cooperate", 8.0, rep[0.5]["cooperate"]), ("4A d=0.5 deviate", 7.0, rep[0.5]["deviate"]),
        ("4A extension d=0.2", 5.05, rep[0.2]["cooperate_twice_then_deviate"]),
        ("4A extension d=0.5", 7.75, rep[0.5]["cooperate_twice_then_deviate"]),
        ("4B Urgent C", 1.20, pay["urgent"]["C"]), ("4B Urgent H", 1.00, pay["urgent"]["H"]),
        ("4B Flexible C", 1.20, pay["flexible"]["C"]), ("4B Flexible H", 2.00, pay["flexible"]["H"]),
        ("5A first step fC", 2.0, e["first_step_no_fee"]["fC"]),
        ("5A first step fH", 3.5, e["first_step_no_fee"]["fH"]),
        ("5A first step x_next", 0.48125, e["first_step_no_fee"]["x_next"]),
        ("5A F=0 after 30", 0.124292, e["final"]["F0"]), ("5A F=2 first step", 0.50625, e["paths"]["F2"][1]),
        ("5A F=2 after 30", 0.652802, e["final"]["F2"]),
    ]
    return [(name, exp, round(got, 6), close(exp, got)) for name, exp, got in numbers]


def verdict_checks(res):
    """Yes/no golden verdicts: finite outcome, punishment, BNE, bounds."""
    r, y, e = res["4A_repeated"], res["4B_bayesian"], res["5A_evolutionary"]
    finite = r["finite_outcome"]
    return [
        ("4A finite: (H,H) in all 3 rounds", ["HH"] * 3, finite, finite == ["HH"] * 3),
        ("4A punishment: H is a best response", True, r["punishment_best_response"], r["punishment_best_response"]),
        ("4B plan is a Bayesian Nash equilibrium", True, y["is_bayesian_nash"], y["is_bayesian_nash"]),
        ("5A shares stay in [0, 1]", True, e["in_bounds"], e["in_bounds"]),
    ]


def golden_checks(res):
    """(name, expected, got, passed) for every golden value of the brief."""
    return structure_checks(res) + number_checks(res) + verdict_checks(res)


def main():
    """Save game_theory.json, the evolutionary CSV/PNG and the tree figures, then print the golden table."""
    res = run_all()
    res["trees_dot"] = trees_dot.save_all(FIGURES_DIR)
    paths = {fee: res["5A_evolutionary"]["paths"][f"F{fee}"] for fee in config.EVO_FEES}
    evolutionary.save_csv(paths, OUT_DIR / "evolutionary.csv")
    evolutionary.save_png(paths, OUT_DIR / "evolutionary.png")
    evolutionary.save_png(paths, FIGURES_DIR / "evolutionary.png")
    checks = golden_checks(res)
    res["golden_checks"] = [{"check": n, "expected": x, "got": g, "passed": ok} for n, x, g, ok in checks]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "game_theory.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    for name, expected, got, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name:44} expected {str(expected):28} got {got}")
    all_ok = all([row[3] for row in checks])
    print(f"\n{len(checks)} golden values:", "ALL PASS" if all_ok else "SOME FAIL", "->", OUT_DIR / "game_theory.json")
    return all_ok


if __name__ == "__main__":
    main()
