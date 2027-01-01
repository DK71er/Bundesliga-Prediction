"""Data preparation: merge the raw season files and download the fixture list."""

import json
from pathlib import Path

import pandas as pd
import requests

from ai_model.config import (
    DEFAULT_BASE_URL,
    DEFAULT_SEASON,
    FIRST_SEASON,
    FIXTURES_PATH,
    JSON_DIR,
    LAST_SEASON,
    PROCESSED_DIR,
    RAW_DIR,
)

KEEP_COLS = [
    "HomeTeam",
    "AwayTeam",
    "Div",
    "Season",
    "Date",
    "FTR",
    "FTHG",
    "FTAG",
    "HTHG",
    "HTAG",
    "HTR",
    "HS",
    "AS",
    "HST",
    "AST",
    "HC",
    "AC",
    "HF",
    "AF",
    "HY",
    "AY",
    "HR",
    "AR",
]


def load_raw(division: int) -> pd.DataFrame:
    seasons = []
    for season in range(FIRST_SEASON, LAST_SEASON + 1):
        df = pd.read_csv(RAW_DIR / f"{season % 100}_{season % 100 + 1}_D{division}.csv")
        df["Season"] = season
        seasons.append(df)
    return pd.concat(seasons, ignore_index=True)[KEEP_COLS]


def clean_all(output_dir: Path = PROCESSED_DIR) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    # D1 has exactly one match without statistics. D2 keeps its NaNs: it has no
    # statistics at all for 2010-2016 and would lose those seasons.
    load_raw(1).dropna(subset=["HS"]).to_csv(output_dir / "d1_clean.csv", index=False)
    load_raw(2).to_csv(output_dir / "d2_clean.csv", index=False)


def get_json(
    base_url: str,
    season: int,
    json_dir: Path,
    start_matchday: int = 1,
    end_matchday: int = 34,
    timeout: int = 30,
) -> list[Path]:
    json_dir.mkdir(parents=True, exist_ok=True)
    saved_paths: list[Path] = []

    for matchday in range(start_matchday, end_matchday + 1):
        response = requests.get(f"{base_url}/{season}/{matchday}", timeout=timeout)
        response.raise_for_status()
        data = response.json()

        file_path = json_dir / f"matchday{matchday}.json"
        with file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
        saved_paths.append(file_path)

    print(f"Saved matchday {start_matchday}-{end_matchday} JSON payloads in {json_dir}!")
    return saved_paths


def create_csv_from_json(json_dir: Path, season: int, output_path: Path | None = None) -> pd.DataFrame:
    df = pd.DataFrame(columns=("Team_Home", "Team_Away", "Date", "Matchday_Home", "Matchday_Away"))

    json_files = sorted(json_dir.glob("matchday*.json"), key=lambda path: int(path.stem.replace("matchday", "")))
    if not json_files:
        raise ValueError(f"No matchday JSON files found in {json_dir}.")

    for file_path in json_files:
        matchday = int(file_path.stem.replace("matchday", ""))
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        for match in data:
            df.loc[len(df)] = [
                match["team1"]["teamName"],
                match["team2"]["teamName"],
                match["matchDateTime"],
                matchday,
                matchday,
            ]

    if df.empty:
        raise ValueError(f"No match data found in {json_dir}.")

    df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")
    df["Season"] = season
    df = df[["Team_Home", "Team_Away", "Date", "Matchday_Home", "Matchday_Away", "Season"]]
    df = df.sort_values("Date").reset_index(drop=True)

    output_path = output_path or FIXTURES_PATH
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Saved generated fixture CSV in {output_path}!")
    return df


def refresh_schedule(
    season: int = DEFAULT_SEASON,
    base_url: str = DEFAULT_BASE_URL,
    json_dir: Path | None = None,
    output_path: Path | None = None,
    start_matchday: int = 1,
    end_matchday: int = 34,
) -> pd.DataFrame:
    json_dir = json_dir or JSON_DIR
    get_json(base_url, season, json_dir, start_matchday=start_matchday, end_matchday=end_matchday)
    return create_csv_from_json(json_dir, season, output_path=output_path)
