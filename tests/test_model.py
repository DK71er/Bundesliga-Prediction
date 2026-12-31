import pandas as pd
import pytest

from ai_model.config import FIXTURES_PATH, NON_FEATURE_COLS, PROCESSED_DIR, TARGET_COLS
from ai_model.features import build_future_features
from ai_model.model import train_test_val_split
from ai_model.predict import predict_matches


@pytest.fixture(scope="module")
def features() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / "features.csv")


def test_split_is_by_season_and_hides_match_results(features) -> None:
    Xtrain, ytrain, Xval, yval, Xtest, ytest = train_test_val_split(features)

    assert Xtrain["Season"].max() < Xval["Season"].min() <= Xval["Season"].max() < Xtest["Season"].min()
    assert len(Xtrain) + len(Xval) + len(Xtest) == len(features)
    assert not set(Xtrain.columns) & set(TARGET_COLS + NON_FEATURE_COLS)
    assert list(ytrain.columns) == TARGET_COLS


def test_prediction_is_plausible(features) -> None:
    # No exact values: XGBoost may differ slightly between Windows and Linux.
    d1, d2 = (pd.read_csv(PROCESSED_DIR / f"d{i}_clean.csv") for i in (1, 2))
    results = predict_matches(features, build_future_features(d1, d2, pd.read_csv(FIXTURES_PATH)))

    assert list(results.columns) == ["Date", "Team_Home", "Team_Away", "Pred_GoalsFor_Home", "Pred_GoalsFor_Away"]
    assert len(results) == 9
    assert results[["Pred_GoalsFor_Home", "Pred_GoalsFor_Away"]].apply(lambda col: col.between(0.1, 6)).all().all()
