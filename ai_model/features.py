"""Build model features from the cleaned match tables."""

import numpy as np
import pandas as pd

from ai_model.config import FIXTURES_PATH, PROCESSED_DIR, REVERSE_MAP


def rename_cols(df: pd.DataFrame) -> pd.DataFrame:
    mapping_home = {
        "HomeTeam": "Team",
        "AwayTeam": "Opponent",
        "FTR": "Result",
        "FTHG": "GoalsFor",
        "FTAG": "GoalsAgainst",
        "HTHG": "GoalsForHT",
        "HTAG": "GoalsAgainstHT",
        "HTR": "HTResult",
        "HS": "TeamShots",
        "AS": "OpponentShots",
        "HST": "TeamShotsOnTarget",
        "AST": "OpponentShotsOnTarget",
        "HC": "TeamCorners",
        "AC": "OpponentCorners",
        "HF": "TeamFouls",
        "AF": "OpponentFouls",
        "HY": "TeamYellow",
        "AY": "OpponentYellow",
        "HR": "TeamRed",
        "AR": "OpponentRed",
    }
    mapping_away = {
        "HomeTeam": "Opponent",
        "AwayTeam": "Team",
        "FTR": "Result",
        "FTHG": "GoalsAgainst",
        "FTAG": "GoalsFor",
        "HTHG": "GoalsAgainstHT",
        "HTAG": "GoalsForHT",
        "HTR": "HTResult",
        "HS": "OpponentShots",
        "AS": "TeamShots",
        "HST": "OpponentShotsOnTarget",
        "AST": "TeamShotsOnTarget",
        "HC": "OpponentCorners",
        "AC": "TeamCorners",
        "HF": "OpponentFouls",
        "AF": "TeamFouls",
        "HY": "OpponentYellow",
        "AY": "TeamYellow",
        "HR": "OpponentRed",
        "AR": "TeamRed",
    }
    df_home = df.rename(columns=mapping_home)
    df_away = df.rename(columns=mapping_away)

    df_home["Venue"] = "Home"
    df_away["Venue"] = "Away"

    result_map = {"H": "A", "A": "H", "D": "D"}
    df_away["Result"] = df_away["Result"].map(result_map)
    df_away["HTResult"] = df_away["HTResult"].map(result_map)

    df = pd.concat([df_home, df_away], ignore_index=True)
    return df


def _add_points(df: pd.DataFrame) -> pd.DataFrame:
    conditions = [
        (df["GoalsFor"] > df["GoalsAgainst"]),
        (df["GoalsFor"] == df["GoalsAgainst"]),
        (df["GoalsFor"] < df["GoalsAgainst"]),
    ]
    choices = [3, 1, 0]
    df["PointsFor"] = np.select(conditions, choices)
    return df


def _add_rolling(df: pd.DataFrame, feature: str, rolling_size: int, agg_func: str) -> pd.DataFrame:
    new_col = f"{feature}Rolling{rolling_size}"
    df[new_col] = df.groupby("Team")[feature].transform(lambda x: x.shift(1).rolling(rolling_size).agg(agg_func))
    return df


def _add_table(df: pd.DataFrame):
    df["Matchday"] = df.groupby(["Team", "Season"]).cumcount() + 1
    df["CumPoints"] = df.groupby(["Team", "Season"])["PointsFor"].transform(lambda x: x.shift(1).cumsum())
    df["TableRank"] = df.groupby(["Season", "Matchday"])["CumPoints"].rank(method="min", ascending=False)
    return df


# Not a real Elo rating: it ranks CumPoints per matchday number across all seasons, so it
# includes later seasons (leakage). Kept on purpose, the committed features depend on it.
def _add_elo(df: pd.DataFrame) -> pd.DataFrame:
    df["Elo"] = df.groupby("Matchday")["CumPoints"].rank(method="min", ascending=False)
    return df


