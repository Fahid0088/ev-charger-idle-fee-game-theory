"""3C: one mixed strategy vs behavioral strategies, with and without memory (brief p4).

P2 is fixed to L. P1 moves twice; the pair of P1 moves decides P1's payoff: LL=1, LR=8, RL=6, RR=2.
"""

import config
from core_gametheory.memory_tree import load_leaves

PAIRS = ["LL", "LR", "RL", "RR"]


def p1_payoffs():
    """P1 payoffs when P2 plays L, read from memory_tree.csv and checked against the brief."""
    leaves = load_leaves()
    found = {}
    for pair in PAIRS:
        found[pair] = leaves[pair[0] + "L" + pair[1]][0]
    assert found == config.MEMORY_P1_PAYOFFS, "memory_tree.csv differs from the brief's 3C numbers"
    return found


def mixed_lottery(p=0.5):
    """Mixed strategy: draw ONE complete plan before play ('always L' with p, 'always R' otherwise)."""
    return {"LL": p, "LR": 0.0, "RL": 0.0, "RR": 1 - p}


def fresh_draws(p=0.5):
    """Behavioral strategy without memory: an independent L-draw with probability p at each visit."""
    return {"LL": p * p, "LR": p * (1 - p), "RL": (1 - p) * p, "RR": (1 - p) * (1 - p)}


def recall_behavioral(p=0.5):
    """Behavioral strategy with perfect recall: randomise at the first visit, then repeat that move."""
    return {"LL": p, "LR": 0.0, "RL": 0.0, "RR": 1 - p}


def expected(dist, payoffs):
    """Expected payoff = sum of probability x payoff over the four action pairs."""
    total = 0.0
    for pair in PAIRS:
        total += dist[pair] * payoffs[pair]
    return total


def results():
    """Probabilities, totals and expected payoffs of the three ways to randomise."""
    pay = p1_payoffs()
    cases = {"mixed_lottery": mixed_lottery(), "fresh_draws_forgotten_stage": fresh_draws(),
             "recall_behavioral": recall_behavioral()}
    out = {"payoffs": pay, "cases": {}}
    for name, dist in cases.items():
        out["cases"][name] = {"probabilities": dist, "total_probability": sum(dist.values()),
                              "expected_payoff": expected(dist, pay)}
    out["fresh_draw_curve"] = [{"p": i / 100, "expected": round(expected(fresh_draws(i / 100), pay), 4)}
                               for i in range(101)]
    out["steps"] = [
        "Mixed lottery: 0.5 x LL(1) + 0.5 x RR(2) = 1.5. LR and RL can never happen: the plan is fixed before play.",
        "Fresh 50-50 draws at both visits: 0.25 x (1 + 8 + 6 + 2) = 17/4 = 4.25. LR and RL now happen too.",
        "With perfect recall: randomise 50-50 at the first visit, then repeat the remembered move. This gives "
        "LL 0.5 and RR 0.5, exactly the mixed lottery (Kuhn's theorem: with perfect recall the two kinds agree).",
        "Each distribution sums to 1.",
        "The forgotten-stage player cannot copy this: it cannot tell the first visit from the second and "
        "does not remember its earlier move, so 'repeat my first action' is not a rule it can follow. "
        "Its behavioral draws reach outcomes (LR, RL) that no mixed strategy over its plans can reach.",
    ]
    return out
