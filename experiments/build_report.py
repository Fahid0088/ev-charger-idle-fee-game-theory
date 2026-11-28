"""Fill docs/report/report_template.md with numbers read from results/ -> docs/report/report.md.

Every {{name}} in the template is replaced by a saved value, so no result is typed by hand.
Run: python -m experiments.build_report
"""

import json
import re

import config
from experiments import toy_examples, worked_tables
from simulator import load_data as ld

REPORT = config.ROOT / "docs" / "report"
DIGITS = {"avg_waiting": 3, "avg_utility_before_penalty": 2, "avg_utility_after_penalty": 2}


def fmt(metric, value, signed=False):
    """A saved number as report text: shares in %, waiting 3 decimals, utility 2, counts 1."""
    sign = "+" if signed else ""
    if metric == "share_fully_served":
        unit = " pp" if signed else "%"              # a change in a share is in percentage points
        return f"{value * 100:{sign}.1f}{unit}"
    digits = DIGITS.get(metric, 1)
    return f"{value:{sign},.{digits}f}"


def overview_values(name, prefix, values):
    """o.<demand>.<group>.<metric>.<p0|p1|d|min|max|better> from an overview CSV."""
    for r in ld.read_csv(config.RESULTS_DIR / name):
        metric = r["metric"].split(".")[1]
        key = f"{prefix}.{r['demand']}.{r['metric']}"
        values[key + ".p0"] = fmt(metric, float(r["mean_p0"]))
        values[key + ".p1"] = fmt(metric, float(r["mean_p1"]))
        values[key + ".d"] = fmt(metric, float(r["mean_delta"]), True)
        values[key + ".min"] = fmt(metric, float(r["min_delta"]), True)
        values[key + ".max"] = fmt(metric, float(r["max_delta"]), True)
        values[key + ".better"] = f"{r['seeds_p1_better']}/{r['n_seeds']}"


def winner_values(values):
    """w.<demand>.<type>.<rule>.<util|wait|gain|lose> from winners_losers.csv."""
    for r in ld.read_csv(config.RESULTS_DIR / "winners_losers.csv"):
        key = f"w.{r['demand']}.{r['type']}.{r['rule']}"
        values[key + ".util"] = f"{float(r['mean_delta_utility_after']):+.2f}"
        values[key + ".wait"] = f"{float(r['mean_delta_waiting']):+.3f}"
        values[key + ".gain"] = f"{float(r['share_gain']):.0%}"
        values[key + ".lose"] = f"{float(r['share_lose']):.0%}"


def game_values(values):
    """gt.* from game_theory.json and mini.* from mini_case_check.json."""
    gt = json.loads((config.RESULTS_DIR / "game_theory" / "game_theory.json").read_text(encoding="utf-8"))
    values["gt.threshold"] = str(gt["4A_repeated"]["threshold"])
    for row in gt["4A_repeated"]["comparisons"]:
        tag = str(row["delta"]).replace("0.", "")
        values[f"gt.coop_{tag}"] = f"{row['cooperate']:.2f}"
        values[f"gt.dev_{tag}"] = f"{row['deviate']:.2f}"
    for driver_type, pay in gt["4B_bayesian"]["expected_payoffs"].items():
        values[f"gt.{driver_type}_C"] = f"{pay['C']:.2f}"
        values[f"gt.{driver_type}_H"] = f"{pay['H']:.2f}"
    for case, name in [("mixed_lottery", "mixed"), ("fresh_draws_forgotten_stage", "fresh"),
                       ("recall_behavioral", "recall")]:
        values[f"gt.{name}"] = str(gt["3C_mixed_behavioral"]["cases"][case]["expected_payoff"])
    values["gt.evo_first"] = str(gt["5A_evolutionary"]["first_step_no_fee"]["x_next"])
    values["gt.evo_F0"] = f"{gt['5A_evolutionary']['final']['F0']:.3f}"
    values["gt.evo_F2"] = f"{gt['5A_evolutionary']['final']['F2']:.3f}"
    values["gt.golden"] = str(len([g for g in gt["golden_checks"] if g["passed"]]))
    mini = json.loads((config.RESULTS_DIR / "mini_case_check.json").read_text(encoding="utf-8"))
    for scenario, result in mini.items():
        values[f"mini.{scenario}.checked"] = str(len(result["rows"]))
        for row in result["rows"]:
            values[f"mini.{scenario}.{row['item']}"] = str(row["got"])
    checks = json.loads((config.RESULTS_DIR / "checks_report.json").read_text(encoding="utf-8"))
    values["chk.passed"] = f"{len([c for c in checks if c['passed']])}/{len(checks)}"


