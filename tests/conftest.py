# -*- coding: utf-8 -*-
"""Bind the PerfectLab package name to this directory.

The folder may stay named .120_Chromatic_Photo_Studio. Tests import
`PerfectLab.*`, so a sibling custom_nodes/PerfectLab must not win.
"""
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _bind():
    current = sys.modules.get("PerfectLab")
    current_root = ""
    if current is not None and getattr(current, "__file__", None):
        current_root = str(Path(current.__file__).resolve().parent)
    if current_root == str(ROOT):
        return
    mod = types.ModuleType("PerfectLab")
    mod.__path__ = [str(ROOT)]
    mod.__file__ = str(ROOT / "__init__.py")
    mod.__package__ = "PerfectLab"
    sys.modules["PerfectLab"] = mod


_bind()
