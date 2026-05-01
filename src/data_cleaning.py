"""Parse and clean Kenneth French factor and portfolio data."""

from __future__ import annotations

import csv
import io
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FACTOR_COLUMNS = ["Mkt-RF", "SMB", "HML", "RF"]
PORTFOLIO_COLUMNS = [f"S{size}_BM{bm}" for size in range(1, 6) for bm in range(1, 6)]
EXCESS_COLUMNS = [f"EXCESS_{column}" for column in PORTFOLIO_COLUMNS]


def read_zip_text(path: Path) -> str:
    """Read the first file in a Kenneth French ZIP archive as text."""

    if not path.exists():
        raise FileNotFoundError(f"Raw data file not found: {path}")
    with zipfile.ZipFile(io.BytesIO(path.read_bytes())) as archive:
        names = [name for name in archive.namelist() if not name.endswith("/")]
        if not names:
            raise RuntimeError(f"No files found inside ZIP archive: {path}")
        raw = archive.read(names[0])
    for encoding in ("utf-8", "latin-1"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", errors="replace")


def parse_csv_line(line: str) -> list[str]:
    """Parse one CSV line using the standard csv module."""

    return [cell.strip() for cell in next(csv.reader([line]))]


def extract_monthly_section(text: str, header_predicate) -> pd.DataFrame:
    """Extract the first monthly table from a Kenneth French text file."""

    lines = text.splitlines()
    header_index: int | None = None
    header_cells: list[str] | None = None
    for index, line in enumerate(lines):
        cells = parse_csv_line(line)
        if header_predicate(cells):
            header_index = index
            header_cells = cells
            break

    if header_index is None or header_cells is None:
        raise RuntimeError("Could not locate monthly table header in raw data file.")

    column_names = ["date"] + [cell for cell in header_cells[1:] if cell]
    rows: list[list[str]] = []
    for line in lines[header_index + 1 :]:
        cells = parse_csv_line(line)
        if not cells or not cells[0]:
            if rows:
                break
            continue
        first_cell = cells[0].strip()
        if re.fullmatch(r"\d{6}", first_cell):
            padded = cells + [""] * (len(column_names) - len(cells))
            rows.append([first_cell] + padded[1 : len(column_names)])
        elif rows:
            break

    if not rows:
        raise RuntimeError("Monthly table header was found, but no monthly rows were parsed.")
    return pd.DataFrame(rows, columns=column_names)


def convert_percent_returns_to_decimals(df: pd.DataFrame, value_columns: list[str]) -> pd.DataFrame:
    """Convert Kenneth French percentage returns to decimal returns."""

    output = df.copy()
    output["date"] = pd.to_datetime(output["date"], format="%Y%m", errors="raise")
    for column in value_columns:
        output[column] = pd.to_numeric(output[column], errors="coerce")
        output.loc[output[column] <= -99, column] = np.nan
        output[column] = output[column] / 100.0
    return output


def clean_factor_data(root: Path = PROJECT_ROOT) -> pd.DataFrame:
    """Clean the Fama/French 3 Factors monthly file."""

    path = root / "data" / "raw" / "F-F_Research_Data_Factors_CSV.zip"
    text = read_zip_text(path)
    raw = extract_monthly_section(
        text,
        lambda cells: len(cells) >= 5 and {"Mkt-RF", "SMB", "HML", "RF"}.issubset(set(cells)),
    )
    missing = [column for column in FACTOR_COLUMNS if column not in raw.columns]
    if missing:
        raise RuntimeError(f"Factor data are missing required columns: {missing}")
    factors = convert_percent_returns_to_decimals(raw[["date"] + FACTOR_COLUMNS], FACTOR_COLUMNS)
    factors = factors.sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True)
    return factors