def main_table(values):
    """Overall results per demand level: mean P0 -> P1, mean change, range, seeds where P1 is better."""
    lines = ["| Demand | Metric | P0 | P1 | Mean change | Range of change | P1 better |",
             "|---|---|---|---|---|---|---|"]
    names = {"avg_waiting": "Average waiting (slots)", "share_fully_served": "Fully served",
             "total_energy_kwh": "Energy per run (kWh)", "total_idle_slots": "Idle slots per run",
             "avg_utility_before_penalty": "Utility before penalty",
             "avg_utility_after_penalty": "Utility after penalty"}
    for demand in config.DEMANDS:
        for metric, label in names.items():
            k = f"o.{demand}.overall.{metric}"
            lines.append(f"| {demand} | {label} | {values[k + '.p0']} | {values[k + '.p1']} | {values[k + '.d']} | "
                         f"{values[k + '.min']} to {values[k + '.max']} | {values[k + '.better']} |")
    return "\n".join(lines)


def type_table(values):
    """Mean change P1 - P0 by driver type (waiting, completion, utility before and after the penalty)."""
    lines = ["| Demand | Type | Waiting | Fully served | Utility before penalty | Utility after penalty |",
             "|---|---|---|---|---|---|"]
    for demand in config.DEMANDS:
        for driver_type in config.TYPE_WEIGHTS:
            k = f"o.{demand}.{driver_type}."
            cells = []
            for metric in ["avg_waiting", "share_fully_served", "avg_utility_before_penalty",
                           "avg_utility_after_penalty"]:
                key = k + metric
                cells.append(f"{values[key + '.d']} ({values[key + '.min']} to {values[key + '.max']})")
            lines.append(f"| {demand} | {driver_type.title()} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def winners_table(values, demand="medium"):
    """Driver vs itself at one demand level: utility change and share of drivers who gain, per type and rule."""
    lines = ["| Rule | Urgent: change | Urgent: gain | Flexible: change | Flexible: gain |", "|---|---|---|---|---|"]
    for rule in config.RULES + ["all"]:
        u, f = f"w.{demand}.urgent.{rule}", f"w.{demand}.flexible.{rule}"
        lines.append(f"| {rule.replace('_', ' ')} | {values[u + '.util']} | {values[u + '.gain']} | "
                     f"{values[f + '.util']} | {values[f + '.gain']} |")
    return "\n".join(lines)


def appendix_c():
    """The game-theory calculations file, renumbered as Appendix C of the report."""
    text = (REPORT / "appendix_calculations.md").read_text(encoding="utf-8")
    text = text.replace("# Appendix B: Calculations", "## Appendix C: The game theory by hand", 1)
    lines = []
    for line in text.replace("## B.", "### C.").split("\n"):
        if line.startswith("### C.") and "; Fig" in line:
            line = line[:line.index("; Fig")] + ")"          # headings name the section only (figures are in A)
        lines.append(line)
    return "\n".join(lines)


def fill(template, values):
    """Replace every {{key}}; stop with an error if a key has no saved value."""
    for key in re.findall(r"\{\{([^}]+)\}\}", template):
        template = template.replace("{{" + key + "}}", values[key])      # KeyError = a number with no source
    return template


def main():
    """Read results/, fill the template and write docs/report/report.md."""
    values = {}
    overview_values("comparison_overview.csv", "o", values)
    overview_values("limit_check_overview.csv", "lim", values)
    winner_values(values)
    game_values(values)
    values["table.main"], values["table.types"] = main_table(values), type_table(values)
    values["table.winners"] = winners_table(values)
    toy_examples.main()                                  # the hand-worked mini-case scenarios (real simulator)
    worked_tables.add_values(values)
    values["file.appendix_calculations"] = appendix_c()
    template = (REPORT / "report_template.md").read_text(encoding="utf-8")
    report = fill(fill(template, values), values)        # twice: the included appendix has placeholders too
    (REPORT / "report.md").write_text(report, encoding="utf-8")
    print(f"saved -> docs/report/report.md ({len(values)} saved values available)")


if __name__ == "__main__":
    main()
