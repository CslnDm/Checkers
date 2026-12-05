"""Represents a piece in the game of checkers"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

class Color(Enum):
    WHITE = "white"
    BLACK = "black"

    @property
    def opponent(self):
        return Color.WHITE if self == Color.BLACK else Color.BLACK

    @property
    def forward(self) -> int:
        """Returns the direction of movement for the piece"""
        # alb urca (-1), negru coboara (1)
        return -1 if self is Color.WHITE else 1

class Kind(Enum):
    MAN = "man"
    KING = "king"

"""Represents an immutable piece"""
@dataclass(frozen=True)
class Piece:
    color: Color
    kind: Kind = Kind.MAN
