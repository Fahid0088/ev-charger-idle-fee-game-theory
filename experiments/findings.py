"""Turn the saved comparison CSVs into number-backed findings and markdown tables (nothing hand-typed).

Run: python -m experiments.findings
"""

import json

import config
from simulator import load_data as ld

DRAFT = config.ROOT / "docs" / "report" / "drafts" / "findings_draft.md"
OVERALL_ROWS = ["avg_waiting", "share_fully_served", "n_unserved", "total_energy_kwh", "total_idle_slots",
                "total_penalty", "avg_utility_before_penalty", "avg_utility_after_penalty"]


def overview(name="comparison_overview.csv"):
    """{(demand, metric): row} from a saved overview CSV."""
    return {(r["demand"], r["metric"]): r for r in ld.read_csv(config.RESULTS_DIR / name)}


def num(text, digits=3):
    """Format a saved number for a sentence or table."""
    return f"{float(text):.{digits}f}"


def change(row, digits=3):
    """'-0.241 (range -0.253 to -0.224; P1 better in 5/5 seeds)'."""
    return (f"{float(row['mean_delta']):+.{digits}f} (range {float(row['min_delta']):+.{digits}f} to "
            f"{float(row['max_delta']):+.{digits}f}; P1 better in {row['seeds_p1_better']}/{row['n_seeds']} seeds)")


def demand_findings(ov):
    """One sentence per demand level: waiting, completion and utility after penalties."""
    out = []
    for demand in config.DEMANDS:
        wait, done = ov[(demand, "overall.avg_waiting")], ov[(demand, "overall.share_fully_served")]
        util = ov[(demand, "overall.avg_utility_after_penalty")]
        out.append(f"{demand.title()} demand: P1 changed average waiting from {num(wait['mean_p0'])} to "
                   f"{num(wait['mean_p1'])} slots, {change(wait)}; the share fully served moved from "
                   f"{num(done['mean_p0'])} to {num(done['mean_p1'])}; average utility after penalties moved from "
                   f"{num(util['mean_p0'], 2)} to {num(util['mean_p1'], 2)}.")
    return out


def key_findings(ov, winners, limit):
    """Short honest sentences, each backed by saved numbers."""
    out = demand_findings(ov)
    fee_aware, hold = ov[("medium", "fee_aware.total_idle_slots")], ov[("medium", "hold.total_idle_slots")]
    out.append(f"The fee works through Fee aware drivers only: at medium demand their idle slots fell from "
               f"{num(fee_aware['mean_p0'], 1)} to {num(fee_aware['mean_p1'], 1)}, while fixed Hold drivers went from "
               f"{num(hold['mean_p0'], 1)} to {num(hold['mean_p1'], 1)} and simply paid the penalty.")
    for demand in config.DEMANDS:
        parts = []
        for driver_type in config.TYPE_WEIGHTS:
            g = winners[(demand, driver_type, "all")]
            parts.append(f"{driver_type} {float(g['mean_delta_utility_after']):+.2f} points per visit for the "
                         f"average driver ({float(g['share_gain']):.0%} of drivers gain)")
        out.append(f"Who gains at {demand} demand (each driver compared with itself, utility after penalty, "
                   f"P1 - P0): " + "; ".join(parts) + ".")
    losers = [k for k, g in winners.items() if k[2] != "all" and float(g["mean_delta_utility_after"]) < 0]
    out.append("Groups that lose on average (demand, type, rule): " + ", ".join(["/".join(k) for k in losers]) + ".")
    pen, util = limit[("medium", "overall.total_penalty")], limit[("medium", "overall.avg_utility_after_penalty")]
    out.append(f"Limit check (everyone on fixed Hold, medium demand): waiting, completion, energy and idle slots are "
               f"identical under P0 and P1; drivers only pay {num(pen['mean_p1'], 1)} penalty points per run, so "
               f"utility after penalty falls by {abs(float(util['mean_delta'])):.3f} per visit. "
               "The fee does not help here.")
    out.append("These are five synthetic seeds with programmed rules and assumed weights: they show how the model "
               "responds, not how much waiting a real campus would save.")
    return out


def table(ov, demand, metrics):
    """Markdown table: metric | mean P0 | mean P1 | mean change | range | seeds better."""
    lines = ["| Metric | Mean P0 | Mean P1 | Mean change | Range of change | P1 better |",
             "|---|---|---|---|---|---|"]
    for metric in metrics:
        r = ov[(demand, metric)]
        lines.append(f"| {metric} | {num(r['mean_p0'])} | {num(r['mean_p1'])} | {float(r['mean_delta']):+.3f} | "
                     f"{float(r['min_delta']):+.3f} to {float(r['max_delta']):+.3f} | {r['seeds_p1_better']}/5 |")
    return "\n".join(lines)


def winners_table(winners, demand):
    """Markdown table of the mean utility change per type and rule."""
    lines = ["| Type | Rule | Mean change in utility after penalty | Mean change in waiting | Gain | Lose |",
             "|---|---|---|---|---|---|"]
    for (d, driver_type, rule), g in sorted(winners.items()):
        if d == demand:
            lines.append(f"| {driver_type} | {rule} | {float(g['mean_delta_utility_after']):+.3f} | "
                         f"{float(g['mean_delta_waiting']):+.3f} | {float(g['share_gain']):.0%} | "
                         f"{float(g['share_lose']):.0%} |")
    return "\n".join(lines)


def write_draft(ov, winners, limit, findings):
    """docs/report/drafts/findings_draft.md, built only from saved CSVs."""
    parts = ["# Findings draft (generated by `python -m experiments.findings`; do not edit by hand)\n",
             "## Key findings\n"] + [f"{i}. {f}" for i, f in enumerate(findings, 1)]
    by_type = []
    for driver_type in config.TYPE_WEIGHTS:
        for metric in ["avg_waiting", "share_fully_served", "avg_utility_before_penalty", "avg_utility_after_penalty"]:
            by_type.append(f"{driver_type}.{metric}")
    for demand in config.DEMANDS:
        parts += [f"\n## {demand.title()} demand: overall (mean of 5 matched seeds)\n",
                  table(ov, demand, ["overall." + m for m in OVERALL_ROWS]),
                  f"\n### {demand.title()} demand: by driver type\n", table(ov, demand, by_type),
                  f"\n### {demand.title()} demand: who gains and who loses (driver vs itself)\n",
                  winners_table(winners, demand)]
    parts += ["\n## Limit check: everyone on fixed Hold (medium demand)\n",
              table(limit, "medium", ["overall." + m for m in OVERALL_ROWS])]
    DRAFT.parent.mkdir(parents=True, exist_ok=True)      # docs/report/drafts/ is a local working folder
    DRAFT.write_text("\n".join(parts) + "\n", encoding="utf-8")


def main():
    """Write results/key_findings.json and the findings draft."""
    ov, limit = overview(), overview("limit_check_overview.csv")
    winners = {(r["demand"], r["type"], r["rule"]): r for r in ld.read_csv(config.RESULTS_DIR / "winners_losers.csv")}
    findings = key_findings(ov, winners, limit)
    (config.RESULTS_DIR / "key_findings.json").write_text(json.dumps(findings, indent=2), encoding="utf-8")
    write_draft(ov, winners, limit, findings)
    for i, f in enumerate(findings, 1):
        print(f"{i}. {f}\n")
    print("saved -> results/key_findings.json,", DRAFT.relative_to(config.ROOT).as_posix())


if __name__ == "__main__":
    main()
