import aoc_lube

BARCODES = aoc_lube.fetch(year=2026, day=4).splitlines()


def min_instruction_len(barcode):
    for instruction_len in range(1, len(barcode)):
        if all(len({*barcode[i::instruction_len], "?"}) <= 2 for i in range(instruction_len)):
            return instruction_len
    return len(barcode)


def part_one():
    return sum(min_instruction_len(barcode) for barcode in BARCODES)


def part_two():
    return min_instruction_len("".join(BARCODES))


aoc_lube.submit(year=2026, day=4, part=1, solution=part_one)
aoc_lube.submit(year=2026, day=4, part=2, solution=part_two)