def _add_h2h(df: pd.DataFrame) -> pd.DataFrame:
    df["MatchupKey"] = np.where(
        df.index.get_level_values("Team") < df["Opponent"],
        df.index.get_level_values("Team") + "_" + df["Opponent"],
        df["Opponent"] + "_" + df.index.get_level_values("Team"),
    )
    df["H2H"] = df.groupby(["MatchupKey", "Team"])["PointsFor"].transform(lambda x: x.shift(1).cumsum())
    df = df.drop(columns="MatchupKey")
    return df


def add_feature(df: pd.DataFrame) -> pd.DataFrame:
    df["GoalsFor/GoalsAgainst"] = df["GoalsFor"] / df["GoalsAgainst"]
    df = df.replace([np.inf, -np.inf], np.nan)

    df = _add_points(df)
    df = _add_rolling(df, "PointsFor", 5, "sum")
    df = _add_rolling(df, "TeamCorners", 5, "mean")
    df = _add_rolling(df, "TeamRed", 5, "sum")
    df = _add_rolling(df, "TeamYellow", 5, "sum")
    df = _add_rolling(df, "TeamShotsOnTarget", 5, "mean")
    df = _add_rolling(df, "TeamShots", 5, "mean")
    df = _add_rolling(df, "GoalsFor", 5, "mean")
    df = _add_rolling(df, "GoalsAgainst", 5, "mean")
    df = _add_rolling(df, "TeamFouls", 5, "mean")

    df["GoalPerShotRolling5"] = df["GoalsForRolling5"] / df["TeamShotsRolling5"]
    df = _add_rolling(df, "GoalsFor/GoalsAgainst", 5, "mean")
    df = df.drop(columns=["GoalsFor/GoalsAgainst"])

    df["PointsLastMatch"] = df.groupby("Team")["PointsFor"].transform(lambda x: x.shift(1))

    df = _add_table(df)
    df = _add_elo(df)
    df = _add_rolling(df, "Elo", 30, "mean")
    df = _add_h2h(df)

    return df


def build_features(d1: pd.DataFrame, d2: pd.DataFrame) -> pd.DataFrame:
    """Kompletter FE-Pipeline-Schritt: rohe d1/d2 (HomeTeam/AwayTeam/FTHG/... Schema,
    inkl. optionaler NaN-Zeilen fuer zukuenftige Spiele) -> finales wide features-df.
    Wird sowohl fuer das Training als auch von build_future_features() genutzt."""

    d1_big = rename_cols(d1)
    d2_big = rename_cols(d2)

    d1_big["Date"] = pd.to_datetime(d1_big["Date"], format="mixed", dayfirst=True)
    d2_big["Date"] = pd.to_datetime(d2_big["Date"], format="mixed", dayfirst=True)

    d1_big = d1_big.set_index(["Team", "Date"]).sort_values(["Team", "Date"])
    d2_big = d2_big.set_index(["Team", "Date"]).sort_values(["Team", "Date"])

    d1_big = add_feature(d1_big)
    d2_big = add_feature(d2_big)

    d1_out = d1_big.reset_index()
    d2_out = d2_big.reset_index()

    features = pd.concat([d1_out, d2_out], ignore_index=True)
    features = features.sort_values("Date").reset_index(drop=True)

    # Future-Fixtures werden in d1 und d2 eingespeist, daher gibt es pro
    # (Date, Team, Opponent, Venue) zwei Versionen. Behalten wird die mit weniger NaNs.
    # Achtung: Bei Aufsteigern mit frueheren D1-Saisons kann das die veraltete D1-Form sein.
    features["_nan_count"] = features.isna().sum(axis=1)
    features = features.sort_values("_nan_count").drop_duplicates(
        subset=["Date", "Team", "Opponent", "Venue"], keep="first"
    )
    features = features.drop(columns="_nan_count").sort_values("Date").reset_index(drop=True)

    home = features[features["Venue"] == "Home"]
    away = features[features["Venue"] == "Away"]

    features = pd.merge(
        home,
        away,
        left_on=["Date", "Team", "Opponent"],
        right_on=["Date", "Opponent", "Team"],
        suffixes=("_Home", "_Away"),
    )

    features["Season"] = features["Season_Home"]
    features["Div"] = features["Div_Home"]
    features["TableRankDiff"] = abs(features["TableRank_Home"] - features["TableRank_Away"])

    drop_cols = [  # dropping doubled columns due to merge
        "Season_Home",
        "Season_Away",
        "Div_Home",
        "Div_Away",
        "Venue_Home",
        "Venue_Away",
        "Opponent_Home",
        "Opponent_Away",
        "OpponentShots_Home",
        "OpponentShots_Away",
        "OpponentShotsOnTarget_Home",
        "OpponentShotsOnTarget_Away",
        "OpponentCorners_Home",
        "OpponentCorners_Away",
        "OpponentFouls_Home",
        "OpponentFouls_Away",
        "OpponentYellow_Home",
        "OpponentYellow_Away",
        "OpponentRed_Home",
        "OpponentRed_Away",
        "GoalsAgainst_Home",
        "GoalsAgainst_Away",
        "GoalsAgainstHT_Home",
        "GoalsAgainstHT_Away",
    ]
    features = features.drop(columns=drop_cols)
    return features


