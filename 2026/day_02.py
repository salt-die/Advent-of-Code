import aoc_lube
from aoc_lube.utils import pairwise, shiftmod

WAYPOINTS = aoc_lube.fetch(year=2026, day=2)


def distance(waypoints):
    hops = [dict(zip("roygbv", range(6)))[i] for i in "r" + waypoints]
    return sum(shiftmod(b - a, 6, 1) for a, b in pairwise(hops))


def part_one():
    return distance(WAYPOINTS)


def part_two():
    # The formula for no missing colors or 1 missing color is pretty simple,
    # but here's a general solution I think:
    non6 = "".join(c for c in "vbgyo" if c in WAYPOINTS)
    return distance(non6) + 6 * (len(WAYPOINTS) - len(non6))


aoc_lube.submit(year=2026, day=2, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=2, part=2, solution=part_two)
