"""Phase 2 tests: mini case, payoff example, legal holds, the four rules, privacy, invariants, determinism."""

import inspect

import config
from experiments import invariants
from simulator import metrics, mini_case, payoff, queue_sim, rules

URGENT = {"type": "urgent", "v": 3, "w": 3, "h": 1}
FLEXIBLE = {"type": "flexible", "v": 2, "w": 1, "h": 2}


def own(base, rule):
    """A private row with the given rule."""
    row = dict(base)
    row["rule"] = rule
    return row


# ---------- mini case and payoff example ----------
def test_mini_case_both_scenarios_match_expected_json():
    """Every per-driver field and every total matches mini_case_expected.json."""
    for name, result in mini_case.check_all().items():
        bad = [row for row in result["rows"] if not row["ok"]]
        assert bad == [], f"{name}: {bad}"


def test_payoff_example_is_11():
    """Flexible, 6 kWh, wait 1, hold 1, P1 (F=2) -> 2*6 - 1 + 2 - 2 = 11."""
    before, penalty, after = payoff.visit_utility(FLEXIBLE, 6, 1, 1, 2)
    assert (before, penalty, after) == (13, 2, 11)


# ---------- legal holds ----------
def test_legal_holds_edges():
    """Completion at departure -> only Release; one slot left -> at most Hold 1."""
    assert rules.legal_holds(4, 4) == [0]
    assert rules.legal_holds(4, 5) == [0, 1]
    assert rules.legal_holds(4, 10) == [0, 1, 2]


# ---------- the four rules ----------
def test_release_and_hold_rules():
    """Release always 0; Hold takes the largest legal hold up to 2."""
    assert rules.choose_hold(own(FLEXIBLE, "release"), None, 3, 10, 0) == 0
    assert rules.choose_hold(own(FLEXIBLE, "hold"), None, 3, 10, 2) == 2
    assert rules.choose_hold(own(FLEXIBLE, "hold"), None, 3, 4, 2) == 1
    assert rules.choose_hold(own(FLEXIBLE, "hold"), None, 3, 3, 2) == 0


def test_fee_aware_rule_under_p0_and_p1():
    """Urgent (h=1) and Flexible (h=2) hold 2 under P0; both release under P1."""
    assert rules.choose_hold(own(URGENT, "fee_aware"), None, 3, 10, 0) == 2
    assert rules.choose_hold(own(URGENT, "fee_aware"), None, 3, 10, 2) == 0     # (1-2)*O < 0
    assert rules.choose_hold(own(FLEXIBLE, "fee_aware"), None, 3, 10, 0) == 2
    assert rules.choose_hold(own(FLEXIBLE, "fee_aware"), None, 3, 10, 2) == 0   # (2-2)*O = 0 -> tie -> Release
    assert rules.choose_hold(own(FLEXIBLE, "fee_aware"), None, 3, 4, 0) == 1    # only Hold 1 fits


def test_reciprocal_rule():
    """First visit releases; a bad last visit -> Hold 1 if legal; a good one -> Release."""
    rec = own(FLEXIBLE, "reciprocal")
    good = {"fully_served": True, "waiting_slots": 2}
    long_wait = {"fully_served": True, "waiting_slots": 3}
    not_full = {"fully_served": False, "waiting_slots": 0}
    assert rules.choose_hold(rec, None, 3, 10, 0) == 0
    assert rules.choose_hold(rec, good, 3, 10, 0) == 0
    assert rules.choose_hold(rec, long_wait, 3, 10, 0) == 1
    assert rules.choose_hold(rec, not_full, 3, 10, 2) == 1
    assert rules.choose_hold(rec, not_full, 3, 3, 0) == 0    # Hold 1 not legal -> Release


# ---------- privacy ----------
def test_rule_sees_only_its_own_row(monkeypatch):
    """choose_hold gets one private row (never the drivers table) and its signature has no table."""
    names = list(inspect.signature(rules.choose_hold).parameters)
    assert names == ["own", "last_visit", "t", "departure", "fee"]
    seen = []

    def spy(own_row, last_visit, t, departure, fee):
        """Stand-in rule that records exactly what the simulator hands to a rule."""
        seen.append(own_row)
        return 0

    monkeypatch.setattr(queue_sim, "choose_hold", spy)
    queue_sim.run_policy(0, "low", "P0")
    assert seen, "the rule was never asked"
    for row in seen:
        assert set(row) == {"type", "v", "w", "h", "rule"}, "a rule received more than its own row"


# ---------- invariants on full 60-day runs ----------
def test_invariants_on_full_runs():
    """Check the invariants for both policies at high demand (the busiest case)."""
    for policy in config.POLICIES:
        visits, _ = queue_sim.run_policy(0, "high", policy)
        assert len(visits) == config.DEMAND_REQUESTS["high"]
        assert invariants.charger_problems(visits) == []
        assert invariants.energy_problems(visits) == []
        assert invariants.unserved_problems(visits) == []


def test_limit_check_override_makes_everyone_hold():
    """rule_override='hold' gives every visit the hold rule, even under the fee of P1."""
    visits, settings = queue_sim.run_policy(0, "medium", "P1", rule_override="hold")
    assert settings["rule_override"] == "hold"
    for v in visits:
        assert v["rule"] == "hold"
        if v["action"] == "Release":
            assert v["finish"] == v["departure"]   # a holder releases only when no hold fits


def test_identical_inputs_give_identical_results(tmp_path):
    """Two runs with the same settings save byte-identical visits.csv files."""
    saved = []
    for name in ["first", "second"]:
        visits, settings = queue_sim.run_policy(1, "medium", "P1")
        metrics.save_run(visits, settings, metrics.summarise(visits), tmp_path / name)
        saved.append((tmp_path / name / "visits.csv").read_bytes())
    assert saved[0] == saved[1]


# ---------- Phase 7: brief p2 rules checked inside a real day ----------
def request(driver_id, arrival, departure, kwh, day=1):
    """One request row in the simulator's format."""
    return {"request_id": f"t-{day}-{driver_id}", "day": day, "driver_id": driver_id, "arrival": arrival,
            "departure": departure, "request_kwh": kwh}


def test_completion_exactly_at_departure_forces_release():
    """A Hold driver who finishes at its departure cannot hold: idle 0, released at departure."""
    drivers = {"D1": own(FLEXIBLE, "hold")}
    visit = queue_sim.run_day([request("D1", 0, 2, 6)], drivers, 2, {}, n_chargers=1)[0]
    assert (visit["finish"], visit["release"], visit["idle_slots"]) == (2, 2, 0)


def test_one_hold_decision_of_at_most_two_slots():
    """With plenty of time left, a Hold driver holds 2 slots once and is never extended."""
    drivers = {"D1": own(FLEXIBLE, "hold")}
    visit = queue_sim.run_day([request("D1", 0, 12, 6)], drivers, 0, {}, n_chargers=1)[0]
    assert (visit["finish"], visit["idle_slots"], visit["release"]) == (2, 2, 4)


def test_a_day_without_a_visit_keeps_the_last_visit():
    """Reciprocal memory: a driver absent today keeps yesterday's last visit unchanged."""
    drivers = {"D1": own(FLEXIBLE, "reciprocal"), "D2": own(URGENT, "release")}
    memory = {"D1": {"fully_served": False, "waiting_slots": 5}}
    queue_sim.run_day([request("D2", 0, 4, 6, day=2)], drivers, 0, memory, n_chargers=1)
    assert memory["D1"] == {"fully_served": False, "waiting_slots": 5}
    assert memory["D2"]["fully_served"] is True
