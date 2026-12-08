# Next-day bakery turnover analysis plan

## Decision and questions

At closing time, the operations manager decides how much to bake tomorrow for each product group at one branch. The analysis forecasts tomorrow’s turnover and assesses whether weekday and holiday information improves that forecast. The manager converts turnover into baking quantities.

## Hypotheses

1. A model using raw sales data available at closing time will lower the validation MAPE over all rows compared with the same weekday last week. Run both forecasts on shared scoring coverage. Keep the raw sales model as the reference for feature comparisons and require a strictly lower MAPE over all rows to consider it an improvement over current practice.
2. Adding weekday and Schleswig-Holstein public and school holidays will lower the validation MAPE over all rows compared with the raw sales model. Compare the models on the same rows with the same evaluation protocol. Keep the added features if the MAPE over all rows falls. Report per-group changes and require the resulting model to beat the same-weekday baseline before considering it an improvement over current practice.

## Target and unit

Predict recorded turnover (`Umsatz`) for one forecast date (`Datum`) and product group (`Warengruppe`) at closing time the day before. Forecast seasonal bread using comparable calendar periods from earlier years to estimate when it is on offer, with the exact calendar rule to be agreed before scoring that group. Use only earlier years to construct the estimate for each forecast date.

## Data and known in advance

Use the course sales records. Include turnover recorded through today’s closing time, using the associated date and product group to align sales history to the forecast row. Product group is known in advance and uses the six fixed one-hot categories when encoded for modelling. Tomorrow’s turnover and aggregates that include it are excluded.

For the second model, derive weekday from the forecast date, ordered Monday through Sunday, and use Schleswig-Holstein public and school holiday calendars available at closing time. Match calendar information by forecast date and preserve observed sales keys. If weather is explored later, match observations from the day before the forecast date and preserve sales coverage. Use [the decision log](../DECISIONS.md) for feature decisions.

## Split and evaluation

Train on 1 July 2013 through 31 July 2017 and use 1 August 2017 through 31 July 2018 for tuning and model comparison. For each validation forecast, simulate the historical closing-time cutoff, including sales observed earlier in validation when available by that cutoff. Fit learned preprocessing on training data only. Reserve the Kaggle file for one final evaluation of the separate Kaggle variant when that work resumes.

## Baseline and success

The baseline uses the same product group’s turnover seven days earlier. Provisionally, compare forecasts on shared coverage without a fallback and report coverage by product group and eligible day. The historical profile found 248 training rows and 42 validation rows without an exact seven-day match. The success rule is a strictly lower validation MAPE over all scored rows (every date × product group, as on Kaggle) than the baseline, on the same rows (updated 2026-12-08, see the decision log; it replaces the provisional daily-total MAE rule). Report MAPE and MAE on training and validation for each product group and the daily total, including groups where the model falls short. Note that MAPE penalises over-prediction more than under-prediction of the same size in money.

## Checkpoints

| Checkpoint | Check and independent reference |
|---|---|
| Load | Compare row counts, columns, and types with the source records and schema. Verify 9,334 sales rows, unique date and product group keys, and group codes 1–6 against the source profile and key definition. |
| Merge | Compare observed sales keys and turnover before and after joining. Check calendar dates against approved calendars and the seasonal offer rule when available. If weather is added, spot-check prior-day matches against source observations and count unmatched rows. |
| Features | Trace sampled inputs to source dates and the closing-time cutoff. Verify that today’s closing turnover is available to the raw sales model, future turnover is excluded, one group indicator is active per row when encoded, and learned preprocessing uses training data only. Check availability at closing if Kiel Week or HICP is added later. |
| Split | Compare date boundaries with the agreed split and compare observed row counts with the source profile (7,493 training and 1,841 validation). Verify chronological order, disjoint dates, and validation-only tuning. Apply the Kaggle cutoff and test reservation when that variant resumes. |
| Predictions | Check for one finite, nonnegative forecast per expected date and group using the approved offer rule. Compare Kaggle IDs and order with the submission template when that variant resumes. |
| Metrics | Recompute sampled baseline values from the raw seven-day-earlier turnover. Verify MAPE and MAE with a hand-calculated example. Check matching scoring keys, eligible days, and product-group coverage before comparing scores. |

## Out of scope

The first two models cover the next-day forecast. Weather, Kiel Week, inflation, and the Kaggle variant are deferred. The analysis does not estimate unit quantities, unmet demand, or the effects of prices, promotions, or exceptional shocks.

## Open questions

- Rebecca and the team to define the comparable periods and prior-year rule for seasonal bread.
- The team to agree how absent sales rows affect daily-total eligibility and how to handle zero actuals in MAPE if they arise. Daily-total scoring depends on that decision.
- Aia and the team to confirm public and school holiday sources and historical availability before building the second model.
- The team and client to clarify whether over- and under-baking carry different costs.
