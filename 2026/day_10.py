from heapq import heappop, heappush
from math import prod
from typing import NamedTuple

import aoc_lube
import networkx as nx
from aoc_lube.utils import Vec2, extract_maze


def parse_raw():
    for raw in aoc_lube.fetch(year=2026, day=10).split("\n\n"):
        yield extract_maze(raw)[1:]


MAZES = [(maze, points["@"], points["S"]) for maze, points in parse_raw()]


def part_one():
    return prod(
        sum(nx.shortest_path_length(maze, s, t) for s, t in zip(sources, targets))
        for maze, sources, targets in MAZES
    )


class HeapItem(NamedTuple):
    ilen: int
    max_distance: int
    robots: tuple[Vec2[int], ...]

    def __lt__(self, other):
        return self.ilen + self.max_distance < other.ilen + other.max_distance


def broadcast(maze, robots, shelters):
    lengths = [dict(nx.single_target_shortest_path_length(maze, target)) for target in shelters]
    heap = [HeapItem(0, max(length[r] for length, r in zip(lengths, robots)), tuple(robots))]
    seen = {heap[0].robots: 0}
    while heap:
        ilen, _, robots = heappop(heap)
        ilen += 1
        for d in Vec2(0, 0).adj():
            new_bots = tuple(p if (p := r + d) in maze else r for r in robots)
            mx = max(length[r] for length, r in zip(lengths, new_bots))
            if mx == 0:
                return ilen

            if new_bots not in seen or seen[new_bots] > ilen:
                seen[new_bots] = ilen
                heappush(heap, HeapItem(ilen, mx, new_bots))
    return 0


def part_two():
    return prod(broadcast(*args) for args in MAZES)


aoc_lube.submit(year=2026, day=10, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=10, part=2, solution=part_two)
