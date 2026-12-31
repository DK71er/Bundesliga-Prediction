"""Predict the goals of the next matchday."""

import pandas as pd

from ai_model.config import PROCESSED_DIR
from ai_model.features import generate_future_features
from ai_model.model import train_models, x_y_split


def align_categoricals(train_df: pd.DataFrame, future_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Give both frames the same category codes; order of first appearance, training rows first."""
    train_df, future_df = train_df.copy(), future_df.copy()
    for col in train_df.select_dtypes(include=["object", "string"]).columns:
        categories = pd.concat([train_df[col], future_df[col]]).astype("object").unique()
        cat_type = pd.CategoricalDtype(categories=categories)
        train_df[col] = train_df[col].astype(cat_type)
        future_df[col] = future_df[col].astype(cat_type)
    return train_df, future_df


def predict_matches(features: pd.DataFrame, future_features: pd.DataFrame) -> pd.DataFrame:
    """Train on all played matches, predict the future ones. Reads and writes no files."""
    Xtrain, ytrain = x_y_split(features)
    Xtrain, Xfuture = align_categoricals(Xtrain, future_features[Xtrain.columns])
    models = train_models(Xtrain, ytrain)

    results = future_features[["Date", "Team_Home", "Team_Away"]].copy()
    for venue, model in models.items():
        results[f"Pred_GoalsFor_{venue}"] = model.predict(Xfuture).round(2)
    return results


def run_prediction(matchday: int = 1) -> pd.DataFrame:
    features = pd.read_csv(PROCESSED_DIR / "features.csv")
    results = predict_matches(features, generate_future_features(matchday=matchday))
    print(results.to_string(index=False))
    return results
