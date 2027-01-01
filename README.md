# BL Tipper

Bundesliga match prediction project for the 2026/27 season. Two XGBoost models (home goals, away goals) are trained on historical 1. and 2. Bundesliga data, using rolling form, table and head-to-head features.

## Project structure

```
main.py                     command line: prep | fixtures | evaluate | tune | predict
ai_model/config.py          paths, seasons, model parameters, team names
ai_model/prep.py            raw CSVs to clean CSVs, fixture download
ai_model/features.py        feature engineering, features for upcoming matches
ai_model/model.py           data split, training, evaluation, tuning
ai_model/predict.py         prediction
experiments/dixon_coles.py  Dixon-Coles experiment, not part of the pipeline
data/raw/                   original historical CSV files
data/processed/             cleaned match tables and feature tables
tests/                      pytest tests
```

## Quick start on Windows

1. Install `uv`:
   `py -m pip install uv`
2. From the repository root, install dependencies:
   `uv sync`
3. Activate the environment:
   `.venv\Scripts\Activate.ps1`
4. Run the prediction workflow:
   `python main.py`

Optional fallback without `uv`:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e .
python main.py
```

Run the tests with `uv run pytest`. Check lint and formatting with `uv run ruff check .` and `uv run ruff format --check .`.

## Commands

| Command | Reads | Writes |
|---|---|---|
| `python main.py prep` | `data/raw/` | `data/processed/d1_clean.csv`, `d2_clean.csv` |
| `python main.py fixtures` | OpenLigaDB API | `data/json/`, `new_matchday.csv` |
| `python main.py evaluate` | `data/processed/features.csv` | nothing, prints the validation RMSE |
| `python main.py tune` | `data/processed/features.csv` | nothing, prints the best parameters (slow) |
| `python main.py predict` | `features.csv`, `d1_clean.csv`, `d2_clean.csv`, `new_matchday.csv` | `data/processed/future_features_md<N>.csv`, prints the predictions |

`python main.py` without arguments is the same as `python main.py predict`. To download the fixture list first, use `python main.py predict --refresh-data`. `python main.py <command> --help` lists the options.

## Known limitations

- The raw data ends with season 2025/26, so `predict` always returns matchday 1 of 2026/27.
- `--matchday` only changes the name of the `future_features_md<N>.csv` file.
- `data/processed/features.csv` is a committed file; there is no command to rebuild it yet.
- The `Elo` feature is not a real Elo rating and ranks across all seasons, including later ones.
- Promoted teams may get old first-division form.
- The Dixon-Coles code is an unconnected experiment with known defects (see its docstring).
