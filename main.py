from __future__ import annotations

import argparse

from ai_model.config import DEFAULT_BASE_URL, DEFAULT_SEASON
from ai_model.predict import run_prediction
from ai_model.prep import refresh_schedule


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the Bundesliga prediction workflow.")
    parser.add_argument(
        "--refresh-data",
        action="store_true",
        help="Fetch the latest fixture list before producing predictions.",
    )
    parser.add_argument(
        "--matchday",
        type=int,
        default=1,
        help="Matchday number to generate future features for.",
    )
    parser.add_argument(
        "--season",
        type=int,
        default=DEFAULT_SEASON,
        help="Season to fetch from the OpenLigaDB API.",
    )
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        help="Base API URL for Bundesliga match data.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.refresh_data:
        refresh_schedule(season=args.season, base_url=args.base_url)

    run_prediction(matchday=args.matchday)


if __name__ == "__main__":
    main()
