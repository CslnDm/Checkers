"""Define coordinates and immutable checkers moves."""
from __future__ import annotations

from dataclasses import dataclass

from .models import Piece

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
    captured: tuple[tuple[Coord, Piece], ...] = ()
    promoted: bool = False
    
    def __post_init__(self) -> None:
        if len(self.path) < 2:
            raise ValueError("path must contain at least two coordinates (start and end)")
   
    @property
    def start(self) -> Coord:
        """Return the starting coordinate of the move."""
        return self.path[0]

    @property
    def end(self) -> Coord:
        """Return the final coordinate of the move."""
        return self.path[-1]
    
    @property
    def from_pos(self) -> Coord:
        """Alias for 'start'
        Return the starting coordinate of the move."""
        return self.path[0]

    @property
    def to_pos(self) -> Coord:
        """Alias for 'end'
        Return the final coordinate of the move."""
        return self.path[-1]
    
    @property
    def is_capture(self) -> bool:
        """Return True if the move captures any pieces."""
        return bool(self.captured)