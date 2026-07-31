"""Core churn metrics.

Pure functions that compute the figures shown on the churn analytics
dashboard: overall churn/retention, per-segment breakdowns, high-value churn,
balance-at-risk, risk classification and churned-vs-retained profiles.

All functions treat the ``Exited`` column as a binary churn flag (1 = churned).
"""

from __future__ import annotations

import pandas as pd

CHURN_COLUMN = "Exited"


def _validate_churn_column(df: pd.DataFrame) -> None:
    if CHURN_COLUMN not in df.columns:
        raise KeyError(f"dataframe is missing the {CHURN_COLUMN!r} column")


def overall_churn_rate(df: pd.DataFrame) -> float:
    """Fraction of customers that churned (0.0-1.0)."""
    _validate_churn_column(df)
    if len(df) == 0:
        raise ValueError("cannot compute churn rate on an empty dataframe")
    return float(df[CHURN_COLUMN].mean())


def retention_rate(df: pd.DataFrame) -> float:
    """Fraction of customers retained (``1 - overall_churn_rate``)."""
    return 1.0 - overall_churn_rate(df)


def churn_summary(df: pd.DataFrame, by: str) -> pd.DataFrame:
    """Per-group churn breakdown.

    Returns a frame indexed by the distinct values of ``by`` with columns
    ``customers``, ``churned``, ``retained`` and ``churn_rate``, sorted by
    ``churn_rate`` descending.
    """
    _validate_churn_column(df)
    if by not in df.columns:
        raise KeyError(f"grouping column {by!r} not found")

    grouped = df.groupby(by)[CHURN_COLUMN]
    summary = pd.DataFrame(
        {
            "customers": grouped.size(),
            "churned": grouped.sum(),
        }
    )
    summary["retained"] = summary["customers"] - summary["churned"]
    summary["churn_rate"] = summary["churned"] / summary["customers"]
    return summary.sort_values("churn_rate", ascending=False)


def segment_churn_rate(df: pd.DataFrame, column: str, value: object) -> float:
    """Churn rate for the subset where ``df[column] == value``."""
    _validate_churn_column(df)
    if column not in df.columns:
        raise KeyError(f"column {column!r} not found")
    subset = df[df[column] == value]
    if len(subset) == 0:
        raise ValueError(f"no rows where {column} == {value!r}")
    return float(subset[CHURN_COLUMN].mean())


def high_value_churn_rate(
    df: pd.DataFrame, quantile: float = 0.75, balance_column: str = "Balance"
) -> float:
    """Churn rate among high-value customers (balance above ``quantile``)."""
    _validate_churn_column(df)
    if balance_column not in df.columns:
        raise KeyError(f"column {balance_column!r} not found")
    if not 0.0 < quantile < 1.0:
        raise ValueError(f"quantile must be in (0, 1), got {quantile!r}")
    threshold = df[balance_column].quantile(quantile)
    high_value = df[df[balance_column] > threshold]
    if len(high_value) == 0:
        raise ValueError("no customers above the balance threshold")
    return float(high_value[CHURN_COLUMN].mean())


def balance_at_risk(df: pd.DataFrame, balance_column: str = "Balance") -> float:
    """Total balance held by churned customers."""
    _validate_churn_column(df)
    if balance_column not in df.columns:
        raise KeyError(f"column {balance_column!r} not found")
    return float(df.loc[df[CHURN_COLUMN] == 1, balance_column].sum())


def risk_level(
    rate: float, high_threshold: float = 0.30, medium_threshold: float = 0.20
) -> str:
    """Classify a churn rate as ``"HIGH"``, ``"MEDIUM"`` or ``"LOW"``."""
    if not 0.0 <= rate <= 1.0:
        raise ValueError(f"rate must be in [0, 1], got {rate!r}")
    if medium_threshold > high_threshold:
        raise ValueError("medium_threshold cannot exceed high_threshold")
    if rate >= high_threshold:
        return "HIGH"
    if rate >= medium_threshold:
        return "MEDIUM"
    return "LOW"


def relative_gap(rate_a: float, rate_b: float) -> float:
    """Relative gap of ``rate_a`` over ``rate_b`` (e.g. 0.25 vs 0.16 -> ~0.52)."""
    if rate_b == 0:
        raise ZeroDivisionError("baseline rate_b must be non-zero")
    return (rate_a - rate_b) / rate_b


def profile_comparison(df: pd.DataFrame, metrics: list[str]) -> pd.DataFrame:
    """Mean of ``metrics`` grouped by churn status.

    Returns a frame indexed by ``"retained"``/``"churned"`` with one column per
    requested metric.
    """
    _validate_churn_column(df)
    missing = [m for m in metrics if m not in df.columns]
    if missing:
        raise KeyError(f"metric columns not found: {missing}")
    means = df.groupby(CHURN_COLUMN)[metrics].mean()
    means.index = means.index.map({0: "retained", 1: "churned"})
    return means
