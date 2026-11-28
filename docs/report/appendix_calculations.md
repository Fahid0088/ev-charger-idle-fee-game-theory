# Appendix B: Calculations

- Every number below is reproduced by `python -m core_gametheory.run_game_theory`; all 33 golden checks pass.
  The results are saved in `results/game_theory/game_theory.json`.
- The figures are in `docs/report/figures/`.
- The payoff tables are read from the supplied `benchmark_game.csv`, `memory_tree.csv` and `bayesian_types.csv`.
  Each one is checked against the brief before use.

The teaching game (C = release, H = hold one slot; the first payoff is P1's):

|      | C     | H     |
|------|-------|-------|
| **C** | (4,4) | (0,6) |
| **H** | (6,0) | (1,1) |

---

## B.1 Normal form (Section 3A)
**P1's best responses** (★ marks the best):
- Against C: C → 4, H → 6★, so the best response is H.
- Against H: C → 0, H → 1★, so the best response is H.

**P2:** the table is symmetric, so P2's best response is also H against both C and H.

| | C | H |
|---|---|---|
| **C** | (4, 4) | (0, 6★) |
| **H** | (6★, 0) | **(1★, 1★)** |

- Both players are best-responding only at **(H,H)**, so it is the unique pure Nash equilibrium, with payoffs (1,1).
- H strictly dominates C (6 > 4 and 1 > 0).
- Totals: CC = 8, CH = 6, HC = 6, HH = 2. The best joint outcome is **(C,C) = (4,4)**.
- The equilibrium differs from the joint optimum because each player gains 2 by switching from C to H against C.
  This is a prisoner's dilemma.

## B.2 Sequential game, perfect information (Section 3A; Figure: `tree_ch_sequential.png`)
1. P2 after C: C → 4, H → 6, so H.
2. P2 after H: C → 0, H → 1, so H.
3. P1: C leads to (C,H) = 0; H leads to (H,H) = 1. So H.

**Subgame-perfect strategies:** P1 = H; P2 = (H after C, H after H). **Path:** H → H. **Payoffs:** (1, 1).

## B.3 Hidden first move (Section 3A; Figure: `tree_ch_imperfect_info.png`)
- P2's nodes after C and after H are joined in one information set, so P2 chooses one action for both.
- P2's strategy set becomes {C, H}, the same as the normal form, so the equilibrium is again (H, H).
- **Imperfect information:** P2 does not observe P1's move.
- **Perfect recall:** each player moves once, so no player can forget an earlier move or observation of its own.

## B.4 Memory tree, full information (Section 3B; Figure: `tree_memory_full_information.png`)
Leaves (P1 first, P2, P1 second → P1, P2):

| Leaf | Payoffs | Leaf | Payoffs |
|---|---|---|---|
| LLL | (1,3) | RLL | (6,5) |
| LLR | (8,4) | RLR | (2,2) |
| LRL | (6,1) | RRL | (3,4) |
| LRR | (0,2) | RRR | (1,1) |

**Backward induction:**
1. **P1's second move:**
   - at LL: L = 1, R = 8, so R → (8,4)
   - at LR: L = 6, R = 0, so L → (6,1)
   - at RL: L = 6, R = 2, so L → (6,5)
   - at RR: L = 3, R = 1, so L → (3,4)
2. **P2:**
   - after L: L gives P2 4, R gives 1, so L → (8,4)
   - after R: L gives P2 5, R gives 4, so L → (6,5)
3. **P1 at the root:** L = 8, R = 6, so L.

**Path:** L – L – R. **Payoffs:** (8, 4).

## B.5 Memory-loss versions (Section 3B; Figures: `tree_memory_forget_own_first_action.png`, `tree_memory_forget_the_stage.png`)
| Setting | P1 information sets | What P1 knows | Perfect recall? |
|---|---|---|---|
| Full information | {root}, {LL}, {LR}, {RL}, {RR} | Everything | Yes |
| Forget own first action | {root}, {LL, RL}, {LR, RR} | It is the second move; P2's action; NOT its own first move | No |
| Forget the stage | {root, LL, LR, RL, RR} | Nothing: no clock, counter, earlier choice or P2 action | No |

- Every information set contains nodes of the same player with the same menu {L, R}. This is checked in code.
- P2 always observes P1's first move.
- Joined nodes are never solved separately; no full equilibrium is computed for these versions.

## B.6 Mixed vs behavioral strategies (Section 3C)
P2 is fixed to L. P1's payoff by its own action pair: LL = 1, LR = 8, RL = 6, RR = 2 (from `memory_tree.csv`).

| Strategy | P(LL) | P(LR) | P(RL) | P(RR) | Sum | Expected payoff |
|---|---|---|---|---|---|---|
| Mixed: 50-50 over "always L" / "always R" | 0.50 | 0 | 0 | 0.50 | 1 | 0.5·1 + 0.5·2 = **1.5** |
| Behavioral, fresh 50-50 draws (forgotten stage) | 0.25 | 0.25 | 0.25 | 0.25 | 1 | 0.25·(1+8+6+2) = **4.25** |
| Behavioral with perfect recall (randomise, then repeat) | 0.50 | 0 | 0 | 0.50 | 1 | **1.5** |

- With perfect recall, the behavioral strategy reproduces the mixed lottery exactly (Kuhn's theorem).
- With a forgotten stage, P1 cannot condition on "first or second visit" or on its own earlier action, so
  "repeat my first move" is not an available rule.
- With fresh draws for any p, the expected payoff is −11p² + 10p + 2. It is highest at p = 5/11, giving ≈ 4.27.
  This is outside the brief, shown only for interest.

## B.7 Finite repetition, 3 rounds (Section 4A)
1. Round 3 is a one-shot game, and H is dominant, so (H,H).
2. Round 2: nothing can change round 3, so it is effectively one-shot. (H,H).
3. Round 1: the same reasoning gives (H,H).

**Totals:** 1 + 1 + 1 = 3 per player. With discounting, 1·(1 − δ³)/(1 − δ): 1.24 at δ = 0.2 and 1.75 at δ = 0.5.

## B.8 Infinite repetition, grim trigger (Section 4A)
- δ (0 ≤ δ < 1) is the weight on a payoff one round later.
- Cooperate forever: 4 + 4δ + 4δ² + … = **4/(1 − δ)**.
- Deviate now: 6 + 1·δ + 1·δ² + … = **6 + δ/(1 − δ)**.

**Threshold:**
1. Start from 4/(1 − δ) ≥ 6 + δ/(1 − δ).
2. Multiply by (1 − δ) > 0: 4 ≥ 6(1 − δ) + δ = 6 − 5δ.
3. So 5δ ≥ 2, which gives **δ ≥ 0.4**.

| δ | Cooperate 4/(1−δ) | Deviate 6 + δ/(1−δ) | Result | Cooperate twice, then deviate |
|---|---|---|---|---|
| 0.2 | 4/0.8 = **5.0** | 6 + 0.25 = **6.25** | deviate pays | 4 + 0.8 + 0.24 + 0.01 = 5.05 |
| 0.5 | 4/0.5 = **8.0** | 6 + 1 = **7.0** | cooperation holds | 4 + 2 + 1.5 + 0.25 = 7.75 |

- **Punishment check:** against H forever, H gives 1 and C gives 0, so H is a best response and the threat is credible.
- **Sum formulas used:**
  - finite constant stream: r(1 − δᵀ)/(1 − δ) for δ ≠ 1, and T·r for δ = 1;
  - infinite stream: r/(1 − δ).
- The 60-day queue test is finite and uses fixed rules, so it does not prove the infinite-game result.

## B.9 Bayesian game (Section 4B)
**Setup:**
- Prior: P(Urgent) = 0.30, P(Flexible) = 0.70, independent.
- Fee F = 1.5 on own H; Flexible adds α = 1 on own H.
- Plan: Urgent → C, Flexible → H. So the opponent plays C with 0.30 and H with 0.70.

**Own payoffs:**

| Own type / action | vs C | vs H |
|---|---|---|
| C (both types) | 4 | 0 |
| Urgent H | 6 − 1.5 = 4.5 | 1 − 1.5 = −0.5 |
| Flexible H | 4.5 + 1 = 5.5 | −0.5 + 1 = 0.5 |

**Expected payoffs:**
- Urgent C = 0.30 × 4 + 0.70 × 0 = **1.20**
- Urgent H = 0.30 × 4.5 + 0.70 × (−0.5) = **1.00**, so C is best (margin 0.20).
- Flexible C = 0.30 × 4 + 0.70 × 0 = **1.20**
- Flexible H = 0.30 × 5.5 + 0.70 × 0.5 = **2.00**, so H is best (margin 0.80).

The game is symmetric, and the code checks player 2 separately, with the same values. No type of either player gains by
deviating alone, so **the plan is a Bayesian Nash equilibrium**. The prior is assumed; it is not the share of urgent
drivers in any generated sample, which ranges from 6 to 15 out of 40 across seeds 0–4.

## B.10 Evolutionary update (Section 5A; Figure: `evolutionary.png`)
**Formulas:** fC = 4x; fH = (6 − F)x + (1 − F)(1 − x); x_next = x + 0.05·x(1 − x)(fC − fH).

**First no-fee step (x = 0.5):**
- fC = 2
- fH = 6·0.5 + 1·0.5 = 3.5
- x_next = 0.5 + 0.05·0.25·(−1.5) = **0.48125**

**Sign of the payoff gap:**
- F = 0: fC − fH = 4x − 6x − (1 − x) = −(1 + x) < 0, so C shrinks.
- F = 2: fH = 4x − (1 − x) = 5x − 1, so fC − fH = 1 − x > 0 and C grows.

| Update | x (F = 0) | x (F = 2) |
|---|---|---|
| 0 | 0.5 | 0.5 |
| 1 | 0.48125 | 0.50625 |
| 30 | 0.124292 | 0.652802 |

**The first three updates in detail** (x from the saved path; fC and fH from the same `fitness` function):

{{table.evo}}

- All 62 values lie in [0, 1]; the full path is in `results/game_theory/evolutionary.csv`.
- This is a model path over 30 updates, not an ESS proof or a forecast of real drivers.
