"""Generate paper-ready results from tables and model outputs."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.reporting import generate_paper_results  # noqa: E402


if __name__ == "__main__":
    generate_paper_results(PROJECT_ROOT)

