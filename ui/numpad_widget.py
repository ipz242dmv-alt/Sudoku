"""
ui/numpad_widget.py
Панель введення чисел (numpad).
"""

from __future__ import annotations
import tkinter as tk
from typing import Callable

from ui.theme import COLORS, FONTS


class NumpadWidget(tk.Frame):
    """
    Кнопки введення чисел 1..size та кнопка очищення.
    """

    def __init__(self, parent: tk.Widget,
                 size: int,
                 on_number: Callable[[int], None],
                 on_clear: Callable[[], None],
                 **kwargs) -> None:
        super().__init__(parent, bg=COLORS.bg_card, **kwargs)
        self._size = size
        self._on_number = on_number
        self._on_clear = on_clear
        self._buttons: dict[int, tk.Button] = {}
        self._build(size)

    def _build(self, size: int) -> None:
        """Будує кнопки відповідно до розміру поля."""
        for w in self.winfo_children():
            w.destroy()
        self._buttons.clear()

        cols = 5 if size >= 9 else 4
        for i in range(1, size + 1):
            label = str(i) if i <= 9 else hex(i)[2:].upper()
            btn = self._make_btn(label, lambda n=i: self._on_number(n))
            r, c = divmod(i - 1, cols)
            btn.grid(row=r, column=c, padx=3, pady=3)
            self._buttons[i] = btn

        # Кнопка очищення
        clear_btn = self._make_btn("✕", self._on_clear, COLORS.btn_danger)
        total = size
        r, c = divmod(total, cols)
        clear_btn.grid(row=r, column=c, padx=3, pady=3)

    def _make_btn(self, text: str, command,
                  bg: str = COLORS.btn_secondary) -> tk.Button:
        btn = tk.Button(
            self, text=text, command=command,
            bg=bg, fg=COLORS.text_primary,
            font=(FONTS.family, FONTS.size_large, "bold"),
            width=3, height=1,
            relief="flat", cursor="hand2",
            activebackground=COLORS.accent_hover,
            activeforeground=COLORS.bg_main,
        )
        btn.bind("<Enter>", lambda e, b=btn: b.config(bg=COLORS.accent_hover,
                                                       fg=COLORS.bg_main))
        btn.bind("<Leave>", lambda e, b=btn, c=bg: b.config(bg=c,
                                                              fg=COLORS.text_primary))
        return btn

    def rebuild(self, size: int) -> None:
        """Перебудовує numpad для нового розміру поля."""
        self._size = size
        self._build(size)
