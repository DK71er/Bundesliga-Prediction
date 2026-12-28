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

Optional fallback without `uv`:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e .
python main.py
```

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