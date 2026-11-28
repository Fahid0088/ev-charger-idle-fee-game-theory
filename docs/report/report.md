# Fair Access to Shared EV Chargers: Does an Idle Penalty Reduce Waiting?

**Game Theory semester project** · Team: Fahid Imran (23i-0061), Adam Afridi (23i-0055), Hanzlah Hassan (23i-0085) · Supervisor: Ms. Mahnoor Tariq · November 2026

## 1. Introduction and research question

A charger can be busy without charging anything. When a driver's car is full but stays plugged in, the next driver waits even though the energy is free to use. Public networks treat this as a real access problem. Electrify America, for example, charges an idle fee of $0.40 per minute to drivers who do not unplug and move within ten minutes of a completed session, and says the fee exists "so that others can use the charger" [1]. Our project asks a smaller, model-based version of the same question:

> **Does an idle penalty reduce waiting, and how does it affect drivers with different needs?**

We built one site with 6 chargers and a pool of 40 recurring drivers and compared two policies. **P0** is first come, first served with no penalty. **P1** keeps exactly the same queue order but charges **2 points per idle slot**. The points are teaching values, not real prices. The comparison runs at three demand levels on five generated data sets. Alongside the simulator we worked through the game-theory ideas the course covers (normal and extensive form, information and recall, mixed and behavioral strategies, repeated, Bayesian and evolutionary games) on the small examples supplied with the brief, and we use them to explain what the simulator shows.

Holding is attractive because it is convenient for the holder and costly for others, which is the structure of a social dilemma. A fee changes the holder's own payoff, so the interesting questions are *whose* behaviour actually changes, and who pays for it.

Appendices B and C solve the whole project by hand on small examples: the mini case slot by slot, the four driver rules, the fee in miniature, the seed-by-seed comparison, and every game-theory calculation. They are meant to be followed with a pen during the demonstration.

## 2. Related reading

