"""Page 4: Limit Check: every driver on fixed Hold, P0 vs P1, medium demand, 5 seeds."""

import plotly.graph_objects as go
import streamlit as st

import config
import loaders
import theme
from theme import MEANING

KPIS = ["avg_waiting", "share_fully_served", "total_idle_slots", "total_penalty", "avg_utility_after_penalty"]


def kpis(overview):
    """P0 → P1 cards: everything identical except the penalty and utility after it."""
    cards = []
    for metric in KPIS:
        r = loaders.overview_row(overview, config.LIMIT_CHECK_DEMAND, "overall." + metric)
        label, unit = loaders.METRIC_LABELS[metric]
        cards.append(theme.compare_card(label, loaders.fmt(metric, r["mean_p0"]), loaders.fmt(metric, r["mean_p1"]),
                                        loaders.change_words(metric, r["mean_delta"], unit),
                                        loaders.is_good(metric, r["mean_delta"])))
    theme.kpi_row(cards)


def seed_bars(paired, metric, title, unit):
    """P0 and P1 side by side in every seed for one metric."""
    rows = paired[paired["metric"] == "overall." + metric].sort_values("seed")
    fig = go.Figure()
    for policy in ["P0", "P1"]:
        fig.add_bar(x=[f"seed {s}" for s in rows["seed"]], y=rows[policy.lower()], name=policy,
                    marker={"color": MEANING[policy]}, hovertemplate=f"{policy}: %{{y}} {unit}<extra></extra>")
    fig.update_layout(barmode="group", legend={"orientation": "h", "y": 1.15, "x": 1, "xanchor": "right"})
    return theme.style_fig(fig, title, "Seed", unit, 320)


def fee_aware_contrast(main):
    """The same fee, but drivers who can respond: Fee aware idle slots in the main runs."""
    r = loaders.overview_row(main, config.LIMIT_CHECK_DEMAND, "fee_aware.total_idle_slots")
    h = loaders.overview_row(main, config.LIMIT_CHECK_DEMAND, "hold.total_idle_slots")
    theme.html('<div class="card-grid">' +
               theme.compare_card("Fee aware idle slots (main runs)", f"{r['mean_p0']:.1f}", f"{r['mean_p1']:.1f}",
                              loaders.change_words("total_idle_slots", r["mean_delta"], "slots", 1), True) +
               theme.compare_card("Fixed Hold idle slots (main runs)", f"{h['mean_p0']:.1f}", f"{h['mean_p1']:.1f}",
                              loaders.change_words("total_idle_slots", h["mean_delta"], "slots", 1), False) +
               "</div>")


theme.hero("Limit Check: everyone on fixed Hold", "Medium demand · every driver forced to the Hold rule · P0 and P1 "
           "on the same 5 seeds (10 extra runs).", "Simulation · limit check")
overview, paired = loaders.read_csv("limit_check_overview.csv"), loaders.read_csv("limit_check_comparison.csv")
main = loaders.read_csv("comparison_overview.csv")
if overview is None or paired is None or main is None:
    loaders.missing("The limit-check files")
    st.stop()

theme.section_title("Mean of 5 seeds, P0 → P1", "results/limit_check_overview.csv")
kpis(overview)
left, right = st.columns(2)
with left:
    st.plotly_chart(seed_bars(paired, "total_idle_slots", "Idle slots per run", "slots"), use_container_width=True)
    theme.what_it_shows("idle slots are exactly the same under P0 and P1 in every seed.")
with right:
    st.plotly_chart(seed_bars(paired, "avg_utility_after_penalty", "Utility after penalty", "points/visit"),
                    use_container_width=True)
    theme.what_it_shows("the only thing the fee changes: drivers pay it, so utility after penalty is lower.")

theme.info_box("A fixed Hold rule always takes the largest legal hold. It never looks at the fee, so the fee cannot "
               "change any choice. The queue, the waiting, the energy and the idle slots stay identical. The fee only "
               "moves points from drivers to nobody. A fee works only on drivers whose rule <i>responds</i> to it: "
               "the Fee aware rule chooses O to maximise (h − F)·O, and with F = 2 that is never positive.",
               "warn", "Why nothing changes")
theme.section_title("Compare: the same fee where drivers can respond", "Main runs, medium demand, mean of 5 seeds.")
fee_aware_contrast(main)
with st.expander("Every seed (results/limit_check_comparison.csv)"):
    st.dataframe(paired, use_container_width=True, hide_index=True)
