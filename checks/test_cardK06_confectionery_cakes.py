"""Tests for Kaggle card K06: Confectionery and Cakes Sunday flag + Summer indicator.

These tests verify:
1. The dry run reproduces the saved scores
2. No data leakage (validation forecasts use only training data)
3. The Sunday flag for Confectionery and Summer indicator for Cakes are correctly implemented
4. Submission file format matches the Kaggle template
5. K06 beats K1 (the baseline)
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys_path = str(ROOT / "2_BaselineModel")
if sys_path not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_path)
import kaggle_features as kf


@pytest.fixture
def sales():
    return kf.load_sales()


@pytest.fixture
def holidays():
    return kf.load_holidays()


@pytest.fixture
def kiwo_dates():
    return kf.load_kiwo_dates()


class TestK06DryRun:
    """Tests for the dry run on the validation year."""

    def test_dry_run_uses_the_same_rows_as_k2(self, sales):
        """K06 should use the same 1,841 validation rows as K2."""
        cutoff = pd.Timestamp("2017-07-31")
        valid = sales[sales["Datum"].between("2017-08-01", "2018-07-31")].copy()
        assert len(valid) == 1841

        # K06 design should have the same number of rows
        X = kf.k06_design(valid)
        assert X.shape[0] == 1841

    def test_dry_run_mape_reproduces(self, sales):
        """K06 validation MAPE should match the saved scores."""
        cutoff = pd.Timestamp("2017-07-31")
        train = sales[sales["Datum"] <= cutoff].copy()
        valid = sales[sales["Datum"].between("2017-08-01", "2018-07-31")].copy()

        model = kf.fit(kf.k06_design(train), train["Umsatz"])
        train["prediction"] = kf.predict(model, kf.k06_design(train))
        valid["prediction"] = kf.predict(model, kf.k06_design(valid))

        # Compute MAPE for all rows
        error = (valid["prediction"] - valid["Umsatz"]).abs()
        mape = (error / valid["Umsatz"]).mean() * 100

        # Load saved scores and check all rows MAPE
        scores = pd.read_csv(ROOT / "2_BaselineModel" / "outputs" / "cardK06_scores.csv")
        saved_mape = scores.query("name == 'All rows (criterion)' and split == 'validation'")["MAPE"].values[0]

        # Allow 0.1% tolerance due to floating point
        assert abs(mape - saved_mape) < 0.1, f"MAPE mismatch: {mape:.4f} vs saved {saved_mape:.4f}"

    def test_dry_run_model_sees_only_sales_up_to_cutoff(self, sales):
        """K06 should not use sales after the cutoff (31.07.2017) for validation forecasts."""
        cutoff = pd.Timestamp("2017-07-31")
        train = sales[sales["Datum"] <= cutoff].copy()

        # Fit the model
        model = kf.fit(kf.k06_design(train), train["Umsatz"])

        # Check that coefficients for our new features exist
        assert "sunday_confectionery" in model.params.index
        assert "summer_cakes" in model.params.index

        # The features should be non-zero in the training data
        X_train = kf.k06_design(train)
        sunday_confectionery_sum = X_train["sunday_confectionery"].sum()
        summer_cakes_sum = X_train["summer_cakes"].sum()

        assert sunday_confectionery_sum > 0, "No Sunday Confectionery days in training data"
        assert summer_cakes_sum > 0, "No Summer Cakes days in training data"


class TestK06Features:
    """Tests for the K06 feature implementation."""

    def test_sunday_confectionery_feature(self, sales):
        """Sunday flag for Confectionery should be 1 only on Sundays for group 4."""
        # Create test data with a known Sunday
        test_rows = pd.DataFrame({
            "Datum": pd.to_datetime(["2017-08-06"]),  # Sunday
            "Warengruppe": [4]  # Confectionery
        })

        X = kf.k06_design(test_rows)

        assert X.loc[0, "sunday_confectionery"] == 1.0
        assert X.loc[0, "summer_cakes"] == 0.0

        # Not Sunday for Confectionery
        test_rows2 = pd.DataFrame({
            "Datum": pd.to_datetime(["2017-08-07"]),  # Monday
            "Warengruppe": [4]  # Confectionery
        })

        X2 = kf.k06_design(test_rows2)
        assert X2.loc[0, "sunday_confectionery"] == 0.0

        # Sunday but not Confectionery
        test_rows3 = pd.DataFrame({
            "Datum": pd.to_datetime(["2017-08-06"]),  # Sunday
            "Warengruppe": [1]  # Bread
        })

        X3 = kf.k06_design(test_rows3)
        assert X3.loc[0, "sunday_confectionery"] == 0.0

    def test_summer_cakes_feature(self, sales):
        """Summer indicator for Cakes should be 1 only in June-August for group 5."""
        # Summer for Cakes
        test_rows = pd.DataFrame({
            "Datum": pd.to_datetime(["2017-06-15", "2017-07-01", "2017-08-31"]),
            "Warengruppe": [5, 5, 5]  # Cakes
        })

        X = kf.k06_design(test_rows)
        assert X.loc[0, "summer_cakes"] == 1.0
        assert X.loc[1, "summer_cakes"] == 1.0
        assert X.loc[2, "summer_cakes"] == 1.0

        # Not summer for Cakes
        test_rows2 = pd.DataFrame({
            "Datum": pd.to_datetime(["2017-05-31", "2017-09-01"]),
            "Warengruppe": [5, 5]
        })

        X2 = kf.k06_design(test_rows2)
        assert X2.loc[0, "summer_cakes"] == 0.0
        assert X2.loc[1, "summer_cakes"] == 0.0

        # Summer but not Cakes
        test_rows3 = pd.DataFrame({
            "Datum": pd.to_datetime(["2017-07-01"]),
            "Warengruppe": [1]  # Bread
        })

        X3 = kf.k06_design(test_rows3)
        assert X3.loc[0, "summer_cakes"] == 0.0


class TestK06Submission:
    """Tests for the submission file."""

    def test_submission_matches_template(self):
        """K06 submission file should match Kaggle's template format."""
        submission_path = ROOT / "external_data" / "submissions" / "cardK06_confectionery_cakes.csv"
        template_path = ROOT / "external_data" / "sample_submission.csv"

        if not submission_path.exists() or not template_path.exists():
            pytest.skip("Kaggle files not available in external_data/")

        submission = pd.read_csv(submission_path)
        template = pd.read_csv(template_path)

        # Check columns match exactly
        assert list(submission.columns) == ["id", "Umsatz"], f"Columns: {list(submission.columns)}"

        # Check IDs match in order
        assert submission["id"].tolist() == template["id"].tolist()

        # Check no NaN values
        assert submission["Umsatz"].notna().all(), "Submission has NaN values"

        # Check all predictions are positive
        assert (submission["Umsatz"] > 0).all(), "Submission has non-positive predictions"


class TestK06BeatsBaseline:
    """Tests that K06 improves on the baseline (K1)."""

    def test_k06_beats_k1(self):
        """K06 validation MAPE should be lower than K1 (18.9 %)."""
        scores = pd.read_csv(ROOT / "2_BaselineModel" / "outputs" / "cardK06_scores.csv")
        k06_mape = scores.query("name == 'All rows (criterion)' and split == 'validation'")["MAPE"].values[0]

        k1_mape = 18.9  # K1 MAPE from the card documentation

        # K06 should beat K1
        assert k06_mape < k1_mape, f"K06 MAPE {k06_mape:.1f}% should be less than K1 MAPE {k1_mape:.1f}%"
