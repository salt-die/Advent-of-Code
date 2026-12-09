import aoc_lube


def parse_raw():
    _, seed, _, _, start, _, _, length = aoc_lube.fetch(year=2026, day=8).split()
    return seed, int(start) - 1, int(length)


SEED, START, LENGTH = parse_raw()
N = 100_000_000_000_000


class Password:
    def __init__(self, seed):
        self.seed = seed

    def _ith(self, i: int) -> str:
        n = len(self.seed)
        while i >= n:
            steps = int((-1 + (1 + 8 * (i - n)) ** 0.5) / 2) + 1
            i = 2 * (steps - 1) + (steps * (steps - 1)) // 2 - (i - n)
        return self.seed[i]

    def __getitem__(self, item: slice):
        start, stop = item.start, item.stop
        return "".join(self._ith(i) for i in range(start, stop))


def part_one():
    return Password(SEED)[START : START + LENGTH]


def part_two():
    return Password(SEED)[START + N : START + N + LENGTH]


aoc_lube.submit(year=2026, day=8, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=8, part=2, solution=part_two)
