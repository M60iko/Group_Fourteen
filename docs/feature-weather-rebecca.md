# Feature: weather and temperature (Rebecca)

Week 4 feature, owner Rebecca (see [decision log, 2026-11-27](../DECISIONS.md#2026-11-27-feature-and-product-group-ownership)). Code and checks: [`0_DataPreparation/rebecca-weather.ipynb`](../0_DataPreparation/rebecca-weather.ipynb), output `0_DataPreparation/weather_features.csv`, checks in [`checks/test_weather_features.py`](../checks/test_weather_features.py).

This file proposes the encodings and data decisions for weather. The team approves them before they go into canvas block 7 and `DECISIONS.md`.

## Source and leakage boundary

- **Source:** course file `wetter.csv` (meteolytix GmbH via the course repository), 2012-01-01 to 2019-08-01, one row per day, 169 calendar days without a row. Covers the training, validation and Kaggle test periods.
- **Known in advance:** at closing time today's weather is known, tomorrow's is not. The row for forecast date *D* therefore gets the weather observed on *D − 1* (canvas block 6, agreed 2026-11-27). Checked: the weather date is always earlier than the forecast date.
- **Same rule in both variants:** for the Kaggle year the weather file also covers every needed day before the forecast date, so no special case is needed.

## Recommended encodings

| Variable | Kind | Encoding | Column(s) | Reason |
|---|---|---|---|---|
| Temperature | continuous, °C | numeric | `temp_prev_day` | keeps all information; the default input for regression and the neural network |
| Temperature | continuous | deviation from the monthly normal | `temp_anomaly_prev_day` | temperature largely repeats the season, which the month already encodes. The deviation (an unusually warm day for the month) is what weather can add. Normals are learned from training-period weather only (up to 2017-07-30). |
| Temperature | continuous | binning: cold < 5, cool 5–12, mild 12–20, warm 20–25, hot ≥ 25 °C; one-hot | `temp_bin_*` | lets a linear model capture thresholds. Confectionery (about −8 %) and cakes (about −3 %) sell less after a hot day; a straight line would miss this. Thresholds are fixed by domain knowledge, not learned from sales. |
| Cloud cover | ordinal, 0–8 eighths | numeric | `cloud_prev_day` | the order carries meaning; one-hot would discard it |
| Wind | continuous | numeric | `wind_prev_day` | no known threshold; unit (m/s?) still to be confirmed |
| Weather code | nominal, 41 WMO codes, most on fewer than 10 days | joining categories into 7 WMO groups, then one-hot | `wx_dry`, `wx_recent_precip`, `wx_fog`, `wx_rain`, `wx_snow`, `wx_showers_thunder`, `wx_no_code` | too many rare codes to learn each one; the WMO table groups them by meaning |
| Weather code | nominal | binary | `precip_prev_day` | simplest version: precipitation at the time of observation (codes 50–99) |

**One-hot:** all categories are stored. A linear regression drops one per block (reference: `temp_bin_mild`, `wx_dry`); a neural network keeps all of them.

**Interactions** (built in the model notebooks, because they need the product group):

1. **Temperature × product group** (`temp_anomaly_prev_day` × one-hot `Warengruppe`): the temperature effect has opposite signs per group (rolls and croissants slightly up after warm days, confectionery, cakes and seasonal bread down). A single pooled temperature column would average this away.
2. **Weekend × temperature class:** hypothesis H1 from week 3 (on weekends turnover does not rise linearly with temperature).

**No embedding for weather.** Embeddings pay off for many categories with many examples each. The weather code has 41 values on about 2,600 days; joining them by meaning does the job without data. An embedding is a candidate for the product group in the week 8 neural network, not for weather.

## What to expect

Measured on the training period, against the average of the same product group, year, month and weekday:

- Once the calendar is known, temperature explains very little of daily turnover (correlations about ±0.04). **Bread does not react at all.**
- **Seasonal bread** reacts most (correlation −0.13 with the previous day's temperature: it sells more after cold days).
- The previous day's weather is about as informative as the same day's, so the leakage-safe choice costs little.
- Weather features will probably give small gains; their value is decided on validation data (week 6 onwards).

## Proposed data decisions (for team approval)

These answer the open canvas question on weather gaps (owner Rebecca):

1. **Missing weather day:** use the last recorded earlier day (looking back only) and set `weather_imputed = 1`. Affects 3 forecast dates in training and validation (2016-12-12, 2017-10-05, 2017-10-06) and 13 in the Kaggle year.
2. **Blank cloud cover** (10 days): same rule, flag `cloud_imputed = 1`.
3. **Blank weather code** (669 days): its own category `no_code`, not filled and not treated as "dry", because its meaning is unclear (code 0 also occurs explicitly).
4. **Monthly temperature normals** are learned from weather up to 2017-07-30 only, so no validation information enters the features.

## Open questions

- Approve or change the gap rules above. (team)
- Wind unit: m/s or km/h? Only matters for thresholds. (Rebecca, course dataset README)
- Does a blank weather code mean "no notable weather"? If confirmed, `no_code` could be joined with `dry`. (team)

---

## Update 2026-11-30: imputation, final encoding and embedding

Added in [`rebecca-weather-imputation.ipynb`](../0_DataPreparation/rebecca-weather-imputation.ipynb) (output `weather_features_imputed.csv`, checks in [`checks/test_weather_features_imputed.py`](../checks/test_weather_features_imputed.py)) and [`rebecca-weather-embedding.ipynb`](../0_DataPreparation/rebecca-weather-embedding.ipynb) (output `weather_group_embedding.csv`). Part 1 and `weather_features.csv` are unchanged. **Use `weather_features_imputed.csv` from now on.**

### Additional data source

DWD Climate Data Center, daily climate data, station 02564 **Kiel-Holtenau** (open data, attribution: *Datenbasis: Deutscher Wetterdienst*). Saved as `0_DataPreparation/dwd_kiel_holtenau_daily.csv`. Variables used: daily mean temperature, cloud cover, wind, sunshine duration, precipitation amount and form. Used only to fill gaps and to test what blank codes mean, not as a new feature.

### Imputation

Tested on validation-period days with known values (error = mean absolute error):

| Variable | Last value (part 1) | Monthly normal | DWD converted |
|---|---:|---:|---:|
| Temperature (°C) | 2.04 | 3.05 | **0.97** |
| Cloud cover (eighths) | 1.98 | 2.21 | **0.92** |
| Wind | 3.43 | 3.18 | **1.62** |

The course temperature is about 1.9 °C warmer than Kiel-Holtenau (correlation 0.99), so DWD values are converted with a linear formula learned on weather up to 30.07.2017. Order per variable: course file → DWD converted → fallback (temperature: last value; cloud cover: estimate from DWD sunshine and rain, same error 0.92; wind: monthly normal). Weather group of a missing day: DWD precipitation < 0.1 mm → dry, snow form → snow, else rain. Every imputed value has a flag (`temp_imputed`, `cloud_imputed`, `wind_imputed`, `wx_imputed`). Among the forecast dates: 16 days temperature, wind and weather group, 26 days cloud cover.

### Answers to the open questions

- **Blank weather code = dry.** On blank-code days 77 % have no precipitation, mean rain 0.6 mm, 8.0 hours of sunshine, cloud cover 3.3: the same as days with dry codes (77 %, 0.5 mm, 6.5 h, 3.2). Blank codes are therefore joined with `dry`; the flag `wx_code_blank` keeps the information.
- **Wind unit:** the course values are about three times the DWD values in m/s, so the unit is probably **not m/s**. No wind thresholds are used.

### Final encoding

| Model | Weather inputs |
|---|---|
| Linear regression (week 6) | `temp_prev_day`, `temp_anomaly_prev_day`, `temp_bin_*` (reference `temp_bin_mild`), `cloud_prev_day`, `wind_prev_day`, `wx_*` one-hot with 6 groups (reference `wx_dry`); interactions temperature × product group and weekend × temperature class |
| Neural network (week 8) | numeric weather columns (scaled with training data) + **embedding of the weather group** (`wx_index_prev_day` → `Embedding(6, 2)`) |

### Embedding result

Small neural network (product group, weekday, month + weather), trained on the training period with early stopping on its last year, three seeds, validation MAPE over all rows:

| Variant | MAPE | Spread between seeds |
|---|---:|---:|
| Calendar only | 21.5 % | 1.2 |
| + weather, one-hot | 23.2 % | 1.3 |
| + weather, **embedding** | 22.4 % | 0.8 |

The embedding beats one-hot in every product group and is the most stable, so it is the representation of choice for the neural network. In this reduced network weather does not improve the forecast overall (only seasonal bread is slightly better, within the seed spread). Whether weather stays in the final model is decided on validation data with the full feature set.
