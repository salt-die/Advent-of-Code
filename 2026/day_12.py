from itertools import combinations

import aoc_lube
import networkx as nx
from aoc_lube.utils import Vec2, extract_maze


def parse_raw():
    recursive: dict[str, list[str]] = {}
    mundane: dict[str, nx.Graph] = {}
    labels = {9 * (u + 1): (9 * (u + 1), u) for u in Vec2(0, 0).adj()}
    for room in aoc_lube.fetch(year=2026, day=12).split("\n\n\n"):
        name, r, m = room.split("\n\n")
        recursive[name[-3]] = r.splitlines()
        mundane[name[-3]] = extract_maze(m)[1]
        nx.relabel_nodes(mundane[name[-3]], labels, copy=False)
    return recursive, mundane


RECURSIVE, MUNDANE = parse_raw()


def shrink(room):
    shrunk_room = {}
    for u, v in combinations(Vec2(0, 0).adj(), 2):
        try:
            weight = nx.shortest_path_length(
                room, (9 * (u + 1), u), (9 * (v + 1), v), weight="weight"
            )
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            continue
        shrunk_room[u, v] = weight
        shrunk_room[v, u] = weight
    return shrunk_room


def expand(room, paths):
    G = nx.Graph()
    for u in Vec2.iter_rect((19, 19)):
        name = room[u.y][u.x]
        G.add_weighted_edges_from(
            ((u, start), (u, end), weight) for (start, end), weight in paths[name].items()
        )
        for dyx in Vec2(0, 0).adj():
            if (u + dyx).inbounds((19, 19)):
                G.add_edge((u, dyx), (u + dyx, -dyx), weight=1)
    return G


def part_one():
    shrunk = {name: shrink(room) for name, room in MUNDANE.items()}
    for _ in range(9):
        expanded = {name: expand(room, shrunk) for name, room in RECURSIVE.items()}
        shrunk = {name: shrink(room) for name, room in expanded.items()}
    return shrunk["T"][(0, -1), (0, 1)]


aoc_lube.submit(year=2026, day=12, part=1, solution=part_one)
