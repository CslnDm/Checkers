"""Manage a checkers position and the active player's turn."""
from __future__ import annotations

from .board import Board
from .move import Move
from .models import Color
from .rules import legal_moves


class Game:
    """Represent a game state.

    Attributes:
        board: Defensive snapshot of the current board.
        current_turn: Color whose turn it is to move.
        history: Moves applied so far, oldest first.

    The public ``board`` property returns a snapshot. All changes to the game
    position must be made through ``apply_move`` or ``undo_move``.
    """

    current_turn: Color = Color.WHITE
    history: list[Move]
    _board: Board

    def __init__(
        self,
        board: Board | None = None,
        current_turn: Color = Color.WHITE,
        history: list[Move] | None = None,
    ) -> None:
        """Create a game from a board snapshot and optional move history.

        Args:
            board: Starting position, or an empty board when omitted.
            current_turn: Player who moves first from this state.
            history: Existing moves to copy into the game.
        """
        self._board = board.copy() if board is not None else Board()
        self.current_turn = current_turn
        self.history = list(history) if history is not None else []

    @property
    def board(self) -> Board:
        """Return a defensive copy of the current board."""
        return self._board.copy()

    @property
    def turn(self) -> Color:
        """Return the active player as a compatibility alias."""
        return self.current_turn

    @turn.setter
    def turn(self, color: Color) -> None:
        """Set the active player through the compatibility alias.

        Args:
            color: Player whose turn it is.
        """
        self.current_turn = color

    @classmethod
    def new(cls) -> Game:
        """Create a game with pieces in their initial positions."""
        game = cls()
        game._board.setup_initial()
        return game

    def get_legal_moves(self, player: Color | None = None) -> list[Move]:
        """Return unique legal moves for the requested player.

        Args:
            player: Player to query, or the current player when omitted.

        Returns:
            Legal moves without changing the game state.
        """
        return legal_moves(
            self._board,
            self.current_turn if player is None else player,
        )

    def legal_moves(self) -> list[Move]:
        """Return legal moves for the active player.

        Returns:
            Available moves for the current player.
        """
        return self.get_legal_moves()

    def apply_move(self, move: Move) -> None:
        """Apply a legal move, record it, and switch the active player.

        Args:
            move: Move to apply.

        Raises:
            ValueError: If the move is not legal for the active player.
        """
        if not isinstance(move, Move) or move not in self.get_legal_moves():
            raise ValueError(f"Illegal move: {move}")

        piece = self._board.get(move.start)
        if piece is None:
            raise ValueError(f"No piece at move start: {move.start}")

        candidate = self._board.copy()
        candidate.set(move.start, None)
        for captured_pos, captured_piece in move.captured:
            if candidate.get(captured_pos) != captured_piece:
                raise ValueError(f"Captured piece changed at {captured_pos}")
            candidate.set(captured_pos, None)
        candidate.set(move.end, piece)

        self.history.append(move)
        self._board = candidate
        self.current_turn = self.current_turn.opponent

    def apply(self, move: Move) -> None:
        """Apply a move using the legacy method name.

        Args:
            move: Move to apply.

        Raises:
            ValueError: If the move is not legal for the active player.
        """
        self.apply_move(move)

    def undo_move(self) -> Move:
        """Undo the latest move and restore the prior game state.

        Returns:
            The move that was undone.

        Raises:
            IndexError: If there is no move to undo.
        """
        if not self.history:
            raise IndexError("No move to undo")

        move = self.history[-1]
        piece = self._board.get(move.end)
        if piece is None:
            raise ValueError(f"No piece at move end: {move.end}")

        candidate = self._board.copy()
        candidate.set(move.end, None)
        candidate.set(move.start, piece)
        for captured_pos, captured_piece in move.captured:
            candidate.set(captured_pos, captured_piece)

        self.history.pop()
        self._board = candidate
        self.current_turn = self.current_turn.opponent
        return move

    def undo(self) -> Move:
        """Undo one move using the legacy method name.

        Returns:
            The move that was undone.

        Raises:
            IndexError: If there is no move to undo.
        """
        return self.undo_move()

    def is_game_over(self) -> bool:
        """Return whether the active player has no pieces or legal moves.

        Returns:
            Whether the game has ended for the player whose turn it is.
        """
        has_pieces = any(self._board.pieces(self.current_turn))
        return not has_pieces or not self.get_legal_moves(self.current_turn)

    def winner(self) -> Color | None:
        """Return the color of the winning player, if any.

        Returns:
            The color of the player who has won, or ``None`` if the game is not over.
        """
        if not self.is_game_over():
            return None
        return self.current_turn.opponent

    def copy(self) -> Game:
        """Return an independent copy of the current game state."""
        return Game(self._board, self.current_turn, self.history)