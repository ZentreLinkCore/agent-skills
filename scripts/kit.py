#!/usr/bin/env python3
"""Compatibility launcher for the engineering skill."""
import runpy
import sys
from pathlib import Path

if __name__ == "__main__":
    tools = Path(__file__).resolve().parents[1] / "skills/engineering/scripts"
    sys.path.insert(0, str(tools))
    runpy.run_path(str(tools / "kit.py"), run_name="__main__")
