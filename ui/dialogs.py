"""
ui/dialogs.py
Діалогові вікна: нова гра, перемога, пауза, таблиця рекордів.
"""

from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable

from core.difficulty import Difficulty
from ui.theme import COLORS, FONTS
from utils.storage import get_scores


def _center(window: tk.Toplevel, parent: tk.Tk) -> None:
    """Центрує вікно відносно батьківського."""
    window.update_idletasks()
    pw = parent.winfo_x() + parent.winfo_width() // 2
    ph = parent.winfo_y() + parent.winfo_height() // 2
    w = window.winfo_width()
    h = window.winfo_height()
    window.geometry(f"+{pw - w//2}+{ph - h//2}")


def _styled_btn(parent, text: str, command,
                bg=COLORS.btn_primary, fg=COLORS.btn_text) -> tk.Button:
    btn = tk.Button(
        parent, text=text, command=command,
        bg=bg, fg=fg,
        font=(FONTS.family, FONTS.size_normal, "bold"),
        relief="flat", cursor="hand2", padx=16, pady=8,
        activebackground=COLORS.accent_hover,
        activeforeground=COLORS.bg_main,
    )
    return btn


# ── Діалог нової гри ──────────────────────────────────────────────────────

class NewGameDialog(tk.Toplevel):
    """Вибір розміру та складності перед початком нової гри."""

    def __init__(self, parent: tk.Tk,
                 on_start: Callable[[int, Difficulty], None]) -> None:
        super().__init__(parent)
        self._on_start = on_start
        self.title("Нова гра")
        self.resizable(False, False)
        self.configure(bg=COLORS.bg_card)
        self.grab_set()
        self._build()
        _center(self, parent)

    def _build(self) -> None:
        pad = {"padx": 24, "pady": 10}

        tk.Label(self, text="🎮 Нова гра", bg=COLORS.bg_card,
                 fg=COLORS.accent,
                 font=(FONTS.family, FONTS.size_xlarge, "bold")).pack(**pad)

        # Розмір поля
        tk.Label(self, text="Розмір поля:", bg=COLORS.bg_card,
                 fg=COLORS.text_secondary,
                 font=(FONTS.family, FONTS.size_normal)).pack(pady=(8, 0))
        self._size_var = tk.IntVar(value=9)
        size_frame = tk.Frame(self, bg=COLORS.bg_card)
        size_frame.pack(pady=4)
        for size, label in [(4, "4×4"), (9, "9×9"), (16, "16×16")]:
            tk.Radiobutton(
                size_frame, text=label, variable=self._size_var, value=size,
                bg=COLORS.bg_card, fg=COLORS.text_primary,
                selectcolor=COLORS.bg_card,
                activebackground=COLORS.bg_card,
                font=(FONTS.family, FONTS.size_normal),
            ).pack(side="left", padx=8)

        # Складність
        tk.Label(self, text="Складність:", bg=COLORS.bg_card,
                 fg=COLORS.text_secondary,
                 font=(FONTS.family, FONTS.size_normal)).pack(pady=(8, 0))
        self._diff_var = tk.StringVar(value=Difficulty.MEDIUM.name)
        diff_frame = tk.Frame(self, bg=COLORS.bg_card)
        diff_frame.pack(pady=4)
        for diff in Difficulty:
            tk.Radiobutton(
                diff_frame, text=diff.label(), variable=self._diff_var,
                value=diff.name,
                bg=COLORS.bg_card, fg=diff.color(),
                selectcolor=COLORS.bg_card,
                activebackground=COLORS.bg_card,
                font=(FONTS.family, FONTS.size_normal, "bold"),
            ).pack(side="left", padx=8)

        # Кнопки
        btn_frame = tk.Frame(self, bg=COLORS.bg_card)
        btn_frame.pack(pady=16)
        _styled_btn(btn_frame, "Почати гру", self._start,
                    COLORS.btn_primary, COLORS.btn_text).pack(side="left", padx=6)
        _styled_btn(btn_frame, "Скасувати", self.destroy,
                    COLORS.btn_secondary, COLORS.text_primary).pack(side="left", padx=6)

    def _start(self) -> None:
        size = self._size_var.get()
        diff = Difficulty[self._diff_var.get()]
        self.destroy()
        self._on_start(size, diff)


# ── Діалог перемоги ───────────────────────────────────────────────────────

