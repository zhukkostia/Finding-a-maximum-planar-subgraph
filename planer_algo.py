"""Пошук максимального планарного підграфу точним перебором."""

from collections.abc import Callable
from itertools import combinations  # pylint: disable=unused-import

Graph = dict[str, list[str]]
Adjacency = dict[str, set[str]]
Edge = tuple[str, str]


# ---------------------------------------------------------------------------
# 1. Підготовка даних
# ---------------------------------------------------------------------------

def prepare_graph(graph: Graph) -> tuple[Adjacency, list[Edge]]:


    """Готує граф до перебору: множини сусідів і список усіх ребер."""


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
    """Повертає, те скільки мінімум ребер треба видалити"""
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
    """ТИМЧАСОВА перевірка через бібліотеку networkx"""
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

    adjacency, edges = prepare_graph(graph)
    if len(edges) > max_edges:
        raise ValueError(f"задофіга ребер чуваче, в тебе аж {len(edges)}, збав оборотів козаче, а то максимум тільки {max_edges}")
    start_del = min_edges_to_remove(len(adjacency), len(edges))
    for i in range(start_del, len(edges)+1):
        for delit in combinations(edges, i):
            new_graph = {}
            for ver, x in adjacency.items():
                new_graph[ver] = set(x)
            for first, second in delit:
                new_graph[first].discard(second)
                new_graph[second].discard(first)
            if planarity_test(new_graph):
                result = {}
                for s, d in new_graph.items():
                    result[s] = sorted(d)
                return result
            for first, second in delit:
                new_graph[first].add(second)
                new_graph[second].add(first)


def complete_graph(size: int) -> Graph:
    """Повний граф K_n: кожна вершина з'єднана з кожною іншою.

    Вершини — рядки "0", "1", ..., str(size - 1).

    >>> complete_graph(3)
    {'0': ['1', '2'], '1': ['0', '2'], '2': ['0', '1']}
    >>> complete_graph(1)
    {'0': []}
    >>> sum(len(neighbours) for neighbours in complete_graph(5).values()) // 2
    10
    """
    graph = {}
    for vertex in range(size):
        neighbours = [str(other) for other in range(size) if other != vertex]
        graph[str(vertex)] = sorted(neighbours)
    return graph


def complete_bipartite(left: int, right: int) -> Graph:
    """Повний двочастковий граф K_m,n.

    Ліва група — вершини "L0", "L1", ..., права — "R0", "R1", ...
    Кожна вершина лівої групи з'єднана з кожною вершиною правої,
    усередині груп ребер немає. Спершу йдуть ключі лівої групи, потім правої.

    >>> complete_bipartite(1, 2)
    {'L0': ['R0', 'R1'], 'R0': ['L0'], 'R1': ['L0']}
    >>> sum(len(neighbours) for neighbours in complete_bipartite(3, 3).values()) // 2
    9
    """
    left_names = [f"L{index}" for index in range(left)]
    right_names = [f"R{index}" for index in range(right)]

    graph = {}
    for vertex in left_names:
        graph[vertex] = sorted(right_names)
    for vertex in right_names:
        graph[vertex] = sorted(left_names)
    return graph


def path_graph(size: int) -> Graph:
    """Шлях: вершини "0", "1", ... з'єднані по черзі, кожна з наступною.

    >>> path_graph(3)
    {'0': ['1'], '1': ['0', '2'], '2': ['1']}
    >>> path_graph(1)
    {'0': []}
    """
    graph = {}
    for vertex in range(size):
        neighbours = []
        if vertex > 0:
            neighbours.append(str(vertex - 1))
        if vertex < size - 1:
            neighbours.append(str(vertex + 1))
        graph[str(vertex)] = sorted(neighbours)
    return graph


def cycle_graph(size: int) -> Graph:
    """Цикл: як шлях, але остання вершина ще з'єднана з першою. size >= 3.

    >>> cycle_graph(4)
    {'0': ['1', '3'], '1': ['0', '2'], '2': ['1', '3'], '3': ['0', '2']}
    >>> sum(len(neighbours) for neighbours in cycle_graph(5).values()) // 2
    5
    """
    graph = {}
    for vertex in range(size):
        previous = str((vertex - 1) % size)
        following = str((vertex + 1) % size)
        graph[str(vertex)] = sorted([previous, following])
    return graph


def star_graph(leaves: int) -> Graph:
    """Зірка (найпростіше дерево): центр "0" з'єднаний з вершинами "1".."leaves".

    >>> star_graph(3)
    {'0': ['1', '2', '3'], '1': ['0'], '2': ['0'], '3': ['0']}
    >>> star_graph(0)
    {'0': []}
    """
    leaf_names = [str(index) for index in range(1, leaves + 1)]

    graph = {"0": sorted(leaf_names)}
    for vertex in leaf_names:
        graph[vertex] = ["0"]
    return graph


if __name__ == "__main__":
    import doctest

    print(doctest.testmod())
