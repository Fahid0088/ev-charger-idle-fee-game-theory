"""Phase 4 tests: the comparison logic on tiny hand-made numbers."""

from experiments import compare, run_experiments, winners


def test_better_direction_depends_on_the_metric():
    """Less waiting is better; more energy is better; no change is not 'better'."""
    assert compare.is_better("overall.avg_waiting", -0.2) is True
    assert compare.is_better("overall.avg_waiting", 0.2) is False
    assert compare.is_better("urgent.total_energy_kwh", 30) is True
    assert compare.is_better("overall.total_penalty", 10) is False
    assert compare.is_better("overall.avg_waiting", 0) is False


def test_paired_then_overview():
    """Matched seeds first (P1 - P0 per seed), then mean, min and max of the changes."""
    rows = []
    for seed, p0, p1 in [(0, 3.0, 2.5), (1, 2.0, 1.9)]:
        rows.append({"run_type": "main", "demand": "low", "policy": "P0", "seed": seed, "overall.avg_waiting": p0})
        rows.append({"run_type": "main", "demand": "low", "policy": "P1", "seed": seed, "overall.avg_waiting": p1})
    pairs = compare.paired(rows, "main")
    assert [p["delta"] for p in pairs] == [-0.5, -0.1]
    summary = compare.overview(pairs)[0]
    assert (summary["mean_delta"], summary["min_delta"], summary["max_delta"]) == (-0.3, -0.5, -0.1)
    assert summary["seeds_p1_better"] == 2


def test_flatten_has_every_group_and_metric():
    """A summary row has one column per (group, metric)."""
    stats = {"avg_waiting": 1.0}
    summary = {"overall": stats, "by_type": {"urgent": stats, "flexible": stats},
               "by_rule": {"release": stats, "hold": stats, "reciprocal": stats, "fee_aware": stats}}
    flat = run_experiments.flatten(summary)
    assert flat["overall.avg_waiting"] == 1.0 and flat["fee_aware.avg_waiting"] == 1.0
    assert len(flat) == 7 * 9


def test_driver_averages():
    """A driver's averages are taken over its own visits only."""
    visits = [{"driver_id": "D1", "type": "urgent", "rule": "hold", "utility_before_penalty": 10, "utility": 8,
               "waiting_slots": 2},
              {"driver_id": "D1", "type": "urgent", "rule": "hold", "utility_before_penalty": 20, "utility": 16,
               "waiting_slots": 0}]
    d1 = winners.driver_averages(visits)["D1"]
    assert (d1["n"], d1["before"], d1["after"], d1["wait"]) == (2, 15, 12, 1)


def test_fee_in_miniature():
    """Mini-case scenarios: the fee stops a Fee aware hold but only charges a fixed Hold (limit check in small)."""
    from experiments import toy_examples
    cases = toy_examples.main()
    assert cases["a"]["totals"]["waiting"] == 4 and cases["a"]["totals"]["utility_after"] == 25
    assert cases["b"]["totals"]["idle"] == 2 and cases["b"]["totals"]["waiting"] == 8
    assert cases["c"]["totals"] == cases["a"]["totals"]                   # fee 2: A releases, back to baseline
    same_queue = ["waiting", "energy", "idle", "utility_before"]
    for key in same_queue:
        assert cases["d"]["totals"][key] == cases["b"]["totals"][key]   # fixed Hold: nothing changes ...
    assert cases["d"]["totals"]["penalty"] == 4                             # ... except the penalty
    assert cases["mini_hold1"]["totals"]["waiting"] == 6 and cases["mini_hold1"]["totals"]["utility_after"] == 23
