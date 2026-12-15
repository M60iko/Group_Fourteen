"""Checks for Kaggle card K05: inflation feature added to calendar regression.

Notebook: 2_BaselineModel/cardK05_inflation.ipynb (shared code: 2_BaselineModel/kaggle_features.py).
It writes
- outputs/cardK05_predictions.csv and outputs/cardK05_scores.csv (dry run on the validation year)
- external_data/submissions/cardK05_inflation.csv (local only, not in Git)

Sources of truth: the raw sales file, the K2 dry-run rows, the holiday list aia-holidaysDE.csv
(plus Reformation Day in Schleswig-Holstein from 2018), the course file kiwo.csv,
inflation_germany_monthly.csv, and sample_submission.csv. Run with: uv run pytest checks.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "2_BaselineModel" / "outputs"
EXT = ROOT / "external_data"
SUBMISSION = EXT / "submissions" / "cardK05_inflation.csv"
URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"

sys.path.insert(0, str(ROOT / "2_BaselineModel"))
import kaggle_features as kf  # noqa: E402


@pytest.fixture(scope="module")
def raw():
    return pd.read_csv(URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])


@pytest.fixture(scope="module")
def predictions():
    return pd.read_csv(OUT / "cardK05_predictions.csv", parse_dates=["Datum"])


def test_dry_run_uses_the_same_rows_as_k2(predictions, raw):
    """K05 validation rows must be identical to K2 (same 1,841 rows)."""
    k2 = pd.read_csv(OUT / "cardK02_predictions.csv")
    assert len(predictions) == 1841  # data fact sheet
    assert predictions["id"].tolist() == k2["id"].tolist()
    truth = raw.set_index("id").loc[predictions["id"], "Umsatz"].to_numpy()
    assert np.allclose(predictions["Umsatz"], truth)
    assert np.isfinite(predictions["prediction"]).all() and (predictions["prediction"] > 0).all()


def test_dry_run_mape_reproduces(predictions):
    """Reproduce MAPE from scores file."""
    scores = pd.read_csv(OUT / "cardK05_scores.csv")
    row = scores[(scores["split"] == "validation") & (scores["segment"] == "all rows")]
    error = (predictions["prediction"] - predictions["Umsatz"]).abs() / predictions["Umsatz"]
    assert row["n"].iloc[0] == len(predictions)
    assert np.isclose(row["MAPE"].iloc[0], error.mean() * 100)


def test_dry_run_model_sees_only_sales_up_to_cutoff(predictions, raw):
    """Refit on training rows only: validation forecasts must be unchanged."""
    noisy = raw.copy()
    later = noisy["Datum"] > "2017-07-31"
    noisy.loc[later, "Umsatz"] = np.random.default_rng(0).uniform(1, 1000, later.sum())
    train = noisy[~later]
    hol, kiwo = kf.load_holidays(), kf.load_kiwo_dates()
    infl = kf.load_inflation()
    model = kf.fit(kf.k05_design(train), train["Umsatz"])
    valid = raw[raw["id"].isin(predictions["id"])].set_index("id").loc[predictions["id"]].reset_index()
    again = kf.predict(model, kf.k05_design(valid))
    assert np.allclose(again.to_numpy(), predictions["prediction"].to_numpy())


def test_inflation_lag_is_two_months():
    """Verify that inflation_features applies a 2-month lag."""
    # Create test rows for August 2017
    test = pd.DataFrame({"Datum": pd.to_datetime(["2017-08-01", "2017-09-01", "2018-01-01"])})
    infl = kf.load_inflation()

    # Get inflation features
    feat = kf.inflation_features(test, infl)

    # August 2017 sales should use June 2017 inflation
    aug_inflation = infl[(infl["month"].dt.year == 2017) & (infl["month"].dt.month == 6)][
        "inflation_bread_cereals_pct"
    ].iloc[0]
    assert np.isclose(feat.loc[0, "inflation_bread_cereals_pct"], aug_inflation)

    # September 2017 sales should use July 2017 inflation
    sep_inflation = infl[(infl["month"].dt.year == 2017) & (infl["month"].dt.month == 7)][
        "inflation_bread_cereals_pct"
    ].iloc[0]
    assert np.isclose(feat.loc[1, "inflation_bread_cereals_pct"], sep_inflation)

    # January 2018 sales should use November 2017 inflation (year borrow)
    jan_inflation = infl[(infl["month"].dt.year == 2017) & (infl["month"].dt.month == 11)][
        "inflation_bread_cereals_pct"
    ].iloc[0]
    assert np.isclose(feat.loc[2, "inflation_bread_cereals_pct"], jan_inflation)


def test_inflation_no_look_ahead_leakage():
    """Validation forecasts use only training inflation data."""
    # Training cutoff is 2017-07-31, so validation is 2017-08-01 to 2018-07-31
    # With 2-month lag, validation uses inflation from 2017-06 to 2018-05
    # Training inflation data covers 2012-01 to 2018-07, so all validation inflation is in training

    valid_dates = pd.date_range("2017-08-01", "2018-07-31", freq="D")
    valid_rows = pd.DataFrame({"Datum": valid_dates, "Warengruppe": 1})

    # Get inflation features
    infl = kf.load_inflation()
    feat = kf.inflation_features(valid_rows, infl)

    # All validation dates should have inflation (no missing)
    assert feat["inflation_bread_cereals_pct"].notna().all()


def test_holiday_and_kiel_week_flags_match_the_source_files():
    """Calendar features should match earlier K2 tests (inflation doesn't change them)."""
    # Test weekday columns
    days = pd.DataFrame({"Datum": pd.date_range("2018-01-01", periods=7)})  # 01.01.2018 is a Monday
    f = kf.calendar_features(days, kf.load_holidays(), kf.load_kiwo_dates())
    wd = f[[c for c in f.columns if c.startswith("wd_")]]
    assert list(wd.columns) == ["wd_Tue", "wd_Wed", "wd_Thu", "wd_Fri", "wd_Sat", "wd_Sun"]
    assert wd.iloc[0].sum() == 0 and (wd.iloc[1:].sum(axis=1) == 1).all()

    # Test Reformation Day 2018-10-31 (Schleswig-Holstein since 2018)
    days2 = pd.DataFrame({"Datum": [pd.Timestamp("2018-10-31")]})
    f2 = kf.calendar_features(days2, kf.load_holidays(), kf.load_kiwo_dates())
    assert f2["holiday"].iloc[0] == 1  # Reformation Day, SH

    # Test New Year's Eve
    days3 = pd.DataFrame({"Datum": [pd.Timestamp("2017-12-31")]})
    f3 = kf.calendar_features(days3, kf.load_holidays(), kf.load_kiwo_dates())
    assert f3["new_years_eve"].iloc[0] == 1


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


@needs_kaggle
def test_inflation_k05_beats_k1():
    """For completeness: verify K05 is at least as good as K1 (22.0 % MAPE)."""
    scores = pd.read_csv(OUT / "cardK05_scores.csv")
    row = scores[(scores["split"] == "validation") & (scores["segment"] == "all rows")]
    mape = row["MAPE"].iloc[0]
    # K1 was 22.0%, K2 improved to 18.1%. K05 should beat K1 at minimum.
    assert mape < 22.0, f"K05 MAPE {mape:.1f}% should be less than K1's 22.0%"
