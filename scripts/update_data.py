import argparse
import json
from pathlib import Path

import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SEASON = 2026
DEFAULT_BASE_URL = "https://api.openligadb.de/getmatchdata/bl1"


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

    output_path = output_path or REPO_ROOT / "new_matchday.csv"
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
    json_dir = json_dir or REPO_ROOT / "data" / "json"
    get_json(base_url, season, json_dir, start_matchday=start_matchday, end_matchday=end_matchday)
    return create_csv_from_json(json_dir, season, output_path=output_path)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Download and convert the latest Bundesliga fixtures.")
    parser.add_argument("--season", type=int, default=DEFAULT_SEASON, help="Season to fetch.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="OpenLigaDB base URL.")
    parser.add_argument("--start-matchday", type=int, default=1, help="First matchday to sync.")
    parser.add_argument("--end-matchday", type=int, default=34, help="Last matchday to sync.")
    parser.add_argument("--output", type=Path, default=REPO_ROOT / "new_matchday.csv", help="Destination CSV for the fixture list.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    refresh_schedule(
        season=args.season,
        base_url=args.base_url,
        output_path=args.output,
        start_matchday=args.start_matchday,
        end_matchday=args.end_matchday,
    )


if __name__ == "__main__":
    main()