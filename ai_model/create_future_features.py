from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from ai_model.feature_engineering import build_features

REPO_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = REPO_ROOT / "data" / "processed"

team_map = {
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
reverse_map = {full: short for short, full in team_map.items()}


def get_next_matchday(schedule: pd.DataFrame, d1: pd.DataFrame, d2: pd.DataFrame) -> pd.DataFrame:
    """Keep only the next not-yet-played matchday in the full fixture list."""
    last_known_date = pd.concat(
        [
            pd.to_datetime(d1["Date"], format="mixed", dayfirst=True),
            pd.to_datetime(d2["Date"], format="mixed", dayfirst=True),
        ]
    ).max()

    upcoming = schedule[schedule["Date"] > last_known_date].copy()
    next_matchday_num = upcoming["Matchday_Home"].min()
    return upcoming[upcoming["Matchday_Home"] == next_matchday_num].copy()


def to_raw_schema(next_matchday: pd.DataFrame, raw_columns: pd.Index) -> pd.DataFrame:
    df = next_matchday.rename(columns={"Team_Home": "HomeTeam", "Team_Away": "AwayTeam"})
    df["HomeTeam"] = df["HomeTeam"].replace(reverse_map)
    df["AwayTeam"] = df["AwayTeam"].replace(reverse_map)
    df["Div"] = "D1"

    for col in raw_columns:
        if col not in df.columns:
            df[col] = np.nan

    return df[raw_columns]


def sanity_check_teams(next_matchday_raw: pd.DataFrame, d1: pd.DataFrame, d2: pd.DataFrame) -> None:
    raw_teams = set(d1["HomeTeam"]) | set(d1["AwayTeam"]) | set(d2["HomeTeam"]) | set(d2["AwayTeam"])
    new_teams = set(next_matchday_raw["HomeTeam"]) | set(next_matchday_raw["AwayTeam"])
    unmatched = new_teams - raw_teams
    if unmatched:
        print(f"WARNING: unknown teams after mapping; rolling features will be NaN: {unmatched}")


def generate_future_features(matchday: int = 1) -> pd.DataFrame:
    d1 = pd.read_csv(PROCESSED_DIR / "d1_clean.csv")
    d2 = pd.read_csv(PROCESSED_DIR / "d2_clean.csv")

    schedule_path = REPO_ROOT / "new_matchday.csv"
    if not schedule_path.exists():
        schedule_path = REPO_ROOT / "data" / "new_matchday.csv"
    schedule = pd.read_csv(schedule_path)
    schedule["Date"] = pd.to_datetime(schedule["Date"])

    next_matchday = get_next_matchday(schedule, d1, d2)
    next_matchday_raw = to_raw_schema(next_matchday, d1.columns)
    sanity_check_teams(next_matchday_raw, d1, d2)

    d1_future = pd.concat([d1, next_matchday_raw], ignore_index=True)
    d2_future = pd.concat([d2, next_matchday_raw], ignore_index=True)
    features_all = build_features(d1_future, d2_future)

    future_features = features_all[features_all["Date"].isin(next_matchday["Date"])].copy()
    future_features.to_csv(PROCESSED_DIR / f"future_features_md{matchday}.csv", index=False)
    return future_features


if __name__ == "__main__":
    generate_future_features()
    print(f"Saved future features in {PROCESSED_DIR}!")