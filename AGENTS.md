# Instructions for agents working on this project

## Goal
Build an end-to-end ML pipeline that predicts Bundesliga results.
The owner uses it to learn how to build such pipelines.

## Current state
- Data: 1. and 2. Bundesliga, 2010/11 to 2025/26, CSV files in `data/`
- Model: XGBoost for home and away goals. Dixon-Coles (`experiments/`) is experimental and not connected.
- Known limitations: see `README.md`

## Target architecture (not built yet)
An ensemble in which other models (e.g. Dixon-Coles) provide features
to a final tree-based model that predicts the scores.

## Workstyle
- Discuss and evaluate choices with the owner before implementing them,
  including architecture, new models, dependencies and features.
- Explain the reasoning and the trade-offs.

## Commands
- Setup: `uv sync --locked` (needed once in every new clone or worktree; the format hook depends on it)
- Tests: `uv run --locked pytest -q`
- Lint: `uv run --locked ruff check .` (add `--fix` for safe fixes)
- Format check (changes nothing, as in CI): `uv run --locked ruff format --check .`
- Apply formatting (rewrites files): `uv run --locked ruff format .`
- Predict: `uv run python main.py` (rewrites `data/processed/future_features_md1.csv`)
- All subcommands: `uv run python main.py --help`

## ML rules
- No data leakage: features use only information from before the match.
- A model that feeds another model is trained only on matches before the one it scores.
- Split by time, never randomly.
- Report metrics before and after every model change.
- Do not edit `data/raw/` by hand.

## Git conventions
- One topic per branch: `feat/`, `fix/`, `refactor/`, `ci/`, `docs/`, `chore/`
- Conventional Commits, in English
- You may commit, push and open pull requests.
- Never merge without the owner's explicit permission. `gh pr merge` is blocked in
  `.claude/settings.json`; do not work around the block. The owner merges.
- Before you ask the owner to merge, compare `AGENTS.md` with the branch. Update it in the same
  pull request if it is outdated. Write the result in the pull request description:
  `AGENTS.md check: updated` or `AGENTS.md check: no change needed`, with a short reason.
  Repeat the check if you push more commits.

## Done means
Tests, `ruff check` and `ruff format --check` pass, docs are updated, and the pull request explains what changed and why.
