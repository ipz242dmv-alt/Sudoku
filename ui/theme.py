"""
ui/theme.py
Константи кольорів та шрифтів інтерфейсу.
Паттерн: Singleton через модуль — тема одна для всього застосунку.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Colors:
    # Фон
    bg_main:        str = "#1e1e2e"
    bg_card:        str = "#2a2a3e"
    bg_cell:        str = "#2d2d44"
    bg_cell_locked: str = "#252538"
    bg_cell_select: str = "#3a3a6e"
    bg_cell_peer:   str = "#28283c"
    bg_cell_same:   str = "#33335a"

    # Текст
    text_primary:   str = "#cdd6f4"
    text_secondary: str = "#a6adc8"
    text_locked:    str = "#89b4fa"
    text_error:     str = "#f38ba8"
    text_note:      str = "#a6e3a1"
    text_hint:      str = "#fab387"

    # Акцент
    accent:         str = "#89b4fa"
    accent_hover:   str = "#b4befe"
    success:        str = "#a6e3a1"
    warning:        str = "#fab387"
    danger:         str = "#f38ba8"

    # Межі
    border:         str = "#45475a"
    border_box:     str = "#cdd6f4"
    border_select:  str = "#89b4fa"

    # Кнопки
    btn_primary:    str = "#89b4fa"
    btn_secondary:  str = "#45475a"
    btn_danger:     str = "#f38ba8"
    btn_success:    str = "#a6e3a1"
    btn_text:       str = "#1e1e2e"


@dataclass(frozen=True)
class Fonts:
    family:       str = "Segoe UI"
    family_mono:  str = "Consolas"
    size_small:   int = 9
    size_normal:  int = 11
    size_large:   int = 14
    size_xlarge:  int = 18
    size_cell:    int = 20
    size_note:    int = 7
    size_title:   int = 28


COLORS = Colors()
FONTS = Fonts()
