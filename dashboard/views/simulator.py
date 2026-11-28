"""Page 2: Simulator Explorer: one saved run, its settings, KPIs, charger timeline and every visit."""

import pandas as pd
import streamlit as st

import charts
import config
import loaders
import theme
from simulator import metrics, queue_sim

KPIS = ["avg_waiting", "share_fully_served", "total_energy_kwh", "total_idle_slots",
        "avg_utility_before_penalty", "avg_utility_after_penalty"]
TYPE_METRICS = ["avg_waiting", "share_fully_served", "avg_utility_before_penalty", "avg_utility_after_penalty"]


def controls():
    """Sidebar choices: demand, policy, seed and day."""
    with st.sidebar:
        st.markdown("### Run to explore")
        demand = st.selectbox("Demand level", config.DEMANDS, index=1)
        policy = st.radio("Policy", list(config.POLICIES), horizontal=True,
                          format_func=lambda p: f"{p} (F = {config.POLICIES[p]})")
        seed = st.selectbox("Seed", config.SEEDS)
        day = st.slider("Day for the timeline", config.FIRST_DAY, config.LAST_DAY, 1)
    return demand, policy, seed, day


def run_button(demand, policy, seed):
    """Re-run this configuration with the same simulator functions, save, then reload from the files."""
    if st.sidebar.button("Run this configuration", type="primary", use_container_width=True):
        with st.spinner("Running 60 days..."):
            visits, settings = queue_sim.run_policy(seed, demand, policy)
            folder = metrics.run_folder(seed, demand, policy)
            metrics.save_run(visits, settings, metrics.summarise(visits), folder)
        st.cache_data.clear()
        st.rerun()
    st.sidebar.caption("Results are deterministic: a re-run rewrites the same numbers (only the timestamp changes).")


def settings_card(settings):
    """Settings used + input files with row counts and hashes."""
    theme.html(theme.badge(settings["policy"], settings["policy"].lower()) +
               theme.badge(f"fee {settings['fee_per_idle_slot']} / idle slot") +
               theme.badge(f"{settings['demand']} demand") + theme.badge(f"seed {settings['seed']}") +
               theme.badge(f"{settings['chargers']} chargers · {settings['slots']} slots · "
                           f"{settings['kwh_per_slot']} kWh/slot · {settings['days']} days") +
               theme.badge(f"code {settings['code_version']} · saved {settings['created_at']}"))
    with st.expander("Input files used (path, rows, sha256)"):
        st.table(loaders.files_table(settings["input_files"]))


def kpis(summary):
    """Six KPI cards from summary.json (overall)."""
    cards = []
    for metric in KPIS:
        label, unit = loaders.METRIC_LABELS[metric]
        cards.append(theme.kpi_card(label, loaders.fmt(metric, summary["overall"][metric]), unit))
    theme.kpi_row(cards)


def by_type(summary):
    """By-type table (metrics as rows, values exactly as saved) and grouped bars (Urgent vs Flexible)."""
    rows = []
    for metric in ["n_requests"] + TYPE_METRICS + ["total_idle_slots", "total_penalty"]:
        rows.append({"metric": metric, "urgent": str(summary["by_type"]["urgent"][metric]),
                     "flexible": str(summary["by_type"]["flexible"][metric])})
    st.table(pd.DataFrame(rows).set_index("metric"))
    st.plotly_chart(charts.type_bars(summary["by_type"], TYPE_METRICS), use_container_width=True)
    theme.what_it_shows("how the two driver types fare in this run (waiting in slots, utility in points per visit).")


def timeline(visits, day):
    """The star visual: charger Gantt + queue-length step chart for one day."""
    today = visits[visits["day"] == day]
    st.plotly_chart(charts.gantt(loaders.timeline_rows(today)), use_container_width=True)
    theme.what_it_shows("each charger's day: solid brown = charging, dark hatched = idle hold. "
                        "Hover a block for the driver, type, rule and energy.")
    st.plotly_chart(charts.queue_chart(loaders.queue_lengths(today)), use_container_width=True)
    theme.what_it_shows("how many drivers are waiting in each half-hour slot (unserved drivers wait until they leave).")
    served = int(today["start"].notna().sum())
    st.caption(f"Day {day}: {len(today)} requests, {served} started charging, {len(today) - served} never started.")


def visit_table(visits, folder):
    """Filterable visit table with a CSV download of the saved file."""
    a, b, c = st.columns(3)
    types = a.multiselect("Type", sorted(visits["type"].unique()), default=sorted(visits["type"].unique()))
    rules = b.multiselect("Rule", config.RULES, default=config.RULES)
    actions = c.multiselect("Action", sorted(visits["action"].fillna("NA").unique()),
                            default=sorted(visits["action"].fillna("NA").unique()))
    keep = visits["type"].isin(types) & visits["rule"].isin(rules) & visits["action"].fillna("NA").isin(actions)
    shown = visits[keep]
    st.dataframe(shown, use_container_width=True, hide_index=True, height=360)
    st.caption(f"{len(shown)} of {len(visits)} visits shown. Empty cells are saved as \"NA\" in the file.")
    st.download_button("Download visits.csv", (config.RESULTS_DIR / folder / "visits.csv").read_bytes(),
                       file_name=folder.replace("/", "_") + "_visits.csv", mime="text/csv")


demand, policy, seed, day = controls()
run_button(demand, policy, seed)
theme.hero("Simulator Explorer", f"{demand.title()} demand · {policy} · seed {seed}. "
           "Every number on this page is read from the saved run folder.", "Simulation · one run")

folder = loaders.run_relative(seed, demand, policy)
summary, settings = loaders.read_json(folder + "/summary.json"), loaders.read_json(folder + "/settings.json")
visits = loaders.read_csv(folder + "/visits.csv")
if summary is None or settings is None or visits is None:
    loaders.missing(f"results/{folder}")
    st.stop()

theme.section_title("Settings used", f"results/{folder}/settings.json")
settings_card(settings)
theme.section_title("Run totals (60 days)", f"results/{folder}/summary.json")
kpis(summary)
theme.section_title(f"Day {day}: who used which charger", "The event order of the brief, replayed from visits.csv.")
timeline(visits, day)
theme.section_title("By driver type")
by_type(summary)
theme.section_title("Every visit", "Arrival, start, finish, release, energy, waiting, action, idle slots, "
                    "penalty, utility.")
visit_table(visits, folder)
