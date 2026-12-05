from __future__ import annotations

from dataclasses import dataclass, field

from .board import Board
from .move import Move
from .piece import Color
from .rules import legal_moves

@dataclass
class Game:
    board: Board = field(default_factory=Board)
    turn: Color = Color.WHITE

    @classmethod
    def new(cls) -> Game:
        game = cls()
        game.board.setup_initial()
        return game

    def legal_moves(self) -> list[Move]:
        return legal_moves(self.board, self.turn)

    def apply(self, move: Move) -> None:
        if move not in self.legal_moves():
            raise ValueError(f"Mutare ilegală: {move}")
        (sr, sc), (er, ec) = move.start, move.end
        piece = self.board.get(sr, sc)
        self.board.set(sr, sc, None)
        for cr, cc in move.captured:  # TODO: la moment e gol, urmeaza de ocupat si de el
            self.board.set(cr, cc, None)
        self.board.set(er, ec, piece)  # TODO: promovare cu dataclasses.replace
        self.turn = self.turn.opponent

    def copy(self) -> Game:
        return Game(self.board.copy(), self.turn)