# Project constitution

This file tells coding agents (Claude Code, Codex, Cursor, …) what this project is about and which rules apply. It is read at the start of every agent session. The course infrastructure below is filled in. Your team adds the rest in week 3: `/setup-ds-project` adds a section that points to your canvas, glossary and decision log, and `/grill-question` fills the canvas.

## Team

Team Cinnamon: Aia, Maria, Rebecca. Marco left the group in December 2026; his contribution is the product group encoding (`0_DataPreparation/marco-products.ipynb`).

[Who is responsible for what, e.g. data preparation, baseline model, neural network, presentation.]

## Data

- Sales, weather and Kiel Week data: see the [dataset documentation](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load the files from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/`.
- Additional data sources:
  - Inflation in Germany: Eurostat HICP, dataset `prc_hicp_midx` (monthly, index 2015 = 100), series all items (`CP00`) and bread and cereals (`CP0111`), 01/2012 – 07/2019. Downloaded by `0_DataPreparation/inflation_germany.ipynb` into `0_DataPreparation/inflation_germany_monthly.csv`. Variables: `hicp_all_items`, `hicp_bread_cereals`, `inflation_all_items_pct`, `inflation_bread_cereals_pct`. A sales day may only use the value of an earlier month (see canvas block 6).
  - Kaggle Bakery Sales Prediction (Winter 2026-27): competition data from https://www.kaggle.com/competitions/bakery-sales-prediction-winter-2026-27/data, downloaded into `external_data/` (not in Git). Checked and merged by `0_DataPreparation/rebecca-kaggle-test-merge.ipynb` (checks: `checks/test_kaggle_test_merge.py`). `train.csv` (9,334 rows), `wetter.csv` (2,601) and `kiwo.csv` (72) are identical to the course files. `test.csv` has 1,830 rows to predict. Merged output: `external_data/kaggle_test_merged.csv` (test rows + weather of the day before + Kiel Week flag).
  - [further sources with link and the variables created from them]

## Kaggle Competition

- Competition: Bakery Sales Prediction (Winter 2026-27). Started about 2026-12-03; closes in early January 2027 ("a month to go" on 2026-12-08; check the exact date on the competition page).
- Data folder: `external_data/` for all Kaggle files (git-ignored; each team member downloads them once). Decided 2026-12-08.
- Test data: `external_data/test.csv` (local only; do not commit): columns `id`, `Datum`, `Warengruppe`; 1,830 rows from 01.08.2018 to 30.07.2019 (355 dates).
- Rows per product group: 1 Bread 355, 2 Rolls 355, 3 Croissants 355, 4 Confectionery 354, 5 Cakes 355, 6 Seasonal bread 56 (01.11. – 28.12.2018). Like the sales file, there are only rows for days with sales; 9 dates have no row at all (e.g. 25/26.12.2018, 01.01.2019).
- ID format (checked): `YYMMDD` + product group, 7 digits, e.g. `1808011` = 01.08.2018, bread. The example on the competition page (`201808011`) writes the year with four digits (`YYYYMMDD` + group); the files use two digits, so follow the files.
- Weather: 13 test dates have no weather row for the day before; the merged file fills them from earlier days only and flags them (open decision D8).
- The test year has no sales, so a submission model cannot use recent sales (lags). The competition page suggests as a baseline "the average sales per product category, weekday and month"; every later model should beat it.

### Evaluation Metric

- Metric: Mean Absolute Percentage Error (MAPE), over all test rows.
- Formula: `MAPE = (100 / n) × Σ |(y_i - ŷ_i) / y_i|`.
- `y_i`: actual sales (`Umsatz`).
- `ŷ_i`: predicted sales.
- `n`: number of observations.
- Lower MAPE indicates better forecast accuracy. Our success criterion uses the same MAPE (decision 2026-12-08).

### Submission Format

- File format: CSV with a header.
- Columns exactly as in `sample_submission.csv`: `id,Umsatz` (capital U). The competition page writes `umsatz`; follow the template file.
- One prediction for every ID of `test.csv`, in the same order as the template; keep the original IDs.

Example (first rows of the template):

```csv
id,Umsatz
1808011,0
1808021,0
1808031,0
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
