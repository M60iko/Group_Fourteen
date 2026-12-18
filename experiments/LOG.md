# Experiment log

One entry per run that counts. Never delete entries; mark superseded ones.

## 2026-12-17: Kaggle card K07 smooth model, trees, neural network and performance floor
**Change vs. previous best:** new model family instead of K2–K6: smooth model with known special days and the level of the last 12 months instead of a trend line, plus trees and a neural network, averaged ([card](../issues/K07-smooth-model-and-ensemble.md), [notebook](../3_Model/cardK07_smooth_model_and_ensemble.ipynb), code `3_Model/rocket.py`).
**Data / features:** calendar, Kiel Week, open days, weather of the day before, school holidays (provisional, D6). Forecasts use sales before the forecast year only.
**Config / seed(s):** network: 2 × 32 units, dropout 0.1, Adam 0.002, seeds 0–4 (Kaggle files 0–9), epochs chosen on the last known year. Also tried, 3 seeds, before the level corrections: 96 units (18.8 % over three years); 32 units was better in each year; 256 units and a slower learning rate were worse where finished (the slow variant was stopped early). Boosted trees and a Gaussian process gave no further gain.
**Validation result (three backtest years):** **MAPE over all rows: ensemble 16.47 %**, smooth 16.95 %, network 17.10 %, trees 17.47 % (K2 19.05 %, K1 23.94 %). On 2017/18 alone, the usual dry run: ensemble 16.15 %, smooth 16.76 % (K4 17.85 %). Ensemble vs. K2: −2.6 points, 95 % range −3.1 to −2.0.
**By segment (ensemble, three years):** Bread 18.8 · Rolls 10.0 · Croissants 16.8 · Confectionery 21.0 · Cakes 12.7 · Seasonal bread 37.4.
**Floor:** about 14.7 % even with forbidden knowledge of the test year (estimate).
**Kaggle public leaderboard:** `cardK07a_smooth.csv` (smooth model) **0.17620**, rank 1 on 2026-12-18 (public part = about 21 % of the test rows). Ensemble (`cardK07b_ensemble.csv`): **0.16932** on 2026-12-18. Earlier scores: K2 0.22555, K3 0.22091, K4 0.21765, K05 0.22133, K06 0.22561, all worse than K1 (0.19512).
**Checks:** K07 checks passing. `test_cardK05_inflation.py::test_submission_matches_template` fails on laptops without Maria's local K05 file.
**Verdict:** proposed for adoption, team to decide. The design was chosen on these three years, so the score is somewhat optimistic; see the limits on the card.
**Commit:** see git history ("Kaggle card K07")

## 2026-12-14: Kaggle card K06 Sunday flag for Confectionery and summer indicator for Cakes
**Change vs. previous best:** K2 with two pooled features: Sunday flag for Confectionery (group 4, Warengruppe = 4) and summer indicator for Cakes (group 5, June–August; `sunday_confectionery`, `summer_cakes`; [card](../issues/K06-confectionery-cakes.md), [notebook](../2_BaselineModel/cardK06_confectionery_cakes.ipynb)).
**Data / features:** dry run fitted on sales up to 2017-07-31, forecast for all 1,841 validation rows; submission fitted on all sales up to 2018-07-31. Pooled features added to the K2 design matrix: `sunday_confectionery` flags Sundays when Warengruppe = 4; `summer_cakes` flags June, July, August when Warengruppe = 5.
**Config / seed(s):** OLS (statsmodels), deterministic; 136 coefficients (K2: 134).
**Validation result (dry run):** **MAPE over all rows 18.10 %** (K2: 18.11 %, difference −0.01 points); training 16.8 %. Adjusted R² 0.8950 (K2: 0.8951).
**By segment (MAPE, K2 → K06):** Bread 19.0 → 18.97 · Rolls 11.8 → 11.78 · Croissants 19.0 → 19.00 · Confectionery 22.7 → 22.69 · Cakes 13.5 → 13.54 · Seasonal bread 47.0 → 46.97. The negligible overall change reflects that K2's group × weekday and group × month interactions already capture most of these patterns.
**Kaggle public leaderboard:** not uploaded (file `external_data/submissions/cardK06_confectionery_cakes.csv`, local only).
**Checks:** all passing (7), including `checks/test_cardK06_confectionery_cakes.py` (Sunday flag and summer indicator features verified).
**Verdict:** reject (no meaningful improvement; the −0.01 point change is within rounding to 0.0 and K2 already encodes weekday and month interactions per group).
**Commit:** --

