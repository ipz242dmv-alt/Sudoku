"""
core/board.py
Модель ігрового поля Судоку.
Відповідає за зберігання стану поля, перевірку правильності
та визначення розміру блоку для різних типів (4x4, 9x9, 16x16).
"""

from __future__ import annotations
from typing import Optional
import copy


class Board:
    """
    Модель ігрового поля Судоку.

    Підтримує розміри 4x4, 9x9, 16x16.
    Зберігає:
      - solution  — повне вирішене поле
      - puzzle    — поле з прибраними клітинками (початкове)
      - current   — поточний стан гри (змінюється гравцем)
      - locked    — маска незмінних клітинок (з початкового пазла)
      - notes     — нотатки гравця (можливі числа для кожної клітинки)
      - errors    — множина клітинок з помилками
    """

    VALID_SIZES = (4, 9, 16)

    def __init__(self, size: int = 9) -> None:
        if size not in self.VALID_SIZES:
            raise ValueError(f"Розмір повинен бути одним з {self.VALID_SIZES}")
        self.size: int = size
        self.box_size: int = self._calc_box_size(size)

        self.solution: list[list[int]] = self._empty_grid()
        self.puzzle: list[list[int]] = self._empty_grid()
        self.current: list[list[int]] = self._empty_grid()
        self.locked: list[list[bool]] = [[False] * size for _ in range(size)]
        self.notes: list[list[set[int]]] = [
            [set() for _ in range(size)] for _ in range(size)
        ]
        self.errors: set[tuple[int, int]] = set()

    # ── Фабричний метод ────────────────────────────────────────────────────

    @classmethod
    def from_puzzle(cls, solution: list[list[int]],
                    puzzle: list[list[int]]) -> "Board":
        """Створює Board з готових solution і puzzle."""
        size = len(solution)
        board = cls(size)
        board.solution = copy.deepcopy(solution)
        board.puzzle = copy.deepcopy(puzzle)
        board.current = copy.deepcopy(puzzle)
        board.locked = [
            [puzzle[r][c] != 0 for c in range(size)]
            for r in range(size)
        ]
        return board

    # ── Базові операції ────────────────────────────────────────────────────

    def set_cell(self, row: int, col: int, value: int) -> bool:
        """
        Встановлює значення в клітинку.
        Повертає True якщо операція дозволена (клітинка не locked).
        """
        if self.locked[row][col]:
            return False
        self.current[row][col] = value
        self.notes[row][col].clear()
        self._update_errors()
        return True

    def clear_cell(self, row: int, col: int) -> bool:
        """Очищає клітинку (встановлює 0)."""
        return self.set_cell(row, col, 0)

    def get_cell(self, row: int, col: int) -> int:
        """Повертає поточне значення клітинки."""
        return self.current[row][col]

    def is_locked(self, row: int, col: int) -> bool:
        """Перевіряє чи клітинка є незмінною (з початкового пазла)."""
        return self.locked[row][col]

    def is_correct_cell(self, row: int, col: int) -> bool:
        """Перевіряє чи введене значення збігається з розв'язком."""
        val = self.current[row][col]
        if val == 0:
            return True
        return val == self.solution[row][col]

    # ── Нотатки ───────────────────────────────────────────────────────────

    def toggle_note(self, row: int, col: int, value: int) -> None:
        """Додає/видаляє число з нотаток клітинки."""
        if self.locked[row][col] or self.current[row][col] != 0:
            return
        notes = self.notes[row][col]
        if value in notes:
            notes.discard(value)
        else:
            notes.add(value)

    def get_notes(self, row: int, col: int) -> set[int]:
        """Повертає нотатки для клітинки."""
        return self.notes[row][col]

    # ── Перевірка правильності ────────────────────────────────────────────

    def _update_errors(self) -> None:
        """Оновлює множину клітинок з помилками."""
        self.errors = set()
        for r in range(self.size):
            for c in range(self.size):
                val = self.current[r][c]
                if val != 0 and val != self.solution[r][c]:
                    self.errors.add((r, c))

    def has_error(self, row: int, col: int) -> bool:
        """Перевіряє чи є помилка в конкретній клітинці."""
        return (row, col) in self.errors

    def is_row_valid(self, row: int) -> bool:
        """Перевіряє правильність рядка (без нулів, без дублів)."""
        vals = [v for v in self.current[row] if v != 0]
        return len(vals) == len(set(vals))

    def is_col_valid(self, col: int) -> bool:
        """Перевіряє правильність стовпця."""
        vals = [self.current[r][col] for r in range(self.size) if self.current[r][col] != 0]
        return len(vals) == len(set(vals))

    def is_box_valid(self, box_row: int, box_col: int) -> bool:
        """Перевіряє правильність блоку box_size×box_size."""
        vals = []
        for r in range(box_row, box_row + self.box_size):
            for c in range(box_col, box_col + self.box_size):
                v = self.current[r][c]
                if v != 0:
                    vals.append(v)
        return len(vals) == len(set(vals))

    def is_board_valid(self) -> bool:
        """Перевіряє правильність усього поля."""
        for i in range(self.size):
            if not self.is_row_valid(i):
                return False
            if not self.is_col_valid(i):
                return False
        for br in range(0, self.size, self.box_size):
            for bc in range(0, self.size, self.box_size):
                if not self.is_box_valid(br, bc):
                    return False
        return True

    def is_complete(self) -> bool:
        """Перевіряє чи гравець правильно заповнив усе поле."""
        for r in range(self.size):
            for c in range(self.size):
                if self.current[r][c] == 0:
                    return False
                if self.current[r][c] != self.solution[r][c]:
                    return False
        return True

    # ── Підказка ──────────────────────────────────────────────────────────

    def get_hint(self, row: int, col: int) -> Optional[int]:
        """Повертає правильне значення для клітинки (підказка)."""
        if self.locked[row][col]:
            return None
        return self.solution[row][col]

    def reveal_cell(self, row: int, col: int) -> bool:
        """Відкриває правильне значення клітинки."""
        hint = self.get_hint(row, col)
        if hint is None:
            return False
        self.current[row][col] = hint
        self.notes[row][col].clear()
        self._update_errors()
        return True

    # ── Стан гри ──────────────────────────────────────────────────────────

    def reset(self) -> None:
        """Скидає поле до початкового пазла."""
        self.current = copy.deepcopy(self.puzzle)
        self.notes = [[set() for _ in range(self.size)] for _ in range(self.size)]
        self.errors = set()

    def count_empty(self) -> int:
        """Повертає кількість порожніх клітинок."""
        return sum(1 for r in range(self.size)
                   for c in range(self.size) if self.current[r][c] == 0)

    def count_filled(self) -> int:
        """Повертає кількість заповнених клітинок."""
        return self.size * self.size - self.count_empty()

    def filled_percent(self) -> float:
        """Відсоток заповненості поля."""
        total = self.size * self.size
        return self.count_filled() / total * 100

    # ── Допоміжні ─────────────────────────────────────────────────────────

    def _empty_grid(self) -> list[list[int]]:
        return [[0] * self.size for _ in range(self.size)]

    @staticmethod
    def _calc_box_size(size: int) -> int:
        import math
        return int(math.sqrt(size))

    def __repr__(self) -> str:
        rows = []
        for r in self.current:
            rows.append(" ".join(str(v) if v != 0 else "." for v in r))
        return "\n".join(rows)
