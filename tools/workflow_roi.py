#!/usr/bin/env python3
"""Compatibility entry point for the initial prototype's direct-script command."""

from pathlib import Path
import sys

SOURCE_ROOT = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SOURCE_ROOT))

from workflow_roi.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
