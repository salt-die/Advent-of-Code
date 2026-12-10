import asyncio
from collections import deque

import aoc_lube
from aoc_lube.utils import UnionFind
from batgrl.app import App
from batgrl.colors import rainbow_gradient
from batgrl.gadgets.gadget import Gadget
from batgrl.gadgets.scroll_view import ScrollView

from .aoc_theme import AocText, AocToggle

GRID = {
    complex(y, x): trace
    for y, line in enumerate(aoc_lube.fetch(year=2026, day=9).splitlines())
    for x, trace in enumerate(line)
}
COSTS = {"#": 0, ".": 0, "|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
NTRACES = sum(trace != "#" for trace in GRID.values())
UPS, DNS, LFS, RTS = "|JL", "|F7", "-J7", "-FL"
UNICODE = dict(zip("|-FJL7.#", "│─╭╯╰╮·○"))


def merge(yx, components):
    trace = GRID[yx]
    for kind, dyx in zip((UPS, DNS, LFS, RTS), (-1, 1, -1j, 1j)):
        if trace in kind:
            components.merge(yx, yx + dyx)


class Visual(App):
    async def on_start(self):
        ascii_maze = AocText()
        ascii_maze.set_text(aoc_lube.fetch(year=2026, day=9))

        unicode_maze = AocText(is_visible=False)
        unicode_maze.set_text("".join(UNICODE.get(c, c) for c in aoc_lube.fetch(year=2026, day=9)))

        maze_container = Gadget()
        maze_container.size = ascii_maze.size
        maze_container.add_gadgets(ascii_maze, unicode_maze)

        sv = ScrollView(
            size_hint={"height_hint": 1.0, "height_offset": -1, "width_hint": 1.0},
            pos=(1, 0),
            dynamic_bars=True,
        )
        sv.view = maze_container

        def on_toggle(toggle_state):
            if toggle_state == "on":
                ascii_maze.is_visible = False
                unicode_maze.is_visible = True
            else:
                ascii_maze.is_visible = True
                unicode_maze.is_visible = False

        unicode_toggle = AocToggle("Unicode", on_toggle)
        self.add_gadgets(unicode_toggle, sv)

        unsolved = deque(pos for pos, trace in GRID.items() if trace == ".")
        components = UnionFind(pos for pos in GRID if GRID[pos] != "#")
        if components:
            for yx in GRID:
                merge(yx, components)

        component_colors = dict(zip(components._components, rainbow_gradient(len(components))))
        for yx, trace in GRID.items():
            y, x = int(yx.real), int(yx.imag)
            if trace != "#":
                fg_color = component_colors[components.find(yx)]
                ascii_maze.canvas[y, x]["fg_color"] = fg_color
                unicode_maze.canvas[y, x]["fg_color"] = fg_color

        while unsolved:
            yx = unsolved.popleft()
            possible = set("|-FJL7")

            for dyx, dyx_to_yx, not_yx_to_dyx, yx_to_dyx in zip(
                (-1, 1, -1j, 1j),
                (DNS, UPS, RTS, LFS),
                ("-F7", "-JL", "|FL", "|J7"),
                (UPS, DNS, LFS, RTS),
            ):
                neighbor_trace = GRID.get(yx + dyx, "#")
                if neighbor_trace in dyx_to_yx:
                    possible.difference_update(not_yx_to_dyx)
                elif (
                    neighbor_trace != "."
                    or components.find(yx) == components.find(yx + dyx)
                    and len(components[yx]) < NTRACES
                ):
                    possible.difference_update(yx_to_dyx)

            if len(possible) == 1:
                GRID[yx] = trace = possible.pop()
                y = int(yx.real)
                x = int(yx.imag)
                sv.scroll_to_rect((y - sv.height // 2, x - sv.width // 2), sv.view.size)
                ascii_maze.canvas[y, x]["ord"] = ord(trace)
                unicode_maze.canvas[y, x]["ord"] = ord(UNICODE[trace])
                merge(yx, components)
                parent = components.find(yx)
                for byx in components[parent]:
                    y, x = int(byx.real), int(byx.imag)
                    fg_color = component_colors[parent]
                    ascii_maze.canvas[y, x]["fg_color"] = fg_color
                    unicode_maze.canvas[y, x]["fg_color"] = fg_color
                await asyncio.sleep(0)
            else:
                unsolved.append(yx)
