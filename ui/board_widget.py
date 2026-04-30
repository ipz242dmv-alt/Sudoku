"""
ui/board_widget.py
Ігрове поле — сітка клітинок з лініями блоків.
"""

from __future__ import annotations
import tkinter as tk
from typing import Optional, Callable

from core.board import Board
from ui.cell_widget import CellWidget
from ui.theme import COLORS


class BoardWidget(tk.Frame):
    """
    Відображає ігрове поле Судоку.
    Містить сітку CellWidget + лінії розподілу блоків.
    """

    CELL_SIZE_9  = 58
    CELL_SIZE_4  = 90
    CELL_SIZE_16 = 40

    def __init__(self, parent: tk.Widget,
                 on_cell_click: Callable[[int, int], None],
                 **kwargs) -> None:
        super().__init__(parent, bg=COLORS.bg_main, **kwargs)
        self._on_cell_click = on_cell_click
        self._board: Optional[Board] = None
        self._selected: Optional[tuple[int, int]] = None
        self._cells: list[list[Optional[CellWidget]]] = []
        self._note_mode: bool = False
        self._canvas: Optional[tk.Canvas] = None

    # ── Публічний API ─────────────────────────────────────────────────────

    @property
    def note_mode(self) -> bool:
        return self._note_mode

    @note_mode.setter
    def note_mode(self, value: bool) -> None:
        self._note_mode = value

    def load_board(self, board: Board) -> None:
        """Завантажує нове поле і будує сітку клітинок."""
        self._board = board
        self._selected = None
        self._rebuild_grid()
        self.refresh()

    def select_cell(self, row: int, col: int) -> None:
        """Вибирає клітинку та оновлює підсвічування."""
        self._selected = (row, col)
        self.refresh()

    def refresh(self) -> None:
        """Перемальовує всі клітинки відповідно до поточного стану."""
        if self._board is None or not self._cells:
            return
        board = self._board
        sel = self._selected
        sel_val = board.get_cell(*sel) if sel else 0

        for r in range(board.size):
            for c in range(board.size):
                cell = self._cells[r][c]
                if cell is None:
                    continue
                val = board.get_cell(r, c)
                peer = self._is_peer(r, c, sel, board.box_size)
                same = (sel_val != 0 and val == sel_val
                        and (r, c) != sel)
                cell.update_state(
                    value=val,
                    notes=board.get_notes(r, c),
                    locked=board.is_locked(r, c),
                    selected=sel is not None and (r, c) == sel,
                    peer=peer,
                    same_val=same,
                    error=board.has_error(r, c),
                )

    def clear_selection(self) -> None:
        self._selected = None
        self.refresh()

    @property
    def selected(self) -> Optional[tuple[int, int]]:
        return self._selected

    # ── Побудова сітки ────────────────────────────────────────────────────

    def _rebuild_grid(self) -> None:
        """Знищує стару сітку і будує нову."""
        for widget in self.winfo_children():
            widget.destroy()
        if self._board is None:
            return

        size = self._board.size
        box = self._board.box_size
        cs = self._cell_size(size)

        # Canvas для ліній блоків (малюється над клітинками)
        total = cs * size
        self._canvas = tk.Canvas(
            self, width=total + 4, height=total + 4,
            bg=COLORS.bg_main, highlightthickness=0,
        )
        self._canvas.place(x=0, y=0)
        self.config(width=total + 4, height=total + 4)

        self._cells = [[None] * size for _ in range(size)]

        for r in range(size):
            for c in range(size):
                cell = CellWidget(
                    self, r, c, cs, box,
                    on_click=self._cell_clicked,
                    bg=COLORS.bg_cell,
                )
                cell.place(x=c * cs + 2, y=r * cs + 2)
                self._cells[r][c] = cell

        self._draw_grid_lines(size, box, cs, total)

    def _draw_grid_lines(self, size: int, box: int, cs: int, total: int) -> None:
        """Малює тонкі лінії між клітинками та товсті між блоками."""
        c = self._canvas
        if c is None:
            return
        # Тонкі лінії
        for i in range(1, size):
            x = i * cs + 2
            y = i * cs + 2
            w = 1 if i % box != 0 else 0
            if w:
                c.create_line(x, 2, x, total + 2,
                               fill=COLORS.border, width=1)
                c.create_line(2, y, total + 2, y,
                               fill=COLORS.border, width=1)
        # Товсті лінії блоків
        for i in range(0, size + 1, box):
            x = i * cs + 2
            y = i * cs + 2
            c.create_line(x, 2, x, total + 2,
                           fill=COLORS.border_box, width=2)
            c.create_line(2, y, total + 2, y,
                           fill=COLORS.border_box, width=2)
        # Зовнішня рамка
        c.create_rectangle(2, 2, total + 2, total + 2,
                            outline=COLORS.border_box, width=2)

    # ── Допоміжні ─────────────────────────────────────────────────────────

    def _cell_clicked(self, row: int, col: int) -> None:
        self._selected = (row, col)
        self._on_cell_click(row, col)

    @staticmethod
    def _is_peer(r: int, c: int,
                 sel: Optional[tuple[int, int]], box: int) -> bool:
        if sel is None:
            return False
        sr, sc = sel
        if r == sr or c == sc:
            return True
        if (r // box == sr // box) and (c // box == sc // box):
            return True
        return False

    @staticmethod
    def _cell_size(size: int) -> int:
        return {4: 90, 9: 58, 16: 40}.get(size, 58)
