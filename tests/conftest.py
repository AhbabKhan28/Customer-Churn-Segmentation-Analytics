"""Shared pytest fixtures for the churn analytics test suite."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "cleaned_customers.csv"


@pytest.fixture(scope="session")
def real_dataset() -> pd.DataFrame:
    """The bundled 500-row cleaned customer dataset."""
    return pd.read_csv(DATA_PATH)


@pytest.fixture
def toy_df() -> pd.DataFrame:
    """A tiny, hand-verifiable churn dataframe.

    4 customers, 2 churned -> 50% churn. France 1/2 churn, Germany 1/2 churn.
    """
    return pd.DataFrame(
        {
            "CustomerId": [1, 2, 3, 4],
            "CreditScore": [500, 600, 700, 720],
            "Geography": ["France", "France", "Germany", "Germany"],
            "Gender": ["Female", "Male", "Female", "Male"],
            "Age": [25, 40, 50, 65],
            "Tenure": [1, 4, 8, 2],
            "Balance": [0.0, 40_000.0, 80_000.0, 120_000.0],
            "NumOfProducts": [1, 2, 3, 4],
            "HasCrCard": [1, 0, 1, 1],
            "IsActiveMember": [1, 0, 1, 0],
            "EstimatedSalary": [50_000.0, 60_000.0, 70_000.0, 80_000.0],
            "Exited": [1, 0, 0, 1],
        }
    )
