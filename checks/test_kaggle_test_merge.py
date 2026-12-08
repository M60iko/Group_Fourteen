"""Checks for the merged Kaggle test data (0_DataPreparation/rebecca-kaggle-test-merge.ipynb).

The Kaggle files are not in Git (AGENTS.md). Each team member downloads them into
external_data/. Without them these checks are skipped, not failed.

Sources of truth: the Kaggle files test.csv and sample_submission.csv, the course
kiwo.csv, the raw course weather file and the dataset documentation (13 days of the
Kaggle test year have no weather row).
Run with: uv run pytest checks
"""

from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "external_data"
MERGED = EXT / "kaggle_test_merged.csv"
COURSE = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"

pytestmark = pytest.mark.skipif(
    not (EXT / "test.csv").exists(), reason="Kaggle files not downloaded into external_data/"
)


@pytest.fixture(scope="module")
def test_keys():
    return pd.read_csv(EXT / "test.csv", parse_dates=["Datum"])


@pytest.fixture(scope="module")
def merged():
    return pd.read_csv(MERGED, parse_dates=["Datum", "weather_date"])


def test_one_row_per_test_id_in_original_order(merged, test_keys):
    assert merged["id"].tolist() == test_keys["id"].tolist()
    assert merged[["Datum", "Warengruppe"]].equals(test_keys[["Datum", "Warengruppe"]])


def test_ids_match_submission_template(merged):
    template = pd.read_csv(EXT / "sample_submission.csv")
    assert merged["id"].tolist() == template["id"].tolist()


def test_weather_comes_from_the_day_before(merged):
    assert (merged["weather_date"] == merged["Datum"] - pd.Timedelta(days=1)).all()


def test_measured_temperature_equals_raw_weather(merged):
    raw = pd.read_csv(COURSE + "wetter.csv", parse_dates=["Datum"]).set_index("Datum")
    measured = merged[merged["temp_imputed"] == 0]
    assert measured["weather_date"].isin(raw.index).all()
    expected = raw.loc[measured["weather_date"], "Temperatur"].to_numpy()
    # weather_features_imputed.csv stores temperatures rounded to 4 decimals (largest
    # difference 0.00004 °C), so use the same tolerance as test_weather_features_imputed.py.
    assert (abs(measured["temp_prev_day"].to_numpy() - expected) < 1e-3).all()


def test_imputed_weather_only_on_the_13_documented_gaps(merged):
    # Dataset documentation: 13 days of the test year have no weather row. The forecast
    # date is one day later, so the imputed forecast dates are these gaps plus one day.
    raw = pd.read_csv(COURSE + "wetter.csv", parse_dates=["Datum"])
    imputed_dates = set(merged.loc[merged["temp_imputed"] == 1, "Datum"])
    gap_dates = set(merged.loc[~merged["weather_date"].isin(raw["Datum"]), "Datum"])
    assert imputed_dates == gap_dates
    assert len(gap_dates) == 13
    assert merged["temp_prev_day"].notna().all()


def test_kiel_week_flag_matches_course_file(merged):
    kiwo = pd.read_csv(COURSE + "kiwo.csv", parse_dates=["Datum"])
    flagged = set(merged.loc[merged["KielerWoche"] == 1, "Datum"])
    in_period = set(kiwo.loc[kiwo["Datum"].between("2018-08-01", "2019-07-31"), "Datum"])
    assert flagged == in_period & set(merged["Datum"])
    assert set(merged["KielerWoche"].unique()) <= {0, 1}
