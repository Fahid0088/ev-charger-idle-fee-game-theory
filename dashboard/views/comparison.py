"""Page 3: Policy Comparison P0 vs P1: matched seeds, mean change with ranges, winners and losers."""

import streamlit as st

import charts
import config
import loaders
import theme

TYPE_METRICS = ["avg_waiting", "share_fully_served", "avg_utility_before_penalty", "avg_utility_after_penalty"]


def choose_demand():
    """Demand selector (medium by default)."""
    demand = st.segmented_control("Demand level", config.DEMANDS, default="medium")
    return demand or "medium"


def paired_charts(paired, demand):
    """Dumbbells for waiting and completion, one line per seed."""
    left, right = st.columns(2)
    for column, metric in [(left, "overall.avg_waiting"), (right, "overall.share_fully_served")]:
        pairs = paired[(paired["demand"] == demand) & (paired["metric"] == metric)].sort_values("seed")
        with column:
            st.plotly_chart(charts.dumbbell(pairs, metric), use_container_width=True)
    theme.what_it_shows("the same five input sets under both policies. Every seed moves the same way, so the change "
                        "is not luck of one seed.")


def overall_table(overview, demand):
    """The saved overview rows for the chosen demand (mean, change, range, seeds better)."""
    rows = overview[(overview["demand"] == demand) & overview["metric"].str.startswith("overall.")].copy()
    rows["metric"] = rows["metric"].str.replace("overall.", "", regex=False)
    st.table(rows.drop(columns=["demand"]).set_index("metric"))


def winner_cards(winners, demand):
    """Card grid: mean utility change (after penalty) per type and rule, driver compared with itself."""
    rows = winners[(winners["demand"] == demand)].sort_values(["type", "rule"])
    cards = []
    for r in rows.to_dict("records"):
        delta = r["mean_delta_utility_after"]
        arrow = "▲ gains" if delta > 0 else "▼ loses"
        kind = "good" if delta > 0 else "bad"
        cards.append(f'<div class="card"><div>{theme.badge(r["type"], r["type"])}{theme.badge(r["rule"])}</div>'
                     f'<div class="big">{delta:+.3f}</div><p>points per visit · waiting {r["mean_delta_waiting"]:+.3f} '
                     f'slots</p><div class="chip {kind}" style="margin-top:8px">{arrow} · {r["share_gain"]:.0%} of '
                     f'{int(r["n_driver_seeds"])} driver-seeds gain</div></div>')
    theme.html('<div class="card-grid">' + "".join(cards) + "</div>")


def fee_does_not_help(overview, demand):
    """Honest callout built from the saved numbers."""
    util = loaders.overview_row(overview, demand, "overall.avg_utility_after_penalty")
    hold = loaders.overview_row(overview, demand, "hold.total_idle_slots")
    text = (f"<b>Fixed Hold drivers:</b> idle slots {hold['mean_p0']:.1f} → {hold['mean_p1']:.1f}. The rule ignores "
            f"the fee, so they keep holding and pay. <br><b>Overall utility after penalty at {demand} demand:</b> "
            f"{util['mean_p0']:.3f} → {util['mean_p1']:.3f} "
            f"({loaders.change_words('avg_utility_after_penalty', util['mean_delta'], 'points')}). "
            "<br><b>Low demand:</b> little queueing, so the waiting saved is worth less than the holding comfort lost "
            "plus the penalties. <br><b>Penalty points are not given back</b> to drivers in this model "
            "(assumption A14).")
    theme.info_box(text, "warn", "When the fee does not help")


theme.hero("Policy Comparison: P0 vs P1", "Matched seeds first (P1 − P0 inside each seed), then the mean change "
           "and its range across the 5 seeds.", "Simulation · fair experiment")
overview, paired = loaders.read_csv("comparison_overview.csv"), loaders.read_csv("paired_comparison.csv")
winners = loaders.read_csv("winners_losers.csv")
if overview is None or paired is None or winners is None:
    loaders.missing("The comparison files")
    st.stop()

demand = choose_demand()
theme.section_title("1. Matched seeds", "Each line joins P0 and P1 for one seed.")
paired_charts(paired, demand)

theme.section_title("2. Mean change across 5 seeds", "Bar = mean change; whisker = smallest to largest change.")
st.plotly_chart(charts.delta_bars(overview, demand), use_container_width=True)
theme.what_it_shows("every overall metric on one scale (% of the P0 mean). The label says if the change helps "
                    "drivers. The penalty is left out because it is 0 under P0.")
with st.expander("The saved numbers (results/comparison_overview.csv)"):
    overall_table(overview, demand)

theme.section_title("3. By driver type", "Urgent (w = 3, h = 1) vs Flexible (w = 1, h = 2).")
st.plotly_chart(charts.type_delta_bars(overview, demand, TYPE_METRICS), use_container_width=True)
theme.what_it_shows("the change P1 − P0 for each type: waiting in slots, completion as a share, utility in points per "
                    "visit (before and after the penalty, separately).")

theme.section_title("4. Who gains, who loses", "Each driver compared with itself (P1 − P0), utility after penalty.")
winner_cards(winners, demand)
fee_does_not_help(overview, demand)

theme.section_title("5. All demand levels")
st.plotly_chart(charts.heatmap(overview), use_container_width=True)
theme.what_it_shows("the mean change for every demand × metric. Shade = size of the change; the sign and the word "
                    "say whether that is better or worse for drivers.")
