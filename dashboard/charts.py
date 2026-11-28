"""Plotly figure builders for the simulation pages (styled by the ev_light template)."""

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import config
import loaders
from theme import COLORS, MEANING, style_fig

EDGE = {"color": COLORS["muted"], "width": 1}               # a thin dark outline keeps light bars visible on white
SLOT_TICKS = list(range(0, config.N_SLOTS + 1, 2))


def slot_labels():
    """Clock labels for boundaries 0..16 (08:00 .. 16:00, every hour)."""
    labels = []
    for t in SLOT_TICKS:
        minutes = 8 * 60 + 30 * t
        labels.append(f"{minutes // 60:02d}:{minutes % 60:02d}")
    return labels


def time_axis(fig):
    """Put slot boundaries 0..16 with clock labels on the x axis."""
    fig.update_xaxes(range=[0, config.N_SLOTS], tickvals=SLOT_TICKS, ticktext=slot_labels())


def gantt(blocks):
    """Charger timeline: one row per charger, charging (mid brown) and idle hold (dark, hatched) blocks."""
    fig = go.Figure()
    for kind, name in [("charging", "Charging"), ("idle", "Idle hold")]:
        rows = [b for b in blocks if b["kind"] == kind]
        hover = []
        for b in rows:
            v = b["visit"]
            hover.append(f"<b>{v['driver_id']}</b> · {v['type']} · {v['rule']}<br>{name}: slots {int(b['start'])}"
                         f"–{int(b['end'])}<br>energy {int(v['energy_kwh'])} of {int(v['request_kwh'])} kWh"
                         f"<br>action {v['action'] if isinstance(v['action'], str) else 'none (incomplete)'}")
        fig.add_bar(y=[b["charger"] for b in rows], x=[b["end"] - b["start"] for b in rows],
                    base=[b["start"] for b in rows], orientation="h", name=name, hovertext=hover,
                    hoverinfo="text", marker=bar_marker(kind),
                    text=[b["visit"]["driver_id"] for b in rows], textposition="inside",
                    insidetextanchor="middle", textfont={"color": COLORS["bg"], "size": 11})
    chargers = [f"C{i:02d}" for i in range(1, config.N_CHARGERS + 1)]
    fig.update_yaxes(categoryorder="array", categoryarray=list(reversed(chargers)), title="Charger")
    fig.update_layout(barmode="overlay", bargap=0.25,
                      legend={"orientation": "h", "y": 1.12, "x": 1, "xanchor": "right"})
    time_axis(fig)
    return style_fig(fig, "Charger timeline for the chosen day", "Time of day (half-hour slots)", "Charger", 380)


def bar_marker(kind):
    """Charging = solid mid brown; idle hold = dark with a diagonal hatch (never colour alone)."""
    if kind == "idle":
        return {"color": MEANING["idle"], "line": {"color": COLORS["bg"], "width": 2},
                "pattern": {"shape": "/", "fgcolor": COLORS["accent_2"], "size": 6, "fillmode": "overlay"}}
    return {"color": MEANING["charging"], "line": {"color": COLORS["bg"], "width": 2}}


def queue_chart(counts):
    """Step chart: how many drivers wait in each slot."""
    x = list(range(config.N_SLOTS + 1))
    fig = go.Figure(go.Scatter(x=x, y=counts + [counts[-1]], line_shape="hv", fill="tozeroy", name="Waiting",
                               line={"color": COLORS["mid"], "width": 2}, fillcolor=MEANING["waiting"],
                               hovertemplate="slot %{x}: %{y} waiting<extra></extra>"))
    time_axis(fig)
    return style_fig(fig, "Queue length", "Time of day (half-hour slots)", "Drivers waiting", 230)


def type_bars(by_type, metrics):
    """Grouped bars: Urgent vs Flexible for a few saved metrics (one small panel each)."""
    fig = make_subplots(rows=1, cols=len(metrics), subplot_titles=[loaders.METRIC_LABELS[m][0] for m in metrics])
    for i, metric in enumerate(metrics, 1):
        for driver_type in ["urgent", "flexible"]:
            value = by_type[driver_type][metric]
            fig.add_bar(x=[driver_type.title()], y=[value], name=driver_type.title(), showlegend=i == 1,
                        marker={"color": MEANING[driver_type], "line": EDGE}, text=[loaders.fmt(metric, value)],
                        textposition="outside", cliponaxis=False, hovertemplate=f"{driver_type}: %{{y}}<extra></extra>",
                        row=1, col=i)
    fig.update_layout(legend={"orientation": "h", "y": -0.15})
    return style_fig(fig, "Results by driver type", "", "", 330)


def dumbbell(pairs, metric):
    """Matched seeds: one line per seed from P0 to P1."""
    label, unit = loaders.METRIC_LABELS[metric.split(".")[1]]
    fig = go.Figure()
    for row in pairs.to_dict("records"):
        fig.add_scatter(x=[row["p0"], row["p1"]], y=[f"seed {row['seed']}"] * 2, mode="lines", showlegend=False,
                        line={"color": COLORS["border"], "width": 4}, hoverinfo="skip")
    for policy in ["P0", "P1"]:
        fig.add_scatter(x=pairs[policy.lower()], y=[f"seed {s}" for s in pairs["seed"]], mode="markers", name=policy,
                        marker={"color": MEANING[policy], "size": 13, "line": {"color": COLORS["muted"], "width": 1}},
                        hovertemplate=f"{policy}: %{{x}} {unit}<extra></extra>")
    fig.update_layout(legend={"orientation": "h", "y": 1.15, "x": 1, "xanchor": "right"})
    return style_fig(fig, f"{label}: P0 → P1 in each seed", f"{label} ({unit})", "", 300)


