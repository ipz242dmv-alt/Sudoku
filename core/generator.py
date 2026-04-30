"""
core/generator.py
Генератор головоломок Судоку.

Алгоритм:
1. Заповнення повного поля методом backtracking з випадковим
   вибором чисел (shuffle) — O(n²) в середньому для 9×9.
2. Видалення клітинок з перевіркою єдиності розв'язку (solver).
"""

from __future__ import annotations
import random
import copy
from typing import Optional

from core.board import Board
from core.difficulty import Difficulty, get_settings


class Generator:
    """
    Генератор головоломок Судоку.
    Паттерн: Strategy — алгоритм генерації можна замінити.
    """

    def __init__(self, size: int = 9, seed: Optional[int] = None) -> None:
        self.size = size
        self.box_size = Board._calc_box_size(size)
        self._rng = random.Random(seed)

    # ── Публічний API ─────────────────────────────────────────────────────

    def generate(self, difficulty: Difficulty) -> Board:
        """
        Генерує нову головоломку заданої складності.
        Повертає готовий Board.
        """
        solution = self._fill_board()
        settings = get_settings(self.size, difficulty)
        puzzle = self._remove_cells(solution, settings.cells_to_remove)
        return Board.from_puzzle(solution, puzzle)

    # ── Заповнення поля ───────────────────────────────────────────────────

    def _fill_board(self) -> list[list[int]]:
        """
        Заповнює порожнє поле методом backtracking.
        Числа перебираються у випадковому порядку для різноманітності.
        """
        grid = [[0] * self.size for _ in range(self.size)]
        self._solve(grid, randomize=True)
        return grid

    def _solve(self, grid: list[list[int]], randomize: bool = False) -> bool:
        """
        Рекурсивний backtracking solver.
        randomize=True — числа вибираються у випадковому порядку.
        randomize=False — детермінований порядок (для перевірки єдиності).
        """
        pos = self._find_empty(grid)
        if pos is None:
            return True  # усі клітинки заповнені

        row, col = pos
        numbers = list(range(1, self.size + 1))
        if randomize:
            self._rng.shuffle(numbers)

        for num in numbers:
            if self._is_safe(grid, row, col, num):
                grid[row][col] = num
                if self._solve(grid, randomize):
                    return True
                grid[row][col] = 0  # backtrack

        return False

    # ── Видалення клітинок ────────────────────────────────────────────────

    def _remove_cells(self, solution: list[list[int]],
                      count: int) -> list[list[int]]:
        """
        Видаляє `count` клітинок з повного поля.
        Перевіряє єдиність розв'язку після кожного видалення.
        Якщо єдиність порушується — відновлює клітинку і йде далі.
        """
        puzzle = copy.deepcopy(solution)
        positions = [(r, c) for r in range(self.size) for c in range(self.size)]
        self._rng.shuffle(positions)

        removed = 0
        for row, col in positions:
            if removed >= count:
                break
            backup = puzzle[row][col]
            puzzle[row][col] = 0

            if self._has_unique_solution(puzzle):
                removed += 1
            else:
                puzzle[row][col] = backup  # відновлюємо

        return puzzle

    def _has_unique_solution(self, grid: list[list[int]]) -> bool:
        """
        Перевіряє чи має головоломка єдиний розв'язок.
        Запускає solver двічі, щоб виявити більше ніж один варіант.
        """
        work = copy.deepcopy(grid)
        count = [0]

        def solve_count(g: list[list[int]]) -> None:
            if count[0] > 1:
                return
            pos = self._find_empty(g)
            if pos is None:
                count[0] += 1
                return
            row, col = pos
            for num in range(1, self.size + 1):
                if self._is_safe(g, row, col, num):
                    g[row][col] = num
                    solve_count(g)
                    g[row][col] = 0

        solve_count(work)
        return count[0] == 1

    # ── Допоміжні методи ──────────────────────────────────────────────────

    def _find_empty(self, grid: list[list[int]]) -> Optional[tuple[int, int]]:
        """Знаходить першу порожню клітинку (0)."""
        for r in range(self.size):
            for c in range(self.size):
                if grid[r][c] == 0:
                    return r, c
        return None

    def _is_safe(self, grid: list[list[int]], row: int, col: int, num: int) -> bool:
        """Перевіряє чи безпечно помістити num в (row, col)."""
        # Перевірка рядка
        if num in grid[row]:
            return False
        # Перевірка стовпця
        if num in (grid[r][col] for r in range(self.size)):
            return False
        # Перевірка блоку
        br = (row // self.box_size) * self.box_size
        bc = (col // self.box_size) * self.box_size
        for r in range(br, br + self.box_size):
            for c in range(bc, bc + self.box_size):
                if grid[r][c] == num:
                    return False
        return True
