"""Fair comparison of P1 against P0 (brief p3): matching seeds first, then the mean change and the range.

Run: python -m experiments.compare
"""

import csv

import config
from simulator import load_data as ld


def load_summaries():
    """Rows of results/all_summaries.csv with numbers converted."""
    rows = []
    for row in ld.read_csv(config.RESULTS_DIR / "all_summaries.csv"):
        clean = {"run_type": row["run_type"], "demand": row["demand"], "policy": row["policy"],
                 "seed": int(row["seed"])}
        for key, text in row.items():
            if "." in key:
                clean[key] = float(text)
        rows.append(clean)
    return rows


def find(rows, run_type, demand, policy, seed):
    """The one summary row of a given run."""
    for row in rows:
        if (row["run_type"], row["demand"], row["policy"], row["seed"]) == (run_type, demand, policy, seed):
            return row
    raise KeyError(f"missing run {run_type} {demand} {policy} seed {seed}")


def is_better(metric_key, delta):
    """True when a P1 - P0 change helps drivers (e.g. less waiting, more energy)."""
    metric = metric_key.split(".")[1]
    if delta == 0:
        return False
    return (delta > 0) == config.HIGHER_IS_BETTER[metric]


def paired(rows, run_type):
    """Matched seeds first: one row per (demand, seed, metric) with P0, P1 and the change."""
    out = []
    for demand in sorted({r["demand"] for r in rows if r["run_type"] == run_type}):
        for seed in sorted({r["seed"] for r in rows if r["run_type"] == run_type}):
            p0 = find(rows, run_type, demand, "P0", seed)
            p1 = find(rows, run_type, demand, "P1", seed)
            for key in p0:
                if "." in key:
                    delta = round(p1[key] - p0[key], 4)
                    out.append({"demand": demand, "seed": seed, "metric": key, "p0": p0[key], "p1": p1[key],
                                "delta": delta, "p1_better": is_better(key, delta)})
    return out


def overview(pairs):
    """Per (demand, metric): mean P0, mean P1, mean change, min and max change, seeds where P1 helped."""
    groups = {}
    for p in pairs:
        groups.setdefault((p["demand"], p["metric"]), []).append(p)
    out = []
    for (demand, metric), items in groups.items():
        deltas = [p["delta"] for p in items]
        out.append({
            "demand": demand, "metric": metric,
            "mean_p0": round(sum([p["p0"] for p in items]) / len(items), 4),
            "mean_p1": round(sum([p["p1"] for p in items]) / len(items), 4),
            "mean_delta": round(sum(deltas) / len(deltas), 4),
            "min_delta": min(deltas), "max_delta": max(deltas),
            "seeds_p1_better": len([p for p in items if p["p1_better"]]), "n_seeds": len(items),
        })
    return out


def write_csv(rows, name):
    """Save a list of dicts as results/<name>."""
    with open(config.RESULTS_DIR / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    """Write paired_comparison, comparison_overview and the limit-check comparison CSVs."""
    rows = load_summaries()
    main_pairs = paired(rows, "main")
    limit_pairs = paired(rows, "limit")
    write_csv(main_pairs, "paired_comparison.csv")
    write_csv(overview(main_pairs), "comparison_overview.csv")
    write_csv(limit_pairs, "limit_check_comparison.csv")
    write_csv(overview(limit_pairs), "limit_check_overview.csv")
    for row in overview(main_pairs):
        if row["metric"] in ("overall.avg_waiting", "overall.share_fully_served"):
            print(f"{row['demand']:6} {row['metric']:28} mean change {row['mean_delta']:+.4f} "
                  f"(range {row['min_delta']:+.4f} to {row['max_delta']:+.4f}), "
                  f"P1 better in {row['seeds_p1_better']}/{row['n_seeds']} seeds")
    print("saved -> results/paired_comparison.csv, comparison_overview.csv, limit_check_*.csv")


if __name__ == "__main__":
    main()
