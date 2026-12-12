import math
import tkinter as tk

def clean_graph(graph):
    """
    Робить зі списку сусідів звичайний неорієнтований граф:
    - ребро записується в обидва боки, навіть якщо в списку воно є лише в одного;
    - петлі (вершина сама з собою) і повтори прибираються;
    - вершина, яка є лише серед сусідів, теж стає вершиною графа.
    """
    clean = {}
    for vertex in graph:
        clean[vertex] = []
    for vertex, neighbors in graph.items():
        for neighbor in neighbors:
            clean.setdefault(neighbor, [])
            if neighbor != vertex:
                if neighbor not in clean[vertex]:
                    clean[vertex].append(neighbor)
                if vertex not in clean[neighbor]:
                    clean[neighbor].append(vertex)
    return clean

def min_distance(points):
    """Найменша відстань між двома точками. points - словник {вершина: (x, y)}."""
    names = list(points.keys())
    result = 10 ** 9
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            result = min(result, math.dist(points[first], points[second]))
    return result

def circle_layout(graph):
    """Координати вершин по колу (частки від 0 до 1 від розміру полотна)."""
    names = list(graph.keys())
    positions = {}
    for i, name in enumerate(names):
        angle = 2 * math.pi * i / len(names) - math.pi / 2
        positions[name] = (0.5 + 0.42 * math.cos(angle), 0.5 + 0.42 * math.sin(angle))
    return positions

def tutte_layout(graph, fixed):
    """
    Метод Татта: вершини з fixed (словник {вершина: (x, y)}) стоять на місці, а решту багато разів
    переставляємо в середнє положення їхніх сусідів.
    """
    names = list(graph.keys())
    positions = {}
    for name in names:
        positions[name] = fixed.get(name, (0.5, 0.5))

    for _ in range(5000):
        moved = 0
        for name in names:
            if name not in fixed and len(graph[name]) > 0:
                x = sum(positions[u][0] for u in graph[name]) / len(graph[name])
                y = sum(positions[u][1] for u in graph[name]) / len(graph[name])
                moved = max(moved, abs(x - positions[name][0]) + abs(y - positions[name][1]))
                positions[name] = (x, y)
        if moved < 1e-9:
            break
    return positions

def component_layout(graph, rotation, component):
    """
    Координати однієї зв'язної частини графа (частки 0..1). rotation - порядок сусідів навколо вершин.
    У кожну грань додається допоміжна вершина, з'єднана з усіма вершинами грані: так метод
    Татта працює для будь-якого планарного графа (дерева, цикли, куби, вершини-зчленування).
    Зовнішня грань - та з усіх, де вершини виходять найдалі одна від одної; її вершини стоять по колу.
    """
    if len(component) == 1:
        return {component[0]: (0.5, 0.5)}
    if len(component) == 2:
        return {component[0]: (0.2, 0.5), component[1]: (0.8, 0.5)}

    extended = {}
    sub = {}
    for vertex in component:
        extended[vertex] = list(graph[vertex])
        sub[vertex] = list(rotation[vertex])

    def link(first, second):
        extended.setdefault(first, []).append(second)
        extended.setdefault(second, []).append(first)

    while True:
        faces = trace_faces(sub)
        added = False
        for face in faces:
            if len(set(face)) == len(face):
                continue
            for k in range(len(face)):
                v = face[k]
                a = face[k - 1]
                b = face[(k + 1) % len(face)]
                if a != b and b not in extended[a]:
                    sub[a].insert(sub[a].index(v), b)
                    sub[b].insert(sub[b].index(v) + 1, a)
                    link(a, b)
                    added = True
                    break
            if added:
                break
        if not added:
            break

    best = None
    best_distance = -1
    for outer in range(len(faces)):
        full = {}
        for node, neighbors in extended.items():
            full[node] = list(neighbors)

        def join(first, second):
            full.setdefault(first, []).append(second)
            full.setdefault(second, []).append(first)

        fixed_nodes = []
        for i, face in enumerate(faces):
            if len(set(face)) == len(face):
                if i == outer:
                    fixed_nodes = face
                else:
                    for vertex in face:
                        join(("face", i), vertex)
            else:
                corners = [("corner", i, k) for k in range(len(face))]
                for k in range(len(face)):
                    join(corners[k], corners[(k + 1) % len(face)])
                    join(corners[k], face[k])
                if i == outer:
                    fixed_nodes = corners

        fixed = {}
        for i, node in enumerate(fixed_nodes):
            angle = 2 * math.pi * i / len(fixed_nodes) - math.pi / 2
            fixed[node] = (0.5 + 0.42 * math.cos(angle), 0.5 + 0.42 * math.sin(angle))
        positions = tutte_layout(full, fixed)
        real = {}
        for vertex in component:
            real[vertex] = positions[vertex]
        distance = min_distance(real)
        if distance > best_distance:
            best = real
            best_distance = distance

    xs = [p[0] for p in best.values()]
    ys = [p[1] for p in best.values()]
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    if span == 0:
        return circle_layout({vertex: [] for vertex in component})
    scale = 0.84 / span
    center_x = (max(xs) + min(xs)) / 2
    center_y = (max(ys) + min(ys)) / 2
    result = {}
    for vertex, (x, y) in best.items():
        result[vertex] = (0.5 + (x - center_x) * scale, 0.5 + (y - center_y) * scale)
    if min_distance(result) < 1e-9:
        return circle_layout({vertex: [] for vertex in component})
    return result

