from itertools import product

import aoc_lube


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
    unique = set()
    for a, b, c in product(BUTTONS, repeat=3):
        unique.add(c(b(a(0))))
    return sum(unique)


def part_two():
    unique = {0}
    stack = [0]

    while stack:
        old_value = stack.pop()
        for button in BUTTONS:
            new_value = button(old_value)
            if new_value < 10_000 and new_value not in unique:
                stack.append(new_value)
                unique.add(new_value)

    return sum(unique)


aoc_lube.submit(year=2026, day=5, part=1, solution=part_two)
aoc_lube.submit(year=2026, day=5, part=2, solution=part_two)
