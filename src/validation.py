"""Validation checks before empirical modelling."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.data_cleaning import EXCESS_COLUMNS, FACTOR_COLUMNS, PORTFOLIO_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _record(report: list[str], passed: bool, message: str) -> None:
    status = "PASS" if passed else "FAIL"
    report.append(f"{status}: {message}")


def validate_clean_data(root: Path = PROJECT_ROOT) -> Path:
    """Validate the cleaned monthly dataset and stop if any check fails."""

    path = root / "data" / "processed" / "clean_monthly_data.csv"
    report_path = root / "results" / "logs" / "validation_report.txt"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report: list[str] = ["Validation report"]
    failures: list[str] = []

    exists = path.exists()
    _record(report, exists, f"Dataset exists at {path}")
    if not exists:
        report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
        raise FileNotFoundError(f"Clean dataset not found: {path}")

    data = pd.read_csv(path, parse_dates=["date"])
    required_columns = ["date"] + FACTOR_COLUMNS + PORTFOLIO_COLUMNS + EXCESS_COLUMNS

    for column in required_columns:
        passed = column in data.columns
        _record(report, passed, f"Required column present: {column}")
        if not passed:
            failures.append(f"Missing required column: {column}")

    portfolio_count = len([column for column in data.columns if column in PORTFOLIO_COLUMNS])
    passed = portfolio_count >= 25
    _record(report, passed, f"At least 25 portfolio return columns exist ({portfolio_count})")
    if not passed:
        failures.append("Fewer than 25 portfolio return columns found.")

    fully_missing = [column for column in data.columns if data[column].isna().all()]
    passed = not fully_missing
    _record(report, passed, f"No fully missing columns ({fully_missing if fully_missing else 'none'})")
    if not passed:
        failures.append(f"Fully missing columns: {fully_missing}")

    date_valid = pd.api.types.is_datetime64_any_dtype(data["date"]) and data["date"].notna().all()
    _record(report, date_valid, "Date column is valid and non-missing")
    if not date_valid:
        failures.append("Date column is invalid or contains missing values.")

    duplicate_months = int(data["date"].duplicated().sum())
    passed = duplicate_months == 0
    _record(report, passed, f"No duplicated months ({duplicate_months})")
    if not passed:
        failures.append("Duplicated monthly dates found.")

    numeric_columns = [column for column in data.columns if column != "date"]
    non_numeric = [column for column in numeric_columns if not pd.api.types.is_numeric_dtype(data[column])]
    passed = not non_numeric
    _record(report, passed, f"All non-date columns numeric ({non_numeric if non_numeric else 'yes'})")
    if not passed:
        failures.append(f"Non-numeric columns found: {non_numeric}")

    scale_columns = FACTOR_COLUMNS + PORTFOLIO_COLUMNS
    abs_q95 = float(data[scale_columns].abs().quantile(0.95).max())
    passed = abs_q95 < 1.0
    _record(report, passed, f"Returns appear to be decimal scale; max 95th percentile abs = {abs_q95:.4f}")
    if not passed:
        failures.append("Returns may still be in percentage scale.")

    excess_ok = True
    for portfolio_column in PORTFOLIO_COLUMNS:
        excess_column = f"EXCESS_{portfolio_column}"
        if excess_column not in data.columns:
            excess_ok = False
            continue
        expected = data[portfolio_column] - data["RF"]
        observed = data[excess_column]
        if not np.allclose(expected, observed, equal_nan=True, atol=1e-12):
            excess_ok = False
            break
    _record(report, excess_ok, "Excess returns equal portfolio returns minus RF")
    if not excess_ok:
        failures.append("Excess returns are not computed correctly.")

    report.extend(
        [
            "",
            f"Number of observations: {len(data)}",
            f"Start date: {data['date'].min().date()}",
            f"End date: {data['date'].max().date()}",
        ]
    )

    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Saved validation report: {report_path}")

    if failures:
        raise RuntimeError("Validation failed:\n" + "\n".join(failures))
    return report_path


if __name__ == "__main__":
    validate_clean_data()

