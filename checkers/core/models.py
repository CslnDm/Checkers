"""Define piece colors, ranks, and immutable checkers pieces."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Color(Enum):
    """Identify a player's color."""

    WHITE = "white"
    BLACK = "black"

    @property
    def opponent(self) -> Color:
        """Return the opposing color."""
        return Color.WHITE if self == Color.BLACK else Color.BLACK

    @property
    def forward(self) -> int:
        """Return the forward row direction for this color.

        Returns:
            ``-1`` for white and ``1`` for black.
        """
        # alb urca (-1), negru coboara (1)
        return -1 if self is Color.WHITE else 1
    
    @property
    def promotion_row(self) -> int:
        """Return the row index where men of this color are promoted.

        Returns:
            ``0`` for white and ``7`` for black.
        """
        return 0 if self is Color.WHITE else 7


class Kind(Enum):
    """Identify a piece's rank."""

    MAN = "man"
    KING = "king"


@dataclass(frozen=True)
class Piece:
    """Represent an immutable piece.

    Attributes:
        color: Player who owns the piece.
        kind: Rank of the piece.
    """

    color: Color
    kind: Kind = Kind.MAN


