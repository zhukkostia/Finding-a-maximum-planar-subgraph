import math
import tkinter as tk

def clean_graph(graph):
    """
    Робить зі списку сусідів звичайний неорієнтований граф:
    - ребро записується в обидва боки, навіть якщо в списку воно є лише в одного;
    - петлі (вершина сама з собою) і повтори прибираються;
    - вершина, яка є лише серед сусідів, теж стає вершиною графа.
    """
    # Спочатку всі вершини у своєму порядку, щоб розташування по колу не змінювалось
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

def tutte_layout(graph, outer):
    """
    Метод Татта для заданого зовнішнього трикутника outer: його вершини стоять по колу, а решта
    багато разів переставляємо в середнє положення їхніх сусідів.
    """
    names = list(graph.keys())

    # Зовнішні вершини - по колу, решта - на маленькому колі в центрі
    positions = {}
    for i, name in enumerate(names):
        angle = 2 * math.pi * i / len(names)
        positions[name] = (0.5 + 0.05 * math.cos(angle), 0.5 + 0.05 * math.sin(angle))
    for i, name in enumerate(outer):
        angle = 2 * math.pi * i / 3 - math.pi / 2
        positions[name] = (0.5 + 0.42 * math.cos(angle), 0.5 + 0.42 * math.sin(angle))

    # Кожну внутрішню вершину (що має сусідів) ставимо в середнє її сусідів.
    # Якщо вершини вже майже не рухаються, далі рахувати не потрібно.
    for _ in range(1000):
        moved = 0
        for name in names:
            if name not in outer and len(graph[name]) > 0:
                x = sum(positions[u][0] for u in graph[name]) / len(graph[name])
                y = sum(positions[u][1] for u in graph[name]) / len(graph[name])
                moved = max(moved, abs(x - positions[name][0]) + abs(y - positions[name][1]))
                positions[name] = (x, y)
        if moved < 1e-9:
            break
    return positions

def planar_layout(graph):
    """
    Рахує координати вершин (частки 0..1) так, щоб ребра планарного графа не перетиналися
    (метод Татта). Зовнішнім трикутником може бути не кожен: після його видалення решта вершин має
    залишитися зв'язною (тоді це грань). Пробуємо всі такі трикутники й беремо той, де вершини
    стоять найдалі одна від одної. Якщо підходящого трикутника немає, або вершини злилися в одну
    точку, вершини ставляться по колу.
    """
    names = list(graph.keys())
    best = None
    best_distance = -1
    tried = []
    for a in names:
        for b in graph[a]:
            for c in graph[b]:
                triangle = {a, b, c}
                if c not in graph[a] or len(triangle) < 3 or triangle in tried:
                    continue
                tried.append(triangle)

                # Чи залишається решта вершин зв'язною
                rest = [v for v in names if v not in triangle]
                if len(rest) > 0:
                    seen = [rest[0]]
                    stack = [rest[0]]
                    while stack:
                        v = stack.pop()
                        for u in graph[v]:
                            if u in rest and u not in seen:
                                seen.append(u)
                                stack.append(u)
                    if len(seen) != len(rest):
                        continue

                positions = tutte_layout(graph, [a, b, c])
                distance = min_distance(positions)
                if distance > best_distance:
                    best = positions
                    best_distance = distance

    if best is None or best_distance < 0.0001:
        return circle_layout(graph)
    return best

def draw_graph(canvas, graph, width, height, removed_edges=(), positions=None):
    """
    Малює неорієнтований граф на canvas.
    removed_edges - ребра, яких немає в графі; вони малюються пунктиром.
    positions - координати вершин (частки 0..1); якщо не задано, вершини по колу.
    """
    if positions is None:
        positions = circle_layout(graph)

    # 1. Переводимо частки у пікселі
    coords = {}
    for name, (x, y) in positions.items():
        coords[name] = (x * width, y * height)

    # 2. Радіус кружка 11, але менший, якщо вершини стоять близько
    radius = max(3, min(11, min_distance(coords) / 2 - 1))

    # 3. Вирізані ребра - пунктиром
    for vertex, neighbor in removed_edges:
        x1, y1 = coords[vertex]
        x2, y2 = coords[neighbor]
        canvas.create_line(x1, y1, x2, y2, width=2, dash=(6, 4), fill="orange")

    # 4. Звичайні ребра - суцільною лінією, кожне ребро один раз
    drawn = []
    for vertex, neighbors in graph.items():
        for neighbor in neighbors:
            if [neighbor, vertex] not in drawn:
                drawn.append([vertex, neighbor])
                x1, y1 = coords[vertex]
                x2, y2 = coords[neighbor]
                canvas.create_line(x1, y1, x2, y2, width=2, fill="black")

    # 5. Вершини (кола з назвою всередині)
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
    # Приводимо обидва списки до нормального вигляду
    original_graph = clean_graph(original_graph)
    planar_graph = clean_graph(planar_graph)

    # Вершини в обох графах мають бути однакові: якої немає, додаємо без ребер
    for vertex in original_graph:
        planar_graph.setdefault(vertex, [])
    for vertex in planar_graph:
        original_graph.setdefault(vertex, [])

    window = tk.Tk()
    window.title("Графи")
    graph_size = 400

    # Шукаємо вирізані ребра: є в оригіналі, але немає в планарному графі
    removed_edges = []
    for vertex, neighbors in original_graph.items():
        for neighbor in neighbors:
            if neighbor not in planar_graph[vertex]:
                # [neighbor, vertex] перевіряємо, щоб ребро A-B і B-A було одним
                if [neighbor, vertex] not in removed_edges:
                    removed_edges.append([vertex, neighbor])

    # Підписи над графами
    tk.Label(window, text="Оригінальний граф", font=("Arial", 14, "bold")).grid(row=0, column=0)
    tk.Label(window, text="Максимальний планарний граф", font=("Arial", 14, "bold")).grid(row=0,
                                                                                        column=2)

    # Два графи поруч
    left_canvas = tk.Canvas(window, width=graph_size, height=graph_size, bg="white")
    left_canvas.grid(row=1, column=0)

    # Риска між графами: фіолетова пунктирна лінія
    divider = tk.Canvas(window, width=4, height=graph_size + 40, highlightthickness=0)
    divider.create_line(2, 0, 2, graph_size + 40, width=3, dash=(8, 6), fill="#7b2cbf")
    divider.grid(row=0, column=1, rowspan=2, sticky="ns")

    right_canvas = tk.Canvas(window, width=graph_size, height=graph_size, bg="white")
    right_canvas.grid(row=1, column=2)

    draw_graph(left_canvas, original_graph, graph_size, graph_size)
    draw_graph(right_canvas, planar_graph, graph_size, graph_size, removed_edges,
            planar_layout(planar_graph))

    # Нижня частина: фіолетове тло з закругленими кутами для легенди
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
