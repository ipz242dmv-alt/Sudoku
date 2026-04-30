"""
tests/test_game.py
Інтеграційні тести для Game (фасад).
"""

import unittest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.game import Game, GameState
from core.difficulty import Difficulty
from core.board import Board

SOLUTION_4 = [
    [1, 2, 3, 4],
    [3, 4, 1, 2],
    [2, 1, 4, 3],
    [4, 3, 2, 1],
]
PUZZLE_4 = [
    [1, 0, 3, 4],
    [3, 4, 0, 2],
    [0, 1, 4, 3],
    [4, 3, 2, 0],
]


def make_game_with_board() -> Game:
    """Створює Game з відомим Board для детермінованих тестів."""
    game = Game(4)
    board = Board.from_puzzle(SOLUTION_4, PUZZLE_4)
    game._board = board
    game._state = GameState.PLAYING
    return game


class TestGameStates(unittest.TestCase):

    def test_initial_state(self):
        game = Game()
        self.assertEqual(game.state, GameState.IDLE)

    def test_new_game_starts_playing(self):
        game = Game(4)
        game.new_game(Difficulty.EASY, 4)
        self.assertEqual(game.state, GameState.PLAYING)

    def test_pause_resume(self):
        game = make_game_with_board()
        game.pause()
        self.assertEqual(game.state, GameState.PAUSED)
        game.resume()
        self.assertEqual(game.state, GameState.PLAYING)

    def test_cannot_pause_when_idle(self):
        game = Game()
        game.pause()
        self.assertEqual(game.state, GameState.IDLE)

    def test_surrender_changes_state(self):
        game = make_game_with_board()
        game.surrender()
        self.assertEqual(game.state, GameState.GAME_OVER)


class TestGameActions(unittest.TestCase):

    def test_set_cell_increments_moves(self):
        game = make_game_with_board()
        game.set_cell(0, 1, 2)
        self.assertEqual(game.moves, 1)

    def test_set_locked_cell_fails(self):
        game = make_game_with_board()
        result = game.set_cell(0, 0, 9)  # locked
        self.assertFalse(result)
        self.assertEqual(game.moves, 0)

    def test_wrong_value_counted_as_error(self):
        game = make_game_with_board()
        game.set_cell(0, 1, 9)  # wrong value
        self.assertGreater(game.errors_count, 0)

    def test_hint_increments_hints(self):
        game = make_game_with_board()
        game.use_hint(0, 1)
        self.assertEqual(game.hints_used, 1)

    def test_clear_cell(self):
        game = make_game_with_board()
        game.set_cell(0, 1, 2)
        game.clear_cell(0, 1)
        self.assertEqual(game.board.get_cell(0, 1), 0)

    def test_note_mode(self):
        game = make_game_with_board()
        game.toggle_note(0, 1, 2)
        self.assertIn(2, game.board.get_notes(0, 1))


class TestGameWin(unittest.TestCase):

    def test_win_on_complete_board(self):
        game = make_game_with_board()
        win_called = [False]
        game.on_win(lambda: win_called.__setitem__(0, True))

        # Заповнюємо всі порожні клітинки правильно
        empties = [(0,1,2), (1,2,1), (2,0,2), (3,3,1)]
        for r, c, v in empties:
            game.set_cell(r, c, v)

        self.assertTrue(win_called[0])
        self.assertEqual(game.state, GameState.WON)

    def test_reset_after_play(self):
        game = make_game_with_board()
        game.set_cell(0, 1, 2)
        game.reset()
        self.assertEqual(game.board.get_cell(0, 1), 0)
        self.assertEqual(game.moves, 0)


class TestGameTimer(unittest.TestCase):

    def test_elapsed_format(self):
        game = make_game_with_board()
        fmt = game.get_elapsed_str()
        self.assertRegex(fmt, r"\d{2}:\d{2}")

    def test_elapsed_increases(self):
        import time
        game = make_game_with_board()
        t0 = game.get_elapsed()
        time.sleep(0.1)
        t1 = game.get_elapsed()
        self.assertGreater(t1, t0)


if __name__ == "__main__":
    unittest.main()
