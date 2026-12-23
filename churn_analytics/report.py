"""Assemble the high-level KPI summary shown on the dashboard."""

from __future__ import annotations

import pandas as pd

from . import metrics


def build_kpi_summary(df: pd.DataFrame) -> dict:
    """Build the executive KPI summary from a validated churn dataframe.

    Returns a dict of the headline figures: total/churned/retained customers,
    churn and retention rates, high-value churn, balance at risk, and the
    active-vs-inactive churn split.
    """
    metrics._validate_churn_column(df)
    total = len(df)
    if total == 0:
        raise ValueError("cannot build a summary from an empty dataframe")

    churned = int(df[metrics.CHURN_COLUMN].sum())
    summary = {
        "total_customers": total,
        "churned_customers": churned,
        "retained_customers": total - churned,
        "churn_rate": metrics.overall_churn_rate(df),
        "retention_rate": metrics.retention_rate(df),
        "high_value_churn_rate": metrics.high_value_churn_rate(df),
        "balance_at_risk": metrics.balance_at_risk(df),
    }

    if "IsActiveMember" in df.columns:
        summary["active_churn_rate"] = metrics.segment_churn_rate(
            df, "IsActiveMember", 1
        )
        summary["inactive_churn_rate"] = metrics.segment_churn_rate(
            df, "IsActiveMember", 0
        )
    return summary


def geographic_risk_table(df: pd.DataFrame) -> pd.DataFrame:
    """Per-country churn summary with a ``risk_level`` column."""
    table = metrics.churn_summary(df, by="Geography")
    table["risk_level"] = table["churn_rate"].apply(metrics.risk_level)
    return table
