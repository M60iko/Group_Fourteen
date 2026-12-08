# Card 1: End-to-end baseline (same weekday last week)

**Label:** experiment, ready-for-agent
**Status:** implemented 2026-12-08 (see [experiment log](../experiments/LOG.md)). Card list drafted from the confirmed [analysis plan](plan-next-day-turnover.md); granularity and order still need team approval (see [TODO-TEAM-INPUT.md](../TODO-TEAM-INPUT.md)).

## Hypothesis
The current practice, "bake what this product group sold on the same weekday last week", can be run end to end on the agreed split and gives the reference score every later card must beat. No improvement is expected; this card builds the pipeline.

## Change
None compared with current practice. Raw sales → load checkpoint → seven-day baseline (merge checkpoint) → date split → one prediction per scored row → MAPE and MAE per product group and for the daily total, on training and validation data. Output: `2_BaselineModel/outputs/card01_predictions.csv` and `2_BaselineModel/outputs/card01_scores.csv`.

## Decision rule
Adopt as the reference if all checks are green and the scores are reproduced by the checks from the raw sales file. There is no model to beat yet.

## Checks
- Existing checks in `checks/` stay green.
- New: `checks/test_card01_baseline.py`. Sources of truth: the raw sales file (row counts 7,493 / 1,841 from the data fact sheet, IDs, turnover seven days earlier looked up directly by ID), the split definition in `DECISIONS.md`, and a hand-calculated MAPE/MAE example.

## Blocked by
None (can start immediately).

## Provisional choices (team to confirm)
- **Shared coverage:** rows without an exact seven-day match are not scored (no fallback), as in the plan.
- **Daily total:** a day counts if all five regular groups (1–5) were recorded and every recorded group, including seasonal bread, has a seven-day match. This copies the rule in `2_BaselineModel/first_next_day_forecast.ipynb`. Daily-total eligibility is still an open decision.
