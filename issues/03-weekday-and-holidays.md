# Card 3: Add weekday and Schleswig-Holstein holidays

**Label:** experiment
**Status:** DRAFT, not approved. From hypothesis 2 of the [analysis plan](plan-next-day-turnover.md).

## Hypothesis
Adding the weekday of the forecast date (Monday to Sunday) and Schleswig-Holstein public and school holidays lowers validation daily-total MAE compared with the raw sales model (card 2).

## Change
Add weekday (one-hot, Monday to Sunday) and holiday flags for the forecast date to the card 2 model. Nothing else changes.

## Decision rule
(From the confirmed plan.) Keep the features if validation daily-total MAE falls compared with card 2 on the same rows. Report per-group changes. The resulting model must also beat the same-weekday baseline before it counts as an improvement over current practice.

## Checks
- Card 1 and card 2 checks stay green.
- New: holiday dates match the approved calendar source (independent list); exactly one weekday column is 1 per row; row count unchanged after the holiday join.

## Blocked by
Card 2. Approved holiday sources (Aia, with the team).
