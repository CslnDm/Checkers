"""Test board setup, square validation, copying, and piece immutability."""
import pytest

from core.board import Board, is_dark
from core.models import Color, Kind, Piece


def test_is_dark_a1_corner():
    assert is_dark((7, 0))
    assert not is_dark((0, 0))


def test_initial_setup_counts_and_squares():
    b = Board()
    b.setup_initial()
    white = list(b.pieces(Color.WHITE))
    black = list(b.pieces(Color.BLACK))
    assert len(white) == 12 and len(black) == 12
    assert all(is_dark(pos) for pos, _ in white + black)
    assert all(pos[0] >= 5 for pos, _ in white)
    assert all(pos[0] <= 2 for pos, _ in black)


def test_middle_rows_empty():
    b = Board()
    b.setup_initial()
    assert all(b.get((r, c)) is None for r in (3, 4) for c in range(8))


def test_cannot_place_on_light_square():
    with pytest.raises(ValueError):
        Board().set((0, 0), Piece(Color.WHITE))


def test_copy_is_independent():
    b = Board()
    b.setup_initial()
    c = b.copy()
    c.set((5, 0), None)
    assert b.get((5, 0)) == Piece(Color.WHITE)


def test_piece_is_frozen():
    with pytest.raises(Exception):
        Piece(Color.WHITE).kind = Kind.KING  # type: ignore[misc]