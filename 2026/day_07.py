from collections import defaultdict
from dataclasses import dataclass

import aoc_lube
from aoc_lube.utils import Vec2, extract_ints


@dataclass
class Equation:
    lhs: dict[str, float]
    rhs: Vec2

    def __post_init__(self):
        self.lhs = defaultdict(float, self.lhs)

    @property
    def leading_coef(self):
        return next(iter(self.lhs))

    def reduce(self, other):
        if self is other or other.leading_coef not in self.lhs:
            return

        r = self.lhs[other.leading_coef] / other.lhs[other.leading_coef]
        for name in other.lhs:
            self.lhs[name] -= r * other.lhs[name]
        self.rhs -= r * other.rhs

        zeros = [name for name, coef in self.lhs.items() if not coef]
        for name in zeros:
            del self.lhs[name]


def parse_raw():
    for line in aoc_lube.fetch(year=2026, day=7).splitlines():
        match line.split():
            case a, _, _, yx:
                yield Equation({a: 1}, Vec2(*extract_ints(yx)))
            case a, _, dydx, _, b:
                yield Equation({a: 1, b: -1}, Vec2(*extract_ints(dydx)))
            case a, _, _, b, _, c:
                yield Equation({a: 1, b: -0.5, c: -0.5}, Vec2(0.0, 0.0))


EQUATIONS = list(parse_raw())
for eq1 in EQUATIONS:
    for eq2 in EQUATIONS:
        eq2.reduce(eq1)


def part_one():
    return str(*(eq.rhs for eq in EQUATIONS if eq.leading_coef == "SHOVEL"))


def part_two():
    return str(*(eq.rhs for eq in EQUATIONS if eq.leading_coef == "X"))


aoc_lube.submit(year=2026, day=7, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=7, part=2, solution=part_two)
