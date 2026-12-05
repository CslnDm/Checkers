"""Run a short command-line demonstration of the checkers game."""
from core.game import Game

if __name__ == "__main__":
    game = Game.new()
    print(game.board.render_ascii())
    print(f"Turn: {game.turn.value}, legal moves: {len(game.legal_moves())}")