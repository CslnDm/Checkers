"""Generate checkers moves for the currently implemented rules."""
from __future__ import annotations

from .board import Board, in_bounds
from .move import  Coord, Move
from .models import Color, Kind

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

def _promotes(piece: Piece, end: Coord) -> bool:
    """Return whether a man of this color reaches its promotion row at ``end``.

    Args:
        piece: Piece making the move.
        end: Destination square.

    Returns:
        True for a man landing on the last row, False otherwise.
    """
    return piece.kind is Kind.MAN and end[0] == piece.color.promotion_row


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

def _man_captures(board: Board, pos: Coord) -> list[Move]:
    """Generate single captures for a man, in all four diagonal directions.

    Args:
        board: Position containing the man.
        pos: Coordinate of the man.

    Returns:
        One move per enemy piece that can be jumped, including backwards.
    """
    piece = board.get(pos)
    if piece is None or piece.kind is not Kind.MAN:
        return []
    
    moves: list[Move] = []
    r, c = pos
    for dr, dc in ALL_DIRS:
        mr, mc = r + dr, c + dc  # coordonatele piesei de capturat
        lr, lc = r + 2 * dr, c + 2 * dc # coordonatele patratului de aterizare

        if not in_bounds(mr, mc) or not in_bounds(lr, lc):
            continue # piesa de capturat sau patratul de aterizare sunt in afara tablei
        
        victim = board.get(mr, mc)
        if victim in None or victim.color == piece.color:
            continue # nu exista piesa de capturat sau este a jucatorului curent
        
        if board.is_empty(lr, lc):
            moves.append(
                Move(((r, c), (lr, lc)), captured=(((mr, mc), victim),),
                         promoted=_promotes(piece, (lr, lc)))
                )
        return moves
    
def captures(board: Board, color: Color) -> list[Move]:
    """Return every capture currently available to a color.

    Args:
        board: Position from which to generate moves.
        color: Color whose pieces may capture.

    Returns:
        Capturing moves for the color (men only until Phase 3).
    """
    moves: list[Move] = []
    for pos, _ in board.pieces(color):
        moves.extend(_man_captures(board, pos))
    return moves

def legal_moves(board: Board, color: Color) -> list[Move]:
    """Return the legal moves for a color.

    If any capture exists, only captures are legal (forced capture); 
    the player may choose any of them.

    Args:
        board: Position from which to generate moves.
        color: Color whose pieces may move.

    Returns:
        Captures when available, otherwise non-capturing moves.
    """
    forced = captures(board, color)
    if forced:
        return forced
    moves: list[Move] = []
    for pos, _ in board.pieces(color):
        moves.extend(_simple_moves(board, pos))
    return moves