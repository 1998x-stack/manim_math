#!/usr/bin/env python3
"""Compatibility-friendly entry point for CI and local static site builds."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.library.cli import main

if __name__ == '__main__':
    try:
        raise SystemExit(main(ROOT, ['build', *sys.argv[1:]]))
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1)
