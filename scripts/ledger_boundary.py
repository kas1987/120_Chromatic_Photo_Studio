# -*- coding: utf-8 -*-
"""Photo Studio code must not open the reference ledger or port 8199."""

import pathlib
import re
import sys

LEDGER = "reference_library"
PORT_RE = re.compile(r"(?<!\d)8199(?!\d)")
SCAN_SUFFIXES = {".py", ".js", ".mjs", ".ts", ".tsx"}
SKIP = {".git", "tests", "__pycache__", "node_modules", ".venv", "viewer"}


def violations(root=None):
    root = pathlib.Path(root or pathlib.Path(__file__).resolve().parents[1])
    found = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(root).parts
        if any(part in SKIP for part in rel_parts):
            continue
        if path.suffix not in SCAN_SUFFIXES:
            continue
        if path.name == "ledger_boundary.py":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(root).as_posix()
        if LEDGER in text:
            found.append(f"{rel}: references the reference library")
        if PORT_RE.search(text):
            found.append(f"{rel}: uses port 8199")
    return found


def main():
    found = violations()
    if found:
        print("\n".join(found))
        return 1
    print("ledger boundary ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
