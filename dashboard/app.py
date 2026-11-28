"""Streamlit entry point: theme + grouped page navigation.

Run: streamlit run dashboard/app.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for folder in [HERE.parent, HERE]:          # project root (config, simulator, ...) and dashboard/ (theme, ...)
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import streamlit as st

import theme

st.set_page_config(page_title="EV Chargers · Game Theory", page_icon=":material/ev_station:", layout="wide")
theme.register_template()
theme.load_css()
st.logo(str(theme.ASSETS / "logo.svg"), size="large")

PAGES = {
    "Overview": [
        st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    ],
    "Simulation": [
        st.Page("views/simulator.py", title="Simulator Explorer", icon=":material/ev_station:"),
        st.Page("views/comparison.py", title="Policy Comparison P0 vs P1", icon=":material/compare_arrows:"),
        st.Page("views/limit_check.py", title="Limit Check: Fixed Hold", icon=":material/lock_clock:"),
    ],
    "Game Theory": [
        st.Page("views/forms_trees.py", title="Strategic Forms & Trees", icon=":material/account_tree:"),
        st.Page("views/repeated.py", title="Repeated Games", icon=":material/repeat:"),
        st.Page("views/bayesian.py", title="Bayesian Game", icon=":material/casino:"),
        st.Page("views/evolution.py", title="Evolutionary Dynamics", icon=":material/trending_up:"),
    ],
    "Quality": [
        st.Page("views/verification.py", title="Verification Center", icon=":material/verified:"),
        st.Page("views/data_settings.py", title="Data & Settings", icon=":material/dataset:"),
    ],
}

st.navigation(PAGES).run()
