"""Draw the report's cover background and edge stripes in the project palette (style of the student's reference).

Run from the project folder: python docs/report/export/make_decorations.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))           # the project root, for config.py

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

import config

P = config.PALETTE
A4 = (8.27, 11.69)                                 # inches


def band(ax, points, color):
    """One flat geometric shape (coordinates in inches from the bottom-left corner)."""
    ax.add_patch(Polygon(points, closed=True, facecolor=color, edgecolor="none"))


def cover():
    """A4 cover: brown diagonal bands at the corners and a framed white panel in the middle."""
    fig = plt.figure(figsize=A4)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A4[0])
    ax.set_ylim(0, A4[1])
    ax.axis("off")
    band(ax, [(0, 11.69), (3.6, 11.69), (0, 8.4)], P["heading"])
    band(ax, [(4.6, 11.69), (6.0, 11.69), (8.27, 9.4), (8.27, 8.0)], P["mid"])
    band(ax, [(6.5, 11.69), (7.1, 11.69), (8.27, 10.5), (8.27, 9.9)], P["tint45"])
    band(ax, [(8.27, 0), (8.27, 3.4), (4.9, 0)], P["accent"])
    band(ax, [(8.27, 0), (8.27, 1.9), (6.4, 0)], P["tint45"])
    band(ax, [(0, 1.2), (0, 2.6), (2.4, 0), (1.0, 0)], P["strong"])
    band(ax, [(0, 3.1), (0, 3.5), (3.2, 0.2), (2.8, 0.2)], P["tint25"])
    ax.add_patch(Rectangle((0.75, 0.85), 6.77, 10.0, facecolor=P["white"], edgecolor=P["text"], linewidth=5))
    ax.add_patch(Rectangle((0.92, 1.02), 6.43, 9.66, facecolor="none", edgecolor=P["strong"], linewidth=1))
    fig.savefig(HERE / "cover_bg.png", dpi=150, facecolor=P["white"])
    plt.close(fig)


def stripes():
    """Three short diagonal bars on a transparent background (the accents at the page edges)."""
    fig = plt.figure(figsize=(0.5, 1.5))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 0.5)
    ax.set_ylim(0, 1.5)
    ax.axis("off")
    for i, color in enumerate([P["accent"], P["mid"], P["text"]]):
        y = 0.25 + 0.38 * i
        band(ax, [(0, y), (0, y + 0.16), (0.5, y + 0.46), (0.5, y + 0.30)], color)
    fig.savefig(HERE / "stripes.png", dpi=200, transparent=True)
    plt.close(fig)


if __name__ == "__main__":
    cover()
    stripes()
    print("saved -> docs/report/export/cover_bg.png, stripes.png")
