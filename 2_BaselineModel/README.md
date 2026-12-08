# Baseline Model

| Notebook | What it does |
|---|---|
| [card01_end_to_end_baseline.ipynb](card01_end_to_end_baseline.ipynb) | Experiment card 1: the reference forecast "same product group, same weekday last week", scored on training and validation data. Writes `outputs/card01_predictions.csv` and `outputs/card01_scores.csv`; checked by `checks/test_card01_baseline.py`. |
| [card04_kaggle_baseline.ipynb](card04_kaggle_baseline.ipynb) | Experiment card 4: Kaggle baseline (mean per group × weekday × month). Dry run on the validation year (MAPE over all rows 22.0 %) and the submission file `external_data/submissions/card04_kaggle_baseline.csv` (local only). |
| [rebecca-kaggle-baseline-ideas.ipynb](rebecca-kaggle-baseline-ideas.ipynb) | Exploratory dry run of simple Kaggle models (no recent sales), for decision D11. |
| [first_next_day_forecast.ipynb](first_next_day_forecast.ipynb) | First linear regression with weekday, product group and prior-day temperature (exploratory; not yet an approved experiment card). |

Validation result of the baseline (card 1): **MAPE over all rows 22.0 %** (the success criterion, as on Kaggle); daily total MAPE 12.9 %, MAE 130.8. Per group and details in the [experiment log](../experiments/LOG.md).
