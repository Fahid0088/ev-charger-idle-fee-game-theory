"""4B: one small Bayesian game with private types Urgent / Flexible (brief p5).

The C/H table with teaching fee F = 1.5 on a player's own H, plus alpha = 1 on own H if Flexible.
Proposed plan: Urgent -> C, Flexible -> H.
"""

import csv

import config

PLAN = {"urgent": "C", "flexible": "H"}


def load_types():
    """{type: (probability, alpha)} from bayesian_types.csv, checked against the brief."""
    types = {}
    with open(config.STARTER_DIR / "bayesian_types.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            types[row["private_type"]] = (float(row["probability"]), float(row["extra_hold_payoff"]))
    assert types["urgent"] == (config.BAYES_URGENT_PROB, 0.0)
    assert types["flexible"][1] == config.BAYES_FLEXIBLE_BONUS
    return types


def payoff(player, own_type, own_action, other_action, types):
    """Own payoff: table value, minus the fee on own H, plus alpha on own H."""
    if player == 1:
        base = config.CH_TABLE[(own_action, other_action)][0]
    else:
        base = config.CH_TABLE[(other_action, own_action)][1]
    if own_action == "H":
        base = base - config.BAYES_FEE + types[own_type][1]
    return base


def expected(player, own_type, own_action, types):
    """Expected payoff against an opponent of unknown type who follows the plan (weights 0.30 / 0.70)."""
    total = 0.0
    for other_type, (prob, _) in types.items():
        total += prob * payoff(player, own_type, own_action, PLAN[other_type], types)
    return total


def working(own_type, own_action, types):
    """The calculation written out, e.g. '0.30 x 4 + 0.70 x 0 = 1.20'."""
    parts = []
    for other_type, (prob, _) in types.items():
        value = payoff(1, own_type, own_action, PLAN[other_type], types)
        shown = f"({value:g})" if value < 0 else f"{value:g}"
        parts.append(f"{prob:.2f} x {shown}")
    total = expected(1, own_type, own_action, types)
    return f"{own_type.title()} {own_action} = " + " + ".join(parts) + f" = {total:.2f}"


def results():
    """The four expected payoffs, the check for both players and both types, and the verdict."""
    types = load_types()
    table, checks = {}, []
    for player in [1, 2]:
        for own_type in types:
            value_c = expected(player, own_type, "C", types)
            value_h = expected(player, own_type, "H", types)
            best = "C" if value_c > value_h else "H"
            checks.append({"player": player, "type": own_type, "C": round(value_c, 4), "H": round(value_h, 4),
                           "plan": PLAN[own_type], "plan_is_best": best == PLAN[own_type],
                           "margin": round(abs(value_c - value_h), 4)})
            if player == 1:
                table[own_type] = {"C": round(value_c, 4), "H": round(value_h, 4)}
    is_bne = all([c["plan_is_best"] for c in checks])
    return {"prior_urgent": types["urgent"][0], "fee": config.BAYES_FEE, "plan": PLAN,
            "expected_payoffs": table, "checks": checks, "is_bayesian_nash": is_bne, "steps": explanation(types)}


def explanation(types):
    """The 4B working written out step by step."""
    steps = ["The opponent follows the plan, so it plays C with probability 0.30 (Urgent) and H with 0.70 (Flexible).",
             "Own H payoffs: Urgent 6-1.5 = 4.5 vs C and 1-1.5 = -0.5 vs H; Flexible adds 1: 5.5 and 0.5."]
    for own_type in types:
        for action in ["C", "H"]:
            steps.append(working(own_type, action, types))
    steps.append("Urgent: C (1.20) > H (1.00), so C is best. Flexible: H (2.00) > C (1.20), so H is best.")
    steps.append("The game is symmetric, so player 2 gives the same numbers. No type of either player gains by "
                 "changing its own choice alone: the plan IS a Bayesian Nash equilibrium.")
    steps.append("Margins of stability: Urgent 0.20, Flexible 0.80. The prior 0.30 is assumed, not the share of "
                 "urgent drivers in any generated sample.")
    return steps
