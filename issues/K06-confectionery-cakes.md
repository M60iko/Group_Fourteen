# Card K06 — Confectionery and Cakes Sunday Flag + Summer Indicator

**Objective.** Test whether adding group-specific temporal features for Confectionery (group 4) and Cakes (group 5) improves the team's best linear regression model (K2) on the Kaggle competition metric (MAPE).

**Status.** Completed 2026-12-15. Result: **No improvement** (MAPE 18.1% vs K2's 18.1%).

## Background

- **Task.** Kaggle competition *Bakery Sales Prediction (Winter 2026-27)*
- **Metric.** Mean Absolute Percentage Error (MAPE) over all 1,830 test rows
- **Baseline.** K2: calendar regression (MAPE 18.1 % on validation year, 1,841 rows)

### Existing findings for groups 4 and 5

**Confectionery (group 4):**
- K2 validation MAPE: **22.7%** (training: 20.7%)
- Weekly pattern: Sunday (130.4), Saturday (82.0), weekdays ~72-78
- Sunday shows **+57%** sales increase vs. weekday mean
- Worst predictions in K2: Late May 2018 and Sundays in February 2018

**Cakes (group 5):**
- K2 validation MAPE: **13.5%** (training: 12.8%) - best among all groups
- Weekly pattern: smaller variation than Confectionery
- Saturday (307.35) and Sunday (305.35) are peak days
- K2 underpredicts on high-sales days (e.g., New Year's Eve: 1,400-1,900 actual vs. ~1,000 predicted)

### Time-series patterns

1. **Confectionery** has more variable weekly pattern with clear Sunday peak
2. **Cakes** has more consistent daily sales with lower coefficient of variation
3. Both groups show **annual seasonality** - Cakes sells more in summer
4. Zero sales days indicate product unavailability or bakery closure

## Question

Can we improve forecasting accuracy for Confectionery and Cakes by adding group-specific features that capture:
1. The strong Sunday effect for Confectionery?
2. The summer peak for Cakes?

## Model Design

- **Reference model.** K2 (calendar features × group)
- **K06 = K2 + Sunday Flag + Summer Indicator**
  - Add `sunday_confectionery`: 1 for Sundays when Warengruppe == 4, pooled (one effect for all groups)
  - Add `summer_cakes`: 1 for June-August when Warengruppe == 5, pooled (one effect for all groups)

**Why pooled?** These are special-day features with group indicators built into the feature itself (feature is 1 only for the specific group), so they don't need group interactions.

## Decision Rule

- **Primary.** MAPE on validation year (01.08.2017 – 31.07.2018, 1,841 rows)
- **Success.** K06 MAPE < K2 MAPE (i.e. K06 improves on the 18.1% benchmark)
- **Secondary.** Inspect per-group MAPE changes (expect largest improvement for groups 4 and 5)

## Checks

1. **Feature correctness.** Sunday flag is 1 only for Sundays in Confectionery; Summer indicator is 1 only for June-August in Cakes.
2. **No leakage.** Validation forecasts use only training data (sales up to 31.07.2017).
3. **Submission file.** Same format as earlier cards (`id,Umsatz`), local only.
4. **MAPE reproduction.** Dry-run MAPE matches raw calculation (per-group and overall).
5. **Beats baseline.** K06 MAPE < K1 MAPE (18.9%).

## Files

- **Data preparation:** None (uses existing data)
- **Model notebook:** `2_BaselineModel/cardK06_confectionery_cakes.ipynb`
- **Feature function:** `2_BaselineModel/kaggle_features.py` (k06_design function)
- **Checks:** `checks/test_cardK06_confectionery_cakes.py`
- **Documentation:** This file

## Success Criterion

K06 becomes the new Kaggle reference if its validation MAPE is **lower than K2's 18.1%**. No adjustment for multiple testing; decision is based on the single comparison.

## Result

K06 validation MAPE: **18.10%** vs K2's **18.11%**

The difference is less than 0.01 percentage points - essentially no improvement.

### Per-group MAPE comparison

| Group | K2 MAPE | K06 MAPE | Change |
|-------|---------|----------|--------|
| All rows | 18.1% | 18.1% | 0.0% |
| Bread | 19.0% | 19.0% | 0.0% |
| Confectionery | 22.7% | 22.7% | 0.0% |
| Cakes | 13.5% | 13.5% | 0.0% |

### Why no improvement?

The group-specific features did not improve forecasting accuracy because:

1. **Sunday flag for Confectionery**: The strong Sunday effect (+57% sales) is already partially captured by K2's group × weekday interaction terms (e.g., `g4:wd_Sun`)

2. **Summer indicator for Cakes**: The summer peak (June-August) is also partially captured by K2's month dummies

The coefficient effects for the new features (`sunday_confectionery` and `summer_cakes`) are very small (exp(coefficient) - 1 < 1%), indicating the features don't add meaningful predictive power beyond what K2 already captures through group × calendar interactions.

## Success Criterion

K06 becomes the new Kaggle reference if its validation MAPE is **lower than K2's 18.1%**. **Result: NOT MET** (18.10% ≈ 18.11%).

## Related

- Card K01: Kaggle baseline (18.9% MAPE, per group × weekday × month average)
- Card K02: Calendar regression (18.1% MAPE, reference for K06)
- Card K05: Inflation feature (21.1% MAPE, did not improve on K2)
- Card K03: Weather by group (in progress)
- Card K04: Seasonal bread profile (in progress)
