"""Пошук максимального планарного підграфу точним перебором."""

from collections.abc import Callable
from itertools import combinations  # pylint: disable=unused-import
import random
import networkx  # pylint: disable=import-outside-toplevel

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

    def greedy_planar_subgraph(adjacency,
                               edges: list,
                               planarity_test = library_is_planar):

        max_result = None
        max_len = 0
        for i in range(5):
            new_new_graph = {}
            order = edges
            generator = random.Random(67)
            generator.shuffle(order)
            for i in order:
                for x, _ in adjacency.items():
                    if x not in new_new_graph:
                        new_new_graph[x] = set()
                one, two = i
                new_new_graph[one].add(two)
                new_new_graph[two].add(one)
                if not planarity_test(new_new_graph):
                    order.remove(i)
                    new_new_graph[one].discard(two)
                    new_new_graph[two].discard(one)
                continue
            _, new_edges = prepare_graph(new_new_graph)
            if len(new_edges) > max_len:
                max_result = new_new_graph
        return max_result






    if len(edges) > max_edges:
        #raise ValueError(f"задофіга ребер чуваче, в тебе аж {len(edges)}, збав оборотів козаче, а то максимум тільки {max_edges}")
        return greedy_planar_subgraph(adjacency, edges)
    start_del = min_edges_to_remove(len(adjacency), len(edges))
    for i in range(start_del, len(edges)+1):
        for delit in combinations(edges, i):
            new_graph = {}
            for ver, x in adjacency.items():
                new_graph[ver] = list(x)
            for first, second in delit:
                new_graph[first].remove(second)
                new_graph[second].remove(first)
            if planarity_test(new_graph):
                result = {}
                for s, d in new_graph.items():
                    result[s] = sorted(d)
                return result
            for first, second in delit:
                new_graph[first].append(second)
                new_graph[second].append(first)


PETERSEN = {
    "o0": ["o1", "o4", "i0"], "o1": ["o0", "o2", "i1"], "o2": ["o1", "o3", "i2"],
    "o3": ["o2", "o4", "i3"], "o4": ["o3", "o0", "i4"],
    "i0": ["i2", "i3", "o0"], "i1": ["i3", "i4", "o1"], "i2": ["i4", "i0", "o2"],
    "i3": ["i0", "i1", "o3"], "i4": ["i1", "i2", "o4"],
}

K9 = {
    "A": ["B", "C", "D", "E", "F", "G", "H", "I"],
    "B": ["A", "C", "D", "E", "F", "G", "H", "I"],
    "C": ["A", "B", "D", "E", "F", "G", "H", "I"],
    "D": ["A", "B", "C", "E", "F", "G", "H", "I"],
    "E": ["A", "B", "C", "D", "F", "G", "H", "I"],
    "F": ["A", "B", "C", "D", "E", "G", "H", "I"],
    "G": ["A", "B", "C", "D", "E", "F", "H", "I"],
    "H": ["A", "B", "C", "D", "E", "F", "G", "I"],
    "I": ["A", "B", "C", "D", "E", "F", "G", "H"],
}
_, K9_edges = prepare_graph(K9)
print(len(K9_edges))
res = max_planar_subgraph(K9)
_, new_res = prepare_graph(res)
print(len(new_res))
