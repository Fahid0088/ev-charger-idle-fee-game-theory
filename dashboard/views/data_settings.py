"""Page 10: Data & Settings: input files with hashes, data previews, constants and saved result files."""

import pandas as pd
import streamlit as st

import config
import loaders
import theme
from simulator import load_data as ld

INPUTS = ["sessions_public.csv", "drivers_private.csv", "chargers.csv", "policies.csv", "config.json"]
RESULT_FILES = ["all_summaries.csv", "comparison_overview.csv", "paired_comparison.csv", "winners_losers.csv",
                "driver_changes.csv", "limit_check_overview.csv", "limit_check_comparison.csv", "key_findings.json",
                "checks_report.json", "input_checks.json", "mini_case_check.json", "game_theory/game_theory.json",
                "game_theory/evolutionary.csv"]


@st.cache_data
def input_files(seed):
    """Path, rows and sha256 of the five input files of one seed folder."""
    rows = []
    for name in INPUTS:
        path = ld.seed_folder(seed) / name
        if path.exists():
            rows.append(ld.file_info(path))
    return loaders.files_table(rows)


@st.cache_data
def preview(seed, name):
    """A data file of one seed as a DataFrame."""
    return pd.read_csv(ld.seed_folder(seed) / name, keep_default_na=False)


def constants():
    """Every UPPER_CASE constant in config.py (paths shown relative to the project)."""
    rows = []
    for name in dir(config):
        value = getattr(config, name)
        if name.isupper() and name != "ROOT":
            if hasattr(value, "as_posix"):                      # a path: show it relative to the project
                value = value.as_posix().replace(config.ROOT.as_posix() + "/", "")
            rows.append({"constant": name, "value": str(value)})
    return pd.DataFrame(rows)


def downloads():
    """One download button per saved result file."""
    for name in RESULT_FILES:
        path = config.RESULTS_DIR / name
        if path.exists():
            st.download_button(f"⬇ {name}", path.read_bytes(), file_name=name.replace("/", "_"),
                               use_container_width=True)
        else:
            st.caption(f"{name}: not saved yet")


theme.hero("Data & Settings", "The exact inputs, constants and saved outputs behind every number in the dashboard.",
           "Quality · data")
seed = st.selectbox("Seed folder", config.SEEDS, format_func=lambda s: f"data/seeds/data_seed_{s}")
if not ld.seed_folder(seed).exists():
    loaders.missing(f"data/seeds/data_seed_{seed}")
    st.stop()

theme.section_title("Input files", "sha256 (first 16 characters) — P0 and P1 read the same files within a seed.")
st.table(input_files(seed))

theme.section_title("Data previews")
tabs = st.tabs(["Sessions (public)", "Drivers (private)", "Chargers", "Policies"])
with tabs[0]:
    sessions = preview(seed, "sessions_public.csv")
    demand = st.radio("Demand", config.DEMANDS, index=1, horizontal=True)
    rows = sessions[sessions["scenario"] == demand]
    st.dataframe(rows, use_container_width=True, hide_index=True, height=320)
    st.caption(f"{len(rows)} requests at {demand} demand ({config.DEMAND_REQUESTS[demand]} expected), 60 days.")
with tabs[1]:
    drivers = preview(seed, "drivers_private.csv")
    st.dataframe(drivers, use_container_width=True, hide_index=True, height=320)
    st.caption("Private: the simulator gives each rule only its own row (checked on the Verification page).")
with tabs[2]:
    st.table(preview(seed, "chargers.csv"))
with tabs[3]:
    st.table(preview(seed, "policies.csv"))
    st.caption("Only P0 (fee 0) and P1 (fee 2) are used; P2/P3 are out of scope.")

left, right = st.columns([3, 2])
with left:
    theme.section_title("Constants (config.py)")
    st.dataframe(constants(), use_container_width=True, hide_index=True, height=420)
with right:
    theme.section_title("Saved result files", "Everything lives in results/. Rebuild with `python run_all.py`.")
    downloads()
    theme.info_box("Re-run the whole study: <code>python run_all.py</code> (9 steps, about 8 seconds). "
                   "Start this screen: <code>streamlit run dashboard/app.py</code>.", "info", "Repeat the work")
