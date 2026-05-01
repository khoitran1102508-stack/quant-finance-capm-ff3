"""Create research tables."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.tables import make_tables  # noqa: E402


if __name__ == "__main__":
    make_tables(PROJECT_ROOT)

