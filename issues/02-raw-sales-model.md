# Card 2: Raw sales model (turnover through today's closing time)

**Label:** experiment
**Status:** DRAFT, not approved. From hypothesis 1 of the [analysis plan](plan-next-day-turnover.md). The team decides the model type (week 6 topic) before this card is ready for an agent.

## Hypothesis
A model that uses sales known at closing time (for example today's turnover and the turnover seven days earlier, per product group) lowers validation MAE for the daily total compared with the same weekday last week.

## Change
Replace the seven-day rule by a model fitted on training data that uses only past turnover of the same product group, plus the one-hot product group. No calendar, weather, holiday or inflation features.

## Decision rule
(From the confirmed plan.) Adopt if validation daily-total MAE is strictly lower than the baseline's on the same eligible days. Report MAPE and MAE per group and for the daily total, on training and validation, including groups where the model is worse. It then becomes the reference for feature comparisons.

## Checks
- All card 1 checks stay green.
- New: every lag feature is shifted, so no row uses turnover from its own forecast date or later. Spot-check sampled feature values against the raw file. Training rows end before 2017-08-01; the model is fitted on training rows only. Scored rows equal card 1's scored rows.

## Blocked by
Card 1. Team decision on the model type.
