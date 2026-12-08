# Card 2: Raw sales model (turnover through today's closing time)

**Label:** experiment
**Status:** ready for agent; next card. From hypothesis 1 of the [analysis plan](plan-next-day-turnover.md). Model type decided 2026-12-08: linear regression.

## Hypothesis
A model that uses sales known at closing time (for example today's turnover and the turnover seven days earlier, per product group) lowers the validation MAPE over all rows compared with the same weekday last week (card 1: 22.0 %).

## Change
Replace the seven-day rule by a **linear regression** fitted on training data that uses only past turnover of the same product group, plus the one-hot product group. No calendar, weather, holiday or inflation features.

## Decision rule
Adopt if the validation MAPE over all rows is strictly lower than the baseline's on the same rows ([decision 2026-12-08](../DECISIONS.md)). Report MAPE and MAE per group and for the daily total, on training and validation, including groups where the model is worse. It then becomes the reference for feature comparisons.

## Checks
- All card 1 checks stay green.
- New: every lag feature is shifted, so no row uses turnover from its own forecast date or later. Spot-check sampled feature values against the raw file. Training rows end before 2017-08-01; the model is fitted on training rows only. Scored rows equal card 1's scored rows.

## Blocked by
Card 1 (done).

## Card sequence (context for `/implement-experiment`)

This is card 2 of a series; `/implement-experiment` builds one card at a time, so keep the later cards in mind:

1. [End-to-end baseline](01-end-to-end-baseline.md): the pipeline and the reference score (done).
2. [Raw sales model](02-raw-sales-model.md): linear regression on sales known at closing time.
3. [Weekday and holidays](03-weekday-and-holidays.md): adds calendar features to card 2.
4. [Kaggle baseline](04-kaggle-baseline.md): first card of the separate Kaggle track (no recent sales), done.
5. Later, not yet carded: weather, Kiel Week, inflation, a neural network (week 8), further Kaggle cards.

Every card writes `2_BaselineModel/outputs/cardNN_predictions.csv` and `cardNN_scores.csv` in the format of card 1 (same columns, same scored rows, segment `all rows` for the criterion), so cards can be compared row by row. Build code so the next card only has to add its one change; do not change the scored rows or the checks of earlier cards.
