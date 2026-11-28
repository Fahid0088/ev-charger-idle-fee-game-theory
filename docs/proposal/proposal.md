# Project Proposal: Fair Access to Shared EV Chargers

**Course:** Game Theory · **Team:** Fahid Imran (23i-0061), Adam Afridi (23i-0055), Hanzlah Hassan (23i-0085) · **Supervisor:** Ms. Mahnoor Tariq · **Date:** 5 November 2026

## Research question
Does an idle penalty reduce waiting at shared EV chargers, and how does it affect drivers with different needs?

## Motivation
A car left plugged in after charging blocks the charger, so the next driver waits. Networks use idle fees
against this [1]. A fee that helps the average driver may still harm some drivers, so we measure it by type.

## Game
- **Players:** 40 recurring drivers.
- **Private types:** Urgent (prior 0.30) and Flexible.
- **Action:** after a full charge, each driver picks Release, Hold 1 or Hold 2.
- **Utility:** v·kWh − w·waiting + h·idle − F·idle.

Holding helps the holder but makes others wait. This externality has a prisoner's-dilemma structure.

## Method
1. **Simulator:** 6 chargers, 16 half-hour slots, first come first served.
   - The four supplied driver rules: release, hold, reciprocal, fee-aware.
   - It must reproduce the supplied mini case exactly (waiting 4 / utility 25; with a hold, 6 / 23).
2. **Experiments:** P0 (no fee) vs P1 (2 points per idle slot) × 3 demand levels × 5 seeds = **30 runs** of
   60 days, plus **10 limit-check runs** where every driver holds. We compare matching seeds first, then report the
   mean change and the range.
3. **Game-theory analysis:** written examples with checked arithmetic.
   - Normal and extensive form; perfect and imperfect information and recall.
   - Mixed vs behavioral strategies.
   - Finite and infinite repetition (the discount threshold).
   - A Bayesian equilibrium check.
   - An evolutionary graph.

## Input checks (done)
The supplied files and five seeds pass all 8 checks: 4,320 requests over 60 days, valid slots, 40 drivers,
correct weights, six chargers, fees 0 and 2. Medium demand uses about 100% of daily capacity; high uses 151%.

## Outputs
- Visit-level CSV files, settings and summaries as CSV/JSON.
- A simple local results screen.
- The evolutionary graph.
- A 6–8 page report and a demonstration.

## Plan
| Week | Work | Checkpoint |
|---|---|---|
| 1 | Data, game definition, examples | Proposal and input checks |
| 2 | Queue, policies, driver rules | Mini case passes |
| 3 | Repeated, Bayesian, evolutionary; 40 runs | Calculations, graph, results |
| 4 | Results screen, report, demo | Final app and presentation |

## Risks
Synthetic data and five seeds describe effects but prove nothing about a real campus. A fee cannot change the
fixed Hold rule; the limit check measures this.

## Roles
| Member | Main responsibility |
|---|---|
| Fahid Imran | Simulator and checks |
| Adam Afridi | Experiments and comparison |
| Hanzlah Hassan | Game-theory calculations |
| All three | Results screen, report and demo |

[1] Electrify America, Charging FAQ (idle fees). [2] Shoham & Leyton-Brown, *Multiagent Systems*.
