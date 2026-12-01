import asyncio
from collections import Counter

from batgrl.app import App
from batgrl.text_tools import add_text, new_cell

from .aoc_theme import AocText

CRANE = """
------------------------------------------------------------------------------------------------------------------
  /                                                                                                            \\  
 /                                                                                                              \\ 
/                                                                                                                \\
"""
DATA = [
    57, 57, 55, 57, 76, 78, 57, 45, 43, 78, 43, 76, 43, 78, 57, 45, 57, 76, 43, 43, 76
]


class Visual(App):
    async def on_start(self):
        boxes = AocText(size=(12, 114), is_transparent=True)
        add_text(boxes.canvas, CRANE)

        crane_rope = AocText(
            size=(4, 2),
            pos=(1, 5),
            default_cell=new_cell(
                ord("|"),
                fg_color=boxes.default_fg_color,
                bg_color=boxes.default_bg_color,
            ),
            is_transparent=True,
        )
        crane_rope_top = AocText()
        crane_rope_top.set_text("oo")
        crane_rope_bottom = AocText(pos_hint={"y_hint": 1.0, "anchor": "bottom"})
        crane_rope_bottom.set_text("oo")
        crane_rope.add_gadgets(crane_rope_top, crane_rope_bottom)

        boxes.add_str("     " + " ".join(f"[{i}]" for i in DATA), pos=(11, 0))
        current_box = AocText(size=(1, 5), is_transparent=True, is_visible=False)

        def update_crane():
            current_box.x = crane_rope.x - 1
            current_box.y = crane_rope.bottom

        crane_rope.bind("pos", update_crane)
        crane_rope.bind("size", update_crane)

        self.add_gadgets(boxes, crane_rope, current_box)

        counts = Counter()
        positions = {}
        sleep_delay = 0.1

        async def async_sleep_and_reduce_sleep_time():
            nonlocal sleep_delay
            await asyncio.sleep(sleep_delay)
            sleep_delay *= 0.995

        for i, id in enumerate(DATA):
            if id not in counts:
                positions[id] = len(counts)
            counts[id] += 1

            if i == 0:
                continue

            for crane_rope.x in range(crane_rope.x, i * 5 + 7): # right to box
                await async_sleep_and_reduce_sleep_time()
            for crane_rope.height in range(crane_rope.height, 11): # down to box
                await async_sleep_and_reduce_sleep_time()

            current_box.set_text(f"[{id}]")
            current_box.is_visible = True
            boxes.add_str("    ", pos=(11, i * 5 + 5))

            for crane_rope.height in range(10, 3, -1): # up with box
                await async_sleep_and_reduce_sleep_time()
            for crane_rope.x in range(crane_rope.x, positions[id] * 5 + 5, -1): # left to stack
                await async_sleep_and_reduce_sleep_time()
            for crane_rope.height in range(crane_rope.height, 12 - counts[id]): # down to stack
                await async_sleep_and_reduce_sleep_time()
            
            current_box.is_visible = False
            boxes.add_str(f"[{id}]", pos=(12 - counts[id], positions[id] * 5 + 5))
            for crane_rope.height in range(crane_rope.height, 3, -1): # up
                await async_sleep_and_reduce_sleep_time()

        boxes.height += 2
        boxes.add_str(
            "      ╰┴────────┴┴─────────────┴╯ => 57 * 76 * 43 = 186276", pos=(12, 0)
        )
        boxes.add_str(
            "           ╰┴────────┴┴───┴╯ => 55 * 78 * 45 = 193050", pos=(13, 0)
        )
