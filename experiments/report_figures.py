"""Three report figures drawn only from saved results (same dark palette as the dashboard).

Run: python -m experiments.report_figures
"""

import matplotlib
matplotlib.use("Agg")                     # draw to files, no window
import matplotlib.pyplot as plt

import config
from simulator import load_data as ld
from simulator import metrics

FIGURES = config.ROOT / "docs" / "report" / "figures"
P = config.PALETTE
BG, SURFACE, BORDER, MUTED, TEXT = P["white"], P["white"], P["tint25"], P["strong"], P["text"]
COLORS = config.MEANING


def style(ax, title, x_label, y_label):
    """Plain light look for one panel (white, thin warm-grey frame and grid)."""
    ax.set_facecolor(SURFACE)
    ax.set_title(title, color=P["heading"], fontsize=11, fontweight="bold")
    ax.set_xlabel(x_label, color=TEXT)
    ax.set_ylabel(y_label, color=TEXT)
    ax.tick_params(colors=TEXT)
    ax.grid(color=P["tint10"])
    for side in ax.spines.values():
        side.set_color(BORDER)


def save(fig, name):
    """Write one PNG into docs/report/figures/."""
    fig.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / name, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def waiting_by_seed(paired):
    """Figure 1: average waiting P0 → P1 in each matched seed, one panel per demand level."""
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.4), facecolor=BG)
    for ax, demand in zip(axes, config.DEMANDS):
        rows = [r for r in paired if r["demand"] == demand and r["metric"] == "overall.avg_waiting"]
        for r in rows:
            y = int(r["seed"])
            ax.plot([float(r["p0"]), float(r["p1"])], [y, y], color=P["tint25"], linewidth=2.5, zorder=1)
            ax.scatter(float(r["p0"]), y, s=60, color=COLORS["P0"], edgecolors=P["strong"], zorder=2,
                       label="P0" if y == 0 else None)
            ax.scatter(float(r["p1"]), y, s=60, color=COLORS["P1"], zorder=2, label="P1" if y == 0 else None)
        style(ax, f"{demand} demand", "average waiting (slots)", "seed")
        ax.set_yticks(config.SEEDS)
    axes[0].legend(facecolor=BG, edgecolor=BORDER, labelcolor=TEXT)
    save(fig, "fig1_waiting_by_seed.png")


def utility_by_type(overview):
    """Figure 3: mean change in utility after penalty, Urgent vs Flexible, with the 5-seed range."""
    fig, ax = plt.subplots(figsize=(8, 3.6), facecolor=BG)
    for i, driver_type in enumerate(["urgent", "flexible"]):
        for j, demand in enumerate(config.DEMANDS):
            r = overview[(demand, f"{driver_type}.avg_utility_after_penalty")]
            mean, low, high = float(r["mean_delta"]), float(r["min_delta"]), float(r["max_delta"])
            x = j + (i - 0.5) * 0.36
            ax.bar(x, mean, width=0.34, color=COLORS[driver_type], edgecolor=P["strong"], linewidth=0.8,
                   label=driver_type.title() if j == 0 else None)
            ax.errorbar(x, mean, yerr=[[mean - low], [high - mean]], color=P["mid"], capsize=4, linewidth=1.2)
    ax.axhline(0, color=P["strong"], linewidth=1)
    ax.set_xticks(range(len(config.DEMANDS)))
    ax.set_xticklabels(config.DEMANDS)
    style(ax, "Change in utility after penalty (P1 − P0), mean and range of 5 seeds", "demand level",
          "points per visit")
    ax.legend(facecolor=BG, edgecolor=BORDER, labelcolor=TEXT)
    save(fig, "fig3_utility_by_type.png")


def timeline_panel(ax, visits, title):
    """One day of the six chargers: charging (mid brown) and idle hold (dark, hatched)."""
    for v in visits:
        if v["start"] is None:
            continue
        y = int(v["charger"][1:])
        end = v["finish"] if v["finish"] is not None else v["release"]
        ax.barh(y, end - v["start"], left=v["start"], color=COLORS["charging"], edgecolor=BG, height=0.7)
        if v["idle_slots"] > 0:                   # idle hold: dark with a hatch, so it never relies on colour alone
            ax.barh(y, v["idle_slots"], left=v["finish"], color=COLORS["idle"], edgecolor=P["tint45"],
                    hatch="///", height=0.7)
    ax.set_xlim(0, config.N_SLOTS)
    ax.set_yticks(range(1, config.N_CHARGERS + 1))
    ax.invert_yaxis()
    style(ax, title, "half-hour slot (0 = 08:00)", "charger")


def timelines(seed=0, demand="medium", day=1):
    """Figure 2: the same day under P0 and P1 (idle holds dark and hatched)."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), facecolor=BG)
    for ax, policy in zip(axes, config.POLICIES):
        visits = metrics.read_visits(metrics.run_folder(seed, demand, policy))
        today = [v for v in visits if v["day"] == day]
        idle = sum([v["idle_slots"] for v in today])
        timeline_panel(ax, today, f"{policy}: seed {seed}, {demand}, day {day} ({idle} idle slots)")
    save(fig, "fig2_timeline_p0_p1.png")


def main():
    """Draw the three figures from results/."""
    paired = ld.read_csv(config.RESULTS_DIR / "paired_comparison.csv")
    rows = ld.read_csv(config.RESULTS_DIR / "comparison_overview.csv")
    overview = {}
    for r in rows:
        overview[(r["demand"], r["metric"])] = r
    waiting_by_seed(paired)
    utility_by_type(overview)
    timelines()
    print("saved -> docs/report/figures/fig1..fig3")


if __name__ == "__main__":
    main()
