"""Page 1: Home: research question, headline numbers, how it works, project map, key findings."""

import plotly.graph_objects as go
import streamlit as st

import loaders
import theme
from theme import MEANING

HEADLINE = ["avg_waiting", "share_fully_served", "total_energy_kwh", "total_idle_slots"]
STEPS = [
    ("01", "Arrive", "Join the queue. Free chargers go to the earliest arrival, then the lowest driver ID."),
    ("02", "Charge", "Up to 3 kWh per half-hour slot until the request is met or the driver must leave."),
    ("03", "Release / Hold", "After a full charge: Release, Hold 1 or Hold 2. Under P1 each idle slot costs 2 points."),
    ("04", "Utility", "v × kWh − w × waiting + h × idle − F × idle. Unserved drivers still pay for waiting."),
]
MAP = [
    ("views/simulator.py", "Simulator Explorer", "One run: charger timeline, queue, every visit"),
    ("views/comparison.py", "Policy Comparison", "P0 vs P1 on matched seeds, winners and losers"),
    ("views/limit_check.py", "Limit Check", "Everyone on fixed Hold: the fee changes nothing"),
    ("views/forms_trees.py", "Strategic Forms & Trees", "3A normal/extensive form, 3B memory, 3C mixed"),
    ("views/repeated.py", "Repeated Games", "4A finite and infinite, grim trigger, δ ≥ 0.4"),
    ("views/bayesian.py", "Bayesian Game", "4B types, beliefs, Bayesian Nash equilibrium"),
    ("views/evolution.py", "Evolutionary Dynamics", "5A the share of C with and without a fee"),
    ("views/verification.py", "Verification Center", "Every check, the mini case, golden values"),
    ("views/data_settings.py", "Data & Settings", "Input files, hashes, constants, downloads"),
]


def headline_cards(overview):
    """Four KPI cards: medium demand, mean of 5 seeds, P0 → P1."""
    cards = []
    for metric in HEADLINE:
        r = loaders.overview_row(overview, "medium", "overall." + metric)
        label, unit = loaders.METRIC_LABELS[metric]
        words = loaders.change_words(metric, r["mean_delta"], unit) + f" · {r['seeds_p1_better']}/5 seeds"
        cards.append(theme.compare_card(label, loaders.fmt(metric, r["mean_p0"]), loaders.fmt(metric, r["mean_p1"]),
                                        words, loaders.is_good(metric, r["mean_delta"])))
    theme.kpi_row(cards)


def steps_strip():
    """Arrive → Charge → Release/Hold → Utility as four cards."""
    parts = []
    for num, name, text in STEPS:
        parts.append(f'<div class="step"><div class="name">{int(num)}. {name}</div><p>{text}</p></div>')
    theme.html('<div class="steps">' + "".join(parts) + "</div>")


def project_map():
    """Links to every page, three per row."""
    columns = st.columns(3)
    for i, (path, title, text) in enumerate(MAP):
        with columns[i % 3]:
            with st.container(border=True):
                st.page_link(path, label=f"**{title}**")
                st.caption(text)


def sparkline(evo):
    """Small version of the evolutionary graph."""
    fig = go.Figure()
    for column, name in [("x_F0", "F = 0"), ("x_F2", "F = 2")]:
        color = MEANING["P0"] if column == "x_F0" else MEANING["P1"]
        fig.add_scatter(x=evo["step"], y=evo[column], name=name, line={"color": color, "width": 2.5},
                        hovertemplate=name + ": step %{x}, x = %{y:.3f}<extra></extra>")
    fig.update_layout(height=230, margin={"l": 40, "r": 10, "t": 40, "b": 30}, title="Share choosing C (release)",
                      legend={"orientation": "h", "y": -0.25}, yaxis={"range": [0, 1]})
    st.plotly_chart(fig, use_container_width=True)
    theme.what_it_shows("with a fee of 2 the share of releasers rises; with no fee it falls (5A).")


theme.hero("Fair Access to Shared EV Chargers",
           "Does an idle penalty reduce waiting, and how does it affect drivers with different needs? "
           "6 chargers · 40 drivers · 16 half-hour slots · P0 (no fee) vs P1 (2 points per idle slot).")

overview = loaders.read_csv("comparison_overview.csv")
theme.section_title("Headline: medium demand, mean of 5 matched seeds",
                    "P0 → P1. ▲/▼ shows the direction; the word says whether it helps drivers.")
if overview is None:
    loaders.missing("comparison_overview.csv")
else:
    headline_cards(overview)

theme.section_title("How it works", "The event order at every half-hour boundary, in four steps.")
steps_strip()

left, right = st.columns([3, 2])
with left:
    theme.section_title("Key findings", "Generated from the saved CSV files by experiments/findings.py.")
    findings = loaders.read_json("key_findings.json")
    if findings is None:
        loaders.missing("key_findings.json")
    else:
        items = "".join([f"<li>{text}</li>" for text in findings])
        theme.html(f'<div class="card"><ol style="margin:0;padding-left:20px">{items}</ol></div>')
with right:
    theme.section_title("Evolution in one glance")
    evo = loaders.read_csv("game_theory/evolutionary.csv")
    if evo is None:
        loaders.missing("evolutionary.csv")
    else:
        sparkline(evo)
    theme.info_box("Five synthetic seeds with programmed rules and assumed weights. They show how the model "
                   "responds, not how much waiting a real campus would save.", "warn", "Honest limit")

theme.section_title("Project map")
project_map()
