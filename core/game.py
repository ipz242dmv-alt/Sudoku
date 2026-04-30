"""
core/game.py
Фасад ігрової логіки (паттерн Facade + State Machine).

GameState описує стани:
  IDLE      — гра не розпочата
  PLAYING   — гра в процесі
  PAUSED    — пауза
  WON       — гравець виграв
  GAME_OVER — час вийшов або гравець здався

Game — центральний об'єкт, що координує Board, Generator, Timer.
"""

from __future__ import annotations
import time
from enum import Enum, auto
from typing import Optional, Callable

from core.board import Board
from core.difficulty import Difficulty
from core.generator import Generator


class GameState(Enum):
    """Стани гри."""
    IDLE      = auto()
    PLAYING   = auto()
    PAUSED    = auto()
    WON       = auto()
    GAME_OVER = auto()


class Game:
    """
    Фасад ігрової логіки.
    Паттерн Facade: спрощує взаємодію з Board та Generator.
    Паттерн Observer: підтримує callbacks на зміну стану.
    """

    def __init__(self, board_size: int = 9) -> None:
        self.board_size = board_size
        self._generator = Generator(board_size)
        self._board: Optional[Board] = None
        self._state: GameState = GameState.IDLE
        self._difficulty: Optional[Difficulty] = None

        self._start_time: float = 0.0
        self._elapsed: float = 0.0
        self._paused_at: float = 0.0

        self._hints_used: int = 0
        self._moves: int = 0
        self._errors_count: int = 0

        # Callbacks (паттерн Observer)
        self._on_state_change: list[Callable[[GameState], None]] = []
        self._on_cell_change: list[Callable[[int, int, int], None]] = []
        self._on_win: list[Callable[[], None]] = []

    # ── Підписка на події (Observer) ──────────────────────────────────────

    def on_state_change(self, cb: Callable[[GameState], None]) -> None:
        self._on_state_change.append(cb)

    def on_cell_change(self, cb: Callable[[int, int, int], None]) -> None:
        self._on_cell_change.append(cb)

    def on_win(self, cb: Callable[[], None]) -> None:
        self._on_win.append(cb)

    def _emit_state(self) -> None:
        for cb in self._on_state_change:
            cb(self._state)

    def _emit_cell(self, row: int, col: int, val: int) -> None:
        for cb in self._on_cell_change:
            cb(row, col, val)

    def _emit_win(self) -> None:
        for cb in self._on_win:
            cb()

    # ── Керування грою ────────────────────────────────────────────────────

    def new_game(self, difficulty: Difficulty,
                 board_size: Optional[int] = None) -> None:
        """Починає нову гру з заданою складністю та (опціонально) розміром."""
        if board_size and board_size != self.board_size:
            self.board_size = board_size
            self._generator = Generator(board_size)

        self._difficulty = difficulty
        self._board = self._generator.generate(difficulty)
        self._state = GameState.PLAYING
        self._start_time = time.monotonic()
        self._elapsed = 0.0
        self._hints_used = 0
        self._moves = 0
        self._errors_count = 0
        self._emit_state()

    def pause(self) -> None:
        """Ставить гру на паузу."""
        if self._state == GameState.PLAYING:
            self._paused_at = time.monotonic()
            self._elapsed += self._paused_at - self._start_time
            self._state = GameState.PAUSED
            self._emit_state()

    def resume(self) -> None:
        """Відновлює гру з паузи."""
        if self._state == GameState.PAUSED:
            self._start_time = time.monotonic()
            self._state = GameState.PLAYING
            self._emit_state()

    def reset(self) -> None:
        """Скидає поле до початкового стану."""
        if self._board and self._state in (GameState.PLAYING, GameState.PAUSED):
            self._board.reset()
            self._start_time = time.monotonic()
            self._elapsed = 0.0
            self._hints_used = 0
            self._moves = 0
            self._errors_count = 0
            self._state = GameState.PLAYING
            self._emit_state()

    def surrender(self) -> None:
        """Гравець здається — відкриває розв'язок."""
        if self._board and self._state == GameState.PLAYING:
            import copy
            self._board.current = copy.deepcopy(self._board.solution)
            self._board.errors.clear()
            self._state = GameState.GAME_OVER
            self._emit_state()

    # ── Дії гравця ────────────────────────────────────────────────────────

    def set_cell(self, row: int, col: int, value: int) -> bool:
        """
        Вводить значення в клітинку.
        Повертає True якщо успішно.
        """
        if not self._is_playing():
            return False
        success = self._board.set_cell(row, col, value)
        if success:
            self._moves += 1
            if self._board.has_error(row, col):
                self._errors_count += 1
            self._emit_cell(row, col, value)
            if self._board.is_complete():
                self._finish_win()
        return success

    def clear_cell(self, row: int, col: int) -> bool:
        """Очищає клітинку."""
        if not self._is_playing():
            return False
        success = self._board.clear_cell(row, col)
        if success:
            self._emit_cell(row, col, 0)
        return success

    def toggle_note(self, row: int, col: int, value: int) -> None:
        """Перемикає нотатку в клітинці."""
        if not self._is_playing():
            return
        self._board.toggle_note(row, col, value)

    def use_hint(self, row: int, col: int) -> Optional[int]:
        """Використовує підказку для клітинки."""
        if not self._is_playing():
            return None
        hint = self._board.get_hint(row, col)
        if hint is not None and self._board.current[row][col] == 0:
            self._board.reveal_cell(row, col)
            self._hints_used += 1
            self._emit_cell(row, col, hint)
            if self._board.is_complete():
                self._finish_win()
        return hint

    # ── Статистика ────────────────────────────────────────────────────────

    def get_elapsed(self) -> float:
        """Повертає час гри в секундах."""
        if self._state == GameState.PLAYING:
            return self._elapsed + (time.monotonic() - self._start_time)
        return self._elapsed

    def get_elapsed_str(self) -> str:
        """Час у форматі MM:SS."""
        total = int(self.get_elapsed())
        return f"{total // 60:02d}:{total % 60:02d}"

    @property
    def board(self) -> Optional[Board]:
        return self._board

    @property
    def state(self) -> GameState:
        return self._state

    @property
    def difficulty(self) -> Optional[Difficulty]:
        return self._difficulty

    @property
    def hints_used(self) -> int:
        return self._hints_used

    @property
    def moves(self) -> int:
        return self._moves

    @property
    def errors_count(self) -> int:
        return self._errors_count

    # ── Приватні ──────────────────────────────────────────────────────────

    def _is_playing(self) -> bool:
        return self._state == GameState.PLAYING and self._board is not None

    def _finish_win(self) -> None:
        self._elapsed = self.get_elapsed()
        self._state = GameState.WON
        self._emit_state()
        self._emit_win()
