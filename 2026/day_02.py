import aoc_lube
from aoc_lube.utils import pairwise, shiftmod

WAYPOINTS = [
    dict(zip("oygbvr", range(1, 7)))[i] for i in aoc_lube.fetch(year=2026, day=2)
]


def part_one():
    return sum(shiftmod(b - a, 6, 1) for a, b in pairwise([0] + WAYPOINTS))


def part_two():
    return 6 * (len(WAYPOINTS) - 1) + min(WAYPOINTS)


aoc_lube.submit(year=2026, day=2, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=2, part=2, solution=part_two)
