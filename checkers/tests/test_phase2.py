"""Test move generation and game-state behavior."""
from __future__ import annotations

import copy
import random

import pytest

from core.board import Board
from core.game import Game
from core.models import Color, Kind, Piece
from core.move import Move
from core.rules import captures, legal_moves


def make_game(
    pieces: tuple[tuple[tuple[int, int], Piece], ...],
    current_turn: Color = Color.WHITE,
) -> Game:
    """Create a game from a small explicit position."""
    board = Board()
    for pos, piece in pieces:
        board.set(pos, piece)
    return Game(board, current_turn)


def state(game: Game) -> tuple[list[list[Piece | None]], Color, list[Move]]:
    """Return a deep snapshot of the observable game state."""
    return copy.deepcopy(game.board.grid), game.current_turn, copy.deepcopy(game.history)


def test_initial_position_has_seven_moves_for_each_player():
    game = Game.new()

    assert len(game.get_legal_moves(Color.WHITE)) == 7
    assert len(game.get_legal_moves(Color.BLACK)) == 7
    assert not game.is_game_over()
    assert game.winner() is None


def test_men_move_forward_only_for_both_colors():
    white = Board()
    white.set((4, 3), Piece(Color.WHITE))
    black = Board()
    black.set((3, 2), Piece(Color.BLACK))

    assert {move.end for move in legal_moves(white, Color.WHITE)} == {
        (3, 2),
        (3, 4),
    }
    assert {move.end for move in legal_moves(black, Color.BLACK)} == {
        (4, 1),
        (4, 3),
    }


def test_capture_is_mandatory_across_all_of_players_pieces():
    game = make_game(
        (
            ((5, 0), Piece(Color.WHITE)),
            ((5, 4), Piece(Color.WHITE)),
            ((4, 1), Piece(Color.BLACK)),
        )
    )

    moves = game.get_legal_moves(Color.WHITE)

    assert moves == [
        Move(((5, 0), (3, 2)), captured=(((4, 1), Piece(Color.BLACK)),))
    ]
    assert all(move.is_capture for move in moves)


@pytest.mark.parametrize(
    ("mover", "start", "victim_pos", "landing", "victim_color"),
    [
        (Color.WHITE, (3, 2), (4, 3), (5, 4), Color.BLACK),
        (Color.BLACK, (4, 3), (3, 2), (2, 1), Color.WHITE),
    ],
)
def test_man_can_capture_backward(
    mover: Color,
    start: tuple[int, int],
    victim_pos: tuple[int, int],
    landing: tuple[int, int],
    victim_color: Color,
):
    game = make_game(
        (
            (start, Piece(mover)),
            (victim_pos, Piece(victim_color)),
        ),
        mover,
    )

    move = game.get_legal_moves()[0]

    assert move.path == (start, landing)
    assert move.captured == ((victim_pos, Piece(victim_color)),)


def test_capture_cannot_jump_own_piece_or_land_on_an_occupied_square():
    own_piece = Board()
    own_piece.set((5, 0), Piece(Color.WHITE))
    own_piece.set((4, 1), Piece(Color.WHITE))

    empty_victim = Board()
    empty_victim.set((5, 0), Piece(Color.WHITE))

    blocked_landing = Board()
    blocked_landing.set((5, 0), Piece(Color.WHITE))
    blocked_landing.set((4, 1), Piece(Color.BLACK))
    blocked_landing.set((3, 2), Piece(Color.WHITE))

    assert captures(own_piece, Color.WHITE) == []
    assert captures(empty_victim, Color.WHITE) == []
    assert captures(blocked_landing, Color.WHITE) == []


@pytest.mark.parametrize(
    ("color", "start"),
    [(Color.WHITE, (0, 1)), (Color.BLACK, (7, 0))],
)
def test_man_at_forward_edge_has_no_out_of_bounds_moves(color: Color, start):
    board = Board()
    board.set(start, Piece(color))

    assert legal_moves(board, color) == []


@pytest.mark.parametrize(
    ("color", "start", "victim"),
    [
        (Color.WHITE, (1, 0), (0, 1)),
        (Color.BLACK, (6, 7), (7, 6)),
    ],
)
def test_edge_capture_does_not_land_outside_the_board(color, start, victim):
    board = Board()
    board.set(start, Piece(color))
    board.set(victim, Piece(color.opponent))

    assert captures(board, color) == []


def test_board_rejects_light_squares_and_piece_is_blocked_by_own_pieces():
    with pytest.raises(ValueError):
        Board().set((0, 0), Piece(Color.WHITE))

    board = Board()
    board.set((4, 3), Piece(Color.WHITE))
    board.set((3, 2), Piece(Color.WHITE))
    board.set((3, 4), Piece(Color.WHITE))

    assert all(move.start != (4, 3) for move in legal_moves(board, Color.WHITE))


