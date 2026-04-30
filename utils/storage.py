"""
utils/storage.py
Збереження та завантаження стану гри у JSON-файл.
Паттерн: Repository — абстракція над збереженням даних.
"""

from __future__ import annotations
import json
import os
from datetime import datetime
from typing import Optional

from core.board import Board
from core.difficulty import Difficulty
from core.game import Game, GameState


SAVE_DIR = os.path.join(os.path.dirname(__file__), "..", "saves")
SAVE_FILE = os.path.join(SAVE_DIR, "sudoku_save.json")
SCORES_FILE = os.path.join(SAVE_DIR, "scores.json")


def _ensure_dir() -> None:
    os.makedirs(SAVE_DIR, exist_ok=True)


# ── Збереження/завантаження поточної гри ──────────────────────────────────

def save_game(game: Game) -> bool:
    """
    Зберігає поточний стан гри у файл.
    Повертає True якщо успішно.
    """
    if game.board is None:
        return False
    _ensure_dir()
    board = game.board
    data = {
        "version": 1,
        "timestamp": datetime.now().isoformat(),
        "board_size": board.size,
        "difficulty": game.difficulty.name if game.difficulty else None,
        "elapsed": game.get_elapsed(),
        "hints_used": game.hints_used,
        "moves": game.moves,
        "errors_count": game.errors_count,
        "solution": board.solution,
        "puzzle": board.puzzle,
        "current": board.current,
        "locked": board.locked,
        "notes": [
            [list(board.notes[r][c]) for c in range(board.size)]
            for r in range(board.size)
        ],
    }
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except OSError:
        return False


def load_game() -> Optional[Game]:
    """
    Завантажує збережену гру.
    Повертає Game або None якщо файл не знайдено / пошкоджено.
    """
    if not os.path.exists(SAVE_FILE):
        return None
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        size = data["board_size"]
        difficulty = Difficulty[data["difficulty"]] if data["difficulty"] else None
        board = Board.from_puzzle(data["solution"], data["puzzle"])
        board.current = data["current"]
        board.locked = data["locked"]
        board.notes = [
            [set(data["notes"][r][c]) for c in range(size)]
            for r in range(size)
        ]
        board._update_errors()

        game = Game(size)
        game._board = board
        game._difficulty = difficulty
        game._elapsed = data.get("elapsed", 0.0)
        game._hints_used = data.get("hints_used", 0)
        game._moves = data.get("moves", 0)
        game._errors_count = data.get("errors_count", 0)
        game._state = GameState.PAUSED  # відновлюємо у паузі
        return game
    except (KeyError, json.JSONDecodeError, ValueError):
        return None


def delete_save() -> None:
    """Видаляє файл збереження."""
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)


def has_save() -> bool:
    """Перевіряє чи існує файл збереження."""
    return os.path.exists(SAVE_FILE)


# ── Таблиця рекордів ──────────────────────────────────────────────────────

def save_score(board_size: int, difficulty: Difficulty,
               elapsed: float, hints: int, errors: int) -> None:
    """Зберігає результат у таблицю рекордів."""
    _ensure_dir()
    scores = _load_scores()
    key = f"{board_size}_{difficulty.name}"
    entry = {
        "time": round(elapsed),
        "hints": hints,
        "errors": errors,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    if key not in scores:
        scores[key] = []
    scores[key].append(entry)
    # Зберігаємо топ-10 для кожного типу
    scores[key] = sorted(scores[key], key=lambda x: x["time"])[:10]
    with open(SCORES_FILE, "w", encoding="utf-8") as f:
        json.dump(scores, f, indent=2, ensure_ascii=False)


def get_scores(board_size: int, difficulty: Difficulty) -> list[dict]:
    """Повертає таблицю рекордів для конкретного типу гри."""
    scores = _load_scores()
    key = f"{board_size}_{difficulty.name}"
    return scores.get(key, [])


def _load_scores() -> dict:
    if not os.path.exists(SCORES_FILE):
        return {}
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}
