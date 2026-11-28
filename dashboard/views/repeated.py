"""Page 6: Repeated Games (4A): finite backward induction and the infinite grim-trigger threshold."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import loaders
import theme
from theme import COLORS, MEANING


def curve_figure(rep, delta):
    """Cooperate-forever vs deviate-now values over δ, threshold line and the cooperation zone."""
    curve = pd.DataFrame(rep["curve"])
    fig = go.Figure()
    fig.add_vrect(x0=rep["threshold"], x1=curve["delta"].max(), fillcolor=COLORS["surface_2"], line_width=0,
                  annotation_text="cooperation can be sustained", annotation_position="top left",
                  annotation_font_color=COLORS["muted"])
    fig.add_scatter(x=curve["delta"], y=curve["cooperate"], name="Cooperate forever  4/(1−δ)",
                    line={"color": MEANING["C"], "width": 2.5}, hovertemplate="δ %{x}: %{y:.3f}<extra></extra>")
    fig.add_scatter(x=curve["delta"], y=curve["deviate"], name="Deviate now  6 + δ/(1−δ)",
                    line={"color": MEANING["H"], "width": 3.5, "dash": "dash"},
                    hovertemplate="δ %{x}: %{y:.3f}<extra></extra>")
    fig.add_vline(x=rep["threshold"], line={"color": COLORS["primary"], "width": 2},
                  annotation_text=f"δ = {rep['threshold']}", annotation_position="bottom right",
                  annotation_font_color=COLORS["primary"])
    fig.add_vline(x=delta, line={"color": COLORS["text"], "width": 1, "dash": "dot"})
    fig.update_layout(yaxis={"range": [0, 30]}, legend={"orientation": "h", "y": -0.22})
    return theme.style_fig(fig, "Grim trigger: is cooperating worth more than deviating?", "Discount factor δ",
                           "Discounted total payoff (points)", 430)


def at_delta(rep, delta):
    """KPI cards for the chosen δ, read from the saved curve."""
    point = None
    for row in rep["curve"]:
        if abs(row["delta"] - delta) < 1e-9:
            point = row
    best = "cooperate" if point["cooperate"] >= point["deviate"] else "deviate"
    theme.kpi_row([theme.kpi_card("Cooperate forever", f"{point['cooperate']:.3f}", "points", None),
                   theme.kpi_card("Deviate now", f"{point['deviate']:.3f}", "points", None),
                   theme.kpi_card("Best choice at this δ", best, f"threshold δ = {rep['threshold']}",
                                  best == "cooperate")])


def comparison_table(rep, extension):
    """The two δ values asked for in the brief (plus the optional extension)."""
    table = pd.DataFrame(rep["comparisons"])
    columns = ["delta", "cooperate", "deviate", "better"]
    if extension:
        columns += ["cooperate_twice_then_deviate"]
    st.table(table[columns].astype(str).set_index("delta"))      # values exactly as saved


theme.hero("Repeated Games", "4A: the C/H game played 3 known rounds (finite) or forever with grim trigger (infinite).",
           "Game theory · section 4A")
gt = loaders.read_json("game_theory/game_theory.json")
if gt is None:
    loaders.missing("game_theory.json")
    st.stop()
rep = gt["4A_repeated"]

theme.section_title("Finite: 3 known rounds", "Backward induction from the last round.")
cards = ""
for i, outcome in enumerate(rep["finite_outcome"], 1):
    cards += theme.kpi_card(f"Round {i}", f"({outcome[0]}, {outcome[1]})", "1 point each", None)
theme.html('<div class="kpi-grid">' + cards + "</div>")
theme.info_box(" ".join(rep["steps"][:3]), "info", "Why (H, H) in every round")

theme.section_title("Infinite: grim trigger", "Start with C; after any H, play H forever.")
delta = st.slider("Discount factor δ", 0.0, 0.99, 0.5, 0.01)
at_delta(rep, delta)
st.plotly_chart(curve_figure(rep, delta), use_container_width=True)
theme.what_it_shows("the solid cooperate line is above the dashed deviate line only to the right of δ = 0.4 "
                    "(shaded); the dotted line is your δ.")

left, right = st.columns(2)
with left:
    theme.section_title("The two δ values from the brief")
    extension = st.toggle("Show the optional extension (cooperate twice, then deviate)")
    comparison_table(rep, extension)
with right:
    theme.section_title("The algebra")
    theme.html('<div class="card"><ol style="margin:0;padding-left:20px">' +
               "".join([f"<li>{s}</li>" for s in rep["steps"][3:8]]) + "</ol></div>")
punish = theme.pass_badge(rep["punishment_best_response"], "credible ✓", "not credible")
theme.info_box(rep["steps"][10] + " " + punish, "good", "Punishment check")
theme.info_box(rep["steps"][-1], "warn", "Limit")
