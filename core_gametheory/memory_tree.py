"""3B: P1 -> P2 -> P1 tree from memory_tree.csv under three memory settings (brief p4).

A node is named by its history: "" = P1 root, "L"/"R" = P2 nodes, "LL", "LR", "RL", "RR" = P1's later nodes
(P1's first move, then P2's move). Every menu is L/R.
"""

import csv

import config

MOVES = ["L", "R"]
P1_LATER = ["LL", "LR", "RL", "RR"]

# Information sets of P1 in each setting (P2 always sees P1's first move, so P2's nodes stay separate)
SETTINGS = {
    "full_information": [[""], ["LL"], ["LR"], ["RL"], ["RR"]],
    "forget_own_first_action": [[""], ["LL", "RL"], ["LR", "RR"]],
    "forget_the_stage": [["", "LL", "LR", "RL", "RR"]],
}
WHAT_P1_KNOWS = {
    "full_information": "P1 knows everything: at its second move it remembers its own first move and sees P2's move.",
    "forget_own_first_action": "P1 knows it is at its second move and sees P2's action, but has forgotten its own "
                               "first move: after P2 plays L it cannot tell (L,L) from (R,L).",
    "forget_the_stage": "P1 has no clock, counter, memory of earlier choices or view of P2's action: it cannot even "
                        "tell its first move from its second, so it must use one rule at all five nodes.",
}


def load_leaves():
    """{(p1_first, p2_action, p1_second): (p1_payoff, p2_payoff)} from memory_tree.csv."""
    leaves = {}
    with open(config.STARTER_DIR / "memory_tree.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = row["p1_first"] + row["p2_action"] + row["p1_second"]
            leaves[key] = (int(row["p1_payoff"]), int(row["p2_payoff"]))
    assert len(leaves) == 8, "memory_tree.csv must have all eight leaves"
    return leaves


def player_at(node):
    """Who moves at a node: P1 at the root and at depth 2, P2 at depth 1."""
    return "P2" if len(node) == 1 else "P1"


def solve_full_information(leaves):
    """Backward induction: P1's last move, then P2, then P1's first move (each step explained)."""
    steps, choice, value = [], {}, {}
    for node in P1_LATER:                                    # 1) P1's final decisions
        pay_l, pay_r = leaves[node + "L"], leaves[node + "R"]
        choice[node] = "L" if pay_l[0] >= pay_r[0] else "R"
        value[node] = leaves[node + choice[node]]
        steps.append(f"P1 at {node}: L gives {pay_l[0]}, R gives {pay_r[0]} -> {choice[node]} {value[node]}")
    for node in MOVES:                                       # 2) P2 sees P1's first move
        pay_l, pay_r = value[node + "L"], value[node + "R"]
        choice[node] = "L" if pay_l[1] >= pay_r[1] else "R"
        value[node] = value[node + choice[node]]
        steps.append(f"P2 after {node}: L gives P2 {pay_l[1]}, R gives {pay_r[1]} -> {choice[node]} {value[node]}")
    pay_l, pay_r = value["L"], value["R"]                    # 3) P1 at the root
    choice[""] = "L" if pay_l[0] >= pay_r[0] else "R"
    value[""] = value[choice[""]]
    steps.append(f"P1 at the root: L gives {pay_l[0]}, R gives {pay_r[0]} -> {choice['']}")
    first = choice[""]
    path = [first, choice[first], choice[first + choice[first]]]
    steps.append(f"Solution path {'-'.join(path)} with payoffs {value['']}")
    return {"choices": choice, "path": path, "payoffs": list(value[""]), "steps": steps}


def check_info_sets(info_sets):
    """Every node in an information set has the same player and the same menu (L/R)."""
    for group in info_sets:
        players = {player_at(node) for node in group}
        if len(players) != 1:
            return False
    return True                                              # every menu is L/R in this tree


def own_past_moves(node):
    """P1's own earlier moves at a P1 node (its experience): '' at the root, the first letter later."""
    return node[:1]


def has_perfect_recall(info_sets):
    """Perfect recall: nodes P1 cannot tell apart must share P1's own past moves and what it saw."""
    for group in info_sets:
        if len({own_past_moves(node) for node in group}) > 1 or len({len(n) for n in group}) > 1:
            return False
    return True


def results():
    """Full-information solution plus, for each setting, info sets, validity, recall and 'what P1 knows'."""
    leaves = load_leaves()
    settings = {}
    for name, info_sets in SETTINGS.items():
        settings[name] = {
            "info_sets": info_sets, "valid": check_info_sets(info_sets),
            "perfect_recall": has_perfect_recall(info_sets), "what_p1_knows": WHAT_P1_KNOWS[name],
        }
    return {
        "leaves": {key: list(value) for key, value in leaves.items()},
        "full_information": solve_full_information(leaves),
        "settings": settings,
        "steps": [
            "Shared information-set nodes are never solved as separate choices: P1 must pick ONE action for "
            "the whole set. A full equilibrium for the memory-loss versions is not required by the brief.",
            "Forget own first action breaks perfect recall: (L,L) and (R,L) differ in P1's own earlier move.",
            "Forget the stage is stronger: the root and the later nodes are joined, so P1 cannot even count its moves.",
        ],
    }
