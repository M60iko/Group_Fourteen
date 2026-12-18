# Kaggle card K07: Smooth model, trees, neural network, and the performance floor

**Label:** experiment
**Status:** implemented 2026-12-17 on branch `rebecca-rocket`; **proposed, the team decides on adoption**. Requested by Rebecca.

## Goal
A deliberately "delusional" target of 10 % MAPE, to be reached honestly or answered with a measured floor. Wanted: less code than K2–K6, a smooth model, and outliers that are analysed beforehand and applied in later years.

## Change
This card changes several things at once, so it is larger than our usual one-change cards. The comparison table in the notebook shows each part separately.
1. **Smooth model:** level + weekday + smooth yearly curve + own effect for each day with a known occasion; unexplained outliers get less weight.
2. **Level instead of trend:** K2–K6 extend a straight decline into 2019. K07 keeps the level of the last 12 months, shifted by how the last 180 days deviate.
3. **MAPE correction:** a small downward shift per group, learned on training rows.
4. **Trees and neural network** (embeddings for group, weekday and special day; trained on the MAPE) on the same data. **Ensemble** = plain average; smooth model only on New Year's Eve.

## Test
Three backtest years (1 August – 31 July: 2015/16, 2016/17, 2017/18), each forecast with earlier sales only. Decision rule: better than K2 on average and in at least two of three years.

## Result (MAPE over all rows, %)
| Model | 2015/16 | 2016/17 | 2017/18 | all three |
|---|---|---|---|---|
| K1 | 26.2 | 23.6 | 22.0 | 23.9 |
| K2 | 21.7 | 17.4 | 18.1 | 19.1 |
| Smooth | 17.7 | 16.4 | 16.8 | 17.0 |
| Trees | 18.5 | 17.4 | 16.5 | 17.5 |
| Neural network | 18.2 | 16.4 | 16.7 | 17.1 |
| **Ensemble** | **17.2** | **16.0** | **16.2** | **16.5** |

**Floor:** an ensemble that cheats (true yearly level, true sales of the 14 days around, other groups of the same day) still has about 14.7 %. This is an estimate, not a proof. 10 % is out of reach with this data.

## Limits: read before using the numbers
- **The design was chosen while looking at these three years**, so 16.5 % is somewhat optimistic. On eight other start dates (at least 1.5 years of training) the smooth model with both corrections had 18.0 %, K2 20.9 %.
- **The 180-day rule is not proven.** It helps a lot in 2015/16 and is neutral on the other start dates. The MAPE correction helped on 12 of 13 start dates.
- **Public scores so far:** K1 0.19512, K2 0.22555, K3 0.22091, K4 0.21765, K05 0.22133, K06 0.22561. The dry run ranked these the other way round. The likely reason is that turnover in the test year is higher than the trend suggests. Before uploading we estimated 19 – 20.5 % for K07.
- **Kaggle public score (2026-12-18):** smooth model (`cardK07a_smooth.csv`) **0.17620**, rank 1. The public part covers about 21 % of the test rows. In a simulation on the backtest years, a random 21 % part varied by about ±1.5 points and the other 79 % by about ±0.4 points, so the final score may differ. Ensemble (`cardK07b_ensemble.csv`): **0.16932** on 2026-12-18.
- Same-day weather (file c) brings no gain, so the team rule "weather of the day before" costs nothing.

## Open for the team
- Adopt K07? Smooth model (simple, explainable) or ensemble (0.5 points better, more code)?
- School holidays (D6): `0_DataPreparation/school-holidays-sh.csv` was read from schulferien.org (a secondary source) and is provisional.
- Which files to upload.

## Checks
`checks/test_cardK07_ensemble.py`. Kaggle files (local): `cardK07a_smooth.csv`, `cardK07b_ensemble.csv`, `cardK07c_ensemble_same_day_weather.csv`.
