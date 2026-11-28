"""The four supplied driver rules (brief p2).

PRIVACY: a rule sees ONLY the driver's own private row (`own`), its own last visit and public
information (the time t, its own departure, the fee). It never receives the table of all drivers.
"""

import config


def legal_holds(t, departure):
    """Idle slots O that fit before departure; Release (O = 0) is always legal."""
    options = []
    for o in range(config.MAX_HOLD + 1):
        if t + o <= departure:
            options.append(o)
    return options


def rule_release(own, last_visit, options, fee):
    """Release: always cooperate (C)."""
    return 0


def rule_hold(own, last_visit, options, fee):
    """Hold: always defect (H) with the largest legal hold, up to two slots."""
    return max(options)


def rule_reciprocal(own, last_visit, options, fee):
    """Reciprocal: release first; later copy how the driver's own last visit went."""
    # Repeated-game idea with perfect recall of the driver's OWN history (no one else's)
    if last_visit is None:
        return 0
    good_visit = last_visit["fully_served"] and last_visit["waiting_slots"] <= config.RECIPROCAL_MAX_WAIT
    if good_visit:
        return 0
    if 1 in options:
        return 1
    return 0


def rule_fee_aware(own, last_visit, options, fee):
    """Fee aware: pick legal O maximising (h - F) * O; a tie goes to Release."""
    # Myopic best response to the direct idle payoff only (not to the whole queue game)
    best = 0
    for o in options:
        if (own["h"] - fee) * o > (own["h"] - fee) * best:
            best = o
    return best


RULE_FUNCTIONS = {
    "release": rule_release,
    "hold": rule_hold,
    "reciprocal": rule_reciprocal,
    "fee_aware": rule_fee_aware,
}


def choose_hold(own, last_visit, t, departure, fee):
    """Return the idle slots (0, 1 or 2) chosen by this driver after a full charge at boundary t."""
    options = legal_holds(t, departure)
    return RULE_FUNCTIONS[own["rule"]](own, last_visit, options, fee)


def action_name(idle_slots):
    """Readable action label saved in the results."""
    if idle_slots == 0:
        return "Release"
    return f"Hold {idle_slots}"
