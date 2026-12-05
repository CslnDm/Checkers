"""Define coordinates and immutable checkers moves."""
from __future__ import annotations

from dataclasses import dataclass

# (row, col)
# row 0 = sus, row 7 = jos
Coord = tuple[int, int] 

@dataclass(frozen=True)
class Move:
    """Describe a move's path and any pieces captured along it.

    Attributes:
        path: Ordered coordinates traversed by the moving piece.
        captured: Coordinates of captured pieces, if any.
    """

    # traseul unei piese
    path: tuple[Coord, ...]
    # coordonatele pieselor capturate pe drum (poate fi si e gol initial)
    captured: tuple[Coord, ...] = ()

    @property
    def start(self) -> Coord:
        """Return the starting coordinate of the move."""
        return self.path[0]

    @property
    def end(self) -> Coord:
        """Return the final coordinate of the move."""
        return self.path[-1]