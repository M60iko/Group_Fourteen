# Seasonal bread: when is it on offer? (proposal for decision D5)

**Status:** proposal from the data, 2026-12-13. The team decides (open decision D5 in [TODO-TEAM-INPUT.md](../TODO-TEAM-INPUT.md)).

**Why it matters.** The next-day forecast should forecast seasonal bread (group 6) only on days when it is on offer ([canvas block 1](../CANVAS.md#1-decision-)). The data has no offer calendar, only the days on which seasonal bread was sold. The Kaggle variant does not need this rule: `test.csv` lists seasonal bread only on its 56 sales days (01.11. – 28.12.2018).

## What the past seasons show

From the course sales file (`umsatzdaten_gekuerzt.csv`). "Shop days in window" = days with any sales between the first and the last seasonal bread day.

| Season | First day | Last day | Shop days in window | Seasonal bread days | Shop days without seasonal bread |
|---|---|---|---:|---:|---|
| 2013 | Thu 24.10.2013 | 02.01.2014 | 67 | 65 | 28.10., 31.12. |
| 2014 | Fri 24.10.2014 | 06.01.2015 | 72 | 66 | 25.10., 29.10., 31.10., 17.11., 29.12., 31.12. |
| 2015 | Mon 02.11.2015 | 31.12.2015 | 58 | 53 | 04.11., 07.11., 13.11., 16.11., 20.11. |
| 2016 | Thu 03.11.2016 | 29.12.2016 | 54 | 52 | 06.11., 28.12. |
| 2017 | Mon 30.10.2017 | 27.12.2017 | 56 | 56 | none |
| 2018 (Kaggle) | Thu 01.11.2018 | 28.12.2018 | – | 56 | – |

- The season **starts between 24 October and 3 November**; since 2015 between 30 October and 3 November.
- It **ends between 27 December and 6 January**; since 2015 between 27 and 31 December.
- Inside the season a few shop days have no seasonal bread (sold out early, not baked, or not recorded; the data cannot tell).

**Turnover over the season** (all five seasons, mean turnover per day):

| Weeks before 24 December | 7+ | 6 | 5 | 4 | 3 | 2 | 1 | 0 | after 24.12. |
|---|---|---|---|---|---|---|---|---|---|
| Mean turnover | 38 | 46 | 44 | 78 | 91 | 93 | 81 | 77 | 39 |

The first three weeks of a season average 38 – 50, the rest 78. The season profile is used by [Kaggle card K4](../issues/K04-seasonal-bread-profile.md).

## Proposed rule

1. **History (for training and scoring):** a day counts as "on offer" if it lies between the first and the last seasonal bread day of its season. Only days with a seasonal bread row are scored, as for every group (absent sales are never filled with 0).
2. **Forecasting:** the operations manager decides when the season starts, so the offer status is known at closing time ([canvas block 6](../CANVAS.md#6-known-in-advance-)). The forecast for group 6 is produced when the manager marks it as on offer.
3. **Default if the manager has not said anything:** on offer from the **first Monday on or after 28 October** until **31 December**. In the last three seasons this would have started 0 – 3 days earlier or later than the real start (2015: Mon 02.11. vs 02.11.; 2016: Mon 31.10. vs Thu 03.11.; 2017: Mon 30.10. vs 30.10.).

**Alternatives:** (a) a fixed window 01.11. – 31.12.: simple, but in 2013, 2014 and 2017 the season started before 1 November; (b) "from the same date as last year": follows the manager's habit, but the start moved by up to 10 days between seasons.

**Limit.** Five seasons are few. The rule describes past behaviour; it cannot know if the bakery changes its range.
