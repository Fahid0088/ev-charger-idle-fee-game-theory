"""Summaries of visit records and saving of one run (visits.csv, settings.json, summary.json)."""

import csv
import json
from datetime import datetime

import config
from simulator import load_data as ld

# Every visit field saved to visits.csv (brief p3: arrival, start, finish, release, energy, waiting,
# action, idle slots, penalty and utility, plus identifiers).
VISIT_COLUMNS = [
    "request_id", "day", "driver_id", "type", "rule", "charger", "arrival", "departure",
    "request_kwh", "start", "finish", "release", "energy_kwh", "waiting_slots", "action",
    "idle_slots", "penalty", "utility_before_penalty", "utility", "fully_served",
]


def basic_stats(visits):
    """Average waiting, completion, energy, idle use and utility for a list of visits."""
    n = len(visits)
    wait = served = unserved = energy = idle = holds = penalty = before = after = 0
    for v in visits:
        wait += v["waiting_slots"]       # unserved drivers are included (they wait until departure)
        served += 1 if v["fully_served"] else 0
        unserved += 1 if v["start"] is None else 0
        energy += v["energy_kwh"]
        idle += v["idle_slots"]
        holds += 1 if v["idle_slots"] > 0 else 0
        penalty += v["penalty"]
        before += v["utility_before_penalty"]
        after += v["utility"]
    if n == 0:
        return {"n_requests": 0}
    return {
        "n_requests": n, "avg_waiting": round(wait / n, 4), "share_fully_served": round(served / n, 4),
        "n_unserved": unserved, "total_energy_kwh": energy, "total_idle_slots": idle,
        "n_holds": holds, "total_penalty": penalty,
        "total_utility_before_penalty": before, "total_utility_after_penalty": after,
        "avg_utility_before_penalty": round(before / n, 4), "avg_utility_after_penalty": round(after / n, 4),
    }


def select(visits, key, value):
    """Visits whose field `key` equals `value`."""
    return [v for v in visits if v[key] == value]


def summarise(visits):
    """Overall results plus results by driver type and by rule."""
    summary = {"overall": basic_stats(visits), "by_type": {}, "by_rule": {}}
    for driver_type in config.TYPE_WEIGHTS:
        summary["by_type"][driver_type] = basic_stats(select(visits, "type", driver_type))
    for rule in config.RULES:
        summary["by_rule"][rule] = basic_stats(select(visits, "rule", rule))
    return summary


def to_row(visit):
    """One visit as a CSV row; anything that never happened is written as NA."""
    row = {}
    for column in VISIT_COLUMNS:
        value = visit[column]
        row[column] = config.MISSING if value is None else value
    return row


def run_folder(seed, demand, policy, rule_override=None):
    """Where one run is saved: results/runs/... (main) or results/limit_check/... (fixed Hold)."""
    if rule_override:
        return config.RESULTS_DIR / "limit_check" / policy / f"seed_{seed}"
    return config.RESULTS_DIR / "runs" / demand / policy / f"seed_{seed}"


def save_run(visits, settings, summary, folder):
    """Write visits.csv, settings.json and summary.json into one run folder."""
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "visits.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=VISIT_COLUMNS)
        writer.writeheader()
        for v in visits:
            writer.writerow(to_row(v))
    (folder / "settings.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")
    (folder / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


TEXT_COLUMNS = ["request_id", "driver_id", "type", "rule", "charger", "action"]


def read_visits(folder):
    """Read a saved visits.csv back into visit dicts (NA -> None, numbers -> numbers)."""
    visits = []
    for row in ld.read_csv(folder / "visits.csv"):
        visit = {}
        for column, text in row.items():
            if text == config.MISSING:
                visit[column] = None
            elif column == "fully_served":
                visit[column] = text == "True"
            elif column in TEXT_COLUMNS:
                visit[column] = text
            else:
                visit[column] = ld.number(text)
        visits.append(visit)
    return visits


def make_settings(seed, demand, policy, fee, rule_override, folder):
    """Settings and input files used by one run (shown on the results screen)."""
    files = ["sessions_public.csv", "drivers_private.csv", "chargers.csv", "policies.csv", "config.json"]
    return {
        "seed": seed, "demand": demand, "policy": policy, "fee_per_idle_slot": fee,
        "rule_override": rule_override, "chargers": config.N_CHARGERS, "slots": config.N_SLOTS,
        "kwh_per_slot": config.KWH_PER_SLOT, "days": config.LAST_DAY - config.FIRST_DAY + 1,
        "input_files": [ld.file_info(folder / name) for name in files],
        "code_version": config.CODE_VERSION,
        "created_at": datetime.now().isoformat(timespec="seconds"),   # ignored when comparing runs
    }
