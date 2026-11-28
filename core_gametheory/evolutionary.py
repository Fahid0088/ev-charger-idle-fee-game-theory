"""5A: which behaviour spreads when better-paid behaviour is copied (brief p6).

x = share choosing C (release). With random matching in the C/H game and a fee F on H:
fC = 4x,  fH = (6 - F)x + (1 - F)(1 - x),  x_next = x + 0.05 * x(1 - x)(fC - fH).
"""

import csv

import matplotlib
matplotlib.use("Agg")                     # draw to files, no window
import matplotlib.pyplot as plt

import config

TABLE = config.CH_TABLE
P = config.PALETTE
COLORS = {0: config.MEANING["P0"], 2: config.MEANING["P1"]}          # no fee = light line, F = 2 = dark line


def fitness(x, fee):
    """Average payoffs of C and of H against a random opponent (C with prob. x)."""
    f_c = x * TABLE[("C", "C")][0] + (1 - x) * TABLE[("C", "H")][0]
    f_h = x * (TABLE[("H", "C")][0] - fee) + (1 - x) * (TABLE[("H", "H")][0] - fee)
    return f_c, f_h


def step(x, fee):
    """One update of the supplied (replicator-style) rule."""
    f_c, f_h = fitness(x, fee)
    return x + config.EVO_RATE * x * (1 - x) * (f_c - f_h)


def simulate(fee, x0=config.EVO_START, steps=config.EVO_STEPS):
    """Shares x_0 ... x_30 (31 values, the start included)."""
    shares = [x0]
    for _ in range(steps):
        shares.append(step(shares[-1], fee))
    return shares


def save_csv(paths, out):
    """evolutionary.csv with columns step, x_F0, x_F2."""
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["step", "x_F0", "x_F2"])
        for i in range(len(paths[0])):
            writer.writerow([i, round(paths[0][i], 6), round(paths[2][i], 6)])


def save_png(paths, out):
    """The required graph: two lines over 30 updates, start point marked, light palette."""
    fig, ax = plt.subplots(figsize=(8, 4.5), facecolor=P["white"])
    ax.set_facecolor(P["white"])
    for fee, shares in paths.items():
        ax.plot(range(len(shares)), shares, color=COLORS[fee], linewidth=2.6, marker="o", markersize=3.5,
                label=f"F = {fee}  (final x = {shares[-1]:.3f})")
    ax.scatter([0], [config.EVO_START], s=120, color=P["mid"], marker="D", zorder=5, label="start x = 0.5")
    ax.set_ylim(0, 1)
    ax.set_title("Share choosing C (release) over 30 updates", color=P["heading"], fontsize=13, fontweight="bold")
    ax.set_xlabel("update", color=P["text"])
    ax.set_ylabel("share x choosing C", color=P["text"])
    ax.tick_params(colors=P["text"])
    ax.grid(color=P["tint10"])
    for side in ax.spines.values():
        side.set_color(P["tint25"])
    ax.legend(facecolor=P["white"], edgecolor=P["tint25"], labelcolor=P["text"])
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def results():
    """Both paths, the hand check of the first no-fee step, and the share bounds."""
    paths = {fee: simulate(fee) for fee in config.EVO_FEES}
    f_c, f_h = fitness(config.EVO_START, 0)
    in_bounds = True
    for shares in paths.values():
        if min(shares) < 0 or max(shares) > 1:
            in_bounds = False
    return {
        "paths": {f"F{fee}": shares for fee, shares in paths.items()},
        "first_step_no_fee": {"fC": f_c, "fH": f_h, "x_next": paths[0][1]},
        "final": {f"F{fee}": shares[-1] for fee, shares in paths.items()},
        "in_bounds": in_bounds,
        "steps": [
            "First no-fee step by hand: fC = 4 x 0.5 = 2; fH = 6 x 0.5 + 1 x 0.5 = 3.5; "
            "x_next = 0.5 + 0.05 x 0.5 x 0.5 x (2 - 3.5) = 0.48125.",
            "F = 0: fC - fH = 4x - (6x + 1 - x) = -(1 + x) < 0, so C (release) becomes LESS common.",
            "F = 2: fH = 4x - (1 - x) = 5x - 1, so fC - fH = 1 - x > 0, and C becomes MORE common.",
            f"After 30 updates: x = {paths[0][-1]:.4f} with no fee and x = {paths[2][-1]:.4f} with F = 2; "
            "every share stays between 0 and 1.",
            "This is a model path over 30 updates, not a proof of an evolutionarily stable strategy and not a "
            "forecast of real drivers.",
        ],
    }
