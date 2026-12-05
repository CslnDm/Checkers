from __future__ import annotations

from .board import Board, in_bounds
from .move import Coord, Move
from .piece import Color, Kind

#TODO: adaugarea capturilor si capturilor obligatorii

ALL_DIRS = ((-1, -1), (-1, 1), (1, -1), (1, 1))

def forward_dirs(color: Color) -> tuple[Coord, ...]:
    """Returns the forward directions for a piece of the given color. """
    return ((color.forward, -1), (color.forward, 1))

def _simple_moves(board: Board, pos: Coord) -> list[Move]:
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
    moves: list[Move] = []
    for pos, _ in board.pieces(color):
        moves.extend(_simple_moves(board, pos))
    #TODO: daca exista capturi, returnam doar capturile
    return moves