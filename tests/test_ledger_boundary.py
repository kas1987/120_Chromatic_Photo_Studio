"""Photo Studio stays outside the shared reference ledger."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _boundary():
    spec = importlib.util.spec_from_file_location(
        "photo_studio_ledger_boundary",
        ROOT / "scripts" / "ledger_boundary.py",
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_photo_studio_tree_does_not_touch_the_reference_ledger():
    assert _boundary().violations(ROOT) == []


def test_ledger_boundary_flags_a_library_read_and_port_8199(tmp_path):
    source = tmp_path / "shoot.py"
    source.write_text(
        'open(r"D:/library/reference_library.db")\nPORT = 8199\n',
        encoding="utf-8",
    )
    found = _boundary().violations(tmp_path)
    assert any("reference library" in item for item in found)
    assert any("8199" in item for item in found)