## 2026-12-14: Kaggle card K05 two-month-lagged bread and cereals inflation
**Change vs. previous best:** K2 with an additional feature: two-month-lagged bread and cereals inflation from Eurostat HICP ([card](../issues/K05-inflation.md), [notebook](../2_BaselineModel/cardK05_inflation.ipynb), [data source](../0_DataPreparation/inflation_germany_monthly.csv)).
**Data / features:** `0_DataPreparation/inflation_germany_monthly.csv` (hicp_bread_cereals, inflation_bread_cereals_pct, 01.2012–07.2019); feature = inflation_bread_cereals_pct lagged two months; [card](../issues/K05-inflation.md), [notebook](../2_BaselineModel/cardK05_inflation.ipynb). Dry run fitted on sales up to 2017-07-31, forecast for all 1,841 validation rows; submission fitted on all sales up to 2018-07-31.
**Config / seed(s):** OLS (statsmodels), deterministic; 135 coefficients (K2: 134).
**Validation result (dry run):** **MAPE over all rows 21.15 %** (K2: 18.11 %); training 20.2 %. Adjusted R² 0.8920 (K2: 0.8951).
**By segment (MAPE, K2 → K05):** Bread 19.0 → 22.93 · Rolls 11.8 → 15.56 · Croissants 19.0 → 23.79 · Confectionery 22.7 → 22.03 · Cakes 13.5 → 17.45 · Seasonal bread 47.0 → 46.48. Adding the inflation feature makes all groups except Cakes and Confectionery worse.
**Kaggle public leaderboard:** not uploaded (file `external_data/submissions/cardK05_inflation.csv`, local only).
**Checks:** all passing (8), including `checks/test_cardK05_inflation.py` (inflation lag verified, no look-ahead leakage).
**Verdict:** reject (worse than K2; the two-month-lagged bread and cereals inflation feature does not improve forecast accuracy and raises MAPE by +3.04 points).
**Commit:** --

## 2026-12-13: Kaggle card K4 seasonal bread season profile
**Change vs. previous best:** K3 with the month replaced, for seasonal bread only, by weeks until 24 December and weeks since the season start ([card](../issues/K04-seasonal-bread-profile.md), [notebook](../2_BaselineModel/cardK04_seasonal_bread_profile.ipynb)).
**Data / features:** season start = first seasonal bread row in the rows to forecast (validation: 30.10.2017; Kaggle: 01.11.2018 from `test.csv`); the offer schedule, not turnover.
**Config / seed(s):** OLS, deterministic; 206 coefficients.
**Validation result (dry run):** **MAPE over all rows 17.85 %** (K3: 17.99 %, K2: 18.11 %, K1: 22.04 %); training 16.5 %. Adjusted R² 0.9000 (K3: 0.8969).
**By segment (MAPE, K3 → K4):** **Seasonal bread 49.9 → 45.1**; groups 1–5 unchanged within 0.01 points. Seasonal bread training 30.2 % vs validation 45.1 % (overfitting risk, five seasons only). In 2017 the Advent rise came about a week later than in the training seasons (week of 20.11.: forecast 93, actual 56).
**Kaggle public leaderboard:** not uploaded (file `external_data/submissions/cardK04_seasonal_bread_profile.csv`, local only).
**Checks:** all passing (60), including `checks/test_cardK04_seasonal_bread_profile.py`.
**Verdict:** adopt (both parts of the decision rule met); best Kaggle model so far.
**Commit:** see git history ("Kaggle cards K2–K4")

## 2026-12-13: Kaggle card K3 weather of the day before × product group
**Change vs. previous best:** K2 plus the weather of the day before: temperature anomaly, temperature classes and weather groups per product group; cloud cover, wind and weekend × temperature class pooled ([card](../issues/K03-weather-by-group.md), [notebook](../2_BaselineModel/cardK03_weather_by_group.ipynb)).
**Data / features:** `0_DataPreparation/weather_features_imputed.csv` (gaps filled from DWD Kiel-Holtenau, D8); 13 test dates filled and flagged.
**Config / seed(s):** OLS, deterministic; 198 coefficients (K2: 134).
**Validation result (dry run):** **MAPE over all rows 17.994 %** (K2: 18.107 %), difference −0.11 points; bootstrap over validation days, 95 % range −0.29 to +0.07. Training 16.7 %. Adjusted R² 0.8969 (K2: 0.8951).
**By segment (MAPE, K2 → K3):** Bread 19.0 → 19.1 · Rolls 11.8 → 11.2 · Croissants 19.0 → 18.7 · Confectionery 22.7 → 22.4 · Cakes 13.5 → 13.5 · **Seasonal bread 47.0 → 49.9 (worse)**.
**Kaggle public leaderboard:** not uploaded.
**Checks:** all passing (54), including `checks/test_cardK03_weather_by_group.py`.
**Verdict:** kept by the decision rule (strictly lower), but the gain is within chance; seasonal bread gets worse. K4 builds on K3. Weather should be re-tested in the week 8 neural network.
**Commit:** see git history ("Kaggle cards K2–K4")

