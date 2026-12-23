"""Tests for churn_analytics.metrics."""

from __future__ import annotations

import pandas as pd
import pytest

from churn_analytics import metrics


class TestOverallRates:
    def test_churn_rate_toy(self, toy_df):
        assert metrics.overall_churn_rate(toy_df) == 0.5

    def test_retention_complements_churn(self, toy_df):
        assert metrics.retention_rate(toy_df) == 0.5

    def test_real_dataset_churn_rate(self, real_dataset):
        assert metrics.overall_churn_rate(real_dataset) == pytest.approx(0.204)

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            metrics.overall_churn_rate(pd.DataFrame({"Exited": []}))

    def test_missing_column_raises(self):
        with pytest.raises(KeyError):
            metrics.overall_churn_rate(pd.DataFrame({"x": [1]}))


class TestChurnSummary:
    def test_columns_and_values(self, toy_df):
        summary = metrics.churn_summary(toy_df, by="Geography")
        assert list(summary.columns) == [
            "customers",
            "churned",
            "retained",
            "churn_rate",
        ]
        assert summary.loc["France", "customers"] == 2
        assert summary.loc["France", "churned"] == 1
        assert summary.loc["France", "retained"] == 1
        assert summary.loc["France", "churn_rate"] == 0.5

    def test_sorted_by_churn_rate_desc(self, real_dataset):
        summary = metrics.churn_summary(real_dataset, by="Geography")
        assert summary["churn_rate"].is_monotonic_decreasing
        # Germany is the highest-churn market in the dataset.
        assert summary.index[0] == "Germany"

    def test_missing_group_raises(self, toy_df):
        with pytest.raises(KeyError):
            metrics.churn_summary(toy_df, by="Nope")


class TestSegmentChurnRate:
    def test_value(self, toy_df):
        assert metrics.segment_churn_rate(toy_df, "IsActiveMember", 0) == 0.5
        assert metrics.segment_churn_rate(toy_df, "IsActiveMember", 1) == 0.5

    def test_missing_column_raises(self, toy_df):
        with pytest.raises(KeyError):
            metrics.segment_churn_rate(toy_df, "Nope", 1)

    def test_no_matching_rows_raises(self, toy_df):
        with pytest.raises(ValueError):
            metrics.segment_churn_rate(toy_df, "Geography", "Italy")


class TestHighValueChurnRate:
    def test_top_quartile(self, toy_df):
        # 75th percentile balance = 105k; only the 120k customer exceeds it and
        # that customer churned -> 100%.
        assert metrics.high_value_churn_rate(toy_df) == 1.0

    def test_invalid_quantile_raises(self, toy_df):
        with pytest.raises(ValueError):
            metrics.high_value_churn_rate(toy_df, quantile=1.5)

    def test_missing_column_raises(self, toy_df):
        with pytest.raises(KeyError):
            metrics.high_value_churn_rate(toy_df, balance_column="Nope")

    def test_no_customers_above_threshold_raises(self, toy_df):
        flat = toy_df.copy()
        flat["Balance"] = 1000.0  # all equal -> none strictly above quantile
        with pytest.raises(ValueError, match="above the balance threshold"):
            metrics.high_value_churn_rate(flat)


class TestBalanceAtRisk:
    def test_sum_of_churned_balances(self, toy_df):
        # Churned customers hold 0 and 120k.
        assert metrics.balance_at_risk(toy_df) == 120_000.0

    def test_missing_column_raises(self, toy_df):
        with pytest.raises(KeyError):
            metrics.balance_at_risk(toy_df, balance_column="Nope")


class TestRiskLevel:
    @pytest.mark.parametrize(
        "rate,expected",
        [(0.35, "HIGH"), (0.30, "HIGH"), (0.25, "MEDIUM"), (0.20, "MEDIUM"), (0.10, "LOW")],
    )
    def test_default_thresholds(self, rate, expected):
        assert metrics.risk_level(rate) == expected

    def test_custom_thresholds(self):
        assert metrics.risk_level(0.18, high_threshold=0.2, medium_threshold=0.15) == "MEDIUM"

    def test_out_of_range_raises(self):
        with pytest.raises(ValueError):
            metrics.risk_level(1.5)

    def test_bad_threshold_order_raises(self):
        with pytest.raises(ValueError):
            metrics.risk_level(0.1, high_threshold=0.2, medium_threshold=0.3)


class TestRelativeGap:
    def test_female_vs_male_example(self):
        assert metrics.relative_gap(0.2507, 0.1646) == pytest.approx(0.523, abs=1e-3)

    def test_zero_baseline_raises(self):
        with pytest.raises(ZeroDivisionError):
            metrics.relative_gap(0.2, 0.0)


class TestProfileComparison:
    def test_means_by_status(self, toy_df):
        profile = metrics.profile_comparison(toy_df, ["Balance", "Age"])
        assert set(profile.index) == {"churned", "retained"}
        # Churned balances: 0 and 120k -> mean 60k.
        assert profile.loc["churned", "Balance"] == 60_000.0
        # Retained balances: 40k and 80k -> mean 60k.
        assert profile.loc["retained", "Balance"] == 60_000.0

    def test_missing_metric_raises(self, toy_df):
        with pytest.raises(KeyError):
            metrics.profile_comparison(toy_df, ["Nope"])
