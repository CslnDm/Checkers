"""Define coordinates and immutable checkers moves."""
from __future__ import annotations

from dataclasses import dataclass

from .models import Piece

# (row, column), with row 0 at the top and row 7 at the bottom.
Coord = tuple[int, int]


@dataclass(frozen=True)
class Move:
    """Represent an immutable move, including a future multi-step path.

    Attributes:
        path: Ordered coordinates traversed by the moving piece.
        captured: Coordinates and exact pieces removed by this move.
    """

    path: tuple[Coord, ...]
    captured: tuple[tuple[Coord, Piece], ...] = ()

    def __post_init__(self) -> None:
        """Validate the immutable path and captured-piece data.

        Raises:
            TypeError: If path or captured-piece data is not tuple-based.
            ValueError: If a coordinate is malformed or the path is too short.
        """
        if not isinstance(self.path, tuple):
            raise TypeError("path must be a tuple of coordinates")
        if len(self.path) < 2:
            raise ValueError("path must contain at least two coordinates (start and end)")
        if any(not _is_coord(pos) for pos in self.path):
            raise ValueError("every path item must be a pair of integer coordinates")
        if not isinstance(self.captured, tuple):
            raise TypeError("captured must be a tuple of coordinate-piece pairs")
        for item in self.captured:
            if (
                not isinstance(item, tuple)
                or len(item) != 2
                or not _is_coord(item[0])
                or not isinstance(item[1], Piece)
            ):
                raise ValueError("each captured item must contain a coordinate and Piece")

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
        """Return the starting coordinate as an alias for ``start``."""
        return self.start

    @property
    def to_pos(self) -> Coord:
        """Return the final coordinate as an alias for ``end``."""
        return self.end

    @property
    def is_capture(self) -> bool:
        """Return whether the move captures at least one piece."""
        return bool(self.captured)


def _is_coord(value: object) -> bool:
    """Return whether a value is a pair of integer coordinates."""
    return (
        isinstance(value, tuple)
        and len(value) == 2
        and all(isinstance(part, int) for part in value)
    )