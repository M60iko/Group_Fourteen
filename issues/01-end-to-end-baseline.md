# Card 1: End-to-end baseline (same weekday last week)

**Label:** experiment, ready-for-agent
**Status:** implemented 2026-12-08 (see [experiment log](../experiments/LOG.md)). Re-scored 2026-12-08 with the new criterion (MAPE over all rows): validation 22.0 %. Accepted as the reference on 2026-12-11 (D3); cards 1–3 approved the same day (D1).

## Hypothesis
The current practice, "bake what this product group sold on the same weekday last week", can be run end to end on the agreed split and gives the reference score every later card must beat. No improvement is expected; this card builds the pipeline.

## Change
None compared with current practice. Raw sales → load checkpoint → seven-day baseline (merge checkpoint) → date split → one prediction per scored row → MAPE over all rows (the success criterion), plus MAPE and MAE per product group and for the daily total, on training and validation data. Output: `2_BaselineModel/outputs/card01_predictions.csv` and `2_BaselineModel/outputs/card01_scores.csv`.

## Decision rule
Adopt as the reference if all checks are green and the scores are reproduced by the checks from the raw sales file. There is no model to beat yet.

## Checks
- Existing checks in `checks/` stay green.
- New: `checks/test_card01_baseline.py`. Sources of truth: the raw sales file (row counts 7,493 / 1,841 from the data fact sheet, IDs, turnover seven days earlier looked up directly by ID), the split definition in `DECISIONS.md`, and a hand-calculated MAPE/MAE example.

## Blocked by
None (can start immediately).

## Provisional choices (team to confirm)
- **Shared coverage:** rows without an exact seven-day match are not scored (no fallback), as in the plan.
- **Daily total (reported for information only since 2026-12-08):** a day counts if all five regular groups (1–5) were recorded and every recorded group, including seasonal bread, has a seven-day match. This copies the rule in `2_BaselineModel/first_next_day_forecast.ipynb`. Daily-total eligibility is still an open decision.

## Card sequence (context for `/implement-experiment`)

This is card 1 of a series; `/implement-experiment` builds one card at a time, so keep the later cards in mind:

1. [End-to-end baseline](01-end-to-end-baseline.md): the pipeline and the reference score (done).
2. [Raw sales model](02-raw-sales-model.md): linear regression on sales known at closing time.
3. [Weekday and holidays](03-weekday-and-holidays.md): adds calendar features to card 2.
4. Proposed in the [analysis plan](plan-next-day-turnover.md#hypotheses), not yet carded: 4 day before a holiday, 5 weather, 6 Kiel Week, 7 seasonal bread (Advent), 8 inflation and trend; later a neural network (week 8).

Separate **Kaggle track** (no recent sales, own numbering K1, K2, …): [K1 Kaggle baseline](K01-kaggle-baseline.md) (done).

Every card writes `2_BaselineModel/outputs/cardNN_predictions.csv` and `cardNN_scores.csv` in the format of card 1 (same columns, same scored rows, segment `all rows` for the criterion), so cards can be compared row by row. Build code so the next card only has to add its one change; do not change the scored rows or the checks of earlier cards.
