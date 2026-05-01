"""Create the expected project directory structure."""

from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DIRECTORIES = [
    "data/raw",
    "data/processed",
    "data/external",
    "scripts",
    "src",
    "tests",
    "results/tables",
    "results/tables/robustness",
    "results/figures",
    "results/figures/robustness",
    "results/model_outputs",
    "results/logs",
    "paper",
    "docs",
]


def main() -> None:
    for relative_path in DIRECTORIES:
        (PROJECT_ROOT / relative_path).mkdir(parents=True, exist_ok=True)
    print("Project setup complete.")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Checked {len(DIRECTORIES)} directories.")


if __name__ == "__main__":
    main()

