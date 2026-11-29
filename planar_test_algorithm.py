"""Planar test algorithm"""

import tests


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
        graph[v].sort(key = lambda u: nesting_depth[(v, u)])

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

    if not empty_interval(conflicting_pair[0]):
        return lowp[conflicting_pair[1][0]]
    if not empty_interval(conflicting_pair[1]):
        return lowp[conflicting_pair[0][0]]
    return min(lowp[conflicting_pair[0][0]], lowp[conflicting_pair[1][0]])

# Phase 3 - Testing

def testing(graph, height, lowp):
    """Test graph on planarity"""

    s = []
    stack_bottom = {}
    lowp_e = {}

    def top():
        """Get last item in the list or None if list is empty"""
        if not s:
            return None
        return s[-1]

    def dfs_testing(v, p):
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




    def add_constraints(cur_e, e):
        pass




# if __name__ == "__main__":
#     for name, graph in tests.TEST_GRAPHS:
#         print(name)
#         directed_graph, height = create_directed_graph(graph)
#         lowpoints1, lowpoints2 = define_lowpoints(height, directed_graph)
#         nesting_depth = calculate_nesting_depth(height, lowpoints1, lowpoints2)
#         print(nesting_depth)
#         print("-" * 60)
