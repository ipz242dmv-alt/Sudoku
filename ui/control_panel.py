"""
ui/control_panel.py
Бічна панель з кнопками керування грою, таймером і статистикою.
"""

from __future__ import annotations
import tkinter as tk
from typing import Callable

from ui.theme import COLORS, FONTS


class ControlPanel(tk.Frame):
    """
    Панель управління: таймер, статистика, кнопки дій.
    """

    def __init__(self, parent: tk.Widget,
                 callbacks: dict[str, Callable],
                 **kwargs) -> None:
        super().__init__(parent, bg=COLORS.bg_card,
                          padx=16, pady=16, **kwargs)
        self._cb = callbacks
        self._build()

    def _build(self) -> None:
        # ── Заголовок ───────────────────────────────────────────────────
        tk.Label(self, text="СУДОКУ", bg=COLORS.bg_card,
                 fg=COLORS.accent,
                 font=(FONTS.family, FONTS.size_xlarge, "bold")).pack(pady=(0, 16))

        # ── Таймер ──────────────────────────────────────────────────────
        timer_frame = tk.Frame(self, bg=COLORS.bg_main,
                                bd=0, padx=12, pady=8)
        timer_frame.pack(fill="x", pady=(0, 12))
        tk.Label(timer_frame, text="⏱ Час", bg=COLORS.bg_main,
                 fg=COLORS.text_secondary,
                 font=(FONTS.family, FONTS.size_small)).pack()
        self.timer_lbl = tk.Label(timer_frame, text="00:00",
                                   bg=COLORS.bg_main, fg=COLORS.text_primary,
                                   font=(FONTS.family_mono, FONTS.size_xlarge, "bold"))
        self.timer_lbl.pack()

        # ── Складність ──────────────────────────────────────────────────
        diff_frame = tk.Frame(self, bg=COLORS.bg_main, padx=12, pady=8)
        diff_frame.pack(fill="x", pady=(0, 12))
        tk.Label(diff_frame, text="Рівень", bg=COLORS.bg_main,
                 fg=COLORS.text_secondary,
                 font=(FONTS.family, FONTS.size_small)).pack()
        self.diff_lbl = tk.Label(diff_frame, text="—",
                                  bg=COLORS.bg_main, fg=COLORS.text_primary,
                                  font=(FONTS.family, FONTS.size_normal, "bold"))
        self.diff_lbl.pack()

        # ── Статистика ──────────────────────────────────────────────────
        stats_frame = tk.Frame(self, bg=COLORS.bg_main, padx=12, pady=8)
        stats_frame.pack(fill="x", pady=(0, 16))
        self._stat_rows: dict[str, tk.Label] = {}
        for key, label in [("moves", "Ходи"), ("errors", "Помилки"),
                            ("hints", "Підказки"), ("empty", "Залишилось")]:
            row = tk.Frame(stats_frame, bg=COLORS.bg_main)
            row.pack(fill="x")
            tk.Label(row, text=label + ":", bg=COLORS.bg_main,
                     fg=COLORS.text_secondary,
                     font=(FONTS.family, FONTS.size_small),
                     anchor="w").pack(side="left")
            val = tk.Label(row, text="0", bg=COLORS.bg_main,
                           fg=COLORS.text_primary,
                           font=(FONTS.family, FONTS.size_small, "bold"),
                           anchor="e")
            val.pack(side="right")
            self._stat_rows[key] = val

        # ── Режим нотаток ───────────────────────────────────────────────
        self.note_var = tk.BooleanVar(value=False)
        self.note_btn = tk.Checkbutton(
            self, text="✏ Режим нотаток",
            variable=self.note_var,
            bg=COLORS.bg_card, fg=COLORS.text_primary,
            selectcolor=COLORS.bg_card,
            activebackground=COLORS.bg_card,
            font=(FONTS.family, FONTS.size_normal),
            command=self._cb.get("toggle_note_mode"),
            cursor="hand2",
        )
        self.note_btn.pack(fill="x", pady=(0, 8))

        # ── Кнопки дій ──────────────────────────────────────────────────
        buttons = [
            ("💡 Підказка",    "hint",      COLORS.warning),
            ("↩ Скинути",      "reset",     COLORS.btn_secondary),
            ("⏸ Пауза",        "pause",     COLORS.btn_secondary),
            ("💾 Зберегти",    "save",      COLORS.btn_secondary),
            ("🏳 Здатися",     "surrender", COLORS.btn_danger),
            ("🎮 Нова гра",    "new_game",  COLORS.btn_primary),
        ]
        for text, key, bg in buttons:
            fg = COLORS.btn_text if bg == COLORS.btn_primary else COLORS.text_primary
            btn = tk.Button(
                self, text=text, bg=bg, fg=fg,
                font=(FONTS.family, FONTS.size_normal),
                relief="flat", cursor="hand2",
                command=self._cb.get(key, lambda: None),
                activebackground=COLORS.accent_hover,
                activeforeground=COLORS.bg_main,
                pady=6,
            )
            btn.pack(fill="x", pady=3)

    # ── Оновлення даних ───────────────────────────────────────────────────

    def update_timer(self, text: str) -> None:
        self.timer_lbl.config(text=text)

    def update_difficulty(self, text: str, color: str = COLORS.text_primary) -> None:
        self.diff_lbl.config(text=text, fg=color)

    def update_stats(self, moves: int, errors: int,
                     hints: int, empty: int) -> None:
        self._stat_rows["moves"].config(text=str(moves))
        self._stat_rows["errors"].config(text=str(errors),
                                          fg=COLORS.text_error if errors > 0
                                          else COLORS.text_primary)
        self._stat_rows["hints"].config(text=str(hints))
        self._stat_rows["empty"].config(text=str(empty))

    def set_note_mode(self, active: bool) -> None:
        self.note_var.set(active)
        color = COLORS.accent if active else COLORS.text_primary
        self.note_btn.config(fg=color)