class WinDialog(tk.Toplevel):
    """Показується коли гравець виграв."""

    def __init__(self, parent: tk.Tk, elapsed_str: str,
                 moves: int, hints: int, errors: int,
                 on_new_game: Callable,
                 on_close: Callable) -> None:
        super().__init__(parent)
        self.title("Перемога!")
        self.resizable(False, False)
        self.configure(bg=COLORS.bg_card)
        self.grab_set()

        pad = {"padx": 32, "pady": 8}
        tk.Label(self, text="🎉 Вітаємо!", bg=COLORS.bg_card,
                 fg=COLORS.success,
                 font=(FONTS.family, 26, "bold")).pack(**pad)
        tk.Label(self, text="Головоломку вирішено!", bg=COLORS.bg_card,
                 fg=COLORS.text_primary,
                 font=(FONTS.family, FONTS.size_large)).pack(pady=(0, 12))

        stats = [
            ("⏱ Час:", elapsed_str),
            ("🎯 Ходи:", str(moves)),
            ("❌ Помилки:", str(errors)),
            ("💡 Підказки:", str(hints)),
        ]
        for label, val in stats:
            row = tk.Frame(self, bg=COLORS.bg_card)
            row.pack(fill="x", padx=32, pady=2)
            tk.Label(row, text=label, bg=COLORS.bg_card,
                     fg=COLORS.text_secondary,
                     font=(FONTS.family, FONTS.size_normal),
                     anchor="w").pack(side="left")
            tk.Label(row, text=val, bg=COLORS.bg_card,
                     fg=COLORS.text_primary,
                     font=(FONTS.family, FONTS.size_normal, "bold"),
                     anchor="e").pack(side="right")

        btn_frame = tk.Frame(self, bg=COLORS.bg_card)
        btn_frame.pack(pady=16)
        _styled_btn(btn_frame, "🎮 Нова гра", lambda: [self.destroy(), on_new_game()],
                    COLORS.btn_primary, COLORS.btn_text).pack(side="left", padx=6)
        _styled_btn(btn_frame, "Закрити", lambda: [self.destroy(), on_close()],
                    COLORS.btn_secondary, COLORS.text_primary).pack(side="left", padx=6)

        _center(self, parent)


# ── Діалог паузи ──────────────────────────────────────────────────────────

class PauseDialog(tk.Toplevel):
    """Показується під час паузи."""

    def __init__(self, parent: tk.Tk, on_resume: Callable) -> None:
        super().__init__(parent)
        self.title("Пауза")
        self.resizable(False, False)
        self.configure(bg=COLORS.bg_card)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", lambda: [on_resume(), self.destroy()])

        tk.Label(self, text="⏸ Пауза", bg=COLORS.bg_card,
                 fg=COLORS.accent,
                 font=(FONTS.family, 24, "bold")).pack(padx=40, pady=(24, 8))
        tk.Label(self, text="Гра призупинена", bg=COLORS.bg_card,
                 fg=COLORS.text_secondary,
                 font=(FONTS.family, FONTS.size_normal)).pack(pady=(0, 20))
        _styled_btn(self, "▶ Продовжити",
                    lambda: [on_resume(), self.destroy()],
                    COLORS.btn_primary, COLORS.btn_text).pack(padx=32, pady=(0, 24))
        _center(self, parent)


# ── Таблиця рекордів ──────────────────────────────────────────────────────

class ScoresDialog(tk.Toplevel):
    """Таблиця найкращих результатів."""

    def __init__(self, parent: tk.Tk,
                 board_size: int, difficulty: Difficulty) -> None:
        super().__init__(parent)
        self.title("Рекорди")
        self.resizable(False, False)
        self.configure(bg=COLORS.bg_card)
        self.grab_set()

        tk.Label(self, text="🏆 Таблиця рекордів", bg=COLORS.bg_card,
                 fg=COLORS.accent,
                 font=(FONTS.family, FONTS.size_xlarge, "bold")).pack(
            padx=24, pady=(16, 8))

        scores = get_scores(board_size, difficulty)
        if not scores:
            tk.Label(self, text="Поки немає результатів.",
                     bg=COLORS.bg_card, fg=COLORS.text_secondary,
                     font=(FONTS.family, FONTS.size_normal)).pack(padx=24, pady=16)
        else:
            cols = ("#", "Час", "Ходи", "Помилки", "Підказки", "Дата")
            tree = ttk.Treeview(self, columns=cols, show="headings",
                                 height=min(10, len(scores)))
            for col in cols:
                tree.heading(col, text=col)
                tree.column(col, width=80, anchor="center")
            for i, s in enumerate(scores, 1):
                mins, secs = divmod(s["time"], 60)
                tree.insert("", "end", values=(
                    i, f"{mins:02d}:{secs:02d}",
                    s.get("hints", 0), s.get("errors", 0),
                    s.get("hints", 0), s.get("date", "")
                ))
            tree.pack(padx=16, pady=8)

        _styled_btn(self, "Закрити", self.destroy,
                    COLORS.btn_secondary, COLORS.text_primary).pack(pady=12)
        _center(self, parent)
