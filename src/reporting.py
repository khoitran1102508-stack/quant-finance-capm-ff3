"""Generate paper-ready result summaries from machine-readable outputs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]


PLACEHOLDERS = {
    "average_adjusted_r_squared_capm": "[INSERT GENERATED RESULT: average adjusted R-squared for CAPM]",
    "average_adjusted_r_squared_ff3": "[INSERT GENERATED RESULT: average adjusted R-squared for FF3]",
    "percentage_portfolios_improved": "[INSERT GENERATED RESULT: percentage of portfolios improved by FF3]",
    "mean_absolute_alpha_capm": "[INSERT GENERATED RESULT: mean absolute alpha under CAPM]",
    "mean_absolute_alpha_ff3": "[INSERT GENERATED RESULT: mean absolute alpha under FF3]",
    "sample_start_date": "[INSERT GENERATED RESULT: sample start date]",
    "sample_end_date": "[INSERT GENERATED RESULT: sample end date]",
    "smb_significance": "[INSERT GENERATED RESULT: number and percentage of SMB significant portfolios]",
    "hml_significance": "[INSERT GENERATED RESULT: number and percentage of HML significant portfolios]",
    "average_adjusted_r_squared_improvement": "[INSERT GENERATED RESULT: average adjusted R-squared improvement]",
    "best_improvement": "[INSERT GENERATED RESULT: best portfolio-level improvement]",
    "weakest_improvement": "[INSERT GENERATED RESULT: weakest portfolio-level improvement]",
}


def _format_decimal(value: float) -> str:
    return f"{value:.4f}"


def _format_percent(value: float) -> str:
    return f"{value * 100:.1f}%"


def collect_generated_values(root: Path = PROJECT_ROOT) -> dict[str, Any]:
    """Collect numerical findings from generated outputs only."""

    average_fit = pd.read_csv(root / "results" / "tables" / "average_model_fit.csv")
    model_improvement = pd.read_csv(root / "results" / "tables" / "model_improvement.csv")
    factor_significance = pd.read_csv(
        root / "results" / "tables" / "factor_significance_summary.csv"
    )
    model_results = pd.read_csv(root / "results" / "model_outputs" / "model_results.csv")

    fit_by_model = average_fit.set_index("model")
    factor_by_name = factor_significance.set_index("factor")
    best = model_improvement.loc[model_improvement["adjusted_r_squared_improvement"].idxmax()]
    weakest = model_improvement.loc[model_improvement["adjusted_r_squared_improvement"].idxmin()]
    improved_count = int(model_improvement["FF3_improves_adjusted_r_squared"].sum())
    total_portfolios = int(model_improvement.shape[0])

    values: dict[str, Any] = {
        "average_adjusted_r_squared_capm": float(
            fit_by_model.loc["CAPM", "average_adjusted_r_squared"]
        ),
        "average_adjusted_r_squared_ff3": float(
            fit_by_model.loc["FF3", "average_adjusted_r_squared"]
        ),
        "average_adjusted_r_squared_improvement": float(
            model_improvement["adjusted_r_squared_improvement"].mean()
        ),
        "ff3_improved_count": improved_count,
        "total_portfolios": total_portfolios,
        "ff3_improved_proportion": improved_count / total_portfolios,
        "mean_absolute_alpha_capm": float(fit_by_model.loc["CAPM", "mean_absolute_alpha"]),
        "mean_absolute_alpha_ff3": float(fit_by_model.loc["FF3", "mean_absolute_alpha"]),
        "smb_significant_count": int(factor_by_name.loc["SMB", "significant_count"]),
        "smb_significant_proportion": float(
            factor_by_name.loc["SMB", "proportion_significant"]
        ),
        "hml_significant_count": int(factor_by_name.loc["HML", "significant_count"]),
        "hml_significant_proportion": float(
            factor_by_name.loc["HML", "proportion_significant"]
        ),
        "best_improvement_portfolio": str(best["portfolio"]),
        "best_improvement_value": float(best["adjusted_r_squared_improvement"]),
        "weakest_improvement_portfolio": str(weakest["portfolio"]),
        "weakest_improvement_value": float(weakest["adjusted_r_squared_improvement"]),
        "sample_start_date": str(pd.to_datetime(model_results["start_date"]).min().date()),
        "sample_end_date": str(pd.to_datetime(model_results["end_date"]).max().date()),
    }
    return values


def write_generated_results(values: dict[str, Any], root: Path = PROJECT_ROOT) -> dict[str, Path]:
    """Write generated_results.md and results_values.json."""

    paper_dir = root / "paper"
    paper_dir.mkdir(parents=True, exist_ok=True)
    json_path = paper_dir / "results_values.json"
    md_path = paper_dir / "generated_results.md"

    json_path.write_text(json.dumps(values, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Generated Results",
        "",
        "These values were generated from the model output files and were not manually entered.",
        "",
        f"- Average adjusted R-squared for CAPM: {_format_decimal(values['average_adjusted_r_squared_capm'])}",
        f"- Average adjusted R-squared for FF3: {_format_decimal(values['average_adjusted_r_squared_ff3'])}",
        f"- Average adjusted R-squared improvement: {_format_decimal(values['average_adjusted_r_squared_improvement'])}",
        (
            "- Portfolios where FF3 improves adjusted R-squared: "
            f"{values['ff3_improved_count']} of {values['total_portfolios']} "
            f"({_format_percent(values['ff3_improved_proportion'])})"
        ),
        f"- Mean absolute alpha under CAPM: {_format_decimal(values['mean_absolute_alpha_capm'])}",
        f"- Mean absolute alpha under FF3: {_format_decimal(values['mean_absolute_alpha_ff3'])}",
        (
            "- SMB statistically significant at the 5 percent level: "
            f"{values['smb_significant_count']} of {values['total_portfolios']} "
            f"({_format_percent(values['smb_significant_proportion'])})"
        ),
        (
            "- HML statistically significant at the 5 percent level: "
            f"{values['hml_significant_count']} of {values['total_portfolios']} "
            f"({_format_percent(values['hml_significant_proportion'])})"
        ),
        (
            "- Best portfolio-level improvement: "
            f"{values['best_improvement_portfolio']} "
            f"({_format_decimal(values['best_improvement_value'])})"
        ),
        (
            "- Weakest portfolio-level improvement: "
            f"{values['weakest_improvement_portfolio']} "
            f"({_format_decimal(values['weakest_improvement_value'])})"
        ),
        f"- Sample period: {values['sample_start_date']} to {values['sample_end_date']}",
    ]
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"json": json_path, "markdown": md_path}


def build_replacement_map(values: dict[str, Any]) -> dict[str, str]:
    """Build placeholder replacements for paper_with_results.md."""

    return {
        PLACEHOLDERS["average_adjusted_r_squared_capm"]: _format_decimal(
            values["average_adjusted_r_squared_capm"]
        ),
        PLACEHOLDERS["average_adjusted_r_squared_ff3"]: _format_decimal(
            values["average_adjusted_r_squared_ff3"]
        ),
        PLACEHOLDERS["percentage_portfolios_improved"]: (
            f"{values['ff3_improved_count']} of {values['total_portfolios']} "
            f"({_format_percent(values['ff3_improved_proportion'])})"
        ),
        PLACEHOLDERS["mean_absolute_alpha_capm"]: _format_decimal(
            values["mean_absolute_alpha_capm"]
        ),
        PLACEHOLDERS["mean_absolute_alpha_ff3"]: _format_decimal(
            values["mean_absolute_alpha_ff3"]
        ),
        PLACEHOLDERS["sample_start_date"]: values["sample_start_date"],
        PLACEHOLDERS["sample_end_date"]: values["sample_end_date"],
        PLACEHOLDERS["smb_significance"]: (
            f"{values['smb_significant_count']} of {values['total_portfolios']} "
            f"({_format_percent(values['smb_significant_proportion'])})"
        ),
        PLACEHOLDERS["hml_significance"]: (
            f"{values['hml_significant_count']} of {values['total_portfolios']} "
            f"({_format_percent(values['hml_significant_proportion'])})"
        ),
        PLACEHOLDERS["average_adjusted_r_squared_improvement"]: _format_decimal(
            values["average_adjusted_r_squared_improvement"]
        ),
        PLACEHOLDERS["best_improvement"]: (
            f"{values['best_improvement_portfolio']} "
            f"({_format_decimal(values['best_improvement_value'])})"
        ),
        PLACEHOLDERS["weakest_improvement"]: (
            f"{values['weakest_improvement_portfolio']} "
            f"({_format_decimal(values['weakest_improvement_value'])})"
        ),
    }


def generate_paper_with_results(values: dict[str, Any], root: Path = PROJECT_ROOT) -> Path:
    """Replace placeholders in paper.md and write paper_with_results.md."""

    paper_path = root / "paper" / "paper.md"
    output_path = root / "paper" / "paper_with_results.md"
    text = paper_path.read_text(encoding="utf-8")
    for placeholder, replacement in build_replacement_map(values).items():
        text = text.replace(placeholder, replacement)
    output_path.write_text(text, encoding="utf-8")
    return output_path


def update_readme_results(values: dict[str, Any], root: Path = PROJECT_ROOT) -> Path:
    """Update the generated results block in README.md if present."""

    readme_path = root / "README.md"
    if not readme_path.exists():
        return readme_path
    text = readme_path.read_text(encoding="utf-8")
    start = "<!-- GENERATED RESULTS START -->"
    end = "<!-- GENERATED RESULTS END -->"
    if start not in text or end not in text:
        return readme_path

    block = "\n".join(
        [
            start,
            "",
            "The following headline results are generated by `scripts/07_generate_paper_results.py`:",
            "",
            f"- Average adjusted R-squared, CAPM: {_format_decimal(values['average_adjusted_r_squared_capm'])}",
            f"- Average adjusted R-squared, FF3: {_format_decimal(values['average_adjusted_r_squared_ff3'])}",
            f"- Average adjusted R-squared improvement: {_format_decimal(values['average_adjusted_r_squared_improvement'])}",
            (
                "- Portfolios where FF3 improves adjusted R-squared: "
                f"{values['ff3_improved_count']} of {values['total_portfolios']} "
                f"({_format_percent(values['ff3_improved_proportion'])})"
            ),
            f"- Mean absolute alpha, CAPM: {_format_decimal(values['mean_absolute_alpha_capm'])}",
            f"- Mean absolute alpha, FF3: {_format_decimal(values['mean_absolute_alpha_ff3'])}",
            "",
            end,
        ]
    )
    before = text.split(start)[0]
    after = text.split(end)[1]
    readme_path.write_text(before + block + after, encoding="utf-8")
    return readme_path


def generate_paper_results(root: Path = PROJECT_ROOT) -> dict[str, Path]:
    """Generate result summaries and update paper_with_results.md."""

    values = collect_generated_values(root)
    outputs = write_generated_results(values, root)
    outputs["paper_with_results"] = generate_paper_with_results(values, root)
    outputs["readme"] = update_readme_results(values, root)
    for path in outputs.values():
        print(f"Updated generated reporting file: {path}")
    return outputs


if __name__ == "__main__":
    generate_paper_results()

