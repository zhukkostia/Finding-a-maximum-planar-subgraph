"""Пошук максимального планарного підграфу точним перебором."""

from collections.abc import Callable
from itertools import combinations  # pylint: disable=unused-import
import random
import networkx  # pylint: disable=import-outside-toplevel

Graph = dict[str, list[str]]
Adjacency = dict[str, set[str]]
Edge = tuple[str, str]

"""Planar test algorithm"""

import sys
sys.setrecursionlimit(100000)

# Phase one - Preparing data for calculating and testing planarity


def add_edge(g, v, u):
    """Add edge to the graph"""
    g[v].append(u)


def create_directed_graph(graph):
    "Create directed graph from not directed"

    visited = set()
    parents = {}
    directed_graph = {}
    height = {}

    def dfs_directing(v, parent=None, h=0):
        directed_graph[v] = []
        parents[v] = parent
        visited.add(v)
        height[v] = h

        for u in graph[v]:
            if u == parents[v]:
                continue
            if u not in visited:
                dfs_directing(u, v, h + 1)
                add_edge(directed_graph, v, u)
            elif height[v] > height[u]:
                add_edge(directed_graph, v, u)

    for start in graph:
        if start not in visited:
            dfs_directing(start)

    return directed_graph, height


def define_lowpoints(height, graph):
    """Calculate lowpoints"""
    lowp1 = {}
    lowp2 = {}

    def dfs_lowpoints(v):
        for u in graph[v]:
            e = (v, u)
            lowp1[e] = height[v]
            lowp2[e] = height[v]

            if height[u] < height[v]:
                lowp1[e] = height[u]

            elif height[u] > height[v]:
                dfs_lowpoints(u)

                for w in graph[u]:
                    child_e = (u, w)

                    if lowp1[child_e] < lowp1[e]:
                        lowp2[e] = min(lowp1[e], lowp2[child_e])
                        lowp1[e] = lowp1[child_e]

                    elif lowp1[child_e] > lowp1[e]:
                        lowp2[e] = min(lowp2[e], lowp1[child_e])

                    else:
                        lowp2[e] = min(lowp2[e], lowp2[child_e])

    for v in graph:
        if height[v] == 0:
            dfs_lowpoints(v)

    return lowp1, lowp2


def calculate_nesting_depth(height, lowp1, lowp2):
    """Function calculate nesting deapth"""
    nesting_depth = {}
    for e in lowp1:
        v, _ = e
        nesting_depth[e] = 2 * lowp1[e]
        if height[v] > lowp2[e]:
            nesting_depth[e] += 1

    return nesting_depth


def sort_edges(graph, nesting_depth):
    """Sort edges using nesting_depth"""
    for v in graph:
        graph[v].sort(key=lambda u: nesting_depth[(v, u)])

    return graph


# Phase 2 - Intervals and conflicting pairs


def empty_interval(i):
    "Find out wheater interval is empty or not"
    return i[0] is None and i[1] is None


def conflict(i, lowp, v):
    "Find out wheater edges are conflicting"
    return not empty_interval(i) and lowp[i[1]] > lowp[v]


def get_lowest_point(conflicting_pair, lowp):
    "Find the lowest reachable vertix throught all edges in conflicting pair"

    if empty_interval(conflicting_pair[0]):
        return lowp[conflicting_pair[1][0]]
    if empty_interval(conflicting_pair[1]):
        return lowp[conflicting_pair[0][0]]
    return min(lowp[conflicting_pair[0][0]], lowp[conflicting_pair[1][0]])


# Phase 3 - Testing


