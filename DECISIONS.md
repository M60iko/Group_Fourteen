# Decisions

Newest first. One entry per decision taken at a stop point.

## 2026-12-13: Weather gaps are filled from DWD Kiel-Holtenau (D8)

**Canvas block:** [7 (data decisions)](CANVAS.md#7-data-decisions-)

**Decision:** Missing weather values are filled as tested in the [weather feature notes, update 2026-11-30](docs/feature-weather-rebecca.md#update-2026-11-30-imputation-final-encoding-and-embedding): course file first, then the DWD station 02564 Kiel-Holtenau converted with a linear formula learned on weather up to 30.07.2017, then a fallback (temperature: last earlier value; cloud cover: estimate from DWD sunshine and rain; wind: monthly normal). Every filled value carries a flag. A blank weather code counts as dry (flag `wx_code_blank`). Models use `0_DataPreparation/weather_features_imputed.csv`, which also covers the Kaggle year.

**Reason:** on validation days with known values the DWD conversion halves the error of "last earlier value" (temperature 0.97 °C vs 2.04 °C; cloud cover 0.92 vs 1.98 eighths). Days with a blank code look like dry days (77 % without precipitation in both).

**Alternatives considered:** last earlier day (the first proposal), monthly normal; both less accurate.

**Leakage review:** the conversion formula is learned on weather up to 30.07.2017 only; every value used for forecast date D is from D − 1 or earlier.

**Decided by:** team, 2026-12-13.

## 2026-12-11: Success criterion, experiment cards and card 1 reference confirmed

**Canvas block:** [4 (success)](CANVAS.md#4-success-), [9 (experiments)](CANVAS.md#9-experiments-)

**Decision:**
- **D0:** the MAPE over all rows (decision of 2026-12-08) is the success criterion for every card.
- **D1:** cards [01](issues/01-end-to-end-baseline.md), [02](issues/02-raw-sales-model.md) and [03](issues/03-weekday-and-holidays.md) are approved in size, order and decision rules. This includes linear regression for card 2. Card 3 stays blocked until card 2 is done and the holiday sources are approved (D6).
- **D3:** card 1 (same weekday last week) is the reference for the next-day track: **validation MAPE over all rows 22.0 %** on 1,799 rows.
- The two analysis plan drafts are merged into [one plan](issues/plan-next-day-turnover.md). Hypotheses 1–2 are unchanged. Hypotheses 3–7 (day before a holiday, weather, Kiel Week, seasonal bread, inflation) were added from an earlier draft of 2026-11-30 as *proposed* and are not yet carded.

**Reason:** the week 6 cards need a confirmed criterion and reference. `/review-results` recommended accepting card 1.

**Decided by:** team catch-up, 2026-12-11. Open for objections from every member at the next session.

## 2026-12-08: Kaggle baseline is the mean per product group × weekday × month

**Canvas block:** [4 (success)](CANVAS.md#4-success-), [9 (experiments)](CANVAS.md#9-experiments-)

**Decision:** The Kaggle variant gets its own baseline, the one suggested on the competition page: the mean turnover per product group, weekday and month over all known years ([Kaggle card K1](issues/K01-kaggle-baseline.md)). Every later Kaggle model must beat its dry-run MAPE over all rows on the validation year (22.0 %). Next Kaggle cards: the median of the same weekday ± 2 weeks one year earlier, then a linear regression with calendar, holidays, Kiel Week and trend.

**Reason:** The next-day baseline (same weekday last week) needs recent sales, which the test year does not have. The competition asks that every later model beats this baseline.

**Alternatives considered:** same weekday one year earlier as the baseline (dry run 22.7 %, noisier); see the [exploratory dry run](2_BaselineModel/rebecca-kaggle-baseline-ideas.ipynb).

**Decided by:** team catch-up, 2026-12-08 (to be confirmed at the next session).

## 2026-12-08: Success criterion is the MAPE over all rows

**Canvas block:** [4 (success)](CANVAS.md#4-success-)

**Decision:** A model counts as better than another (and than the same-weekday baseline) if its **validation MAPE over all scored rows** (every date × product group, pooled) is strictly lower, on the same rows. This replaces the provisional daily-total MAE rule of 2026-12-04. MAPE and MAE per product group and for the daily total are still reported alongside.

**Reason:** Kaggle scores the submission with exactly this MAPE, and the course asks for the MAPE overall and per product group. Using the same metric for decisions avoids optimising for one number and being graded on another. It also takes the open daily-total eligibility question off the critical path: the daily total is now reported for information only.

**Consequences to keep in mind:** MAPE weighs errors on small turnover heavily (seasonal bread, confectionery), and it penalises over-forecasts more than under-forecasts of the same size in money. This differs from the decision of 2026-11-20 to weigh over- and under-baking equally. MAPE is undefined when actual turnover is 0, so absent sales rows must not be filled with 0 in scored data.

**Alternatives considered:** MAPE of the daily total (still needs the eligibility rule); keeping MAE (does not match the grading).

**Decided by:** team catch-up, 2026-12-08. Confirmed 2026-12-11 (D0, see the entry above).

**Reference:** baseline re-scored in the [experiment log](experiments/LOG.md): validation MAPE over all rows 22.0 %.

## 2026-12-08: Card 2 uses linear regression

**Canvas block:** [9 (experiments)](CANVAS.md#9-experiments-)

**Decision:** The first trained model ([card 2](issues/02-raw-sales-model.md)) is a linear regression on sales known at closing time and the one-hot product group.

**Reason:** It is the week 6 model, each coefficient can be explained to the team and the client, and it gives a simple reference before the neural network.

**Decided by:** team catch-up, 2026-12-08. Confirmed 2026-12-11 with the card approval (D1).

## 2026-12-04: Next-day analysis plan checkpoints and model order

**Decision:** The team confirmed the six checkpoints. Start with a raw sales model that includes turnover through today's closing time, then add weekday and Schleswig-Holstein public and school holidays. Estimate seasonal bread offer periods from comparable times in earlier years. Defer the Kaggle variant.

**Updated 2026-12-08:** the daily-total MAE rule below is replaced by the MAPE over all rows (see the entry of 2026-12-08). Shared coverage still applies.

**Provisional evaluation rule:** Compare on shared coverage with the seven-day baseline and require lower validation daily-total MAE. Report MAPE alongside MAE. Shared coverage avoids introducing a second baseline rule, and MAE expresses forecast error in turnover. Daily-total eligibility and MAPE handling if actuals can be zero remain open, as do the exact seasonal bread rule and the holiday sources.

**Reference:** [Next-day analysis plan](issues/plan-next-day-turnover.md)

## 2026-12-01: One-hot encoding of the product group

**Canvas block:** [7 (data decisions)](CANVAS.md#7-data-decisions-)

**Decision:** `Warengruppe` is one-hot encoded into six 0/1 columns (`group_1_bread` … `group_6_seasonal_bread`). The six categories are fixed from the dataset documentation, so all columns exist in every slice of the data. See `0_DataPreparation/marco-products.ipynb`.

**Reason:** The codes 1–6 are labels without order or distance. One-hot encoding lets a model learn a separate effect per group. The notebook checks that row counts and turnover per group are unchanged.

**Alternatives considered:** Using the code as a number, rejected because it implies a meaningless order. A learned embedding (a few numbers per group, learned during training) could be tried later, once a neural network is trained. It could reflect that some groups are similar, and that customers may switch to another group when their preferred product is sold out.

**Decided by:** Marco (feature owner).

**Leakage review:** None. The product group is known at closing time, and the category list is fixed in advance rather than learned from the data.

## 2026-11-27: Feature and product group ownership

**Canvas blocks:** [6 (known in advance)](CANVAS.md#6-known-in-advance-) and [7 (data decisions)](CANVAS.md#7-data-decisions-)

**Decision:** The team assigned feature implementation and product group responsibility as follows.

| Owner | Builds | Responsible for |
|---|---|---|
| Maria | Inflation | 4 Confectionery, 5 Cakes |
| Rebecca | Weather and temperature | 1 Bread, 6 Seasonal bread |
| Marco | Product group | 3 Croissants |
| Aia | Holidays, date and Kiel Week | 2 Rolls |

**Reason:** Assign a builder to each feature and an owner to each of the six product groups.

**Decided by:** Marco, Aia, Maria, Rebecca.

**Leakage review:** Use today's observed weather and temperature at closing time. Holiday scope is Schleswig-Holstein. The available Kiel Week data is a historical binary indicator, and next-day availability still needs confirmation. Missing weather handling and whether to use inflation remain open in the [canvas](CANVAS.md#open-questions). Maria owns the inflation work if the team proceeds with it.

## 2026-11-20: Inflation is added as a data source
**Canvas block:** 2, 5, 6
**Decision:** Monthly inflation for Germany (Eurostat HICP, all items and bread and cereals) is added as an additional data source.
**Reason:** Team request; turnover is measured in money, so price changes may shift it.
**Alternatives considered:** National CPI of Destatis (VPI), not used because the Eurostat series is openly downloadable without a login; both measure German consumer prices. The period was extended from 2013 – 2018 to 01/2012 – 07/2019 for the year-on-year rate, the one-month delay and the Kaggle test year.
**Decided by:** Marco, Aia, Maria, Rebecca (delay and use still open, see canvas)

## 2026-11-20: What is known in advance
**Canvas block:** 6
**Updated 2026-11-27:** The weather and Kiel Week assumptions below are superseded by the current [canvas block 6](CANVAS.md#6-known-in-advance-). For weather this means: a forecast for date *D* uses the weather **observed on *D − 1*** (known at closing time), not the observed weather of *D* as a stand-in for a forecast.
**Decision:** Features may use sales up to and including today, tomorrow's calendar, whether seasonal bread is on offer, and the weather forecast (observed weather as a stand-in). Tomorrow's sales and anything computed from them are excluded. In the Kaggle variant no sales after 31.07.2018 are used.
**Reason:** The forecast is made at closing time of the day before; everything else would be leakage.
**Alternatives considered:** Leaving weather out because only observed weather exists, rejected; it is kept and named as a slightly optimistic stand-in.
**Decided by:** Marco, Aia, Maria, Rebecca

## 2026-11-20: Time-based data split
**Canvas block:** 4, 6
**Decision:** Training 01.07.2013 – 31.07.2017, validation 01.08.2017 – 31.07.2018, test = Kaggle file.
**Reason:** A time series must be split by date so that the model never learns from the future.
**Alternatives considered:** Random split, rejected because it leaks future information.
**Decided by:** Marco, Aia, Maria, Rebecca

## 2026-11-20: Success criterion
**Canvas block:** 4
**Updated 2026-12-08:** superseded by "Success criterion is the MAPE over all rows" (2026-12-08).
**Decision:** A model must beat the baseline (same weekday last week) at least on the daily total of all groups; the goal is to beat it in every group.
**Reason:** The total matters most for the daily plan; groups where the model is worse are reported openly.
**Alternatives considered:** Requiring a win in every group (agent's recommendation), relaxed to the total as the minimum.
**Decided by:** Marco, Aia, Maria, Rebecca

## 2026-11-20: Over- and under-baking weighed equally for now
**Canvas block:** 4
**Decision:** Both kinds of error count the same until the client says otherwise.
**Reason:** There is no cost data; MAPE and MAE are symmetric.
**Alternatives considered:** An asymmetric metric, postponed until costs are known.
**Decided by:** Marco, Aia, Maria, Rebecca

## 2026-11-20: Metrics
**Canvas block:** 4
**Decision:** MAPE and MAE (error in turnover), each per product group and for the daily total of all groups, on validation data next to the training score.
**Reason:** MAPE is the course metric; MAE shows the size of the error in turnover; the total shows the quality of the whole daily plan.
**Alternatives considered:** MAPE per group only (agent's recommendation), extended by the team.
**Decided by:** Marco, Aia, Maria, Rebecca

## 2026-11-20: Seasonal bread is included
**Canvas block:** 1
**Decision:** All six product groups are forecast. Seasonal bread is forecast only on days when it is on offer.
**Reason:** The operations manager knows in advance whether it is on offer, and the course asks for the MAPE of all six groups.
**Alternatives considered:** Leaving seasonal bread out (only about 1% of turnover), rejected because it is part of the decision and the evaluation.
**Decided by:** Marco, Aia, Maria, Rebecca

## 2026-11-20: The canvas covers the next-day decision; Kaggle is a separate variant
**Canvas block:** 1, 4
**Decision:** The canvas describes the real forecast for tomorrow. The Kaggle forecast (08/2018 – 07/2019) is evaluated as a separate variant.
**Reason:** In the Kaggle year no sales are known, so the two variants have different rules for what is known in advance. Keeping them apart avoids leakage.
**Alternatives considered:** One canvas for the Kaggle task only, rejected because it does not match the client's daily decision.
**Decided by:** Marco, Aia, Maria, Rebecca

## 2026-11-20: Baseline is the same weekday of the previous week
**Canvas block:** 1, 4
**Decision:** Current practice is taken to be "the same as on the same weekday of the previous week", and this rule is the baseline every model must beat.
**Reason:** It describes how the operations manager decides today.
**Alternatives considered:** Yesterday's turnover as baseline, not chosen because it ignores the weekly pattern.
**Decided by:** Marco, Aia, Maria, Rebecca

## 2026-11-20: Decision is made at closing time
**Canvas block:** 1, 6
**Decision:** The amounts for tomorrow are set once a day at closing time.
**Reason:** Team decision. As a consequence, today's sales are complete and may be used for the forecast.
**Alternatives considered:** Around 2 pm (agent's recommendation), when today's sales would still be incomplete.
**Decided by:** Marco, Aia, Maria, Rebecca

## 2026-11-20: Turnover is the stand-in for the baking quantity
**Canvas block:** 1
**Decision:** The analysis forecasts turnover per product group; the operations manager converts it into baking quantities.
**Reason:** The data has no unit counts, costs or unsold goods.
**Alternatives considered:** Forecasting quantities directly, not possible with this data.
**Decided by:** Marco, Aia, Maria, Rebecca

<!--
## YYYY-MM-DD: <short title>
**Canvas block:** <number>
**Decision:** <what was decided>
**Reason:** <why>
**Alternatives considered:** <what else, and why not>
**Decided by:** <names>
-->
