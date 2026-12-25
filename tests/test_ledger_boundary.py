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


def test_skip_uses_relative_parts_not_absolute_parent_names(tmp_path):
    """Parent dirs named tests/.venv must not skip files under root."""
    root = tmp_path / "tests" / "photo-fix"
    root.mkdir(parents=True)
    (root / "app.py").write_text('PORT = 8199\n', encoding="utf-8")
    (root / "tests" / "fixture.py").parent.mkdir(parents=True)
    (root / "tests" / "fixture.py").write_text('PORT = 8199\n', encoding="utf-8")
    found = _boundary().violations(root)
    assert any("app.py" in item for item in found)
    assert not any("fixture.py" in item for item in found)


def test_scan_includes_mjs_ts_tsx(tmp_path):
    for name in ("x.mjs", "x.ts", "x.tsx"):
        (tmp_path / name).write_text("const p = 8199;\n", encoding="utf-8")
    found = _boundary().violations(tmp_path)
    assert len([f for f in found if "uses port 8199" in f]) == 3


def test_ledger_boundary_flags_aliased_ref_lookup_import(tmp_path):
    (tmp_path / "aliased.py").write_text(
        "import ref_lookup as catalog\n", encoding="utf-8"
    )
    found = _boundary().violations(tmp_path)
    assert any("ref_lookup" in item for item in found)


def test_ledger_boundary_flags_dynamic_ref_lookup_import(tmp_path):
    source = tmp_path / "dynamic.py"
    source.write_text("__import__('ref_lookup')\n", encoding="utf-8")
    found = _boundary().violations(tmp_path)
    assert any("ref_lookup" in item for item in found)


def test_ledger_boundary_flags_shared_catalog_plate_hooks(tmp_path):
    source = tmp_path / "hooks.py"
    source.write_text(
        'from ref_lookup import plates_for_act\n'
        'key = "ref_lib:maps/depth/demo.png"\n'
        'TaxonomyCatalog.from_roots()\n',
        encoding="utf-8",
    )
    found = _boundary().violations(tmp_path)
    assert any("ref_lookup" in item for item in found)
    assert any("anchor plates" in item for item in found)
    assert any("TaxonomyCatalog" in item for item in found)


def test_port_8199_requires_digit_boundaries(tmp_path):
    clean = tmp_path / "clean.py"
    clean.write_text("const x = 18199;\nconst y = 81990;\n", encoding="utf-8")
    assert not _boundary().violations(tmp_path)
    dirty = tmp_path / "dirty.py"
    dirty.write_text("listen(8199)\n", encoding="utf-8")
    found = _boundary().violations(tmp_path)
    assert any("dirty.py" in item for item in found)
    assert not any("clean.py" in item for item in found)
