"""Page 8: Evolutionary Dynamics (5A): the share choosing C over 30 updates, F = 0 vs F = 2."""

import plotly.graph_objects as go
import streamlit as st

import loaders
import theme
from core_gametheory import evolutionary
from theme import COLORS, MEANING

LINES = [("x_F0", 0, "F = 0 (no fee)", MEANING["P0"]), ("x_F2", 2, "F = 2", MEANING["P1"])]


def evo_figure(evo, step):
    """THE required graph: two lines over 31 points, the start marked, x inside [0, 1]."""
    fig = go.Figure()
    for column, fee, name, color in LINES:
        fig.add_scatter(x=evo["step"], y=evo[column], name=name, mode="lines+markers",
                        line={"color": color, "width": 3}, marker={"size": 6},
                        hovertemplate=name + ": update %{x}, x = %{y:.6f}<extra></extra>")
        fig.add_annotation(x=evo["step"].iloc[-1], y=evo[column].iloc[-1], text=f"{name}: {evo[column].iloc[-1]:.4f}",
                           showarrow=False, xanchor="right", yshift=16 if fee else -16, font={"color": color})
    fig.add_scatter(x=[0], y=[evo["x_F0"].iloc[0]], mode="markers", name="start x = 0.5",
                    marker={"size": 14, "color": COLORS["mid"], "symbol": "diamond"})
    fig.add_vline(x=step, line={"color": COLORS["text"], "width": 1, "dash": "dot"})
    fig.update_layout(yaxis={"range": [0, 1]}, legend={"orientation": "h", "y": -0.2})
    return theme.style_fig(fig, "Share of drivers choosing C (release) after each update", "Update number",
                           "Share choosing C, x", 460)


def step_cards(evo, step):
    """fC, fH and x at the chosen step for both fees (fitness from core_gametheory.evolutionary)."""
    cards = []
    for column, fee, name, color in LINES:
        x = evo[column].iloc[step]
        f_c, f_h = evolutionary.fitness(x, fee)
        trend = "C spreads" if f_c > f_h else "H spreads"
        cards.append(theme.kpi_card(f"{name} · update {step}", f"x = {x:.4f}",
                                    f"fC {f_c:.3f} · fH {f_h:.3f} · {trend}", f_c > f_h))
    theme.kpi_row(cards)


theme.hero("Evolutionary Dynamics", "5A: drivers copy better-paid behaviour. fC = 4x, fH = (6 − F)x + (1 − F)(1 − x), "
           "x_next = x + 0.05·x(1 − x)(fC − fH). Start x = 0.5, 30 updates.", "Game theory · section 5A")
evo, gt = loaders.read_csv("game_theory/evolutionary.csv"), loaders.read_json("game_theory/game_theory.json")
if evo is None or gt is None:
    loaders.missing("evolutionary.csv / game_theory.json")
    st.stop()
info = gt["5A_evolutionary"]

step = st.slider("Update number", 0, len(evo) - 1, 0)
step_cards(evo, step)
st.plotly_chart(evo_figure(evo, step), use_container_width=True)
theme.what_it_shows("with no fee, holding pays more and C shrinks; with F = 2, releasing pays more and C grows. "
                    "Both lines stay between 0 and 1.")

left, right = st.columns(2)
with left:
    first = info["first_step_no_fee"]
    ok = theme.pass_badge(abs(first["x_next"] - 0.48125) < 1e-12, "matches the brief ✓", "mismatch")
    theme.section_title("First step by hand (F = 0)")
    theme.kpi_row([theme.kpi_card("fC", f"{first['fC']:g}", "4 × 0.5", None),
                   theme.kpi_card("fH", f"{first['fH']:g}", "6 × 0.5 + 1 × 0.5", None),
                   theme.kpi_card("x after 1 update", f"{first['x_next']:g}", "0.5 + 0.05·0.25·(2 − 3.5)", None)])
    theme.html(ok + theme.badge(f"in bounds: {info['in_bounds']}"))
with right:
    theme.section_title("Why the lines split")
    for line in info["steps"][1:4]:
        st.markdown(f"- {line}")
theme.info_box(info["steps"][-1] + " The graph uses the common C/H table, not the private driver types.",
               "warn", "Disclaimer")
