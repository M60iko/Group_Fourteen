# Kaggle card K2: Calendar regression (weekday, month, holidays, Kiel Week, trend per product group)

**Label:** experiment, ready-for-agent
**Status:** implemented 2026-12-13: dry run **18.1 %** (K1: 22.0 %), adopted as the Kaggle reference (see [experiment log](../experiments/LOG.md)). From the Kaggle track of the [analysis plan](plan-next-day-turnover.md#kaggle-track-own-numbering-no-recent-sales).

## Hypothesis
A linear regression on calendar information that is known for the whole test year lowers the dry-run MAPE over all rows compared with K1 (22.0 %). The largest K1 errors fall on moving holidays, the days before them, New Year's Eve and Kiel Week, which an average per group × weekday × month cannot know. An exploratory version of this model scored 18.2 % ([notebook](../2_BaselineModel/rebecca-kaggle-baseline-ideas.ipynb), method G). That number was seen before this card was written, so only the card's own run counts.

## Change
Replace the K1 averages with a **linear regression on the logarithm of turnover**. The logarithm turns "Saturday is 20 % higher" into an additive effect and fits the MAPE, which measures relative errors. The forecast is `exp(prediction)`.

Every calendar effect is allowed to differ by product group (interaction with the one-hot `Warengruppe`):
- weekday (Monday to Sunday) × group
- month × group
- public holiday on the forecast date, day before a public holiday, day after a public holiday × group
- New Year's Eve × group
- Kiel Week × group (from the course file `kiwo.csv`; the dates are published long in advance)
- linear trend (years since 01.07.2013) × group

**Holidays (provisional, D6 still open):** Aia's list `0_DataPreparation/aia-holidaysDE.csv` (national holidays), plus Reformation Day (31.10.) from 2018 on, when it became a public holiday in Schleswig-Holstein. School holidays follow once D6 is decided.

No weather and no seasonal bread features: those are K3 and K4.

- **Dry run (evaluation):** fit on sales up to 31.07.2017, forecast all 1,841 validation rows.
- **Submission:** fit on all sales up to 31.07.2018, forecast every row of `external_data/test.csv`, write `external_data/submissions/cardK02_calendar_regression.csv` (local only).

## Decision rule
Adopt as the new Kaggle reference if the dry-run MAPE over all rows is strictly lower than K1's (22.0 %) on the same 1,841 rows. Report MAPE and MAE per product group, including groups that get worse. Also report the **adjusted R² on the training data** (statsmodels OLS; course task week 6; for information only).

## Checks
- Existing checks stay green.
- New `checks/test_cardK02_calendar_regression.py`. Sources of truth: the raw sales file (1,841 validation rows, the same IDs as K1, MAPE re-computed from the raw turnover), the holiday list (the holiday flag of sampled rows equals a direct lookup in the CSV), `kiwo.csv` (Kiel Week flag by direct lookup), and `sample_submission.csv` (IDs, order, columns `id,Umsatz`). A leakage check refits the dry-run model on a copy of the data where all validation turnover is replaced by random numbers: the validation forecasts must not change.

## Blocked by
None. Holiday sources are provisional (D6).

## Card sequence (context for `/implement-experiment`)

This is **K2** of the Kaggle track. `/implement-experiment` builds one card at a time, so keep the others in mind:

- Kaggle track: [K1 baseline](K01-kaggle-baseline.md) (done, 22.0 %), **K2 calendar regression** (this card), [K3 + weather × product group](K03-weather-by-group.md), [K4 + seasonal bread season profile](K04-seasonal-bread-profile.md); later the neural network (week 8).
- Next-day track: [1 baseline](01-end-to-end-baseline.md) (done), [2 raw sales model](02-raw-sales-model.md), [3 weekday and holidays](03-weekday-and-holidays.md).

Every Kaggle card writes `2_BaselineModel/outputs/cardKNN_predictions.csv` (validation dry run) and `cardKNN_scores.csv` in the format of K1 (segment `all rows` for the criterion), plus a submission file in `external_data/submissions/`. Kaggle cards never use sales from the year they forecast. Build the feature code so that K3 and K4 only add their one change.
