from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_key_tables_exist():
    required = [
        "model_comparison_adjusted_r2.csv",
        "average_model_fit.csv",
        "alpha_comparison.csv",
        "factor_significance_summary.csv",
        "model_improvement.csv",
    ]
    for filename in required:
        assert (ROOT / "results" / "tables" / filename).exists()


def test_key_figures_exist():
    required = [
        "average_adjusted_r2_capm_vs_ff3.png",
        "adjusted_r2_improvement_by_portfolio.png",
        "adjusted_r2_scatter_capm_vs_ff3.png",
        "alpha_comparison_by_model.png",
        "ff3_adjusted_r2_heatmap.png",
        "ff3_factor_loading_heatmap.png",
    ]
    for filename in required:
        assert (ROOT / "results" / "figures" / filename).exists()


def test_generated_results_exist():
    assert (ROOT / "paper" / "generated_results.md").exists()
    assert (ROOT / "paper" / "results_values.json").exists()
    assert (ROOT / "paper" / "paper_with_results.md").exists()

