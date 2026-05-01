"""Create research figures."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.figures import make_figures  # noqa: E402


if __name__ == "__main__":
    make_figures(PROJECT_ROOT)

