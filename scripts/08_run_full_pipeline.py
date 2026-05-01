"""Run the full reproducible research pipeline."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PIPELINE_STEPS = [
    ("setup", "scripts/00_setup_project.py"),
    ("download data", "scripts/01_download_data.py"),
    ("clean data", "scripts/02_clean_data.py"),
    ("validate data", "scripts/03_validate_data.py"),
    ("run models", "scripts/04_run_models.py"),
    ("make tables", "scripts/05_make_tables.py"),
    ("make figures", "scripts/06_make_figures.py"),
    ("generate paper results", "scripts/07_generate_paper_results.py"),
]


def main() -> int:
    results: list[tuple[str, bool]] = []
    for step_name, script_path in PIPELINE_STEPS:
        print(f"\n=== Running step: {step_name} ===")
        completed = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / script_path)],
            cwd=PROJECT_ROOT,
            check=False,
        )
        succeeded = completed.returncode == 0
        results.append((step_name, succeeded))
        if not succeeded:
            print(f"Step failed: {step_name}")
            break

    print("\nFinal pipeline checklist")
    for step_name, succeeded in results:
        status = "SUCCESS" if succeeded else "FAILED"
        print(f"- {step_name}: {status}")
    missing_steps = len(results) < len(PIPELINE_STEPS)
    if missing_steps:
        for step_name, _ in PIPELINE_STEPS[len(results) :]:
            print(f"- {step_name}: NOT RUN")

    return 0 if len(results) == len(PIPELINE_STEPS) and all(ok for _, ok in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

