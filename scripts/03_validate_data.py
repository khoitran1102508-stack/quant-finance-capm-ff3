"""Validate cleaned monthly data before modelling."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.validation import validate_clean_data  # noqa: E402


if __name__ == "__main__":
    validate_clean_data(PROJECT_ROOT)

