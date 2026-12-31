"""Paths, constants and model parameters shared by all pipeline stages."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data" / "raw"
PROCESSED_DIR = REPO_ROOT / "data" / "processed"
JSON_DIR = REPO_ROOT / "data" / "json"
FIXTURES_PATH = REPO_ROOT / "new_matchday.csv"

# Raw files 10_11 ... 25_26. Season 2010 means 2010/11.
FIRST_SEASON = 2010
LAST_SEASON = 2025

# Everything before VAL_SEASON is training data, everything after it is test data.
VAL_SEASON = 2023

# Fixture download (OpenLigaDB)
DEFAULT_SEASON = 2026
DEFAULT_BASE_URL = "https://api.openligadb.de/getmatchdata/bl1"

TARGET_COLS = ["GoalsFor_Home", "GoalsFor_Away"]

# Only known after the match (or pure metadata), so never a model input.
NON_FEATURE_COLS = ["Date", "Div"] + [
    f"{col}_{venue}"
    for venue in ("Home", "Away")
    for col in (
        "Result",
        "GoalsForHT",
        "HTResult",
        "TeamShots",
        "TeamShotsOnTarget",
        "TeamCorners",
        "TeamFouls",
        "TeamYellow",
        "TeamRed",
        "PointsFor",
    )
]

MODEL_PARAMS = {
    "Home": {
        "objective": "count:poisson",
        "n_estimators": 275,
        "max_depth": 6,
        "learning_rate": 0.01,
        "subsample": 0.872,
        "colsample_bytree": 0.605,
        "min_child_weight": 1,
        "gamma": 2.54,
        "reg_alpha": 0.202,
        "reg_lambda": 8.35,
        "enable_categorical": True,
    },
    "Away": {
        "objective": "count:poisson",
        "n_estimators": 274,
        "max_depth": 3,
        "learning_rate": 0.034,
        "subsample": 0.624,
        "colsample_bytree": 0.622,
        "min_child_weight": 2,
        "gamma": 0.0133,
        "reg_alpha": 0.449,
        "reg_lambda": 2.53,
        "enable_categorical": True,
    },
}

# data/raw name -> OpenLigaDB name
TEAM_MAP = {
    "Bayern Munich": "FC Bayern München",
    "Ein Frankfurt": "Eintracht Frankfurt",
    "Leverkusen": "Bayer 04 Leverkusen",
    "Freiburg": "SC Freiburg",
    "Union Berlin": "1. FC Union Berlin",
    "Mainz": "1. FSV Mainz 05",
    "M'gladbach": "Borussia Mönchengladbach",
    "Hamburg": "Hamburger SV",
    "Werder Bremen": "SV Werder Bremen",
    "Hoffenheim": "TSG Hoffenheim",
    "Augsburg": "FC Augsburg",
    "Stuttgart": "VfB Stuttgart",
    "Dortmund": "Borussia Dortmund",
    "FC Koln": "1. FC Köln",
    "Elversberg": "SV 07 Elversberg",
    "Schalke 04": "FC Schalke 04",
    "Paderborn": "SC Paderborn 07",
    "RB Leipzig": "RB Leipzig",
}
REVERSE_MAP = {full: short for short, full in TEAM_MAP.items()}
