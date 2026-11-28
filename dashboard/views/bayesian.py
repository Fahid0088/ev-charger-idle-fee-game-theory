"""Page 7: Bayesian Game (4B): types, beliefs and the Bayesian Nash equilibrium check."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import loaders
import theme
from theme import COLORS, MEANING


def type_tree(bayes):
    """Nature draws each driver's type; the plan maps type → action."""
    p = bayes["prior_urgent"]
    plan = bayes["plan"]
    return f"""digraph G {{
bgcolor="transparent"; rankdir=TB; nodesep=0.6; ranksep=0.5;
node [fontname="Helvetica", fontsize=16, fontcolor="#1E0A04", color="#604030", style=filled, fillcolor="#FFFFFF"];
edge [color="#BEAAA2", fontcolor="#1E0A04", fontname="Helvetica", fontsize=15];
N [label="Nature", shape=circle, fillcolor="#F1ECEA"];
U [label="Urgent\\nv 3 · w 3 · h 1", shape=box, style="rounded,filled", fillcolor="#1E0A04", fontcolor="#FFFFFF"];
F [label="Flexible\\nv 2 · w 1 · h 2\\n+1 on own H", shape=box, style="rounded,filled", fillcolor="#BEAAA2"];
UC [label="plays {plan['urgent']}", shape=box, style="rounded,filled", color="#4E2D1C", penwidth=2];
FH [label="plays {plan['flexible']}", shape=box, style="rounded,filled", color="#4E2D1C", penwidth=2];
N -> U [label=" {p:.2f}"]; N -> F [label=" {1 - p:.2f}"];
U -> UC [color="#4E2D1C", penwidth=2.5]; F -> FH [color="#4E2D1C", penwidth=2.5];
}}"""


def payoff_bars(bayes):
    """Expected payoff of C and H for each type; the chosen action is outlined and starred."""
    fig = go.Figure()
    for action in ["C", "H"]:
        values, labels, edges = [], [], []
        for driver_type in ["urgent", "flexible"]:
            value = bayes["expected_payoffs"][driver_type][action]
            chosen = bayes["plan"][driver_type] == action
            values.append(value)
            labels.append(f"{value:.2f}" + ("  ★ chosen" if chosen else ""))
            edges.append(4 if chosen else 0)
        fig.add_bar(x=["Urgent", "Flexible"], y=values, name=f"play {action}", text=labels, textposition="outside",
                    marker={"color": MEANING[action], "line": {"color": COLORS["text"], "width": edges}},
                    hovertemplate=f"{action}: %{{y:.2f}} points<extra></extra>")
    fig.update_layout(barmode="group", yaxis={"range": [0, 2.6]}, legend={"orientation": "h", "y": 1.12, "x": 1,
                                                                         "xanchor": "right"})
    return theme.style_fig(fig, "Expected payoff against an opponent who follows the plan", "Own type",
                           "Expected payoff (points)", 380)


theme.hero("Bayesian Game", "4B: each driver knows only its own type. P(Urgent) = 0.30, fee F = 1.5 on own H, "
           "a Flexible driver gets +1 extra on its own H. Plan: Urgent → C, Flexible → H.", "Game theory · section 4B")
gt = loaders.read_json("game_theory/game_theory.json")
if gt is None:
    loaders.missing("game_theory.json")
    st.stop()
bayes = gt["4B_bayesian"]

verdict = theme.pass_badge(bayes["is_bayesian_nash"], "Bayesian Nash equilibrium confirmed ✓", "not an equilibrium")
theme.html(verdict + theme.badge(f"prior Urgent {bayes['prior_urgent']}") + theme.badge(f"fee {bayes['fee']}"))

left, right = st.columns(2)
with left:
    theme.section_title("Types and the plan")
    st.graphviz_chart(type_tree(bayes), use_container_width=True)
    theme.what_it_shows("Nature picks a type; each type follows its part of the plan (bold arrows).")
with right:
    theme.section_title("Is the plan a best response for every type?")
    st.plotly_chart(payoff_bars(bayes), use_container_width=True)
    theme.what_it_shows("for each type the starred bar is higher, so no type gains by switching alone.")

theme.section_title("Check for both players", "results/game_theory/game_theory.json → 4B_bayesian.checks")
st.table(pd.DataFrame(bayes["checks"]).astype(str).set_index("player"))
with st.expander("The full working"):
    for line in bayes["steps"]:
        st.markdown(f"- {line}")
theme.info_box(bayes["steps"][-1], "warn", "Margins and the prior")
