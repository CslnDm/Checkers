"""Generate checkers moves for the currently implemented rules."""
from __future__ import annotations

from .board import Board, in_bounds
from .move import Coord, Move
from .piece import Color, Kind

#TODO: adaugarea capturilor si capturilor obligatorii

ALL_DIRS = ((-1, -1), (-1, 1), (1, -1), (1, 1))


def forward_dirs(color: Color) -> tuple[Coord, ...]:
    """Return the forward diagonal directions for a color.

    Args:
        color: Color whose forward direction is requested.

    Returns:
        The two forward diagonal offsets.
    """
    return ((color.forward, -1), (color.forward, 1))


def _simple_moves(board: Board, pos: Coord) -> list[Move]:
    """Generate non-capturing moves for one piece.

    Men move one square forward, while kings slide along open diagonals.

    Args:
        board: Position containing the piece.
        pos: Coordinate of the piece to move.

    Returns:
        Available non-capturing moves from ``pos``.
    """
    r, c = pos
    piece = board.get(r, c)
    if piece is None:
        return []
    moves: list[Move] = []
    if piece.kind is Kind.MAN:
        for dr, dc in forward_dirs(piece.color):
            nr, nc = r + dr, c + dc
            if board.is_empty(nr, nc):
                moves.append(Move(((r, c), (nr, nc))))
    else:  # rege zburător: alunecă până la prima piesă
        for dr, dc in ALL_DIRS:
            nr, nc = r + dr, c + dc
            while in_bounds(nr, nc) and board.is_empty(nr, nc):
                moves.append(Move(((r, c), (nr, nc))))
                nr, nc = nr + dr, nc + dc
    return moves


def legal_moves(board: Board, color: Color) -> list[Move]:
    """Return the moves currently implemented for a color.

    Args:
        board: Position from which to generate moves.
        color: Color whose pieces may move.

    Returns:
        Generated non-capturing moves for the color.
    """
    moves: list[Move] = []
    for pos, _ in board.pieces(color):
        moves.extend(_simple_moves(board, pos))
    #TODO: daca exista capturi, returnam doar capturile
    return moves