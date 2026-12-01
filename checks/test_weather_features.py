"""Checks for the weather features (created by 0_DataPreparation/rebecca-weather.ipynb).

Each check compares weather_features.csv with a source of truth the notebook does not
compute itself: the calendar, the raw weather file, the sales file, or domain bounds.

Run all checks with: uv run pytest checks
These checks need an internet connection, because the raw data is loaded from GitHub.
"""

from pathlib import Path

import pandas as pd
import pytest

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
FEATURES_FILE = Path(__file__).parent.parent / "0_DataPreparation" / "weather_features.csv"
DATE_COLUMNS = ["Datum", "weather_date", "weather_source_date"]


@pytest.fixture(scope="module")
def features():
    return pd.read_csv(FEATURES_FILE, parse_dates=DATE_COLUMNS)


@pytest.fixture(scope="module")
def raw_weather():
    return pd.read_csv(BASE_URL + "wetter.csv", parse_dates=["Datum"]).set_index("Datum")


def test_every_forecast_date_once(features):
    # Source of truth: the calendar from the start of training to the end of the Kaggle test year
    expected = pd.date_range("2013-07-01", "2019-07-31")
    assert list(features["Datum"]) == list(expected)


def test_weather_is_from_an_earlier_day(features):
    # Leakage boundary (canvas block 6): only weather known at closing time of the day before
    assert (features["weather_source_date"] < features["Datum"]).all()
    assert (features["weather_date"] == features["Datum"] - pd.Timedelta(days=1)).all()


def test_values_match_raw_file(features, raw_weather):
    raw = raw_weather.reindex(features["weather_source_date"])
    assert raw["Temperatur"].notna().all(), "a source date has no row in the raw file"
    assert (features["temp_prev_day"].to_numpy() == pytest.approx(raw["Temperatur"].to_numpy()))
    assert (features["wind_prev_day"].to_numpy() == raw["Windgeschwindigkeit"].to_numpy()).all()


def test_imputed_dates_are_the_gaps_of_the_raw_file(features, raw_weather):
    # A date is imputed exactly when the previous day has no row in the raw weather file
    prev_day_missing = ~features["weather_date"].isin(raw_weather.index)
    assert (features["weather_imputed"] == prev_day_missing.astype(int)).all()


def test_domain_bounds(features):
    assert features["temp_prev_day"].between(-30, 45).all()
    assert features["cloud_prev_day"].between(0, 8).all()
    assert (features["wind_prev_day"] >= 0).all()


def test_no_blank_feature_values(features):
    columns = ["temp_prev_day", "temp_anomaly_prev_day", "temp_bin_prev_day",
               "cloud_prev_day", "wind_prev_day", "weather_group_prev_day", "precip_prev_day"]
    assert features[columns].notna().all().all()


def test_one_hot_blocks_have_exactly_one_one(features):
    temp_bins = features[[f"temp_bin_{c}" for c in ["cold", "cool", "mild", "warm", "hot"]]]
    weather_groups = features.filter(regex=r"^wx_")
    assert weather_groups.shape[1] == 7
    assert (temp_bins.sum(axis=1) == 1).all()
    assert (weather_groups.sum(axis=1) == 1).all()


def test_blank_weather_code_is_its_own_category(features):
    # The meaning of a blank code is unclear, so it must not be mixed into another group
    blank = features["weather_code_prev_day"].isna()
    assert (features.loc[blank, "wx_no_code"] == 1).all()
    assert (features.loc[~blank, "wx_no_code"] == 0).all()


def test_left_join_keeps_all_sales_rows(features):
    sales = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])
    merged = sales.merge(features, on="Datum", how="left", validate="many_to_one")
    assert len(merged) == 9334
    assert merged["temp_prev_day"].notna().all()
