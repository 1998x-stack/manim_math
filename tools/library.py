#!/usr/bin/env python3
"""Stable command entry point for the repository's data and production services."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.library.cli import main

if __name__ == '__main__':
    try:
        raise SystemExit(main(ROOT))
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1)
