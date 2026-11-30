"""Пошук максимального планарного підграфу точним перебором.

Граф подається словником: ключ — вершина (рядок), значення — список сусідів.
Вхідний граф уже коректний: симетричний, без петель і повторів.

Ідея алгоритму: спершу пробуємо не викидати жодного ребра, потім перебираємо
всі способи викинути 1 ребро, потім 2 і так далі. Перший знайдений планарний
варіант має найбільшу можливу кількість ребер.

Запуск доктестів:  python max_planar.py
Поки функцію не написано, її доктести падають з NotImplementedError — це
нормально. Пишіть функції по черзі, поки всі тести не пройдуть.
"""

from collections.abc import Callable
from itertools import combinations  # pylint: disable=unused-import

Graph = dict[str, list[str]]
Adjacency = dict[str, set[str]]
Edge = tuple[str, str]


# ---------------------------------------------------------------------------
# 1. Підготовка даних
# ---------------------------------------------------------------------------

def prepare_graph(graph: Graph) -> tuple[Adjacency, list[Edge]]:
    """Готує граф до перебору: множини сусідів і список усіх ребер.

    Робить дві речі:
    1. Замінює кожен список сусідів на множину (set). Вершини без сусідів
       залишаються. Вхідний словник НЕ змінюється, створюється новий.
    2. Складає список усіх ребер, де кожне ребро трапляється рівно один раз:
       пара (u, v) береться лише тоді, коли u < v. Список відсортований,
       щоб порядок перебору був завжди однаковий.

    Вхід:  словник вершина -> список сусідів.
    Вихід: пара (словник вершина -> множина сусідів, список ребер).
    """
    result = []
    new_dick = {}
    for i, j in graph.items():
        if i not in new_dick:
            new_dick[i] = set()
            for k in j:
                if k not in new_dick[i]:
                    new_dick[i].add(k)
        for l in j:
            sort = sorted([i, l])
            if tuple(sort) not in result:
                result.append(tuple(sort))
    return new_dick, result


def min_edges_to_remove(vertices: int, edges: int) -> int:
    """Повертає, скільки ребер ЩОНАЙМЕНШЕ доведеться викинути.

    У планарному графі з V >= 3 вершинами не більше ніж 3V - 6 ребер.
    Якщо ребер більше, різницю треба викинути в будь-якому разі,
    тож перебір можна починати одразу з цієї кількості.
    Якщо вершин менше трьох або ребер не більше 3V - 6, повертає 0.

    Вхід:  кількість вершин і кількість ребер.
    Вихід: ціле число >= 0.
    """
    if vertices < 3:
        return 0
    maks = 3*vertices - 6
    if edges > maks:
        return edges - maks
    return 0


# ---------------------------------------------------------------------------
# 2. Тимчасова перевірка на планарність (бібліотека networkx)
# ---------------------------------------------------------------------------

def library_is_planar(adjacency: Adjacency) -> bool:
    """ТИМЧАСОВА перевірка через бібліотеку networkx, поки немає свого is_planar.

    networkx НЕ входить у стандартний Python: її треба встановити командою
    pip install networkx. У фінальній версії цю функцію треба прибрати
    і передавати в max_planar_subgraph справжній is_planar від напарника.

    Як працює: з словника будується граф networkx.Graph(adjacency).
    check_planarity повертає пару (True/False, укладка) — нам потрібне
    лише перше значення. Імпорт стоїть усередині функції, щоб решта файлу
    працювала навіть без networkx.

    Вхід:  словник вершина -> множина сусідів.
    Вихід: True або False.

    >>> library_is_planar(prepare_graph(complete_graph(4))[0])
    True
    >>> library_is_planar(prepare_graph(complete_graph(5))[0])
    False
    >>> library_is_planar(prepare_graph(complete_bipartite(3, 3))[0])
    False
    >>> library_is_planar({})
    True
    """
    import networkx  # pylint: disable=import-outside-toplevel

    is_planar_graph, _ = networkx.check_planarity(networkx.Graph(adjacency))
    return is_planar_graph


# ---------------------------------------------------------------------------
# 3. Головна функція
# ---------------------------------------------------------------------------

MAX_EDGES_DEFAULT = 30


