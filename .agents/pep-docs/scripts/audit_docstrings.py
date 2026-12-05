#!/usr/bin/env python3
"""Audit Python files for PEP 257 docstring problems (read-only).

Reports, per file: missing module/class/function docstrings, summary-line
problems, quote style, and (for Google-style docstrings) parameters, returns
and raises that the signature or body implies but the docstring omits.

Usage::

    python audit_docstrings.py FILE [FILE ...] [--json] [--include-private]

Exit status is 1 when issues are found, 0 otherwise.
"""
from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

SKIP_PARAMS = {"self", "cls"}


def is_public(name: str) -> bool:
    """Return True for names PEP 257 expects to be documented."""
    return not name.startswith("_") or (name.startswith("__") and name.endswith("__"))


def has_decorator(node: ast.AST, name: str) -> bool:
    """Return True when ``node`` is decorated with ``name`` (e.g. ``overload``)."""
    for deco in getattr(node, "decorator_list", []):
        target = deco.func if isinstance(deco, ast.Call) else deco
        ident = target.attr if isinstance(target, ast.Attribute) else getattr(target, "id", "")
        if ident == name:
            return True
    return False


def param_names(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    """Return documented-worthy parameter names of ``fn``."""
    a = fn.args
    names = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
    if a.vararg:
        names.append(a.vararg.arg)
    if a.kwarg:
        names.append(a.kwarg.arg)
    return [n for n in names if n not in SKIP_PARAMS]


def returns_value(fn: ast.AST) -> bool:
    """Return True if ``fn`` has ``return <expr>`` or ``yield`` (nested defs excluded)."""
    stack = list(ast.iter_child_nodes(fn))
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        if isinstance(node, ast.Return) and node.value is not None:
            return True
        if isinstance(node, (ast.Yield, ast.YieldFrom)):
            return True
        stack.extend(ast.iter_child_nodes(node))
    return False


def raises_explicitly(fn: ast.AST) -> bool:
    """Return True if ``fn`` contains an explicit ``raise`` (nested defs excluded)."""
    stack = list(ast.iter_child_nodes(fn))
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        if isinstance(node, ast.Raise):
            return True
        stack.extend(ast.iter_child_nodes(node))
    return False


def check_docstring(node: ast.AST, doc: str, lines: list[str], kind: str) -> list[str]:
    """Return a list of style problems for an existing docstring."""
    problems: list[str] = []
    expr = node.body[0]  # the docstring expression statement
    first_src = lines[expr.lineno - 1].lstrip()
    if not first_src.lstrip("rRuU").startswith('"""'):
        problems.append('use triple double quotes (""") for docstrings')

    doc_lines = doc.strip().splitlines()
    summary = doc_lines[0].strip() if doc_lines else ""
    if not summary:
        problems.append("empty docstring")
        return problems
    if not summary.endswith((".", "?", "!")):
        problems.append("summary line should end with a period")
    if len(doc_lines) > 1 and doc_lines[1].strip():
        problems.append("blank line required after the summary line")
    if kind in ("function", "method") and summary.split()[0].endswith("s") \
            and summary.split()[0].lower() not in {"process", "class", "address", "pass", "dismiss"} \
            and summary.split()[0][0].isupper() and len(summary.split()[0]) > 3:
        problems.append("summary should be imperative mood (e.g. 'Return', not 'Returns')")

    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        has_args = "Args:" in doc or "Parameters" in doc
        if has_args:
            missing = [p for p in param_names(node) if p not in doc]
            if missing:
                problems.append(f"parameters not documented: {', '.join(missing)}")
        elif param_names(node) and len(doc_lines) > 1:
            problems.append("multi-line docstring has no Args section for its parameters")
        if returns_value(node) and "Returns:" not in doc and "Yields:" not in doc \
                and "Return" not in summary and "Yield" not in summary and len(doc_lines) > 1:
            problems.append("function returns a value but docstring has no Returns section")
        if raises_explicitly(node) and "Raises:" not in doc and len(doc_lines) > 1:
            problems.append("function raises explicitly but docstring has no Raises section")
    return problems


def audit_file(path: Path, include_private: bool) -> list[dict]:
    """Return a list of issue dicts for ``path``."""
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines()
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        return [{"file": str(path), "line": exc.lineno or 0, "object": "<file>",
                 "issues": [f"syntax error: {exc.msg}"]}]

    issues: list[dict] = []

    def record(line: int, obj: str, problems: list[str]) -> None:
        if problems:
            issues.append({"file": str(path), "line": line, "object": obj, "issues": problems})

    doc = ast.get_docstring(tree, clean=True)
    if doc is None:
        if tree.body:
            record(1, "<module>", ["missing module docstring"])
    else:
        record(1, "<module>", check_docstring(tree, doc, lines, "module"))

    def visit(body: list[ast.stmt], prefix: str, in_class: bool) -> None:
        """Walk class and function definitions in ``body``."""
        for node in body:
            if isinstance(node, ast.ClassDef):
                qual = f"{prefix}{node.name}"
                if include_private or is_public(node.name):
                    d = ast.get_docstring(node, clean=True)
                    if d is None:
                        record(node.lineno, qual, ["missing class docstring"])
                    else:
                        record(node.lineno, qual, check_docstring(node, d, lines, "class"))
                visit(node.body, f"{qual}.", True)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if has_decorator(node, "overload"):
                    continue
                qual = f"{prefix}{node.name}"
                kind = "method" if in_class else "function"
                if include_private or is_public(node.name):
                    d = ast.get_docstring(node, clean=True)
                    if d is None:
                        record(node.lineno, qual, [f"missing {kind} docstring"])
                    else:
                        record(node.lineno, qual, check_docstring(node, d, lines, kind))

    visit(tree.body, "", False)
    return issues


def main() -> int:
    """Parse arguments, audit the files, print a report."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", help="Python files to audit")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    parser.add_argument("--include-private", action="store_true",
                        help="Also require docstrings on _private names")
    args = parser.parse_args()

    all_issues: list[dict] = []
    for name in args.files:
        all_issues.extend(audit_file(Path(name), args.include_private))

    if args.json:
        print(json.dumps(all_issues, indent=2, ensure_ascii=False))
    else:
        for item in all_issues:
            for problem in item["issues"]:
                print(f"{item['file']}:{item['line']}: {item['object']}: {problem}")
        print(f"\n{len(all_issues)} object(s) with issues in {len(args.files)} file(s)")
    return 1 if all_issues else 0


if __name__ == "__main__":
    sys.exit(main())
