"""Shared code for the Kaggle cards K2, K3 and K4 (linear regression on log turnover).

Each card adds exactly one change on top of the previous one:
- K2: calendar features (weekday, month, holidays, Kiel Week, New Year's Eve, trend), each per product group
- K3: + weather of the day before, per product group
- K4: + seasonal bread season profile (group 6 only)

Kaggle cards never use sales from the year they forecast: `fit` only ever sees the rows it is given.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
ROOT = Path(__file__).resolve().parents[1]
GROUP_NAMES = {1: "Bread", 2: "Rolls", 3: "Croissants", 4: "Confectionery", 5: "Cakes", 6: "Seasonal bread"}
TREND_START = pd.Timestamp("2013-07-01")
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]  # Monday first, never alphabetical


def load_sales():
    sales = pd.read_csv(URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])
    assert len(sales) == 9334 and not sales.duplicated(["Datum", "Warengruppe"]).any()
    return sales


def load_kiwo_dates():
    kiwo = pd.read_csv(URL + "kiwo.csv", parse_dates=["Datum"])
    return set(kiwo.loc[kiwo["KielerWoche"] == 1, "Datum"])


def load_holidays():
    """Public holidays: Aia's national list (provisional, decision D6 still open) plus
    Reformation Day (31.10.), a public holiday in Schleswig-Holstein since 2018."""
    hol = pd.read_csv(ROOT / "0_DataPreparation" / "aia-holidaysDE.csv", parse_dates=["date"])
    dates = set(hol["date"])
    dates |= {pd.Timestamp(f"{year}-10-31") for year in range(2018, 2025)}
    return dates


def calendar_features(rows, holidays, kiwo_dates):
    """Row-level calendar features of the forecast date. All of them are known a year ahead."""
    d = rows["Datum"]
    one_day = pd.Timedelta(days=1)
    f = pd.DataFrame(index=rows.index)
    for i, name in enumerate(WEEKDAYS[1:], start=1):  # reference: Monday
        f[f"wd_{name}"] = (d.dt.dayofweek == i).astype(float)
    for m in range(2, 13):  # reference: January
        f[f"month_{m:02d}"] = (d.dt.month == m).astype(float)
    f["holiday"] = d.isin(holidays).astype(float)
    f["day_before_holiday"] = (d + one_day).isin(holidays).astype(float)
    f["day_after_holiday"] = (d - one_day).isin(holidays).astype(float)
    f["new_years_eve"] = ((d.dt.month == 12) & (d.dt.day == 31)).astype(float)
    f["kiel_week"] = d.isin(kiwo_dates).astype(float)
    f["trend_years"] = (d - TREND_START).dt.days / 365.25
    return f


WEATHER_BY_GROUP = [
    "temp_anomaly_prev_day",  # warmer or colder than normal for the month
    "temp_bin_cold", "temp_bin_cool", "temp_bin_warm", "temp_bin_hot",  # reference: mild
    "wx_recent_precip", "wx_fog", "wx_rain", "wx_snow", "wx_showers_thunder",  # reference: dry
]
TEMP_BINS = ["temp_bin_cold", "temp_bin_cool", "temp_bin_warm", "temp_bin_hot"]


def load_weather():
    """Weather of the day before each forecast date, gaps filled from DWD Kiel-Holtenau (decision D8)."""
    weather = pd.read_csv(ROOT / "0_DataPreparation" / "weather_features_imputed.csv", parse_dates=["Datum", "weather_date"])
    return weather.set_index("Datum")


def weather_features(rows, weather):
    """K3: weather columns with a separate effect per product group (`by_group`), plus cloud cover,
    wind and weekend x temperature class with one effect for all groups (`pooled`)."""
    w = weather.reindex(rows["Datum"])
    assert w[WEATHER_BY_GROUP + ["cloud_prev_day", "wind_prev_day"]].notna().all().all(), "weather missing for a forecast date"
    by_group = pd.DataFrame(w[WEATHER_BY_GROUP].to_numpy(dtype=float), index=rows.index, columns=WEATHER_BY_GROUP)
    pooled = pd.DataFrame(index=rows.index)
    pooled["cloud_prev_day"] = w["cloud_prev_day"].to_numpy(dtype=float)
    pooled["wind_prev_day"] = w["wind_prev_day"].to_numpy(dtype=float)
    weekend = (rows["Datum"].dt.dayofweek >= 5).astype(float).to_numpy()
    for b in TEMP_BINS:
        pooled[f"weekend:{b}"] = weekend * w[b].to_numpy(dtype=float)
    return by_group, pooled


XMAS_WEEKS = ["xmas_after", "xmas_wk0", "xmas_wk1", "xmas_wk2", "xmas_wk3", "xmas_wk4", "xmas_wk5", "xmas_wk6"]  # reference: 7+ weeks
SEASON_WEEKS = ["season_wk1", "season_wk2", "season_wk3"]  # reference: later in the season


def season_features(rows):
    """K4, seasonal bread (group 6) only: weeks until 24 December and weeks since the first
    seasonal bread day of the season. The season start is taken from the rows to forecast, i.e.
    from the offer schedule (on Kaggle: test.csv), never from turnover. Zero for groups 1-5."""
    d = rows["Datum"]
    is6 = rows["Warengruppe"] == 6
    season = d.dt.year.where(d.dt.month >= 7, d.dt.year - 1)
    start = d[is6].groupby(season[is6]).min()
    days_to_xmas = (pd.to_datetime(season.astype(str) + "-12-24") - d).dt.days
    weeks_to_xmas = days_to_xmas // 7
    weeks_since = (d - season.map(start)).dt.days // 7
    f = pd.DataFrame(index=rows.index)
    f["xmas_after"] = (days_to_xmas < 0)
    for w in range(7):
        f[f"xmas_wk{w}"] = (days_to_xmas >= 0) & (weeks_to_xmas == w)
    for w in range(1, 4):
        f[f"season_wk{w}"] = weeks_since == w - 1
    return f.astype(float).mul(is6.astype(float), axis=0)


def without_month_for_seasonal_bread(features, rows):
    """K4 replaces the month by the season profile for group 6: its month columns are set to 0
    (so the model has no month effect for seasonal bread; other groups keep theirs)."""
    out = features.copy()
    months = [c for c in out.columns if c.startswith("month_")]
    out.loc[rows["Warengruppe"] == 6, months] = 0.0
    return out


def design(rows, by_group, pooled=None):
    """Design matrix: a constant, product group indicators (reference: bread), every column of
    `by_group` multiplied with each product group indicator (so each group gets its own effect),
    and the columns of `pooled` with one effect for all groups."""
    groups = rows["Warengruppe"]
    parts = {"const": pd.Series(1.0, index=rows.index)}
    for g in range(2, 7):
        parts[f"g{g}"] = (groups == g).astype(float)
    for g in range(1, 7):
        is_g = (groups == g).astype(float)
        for col in by_group.columns:
            parts[f"g{g}:{col}"] = by_group[col] * is_g
    X = pd.DataFrame(parts)
    if pooled is not None:
        X = pd.concat([X, pooled], axis=1)
    return X


def fit(X_train, y_train):
    """OLS on log turnover. Columns that are zero in every training row are dropped
    (e.g. seasonal bread in summer months), so the model only has effects it can estimate."""
    keep = X_train.columns[(X_train != 0).any()]
    model = sm.OLS(np.log(y_train.to_numpy()), X_train[keep]).fit()
    return model


def predict(model, X):
    """Forecast in turnover units: exp of the predicted log turnover (the median forecast,
    which suits the MAPE better than the mean)."""
    X = X.reindex(columns=model.params.index, fill_value=0.0)
    return pd.Series(np.exp(X.to_numpy() @ model.params.to_numpy()), index=X.index)


def score(actual, forecast):
    error = (forecast - actual).abs()
    return {"MAPE": (error / actual).mean() * 100, "MAE": error.mean(), "n": len(actual)}


def score_table(frame, split):
    """Scores in the format of card 1 and K1: segment 'all rows' is the success criterion."""
    rows = [{"split": split, "segment": "all rows", "name": "All rows (criterion)", **score(frame["Umsatz"], frame["prediction"])}]
    for group, g in frame.groupby("Warengruppe"):
        rows.append({"split": split, "segment": str(group), "name": GROUP_NAMES[group], **score(g["Umsatz"], g["prediction"])})
    return pd.DataFrame(rows)
