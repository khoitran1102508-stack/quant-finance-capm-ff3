from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CLEAN_DATA = ROOT / "data" / "processed" / "clean_monthly_data.csv"


def test_cleaned_dataset_exists_after_cleaning():
    assert CLEAN_DATA.exists()


def test_required_columns_exist():
    data = pd.read_csv(CLEAN_DATA, nrows=5)
    required = {"date", "Mkt-RF", "SMB", "HML", "RF", "S1_BM1", "S5_BM5", "EXCESS_S1_BM1"}
    assert required.issubset(set(data.columns))


def test_date_column_is_valid():
    data = pd.read_csv(CLEAN_DATA, parse_dates=["date"])
    assert data["date"].notna().all()
    assert data["date"].is_monotonic_increasing


def test_returns_appear_decimal_not_percentages():
    data = pd.read_csv(CLEAN_DATA)
    columns = ["Mkt-RF", "SMB", "HML", "RF", "S1_BM1", "S5_BM5"]
    assert data[columns].abs().quantile(0.95).max() < 1.0

