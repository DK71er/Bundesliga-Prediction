from __future__ import annotations

import pandas as pd
from xgboost import XGBRegressor

from ai_model.config import MODEL_PARAMS, NON_FEATURE_COLS, PROCESSED_DIR, TARGET_COLS
from ai_model.create_future_features import generate_future_features


def x_y_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    y = df[TARGET_COLS]
    x = df.drop(columns=TARGET_COLS + NON_FEATURE_COLS)
    return x, y


def align_categoricals(train_df: pd.DataFrame, future_df: pd.DataFrame, cat_cols: list[str]) -> None:
    for col in cat_cols:
        categories = pd.concat([train_df[col], future_df[col]]).astype("object").unique()
        cat_type = pd.CategoricalDtype(categories=categories)
        train_df[col] = train_df[col].astype(cat_type)
        future_df[col] = future_df[col].astype(cat_type)


def run_prediction(matchday: int = 1) -> pd.DataFrame:
    features = pd.read_csv(PROCESSED_DIR / "features.csv")
    future_features = generate_future_features(matchday=matchday)

    Xtrain, ytrain = x_y_split(features)
    Xfuture = future_features.drop(columns=[c for c in NON_FEATURE_COLS if c in future_features.columns])
    Xfuture = Xfuture[Xtrain.columns]

    cat_cols = Xtrain.select_dtypes(include=["object", "string"]).columns.tolist()
    align_categoricals(Xtrain, Xfuture, cat_cols)

    model_home = XGBRegressor(**MODEL_PARAMS["Home"])
    model_away = XGBRegressor(**MODEL_PARAMS["Away"])

    model_home.fit(Xtrain, ytrain["GoalsFor_Home"], verbose=0)
    model_away.fit(Xtrain, ytrain["GoalsFor_Away"], verbose=0)

    pred_home = model_home.predict(Xfuture)
    pred_away = model_away.predict(Xfuture)

    results = future_features[["Date", "Team_Home", "Team_Away"]].copy()
    results["Pred_GoalsFor_Home"] = pred_home.round(2)
    results["Pred_GoalsFor_Away"] = pred_away.round(2)

    print(results.to_string(index=False))
    return results


if __name__ == "__main__":
    run_prediction()
