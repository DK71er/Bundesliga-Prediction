# BL Tipper

Bundesliga match prediction project for the 2026/27 season, based on historical Bundesliga data, XGBoost models and Dixon-Coles style features.

## Project structure

- `ai_model/`: data prep, feature engineering, model training and prediction logic.
- `scripts/`: data refresh and prediction-output scripts.
- `data/raw/`: original historical CSV files.
- `data/processed/`: cleaned match tables and generated feature tables.
- `data/predictions/`: generated prediction output files.
- `tests/`: lightweight regression checks for the refactored layout.

## Quick start on Windows

1. Install `uv`:
   `py -m pip install uv`
2. From the repository root, install dependencies:
   `uv sync`
3. Activate the environment:
   `.venv\Scripts\Activate.ps1`
4. Run the prediction workflow:
   `python main.py`
5. Refresh the README prediction block when needed:
   `python scripts/evaluate_predictions.py`

Optional fallback without `uv`:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e .
python main.py
```

## Prediction of current matches

<!-- TIPPS_START -->
### Raw predictions

| Date | Home | Home Goals (Pred) | Away Goals (Pred) | Away |
|---|---|---|---|---|
| 2026-08-28 00:00:00 | **Bayern Munich** | 2.80 | 1.18 | **Stuttgart** |
| 2026-08-29 00:00:00 | **FC Koln** | 1.70 | 1.75 | **Hoffenheim** |
| 2026-08-29 00:00:00 | **Union Berlin** | 1.73 | 1.20 | **Ein Frankfurt** |
| 2026-08-29 00:00:00 | **Dortmund** | 2.24 | 0.99 | **Hamburg** |
| 2026-08-29 00:00:00 | **Elversberg** | 1.54 | 1.97 | **Leverkusen** |
| 2026-08-29 00:00:00 | **RB Leipzig** | 2.16 | 0.97 | **M'gladbach** |
| 2026-08-29 00:00:00 | **Mainz** | 1.73 | 1.00 | **Paderborn** |
| 2026-08-30 00:00:00 | **Freiburg** | 1.75 | 1.36 | **Werder Bremen** |
| 2026-08-30 00:00:00 | **Augsburg** | 1.57 | 1.46 | **Schalke 04** |

### Tipp

Rounding rule: if the predicted goal difference is below 0.2, the match is called a draw (both scores rounded to the average). Otherwise each predicted score is rounded independently. This is a simple heuristic, not a calibrated model — a probability-based approach (Poisson score matrix) is a possible future improvement.

| Date | Home | Tipp | Away |
|---|---|---|---|
| 2026-08-28 00:00:00 | **Bayern Munich** | 3:1 | **Stuttgart** |
| 2026-08-29 00:00:00 | **FC Koln** | 2:2 | **Hoffenheim** |
| 2026-08-29 00:00:00 | **Union Berlin** | 2:1 | **Ein Frankfurt** |
| 2026-08-29 00:00:00 | **Dortmund** | 2:1 | **Hamburg** |
| 2026-08-29 00:00:00 | **Elversberg** | 2:2 | **Leverkusen** |
| 2026-08-29 00:00:00 | **RB Leipzig** | 2:1 | **M'gladbach** |
| 2026-08-29 00:00:00 | **Mainz** | 2:1 | **Paderborn** |
| 2026-08-30 00:00:00 | **Freiburg** | 2:1 | **Werder Bremen** |
| 2026-08-30 00:00:00 | **Augsburg** | 2:2 | **Schalke 04** |
<!-- TIPPS_END -->

## Status

The data pipeline and feature engineering are in place and the repository has been reorganized into a simple package-based layout.

### Planned workflow

- [X] Historical match data preparation
- [X] Feature engineering and rolling statistics
- [X] XGBoost prediction logic
- [X] Dixon-Coles-related feature work preserved
- [X] Simple project entry point
- [ ] Full future fixture automation
- [ ] Automated prediction evaluation and publishing

### Notes

This refactor keeps the existing model logic and feature definitions intact while making the repository easier to navigate and maintain.