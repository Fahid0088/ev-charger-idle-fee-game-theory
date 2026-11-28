"""4A: the no-penalty C/H game repeated 3 times and forever, with grim trigger (brief p5)."""

import config

TABLE = config.CH_TABLE
REWARD = TABLE[("C", "C")][0]       # 4: both cooperate
TEMPTATION = TABLE[("H", "C")][0]   # 6: I hold while the other releases
PUNISHMENT = TABLE[("H", "H")][0]   # 1: both hold
SUCKER = TABLE[("C", "H")][0]       # 0: I release while the other holds


# Explanation sentences for the report and the dashboard
STEPS = [
    "Finite, 3 known rounds: round 3 is a one-shot prisoner's dilemma, so both play H.",
    "Round 3 is fixed whatever happens, so round 2 is also one-shot -> H; the same for round 1.",
    "Outcome (H,H) in all three rounds: 1 + 1 + 1 = 3 each (or 1 + d + d^2 with discounting).",
    "Infinite, grim trigger: start with C, keep C while every past outcome was CC, after any H play H forever.",
    "d is the weight on a payoff one round later (0 <= d < 1): tomorrow's 4 is worth 4d today.",
    "Cooperate forever: 4 + 4d + 4d^2 + ... = 4/(1-d).  Deviate now: 6 + d + d^2 + ... = 6 + d/(1-d).",
    "Cooperate iff 4/(1-d) >= 6 + d/(1-d). Multiply by (1-d) > 0: 4 >= 6(1-d) + d = 6 - 5d.",
    "So 5d >= 2, i.e. d >= 2/5 = 0.4.",
    "d = 0.2: 4/0.8 = 5.0 < 6 + 0.2/0.8 = 6.25 -> deviating pays; cooperation fails.",
    "d = 0.5: 4/0.5 = 8.0 > 6 + 0.5/0.5 = 7.0 -> cooperation is sustained.",
    "Punishment check: if the other plays H forever, H gives 1 > 0 from C, so H is a best response "
    "and the threat is credible.",
    "Extension (cooperate twice, then deviate): 4 + 4d + 6d^2 + d^3/(1-d) = 5.05 at d=0.2 (> 5.0) and "
    "7.75 at d=0.5 (< 8.0), the same threshold logic.",
    "The 60-day queue test is finite and its drivers follow fixed rules, so it does not prove the "
    "infinite-game result.",
]


def finite_sum(r, rounds, delta):
    """Constant payoff r over T rounds: r(1 - d^T)/(1 - d), or T*r when d = 1."""
    if delta == 1:
        return rounds * r
    return r * (1 - delta ** rounds) / (1 - delta)


def infinite_sum(r, delta):
    """Constant payoff r forever (0 <= d < 1): r/(1 - d)."""
    return r / (1 - delta)


def cooperate_value(delta):
    """Grim trigger, nobody deviates: 4 + 4d + 4d^2 + ... = 4/(1 - d)."""
    return infinite_sum(REWARD, delta)


def deviate_value(delta):
    """Deviate now: 6 today, then punishment 1 forever: 6 + d/(1 - d)."""
    return TEMPTATION + delta * infinite_sum(PUNISHMENT, delta)


def threshold():
    """Smallest d with 4/(1-d) >= 6 + d/(1-d), i.e. d >= (6-4)/(6-1) = 0.4."""
    return (TEMPTATION - REWARD) / (TEMPTATION - PUNISHMENT)


def cooperate_twice_then_deviate(delta):
    """Optional extension: 4 + 4d + 6d^2 + d^3/(1 - d)."""
    return REWARD + REWARD * delta + TEMPTATION * delta ** 2 + delta ** 3 / (1 - delta)


def results():
    """Finite and infinite horizon numbers, the threshold and curves for the dashboard."""
    comparisons = []
    for delta in config.DELTAS_TO_COMPARE:
        coop, dev = cooperate_value(delta), deviate_value(delta)
        comparisons.append({"delta": delta, "cooperate": round(coop, 4), "deviate": round(dev, 4),
                            "better": "cooperate" if coop >= dev else "deviate",
                            "cooperate_twice_then_deviate": round(cooperate_twice_then_deviate(delta), 4),
                            "finite_3_round_total_HH": round(finite_sum(PUNISHMENT, config.FINITE_ROUNDS, delta), 4)})
    curve = []
    for i in range(100):
        delta = i / 100
        curve.append({"delta": delta, "cooperate": round(cooperate_value(delta), 4),
                      "deviate": round(deviate_value(delta), 4)})
    return {
        "finite_rounds": config.FINITE_ROUNDS,
        "finite_outcome": ["HH"] * config.FINITE_ROUNDS,
        "finite_total_undiscounted": finite_sum(PUNISHMENT, config.FINITE_ROUNDS, 1),
        "threshold": threshold(),
        "comparisons": comparisons,
        "punishment_best_response": PUNISHMENT > SUCKER,
        "curve": curve,
        "steps": STEPS,
    }
