"""The gates over the route: scaffolding somebody borrowed, and boards that have been through a few seasons. The lights on them are in shaders/gate.gdshader."""
import os
import numpy as np
from texlib import Tex

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures")
GLOW = 40                                                                         # alpha is an emission mask: the lower, the brighter


def stickers(t, n, x0=0):
    for _ in range(n):
        x, y = t.r.integers(x0, t.w - 9), t.r.integers(2, t.h - 9); c, d = (("#ff3a9a", "#f4ecd8"), ("#ffe83a", "#17171c"), ("#f4ecd8", "#c2271f"), ("#38c8d8", "#17171c"))[t.r.integers(4)]
        w, h = t.r.integers(6, 10), t.r.integers(4, 7); t.rect(x, y, w, h, c, mix=.8).rect(x + 1, y + h // 2, w - 2, 1, d, mix=.8); t.rect(x + w - 2, y, 2, 2, "#2a2830")


def dirt(t, runs, low=.30):
    """Rust running down from the edges, and road film that gets thicker toward the bottom."""
    y, x = np.mgrid[0:t.h, 0:t.w]; film = low * (y / t.h) ** 2; t.a[..., :3] = t.a[..., :3] * (1 - film[..., None]) + np.array([58, 48, 44.]) * film[..., None]
    for _ in range(runs):
        x0, y0, n = t.r.integers(0, t.w), t.r.integers(0, max(1, t.h // 3)), t.r.integers(4, max(6, t.h // 2))
        for k in range(n): t.rect(x0, y0 + k, 1 + (k < n // 3), 1, "#6a3a22", mix=.55 * (1 - k / n))


def board(name, words=(), seed=411):
    t = Tex(256, 32, "#24222a", seed=seed).noise(5)
    for x in range(0, 256, 32): t.rect(x, 0, 1, 32, "#141218").rect(x + 1, 0, 1, 32, "#35323c"); [t.rect(x + 3, y, 1, 1, "#6a6670") for y in (3, 28)]      # panels, screwed on
    t.rect(0, 0, 256, 2, "#4a4650").rect(0, 30, 256, 2, "#121016"); t.rect(96, 0, 32, 32, "#2e2b30", mix=.5)                                               # one of them is a spare
    dirt(t, 34); t.scratches(26, ["#45424c", "#17151b"], 9); stickers(t, 5 if not words else 3)
    for s, x, y, c, k in words:
        w = (len(s) * 6 - 1) * k; t.rect(x - w // 2 - 3, y - 2, w + 6, 7 * k + 4, "#100e14"); t.text(s, x, y, c, k, GLOW, True)
        for _ in range(w // 9):                                                                                                                             # lamps nobody replaced
            a, b = t.r.integers(x - w // 2, x + w // 2), t.r.integers(y, y + 7 * k); t.a[b:b + 1, a:a + 1] = (70, 58, 48, 190)
    t.save(os.path.join(OUT, name + ".png"))


def post():
    t = Tex(32, 256, "#2a2830", seed=412)
    for y in range(0, 256, 32): t.line(5, y, 26, y + 31, "#77747c", 3); t.line(26, y, 5, y + 31, "#8a8790", 3); t.rect(3, y, 26, 3, "#93909a")
    t.rect(0, 0, 6, 256, "#a19ea6").rect(1, 0, 1, 256, "#c4c1c8").rect(26, 0, 6, 256, "#7c7982"); t.noise(8); dirt(t, 46, .5)
    for y, c in ((70, "#d8a81e"), (150, "#17171c"), (204, "#c8c4b8")): t.rect(0, y, 32, 7, c, mix=.85).rect(0, y + 5, 32, 1, "#4a4038", mix=.6)            # tape
    t.rect(6, 164, 20, 26, "#d8d0bc").rect(8, 167, 16, 10, "#c2271f").rect(8, 180, 14, 1, "#3a3630").rect(8, 183, 10, 1, "#3a3630"); stickers(t, 7)         # a flyer
    t.save(os.path.join(OUT, "gate_post.png"))


def build():
    post(); board("gate_board")
    board("gate_start", (("START", 44, 9, "#ffb03a", 2), ("START", 212, 9, "#ffb03a", 2)), 413)
    board("gate_finish", (("FINISH", 128, 9, "#ffb03a", 2),), 414)


if __name__ == "__main__": build()
