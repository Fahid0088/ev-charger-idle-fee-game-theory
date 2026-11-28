"""3A: the C/H game in normal form, as a sequential game, and with a hidden first move (brief p4).

C = release on time, H = hold one slot. The first payoff belongs to P1.
"""

import csv

import config

ACTIONS = ["C", "H"]


def load_table():
    """Read benchmark_game.csv and check it equals the brief's C/H table."""
    table = {}
    with open(config.STARTER_DIR / "benchmark_game.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            table[(row["p1_action"], row["p2_action"])] = (int(row["p1_payoff"]), int(row["p2_payoff"]))
    assert table == config.CH_TABLE, "benchmark_game.csv differs from the brief's table"
    return table


def payoff(table, player, own, other):
    """Payoff of `player` (1 or 2) when it plays `own` and the other player plays `other`."""
    if player == 1:
        return table[(own, other)][0]
    return table[(other, own)][1]


def best_responses(table, player):
    """Best response: for each action of the opponent, the action(s) that pay `player` the most."""
    answer = {}
    for other in ACTIONS:
        values = {own: payoff(table, player, own, other) for own in ACTIONS}
        top = max(values.values())
        answer[other] = [own for own in ACTIONS if values[own] == top]
    return answer


def pure_nash(table):
    """Pure Nash equilibrium: each action is a best response to the other one."""
    br1, br2 = best_responses(table, 1), best_responses(table, 2)
    found = []
    for a1 in ACTIONS:
        for a2 in ACTIONS:
            if a1 in br1[a2] and a2 in br2[a1]:
                found.append((a1, a2))
    return found


def best_joint(table):
    """The outcome with the largest total payoff (the best for the pair)."""
    best = None
    for cell in table:
        if best is None or sum(table[cell]) > sum(table[best]):
            best = cell
    return best, table[best], sum(table[best])


def backward_induction(table):
    """Backward induction: P2 moves last and sees P1's move, so solve P2 first, then P1."""
    steps = []
    p2_plan = {}
    for p1_move in ACTIONS:
        values = {a2: payoff(table, 2, a2, p1_move) for a2 in ACTIONS}
        p2_plan[p1_move] = max(ACTIONS, key=values.get)
        steps.append(f"After P1 plays {p1_move}, P2 compares C={values['C']} with H={values['H']} "
                     f"and picks {p2_plan[p1_move]}.")
    p1_values = {a1: payoff(table, 1, a1, p2_plan[a1]) for a1 in ACTIONS}
    p1_move = max(ACTIONS, key=p1_values.get)
    steps.append(f"P1 expects C -> {p1_values['C']} and H -> {p1_values['H']}, so P1 picks {p1_move}.")
    path = [p1_move, p2_plan[p1_move]]
    steps.append(f"Path {path[0]} -> {path[1]} with payoffs {table[tuple(path)]}.")
    return {"p1": p1_move, "p2_plan": p2_plan, "path": path, "payoffs": table[tuple(path)], "steps": steps}


def results():
    """Every 3A number plus explanation sentences."""
    table = load_table()
    nash = pure_nash(table)
    joint, joint_pay, joint_total = best_joint(table)
    seq = backward_induction(table)
    return {
        "table": {f"{a1}{a2}": list(table[(a1, a2)]) for (a1, a2) in table},
        "best_responses_p1": best_responses(table, 1),
        "best_responses_p2": best_responses(table, 2),
        "pure_nash": ["".join(cell) for cell in nash],
        "nash_payoffs": list(table[nash[0]]),
        "best_joint": "".join(joint), "best_joint_payoffs": list(joint_pay), "best_joint_total": joint_total,
        "sequential": seq,
        "imperfect_info_nash": ["".join(cell) for cell in nash],
        "steps": explanation(seq),
    }


def explanation(seq):
    """The 3A sentences: best responses, dilemma, backward induction, hidden move."""
    return [
        "Best responses: against C, H pays 6 > 4; against H, H pays 1 > 0. This holds for both players.",
        "So H strictly dominates C, and the only pure Nash equilibrium is (H,H) with payoffs (1,1).",
        "The best joint outcome is (C,C) with (4,4), total 8. Both would gain, but each is tempted to "
        "hold: this is a prisoner's dilemma.",
        *seq["steps"],
        "Complete strategies: P1 = H; P2 = (H after C, H after H). Seeing P1's move does not rescue cooperation.",
        "Hidden move: P2's two nodes form ONE information set, so P2 must pick the same action at both. "
        "P2 then has only 2 strategies (C or H), and the game is the normal form again: Nash (H,H).",
        "This is imperfect information (P2 cannot see P1's move) with perfect recall: each player moves "
        "only once, so nobody can forget an earlier move or observation of their own.",
    ]
