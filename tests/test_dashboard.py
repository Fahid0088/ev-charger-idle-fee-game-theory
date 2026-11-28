"""Phase 5 tests: every dashboard page loads, and on-screen numbers equal the saved files."""

import csv
import json

from pathlib import Path

import pytest
import streamlit as st
from streamlit.runtime import pages_manager
from streamlit.testing.v1 import AppTest
from streamlit.util import calc_md5

import config

APP = str(config.ROOT / "dashboard" / "app.py")
PAGES = {
    "views/home.py": "Fair Access to Shared EV Chargers", "views/simulator.py": "Simulator Explorer",
    "views/comparison.py": "Policy Comparison", "views/limit_check.py": "Limit Check",
    "views/forms_trees.py": "Strategic Forms", "views/repeated.py": "Repeated Games",
    "views/bayesian.py": "Bayesian Game", "views/evolution.py": "Evolutionary Dynamics",
    "views/verification.py": "Verification Center", "views/data_settings.py": "Data & Settings",
}


def compile_page(self, script_path):
    """Read a page file directly (Streamlit 1.40's test runner has no page cache and would run an empty page)."""
    return compile(Path(script_path).read_text(encoding="utf-8"), script_path, "exec")


@pytest.fixture(autouse=True)
def real_pages(monkeypatch):
    """Make AppTest execute the st.navigation pages for real."""
    monkeypatch.setattr(pages_manager.PagesManager, "get_page_script_byte_code", compile_page)


def open_page(page):
    """Run the app, switch to one page and return the finished AppTest."""
    app = AppTest.from_file(APP, default_timeout=60)
    app.run()
    app._page_hash = calc_md5(Path(page).stem)   # st.Page is keyed by its url name (the file name), not its path
    app.run()
    return app


def screen_text(app):
    """All markdown on the page joined into one string."""
    return " ".join([m.value for m in app.markdown])


def saved_overview(demand, metric):
    """One row of results/comparison_overview.csv, read with the csv module (independent of the dashboard)."""
    with open(config.RESULTS_DIR / "comparison_overview.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["demand"] == demand and row["metric"] == metric:
                return row
    return None


@pytest.mark.parametrize("page", list(PAGES))
def test_every_page_loads_without_errors(page):
    """No exception on any of the 10 pages, and the page's own title is shown."""
    app = open_page(page)
    assert not app.exception, app.exception
    assert "<h1>" + PAGES[page] in screen_text(app)


def test_home_kpis_match_the_saved_overview():
    """The headline waiting and idle-slot numbers on Home equal comparison_overview.csv."""
    text = screen_text(open_page("views/home.py"))
    wait = saved_overview("medium", "overall.avg_waiting")
    idle = saved_overview("medium", "overall.total_idle_slots")
    assert f"P0 {float(wait['mean_p0']):.3f} → P1" in text and f">{float(wait['mean_p1']):.3f}<" in text
    assert f"{abs(float(wait['mean_delta'])):.3f} slots" in text
    assert f"P0 {float(idle['mean_p0']):,.1f} → P1" in text and f">{float(idle['mean_p1']):,.1f}<" in text


def test_simulator_kpis_match_summary_json():
    """The Simulator Explorer default run (medium, P0, seed 0) shows the saved summary.json numbers."""
    text = screen_text(open_page("views/simulator.py"))
    summary = json.loads((config.RESULTS_DIR / "runs/medium/P0/seed_0/summary.json").read_text(encoding="utf-8"))
    assert f"{summary['overall']['avg_waiting']:.3f}" in text
    assert f"{summary['overall']['total_energy_kwh']:,}" in text


def test_evolution_first_step_is_shown():
    """The 5A hand check 0.48125 appears on the Evolution page."""
    assert "0.48125" in screen_text(open_page("views/evolution.py"))


@pytest.mark.parametrize("page", list(PAGES))
def test_every_page_survives_an_empty_results_folder(page, tmp_path, monkeypatch):
    """With no saved results, each page shows a friendly message instead of crashing."""
    st.cache_data.clear()
    monkeypatch.setattr(config, "RESULTS_DIR", tmp_path)
    app = open_page(page)
    st.cache_data.clear()
    assert not app.exception, app.exception
