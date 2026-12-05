---
name: pep-docs
description: Generate or fix PEP-compliant documentation (PEP 257 docstrings, PEP 484 type hints, PEP 8 comment/docstring style) for Python files that are new or modified on a git branch, or for the whole project. The scope MUST be stated by the user on every use ("branch" or "proiect"/"project"); if it is missing, ask before doing anything. Use this skill whenever the user asks for documentatie PEP, docstrings, documentarea codului Python, "documenteaza fisierele noi/modificate", "documenteaza branch-ul", "documenteaza tot proiectul", PEP 257/PEP 8/PEP 484 compliance, or wants missing docstrings added before a merge or PR, even if they do not say "PEP" explicitly.
---

# pep-docs

Adds and repairs documentation in Python source files so that it follows
PEP 257 (docstrings), PEP 484 (type hints, only when requested or already used
in the file) and the documentation parts of PEP 8 (comments, line length).
It never changes program behavior.

## Step 0 - the scope is mandatory

The user must say, on every invocation, which scope to use:

| Scope | Meaning |
|-------|---------|
| `branch` | Python files **added or modified** on the current branch versus a base branch (committed, uncommitted and untracked changes) |
| `project` | **All** Python files of the project |

If the request does not state the scope, ask exactly one question
("Pe branch (fisiere noi/modificate) sau pe tot proiectul?") and stop until
answered. Never assume a scope from an earlier run.

For `branch`, the base defaults to the first of `origin/main`, `origin/master`,
`main`, `master`, `origin/develop`, `develop`. If the user names a base, use it.
Report which base was used.

## Step 1 - collect files

```bash
python <skill>/scripts/list_files.py --scope branch [--base <branch>] [--root <repo>]
python <skill>/scripts/list_files.py --scope project [--root <repo>]
```

The script lists `.py` files only and skips virtualenvs, caches, build output
and `node_modules`. Show the user the list (path + status) and the count. For
`project` scope with more than ~25 files, work package by package and report
progress after each package.

Tests (`test_*.py`, `tests/`) get documentation too, but at the lightweight
level: module docstring plus a one-line docstring per test only when the test
name does not already say what it checks.

## Step 2 - audit (read-only)

```bash
python <skill>/scripts/audit_docstrings.py <files...>
```

This reports missing module/class/function/method docstrings, summary-line
problems, quote style, and parameters/returns/raises that the code implies but
the docstring omits. Use the output as the work list; the script has false
positives (for example imperative-mood detection), so apply judgment.

## Step 3 - decide conventions before writing

Detect from the existing code, in this order, and only ask the user if there is
nothing to detect:

1. **Docstring language** - match existing docstrings/comments (Romanian vs
   English). If none exist, ask once; default to English.
2. **Section style** - Google style (`Args:`, `Returns:`, `Raises:`) unless the
   project already uses NumPy or reST style; then follow the project.
3. **Type hints** - if the file already uses annotations, keep them consistent
   and add missing ones. If it has none, do **not** add them unless the user
   asked; describe types in the docstring instead.

Read `references/conventions.md` for the exact rules and examples.

## Step 4 - write the documentation

For each file, in order:

1. Read the whole file first so docstrings describe what the code really does.
2. Add or fix the module docstring, then classes, then functions/methods.
3. In files with status `modified`, document **every** public object that is
   missing or has a non-compliant docstring - not only the touched lines -
   unless the user asked for changed code only.
4. Edit with minimal diffs (`str_replace`). Do not reformat code, reorder
   imports, rename anything or touch logic.
5. Never invent behavior. If intent is unclear from the code, write what the
   code does and mark the doubt in the final report instead of guessing.
6. Keep docstrings proportionate: one line for trivial functions, full
   sections for non-trivial public API.

## Step 5 - verify

```bash
python <skill>/scripts/audit_docstrings.py <files...>      # should report nothing real
python -m py_compile <files...>                            # still valid Python
git diff --stat                                            # only docs changed
```

If the project has tests, run them. If `pydocstyle`, `ruff` (rule set `D`) or
`flake8` are configured in the project, run them too and fix what they flag.

## Step 6 - report

Reply briefly with: scope and base used, number of files processed, counts of
docstrings added/fixed, files skipped and why, and a short list of places where
intent was unclear. Do not paste the full diff.

## Hard rules

- Scope stated by the user every time; never default silently.
- Documentation-only changes: no behavior, naming or formatting changes.
- Do not commit, push, or switch branches unless asked.
- Do not document third-party or generated code (`migrations/`, vendored
  folders); mention it in the report instead.
