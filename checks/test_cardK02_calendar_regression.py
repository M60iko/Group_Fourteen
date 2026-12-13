"""Checks for Kaggle card K2: calendar regression on log turnover.

Notebook: 2_BaselineModel/cardK02_calendar_regression.ipynb (shared code: 2_BaselineModel/kaggle_features.py).
It writes
- outputs/cardK02_predictions.csv and outputs/cardK02_scores.csv (dry run on the validation year)
- external_data/submissions/cardK02_calendar_regression.csv (local only, not in Git)

Sources of truth: the raw sales file, the K1 dry-run rows, the holiday list aia-holidaysDE.csv
(plus Reformation Day in Schleswig-Holstein from 2018), the course file kiwo.csv, and
sample_submission.csv. Run with: uv run pytest checks
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "2_BaselineModel" / "outputs"
EXT = ROOT / "external_data"
SUBMISSION = EXT / "submissions" / "cardK02_calendar_regression.csv"
URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"

sys.path.insert(0, str(ROOT / "2_BaselineModel"))
import kaggle_features as kf  # noqa: E402


@pytest.fixture(scope="module")
def raw():
    return pd.read_csv(URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])


@pytest.fixture(scope="module")
def predictions():
    return pd.read_csv(OUT / "cardK02_predictions.csv", parse_dates=["Datum"])


def test_dry_run_uses_the_same_rows_as_k1(predictions, raw):
    k1 = pd.read_csv(OUT / "cardK01_predictions.csv")
    assert len(predictions) == 1841  # data fact sheet
    assert predictions["id"].tolist() == k1["id"].tolist()
    truth = raw.set_index("id").loc[predictions["id"], "Umsatz"].to_numpy()
    assert np.allclose(predictions["Umsatz"], truth)
    assert np.isfinite(predictions["prediction"]).all() and (predictions["prediction"] > 0).all()


def test_dry_run_mape_reproduces(predictions):
    scores = pd.read_csv(OUT / "cardK02_scores.csv")
    row = scores[(scores["split"] == "validation") & (scores["segment"] == "all rows")]
    error = (predictions["prediction"] - predictions["Umsatz"]).abs() / predictions["Umsatz"]
    assert row["n"].iloc[0] == len(predictions)
    assert np.isclose(row["MAPE"].iloc[0], error.mean() * 100)


def test_dry_run_model_sees_only_sales_up_to_cutoff(predictions, raw):
    """Refit on training rows only, with every later turnover replaced by noise:
    the stored validation forecasts must come out unchanged."""
    noisy = raw.copy()
    later = noisy["Datum"] > "2017-07-31"
    noisy.loc[later, "Umsatz"] = np.random.default_rng(0).uniform(1, 1000, later.sum())
    train = noisy[~later]
    hol, kiwo = kf.load_holidays(), kf.load_kiwo_dates()
    model = kf.fit(kf.design(train, kf.calendar_features(train, hol, kiwo)), train["Umsatz"])
    valid = raw[raw["id"].isin(predictions["id"])].set_index("id").loc[predictions["id"]].reset_index()
    again = kf.predict(model, kf.design(valid, kf.calendar_features(valid, hol, kiwo)))
    assert np.allclose(again.to_numpy(), predictions["prediction"].to_numpy())


def test_holiday_and_kiel_week_flags_match_the_source_files(raw):
    listed = set(pd.read_csv(ROOT / "0_DataPreparation" / "aia-holidaysDE.csv", parse_dates=["date"])["date"])
    listed |= {pd.Timestamp("2018-10-31"), pd.Timestamp("2019-10-31")}  # Schleswig-Holstein since 2018
    kiwo = pd.read_csv(URL + "kiwo.csv", parse_dates=["Datum"])
    kiwo_days = set(kiwo.loc[kiwo["KielerWoche"] == 1, "Datum"])
    days = pd.DataFrame({"Datum": pd.date_range("2013-07-01", "2019-07-31")})
    f = kf.calendar_features(days, kf.load_holidays(), kf.load_kiwo_dates())
    expected_holiday = days["Datum"].map(lambda d: d in listed)
    expected_before = days["Datum"].map(lambda d: d + pd.Timedelta(days=1) in listed)
    expected_kiwo = days["Datum"].map(lambda d: d in kiwo_days)
    assert (f["holiday"] == expected_holiday).all()
    assert (f["day_before_holiday"] == expected_before).all()
    assert (f["kiel_week"] == expected_kiwo).all()
    assert f.loc[days["Datum"] == "2018-10-31", "holiday"].iloc[0] == 1  # Reformation Day, SH
    assert f.loc[days["Datum"] == "2017-12-31", "new_years_eve"].iloc[0] == 1


def test_weekday_columns_start_on_monday():
    days = pd.DataFrame({"Datum": pd.date_range("2018-01-01", periods=7)})  # 01.01.2018 is a Monday
    f = kf.calendar_features(days, set(), set())
    wd = f[[c for c in f.columns if c.startswith("wd_")]]
    assert list(wd.columns) == ["wd_Tue", "wd_Wed", "wd_Thu", "wd_Fri", "wd_Sat", "wd_Sun"]
    assert wd.iloc[0].sum() == 0 and (wd.iloc[1:].sum(axis=1) == 1).all()


needs_kaggle = pytest.mark.skipif(
    not (EXT / "test.csv").exists(), reason="Kaggle files not downloaded into external_data/"
)


@needs_kaggle
def test_submission_matches_template():
    template = pd.read_csv(EXT / "sample_submission.csv")
    sub = pd.read_csv(SUBMISSION)
    assert list(sub.columns) == list(template.columns) == ["id", "Umsatz"]
    assert sub["id"].tolist() == template["id"].tolist()
    assert sub["Umsatz"].notna().all() and np.isfinite(sub["Umsatz"]).all()
    assert (sub["Umsatz"] > 0).all()
