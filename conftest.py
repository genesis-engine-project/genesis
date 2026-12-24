"""Pytest collection guard: keep the documented clean-environment run green.

`python3 -m pytest -q` must reproduce on a clean stdlib-only venv
(requirements.txt promise, AUDIT.md §9). Tests under
GENESIS/production/apo-chemu/tests import real_video_engine.py, which
imports numpy at module level; when numpy is absent we exclude exactly
those two files from collection instead of erroring. CI installs numpy
itself and is unaffected; `python -m unittest` runs are unaffected too.
"""
from __future__ import annotations

try:
    import numpy  # noqa: F401
except ImportError:
    collect_ignore = [
        "GENESIS/production/apo-chemu/tests/test_real_video_engine_contract.py",
        "GENESIS/production/apo-chemu/tests/test_real_video_engine_verify.py",
    ]
else:
    collect_ignore = []
