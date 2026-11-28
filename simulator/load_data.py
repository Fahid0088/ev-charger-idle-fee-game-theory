"""Read the CSV/JSON input files into plain lists and dicts."""

import csv
import hashlib
import json

import config


def number(text):
    """Turn '3' into 3 and '1.5' into 1.5 (keeps saved results tidy)."""
    value = float(text)
    if value.is_integer():
        return int(value)
    return value


def read_csv(path):
    """Read a CSV file into a list of dicts (all values are text)."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_sessions(folder, demand):
    """Return the public requests of one demand level, sorted by day, arrival and driver."""
    sessions = []
    for row in read_csv(folder / "sessions_public.csv"):
        if row["scenario"] != demand:
            continue
        sessions.append({
            "request_id": row["request_id"],
            "day": int(row["day"]),
            "driver_id": row["driver_id"],
            "arrival": int(row["arrival_slot"]),
            "departure": int(row["departure_slot"]),
            "request_kwh": int(row["requested_kwh"]),
        })
    sessions.sort(key=sort_key)
    return sessions


def sort_key(s):
    """Queue order used everywhere: day, then arrival time, then driver ID."""
    return (s["day"], s["arrival"], s["driver_id"])


def load_drivers(folder):
    """Return the private table {driver_id: {type, v, w, h, rule}} (evaluator use only)."""
    drivers = {}
    for row in read_csv(folder / "drivers_private.csv"):
        drivers[row["driver_id"]] = {
            "type": row["private_type"],
            "v": number(row["value_per_kwh"]),
            "w": number(row["wait_cost_per_slot"]),
            "h": number(row["idle_benefit_per_slot"]),
            "rule": row["private_strategy"],
        }
    return drivers


def load_policies(folder):
    """Return {policy_id: fee per idle slot} for the policies this project uses (P0, P1)."""
    fees = {}
    for row in read_csv(folder / "policies.csv"):
        if row["policy_id"] in config.POLICIES:
            fees[row["policy_id"]] = number(row["fee_per_idle_slot"])
    return fees


def load_chargers(folder):
    """Return the list of charger IDs with their power in kW."""
    return [(r["charger_id"], float(r["power_kw"])) for r in read_csv(folder / "chargers.csv")]


def load_json(path):
    """Read one JSON file."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_mini_case():
    """Return (public rows, private table, expected JSON) of the supplied mini case."""
    folder = config.STARTER_DIR
    public = []
    for row in read_csv(folder / "mini_case_public.csv"):
        public.append({
            "request_id": row["request_id"], "day": 1, "driver_id": row["driver_id"],
            "arrival": int(row["arrival_slot"]), "departure": int(row["departure_slot"]),
            "request_kwh": int(row["requested_kwh"]),
        })
    private = {}
    for row in read_csv(folder / "mini_case_private.csv"):
        private[row["driver_id"]] = {
            "type": row["private_type"], "v": number(row["value_per_kwh"]),
            "w": number(row["wait_cost_per_slot"]), "h": number(row["idle_benefit_per_slot"]),
            "rule": "release",
        }
    return public, private, load_json(folder / "mini_case_expected.json")


def file_info(path):
    """Return path, number of data rows and a short sha256 hash (shown as 'input files used')."""
    data = path.read_bytes()
    rows = data.count(b"\n") - 1 if path.suffix == ".csv" else None
    return {"path": path.relative_to(config.ROOT).as_posix(), "rows": rows,
            "sha256": hashlib.sha256(data).hexdigest()[:16]}


def seed_folder(seed):
    """Folder of one generated seed data set."""
    return config.SEEDS_DIR / f"data_seed_{seed}"
