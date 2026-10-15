from pathlib import Path

from main import build_parser
from scripts.update_data import refresh_schedule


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


def test_refresh_schedule_writes_fixture_csv(monkeypatch, tmp_path) -> None:
    class FakeResponse:
        def __init__(self, payload):
            self._payload = payload

        def raise_for_status(self) -> None:
            return None

        def json(self):
            return self._payload

    def fake_get(url, timeout):
        matchday = int(url.rstrip("/").split("/")[-1])
        payload = [
            {
                "team1": {"teamName": "Bayern Munich"},
                "team2": {"teamName": "Dortmund"},
                "matchDateTime": "2026-08-28T20:00:00",
            }
        ]
        if matchday != 1:
            payload = []
        return FakeResponse(payload)

    monkeypatch.setattr("scripts.update_data.requests.get", fake_get)

    output_path = tmp_path / "new_matchday.csv"
    df = refresh_schedule(
        season=2026,
        base_url="https://example.com/getmatchdata/bl1",
        json_dir=tmp_path / "json",
        output_path=output_path,
        start_matchday=1,
        end_matchday=1,
    )

    assert output_path.exists()
    assert list(df.columns) == ["Team_Home", "Team_Away", "Date", "Matchday_Home", "Matchday_Away", "Season"]
    assert df.iloc[0]["Team_Home"] == "Bayern Munich"
