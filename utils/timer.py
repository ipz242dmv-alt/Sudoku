"""
utils/timer.py
Допоміжний клас для відображення таймера в UI.
"""


class TimerFormatter:
    """Форматує секунди у рядок MM:SS або HH:MM:SS."""

    @staticmethod
    def format(seconds: float) -> str:
        total = int(seconds)
        h = total // 3600
        m = (total % 3600) // 60
        s = total % 60
        if h > 0:
            return f"{h:02d}:{m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"