def find_blocks(graph):
    """Двозв'язні блоки графа: список блоків, кожен блок - список ребер."""
    index = {}
    low = {}
    edge_stack = []
    blocks = []

    def visit(v, parent):
        index[v] = low[v] = len(index) + 1
        for u in graph[v]:
            if u == parent:
                continue
            if u not in index:
                edge_stack.append((v, u))
                visit(u, v)
                low[v] = min(low[v], low[u])
                if low[u] >= index[v]:
                    block = []
                    while True:
                        edge = edge_stack.pop()
                        block.append(edge)
                        if edge == (v, u):
                            break
                    blocks.append(block)
            elif index[u] < index[v]:
                edge_stack.append((v, u))
                low[v] = min(low[v], index[u])

    for v in graph:
        if v not in index:
            visit(v, None)
    return blocks

def find_cycle(adj):
    """Будь-який простий цикл у графі (список вершин)."""
    start = next(iter(adj))
    visited = {start}

    def dfs(v, parent, path):
        path.append(v)
        for u in adj[v]:
            if u == parent:
                continue
            if u in path:
                return path[path.index(u):]
            if u not in visited:
                visited.add(u)
                found = dfs(u, v, path)
                if found:
                    return found
        path.pop()
        return None

    return dfs(start, None, [])

def fragment_path(adj, done, attach, inside):
    """Шлях через фрагмент між двома різними вершинами з attach."""
    for a in attach:
        starts = [x for x in adj[a] if x in inside]
        if starts:
            break
    parent = {starts[0]: a}
    queue = [starts[0]]
    for x in queue:
        for b in adj[x]:
            if b in attach and b != a and not (b == parent[x] and x == starts[0]):
                path = [b]
                while x != a:
                    path.append(x)
                    x = parent[x]
                path.append(a)
                return path[::-1]
        for u in adj[x]:
            if u in inside and u not in parent:
                parent[u] = x
                queue.append(u)

def block_rotation(edges):
    """
    Планарне вкладення двозв'язного блока (метод Demoucron-Malgrange-Pertuiset): спочатку
    цикл, потім по одному додаємо шматки графа в підходящу грань. Повертає порядок сусідів
    навколо кожної вершини або None, якщо блок не планарний.
    """
    adj = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    if len(adj) == 2:
        a, b = list(adj)
        return {a: [b], b: [a]}

    cycle = find_cycle(adj)
    faces = [cycle, cycle[::-1]]
    done_vertices = set(cycle)
    done_edges = set()
    for i in range(len(cycle)):
        done_edges.add(frozenset((cycle[i], cycle[(i + 1) % len(cycle)])))

    while len(done_edges) < len(edges):
        fragments = []
        for a, b in edges:
            if frozenset((a, b)) not in done_edges and a in done_vertices and b in done_vertices:
                fragments.append(({a, b}, set()))
        seen = set()
        for v in adj:
            if v not in done_vertices and v not in seen:
                inside = {v}
                stack = [v]
                attach = set()
                while stack:
                    x = stack.pop()
                    for u in adj[x]:
                        if u in done_vertices:
                            attach.add(u)
                        elif u not in inside:
                            inside.add(u)
                            stack.append(u)
                seen |= inside
                fragments.append((attach, inside))

        best = None
        best_faces = None
        for fragment in fragments:
            fits = [i for i, f in enumerate(faces) if fragment[0] <= set(f)]
            if not fits:
                return None
            if best is None or len(fits) < len(best_faces):
                best = fragment
                best_faces = fits
        attach, inside = best
        if inside:
            path = fragment_path(adj, done_vertices, attach, inside)
        else:
            path = list(attach)

        i = best_faces[0]
        face = faces[i]
        n = len(face)
        ia = face.index(path[0])
        ib = face.index(path[-1])
        part1 = [face[(ia + k) % n] for k in range((ib - ia) % n + 1)]
        part2 = [face[(ib + k) % n] for k in range((ia - ib) % n + 1)]
        middle = path[1:-1]
        faces[i] = part1 + middle[::-1]
        faces.append(part2 + middle)
        done_vertices.update(path)
        for k in range(len(path) - 1):
            done_edges.add(frozenset((path[k], path[k + 1])))

    after = {}
    for face in faces:
        for k in range(len(face)):
            after[(face[k], face[k - 1])] = face[(k + 1) % len(face)]
    rotation = {}
    for v in adj:
        first = adj[v][0]
        order = [first]
        nxt = after[(v, first)]
        while nxt != first:
            order.append(nxt)
            nxt = after[(v, nxt)]
        rotation[v] = order
    return rotation

