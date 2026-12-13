"""Represent and render the checkers board."""
from __future__ import annotations

from typing import Iterator

from .move import Coord
from .models import  Color, Kind, Piece

BOARD_SIZE = 8


def in_bounds(pos: Coord) -> bool:
    """Return whether a coordinate lies on the board.

    Args:
        r: Row index.
        c: Column index.

    Returns:
        Whether the coordinate is within the board boundaries.
    """
    r, c = pos
    return 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE


def is_dark(pos: Coord) -> bool:
    """Return whether a square is playable.

    Args:
        r: Row index.
        c: Column index.

    Returns:
        Whether the square is dark.
    """
    r, c = pos
    return (r + c) % 2 == 1


_ASCII = {
    (Color.WHITE, Kind.MAN): "w",
    (Color.WHITE, Kind.KING): "W",
    (Color.BLACK, Kind.MAN): "b",
    (Color.BLACK, Kind.KING): "B",
}


class Board:
    """Store the pieces and provide operations on an 8-by-8 board.

    Attributes:
        grid: Rows of squares containing pieces or ``None``.
    """

    def __init__(self):
        """Initialize an empty board."""
        self.grid: list[list[Piece | None]] = [
            [None] * BOARD_SIZE for _ in range(BOARD_SIZE)
        ]

    def get(self, pos: Coord) -> Piece | None:
        """Return the piece at a coordinate, if present and in bounds.

        Args:
            r: Row index.
            c: Column index.

        Returns:
            The piece at the coordinate, or ``None``.
        """
        r, c = pos
        if in_bounds(r, c):
            return self.grid[r][c]
        return None

    def set(self, pos: Coord, piece: Piece | None) -> None:
        """Place or remove a piece on a playable square.

        Args:
            r: Row index.
            c: Column index.
            piece: Piece to place, or ``None`` to clear the square.

        Raises:
            ValueError: If the coordinate is out of bounds or not dark.
        """
        r, c = pos
        if not in_bounds(r, c):
            raise ValueError(f"Position ({r}, {c}) is out of bounds")
        if piece is not None and not is_dark(r, c):
            raise ValueError(f"Position ({r}, {c}) is not on a dark square")
        self.grid[r][c] = piece

    def is_empty(self, pos: Coord) -> bool:
        """Return whether a coordinate is in bounds and unoccupied.

        Args:
            r: Row index.
            c: Column index.

        Returns:
            Whether the coordinate is in bounds and empty.
        """
        r, c = pos
        return in_bounds(r, c) and self.grid[r][c] is None

    def pieces(self, color: Color | None = None) -> Iterator[tuple[Coord, Piece]]:
        """Yield occupied coordinates, optionally filtered by color.

        Args:
            color: Color to include, or ``None`` to include both colors.

        Yields:
            Each matching coordinate and its piece.
        """
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                p = self.grid[r][c]
                if p is not None and (color is None or p.color is color):
                    yield (r, c), p

    def setup_initial(self) -> None:
        """Reset the board to its standard starting position."""
        self.grid = [[None] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if not is_dark(r, c):
                    continue
                if r <= 2:
                    self.grid[r][c] = Piece(Color.BLACK)
                elif r >= 5:
                    self.grid[r][c] = Piece(Color.WHITE)

    def copy(self) -> Board:
        """Return an independent board with the same piece positions."""
        new = Board()
        new.grid = [row[:] for row in self.grid]  # piesele sunt imutabile
        return new

    def render_ascii(self) -> str:
        """Return a text representation of the board.

        Returns:
            The board with coordinates and one character per square.
        """
        header = "    a b c d e f g h"
        lines = [header]
        for r in range(BOARD_SIZE):
            cells = []
            for c in range(BOARD_SIZE):
                p = self.grid[r][c]
                cells.append(_ASCII[(p.color, p.kind)] if p else ("." if is_dark(r, c) else " "))
            n = BOARD_SIZE - r
            lines.append(f"{n} | " + " ".join(cells) + f" | {n}")
        lines.append(header)
        return "\n".join(lines)