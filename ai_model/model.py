"""Train, evaluate and tune the two goal models (home goals, away goals)."""

import pandas as pd
from sklearn.metrics import root_mean_squared_error
from xgboost import XGBRegressor

from ai_model.config import MODEL_PARAMS, NON_FEATURE_COLS, PROCESSED_DIR, TARGET_COLS, VAL_SEASON


def x_y_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    return df.drop(columns=TARGET_COLS + NON_FEATURE_COLS), df[TARGET_COLS]


def train_test_val_split(df: pd.DataFrame):
    df = df.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype("category")

    Xtrain, ytrain = x_y_split(df[df["Season"] < VAL_SEASON])
    Xval, yval = x_y_split(df[df["Season"] == VAL_SEASON])
    Xtest, ytest = x_y_split(df[df["Season"] > VAL_SEASON])
    return Xtrain, ytrain, Xval, yval, Xtest, ytest


def load_split():
    return train_test_val_split(pd.read_csv(PROCESSED_DIR / "features.csv"))


def train_models(X: pd.DataFrame, y: pd.DataFrame) -> dict[str, XGBRegressor]:
    """Fit one model per venue. Result depends on row and column order of X (subsampling)."""
    return {
        venue: XGBRegressor(**params).fit(X, y[f"GoalsFor_{venue}"], verbose=0)
        for venue, params in MODEL_PARAMS.items()
    }


def evaluate_models() -> None:
    """Print validation RMSE of both models against always predicting the training mean."""
    Xtrain, ytrain, Xval, yval, _, _ = load_split()
    print("Training model ...")
    models = train_models(Xtrain, ytrain)
    print("Evaluating model ...")
    print()

    scores = {}
    for venue, model in models.items():
        target = f"GoalsFor_{venue}"
        baseline = root_mean_squared_error(yval[target], [ytrain[target].mean()] * len(yval))
        scores[venue] = baseline, root_mean_squared_error(yval[target], model.predict(Xval))

    for i, (venue, (baseline, rmse)) in enumerate(scores.items()):
        if i:
            print()
        print(f"Baseline {venue.lower()}-model rmse: {baseline:.3f}")
        print(f"{venue}-model rmse: {rmse:.3f}")
        print(f"{venue}-model outperforms baseline (mean) by {(baseline - rmse) / baseline * 100:.1f}%!")


def make_objective(venue: str, split):
    Xtrain, ytrain, Xval, yval, _, _ = split
    target = f"GoalsFor_{venue}"

    def objective(trial):
        params = {
            "objective": "count:poisson",
            "tree_method": "hist",
            "max_depth": trial.suggest_int("max_depth", 3, 7),
            "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
            "subsample": trial.suggest_float("subsample", 0.6, 1.0),
            "colsample_bytree": trial.suggest_float("colsample_bytree", 0.6, 1.0),
            "min_child_weight": trial.suggest_int("min_child_weight", 1, 10),
            "gamma": trial.suggest_float("gamma", 0, 5),
            "reg_alpha": trial.suggest_float("reg_alpha", 0, 2),
            "reg_lambda": trial.suggest_float("reg_lambda", 0, 10),
            "n_estimators": 500,  # upper bound, early stopping picks the real number
        }
        model = XGBRegressor(**params, early_stopping_rounds=20)
        model.fit(Xtrain, ytrain[target], eval_set=[(Xval, yval[target])], verbose=False)
        trial.set_user_attr("best_iteration", model.best_iteration)
        return model.best_score

    return objective


def find_params_model(venue: str, split, n_trials: int = 40):
    import optuna  # only needed for tuning, keeps predict/evaluate start-up fast

    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=42))
    study.optimize(make_objective(venue, split), n_trials=n_trials, show_progress_bar=True)

    print(f"\nBest result for {venue} model:")
    print("Params:", study.best_params)
    print("Best n_estimators (early stopping):", study.best_trial.user_attrs["best_iteration"])
    # Label kept from the old script; the value is actually Poisson log loss.
    print("Best RMSE:", study.best_value)
    return study


def tune_models() -> None:
    split = load_split()
    for venue in MODEL_PARAMS:
        find_params_model(venue, split)
