"""Invariants of one run (brief p6 checks); used by experiments/checks.py and the tests."""

import config


def charger_problems(visits):
    """No charger serves two drivers in the same slot of the same day."""
    busy, problems = set(), []
    for v in visits:
        if v["start"] is None:
            continue
        for slot in range(v["start"], v["release"]):
            key = (v["day"], v["charger"], slot)
            if key in busy:
                problems.append(f"charger used twice: {key}")
            busy.add(key)
    return problems


def energy_problems(visits):
    """Energy only while charging, inside the visit, never more than requested, never while idle."""
    problems = []
    for v in visits:
        if v["energy_kwh"] > v["request_kwh"]:
            problems.append(f"{v['request_id']}: energy above request")
        if v["start"] is None:
            if v["energy_kwh"] != 0:
                problems.append(f"{v['request_id']}: energy without service")
            continue
        charge_end = v["finish"] if v["finish"] is not None else v["release"]
        if not v["arrival"] <= v["start"] < v["release"] <= v["departure"]:
            problems.append(f"{v['request_id']}: outside arrival..departure")
        if v["energy_kwh"] != config.KWH_PER_SLOT * (charge_end - v["start"]):
            problems.append(f"{v['request_id']}: energy not equal to charging slots")
        if v["release"] - charge_end != v["idle_slots"]:
            problems.append(f"{v['request_id']}: idle slots mismatch")
    return problems


def unserved_problems(visits):
    """Every unserved driver still has a waiting cost (departure - arrival > 0)."""
    problems = []
    for v in visits:
        if v["start"] is None and not v["waiting_slots"] == v["departure"] - v["arrival"] > 0:
            problems.append(f"{v['request_id']}: unserved without waiting cost")
    return problems
