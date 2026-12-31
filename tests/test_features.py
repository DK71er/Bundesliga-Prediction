import io

import pandas as pd
import pytest

from ai_model.config import FIXTURES_PATH, PROCESSED_DIR
from ai_model.features import build_features, build_future_features

KEYS = ["Date", "Team_Home", "Team_Away"]


@pytest.fixture(scope="module")
def clean() -> tuple[pd.DataFrame, pd.DataFrame]:
    return pd.read_csv(PROCESSED_DIR / "d1_clean.csv"), pd.read_csv(PROCESSED_DIR / "d2_clean.csv")


def test_build_features_reproduces_committed_file(clean) -> None:
    # Row order within one day differs from the committed file, so compare sorted.
    built = pd.read_csv(io.StringIO(build_features(*clean).to_csv(index=False)))
    committed = pd.read_csv(PROCESSED_DIR / "features.csv")
    pd.testing.assert_frame_equal(
        built.sort_values(KEYS).reset_index(drop=True),
        committed.sort_values(KEYS).reset_index(drop=True),
        rtol=1e-9,
    )


def test_future_features_match_training_columns(clean) -> None:
    schedule = pd.read_csv(FIXTURES_PATH)
    future = build_future_features(*clean, schedule)
    committed = pd.read_csv(PROCESSED_DIR / "features.csv", nrows=1)

    assert list(future.columns) == list(committed.columns)
    assert len(future) == 9
    assert future["GoalsFor_Home"].isna().all()
    known_teams = set(clean[0]["HomeTeam"]) | set(clean[1]["HomeTeam"])
    assert set(future["Team_Home"]) | set(future["Team_Away"]) <= known_teams