def clean_portfolio_data(root: Path = PROJECT_ROOT) -> pd.DataFrame:
    """Clean the 25 size and book-to-market portfolio monthly file."""

    path = root / "data" / "raw" / "25_Portfolios_5x5_CSV.zip"
    text = read_zip_text(path)
    raw = extract_monthly_section(
        text,
        lambda cells: len([cell for cell in cells[1:] if cell]) >= 25
        and any("LoBM" in cell or "HiBM" in cell for cell in cells),
    )
    original_portfolio_columns = [column for column in raw.columns if column != "date"][:25]
    if len(original_portfolio_columns) != 25:
        raise RuntimeError(
            f"Expected 25 portfolio columns, found {len(original_portfolio_columns)}."
        )
    portfolio_data = raw[["date"] + original_portfolio_columns].copy()
    portfolio_data = portfolio_data.rename(
        columns=dict(zip(original_portfolio_columns, PORTFOLIO_COLUMNS, strict=True))
    )
    portfolio_data = convert_percent_returns_to_decimals(portfolio_data, PORTFOLIO_COLUMNS)
    portfolio_data = (
        portfolio_data.sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True)
    )
    return portfolio_data


def build_clean_monthly_data(
    factors: pd.DataFrame,
    portfolios: pd.DataFrame,
) -> pd.DataFrame:
    """Merge factor and portfolio returns and compute excess returns."""

    clean = portfolios.merge(factors, on="date", how="inner", validate="one_to_one")
    for portfolio_column in PORTFOLIO_COLUMNS:
        clean[f"EXCESS_{portfolio_column}"] = clean[portfolio_column] - clean["RF"]
    ordered_columns = ["date"] + FACTOR_COLUMNS + PORTFOLIO_COLUMNS + EXCESS_COLUMNS
    return clean[ordered_columns].sort_values("date").reset_index(drop=True)


def write_cleaning_summary(
    factors: pd.DataFrame,
    portfolios: pd.DataFrame,
    clean: pd.DataFrame,
    root: Path = PROJECT_ROOT,
) -> Path:
    """Write a concise cleaning summary and data quality checks."""

    log_path = root / "results" / "logs" / "cleaning_summary.txt"
    numeric_columns = [column for column in clean.columns if column != "date"]
    summary_lines = [
        "Cleaning summary",
        f"Factor observations: {len(factors)}",
        f"Portfolio observations: {len(portfolios)}",
        f"Merged observations: {len(clean)}",
        f"Date range: {clean['date'].min().date()} to {clean['date'].max().date()}",
        f"Number of portfolio return columns: {len(PORTFOLIO_COLUMNS)}",
        f"Number of excess return columns: {len(EXCESS_COLUMNS)}",
        f"Missing values in merged dataset: {int(clean.isna().sum().sum())}",
        f"Duplicated months in merged dataset: {int(clean['date'].duplicated().sum())}",
        f"All non-date columns numeric: {all(pd.api.types.is_numeric_dtype(clean[col]) for col in numeric_columns)}",
        "",
        "Missing values by column:",
    ]
    missing = clean.isna().sum()
    missing = missing[missing > 0]
    if missing.empty:
        summary_lines.append("None")
    else:
        for column, count in missing.items():
            summary_lines.append(f"{column}: {int(count)}")
    log_path.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    return log_path


def clean_all(root: Path = PROJECT_ROOT) -> dict[str, Path]:
    """Run the full cleaning step and save processed CSV files."""

    (root / "data" / "processed").mkdir(parents=True, exist_ok=True)
    (root / "results" / "logs").mkdir(parents=True, exist_ok=True)

    factors = clean_factor_data(root)
    portfolios = clean_portfolio_data(root)
    clean = build_clean_monthly_data(factors, portfolios)

    factor_path = root / "data" / "processed" / "factors_monthly.csv"
    portfolio_path = root / "data" / "processed" / "portfolio_returns_monthly.csv"
    clean_path = root / "data" / "processed" / "clean_monthly_data.csv"

    factors.to_csv(factor_path, index=False)
    portfolios.to_csv(portfolio_path, index=False)
    clean.to_csv(clean_path, index=False)
    summary_path = write_cleaning_summary(factors, portfolios, clean, root)

    print(f"Saved factor data: {factor_path}")
    print(f"Saved portfolio data: {portfolio_path}")
    print(f"Saved clean merged data: {clean_path}")
    print(f"Saved cleaning summary: {summary_path}")

    return {
        "factors": factor_path,
        "portfolios": portfolio_path,
        "clean": clean_path,
        "summary": summary_path,
    }


if __name__ == "__main__":
    clean_all()

