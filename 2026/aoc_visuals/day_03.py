import asyncio
from itertools import combinations, groupby
from operator import itemgetter

from batgrl.app import App
from batgrl.colors import GREEN, RED, WHITE, gradient
from batgrl.gadgets.cursor import Cursor
from batgrl.text_tools import canvas_as_text, new_cell

from .aoc_theme import AocButton, AocText

GREEN_FLASH = gradient(WHITE, GREEN, WHITE, n=50, easing="in_exp")
RED_FLASH = gradient(WHITE, RED, WHITE, n=50, easing="in_exp")


def is_square(y, x, size, trees):
    return (y + size, x) in trees and (y + size, x + size) in trees


async def flash_square(y, x, size, trees, cursors, reset_event):
    flashes = [
        GREEN_FLASH,
        GREEN_FLASH,
        GREEN_FLASH if (y + size, x) in trees else RED_FLASH,
        GREEN_FLASH if (y + size, x + size) in trees else RED_FLASH,
    ]

    a, b, c, d = cursors
    a.pos = y, x
    b.pos = y, x + size
    c.pos = y + size, x
    d.pos = y + size, x + size

    for a.fg_color, b.fg_color, c.fg_color, d.fg_color in zip(*flashes):
        await asyncio.sleep(0.01)
        if reset_event.is_set():
            break


def is_rotated_square(y, x, dy, dx, trees):
    return (y + dx, x - dy) in trees and (y + dx + dy, x - dy + dx) in trees


async def flash_rotated_square(y, x, dy, dx, trees, cursors, reset_event):
    flashes = [
        GREEN_FLASH,
        GREEN_FLASH,
        GREEN_FLASH if (y + dx, x - dy) in trees else RED_FLASH,
        GREEN_FLASH if (y + dx + dy, x - dy + dx) in trees else RED_FLASH,
    ]

    a, b, c, d = cursors
    a.pos = y, x
    b.pos = y + dy, x + dx
    c.pos = y + dx, x - dy
    d.pos = y + dx + dy, x - dy + dx
    for a.fg_color, b.fg_color, c.fg_color, d.fg_color in zip(*flashes):
        await asyncio.sleep(0.01)
        if reset_event.is_set():
            break


class InputGrid(AocText):
    def __init__(self, start_event, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._start_event = start_event
        self._cursor = Cursor(fg_color=WHITE, is_visible=False)
        self.add_gadget(self._cursor)

    def on_mouse(self, mouse_event):
        if self._start_event.is_set():
            self._cursor.is_visible = False
            return

        self._cursor.is_visible = self.collides_point(mouse_event.pos)
        if not self._cursor.is_visible:
            return

        y, x = self.to_local(mouse_event.pos)
        self._cursor.pos = y, x
        if mouse_event.button == "left" and (
            mouse_event.event_type == "mouse_down"
            or mouse_event.event_type == "mouse_move"
        ):
            if self.canvas[y, x]["ord"] == ord("#"):
                self.canvas[y, x] = self.default_cell
            else:
                self.canvas[y, x]["ord"] = ord("#")


class Visual(App):
    async def on_start(self):
        start_event = asyncio.Event()
        do_part_1 = False

        def part_1_pressed():
            nonlocal do_part_1
            do_part_1 = True
            start_event.set()

        reset_event = asyncio.Event()

        part_1 = AocButton("Part 1", part_1_pressed)
        part_2 = AocButton("Part 2", start_event.set)
        part_2.left = part_1.right + 1

        def reset_pressed():
            reset_event.set()
            grid.clear()

        reset = AocButton("Reset", reset_pressed)
        reset.left = part_2.right + 1

        label = AocText(is_visible=False)
        label.set_text(f"Total Squares: {0:>6}")
        label.left = reset.right + 1

        grid = InputGrid(
            start_event,
            pos=(1, 0),
            size_hint={"height_hint": 1.0, "width_hint": 1.0, "height_offset": -1},
            default_cell=new_cell(ord=ord(".")),
        )
        cursors = [Cursor(is_visible=False) for _ in range(4)]
        grid.add_gadgets(cursors)
        self.add_gadgets(part_1, part_2, label, reset, grid)

        while True:
            await start_event.wait()
            reset_event.clear()

            trees = {
                (y, x)
                for y, line in enumerate(canvas_as_text(grid.canvas).splitlines())
                for x, char in enumerate(line)
                if char == "#"
            }
            sorted_trees = sorted(trees)
            total = 0

            for cursor in cursors:
                cursor.is_visible = True
            label.is_visible = True

            if do_part_1:
                for y, row in groupby(sorted_trees, key=itemgetter(0)):
                    for (_, ax), (_, bx) in combinations(row, 2):
                        if y + bx - ax >= grid.height:
                            break

                        square = is_square(y, ax, bx - ax, trees)
                        total += square
                        label.add_str(f"{total:>6}", pos=(0, 15))

                        await flash_square(y, ax, bx - ax, trees, cursors, reset_event)
                        if reset_event.is_set():
                            break

                    if reset_event.is_set():
                        break
            else:
                for (ay, ax), (by, bx) in combinations(sorted_trees, 2):
                    if ax >= bx:
                        continue
                    dy = by - ay
                    dx = bx - ax
                    if not (0 <= ay + dx < grid.height and 0 <= ax - dy < grid.width):
                        continue
                    if not (
                        0 <= ay + dx + dy < grid.height
                        and 0 <= dx - dy + dx < grid.width
                    ):
                        continue
                    square = is_rotated_square(ay, ax, by - ay, bx - ax, trees)
                    total += square
                    label.add_str(f"{total:>6}", pos=(0, 15))

                    await flash_rotated_square(
                        ay, ax, by - ay, bx - ax, trees, cursors, reset_event
                    )
                    if reset_event.is_set():
                        break

            do_part_1 = False
            start_event.clear()
            for cursor in cursors:
                cursor.is_visible = False
