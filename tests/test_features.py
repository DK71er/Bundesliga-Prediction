import io
from pathlib import Path

import pandas as pd

from ai_model.feature_engineering import build_features

PROCESSED_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"
KEYS = ["Date", "Team_Home", "Team_Away"]


def test_build_features_reproduces_committed_file() -> None:
    clean = (pd.read_csv(PROCESSED_DIR / "d1_clean.csv"), pd.read_csv(PROCESSED_DIR / "d2_clean.csv"))
    # Row order within one day differs from the committed file, so compare sorted.
    built = pd.read_csv(io.StringIO(build_features(*clean).to_csv(index=False)))
    committed = pd.read_csv(PROCESSED_DIR / "features.csv")
    pd.testing.assert_frame_equal(
        built.sort_values(KEYS).reset_index(drop=True),
        committed.sort_values(KEYS).reset_index(drop=True),
        rtol=1e-9,
    )
