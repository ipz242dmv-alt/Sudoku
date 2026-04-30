"""
main.py
Точка входу застосунку Судоку.

Запуск: python main.py
"""

import sys
import os

# Додаємо кореневу папку до шляху пошуку модулів
sys.path.insert(0, os.path.dirname(__file__))

from ui.main_window import MainWindow


def main() -> None:
    app = MainWindow()
    app.run()


if __name__ == "__main__":
    main()
