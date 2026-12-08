# Card 3: Add weekday and Schleswig-Holstein holidays

**Label:** experiment
**Status:** DRAFT, not approved. From hypothesis 2 of the [analysis plan](plan-next-day-turnover.md).

## Hypothesis
Adding the weekday of the forecast date (Monday to Sunday) and Schleswig-Holstein public and school holidays lowers the validation MAPE over all rows compared with the raw sales model (card 2).

## Change
Add weekday (one-hot, Monday to Sunday) and holiday flags for the forecast date to the card 2 model. Nothing else changes.

## Decision rule
Keep the features if the validation MAPE over all rows falls compared with card 2 on the same rows ([decision 2026-12-08](../DECISIONS.md)). Report per-group changes. The resulting model must also beat the same-weekday baseline before it counts as an improvement over current practice.

## Checks
- Card 1 and card 2 checks stay green.
- New: holiday dates match the approved calendar source (independent list); exactly one weekday column is 1 per row; row count unchanged after the holiday join.

## Blocked by
Card 2. Approved holiday sources (Aia, with the team).

## Card sequence (context for `/implement-experiment`)

This is card 3 of a series; `/implement-experiment` builds one card at a time, so keep the later cards in mind:

1. [End-to-end baseline](01-end-to-end-baseline.md): the pipeline and the reference score (done).
2. [Raw sales model](02-raw-sales-model.md): linear regression on sales known at closing time.
3. [Weekday and holidays](03-weekday-and-holidays.md): adds calendar features to card 2.
4. [Kaggle baseline](04-kaggle-baseline.md): first card of the separate Kaggle track (no recent sales), done.
5. Later, not yet carded: weather, Kiel Week, inflation, a neural network (week 8), further Kaggle cards.

Every card writes `2_BaselineModel/outputs/cardNN_predictions.csv` and `cardNN_scores.csv` in the format of card 1 (same columns, same scored rows, segment `all rows` for the criterion), so cards can be compared row by row. Build code so the next card only has to add its one change; do not change the scored rows or the checks of earlier cards.
