"""Tests for churn_analytics.segmentation."""

from __future__ import annotations

import pytest

from churn_analytics import segmentation as seg


class TestClassifyAgeGroup:
    @pytest.mark.parametrize(
        "age,expected",
        [
            (0, "<30"),
            (18, "<30"),
            (30, "<30"),
            (31, "30-45"),
            (45, "30-45"),
            (46, "46-60"),
            (60, "46-60"),
            (61, "60+"),
            (80, "60+"),
        ],
    )
    def test_boundaries(self, age, expected):
        assert seg.classify_age_group(age) == expected

    def test_negative_raises(self):
        with pytest.raises(ValueError):
            seg.classify_age_group(-1)


class TestClassifyCreditBand:
    @pytest.mark.parametrize(
        "score,expected",
        [
            (300, "Low"),
            (580, "Low"),
            (581, "Medium"),
            (670, "Medium"),
            (671, "High"),
            (850, "High"),
        ],
    )
    def test_boundaries(self, score, expected):
        assert seg.classify_credit_band(score) == expected

    def test_negative_raises(self):
        with pytest.raises(ValueError):
            seg.classify_credit_band(-5)


class TestClassifyBalanceSegment:
    @pytest.mark.parametrize(
        "balance,expected",
        [
            (0, "Zero"),
            (0.01, "Low"),
            (50_000, "Low"),
            (50_000.01, "High"),
            (200_000, "High"),
        ],
    )
    def test_boundaries(self, balance, expected):
        assert seg.classify_balance_segment(balance) == expected

    def test_negative_raises(self):
        with pytest.raises(ValueError):
            seg.classify_balance_segment(-0.01)


class TestClassifyTenureGroup:
    @pytest.mark.parametrize(
        "tenure,expected",
        [
            (0, "New"),
            (2, "New"),
            (3, "Mid"),
            (6, "Mid"),
            (7, "Long"),
            (10, "Long"),
        ],
    )
    def test_boundaries(self, tenure, expected):
        assert seg.classify_tenure_group(tenure) == expected

    def test_negative_raises(self):
        with pytest.raises(ValueError):
            seg.classify_tenure_group(-1)


class TestAddSegmentColumns:
    def test_adds_expected_columns(self, toy_df):
        out = seg.add_segment_columns(toy_df)
        for col in ("AgeGroup", "CreditBand", "BalanceSegment", "TenureGroup"):
            assert col in out.columns

    def test_does_not_mutate_input(self, toy_df):
        before = toy_df.copy()
        seg.add_segment_columns(toy_df)
        # BalanceSegment is a new column; original frame must be unchanged.
        assert "BalanceSegment" not in toy_df.columns
        assert toy_df.equals(before)

    def test_values_match_classifiers(self, toy_df):
        out = seg.add_segment_columns(toy_df)
        assert out["AgeGroup"].tolist() == ["<30", "30-45", "46-60", "60+"]
        assert out["TenureGroup"].tolist() == ["New", "Mid", "Long", "New"]
        assert out["BalanceSegment"].tolist() == ["Zero", "Low", "High", "High"]

    def test_missing_columns_raises(self):
        import pandas as pd

        with pytest.raises(KeyError):
            seg.add_segment_columns(pd.DataFrame({"Age": [30]}))

    def test_recomputed_matches_source_dataset(self, real_dataset):
        """Recomputed segments must equal the dataset's precomputed columns."""
        out = seg.add_segment_columns(real_dataset)
        assert (out["AgeGroup"] == real_dataset["AgeGroup"]).all()
        assert (out["CreditBand"] == real_dataset["CreditBand"]).all()
        assert (out["TenureGroup"] == real_dataset["TenureGroup"]).all()
