from pathlib import Path

from main import build_parser


def test_ai_model_package_exists() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    assert (repo_root / "ai_model" / "__init__.py").exists()
    assert (repo_root / "ai_model" / "predict.py").exists()


def test_core_data_files_exist() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    assert (repo_root / "data" / "raw").exists()
    assert (repo_root / "data" / "processed").exists()
    assert (repo_root / "data" / "processed" / "features.csv").exists()


def test_main_parser_supports_refresh_and_matchday() -> None:
    parser = build_parser()
    args = parser.parse_args(["--refresh-data", "--matchday", "2", "--season", "2027"])

    assert args.refresh_data is True
    assert args.matchday == 2
    assert args.season == 2027
