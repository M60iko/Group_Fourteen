"""Checks for Kaggle card K07 (3_Model/cardK07_smooth_model_and_ensemble.ipynb, code: 3_Model/rocket.py).

Sources of truth: the raw sales file, the Kaggle test file and the calendar.
Run with: uv run pytest checks
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "3_Model"))
import rocket as R  # noqa: E402

PRED = ROOT / "3_Model" / "outputs" / "cardK07_predictions.csv"
KAGGLE = ROOT / "external_data"
FILES = ["cardK07a_smooth", "cardK07b_ensemble", "cardK07c_ensemble_same_day_weather"]


@pytest.fixture(scope="module")
def sales():
    return R.load_sales()


@pytest.fixture(scope="module")
def pred():
    return pd.read_csv(PRED, parse_dates=["Datum"])


def test_every_sales_row_of_the_three_years_is_scored(sales, pred):
    raw = sales[sales.Datum >= "2015-08-01"].set_index("id").Umsatz
    assert pred.id.is_unique and set(pred.id) == set(raw.index)
    assert np.allclose(pred.set_index("id").Umsatz, raw.reindex(pred.id))


def test_stored_scores_reproduce_from_raw_sales(sales, pred):
    raw = pred.id.map(sales.set_index("id").Umsatz)
    scores = pd.read_csv(ROOT / "3_Model/outputs/cardK07_scores.csv")
    for _, s in scores[(scores.segment == "all rows") & (scores.split == "three years")].iterrows():
        assert ((pred[s.model] - raw).abs() / raw).mean() * 100 == pytest.approx(s.MAPE, abs=1e-6)


def test_forecast_does_not_use_sales_of_the_forecast_year(sales):
    """All models are refitted with nonsense sales in the forecast year; nothing may change."""
    _, train, test = list(R.folds(sales, (2016,)))[0]
    noise = test.assign(Umsatz=np.random.default_rng(1).uniform(1, 5000, len(test)))
    F, A, B = (R.features(x, train.Datum.max()) for x in (train, test, noise))
    pd.testing.assert_frame_equal(A, B)
    z = np.log(train.Umsatz)
    for model in (lambda G: R.smooth(F, train.Umsatz, G)[0], lambda G: R.trees(F, z, G, "extra", 1)):
        assert np.allclose(model(A), model(B))


def test_training_ends_before_forecast_year(sales):
    for year, train, test in R.folds(sales):
        assert train.Datum.max() == pd.Timestamp(f"{year}-07-31")
        assert test.Datum.min() >= pd.Timestamp(f"{year}-08-01") and test.Datum.max() <= pd.Timestamp(f"{year + 1}-07-31")


def test_special_days_match_the_calendar():
    days = {"2017-04-14": "E-2", "2017-04-16": "E+0", "2018-05-21": "E+50", "2018-12-31": "12-31", "2018-10-31": "10-31", "2018-09-12": ""}
    found = R.special(pd.Series(pd.to_datetime(list(days))))
    expected = ["" if v == "E-2" else v for v in days.values()]  # the bakery is closed on Good Friday, so it has no effect
    assert found.tolist() == expected


def test_school_holidays_are_complete_and_ordered():
    h = pd.read_csv(ROOT / "0_DataPreparation/school-holidays-sh.csv", parse_dates=["start", "end"])
    assert (h.end >= h.start).all() and h.start.is_monotonic_increasing
    summer = h[h.name == "summer"]
    assert summer.start.dt.year.tolist() == list(range(2013, 2020))
    assert ((summer.end - summer.start).dt.days + 1).between(40, 42).all()  # six weeks


@pytest.mark.parametrize("name", FILES)
def test_kaggle_files_match_the_template(name):
    path = KAGGLE / "submissions" / f"{name}.csv"
    if not path.exists() or not (KAGGLE / "sample_submission.csv").exists():
        pytest.skip("Kaggle files are local only")
    sub, template = pd.read_csv(path), pd.read_csv(KAGGLE / "sample_submission.csv")
    assert list(sub.columns) == ["id", "Umsatz"] and sub.id.equals(template.id)
    assert sub.Umsatz.between(5, 2000).all()
