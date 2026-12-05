import asyncio
from itertools import cycle

import aoc_lube
from batgrl.app import App
from batgrl.colors import BLUE, GREEN, RED, YELLOW, Color, rainbow_gradient
from batgrl.text_tools import Style

from .aoc_theme import AocText

RAINBOW = rainbow_gradient(20)
ORANGE = Color.from_hex("#ffa500")
VIOLET = Color.from_hex("#800080")
BARCODES = aoc_lube.fetch(year=2026, day=4).splitlines()


class RainbowText(AocText):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._bg = False

    def colorize_fg(self):
        for char, color in zip("roygbv", [RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET]):
            self.canvas["fg_color"][self.canvas["ord"] == ord(char)] = color

    def colorize_bg(self):
        self._bg = True
        for char, color in zip("roygbv", [RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET]):
            self.canvas["fg_color"][self.canvas["ord"] == ord(char)] = color
            self.canvas["bg_color"][self.canvas["ord"] == ord(char)] = color

    def on_add(self) -> None:
        self._rainbow_task = asyncio.create_task(self._update_rainbow())
        super().on_add()

    def on_remove(self) -> None:
        super().on_remove()
        self._rainbow_task.cancel()

    async def _update_rainbow(self):
        for color in cycle(RAINBOW):
            self.canvas["fg_color"][self.canvas["ord"] == ord("?")] = color
            if self._bg:
                self.canvas["bg_color"][self.canvas["ord"] == ord("?")] = color
            await asyncio.sleep(0.1)


class Visual(App):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, inline=True, inline_height=8, **kwargs)

    async def on_start(self):
        total_instruction_length_label = AocText()
        total_instruction_length_label.set_text(f"Total Instructions Length: {0:>4}")
        instruction_len_label = AocText(pos=(1, 0))
        instruction_len_label.set_text("Testing Instruction Length    1:\nMinimal Instruction:")
        minimal_instruction_label = RainbowText(size=(1, 8), pos=(1, 21))
        instruction_len_label.add_gadget(minimal_instruction_label)
        test_bars_label = RainbowText(size=(8, 10), pos=(1, 0))
        test_bars_label.left = instruction_len_label.right + 1
        barcodes_label = RainbowText(size=(8, 8))
        barcodes_label.left = test_bars_label.right + 1
        for i in range(8):
            barcodes_label.add_str(BARCODES[i].ljust(8), pos=(i, 0))
            barcodes_label.colorize_fg()
        current_barcode_label = RainbowText(size=(1, 8))

        self.add_gadgets(
            barcodes_label,
            instruction_len_label,
            test_bars_label,
            total_instruction_length_label,
            current_barcode_label,
        )

        total_instruction_length = 0

        for i, barcode in enumerate(BARCODES):
            current_barcode_label.add_str(barcode.ljust(8))
            current_barcode_label.colorize_fg()
            barcodes_label.add_str(" " * 8)
            current_barcode_label.x = barcodes_label.x
            test_bars_label.clear()
            await current_barcode_label.tween(duration=0.5, x=33, easing="out_bounce")

            barcodes_label.shift()
            barcodes_label.add_str(BARCODES[i + 8].ljust(8), pos=(7, 0))
            barcodes_label.colorize_fg()

            for instruction_len in range(1, len(barcode) + 1):
                instruction_len_label.add_str(f"{instruction_len}", pos=(0, 30))
                test_bars_label.clear()
                minimal_instruction_label.canvas["style"] = Style.NO_STYLE
                bad_instruction = False
                instruction = ""
                for i in range(instruction_len):
                    test_set = {*barcode[i::instruction_len]}
                    test_set.discard("?")

                    test_bars_label.add_str(
                        (" " * (instruction_len - 1)).join(barcode[i::instruction_len]), pos=(i, i)
                    )
                    if len(test_set) == 0:
                        instruction += "r"
                    else:
                        instruction += test_set.pop()

                    for x in range(8):
                        if test_bars_label.canvas[i, x]["ord"] == ord("?"):
                            test_bars_label.canvas[i, x]["ord"] = ord(instruction[-1])
                    test_bars_label.colorize_bg()
                    if len(test_set):
                        test_bars_label.add_str("❌", pos=(i, 8))
                        bad_instruction = True
                    else:
                        test_bars_label.add_str("✅", pos=(i, 8))

                    minimal_instruction_label.add_str(instruction.ljust(8))
                    minimal_instruction_label.colorize_fg()
                    if bad_instruction:
                        minimal_instruction_label.canvas["style"][0, : len(instruction)] = (
                            Style.STRIKETHROUGH
                        )

                    await asyncio.sleep(0.1)

                await asyncio.sleep(0.5)

                if all(
                    len({*barcode[i::instruction_len], "?"}) <= 2 for i in range(instruction_len)
                ):
                    total_instruction_length += instruction_len
                    break

            total_instruction_length_label.add_str(f"{total_instruction_length:>4}", pos=(0, 27))
            await asyncio.sleep(1)
