from itertools import product

import aoc_lube
from aoc_lube.utils import Search


def parse_raw():
    def make_function(button):
        if button[1] == "*":
            return lambda n: n * int(button[2])
        elif button[1] == "o":
            return lambda n: int(f"{n:o}")
        elif button[1] == "/":
            return lambda n: n // int(button[2])
        elif button[1] == "b":
            return lambda n: n // 10
        elif button[2] == "-":
            return lambda n: int(str(n).replace(button[1], button[4]))
        else:
            return lambda n: 10 * n + int(button[1])

    return [make_function(button) for button in aoc_lube.fetch(year=2026, day=5).split()]


BUTTONS = parse_raw()


def part_one():
    return sum({c(b(a(0))) for a, b, c in product(BUTTONS, repeat=3)})


def part_two():
    search = Search[int](initial_items=[0], filter=lambda n: n >= 10_000)
    while search:
        old_value = search.pop()
        for button in BUTTONS:
            search.push(button(old_value))

    return sum(search.seen)


aoc_lube.submit(year=2026, day=5, part=1, solution=part_two)
aoc_lube.submit(year=2026, day=5, part=2, solution=part_two)
