"""Page 5: Strategic Forms & Trees: 3A normal/sequential/imperfect info, 3B memory tree, 3C mixed vs behavioral."""

import plotly.graph_objects as go
import streamlit as st

import loaders
import theme
from theme import COLORS

ACTIONS = ["C", "H"]
SETTING_NAMES = {"full_information": "Full information", "forget_own_first_action": "Forgets own first action",
                 "forget_the_stage": "Forgets the stage"}
CASE_NAMES = {"mixed_lottery": "Mixed lottery", "fresh_draws_forgotten_stage": "Fresh 50-50 draws (forgotten stage)",
              "recall_behavioral": "Perfect-recall behavioral"}


def cell(game, a, b):
    """One matrix cell: payoffs, ★ on best responses, Nash / best-joint tags."""
    p1, p2 = game["table"][a + b]
    star1 = ' <span class="star">★</span>' if a in game["best_responses_p1"][b] else ""
    star2 = ' <span class="star">★</span>' if b in game["best_responses_p2"][a] else ""
    classes, tag = "", ""
    if a + b in game["pure_nash"]:
        classes, tag = "nash", "Nash equilibrium"
    elif a + b == game["best_joint"]:
        classes, tag = "joint", "best joint outcome"
    return f'<td class="{classes}">({p1}{star1}, {p2}{star2})<span class="tag">{tag}</span></td>'


def matrix(game):
    """The 2×2 C/H payoff table as styled HTML (rows = P1, columns = P2)."""
    rows = ""
    for a in ACTIONS:
        rows += f"<tr><th>P1 {a}</th>" + cell(game, a, "C") + cell(game, a, "H") + "</tr>"
    theme.html(f'<table class="matrix"><tr><th></th><th>P2 C</th><th>P2 H</th></tr>{rows}</table>')


def steps_card(steps):
    """A numbered list of solution steps inside a card."""
    items = "".join([f"<li>{s}</li>" for s in steps])
    theme.html(f'<div class="card"><ol style="margin:0;padding-left:20px">{items}</ol></div>')


def normal_form(game):
    """Tab 1: the matrix, best responses and the prisoner's dilemma."""
    left, right = st.columns([3, 2])
    with left:
        matrix(game)
        theme.what_it_shows("first payoff = P1, second = P2. ★ = a best response to the other's action; "
                            "the bold, shaded cell = the pure Nash equilibrium; "
                            "the dashed cell = the best joint outcome.")
    with right:
        theme.kpi_row([theme.kpi_card("Pure Nash", "(H, H)", f"payoffs {tuple(game['nash_payoffs'])}", None),
                       theme.kpi_card("Best joint", "(C, C)", f"payoffs {tuple(game['best_joint_payoffs'])}", None)])
        theme.info_box("H strictly dominates C for both players, yet (C,C) gives both more than (H,H). Each driver is "
                       "tempted to hold: a prisoner's dilemma.", "good", "Prisoner's dilemma")
    steps_card(game["steps"][:3])


def tree_tab(dot, steps, caption):
    """A tree (DOT from game_theory.json) next to its explanation."""
    left, right = st.columns([3, 2])
    with left:
        st.graphviz_chart(dot, use_container_width=True)
        theme.what_it_shows(caption)
    with right:
        steps_card(steps)


def memory_tree(memory, trees):
    """Tab 4: the three memory settings of the P1 → P2 → P1 tree."""
    setting = st.radio("Setting", list(SETTING_NAMES), format_func=SETTING_NAMES.get, horizontal=True)
    info = memory["settings"][setting]
    recall = theme.pass_badge(info["perfect_recall"], "perfect recall", "imperfect recall")
    n_sets = len(info["info_sets"])
    theme.html(recall + theme.badge(f"{n_sets} information set{'s' if n_sets > 1 else ''} for P1"))
    left, right = st.columns([3, 2])
    with left:
        st.graphviz_chart(trees["memory_" + setting], use_container_width=True)
        theme.what_it_shows("nodes joined by dashed lines = nodes P1 cannot tell apart; P1 must use one action "
                            "for all nodes of one information set.")
    with right:
        theme.info_box(info["what_p1_knows"], "info", "What P1 knows")
        if setting == "full_information":
            steps_card(memory["full_information"]["steps"])
        else:
            steps_card(memory["steps"])


def mixed_behavioral(mixed):
    """Tab 5: probability bars for the three cases and their expected payoffs."""
    fig = go.Figure()
    colors = [COLORS["accent_2"], COLORS["heading"], COLORS["mid"]]
    cards = []
    for color, (case, values) in zip(colors, mixed["cases"].items()):
        probs = values["probabilities"]
        fig.add_bar(x=list(probs), y=list(probs.values()), name=CASE_NAMES[case], marker={"color": color},
                    text=[f"{p:.2f}" for p in probs.values()], textposition="outside")
        cards.append(theme.kpi_card(CASE_NAMES[case], f"{values['expected_payoff']:.2f}",
                                    f"Σ probabilities = {values['total_probability']:.0f}", None))
    fig.update_layout(barmode="group", legend={"orientation": "h", "y": -0.2}, yaxis={"range": [0, 0.65]})
    theme.kpi_row(cards)
    st.plotly_chart(theme.style_fig(fig, "Probability of each pair of P1 moves (P2 fixed to L)", "P1's two moves",
                                    "Probability", 360), use_container_width=True)
    theme.what_it_shows(f"payoffs LL = {mixed['payoffs']['LL']}, LR = {mixed['payoffs']['LR']}, "
                        f"RL = {mixed['payoffs']['RL']}, RR = {mixed['payoffs']['RR']}. "
                        "Only fresh draws reach LR and RL.")
    steps_card(mixed["steps"])


theme.hero("Strategic Forms & Trees", "3A the C/H game in normal and extensive form · "
           "3B memory and information sets · "
           "3C mixed vs behavioral strategies.", "Game theory · sections 3A–3C")
gt = loaders.read_json("game_theory/game_theory.json")
if gt is None:
    loaders.missing("game_theory.json")
    st.stop()

game, trees = gt["3A_normal_extensive"], gt["trees_dot"]
tabs = st.tabs(["Normal form", "Sequential", "Imperfect info", "Memory tree", "Mixed vs Behavioral"])
with tabs[0]:
    normal_form(game)
with tabs[1]:
    tree_tab(trees["ch_sequential"], game["sequential"]["steps"] + [game["steps"][7]],
             "P1 moves first, P2 sees it. Bold edges = the backward-induction choices; the path is H → H.")
with tabs[2]:
    tree_tab(trees["ch_imperfect_info"], game["steps"][8:],
             "the dashed line joins P2's two nodes into ONE information set: P2 cannot see P1's move, "
             "so it is the normal form again.")
with tabs[3]:
    memory_tree(gt["3B_memory_tree"], trees)
with tabs[4]:
    mixed_behavioral(gt["3C_mixed_behavioral"])
