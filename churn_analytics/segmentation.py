"""Customer segmentation logic.

Encapsulates the bucketing rules used throughout the European Bank churn
analysis: age groups, credit-score bands, balance segments and tenure groups.
The boundaries mirror those baked into the source dataset's precomputed
``AgeGroup``, ``CreditBand`` and ``TenureGroup`` columns.
"""

from __future__ import annotations

import pandas as pd

# Ordered category labels (used for consistent, categorical ordering).
AGE_GROUPS = ["<30", "30-45", "46-60", "60+"]
CREDIT_BANDS = ["Low", "Medium", "High"]
BALANCE_SEGMENTS = ["Zero", "Low", "High"]
TENURE_GROUPS = ["New", "Mid", "Long"]


def classify_age_group(age: float) -> str:
    """Bucket a customer age into one of :data:`AGE_GROUPS`.

    Boundaries: ``<=30`` -> ``"<30"``, ``31-45`` -> ``"30-45"``,
    ``46-60`` -> ``"46-60"``, ``>60`` -> ``"60+"``.
    """
    if age < 0:
        raise ValueError(f"age must be non-negative, got {age!r}")
    if age <= 30:
        return "<30"
    if age <= 45:
        return "30-45"
    if age <= 60:
        return "46-60"
    return "60+"


def classify_credit_band(score: float) -> str:
    """Bucket a credit score into one of :data:`CREDIT_BANDS`.

    Boundaries: ``<=580`` -> ``"Low"``, ``581-670`` -> ``"Medium"``,
    ``>670`` -> ``"High"``.
    """
    if score < 0:
        raise ValueError(f"credit score must be non-negative, got {score!r}")
    if score <= 580:
        return "Low"
    if score <= 670:
        return "Medium"
    return "High"


def classify_balance_segment(balance: float) -> str:
    """Bucket an account balance into one of :data:`BALANCE_SEGMENTS`.

    Boundaries: ``0`` -> ``"Zero"``, ``0 < balance <= 50000`` -> ``"Low"``,
    ``> 50000`` -> ``"High"``.
    """
    if balance < 0:
        raise ValueError(f"balance must be non-negative, got {balance!r}")
    if balance == 0:
        return "Zero"
    if balance <= 50_000:
        return "Low"
    return "High"


def classify_tenure_group(tenure: float) -> str:
    """Bucket a tenure (years) into one of :data:`TENURE_GROUPS`.

    Boundaries: ``0-2`` -> ``"New"``, ``3-6`` -> ``"Mid"``, ``>=7`` -> ``"Long"``.
    """
    if tenure < 0:
        raise ValueError(f"tenure must be non-negative, got {tenure!r}")
    if tenure <= 2:
        return "New"
    if tenure <= 6:
        return "Mid"
    return "Long"


def add_segment_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of ``df`` with recomputed segment columns.

    Adds/overwrites ``AgeGroup``, ``CreditBand``, ``BalanceSegment`` and
    ``TenureGroup`` based on ``Age``, ``CreditScore``, ``Balance`` and
    ``Tenure``. The original frame is not mutated.
    """
    required = {"Age", "CreditScore", "Balance", "Tenure"}
    missing = required - set(df.columns)
    if missing:
        raise KeyError(f"missing columns required for segmentation: {sorted(missing)}")

    out = df.copy()
    out["AgeGroup"] = out["Age"].apply(classify_age_group)
    out["CreditBand"] = out["CreditScore"].apply(classify_credit_band)
    out["BalanceSegment"] = out["Balance"].apply(classify_balance_segment)
    out["TenureGroup"] = out["Tenure"].apply(classify_tenure_group)
    return out