## 2026-12-13: Kaggle card K2 calendar regression
**Change vs. previous best:** replaces the K1 averages by a linear regression on log turnover with weekday, month, public holiday, day before / after a holiday, New Year's Eve, Kiel Week and trend, each per product group ([card](../issues/K02-calendar-regression.md), [notebook](../2_BaselineModel/cardK02_calendar_regression.ipynb), shared code `2_BaselineModel/kaggle_features.py`).
**Data / features:** dry run fitted on sales up to 2017-07-31, forecast for all 1,841 validation rows; submission fitted on all sales up to 2018-07-31. Holidays provisional (D6): `aia-holidaysDE.csv` plus Reformation Day from 2018; no school holidays.
**Config / seed(s):** OLS (statsmodels), deterministic; 134 coefficients; forecast = exp(prediction).
**Validation result (dry run):** **MAPE over all rows 18.1 %** (K1: 22.0 %); training 16.9 %. Adjusted R² on training 0.895.
**By segment (MAPE, K1 → K2):** Bread 19.9 → 19.0 · Rolls 18.9 → 11.8 · Croissants 21.0 → 19.0 · Confectionery 25.7 → 22.7 · Cakes 19.7 → 13.5 · Seasonal bread 54.3 → 47.0. Largest remaining errors: seasonal bread in mid-November 2017 (early season), confectionery in late May 2018 and on Sundays in February.
**Kaggle public leaderboard:** not yet uploaded (file `external_data/submissions/cardK02_calendar_regression.csv`, local only).
**Checks:** all passing (48), including `checks/test_cardK02_calendar_regression.py` (refit with noise in all later turnover reproduces the stored forecasts; holiday and Kiel Week flags match the source files).
**Verdict:** adopt as the new Kaggle reference (decision rule: strictly lower than K1).
**Commit:** see git history ("Kaggle cards K2–K4")

## 2026-12-08: Kaggle card K1 baseline (mean per group × weekday × month)
**Note:** first logged as card 4; renamed to K1 the same day (Kaggle cards have their own numbering).
**Change vs. previous best:** first card of the Kaggle track ([card](../issues/K01-kaggle-baseline.md), [notebook](../2_BaselineModel/cardK01_kaggle_baseline.ipynb)).
**Data / features:** dry run: means from sales up to 2017-07-31, forecast for all 1,841 validation rows; submission: means from all sales up to 2018-07-31, forecast for all 1,830 test IDs. No fallback was needed (every group × weekday × month combination occurred).
**Config / seed(s):** deterministic.
**Validation result (dry run):** **MAPE over all rows 22.0 %** (MAE 37.4).
**By segment (MAPE):** Bread 19.9 % · Rolls 18.9 % · Croissants 21.0 % · Confectionery 25.7 % · Cakes 19.7 % · Seasonal bread 54.3 %. Largest errors: seasonal bread at the start of its season, two days in late May 2018 (24 and 28 May, confectionery, far below normal; no holiday, cause unknown), New Year's Eve, Easter Monday, and Sundays in February (confectionery forecast too high, because the carnival peak raises the February mean).
**Kaggle public leaderboard:** 0.19512 (= MAPE 19.5 %, uploaded 2026-12-08; file `external_data/submissions/cardK01_kaggle_baseline.csv`, local only). The public score covers only part of the test year; better than the dry run (22.0 %), which is plausible because the submission model also learned from the validation year.
**Checks:** all passing (42), including `checks/test_cardK01_kaggle_baseline.py`.
**Verdict:** adopt as the Kaggle reference (team to confirm).
**Commit:** see git history ("Card 4 Kaggle baseline")

