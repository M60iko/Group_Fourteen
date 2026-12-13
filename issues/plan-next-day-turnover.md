# Next-day bakery turnover analysis plan

**Label:** analysis-plan
**Status:** hypotheses 1–2, the split and the checkpoints were confirmed by the team on 2026-12-04. On 2026-12-11 this plan absorbed an earlier draft (`plan-next-day-forecast.md`, 2026-11-30): hypotheses 3–7, the Kaggle track and the detailed feature checks come from that draft. They are *proposed* and are not carded yet ([decision log](../DECISIONS.md)). The success rule everywhere is the MAPE over all rows (confirmed 2026-12-11).

## Decision and questions

At closing time, the operations manager decides how much to bake tomorrow for each product group at one branch. Today this follows the same weekday of the previous week. The analysis forecasts tomorrow's turnover per product group (Q-a). It also shows which factors known at closing time shift that turnover (Q-b): weekday, public and school holidays, season, today's weather, Kiel Week and inflation. The manager converts turnover into baking quantities.

## Hypotheses

Written before any model result. Each hypothesis is tested on validation data against the model without the feature, on the same rows. A feature is kept only if the **validation MAPE over all rows** falls. Changes per product group are always reported, including groups that get worse. Every card also reports the **adjusted R² on the training data** (statsmodels OLS), because the course asks for the linear model with the highest adjusted R². The decision itself still follows the validation MAPE.

### Confirmed (2026-12-04)

1. **Raw sales** *(card 2)*. A model using raw sales data available at closing time will lower the validation MAPE over all rows compared with the same weekday last week. Run both forecasts on shared scoring coverage. Keep the raw sales model as the reference for feature comparisons and require a strictly lower MAPE over all rows to consider it an improvement over current practice.
2. **Weekday and holidays** *(card 3)*. Adding weekday and Schleswig-Holstein public and school holidays will lower the validation MAPE over all rows compared with the raw sales model. Compare the models on the same rows with the same evaluation protocol. Keep the added features if the MAPE over all rows falls. Report per-group changes and require the resulting model to beat the same-weekday baseline before considering it an improvement over current practice.

### Proposed (from the draft of 2026-11-30, not yet carded)

Order: content questions first (holidays, weather, Kiel Week), then the slower effects. Each builds on the best model so far.

