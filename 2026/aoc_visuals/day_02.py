import asyncio

import numpy as np
from aoc_lube.utils import pairwise, shiftmod
from batgrl.app import App
from batgrl.colors import BLUE, GREEN, RED, YELLOW, Color
from batgrl.gadgets.cursor import Cursor
from batgrl.gadgets.grid_layout import GridLayout
from batgrl.gadgets.text import Text
from batgrl.gadgets.textbox import Textbox
from batgrl.terminal.events import KeyEvent
from batgrl.text_tools import Style

from .aoc_theme import AocText

ORANGE = Color.from_hex("#ffa500")
VIOLET = Color.from_hex("#800080")


def calc_distance(waypoints):
    hops = [dict(zip("roygbv", range(6)))[i] for i in "r" + waypoints]
    return sum(shiftmod(b - a, 6, 1) for a, b in pairwise(hops))


class FarmlandTextbox(Textbox):
    def on_key(self, key_event: KeyEvent) -> bool | None:
        if len(key_event.key) == 1 and key_event.key not in "roygbv":
            return
        return super().on_key(key_event)


class Visual(App):
    async def on_start(self):
        enter_event = asyncio.Event()
        path = ""

        def enter_pressed(textbox: Textbox) -> None:
            enter_event.set()
            nonlocal path
            path = textbox.text
            textbox.text = ""

        instructions_label = AocText()
        instructions_label.set_text("Input:")
        instructions_input = FarmlandTextbox(size=(1, 20), enter_callback=enter_pressed)

        waypoints_label = AocText()
        waypoints_label.set_text("Current Waypoint:")
        waypoints = Text(pos=(1, 0), is_transparent=True)

        def reset_waypoints():
            waypoints.set_text("y g b v r o y g b v r o ")
            for i, color in enumerate([YELLOW, GREEN, BLUE, VIOLET, RED, ORANGE]):
                waypoints.canvas["fg_color"][0, 2 * i] = color
                waypoints.canvas["fg_color"][0, 2 * i + 12] = color

        reset_waypoints()
        waypoint_cursor = Cursor(bold=True, underline=True, pos=(0, 8))
        hidey_gadget = AocText(pos=(0, 18), size=(1, 6))
        waypoints.add_gadgets(waypoint_cursor, hidey_gadget)

        path_label = AocText()
        path_label.set_text("Path:")
        show_path = AocText(pos=(2, 0), size=(1, 1))
        show_path_cursor = Cursor(is_visible=False)
        show_path.add_gadget(show_path_cursor)

        distance_label = AocText()
        distance_label.set_text("Total Distance:")
        distance = AocText(pos=(3, 0), size=(1, 6))

        def update_distance(total_distance: int) -> None:
            distance.add_str(f"{total_distance:>6}")

        update_distance(0)

        grid = GridLayout(grid_rows=2, grid_columns=4, horizontal_spacing=1)
        grid.add_gadgets(
            instructions_label,
            instructions_input,
            waypoints_label,
            waypoints,
            path_label,
            show_path,
            distance_label,
            distance,
        )
        grid.size = grid.min_grid_size

        max_path_label = AocText(size=(2, 200), is_visible=False)
        max_path_label.top = grid.bottom + 1

        self.add_gadgets(grid, max_path_label)

        while True:
            await enter_event.wait()
            enter_event.clear()

            total_distance = 0
            update_distance(0)

            reset_waypoints()

            show_path.set_text(path)
            show_path_cursor.is_visible = True

            max_path_label.is_visible = True
            max_path_label.clear()

            max_path_label.add_str("Maximum Path Distance:")
            non6 = "".join(c for c in "vbgyo" if c in path)
            max_path_label.add_str(
                f"distance(vbgyo) + 6 * (len({path}) - len(vbgyo)) = "
                f"{calc_distance(non6)} + 6 * ({len(path)} - {len(non6)}) = "
                f"{calc_distance(non6) + 6 * (len(path) - len(non6))}",
                pos=(1, 0),
            )
            for i, c in enumerate("vbgyo"):
                if c not in path:
                    max_path_label.canvas["fg_color"][1, i + 9] = RED
                    max_path_label.canvas["style"][1, i + 9] = Style.STRIKETHROUGH
                    max_path_label.canvas["fg_color"][1, i + 35 + len(path)] = RED
                    max_path_label.canvas["style"][1, i + 35 + len(path)] = (
                        Style.STRIKETHROUGH
                    )

            for i, waypoint in enumerate(path):
                await asyncio.sleep(0.3)
                show_path_cursor.x = i
                if enter_event.is_set():
                    break

                while True:
                    await asyncio.sleep(0.1)
                    if enter_event.is_set():
                        break

                    waypoints.canvas = np.roll(waypoints.canvas, -1)
                    current_chr = chr(waypoints.canvas["ord"][0, 8])
                    if current_chr != " ":
                        total_distance += 1
                        update_distance(total_distance)
                        if current_chr == waypoint:
                            break

            show_path_cursor.is_visible = False
