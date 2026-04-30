"""
ui/cell_widget.py
Віджет однієї клітинки ігрового поля Судоку.
Малює число, нотатки, підсвічування, помилки.
"""

from __future__ import annotations
import tkinter as tk
from typing import Optional

from ui.theme import COLORS, FONTS


class CellWidget(tk.Canvas):
    """
    Клітинка ігрового поля.
    Паттерн: компонент — є частиною BoardWidget.
    """

    def __init__(self, parent: tk.Widget, row: int, col: int,
                 cell_size: int, box_size: int,
                 on_click, **kwargs) -> None:
        super().__init__(
            parent,
            width=cell_size,
            height=cell_size,
            highlightthickness=0,
            cursor="hand2",
            **kwargs,
        )
        self.row = row
        self.col = col
        self.cell_size = cell_size
        self.box_size = box_size
        self._on_click = on_click

        self._value: int = 0
        self._notes: set[int] = set()
        self._locked: bool = False
        self._selected: bool = False
        self._peer: bool = False       # у тому ж рядку/стовпці/блоці
        self._same_val: bool = False   # те ж число що й вибране
        self._error: bool = False
        self._hint: bool = False       # щойно відкрита підказка

        self.bind("<Button-1>", self._handle_click)
        self._draw()

    # ── Публічний API ─────────────────────────────────────────────────────

    def update_state(self, value: int, notes: set[int],
                     locked: bool, selected: bool,
                     peer: bool, same_val: bool,
                     error: bool, hint: bool = False) -> None:
        """Оновлює стан і перемальовує клітинку."""
        self._value = value
        self._notes = notes
        self._locked = locked
        self._selected = selected
        self._peer = peer
        self._same_val = same_val
        self._error = error
        self._hint = hint
        self._draw()

    # ── Малювання ─────────────────────────────────────────────────────────

    def _draw(self) -> None:
        self.delete("all")
        s = self.cell_size

        # Фон
        bg = self._get_bg()
        self.create_rectangle(0, 0, s, s, fill=bg, outline="")

        if self._value != 0:
            self._draw_value(s)
        elif self._notes:
            self._draw_notes(s)

    def _get_bg(self) -> str:
        if self._selected:
            return COLORS.bg_cell_select
        if self._same_val and self._value != 0:
            return COLORS.bg_cell_same
        if self._peer:
            return COLORS.bg_cell_peer
        if self._locked:
            return COLORS.bg_cell_locked
        return COLORS.bg_cell

    def _draw_value(self, s: int) -> None:
        if self._error:
            color = COLORS.text_error
        elif self._hint:
            color = COLORS.text_hint
        elif self._locked:
            color = COLORS.text_locked
        else:
            color = COLORS.text_primary

        # Число — адаптивний розмір шрифту
        font_size = max(8, int(s * 0.42))
        self.create_text(
            s // 2, s // 2,
            text=str(self._value) if self._value <= 9 else hex(self._value)[2:].upper(),
            fill=color,
            font=(FONTS.family, font_size, "bold" if self._locked else "normal"),
        )

    def _draw_notes(self, s: int) -> None:
        """Малює нотатки у вигляді сітки маленьких чисел."""
        n = self.box_size
        step = s / n
        font_size = max(6, int(step * 0.38))

        for num in self._notes:
            idx = num - 1
            nx = idx % n
            ny = idx // n
            x = (nx + 0.5) * step
            y = (ny + 0.5) * step
            self.create_text(
                x, y,
                text=str(num) if num <= 9 else hex(num)[2:].upper(),
                fill=COLORS.text_note,
                font=(FONTS.family_mono, font_size),
            )

    # ── Обробник подій ────────────────────────────────────────────────────

    def _handle_click(self, event: tk.Event) -> None:
        self._on_click(self.row, self.col)
