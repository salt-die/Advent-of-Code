from functools import partial

import aoc_lube
import networkx as nx
import numpy as np
from aoc_lube.utils import extract_ints


def parse_raw():
    graph = nx.Graph()
    for line in aoc_lube.fetch(year=2026, day=6).replace("-", " ").splitlines():
        id, *neighbors = extract_ints(line)
        for neighbor in neighbors:
            graph.add_edge(id, neighbor)
    return graph


LIGHTS = parse_raw()


def part_one():
    return nx.center(LIGHTS)


def part_two():
    corners = [u for u in LIGHTS if len(LIGHTS[u]) == 2]
    a = corners.pop()
    b = min(corners, key=partial(nx.shortest_path_length, LIGHTS, a))
    h = int(len(LIGHTS) ** 0.5)

    def get_yx(u):
        au = nx.shortest_path_length(LIGHTS, a, u)
        bu = nx.shortest_path_length(LIGHTS, b, u)
        return (au + bu - h + 1) // 2, (au - bu + h - 1) // 2

    ((y1, x1), (y2, x2), (y3, x3), (y2026, x2026)) = (get_yx(u) for u in {1, 2, 3, 2026})
    T = np.linalg.solve([[y1, x1, 1], [y2, x2, 1], [y3, x3, 1]], [[47, 30], [29, 59], [56, 35]])
    y, x = ([y2026, x2026, 1] @ T).astype(int)
    return f"{y},{x}"


aoc_lube.submit(year=2026, day=6, part=1, solution=part_two)
aoc_lube.submit(year=2026, day=6, part=2, solution=part_two)
