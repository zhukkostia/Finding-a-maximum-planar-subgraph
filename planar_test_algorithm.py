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

    def dfs_directing(v, parent=-1, h=0):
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


if __name__ == "__main__":
    for name, graph in tests.TEST_GRAPHS:
        directed_graph = create_directed_graph(graph)
        print(name)
        print("Вхідний граф:", graph)
        print("Орієнтований граф:", directed_graph)
        print("-" * 60)
