import json
from pathlib import Path

import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parents[1]


def get_json(base_url: str, season: int, json_dir: Path) -> None:
    for i in range(1, 35):
        response = requests.get(f"{base_url}/{season}/{i}", timeout=30)
        response.raise_for_status()
        data = response.json()

        with open(json_dir / f"matchday{i}.json", "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    print(f"Saved matchday 1-34 JSON payloads in {json_dir}!")


def create_csv_from_json(json_dir: Path, season: int) -> pd.DataFrame:
    df = pd.DataFrame(columns=("Team_Home", "Team_Away", "Date", "Matchday_Home", "Matchday_Away"))
    for i in range(1, 35):
        with open(json_dir / f"matchday{i}.json", "r", encoding="utf-8") as file:
            data = json.load(file)
        for j, match in enumerate(data):
            df.loc[j + len(data) * (i - 1)] = [
                match["team1"]["teamName"],
                match["team2"]["teamName"],
                match["matchDateTime"],
                i,
                i,
            ]

    df["Date"] = pd.to_datetime(df["Date"]).dt.date
    df["Season"] = season
    df = df.set_index("Date").sort_values("Date")
    output_path = REPO_ROOT / "new_matchday.csv"
    df.to_csv(output_path)
    print(f"Saved generated fixture CSV in {output_path}!")
    return df


if __name__ == "__main__":
    json_dir = REPO_ROOT / "data" / "json"
    json_dir.mkdir(parents=True, exist_ok=True)

    season = 2026
    base_url = "https://api.openligadb.de/getmatchdata/bl1"
    get_json(base_url, season, json_dir)
    create_csv_from_json(json_dir, season)