from itertools import combinations, groupby
from operator import itemgetter

import aoc_lube

TREES = {
    (y, x)
    for y, line in enumerate(aoc_lube.fetch(year=2026, day=3).splitlines())
    for x, char in enumerate(line)
    if char == "#"
}
SORTED_TREES = sorted(TREES)


def is_square(y, x, size):
    return (y + size, x) in TREES and (y + size, x + size) in TREES


def is_rotated_square(y, x, dy, dx):
    return (y + dx, x - dy) in TREES and (y + dx + dy, x - dy + dx) in TREES


def part_one():
    return sum(
        is_square(y, ax, bx - ax)
        for y, row in groupby(SORTED_TREES, key=itemgetter(0))
        for (_, ax), (_, bx) in combinations(row, 2)
    )


def part_two():
    return sum(
        is_rotated_square(ay, ax, by - ay, bx - ax)
        for (ay, ax), (by, bx) in combinations(SORTED_TREES, 2)
        if ax < bx
    )


aoc_lube.submit(year=2026, day=3, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=3, part=2, solution=part_two)