def testing(graph, height, lowp):
    """Test graph on planarity"""

    s = []
    stack_bottom = {}
    lowp_e = {}
    ref = {e: None for e in lowp}
    side = {e: 1 for e in lowp}

    def top():
        """Get last item in the list or None if list is empty"""
        if not s:
            return None
        return s[-1]

    def dfs_testing(v, p=None):
        """Search conflict pair in graph"""
        if p is None:
            e = None
        else:
            e = (p, v)
        for i, u in enumerate(graph[v]):
            cur_e = (v, u)
            stack_bottom[cur_e] = top()
            if height[u] > height[v]:
                if not dfs_testing(u, v):
                    return False
            else:
                lowp_e[cur_e] = cur_e
                s.append([[None, None], [cur_e, cur_e]])

            if lowp[cur_e] < height[v]:
                if i == 0:
                    lowp_e[e] = lowp_e[cur_e]
                else:
                    if not add_constraints(cur_e, e):
                        return False

        if e is not None:
            remove_back_edges(e)
        return True

    def add_constraints(cur_e, e):
        p = [[None, None], [None, None]]

        while True:
            q = s.pop()

            if not empty_interval(q[0]):
                q[0], q[1] = q[1], q[0]
            if not empty_interval(q[0]):
                return False

            if lowp[q[1][0]] > lowp[e]:
                if empty_interval(p[1]):
                    p[1][1] = q[1][1]
                else:
                    ref[p[1][0]] = q[1][1]
                p[1][0] = q[1][0]

            else:
                ref[q[1][0]] = lowp_e[e]

            if top() is stack_bottom[cur_e]:
                break

        while top() is not None and (
            conflict(top()[0], lowp, cur_e) or conflict(top()[1], lowp, cur_e)
        ):
            q = s.pop()
            if conflict(q[1], lowp, cur_e):
                q[1], q[0] = q[0], q[1]
            if conflict(q[1], lowp, cur_e):
                return False

            ref[p[1][0]] = q[1][1]
            if q[1][0] is not None:
                p[1][0] = q[1][0]

            if empty_interval(p[0]):
                p[0][1] = q[0][1]
            else:
                ref[p[0][0]] = q[0][1]
            p[0][0] = q[0][0]

        if not (empty_interval(p[0]) and empty_interval(p[1])):
            s.append(p)
        return True

    def remove_back_edges(e):
        parent = e[0]

        while s and get_lowest_point(s[-1], lowp) == height[parent]:
            p = s.pop()
            if p[0][0] is not None:
                side[p[0][0]] = -1

        if s:

            p = s.pop()
            while p[0][1] is not None and p[0][1][1] == parent:
                p[0][1] = ref[p[0][1]]

            if p[0][1] is None and p[0][0] is not None:
                ref[p[0][0]] = p[1][0]
                side[p[0][0]] = -1
                p[0][0] = None

            while p[1][1] is not None and p[1][1][1] == parent:
                p[1][1] = ref[p[1][1]]

            if p[1][1] is None and p[1][0] is not None:
                ref[p[1][0]] = p[0][0]
                side[p[1][0]] = -1
                p[1][0] = None
            s.append(p)

        if lowp[e] < height[parent]:
            hl = top()[0][1]
            hr = top()[1][1]
            if hl is not None and (hr is None or lowp[hl] > lowp[hr]):
                ref[e] = hl
            else:
                ref[e] = hr

    for v in height:
        if height[v] == 0:
            if not dfs_testing(v):
                return False

    return True


def is_planar(graph):
    """Cheak graph for planarity"""

    n = len(graph)
    m = sum(len(i) for i in graph.values()) // 2

    if n > 2 and m > 3 * n - 6:                    # наслідок 2
        return False

    directed_graph, height = create_directed_graph(graph)
    lowpoints1, lowpoints2 = define_lowpoints(height, directed_graph)
    nesting_depth = calculate_nesting_depth(height, lowpoints1, lowpoints2)
    directed_graph = sort_edges(directed_graph, nesting_depth)
    return testing(directed_graph, height, lowpoints1)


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


# ---------------------------------------------------------------------------
# 3. Головна функція
# ---------------------------------------------------------------------------

MAX_EDGES_DEFAULT = 30


def max_planar_subgraph(graph: Graph,
                        planarity_test: Callable[[Adjacency], bool] = is_planar,
                        max_edges: int = MAX_EDGES_DEFAULT) -> Graph:

    
    """Повертає планарний підграф з найбільшою можливою кількістю ребер."""

    adjacency, edges = prepare_graph(graph)

    def greedy_planar_subgraph(adjacency,
                               edges: list,
                               planarity_test = is_planar):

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
                if not planarity_test(new_new_graph):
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
