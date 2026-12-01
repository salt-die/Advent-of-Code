from collections import Counter
from math import prod

import aoc_lube
from aoc_lube.utils import extract_ints

DATA = extract_ints(aoc_lube.fetch(year=2026, day=1))


def part_one():
    print(len(Counter(DATA)))
    return prod(i for i, _ in Counter(DATA).most_common(3))


def part_two():
    return prod(i for i, _ in Counter(DATA).most_common()[-3:])


aoc_lube.submit(year=2026, day=1, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=1, part=2, solution=part_two)
