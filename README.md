# 🎮 Судоку

Десктопний застосунок для гри в Судоку, написаний на Python з використанням tkinter.

## Функціональність

| Функція | Опис |
|---------|------|
| Типи полів | 4×4, 9×9, 16×16 |
| Рівні складності | Легкий, Середній, Складний, Експерт |
| Режим нотаток | Запис можливих чисел у клітинки |
| Підказки | Відкриття правильного значення клітинки |
| Автоперевірка | Підсвічування помилок у реальному часі |
| Збереження | Збереження/завантаження гри (JSON) |
| Таймер | Відлік часу з паузою |
| Рекорди | Таблиця найкращих результатів |
| Навігація | Клавіатура + миша |

## Запуск

```bash
python main.py
```

**Вимоги:** Python 3.9+, tkinter (входить у стандартну бібліотеку)

## Структура проєкту

```
sudoku/
├── main.py               # Точка входу
├── core/
│   ├── board.py          # Модель поля (Board)
│   ├── difficulty.py     # Рівні складності (Difficulty)
│   ├── generator.py      # Генератор головоломок (backtracking)
│   └── game.py           # Фасад ігрової логіки (Game, GameState)
├── ui/
│   ├── theme.py          # Кольори та шрифти
│   ├── cell_widget.py    # Клітинка поля
│   ├── board_widget.py   # Ігрове поле
│   ├── numpad_widget.py  # Кнопки введення чисел
│   ├── control_panel.py  # Панель управління
│   ├── dialogs.py        # Діалогові вікна
│   └── main_window.py    # Головне вікно (Controller)
├── utils/
│   ├── storage.py        # Збереження/завантаження (Repository)
│   └── timer.py          # Форматування часу
├── tests/
│   ├── test_board.py     # Тести Board
│   ├── test_generator.py # Тести Generator
│   ├── test_game.py      # Інтеграційні тести Game
│   └── test_storage.py   # Тести Storage
└── saves/                # Файли збереження (auto-created)
```

## Гарячі клавіші

| Клавіша | Дія |
|---------|-----|
| 1–9 / A–G | Введення числа |
| Delete / Backspace | Очистити клітинку |
| N | Режим нотаток |
| H | Підказка |
| ↑↓←→ | Навігація по полю |
| Escape | Зняти вибір |

## Programming Principles

1. **SRP (Single Responsibility)** — кожен клас має одну відповідальність: `Board` — стан поля, `Generator` — генерація, `Game` — ігрова логіка, `MainWindow` — UI координація. [core/board.py](core/board.py), [core/game.py](core/game.py)

2. **OCP (Open/Closed)** — `Generator` використовує паттерн Strategy: алгоритм генерації інкапсульований у методах і може бути замінений без зміни публічного API. [core/generator.py](core/generator.py)

3. **DIP (Dependency Inversion)** — `Game` не залежить від UI; UI підписується на події через callbacks (Observer). [core/game.py](core/game.py)

4. **DRY (Don't Repeat Yourself)** — логіка перевірки рядка/стовпця/блоку не дублюється; `is_board_valid` викликає три перевірки. [core/board.py](core/board.py)

5. **KISS (Keep It Simple)** — `TimerFormatter` — один статичний метод без зайвого стану. [utils/timer.py](utils/timer.py)

6. **Fail Fast** — конструктори `Board`, `Generator`, `Currency` кидають `ValueError` при некоректних параметрах. [core/board.py](core/board.py)

## Design Patterns

1. **Facade** — `Game` ([core/game.py](core/game.py)) приховує складність взаємодії `Board` + `Generator` + таймер за простим API.

2. **Observer** — `Game.on_win()`, `Game.on_state_change()`, `Game.on_cell_change()` реалізують підписку UI на події моделі без прямої залежності. [core/game.py](core/game.py)

3. **Strategy** — алгоритм генерації (`_solve`) інкапсульований; параметр `randomize` перемикає стратегію заповнення. [core/generator.py](core/generator.py)

4. **Repository** — `utils/storage.py` абстрагує деталі збереження (JSON-файл) за стабільним API: `save_game`, `load_game`, `get_scores`.

5. **Factory Method** — `Board.from_puzzle()` ([core/board.py](core/board.py)) — альтернативний конструктор.

## Refactoring Techniques

1. **Extract Method** — логіку перевірки рядка/стовпця/блоку винесено в окремі методи `is_row_valid`, `is_col_valid`, `is_box_valid`.
2. **Replace Magic Number with Named Constant** — `VALID_SIZES`, `DIFFICULTY_TABLE`, `TIMER_INTERVAL_MS`.
3. **Introduce Parameter Object** — `DifficultySettings` замість набору параметрів.
4. **Separate Query from Modifier** — getter-методи не змінюють стан (`get_cell`, `get_notes`).
5. **Replace Conditional with Polymorphism** — `Difficulty.label()`, `Difficulty.color()` замість `if/elif` ланцюжків.
6. **Extract Class** — `TimerFormatter` виділено з `Game`.
7. **Encapsulate Field** — всі поля `Board` і `Game` приватні, доступ через методи.

## Тестування

```bash
# Всі тести
python -m pytest tests/ -v

# або через unittest
python -m unittest discover tests/
```
