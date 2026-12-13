# Kaggle card K4: Seasonal bread follows the weeks before Christmas, not the month

**Label:** experiment
**Status:** implemented 2026-12-13: dry run **17.85 %** (K3: 17.99 %), seasonal bread 49.9 → 45.1 %; adopted, best Kaggle model so far (see [experiment log](../experiments/LOG.md)). From hypothesis 6 of the [analysis plan](plan-next-day-turnover.md#hypotheses).

## Hypothesis
Seasonal bread sells little in the first weeks of its season and most in Advent. In the training seasons 2013 – 2016 plus the validation season 2017 (profiled before this card, see the [offer rule proposal](../docs/seasonal-bread-offer-rule.md)), mean turnover was about 38 – 50 in the first three weeks of the season and about 91 – 93 two to three weeks before Christmas. The month (November / December) captures this only roughly. Replacing month by "weeks before Christmas" and "weeks since the season start" for group 6 lowers its MAPE (K1: 54.3 %, the worst group) and therefore the MAPE over all rows.

## Change
In the best model so far (K3, or K2 if weather was not kept), for **group 6 only**, replace the month by:
- weeks until 24 December (bins: 7+, 6, 5, 4, 3, 2, 1, 0 weeks, after Christmas)
- weeks since the first sales day of the season (bins: week 1, 2, 3, later)

**Season start:** the first date of group 6 in the rows to forecast. On Kaggle the offer days are given by `test.csv` (01.11. – 28.12.2018), and in the dry run the validation season starts on 30.10.2017. This uses the offer schedule, not turnover, so it is known in advance (the manager decides it). Other groups are unchanged.

## Decision rule
Keep if the dry-run MAPE of group 6 falls **and** the MAPE over all rows is strictly lower than that of the model it builds on, on the same 1,841 rows. Report the adjusted R² on the training data.

## Checks
- Earlier Kaggle checks stay green.
- New `checks/test_cardK04_seasonal_bread_profile.py`. Sources of truth: the calendar (weeks until 24 December computed independently for sampled dates), the first group 6 date in the raw sales file per season and in `test.csv`, and the fact that the features are zero for groups 1 – 5.

## Blocked by
K3.

## Related decision
The next-day track needs a rule for *which* days seasonal bread is on offer (D5). A proposal derived from the past seasons is in [docs/seasonal-bread-offer-rule.md](../docs/seasonal-bread-offer-rule.md); the team decides it. K4 does not need it, because Kaggle gives the offer days.

## Card sequence (context for `/implement-experiment`)

- Kaggle track: [K1](K01-kaggle-baseline.md) (done), [K2](K02-calendar-regression.md), [K3](K03-weather-by-group.md), **K4 seasonal bread season profile** (this card); later the neural network (week 8).
- Next-day track: [1](01-end-to-end-baseline.md), [2](02-raw-sales-model.md), [3](03-weekday-and-holidays.md).

Outputs: `2_BaselineModel/outputs/cardK04_predictions.csv`, `cardK04_scores.csv`, submission `external_data/submissions/cardK04_seasonal_bread_profile.csv`.
