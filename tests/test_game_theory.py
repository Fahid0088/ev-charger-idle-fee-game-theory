"""Phase 3 tests: one test per golden value of the brief plus probability and bound checks."""

from core_gametheory import (bayesian, evolutionary, memory_tree, mixed_behavioral, normal_extensive,
                             repeated, run_game_theory)


def near(a, b, tolerance=1e-6):
    """Equal up to rounding."""
    return abs(a - b) <= tolerance


# ---------- 3A ----------
def test_pure_nash_is_hold_hold():
    """H strictly dominates C, so the only pure Nash equilibrium is (H,H) with (1,1)."""
    r = normal_extensive.results()
    assert r["pure_nash"] == ["HH"] and r["nash_payoffs"] == [1, 1]
    assert r["best_responses_p1"] == {"C": ["H"], "H": ["H"]} == r["best_responses_p2"]


def test_best_joint_outcome_is_cooperation():
    """(C,C) gives (4,4), total 8: better for both than the equilibrium."""
    r = normal_extensive.results()
    assert (r["best_joint"], r["best_joint_payoffs"], r["best_joint_total"]) == ("CC", [4, 4], 8)


def test_backward_induction_sequential_game():
    """P2 plays H after C and after H; P1 plays H; path H->H with (1,1)."""
    seq = normal_extensive.backward_induction(normal_extensive.load_table())
    assert seq["p2_plan"] == {"C": "H", "H": "H"} and seq["p1"] == "H"
    assert seq["path"] == ["H", "H"] and seq["payoffs"] == (1, 1)


# ---------- 3B ----------
def test_memory_tree_full_information():
    """Backward induction on memory_tree.csv: path L-L-R with payoffs (8, 4)."""
    full = memory_tree.solve_full_information(memory_tree.load_leaves())
    assert full["path"] == ["L", "L", "R"] and full["payoffs"] == [8, 4]


def test_memory_settings_info_sets_and_recall():
    """All information sets are valid; only full information keeps perfect recall."""
    settings = memory_tree.results()["settings"]
    assert all([s["valid"] for s in settings.values()])
    assert [s["perfect_recall"] for s in settings.values()] == [True, False, False]
    assert settings["forget_the_stage"]["info_sets"] == [["", "LL", "LR", "RL", "RR"]]


# ---------- 3C ----------
def test_mixed_vs_behavioral_expected_payoffs():
    """Mixed lottery 1.5; fresh draws 4.25; perfect-recall behavioral 1.5."""
    cases = mixed_behavioral.results()["cases"]
    assert near(cases["mixed_lottery"]["expected_payoff"], 1.5)
    assert near(cases["fresh_draws_forgotten_stage"]["expected_payoff"], 4.25)
    assert near(cases["recall_behavioral"]["expected_payoff"], 1.5)


def test_probabilities_sum_to_one():
    """Every distribution sums to 1, also for other draw probabilities."""
    for p in [0.0, 0.3, 0.5, 0.9]:
        for dist in [mixed_behavioral.mixed_lottery(p), mixed_behavioral.fresh_draws(p),
                     mixed_behavioral.recall_behavioral(p)]:
            assert near(sum(dist.values()), 1.0)


def test_recall_behavioral_equals_mixed_lottery():
    """Kuhn's idea: with perfect recall the behavioral plan reproduces the mixed lottery exactly."""
    assert mixed_behavioral.recall_behavioral(0.5) == mixed_behavioral.mixed_lottery(0.5)


# ---------- 4A ----------
def test_finite_repetition_is_hold_every_round():
    """Three known rounds: (H,H) in all rounds, 3 points each."""
    r = repeated.results()
    assert r["finite_outcome"] == ["HH", "HH", "HH"] and r["finite_total_undiscounted"] == 3


def test_grim_trigger_threshold_is_0_4():
    """4/(1-d) >= 6 + d/(1-d) holds exactly from d = 0.4."""
    assert near(repeated.threshold(), 0.4)
    assert repeated.cooperate_value(0.4) >= repeated.deviate_value(0.4) - 1e-9
    assert repeated.cooperate_value(0.39) < repeated.deviate_value(0.39)


def test_repeated_values_at_02_and_05():
    """d=0.2: 5.0 vs 6.25 (deviate); d=0.5: 8.0 vs 7.0 (cooperate); extension 5.05 and 7.75."""
    assert near(repeated.cooperate_value(0.2), 5.0) and near(repeated.deviate_value(0.2), 6.25)
    assert near(repeated.cooperate_value(0.5), 8.0) and near(repeated.deviate_value(0.5), 7.0)
    assert near(repeated.cooperate_twice_then_deviate(0.2), 5.05)
    assert near(repeated.cooperate_twice_then_deviate(0.5), 7.75)


def test_sum_formulas():
    """Finite sum r(1-d^T)/(1-d), T*r at d=1, infinite r/(1-d)."""
    assert near(repeated.finite_sum(1, 3, 0.5), 1.75)
    assert repeated.finite_sum(4, 3, 1) == 12
    assert near(repeated.infinite_sum(4, 0.5), 8.0)


def test_punishment_is_a_best_response():
    """Against H forever, H (1) beats C (0)."""
    assert repeated.results()["punishment_best_response"] is True


# ---------- 4B ----------
def test_bayesian_expected_payoffs():
    """Urgent C 1.20, Urgent H 1.00, Flexible C 1.20, Flexible H 2.00."""
    pay = bayesian.results()["expected_payoffs"]
    assert near(pay["urgent"]["C"], 1.2) and near(pay["urgent"]["H"], 1.0)
    assert near(pay["flexible"]["C"], 1.2) and near(pay["flexible"]["H"], 2.0)


def test_plan_is_bayesian_nash_for_both_players():
    """No type of either player gains by deviating from Urgent->C, Flexible->H."""
    r = bayesian.results()
    assert r["is_bayesian_nash"] is True
    assert len(r["checks"]) == 4 and all([c["plan_is_best"] for c in r["checks"]])


# ---------- 5A ----------
def test_first_no_fee_step_by_hand():
    """fC = 2, fH = 3.5, x_next = 0.48125 exactly."""
    first = evolutionary.results()["first_step_no_fee"]
    assert first == {"fC": 2.0, "fH": 3.5, "x_next": 0.48125}


def test_evolution_directions_and_lengths():
    """31 points each; C falls with no fee (to ~0.124292) and rises with F=2 (to ~0.652802)."""
    no_fee, fee = evolutionary.simulate(0), evolutionary.simulate(2)
    assert len(no_fee) == len(fee) == 31
    assert near(no_fee[-1], 0.124292) and near(fee[1], 0.50625) and near(fee[-1], 0.652802)


def test_shares_stay_between_0_and_1():
    """Every share is a valid proportion, even over many more updates."""
    for f in [0, 2]:
        for x in evolutionary.simulate(f, steps=500):
            assert 0 <= x <= 1


# ---------- runner ----------
def test_every_golden_value_passes():
    """The runner's full golden table is all PASS."""
    checks = run_game_theory.golden_checks(run_game_theory.run_all())
    failed = [c[0] for c in checks if not c[3]]
    assert failed == []
