"""Page 9: Verification Center: every saved check as PASS/FAIL, the mini case per driver, the golden values."""

import pandas as pd
import streamlit as st

import loaders
import theme

FIELDS = ["start", "finish", "release", "wait_slots", "utility"]


def check_grid(checks, detail_key):
    """PASS/FAIL cards for a list of {check, passed, detail} rows."""
    cards = []
    for c in checks:
        mark = theme.pass_badge(c["passed"])
        cards.append(f'<div class="card"><div class="check-card"><h4>{c["check"]}</h4>{mark}</div>'
                     f'<div class="detail">{c.get(detail_key, "")}</div></div>')
    theme.html('<div class="card-grid">' + "".join(cards) + "</div>")


def count_badges(groups):
    """'n / n PASS' summary for each group of checks."""
    parts = ""
    for name, checks in groups:
        passed = len([c for c in checks if c["passed"]])
        parts += theme.badge(f"{name}: {passed}/{len(checks)} PASS", "pass" if passed == len(checks) else "fail")
    theme.html(parts)


def mini_case_table(scenario):
    """Expected vs got per driver (A, B, C) plus the totals."""
    rows, totals = {}, []
    for r in scenario["rows"]:
        if "." in r["item"]:
            driver, field = r["item"].split(".")
            rows.setdefault(driver, {"driver": driver})
            rows[driver][field] = f"{r['got']} (expected {r['expected']}) {'✓' if r['ok'] else '✗'}"
        else:
            mark = "✓" if r["ok"] else "✗"
            totals.append({"total": r["item"], "expected": r["expected"], "got": r["got"], "ok": mark})
    st.table(pd.DataFrame(list(rows.values())).set_index("driver")[FIELDS])
    st.table(pd.DataFrame(totals).set_index("total"))


theme.hero("Verification Center", "Every check the brief asks for, read from the saved reports. Nothing here is "
           "re-run in the browser.", "Quality · checks")
report, inputs = loaders.read_json("checks_report.json"), loaders.read_json("input_checks.json")
mini, gt = loaders.read_json("mini_case_check.json"), loaders.read_json("game_theory/game_theory.json")
if report is None or inputs is None or mini is None or gt is None:
    loaders.missing("The check reports")
    st.stop()

groups = [("Experiment checks", report), ("Golden values", gt["golden_checks"])]
for name, checks in inputs.items():
    groups.append((f"Inputs {name}", checks))
count_badges(groups)

theme.section_title("Experiment checks (40 runs)", "results/checks_report.json")
check_grid(report, "detail")

theme.section_title("Mini case: 1 charger, end boundary 6, P0",
                    "results/mini_case_check.json vs mini_case_expected.json")
tabs = st.tabs(["Everyone releases", "A holds one slot"])
for tab, key in zip(tabs, ["all_release", "A_holds_one_slot"]):
    with tab:
        theme.html(theme.pass_badge(mini[key]["passed"]))
        mini_case_table(mini[key])

theme.section_title("Game-theory golden values", "results/game_theory/game_theory.json → golden_checks")
golden = []
for g in gt["golden_checks"]:
    golden.append({"check": g["check"], "expected": str(g["expected"]), "got": str(g["got"]),
                   "result": "PASS" if g["passed"] else "FAIL"})
st.dataframe(pd.DataFrame(golden), use_container_width=True, hide_index=True, height=420)

theme.section_title("Input checks", "results/input_checks.json (the starter data and each seed folder)")
for name, checks in inputs.items():
    with st.expander(f"{name}: {len([c for c in checks if c['passed']])}/{len(checks)} PASS"):
        check_grid(checks, "message")