**Course book [2].** We used Chapter 3 (normal-form games, best responses, Nash equilibrium, mixed strategies) for the C/H table. Chapter 5 (extensive form, information sets, perfect and imperfect recall, behavioral strategies and Kuhn's theorem) was the basis for the trees and the memory exercise. Section 6.1 covers finitely and infinitely repeated games (backward induction and trigger strategies), Section 6.3 Bayesian games and Bayesian Nash equilibrium, and Section 7.7 evolutionary learning and replicator-style dynamics.

**Paper note: ACN-Data [3].** Lee, Li and Low describe ACN-Data, an open dataset of workplace EV charging with over 30,000 sessions collected from two Adaptive Charging Networks in California: a Caltech parking garage with 54 charging stations and a JPL garage with 52.

- **Problem:** researchers lacked real charging data to test scheduling algorithms and to study driver behaviour.
- **Players and choices:** drivers choose when to plug in and unplug and may enter an estimated departure time and requested energy in a mobile app. The site operator's scheduler then sets each car's charging rate within the site's capacity.
- **What the paper shows:** user behaviour, models of arrivals, durations and energy (Gaussian mixtures), and uses for solar sizing and grid smoothing. Two observations are close to our topic. Each record separates `doneChargingTime` (the last non-zero charging rate) from `disconnectTime` (when the car is unplugged), so idle time after charging is measurable. At JPL, where demand is high, drivers ran an informal scheme of moving their cars after charging to free plugs for others. The authors also find that user inputs "can be quite unreliable, partially because of a lack of incentives" to report accurately.
- **One difference from our project:** ACN shares power among many plugged-in cars with a smart scheduler, so a car does not block a whole charger in the same way. Our model gives one car one charger and uses a simple first-come queue, and the only choice we study is how long to stay after a full charge. The ACN records also cannot reveal a driver's urgency or private valuation, which our model assumes.

For context, the evolutionary paper [4] studies a different setting: a government department and two logistics firms deciding whether to share charging facilities, analysed for evolutionarily stable strategies under subsidies. We did not use its model.

## 3. The game

**Players.** 40 drivers, D001 to D040. Each knows its own private type, request and visit history, and sees the current queue and fee. It does not see other drivers' types, rules or future arrivals.

**Types (private).** Urgent drivers value energy at v = 3 per kWh, dislike waiting at w = 3 per slot and gain little from holding, h = 1 per idle slot. Flexible drivers have v = 2, w = 1 and h = 2.

**Time and actions.** The day has 16 half-hour slots (08:00 to 16:00) and each charger delivers up to 3 kWh per slot. A driver joins the queue on arrival, and free chargers are given out by arrival time, then driver ID. A driver charges until the request is met or the departure time arrives. After a *full* charge the driver makes one choice: **Release**, **Hold 1** or **Hold 2**. A hold blocks the charger and adds no energy, must end by the departure time, and cannot be extended.

**Utility.**

> utility = v × kWh delivered − w × waiting slots + h × idle slots − F × idle slots

F = 0 under P0 and F = 2 under P1. Waiting ends when charging starts, and a driver who is never served waits from arrival to departure. For example, a Flexible driver who receives 6 kWh after waiting 1 slot and then holds 1 slot under P1 gets 2×6 − 1 + 2 − 2 = **11**.

**Driver rules.** Each driver follows one supplied rule:

- **Release:** always releases.
- **Hold:** takes the largest legal hold, up to 2 slots.
- **Reciprocal:** releases on its first visit. Later it releases if its last visit was fully served with at most 2 waiting slots, otherwise it holds 1 slot if legal.
- **Fee aware:** chooses the legal O that maximises (h − F)·O and releases on a tie.

Under P1, (h − F) is −1 for Urgent and 0 for Flexible drivers, so a Fee aware driver always releases. Each seed has exactly 10 drivers of each rule. These rules are programmed behaviour. We do **not** claim that any of them is a Nash equilibrium of the queue game.

## 4. Assumptions

The full list (A1 to A18) is in our assumptions log; the ones that matter most for the results are these.

- A hold of O slots is legal only if t + O ≤ departure. An incomplete charge gives no hold choice (idle slots = 0).
- Once a driver is assigned a charger it keeps it until it finishes or departs, with no pre-emption.
- Penalty points are subtracted from drivers and not given to anyone else, so "utility after penalty" counts the fee as a pure loss to drivers.
- P0 and P1 use no history scores; P2/P3 and scoring are outside our scope.
- "P1 better" counts a seed only when the change helps drivers (less waiting, more energy, and so on); no change is not "better".

We also keep the brief's four distinctions clear:

1. The queue uses an energy, waiting and idle utility, while the C/H game is a fixed teaching table. They illustrate related ideas but are different models.
2. Private types belong to the Bayesian example and to the queue's weights. The evolutionary graph uses one common payoff table.
3. The queue remembers each driver's last visit only for the Reciprocal rule. Memory loss is studied only in the written tree exercise.
4. The data and weights are synthetic. A fee can change the Fee aware rule but never a fixed Hold rule.

## 5. Simulator design

The simulator (`simulator/queue_sim.py`) follows the brief's event order at every boundary t = 0…16:

1. Add the energy of the last interval, then remove everyone whose departure time has arrived, including drivers with incomplete charges.
2. Ask each newly completed driver who can stay for its release or hold choice, and end holds that expire now.
3. Add new arrivals and fill free chargers by (arrival, driver ID).

Charging happens in the interval after each boundary, and there is no interval after t = 16. The simulator contains no randomness and breaks ties by (arrival, driver ID), so identical inputs give byte-identical outputs. Each rule function receives only the driver's own private row, its last visit, the time, its departure and the fee. A test checks that no rule can read another driver's row.

Every visit is saved with its arrival, start, finish, release, energy, waiting, action, idle slots, penalty and utility before and after the penalty. Values that never happen (for example the start of an unserved visit) are written as "NA". Each run also saves its settings and the sha256 hashes of its input files.

**Mini case check.** Before any experiment we reproduced the supplied mini case: one charger, end boundary 6, P0. When everyone releases, the starts are A = 0, B = 2 and C = 3, total waiting is 4 slots, energy is 15 kWh and total utility is 25. When A holds one slot, the starts move to 0, 3 and 4, waiting rises to 6 and utility falls to 23. A's own utility rises from 12 to 14 while B and C lose. That is the whole dilemma in three cars. All 18 + 18 checked values (per driver and totals) match the expected file.

## 6. Experiment design

- **Data:** five data sets were generated with the supplied script (seeds 0 to 4, urgent prior 0.30). Each has 60 days per demand level: 720 low, 1,440 medium and 2,160 high requests. Measured against the site's capacity of 6 × 16 × 3 = 288 kWh per day, low demand asks for about half, medium for about all of it, and high for about one and a half times as much.
- **Main runs:** 2 policies × 3 demand levels × 5 seeds = **30 runs** of 60 days.
- **Limit check:** every driver is forced to the fixed Hold rule at medium demand, under P0 and P1, on all 5 seeds = **10 extra runs**.
- **Fairness:**
  - Within a seed, P0 and P1 read byte-identical inputs, which we checked with file hashes. Only the fee differs.
  - All state is reset between runs, and the queue is reset every day.
  - Each driver's last visit is kept within a run for the Reciprocal rule.
- **Comparison:** we always compare matched seeds first (P1 − P0 inside each seed), then report the mean of the five changes, their range, and in how many seeds P1 was better.
- **Checks:** all 8/8 final checks pass over the 40 saved runs:
  - no charger serves two drivers at once;
  - no energy is delivered outside a visit or during a hold, and never above the request;
  - unserved drivers still pay a waiting cost;
  - every saved summary equals the one recomputed from its visit file;
  - reruns are identical.

## 7. Findings

### 7.1 Overall

**Table 1.** Overall results, mean of 5 matched seeds (waiting per visit in slots; energy and idle slots per 60-day run; utility in points per visit; "pp" = percentage points).

| Demand | Metric | P0 | P1 | Mean change | Range of change | P1 better |
|---|---|---|---|---|---|---|
| low | Average waiting (slots) | 0.521 | 0.380 | -0.141 | -0.158 to -0.124 | 5/5 |
| low | Fully served | 93.2% | 95.0% | +1.8 pp | +0.8 pp to +2.6 pp | 5/5 |
| low | Energy per run (kWh) | 8,475.6 | 8,553.6 | +78.0 | +45.0 to +99.0 | 5/5 |
| low | Idle slots per run | 558.8 | 283.0 | -275.8 | -281.0 to -269.0 | 5/5 |
| low | Utility before penalty | 27.26 | 27.05 | -0.20 | -0.32 to -0.11 | 0/5 |
| low | Utility after penalty | 27.26 | 26.27 | -0.99 | -1.19 to -0.82 | 0/5 |
| medium | Average waiting (slots) | 2.877 | 2.635 | -0.241 | -0.253 to -0.224 | 5/5 |
| medium | Fully served | 59.8% | 63.3% | +3.5 pp | +2.9 pp to +4.3 pp | 5/5 |
| medium | Energy per run (kWh) | 13,013.4 | 13,531.8 | +518.4 | +492.0 to +537.0 | 5/5 |
| medium | Idle slots per run | 680.6 | 417.0 | -263.6 | -281.0 to -241.0 | 5/5 |
| medium | Utility before penalty | 16.97 | 17.84 | +0.88 | +0.76 to +0.96 | 5/5 |
| medium | Utility after penalty | 16.97 | 17.26 | +0.30 | +0.21 to +0.37 | 5/5 |
| high | Average waiting (slots) | 4.257 | 4.102 | -0.155 | -0.174 to -0.133 | 5/5 |
| high | Fully served | 38.2% | 40.7% | +2.4 pp | +2.3 pp to +2.7 pp | 5/5 |
| high | Energy per run (kWh) | 14,560.8 | 15,175.2 | +614.4 | +540.0 to +654.0 | 5/5 |
| high | Idle slots per run | 615.4 | 393.0 | -222.4 | -236.0 to -199.0 | 5/5 |
| high | Utility before penalty | 9.32 | 10.02 | +0.70 | +0.64 to +0.76 | 5/5 |
| high | Utility after penalty | 9.32 | 9.66 | +0.34 | +0.28 to +0.42 | 5/5 |

The fee reduced waiting at every demand level and in every seed (Figure 1). The effect was largest at medium demand: average waiting fell from 2.877 to 2.635 slots (-0.241, range -0.253 to -0.224). The share of visits that were fully served rose from 59.8% to 63.3%, and the energy delivered per run rose from 13,013.4 to 13,531.8 kWh. At low demand there is little queueing to remove. At high demand the site is short of capacity whatever drivers do, so freeing chargers helps but cannot close the gap.

![Figure 1. Average waiting under P0 (light dots) and P1 (dark dots) in each matched seed. Every seed moves the same way.](figures/fig1_waiting_by_seed.png)

### 7.2 Why it works: only one rule responds

The fee changed behaviour only through the Fee aware drivers. At medium demand their idle slots per run fell from 290.0 to 0.0. Fixed Hold drivers did not respond at all. Their idle slots actually rose slightly, from 284.2 to 310.8, because shorter queues meant they completed their charge (and so earned a hold choice) more often. They paid 621.6 penalty points per run. Reciprocal drivers also paid some penalties (212.4 per run), because they hold one slot after a bad visit. Figure 2 shows a single day: under P1 the Fee aware holds disappear, but the hatched Hold and Reciprocal blocks remain.

![Figure 2. Seed 0, medium demand, day 1. Solid brown = charging, dark hatched = idle hold. P1 removes some holds but not all.](figures/fig2_timeline_p0_p1.png)

### 7.3 By driver type

**Table 2.** Mean change P1 − P0 by type (range over the 5 seeds in brackets).

| Demand | Type | Waiting | Fully served | Utility before penalty | Utility after penalty |
|---|---|---|---|---|---|
| low | Urgent | -0.154 (-0.200 to -0.111) | +2.0 pp (+0.6 pp to +3.6 pp) | +0.36 (-0.09 to +0.61) | -0.66 (-1.44 to -0.11) |
| low | Flexible | -0.138 (-0.155 to -0.128) | +1.8 pp (+0.9 pp to +2.5 pp) | -0.41 (-0.60 to -0.29) | -1.13 (-1.30 to -0.96) |
| medium | Urgent | -0.240 (-0.255 to -0.219) | +3.5 pp (+2.9 pp to +5.0 pp) | +1.62 (+1.48 to +1.73) | +0.94 (+0.55 to +1.14) |
| medium | Flexible | -0.241 (-0.252 to -0.212) | +3.5 pp (+2.7 pp to +4.1 pp) | +0.59 (+0.51 to +0.64) | +0.03 (-0.07 to +0.15) |
| high | Urgent | -0.152 (-0.173 to -0.134) | +2.3 pp (+1.6 pp to +3.4 pp) | +1.17 (+0.98 to +1.41) | +0.75 (+0.36 to +0.94) |
| high | Flexible | -0.155 (-0.174 to -0.131) | +2.5 pp (+1.9 pp to +2.8 pp) | +0.52 (+0.45 to +0.58) | +0.17 (+0.03 to +0.26) |

Both types waited less by about the same amount, because they share one queue. The difference is in utility. Urgent drivers value waiting at w = 3 and holding at only h = 1, so shorter queues are worth a lot to them and the lost holds are worth little. At medium demand their utility after the penalty changed by +0.94 points per visit. Flexible drivers value holding at h = 2 and waiting at only w = 1, so for them the gain roughly cancels the loss (+0.03, with a range that crosses zero). Figure 3 shows the same pattern at all three demand levels, and how it turns negative at low demand.

![Figure 3. Change in utility after the penalty, per visit, by type. Bars = mean of 5 seeds; whiskers = smallest to largest seed.](figures/fig3_utility_by_type.png)

### 7.4 Who gains and who loses

Averages hide who pays. We therefore compared each driver with itself under the two policies.

**Table 3.** Medium demand: mean change in each driver's utility after the penalty (points per visit) and the share of drivers who gain.

| Rule | Urgent: change | Urgent: gain | Flexible: change | Flexible: gain |
|---|---|---|---|---|
| release | +2.45 | 100% | +1.02 | 100% |
| hold | -0.10 | 56% | -0.69 | 12% |
| reciprocal | +0.96 | 100% | +0.28 | 71% |
| fee aware | +0.91 | 92% | -0.52 | 24% |
| all | +0.99 | 85% | +0.04 | 53% |

Release drivers gain the most: they never pay and they get shorter queues. Hold drivers lose on average, and so do Flexible Fee aware drivers, who give up a comfort they value at 2 points per slot and get back only one point per slot of waiting saved. An Urgent Fee aware driver gives up holds worth only 1 point per slot, so it gains (+0.91). In short, the drivers whose behaviour the fee changes are not always the drivers who benefit.

### 7.5 When the fee does not help

- **Low demand.** Waiting falls (change -0.141 slots), but average utility after the penalty falls from 27.26 to 26.27 in all five seeds. With little queueing, the waiting saved is worth less than the lost holding comfort plus the penalties.
- **Fixed Hold drivers.** A rule that ignores the fee cannot respond to it. The **limit check** shows this cleanly. With every driver on fixed Hold at medium demand, waiting (3.215 slots), completion (54.0%), energy and idle slots (1,046.6 per run) are *identical* under P0 and P1 in every seed. The only change is the penalty: 2,093.2 points per run, which lowers utility after the penalty from 15.58 to 14.13 per visit.
- **The fee is a pure loss to drivers in our model.** Points are not redistributed (assumption A14). With redistribution, the low-demand picture could look different.

## 8. What the game theory adds

**The C/H dilemma (3A).** In the teaching table both players do better at (C, C) = (4, 4) than at (H, H) = (1, 1). However, H strictly dominates C (6 > 4 and 1 > 0), so (H, H) is the only pure Nash equilibrium: a prisoner's dilemma. Letting P2 see P1's move does not help. Backward induction gives P2 = (H after C, H after H), P1 = H, and the path H → H. If P2 cannot see the move, its two nodes form one information set. That is imperfect information with perfect recall, and it is the normal form again. The mini case is the same dilemma in the queue: A's hold raised its own utility and lowered the group's.

**Memory (3B, 3C).** In the memory tree a player that forgets its own first move, or even which stage it is at, loses perfect recall. Then behavioral and mixed strategies are no longer equivalent. With P2 fixed to L, a 50-50 lottery over the plans LL and RR gives 1.5, while fresh 50-50 draws at each visit give 0.25 × (1 + 8 + 6 + 2) = 4.25 because they also reach LR and RL. With perfect recall the behavioral strategy reproduces the lottery exactly (1.5), as Kuhn's theorem says. Our queue drivers have perfect recall of their last visit. That is what makes the Reciprocal rule possible.

**Repetition (4A).** With three known rounds, backward induction gives (H, H) in every round. In the infinite game, grim trigger sustains cooperation when 4/(1 − δ) ≥ 6 + δ/(1 − δ), that is δ ≥ 0.4. At δ = 0.2 cooperating is worth 5.00 against 6.25 for deviating; at δ = 0.5 it is worth 8.00 against 7.00. The Reciprocal rule is a mild, forgiving relative of a trigger strategy: it punishes a bad visit with one held slot. But our 60-day runs are finite, and the rules are fixed rather than chosen, so they do not test the infinite-game result.

**Private types (4B).** With P(Urgent) = 0.30, a fee of 1.5 and a +1 bonus for a Flexible driver's own hold, the plan "Urgent → C, Flexible → H" is a Bayesian Nash equilibrium. Urgent drivers get C = 1.20 versus H = 1.00, and Flexible drivers get H = 2.00 versus C = 1.20. The same split appears in our queue results: a moderate fee is enough to stop drivers who value holding little, but not drivers who value it more.

**Evolution (5A).** If drivers copy better-paid behaviour in the C/H table, the share choosing C falls from 0.5 to 0.124 after 30 updates without a fee, but rises to 0.653 with F = 2. The first no-fee step gives 0.48125, matching the hand calculation. The fee flips the sign of fC − fH, so in this simple model releasing spreads. In our queue nobody learns: each driver keeps its rule. The evolutionary graph therefore describes what *could* happen if rules adapted, which our simulator does not model.

## 9. Limits

- **Synthetic data.** The data, the weights (v, w, h), the 30% urgent prior and the 2-point fee are teaching assumptions, not measurements. ACN-Data [3] shows that real records do not reveal urgency or the reason a car stays connected.
- **Five seeds.** The direction of every main effect is the same in 5/5 seeds, but five synthetic samples are not proof for a real campus. We report effects as "in this model", never as a predicted real-world saving.
- **Programmed rules.** Drivers do not optimise or learn. The rules are not equilibria, and a real driver might game the fee or change rule over time.
- **One fee level and one site layout.** We tested only F = 0 and F = 2, with first-come service and no reservations.
- **The penalty disappears.** Redistribution or a grace period like the one in [1] could change who gains.

## 10. Conclusion

In this model an idle penalty reduced waiting at all three demand levels and in every seed. The effect was largest at medium demand, where the site is about fully used: average waiting fell from 2.877 to 2.635 slots per visit and the fully-served share rose from 59.8% to 63.3%. The fee worked through one channel only, the drivers whose rule responds to it. Fixed holders kept holding and paid. As a result the fee is not good for everyone. Urgent and Release drivers gain, Hold drivers and Flexible Fee aware drivers lose, and at low demand drivers are worse off on average. The game-theory examples explain why: holding is individually tempting and collectively costly, a fee can change that incentive only for those who respond to it, and the cooperation threshold depends on how much the future matters. A real decision would need real data on urgency and behaviour, more fee levels, and a view on what happens to the money collected.

<!-- pagebreak -->

## References

[1] Electrify America. *Charging FAQ: "What is an idle fee?"* https://www.electrifyamerica.com/mobile-faq/ (accessed 22 November 2026).

[2] Y. Shoham and K. Leyton-Brown. *Multiagent Systems: Algorithmic, Game-Theoretic, and Logical Foundations.* Cambridge University Press, 2009. Chapters 3 and 5, Sections 6.1, 6.3 and 7.7. https://masfoundations.org/download.html

[3] Z. J. Lee, T. Li and S. H. Low. ACN-Data: Analysis and Applications of an Open EV Charging Dataset. In *Proceedings of the Tenth ACM International Conference on Future Energy Systems (e-Energy '19)*, Phoenix, AZ, USA, 2019. https://doi.org/10.1145/3307772.3328313

[4] G. Xu, J. Chen, D. Z. Yu and Y. Liu. Evolutionary Game Analysis of Electric Vehicle Distribution Entities with Shared Charging Facilities. *Mathematics* 12(21), 3413, 2024. https://doi.org/10.3390/math12213413

**Software used:** Python 3.12, pandas, matplotlib, Plotly and Streamlit (results screen), and pytest. The report was exported with the `docx` JavaScript library and Microsoft Word. The starter data and `generate_data.py` were supplied with the brief; no other code was borrowed.

## Appendix A: Diagrams

![A1. Sequential C/H game; backward-induction choices in bold.](figures/tree_ch_sequential.png)

![A2. Hidden first move: P2's two nodes form one information set.](figures/tree_ch_imperfect_info.png)

![A3. Memory tree with full information; the solution path L-L-R gives (8, 4).](figures/tree_memory_full_information.png)

![A4. Memory tree when P1 forgets its own first action (imperfect recall).](figures/tree_memory_forget_own_first_action.png)

![A5. Memory tree when P1 forgets the stage (one information set for all P1 nodes).](figures/tree_memory_forget_the_stage.png)

![A6. Evolutionary update: share choosing C over 30 updates, F = 0 and F = 2.](figures/evolutionary.png)

## Appendix B: The whole project by hand (simulation part)

This appendix solves the project by hand on small examples, so every step of the simulator and of the comparison can be checked with a pen. The small cases are the supplied mini case (1 charger, 3 drivers, boundaries 0 to 6). The tables below were produced by the real simulator (`experiments/toy_examples.py`) and copied in by script, so the hand working and the code agree.

### B.1 Formula sheet

| Quantity | Formula (used in the code and in this report) |
|---|---|
| Utility of a visit | U = v × kWh − w × waiting slots + h × idle slots − F × idle slots |
| Type weights | Urgent: v = 3, w = 3, h = 1 · Flexible: v = 2, w = 1, h = 2 |
| Fee F per idle slot | P0: F = 0 · P1: F = 2 |
| Energy per slot | up to 3 kWh; a visit gets min(3, still needed) in each charging slot |
| Waiting (served driver) | start slot − arrival slot (waiting ends when charging starts) |
| Waiting (never served) | departure − arrival |
| Legal holds after a full charge at boundary t | O ∈ {0, 1, 2} with t + O ≤ departure; at t = departure only O = 0 (forced release) |
| Release rule | O = 0 |
| Hold rule | O = largest legal value (at most 2) |
| Reciprocal rule | first visit: O = 0; later: O = 0 if the last visit was fully served with ≤ 2 waiting slots, otherwise O = 1 if legal, else 0 |
| Fee aware rule | O = argmax over legal O of (h − F) × O; on a tie, O = 0 |
| Average waiting | (sum of waiting slots of all visits, unserved included) ÷ (number of visits) |
| Share fully served | (visits that received their whole request) ÷ (number of visits) |
| Total energy, idle slots, penalty | sums over all visits of a run; penalty = F × idle slots |
| Utility before / after penalty | average of (U + F × idle) / average of U, per visit |
| Matched-seed change | Δ_seed = value(P1) − value(P0) for the same seed |
| Mean change and range | mean = (Δ0 + Δ1 + Δ2 + Δ3 + Δ4) ÷ 5; range = smallest Δ to largest Δ |
| "P1 better" in a seed | Δ < 0 for waiting, unserved, idle, penalty; Δ > 0 for completion, energy, utility; Δ = 0 is not better |
| A driver compared with itself | Δ_driver = (its average utility after penalty under P1) − (the same under P0) |

### B.2 The mini case by hand (P0, one charger)

**The drivers.** A is Flexible: it arrives at 0, leaves at 4 and asks for 6 kWh, which takes 2 slots. B is Urgent: it arrives at 0, leaves at 5 and asks for 3 kWh, which takes 1 slot. C is Flexible: it arrives at 1, leaves at 6 and asks for 6 kWh, which takes 2 slots. At t = 0, A and B arrive together, and the tie is broken by driver ID, so A goes first.

**Case 1: everyone releases.** Slot by slot:

| Slot | On the charger | Waiting in the queue |
|---|---|---|
| 0 → 1 | A (charging) | B |
| 1 → 2 | A (charging) | B, C |
| 2 → 3 | B (charging) | C |
| 3 → 4 | C (charging) | nobody |
| 4 → 5 | C (charging) | nobody |
| 5 → 6 | empty | nobody |

| Driver | Type | Arrive → leave | Asks | Start | Finish | Release | kWh | Wait | Idle | Utility worked out |
|---|---|---|---|---|---|---|---|---|---|---|
| A | flexible | 0 → 4 | 6 kWh | 0 | 2 | 2 | 6 | 0 | 0 | 2×6 − 1×0 + 2×0 − 0×0 = 12 |
| B | urgent | 0 → 5 | 3 kWh | 2 | 3 | 3 | 3 | 2 | 0 | 3×3 − 3×2 + 1×0 − 0×0 = 3 |
| C | flexible | 1 → 6 | 6 kWh | 3 | 5 | 5 | 6 | 2 | 0 | 2×6 − 1×2 + 2×0 − 0×0 = 10 |

Totals: waiting = 0 + 2 + 2 = **4** slots, energy = **15** kWh, utility = 12 + 3 + 10 = **25**. These match the brief.

**Case 2: A holds one slot.** A finishes at boundary 2. Hold 1 is legal because 2 + 1 = 3 ≤ 4, so A keeps the charger idle during slot 2 → 3.

| Slot | On the charger | Waiting in the queue |
|---|---|---|
| 0 → 1 | A (charging) | B |
| 1 → 2 | A (charging) | B, C |
| 2 → 3 | A (idle hold) | B, C |
| 3 → 4 | B (charging) | C |
| 4 → 5 | C (charging) | nobody |
| 5 → 6 | C (charging) | nobody |

| Driver | Type | Arrive → leave | Asks | Start | Finish | Release | kWh | Wait | Idle | Utility worked out |
|---|---|---|---|---|---|---|---|---|---|---|
| A | flexible | 0 → 4 | 6 kWh | 0 | 2 | 3 | 6 | 0 | 1 | 2×6 − 1×0 + 2×1 − 0×1 = 14 |
| B | urgent | 0 → 5 | 3 kWh | 3 | 4 | 4 | 3 | 3 | 0 | 3×3 − 3×3 + 1×0 − 0×0 = 0 |
| C | flexible | 1 → 6 | 6 kWh | 4 | 6 | 6 | 6 | 3 | 0 | 2×6 − 1×3 + 2×0 − 0×0 = 9 |

Totals: waiting = 0 + 3 + 3 = **6**, utility = 14 + 0 + 9 = **23**.

**The lesson in three cars.** A gains 2 points (12 → 14), B loses 3 (3 → 0) and C loses 1 (10 → 9). The group loses 2 (25 → 23). This is the prisoner's-dilemma structure of Section 3A inside the queue.

### B.3 The four rules on one example

Take a driver who completes its charge at boundary t = 5 and must leave at 9. Then the legal holds are O ∈ {0, 1, 2}, because 5 + 2 = 7 ≤ 9.

| Rule | P0 (F = 0) | P1 (F = 2) | Why |
|---|---|---|---|
| Release | 0 | 0 | always releases |
| Hold | 2 | 2 | largest legal hold; the fee is not part of the rule |
| Fee aware, Urgent (h = 1) | 2 | 0 | P0: (1 − 0)·O is largest at O = 2. P1: (1 − 2)·O = −O is largest at O = 0 |
| Fee aware, Flexible (h = 2) | 2 | 0 | P0: (2 − 0)·O → O = 2. P1: (2 − 2)·O = 0 for every O, a tie → release |
| Reciprocal, first visit | 0 | 0 | releases on its first visit |
| Reciprocal, last visit waited 3 slots | 1 | 1 | the last visit was not "fully served with ≤ 2 waiting", so Hold 1 (legal) |
| Reciprocal, last visit fine | 0 | 0 | the last visit was fully served with ≤ 2 waiting |

If the same driver instead completed exactly at its departure (t = 9), only O = 0 would be legal. That is the forced release.

### B.4 The fee in miniature (same mini case, only A's rule and the fee change)

| Case | A's rule | F | Waiting | kWh | Idle | Penalty | Utility before | Utility after | Lesson |
|---|---|---|---|---|---|---|---|---|---|
| (a) | release | 0 | 4 | 15 | 0 | 0 | 25 | 25 | Baseline: nobody holds. |
| (b) | fee aware | 0 | 8 | 12 | 2 | 0 | 15 | 15 | No fee: (h - F) = 2 > 0, so A holds 2 slots and B and C wait longer. |
| (c) | fee aware | 2 | 4 | 15 | 0 | 0 | 25 | 25 | Fee 2: (h - F) = 0 is a tie, so A releases; the queue is the baseline again. |
| (d) | hold | 2 | 8 | 12 | 2 | 4 | 15 | 11 | Fixed Hold ignores the fee: A still holds 2 slots and now also pays 4 points. |

Case (b), A is Fee aware under P0. A holds 2 slots, so B starts at 4 and C at 5. C can charge only 1 slot before it leaves at 6. Its charge is incomplete (finish = NA), and it is not counted as fully served:

| Driver | Type | Arrive → leave | Asks | Start | Finish | Release | kWh | Wait | Idle | Utility worked out |
|---|---|---|---|---|---|---|---|---|---|---|
| A | flexible | 0 → 4 | 6 kWh | 0 | 2 | 4 | 6 | 0 | 2 | 2×6 − 1×0 + 2×2 − 0×2 = 16 |
| B | urgent | 0 → 5 | 3 kWh | 4 | 5 | 5 | 3 | 4 | 0 | 3×3 − 3×4 + 1×0 − 0×0 = -3 |
| C | flexible | 1 → 6 | 6 kWh | 5 | NA | 6 | 3 | 4 | 0 | 2×3 − 1×4 + 2×0 − 0×0 = 2 |

Case (d), A follows fixed Hold under P1. The queue is exactly the same as in (b), but A now pays 2 × 2 = 4 points:

| Driver | Type | Arrive → leave | Asks | Start | Finish | Release | kWh | Wait | Idle | Utility worked out |
|---|---|---|---|---|---|---|---|---|---|---|
| A | flexible | 0 → 4 | 6 kWh | 0 | 2 | 4 | 6 | 0 | 2 | 2×6 − 1×0 + 2×2 − 2×2 = 12 |
| B | urgent | 0 → 5 | 3 kWh | 4 | 5 | 5 | 3 | 4 | 0 | 3×3 − 3×4 + 1×0 − 2×0 = -3 |
| C | flexible | 1 → 6 | 6 kWh | 5 | NA | 6 | 3 | 4 | 0 | 2×3 − 1×4 + 2×0 − 2×0 = 2 |

Reading the four rows together gives the whole result of the project in miniature:

- The fee removes the hold of a driver whose rule responds to it: (b) → (c) brings waiting back from 8 to 4.
- The fee changes nothing for a rule that ignores it: (b) → (d) has the same waiting and energy, and only the penalty (4) lowers utility from 15 to 11. That is exactly what the 10 limit-check runs show at full scale.

### B.5 From one run to the results table

For one run, each metric is a plain average or sum over its visits (B.1). For example, in case (a) above the average waiting is 4 ÷ 3 = 1.33 slots, and 3 of 3 visits are fully served, which is 100%. For a full run the same is done over all 60 days. At medium demand that is 1,440 visits.

Then the policies are compared **seed by seed**. Here is average waiting at medium demand, from `paired_comparison.csv`:

| Seed | P0 | P1 | Change P1 − P0 | P1 better? |
|---|---|---|---|---|
| 0 | 2.941 | 2.6882 | -0.2528 | yes |
| 1 | 2.8375 | 2.5972 | -0.2403 | yes |
| 2 | 2.8931 | 2.6688 | -0.2243 | yes |
| 3 | 2.8215 | 2.5799 | -0.2416 | yes |
| 4 | 2.8896 | 2.6417 | -0.2479 | yes |

Mean change = [(-0.2528) + (-0.2403) + (-0.2243) + (-0.2416) + (-0.2479)] ÷ 5 = **-0.2414** slots. Range = **-0.2528** to **-0.2243**. P1 is better in 5 of 5 seeds. These are the numbers in Table 1 (rounded to 3 decimals).

### B.6 Who gains and who loses (one driver compared with itself)

For each driver we average its own utility after the penalty over its own visits, once under P0 and once under P1 (same seed, same requests), and take the difference. Three drivers from medium demand, seed 0 (`driver_changes.csv`):

| Driver | Type | Rule | Visits | P0 | P1 | Change | Verdict |
|---|---|---|---|---|---|---|---|
| D001 | flexible | fee aware | 32 | 15.4375 | 14.4062 | -1.0312 | loses |
| D002 | urgent | release | 35 | 20.6571 | 22.5429 | 1.8857 | gains |
| D005 | flexible | hold | 35 | 21.9143 | 20.6571 | -1.2571 | loses |

The Release driver never pays and waits less, so it gains. The Hold driver keeps holding and pays 2 points per idle slot, so it loses. The Flexible Fee aware driver stops holding: it saves some waiting (worth w = 1 per slot) but gives up holds it valued at h = 2 per slot, so it loses too. Table 3 averages these per-driver changes over every driver and every seed.

## Appendix C: The game theory by hand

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

### C.1 Normal form (Section 3A)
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

### C.2 Sequential game, perfect information (Section 3A)
1. P2 after C: C → 4, H → 6, so H.
2. P2 after H: C → 0, H → 1, so H.
3. P1: C leads to (C,H) = 0; H leads to (H,H) = 1. So H.

**Subgame-perfect strategies:** P1 = H; P2 = (H after C, H after H). **Path:** H → H. **Payoffs:** (1, 1).

### C.3 Hidden first move (Section 3A)
- P2's nodes after C and after H are joined in one information set, so P2 chooses one action for both.
- P2's strategy set becomes {C, H}, the same as the normal form, so the equilibrium is again (H, H).
- **Imperfect information:** P2 does not observe P1's move.
- **Perfect recall:** each player moves once, so no player can forget an earlier move or observation of its own.

### C.4 Memory tree, full information (Section 3B)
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

### C.5 Memory-loss versions (Section 3B)
| Setting | P1 information sets | What P1 knows | Perfect recall? |
|---|---|---|---|
| Full information | {root}, {LL}, {LR}, {RL}, {RR} | Everything | Yes |
| Forget own first action | {root}, {LL, RL}, {LR, RR} | It is the second move; P2's action; NOT its own first move | No |
| Forget the stage | {root, LL, LR, RL, RR} | Nothing: no clock, counter, earlier choice or P2 action | No |

- Every information set contains nodes of the same player with the same menu {L, R}. This is checked in code.
- P2 always observes P1's first move.
- Joined nodes are never solved separately; no full equilibrium is computed for these versions.

### C.6 Mixed vs behavioral strategies (Section 3C)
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

### C.7 Finite repetition, 3 rounds (Section 4A)
1. Round 3 is a one-shot game, and H is dominant, so (H,H).
2. Round 2: nothing can change round 3, so it is effectively one-shot. (H,H).
3. Round 1: the same reasoning gives (H,H).

**Totals:** 1 + 1 + 1 = 3 per player. With discounting, 1·(1 − δ³)/(1 − δ): 1.24 at δ = 0.2 and 1.75 at δ = 0.5.

### C.8 Infinite repetition, grim trigger (Section 4A)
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

### C.9 Bayesian game (Section 4B)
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

### C.10 Evolutionary update (Section 5A)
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

| F | Update | x | fC = 4x | fH | fC − fH | x next |
|---|---|---|---|---|---|---|
| 0 | 0 → 1 | 0.500000 | 2.000000 | 3.500000 | -1.500000 | 0.481250 |
| 2 | 0 → 1 | 0.500000 | 2.000000 | 1.500000 | +0.500000 | 0.506250 |
| 0 | 1 → 2 | 0.481250 | 1.925000 | 3.406250 | -1.481250 | 0.462760 |
| 2 | 1 → 2 | 0.506250 | 2.025000 | 1.531250 | +0.493750 | 0.512421 |
| 0 | 2 → 3 | 0.462760 | 1.851040 | 3.313800 | -1.462760 | 0.444577 |
| 2 | 2 → 3 | 0.512421 | 2.049684 | 1.562105 | +0.487579 | 0.518512 |

- All 62 values lie in [0, 1]; the full path is in `results/game_theory/evolutionary.csv`.
- This is a model path over 30 updates, not an ESS proof or a forecast of real drivers.


## Appendix D: How to reproduce

Run from the project folder with the project's Python environment:

1. `pip install -r requirements.txt` installs the pinned libraries.
2. `python run_all.py` remakes the seed data, the mini case check, the game-theory values, all 40 runs, the comparisons, the findings and the final checks (9 steps, about 10 seconds).
3. `python -m experiments.report_figures` then `python -m experiments.build_report` redraw Figures 1–3, rerun the mini-case scenarios of Appendix B (`experiments/toy_examples.py`) and rebuild this report's numbers from `results/`.
4. `python -m pytest` runs all tests, including the mini case, the golden game-theory values and the dashboard.
5. `streamlit run dashboard/app.py` opens the results screen.

## Appendix E: Individual contribution

| Member | Main responsibility | Specific contributions |
|---|---|---|
| Fahid Imran (23i-0061) | Simulator and checks; shared: results screen, report, demo | [to be completed by the team] |
| Adam Afridi (23i-0055) | Experiments and comparison; shared: results screen, report, demo | [to be completed by the team] |
| Hanzlah Hassan (23i-0085) | Game-theory calculations; shared: results screen, report, demo | [to be completed by the team] |

**Use of AI tools:** [state here, as required by the course policy, which tools were used and for what].
