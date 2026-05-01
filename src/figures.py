"""Create publication-quality figures using matplotlib."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _save_figure(fig: plt.Figure, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    fig.savefig(output_path.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def _portfolio_grid(values: pd.Series) -> np.ndarray:
    grid = np.full((5, 5), np.nan)
    for portfolio, value in values.items():
        size, bm = portfolio.replace("S", "").split("_BM")
        grid[int(size) - 1, int(bm) - 1] = value
    return grid


def _annotate_heatmap(ax: plt.Axes, grid: np.ndarray, fmt: str = ".3f") -> None:
    for i in range(grid.shape[0]):
        for j in range(grid.shape[1]):
            value = grid[i, j]
            if np.isfinite(value):
                ax.text(j, i, format(value, fmt), ha="center", va="center", fontsize=8)


def figure_average_adjusted_r2(average_fit: pd.DataFrame, output_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(6, 4))
    colors = ["#4d4d4d", "#2a6f97"]
    ax.bar(average_fit["model"], average_fit["average_adjusted_r_squared"], color=colors)
    ax.set_title("Average Adjusted R-squared: CAPM vs FF3")
    ax.set_ylabel("Average adjusted R-squared")
    ax.set_xlabel("Model")
    ax.set_ylim(0, min(1.0, average_fit["average_adjusted_r_squared"].max() * 1.08))
    ax.grid(axis="y", alpha=0.25)
    output_path = output_dir / "average_adjusted_r2_capm_vs_ff3.png"
    _save_figure(fig, output_path)
    return output_path


def figure_improvement(model_improvement: pd.DataFrame, output_dir: Path) -> Path:
    ordered = model_improvement.sort_values("adjusted_r_squared_improvement")
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(
        ordered["portfolio"],
        ordered["adjusted_r_squared_improvement"],
        color=np.where(ordered["adjusted_r_squared_improvement"] >= 0, "#2c7a4b", "#9b4d4d"),
    )
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("Adjusted R-squared Improvement by Portfolio")
    ax.set_ylabel("FF3 adjusted R-squared minus CAPM adjusted R-squared")
    ax.set_xlabel("Portfolio")
    ax.tick_params(axis="x", rotation=75, labelsize=8)
    ax.grid(axis="y", alpha=0.25)
    for bar in bars:
        bar.set_linewidth(0)
    output_path = output_dir / "adjusted_r2_improvement_by_portfolio.png"
    _save_figure(fig, output_path)
    return output_path


def figure_scatter_adjusted_r2(model_comparison: pd.DataFrame, output_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.scatter(
        model_comparison["CAPM_adjusted_r_squared"],
        model_comparison["FF3_adjusted_r_squared"],
        color="#2a6f97",
        edgecolor="white",
        linewidth=0.6,
        s=55,
    )
    minimum = min(
        model_comparison["CAPM_adjusted_r_squared"].min(),
        model_comparison["FF3_adjusted_r_squared"].min(),
    )
    maximum = max(
        model_comparison["CAPM_adjusted_r_squared"].max(),
        model_comparison["FF3_adjusted_r_squared"].max(),
    )
    ax.plot([minimum, maximum], [minimum, maximum], color="#555555", linewidth=1)
    ax.set_title("CAPM vs FF3 Adjusted R-squared")
    ax.set_xlabel("CAPM adjusted R-squared")
    ax.set_ylabel("FF3 adjusted R-squared")
    ax.grid(alpha=0.25)
    output_path = output_dir / "adjusted_r2_scatter_capm_vs_ff3.png"
    _save_figure(fig, output_path)
    return output_path


def figure_alpha_comparison(alpha_comparison: pd.DataFrame, output_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(alpha_comparison))
    width = 0.38
    ax.bar(
        x - width / 2,
        alpha_comparison["CAPM_abs_alpha"],
        width=width,
        label="CAPM",
        color="#4d4d4d",
    )
    ax.bar(
        x + width / 2,
        alpha_comparison["FF3_abs_alpha"],
        width=width,
        label="FF3",
        color="#8b5e34",
    )
    ax.set_title("Absolute Alpha Comparison by Portfolio")
    ax.set_ylabel("Absolute monthly alpha")
    ax.set_xlabel("Portfolio")
    ax.set_xticks(x)
    ax.set_xticklabels(alpha_comparison["portfolio"], rotation=75, fontsize=8)
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    output_path = output_dir / "alpha_comparison_by_model.png"
    _save_figure(fig, output_path)
    return output_path


def figure_ff3_r2_heatmap(model_comparison: pd.DataFrame, output_dir: Path) -> Path:
    values = model_comparison.set_index("portfolio")["FF3_adjusted_r_squared"]
    grid = _portfolio_grid(values)
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    image = ax.imshow(grid, cmap="viridis", aspect="auto")
    ax.set_title("FF3 Adjusted R-squared Across 25 Portfolios")
    ax.set_xlabel("Book-to-market group (1 = low, 5 = high)")
    ax.set_ylabel("Size group (1 = small, 5 = big)")
    ax.set_xticks(range(5), labels=[1, 2, 3, 4, 5])
    ax.set_yticks(range(5), labels=[1, 2, 3, 4, 5])
    _annotate_heatmap(ax, grid, fmt=".3f")
    fig.colorbar(image, ax=ax, label="Adjusted R-squared")
    output_path = output_dir / "ff3_adjusted_r2_heatmap.png"
    _save_figure(fig, output_path)
    return output_path


def figure_factor_loading_heatmap(results: pd.DataFrame, output_dir: Path) -> Path:
    ff3 = results[results["model"] == "FF3"].set_index("portfolio")
    factors = [
        ("Mkt-RF", "market_beta"),
        ("SMB", "SMB_beta"),
        ("HML", "HML_beta"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.5), constrained_layout=True)
    for ax, (label, column) in zip(axes, factors, strict=True):
        grid = _portfolio_grid(ff3[column])
        max_abs = np.nanmax(np.abs(grid))
        image = ax.imshow(grid, cmap="coolwarm", vmin=-max_abs, vmax=max_abs, aspect="auto")
        ax.set_title(f"{label} loading")
        ax.set_xlabel("Book-to-market group")
        ax.set_xticks(range(5), labels=[1, 2, 3, 4, 5])
        ax.set_yticks(range(5), labels=[1, 2, 3, 4, 5])
        _annotate_heatmap(ax, grid, fmt=".2f")
        fig.colorbar(image, ax=ax, shrink=0.85)
    axes[0].set_ylabel("Size group")
    fig.suptitle("Fama-French Three-Factor Loadings Across Portfolios", y=1.05)
    output_path = output_dir / "ff3_factor_loading_heatmap.png"
    _save_figure(fig, output_path)
    return output_path


def make_figures(root: Path = PROJECT_ROOT) -> dict[str, Path]:
    """Create all required figures."""

    table_dir = root / "results" / "tables"
    output_dir = root / "results" / "figures"
    average_fit = pd.read_csv(table_dir / "average_model_fit.csv")
    model_comparison = pd.read_csv(table_dir / "model_comparison_adjusted_r2.csv")
    model_improvement = pd.read_csv(table_dir / "model_improvement.csv")
    alpha_comparison = pd.read_csv(table_dir / "alpha_comparison.csv")
    results = pd.read_csv(root / "results" / "model_outputs" / "model_results.csv")

    outputs = {
        "average_adjusted_r2": figure_average_adjusted_r2(average_fit, output_dir),
        "improvement": figure_improvement(model_improvement, output_dir),
        "scatter": figure_scatter_adjusted_r2(model_comparison, output_dir),
        "alpha": figure_alpha_comparison(alpha_comparison, output_dir),
        "ff3_r2_heatmap": figure_ff3_r2_heatmap(model_comparison, output_dir),
        "factor_loading_heatmap": figure_factor_loading_heatmap(results, output_dir),
    }
    for path in outputs.values():
        print(f"Saved figure: {path}")
    return outputs


if __name__ == "__main__":
    make_figures()

