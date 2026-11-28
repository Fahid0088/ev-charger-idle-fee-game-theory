"""Phase 1 tests: the inputs load correctly and pass every input check."""

import config
from simulator import input_checks
from simulator import load_data as ld


def test_every_folder_passes_input_checks():
    """Starter archive and seeds 0-4 pass all input checks."""
    folders = [config.STARTER_DIR] + [ld.seed_folder(s) for s in config.SEEDS]
    for folder in folders:
        for r in input_checks.run_checks(folder):
            assert r["passed"], f"{folder.name}: {r['check']} -> {r['message']}"


def test_sessions_are_in_queue_order():
    """Sessions come back sorted by day, arrival, then driver ID."""
    sessions = ld.load_sessions(ld.seed_folder(0), "medium")
    keys = [ld.sort_key(s) for s in sessions]
    assert keys == sorted(keys)


def test_demand_levels_are_nested_and_separate():
    """Each demand level is loaded on its own with its own request IDs."""
    low = ld.load_sessions(ld.seed_folder(0), "low")
    high = ld.load_sessions(ld.seed_folder(0), "high")
    assert all(s["request_id"].startswith("low-") for s in low)
    assert all(s["request_id"].startswith("high-") for s in high)


def test_mini_case_matches_brief():
    """Mini case has 3 drivers (A, B, C) and the brief's totals in the expected JSON."""
    public, private, expected = ld.load_mini_case()
    assert [p["driver_id"] for p in public] == ["A", "B", "C"]
    assert set(private) == {"A", "B", "C"}
    assert expected["all_release"]["total_utility"] == 25
    assert expected["all_release"]["total_wait_slots"] == 4
    assert expected["all_release"]["delivered_kwh"] == 15
    assert expected["A_holds_one_slot"]["total_utility"] == 23
    assert expected["A_holds_one_slot"]["total_wait_slots"] == 6


def test_memory_tree_matches_section_3c():
    """With P2 fixed to L, memory_tree.csv gives P1 payoffs LL=1, LR=8, RL=6, RR=2."""
    found = {}
    for r in ld.read_csv(config.STARTER_DIR / "memory_tree.csv"):
        if r["p2_action"] == "L":
            found[r["p1_first"] + r["p1_second"]] = int(r["p1_payoff"])
    assert found == config.MEMORY_P1_PAYOFFS


def test_bayesian_types_match_brief():
    """bayesian_types.csv: urgent 0.3 with alpha 0, flexible 0.7 with alpha 1."""
    rows = {r["private_type"]: r for r in ld.read_csv(config.STARTER_DIR / "bayesian_types.csv")}
    assert float(rows["urgent"]["probability"]) == config.BAYES_URGENT_PROB
    assert float(rows["flexible"]["extra_hold_payoff"]) == config.BAYES_FLEXIBLE_BONUS
