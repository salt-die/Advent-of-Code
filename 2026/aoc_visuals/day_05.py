import asyncio
from itertools import zip_longest
from pathlib import Path
from time import perf_counter

import numpy as np
from batgrl.app import App
from batgrl.colors import ABLACK, Color
from batgrl.gadgets.gadget import Gadget
from batgrl.gadgets.graphics import Graphics
from batgrl.gadgets.grid_layout import GridLayout
from batgrl.gadgets.image import Image
from batgrl.gadgets.text import Text
from batgrl.gadgets.video import Video

from .aoc_theme import AocButton, AocText

FOOD_PATH = Path(__file__).parent / "rotating_food.gif"
HATCH_PATH = Path(__file__).parent / "hatch.png"
GLASS_PATH = Path(__file__).parent / "glass.png"
DIM_GREEN = Color.from_hex("062b0f")
BRIGHT_GREEN = Color.from_hex("33e860")

BUTTONS = {
    "0->9": lambda n: int(str(n).replace("0", "9")),
    "*8": lambda n: n * 8,
    "2": lambda n: 10 * n + 2,
    "1->9": lambda n: int(str(n).replace("1", "9")),
    "*7": lambda n: n * 7,
    "3": lambda n: 10 * n + 3,
    "bksp": lambda n: n // 10,
    "oct": lambda n: int(f"{n:o}"),
}
DIGIT_DISPLAY = """\
 ━━
┃  ┃
 ━━
┃  ┃
 ━━"""


class DigitalDisplay(Text):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_text(DIGIT_DISPLAY)
        self.canvas["fg_color"] = DIM_GREEN

    def show_digit(self, digit):
        if digit == "0":
            self.canvas["fg_color"] = BRIGHT_GREEN
            self.canvas[2]["fg_color"] = DIM_GREEN
        elif digit == "1":
            self.canvas["fg_color"] = DIM_GREEN
            self.canvas[:, 3]["fg_color"] = BRIGHT_GREEN
        elif digit == "2":
            self.canvas["fg_color"] = BRIGHT_GREEN
            self.canvas[1, 0]["fg_color"] = DIM_GREEN
            self.canvas[3, 3]["fg_color"] = DIM_GREEN
        elif digit == "3":
            self.canvas["fg_color"] = BRIGHT_GREEN
            self.canvas[1, 0]["fg_color"] = DIM_GREEN
            self.canvas[3, 0]["fg_color"] = DIM_GREEN
        elif digit == "4":
            self.canvas["fg_color"] = BRIGHT_GREEN
            self.canvas[0, 1:3]["fg_color"] = DIM_GREEN
            self.canvas[4, 1:3]["fg_color"] = DIM_GREEN
            self.canvas[3, 0]["fg_color"] = DIM_GREEN
        elif digit == "5":
            self.canvas["fg_color"] = BRIGHT_GREEN
            self.canvas[1, 3]["fg_color"] = DIM_GREEN
            self.canvas[3, 0]["fg_color"] = DIM_GREEN
        elif digit == "6":
            self.canvas["fg_color"] = BRIGHT_GREEN
            self.canvas[1, 3]["fg_color"] = DIM_GREEN
        elif digit == "7":
            self.canvas["fg_color"] = DIM_GREEN
            self.canvas[0]["fg_color"] = BRIGHT_GREEN
            self.canvas[:, 3]["fg_color"] = BRIGHT_GREEN
        elif digit == "8":
            self.canvas["fg_color"] = BRIGHT_GREEN
        elif digit == "9":
            self.canvas["fg_color"] = BRIGHT_GREEN
            self.canvas[3, 0]["fg_color"] = DIM_GREEN
        else:
            self.canvas["fg_color"] = DIM_GREEN


class FourDigitDisplay(Gadget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_gadgets(DigitalDisplay(), DigitalDisplay(), DigitalDisplay(), DigitalDisplay())
        self.children[1].left = self.children[0].right
        self.children[2].left = self.children[1].right
        self.children[3].left = self.children[2].right
        self.size = 5, 16

    def show_number(self, n):
        for s, child in zip_longest(reversed(str(n)), reversed(self.children)):
            child.show_digit(s)


"""
    vec2 uv = fragCoord / iResolution.y;
    float xy_ratio = iResolution.x / iResolution.y;
	
    vec2 center = vec2(0.5 * xy_ratio, 0.5);
    float r = 0.6;
    float omega = 5.;
    
    vec3 col = vec3(r * (cos(omega * iTime) + 2.) / 2. - length(uv - center), 0., 0.);
        
        
    // Output to screen
    fragColor = vec4(col, 1.0);
"""


def glowy(texture):
    h, w, _ = texture.shape
    center = w / h * 0.5, 0.5
    ys, xs = np.indices((h, w), dtype=float)
    ys /= h
    xs /= h

    r = 0.6
    omega = 5.0

    colors = r * np.cos(omega * perf_counter() + 2) / 2 - np.linalg.norm(
        np.dstack((ys, xs)) - center, axis=2
    )
    texture[..., 0] = (colors * 255).astype(int)
    texture[..., 1] = (colors * 255).astype(int)
    texture[..., 3] = 255


class Visual(App):
    async def on_start(self):
        start_event = asyncio.Event()
        video_task = None
        n = 0

        def update_display(button):
            nonlocal n
            start_event.clear()
            if video_task is not None:
                video_task.cancel()
                background.clear()

            new_value = BUTTONS[button](n)
            if new_value < 10_000:
                n = new_value
                digit_display.show_number(n)

        digit_display = FourDigitDisplay(pos=(1, 1))
        digit_display.show_number(0)

        grid = GridLayout(grid_columns=3, grid_rows=3, orientation="rl-tb", horizontal_spacing=1)
        grid.add_gadgets(
            AocButton(label, callback=lambda label=label: update_display(label))
            for label in BUTTONS
        )
        grid.size = grid.min_grid_size
        grid.top = digit_display.bottom
        grid.left = 1

        start_button = AocButton("Start", start_event.set, pos_hint={"x_hint": 0.5}, pos=(10, 0))

        button_container = AocText(size=(12, 18))
        button_container.add_border()
        button_container.add_gadgets(digit_display, grid, start_button)

        graphics_container = AocText(size=(22, 42))
        graphics_container.add_border()

        video = Video(
            source=FOOD_PATH,
            pos=(1, 1),
            size=(20, 40),
            interpolation="nearest",
            blitter="sixel",
            is_transparent=True,
        )
        background = Graphics(pos=(1, 1), size=(20, 40), default_color=ABLACK)
        hatch = Image(path=HATCH_PATH, pos=(1, 1), size=(20, 40), blitter="sixel")
        glass = Image(path=GLASS_PATH, pos=(1, 1), size=(20, 40), blitter="sixel")

        async def do_glowy_stuff_and_make_video_transparent():
            while True:
                glowy(background.texture)
                mask = np.all(video.texture == [255, 255, 255, 255], axis=-1)
                video.texture[mask] = [0, 0, 0, 0]
                await asyncio.sleep(0)

        graphics_container.add_gadgets(background, video, hatch, glass)
        button_container.left = graphics_container.right
        self.add_gadgets(graphics_container, button_container)

        while True:
            await start_event.wait()
            video.play()
            video_task = asyncio.create_task(do_glowy_stuff_and_make_video_transparent())
            while n > 0:
                await asyncio.sleep(1)
                if not start_event.is_set():
                    break

                n -= 1
                digit_display.show_number(n)

            start_event.clear()
            video.stop()
            video_task.cancel()
            background.clear()
