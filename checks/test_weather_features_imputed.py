"""Checks for the imputed weather features (created by 0_DataPreparation/rebecca-weather-imputation.ipynb).

Sources of truth: the calendar, the raw course weather file, the sales file and domain bounds.

Run all checks with: uv run pytest checks
These checks need an internet connection, because the raw data is loaded from GitHub.
"""

from pathlib import Path

import pandas as pd
import pytest

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
FEATURES_FILE = Path(__file__).parent.parent / "0_DataPreparation" / "weather_features_imputed.csv"
WX_GROUPS = ["dry", "recent_precip", "fog", "rain", "snow", "showers_thunder"]
TEMP_LABELS = ["cold", "cool", "mild", "warm", "hot"]


@pytest.fixture(scope="module")
def features():
    return pd.read_csv(FEATURES_FILE, parse_dates=["Datum", "weather_date"])


@pytest.fixture(scope="module")
def raw_weather():
    return pd.read_csv(BASE_URL + "wetter.csv", parse_dates=["Datum"]).set_index("Datum")


def test_every_forecast_date_once(features):
    assert list(features["Datum"]) == list(pd.date_range("2013-07-01", "2019-07-31"))


def test_weather_is_from_the_day_before(features):
    # Leakage boundary (canvas block 6)
    assert (features["weather_date"] == features["Datum"] - pd.Timedelta(days=1)).all()


def test_measured_values_equal_raw_file(features, raw_weather):
    measured = features[features["temp_imputed"] == 0]
    raw = raw_weather.reindex(measured["weather_date"])
    assert measured["temp_prev_day"].to_numpy() == pytest.approx(raw["Temperatur"].to_numpy(), abs=1e-3)
    assert (measured["wind_prev_day"].to_numpy() == pytest.approx(raw["Windgeschwindigkeit"].to_numpy(), abs=1e-3))


def test_imputed_flags_mark_exactly_the_gaps(features, raw_weather):
    missing = ~features["weather_date"].isin(raw_weather.index)
    for flag in ["temp_imputed", "wind_imputed", "wx_imputed"]:
        assert (features[flag] == missing.astype(int)).all(), flag
    blank_cloud = raw_weather["Bewoelkung"].isna().reindex(features["weather_date"], fill_value=True).to_numpy()
    assert (features["cloud_imputed"] == blank_cloud.astype(int)).all()


def test_no_blank_feature_values(features):
    columns = ["temp_prev_day", "temp_anomaly_prev_day", "temp_bin_prev_day", "cloud_prev_day",
               "wind_prev_day", "weather_group_prev_day", "wx_index_prev_day"]
    assert features[columns].notna().all().all()


def test_domain_bounds(features):
    assert features["temp_prev_day"].between(-30, 45).all()
    assert features["cloud_prev_day"].between(0, 8).all()
    assert (features["wind_prev_day"] >= 0).all()
    assert features["wx_index_prev_day"].between(0, len(WX_GROUPS) - 1).all()


def test_one_hot_and_index_agree(features):
    wx = features[[f"wx_{g}" for g in WX_GROUPS]]
    assert (wx.sum(axis=1) == 1).all()
    assert (wx.to_numpy().argmax(axis=1) == features["wx_index_prev_day"].to_numpy()).all()
    assert (features[[f"temp_bin_{c}" for c in TEMP_LABELS]].sum(axis=1) == 1).all()


def test_blank_code_counts_as_dry(features):
    # Decision from the imputation notebook: a blank weather code on a measured day means "dry"
    blank = features["wx_code_blank"] == 1
    assert blank.any()
    assert (features.loc[blank, "wx_dry"] == 1).all()


def test_left_join_keeps_all_sales_rows(features):
    sales = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])
    merged = sales.merge(features, on="Datum", how="left", validate="many_to_one")
    assert len(merged) == 9334
    assert merged["temp_prev_day"].notna().all()
