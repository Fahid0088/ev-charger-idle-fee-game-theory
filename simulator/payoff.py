"""The utility formula of the brief (p2), applied to one finished visit."""


def visit_utility(own, energy, waiting, idle, fee):
    """Utility = v*kWh - w*waiting + h*idle - F*idle; returns (before penalty, penalty, after)."""
    before = own["v"] * energy - own["w"] * waiting + own["h"] * idle
    penalty = fee * idle
    return before, penalty, before - penalty


def score_visit(visit, own, fee):
    """Fill waiting, full-service flag and utility once the visit is over."""
    assert visit["mode"] == "done", "every visit must end by its departure"
    if visit["start"] is None:
        visit["waiting_slots"] = visit["departure"] - visit["arrival"]   # unserved: waits until departure
    else:
        visit["waiting_slots"] = visit["start"] - visit["arrival"]       # waiting ends when charging starts
    visit["fully_served"] = visit["energy_kwh"] == visit["request_kwh"]
    before, penalty, after = visit_utility(own, visit["energy_kwh"], visit["waiting_slots"], visit["idle_slots"], fee)
    visit["utility_before_penalty"] = before
    visit["penalty"] = penalty
    visit["utility"] = after
