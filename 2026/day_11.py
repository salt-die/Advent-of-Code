from math import inf

import aoc_lube
from aoc_lube.utils import chunk
from mind_the_gaps import Gaps, x

EQUATIONS = aoc_lube.fetch(year=2026, day=11).splitlines()


def part_one():
    locals = {"acc": 2026}
    for equation in EQUATIONS:
        exec(equation + (" else acc" if "if" in equation else ""), locals)
    return locals["acc"]


def part_two():
    gaps = Gaps.from_string("{[2026, 2027)}")
    for equation in reversed(EQUATIONS):
        _, _, a, _, b, *cond = equation.split()
        endpoints = []
        T = (lambda v: v - int(b)) if a == "acc" else lambda v: int(a) - v + 1
        for u, v in chunk(gaps.endpoints if a == "acc" else reversed(gaps.endpoints), 2):
            endpoints += [T(u.value) <= x, x < T(v.value)]
        mapped = Gaps(endpoints)

        if not cond:
            gaps = mapped
            continue

        _, _, cmp, c = cond
        c = int(c) + (cmp == ">")
        left, right = (gaps, mapped) if cmp == ">" else (mapped, gaps)
        left -= Gaps([c <= x, x < inf])
        right -= Gaps([-inf < x, x < c])
        left |= right
        gaps = left

    return sum(b.value - a.value for a, b in chunk(gaps.endpoints, 2))


aoc_lube.submit(year=2026, day=11, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=11, part=2, solution=part_two)
