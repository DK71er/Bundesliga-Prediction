"""Command line entry point: python main.py [prep | fixtures | evaluate | tune | predict]"""

import argparse
import sys
from pathlib import Path

from ai_model.config import DEFAULT_BASE_URL, DEFAULT_SEASON, FIXTURES_PATH
from ai_model.model import evaluate_models, tune_models
from ai_model.predict import run_prediction
from ai_model.prep import clean_all, refresh_schedule


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Bundesliga prediction pipeline.")
    commands = parser.add_subparsers(dest="command", required=True)

    api = argparse.ArgumentParser(add_help=False)
    api.add_argument("--season", type=int, default=DEFAULT_SEASON, help="Season to fetch from OpenLigaDB.")
    api.add_argument("--base-url", default=DEFAULT_BASE_URL, help="OpenLigaDB base URL.")

    commands.add_parser("prep", help="Merge data/raw into data/processed/d1_clean.csv and d2_clean.csv.")

    fixtures = commands.add_parser("fixtures", parents=[api], help="Download the fixture list.")
    fixtures.add_argument("--start-matchday", type=int, default=1)
    fixtures.add_argument("--end-matchday", type=int, default=34)
    fixtures.add_argument("--output", type=Path, default=FIXTURES_PATH)

    commands.add_parser("evaluate", help="Train on old seasons and print the validation RMSE.")
    commands.add_parser("tune", help="Search model parameters with Optuna (slow, prints only).")

    predict = commands.add_parser("predict", parents=[api], help="Predict the next matchday (default command).")
    predict.add_argument("--refresh-data", action="store_true", help="Download the fixture list first.")
    predict.add_argument(
        "--matchday", type=int, default=1, help="Only used in the name of the future_features_md<N>.csv file."
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    args = build_parser().parse_args(argv or ["predict"])

    if args.command == "prep":
        clean_all()
    elif args.command == "fixtures":
        refresh_schedule(
            season=args.season,
            base_url=args.base_url,
            output_path=args.output,
            start_matchday=args.start_matchday,
            end_matchday=args.end_matchday,
        )
    elif args.command == "evaluate":
        evaluate_models()
    elif args.command == "tune":
        tune_models()
    else:
        if args.refresh_data:
            refresh_schedule(season=args.season, base_url=args.base_url)
        run_prediction(matchday=args.matchday)


if __name__ == "__main__":
    main()
