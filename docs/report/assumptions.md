# Assumptions Log

Write down every interpretation that the brief does not settle exactly. The mini-case expected JSON wins
over any assumption listed here, then the starter README.

| ID | Assumption | Why | Phase | Confirmed by |
|---|---|---|---|---|
| A1 | A hold of O slots is legal only if `t + O ≤ departure`. | The brief (p2): "It must fit before departure". | 0 | Mini case (A finishes at 2, departs at 4, Hold 1 releases at 3) |
| A2 | The last slot delivers only the remaining kWh (`min(3, remaining)`). | The brief: "up to 3 kWh". All requests are multiples of 3, so this never binds in the generated data. | 0 | Generator asserts `requested_kwh % 3 == 0` |
| A3 | An unserved driver's waiting = departure − arrival. | Brief p2; starter README. | 0 | Brief + README |
| A4 | Charging slot t is [t, t+1); a driver departing at d can charge in slot d−1 but not slot d. | Starter README "Time and event rules". | 1 | README |
| A5 | An incomplete charge has no hold choice; idle_slots = 0. | Starter README "Main utility". | 1 | README |
| A6 | Once assigned, a driver stays on its charger until it finishes or departs (no pre-emption). | Starter README. | 1 | README |
| A7 | Policies P2/P3 and history scores are ignored; P0/P1 use no scores. | Brief p3 scope note; README. | 1 | Brief |
| A8 | The main runs use the five generated seeds (0–4), not the shipped example data (seed 20261104). The shipped data is used only for the input checks and the mini case. | Brief p3: "Generate five input sets with seeds 0–4". | 1 | Brief |
| A9 | Days are numbered 1..60 in the data; the queue is reset at the start of each day; each driver's last visit is kept across days within a run. | Data dictionary; brief p3. | 1 | Data |
| A10 | Type and rule labels are used exactly as written in the data (lowercase: `urgent`, `fee_aware`, ...). | Avoids silent mismatches. | 1 | Data |
| A11 | End of day: every visit is closed at its own departure, which is always ≤ 16 (the generator asserts it), so nobody is left at the end of the day. `score_visit` asserts this. If a departure were ever after 16, the run would stop with an error instead of guessing. | Brief p2: "There is no interval after boundary 16"; README: "At t=16, stop after departures and final accounting". | 2 | Assertion never fails in all runs |
| A12 | Each charger's state (occupant, idle mode, hold end) is stored on the visit record (`mode`, `hold_end`); the charger itself is just `charger_id → visit or None`. This is the same information as a separate charger dict, with one less structure. | Simplicity contract. | 2 | Invariant tests |
| A13 | Rules receive t, their own departure and the fee as public information. The queue length is public too, but no supplied rule uses it, so it is not passed. | Brief p2 rule table. | 2 | Privacy test |
| A14 | Penalty points are subtracted from the driver and not redistributed to anyone, so "utility after penalty" treats the fee as a pure loss to drivers. | Brief p2 utility formula; no redistribution is described. | 4 | Brief |
| A15 | "P1 better" counts a seed only when the change helps drivers (less waiting, fewer unserved, more energy, more utility, fewer idle slots or penalties); no change is not "better". | Clear, direction-aware counting for the 5-seed summary. | 4 | tests/test_experiments.py |
| A16 | `run_all.py` has no `--quick` mode: the full study takes about 8 seconds, and a seed-0-only mode would leave stale files for the other seeds. | Simplicity; avoids stale results. | 4 | — |
| A17 | The dashboard never recomputes a metric. KPI cards round the saved value for reading (3 decimals, shares as %, 5-seed totals to 1 decimal); tables show the saved value exactly. The charger timeline and queue length are drawn from the saved visit rows (start/finish/release), not from a new simulation. | Brief p6: screen numbers must match the saved files. | 5 | tests/test_dashboard.py |
| A18 | The "Run this configuration" button calls the same `run_policy` + `save_run` and overwrites that run folder. Runs are deterministic, so only `created_at` changes; the comparison CSVs are rebuilt only by `run_all.py`. | Keeps one source of truth for the comparisons. | 5 | determinism check (Phase 4) |
