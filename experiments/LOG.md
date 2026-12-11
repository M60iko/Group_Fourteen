# Experiment log

One entry per run that counts. Never delete entries; mark superseded ones.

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
