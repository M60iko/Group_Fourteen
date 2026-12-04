# Decisions

Newest first. One entry per decision taken at a stop point.

## 2026-12-04: Next-day analysis plan checkpoints and model order

**Decision:** The team confirmed the six checkpoints. Start with a raw sales model that includes turnover through today's closing time, then add weekday and Schleswig-Holstein public and school holidays. Estimate seasonal bread offer periods from comparable times in earlier years. Defer the Kaggle variant.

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
**Updated 2026-11-27:** The weather and Kiel Week assumptions below are superseded by the current [canvas block 6](CANVAS.md#6-known-in-advance-).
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
