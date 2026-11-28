"""One command that repeats the whole study from scratch (brief p6: "a script that repeats the comparisons").

Run: python run_all.py        (takes about 10 seconds)

Steps: seed data -> input checks -> mini case -> 30 + 10 runs -> comparison -> winners/losers -> findings
-> game theory -> final checks.
"""

import subprocess
import sys

import config
from core_gametheory import run_game_theory
from experiments import checks, compare, findings, run_experiments, winners
from simulator import input_checks, load_data, mini_case


def make_seed_data():
    """Generate data/seeds/data_seed_0..4 with the supplied generator if they are missing."""
    for seed in config.SEEDS:
        folder = load_data.seed_folder(seed)
        if not (folder / "sessions_public.csv").exists():
            subprocess.run([sys.executable, "-I", str(config.STARTER_DIR / "generate_data.py"),
                            "--output", str(folder), "--seed", str(seed),
                            "--urgent-prior", str(config.URGENT_PRIOR)], check=True)
    return True


def step(title, function):
    """Run one step, print a header, and return (title, passed)."""
    print(f"\n=== {title} ===")
    result = function()
    passed = result is not False
    return title, passed


def main():
    """Run every step in order and print a final PASS/FAIL table."""
    results = [
        step("1. Seed data (seeds 0-4, urgent prior 0.30)", make_seed_data),
        step("2. Input checks", input_checks.main),
        step("3. Mini case", mini_case.main),
        step("4. 30 main runs + 10 limit-check runs", run_experiments.main),
        step("5. Matched-seed comparison", compare.main),
        step("6. Who gains and who loses", winners.main),
        step("7. Key findings and findings draft", findings.main),
        step("8. Game theory (33 golden values)", run_game_theory.main),
        step("9. Final checks over all saved runs", checks.main),
    ]
    print("\n=== SUMMARY ===")
    for title, passed in results:
        print(f"{'PASS' if passed else 'FAIL'}  {title}")
    all_ok = all([passed for _, passed in results])
    print("\nEVERYTHING PASSED" if all_ok else "\nSOMETHING FAILED (see above)")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
