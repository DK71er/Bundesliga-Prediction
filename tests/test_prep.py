from pathlib import Path

from ai_model.config import PROCESSED_DIR
from ai_model.prep import clean_all, refresh_schedule


def test_clean_files_can_be_rebuilt_from_raw(tmp_path) -> None:
    clean_all(output_dir=tmp_path)
    for name in ("d1_clean.csv", "d2_clean.csv"):
        # read_text normalises line endings (Windows checkout vs. Linux CI)
        assert (tmp_path / name).read_text(encoding="utf-8") == (PROCESSED_DIR / name).read_text(encoding="utf-8")


def test_refresh_schedule_writes_fixture_csv(monkeypatch, tmp_path) -> None:
    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self):
            return [
                {
                    "team1": {"teamName": "Bayern Munich"},
                    "team2": {"teamName": "Dortmund"},
                    "matchDateTime": "2026-08-28T20:00:00",
                }
            ]

    monkeypatch.setattr("ai_model.prep.requests.get", lambda url, timeout: FakeResponse())
    output_path: Path = tmp_path / "new_matchday.csv"
    df = refresh_schedule(season=2026, json_dir=tmp_path / "json", output_path=output_path, end_matchday=1)

    assert output_path.exists()
    assert list(df.columns) == ["Team_Home", "Team_Away", "Date", "Matchday_Home", "Matchday_Away", "Season"]
    assert df.iloc[0]["Team_Home"] == "Bayern Munich"
    assert df.iloc[0]["Date"] == "2026-08-28"
