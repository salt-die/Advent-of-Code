import asyncio
from itertools import cycle

import aoc_lube
from aoc_lube.utils import Vec2, extract_maze
from batgrl.app import App
from batgrl.colors import GREEN, RED, WHITE, Color, gradient, lerp_colors
from batgrl.gadgets.gadget import Gadget
from batgrl.gadgets.text import Text
from batgrl.text_tools import new_cell

from .aoc_theme import AocButton, AocText

LIGHT_GREEN = lerp_colors(WHITE, GREEN, 0.5)
LIGHT_RED = lerp_colors(WHITE, RED, 0.5)
GREEN_WHITE = gradient(LIGHT_GREEN, GREEN, LIGHT_GREEN, n=50)
RED_WHITE = gradient(LIGHT_RED, RED, LIGHT_RED, n=50)


class GradientText(Text):
    def __init__(self, *args, gradient, **kwargs):
        super().__init__(*args, **kwargs)
        self._gradient: list[Color] = gradient

    async def _apply_gradient(self):
        for color in cycle(self._gradient):
            self.canvas["fg_color"] = color
            await asyncio.sleep(0.01)

    def on_add(self):
        super().on_add()
        self._grad_task = asyncio.create_task(self._apply_gradient())

    def on_remove(self):
        self._grad_task.cancel()
        super().on_remove()


class Visual(App):
    async def on_start(self):
        assert self.root

        maze_text = AocText()
        maze = None
        robot_gadgets = []
        shelter_gadgets = []

        instruction_label = AocText()
        instruction = ""
        robots_in_shelters_event = asyncio.Event()

        def make_button_callback(d, i):
            nonlocal instruction

            def button_callback():
                nonlocal instruction

                if maze is None:
                    return

                instruction += i
                nlines, r = divmod(len(instruction) + 11, maze_text.width)
                instruction_label.size = nlines + 1, maze_text.width
                instruction_label.add_str(i, pos=(nlines, r))
                for robot_gadget in robot_gadgets:
                    new_pos = Vec2(*robot_gadget.pos) + d
                    if new_pos in maze:
                        robot_gadget.pos = new_pos.y, new_pos.x

                if all(
                    robot.pos == shelter.pos
                    for robot, shelter in zip(robot_gadgets, shelter_gadgets)
                ):
                    robots_in_shelters_event.set()

            return button_callback

        north_button = AocButton("N", make_button_callback(Vec2(-1, 0), "N"), pos=(0, 3))
        east_button = AocButton("E", make_button_callback(Vec2(0, 1), "E"), pos=(1, 6))
        south_button = AocButton("S", make_button_callback(Vec2(1, 0), "S"), pos=(2, 3))
        west_button = AocButton("W", make_button_callback(Vec2(0, -1), "W"), pos=(1, 0))
        button_container = Gadget(
            size=(3, 9), pos_hint={"y_hint": 0.5, "y_offset": -1, "x_hint": 1.0, "anchor": "right"}
        )
        button_container.add_gadgets(north_button, east_button, south_button, west_button)
        container = Gadget(pos=(1, 0))
        container.add_gadgets(maze_text, button_container)

        self.add_gadgets(container, instruction_label)

        raw_mazes = aoc_lube.fetch(year=2026, day=10).split("\n\n")
        for raw_maze in raw_mazes:
            # Tear down
            robots_in_shelters_event.clear()
            for robot in robot_gadgets:
                maze_text.remove_gadget(robot)
            robot_gadgets.clear()
            for shelter in shelter_gadgets:
                maze_text.remove_gadget(shelter)
            shelter_gadgets.clear()
            instruction_label.set_text("Broadcast: ")
            instruction = ""

            maze_text.set_text(raw_maze.replace("@", "."))
            container.pos_hint = None
            container.size = maze_text.height, maze_text.width + 9
            container.x = -container.width
            x = abs(self.root.width // 2 - container.width // 2)
            instruction_label.is_visible = False
            await container.tween(easing="out_bounce", x=x)
            instruction_label.is_visible = True
            instruction_label.top = container.bottom
            instruction_label.left = container.left
            container.pos_hint = {"x_hint": 0.5}

            _, maze, points = extract_maze(raw_maze)

            for p in points["S"]:
                shelter_gadgets.append(
                    GradientText(
                        size=(1, 1),
                        pos=(p.y, p.x),
                        default_cell=new_cell(ord=ord("S")),
                        gradient=RED_WHITE,
                        is_transparent=True,
                    )
                )
            maze_text.add_gadgets(shelter_gadgets)

            for p in points["@"]:
                robot_gadgets.append(
                    GradientText(
                        size=(1, 1),
                        pos=(p.y, p.x),
                        default_cell=new_cell(ord=ord("@")),
                        gradient=GREEN_WHITE,
                        is_transparent=True,
                    )
                )
            maze_text.add_gadgets(robot_gadgets)

            await robots_in_shelters_event.wait()