3. **Day before a holiday** *(proposed card 4)*. Bread and rolls sell much more on the day before a public holiday (Maundy Thursday, Easter Saturday, 23/24 December, New Year's Eve). *Test:* add a "day before a public holiday" flag and a New Year's Eve flag, with an interaction with the product group. *Expected:* lower error on these days. *Keep if* the MAPE over all rows falls; also report the MAPE on the flagged days separately, because they are few but costly. *Evidence so far:* in card 1 and K1 the largest errors fall on exactly these days. The [feature relevance check](../1_DatasetCharacteristics/rebecca-feature-relevance.ipynb) shows effects up to three times a normal day, but little change in the average.
4. **Today's weather** *(proposed card 5; Kaggle: K3)*. Today's weather (temperature, deviation from the monthly normal, cloud cover, wind, weather groups) improves the forecast for seasonal bread and, after hot days, for confectionery and cakes, but hardly for bread. *Test:* add weather features with an interaction temperature × product group. *Keep if* the MAPE over all rows falls and at least one group improves. *Evidence so far:* weather helps a lot alone, but almost nothing on top of month and trend ("warm is largely summer"); a small effect is expected. The weather gap rule is decided (D8).
5. **Kiel Week** *(proposed card 6)*. Kiel Week raises turnover in the groups most bought by visitors (rolls, croissants). *Test:* add the Kiel Week flag, if its availability at closing time is confirmed (D7; the dates are published long in advance). *Keep if* the MAPE over all rows falls; report rolls and croissants separately.
6. **Seasonal bread follows Advent** *(proposed card 7; Kaggle: K4)*. A "weeks before Christmas" feature fits group 6 better than the month. *Test:* compare both for group 6. *Keep if* the MAPE of group 6 falls and the MAPE over all rows does not rise. The next-day card is blocked by the offer rule (D5; [proposal](../docs/seasonal-bread-offer-rule.md)); K4 is not, because Kaggle gives the offer days.
7. **Inflation and trend** *(proposed card 8)*. Inflation explains slow level shifts. *Test:* add the published HICP value (or deflate turnover), and compare it with a simple linear trend. *Keep if* the MAPE over all rows falls; otherwise report it as not useful. Blocked by D9.

### Kaggle track (own numbering, no recent sales)

The test year has no sales, so holidays, Kiel Week and weather matter more there than in the next-day track. Every Kaggle card must beat K1's dry-run MAPE over all rows on the validation year (22.0 %).

- **[K2](K02-calendar-regression.md) Calendar regression** *(done 2026-12-13: 18.11 %)*. A linear regression on log turnover with weekday × group, month, holidays, the day before a holiday, New Year's Eve, Kiel Week and trend. Exploratory dry run: 18.2 % ([notebook](../2_BaselineModel/rebecca-kaggle-baseline-ideas.ipynb), method G).
- **[K3](K03-weather-by-group.md) Plus weather × product group** *(done 2026-12-13: 17.99 %, gain within chance)*. K2 plus the weather of the day before (DWD-filled, D8), with a separate effect per product group. Tests whether weather adds anything on top of the calendar.
- **[K4](K04-seasonal-bread-profile.md) Seasonal bread season profile** *(done 2026-12-13: 17.85 %)*. Hypothesis 6 for Kaggle: weeks before Christmas and weeks since the season start for group 6.

## Target and unit

Predict recorded turnover (`Umsatz`) for one forecast date (`Datum`) and product group (`Warengruppe`) at closing time the day before. Forecast seasonal bread using comparable calendar periods from earlier years to estimate when it is on offer, with the exact calendar rule to be agreed before scoring that group. Use only earlier years to construct the estimate for each forecast date. In the Kaggle variant, `test.csv` already lists only the 56 offer days of seasonal bread.

## Data and known in advance

- **Sources:** course sales, weather and Kiel Week files; Eurostat HICP for Germany; Schleswig-Holstein public and school holiday calendars (source still open, D6).
- **Sales history:** include turnover recorded through today's closing time, using the associated date and product group to align sales history to the forecast row. Tomorrow's turnover and aggregates that include it are excluded.
- **Product group:** known in advance; six fixed one-hot categories.
- **Calendar:** weekday from the forecast date, ordered Monday through Sunday; holiday calendars available at closing time, matched by forecast date.
- **Weather:** observations from the day before the forecast date. Gaps are filled from DWD Kiel-Holtenau, blank weather codes count as dry, each with a flag (D8, decided 2026-12-13). See the [weather notes](../docs/feature-weather-rebecca.md).
- **Inflation:** only a month already published at closing time.
- **Joins:** left joins on the forecast date keep every sales row; observed sales keys are preserved.
- **Learned transformations** (monthly temperature normals, scalers, encoders, imputations) are fitted on training data only.
- **Leakage boundary** ([canvas block 6](../CANVAS.md#6-known-in-advance-)): not known are tomorrow's sales of any group and anything computed from them (unshifted rolling means, totals that include tomorrow). In the Kaggle variant no sales after 31.07.2018 are known.
- Feature decisions go to [the decision log](../DECISIONS.md).

## Split and evaluation

Train on 1 July 2013 through 31 July 2017 and use 1 August 2017 through 31 July 2018 for tuning and model comparison. For each validation forecast, simulate the historical closing-time cutoff, including sales observed earlier in validation when available by that cutoff. Fit learned preprocessing on training data only. All feature choices and tuning use validation data only; the search budget is fixed before tuning starts. The Kaggle test file is scored once per final submission; no decision is taken after looking at its score. The next-day forecast (main) and the Kaggle forecast are evaluated separately.

## Baseline and success

- **Next-day baseline:** the same product group's turnover seven days earlier (card 1, accepted as the reference on 2026-12-11: validation MAPE over all rows **22.0 %** on 1,799 rows).
- **Kaggle baseline:** mean per product group × weekday × month (K1, dry run 22.0 %; public score 0.19512).
- **Coverage:** compare forecasts on shared coverage without a fallback and report coverage by product group and eligible day. The historical profile found 248 training rows and 42 validation rows without an exact seven-day match.
- **Success rule:** a strictly lower validation MAPE over all scored rows (every date × product group, as on Kaggle) than the baseline, on the same rows. Report MAPE and MAE on training and validation for each product group and the daily total, including groups where the model falls short.
- **Segments:** six product groups; seasonal bread only on offer days; days before holidays reported separately.
- **Caveat:** MAPE penalises over-prediction more than under-prediction of the same size in money.

## Checkpoints

Confirmed 2026-12-04:

| Checkpoint | Check and independent reference |
|---|---|
| Load | Compare row counts, columns, and types with the source records and schema. Verify 9,334 sales rows, unique date and product group keys, and group codes 1–6 against the source profile and key definition. |
| Merge | Compare observed sales keys and turnover before and after joining. Check calendar dates against approved calendars and the seasonal offer rule when available. If weather is added, spot-check prior-day matches against source observations and count unmatched rows. |
| Features | Trace sampled inputs to source dates and the closing-time cutoff. Verify that today's closing turnover is available to the raw sales model, future turnover is excluded, one group indicator is active per row when encoded, and learned preprocessing uses training data only. Check availability at closing if Kiel Week or HICP is added later. |
| Split | Compare date boundaries with the agreed split and compare observed row counts with the source profile (7,493 training and 1,841 validation). Verify chronological order, disjoint dates, and validation-only tuning. Apply the Kaggle cutoff and test reservation for the Kaggle variant. |
| Predictions | Check for one finite, nonnegative forecast per expected date and group using the approved offer rule. Compare Kaggle IDs and order with the submission template. |
| Metrics | Recompute sampled baseline values from the raw seven-day-earlier turnover. Verify MAPE and MAE with a hand-calculated example. Check matching scoring keys, eligible days, and product-group coverage before comparing scores. |

Additional checks for the proposed hypotheses 3–7 and the Kaggle track (from the draft; to be confirmed with each card):

| Checkpoint | Check | Source of truth |
|---|---|---|
| Load | Weather file has 2,601 rows, one per date | raw file / data fact sheet |
| Load | Inflation covers every month 01/2012 – 07/2019 exactly once | calendar of months |
| Merge | Row count after every left join equals the sales row count | sales file |
| Features | Weather date is earlier than the forecast date for every row | leakage boundary, block 6 |
| Features | Number of imputed weather dates equals the gaps of the raw file | raw weather file |
| Features | Inflation month is published before the forecast date | Eurostat release calendar |
| Features | Domain bounds: temperature −30 to 45 °C, cloud cover 0 – 8, turnover > 0 | domain knowledge |
| Features | A blank weather code lands in its own category | raw weather file |
| Predictions | Kaggle prediction IDs equal the test file IDs, same count, no blanks | Kaggle test file |

## Out of scope

- Unit quantities, unmet demand, prices, promotions and unsold goods (not in the data).
- Real weather forecasts (no historical forecasts available; observed weather of the day before is used).
- Effects of lockdowns or similar shocks (none in the data).
- An asymmetric cost of over- and under-baking (no cost data yet).

## Open questions

- Rebecca and the team to define the comparable periods and prior-year rule for seasonal bread (D5).
- The team to agree how absent sales rows affect daily-total eligibility (D4; the daily total is reported for information only).
- Aia and the team to confirm public and school holiday sources and historical availability before card 3 (D6).
- Aia and the team: is tomorrow's Kiel Week flag known at closing time (D7)?
- Maria and the team: inflation as a feature or for deflating turnover; which publication delay (D9).
- The team and client to clarify whether over- and under-baking carry different costs (D10).
