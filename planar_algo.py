"""Пошук максимального планарного підграфу точним перебором."""

from collections.abc import Callable
from itertools import combinations  # pylint: disable=unused-import
import random
from planar_test_algorithm import is_planar


"""Planar test algorithm"""

import sys
sys.setrecursionlimit(100000)




# ---------------------------------------------------------------------------
# 1. Підготовка даних
# ---------------------------------------------------------------------------

def prepare_graph(graph):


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


def min_edges_to_remove(vertices, edges):
    """Повертає, те скільки мінімум ребер треба видалити"""
    if vertices < 3:
        return 0
    maks = 3*vertices - 6
    if edges > maks:
        return edges - maks
    return 0

# ---------------------------------------------------------------------------
# 2. Головна функція
# ---------------------------------------------------------------------------

MAX_EDGES_DEFAULT = 30


def max_planar_subgraph(graph, max_edges = MAX_EDGES_DEFAULT):


    """Повертає планарний підграф з найбільшою можливою кількістю ребер."""

    adjacency, edges = prepare_graph(graph)

    def greedy_planar_subgraph(adjacency, edges):

        max_result = None
        max_len = 0
        for i in range(5):
            new_new_graph = {}
            order = list(edges)
            generator = random.Random(67)
            generator.shuffle(order)
            for i in order:
                for x, _ in adjacency.items():
                    if x not in new_new_graph:
                        new_new_graph[x] = set()
                one, two = i
                new_new_graph[one].add(two)
                new_new_graph[two].add(one)
                if not is_planar(new_new_graph):
                    new_new_graph[one].discard(two)
                    new_new_graph[two].discard(one)
                continue
            _, new_edges = prepare_graph(new_new_graph)
            if len(new_edges) > max_len:
                max_result = new_new_graph
                max_len = len(new_edges)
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
            if is_planar(new_graph):
                result = {}
                for s, d in new_graph.items():
                    result[s] = sorted(d)
                return result
            for first, second in delit:
                new_graph[first].append(second)
                new_graph[second].append(first)
