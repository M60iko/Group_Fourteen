# Card K05 — Inflation Feature

**Objective.** Test whether adding the 2-month-lagged inflation feature improves the team's best linear regression model (K2) on the Kaggle competition metric (MAPE).

**Status.** In preparation. Expected completion: Week 6.

## Background

- **Task.** Kaggle competition *Bakery Sales Prediction (Winter 2026-27)*
- **Metric.** Mean Absolute Percentage Error (MAPE) over all 1,830 test rows
- **Baseline.** K2: calendar regression (MAPE 18.1 % on validation year, 1,841 rows)

## Question

Does inflation have predictive power for bakery sales beyond the calendar features (weekday, month, holidays, Kiel Week, trend) used in K2?

## Data

- **Source.** Eurostat HICP (Germany), monthly index 2015 = 100
- **Variable.** `inflation_bread_cereals_pct` (year-on-year change in the price index for bread and cereals)
- **Lag.** 2 calendar months: sales in August 2017 use June 2017 inflation
- **Period.** 2012-01 to 2019-07, joined to sales 2013-07 to 2019-07

**Rationale.** Inflation reflects macroeconomic price pressure. Even after controlling for seasonal patterns and special days, higher inflation may indicate rising prices that boost nominal turnover (or reduce real demand). The 2-month lag ensures no look-ahead leakage: on 01.08.2017 the most recent inflation data is June 2017.

## Model Design

- **Reference model.** K2 (calendar features × group)
- **K05 = K2 + Inflation**
  - Add one pooled feature: `inflation_bread_cereals_pct`
  - One effect for all product groups (no interaction with `Warengruppe`)
  - Simple main effect, pooled across groups

**Why pooled?** Inflation is a macroeconomic variable; its effect should be similar for all groups. Group-specific inflation effects would require interaction terms, which K05 deliberately omits.

## Decision Rule

- **Primary.** MAPE on validation year (01.08.2017 – 31.07.2018, 1,841 rows)
- **Success.** K05 MAPE < K2 MAPE (i.e. K05 improves on the 18.1 % benchmark)
- **Secondary.** Inspect per-group MAPE changes (e.g. inflation may matter more for bread, a price-sensitive staple)

## Checks

1. **Lag correctness.** Sales in month M use inflation from month M-2 (verified programmatically).
2. **No leakage.** Validation forecasts use only training inflation data (2013-01 to 2017-06).
3. **Submission file.** Same format as earlier cards (`id,Umsatz`), local only.
4. **MAPE reproduction.** Dry-run MAPE matches raw calculation (per-group and overall).

## Success Criterion

K05 becomes the new Kaggle reference if its validation MAPE is **lower than K2's 18.1 %**. No adjustment for multiple testing; decision is based on the single comparison.

## Next Steps

- Create data notebook (`0_DataPreparation/m60iko-inflation-kaggle.ipynb`)
- Create model notebook (`2_BaselineModel/cardK05_inflation.ipynb`)
- Add checks (`checks/test_cardK05_inflation.py`)

## Related

- Card K01: Kaggle baseline (18.9 % MAPE, per group × weekday × month average)
- Card K02: Calendar regression (18.1 % MAPE, reference for K05)
- Card K03: Weather by group (in progress)
- Card K04: Seasonal bread profile (in progress)
