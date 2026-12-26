"""Pictures of controller buttons, to stand between letters: assets/fonts/pads.png for screens inside the world, pads2.png twice as fine for text over it.
One row of cells, 18 by 12 dots, in the order of PADS in scripts/pixel_ui.gd."""
import numpy as np
from texlib import Tex, glyph

INK, CREAM, DARK, GREY, LIT = "#120a1c", "#fff6e2", "#3a3448", "#cfc8dc", "#ffe83a"
FACES = {"A": ("#2f9e3a", "#6fdc6a"), "B": ("#d02a2a", "#ff7a66"), "X": ("#2458d8", "#6fa4ff"), "Y": ("#d89a10", "#ffdc5a")}
DIRS = ("UP", "DOWN", "LEFT", "RIGHT")
PADS = ["A", "B", "X", "Y", "LB", "RB", "LT", "RT", "BACK", "START", "GUIDE", "L3", "R3"] + ["D-PAD " + d for d in DIRS] + ["D-PAD", "D-PAD UP/DOWN", "D-PAD LEFT/RIGHT"] + [s + e for s in ("L-STICK", "R-STICK") for e in [""] + [" " + d for d in DIRS]]
CELL = (18, 12)


def sheet(k, letters):
    """k dots to a unit. letters: makes a glyph finer when k is 2."""
    t = Tex(CELL[0] * len(PADS) * k, CELL[1] * k, INK, 0)
    yy, xx = np.mgrid[0:t.h, 0:t.w]; yy, xx = (yy + .5) / k, (xx + .5) / k

    def ball(x, r, rim, body, shine):
        d = np.hypot(xx - x - 5.5, yy - 5.5)
        t.mask(d <= r, 0, 0, rim, 255); t.mask(d <= r - 1, 0, 0, body, 255)
        t.mask((d <= r - 1) & (d > r - 2 + (0 if k == 1 else .4)) & (xx - x + yy < 8.5), 0, 0, shine, 255)

    def say(s, x, y, color, shadow=None):
        for i, c in enumerate(s):
            if shadow: t.mask(letters(glyph(c)), (x + i * 6) * k + k, y * k + k, shadow, 255)
        for i, c in enumerate(s): t.mask(letters(glyph(c)), (x + i * 6) * k, y * k, color, 255)

    def box(x, y, w, h, color): t.mask((xx >= x) & (xx < x + w) & (yy >= y) & (yy < y + h), 0, 0, color, 255)

    def arrow(x, y, way, color, size=2.6):
        dx, dy = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}[way]
        along = (xx - x) * dx + (yy - y) * dy; across = np.abs((xx - x) * dy + (yy - y) * dx)
        t.mask((along > -size / 2) & (across <= size / 2 - along + .01), 0, 0, color, 255)

    for i, name in enumerate(PADS):
        x = i * CELL[0]
        if name in FACES:
            ball(x, 5.5, INK, *FACES[name]); say(name, x + 3, 2, CREAM, INK if k == 2 else None)
        elif name in ("LB", "RB", "LT", "RT"):
            left, trigger = name[0] == "L", name[1] == "T"; u = xx - x if left else 17 - (xx - x); r = 6.5 if trigger else 4      # the outer top corner is the round one
            shape = lambda g: (u >= g) & (u < 17 - g) & (yy >= g) & (yy < 11 - g) & ((u > r) | (yy > r) | (np.hypot(u - r, yy - r) <= r - g)) & ~((u > 16 - g) & ((yy < 1 + g) | (yy > 10 - g))) & ~((u < 1 + g) & (yy > 10 - g))
            t.mask(shape(0), 0, 0, INK, 255); t.mask(shape(1), 0, 0, DARK if trigger else GREY, 255); t.mask(shape(1) & (yy < 2), 0, 0, "#6a6080" if trigger else CREAM, 255)
            say(name, x + 3, 2, CREAM if trigger else INK)
        elif name in ("BACK", "START", "GUIDE"):
            ball(x, 5.5, INK, DARK, "#6a6080")
            if name == "START":
                for y in (3, 5, 7): box(x + 3, y, 5, 1, CREAM)
            elif name == "BACK":
                for bx, by in ((2.5, 3), (4.5, 5)) if k == 2 else ((2, 3), (4, 5)): box(x + bx, by, 4, 4, CREAM); box(x + bx + 1, by + 1, 2, 2, DARK)
            else: say("X", x + 3, 2, CREAM)
        elif name.startswith("D-PAD"):
            for g, c in ((0, INK), (1, GREY)): t.mask((xx - x >= g) & (xx - x < 11 - g) & (yy >= g) & (yy < 11 - g) & ((np.abs(xx - x - 5.5) < 2.5 - g) | (np.abs(yy - 5.5) < 2.5 - g)), 0, 0, c, 255)
            lit = name[6:].split("/") if name != "D-PAD" else []
            if lit:                                           # the arms to press are lit, the rest goes dark
                t.mask((xx - x >= 1) & (xx - x < 10) & (yy >= 1) & (yy < 10) & ((np.abs(xx - x - 5.5) < 1.5) | (np.abs(yy - 5.5) < 1.5)), 0, 0, "#6a6080", 255)
                for w in lit: box(x + {"LEFT": 1, "RIGHT": 7}.get(w, 4), {"UP": 1, "DOWN": 7}.get(w, 4), 3, 3, LIT)
        else:                                                 # sticks: seen from above, with a letter; clicked in, or pushed one way
            ball(x, 5.5, INK, DARK, "#8a80a0"); say(name[0], x + 3, 2, CREAM)
            way = name.split(" ")[-1]
            if way in DIRS: arrow(x + 14, 5.5, way, INK, 5.2); arrow(x + 14, 5.5, way, LIT, 3.2)
            elif name in ("L3", "R3"): arrow(x + 14, 3.6, "DOWN", INK, 5.2); arrow(x + 14, 3.6, "DOWN", LIT, 3.2); box(x + 11, 8, 6, 2, INK); box(x + 12, 8, 4, 1, LIT)
    return t