def trace_faces(rotation):
    """Грані вкладення за порядком сусідів навколо вершин."""
    visited = set()
    faces = []
    for v in rotation:
        for w in rotation[v]:
            if (v, w) not in visited:
                face = []
                a, b = v, w
                while (a, b) not in visited:
                    visited.add((a, b))
                    face.append(a)
                    order = rotation[b]
                    c = order[(order.index(a) + 1) % len(order)]
                    a, b = b, c
                faces.append(face)
    return faces

def planar_layout(graph):
    """
    Рахує координати вершин (частки 0..1) так, щоб ребра планарного графа не перетиналися
    (метод Татта по гранях планарного вкладення). Працює для будь-якого планарного графа,
    у тому числі незв'язного: кожна зв'язна частина отримує свою клітинку. Якщо граф не
    планарний, вершини ставляться по колу.
    """
    names = list(graph.keys())

    rotation = {}
    for name in names:
        rotation[name] = []
    for block in find_blocks(graph):
        part = block_rotation(block)
        if part is None:
            return circle_layout(graph)
        for v, order in part.items():
            rotation[v] += order

    components = []
    seen = set()
    for name in names:
        if name not in seen:
            part = {name}
            stack = [name]
            while stack:
                v = stack.pop()
                for u in graph[v]:
                    if u not in part:
                        part.add(u)
                        stack.append(u)
            seen |= part
            components.append([v for v in names if v in part])

    columns = math.ceil(math.sqrt(len(components)))
    rows = math.ceil(len(components) / columns)
    positions = {}
    for index, component in enumerate(components):
        local = component_layout(graph, rotation, component)
        column = index % columns
        row = index // columns
        for name, (x, y) in local.items():
            positions[name] = ((column + x) / columns, (row + y) / rows)
    return positions

def curve_points(start, end, bend):
    """
    Точки плавної кривої (Безьє) від start до end.
    bend - на скільки пікселів середина кривої відхиляється від прямої (0 - пряма лінія).
    """
    (x1, y1), (x2, y2) = start, end
    length = math.dist(start, end) or 1
    cx = (x1 + x2) / 2 - (y2 - y1) / length * 2 * bend
    cy = (y1 + y2) / 2 + (x2 - x1) / length * 2 * bend
    points = []
    for i in range(61):
        t = i / 60
        x = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t ** 2 * x2
        y = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t ** 2 * y2
        points.append((x, y))
    return points

def removed_edge_points(vertex, neighbor, coords, radius, width, height):
    """
    Шлях для вирізаного ребра: пряма, а якщо вона проходить через чужу вершину
    (або впритул до неї) - дуга з найменшим вигином, яка цю вершину обходить.
    """
    others = [point for name, point in coords.items() if name not in (vertex, neighbor)]
    best = None
    best_gap = -1
    for step in range(0, 210, 10):
        for bend in (step, -step):
            points = curve_points(coords[vertex], coords[neighbor], bend)
            if not all(0 <= x <= width and 0 <= y <= height for x, y in points):
                continue
            gap = min((math.dist(p, q) for p in points for q in others), default=math.inf)
            if gap >= 3 * radius:
                return points
            if gap > best_gap:
                best, best_gap = points, gap
    return best

