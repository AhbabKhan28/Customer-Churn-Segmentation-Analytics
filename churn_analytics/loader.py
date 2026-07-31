"""Dataset loading and validation for the European Bank churn data."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = [
    "CustomerId",
    "CreditScore",
    "Geography",
    "Gender",
    "Age",
    "Tenure",
    "Balance",
    "NumOfProducts",
    "HasCrCard",
    "IsActiveMember",
    "EstimatedSalary",
    "Exited",
]

DEFAULT_SHEET = "Cleaned Data"


def validate_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Validate the churn dataframe, returning it unchanged on success.

    Raises ``ValueError`` if required columns are missing, the frame is empty,
    or ``Exited`` / ``IsActiveMember`` contain values other than 0/1.
    """
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"dataset is missing required columns: {missing}")
    if len(df) == 0:
        raise ValueError("dataset is empty")

    for binary_col in ("Exited", "IsActiveMember", "HasCrCard"):
        invalid = set(df[binary_col].dropna().unique()) - {0, 1}
        if invalid:
            raise ValueError(
                f"column {binary_col!r} must be binary (0/1); got extra values {sorted(invalid)}"
            )
    return df


def load_dataset(path: str | Path, sheet_name: str = DEFAULT_SHEET) -> pd.DataFrame:
    """Load and validate the churn dataset from a CSV or Excel file.

    ``.csv`` files are read directly; ``.xlsx``/``.xls`` files read the
    ``sheet_name`` worksheet. The result is passed through
    :func:`validate_dataset`.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"dataset not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(path)
    elif suffix in (".xlsx", ".xls"):
        df = pd.read_excel(path, sheet_name=sheet_name)
    else:
        raise ValueError(f"unsupported file type: {suffix!r} (expected .csv or .xlsx)")

    return validate_dataset(df)
