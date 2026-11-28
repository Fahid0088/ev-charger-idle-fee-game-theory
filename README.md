# Fair Access to Shared EV Chargers: a Game Theory Semester Project

**Research question:** does an idle penalty reduce waiting at shared EV chargers, and how does it affect
drivers with different needs?

This project has three parts:
- a small, deterministic charging-queue simulator (6 chargers, 40 drivers, policy P0 = no fee vs P1 = 2 points per idle slot);
- the game-theory examples (normal/extensive form, information and recall, mixed vs behavioral, repeated, Bayesian, evolutionary);
- a light 10-page results screen (white, in a brown palette) that reads only the saved results.

> **Status:** complete. Every step reproduces from an empty results folder with `python run_all.py`.

**Headline (medium demand, mean of 5 matched seeds):** average waiting fell from 2.877 to 2.635 slots in 5/5
seeds. The fee worked only through Fee aware drivers. Fixed Hold drivers kept holding and paid, and at low demand
drivers were worse off on average. All numbers are in `results/` and in `docs/report/report.pdf`.

## 1. Install (Windows, Python 3.12)

```bash
python -m venv .venv
```

```bash
.venv/Scripts/python -m pip install -r requirements.txt
```

Libraries: pandas, matplotlib, plotly, streamlit and pytest (pinned in `requirements.txt`).
The supplied starter archive is in `data/starter/`. It is checked against `SHA256SUMS.txt`; never edit it.

## 2. Run everything (one command, about 10 seconds)

```bash
.venv/Scripts/python run_all.py
```

The 9 steps, each printed as PASS or FAIL:
1. Seed data 0–4 (made only if a seed folder is missing).
2. Input checks.
3. Mini case.
4. The 30 main runs and 10 limit-check runs.
5. Paired comparison.
6. Winners and losers.
7. Key findings.
8. Game theory (33 golden values).
9. The 8 final checks.

It exits with code 1 if any step fails.

## 3. The results screen

```bash
.venv/Scripts/python -m streamlit run dashboard/app.py
```

It opens at http://localhost:8501; start at **Home**. The 10 pages are:

| Section | Pages |
|---|---|
| Overview | Home |
| Simulation | Simulator Explorer, Policy Comparison, Limit Check |
| Game Theory | Strategic Forms & Trees, Repeated Games, Bayesian Game, Evolutionary Dynamics |
| Quality | Verification Center, Data & Settings |

The simulator also runs without the screen (see section 5).

## 4. Tests

```bash
.venv/Scripts/python -m pytest
```

65 tests:
- inputs;
- simulator, including the mini case and the invariants;
- game theory (golden values);
- experiments;
- the dashboard (every page loads, survives an empty results folder, and shows the same numbers as the files).

## 5. Other commands

| What | Command |
|---|---|
| One simulator run | `.venv/Scripts/python -m simulator.queue_sim --seed 0 --demand medium --policy P1` |
| Limit-check run | `.venv/Scripts/python -m simulator.queue_sim --seed 0 --demand medium --policy P1 --rule-override hold` |
| Input checks only | `.venv/Scripts/python -m simulator.input_checks` |
| Mini case only | `.venv/Scripts/python -m simulator.mini_case` |
| Game theory only | `.venv/Scripts/python -m core_gametheory.run_game_theory` |
| The 40 runs only | `.venv/Scripts/python -m experiments.run_experiments` |
| Comparison / winners / findings | `.venv/Scripts/python -m experiments.compare` (then `.winners`, `.findings`) |
| Final checks only | `.venv/Scripts/python -m experiments.checks` |
| Report figures + report numbers (+ the hand-worked mini-case scenarios) | `.venv/Scripts/python -m experiments.report_figures` then `.venv/Scripts/python -m experiments.build_report` |
| Report → Word → PDF | in `docs/report`: `node export/md_to_docx.js report.md report.docx` (needs `npm install docx@9`), then `powershell -File export/to_pdf.ps1` (needs Microsoft Word; updates the Contents and prints the page count). Cover details (names, IDs, instructor) are in `docs/report/export/cover.json`; the cover/stripe drawings are made by `python docs/report/export/make_decorations.py` |
| Proposal → Word → PDF (one page) | in `docs/proposal`: `node export/proposal_docx.js proposal.docx`, then `powershell -File export/to_pdf.ps1` (prints the page count; must be 1) |

