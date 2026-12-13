# Kaggle card K1: Kaggle baseline (mean per product group × weekday × month)

**Label:** experiment, ready-for-agent
**Status:** implemented 2026-12-08 (first called card 4, renamed to K1 the same day: Kaggle cards have their own numbering) (see [experiment log](../experiments/LOG.md)). Baseline for the Kaggle variant, chosen as suggested on the competition page ([decision 2026-12-08](../DECISIONS.md)).

## Hypothesis
The competition's suggested baseline can be built end to end for the Kaggle variant: no sales of the forecast year are used, every test ID gets a forecast, and the file is accepted by Kaggle. In the dry run on the validation year it scores about 22 % MAPE over all rows (exploratory notebook `rebecca-kaggle-baseline-ideas.ipynb`).

## Change
New track, no previous best. Forecast = mean turnover of the same product group on the same weekday in the same month over all known years. If that combination never occurred, use the mean of the group in that month, then of the group.
- **Dry run (evaluation):** means from sales up to 31.07.2017, forecast the whole validation year (01.08.2017 – 31.07.2018), MAPE over all rows and per group.
- **Submission:** means from all sales up to 31.07.2018, forecast every row of `external_data/test.csv`, write `external_data/submissions/cardK01_kaggle_baseline.csv` (local only, like all Kaggle files).

## Decision rule
Adopt as the Kaggle reference if all checks are green and the submission file matches the template. Every later Kaggle card must beat its dry-run MAPE over all rows on the validation year.

## Checks
- Existing checks stay green.
- New `checks/test_cardK01_kaggle_baseline.py`. Sources of truth: the raw sales file (the means are re-computed from rows up to the cutoff only, which also proves that no validation sales were used), the 1,841 validation rows from the data fact sheet, and `sample_submission.csv` (same IDs, same order, same column names `id,Umsatz`). The submission checks are skipped when the Kaggle files are not downloaded.

## Blocked by
None.

## Card sequence (context for `/implement-experiment`)

This is **K1**, the first card of the **Kaggle track** (Kaggle cards are numbered K1, K2, … separately from the next-day cards 1, 2, 3). `/implement-experiment` builds one card at a time, so keep the others in mind:

- Next-day track: [1 baseline](01-end-to-end-baseline.md) (done), [2 raw sales model](02-raw-sales-model.md), [3 weekday and holidays](03-weekday-and-holidays.md).
- Kaggle track: **K1 baseline** (this card), then [K2 calendar regression](K02-calendar-regression.md), [K3 + weather × product group](K03-weather-by-group.md), [K4 + seasonal bread season profile](K04-seasonal-bread-profile.md) (carded 2026-12-13); later the neural network. The median of the same weekday ± 2 weeks one year earlier (exploratory dry run 18.8 %) is not carded.

Every Kaggle card writes `2_BaselineModel/outputs/cardKNN_predictions.csv` (validation dry run) and `cardKNN_scores.csv` in the format of card 1 (segment `all rows` for the criterion), plus a submission file in `external_data/submissions/`. Kaggle cards never use sales from the year they forecast.
