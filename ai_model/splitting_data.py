import pandas as pd

from ai_model.config import NON_FEATURE_COLS, PROCESSED_DIR, TARGET_COLS, VAL_SEASON


def train_test_val_split(df: pd.DataFrame):
    def x_y_split(df: pd.DataFrame):
        y = df[TARGET_COLS]
        x = df.drop(columns=TARGET_COLS)
        return x, y

    cat_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    for col in cat_cols:
        df[col] = df[col].astype("category")

    train_mask = df["Season"] < VAL_SEASON
    val_mask = df["Season"] == VAL_SEASON
    test_mask = df["Season"] > VAL_SEASON

    train_df = df[train_mask]
    val_df = df[val_mask]
    test_df = df[test_mask]

    Xtrain, ytrain = x_y_split(train_df)
    Xval, yval = x_y_split(val_df)
    Xtest, ytest = x_y_split(test_df)

    Xtrain = Xtrain.drop(columns=NON_FEATURE_COLS)
    Xval = Xval.drop(columns=NON_FEATURE_COLS)
    Xtest = Xtest.drop(columns=NON_FEATURE_COLS)

    return Xtrain, ytrain, Xval, yval, Xtest, ytest


features = pd.read_csv(PROCESSED_DIR / "features.csv")
Xtrain, ytrain, Xval, yval, Xtest, ytest = train_test_val_split(features)