Seed data is already made. To remake it, run this for k = 0..4 (always pass `--output`):

```bash
.venv/Scripts/python -I data/starter/generate_data.py --output data/seeds/data_seed_0 --seed 0 --urgent-prior 0.30
```

## 6. Folder map

| Folder / file | Contents |
|---|---|
| `config.py` | every constant from the brief (chargers, slots, fees, weights, seeds, game tables) |
| `run_all.py` | repeats the whole study |
| `data/starter/` | the supplied archive (read-only) |
| `data/seeds/` | data_seed_0 … data_seed_4 |
| `simulator/` | the queue game: load data, driver rules, event loop, payoff, metrics, mini case, input checks |
| `core_gametheory/` | the separate game-theory package (3A, 3B, 3C, 4A, 4B, 5A, tree drawings) |
| `experiments/` | the 40 runs, paired comparison, winners/losers, findings, final checks, report figures and report builder |
| `dashboard/` | Streamlit + Plotly screen: `app.py`, `theme.py`, `loaders.py`, `charts.py`, `views/`, `assets/` |
| `results/` | every saved CSV/JSON/PNG (the screen and the report read only from here) |
| `tests/` | pytest files |
| `docs/proposal/` | one-page proposal (`proposal.docx`) and the game definition |
| `docs/report/` | `report.pdf` / `report.docx` / `report.md`, the template, figures, assumptions, calculations appendix |

## 7. Outputs and where to find them

| Output | File |
|---|---|
| Visit-level outcomes of every run | `results/runs/{demand}/{P0,P1}/seed_{k}/visits.csv` (+ `settings.json`, `summary.json`) |
| Limit-check runs | `results/limit_check/{P0,P1}/seed_{k}/` |
| All run summaries | `results/all_summaries.csv` |
| P1 − P0 per seed / mean and range | `results/paired_comparison.csv`, `results/comparison_overview.csv` |
| Limit-check comparison | `results/limit_check_comparison.csv`, `results/limit_check_overview.csv` |
| Who gains / loses | `results/driver_changes.csv`, `results/winners_losers.csv` |
| Key findings (sentences) | `results/key_findings.json` |
| Checks | `results/input_checks.json`, `results/mini_case_check.json`, `results/checks_report.json` |
| Game-theory values and graph | `results/game_theory/game_theory.json`, `evolutionary.csv`, `evolutionary.png` |
| Report and figures | `docs/report/report.pdf`, `docs/report/figures/` |

## 8. Requirements → where they are met

| Brief requirement | Where |
|---|---|
| One site, 6 chargers, 40 drivers; P0 vs P1 | `config.py`, `simulator/queue_sim.py` |
| Event order, holds, release, departure rules | `simulator/queue_sim.py` (`run_day`), assumptions A1–A6 |
| Utility v·kWh − w·wait + h·idle − F·idle | `simulator/payoff.py` |
| Four driver rules, privacy | `simulator/rules.py`, `tests/test_simulator.py` |
| Mini case reproduced | `simulator/mini_case.py`, `results/mini_case_check.json` |
| 3 demands × 5 seeds × 2 policies + limit check | `experiments/run_experiments.py`, `results/runs/`, `results/limit_check/` |
| Matched-seed comparison, mean and range, by type, before/after penalty | `experiments/compare.py`, `results/comparison_overview.csv` |
| Who gains / loses, when the fee does not help | `experiments/winners.py`, `experiments/findings.py`, report §7.4–7.5 |
| Correctness checks (no double use, energy rules, waiting, determinism, privacy) | `experiments/checks.py`, `results/checks_report.json` |
| 3A–3C, 4A, 4B, 5A calculations and evolutionary graph | `core_gametheory/`, `docs/report/appendix_calculations.md` |
| Results screen: choose demand/policy/seed, settings and input files, comparison, evolutionary graph | `dashboard/` (Simulator Explorer, Policy Comparison, Evolutionary Dynamics) |
| Screen numbers = saved files | `dashboard/loaders.py`, `tests/test_dashboard.py` |
| One-page proposal | `docs/proposal/proposal.docx` |
| 6–8 page report with references and appendix | `docs/report/report.pdf` (7 pages of main text) |
| Reading note on one paper | report §2 (ACN-Data [3]) |
| Script that repeats the comparisons | `run_all.py` |

Every interpretation the brief leaves open is written down in `docs/report/assumptions.md` (A1–A18).