def draw_graph(canvas, graph, width, height, removed_edges=(), positions=None):
    """
    Малює неорієнтований граф на canvas.
    removed_edges - ребра, яких немає в графі; вони малюються пунктиром.
    positions - координати вершин (частки 0..1); якщо не задано, вершини по колу.
    """
    if positions is None:
        positions = circle_layout(graph)

    coords = {}
    for name, (x, y) in positions.items():
        coords[name] = (x * width, y * height)

    radius = max(3, min(11, min_distance(coords) / 2 - 1))

    for vertex, neighbor in removed_edges:
        points = removed_edge_points(vertex, neighbor, coords, radius, width, height)
        canvas.create_line(points, width=2, dash=(6, 4), fill="orange")

    drawn = []
    for vertex, neighbors in graph.items():
        for neighbor in neighbors:
            if [neighbor, vertex] not in drawn:
                drawn.append([vertex, neighbor])
                x1, y1 = coords[vertex]
                x2, y2 = coords[neighbor]
                canvas.create_line(x1, y1, x2, y2, width=2, fill="black")

    for name, (x, y) in coords.items():
        canvas.create_oval(x - radius, y - radius, x + radius, y + radius, fill="white",
                        outline="black", width=2)
        canvas.create_text(x, y, text=str(name), fill="black",
                        font=("Arial", max(5, int(radius * 0.8))))

def rounded_rect(canvas, x1, y1, x2, y2, r, color):
    """Закруглений прямокутник з двох прямокутників і чотирьох секторів кіл."""
    canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=color, outline="")
    canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=color, outline="")
    canvas.create_arc(x1, y1, x1 + 2 * r, y1 + 2 * r, start=90, extent=90, style="pieslice",
                    fill=color, outline="")
    canvas.create_arc(x2 - 2 * r, y1, x2, y1 + 2 * r, start=0, extent=90, style="pieslice",
                    fill=color, outline="")
    canvas.create_arc(x1, y2 - 2 * r, x1 + 2 * r, y2, start=180, extent=90, style="pieslice",
                    fill=color, outline="")
    canvas.create_arc(x2 - 2 * r, y2 - 2 * r, x2, y2, start=270, extent=90, style="pieslice",
                    fill=color, outline="")

def show_graphs(original_graph, planar_graph):
    """Вікно: зліва оригінальний граф, справа максимальний планарний, знизу фіолетове поле з
    легендою."""
    original_graph = clean_graph(original_graph)
    planar_graph = clean_graph(planar_graph)

    for vertex in original_graph:
        planar_graph.setdefault(vertex, [])
    for vertex in planar_graph:
        original_graph.setdefault(vertex, [])

    window = tk.Tk()
    window.title("Графи")
    graph_size = 400

    removed_edges = []
    for vertex, neighbors in original_graph.items():
        for neighbor in neighbors:
            if neighbor not in planar_graph[vertex]:
                if [neighbor, vertex] not in removed_edges:
                    removed_edges.append([vertex, neighbor])

    tk.Label(window, text="Оригінальний граф", font=("Arial", 14, "bold")).grid(row=0, column=0)
    tk.Label(window, text="Максимальний планарний підграф", font=("Arial", 14, "bold")).grid(row=0,
                                                                                        column=2)

    left_canvas = tk.Canvas(window, width=graph_size, height=graph_size, bg="white")
    left_canvas.grid(row=1, column=0)

    divider = tk.Canvas(window, width=4, height=graph_size + 40, highlightthickness=0)
    divider.create_line(2, 0, 2, graph_size + 40, width=3, dash=(8, 6), fill="#7b2cbf")
    divider.grid(row=0, column=1, rowspan=2, sticky="ns")

    right_canvas = tk.Canvas(window, width=graph_size, height=graph_size, bg="white")
    right_canvas.grid(row=1, column=2)

    draw_graph(left_canvas, original_graph, graph_size, graph_size)
    draw_graph(right_canvas, planar_graph, graph_size, graph_size, removed_edges,
            planar_layout(planar_graph))

    legend_width = graph_size * 2 + 4
    legend_height = 130
    legend = tk.Canvas(window, width=legend_width, height=legend_height, bg=window.cget("bg"),
                    highlightthickness=0)
    legend.grid(row=2, column=0, columnspan=3, pady=8)

    rounded_rect(legend, 2, 2, legend_width - 2, legend_height - 2, 25, "#7b2cbf")

    legend.create_text(25, 25, text="Легенда", anchor="w", fill="white", font=("Arial", 12, "bold"))

    legend.create_line(25, 62, 85, 62, width=2, fill="black")
    legend.create_text(105, 62, anchor="w", fill="white",
                    text="Суцільна лінія - ребро, яке залишилось у графі")

    legend.create_line(25, 97, 85, 97, width=2, dash=(6, 4), fill="orange")
    legend.create_text(105, 97, anchor="w", fill="white",
                    text="Пунктирна лінія - ребро, вирізане з оригіналу, "
                        "щоб граф став планарним")
    window.mainloop()
