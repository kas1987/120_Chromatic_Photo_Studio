# -*- coding: utf-8 -*-
"""Panel scripts must not compose the session prompt.

Fails when any web/*.js file defines liveText, or when any web script
other than the placement catalog (perfectlab_lib.js) contains the
close-crop placement line. That catalog entry mirrors the engine list.
The panel renders the route's text and does not assemble the prompt.
"""

import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
LIVE = re.compile(r"\bliveText\b")
LINT = re.compile(r"\blintPrompt\b")
PHRASE = "close to the camera"
CATALOG = "perfectlab_lib.js"


def violations(root=None):
    root = pathlib.Path(root or ROOT)
    found = []
    node_bin = shutil.which("node")
    js_files = sorted((root / "web").glob("*.js"))
    if js_files and node_bin is None:
        found.append("node executable not found (required for web/*.js syntax gate)")
    for path in js_files:
        text = path.read_text(encoding="utf-8")
        if LIVE.search(text):
            found.append(f"{path.name}: defines liveText")
        if LINT.search(text):
            found.append(f"{path.name}: defines lintPrompt")
        if PHRASE in text and path.name != CATALOG:
            found.append(f"{path.name}: contains the close-crop placement line")
        if node_bin:
            proc = subprocess.run(
                [node_bin, "--check", str(path)],
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                detail = (
                    (proc.stderr or proc.stdout or "syntax error")
                    .strip()
                    .splitlines()[0]
                )
                found.append(f"{path.name}: node --check failed ({detail})")
    return found


def main():
    found = violations()
    if found:
        print("\n".join(found))
        return 1
    print("preflight ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
