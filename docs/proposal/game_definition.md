# The Game: Formal Definition

## 1. Setting
- One site with **6 identical chargers** (6 kW, 3 kWh per half-hour slot).
- One day has **16 slots**, with boundaries t = 0..16 (08:00–16:00). Charging slot t is the interval [t, t+1).
- The site is used for **60 days** per demand level (low / medium / high).

## 2. Players
The 40 drivers `D001..D040` of `drivers_private.csv`. On a given day, the players are the drivers who
request a charge: 12 (low), 24 (medium) or 36 (high).

## 3. Types (private information → a Bayesian element)
Each driver has a fixed private type, drawn by Nature with the prior π = P(Urgent) = 0.30.

| Type | v (points per kWh) | w (points per waiting slot) | h (points per idle slot) |
|---|---|---|---|
| Urgent | 3 | 3 | 1 |
| Flexible | 2 | 1 | 2 |

A driver knows its own type, its request and its own history. It observes the current queue and the fee F.
It does **not** observe other drivers' types, weights, rule labels, or future arrivals.

## 4. Actions (the strategic choice)
Queue order is fixed by the policy (first come first served: arrival time, then driver ID), so drivers do not
choose when to charge. The only choice is made **once per visit, right after a full charge at boundary t**:

| Action | Idle slots O | Legal when |
|---|---|---|
| Release | 0 | always |
| Hold 1 | 1 | t + 1 ≤ departure |
| Hold 2 | 2 | t + 2 ≤ departure |

- A hold occupies the charger and adds no energy.
- A hold cannot be extended.
- Finishing exactly at departure forces release.
- An incomplete charge (the driver leaves at departure) has no choice; its idle time is 0.

## 5. Payoffs
For one visit:

**u = v · kWh delivered − w · waiting slots + h · idle slots − F · idle slots**

- Waiting = start − arrival. A driver who is never served waits departure − arrival.
- The fee F per idle slot is the policy instrument: **P0: F = 0**, **P1: F = 2**.
- Example: Flexible, 6 kWh, waits 1, holds 1, under P1 → 2·6 − 1 + 2 − 2 = **11**.

## 6. Why this is a game (strategic interaction)
A hold changes **only the holder's own** u through +h·O − F·O. But it keeps a charger busy, so the next
driver in the queue may wait longer, and that lowers *their* utility by w per slot. This is a
**negative externality**. Each driver gains privately from holding, while the cost falls on others. That is
the same structure as the small C/H teaching game (C = release, H = hold), which is a **prisoner's dilemma**.

The fee F is a mechanism-design lever. It lowers the private gain from holding from h to (h − F):
- **Urgent drivers** (h = 1): h − F = −1 under P1, so holding is no longer attractive.
- **Flexible drivers** (h = 2): h − F = 0 under P1, so they are indifferent; the Fee aware rule then releases (tie → Release).

## 7. Behaviour rules (programmed strategies, from the `private_strategy` label)

| Rule | What it means in game theory |
|---|---|
| release | Always cooperate (C) |
| hold | Always defect: the largest legal hold, up to 2 |
| reciprocal | A history-dependent strategy using the driver's own **memory** of its last visit (perfect recall of its own experience): release first; later, release if the last visit was fully served with ≤ 2 waiting slots, otherwise Hold 1 if legal |
| fee_aware | A myopic best response to the direct idle payoff: choose O to maximise (h − F)·O; release on a tie |

These rules are **not** automatically Nash equilibria of the full 60-day queue game. They are fixed
behaviours whose consequences the simulator measures.

## 8. Timing at each boundary t (the extensive-form order)
1. Deliver the energy of slot t−1. Remove every driver whose departure = t, including incomplete ones.
2. Newly completed drivers who can stay choose Release / Hold 1 / Hold 2. Holds that end at t are released.
3. Arrivals at t join the queue. Free chargers go to the queue in order (arrival, driver ID). Charging covers slot t.
   Nothing happens after boundary 16.

## 9. Policies compared
| Policy | Queue order | Fee F per idle slot |
|---|---|---|
| P0 | First come first served | 0 |
| P1 | First come first served | 2 |

Within a seed, both policies use identical requests, types and rules. Only F changes.

## 10. Research question
Does the idle penalty (P1) reduce waiting compared with P0, and who gains or loses
(Urgent vs Flexible drivers; drivers following different rules)?
