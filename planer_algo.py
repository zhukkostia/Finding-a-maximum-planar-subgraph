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

    
    """Повертає планарний підграф з найбільшою можливою кількістю ребер."""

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


if __name__ == "__main__":
    import doctest

    print(doctest.testmod())
