"""All constants from the project brief in one place (page numbers refer to the PDF brief)."""

from pathlib import Path

CODE_VERSION = "2026-11-05"   # date of the simulator version; saved in every settings.json

# ---------- Folders ----------
ROOT = Path(__file__).parent
STARTER_DIR = ROOT / "data" / "starter"      # supplied archive, never modified
SEEDS_DIR = ROOT / "data" / "seeds"          # data_seed_0 ... data_seed_4
RESULTS_DIR = ROOT / "results"               # every saved output; the dashboard reads only from here

# ---------- Site and time (p1, p2) ----------
N_CHARGERS = 6           # six identical chargers
CHARGER_KW = 6           # 6 kW each
N_SLOTS = 16             # 16 half-hour slots, boundaries 0..16 = 08:00..16:00
KWH_PER_SLOT = 3         # a charger supplies up to 3 kWh per full slot
N_DRIVERS = 40           # pool of 40 drivers
N_DAYS = 60              # 60 simulated days per demand level
MAX_HOLD = 2             # legal actions after a full charge: Release, Hold 1, Hold 2

# ---------- Policies (p1): same FCFS queue order, different idle fee ----------
POLICIES = {"P0": 0, "P1": 2}    # F = penalty points per idle slot

# ---------- Driver types and weights (p2); labels exactly as in drivers_private.csv ----------
TYPE_WEIGHTS = {
    "urgent":   {"v": 3, "w": 3, "h": 1},
    "flexible": {"v": 2, "w": 1, "h": 2},
}
RULES = ["release", "hold", "reciprocal", "fee_aware"]
FIRST_DAY, LAST_DAY = 1, 60    # sessions_public.csv numbers days 1..60
RECIPROCAL_MAX_WAIT = 2  # Reciprocal: last visit "good" if fully served with at most 2 waiting slots

# ---------- Experiments (p3) ----------
DEMANDS = ["low", "medium", "high"]
DEMAND_REQUESTS = {"low": 720, "medium": 1440, "high": 2160}   # total 4,320 requests
SEEDS = [0, 1, 2, 3, 4]
URGENT_PRIOR = 0.30                  # --urgent-prior used when generating the seed data
LIMIT_CHECK_DEMAND = "medium"        # limit check: everyone forced to the fixed Hold rule
LIMIT_CHECK_RULE = "hold"
MISSING = "NA"                       # written when service never starts or finishes

# ---------- Comparison (p3): metrics compared P1 vs P0, and which direction is better for drivers ----------
COMPARE_GROUPS = ["overall", "urgent", "flexible", "release", "hold", "reciprocal", "fee_aware"]
HIGHER_IS_BETTER = {
    "avg_waiting": False, "share_fully_served": True, "n_unserved": False, "total_energy_kwh": True,
    "total_idle_slots": False, "n_holds": False, "total_penalty": False,
    "avg_utility_before_penalty": True, "avg_utility_after_penalty": True,
}
DETERMINISM_RECHECKS = [(0, "low", "P0"), (2, "medium", "P1"), (4, "high", "P1")]

# ---------- Small C/H teaching game (p4); first payoff belongs to P1 ----------
CH_TABLE = {
    ("C", "C"): (4, 4),
    ("C", "H"): (0, 6),
    ("H", "C"): (6, 0),
    ("H", "H"): (1, 1),
}

# ---------- Mixed vs behavioral (p4, 3C): P1 payoffs when P2 is fixed to L ----------
MEMORY_P1_PAYOFFS = {"LL": 1, "LR": 8, "RL": 6, "RR": 2}

# ---------- Repeated game (p5, 4A) ----------
DELTAS_TO_COMPARE = [0.2, 0.5]
FINITE_ROUNDS = 3

# ---------- Bayesian game (p5, 4B) ----------
BAYES_URGENT_PROB = 0.30
BAYES_FEE = 1.5
BAYES_FLEXIBLE_BONUS = 1

# ---------- Evolutionary game (p6, 5A) ----------
EVO_START = 0.5
EVO_STEPS = 30
EVO_RATE = 0.05
EVO_FEES = [0, 2]

# ---------- Visual palette: one light brown palette on white, used by the screen, the figures and the report ----------
PALETTE = {
    "white": "#FFFFFF", "text": "#1E0A04", "heading": "#351808", "accent": "#4E2D1C", "strong": "#604030",
    "mid": "#6E4331", "tint45": "#BEAAA2", "tint25": "#DBD0CC", "tint10": "#F1ECEA", "tint05": "#F8F5F4",
}
MEANING = {
    "P0": "#BEAAA2", "P1": "#351808", "urgent": "#1E0A04", "flexible": "#BEAAA2", "charging": "#6E4331",
    "idle": "#1E0A04", "waiting": "#DBD0CC", "C": "#BEAAA2", "H": "#1E0A04",
}
