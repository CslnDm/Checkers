"""Test basic man moves, blocking, and flying-king movement."""
from core.board import Board
from core.models import Color, Kind, Piece
from core.rules import legal_moves


def test_center_man_has_two_moves_edge_has_one():
    b = Board()
    b.set((4, 3), Piece(Color.WHITE))
    assert len(legal_moves(b, Color.WHITE)) == 2
    b = Board()
    b.set((4, 7), Piece(Color.WHITE))
    assert len(legal_moves(b, Color.WHITE)) == 1


def test_man_blocked_by_occupied_square():
    b = Board()
    b.set((4, 3), Piece(Color.WHITE))
    b.set((3, 2), Piece(Color.BLACK))
    b.set((3, 4), Piece(Color.WHITE))
    b.set((2, 1), Piece(Color.WHITE))
    assert all(m.start != (4, 3) for m in legal_moves(b, Color.WHITE))


def test_flying_king_slides():
    b = Board()
    b.set((4, 3), Piece(Color.WHITE, Kind.KING))
    ends = {m.end for m in legal_moves(b, Color.WHITE)}
    assert (0, 7) in ends and (7, 0) in ends and (1, 0) in ends