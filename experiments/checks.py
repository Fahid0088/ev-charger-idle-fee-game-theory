"""Checks to finish before the final presentation (brief p6), run over every saved run.

Run: python -m experiments.checks
"""

import inspect
import json
import tempfile
from pathlib import Path

import config
from core_gametheory import run_game_theory
from experiments.compare import load_summaries
from experiments.invariants import charger_problems, energy_problems, unserved_problems
from simulator import load_data as ld
from simulator import metrics, mini_case, queue_sim, rules


# ---------- checks over all saved runs ----------
def check_every_run(rows):
    """Invariants, row counts and 'saved summary = summary recomputed from visits.csv' for every run."""
    problems = []
    for r in rows:
        override = config.LIMIT_CHECK_RULE if r["run_type"] == "limit" else None
        folder = metrics.run_folder(r["seed"], r["demand"], r["policy"], override)
        visits = metrics.read_visits(folder)
        problems += charger_problems(visits) + energy_problems(visits) + unserved_problems(visits)
        if len(visits) != config.DEMAND_REQUESTS[r["demand"]]:
            problems.append(f"{folder}: wrong number of visits")
        saved = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
        if json.loads(json.dumps(metrics.summarise(visits))) != saved:
            problems.append(f"{folder}: summary.json does not match visits.csv")
        if override and {v["rule"] for v in visits} != {override}:
            problems.append(f"{folder}: limit run not all Hold")
    return problems


def check_run_counts(rows):
    """6 main runs and 2 limit runs per seed, each with both policies."""
    seeds = sorted({r["seed"] for r in rows})
    n_main = len([r for r in rows if r["run_type"] == "main"])
    n_limit = len(rows) - n_main
    ok = n_main == 6 * len(seeds) and n_limit == 2 * len(seeds)
    return ok, f"{n_main} main + {n_limit} limit runs for seeds {seeds}"


def check_same_inputs(rows):
    """Within a seed and demand, P0 and P1 read identical input files (hash check)."""
    problems = []
    for r in rows:
        if r["policy"] != "P0":
            continue
        override = config.LIMIT_CHECK_RULE if r["run_type"] == "limit" else None
        hashes = []
        for policy in config.POLICIES:
            folder = metrics.run_folder(r["seed"], r["demand"], policy, override)
            settings = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
            hashes.append([f["sha256"] for f in settings["input_files"]])
        if hashes[0] != hashes[1]:
            problems.append(f"seed {r['seed']} {r['demand']}")
    return problems


def check_determinism():
    """Re-running some runs gives byte-identical visits.csv files."""
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        for seed, demand, policy in config.DETERMINISM_RECHECKS:
            visits, settings = queue_sim.run_policy(seed, demand, policy)
            metrics.save_run(visits, settings, {}, Path(tmp))
            again = (Path(tmp) / "visits.csv").read_bytes()
            saved = (metrics.run_folder(seed, demand, policy) / "visits.csv").read_bytes()
            if again != saved:
                problems.append(f"seed {seed} {demand} {policy}")
    return problems


def check_limit_behaviour():
    """Fixed Hold ignores the fee: under the limit check only the penalty and utility after it change."""
    changed = []
    for row in load_csv_overview("limit_check_overview.csv"):
        metric = row["metric"].split(".")[1]
        if metric not in ("total_penalty", "avg_utility_after_penalty") and float(row["mean_delta"]) != 0:
            changed.append(row["metric"])
    return changed


def load_csv_overview(name):
    """Rows of a saved overview CSV."""
    return ld.read_csv(config.RESULTS_DIR / name)


def run_checks():
    """Every check as (name, passed, detail)."""
    rows = load_summaries()
    run_problems = check_every_run(rows)
    counts_ok, counts_detail = check_run_counts(rows)
    signature = list(inspect.signature(rules.choose_hold).parameters)
    mini = mini_case.check_all()
    golden = run_game_theory.golden_checks(run_game_theory.run_all())
    results = [
        ("40 runs present (30 main + 10 limit)", counts_ok, counts_detail),
        ("no charger serves two drivers; energy rules; unserved wait; summary = visits.csv",
         not run_problems, "; ".join(run_problems[:3]) or f"{len(rows)} runs checked"),
        ("P0 and P1 use identical inputs per seed", not check_same_inputs(rows), "sha256 of 5 input files"),
        ("identical inputs give identical results", not check_determinism(), f"{config.DETERMINISM_RECHECKS}"),
        ("a rule sees only its own private row", signature == ["own", "last_visit", "t", "departure", "fee"],
         f"choose_hold{tuple(signature)}"),
        ("limit check: fee changes no behaviour", not check_limit_behaviour(), "only penalty and utility after change"),
        ("mini case (both scenarios, per driver)", all([m["passed"] for m in mini.values()]), "36 values"),
        ("game theory golden values", all([g[3] for g in golden]), f"{len(golden)} values"),
    ]
    return results


def main():
    """Print the check table and save results/checks_report.json."""
    results = run_checks()
    for name, passed, detail in results:
        print(f"{'PASS' if passed else 'FAIL'}  {name:78} {detail}")
    report = [{"check": n, "passed": p, "detail": d} for n, p, d in results]
    (config.RESULTS_DIR / "checks_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    all_ok = all([p for _, p, _ in results])
    print("ALL CHECKS PASS" if all_ok else "SOME CHECKS FAIL", "-> results/checks_report.json")
    return all_ok


if __name__ == "__main__":
    main()
