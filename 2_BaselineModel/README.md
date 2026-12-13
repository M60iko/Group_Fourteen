# Baseline Model

| Notebook | What it does |
|---|---|
| [card01_end_to_end_baseline.ipynb](card01_end_to_end_baseline.ipynb) | Experiment card 1: the reference forecast "same product group, same weekday last week", scored on training and validation data. Writes `outputs/card01_predictions.csv` and `outputs/card01_scores.csv`; checked by `checks/test_card01_baseline.py`. |
| [cardK01_kaggle_baseline.ipynb](cardK01_kaggle_baseline.ipynb) | Kaggle card K1: Kaggle baseline (mean per group × weekday × month). Dry run on the validation year (MAPE over all rows 22.0 %) and the submission file `external_data/submissions/cardK01_kaggle_baseline.csv` (local only). |
| [cardK02_calendar_regression.ipynb](cardK02_calendar_regression.ipynb) | Kaggle card K2: linear regression on log turnover with weekday, month, holidays, Kiel Week, New Year's Eve and trend, per product group. Dry run MAPE over all rows **18.1 %** (K1: 22.0 %), adjusted R² 0.895. Shared code in [kaggle_features.py](kaggle_features.py). |
| [cardK03_weather_by_group.ipynb](cardK03_weather_by_group.ipynb) | Kaggle card K3: K2 plus the weather of the day before, per product group. Dry run **17.99 %**: kept by the decision rule, but the gain over K2 is within chance; seasonal bread gets worse. |
| [cardK04_seasonal_bread_profile.ipynb](cardK04_seasonal_bread_profile.ipynb) | Kaggle card K4: K3 with weeks to Christmas and weeks since the season start instead of the month for seasonal bread. Dry run **17.85 %**, seasonal bread 45.1 %. Best Kaggle model so far. |
| [rebecca-kaggle-baseline-ideas.ipynb](rebecca-kaggle-baseline-ideas.ipynb) | Exploratory dry run of simple Kaggle models (no recent sales), for decision D11. |
| [first_next_day_forecast.ipynb](first_next_day_forecast.ipynb) | First linear regression with weekday, product group and prior-day temperature (exploratory; not yet an approved experiment card). |

Validation result of the baseline (card 1): **MAPE over all rows 22.0 %** (the success criterion, as on Kaggle); daily total MAPE 12.9 %, MAE 130.8. Per group and details in the [experiment log](../experiments/LOG.md).
