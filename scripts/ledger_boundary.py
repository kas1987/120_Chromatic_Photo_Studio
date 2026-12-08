# -*- coding: utf-8 -*-
"""Photo Studio code must not open the reference ledger, use port 8199, or wire shared catalog plates."""

import ast
import pathlib
import re
import sys

LEDGER = "reference_library"
REF_LOOKUP = "ref_lookup"
PORT_RE = re.compile(r"(?<!\d)8199(?!\d)")
# Cross-app catalog hooks (TaxonomyCatalog / ref_lookup / plate key prefixes).
CATALOG_MARKERS = (
    ("ref_lib:", "resolves shared catalog anchor plates"),
    ("ref_shoot:", "resolves shared catalog pool plates"),
    ("TaxonomyCatalog", "imports the shared TaxonomyCatalog adapter"),
    ("import ref_lookup", "imports shared-catalog ref_lookup"),
    ("from ref_lookup", "imports shared-catalog ref_lookup"),
)
SCAN_SUFFIXES = {".py", ".js", ".mjs", ".ts", ".tsx"}
SKIP = {".git", "tests", "__pycache__", "node_modules", ".venv"}


def _module_root(name):
    if not name:
        return None
    return name.split(".", 1)[0]


def _check_string_value(value, issues):
    if LEDGER in value:
        issues.add("references the reference library")
    if "ref_lib:" in value:
        issues.add("resolves shared catalog anchor plates")
    if "ref_shoot:" in value:
        issues.add("resolves shared catalog pool plates")


class _BoundaryAst(ast.NodeVisitor):
    """Detect forbidden imports and literal catalog hooks in Python source."""

    def __init__(self, issues):
        self._issues = issues

    def visit_Import(self, node):
        for alias in node.names:
            if _module_root(alias.name) == REF_LOOKUP:
                self._issues.add("imports shared-catalog ref_lookup")
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if _module_root(node.module) == REF_LOOKUP:
            self._issues.add("imports shared-catalog ref_lookup")
        for alias in node.names:
            if alias.name == "TaxonomyCatalog":
                self._issues.add("imports the shared TaxonomyCatalog adapter")
        self.generic_visit(node)

    def visit_Name(self, node):
        if node.id == "TaxonomyCatalog":
            self._issues.add("imports the shared TaxonomyCatalog adapter")
        self.generic_visit(node)

    def visit_Call(self, node):
        if (
            isinstance(node.func, ast.Name)
            and node.func.id == "__import__"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
            and _module_root(node.args[0].value) == REF_LOOKUP
        ):
            self._issues.add("imports shared-catalog ref_lookup")
        self.generic_visit(node)

    def visit_Constant(self, node):
        if isinstance(node.value, str):
            _check_string_value(node.value, self._issues)
        self.generic_visit(node)


def _python_ast_issues(text):
    issues = set()
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return issues
    _BoundaryAst(issues).visit(tree)
    return issues


def _text_issues(text):
    issues = set()
    if LEDGER in text:
        issues.add("references the reference library")
    if PORT_RE.search(text):
        issues.add("uses port 8199")
    for needle, detail in CATALOG_MARKERS:
        if needle in text:
            issues.add(detail)
    return issues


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
        issues = _text_issues(text)
        if path.suffix == ".py":
            issues |= _python_ast_issues(text)
        for detail in sorted(issues):
            found.append(f"{rel}: {detail}")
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