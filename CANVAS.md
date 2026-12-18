# Agentic Data Science Canvas

**Project:** Cinnamon
**Team:** Marco, Aia, Maria, Rebecca
**Version:** 2026-11-20

> Owners: 👤 human decides · 🤖 agent drafts, human approves.
> Keep each block short. Details go in linked files; decisions go in `DECISIONS.md`.

---

## Problem

### 1. Decision 👤
<!-- Who decides what, when and how often? What happens today without this analysis? -->
- **Who and what:** the bakery's operations manager decides how much of each of the six product groups to bake for the next day, for one branch.
- **When:** once a day, at closing time. Today's sales are complete at that moment.
- **What the analysis delivers:** a forecast of tomorrow's turnover per product group. The operations manager converts it into baking quantities, because the data has no unit counts.
- **Seasonal bread:** forecast only on days when it is on offer.
- **Today:** decided by experience, roughly the same as on the same weekday of the previous week.
- **Scope:** the real next-day decision. The Kaggle forecast (08/2018 – 07/2019, no recent sales) is a separate evaluation variant, see block 4.

### 2. Questions 👤
<!-- The analysis questions that would change the decision. For each: what the data can answer, and what it cannot. -->
- **Q-a:** How much turnover will each product group have tomorrow?
- **Q-b:** Which factors known at closing time help predict tomorrow's turnover, such as weekday, public and school holidays, season and today's weather? Check Kiel Week availability and inflation under Open questions.
- **The data cannot answer:** real demand on sold-out days (turnover is what was sold); the effect of prices or promotions (not in the data); unit quantities; the effect of lockdowns or similar shocks, because the data covers 2013 – 2018 and contains none.

### 3. Audiences 👤
<!-- Who receives which result, in which form? At least: the decision-maker and the technical reader. -->
- **Operations manager:** a short daily table with tomorrow's forecast per product group, in plain words, plus one line on how reliable the forecast usually is.
- **Technical reader:** a data team taking over the repository; READMEs and notebooks reproduce every result.
- **Course:** final presentation with the MAPE per product group.

