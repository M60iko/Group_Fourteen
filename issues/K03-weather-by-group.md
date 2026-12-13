# Kaggle card K3: Add the weather of the day before, with a separate effect per product group

**Label:** experiment
**Status:** implemented 2026-12-13: dry run **18.0 %** (K2: 18.1 %), kept by the decision rule, but the gain is within chance and seasonal bread gets worse (see [experiment log](../experiments/LOG.md)). From hypothesis 4 of the [analysis plan](plan-next-day-turnover.md#hypotheses).

## Hypothesis
Product groups react differently to the weather. After warm days rolls and croissants sell slightly more, while confectionery, cakes and seasonal bread sell less; bread hardly reacts ([weather feature notes](../docs/feature-weather-rebecca.md#what-to-expect)). Adding the weather of the day before, with a separate effect per product group, lowers the dry-run MAPE over all rows compared with K2. The expected gain is small, because warm weather is largely "summer", which the month already encodes.

## Change
Add to the K2 model, from `0_DataPreparation/weather_features_imputed.csv` (weather of the day before the forecast date, gaps filled from DWD Kiel-Holtenau, [decision 2026-12-13](../DECISIONS.md)):
- temperature deviation from the monthly normal (`temp_anomaly_prev_day`) × group
- temperature classes (`temp_bin_*`, reference mild) × group, so that thresholds such as "hot day" can act differently per group
- weather groups (`wx_*`, reference dry) × group
- cloud cover (`cloud_prev_day`) and wind (`wind_prev_day`), pooled over groups
- weekend × temperature class (hypothesis H1 from week 3)

Nothing else changes. The same weather file is used for the dry run and the submission, so validation and test year get identical feature definitions. (`external_data/kaggle_test_merged.csv` filled gaps with earlier days only; it is not used here.)

## Decision rule
Keep the weather features if the dry-run MAPE over all rows is strictly lower than K2's on the same 1,841 rows. Report the change per product group (expected: seasonal bread, confectionery and cakes improve; bread does not). Report the adjusted R² on the training data. If the overall MAPE does not fall, record weather as "no gain on top of the calendar" in the [experiment log](../experiments/LOG.md) and carry K2 forward to K4.

## Checks
- K1 and K2 checks stay green.
- New `checks/test_cardK03_weather_by_group.py`. Sources of truth: the raw weather file `wetter.csv` (for sampled rows, the temperature used equals the raw value of the day before the forecast date, unless the row is flagged as imputed), the DWD file for imputed days, and the count of imputed test dates against the gaps in `wetter.csv`. Every weather date is earlier than its forecast date. Every validation and test row has weather after the join (no blanks).

## Blocked by
K2.

## Card sequence (context for `/implement-experiment`)

- Kaggle track: [K1 baseline](K01-kaggle-baseline.md) (done), [K2 calendar regression](K02-calendar-regression.md), **K3 + weather × product group** (this card), [K4 + seasonal bread season profile](K04-seasonal-bread-profile.md); later the neural network (week 8).
- Next-day track: [1](01-end-to-end-baseline.md), [2](02-raw-sales-model.md), [3](03-weekday-and-holidays.md).

Outputs: `2_BaselineModel/outputs/cardK03_predictions.csv`, `cardK03_scores.csv`, submission `external_data/submissions/cardK03_weather_by_group.csv`.