def test_legal_moves_are_unique_pure_and_available_for_either_player():
    game = Game.new()
    before = state(game)

    white_moves = game.get_legal_moves(Color.WHITE)
    black_moves = game.get_legal_moves(Color.BLACK)

    assert len(white_moves) == len(set(white_moves))
    assert len(black_moves) == len(set(black_moves))
    assert white_moves and black_moves
    assert state(game) == before


def test_move_supports_immutable_multi_step_paths_and_multiple_captures():
    move = Move(
        ((5, 0), (3, 2), (1, 4)),
        captured=(
            ((4, 1), Piece(Color.BLACK)),
            ((2, 3), Piece(Color.BLACK, Kind.KING)),
        ),
    )

    assert move.start == (5, 0)
    assert move.end == (1, 4)
    assert move.is_capture
    assert len({move}) == 1
    with pytest.raises(AttributeError):
        move.path = ((5, 0), (4, 1))  # type: ignore[misc]
    with pytest.raises(ValueError, match="at least two"):
        Move(((5, 0),))


def test_apply_move_records_history_and_alternates_turns():
    game = Game.new()
    white_move = game.get_legal_moves()[0]
    game.apply_move(white_move)
    black_move = game.get_legal_moves()[0]
    game.apply_move(black_move)

    assert game.current_turn is Color.WHITE
    assert game.history == [white_move, black_move]


def test_illegal_move_leaves_board_turn_and_history_unchanged():
    game = Game.new()
    before = state(game)

    with pytest.raises(ValueError):
        game.apply_move(Move(((5, 0), (3, 2))))

    assert state(game) == before


def test_move_from_the_player_out_of_turn_is_rejected():
    game = Game.new()
    black_move = game.get_legal_moves(Color.BLACK)[0]
    before = state(game)

    with pytest.raises(ValueError, match="Illegal move"):
        game.apply_move(black_move)

    assert state(game) == before


def test_move_to_light_square_is_rejected_without_state_change():
    game = Game.new()
    before = state(game)

    with pytest.raises(ValueError):
        game.apply_move(Move(((5, 0), (4, 0))))

    assert state(game) == before


def test_apply_and_undo_capture_restore_the_exact_captured_piece():
    captured_king = Piece(Color.BLACK, Kind.KING)
    game = make_game(
        (
            ((5, 0), Piece(Color.WHITE)),
            ((4, 1), captured_king),
        )
    )
    before = state(game)
    capture = game.get_legal_moves()[0]

    game.apply_move(capture)
    assert game.board.get((4, 1)) is None
    assert game.undo_move() == capture

    assert state(game) == before
    assert game.board.get((4, 1)) == captured_king


def test_undo_restores_exact_state_after_five_moves():
    game = Game.new()
    before = state(game)

    for _ in range(5):
        game.apply_move(game.get_legal_moves()[0])
    for _ in range(5):
        game.undo_move()

    assert state(game) == before


def test_undo_on_empty_history_raises_index_error_without_state_change():
    game = Game.new()
    before = state(game)

    with pytest.raises(IndexError, match="No move to undo"):
        game.undo_move()

    assert state(game) == before


def test_game_board_property_cannot_mutate_the_game_position_directly():
    game = Game.new()
    snapshot = game.board
    snapshot.set((5, 0), None)

    assert game.board.get((5, 0)) == Piece(Color.WHITE)


def test_game_ends_when_last_opponent_piece_is_captured():
    game = make_game(
        (
            ((3, 2), Piece(Color.WHITE)),
            ((2, 1), Piece(Color.BLACK)),
        )
    )
    game.apply_move(game.get_legal_moves()[0])

    assert game.is_game_over()
    assert game.winner() is Color.WHITE


def test_game_ends_when_player_to_move_is_blocked():
    game = make_game(
        (
            ((0, 1), Piece(Color.WHITE)),
            ((2, 3), Piece(Color.BLACK)),
        )
    )

    assert game.is_game_over()
    assert game.winner() is Color.BLACK


def test_random_game_preserves_forced_capture_until_end_or_move_limit():
    rng = random.Random(42)
    game = Game.new()
    move_limit = 300

    for _ in range(move_limit):
        if game.is_game_over():
            break
        board = game.board
        available_captures = captures(board, game.current_turn)
        moves = game.get_legal_moves()
        assert moves
        if available_captures:
            assert all(move.is_capture for move in moves)
            assert set(moves) == set(available_captures)
        game.apply_move(rng.choice(moves))

    assert game.is_game_over() or len(game.history) == move_limit