def max_planar_subgraph(graph: Graph,
                        planarity_test: Callable[[Adjacency], bool] = library_is_planar,
                        max_edges: int = MAX_EDGES_DEFAULT) -> Graph:
    """Повертає планарний підграф з найбільшою можливою кількістю ребер.

    Кроки:
    1. prepare_graph -> множини сусідів і список ребер.
    2. Якщо ребер більше за max_edges — ValueError з повідомленням
       "graph has <E> edges, exact search supports at most <max_edges>".
    3. Нижня межа k через min_edges_to_remove.
    4. Для k від нижньої межі вгору перебрати всі способи вибрати k ребер
       (itertools.combinations). Для кожного способу:
       - зробити КОПІЮ графу, разом з копіями множин сусідів;
         без копії перший же варіант зіпсує оригінал і всі наступні
         перевірки будуть неправильні;
       - з копії прибрати вибрані ребра (для ребра (A, B) прибрати
         B із сусідів A і A із сусідів B);
       - перевірити planarity_test.
       Перший планарний варіант одразу повернути у вхідному форматі:
       вершина -> відсортований список сусідів.
    Усі вершини мають залишитися у відповіді, навіть якщо в них немає ребер.

    Вхід:  граф у вхідному форматі, функція перевірки планарності,
           запобіжник на кількість ребер.
    Вихід: граф у вхідному форматі.

    >>> max_planar_subgraph(path_graph(3))
    {'0': ['1'], '1': ['0', '2'], '2': ['1']}
    >>> result = max_planar_subgraph(complete_graph(5))
    >>> sum(len(neighbours) for neighbours in result.values()) // 2
    9
    >>> sorted(result)
    ['0', '1', '2', '3', '4']
    >>> result = max_planar_subgraph(complete_bipartite(3, 3))
    >>> sum(len(neighbours) for neighbours in result.values()) // 2
    8
    >>> result = max_planar_subgraph(complete_graph(6))
    >>> sum(len(neighbours) for neighbours in result.values()) // 2
    12
    >>> max_planar_subgraph(star_graph(4)) == star_graph(4)
    True
    >>> max_planar_subgraph({"A": []})
    {'A': []}
    >>> max_planar_subgraph(complete_graph(9))
    Traceback (most recent call last):
        ...
    ValueError: graph has 36 edges, exact search supports at most 30
    """
    raise NotImplementedError


# ---------------------------------------------------------------------------
# 4. Тестові графи (усі повертають вхідний формат з відсортованими сусідами)
# ---------------------------------------------------------------------------

def complete_graph(size: int) -> Graph:
    """Повний граф K_n: кожна вершина з'єднана з кожною іншою.

    Вершини — рядки "0", "1", ..., str(size - 1).

    >>> complete_graph(3)
    {'0': ['1', '2'], '1': ['0', '2'], '2': ['0', '1']}
    >>> complete_graph(1)
    {'0': []}
    >>> len(prepare_graph(complete_graph(5))[1])
    10
    """
    raise NotImplementedError


def complete_bipartite(left: int, right: int) -> Graph:
    """Повний двочастковий граф K_m,n.

    Ліва група — вершини "L0", "L1", ..., права — "R0", "R1", ...
    Кожна вершина лівої групи з'єднана з кожною вершиною правої,
    усередині груп ребер немає. Спершу йдуть ключі лівої групи, потім правої.

    >>> complete_bipartite(1, 2)
    {'L0': ['R0', 'R1'], 'R0': ['L0'], 'R1': ['L0']}
    >>> len(prepare_graph(complete_bipartite(3, 3))[1])
    9
    """
    raise NotImplementedError


def path_graph(size: int) -> Graph:
    """Шлях: вершини "0", "1", ... з'єднані по черзі, кожна з наступною.

    >>> path_graph(3)
    {'0': ['1'], '1': ['0', '2'], '2': ['1']}
    >>> path_graph(1)
    {'0': []}
    """
    raise NotImplementedError


def cycle_graph(size: int) -> Graph:
    """Цикл: як шлях, але остання вершина ще з'єднана з першою. size >= 3.

    >>> cycle_graph(4)
    {'0': ['1', '3'], '1': ['0', '2'], '2': ['1', '3'], '3': ['0', '2']}
    >>> len(prepare_graph(cycle_graph(5))[1])
    5
    """
    raise NotImplementedError


def star_graph(leaves: int) -> Graph:
    """Зірка (найпростіше дерево): центр "0" з'єднаний з вершинами "1".."leaves".

    >>> star_graph(3)
    {'0': ['1', '2', '3'], '1': ['0'], '2': ['0'], '3': ['0']}
    """
    raise NotImplementedError


if __name__ == "__main__":
    import doctest

    print(doctest.testmod())
