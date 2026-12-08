"""Checks for Kaggle card K1: the Kaggle baseline (mean per group x weekday x month).

Notebook: 2_BaselineModel/cardK01_kaggle_baseline.ipynb. It writes
- outputs/cardK01_predictions.csv and outputs/cardK01_scores.csv (dry run on the validation year)
- external_data/submissions/cardK01_kaggle_baseline.csv (local only, not in Git)

Sources of truth: the raw sales file, the split and row counts in DECISIONS.md and the
data fact sheet, and the Kaggle file sample_submission.csv.
Run with: uv run pytest checks
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "2_BaselineModel" / "outputs"
EXT = ROOT / "external_data"
SUBMISSION = EXT / "submissions" / "cardK01_kaggle_baseline.csv"
SALES_URL = (
    "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/"
    "main/data/bakery/umsatzdaten_gekuerzt.csv"
)


@pytest.fixture(scope="module")
def raw():
    return pd.read_csv(SALES_URL, parse_dates=["Datum"])


@pytest.fixture(scope="module")
def predictions():
    return pd.read_csv(OUT / "cardK01_predictions.csv", parse_dates=["Datum"])


def expected_mean(raw, rows, cutoff):
    """Mean turnover per group, weekday and month, using only sales up to the cutoff."""
    known = raw[raw["Datum"] <= cutoff]
    out = []
    for _, r in rows.iterrows():
        same = known[(known["Warengruppe"] == r["Warengruppe"])
                     & (known["Datum"].dt.dayofweek == r["Datum"].dayofweek)
                     & (known["Datum"].dt.month == r["Datum"].month)]
        out.append(same["Umsatz"].mean())
    return np.array(out)


def test_dry_run_covers_every_validation_row(predictions, raw):
    valid = raw[raw["Datum"].between("2017-08-01", "2018-07-31")]
    assert len(valid) == 1841  # data fact sheet
    assert predictions["id"].tolist() == valid["id"].tolist()
    assert np.allclose(predictions["Umsatz"], valid["Umsatz"])
    assert np.isfinite(predictions["prediction"]).all() and (predictions["prediction"] > 0).all()


def test_dry_run_uses_only_sales_up_to_cutoff(predictions, raw):
    sample = predictions.sample(200, random_state=0)
    expected = expected_mean(raw, sample, pd.Timestamp("2017-07-31"))
    assert np.allclose(sample["prediction"].to_numpy(), expected)


def test_dry_run_mape_reproduces(predictions):
    scores = pd.read_csv(OUT / "cardK01_scores.csv")
    row = scores[(scores["split"] == "validation") & (scores["segment"] == "all rows")]
    error = (predictions["prediction"] - predictions["Umsatz"]).abs() / predictions["Umsatz"]
    assert row["n"].iloc[0] == len(predictions)
    assert np.isclose(row["MAPE"].iloc[0], error.mean() * 100)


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
def test_submission_values_are_means_over_all_known_sales(raw):
    test = pd.read_csv(EXT / "test.csv", parse_dates=["Datum"])
    sub = pd.read_csv(SUBMISSION)
    sample = test.sample(200, random_state=0)
    expected = expected_mean(raw, sample, pd.Timestamp("2018-07-31"))
    got = sub.set_index("id").loc[sample["id"], "Umsatz"].to_numpy()
    assert np.allclose(got, expected)
