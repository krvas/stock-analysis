"""standard_terms.py is the only place edgartools term names are written or grouped."""

from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
ADAPTER = SRC / "api" / "edgartools"
TERMS_MODULE = "src.api.edgartools.standard_terms"


def _misplaced_terms(source: str) -> Iterator[int]:
    """Line numbers of us-gaap literals and module-level groupings of term names."""
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and str(node.value).startswith("us-gaap"):
            yield node.lineno
    imported = {
        alias.asname or alias.name
        for node in tree.body
        if isinstance(node, ast.ImportFrom) and node.module == TERMS_MODULE
        for alias in node.names
    }
    for node in tree.body:
        if not isinstance(node, ast.Assign | ast.AnnAssign) or node.value is None:
            continue
        for value in ast.walk(node.value):
            if isinstance(value, ast.Dict | ast.List | ast.Set | ast.Tuple) and any(
                isinstance(name, ast.Name) and name.id in imported
                for name in ast.walk(value)
            ):
                yield value.lineno


def test_terms_are_written_and_grouped_only_in_standard_terms() -> None:
    found = [
        f"{path.relative_to(SRC.parent)}:{line}"
        for path in sorted(SRC.rglob("*.py"))
        if not path.is_relative_to(ADAPTER)
        for line in _misplaced_terms(path.read_text())
    ]
    assert not found, (
        f"Move these term names or groupings into {TERMS_MODULE} and import them: {found}"
    )
