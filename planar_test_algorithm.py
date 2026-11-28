"""Planar test algorithm"""

import tests
def add_edge(g, v, u):
    """Add edge to the graph"""
    g[v].append(u)

def create_directed_graph(graph):
    "Create directed graph from not directed"

    visited = set()
    parents = {}
    directed_graph = {}
    height = {}

    def dfs(v, parent = -1, h = 0):
        directed_graph[v] = []
        parents[v] = parent
        visited.add(v)
        height[v] = h

        for u in graph[v]:
            if u == parents[v]:
                continue
            if u not in visited:
                dfs(u, v, h+1)
                add_edge(directed_graph, v, u)
            elif height[v] > height[u]:
                add_edge(directed_graph, v, u)

    for start in graph:
        if start not in visited:
            dfs(start)

    return directed_graph

if __name__ == "__main__":
    for name, graph in tests.TEST_GRAPHS:
        directed_graph = create_directed_graph(graph)
        print(name)
        print("Вхідний граф:", graph)
        print("Орієнтований граф:", directed_graph)
        print("-" * 60)
