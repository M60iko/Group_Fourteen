# Project constitution

This file tells coding agents (Claude Code, Codex, Cursor, …) what this project is about and which rules apply. It is read at the start of every agent session. The course infrastructure below is filled in. Your team adds the rest in week 3: `/setup-ds-project` adds a section that points to your canvas, glossary and decision log, and `/grill-question` fills the canvas.

## Team

Team Cinnamon: Marco, Aia, Maria, Rebecca.

[Who is responsible for what, e.g. data preparation, baseline model, neural network, presentation.]

## Data

- Sales, weather and Kiel Week data: see the [dataset documentation](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load the files from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/`.
- Additional data sources:
  - Inflation in Germany: Eurostat HICP, dataset `prc_hicp_midx` (monthly, index 2015 = 100), series all items (`CP00`) and bread and cereals (`CP0111`), 01/2012 – 07/2019. Downloaded by `0_DataPreparation/inflation_germany.ipynb` into `0_DataPreparation/inflation_germany_monthly.csv`. Variables: `hicp_all_items`, `hicp_bread_cereals`, `inflation_all_items_pct`, `inflation_bread_cereals_pct`. A sales day may only use the value of an earlier month (see canvas block 6).
  - Kaggle Bakery Sales Prediction (Winter 2026-27): Competition dataset available at https://www.kaggle.com/competitions/bakery-sales-prediction-winter-2026-27/data. Contains train data (July 2013 - July 2018), test data (August 2018 - July 2019), weather data, and Kiel Week indicator. Downloaded and extracted to `external_data/`. See `0_DataPreparation/kaggle-bakery-sales-prediction.ipynb` for details. Key files: `train.csv` (6,380 rows), `test.csv` (1,736 rows, sales to predict), `wetter.csv` (weather features), `kiwo.csv` (Kiel Week dates)."
  - [further sources with link and the variables created from them]

## Kaggle Competition

- Competition: Bakery Sales Prediction (Winter 2026-27).
- Test data: `kaggle/data/test.csv` (local only; do not commit).
- Submission template: `kaggle/data/sample_submission.csv` (local only; do not commit).

### Evaluation Metric

- Metric: Mean Absolute Percentage Error (MAPE).
- Formula: `MAPE = (100 / n) × Σ |(y_i - ŷ_i) / y_i|`.
- `y_i`: actual sales (`umsatz`).
- `ŷ_i`: predicted sales.
- `n`: number of observations.
- Lower MAPE indicates better forecast accuracy.

### Submission Format

- File format: CSV with a header.
- Required columns, in this order: `id, umsatz`.
- `id`: test observation identifier.
- `umsatz`: predicted sales value.
- One prediction must be provided for every ID in the test set.
- Preserve the original test IDs.

Example:

```csv
id,umsatz
201808011,0.0
201808012,0.0
201808013,0.0
```

## Conventions

- Environment: managed with **uv**. Install with `uv sync`; add packages only with `uv add <package>` (never `pip install`), and commit `pyproject.toml` and `uv.lock`.
- Work in Jupyter notebooks in the folder of the respective project step (`0_DataPreparation`, `1_DatasetCharacteristics`, `2_BaselineModel`, `3_Model`). Notebooks must run from top to bottom without errors.
- Every notebook starts with a short markdown cell explaining its purpose; important steps are explained in plain language.
- Weekdays are ordered Monday to Sunday, never alphabetically.
- [Further team conventions, e.g. naming of files and variables]

## How the agent should work

- Explain what you do in plain language and name the concept behind it. Many team members are not programmers.
- State your plan before you change code, and point out what we should check in the results.
- Never invent results: run the code and report what it actually returns.
- Questions about the decision, the audiences, what counts as success, what is known in advance, how to split the data and which checks to run are the team’s to decide. If the canvas or the decision log does not settle them yet, ask; do not decide them yourself.
- Only work inside this repository. Ask before deleting files, installing software outside the project environment or pushing to GitHub.
- Never write passwords, API keys or personal data into files.

## Agentic data science

- Canvas: `CANVAS.md` (read before any analysis work; update when something is decided)
- Glossary: `GLOSSARY.md`; decisions: `DECISIONS.md`
- Checks: `checks/`, run with `uv run pytest checks`; experiment log: `experiments/LOG.md`
- Tracker: local files under `issues/`
- Data: bakery CSV files loaded from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/`. Raw data is read-only.
