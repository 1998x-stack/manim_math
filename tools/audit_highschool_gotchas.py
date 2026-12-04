#!/usr/bin/env python3
"""Compatibility entry point; implementation: scripts/audits/audit_highschool_gotchas.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.audits import audit_highschool_gotchas as _implementation

if __name__ == '__main__':
    raise SystemExit(_implementation.main())
else:
    # Preserve both ordinary imports and spec_from_file_location audit callers.
    globals().update({key: value for key, value in vars(_implementation).items() if not key.startswith('__')})
    sys.modules[__name__] = _implementation
