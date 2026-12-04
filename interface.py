"""Оформлення терміналу, введення та повідомлення PLANAR."""
import os
import sys
from reading import *


MILK = "38;2;252;245;235"
BROWN = "38;2;188;145;120"
GRAY = "38;2;210;200;188"
ERROR = "38;2;207;157;137"


def color(text, code):
    """Додає колір у терміналі."""
    if sys.stdout.isatty():
        return f"\033[{code}m{text}\033[0m"
    return text


def banner():
    """Виводить логотип та авторів проєкту."""
    print(color("\n      ●         P L A N A R", MILK))
    print(color("     ╱│╲", MILK) + "        "
          + color("Пошук максимального", BROWN))
    print(color("    ╱ ● ╲", MILK) + "       "
          + color("планарного підграфа", BROWN))
    print(color("   ╱╱   ╲╲", MILK))
    print(color("  ●───────●", MILK))
    print(color("─" * 55, BROWN))
    print(color("  Над проєктом працювали:", GRAY))
    print(color("  Мельничук Валерія, Табачин Маркіян,", GRAY))
    print(color("  Корнилюк Роман, Жук Костянтин, Пасічник Ярослав.", GRAY))
    print()


def show_help():
    """Пояснює, як ввести шлях до файлу."""
    print("  Вкажіть шлях до CSV-файлу з ребрами графа.\n")
    print("  Повний шлях:       /Users/user/graphs/graph.csv")
    print("  Відносний шлях:    graphs/graph.csv")
    print("  У поточній папці:  graph.csv\n")


def show_menu(path=None):
    """Виводить доступні команди."""
    print(color("\n" + "─" * 55, BROWN))
    if path is not None:
        print(color(f"  Поточний граф: {os.path.basename(path)}", GRAY))
    else:
        print(color("  Граф ще не завантажено.", GRAY))
    print(color("\n  Введіть номер дії (0–5)\n", MILK))
    print(color("  1.", BROWN) + " Перевірити планарність\n")
    print(color("  2.", BROWN) + " Переглянути планарний підграф")
    print(color("     Порівняти початковий та отриманий графи.\n", GRAY))
    print(color("  3.", BROWN) + " Зберегти планарний підграф")
    print(color("     Записати результат в інший CSV-файл.\n", GRAY))
    if path is None:
        print(color("  4.", BROWN) + " Завантажити граф\n")
    else:
        print(color("  4.", BROWN) + " Завантажити інший граф\n")
    print(color("  5.", BROWN) + " Довідка\n")
    print(color("  0.", BROWN) + " Вийти\n")


def show_message(text, code=None):
    """Виводить повідомлення, за потреби додаючи колір."""
    if code is not None:
        text = color(text, code)
    print(text)


def error(message):
    """Виводить зрозуміле повідомлення про помилку."""
    show_message(f"  Помилка: {message}", ERROR)


def ask(message):
    """Зчитує відповідь. Дозволяє вийти з будь-якого запиту."""
    answer = input(color(message, BROWN)).strip()

    if answer.lower() in ("вийти", "exit"):
        show_message("  Роботу завершено.")
        sys.exit(0)

    return answer


def normalize_path(path):
    """Прибирає зовнішні лапки та розкриває відносний шлях."""
    if len(path) >= 2 and path[0] == path[-1] and path[0] in ('"', "'"):
        path = path[1:-1]

    if not path.strip():
        raise ValueError("Шлях не може бути порожнім.")

    return os.path.abspath(os.path.expanduser(path))


def request_graph(path=None):
    """Запитує шлях і викликає функцію читання графа."""
    if path is None:
        show_help()
        print("  Для повернення до меню введіть «назад».\n")

    while True:
        if path is None:
            path = ask("  Шлях до файлу >>> ")

        if path.lower() == "назад":
            return None, None

        try:
            path = normalize_path(path)
            if os.path.isdir(path):
                raise ValueError("Ви вказали папку замість файлу.")

            graph = read_undirected_graph(path)
            show_message(f"  Файл «{os.path.basename(path)}» завантажено.", MILK)
            return path, graph

        except (ValueError, TypeError, OSError) as exc:
            error(exc)
            print("  Вкажіть коректний шлях або введіть «назад».")
            path = None


def request_output_path(source_path):
    """Запитує шлях для запису та підтвердження перезапису."""
    print("\n  Введіть шлях до вихідного CSV-файлу.")
    print("  Наприклад: result.csv. Для повернення введіть «назад».")

    while True:
        path = ask("  Шлях для збереження >>> ")
        if path.lower() == "назад":
            return None

        try:
            path = normalize_path(path)

            if os.path.isdir(path):
                raise ValueError("Ви вказали папку замість файлу.")
            if not path.lower().endswith(".csv"):
                raise ValueError("Потрібен файл із розширенням .csv.")
            if not os.path.isdir(os.path.dirname(path)):
                raise ValueError("Папка для збереження не існує.")
            if path == source_path:
                raise ValueError("Вкажіть інший файл, щоб не змінити початковий граф.")

            if os.path.exists(path):
                while True:
                    answer = ask("  Файл існує. Перезаписати? (так/ні) >>> ").lower()
                    if answer == "так":
                        return path
                    if answer in ("ні", "назад"):
                        return None
                    error("Введіть «так» або «ні».")

            return path

        except (ValueError, OSError) as exc:
            error(exc)
