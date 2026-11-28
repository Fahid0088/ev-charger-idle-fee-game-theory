"""All required runs (brief p3): 2 policies x 3 demands x 5 seeds = 30 main runs, plus the limit check
(medium demand, everyone on the fixed Hold rule, P0 and P1, 5 seeds = 10 runs).

Run: python -m experiments.run_experiments
"""

import csv
import time

import config
from simulator import metrics, queue_sim


def flatten(summary):
    """One flat dict like {'overall.avg_waiting': 2.9, 'urgent.avg_waiting': 3.1, ...}."""
    groups = {"overall": summary["overall"]}
    groups.update(summary["by_type"])
    groups.update(summary["by_rule"])
    flat = {}
    for group in config.COMPARE_GROUPS:
        for metric in config.HIGHER_IS_BETTER:
            flat[f"{group}.{metric}"] = groups[group].get(metric, 0)
    return flat


def run_and_save(run_type, seed, demand, policy, rule_override=None):
    """Run one configuration from fresh state, save it, and return its summary row."""
    visits, settings = queue_sim.run_policy(seed, demand, policy, rule_override)
    summary = metrics.summarise(visits)
    metrics.save_run(visits, settings, summary, metrics.run_folder(seed, demand, policy, rule_override))
    row = {"run_type": run_type, "demand": demand, "policy": policy, "seed": seed,
           "n_requests": summary["overall"]["n_requests"]}
    row.update(flatten(summary))
    return row, settings


def same_inputs(settings_a, settings_b):
    """Fair comparison: both policies must have read byte-identical input files."""
    hashes_a = [f["sha256"] for f in settings_a["input_files"]]
    hashes_b = [f["sha256"] for f in settings_b["input_files"]]
    return hashes_a == hashes_b


def run_pair(run_type, seed, demand, rule_override=None):
    """P0 and P1 on exactly the same inputs; returns their two summary rows."""
    row_p0, settings_p0 = run_and_save(run_type, seed, demand, "P0", rule_override)
    row_p1, settings_p1 = run_and_save(run_type, seed, demand, "P1", rule_override)
    assert same_inputs(settings_p0, settings_p1), f"inputs differ for seed {seed} {demand}"
    print(f"  {run_type:5} seed {seed} {demand:6}  wait P0 {row_p0['overall.avg_waiting']:.3f} "
          f"-> P1 {row_p1['overall.avg_waiting']:.3f}")
    return [row_p0, row_p1]


def write_rows(rows, out):
    """Save all summary rows (one per run) as a CSV."""
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main(seeds=config.SEEDS):
    """Run every main and limit-check configuration and write results/all_summaries.csv."""
    start = time.time()
    rows = []
    for seed in seeds:
        for demand in config.DEMANDS:
            rows.extend(run_pair("main", seed, demand))
        rows.extend(run_pair("limit", seed, config.LIMIT_CHECK_DEMAND, config.LIMIT_CHECK_RULE))
    config.RESULTS_DIR.mkdir(exist_ok=True)
    write_rows(rows, config.RESULTS_DIR / "all_summaries.csv")
    n_main = len([r for r in rows if r["run_type"] == "main"])
    print(f"{n_main} main runs + {len(rows) - n_main} limit runs saved in {time.time() - start:.1f} s "
          f"-> results/all_summaries.csv")
    return rows


if __name__ == "__main__":
    main()
