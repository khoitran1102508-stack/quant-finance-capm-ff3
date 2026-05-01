"""Create research tables from model outputs."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _write_table(df: pd.DataFrame, csv_path: Path) -> None:
    """Write a table to CSV and Markdown."""

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False)
    md_path = csv_path.with_suffix(".md")
    try:
        markdown = df.to_markdown(index=False, floatfmt=".6f")
    except Exception:  # noqa: BLE001 - markdown is a convenience output
        markdown = df.to_csv(index=False)
    md_path.write_text(markdown + "\n", encoding="utf-8")


def _load_results(root: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    results = pd.read_csv(root / "results" / "model_outputs" / "model_results.csv")
    robust_results = pd.read_csv(root / "results" / "model_outputs" / "model_results_robust.csv")
    return results, robust_results


def make_model_comparison(results: pd.DataFrame) -> pd.DataFrame:
    """CAPM vs FF3 adjusted R-squared by portfolio."""

    comparison = (
        results.pivot(index="portfolio", columns="model", values="adjusted_r_squared")
        .reset_index()
        .rename(
            columns={
                "CAPM": "CAPM_adjusted_r_squared",
                "FF3": "FF3_adjusted_r_squared",
            }
        )
    )
    comparison["adjusted_r_squared_improvement"] = (
        comparison["FF3_adjusted_r_squared"] - comparison["CAPM_adjusted_r_squared"]
    )
    comparison["FF3_improves_adjusted_r_squared"] = (
        comparison["adjusted_r_squared_improvement"] > 0
    )
    comparison[["size_group", "book_to_market_group"]] = comparison["portfolio"].str.extract(
        r"S(\d)_BM(\d)"
    )
    comparison["size_group"] = comparison["size_group"].astype(int)
    comparison["book_to_market_group"] = comparison["book_to_market_group"].astype(int)
    return comparison.sort_values(["size_group", "book_to_market_group"]).reset_index(drop=True)


def make_average_model_fit(results: pd.DataFrame) -> pd.DataFrame:
    """Average R-squared and adjusted R-squared by model."""

    return (
        results.groupby("model", as_index=False)
        .agg(
            average_r_squared=("r_squared", "mean"),
            average_adjusted_r_squared=("adjusted_r_squared", "mean"),
            mean_absolute_alpha=("alpha", lambda values: values.abs().mean()),
            median_absolute_alpha=("alpha", lambda values: values.abs().median()),
            n_portfolios=("portfolio", "nunique"),
        )
        .sort_values("model")
        .reset_index(drop=True)
    )


def make_alpha_comparison(results: pd.DataFrame) -> pd.DataFrame:
    """Alpha comparison by model and portfolio."""

    alpha = (
        results.pivot(index="portfolio", columns="model", values="alpha")
        .reset_index()
        .rename(columns={"CAPM": "CAPM_alpha", "FF3": "FF3_alpha"})
    )
    alpha["CAPM_abs_alpha"] = alpha["CAPM_alpha"].abs()
    alpha["FF3_abs_alpha"] = alpha["FF3_alpha"].abs()
    alpha["absolute_alpha_reduction"] = alpha["CAPM_abs_alpha"] - alpha["FF3_abs_alpha"]
    alpha[["size_group", "book_to_market_group"]] = alpha["portfolio"].str.extract(r"S(\d)_BM(\d)")
    alpha["size_group"] = alpha["size_group"].astype(int)
    alpha["book_to_market_group"] = alpha["book_to_market_group"].astype(int)
    return alpha.sort_values(["size_group", "book_to_market_group"]).reset_index(drop=True)


def make_factor_significance_summary(results: pd.DataFrame, alpha: float = 0.05) -> pd.DataFrame:
    """Count and proportion of significant factor loadings in the FF3 model."""

    ff3 = results[results["model"] == "FF3"].copy()
    rows = []
    for factor, column in (
        ("Mkt-RF", "market_beta_p_value"),
        ("SMB", "SMB_beta_p_value"),
        ("HML", "HML_beta_p_value"),
    ):
        p_values = ff3[column].dropna()
        significant = p_values < alpha
        rows.append(
            {
                "factor": factor,
                "p_value_threshold": alpha,
                "significant_count": int(significant.sum()),
                "total_portfolios": int(p_values.shape[0]),
                "proportion_significant": float(significant.mean()),
            }
        )
    return pd.DataFrame(rows)


def make_top_bottom_model_improvement(model_improvement: pd.DataFrame) -> pd.DataFrame:
    """Top 5 and bottom 5 portfolios by FF3 improvement."""

    top = model_improvement.nlargest(5, "adjusted_r_squared_improvement").copy()
    top["group"] = "top_5"
    bottom = model_improvement.nsmallest(5, "adjusted_r_squared_improvement").copy()
    bottom["group"] = "bottom_5"
    return pd.concat([top, bottom], ignore_index=True)


def make_robustness_tables(root: Path, robust_results: pd.DataFrame) -> None:
    """Create a small robustness table using HC3 standard errors."""

    output_dir = root / "results" / "tables" / "robustness"
    output_dir.mkdir(parents=True, exist_ok=True)
    robust_factor_significance = make_factor_significance_summary(robust_results, alpha=0.05)
    robust_factor_significance.insert(0, "standard_error_type", "HC3")
    _write_table(robust_factor_significance, output_dir / "robust_factor_significance_summary.csv")


def make_tables(root: Path = PROJECT_ROOT) -> dict[str, Path]:
    """Create all required research tables."""

    results, robust_results = _load_results(root)
    output_dir = root / "results" / "tables"
    outputs: dict[str, Path] = {}

    model_comparison = make_model_comparison(results)
    outputs["model_comparison"] = output_dir / "model_comparison_adjusted_r2.csv"
    _write_table(model_comparison, outputs["model_comparison"])

    average_fit = make_average_model_fit(results)
    outputs["average_fit"] = output_dir / "average_model_fit.csv"
    _write_table(average_fit, outputs["average_fit"])

    alpha_comparison = make_alpha_comparison(results)
    outputs["alpha_comparison"] = output_dir / "alpha_comparison.csv"
    _write_table(alpha_comparison, outputs["alpha_comparison"])

    mean_absolute_alpha = average_fit[
        ["model", "mean_absolute_alpha", "median_absolute_alpha", "n_portfolios"]
    ].copy()
    outputs["mean_absolute_alpha"] = output_dir / "mean_absolute_alpha.csv"
    _write_table(mean_absolute_alpha, outputs["mean_absolute_alpha"])

    factor_significance = make_factor_significance_summary(results, alpha=0.05)
    outputs["factor_significance"] = output_dir / "factor_significance_summary.csv"
    _write_table(factor_significance, outputs["factor_significance"])

    model_improvement = model_comparison[
        [
            "portfolio",
            "size_group",
            "book_to_market_group",
            "CAPM_adjusted_r_squared",
            "FF3_adjusted_r_squared",
            "adjusted_r_squared_improvement",
            "FF3_improves_adjusted_r_squared",
        ]
    ].copy()
    outputs["model_improvement"] = output_dir / "model_improvement.csv"
    _write_table(model_improvement, outputs["model_improvement"])

    top_bottom = make_top_bottom_model_improvement(model_improvement)
    outputs["top_bottom"] = output_dir / "top_bottom_model_improvement.csv"
    _write_table(top_bottom, outputs["top_bottom"])

    make_robustness_tables(root, robust_results)

    for path in outputs.values():
        print(f"Saved table: {path}")
    return outputs


if __name__ == "__main__":
    make_tables()
