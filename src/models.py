"""Model estimation for CAPM and Fama-French three-factor regressions."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.data_cleaning import FACTOR_COLUMNS, PORTFOLIO_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_COLUMNS = [
    "portfolio",
    "model",
    "standard_error_type",
    "alpha",
    "alpha_standard_error",
    "alpha_t_stat",
    "alpha_p_value",
    "market_beta",
    "market_beta_standard_error",
    "market_beta_t_stat",
    "market_beta_p_value",
    "SMB_beta",
    "SMB_beta_standard_error",
    "SMB_beta_t_stat",
    "SMB_beta_p_value",
    "HML_beta",
    "HML_beta_standard_error",
    "HML_beta_t_stat",
    "HML_beta_p_value",
    "r_squared",
    "adjusted_r_squared",
    "AIC",
    "BIC",
    "n_observations",
    "start_date",
    "end_date",
]


def _as_series(values, names: list[str]) -> pd.Series:
    if isinstance(values, pd.Series):
        return values
    return pd.Series(values, index=names)


def _extract_parameter(series: pd.Series, name: str) -> float:
    return float(series[name]) if name in series.index else np.nan


def fit_model(data: pd.DataFrame, portfolio: str, model: str, robust: bool = False) -> dict[str, float | str]:
    """Estimate one portfolio model and return a flat result row."""

    factor_columns = ["Mkt-RF"] if model == "CAPM" else ["Mkt-RF", "SMB", "HML"]
    y_column = f"EXCESS_{portfolio}"
    model_data = data[["date", y_column] + factor_columns].dropna().copy()
    if model_data.empty:
        raise RuntimeError(f"No usable observations for {portfolio} {model}.")

    y = model_data[y_column]
    x = sm.add_constant(model_data[factor_columns], has_constant="add")
    fitted = sm.OLS(y, x).fit()
    result = fitted.get_robustcov_results(cov_type="HC3") if robust else fitted
    names = result.model.exog_names

    params = _as_series(result.params, names)
    standard_errors = _as_series(result.bse, names)
    t_values = _as_series(result.tvalues, names)
    p_values = _as_series(result.pvalues, names)

    row: dict[str, float | str] = {
        "portfolio": portfolio,
        "model": model,
        "standard_error_type": "HC3" if robust else "OLS",
        "alpha": _extract_parameter(params, "const"),
        "alpha_standard_error": _extract_parameter(standard_errors, "const"),
        "alpha_t_stat": _extract_parameter(t_values, "const"),
        "alpha_p_value": _extract_parameter(p_values, "const"),
        "market_beta": _extract_parameter(params, "Mkt-RF"),
        "market_beta_standard_error": _extract_parameter(standard_errors, "Mkt-RF"),
        "market_beta_t_stat": _extract_parameter(t_values, "Mkt-RF"),
        "market_beta_p_value": _extract_parameter(p_values, "Mkt-RF"),
        "SMB_beta": _extract_parameter(params, "SMB"),
        "SMB_beta_standard_error": _extract_parameter(standard_errors, "SMB"),
        "SMB_beta_t_stat": _extract_parameter(t_values, "SMB"),
        "SMB_beta_p_value": _extract_parameter(p_values, "SMB"),
        "HML_beta": _extract_parameter(params, "HML"),
        "HML_beta_standard_error": _extract_parameter(standard_errors, "HML"),
        "HML_beta_t_stat": _extract_parameter(t_values, "HML"),
        "HML_beta_p_value": _extract_parameter(p_values, "HML"),
        "r_squared": float(fitted.rsquared),
        "adjusted_r_squared": float(fitted.rsquared_adj),
        "AIC": float(fitted.aic),
        "BIC": float(fitted.bic),
        "n_observations": int(fitted.nobs),
        "start_date": str(model_data["date"].min().date()),
        "end_date": str(model_data["date"].max().date()),
    }
    return row


def estimate_models(data: pd.DataFrame, robust: bool = False) -> pd.DataFrame:
    """Estimate CAPM and FF3 for all 25 portfolios."""

    rows = []
    for portfolio in PORTFOLIO_COLUMNS:
        rows.append(fit_model(data, portfolio, "CAPM", robust=robust))
        rows.append(fit_model(data, portfolio, "FF3", robust=robust))
    return pd.DataFrame(rows, columns=MODEL_COLUMNS)


def write_model_summary(results: pd.DataFrame, robust_results: pd.DataFrame, root: Path) -> Path:
    """Write a readable text summary of model outputs."""

    output_path = root / "results" / "model_outputs" / "model_summary.txt"
    average_fit = (
        results.groupby("model")
        .agg(
            average_r_squared=("r_squared", "mean"),
            average_adjusted_r_squared=("adjusted_r_squared", "mean"),
            mean_absolute_alpha=("alpha", lambda values: values.abs().mean()),
            portfolios=("portfolio", "nunique"),
        )
        .reset_index()
    )
    robust_ff3 = robust_results[robust_results["model"] == "FF3"].assign(
        SMB_significant=lambda df: df["SMB_beta_p_value"] < 0.05,
        HML_significant=lambda df: df["HML_beta_p_value"] < 0.05,
    )
    robust_smb_count = int(robust_ff3["SMB_significant"].sum())
    robust_hml_count = int(robust_ff3["HML_significant"].sum())

    lines = [
        "Model summary",
        "",
        "Models estimated for each of the 25 size and book-to-market portfolios:",
        "- CAPM: excess return on Mkt-RF",
        "- Fama-French three-factor model: excess return on Mkt-RF, SMB, and HML",
        "",
        "Average conventional OLS model fit:",
        average_fit.to_string(index=False),
        "",
        "Robust HC3 factor significance counts for FF3 at the 5 percent level:",
        f"SMB: {robust_smb_count} of {len(robust_ff3)} portfolios",
        f"HML: {robust_hml_count} of {len(robust_ff3)} portfolios",
        "",
        "Full machine-readable outputs:",
        "- results/model_outputs/model_results.csv",
        "- results/model_outputs/model_results_robust.csv",
    ]
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output_path


def run_models(root: Path = PROJECT_ROOT) -> dict[str, Path]:
    """Run all model estimations and save outputs."""

    input_path = root / "data" / "processed" / "clean_monthly_data.csv"
    output_dir = root / "results" / "model_outputs"
    output_dir.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(input_path, parse_dates=["date"])

    results = estimate_models(data, robust=False)
    robust_results = estimate_models(data, robust=True)

    results_path = output_dir / "model_results.csv"
    robust_path = output_dir / "model_results_robust.csv"
    results.to_csv(results_path, index=False)
    robust_results.to_csv(robust_path, index=False)
    summary_path = write_model_summary(results, robust_results, root)

    print(f"Saved OLS model results: {results_path}")
    print(f"Saved robust model results: {robust_path}")
    print(f"Saved model summary: {summary_path}")

    return {"ols": results_path, "robust": robust_path, "summary": summary_path}


if __name__ == "__main__":
    run_models()