def delta_bars(overview, demand):
    """Mean change P1 - P0 as % of the P0 mean, with the min–max range across seeds."""
    rows = []
    for metric in config.HIGHER_IS_BETTER:
        r = loaders.overview_row(overview, demand, "overall." + metric)
        if r["mean_p0"] != 0:                  # a % of zero is undefined (the penalty is 0 under P0)
            rows.append((metric, r))
    pct = [100 * r["mean_delta"] / r["mean_p0"] for m, r in rows]
    plus = [100 * (r["max_delta"] - r["mean_delta"]) / abs(r["mean_p0"]) for m, r in rows]
    minus = [100 * (r["mean_delta"] - r["min_delta"]) / abs(r["mean_p0"]) for m, r in rows]
    words, names = [], []
    for metric, r in rows:
        label, unit = loaders.METRIC_LABELS[metric]
        words.append(loaders.change_words(metric, r["mean_delta"], unit))
        names.append(f"{label}<br><span style='font-size:11px'>{words[-1]}</span>")   # the word sits on the axis
    fig = go.Figure(go.Bar(y=names, x=pct, orientation="h", marker={"color": COLORS["mid"]}, hovertext=words,
                           hoverinfo="text", error_x={"type": "data", "array": plus, "arrayminus": minus,
                                                      "color": COLORS["text"], "thickness": 1.5}))
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(margin={"l": 210, "r": 30})
    return style_fig(fig, "Mean change P1 − P0 (bar) and range over 5 seeds (whisker)",
                     "Change as % of the P0 mean", "", 400)


def type_delta_bars(overview, demand, metrics):
    """Urgent vs Flexible mean change with min–max whiskers, one panel per metric."""
    fig = make_subplots(rows=1, cols=len(metrics), subplot_titles=[loaders.METRIC_LABELS[m][0] for m in metrics])
    for i, metric in enumerate(metrics, 1):
        for driver_type in ["urgent", "flexible"]:
            r = loaders.overview_row(overview, demand, f"{driver_type}.{metric}")
            fig.add_bar(x=[driver_type.title()], y=[r["mean_delta"]], name=driver_type.title(), showlegend=i == 1,
                        marker={"color": MEANING[driver_type], "line": EDGE},
                        error_y={"type": "data", "array": [r["max_delta"] - r["mean_delta"]],
                                 "arrayminus": [r["mean_delta"] - r["min_delta"]], "color": COLORS["text"]},
                        hovertext=[loaders.change_words(metric, r["mean_delta"], loaders.METRIC_LABELS[metric][1])],
                        hoverinfo="text", row=1, col=i)
    fig.update_layout(legend={"orientation": "h", "y": -0.15})
    return style_fig(fig, "Change P1 − P0 by driver type (mean, min–max)", "", "Change", 340)


def absolute(rows):
    """Size of each change (the heatmap shades by size; the sign is written in the cell)."""
    out = []
    for row in rows:
        out.append([abs(value) for value in row])
    return out


def heatmap(overview):
    """Demand × metric: size of the mean change as % of P0 (white = none, dark = large); text = sign + meaning."""
    metrics = [m for m in config.HIGHER_IS_BETTER if m != "total_penalty"]
    z, text = [], []
    for demand in config.DEMANDS:
        z_row, text_row = [], []
        for metric in metrics:
            r = loaders.overview_row(overview, demand, "overall." + metric)
            pct = 100 * r["mean_delta"] / r["mean_p0"]
            good = loaders.is_good(metric, r["mean_delta"])
            z_row.append(pct)
            text_row.append(f"{pct:+.1f}%<br>{loaders.good_word(good)}")
        z.append(z_row)
        text.append(text_row)
    names = [loaders.METRIC_LABELS[m][0] for m in metrics]
    fig = go.Figure(go.Heatmap(z=absolute(z), x=names, y=config.DEMANDS, zmin=0, xgap=3, ygap=3, customdata=z,
                               colorscale=[[0, COLORS["bg"]], [0.5, COLORS["accent_2"]], [1, COLORS["mid"]]],
                               colorbar={"title": "size of change<br>(% of P0)"},
                               hovertemplate="%{y} · %{x}: %{customdata:+.2f}%<extra></extra>"))
    for i, demand in enumerate(config.DEMANDS):
        for j, name in enumerate(names):
            ink = COLORS["bg"] if abs(z[i][j]) > 30 else COLORS["text"]      # white on dark cells, dark on light
            fig.add_annotation(x=name, y=demand, text=text[i][j], showarrow=False, font={"color": ink, "size": 11})
    return style_fig(fig, "Every demand level at a glance: mean change P1 − P0", "", "Demand", 330)
