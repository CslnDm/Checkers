from __future__ import annotations

from typing import Iterator

from .move import Coord
from .piece import Color, Kind, Piece

BOARD_SIZE = 8

def in_bounds(r: int, c: int) -> bool:
    return 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE

"""Returns True if the square at (r, c) is dark"""
def is_dark(r: int, c: int) -> bool:
    return (r + c) % 2 == 1


_ASCII = {
    (Color.WHITE, Kind.MAN): "w",
    (Color.WHITE, Kind.KING): "W",
    (Color.BLACK, Kind.MAN): "b",
    (Color.BLACK, Kind.KING): "B",
}

class Board:
    def __init__(self):
        self.grid: list[list[Piece | None]] = [
            [None] * BOARD_SIZE for _ in range(BOARD_SIZE)
        ]

    def get(self, r: int, c: int) -> Piece | None:
        if in_bounds(r, c):
            return self.grid[r][c]
        return None

    def set(self, r: int, c: int, piece: Piece | None) -> None:
        if not in_bounds(r, c):
            raise ValueError(f"Position ({r}, {c}) is out of bounds")
        if piece is not None and not is_dark(r, c):
            raise ValueError(f"Position ({r}, {c}) is not on a dark square")
        self.grid[r][c] = piece

    def is_empty(self, r: int, c: int) -> bool:
        return in_bounds(r, c) and self.grid[r][c] is None

    def pieces(self, color: Color | None = None) -> Iterator[tuple[Coord, Piece]]:
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                p = self.grid[r][c]
                if p is not None and (color is None or p.color is color):
                    yield (r, c), p

    def setup_initial(self) -> None:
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
        new = Board()
        new.grid = [row[:] for row in self.grid]  # piesele sunt imutabile
        return new

    def render_ascii(self) -> str:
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