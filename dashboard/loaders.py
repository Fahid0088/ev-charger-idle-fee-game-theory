"""Read the saved files in results/ (the dashboard never recomputes the metrics)."""

import json

import pandas as pd
import streamlit as st

import config
from simulator import metrics

METRIC_LABELS = {
    "avg_waiting": ("Average waiting", "slots"), "share_fully_served": ("Fully served", "share"),
    "n_unserved": ("Unserved visits", "visits"), "total_energy_kwh": ("Energy delivered", "kWh"),
    "total_idle_slots": ("Idle slots", "slots"), "n_holds": ("Hold decisions", "visits"),
    "total_penalty": ("Penalty paid", "points"),
    "avg_utility_before_penalty": ("Utility before penalty", "points/visit"),
    "avg_utility_after_penalty": ("Utility after penalty", "points/visit"),
}


@st.cache_data
def read_csv(relative):
    """A results CSV as a DataFrame ("NA" -> empty), or None if it is missing."""
    path = config.RESULTS_DIR / relative
    if not path.exists():
        return None
    return pd.read_csv(path, keep_default_na=False, na_values=[config.MISSING])


@st.cache_data
def read_json(relative):
    """A results JSON file, or None if it is missing."""
    path = config.RESULTS_DIR / relative
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def run_relative(seed, demand, policy, limit=False):
    """results/-relative folder of one saved run (the same folder the simulator writes)."""
    rule = config.LIMIT_CHECK_RULE if limit else None
    folder = metrics.run_folder(seed, demand, policy, rule)
    return folder.relative_to(config.RESULTS_DIR).as_posix()


def missing(what):
    """Friendly empty state instead of a crash."""
    st.info(f"{what} is not saved yet. Run `python run_all.py` first, then reload this page.")


def files_table(files):
    """Input files (path, rows, sha256) as a table with row counts as text and "NA" for no count."""
    rows = []
    for f in files:
        count = config.MISSING if f["rows"] is None else str(f["rows"])
        rows.append({"path": f["path"], "rows": count, "sha256": f["sha256"]})
    return pd.DataFrame(rows).set_index("path")


def overview_row(table, demand, metric):
    """One row of an overview DataFrame as a dict."""
    rows = table[(table["demand"] == demand) & (table["metric"] == metric)]
    return rows.iloc[0].to_dict()


def is_good(metric, delta):
    """True if a P1 - P0 change helps drivers, False if it hurts, None if there is no change."""
    if delta == 0:
        return None
    return (delta > 0) == config.HIGHER_IS_BETTER[metric]


def good_word(good):
    """better / worse / same, so good and bad are never shown by colour alone."""
    if good is None:
        return "same"
    return "better" if good else "worse"


def change_words(metric, delta, unit, digits=3):
    """'▼ 0.241 slots · better' (arrow = direction, word = good or bad); totals use 1 decimal."""
    good = is_good(metric, delta)
    if good is None:
        return "no change"
    if metric.startswith("total_") or metric.startswith("n_"):
        digits = 1
    arrow = "▲" if delta > 0 else "▼"
    return f"{arrow} {abs(delta):.{digits}f} {unit} · {good_word(good)}"


def fmt(metric, value):
    """Format a saved value for a KPI card (share as %, one-run counts as integers, 5-seed means with 1 decimal)."""
    if metric == "share_fully_served":
        return f"{value:.1%}"
    if metric.startswith("total_") or metric.startswith("n_"):
        if isinstance(value, int):
            return f"{value:,}"
        return f"{value:,.1f}"
    return f"{value:.3f}"


def timeline_rows(day_visits):
    """Charging and idle blocks per charger for the Gantt chart (from the saved visit rows)."""
    blocks = []
    for v in day_visits.to_dict("records"):
        if pd.isna(v["start"]):
            continue
        end_charge = v["finish"] if not pd.isna(v["finish"]) else v["release"]
        blocks.append({"charger": v["charger"], "kind": "charging", "start": v["start"], "end": end_charge, "visit": v})
        if v["idle_slots"] > 0:
            blocks.append({"charger": v["charger"], "kind": "idle", "start": v["finish"], "end": v["release"],
                           "visit": v})
    return blocks


def queue_lengths(day_visits):
    """Drivers waiting in each slot t = 0..15 (arrived, not yet charging, not yet gone)."""
    counts = []
    for t in range(config.N_SLOTS):
        n = 0
        for v in day_visits.to_dict("records"):
            stop = v["departure"] if pd.isna(v["start"]) else v["start"]
            if v["arrival"] <= t < stop:
                n += 1
        counts.append(n)
    return counts
