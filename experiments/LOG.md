# Experiment log

One entry per run that counts. Never delete entries; mark superseded ones.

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
**Commit:** not yet committed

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
