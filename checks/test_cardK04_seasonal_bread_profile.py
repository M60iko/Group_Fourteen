"""Checks for Kaggle card K4: K3 with the season profile (weeks to Christmas, weeks since the
season start) instead of the month for seasonal bread.

Notebook: 2_BaselineModel/cardK04_seasonal_bread_profile.ipynb (shared code: 2_BaselineModel/kaggle_features.py).
It writes outputs/cardK04_predictions.csv, outputs/cardK04_scores.csv and
external_data/submissions/cardK04_seasonal_bread_profile.csv (local only).

Sources of truth: the calendar (days until 24 December computed here independently), the first
seasonal bread date per season in the raw sales file and in test.csv, and the earlier dry-run rows.
Run with: uv run pytest checks
"""

import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "2_BaselineModel" / "outputs"
EXT = ROOT / "external_data"
URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"

sys.path.insert(0, str(ROOT / "2_BaselineModel"))
import kaggle_features as kf  # noqa: E402


@pytest.fixture(scope="module")
def raw():
    return pd.read_csv(URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])


@pytest.fixture(scope="module")
def predictions():
    return pd.read_csv(OUT / "cardK04_predictions.csv", parse_dates=["Datum"])


def test_dry_run_uses_the_same_rows_as_earlier_cards(predictions, raw):
    for card in ("K01", "K02", "K03"):
        assert predictions["id"].tolist() == pd.read_csv(OUT / f"card{card}_predictions.csv")["id"].tolist()
    truth = raw.set_index("id").loc[predictions["id"], "Umsatz"].to_numpy()
    assert np.allclose(predictions["Umsatz"], truth)
    assert np.isfinite(predictions["prediction"]).all() and (predictions["prediction"] > 0).all()


def test_dry_run_mape_reproduces(predictions):
    scores = pd.read_csv(OUT / "cardK04_scores.csv")
    row = scores[(scores["split"] == "validation") & (scores["segment"] == "all rows")]
    error = (predictions["prediction"] - predictions["Umsatz"]).abs() / predictions["Umsatz"]
    assert row["n"].iloc[0] == len(predictions)
    assert np.isclose(row["MAPE"].iloc[0], error.mean() * 100)


def test_weeks_to_christmas_match_the_calendar(raw):
    rows = raw[raw["Warengruppe"] == 6].sample(120, random_state=2)
    f = kf.season_features(raw).loc[rows.index]
    for idx, d in rows["Datum"].items():
        d = d.date()
        season_year = d.year if d.month >= 7 else d.year - 1
        days = (date(season_year, 12, 24) - d).days
        expected = "xmas_after" if days < 0 else (f"xmas_wk{days // 7}" if days // 7 <= 6 else None)
        active = [c for c in kf.XMAS_WEEKS if f.loc[idx, c] == 1]
        assert active == ([expected] if expected else [])


def test_season_start_is_the_first_seasonal_bread_day(raw):
    g6 = raw[raw["Warengruppe"] == 6]
    f = kf.season_features(raw)
    first_days = g6.groupby(g6["Datum"].dt.year.where(g6["Datum"].dt.month >= 7, g6["Datum"].dt.year - 1))["Datum"].min()
    assert [d.strftime("%Y-%m-%d") for d in first_days] == ["2013-10-24", "2014-10-24", "2015-11-02", "2016-11-03", "2017-10-30"]
    for d in first_days:
        idx = g6.index[g6["Datum"] == d][0]
        assert f.loc[idx, "season_wk1"] == 1


def test_groups_1_to_5_are_unchanged(raw, predictions):
    assert (kf.season_features(raw).loc[raw["Warengruppe"] != 6] == 0).all().all()
    k3 = pd.read_csv(OUT / "cardK03_predictions.csv")
    other = predictions["Warengruppe"] != 6
    # Same features for groups 1-5; only the shared fit changes slightly through the pooled effects.
    assert np.allclose(predictions.loc[other, "prediction"], k3.loc[other, "prediction"], rtol=0.02)


@pytest.mark.skipif(not (EXT / "test.csv").exists(), reason="Kaggle files not downloaded into external_data/")
def test_submission_matches_template_and_uses_the_test_season_start():
    template = pd.read_csv(EXT / "sample_submission.csv")
    sub = pd.read_csv(EXT / "submissions" / "cardK04_seasonal_bread_profile.csv")
    assert list(sub.columns) == list(template.columns) == ["id", "Umsatz"]
    assert sub["id"].tolist() == template["id"].tolist()
    assert np.isfinite(sub["Umsatz"]).all() and (sub["Umsatz"] > 0).all()
    test = pd.read_csv(EXT / "test.csv", parse_dates=["Datum"])
    f = kf.season_features(test)
    first = test.index[(test["Warengruppe"] == 6) & (test["Datum"] == "2018-11-01")][0]
    assert f.loc[first, "season_wk1"] == 1