## 2026-12-08: Exploratory, Kaggle variant dry run (no card yet)
**Change vs. previous best:** not a card; compares simple first models for the Kaggle variant (decision D11). [Notebook](../2_BaselineModel/rebecca-kaggle-baseline-ideas.ipynb).
**Data / features:** each method forecasts the whole validation year using only sales up to 2017-07-31 (as on Kaggle); every row gets a forecast, gaps filled with the mean per group × weekday × month.
**Validation result (MAPE over all 1,841 rows):** A mean per group × weekday × month, all years (Kaggle suggestion) 22.0 % · B same, last training year 20.5 % · C same weekday one year earlier (D−364) 22.7 % · D mean of D−364 ± 2 weeks 19.3 % · E median of those 5 days 18.8 % · F E × growth factor 18.8 % · G linear regression with calendar, holidays, Kiel Week and trend 18.2 %. Seasonal bread 47 – 60 % in every method.
**Checks:** none specific (exploratory); all project checks passing.
**Verdict:** input for D11. Several methods were tried on the validation year, so differences below about 1 point are not reliable.
**Commit:** see git history ("Feature relevance and Kaggle baseline ideas")

## 2026-12-08: Card 1 re-scored with the new criterion (MAPE over all rows)
**Change vs. previous best:** no change to the forecast; the success criterion changed from daily-total MAE to the MAPE over all scored rows ([decision](../DECISIONS.md#2026-12-08-success-criterion-is-the-mape-over-all-rows)). The notebook now also writes the segment `all rows`.
**Data / features:** as in the entry below.
**Config / seed(s):** deterministic.
**Validation result:** **MAPE over all rows 22.0 %** on 1,799 rows (MAE 37.0); training 22.4 % on 7,245 rows (MAE 39.9). Daily total for information: MAPE 12.9 %, MAE 130.8.
**By segment:** unchanged, see the entry below. Seasonal bread (43.1 %) and bread (26.6 %) push the overall MAPE up most; seasonal bread has only 49 of the 1,799 rows.
**Checks:** all passing (31), including the new `test_overall_mape_over_all_rows_reproduces_from_raw`.
**Verdict:** adopted as the reference on 2026-12-11 ([decision](../DECISIONS.md)); card 2 must beat 22.0 % on the same rows.
**Commit:** see git history ("Switch success criterion to MAPE over all rows")

## 2026-12-08: Card 1 end-to-end baseline (same weekday last week)
**Change vs. previous best:** none; first run, builds the pipeline ([card](../issues/01-end-to-end-baseline.md), [notebook](../2_BaselineModel/card01_end_to_end_baseline.ipynb)).
**Data / features:** course sales file `umsatzdaten_gekuerzt.csv` (9,334 rows); forecast = same product group's turnover exactly seven days earlier. Rows without a match are not scored (248 training, 42 validation).
**Config / seed(s):** no fitted parameters, deterministic.
**Validation result:** daily total MAE 130.8, MAPE 12.9 % on 345 eligible days (training: MAE 138.8, MAPE 13.2 % on 1,299 days). Daily-total eligibility is provisional: groups 1–5 all recorded and every recorded group matched.
**By segment (validation MAPE / MAE):** Bread 26.6 % / 31.2 · Rolls 13.5 % / 49.1 · Croissants 21.0 % / 30.9 · Confectionery 26.3 % / 21.2 · Cakes 19.8 % / 54.5 · Seasonal bread 43.1 % / 24.9 (49 rows).
**Largest daily-total errors (validation):** New Year's Eve 2017 and the Sunday one week later, Maundy Thursday and Easter Saturday 2018 and the days one week later, Kiel Week Saturday 23.06.2018 and one week later.
**Checks:** all passing (30), including the new `checks/test_card01_baseline.py`.
**Verdict:** proposed: adopt as the reference score for later cards (team to confirm, see review below).
**Review (`/review-results`, 2026-12-08):** Validity: checks compare with the raw file by ID, the fact-sheet row counts and the split definition; no learned parameters, so no preprocessing leakage; validation data only; one validation year, so differences of a few MAE points between later models are within normal year-to-year variation. *Note:* 37 of the 42 unscored validation rows fall exactly one week after a day without any sales (holiday closures), the other 5 are seasonal bread at the start of its season; there the rule gives no value at all; scoring later models on the same rows keeps the comparison fair but hides that gap. Question: answers the reference part of Q-a; the daily-total rule must be decided before the score is reported to the operations manager. Recommendation: accept as reference.
**Commit:** 29a9ca0

<!--
## YYYY-MM-DD: <card id> <short title>
**Change vs. previous best:** <one line>
**Data / features:** <version or commit>
**Config / seed(s):** <...>
**Validation result:** <metric overall> (baseline: <metric>)
**By segment:** <metric per relevant group>
**Checks:** all passing / <which failed>
**Verdict:** adopted / rejected / inconclusive, with reason
**Commit:** <sha>
-->
