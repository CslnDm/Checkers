"""Test game initialization, move application, and state copying."""
import pytest

from core.game import Game
from core.move import Move
from checkers.core.models import Color, Piece


def test_new_game_white_first_seven_moves():
    g = Game.new()
    assert g.turn is Color.WHITE
    assert len(g.legal_moves()) == 7


def test_apply_moves_piece_and_switches_turn():
    g = Game.new()
    g.apply(Move(((5, 0), (4, 1))))
    assert g.board.get(5, 0) is None
    assert g.board.get(4, 1) == Piece(Color.WHITE)
    assert g.turn is Color.BLACK


def test_apply_illegal_raises():
    with pytest.raises(ValueError):
        Game.new().apply(Move(((5, 0), (3, 2))))


def test_copy_is_independent():
    g = Game.new()
    c = g.copy()
    c.apply(c.legal_moves()[0])
    assert g.turn is Color.WHITE
    assert len(list(g.board.pieces(Color.WHITE))) == 12
    assert g.board.grid != c.board.grid