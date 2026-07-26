#!/usr/bin/env python3
"""Stable launcher used by all installed skills for review-lineage V4."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lineage.cli import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
