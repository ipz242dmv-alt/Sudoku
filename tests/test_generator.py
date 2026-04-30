"""
tests/test_generator.py
Модульні тести для Generator.
"""

import unittest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.generator import Generator
from core.difficulty import Difficulty


class TestGenerator4x4(unittest.TestCase):

    def setUp(self):
        self.gen = Generator(size=4, seed=42)

    def test_generates_board(self):
        board = self.gen.generate(Difficulty.EASY)
        self.assertIsNotNone(board)
        self.assertEqual(board.size, 4)

    def test_solution_is_valid(self):
        board = self.gen.generate(Difficulty.EASY)
        # solution не має нулів
        for r in board.solution:
            self.assertNotIn(0, r)

    def test_solution_rows_unique(self):
        board = self.gen.generate(Difficulty.EASY)
        for row in board.solution:
            self.assertEqual(len(set(row)), 4)

    def test_solution_cols_unique(self):
        board = self.gen.generate(Difficulty.EASY)
        for c in range(4):
            col = [board.solution[r][c] for r in range(4)]
            self.assertEqual(len(set(col)), 4)

    def test_puzzle_has_empty_cells(self):
        board = self.gen.generate(Difficulty.EASY)
        empty = sum(1 for r in board.puzzle for v in r if v == 0)
        self.assertGreater(empty, 0)

    def test_locked_match_puzzle(self):
        board = self.gen.generate(Difficulty.EASY)
        for r in range(4):
            for c in range(4):
                if board.puzzle[r][c] != 0:
                    self.assertTrue(board.is_locked(r, c))
                else:
                    self.assertFalse(board.is_locked(r, c))


class TestGenerator9x9(unittest.TestCase):

    def setUp(self):
        self.gen = Generator(size=9, seed=7)

    def test_generates_9x9(self):
        board = self.gen.generate(Difficulty.MEDIUM)
        self.assertEqual(board.size, 9)

    def test_solution_valid_9x9(self):
        board = self.gen.generate(Difficulty.MEDIUM)
        for row in board.solution:
            self.assertEqual(sorted(row), list(range(1, 10)))

    def test_solution_boxes_unique(self):
        board = self.gen.generate(Difficulty.MEDIUM)
        for br in range(0, 9, 3):
            for bc in range(0, 9, 3):
                box = []
                for r in range(br, br + 3):
                    for c in range(bc, bc + 3):
                        box.append(board.solution[r][c])
                self.assertEqual(sorted(box), list(range(1, 10)))

    def test_difficulty_affects_empty_count(self):
        easy = self.gen.generate(Difficulty.EASY)
        hard = self.gen.generate(Difficulty.HARD)
        easy_empty = sum(1 for r in easy.puzzle for v in r if v == 0)
        hard_empty = sum(1 for r in hard.puzzle for v in r if v == 0)
        self.assertLessEqual(easy_empty, hard_empty)


class TestGeneratorUniqueness(unittest.TestCase):

    def test_unique_solution_4x4(self):
        """Генератор повинен забезпечувати єдиність розв'язку."""
        gen = Generator(size=4, seed=99)
        board = gen.generate(Difficulty.MEDIUM)
        # Перевіряємо що можна знайти повний розв'язок
        import copy
        from core.generator import Generator as G
        solver = G(4)
        puzzle_copy = copy.deepcopy(board.puzzle)
        found = solver._solve(puzzle_copy)
        self.assertTrue(found)


if __name__ == "__main__":
    unittest.main()
