# Open to-dos that need the team's input (as of 2026-12-08)

Catch-up through week 5 was done by the agent on 2026-12-08. The items below cannot be done without you: they are your decisions, need your accounts, or need your review. Record each decision in `DECISIONS.md` and tick it off here.

## 1. Decide (blocking the next experiments)

| # | Decision | Who | Why it matters / what the agent assumed |
|---|---|---|---|
| D1 | **Approve the experiment cards** ([01](issues/01-end-to-end-baseline.md), [02](issues/02-raw-sales-model.md), [03](issues/03-weekday-and-holidays.md)): right size, right order, decision rules you would act on? | whole team | `/to-experiments` requires your approval. Cards 2 and 3 are drafts taken 1:1 from the confirmed analysis plan. |
| D2 | **Model type for card 2** (e.g. linear regression on today's and last week's turnover) | whole team | Card 2 cannot start without it (week 6 topic). |
| D3 | **Accept card 1 as the reference?** Validation daily total MAE 130.8, MAPE 12.9 % | whole team | `/review-results` recommends "accept"; the verdict is yours. Record it in `DECISIONS.md` and the [log entry](experiments/LOG.md). |
| D4 | **Daily-total eligibility** and MAPE handling if actual turnover is zero | whole team | Assumed for now: a day counts if groups 1–5 were all recorded and every recorded group has a seven-day match (1,644 of 1,819 days). Changing it changes the daily-total score. |
| D5 | **Seasonal bread offer rule** (which days count as "on offer") | Rebecca + team | Needed before group 6 can be scored officially. |
| D6 | **Holiday sources for Schleswig-Holstein** (public and school holidays) | Aia + team | Blocks card 3. |
| D7 | Is tomorrow's **Kiel Week** flag known at closing time? | Aia + team | Open in canvas. |
| D8 | **Weather gaps** (3 sales days without weather, blank weather codes) | Rebecca + team | Open in canvas; needed once weather enters a card. |
| D9 | **Inflation**: feature or deflator, which series, one- or two-month lag | Maria + team | Open in canvas. |
| D10 | Is over-baking or under-baking more costly? How to use the forecast during shocks such as lockdowns? | team with the client | Both errors are weighted equally until then. |

## 2. Only you can do (accounts and access)

- [ ] **Kaggle test data (week 5 task, still open).** Someone with a Kaggle login downloads `test.csv` and `sample_submission.csv` into `external_data/` (that folder is git-ignored, so each person who runs it needs their own copy) and merges the test keys with the weather and Kiel Week data. The agent could not do this: the competition pages need a login.
- [ ] **Kaggle facts in `AGENTS.md` → Data (week 4 task).** Record from the Kaggle page: the evaluation metric, the submission format and the deadline. Please also verify the numbers already written there against the real files: the bullet says `train.csv` has 6,380 rows and `kiwo.csv` about 100 rows, but the course documentation lists 72 Kiel Week rows.
- [ ] Not checkable in the repo: everyone has a Kaggle account, the team is confirmed on EduHub with all members as authors, and the week 4–5 videos have been watched.

## 3. Review what the agent wrote

- [ ] [`docs/fact-sheet-for-manager.md`](docs/fact-sheet-for-manager.md) (week 3 deliverable). **It uses Rebecca's three hypotheses (temperature, Monday bread, month end).** Replace them if the team's three hypotheses were different.
- [ ] [`docs/trends-for-manager.md`](docs/trends-for-manager.md) (week 4 deliverable): three findings with charts. Check the wording for the operations manager.
- [ ] README section *Data split and fair evaluation* (week 5 deliverable for the data team).
- [ ] [`2_BaselineModel/card01_end_to_end_baseline.ipynb`](2_BaselineModel/card01_end_to_end_baseline.ipynb) and [`checks/test_card01_baseline.py`](checks/test_card01_baseline.py): do the checks use sources of truth you agree with?

## 4. Housekeeping

- [ ] **Push** (driver), after the review. Committed locally on Rebecca's laptop in 29a9ca0, not pushed yet. `uv run pytest checks` → 30 passed.
- [ ] Two uncommitted notebook changes were already on Rebecca's laptop: a kernel name in `inflation_germany.ipynb`, and a fix in `kaggle-bakery-sales-prediction.ipynb` (the committed version has a markdown line without quotes, which makes the file invalid JSON). Commit the fix.
- [ ] `issues/plan-next-day-forecast.md` (Rebecca's old draft plan, never committed) is superseded by `issues/plan-next-day-turnover.md`. Keep it or delete it?
- [ ] Still placeholders: team roles in `AGENTS.md` and the cover image and additional data sources in `README.md`.
