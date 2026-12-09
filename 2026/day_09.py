from collections import deque

import aoc_lube
from aoc_lube.utils import UnionFind

GRID = {
    complex(y, x): trace
    for y, line in enumerate(aoc_lube.fetch(year=2026, day=9).splitlines())
    for x, trace in enumerate(line)
}
COSTS = {"#": 0, ".": 0, "|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
NTRACES = sum(trace != "#" for trace in GRID.values())
UPS, DNS, LFS, RTS = "|JL", "|F7", "-J7", "-FL"


def merge(yx, components):
    trace = GRID[yx]
    for kind, dyx in zip((UPS, DNS, LFS, RTS), (-1, 1, -1j, 1j)):
        if trace in kind:
            components.merge(yx, yx + dyx)


def cost(components=None):
    unsolved = deque(pos for pos, trace in GRID.items() if trace == ".")
    if components:
        for yx in GRID:
            merge(yx, components)

    n = 0
    while n < len(unsolved):
        yx = unsolved.popleft()
        possible = set("|-FJL7")

        for dyx, dyx_to_yx, not_yx_to_dyx, yx_to_dyx in zip(
            (-1, 1, -1j, 1j),
            (DNS, UPS, RTS, LFS),
            ("-F7", "-JL", "|FL", "|J7"),
            (UPS, DNS, LFS, RTS),
        ):
            neighbor_trace = GRID.get(yx + dyx, "#")
            if neighbor_trace in dyx_to_yx:
                possible.difference_update(not_yx_to_dyx)
            elif (
                neighbor_trace != "."
                or components
                and components.find(yx) == components.find(yx + dyx)
                and len(components[yx]) < NTRACES
            ):
                possible.difference_update(yx_to_dyx)

        if len(possible) == 1:
            GRID[yx] = possible.pop()
            if components:
                merge(yx, components)
            n = 0
        else:
            unsolved.append(yx)
            n += 1

    return int(sum((1 + yx.real + yx.imag * 1000) * COSTS[trace] for yx, trace in GRID.items()))


def part_one():
    return cost()


def part_two():
    return cost(UnionFind(GRID))


aoc_lube.submit(year=2026, day=9, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=9, part=2, solution=part_two)
