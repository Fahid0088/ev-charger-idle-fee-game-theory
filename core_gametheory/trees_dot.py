"""Game trees: one small builder, drawn two ways: Graphviz DOT text (dashboard) and PNG (report).

Colours (config.PALETTE, white background): white nodes with a dark brown ring, chosen moves thick dark brown,
information sets dashed mid brown.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config
from core_gametheory import memory_tree, normal_extensive

P = config.PALETTE
BG, NODE, EDGE, TEXT = P["white"], P["white"], P["tint45"], P["text"]
CHOSEN, INFO, LEAF = P["accent"], P["mid"], P["tint10"]
RING = P["strong"]


def build_tree(title, players, actions, leaf_labels, chosen=None, info_sets=None):
    """Nodes are named by their history ('' = root). Leaves are spread evenly; parents sit above children."""
    chosen = chosen or {}
    levels = [[""]]
    for _ in players:
        next_level = []
        for history in levels[-1]:
            for action in actions:
                next_level.append(history + action)
        levels.append(next_level)
    nodes = {}
    for i, history in enumerate(levels[-1]):
        nodes[history] = {"x": float(i), "y": -len(players), "label": leaf_labels[history], "leaf": True}
    for depth in range(len(players) - 1, -1, -1):
        for history in levels[depth]:
            xs = [nodes[history + a]["x"] for a in actions]
            nodes[history] = {"x": sum(xs) / len(xs), "y": -depth, "label": players[depth], "leaf": False}
    edges = []
    for depth in range(len(players)):
        for history in levels[depth]:
            for action in actions:
                edges.append({"from": history, "to": history + action, "label": action,
                              "chosen": chosen.get(history) == action})
    return {"title": title, "nodes": nodes, "edges": edges, "info_sets": info_sets or []}


def info_set_members(tree):
    """All nodes that belong to a joined information set."""
    members = set()
    for group in tree["info_sets"]:
        members.update(group)
    return members


def node_id(history):
    """DOT-safe node name."""
    return "n_" + history


def to_dot(tree):
    """Graphviz DOT text for st.graphviz_chart."""
    in_set = info_set_members(tree)
    lines = ['digraph G {', 'bgcolor="transparent"; nodesep=0.35; ranksep=0.55;',
             f'node [fontname="Helvetica", fontcolor="{TEXT}", color="{EDGE}", style=filled, fillcolor="{NODE}"];',
             f'edge [color="{EDGE}", fontcolor="{TEXT}", fontname="Helvetica", arrowsize=0.6];']
    for history, node in tree["nodes"].items():
        shape = 'shape=box, style="rounded,filled", fillcolor="' + LEAF + '"' if node["leaf"] else "shape=circle"
        ring = f', color="{INFO}", penwidth=2.5' if history in in_set else ""
        lines.append(f'{node_id(history)} [label="{node["label"]}", {shape}{ring}];')
    for e in tree["edges"]:
        style = f', color="{CHOSEN}", penwidth=3' if e["chosen"] else ""
        lines.append(f'{node_id(e["from"])} -> {node_id(e["to"])} [label=" {e["label"]}"{style}];')
    for group in tree["info_sets"]:
        for a, b in zip(group, group[1:]):
            lines.append(f'{node_id(a)} -> {node_id(b)} [style=dashed, color="{INFO}", dir=none, '
                         f'constraint=false, penwidth=2];')
    lines.append("}")
    return "\n".join(lines)


def draw_edges(ax, tree):
    """Moves as lines (thick dark brown if chosen) and information sets as dashed arcs."""
    nodes = tree["nodes"]
    for e in tree["edges"]:
        a, b = nodes[e["from"]], nodes[e["to"]]
        ax.plot([a["x"], b["x"]], [a["y"], b["y"]], color=CHOSEN if e["chosen"] else EDGE,
                linewidth=3 if e["chosen"] else 1.4, zorder=1)
        ax.text((a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2 + 0.06, e["label"], color=TEXT, fontsize=10,
                ha="center", bbox={"facecolor": BG, "edgecolor": "none", "pad": 1})
    for group in tree["info_sets"]:
        for a, b in zip(group, group[1:]):
            ax.annotate("", xy=(nodes[b]["x"], nodes[b]["y"]), xytext=(nodes[a]["x"], nodes[a]["y"]),
                        arrowprops={"arrowstyle": "-", "color": INFO, "linestyle": "--", "linewidth": 2,
                                    "connectionstyle": "arc3,rad=-0.25"}, zorder=2)


def draw_nodes(ax, tree):
    """Decision nodes as circles (mid-brown ring if in an information set) and leaves as payoff boxes."""
    in_set = info_set_members(tree)
    for history, node in tree["nodes"].items():
        if node["leaf"]:
            ax.text(node["x"], node["y"] - 0.05, node["label"], color=TEXT, fontsize=10, ha="center", va="top",
                    bbox={"facecolor": LEAF, "edgecolor": EDGE, "boxstyle": "round,pad=0.35"}, zorder=3)
        else:
            ring = INFO if history in in_set else RING
            ax.scatter([node["x"]], [node["y"]], s=900, color=NODE, edgecolors=ring, linewidths=2.5, zorder=3)
            ax.text(node["x"], node["y"], node["label"], color=TEXT, fontsize=10, ha="center", va="center", zorder=4)


def draw_png(tree, out):
    """Simple matplotlib drawing from the node coordinates."""
    n_leaves = len([n for n in tree["nodes"].values() if n["leaf"]])
    depth = -min([n["y"] for n in tree["nodes"].values()])
    fig, ax = plt.subplots(figsize=(max(6, 1.25 * n_leaves), 1.5 * depth + 1.4), facecolor=BG)
    draw_edges(ax, tree)
    draw_nodes(ax, tree)
    ax.set_title(tree["title"], color=TEXT, fontsize=12, fontweight="bold")
    ax.set_xlim(-0.8, n_leaves - 0.2)
    ax.set_ylim(-depth - 0.6, 0.5)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, dpi=150, facecolor=BG)
    plt.close(fig)


def all_trees():
    """The five trees of Sections 3A and 3B."""
    table = normal_extensive.load_table()
    seq = normal_extensive.backward_induction(table)
    ch_chosen = {"": seq["p1"], "C": seq["p2_plan"]["C"], "H": seq["p2_plan"]["H"]}
    ch_leaf = {a1 + a2: str(pay) for (a1, a2), pay in table.items()}
    leaves = memory_tree.load_leaves()
    mem_leaf = {history: str(pay) for history, pay in leaves.items()}
    full = memory_tree.solve_full_information(leaves)["choices"]
    sets = memory_tree.SETTINGS
    return {
        "ch_sequential": build_tree("3A Sequential C/H game (backward-induction choices in bold)", ["P1", "P2"],
                                    ["C", "H"], ch_leaf, chosen=ch_chosen),
        "ch_imperfect_info": build_tree("3A Hidden move: P2's information set (dashed)", ["P1", "P2"], ["C", "H"],
                                        ch_leaf, chosen=ch_chosen, info_sets=[["C", "H"]]),
        "memory_full_information": build_tree("3B Full information (backward-induction choices in bold)",
                                              ["P1", "P2", "P1"], ["L", "R"], mem_leaf, chosen=full),
        "memory_forget_own_first_action": build_tree("3B Forget own first action", ["P1", "P2", "P1"], ["L", "R"],
                                                     mem_leaf, info_sets=sets["forget_own_first_action"][1:]),
        "memory_forget_the_stage": build_tree("3B Forget the stage", ["P1", "P2", "P1"], ["L", "R"], mem_leaf,
                                              info_sets=sets["forget_the_stage"]),
    }


def save_all(figures_dir=config.ROOT / "docs" / "report" / "figures"):
    """Write every tree as PNG (report) and return {name: DOT text} (dashboard / JSON)."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    dots = {}
    for name, tree in all_trees().items():
        draw_png(tree, figures_dir / f"tree_{name}.png")
        dots[name] = to_dot(tree)
    return dots
