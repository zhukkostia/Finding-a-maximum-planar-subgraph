"""Головна функція для спільного файлу PLANAR."""
import argparse
from interface import *
from planar_algo import *
from UI_tkinter_circle import *
from reading import *

# Решта функцій визначені вище у спільному файлі.


def main():
    """Керує введенням, меню та викликом функцій проєкту."""
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("path", nargs="?")
    parser.add_argument("-h", "--help", action="store_true")
    args, extra = parser.parse_known_args()

    banner()

    if args.help:
        show_help()
        show_menu()
        return

    try:
        create_folders()
    except OSError as exc:
        error(f"Не вдалося створити папки: {exc}")
        return

    if extra:
        error("Передайте лише один шлях до файлу.")
        args.path = None

    path = None
    graph = None
    planar_graph = None

    if args.path is not None:
        path, graph = request_graph(args.path)

    while True:
        show_menu(path)
        command = ask("  Номер дії >>> ").lower()

        if command == "0":
            show_message("  Роботу завершено.")
            break

        if command == "4":
            new_path, new_graph = request_graph()
            if new_graph is not None:
                path, graph = new_path, new_graph
                planar_graph = None

        elif command == "5":
            show_help()

        elif command in ("1", "2", "3"):
            if graph is None:
                path, graph = request_graph()
                if graph is None:
                    continue

            try:
                if command == "1":
                    adjacency, _ = prepare_graph(graph)
                    if is_planar(adjacency):
                        show_message("\n  Граф є планарним.", MILK)
                    else:
                        show_message("\n  Граф не є планарним.", MILK)
                    continue

                if command == "3":
                    output_path = request_output_path(path)
                    if output_path is None:
                        continue

                if planar_graph is None:
                    show_message("\n  Побудова планарного підграфа...", GRAY)
                    planar_graph = max_planar_subgraph(graph)
                    if planar_graph is None:
                        error("Не вдалося отримати планарний підграф.")
                        continue

                planar_graph = {vertex: sorted(neighbors)
                                for vertex, neighbors in planar_graph.items()}

                if command == "2":
                    show_graphs(graph, planar_graph)
                else:
                    write_undirected_graph(planar_graph, output_path)
                    show_message(f"  Результат збережено: {output_path}", MILK)

            except Exception as exc:
                error(f"Не вдалося виконати дію: {exc}")

        elif command == "назад":
            continue

        else:
            error("Такої команди немає. Оберіть номер від 0 до 5.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
        show_message("  Роботу завершено.")