def get_next_matchday(schedule: pd.DataFrame, d1: pd.DataFrame, d2: pd.DataFrame) -> pd.DataFrame:
    """Keep only the next not-yet-played matchday in the full fixture list."""
    last_known_date = pd.concat(
        [
            pd.to_datetime(d1["Date"], format="mixed", dayfirst=True),
            pd.to_datetime(d2["Date"], format="mixed", dayfirst=True),
        ]
    ).max()

    upcoming = schedule[schedule["Date"] > last_known_date].copy()
    next_matchday_num = upcoming["Matchday_Home"].min()
    return upcoming[upcoming["Matchday_Home"] == next_matchday_num].copy()


def to_raw_schema(next_matchday: pd.DataFrame, raw_columns: pd.Index) -> pd.DataFrame:
    df = next_matchday.rename(columns={"Team_Home": "HomeTeam", "Team_Away": "AwayTeam"})
    df["HomeTeam"] = df["HomeTeam"].replace(REVERSE_MAP)
    df["AwayTeam"] = df["AwayTeam"].replace(REVERSE_MAP)
    df["Div"] = "D1"

    for col in raw_columns:
        if col not in df.columns:
            df[col] = np.nan

    return df[raw_columns]


def sanity_check_teams(next_matchday_raw: pd.DataFrame, d1: pd.DataFrame, d2: pd.DataFrame) -> None:
    raw_teams = set(d1["HomeTeam"]) | set(d1["AwayTeam"]) | set(d2["HomeTeam"]) | set(d2["AwayTeam"])
    new_teams = set(next_matchday_raw["HomeTeam"]) | set(next_matchday_raw["AwayTeam"])
    unmatched = new_teams - raw_teams
    if unmatched:
        print(f"WARNING: unknown teams after mapping; rolling features will be NaN: {unmatched}")


def build_future_features(d1: pd.DataFrame, d2: pd.DataFrame, schedule: pd.DataFrame) -> pd.DataFrame:
    """Features for the next unplayed matchday. Reads and writes no files."""
    schedule = schedule.assign(Date=pd.to_datetime(schedule["Date"]))
    next_matchday = get_next_matchday(schedule, d1, d2)
    next_matchday_raw = to_raw_schema(next_matchday, d1.columns)
    sanity_check_teams(next_matchday_raw, d1, d2)

    # Fed into both leagues because promoted teams have their recent matches in D2.
    # build_features keeps the version with fewer NaNs. Known limitation: for teams with
    # older D1 seasons that can be the outdated D1 form.
    features = build_features(
        pd.concat([d1, next_matchday_raw], ignore_index=True),
        pd.concat([d2, next_matchday_raw], ignore_index=True),
    )
    return features[features["Date"].isin(next_matchday["Date"])].copy()


def generate_future_features(matchday: int = 1) -> pd.DataFrame:
    future_features = build_future_features(
        pd.read_csv(PROCESSED_DIR / "d1_clean.csv"),
        pd.read_csv(PROCESSED_DIR / "d2_clean.csv"),
        pd.read_csv(FIXTURES_PATH),
    )
    future_features.to_csv(PROCESSED_DIR / f"future_features_md{matchday}.csv", index=False)
    return future_features
