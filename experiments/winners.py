"""Who gains and who loses from the fee (brief p3): per driver, then per driver type and rule.

Each driver is compared with ITSELF under P0 and P1 on the same seed, demand and requests.
Run: python -m experiments.winners
"""

import config
from experiments.compare import write_csv
from simulator import metrics


def driver_averages(visits):
    """Per driver: number of visits, average utility before/after penalty and average waiting."""
    totals = {}
    for v in visits:
        t = totals.setdefault(v["driver_id"], {"type": v["type"], "rule": v["rule"], "n": 0,
                                               "before": 0, "after": 0, "wait": 0})
        t["n"] += 1
        t["before"] += v["utility_before_penalty"]
        t["after"] += v["utility"]
        t["wait"] += v["waiting_slots"]
    for t in totals.values():
        for key in ["before", "after", "wait"]:
            t[key] = t[key] / t["n"]
    return totals


def driver_changes():
    """One row per (demand, seed, driver): the P1 - P0 change of that driver's averages."""
    rows = []
    for demand in config.DEMANDS:
        for seed in config.SEEDS:
            p0 = driver_averages(metrics.read_visits(metrics.run_folder(seed, demand, "P0")))
            p1 = driver_averages(metrics.read_visits(metrics.run_folder(seed, demand, "P1")))
            for driver_id in sorted(p0):
                a, b = p0[driver_id], p1[driver_id]
                rows.append({"demand": demand, "seed": seed, "driver_id": driver_id, "type": a["type"],
                             "rule": a["rule"], "n_visits": a["n"],
                             "utility_after_p0": round(a["after"], 4), "utility_after_p1": round(b["after"], 4),
                             "delta_utility_after": round(b["after"] - a["after"], 4),
                             "delta_utility_before": round(b["before"] - a["before"], 4),
                             "delta_waiting": round(b["wait"] - a["wait"], 4)})
    return rows


def group_table(rows):
    """Per (demand, type, rule) and per (demand, type, all rules): mean changes and the share of gainers."""
    groups = {}
    for r in rows:
        groups.setdefault((r["demand"], r["type"], r["rule"]), []).append(r)
        groups.setdefault((r["demand"], r["type"], "all"), []).append(r)
    out = []
    for (demand, driver_type, rule), items in sorted(groups.items()):
        n = len(items)
        out.append({
            "demand": demand, "type": driver_type, "rule": rule, "n_driver_seeds": n,
            "mean_delta_utility_after": round(sum([r["delta_utility_after"] for r in items]) / n, 4),
            "mean_delta_utility_before": round(sum([r["delta_utility_before"] for r in items]) / n, 4),
            "mean_delta_waiting": round(sum([r["delta_waiting"] for r in items]) / n, 4),
            "share_gain": round(len([r for r in items if r["delta_utility_after"] > 0]) / n, 4),
            "share_lose": round(len([r for r in items if r["delta_utility_after"] < 0]) / n, 4),
        })
    return out


def main():
    """Write results/driver_changes.csv and results/winners_losers.csv."""
    rows = driver_changes()
    table = group_table(rows)
    write_csv(rows, "driver_changes.csv")
    write_csv(table, "winners_losers.csv")
    for g in table:
        if g["rule"] == "all":
            print(f"{g['demand']:6} {g['type']:8} utility after {g['mean_delta_utility_after']:+.3f}  "
                  f"gain {g['share_gain']:.0%} lose {g['share_lose']:.0%}")
    print("saved -> results/driver_changes.csv, results/winners_losers.csv")


if __name__ == "__main__":
    main()
