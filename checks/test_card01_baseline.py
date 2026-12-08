"""Checks for experiment card 1: the end-to-end baseline (same weekday last week).

The notebook 2_BaselineModel/card01_end_to_end_baseline.ipynb writes two files:
- outputs/card01_predictions.csv: one row per scored sales row (id, Datum, Warengruppe,
  split, Umsatz, prediction)
- outputs/card01_scores.csv: MAPE and MAE per split, product group and daily total

These checks compare the files with sources the notebook does not compute itself:
the raw sales file (looked up by ID, not by a date join), the row counts in
docs/data-fact-sheet.md, the split in DECISIONS.md and a hand-calculated example.
Run with: uv run pytest checks
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "2_BaselineModel" / "outputs"
SALES_URL = (
    "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/"
    "main/data/bakery/umsatzdaten_gekuerzt.csv"
)
TRAIN_END = pd.Timestamp("2017-07-31")
VALID_START = pd.Timestamp("2017-08-01")


@pytest.fixture(scope="module")
def raw():
    return pd.read_csv(SALES_URL, parse_dates=["Datum"])


@pytest.fixture(scope="module")
def predictions():
    return pd.read_csv(OUT / "card01_predictions.csv", parse_dates=["Datum"])


@pytest.fixture(scope="module")
def scores():
    return pd.read_csv(OUT / "card01_scores.csv")


def seven_days_earlier_by_id(raw):
    """Turnover of the same group seven days earlier, found via the ID format YYMMDD + group."""
    by_id = raw.set_index("id")["Umsatz"]
    earlier_ids = (raw["Datum"] - pd.Timedelta(days=7)).dt.strftime("%y%m%d") + raw[
        "Warengruppe"
    ].astype(str)
    return pd.Series(earlier_ids.astype(int).map(by_id).to_numpy(), index=raw["id"])


def test_split_sizes_match_fact_sheet(predictions, raw):
    # Fact sheet: 7,493 training and 1,841 validation rows; 248 and 42 without a match.
    scored = predictions.groupby("split").size()
    assert scored["train"] == 7493 - 248
    assert scored["validation"] == 1841 - 42


def test_split_boundaries_and_order(predictions):
    train = predictions[predictions["split"] == "train"]
    valid = predictions[predictions["split"] == "validation"]
    assert train["Datum"].min() >= pd.Timestamp("2013-07-01")
    assert train["Datum"].max() <= TRAIN_END
    assert valid["Datum"].min() >= VALID_START
    assert valid["Datum"].max() <= pd.Timestamp("2018-07-31")
    assert set(train["id"]).isdisjoint(valid["id"])


def test_one_finite_nonnegative_prediction_per_row(predictions, raw):
    assert predictions["id"].is_unique
    assert set(predictions["id"]) <= set(raw["id"])
    assert np.isfinite(predictions["prediction"]).all()
    assert (predictions["prediction"] >= 0).all()


def test_actuals_equal_raw_file(predictions, raw):
    actual = raw.set_index("id")["Umsatz"]
    assert np.allclose(predictions["Umsatz"], predictions["id"].map(actual))


def test_prediction_is_turnover_seven_days_earlier(predictions, raw):
    expected = seven_days_earlier_by_id(raw)
    assert np.allclose(predictions["prediction"], predictions["id"].map(expected))
    # Every row with a seven-day match is scored, and no other row is.
    assert set(predictions["id"]) == set(expected.dropna().index)


def test_metric_formulas_on_hand_example():
    # Hand calculation: actual 100 and 200, forecast 110 and 150.
    # Absolute errors 10 and 50 -> MAE 30. Percentage errors 10 % and 25 % -> MAPE 17.5 %.
    actual = np.array([100.0, 200.0])
    forecast = np.array([110.0, 150.0])
    assert np.mean(np.abs(forecast - actual)) == 30.0
    assert np.isclose(np.mean(np.abs(forecast - actual) / actual) * 100, 17.5)


def test_group_scores_reproduce_from_raw(scores, raw):
    data = raw.assign(prediction=raw["id"].map(seven_days_earlier_by_id(raw))).dropna()
    data["split"] = np.where(data["Datum"] <= TRAIN_END, "train", "validation")
    for (split, group), part in data.groupby(["split", "Warengruppe"]):
        row = scores[(scores["split"] == split) & (scores["segment"] == str(group))]
        assert len(row) == 1, (split, group)
        error = (part["prediction"] - part["Umsatz"]).abs()
        assert np.isclose(row["MAE"].iloc[0], error.mean())
        assert np.isclose(row["MAPE"].iloc[0], (error / part["Umsatz"]).mean() * 100)
        assert row["n"].iloc[0] == len(part)


def test_overall_mape_over_all_rows_reproduces_from_raw(scores, raw):
    # Success criterion (DECISIONS.md, 2026-12-08): MAPE over all scored rows, as on Kaggle.
    data = raw.assign(prediction=raw["id"].map(seven_days_earlier_by_id(raw))).dropna()
    data["split"] = np.where(data["Datum"] <= TRAIN_END, "train", "validation")
    for split, part in data.groupby("split"):
        row = scores[(scores["split"] == split) & (scores["segment"] == "all rows")]
        assert len(row) == 1, split
        error = (part["prediction"] - part["Umsatz"]).abs()
        assert row["n"].iloc[0] == len(part)
        assert np.isclose(row["MAPE"].iloc[0], (error / part["Umsatz"]).mean() * 100)


def test_daily_total_uses_only_eligible_days(scores, raw, predictions):
    # Provisional rule: groups 1-5 all recorded, and every recorded group has a match.
    recorded = raw.groupby("Datum")["Warengruppe"].agg(set)
    matched = predictions.groupby("Datum")["Warengruppe"].agg(set)
    eligible = [
        d for d, groups in recorded.items()
        if {1, 2, 3, 4, 5} <= groups and matched.get(d, set()) == groups
    ]
    daily = predictions[predictions["Datum"].isin(eligible)].groupby(["split", "Datum"])[
        ["Umsatz", "prediction"]
    ].sum()
    for split, part in daily.groupby(level="split"):
        row = scores[(scores["split"] == split) & (scores["segment"] == "daily total")]
        error = (part["prediction"] - part["Umsatz"]).abs()
        assert row["n"].iloc[0] == len(part)
        assert np.isclose(row["MAE"].iloc[0], error.mean())
        assert np.isclose(row["MAPE"].iloc[0], (error / part["Umsatz"]).mean() * 100)
