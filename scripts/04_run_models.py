"""Estimate CAPM and Fama-French three-factor models."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.models import run_models  # noqa: E402


if __name__ == "__main__":
    run_models(PROJECT_ROOT)

