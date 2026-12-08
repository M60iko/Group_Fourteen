# Open to-dos that need the team's input (as of 2026-12-08)

Catch-up through week 5 was done by the agent on 2026-12-08. The items below cannot be done without you: they are your decisions, need your accounts, or need your review. Record each decision in `DECISIONS.md` and tick it off here.

## 1. Decide (blocking the next experiments)

| # | Decision | Who | Why it matters / current state |
|---|---|---|---|
| D0 | **Confirm the new success criterion:** MAPE over all rows, as on Kaggle (decided by Rebecca, 2026-12-08) | Marco, Aia, Maria | Replaces the daily-total MAE rule. Side effect: MAPE penalises over-baking more than under-baking, which conflicts with D10 ("both errors weigh the same"). See [decision log](DECISIONS.md#2026-12-08-success-criterion-is-the-mape-over-all-rows). |
| D1 | **Approve the experiment cards** ([01](issues/01-end-to-end-baseline.md), [02](issues/02-raw-sales-model.md), [03](issues/03-weekday-and-holidays.md)): right size, right order, decision rules you would act on? | whole team | `/to-experiments` requires your approval. Each card now lists the whole card sequence, so `/implement-experiment` knows more cards follow. |
| ~~D2~~ | ~~Model type for card 2~~ | – | Done 2026-12-08: linear regression (Rebecca; team to confirm). |
| D3 | **Accept card 1 as the reference?** Validation MAPE over all rows **22.0 %** | whole team | `/review-results` recommends "accept"; the verdict is yours. Record it in `DECISIONS.md` and the [log entry](experiments/LOG.md). |
| D4 | **Daily-total eligibility** | whole team | No longer blocking: the daily total is only reported for information. Assumed for now: a day counts if groups 1–5 were all recorded and every recorded group has a seven-day match (1,644 of 1,819 days). Absent sales must stay absent (never 0), otherwise MAPE is undefined. |
| D5 | **Seasonal bread offer rule** (which days count as "on offer") | Rebecca + team | Needed for the real next-day forecast. Not needed for Kaggle: `test.csv` already contains seasonal bread rows only on its 56 sales days (01.11. – 28.12.2018). Informal rule: compare the time when it is on offer with the years before. |
| D6 | **Holiday sources for Schleswig-Holstein** (public and school holidays) | Aia + team | Blocks card 3. |
| D7 | Is tomorrow's **Kiel Week** flag known at closing time? | Aia + team | Open in canvas. Informal rule: compare with the time when Kiel Week usually takes place (last two weeks in June). |
| D8 | **Weather gaps** (3 sales days without weather, blank weather codes) | Rebecca + team | Open in canvas; proposal in [feature-weather-rebecca.md](docs/feature-weather-rebecca.md). Also needed for the 13 test days without weather (every Kaggle ID needs a forecast). |
| D9 | **Inflation**: feature or deflator, which series, one- or two-month lag | Maria + team | Open in canvas. `DECISIONS.md` (2026-11-20) mentions a one-month delay, Marco's notebook uses two months. |
| D11 | **Baseline and first model for the Kaggle variant** | whole team | Our baseline (same weekday last week) is impossible in the test year (no sales). Dry run on the validation year ([notebook](2_BaselineModel/rebecca-kaggle-baseline-ideas.ipynb)), MAPE over all rows: competition suggestion (mean per group × weekday × month) 22.0 %, same weekday one year earlier 22.7 %, median of that weekday ± 2 weeks 18.8 %, linear regression with calendar + holidays + Kiel Week 18.2 %. Suggestion: the competition's mean as the Kaggle baseline card, the median one year earlier and the calendar regression as the next cards. |
| D12 | **Marco has left the group**: who takes over product group 3 (croissants) and the product group feature? | Aia, Maria, Rebecca | Ownership table in `DECISIONS.md` (2026-11-27). Marco's notebook `marco-products.ipynb` was checked on 2026-12-08: it runs and is correct. |
| D10 | Is over-baking or under-baking more costly? How to use the forecast during shocks such as lockdowns? | team with the client | Both errors were weighted equally; see D0. |

## 2. Only you can do (accounts and access)

- [x] **Kaggle test data (week 5 task)**: done 2026-12-08. Files in `external_data/` (moved there from the repo root, where Git would have picked them up), checked and merged with weather and Kiel Week in [`rebecca-kaggle-test-merge.ipynb`](0_DataPreparation/rebecca-kaggle-test-merge.ipynb). Everyone else: download the Kaggle files into `external_data/` yourself, then the notebook and `checks/test_kaggle_test_merge.py` run on your laptop too (without the files the checks are skipped).
- [x] **Kaggle facts in `AGENTS.md`**: verified against the files. IDs have 7 digits and the template column is `Umsatz` (capital U), unlike the example on the competition page. `test.csv` has 1,830 rows, `train.csv` 9,334, `kiwo.csv` 72.
- [ ] **Exact closing date** of the competition (the page says "a month to go" on 2026-12-08): add it to `AGENTS.md`.
- [ ] Not checkable in the repo: everyone has a Kaggle account, the team is confirmed on EduHub with all members as authors, and the week 4–5 videos have been watched.

## 3. Review what the agent wrote

- [ ] [`docs/fact-sheet-for-manager.md`](docs/fact-sheet-for-manager.md) (week 3 deliverable). **It uses Rebecca's three hypotheses (temperature, Monday bread, month end).** Replace them if the team's three hypotheses were different.
- [ ] [`docs/trends-for-manager.md`](docs/trends-for-manager.md) (week 4 deliverable): three findings with charts. Check the wording for the operations manager.
- [ ] README section *Data split and fair evaluation* (week 5 deliverable for the data team).
- [ ] [`2_BaselineModel/card01_end_to_end_baseline.ipynb`](2_BaselineModel/card01_end_to_end_baseline.ipynb) and [`checks/test_card01_baseline.py`](checks/test_card01_baseline.py): do the checks use sources of truth you agree with?

## 4. Inconsistencies found in the review of 2026-12-08

Fixed by the agent: weather wording in `docs/data-fact-sheet.md` (now: weather of the day before, as in canvas block 6), superseded notes in `DECISIONS.md`, the stray quote in `AGENTS.md`, one Kaggle data folder.

Still open (in notebooks of individual members, so not changed by the agent; Maria to decide whether the agent may fix hers):

- [ ] `1_DatasetCharacteristics/m60iko-time-series.ipynb` (Maria, Git name M60iko) fills days without a sales row with 0 ("91 days with zero sales" for confectionery). The course documentation warns against this, the other notebooks leave these days empty, and MAPE cannot handle 0.
- [ ] `0_DataPreparation/kaggle-bakery-sales-prediction.ipynb` (Maria, Git name M60iko): wrong row counts (says 6,380 / 1,736 / ~100; the files have 9,334 / 1,830 / 72) and the note "Kaggle train is a subset" (it is identical to the course data), and `dwd_kiel_holtenau_daily.csv` / `aia-holidaysDE.csv` are called "the course's processed files", but they are our own files.
- [ ] `1_DatasetCharacteristics/aia-rolls-time-series.ipynb` (Aia) writes "EUR"; the source does not state the currency.
- [ ] `1_DatasetCharacteristics/rebecca-temperature-bread-monthend.ipynb` (Rebecca) says "133 units of bread turnover"; it is turnover, not units.
- [ ] Canvas block 5 lists only inflation; sales, weather and Kiel Week and a link to the data fact sheet are missing.
- [ ] The week 4 check "one row per date and product group" exists only for the raw file, not for merged data.
- [ ] The README description is still template text ("beginning with a baseline linear regression model").

## 5. Housekeeping

- [ ] `issues/plan-next-day-forecast.md` (Rebecca's old draft plan, never committed) is superseded by `issues/plan-next-day-turnover.md`. Keep it or delete it?
- [ ] Still placeholders: team roles in `AGENTS.md` and the cover image and additional data sources in `README.md`.
