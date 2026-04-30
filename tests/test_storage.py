"""
tests/test_storage.py
Тести збереження/завантаження гри.
"""

import unittest
import sys
import os
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Перенаправляємо файли збереження у тимчасову папку
import utils.storage as storage_mod
_tmp = tempfile.mkdtemp()
storage_mod.SAVE_DIR = _tmp
storage_mod.SAVE_FILE = os.path.join(_tmp, "test_save.json")
storage_mod.SCORES_FILE = os.path.join(_tmp, "test_scores.json")

from core.game import Game, GameState
from core.difficulty import Difficulty
from core.board import Board
from utils.storage import save_game, load_game, has_save, delete_save, save_score, get_scores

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


def make_game():
    game = Game(4)
    board = Board.from_puzzle(SOLUTION_4, PUZZLE_4)
    game._board = board
    game._state = GameState.PLAYING
    game._difficulty = Difficulty.EASY
    return game


class TestSaveLoad(unittest.TestCase):

    def setUp(self):
        delete_save()

    def tearDown(self):
        delete_save()

    def test_save_creates_file(self):
        game = make_game()
        result = save_game(game)
        self.assertTrue(result)
        self.assertTrue(has_save())

    def test_load_returns_game(self):
        game = make_game()
        game.set_cell(0, 1, 2)
        save_game(game)
        loaded = load_game()
        self.assertIsNotNone(loaded)

    def test_load_preserves_state(self):
        game = make_game()
        game.set_cell(0, 1, 2)
        save_game(game)
        loaded = load_game()
        self.assertEqual(loaded.board.get_cell(0, 1), 2)
        self.assertEqual(loaded.board.size, 4)

    def test_delete_save(self):
        game = make_game()
        save_game(game)
        delete_save()
        self.assertFalse(has_save())

    def test_no_save_returns_none(self):
        loaded = load_game()
        self.assertIsNone(loaded)

    def test_save_without_board_returns_false(self):
        game = Game(4)
        result = save_game(game)
        self.assertFalse(result)


class TestScores(unittest.TestCase):

    def setUp(self):
        if os.path.exists(storage_mod.SCORES_FILE):
            os.remove(storage_mod.SCORES_FILE)

    def test_save_and_get_score(self):
        save_score(9, Difficulty.EASY, 300.0, 2, 1)
        scores = get_scores(9, Difficulty.EASY)
        self.assertEqual(len(scores), 1)
        self.assertEqual(scores[0]["time"], 300)

    def test_scores_sorted_by_time(self):
        save_score(9, Difficulty.EASY, 500.0, 0, 0)
        save_score(9, Difficulty.EASY, 200.0, 0, 0)
        scores = get_scores(9, Difficulty.EASY)
        self.assertEqual(scores[0]["time"], 200)

    def test_empty_scores(self):
        scores = get_scores(9, Difficulty.HARD)
        self.assertEqual(scores, [])


if __name__ == "__main__":
    unittest.main()
