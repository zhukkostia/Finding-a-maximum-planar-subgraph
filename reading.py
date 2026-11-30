"""
Читання графу з CSV-файлу у вигляді {вершина: [сусіди]}.
Запуск тестів: python -m doctest -v graph_reader.py
"""
import csv
import os
import tempfile


def _tmp(text):
    """Для doctest-ів: створює тимчасовий csv-файл і повертає шлях."""
    fd, path = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return path


def _read_edges(path):
    """
    Перевіряє файл і повертає список ребер [(u, v), ...].

    >>> _read_edges(123)
    Traceback (most recent call last):
        ...
    TypeError: Шлях до файлу має бути рядком.
    >>> _read_edges("nonexistent.csv")
    Traceback (most recent call last):
        ...
    ValueError: Файл 'nonexistent.csv' не знайдено.
    >>> _read_edges(_tmp("a,b,c\\n"))  # doctest: +ELLIPSIS
    Traceback (most recent call last):
        ...
    ValueError: ...рядок 1: має бути 2 колонки.
    >>> _read_edges(_tmp("a,\\n"))  # doctest: +ELLIPSIS
    Traceback (most recent call last):
        ...
    ValueError: ...рядок 1: порожня вершина.
    >>> _read_edges(_tmp("\\n\\n"))  # doctest: +ELLIPSIS
    Traceback (most recent call last):
        ...
    ValueError: ...немає жодного ребра.
    """
    if not isinstance(path, str):
        raise TypeError("Шлях до файлу має бути рядком.")
    if not os.path.isfile(path):
        raise ValueError(f"Файл '{path}' не знайдено.")
    if not path.lower().endswith(".csv"):
        raise ValueError(f"'{path}': потрібен файл .csv.")

    edges = []
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            for row in reader:
                if not row:
                    continue  # порожній рядок
                if len(row) != 2:
                    raise ValueError(
                        f"'{path}': рядок {reader.line_num}: має бути 2 колонки."
                    )
                u, v = row[0].strip(), row[1].strip()
                if not u or not v:
                    raise ValueError(
                        f"'{path}': рядок {reader.line_num}: порожня вершина."
                    )
                edges.append((u, v))
    except UnicodeDecodeError:
        raise ValueError(f"'{path}': файл не в кодуванні UTF-8.") from None
    except (csv.Error, OSError) as e:
        raise ValueError(f"'{path}': не вдалося прочитати ({e}).") from None

    if not edges:
        raise ValueError(f"'{path}': немає жодного ребра.")
    return edges


def read_undirected_graph(path):
    """
    Неорієнтований граф: {вершина: [сусіди]}. Петлі ігноруються.

    >>> read_undirected_graph(_tmp("a,b\\nb,c\\nc,a\\nc,d\\n"))
    {'a': ['b', 'c'], 'b': ['a', 'c'], 'c': ['b', 'a', 'd'], 'd': ['c']}
    >>> read_undirected_graph(_tmp(" a , b \\nb,a\\nx,x\\n"))
    {'a': ['b'], 'b': ['a'], 'x': []}
    """
    graph = {}
    for u, v in _read_edges(path):
        if u not in graph:
            graph[u] = []
        if v not in graph:
            graph[v] = []
        if u != v:
            if v not in graph[u]:
                graph[u].append(v)
            if u not in graph[v]:
                graph[v].append(u)
    return graph


def read_directed_graph(path):
    """
    Орієнтований граф: {вершина: [вершини, куди веде ребро]}. Петлі ігноруються.

    >>> read_directed_graph(_tmp("a,b\\nb,c\\nc,a\\nc,d\\n"))
    {'a': ['b'], 'b': ['c'], 'c': ['a', 'd'], 'd': []}
    >>> read_directed_graph(_tmp("a,b\\nb,a\\nz,z\\n"))
    {'a': ['b'], 'b': ['a'], 'z': []}
    """
    graph = {}
    for u, v in _read_edges(path):
        if u not in graph:
            graph[u] = []
        if v not in graph:
            graph[v] = []
        if u != v and v not in graph[u]:
            graph[u].append(v)
    return graph


if __name__ == "__main__":
    import doctest
    doctest.testmod()

    try:
        print(read_undirected_graph("test.csv"))
        # {'a': ['b', 'c'], 'b': ['a', 'c'], 'c': ['b', 'a', 'd'], 'd': ['c']}

        print(read_directed_graph("test.csv"))
        # {'a': ['b'], 'b': ['c'], 'c': ['a', 'd'], 'd': []}
    except (ValueError, TypeError) as e:
        print("Помилка:", e)
