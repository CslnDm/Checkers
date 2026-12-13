"""Manage a checkers position and the active player's turn."""
from __future__ import annotations

from dataclasses import dataclass, field

from .board import Board
from .move import Move
from .models import Color, Kind
from .rules import legal_moves

@dataclass
class Game:
    """Represent a game state.

    Attributes:
        board: Current board position.
        turn: Color whose turn it is to move.
        history: Moves applied so far, oldest first.
    """

    board: Board = field(default_factory=Board)
    turn: Color = Color.WHITE
    history: list[Move] = field(default_factory=list)

    @classmethod
    def new(cls) -> Game:
        """Create a game with pieces in their initial positions."""
        game = cls()
        game.board.setup_initial()
        return game

    def legal_moves(self) -> list[Move]:
        """Return legal moves for the player whose turn it is.

        Returns:
            Available moves for the current player.
        """
        return legal_moves(self.board, self.turn)

    def apply(self, move: Move) -> None:
        """Apply a legal move and switch the active player.

        Args:
            move: Move to apply.

        Raises:
            ValueError: If the move is not currently legal.
        """
        if move not in self.legal_moves():
            raise ValueError(f"Ilegal move: {move}")
        
        (sr, sc), (er, ec) = move.start, move.end
        piece = self.board.get(sr, sc)
        self.board.set(sr, sc, None)
        
        for cr, cc in move.captured:  # TODO: la moment e gol, urmeaza de ocupat si de el
            self.board.set(cr, cc, None)
            
        self.board.set(er, ec, piece)  # TODO: promovare cu dataclasses.replace
        
        self.turn = self.turn.opponent
        
    def undo(self) -> None:
        """Revert the last applied move and restore the previous turn.

        Returns:
            The move that was undone.

        Raises:
            ValueError: If there is no move to undo.
        """
        if not self.history:
            raise ValueError("No move to undo")
        
        move = self.history.pop()
        (sr, sc), (er, ec) = move.start, move.end
        
        piece = self.board.get(er, ec)
        
        if move.promoted:
            piece = replace(piece, kind=Kind.MAN)
        
        self.board.set(er, ec, None)
        self.board.set(sr, sc, piece)
        
        for (cr, cc), captured_piece in move.captured:
            self.board.set(cr, cc, captured_piece)
            
        self.turn = self.turn.opponent
        return move
    
    def is_game_over(self) -> bool:
        """Return whether the player to move has no legal moves.

        A player with no pieces also has no moves, so both blocked and eliminated players are covered.
        """
        return not self.legal_moves()
    
    def winner(self) -> Color | None:
        """Return the color of the winning player, if any.

        Returns:
            The color of the player who has won, or ``None`` if the game is not over.
        """
        if not self.is_game_over():
            return None
        return self.turn.opponent

    def copy(self) -> Game:
        """Return an independent copy of the current game state."""
        return Game(self.board.copy(), self.turn)