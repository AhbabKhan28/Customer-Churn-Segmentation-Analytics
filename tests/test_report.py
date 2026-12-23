"""Tests for churn_analytics.report."""

from __future__ import annotations

import pytest

from churn_analytics import report


class TestBuildKpiSummary:
    def test_keys_present(self, toy_df):
        summary = report.build_kpi_summary(toy_df)
        expected = {
            "total_customers",
            "churned_customers",
            "retained_customers",
            "churn_rate",
            "retention_rate",
            "high_value_churn_rate",
            "balance_at_risk",
            "active_churn_rate",
            "inactive_churn_rate",
        }
        assert expected <= set(summary)

    def test_counts(self, toy_df):
        summary = report.build_kpi_summary(toy_df)
        assert summary["total_customers"] == 4
        assert summary["churned_customers"] == 2
        assert summary["retained_customers"] == 2
        assert summary["churn_rate"] == 0.5
        assert summary["balance_at_risk"] == 120_000.0

    def test_real_dataset(self, real_dataset):
        summary = report.build_kpi_summary(real_dataset)
        assert summary["total_customers"] == 500
        assert summary["churn_rate"] == pytest.approx(0.204)
        assert summary["churned_customers"] + summary["retained_customers"] == 500

    def test_active_key_omitted_without_column(self, toy_df):
        df = toy_df.drop(columns=["IsActiveMember"])
        summary = report.build_kpi_summary(df)
        assert "active_churn_rate" not in summary

    def test_empty_raises(self, toy_df):
        with pytest.raises(ValueError):
            report.build_kpi_summary(toy_df.iloc[0:0])


class TestGeographicRiskTable:
    def test_has_risk_level_column(self, real_dataset):
        table = report.geographic_risk_table(real_dataset)
        assert "risk_level" in table.columns
        assert set(table["risk_level"]) <= {"HIGH", "MEDIUM", "LOW"}

    def test_germany_is_highest(self, real_dataset):
        table = report.geographic_risk_table(real_dataset)
        assert table.index[0] == "Germany"