### 4. Success 👤
<!-- Metric(s), the baseline to beat, what is good enough to act on. Which errors are worse than others? -->
- **Metrics:** MAPE and the mean absolute error in turnover (MAE), each per product group and for the daily total of all groups. Always reported on validation data, next to the training score.
- **Baseline to beat:** same weekday of the previous week (current practice).
- **Good enough:** lower validation **MAPE over all scored rows** (every date × product group, as on Kaggle) than the baseline, on the same rows ([decision 2026-12-08](DECISIONS.md#2026-12-08-success-criterion-is-the-mape-over-all-rows)). Report MAE and the daily total alongside, and report results for every product group. The [analysis plan](issues/plan-next-day-turnover.md#baseline-and-success) specifies shared scoring coverage.
- **Costly errors:** baking too much and too little are treated as equally bad for now, because there is no cost data. Open question for the client.
- **Split:** training 01.07.2013 – 31.07.2017, validation 01.08.2017 – 31.07.2018, test = Kaggle file. No training date after the start of validation.
- **Variants:** the next-day forecast is the main evaluation. The Kaggle forecast is evaluated separately, without recent sales.

---

## Data and method

### 5. Data 🤖
<!-- Sources, unit of observation, period covered, keys, known gaps. Link the data fact sheet. -->
- **Inflation (additional source):** Eurostat HICP for Germany, monthly, 01/2012 – 07/2019, all items and bread and cereals. See `0_DataPreparation/inflation_germany.ipynb`. Changes slowly, so over five years it acts mostly like a trend.

### 6. Known in advance 👤
<!-- What information is available at the moment the result is needed? Everything else is leakage. -->
- **Moment of prediction:** closing time of the day before.
- **Date:** derive weekday, month and season from the date being forecast. That date is already known at closing time.
- **Holidays:** use Schleswig-Holstein public and school holiday calendars available at closing time. The sources are open.
- **Kiel Week:** the available data indicates whether Kiel Week is taking place on each historical date. Using tomorrow's flag requires confirming that it is available at closing time.
- **Product group:** use the requested `Warengruppe`, which is known before forecasting. For group 6, use offer status known at closing time to decide whether to forecast. Historical offer status still needs a source or a team-approved rule.
- **Weather and temperature:** use today's observed conditions and temperature available at closing time. Tomorrow's forecast is unavailable.
- **Sales history:** include today's closing turnover in the raw sales model. The same-weekday baseline also uses sales available by closing time. See the [analysis plan](issues/plan-next-day-turnover.md#data-and-known-in-advance).
- **Not known (leakage):** tomorrow's sales of any group, and anything computed from them (unshifted rolling means, totals that include tomorrow).
- **Kaggle variant:** no sales after 31.07.2018 are known, so recent sales cannot be features.

### 7. Data decisions 👤
<!-- Joins, missing values, encodings, exclusions, each with a reason. Link the entries in DECISIONS.md. -->
- **Agreed:** use the date split in block 4, forecast seasonal bread only when offered, use today's observed weather, and use Schleswig-Holstein as the holiday scope. Feature builders and product group owners are in the [decision log](DECISIONS.md#2026-11-27-feature-and-product-group-ownership).
- **Model order:** start with raw sales, then add weekday and Schleswig-Holstein public and school holidays. Seasonal bread offer status will use comparable periods in earlier years. The exact rule remains open. Weather, Kiel Week, inflation, and the Kaggle variant are deferred. See the [analysis plan](issues/plan-next-day-turnover.md#hypotheses).
- **Weather gaps (decided 2026-12-13):** filled from DWD Kiel-Holtenau, blank weather code = dry, each with a flag ([decision](DECISIONS.md)).
- **Open:** holiday sources, the exact seasonal bread offer rule, absent sales and daily-total eligibility, and MAPE handling if actual turnover can be zero. See the [data fact sheet](docs/data-fact-sheet.md#open-decisions-and-proposed-checks) for profiling results.
- **Leakage check for implementation:** fit any learned imputations, scalers or encoders on training data only. Any weather gap handling must use information available at the cutoff. Keep future turnover and any aggregates that include it out of the inputs.

### 8. Checks 🤖
<!-- Checkpoints and the invariants that must hold at each (row counts, keys, date ranges, IDs, baseline). Link checks/. -->
- [Confirmed analysis plan checkpoints](issues/plan-next-day-turnover.md#checkpoints) and [existing checks](checks/).
- Card 1 adds `checks/test_card01_baseline.py`: split sizes and boundaries vs. the data fact sheet, every forecast vs. the raw turnover seven days earlier (looked up by ID), and all scores re-computed from the raw file.

---

## Evidence and action

### 9. Experiments 🤖
<!-- Experiment cards and their status; best result so far vs. baseline. Link experiments/LOG.md. -->
- **Cards** (cards 1–3 approved 2026-12-11; card 1 is the reference):
  1. [End-to-end baseline](issues/01-end-to-end-baseline.md): done 2026-12-08. **Validation MAPE over all rows 22.0 %** (criterion); daily total MAPE 12.9 %, MAE 130.8. See the [log](experiments/LOG.md).
  2. [Raw sales model](issues/02-raw-sales-model.md): linear regression (decided 2026-12-08); next card.
  3. [Weekday and holidays](issues/03-weekday-and-holidays.md): approved 2026-12-11, blocked by card 2 and approved holiday sources (D6).
  4.–8. Proposed in the [analysis plan](issues/plan-next-day-turnover.md#hypotheses), not yet carded: day before a holiday, weather, Kiel Week, seasonal bread (Advent), inflation and trend.
- **Kaggle track** (own numbering):
  - K1 [Kaggle baseline](issues/K01-kaggle-baseline.md): done 2026-12-08. Mean per group × weekday × month; dry run on the validation year: **MAPE over all rows 22.0 %**. Submission file local in `external_data/submissions/`.
  - [K2 calendar regression](issues/K02-calendar-regression.md), [K3 + weather × product group](issues/K03-weather-by-group.md), [K4 seasonal bread season profile](issues/K04-seasonal-bread-profile.md): done 2026-12-13 (dry run 18.11 / 17.99 / 17.85 %).
  - [K05 + inflation](issues/K05-inflation.md): done 2026-12-14. Two-month-lagged bread and cereals inflation; **MAPE 21.15 %** (worse than K2, rejected).
  - [K06 + Sunday/summer features](issues/K06-confectionery-cakes.md): done 2026-12-14. Sunday flag for Confectionery, summer indicator for Cakes; **MAPE 18.10 %** (negligible −0.01 point vs. K2, rejected).
  - [K07 smooth model and ensemble](issues/K07-smooth-model-and-ensemble.md): run 2026-12-17, **proposed, not yet adopted**. Three backtest years: ensemble 16.5 %, smooth model 17.0 %, K2 19.1 %; estimated floor about 14.7 %. Kaggle public score of the smooth model 0.17620, ensemble 0.16932 (2026-12-18).
- **Best so far:** next-day track: card 1 (22.0 %); Kaggle track: K4 (17.85 %, dry run; K3 17.99 %, K2 18.11 %, K06 18.10 %, K05 21.15 %, K1 22.04 % with public score 0.19512).

### 10. Findings 🤖
<!-- What we learned, how sure we are, and what the data cannot tell. -->

### 11. Recommendation 👤
<!-- What the decision-maker should do, under which conditions. Signed off by the team. -->

---

## Open questions
<!-- Parking lot. Each item names who resolves it. -->
- Which error costs more: baking too much or too little? (client, via the team)
- Lockdowns and similar shocks: the data contains none, so the model cannot know their effect. How should the forecast be used in such periods? (team, with the client)
- Which sources should we use for Schleswig-Holstein public and school holidays? (Aia, with the team)
- Can we obtain tomorrow's binary Kiel Week flag by closing time? (Aia, with the team)
- Should we use inflation as a feature or to deflate turnover? If it becomes a feature, which HICP series and release rule should we use? The value must have been published by closing time. (Maria, with the team)

## Decision log
See `DECISIONS.md`.
