"""
ui/main_window.py
Головне вікно застосунку.
Координує BoardWidget, NumpadWidget, ControlPanel та ігрову логіку Game.
Паттерн: Controller (MVC) — з'єднує модель (Game) і вигляд (widgets).
"""

from __future__ import annotations
import tkinter as tk
from tkinter import messagebox
from typing import Optional

from core.game import Game, GameState
from core.difficulty import Difficulty
from ui.board_widget import BoardWidget
from ui.numpad_widget import NumpadWidget
from ui.control_panel import ControlPanel
from ui.dialogs import NewGameDialog, WinDialog, PauseDialog
from ui.theme import COLORS, FONTS
from utils.storage import save_game, load_game, has_save, delete_save, save_score
from utils.timer import TimerFormatter


class MainWindow:
    """
    Головне вікно застосунку Судоку.
    """

    TIMER_INTERVAL_MS = 500

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Судоку")
        self.root.configure(bg=COLORS.bg_main)
        self.root.resizable(False, False)

        self._game: Optional[Game] = None
        self._note_mode: bool = False
        self._pause_dialog: Optional[PauseDialog] = None

        self._build_menu()
        self._build_ui()
        self._setup_keyboard()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._tick()

        # Пропонуємо завантажити збережену гру
        self.root.after(300, self._check_saved_game)

    # ── Побудова UI ───────────────────────────────────────────────────────

    def _build_menu(self) -> None:
        menubar = tk.Menu(self.root)
        game_menu = tk.Menu(menubar, tearoff=0)
        game_menu.add_command(label="🎮 Нова гра",  command=self._show_new_game)
        game_menu.add_command(label="💾 Зберегти",  command=self._save_game)
        game_menu.add_command(label="📂 Завантажити", command=self._load_game)
        game_menu.add_separator()
        game_menu.add_command(label="❌ Вийти",      command=self._on_close)
        menubar.add_cascade(label="Гра", menu=game_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="📋 Правила",   command=self._show_rules)
        help_menu.add_command(label="🏆 Рекорди",   command=self._show_scores)
        help_menu.add_command(label="ℹ Про програму", command=self._show_about)
        menubar.add_cascade(label="Допомога", menu=help_menu)
        self.root.config(menu=menubar)

    def _build_ui(self) -> None:
        # Центральний фрейм
        main_frame = tk.Frame(self.root, bg=COLORS.bg_main, padx=12, pady=12)
        main_frame.pack(fill="both", expand=True)

        # Ліва частина: поле + numpad
        left_frame = tk.Frame(main_frame, bg=COLORS.bg_main)
        left_frame.pack(side="left", fill="both")

        self.board_widget = BoardWidget(
            left_frame,
            on_cell_click=self._on_cell_click,
        )
        self.board_widget.pack(padx=(0, 12), pady=(0, 12))

        self.numpad = NumpadWidget(
            left_frame,
            size=9,
            on_number=self._on_number,
            on_clear=self._on_clear,
        )
        self.numpad.pack(fill="x", padx=(0, 12))

        # Права частина: панель управління
        self.control = ControlPanel(
            main_frame,
            callbacks={
                "hint":            self._on_hint,
                "reset":           self._on_reset,
                "pause":           self._on_pause,
                "save":            self._save_game,
                "surrender":       self._on_surrender,
                "new_game":        self._show_new_game,
                "toggle_note_mode": self._toggle_note_mode,
            },
        )
        self.control.pack(side="left", fill="y")

        # Статус-рядок
        self.status_var = tk.StringVar(value="Оберіть «Нова гра» для початку")
        status_bar = tk.Label(
            self.root, textvariable=self.status_var,
            bg=COLORS.bg_card, fg=COLORS.text_secondary,
            font=(FONTS.family, FONTS.size_small),
            anchor="w", padx=8, pady=4,
        )
        status_bar.pack(fill="x", side="bottom")

    def _setup_keyboard(self) -> None:
        """Прив'язка клавіш клавіатури."""
        self.root.bind("<Key>", self._on_key)
        self.root.bind("<Delete>",    lambda e: self._on_clear())
        self.root.bind("<BackSpace>", lambda e: self._on_clear())
        self.root.bind("<Escape>",    lambda e: self._deselect())
        self.root.bind("<n>",         lambda e: self._toggle_note_mode())
        self.root.bind("<h>",         lambda e: self._on_hint())
        # Стрілки для навігації по полю
        self.root.bind("<Up>",    lambda e: self._move_selection(-1, 0))
        self.root.bind("<Down>",  lambda e: self._move_selection(1, 0))
        self.root.bind("<Left>",  lambda e: self._move_selection(0, -1))
        self.root.bind("<Right>", lambda e: self._move_selection(0, 1))

    # ── Таймер ────────────────────────────────────────────────────────────

    def _tick(self) -> None:
        """Оновлює таймер кожні 500 мс."""
        if self._game and self._game.state == GameState.PLAYING:
            elapsed = self._game.get_elapsed()
            self.control.update_timer(TimerFormatter.format(elapsed))
            self._update_stats()
        self.root.after(self.TIMER_INTERVAL_MS, self._tick)

    # ── Дії гравця ────────────────────────────────────────────────────────

    def _on_cell_click(self, row: int, col: int) -> None:
        self.board_widget.select_cell(row, col)
        self.root.focus_set()

    def _on_number(self, num: int) -> None:
        if self._game is None:
            return
        sel = self.board_widget.selected
        if sel is None:
            self._set_status("Виберіть клітинку")
            return
        row, col = sel
        if self._note_mode:
            self._game.toggle_note(row, col, num)
            self.board_widget.refresh()
        else:
            if not self._game.set_cell(row, col, num):
                self._set_status("Ця клітинка не може бути змінена")
            else:
                self.board_widget.refresh()
                self._update_stats()

    def _on_clear(self) -> None:
        if self._game is None:
            return
        sel = self.board_widget.selected
        if sel:
            self._game.clear_cell(*sel)
            self.board_widget.refresh()

    def _on_key(self, event: tk.Event) -> None:
        """Обробляє натискання цифр з клавіатури."""
        key = event.char
        if key.isdigit() and key != "0":
            self._on_number(int(key))
        elif key.upper() in "ABCDEFG":
            # 16x16: A=10, B=11, ...
            val = ord(key.upper()) - ord("A") + 10
            if self._game and self._game.board and val <= self._game.board.size:
                self._on_number(val)

    def _on_hint(self) -> None:
        if self._game is None:
            return
        sel = self.board_widget.selected
        if sel is None:
            self._set_status("Виберіть клітинку для підказки")
            return
        hint = self._game.use_hint(*sel)
        if hint is None:
            self._set_status("Підказка недоступна для цієї клітинки")
        else:
            self.board_widget.refresh()
            self._update_stats()
            self._set_status(f"Підказка: {hint}")

    def _on_reset(self) -> None:
        if self._game is None:
            return
        if messagebox.askyesno("Скинути", "Скинути поле до початкового стану?",
                                parent=self.root):
            self._game.reset()
            self.board_widget.refresh()
            self._set_status("Поле скинуто")

    def _on_pause(self) -> None:
        if self._game is None:
            return
        if self._game.state == GameState.PLAYING:
            self._game.pause()
            self._pause_dialog = PauseDialog(self.root, self._on_resume)
        elif self._game.state == GameState.PAUSED:
            self._on_resume()

    def _on_resume(self) -> None:
        if self._game:
            self._game.resume()
            self._set_status("Гра продовжена")

    def _on_surrender(self) -> None:
        if self._game is None:
            return
        if messagebox.askyesno("Здатися",
                                "Здатися та побачити розв'язок?",
                                parent=self.root):
            self._game.surrender()
            self.board_widget.refresh()
            self._set_status("Гру завершено")

    def _toggle_note_mode(self) -> None:
        self._note_mode = not self._note_mode
        self.board_widget.note_mode = self._note_mode
        self.control.set_note_mode(self._note_mode)
        status = "увімкнено" if self._note_mode else "вимкнено"
        self._set_status(f"Режим нотаток {status}")

    def _deselect(self) -> None:
        self.board_widget.clear_selection()

    def _move_selection(self, dr: int, dc: int) -> None:
        """Переміщає вибір клітинки стрілками."""
        if self._game is None or self._game.board is None:
            return
        sel = self.board_widget.selected
        size = self._game.board.size
        if sel:
            r = (sel[0] + dr) % size
            c = (sel[1] + dc) % size
        else:
            r, c = 0, 0
        self.board_widget.select_cell(r, c)

    # ── Нова гра ──────────────────────────────────────────────────────────

    def _show_new_game(self) -> None:
        NewGameDialog(self.root, self._start_game)

    def _start_game(self, size: int, difficulty: Difficulty) -> None:
        self._game = Game(size)

        # Підписка на події (Observer)
        self._game.on_win(self._on_win)
        self._game.on_state_change(self._on_state_change)

        self._set_status("Генерація головоломки…")
        self.root.update()

        self._game.new_game(difficulty, size)

        self.numpad.rebuild(size)
        self.board_widget.load_board(self._game.board)
        self.control.update_difficulty(
            difficulty.label(), difficulty.color()
        )
        self._update_stats()
        self._set_status(f"Нова гра: {size}×{size}, {difficulty.label()}")

    # ── Збереження / завантаження ─────────────────────────────────────────

    def _save_game(self) -> None:
        if self._game is None:
            self._set_status("Немає активної гри")
            return
        if save_game(self._game):
            self._set_status("Гру збережено")
        else:
            messagebox.showerror("Помилка", "Не вдалося зберегти гру",
                                  parent=self.root)

    def _load_game(self) -> None:
        if not has_save():
            messagebox.showinfo("Завантаження",
                                 "Збережених ігор не знайдено",
                                 parent=self.root)
            return
        game = load_game()
        if game is None:
            messagebox.showerror("Помилка",
                                  "Не вдалося завантажити гру",
                                  parent=self.root)
            return
        self._game = game
        self._game.on_win(self._on_win)
        self._game.on_state_change(self._on_state_change)
        self._game.resume()

        size = game.board.size
        self.numpad.rebuild(size)
        self.board_widget.load_board(game.board)
        if game.difficulty:
            self.control.update_difficulty(
                game.difficulty.label(), game.difficulty.color()
            )
        self._update_stats()
        self._set_status("Гру завантажено")

    def _check_saved_game(self) -> None:
        if has_save():
            if messagebox.askyesno(
                "Завантаження",
                "Знайдено збережену гру. Завантажити?",
                parent=self.root
            ):
                self._load_game()

    # ── Callbacks ─────────────────────────────────────────────────────────

    def _on_win(self) -> None:
        if self._game is None:
            return
        # Збереження рекорду
        if self._game.difficulty:
            save_score(
                self._game.board.size,
                self._game.difficulty,
                self._game.get_elapsed(),
                self._game.hints_used,
                self._game.errors_count,
            )
        delete_save()
        WinDialog(
            self.root,
            elapsed_str=self._game.get_elapsed_str(),
            moves=self._game.moves,
            hints=self._game.hints_used,
            errors=self._game.errors_count,
            on_new_game=self._show_new_game,
            on_close=lambda: None,
        )

    def _on_state_change(self, state: GameState) -> None:
        state_labels = {
            GameState.PLAYING:   "Граємо",
            GameState.PAUSED:    "Пауза",
            GameState.WON:       "Перемога!",
            GameState.GAME_OVER: "Гру завершено",
        }
        self._set_status(state_labels.get(state, ""))

    # ── Допоміжні ─────────────────────────────────────────────────────────

    def _update_stats(self) -> None:
        if self._game is None or self._game.board is None:
            return
        self.control.update_stats(
            moves=self._game.moves,
            errors=self._game.errors_count,
            hints=self._game.hints_used,
            empty=self._game.board.count_empty(),
        )

    def _set_status(self, text: str) -> None:
        self.status_var.set(text)

    def _show_rules(self) -> None:
        rules = tk.Toplevel(self.root)
        rules.title("Правила гри")
        rules.configure(bg=COLORS.bg_card)
        rules.resizable(False, False)
        text = (
            "Правила Судоку:\n\n"
            "1. Заповніть порожні клітинки числами від 1 до N\n"
            "   (де N — розмір поля: 4, 9 або 16).\n\n"
            "2. Кожен рядок повинен містити всі числа\n"
            "   від 1 до N без повторень.\n\n"
            "3. Кожен стовпець повинен містити всі числа\n"
            "   від 1 до N без повторень.\n\n"
            "4. Кожен блок √N×√N повинен містити всі числа\n"
            "   від 1 до N без повторень.\n\n"
            "Гарячі клавіші:\n"
            "  1-9 / A-G — введення числа\n"
            "  Delete / Backspace — очистити клітинку\n"
            "  N — режим нотаток\n"
            "  H — підказка\n"
            "  Стрілки — навігація по полю\n"
            "  Escape — зняти вибір\n"
        )
        tk.Label(rules, text=text, bg=COLORS.bg_card,
                 fg=COLORS.text_primary,
                 font=(FONTS.family, FONTS.size_normal),
                 justify="left", padx=24, pady=16).pack()
        tk.Button(rules, text="Зрозуміло", command=rules.destroy,
                  bg=COLORS.btn_primary, fg=COLORS.btn_text,
                  font=(FONTS.family, FONTS.size_normal, "bold"),
                  relief="flat", padx=16, pady=6).pack(pady=8)

    def _show_scores(self) -> None:
        if self._game and self._game.difficulty:
            from ui.dialogs import ScoresDialog
            ScoresDialog(self.root, self._game.board.size,
                         self._game.difficulty)
        else:
            messagebox.showinfo("Рекорди",
                                 "Спочатку розпочніть гру",
                                 parent=self.root)

    def _show_about(self) -> None:
        messagebox.showinfo(
            "Про програму",
            "Судоку\nВерсія 1.0\n\n"
            "Реалізовані типи: 4×4, 9×9, 16×16\n"
            "Рівні: Легкий, Середній, Складний, Експерт\n\n"
            "Фінальний проєкт",
            parent=self.root,
        )

    def _on_close(self) -> None:
        if self._game and self._game.state == GameState.PLAYING:
            if messagebox.askyesno("Вихід", "Зберегти гру перед виходом?",
                                    parent=self.root):
                save_game(self._game)
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()
