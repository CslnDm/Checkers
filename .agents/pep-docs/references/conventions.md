# Documentation conventions

## PEP 257 essentials

- Triple double quotes, always: `"""Text."""`.
- One-liners: closing quotes on the same line, no blank lines around.
- Multi-line: summary line, blank line, details, closing quotes on their own line.
- Summary line: imperative mood ("Return the move list", not "Returns..."),
  ends with a period, fits on one line.
- Document every public module, class, function, method and `__init__`
  (put constructor parameters in the class docstring or in `__init__`, not both).
- Private names (`_x`) only when the logic is non-obvious.
- Do not repeat the signature in the docstring ("move(a, b) -> ...").
- Properties: document in the getter, describe the value, not "Get the...".

## Google-style sections (default)

```python
def apply_move(board: Board, move: Move) -> Board:
    """Return a new board with ``move`` applied.

    Captured pieces are removed and the piece is promoted when it reaches
    the last row.

    Args:
        board: Position before the move.
        move: Move to apply; must be legal for ``board``.

    Returns:
        The resulting position. ``board`` is not modified.

    Raises:
        IllegalMoveError: If ``move`` is not legal for ``board``.
    """
```

Rules: `Args:` lists every parameter except `self`/`cls`, in signature order,
including `*args`/`**kwargs`. `Returns:`/`Yields:` only when something is
returned. `Raises:` only for exceptions raised deliberately by the function
itself. Add `Example:` only for non-obvious public API.

## Module docstring

One summary line, then (if useful) a short paragraph on responsibility and the
main public names. No change logs, no author/date headers.

## Class docstring

Summary, then purpose and invariants. Add `Attributes:` for public attributes
that are not obvious from `__init__`.

## PEP 484 type hints (only when requested or already used)

- Use built-in generics on Python 3.9+ (`list[int]`), `typing.List` on older.
- `X | None` on 3.10+, otherwise `Optional[X]`.
- Annotate public signatures first; never change defaults or logic.
- If hints are present, do not repeat types in the `Args:` section.

## PEP 8 documentation rules

- Comments and docstring lines <= 72 characters (docstrings) / 79 (code); follow
  the project's configured limit if there is one (`pyproject.toml`, `setup.cfg`,
  `.flake8`).
- Comments explain *why*, not *what*; no commented-out code.
- Block comments start with `# ` and a capital letter; inline comments are
  separated by two spaces.
- Do not touch existing comments unless they contradict the code.

## Tests

Module docstring saying what is covered; a one-line docstring on a test only
when the function name does not make the checked behavior obvious.
