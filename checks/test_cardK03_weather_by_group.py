"""Checks for Kaggle card K3: K2 plus the weather of the day before, per product group.

Notebook: 2_BaselineModel/cardK03_weather_by_group.ipynb (shared code: 2_BaselineModel/kaggle_features.py).
It writes outputs/cardK03_predictions.csv, outputs/cardK03_scores.csv and
external_data/submissions/cardK03_weather_by_group.csv (local only).

Sources of truth: the raw sales file, the raw course weather file wetter.csv (for days that were
not filled), the K1/K2 dry-run rows and sample_submission.csv. The imputed weather file itself is
checked in test_weather_features_imputed.py. Run with: uv run pytest checks
"""

import sys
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
    return pd.read_csv(OUT / "cardK03_predictions.csv", parse_dates=["Datum"])


def k3_design(rows, hol, kiwo, weather):
    wb, pooled = kf.weather_features(rows, weather)
    return kf.design(rows, pd.concat([kf.calendar_features(rows, hol, kiwo), wb], axis=1), pooled)


def test_dry_run_uses_the_same_rows_as_k1_and_k2(predictions, raw):
    for card in ("K01", "K02"):
        assert predictions["id"].tolist() == pd.read_csv(OUT / f"card{card}_predictions.csv")["id"].tolist()
    truth = raw.set_index("id").loc[predictions["id"], "Umsatz"].to_numpy()
    assert np.allclose(predictions["Umsatz"], truth)
    assert np.isfinite(predictions["prediction"]).all() and (predictions["prediction"] > 0).all()


def test_dry_run_mape_reproduces(predictions):
    scores = pd.read_csv(OUT / "cardK03_scores.csv")
    row = scores[(scores["split"] == "validation") & (scores["segment"] == "all rows")]
    error = (predictions["prediction"] - predictions["Umsatz"]).abs() / predictions["Umsatz"]
    assert row["n"].iloc[0] == len(predictions)
    assert np.isclose(row["MAPE"].iloc[0], error.mean() * 100)


def test_dry_run_model_sees_only_sales_up_to_cutoff(predictions, raw):
    noisy = raw.copy()
    later = noisy["Datum"] > "2017-07-31"
    noisy.loc[later, "Umsatz"] = np.random.default_rng(0).uniform(1, 1000, later.sum())
    train = noisy[~later]
    hol, kiwo, weather = kf.load_holidays(), kf.load_kiwo_dates(), kf.load_weather()
    model = kf.fit(k3_design(train, hol, kiwo, weather), train["Umsatz"])
    valid = raw.set_index("id").loc[predictions["id"]].reset_index()
    again = kf.predict(model, k3_design(valid, hol, kiwo, weather))
    assert np.allclose(again.to_numpy(), predictions["prediction"].to_numpy())


def test_weather_is_the_raw_value_of_the_day_before(raw):
    """For forecast dates whose weather was measured (not filled), the temperature class and the
    rain flag in the model equal what the raw wetter.csv says for the day before."""
    wetter = pd.read_csv(URL + "wetter.csv", parse_dates=["Datum"]).set_index("Datum")
    weather = kf.load_weather()
    rows = raw.drop_duplicates("Datum").sample(300, random_state=1)
    by_group, _ = kf.weather_features(rows, weather)
    flags = weather.reindex(rows["Datum"])
    compared = 0
    for (idx, r), imputed in zip(rows.iterrows(), flags["temp_imputed"].to_numpy()):
        day_before = r["Datum"] - pd.Timedelta(days=1)
        if imputed or day_before not in wetter.index:
            continue
        t = wetter.loc[day_before, "Temperatur"]
        assert by_group.loc[idx, "temp_bin_hot"] == float(t >= 25)
        assert by_group.loc[idx, "temp_bin_cold"] == float(t < 5)
        compared += 1
    assert compared > 250


def test_filled_test_dates_equal_the_gaps_of_the_raw_weather_file():
    if not (EXT / "test.csv").exists():
        pytest.skip("Kaggle files not downloaded into external_data/")
    wetter = pd.read_csv(URL + "wetter.csv", parse_dates=["Datum"])
    test_dates = pd.read_csv(EXT / "test.csv", parse_dates=["Datum"])["Datum"].unique()
    gaps = [d for d in test_dates if d - pd.Timedelta(days=1) not in set(wetter["Datum"])]
    weather = kf.load_weather().reindex(test_dates)
    assert int(weather["temp_imputed"].sum()) == len(gaps) == 13
    assert weather[kf.WEATHER_BY_GROUP].notna().all().all()


@pytest.mark.skipif(not (EXT / "test.csv").exists(), reason="Kaggle files not downloaded into external_data/")
def test_submission_matches_template():
    template = pd.read_csv(EXT / "sample_submission.csv")
    sub = pd.read_csv(EXT / "submissions" / "cardK03_weather_by_group.csv")
    assert list(sub.columns) == list(template.columns) == ["id", "Umsatz"]
    assert sub["id"].tolist() == template["id"].tolist()
    assert np.isfinite(sub["Umsatz"]).all() and (sub["Umsatz"] > 0).all()
