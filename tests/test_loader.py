"""Tests for churn_analytics.loader."""

from __future__ import annotations

import pandas as pd
import pytest

from churn_analytics import loader


class TestValidateDataset:
    def test_valid_passes(self, toy_df):
        assert loader.validate_dataset(toy_df) is toy_df

    def test_missing_columns_raises(self):
        with pytest.raises(ValueError, match="missing required columns"):
            loader.validate_dataset(pd.DataFrame({"CustomerId": [1]}))

    def test_empty_raises(self, toy_df):
        empty = toy_df.iloc[0:0]
        with pytest.raises(ValueError, match="empty"):
            loader.validate_dataset(empty)

    def test_non_binary_exited_raises(self, toy_df):
        bad = toy_df.copy()
        bad.loc[0, "Exited"] = 2
        with pytest.raises(ValueError, match="binary"):
            loader.validate_dataset(bad)


class TestLoadDataset:
    def test_load_bundled_csv(self, real_dataset):
        assert len(real_dataset) == 500
        for col in loader.REQUIRED_COLUMNS:
            assert col in real_dataset.columns

    def test_load_csv_roundtrip(self, toy_df, tmp_path):
        path = tmp_path / "data.csv"
        toy_df.to_csv(path, index=False)
        loaded = loader.load_dataset(path)
        assert len(loaded) == len(toy_df)

    def test_load_xlsx_roundtrip(self, toy_df, tmp_path):
        path = tmp_path / "data.xlsx"
        toy_df.to_excel(path, sheet_name="Cleaned Data", index=False)
        loaded = loader.load_dataset(path)
        assert len(loaded) == len(toy_df)

    def test_missing_file_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            loader.load_dataset(tmp_path / "nope.csv")

    def test_unsupported_extension_raises(self, tmp_path):
        path = tmp_path / "data.txt"
        path.write_text("nope")
        with pytest.raises(ValueError, match="unsupported file type"):
            loader.load_dataset(path)
