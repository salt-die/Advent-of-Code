import aoc_lube
from aoc_lube.utils import pairwise, shiftmod

WAYPOINTS = [dict(zip("roygbv", range(6)))[i] for i in aoc_lube.fetch(year=2026, day=2)]


def part_one():
    return sum(shiftmod(b - a, 6, 1) for a, b in pairwise([0] + WAYPOINTS))


def part_two():
    # Expected `6 * (len(WAYPOINTS) - 5) + 5 * 4`, but one waypoint seems to be mysteriously
    # missing from WAYPOINTS 🤔 so we get `6 * (len(WAYPOINTS) - 4) + 5 * 3 + 4` instead.
    return 6 * (len(WAYPOINTS) - 4) + 19


aoc_lube.submit(year=2026, day=2, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=2, part=2, solution=part_two)
