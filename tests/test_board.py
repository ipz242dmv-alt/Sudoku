"""
tests/test_board.py
Модульні тести для класу Board.
"""

import unittest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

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


class TestBoardCreation(unittest.TestCase):

    def test_valid_sizes(self):
        for size in (4, 9, 16):
            b = Board(size)
            self.assertEqual(b.size, size)

    def test_invalid_size_raises(self):
        with self.assertRaises(ValueError):
            Board(5)

    def test_box_size(self):
        self.assertEqual(Board(4).box_size, 2)
        self.assertEqual(Board(9).box_size, 3)
        self.assertEqual(Board(16).box_size, 4)

    def test_from_puzzle(self):
        b = Board.from_puzzle(SOLUTION_4, PUZZLE_4)
        self.assertEqual(b.size, 4)
        self.assertEqual(b.solution, SOLUTION_4)
        self.assertEqual(b.puzzle, PUZZLE_4)


class TestBoardLocking(unittest.TestCase):

    def setUp(self):
        self.board = Board.from_puzzle(SOLUTION_4, PUZZLE_4)

    def test_locked_cells(self):
        # (0,0) = 1 — locked
        self.assertTrue(self.board.is_locked(0, 0))
        # (0,1) = 0 — not locked
        self.assertFalse(self.board.is_locked(0, 1))

    def test_cannot_set_locked(self):
        result = self.board.set_cell(0, 0, 9)
        self.assertFalse(result)
        self.assertEqual(self.board.get_cell(0, 0), 1)

    def test_can_set_empty(self):
        result = self.board.set_cell(0, 1, 2)
        self.assertTrue(result)
        self.assertEqual(self.board.get_cell(0, 1), 2)


class TestBoardValidation(unittest.TestCase):

    def setUp(self):
        self.board = Board.from_puzzle(SOLUTION_4, PUZZLE_4)

    def test_correct_cell(self):
        self.board.set_cell(0, 1, 2)
        self.assertTrue(self.board.is_correct_cell(0, 1))

    def test_wrong_cell(self):
        self.board.set_cell(0, 1, 9)
        self.assertFalse(self.board.is_correct_cell(0, 1))

    def test_has_error(self):
        self.board.set_cell(0, 1, 9)
        self.assertTrue(self.board.has_error(0, 1))

    def test_no_error_correct_value(self):
        self.board.set_cell(0, 1, 2)
        self.assertFalse(self.board.has_error(0, 1))

    def test_row_valid(self):
        # Заповнюємо правильно
        self.board.set_cell(0, 1, 2)
        self.assertTrue(self.board.is_row_valid(0))

    def test_col_valid(self):
        self.board.set_cell(0, 1, 2)
        self.assertTrue(self.board.is_col_valid(1))

    def test_box_valid(self):
        self.board.set_cell(0, 1, 2)
        self.board.set_cell(1, 2, 1)
        self.assertTrue(self.board.is_box_valid(0, 0))


class TestBoardNotes(unittest.TestCase):

    def setUp(self):
        self.board = Board.from_puzzle(SOLUTION_4, PUZZLE_4)

    def test_toggle_note_add(self):
        self.board.toggle_note(0, 1, 2)
        self.assertIn(2, self.board.get_notes(0, 1))

    def test_toggle_note_remove(self):
        self.board.toggle_note(0, 1, 2)
        self.board.toggle_note(0, 1, 2)
        self.assertNotIn(2, self.board.get_notes(0, 1))

    def test_notes_cleared_on_set(self):
        self.board.toggle_note(0, 1, 2)
        self.board.toggle_note(0, 1, 3)
        self.board.set_cell(0, 1, 2)
        self.assertEqual(len(self.board.get_notes(0, 1)), 0)

    def test_no_notes_for_locked(self):
        self.board.toggle_note(0, 0, 1)  # locked cell
        self.assertEqual(len(self.board.get_notes(0, 0)), 0)


class TestBoardCompletion(unittest.TestCase):

    def test_incomplete_board(self):
        b = Board.from_puzzle(SOLUTION_4, PUZZLE_4)
        self.assertFalse(b.is_complete())

    def test_complete_board(self):
        import copy
        b = Board.from_puzzle(SOLUTION_4, PUZZLE_4)
        b.current = copy.deepcopy(SOLUTION_4)
        b._update_errors()
        self.assertTrue(b.is_complete())

    def test_reset(self):
        b = Board.from_puzzle(SOLUTION_4, PUZZLE_4)
        b.set_cell(0, 1, 2)
        b.reset()
        self.assertEqual(b.get_cell(0, 1), 0)

    def test_count_empty(self):
        b = Board.from_puzzle(SOLUTION_4, PUZZLE_4)
        # У PUZZLE_4 чотири нулі
        self.assertEqual(b.count_empty(), 4)

    def test_hint(self):
        b = Board.from_puzzle(SOLUTION_4, PUZZLE_4)
        hint = b.get_hint(0, 1)
        self.assertEqual(hint, SOLUTION_4[0][1])  # = 2


if __name__ == "__main__":
    unittest.main()
