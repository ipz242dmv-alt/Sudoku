"""
core/difficulty.py
Рівні складності гри та відповідні параметри генерації.
"""

from enum import Enum, auto
from dataclasses import dataclass


class Difficulty(Enum):
    """Рівні складності Судоку."""
    EASY   = auto()
    MEDIUM = auto()
    HARD   = auto()
    EXPERT = auto()

    def label(self) -> str:
        """Локалізована назва рівня."""
        return {
            Difficulty.EASY:   "Легкий",
            Difficulty.MEDIUM: "Середній",
            Difficulty.HARD:   "Складний",
            Difficulty.EXPERT: "Експерт",
        }[self]

    def color(self) -> str:
        """Колір для відображення рівня."""
        return {
            Difficulty.EASY:   "#27ae60",
            Difficulty.MEDIUM: "#f39c12",
            Difficulty.HARD:   "#e74c3c",
            Difficulty.EXPERT: "#8e44ad",
        }[self]


@dataclass(frozen=True)
class DifficultySettings:
    """
    Параметри генерації для конкретного розміру та рівня складності.
    cells_to_remove — скільки клітинок прибирається з повного поля.
    """
    difficulty: Difficulty
    board_size: int
    cells_to_remove: int


# Таблиця параметрів для кожної комбінації розмір × складність
DIFFICULTY_TABLE: dict[tuple[int, Difficulty], DifficultySettings] = {
    # 4×4
    (4, Difficulty.EASY):   DifficultySettings(Difficulty.EASY,   4,  4),
    (4, Difficulty.MEDIUM): DifficultySettings(Difficulty.MEDIUM, 4,  6),
    (4, Difficulty.HARD):   DifficultySettings(Difficulty.HARD,   4,  8),
    (4, Difficulty.EXPERT): DifficultySettings(Difficulty.EXPERT, 4, 10),
    # 9×9
    (9, Difficulty.EASY):   DifficultySettings(Difficulty.EASY,   9, 30),
    (9, Difficulty.MEDIUM): DifficultySettings(Difficulty.MEDIUM, 9, 40),
    (9, Difficulty.HARD):   DifficultySettings(Difficulty.HARD,   9, 50),
    (9, Difficulty.EXPERT): DifficultySettings(Difficulty.EXPERT, 9, 58),
    # 16×16
    (16, Difficulty.EASY):   DifficultySettings(Difficulty.EASY,   16,  80),
    (16, Difficulty.MEDIUM): DifficultySettings(Difficulty.MEDIUM, 16, 120),
    (16, Difficulty.HARD):   DifficultySettings(Difficulty.HARD,   16, 160),
    (16, Difficulty.EXPERT): DifficultySettings(Difficulty.EXPERT, 16, 200),
}


def get_settings(board_size: int, difficulty: Difficulty) -> DifficultySettings:
    """Повертає налаштування для заданого розміру та рівня складності."""
    key = (board_size, difficulty)
    if key not in DIFFICULTY_TABLE:
        raise ValueError(f"Немає налаштувань для {board_size}×{board_size}, {difficulty}")
    return DIFFICULTY_TABLE[key]
