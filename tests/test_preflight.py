# -*- coding: utf-8 -*-
"""The constitution check stays green on this tree."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _preflight():
    spec = importlib.util.spec_from_file_location(
        "photo_studio_preflight", ROOT / "scripts" / "preflight.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_web_scripts_do_not_compose_the_prompt():
    assert _preflight().violations(ROOT) == []
