"""What people put on walls: murals, end walls, tags, painted shutters, hoardings, adverts. All of it made up for this game: none of it is
after anybody's real piece, and nothing that is advertised exists. Painted at 16 texels to a metre and saved like walls_tex.py saves."""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import critters as C
from critters import Pen, curve, grow, poly, shape, shift
from texlib import rgb, glyph
from walls_tex import GLOW, INK, box, brick, cloud, ellipse, foot, mul, new, out, plaster, put, run, say


def piece(
    t, word, cx, cy, s, fill, line=INK, halo=None, deep="#2a1c4a", lean=0.18, fat=None
):
    """Bubble letters, each one shoving the next. fill: two colours, top to bottom."""
    r = t.r
    fat = fat or s * 0.55
    step = 5.1 * s
    x = cx - step * len(word) / 2 + s * 0.2
    all_ = []
    for ch in word:
        g = glyph(ch)[(np.arange(round(7 * s)) / s).astype(int)][:, (np.arange(round(5 * s)) / s).astype(int)]
        m = np.zeros((t.h, t.w), bool)
        up = int(r.integers(-int(s), int(s) + 1))
        k = lean + r.uniform(-0.12, 0.12)
        for y in range(g.shape[0]):
            row = np.nonzero(g[y])[0] + int(round(x + (g.shape[0] / 2 - y) * k))
            yy = int(cy - g.shape[0] / 2 + y + up)
            if 0 <= yy < t.h:
                m[yy, row[(row >= 0) & (row < t.w)]] = True
        all_.append(grow(m, fat))
        x += step
    whole = np.any(all_, 0)
    if halo:
        put(t, grow(whole, s * 1.3), halo)
    for d in range(1, int(s * 1.1) + 1):
        put(t, shift(grow(whole, 1.5), d, d), deep)
    a, b = rgb(fill[0]), rgb(fill[1])
    ys = np.nonzero(whole.any(1))[0]
    v = ((np.arange(t.h) - ys[0]) / max(1, ys[-1] - ys[0])).clip(0, 1)[:, None, None]
    paint = np.broadcast_to(a * (1 - v) + b * v, (t.h, t.w, 3))
    for m in all_:
        put(t, grow(m, 1.6), line)
        t.a[m, :3] = paint[m]
        shine = m & ~shift(m, max(1, int(s / 3)), max(1, int(s / 3)))
        put(t, shine & (cloud(r, t.h, t.w, 3) > -0.2), "#ffffff", 0.75)
    for _ in range(4):  # drips
        xs = np.nonzero(whole.any(0))[0]
        dx = int(r.choice(xs))
        dy = int(np.nonzero(whole[:, dx])[0][-1])
        t.rect(dx, dy, 1, int(r.integers(4, 14)), fill[1])


# ---------------------------------------------------------------- murals, 14 x 4.4 m, and what gets sprayed over shutters
# letters as a hand makes them: strokes through three points, in a box one wide and one high
HAND = {
    "A": [(0, 1, 0.3, 0.3, 0.55, 0), (0.55, 0, 0.7, 0.5, 0.95, 1.1), (0.1, 0.7, 0.5, 0.55, 1.05, 0.6)],
    "E": [(0.8, 0.05, 0.05, 0, 0.1, 0.5), (0.1, 0.5, 0.4, 0.45, 0.65, 0.45), (0.1, 0.5, -0.1, 1.1, 0.95, 0.92)],
    "K": [(0.1, -0.05, 0.12, 0.5, 0, 1.05), (0.9, 0, 0.3, 0.5, 0.08, 0.55), (0.08, 0.55, 0.5, 0.6, 1.05, 1.1)],
    "M": [(0, 1, 0.1, 0.4, 0.2, 0), (0.2, 0, 0.35, 0.5, 0.5, 0.7), (0.5, 0.7, 0.7, 0.3, 0.85, 0), (0.85, 0, 0.9, 0.6, 1.05, 1.05)],
    "N": [(0, 1.05, 0.05, 0.5, 0.1, 0), (0.1, 0, 0.4, 0.5, 0.8, 1), (0.8, 1, 0.85, 0.4, 0.95, -0.15)],
    "O": [(0.6, 0, -0.3, 0.1, 0.1, 0.8), (0.1, 0.8, 0.5, 1.3, 0.9, 0.6), (0.9, 0.6, 1.05, 0.05, 0.45, 0)],
    "R": [(0.1, 0, 0.12, 0.5, 0, 1.05), (0.1, 0, 1.4, 0, 0.12, 0.55), (0.12, 0.55, 0.6, 0.7, 1.05, 1.1)],
    "S": [(0.9, 0.05, -0.2, -0.1, 0.4, 0.45), (0.4, 0.45, 1.3, 0.9, 0, 1)],
    "T": [(-0.05, 0.08, 0.5, -0.05, 1.1, 0), (0.55, 0, 0.5, 0.5, 0.4, 1.1)],
    "Z": [(0, 0.05, 0.5, 0, 0.9, 0), (0.9, 0, 0.4, 0.5, 0, 1), (0, 1, 0.6, 0.9, 1.1, 1.05)],
}
NAMES = ("ZONK", "SNERT", "TROZ", "NOZE", "KREEM", "ERK", "STOMT", "ZEMT", "ONKA")


def tag(t, x, y, w, h, c, thick=1.6):
    """Somebody's name in one go: letters leaning on each other, a line back under it, a halo or a pair of ticks."""
    r = t.r
    name = NAMES[r.integers(len(NAMES))]
    lean = r.uniform(0.1, 0.35) * h
    step = w / len(name)
    for k, letter in enumerate(name):
        big = 1.15 if k == 0 else r.uniform(0.85, 1.05)
        up = r.uniform(-0.08, 0.08) * h
        at = lambda u, v: (x + step * (k + u * 0.98) + lean * (1 - v), y + up + h * (1 - big + v * big))
        for q in HAND[letter]:
            curve(t, [at(q[0], q[1]), at(q[2], q[3]), at(q[4], q[5])], c, thick)
    curve(t, [(x + w * 1.02, y + h * 1.12), (x + w * 0.5, y + h * 1.32), (x - w * 0.02, y + h * 1.28)], c, thick)
    if r.random() < 0.5:
        curve(t, [(x + w * 0.12 + lean, y - h * 0.2), (x + w * 0.25 + lean, y - h * 0.45), (x + w * 0.38 + lean, y - h * 0.2)], c, thick)
    else:
        for k in (0, 0.07):
            curve(t, [(x + w * (1.06 + k) + lean, y - h * 0.1), (x + w * (1.04 + k) + lean, y + h * 0.18)], c, thick)


def wall(name, base, fabric="brick", w=256, h=80):
    t = new(w, h, base, name)
    brick(t) if fabric == "brick" else plaster(t, "#8a4a38")
    t.name, t.base, t.fabric = name, base, fabric
    return t


def finish(t, name, under):
    """Years of weather: the joints of the wall come through, corners flake, the bottom is filthy. Where there is no paint, nothing: that is the house."""
    bare = (t.a[..., :3] == under.a[..., :3]).all(2)
    k = under.a[..., :3].mean(2)
    k = k / k.mean()
    t.a[..., :3] *= (1 + (k - 1) * 0.55)[..., None]
    gone = (cloud(t.r, t.h, t.w, 4) > 0.85) & (cloud(t.r, t.h, t.w, 16) > 0.45)
    t.noise(5)
    foot(t, 14, 0.45)
    t.a[..., 3] = np.where(bare | gone, 0, 255)
    out(t, name)


def pigeon(t, x, y, s, body="#7a86a8", facing=1):
    f = facing
    e = lambda dx, dy, rx, ry, a=0.0: ellipse(
        t, x + f * dx * s, y + dy * s, rx * s, ry * s, a * f
    )
    for k in (-3, 1):
        curve(t, [(x + k * s, y + 9 * s), (x + k * s, y + 15 * s)], "#e86a5a", s * 0.9)
        curve(
            t,
            [(x + (k - 1.6) * s, y + 15 * s), (x + (k + 2.4) * s, y + 15 * s)],
            "#e86a5a",
            s * 0.8,
        )
    shape(
        t,
        poly(
            t,
            [
                (x - f * 9 * s, y - 2 * s),
                (x - f * 24 * s, y + 5 * s),
                (x - f * 22 * s, y + 9 * s),
                (x - f * 8 * s, y + 6 * s),
            ],
        ),
        "#4a5478",
    )
    shape(t, e(0, 0, 13, 9.5, 0.25), body)
    shape(t, e(-3, 0, 10, 6, 0.35), "#98a4c4")
    [put(t, e(-6 - k * 3.4, 2.4 + k * 0.6, 1.3, 5, 0.9), "#3a4264") for k in range(3)]
    neck = e(10, -9, 5.2, 8, 0.3)
    shape(t, neck, "#3aa88a")
    put(t, neck & e(12, -6, 4, 4), "#b85ac8")
    shape(t, e(13, -17, 6, 5.6), body)
    put(t, neck & e(11, -12, 5, 4), "#3aa88a")
    shape(
        t,
        poly(
            t,
            [
                (x + f * 18 * s, y - 18.5 * s),
                (x + f * 25 * s, y - 15.5 * s),
                (x + f * 18 * s, y - 14 * s),
            ],
        ),
        "#f0c890",
        w=1,
    )
    shape(t, e(14.6, -18, 2.4, 2.4), "#ffb03a", w=1)
    put(t, e(15, -18, 1.1, 1.1), INK)


def crown(t, x, y, s, c="#ffd83a"):
    shape(
        t,
        poly(
            t,
            [
                (x - 7 * s, y),
                (x - 8 * s, y - 8 * s),
                (x - 3.5 * s, y - 4 * s),
                (x, y - 10 * s),
                (x + 3.5 * s, y - 4 * s),
                (x + 8 * s, y - 8 * s),
                (x + 7 * s, y),
            ],
        ),
        c,
    )


def rat(t, x, y, s, c="#8a8490"):
    e = lambda dx, dy, rx, ry, a=0.0: ellipse(
        t, x + dx * s, y + dy * s, rx * s, ry * s, a
    )
    curve(
        t,
        [
            (x - 12 * s, y + 5 * s),
            (x - 26 * s, y + 10 * s),
            (x - 24 * s, y - 10 * s),
            (x - 36 * s, y - 4 * s),
        ],
        INK,
        s * 3.4,
    )
    curve(
        t,
        [
            (x - 12 * s, y + 5 * s),
            (x - 26 * s, y + 10 * s),
            (x - 24 * s, y - 10 * s),
            (x - 36 * s, y - 4 * s),
        ],
        "#e89aa0",
        s * 1.8,
    )
    shape(t, e(-3, 0, 14, 9, -0.12), c)
    shape(t, e(12, -4, 9, 6, 0.25), c)
    shape(t, e(7, -11, 4, 4), "#e89aa0")
    put(t, e(-5, 4, 9, 4), "#b4aeb8")
    shape(t, e(20.5, -1.4, 1.8, 1.6), "#e8607a", w=1)
    shape(t, e(13.5, -6, 1.9, 1.9), "#ffffff", w=1)
    put(t, e(14.2, -6, 0.9, 0.9), INK)
    for k in (-1, 0, 1):
        curve(t, [(x + 18 * s, y), (x + 25 * s, y + k * 3 * s)], INK, 1)
    for dx in (-9, 6):
        shape(t, e(dx, 9, 4, 1.8), "#e89aa0", w=1)


def slice_(t, x, y, s):
    shape(
        t,
        poly(t, [(x, y - 7 * s), (x + 26 * s, y - 9 * s), (x + 26 * s, y + 9 * s)]),
        "#ffc83a",
    )
    shape(
        t,
        poly(
            t,
            [
                (x + 25 * s, y - 10 * s),
                (x + 29 * s, y - 10 * s),
                (x + 29 * s, y + 10 * s),
                (x + 25 * s, y + 10 * s),
            ],
        ),
        "#c87a3a",
    )
    [
        put(t, ellipse(t, x + a * s, y + b * s, 2.6 * s, 2.6 * s), "#d8302a")
        for a, b in ((12, -5), (20, 0), (19, -6), (22, 5.5))
    ]
    for a in (9, 16):
        t.rect(
            int(x + a * s), int(y - 1 * s), max(2, int(s * 1.5)), int(8 * s), "#ffc83a"
        )


def rooster(t, x, y, s):
    e = lambda dx, dy, rx, ry, a=0.0: ellipse(
        t, x + dx * s, y + dy * s, rx * s, ry * s, a
    )
    for k, c in enumerate(("#1c3a8a", "#2a8a9a", "#f0e8d8", "#e8a83a", "#d8302a")):
        curve(
            t,
            [
                (x - 8 * s, y + 1 * s),
                (x - (16 + k * 2) * s, y - (22 - k * 2) * s),
                (x - (28 + k) * s, y - (12 - k * 5) * s),
                (x - (25 + k) * s, y + (k * 2 - 1) * s),
            ],
            INK,
            s * 5,
        )
        curve(
            t,
            [
                (x - 8 * s, y + 1 * s),
                (x - (16 + k * 2) * s, y - (22 - k * 2) * s),
                (x - (28 + k) * s, y - (12 - k * 5) * s),
                (x - (25 + k) * s, y + (k * 2 - 1) * s),
            ],
            c,
            s * 3,
        )
    for d in (-2, 3):
        curve(
            t,
            [
                (x + d * s, y + 8 * s),
                (x + d * s, y + 15 * s),
                (x + (d + 5) * s, y + 15.4 * s),
            ],
            "#e8a83a",
            s * 1.5,
        )
    shape(t, e(0, 1, 12, 9, -0.35), "#1c3a8a")
    shape(t, e(9, -9, 5, 9, 0.45), "#f0e8d8")
    shape(t, e(-2, 1, 7, 5, -0.2), "#d8302a")
    shape(t, e(14, -18, 5, 4.6), "#f0e8d8")
    [
        shape(t, e(11 + k * 3, -24 + abs(k - 1) * 1.2, 2.2, 3), "#d8302a", w=1)
        for k in range(3)
    ]
    shape(
        t,
        poly(
            t,
            [
                (x + 18 * s, y - 20 * s),
                (x + 25 * s, y - 17 * s),
                (x + 18 * s, y - 15.6 * s),
            ],
        ),
        "#e8a83a",
        w=1,
    )
    shape(t, e(18, -12.6, 1.8, 2.8), "#d8302a", w=1)
    put(t, e(15.4, -19, 1.2, 1.2), INK)


def face(t, x, y, s):
    """Somebody looking up the street, in cut paper."""
    P = lambda *q: poly(t, [(x + a * s, y + b * s) for a, b in q])
    shape(t, ellipse(t, x - 5 * s, y - 3 * s, 19 * s, 21 * s), "#e83a6a")
    shape(t, ellipse(t, x - 16 * s, y + 6 * s, 11 * s, 14 * s), "#b8285a")
    shape(t, P((-6, 14), (8, 13), (12, 30), (-14, 30)), "#e8a878")
    shape(
        t,
        P(
            (-9, -14),
            (6, -17),
            (12, -6),
            (17.5, 3),
            (12.6, 5),
            (13, 10),
            (9, 16),
            (-2, 17),
            (-9, 8),
        ),
        "#f8c898",
    )
    put(t, P((-9, -14), (-2, -15), (-3, 17), (-9, 8)), "#e09a70")
    put(t, P((10, 8), (14.5, 8.4), (10, 11.4)), "#d8304a")
    curve(
        t,
        [(x + 3 * s, y - 8 * s), (x + 7 * s, y - 11 * s), (x + 11 * s, y - 7 * s)],
        INK,
        s * 1.4,
    )
    shape(t, P((3, -4), (8, -6), (11, -3), (7, -1.6)), "#ffffff", w=1)
    put(t, ellipse(t, x + 8 * s, y - 3.8 * s, 1.7 * s, 1.9 * s), "#1c6a9a")
    put(t, ellipse(t, x + 3 * s, y + 5 * s, 3 * s, 2 * s), "#f08a7a", 0.7)


def leaf(t, x, y, l, a, c):
    m = ellipse(t, x + np.cos(a) * l / 2, y + np.sin(a) * l / 2, l / 2, l * 0.2, a)
    shape(t, m, c, w=1)
    curve(t, [(x, y), (x + np.cos(a) * l * 0.9, y + np.sin(a) * l * 0.9)], INK, 1)


def murals_nyc():
    n = "mural_42"
    t = wall(n, "#8a4436")
    u = wall(n, "#8a4436")
    r = t.r  # the king of the ledge
    put(t, np.ones((80, 256), bool), "#f07a4a")
    [
        put(t, ellipse(t, 190, 84, 92 - k * 17, 74 - k * 14), c)
        for k, c in enumerate(("#f8a04a", "#ffc85a", "#ffe08a"))
    ]
    for k in range(11):
        x = k * 25 - 8
        h = int(r.integers(14, 40))
        t.rect(x, 80 - h, 22, h, "#5a2a5a")
        [
            t.rect(
                x + a, 80 - h + b, 3, 4, "#ffd87a" if r.random() < 0.4 else "#3a1c44"
            )
            for a in (4, 13)
            for b in range(4, h, 8)
        ]
    pigeon(t, 186, 42, 1.75)
    crown(t, 208, 6, 0.55)
    piece(t, "COO", 66, 34, 6, ("#ffffff", "#5ad8f0"), halo="#1c2a6a", deep="#1c2a6a")
    tag(t, 22, 63, 60, 9, "#ffffff")
    finish(t, n, u)
    n = "mural_43"
    t = wall(n, "#9a5040")
    u = wall(n, "#9a5040")  # a proper burner
    b = cloud(t.r, 80, 256, 12)
    put(t, b > -0.55, "#2a9ab8")
    put(t, b > 0.05, "#5ad0c8")
    put(t, b > 0.6, "#c8f0d8")
    [
        put(
            t,
            ellipse(t, int(t.r.integers(0, 256)), int(t.r.integers(0, 80)), q, q),
            "#ffffff",
            0.8,
        )
        for q in (2, 3, 1.6, 4, 2, 1.4, 3)
    ]
    piece(
        t,
        "BKLYN",
        126,
        40,
        7,
        ("#ffe83a", "#ff3a7a"),
        halo="#f0f0f0",
        deep="#4a1c6a",
        fat=4.4,
    )
    [
        poly_star(t, x, y, q, "#ffffff")
        for x, y, q in ((28, 16, 7), (228, 60, 8), (236, 18, 5))
    ]
    tag(t, 196, 66, 48, 8, INK)
    finish(t, n, u)
    n = "mural_44"
    t = wall(n, "#7a4a3c")
    u = wall(n, "#7a4a3c")  # dinner
    put(t, ellipse(t, 128, 44, 122, 40) | (cloud(t.r, 80, 256, 6) > 0.5), "#2c6a4a")
    put(t, ellipse(t, 118, 46, 104, 32), "#3a8a5a")
    rat(t, 96, 46, 1.7)
    slice_(t, 142, 44, 1.75)
    piece(t, "MINE", 214, 22, 3, ("#ffffff", "#ffd0e0"), fat=1.8, deep="#1c3a2a")
    tag(t, 14, 12, 44, 10, "#ffd83a")
    finish(t, n, u)


def poly_star(t, x, y, q, c):
    put(
        t,
        poly(
            t,
            [
                (
                    x + np.cos(a) * (q if i % 2 == 0 else q * 0.28),
                    y + np.sin(a) * (q if i % 2 == 0 else q * 0.28),
                )
                for i, a in enumerate(np.arange(8) * np.pi / 4)
            ],
        ),
        c,
    )


def murals_paris():
    n = "mural_39"
    t = wall(n, "#d0c4a8", "plaster")
    u = wall(n, "#d0c4a8", "plaster")
    r = t.r  # paste-ups, layer on layer
    says = [
        ("NON", "#f0e8d8", "#c8282c"),
        ("GREVE", "#e8c83a", INK),
        ("BAL", "#38a8b8", "#f8f0e0"),
        ("RIEN", "#f0e8d8", INK),
        ("VELO", "#e85a7a", "#f8f0e0"),
        ("NON", "#c8282c", "#f8f0e0"),
        ("LUNDI", "#f0e8d8", "#1c3a8a"),
        ("ICI", "#5a8a4a", "#f8f0e0"),
    ]
    for k in range(17):
        w, c, i = says[int(r.integers(8))] if k < 9 else says[k % 8]
        x, y, a, b = (
            k * 27 % 232 + int(r.integers(-6, 6)),
            int(r.integers(4, 26)),
            int(r.integers(30, 42)),
            int(r.integers(36, 50)),
        )
        t.rect(x + 2, y + 2, a, b, "#000000", mix=0.4)
        t.rect(x, y, a, b, c)
        q = t.a[max(0, y) : y + b, max(0, x) : x + a]
        q[..., :3] *= 1 + 0.07 * cloud(r, q.shape[0], q.shape[1], 4)[..., None]
        t.text(w, x + a // 2, y + 5, i, 1 if len(w) > 3 else 2, center=True)
        [
            t.rect(x + 4, y + z, int(r.integers(a // 2, a - 6)), 2, i, mix=0.6)
            for z in range(24, b - 5, 5)
        ]
        if r.random() < 0.6:
            d = poly(
                t,
                [
                    (x + a, y + b),
                    (x + a - r.integers(8, 20), y + b),
                    (x + a, y + b - r.integers(10, 26)),
                ],
            )
            t.a[d, :3] = u.a[d, :3]  # a corner gone
    tag(t, 60, 20, 70, 24, INK, 2.4)
    tag(t, 160, 30, 60, 20, "#d8284a", 2.4)
    finish(t, n, u)
    n = "mural_40"
    t = wall(n, "#c8b898", "plaster")
    u = wall(n, "#c8b898", "plaster")  # the neighbour's rooster
    put(t, np.ones((80, 256), bool), "#f0b8a0")
    [
        put(t, ellipse(t, 176, 40, 66 - k * 14, 66 - k * 14), c)
        for k, c in enumerate(("#f8d8b0", "#f07a6a", "#f8d8b0"))
    ]
    [
        leaf(
            t,
            90 + k * 13,
            82,
            24 + k * 5 % 11,
            -1.57 + (k % 3 - 1) * 0.5,
            ["#2a7a6a", "#1c5a5a", "#5aa86a"][k % 3],
        )
        for k in range(13)
    ]
    rooster(t, 180, 46, 1.55)
    piece(t, "COCO", 54, 34, 5, ("#fff4d8", "#ffd83a"), deep="#1c3a8a")
    finish(t, n, u)
    n = "mural_41"
    t = wall(n, "#c4b8a0", "plaster")
    u = wall(n, "#c4b8a0", "plaster")  # seven in the morning, Line 13
    put(t, np.ones((80, 256), bool), "#1c4a6a")
    [
        put(
            t,
            poly(
                t,
                [
                    (70, 40),
                    (70 + 260 * np.cos(a), 40 + 260 * np.sin(a)),
                    (70 + 260 * np.cos(a + 0.13), 40 + 260 * np.sin(a + 0.13)),
                ],
            ),
            "#2a6a8a",
        )
        for a in np.arange(0, 6.2, 0.26)
    ]
    [
        leaf(
            t,
            104 + k * 17,
            84 - k % 2 * 6,
            30,
            -1.2 - k % 3 * 0.4,
            ["#f0a83a", "#e85a5a", "#f8d8a0"][k % 3],
        )
        for k in range(10)
    ]
    face(t, 66, 42, 1.75)
    piece(t, "REVE", 184, 32, 6, ("#fff4e0", "#f8b0c0"), deep="#0c2a44")
    finish(t, n, u)


def shutters():
    """Closed. 4.9 x 2.4 m of corrugated steel, which nobody can leave alone."""
    art = [
        lambda t: piece(t, "NOPE", 78, 34, 5, ("#ffd83a", "#ff5a3a"), halo="#f0f0f0"),
        lambda t: (
            piece(t, "ZZZ", 60, 30, 6, ("#c8f0ff", "#5a8af0"), deep="#1c2a5a"),
            tag(t, 92, 52, 50, 12, "#ff4a8a", 2),
        ),
        lambda t: (
            tag(t, 10, 12, 60, 22, "#f0f0f0", 3),
            tag(t, 74, 28, 66, 22, "#ff4a8a", 3),
            tag(t, 24, 50, 50, 14, "#38d8d8", 2.4),
        ),
        lambda t: (
            put(t, ellipse(t, 80, 40, 44, 28), "#3a2a6a"),
            pigeon(t, 74, 40, 1.35, "#e87aa8"),
        ),
    ]
    for i, f in enumerate(art):
        n = "shutter_%d" % i
        t = new(156, 76, ["#8a8e94", "#6a7a8a", "#94887a", "#7a8478"][i], n)
        mul(t, 1 + 0.08 * cloud(t.r, 76, 156, 8))
        f(t)
        y = np.arange(76)[:, None]
        mul(
            t,
            np.where(
                y % 5 == 0,
                0.62,
                np.where(y % 5 == 1, 1.16, np.where(y % 5 == 4, 0.86, 1.0)),
            ),
        )
        [
            run(
                t,
                int(t.r.integers(0, 156)),
                int(t.r.integers(0, 40)),
                int(t.r.integers(10, 34)),
                0.5,
                "#7a4426",
            )
            for _ in range(9)
        ]
        t.rect(0, 70, 156, 6, "#3a3a40")
        t.rect(70, 66, 16, 4, "#c8a83a")
        t.rect(0, 0, 156, 3, "#3a3a40")
        foot(t, 16, 0.4)
        keep(t, n)


def tags():
    """Loose paint for any wall: 3 x 1.5 m, nothing behind it."""
    cols = [
        "#f4f0ec",
        "#17131f",
        "#ff3a7a",
        "#38c8e8",
        "#ffd83a",
        "#58c85a",
        "#17131f",
        "#f4f0ec",
    ]
    for i, c in enumerate(cols):
        n = "tag_%d" % i
        t = new(48, 24, c, n, 0)
        blank = t.a.copy()
        t.a[..., :3] = -1
        if i in (2, 5):
            piece(
                t,
                ["OMO", "YUP"][i == 5],
                23,
                11,
                2,
                (c, "#f4f0ec"),
                fat=1.1,
                deep=INK,
                lean=0.1,
            )
        else:
            tag(t, 4, 7, 34, 10, c, 1.2)
        on = t.a[..., 0] >= 0
        t.a[~on] = blank[~on]
        t.a[on, 3] = 255
        [run(t, int(t.r.integers(4, 44)), 12, 8, 0.2) for _ in range(2)]
        keep(t, n, False)
    for i, (w, a, b, d) in enumerate(
        (
            ("ROAM", "#f4f0ec", "#b8c8d8", "#17131f"),
            ("SOAP", "#ff8ac4", "#ffd83a", "#3a1c5a"),
            ("HEFT", "#5ae0c8", "#2a6af0", "#17131f"),
        )
    ):  # rooftop size: 9 x 3.5 m
        n = "throw_%d" % i
        t = new(144, 56, a, n, 0)
        blank = t.a.copy()
        t.a[..., :3] = -1
        piece(t, w, 68, 27, 5, (a, b), deep=d, fat=3)
        on = t.a[..., 0] >= 0
        t.a[~on] = blank[~on]
        t.a[on, 3] = 255
        keep(t, n, False)


# ---------------------------------------------------------------- billboards, 12 x 6 m
def board(name, bg, paint):
    t = new(256, 128, bg, name, GLOW + 60)
    mul_ = t.a[..., :3]
    paint(t)
    seams = np.zeros((128, 256), bool)
    seams[:, ::64] = True
    seams[::64] = True
    mul_[seams] *= 0.86
    t.a[..., :3] *= (
        1 - 0.06 * (cloud(t.r, 128, 256, 18) > 0.1) * cloud(t.r, 128, 256, 18)
    )[..., None]
    t.rect(0, 0, 256, 3, "#3a3640", 255)
    t.rect(0, 125, 256, 3, "#3a3640", 255)
    t.rect(0, 0, 3, 128, "#3a3640", 255)
    t.rect(253, 0, 3, 128, "#3a3640", 255)
    t.noise(3)
    out(t, name)


def boards_paris():
    def parfum(t):
        t.a[..., :3] *= np.linspace(1.25, 0.6, 256)[None, :, None]
        put(t, ellipse(t, 190, 70, 62, 62), "#f0a8b8", 0.35)
        shape(
            t,
            poly(t, [(160, 48), (220, 48), (228, 112), (152, 112)]),
            "#f8d8a8",
            "#5a2a3a",
        )
        put(t, poly(t, [(158, 74), (222, 74), (227, 110), (154, 110)]), "#e8a03a")
        put(t, poly(t, [(164, 52), (172, 52), (168, 108), (160, 108)]), "#ffffff", 0.7)
        shape(
            t,
            poly(t, [(180, 36), (200, 36), (200, 47), (180, 47)]),
            "#c8a040",
            "#5a2a3a",
        )
        shape(t, ellipse(t, 190, 28, 13, 10), "#e8c860", "#5a2a3a")
        t.rect(172, 82, 37, 16, "#fff4e0")
        say(t, "13", 190, 84, "#5a2a3a")
        [
            put(t, ellipse(t, 214 + a, 22 + b, q, q), "#ffffff", 0.5)
            for a, b, q in ((0, 0, 3), (9, -6, 4), (18, 4, 5), (28, -4, 6))
        ]
        t.text("PARFUM", 72, 38, "#fff4e8", 3, GLOW, True)
        say(t, "EAU DE METRO", 74, 76, "#ffd8c8", 2, GLOW)
        t.rect(20, 68, 104, 1, "#ffd8c8", GLOW)

    board("ad_24", "#8a2a4a", parfum)

    def vacances(t):
        t.rect(0, 0, 256, 76, "#6ac8e8")
        t.rect(0, 60, 256, 26, "#2a8ab8")
        [
            t.rect(
                int(t.r.integers(0, 240)), int(t.r.integers(62, 84)), 12, 1, "#c8f0f8"
            )
            for _ in range(26)
        ]
        t.rect(0, 86, 256, 42, "#f8d890")
        put(t, ellipse(t, 214, 26, 15, 15), "#fff4b0")
        curve(t, [(182, 34), (190, 106)], "#f4ecd8", 4)
        for k in range(6):
            a = np.pi + k * np.pi / 6 - 0.16
            b = a + np.pi / 6
            shape(
                t,
                poly(
                    t,
                    [
                        (181, 40),
                        (181 + 58 * np.cos(a), 46 + 34 * np.sin(a)),
                        (181 + 58 * np.cos(b), 46 + 34 * np.sin(b)),
                    ],
                ),
                ["#e8302a", "#fff4e0"][k % 2],
                None,
            )
        shape(
            t,
            poly(t, [(140, 100), (176, 100), (168, 106), (134, 106)]),
            "#2a5ac8",
            "#1c2a4a",
            1,
        )
        shape(
            t,
            poly(t, [(168, 106), (190, 84), (194, 86), (176, 106)]),
            "#2a5ac8",
            "#1c2a4a",
            1,
        )
        [t.rect(x, 104, 2, 12, "#6a4a2a") for x in (140, 172)]
        t.text("AOUT", 72, 14, "#ffffff", 4, GLOW, True)
        t.rect(14, 94, 118, 22, "#e8302a")
        t.text("CLOSED", 73, 98, "#ffffff", 2, GLOW, True)

    board("ad_25", "#6ac8e8", vacances)


def boards_nyc():
    def broker(t):
        t.a[..., :3] *= np.linspace(1.2, 0.75, 128)[:, None, None]
        [
            put(t, ellipse(t, 46, 64, q, q), c, 0.5)
            for q, c in ((58, "#ffe86a"), (44, "#ffd03a"))
        ]
        shape(t, ellipse(t, 46, 74, 23, 26), "#2a3a5a")
        shape(
            t,
            poly(t, [(36, 50), (56, 50), (51, 90), (46, 96), (41, 90)]),
            "#f4f0e8",
            None,
        )
        put(t, poly(t, [(44, 54), (49, 54), (51, 84), (46, 92), (42, 84)]), "#c8302a")
        shape(t, ellipse(t, 46, 34, 14, 17), "#e8b088")
        put(t, ellipse(t, 46, 24, 15, 9), "#3a2418")
        put(t, poly(t, [(36, 40), (56, 40), (50, 47), (42, 47)]), "#ffffff")
        [t.rect(x, 31, 4, 3, INK) for x in (38, 50)]
        t.rect(2, 100, 252, 26, "#c8302a")
        t.text("BROKER", 164, 18, INK, 4, None, True)
        t.text("BROKER", 162, 16, "#ffffff", 4, GLOW, True)
        say(t, "FEE FOR THE FEE", 164, 64, INK)
        t.text("ALSO A FEE", 128, 106, "#ffffff", 2, GLOW, True)
        t.rect(80, 84, 170, 2, INK)

    board("ad_26", "#e8a01c", broker)

    def shoebox(t):
        t.a[..., :3] *= np.linspace(1.3, 0.7, 128)[:, None, None]
        shape(t, poly(t, [(24, 54), (112, 44), (118, 108), (28, 114)]), "#c89a62")
        shape(t, poly(t, [(112, 44), (138, 56), (140, 104), (118, 108)]), "#96683a")
        shape(
            t,
            poly(t, [(16, 40), (112, 28), (144, 44), (140, 58), (112, 46), (20, 58)]),
            "#e8b878",
        )
        for x, y in ((38, 66), (84, 61)):
            shape(
                t,
                poly(t, [(x, y), (x + 17, y - 2), (x + 18, y + 17), (x + 1, y + 19)]),
                "#ffe89a",
                w=1,
            )
            t.rect(x + 8, y - 1, 1, 19, INK)
            t.rect(x, y + 8, 18, 1, INK)
        shape(t, poly(t, [(60, 82), (76, 80), (77, 110), (61, 111)]), "#c8302a", w=1)
        put(t, ellipse(t, 73, 97, 1.5, 1.5), "#ffd83a")
        t.text("STUDIO", 200, 18, "#ffffff", 2, GLOW, True)
        t.text("$6900", 200, 44, "#ffe83a", 3, GLOW, True)
        t.text("COZY", 200, 78, "#ffffff", 2, GLOW, True)
        t.rect(146, 98, 106, 20, "#ff5a8a")
        say(t, "NO SHOES", 200, 101, "#ffffff", 2, GLOW)

    board("ad_27", "#1c4a8a", shoebox)


# ---------------------------------------------------------------- what goes behind the main figure
def flat(t, c):
    put(t, np.ones((t.h, t.w), bool), c)


def sun(*c, x=0.7, y=0.75):
    def f(t):
        flat(t, c[0])
        for k, q in enumerate(c[1:]):
            r = min(t.h * 1.05, t.w * 0.46) * (1 - k * 0.24)
            put(t, ellipse(t, t.w * x, t.h * y, r, r), q)

    return f


def rays(a, b, x=0.3, y=0.5, n=24):
    def f(t):
        flat(t, a)
        for k in np.arange(0, 6.28, 6.2832 / n):
            u, v = t.w * x, t.h * y
            put(t, poly(t, [(u, v), (u + 400 * np.cos(k), v + 400 * np.sin(k)), (u + 400 * np.cos(k + 3.14 / n), v + 400 * np.sin(k + 3.14 / n))]), b)

    return f


def hills(sky, *c):
    def f(t):
        flat(t, sky)
        x = np.arange(t.w)
        y = np.arange(t.h)[:, None]
        for k, q in enumerate(c):
            top = t.h * (0.45 + 0.18 * k) - t.h * 0.12 * np.sin(x / (17 + k * 6) + k * 2.1)
            put(t, y > top, q)
            put(t, (y > top) & (y < top + 2), "#ffffff", 0.35)

    return f


def leaves(bg, *c):
    def f(t):
        flat(t, bg)
        for k in range(t.w // 9):
            leaf(t, k * 9 + 4, t.h + 4, t.h * t.r.uniform(0.35, 0.75), -1.57 + t.r.uniform(-0.6, 0.6), c[k % len(c)])

    return f


def waves(sky, *c):
    def f(t):
        flat(t, sky)
        for k in range(t.h * 6 // 100 + 2):
            y = t.h * 0.40 + k * 10
            for x in range(-10 + k % 2 * 11, t.w + 20, 22):
                shape(t, ellipse(t, x, y + 8, 12, 11), c[k % len(c)], INK, 1)
                put(t, ellipse(t, x, y + 9, 7, 6), "#ffffff", 0.35)

    return f


def skyline(sky, c, lamp="#ffe07a"):
    def f(t):
        t.a[..., :3] = rgb(sky) * np.linspace(0.7, 1.25, t.h)[:, None, None]
        for k in range(t.w // 20 + 1):
            h = int(t.r.integers(t.h // 5, t.h * 3 // 5))
            t.rect(k * 20 - 4, t.h - h, 18, h, c)
            for b in range(4, h, 7):
                for a in (2, 8, 13):
                    if t.r.random() < 0.45:
                        t.rect(k * 20 - 4 + a, t.h - h + b, 2, 3, lamp)

    return f


def cloudy(*c):
    """A burner's background: the wall still shows between the clouds."""

    def f(t):
        b = cloud(t.r, t.h, t.w, 12)
        for q, k in zip(c, (-0.55, 0.05, 0.6)):
            put(t, b > k, q)
        for _ in range(9):
            q = t.r.uniform(1.4, 4)
            put(t, ellipse(t, t.r.integers(0, t.w), t.r.integers(0, t.h), q, q), "#ffffff", 0.8)

    return f


def glass(*c, size=18):
    return lambda t: C.facets(t, np.ones((t.h, t.w), bool), c, size)


def stripes(a, b, w=18):
    def f(t):
        flat(t, a)
        y, x = np.mgrid[0 : t.h, 0 : t.w]
        put(t, (x + y) // w % 2 == 0, b)

    return f


def bare(t):
    pass


def chalk(t):
    """A pale line around whatever has been drawn on a bare wall, so that it shows on dark ones too."""
    on = (t.a[..., :3] != wall(t.name, t.base, t.fabric, t.w, t.h).a[..., :3]).any(2)
    near = on.copy()
    for _ in range(4):
        near |= np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
    put(t, near & ~on, "#f0e8dc")


# ---------------------------------------------------------------- a wall and what is on it
def scene(name, base, fabric, back, *draw, w=256, h=80, ink=False):
    t = wall(name, base, fabric, w, h)
    u = wall(name, base, fabric, w, h)
    back(t)
    Pen.ink = ink
    for d in draw:
        d(t)
    Pen.ink = False
    finish(t, name, u)


def W(word, x, y, s, a, b, **k):
    return lambda t: piece(t, word, x, y, s, (a, b), **k)


def T(x, y, w, h, c, thick=1.8):
    return lambda t: tag(t, x, y, w, h, c, thick)


def D(what, *a, **k):
    return lambda t: what(t, *a, **k)


def stars(c, *at):
    return lambda t: [poly_star(t, x, y, q, c) for x, y, q in at]


BRICK, PALE = "#8a4a3a", "#cfc4ac"


def murals():
    S = scene
    S("mural_0", PALE, "plaster", hills("#f8c85a", "#e8784a", "#2a9a9a", "#1c6a7a"), D(C.armadillo, 180, 42, 2.1), W("DILLO", 66, 28, 4, "#fff4e0", "#ffd0b0", deep="#5a2a1c"), T(20, 62, 50, 8, "#fff4e0"))
    S("mural_1", BRICK, "brick", cloudy("#e8562a", "#f4a03a", "#ffe08a"), W("HOLA", 126, 38, 7, "#3ad8c8", "#2a6ad0", halo="#fff4e0", fat=3.8), stars("#ffffff", (26, 16, 7), (232, 60, 8)))
    S("mural_2", BRICK, "brick", sun("#8a5aa0", "#d86a7a", "#f8925a", "#ffd07a", y=0.95, x=0.5), D(C.bridge, 128, 64, 1.1, c="#c8a890"), *[D(C.bat, x, y, s, c="#1c1030") for x, y, s in ((36, 20, 0.8), (66, 40, 0.6), (92, 14, 0.9), (128, 26, 1.2), (166, 12, 0.7), (190, 36, 0.9), (222, 18, 1.0), (240, 44, 0.5), (22, 48, 0.5))])
    S("mural_3", PALE, "plaster", sun("#e85a4a", "#f0804a", "#f8b05a", "#ffe08a", x=0.3), D(C.sunface, 76, 38, 1.2), *[D(C.saguaro, x, y, s) for x, y, s in ((150, 44, 1.3), (196, 50, 1.0), (232, 46, 1.2), (18, 56, 0.9))])
    S("mural_4", BRICK, "brick", cloudy("#5a2a8a", "#e8508a", "#ffb0a0"), W("52O", 104, 38, 7.4, "#ffe83a", "#ff7a2a", halo="#1c1440", fat=4), D(C.saguaro, 218, 46, 1.2, c="#5ae0a0"), T(18, 64, 44, 8, "#ffffff"))
    S("mural_5", PALE, "plaster", rays("#38a8a8", "#5ac8c0", x=0.65), D(C.javelina, 170, 40, 2.0), *[D(C.flower, x, y, 1.1, c="#ff8ac0") for x, y in ((226, 66), (240, 52), (116, 68))], W("SNRT", 60, 30, 4, "#fff4e0", "#ffd83a", deep="#5a2a3a"))
    S("mural_6", PALE, "plaster", leaves("#f8c0a0", "#2a7a5a", "#3aa86a", "#1c5a5a"), D(C.parrot, 150, 36, 1.5), D(C.parrot, 206, 40, 1.4, -1), W("SKRAA", 66, 26, 3, "#e8302a", "#8a1c3a", fat=2, halo="#fff4e0"))
    S("mural_7", BRICK, "brick", sun("#4a6aa8", "#6a8ac8", "#98b0e0", y=1.0, x=0.5), D(C.bridge, 70, 58, 1.5, c="#c8442c"), D(C.fog, 176, 34, 1.7), D(C.fog, 40, 66, 0.9), W("NAP", 112, 18, 3, "#ffffff", "#c8d8ff", fat=1.8))
    S("mural_8", BRICK, "brick", rays("#f8b0c8", "#ffe0d0", x=0.72), D(C.heart, 184, 42, 1.75), W("LOVE", 66, 38, 6, "#ff5a8a", "#7a3ac8", halo="#ffffff"))
    S("mural_9", BRICK, "brick", hills("#a8d8f0", "#e8f0f8", "#c8d8ec", "#98b0d0"), D(C.beaver, 70, 40, 1.7), D(C.bagel, 146, 40, 2.0), D(C.bagel, 214, 52, 1.5), T(178, 14, 50, 9, INK))
    S("mural_10", BRICK, "brick", cloudy("#1c5ab0", "#38a8e0", "#e0f4ff"), W("ALLO", 124, 38, 7, "#ff5a5a", "#c81c4a", halo="#ffffff", fat=3.8), T(188, 66, 44, 7, "#ffffff"))
    S("mural_11", PALE, "plaster", glass("#e8a83a", "#c8502a", "#8a2a3a", "#f0d080", "#5a6a3a"), D(C.squirrel, 176, 40, 1.9), D(C.squirrel, 66, 42, 1.7, -1, c="#4a4a5a"))
    S("mural_12", BRICK, "brick", waves("#f0d8b8", "#2a7a9a", "#38a0b0", "#1c5a7a"), *[D(C.salmon, x, y, s, 1) for x, y, s in ((60, 26, 1.7), (142, 48, 1.9), (218, 24, 1.4))])
    S("mural_13", PALE, "plaster", rays("#3a5a7a", "#4a7090", x=0.8, y=0.1), D(C.umbrella, 210, 44, 1.5, cols=("#ffd83a", "#e8743a")), W("RAIN", 92, 36, 6, "#a8f0ff", "#3a8af0", deep="#1c2a4a", halo="#e8f4ff"), *[D(curve, [(x, y), (x - 3, y + 7)], "#a8d8f0", 1.6) for x, y in ((14, 12), (50, 66), (96, 8), (140, 68), (172, 20), (246, 22), (240, 62))])
    S("mural_14", BRICK, "brick", sun("#1c4a5a", "#2a7a7a", "#48a898", x=0.5, y=0.5), D(C.octopus, 130, 38, 2.0), T(16, 20, 44, 14, "#ffd83a", 2.2), T(196, 40, 44, 14, "#ff8ac0", 2.2))
    S("mural_15", PALE, "plaster", skyline("#7a3a8a", "#2a1c4a"), D(C.kaiju, 176, 42, 1.6), W("RAWR", 62, 26, 4, "#a8ff48", "#38c88a", deep="#1c1440"))
    S("mural_16", BRICK, "brick", cloudy("#2a1a6a", "#e83a9a", "#38d8f0"), W("NEO", 128, 38, 7.6, "#ffffff", "#38e8ff", halo="#ff3a7a", deep="#1c1040", fat=4), stars("#ffe83a", (30, 18, 8), (230, 58, 8), (214, 14, 5)))
    S("mural_17", PALE, "plaster", rays("#e8403a", "#f8685a", x=0.5), *[D(C.lucky, 40 + k * 44, 42, 1.25, c) for k, c in enumerate((1, 1, 1, 1, 1))])
    S("mural_18", PALE, "plaster", glass("#2a7ab8", "#e8b83a", "#c8502a", "#3aa890", "#f0e0c0", "#8a3a6a"), D(C.dragon, 134, 42, 1.7, c="#3aa870", belly="#ffe08a", wing="#e8502a"))
    S("mural_19", BRICK, "brick", cloudy("#2a9ab0", "#58c8c8", "#d8f4e8"), D(C.sunface, 194, 40, 1.35), W("SOL", 84, 38, 7.4, "#ffe83a", "#f0702a", halo="#ffffff", fat=4))
    S("mural_20", PALE, "plaster", stripes("#f0d8b0", "#e8b890"), *[D(C.pigeonish, x, 44, 1.2, f, c) for x, f, c in ((40, 1, "#e85a4a"), (100, 1, "#38a8b8"), (160, -1, "#f0b03a"), (218, -1, "#7a5ac8"))])
    S("mural_21", BRICK, "brick", skyline("#5a6a9a", "#2a2c48"), D(C.fox, 176, 42, 1.7), W("OI OI", 70, 26, 4.4, "#ffffff", "#ffc8a0"), T(24, 60, 56, 9, "#ff7a3a"))
    S("mural_22", BRICK, "brick", cloudy("#2c2c3c", "#5a5a78", "#a8ff48"), W("GRIME", 126, 38, 7.0, "#c8ff58", "#3ac84a", halo="#1c1c28", deep="#0c0c14", fat=2.8))
    S("mural_23", "#9a5a44", "brick", bare, D(pigeon, 60, 38, 1.6), D(pigeon, 196, 38, 1.6, "#7a86a8", -1), D(C.cup, 128, 46, 1.0), D(crown, 80, 8, 0.6), ink=True)
    S("mural_24", PALE, "plaster", sun("#c8402a", "#e8683a", "#f8a05a", x=0.7, y=0.55), D(C.cup, 180, 48, 1.5), W("ANCORA", 76, 30, 4, "#fff4e0", "#ffd8a0", fat=2, deep="#5a1c1c"), T(26, 58, 60, 9, "#fff4e0"))
    S("mural_25", BRICK, "brick", cloudy("#2a6a5a", "#48a880", "#e0f4d0"), W("CIAO", 126, 38, 7, "#ff6a5a", "#d82a5a", halo="#fff8e8", fat=3.6), stars("#ffffff", (28, 62, 7), (230, 16, 7)))
    S("mural_26", PALE, "plaster", stripes("#f8e0a8", "#f0c878", 26), D(C.scooter, 188, 40, 1.8), D(C.scooter, 76, 42, 1.6, c="#e85a4a"))
    S("mural_27", PALE, "plaster", leaves("#f8d8b0", "#1c7a5a", "#2aa87a", "#e83a6a", "#f0a02a"), D(C.hummingbird, 150, 38, 1.6), D(C.hummingbird, 66, 40, 1.3), D(C.flower, 216, 34, 2.0, c="#e8306a"))
    S("mural_28", BRICK, "brick", cloudy("#2a3a9a", "#e83a7a", "#ffc83a"), W("DALE", 128, 38, 7, "#ffe83a", "#ff6a2a", halo="#1c1c50", fat=3.6))
    S("mural_29", PALE, "plaster", glass("#2a6a8a", "#38a088", "#f0c040", "#e8603a", "#1c4a6a"), D(C.mountain, 186, 44, 1.6, c="#3a5a9a"), D(face, 70, 42, 1.6))
    S("mural_30", BRICK, "brick", rays("#f8b03a", "#f8cc6a", x=0.75), D(C.magpie, 176, 42, 2.0, -1), W("SWOOP", 66, 24, 3.4, "#ffffff", "#e8e8f8", deep=INK), T(26, 60, 50, 9, INK))
    S("mural_31", "#c8b8a0", "plaster", sun("#e8743a", "#f8a04a", "#ffd07a", x=0.68, y=0.6), D(C.bucket, 174, 40, 1.65), W("YEAH", 70, 34, 4.4, "#2a7a8a", "#1c4a6a", halo="#fff4e0", fat=2.4))
    S("mural_32", BRICK, "brick", cloudy("#7a3ac8", "#38c8b8", "#fff06a"), W("NAH", 128, 38, 7.6, "#ff5ac0", "#ff8a3a", halo="#1c1440", fat=4))
    S("mural_33", PALE, "plaster", rays("#1c7a9a", "#2a98b0", x=0.7), D(C.ondel, 176, 44, 1.35), D(C.ondel, 80, 46, 1.25, c="#f8f4ec", hair=("#ff5a9a", "#ffd83a", "#58d868")))
    S("mural_34", BRICK, "brick", cloudy("#c8302a", "#f0802a", "#ffe08a"), W("MACET", 126, 38, 6.6, "#ffffff", "#ffe83a", halo="#5a1c2a", fat=3.4))
    S("mural_35", PALE, "plaster", leaves("#f8b0a0", "#2a8a4a", "#58b83a", "#1c6a4a"), *[D(C.durian, x, 42, s) for x, s in ((60, 1.3), (134, 1.6), (206, 1.3))])
    S("mural_36", PALE, "plaster", waves("#38b8b0", "#1c7a8a", "#2a98a0", "#e85a8a"), D(C.axolotl, 172, 38, 1.8), D(C.axolotl, 70, 42, 1.3, c="#ffe07a"))
    S("mural_37", BRICK, "brick", rays("#5a1c6a", "#7a2a8a", x=0.5), D(C.skull, 128, 42, 1.65), *[D(C.flower, x, y, 1.6, c=c) for x, y, c in ((36, 24, "#ff8a2a"), (62, 58, "#ffd83a"), (196, 58, "#ffd83a"), (222, 24, "#ff8a2a"))])
    S("mural_38", BRICK, "brick", cloudy("#1a8a5a", "#f8f0d8", "#e83a5a"), W("VIVA", 128, 38, 7, "#ff4a9a", "#e8302a", halo="#fff4d8", deep="#1c4a3a", fat=3.6), stars("#ffe83a", (26, 18, 8), (232, 60, 8)))
    S("mural_45", BRICK, "brick", skyline("#4a7a6a", "#1c3a3a"), D(C.dragon, 172, 44, 1.6, c="#5ab84a", belly="#e8f0a0", wing="#8a3ac8"), W("SMOK", 60, 26, 4, "#ffe83a", "#ff8a2a"))
    S("mural_46", PALE, "plaster", waves("#f0c8a8", "#2a6a9a", "#3a8ab0", "#1c4a7a"), D(C.mermaid, 176, 40, 1.45), T(26, 16, 60, 14, "#1c4a7a", 2.4))
    S("mural_47", BRICK, "brick", cloudy("#3a2a5a", "#c8502a", "#f0c03a"), W("PRAGA", 126, 38, 6.8, "#f8f0e0", "#f0b03a", halo="#2a1c3a", fat=2.2))
    S("mural_48", PALE, "plaster", rays("#f8c03a", "#fcd878", x=0.5, y=1.2), *[D(C.sardine, x, y, 1.35, f, c) for x, y, f, c in ((52, 20, 1, "#8ab8d0"), (128, 20, 1, "#e88a7a"), (204, 20, 1, "#8ab8d0"), (90, 42, -1, "#98c8a8"), (166, 42, -1, "#8ab8d0"), (52, 63, 1, "#f0d08a"), (128, 63, 1, "#8ab8d0"), (204, 63, 1, "#e88a7a"))])
    S("mural_49", PALE, "plaster", sun("#1c3a6a", "#2a5a90", "#4a88b8", x=0.5, y=0.5), *[D(C.carnation, x, y, s) for x, y, s in ((50, 34, 1.2), (128, 30, 1.6), (206, 34, 1.2))])
    S("mural_50", BRICK, "brick", hills("#a8e0f0", "#f0a07a", "#e8603a", "#c83a3a"), D(C.tram, 196, 34, 1.3), W("SUBIR", 80, 34, 5, "#fff4e0", "#ffe07a", deep="#5a1c2a"))
    S("mural_51", BRICK, "brick", rays("#f0c020", "#f8d860", x=0.68), D(C.pickle, 176, 38, 1.7), W("DILLY", 70, 30, 4, "#1c1c22", "#3a3a48", line="#ffffff", deep="#c89a10"))
    S("mural_52", BRICK, "brick", sun("#2a4a6a", "#4a7a98", "#f0a05a", "#ffd890", x=0.5, y=0.7), D(C.bridge, 80, 40, 1.5), D(C.bridge, 200, 52, 1.1), T(100, 12, 40, 8, "#ffffff"))
    S("mural_53", BRICK, "brick", cloudy("#17171c", "#4a4a58", "#f0c020"), W("YINZ", 126, 38, 7, "#ffe83a", "#f0a010", halo="#ffffff", fat=3.8))
    S("mural_54", PALE, "plaster", leaves("#f0d890", "#1c7a4a", "#3aa85a", "#0c5a4a"), D(C.gorilla, 176, 42, 1.6), T(26, 20, 60, 14, "#1c5a4a", 2.4))
    S("mural_55", "#b87a5a", "plaster", lambda t: C.imigongo(t, ("#8a2a1c", "#f0e4cc", "#2a1c1c", "#f0e4cc")))
    S("mural_56", PALE, "plaster", hills("#58b8e8", "#f0c83a", "#3aa85a", "#1c7a4a"), W("KOMERA", 128, 36, 6, "#ffffff", "#ffe08a", halo="#1c4a7a", fat=3.8))
    S("mural_57", PALE, "plaster", hills("#f8c8a0", "#3a8a8a", "#2a6a7a", "#1c4a5a"), D(C.tiger, 176, 40, 1.8), W("GRRR", 74, 32, 5, "#ffffff", "#ffd8a0", fat=2.2))
    S("mural_58", BRICK, "brick", rays("#38b0b8", "#68c8c8", x=0.65), D(C.visor, 168, 38, 1.55), D(C.visor, 74, 44, 1.3, -1), T(208, 58, 36, 9, "#fff4e0"))
    S("mural_59", BRICK, "brick", cloudy("#2a1c5a", "#e8407a", "#ffe0f0"), W("PALLI", 126, 38, 6.6, "#38e8ff", "#7a6af0", halo="#ffffff", fat=2.2))


# ---------------------------------------------------------------- the blind end of a house, 14 x 14 m. One for every city, then six for all of them
def gables():
    k = dict(w=224, h=224)
    G = lambda i, *a, **q: scene("gable_%d" % i, *a, **q, **k)
    G(0, PALE, "plaster", sun("#e8784a", "#f8a85a", "#ffd890", x=0.5, y=0.45), D(C.armadillo, 116, 128, 3.6), D(C.saguaro, 38, 176, 1.6), D(C.saguaro, 194, 180, 1.4))
    G(1, PALE, "plaster", hills("#5a2a6a", "#c8405a", "#e8703a", "#f0a04a"), D(C.sunface, 112, 66, 2.0), D(C.saguaro, 112, 158, 2.3))
    G(2, BRICK, "brick", leaves("#58b8d8", "#1c6a4a", "#3aa86a", "#f08ab0"), D(C.parrot, 112, 104, 3.6))
    G(3, BRICK, "brick", glass("#e8a83a", "#c8502a", "#8a2a3a", "#f0d080", "#4a6a6a", size=30), D(C.squirrel, 122, 116, 4.0))
    G(4, BRICK, "brick", waves("#f0c8a0", "#1c5a7a", "#2a8a9a", "#38a8a8"), D(C.octopus, 112, 92, 3.7))
    G(5, PALE, "plaster", sun("#2a1c5a", "#e83a6a", "#ff8a5a", x=0.5, y=0.42), D(C.lucky, 112, 122, 4.0))
    G(6, PALE, "plaster", glass("#2a7ab8", "#e8b83a", "#c8502a", "#3aa890", "#f0e0c0", size=30), D(C.dragon, 118, 116, 3.0, c="#e8483a"))
    G(7, BRICK, "brick", rays("#3a5a8a", "#4a7098", x=0.5, y=0.5), D(C.fox, 118, 116, 4.0))
    G(8, PALE, "plaster", sun("#2a6a5a", "#48a080", "#a8d8a0", x=0.5, y=0.5), D(C.cup, 108, 130, 3.5))
    G(9, BRICK, "brick", leaves("#f8c060", "#1c6a5a", "#2a9a7a", "#e8406a"), D(C.hummingbird, 106, 106, 3.3))
    G(10, BRICK, "brick", sun("#e8743a", "#f8a850", "#ffe0a0", x=0.5, y=0.4), D(C.magpie, 108, 122, 3.6, -1))
    G(11, PALE, "plaster", rays("#e84a5a", "#f8808a", x=0.5, y=0.5), D(C.ondel, 112, 124, 3.5, c="#f8f4ec"))
    G(12, PALE, "plaster", rays("#7a2a8a", "#9a3aa0", x=0.5, y=0.45), D(C.skull, 112, 108, 3.9))
    G(13, PALE, "plaster", sun("#f0a890", "#f8d0a8", "#e87a6a", x=0.5, y=0.45), D(rooster, 128, 122, 3.6))
    G(14, BRICK, "brick", skyline("#e88a5a", "#4a2a5a"), D(pigeon, 104, 112, 4.0), D(crown, 156, 22, 1.4))
    G(15, BRICK, "brick", waves("#f0b88a", "#1c4a7a", "#2a6a9a", "#3a8ab0"), D(C.mermaid, 118, 106, 3.5))
    G(16, PALE, "plaster", sun("#1c3a7a", "#2a62a8", "#58a0d0", x=0.5, y=0.4), D(C.carnation, 112, 98, 3.9))
    G(17, BRICK, "brick", rays("#2a2c38", "#3c4050", x=0.5, y=0.5), D(C.pickle, 112, 110, 4.2))
    G(18, PALE, "plaster", leaves("#f0d080", "#0c5a4a", "#1c7a4a", "#3aa85a"), D(C.gorilla, 112, 142, 4.4))
    G(19, BRICK, "brick", hills("#f0b0a0", "#3a7a8a", "#2a5a7a", "#1c3a5a"), D(C.tiger, 112, 106, 4.4))
    G(20, PALE, "plaster", lambda t: C.totem(t, ("#e8483a", "#f8e8c8", "#1c2a4a", "#38a8a0"), 0, 224, 0, 224))
    G(21, BRICK, "brick", lambda t: C.totem(t, ("#f0b83a", "#2a2440", "#e85a8a", "#f8f0e0", "#3a7ac8"), 44, 180, 6, 218))
    G(22, "#9a5a44", "brick", bare, D(C.cat, 112, 112, 4.0), D(crown, 112, 22, 1.8), chalk, ink=True)
    G(23, "#94503e", "brick", bare, D(C.umbrella, 112, 84, 3.0), D(C.duck, 112, 176, 2.0), ink=True)
    G(24, PALE, "plaster", glass("#e83a6a", "#38a8c8", "#ffd83a", "#5a3a9a", "#f8f0e0", "#3aa86a", size=34), D(C.eye, 112, 110, 3.6))
    G(25, BRICK, "brick", cloudy("#2a5ac8", "#38c8c8", "#ffffff"), W("OH", 108, 62, 11, "#ffe83a", "#ff5a3a", halo="#1c1c50", fat=5), W("HI", 116, 154, 11, "#ff8ac8", "#8a3ad8", halo="#1c1c50", fat=5))


# ---------------------------------------------------------------- adverts, 12 x 6 m
def advert(i, style, bg, ink, head, line, pic, x=None, s=2.0, accent=None):
    """style: left/right (where the picture is), mini (small, on nothing), loud (a burst), sky (outdoors), type (words, enormous)."""

    assert len(line) <= 20, line

    def paint(t):
        accent_ = accent or ink
        fit = lambda words, wide, top: next(k for k in (top, 6, 5, 4, 3, 2) if k <= top and len(words) * 6 * k - k <= wide)
        if style in ("left", "right"):
            t.a[..., :3] *= np.linspace(1.14, 0.84, 128)[:, None, None]
            px = x or (62 if style == "left" else 196)
            put(t, ellipse(t, px, 60, 52, 52), accent_, 0.28)
            pic(t, px, 58, s)
            tx = 176 if style == "left" else 78
            rows = head.split("/")
            k = min(fit(r, 140, 5 if len(rows) < 3 else 3) for r in rows)
            y = 50 - (len(rows) * 8 * k) // 2
            for r in rows:
                say(t, r, tx + 2, y + 2, INK, k)
                say(t, r, tx, y, ink, k, GLOW)
                y += 8 * k + 4
            t.rect(3, 98, 250, 27, INK, mix=0.72)
            say(t, line, 128, 104, "#ffffff", 2, GLOW)
        elif style == "mini":
            put(t, ellipse(t, 128, 82, 40, 6), "#000000", 0.16)
            pic(t, 128, 62, s * 0.74)
            say(t, head, 128, 10, ink, 2, 230)
            say(t, line, 128, 106, ink, 2, 230)
        elif style == "loud":
            for k in np.arange(0, 6.28, 0.35):
                put(t, poly(t, [(128, 76), (128 + 220 * np.cos(k), 76 + 220 * np.sin(k)), (128 + 220 * np.cos(k + 0.17), 76 + 220 * np.sin(k + 0.17))]), accent_, 0.55)
            pic(t, 128, 78, s)
            k = fit(head, 240, 5)
            say(t, head, 130, 10, INK, k)
            say(t, head, 128, 8, ink, k, GLOW)
            t.rect(3, 104, 250, 21, ink)
            say(t, line, 128, 108, bg, 2, 200)
        elif style == "sky":
            t.a[..., :3] *= np.linspace(0.72, 1.3, 128)[:, None, None]
            xx = np.arange(256)
            yy = np.arange(128)[:, None]
            for k, m in enumerate((0.7, 0.5)):
                put(t, yy > 78 + k * 16 + 7 * np.sin(xx / (26 - k * 6) + k), rgb(accent_) * m)
            pic(t, x or 196, 66, s)
            k = fit(head, 150, 4)
            say(t, head, 80, 20, INK, k)
            say(t, head, 78, 18, ink, k, GLOW)
            say(t, line, 128, 108, "#ffffff", 2, GLOW)
        else:
            rows = head.split("/")
            k = min(fit(r, 236, 6) for r in rows)
            y = 52 - (len(rows) * 8 * k) // 2
            for r in rows:
                say(t, r, 128, y, ink, k, GLOW)
                y += 8 * k + 4
            t.rect(20, 100, 216, 2, accent_, GLOW)
            say(t, line, 128, 108, accent_, 2, GLOW)

    board("ad_%d" % i, bg, paint)


def on_phone(screen, what, k=0.36):
    def f(t, x, y, s):
        C.phone(t, x, y, s * 1.02, 1, screen)
        what(t, x, y - 2 * s, s * k)

    return f


def boards():
    A = advert
    # everywhere: things that nobody asked for, by people who have raised money for them
    A(40, "right", "#2a2a5a", "#fff4c8", "NAP/APP", "SLEEP, WITH LOGIN", on_phone("#4a4a9a", C.fog))
    A(41, "mini", "#f0ece4", "#2a2a34", "SMART TOAST", "BREAD, NOW WITH WIFI", C.toaster, s=1.6)
    A(42, "loud", "#ff5a8a", "#ffffff", "SOCK CLUB", "2 A MONTH. FOREVER.", C.sock, s=1.5, accent="#ffb03a")
    A(43, "left", "#2a7a5a", "#e8ffd0", "TEXT/YOUR/FERN", "IT HAS SOME FEEDBACK", C.fern, accent="#a8e07a")
    A(44, "type", "#17171c", "#ffffff", "REMEMBER/TO BLINK", "AN APP. $8 A MONTH", None, accent="#38e8ff")
    A(45, "right", "#38a8d8", "#ffffff", "DUCK/AI", "IT LISTENS. QUACK.", C.duck, accent="#ffffff")
    A(46, "left", "#5a3a8a", "#ffe83a", "PODS/FOR/CATS", "900 EPISODES. MEOW", lambda t, x, y, s: C.cat(t, x, y, s, phones="#ff5a8a"), accent="#ff8ac8")
    A(47, "mini", "#dceef0", "#1c3a4a", "FRIDGE MISSES YOU", "OPEN IT BY PHONE", C.fridge, s=1.55)
    A(48, "sky", "#7a98c8", "#ffffff", "BROLLY/HR", "UMBRELLAS, HOURLY", C.umbrella, s=1.8, accent="#5a8a7a")
    A(49, "right", "#e8a82a", "#2a1c10", "A KEY FOR/YOUR KEYS", "COMES WITH A SPARE", lambda t, x, y, s: C.key(t, x, y, s, c="#e8e8f4"), accent="#fff0b0")
    A(50, "loud", "#ffd83a", "#c8281c", "SOUP IN 4 MIN", "MOSTLY BY DRONE", C.soup, s=1.5, accent="#ffffff")
    A(51, "mini", "#f4ead8", "#3a2a1c", "OAT JUICE", "IT IS SORT OF MILK", C.carton, s=1.5)
    A(52, "left", "#c8a8e8", "#2a1c4a", "A HAT/A WEEK", "WE PICK. YOU WEAR.", C.hat, accent="#ffffff")
    A(53, "mini", "#e8e4dc", "#2a2a34", "CHAIR 2.0", "SITTING, SOLVED.", C.chair, s=1.6)
    A(54, "sky", "#f0a878", "#ffffff", "WALKS2GO", "WE WALK FOR YOU", C.shoe, s=1.9, accent="#7a5a8a")
    A(55, "right", "#a84a2a", "#fff0d0", "LOAF AS/A SERVICE", "SOURDOUGH ON DEMAND", C.loaf, accent="#ffb86a")
    A(56, "mini", "#d8e8f4", "#1c3a5a", "WATER PRO", "WATER, BUT MONTHLY", C.bottle, s=1.5)
    A(57, "left", "#38b8a8", "#ffffff", "DOGS,/ALIGNED", "TEAM DAYS FOR PETS", C.dog, accent="#ffe83a")
    A(58, "type", "#e8e0d4", "#c8482a", "THE $49/BRICK", "IT DOES NOTHING", None, accent="#2a2a34")
    A(59, "right", "#4a8a3a", "#fff8d8", "BENCH/FINDER", "4 STARS. 1 SPLINTER", C.bench, accent="#d8f08a")
    # and what each city sells itself
    A(0, "loud", "#e8562a", "#fff4e0", "TACO INSURANCE", "COVERS SPILLS", C.armadillo, s=1.7, accent="#ffc85a")
    A(1, "sky", "#5a7ac8", "#ffffff", "MOVED HERE", "CONDOS FROM A LOT", C.tower, s=1.7, accent="#c8a878")
    A(2, "left", "#c8405a", "#fff0c0", "SHADE", "NOW FOR RENT", C.palm, accent="#ffb05a")
    A(3, "mini", "#f0e4d0", "#3a2a24", "DRY HEAT", "LOTION FOR BIKES", C.pot, s=1.6)
    A(4, "left", "#8a3a1c", "#ffe0a0", "SIROP", "NOW BY THE LITRE", lambda t, x, y, s: C.bottle(t, x, y, s, c="#c8641c", label="#fff0d0"), accent="#ffb03a")
    A(5, "sky", "#7ab0d8", "#ffffff", "PONTS", "REPAIRS UNTIL 2140", C.bridge, s=1.2, accent="#4a6a9a", x=190)
    A(6, "sky", "#98a8b8", "#ffffff", "CLOUD", "THE OTHER KIND", C.fog, s=1.9, accent="#4a7a6a")
    A(7, "mini", "#e4f0f4", "#1c4a6a", "AIR+", "WE SELL AIR NOW", lambda t, x, y, s: C.pot(t, x, y, s, c="#c8ecf8"), s=1.6)
    A(8, "right", "#3a2a6a", "#ffb0e0", "SLEEP", "3 MINUTE HOTEL", lambda t, x, y, s: C.cat(t, x, y, s, c="#f0e0d0"), accent="#ff5ac8")
    A(9, "loud", "#58c83a", "#ffffff", "GENKI-X", "9 LIVES PER CAN", C.lucky, s=1.5, accent="#e8ff5a")
    A(10, "left", "#f0a03a", "#5a1c3a", "SIESTA+", "THE NAP SUBSCRIPTION", C.sunface, s=1.9, accent="#fff0b0")
    A(11, "type", "#c8302a", "#ffffff", "TOURISTS", "PLEASE WALK FASTER", None, accent="#ffe08a")
    A(12, "right", "#2a5a4a", "#fff4e0", "TEA", "IT WILL BE FINE", C.cup, s=1.7, accent="#d8c890")
    A(13, "sky", "#8a88a8", "#ffffff", "ZONE 9", "FLATS FROM 4 MILLION", C.tower, s=1.7, accent="#5a6a5a")
    A(14, "right", "#1c1c24", "#ffffff", "SCIARPA", "SCARVES ALL YEAR", C.scarf, accent="#c8a878")
    A(15, "left", "#48a878", "#fff8e0", "AREA C", "NICE TRY, CAR", C.scooter, s=1.7, accent="#ffe07a")
    A(16, "sky", "#5a9ad8", "#ffffff", "2600 M", "OXYGEN, DELIVERED", C.mountain, s=1.6, accent="#3a8a5a")
    A(17, "type", "#ffd83a", "#1c3a8a", "PICO/Y PLACA", "FOREVER AND EVER", None, accent="#c8302a")
    A(18, "left", "#e8b03a", "#3a1c2a", "4 SEASONS", "SAME DAY DELIVERY", C.umbrella, s=1.8, accent="#ffffff")
    A(19, "mini", "#e8dce8", "#5a1c4a", "GOON", "IT COMES IN A BAG", lambda t, x, y, s: C.carton(t, x, y, s, c="#8a2a5a"), s=1.5)
    A(20, "loud", "#3ac85a", "#ffffff", "GO-NGEBUT", "THERE IN 5 MINUTES", C.moto, s=1.35, accent="#ffe83a")
    A(21, "right", "#5a2c1a", "#ffe0a8", "KOPI+", "NOW WITH MORE KOPI", C.cup, s=1.7, accent="#e89a4a")
    A(22, "left", "#c8301c", "#f8ffd0", "SALSA", "THE GREEN ONE LIES", lambda t, x, y, s: C.pot(t, x, y, s, c="#5aa83a"), accent="#a8e05a")
    A(23, "loud", "#2a3a9a", "#ffe83a", "LUCHA 99", "SUNDAY! SUNDAY!", C.axolotl, s=1.6, accent="#ff5ac8")
    A(28, "mini", "#e4f0dc", "#1c4a2a", "PALMA", "IT IS PLASTIC", C.palm, s=1.5)
    A(29, "right", "#2a5a2a", "#f0ffc8", "OGORKI", "PICKLES FOR ATHLETES", C.pickle, s=2.0, accent="#a8e05a")
    A(30, "left", "#38a868", "#fff8d8", "TUK TUK", "CHEAPER THAN KNEES", C.moto, s=1.6, accent="#f0e05a")
    A(31, "right", "#2a5ab0", "#ffffff", "AZULEJO", "YOUR WALL BUT LOUDER", lambda t, x, y, s: tile(t, x, y, s), accent="#a8d0ff")
    A(32, "loud", "#c8281c", "#ffffff", "KETCHUP", "NOW FOR YOUR HANDS", C.pot, s=1.6, accent="#ff8a6a")
    A(33, "left", "#f0c020", "#1c1c22", "KNEES 2", "RENT TO OWN", lambda t, x, y, s: C.sock(t, x, y, s, c="#1c1c22"), accent="#ffffff")
    A(34, "sky", "#58b0d8", "#ffffff", "GEARS?", "WE HAVE HILLS", C.mountain, s=1.6, accent="#3aa85a")
    A(35, "right", "#e87a2a", "#fff4d8", "MOTO!", "2 SEATS, 1 PRAYER", C.moto, s=1.6, accent="#ffe07a")
    A(36, "loud", "#8a3ad8", "#ffffff", "K-LEGS", "DEBUT ALBUM: LACTIC", lambda t, x, y, s: [C.person(t, x + k * 58, y, s, hair=h, shirt=c, skin="#f0c8a0") for k, h, c in ((-1, "#38e8ff", "#ffffff"), (1, "#ffe83a", "#ffffff"), (0, "#ff5ac8", "#2a2a3a"))], s=1.3, accent="#ff8ad8")
    A(37, "mini", "#e0e4ec", "#2a3448", "OFFICE", "LIVE. LAUGH. LOG IN.", C.chair, s=1.6)


def tile(t, x, y, s):
    for i in range(3):
        for j in range(3):
            q = Pen(t, x + (i - 1) * 16 * s, y + (j - 1) * 16 * s, s)
            q.p("#f0f4f8", (-7.6, -7.6), (7.6, -7.6), (7.6, 7.6), (-7.6, 7.6), line=1)
            C.flower(t, q.x, q.y, s * 0.62, 1, ("#2a5ab0", "#e8a83a", "#3a9a8a")[(i + j) % 3], "#1c3a7a")


# ---------------------------------------------------------------- building sites, 8 x 3 m of boards with everybody's posters on
def hoardings():
    stock = [
        ("NAP", "#4a4a9a", C.fog), ("QUAK", "#38a8d8", C.duck), ("SOX", "#ff5a8a", C.sock), ("TOST", "#f0ece4", C.toaster), ("LOAF", "#a84a2a", C.loaf), ("MEOW", "#5a3a8a", C.cat),
        ("FERN", "#2a7a5a", C.fern), ("SOUP", "#ffd83a", C.soup), ("HAT", "#c8a8e8", C.hat), ("SIT", "#e8e4dc", C.chair), ("WALK", "#f0a878", C.shoe), ("OAT", "#f4ead8", C.carton),
    ]  # fmt: skip
    for i, c in enumerate(("#2a5a7a", "#8a7a5a", "#4a6a4a", "#7a3a4a", "#5a5a68", "#a8743a", "#2a6a6a", "#6a4a7a")):
        name = "hoard_%d" % i
        t = new(256, 96, c, name)
        mul(t, 1 + 0.09 * cloud(t.r, 96, 256, 6))
        t.noise(5)
        for x in range(0, 256, 40):
            mul(t, 0.6, box(t, x, 0, 2, 96))
            mul(t, 1.15, box(t, x + 2, 0, 1, 96))
        for k in range(4):
            word, bg, pic = stock[((i * 4 + k) * (1, 5, 7)[i // 3] + i // 3) % 12]
            for back in (1, 0):  # last month's is still there underneath
                x, y = 6 + k * 62 + int(t.r.integers(-2, 4)), 8 + int(t.r.integers(-3, 5)) + back * 3
                t.rect(x + 2, y + 2, 54, 74, "#000000", mix=0.35)
                t.rect(x, y, 54, 74, bg if not back else ["#d8d0c0", "#c85a4a", "#5a8a9a"][k % 3])
            p = new(54, 74, bg, name + word)
            mul(p, 1 + 0.06 * cloud(p.r, 74, 54, 4))
            p.a[..., :3] *= np.linspace(1.1, 0.88, 74)[:, None, None]
            pic(p, 27, 31, 0.92)
            p.rect(0, 58, 54, 16, INK)
            say(p, word, 27, 60, "#ffffff", 2)
            t.a[y : y + 74, x : x + 54] = p.a
            if t.r.random() < 0.5:  # a corner somebody has pulled at
                q = int(t.r.integers(8, 20))
                put(t, poly(t, [(x + 54, y), (x + 54 - q, y), (x + 54, y + q)]), c)
        for _ in range(3):
            tag(t, int(t.r.integers(4, 190)), int(t.r.integers(30, 70)), int(t.r.integers(30, 50)), int(t.r.integers(8, 14)), ["#f4f0ec", INK, "#ff3a7a", "#38e8d8"][t.r.integers(4)], 1.8)
        foot(t, 18, 0.4)
        keep(t, name)


# ---------------------------------------------------------------- the lane: brick that nobody has seen for twenty years, 8 x 4.2 m
def lanes():
    c = ["#ff4a8a", "#38e8d8", "#ffd83a", "#8a5af0", "#ff7a2a", "#5ae05a", "#f0f0f0", "#2a6af0"]
    for i, (words, door) in enumerate(((("NEK", "YEAH"), True), (("OI", "NAH"), False), (("MOO", "RAT"), True))):
        name = "s_lane%d" % (i + 1)
        t = wall(name, "#5a4038", "brick", 256, 128)
        u = wall(name, "#5a4038", "brick", 256, 128)
        for k in range(16):  # one over another over another
            x, y, w = int(t.r.integers(-10, 230)), int(t.r.integers(4, 108)), int(t.r.integers(24, 60))
            kind = t.r.integers(4)
            if kind == 0:
                put(t, ellipse(t, x + w / 2, y, w / 2, w / 3), c[t.r.integers(8)])
            elif kind == 1:
                piece(t, ["OMO", "YUP", "ZED", "KO"][t.r.integers(4)], x + w // 2, y, 3, (c[t.r.integers(8)], c[t.r.integers(8)]), fat=1.9)
            else:
                tag(t, x, y, w, w // 3, c[t.r.integers(8)], 2)
        for k, w in enumerate(words):
            piece(t, w, (56, 206)[k], (32, 58)[(k + i) % 2], 5, (c[(i * 3 + k * 2) % 8], c[(i + 3 + k * 3) % 8]), halo="#f4f0ec")
        if i == 1:
            C.octopus(t, 128, 92, 1.3, 1, "#ff7a2a")
        for _ in range(3):
            tag(t, int(t.r.integers(4, 190)), int(t.r.integers(70, 104)), 40, 12, ["#ffffff", INK][t.r.integers(2)], 1.8)
        k = u.a[..., :3].mean(2)
        t.a[..., :3] *= (1 + (k / k.mean() - 1) * 0.5)[..., None]
        if door:
            t.rect(100, 46, 52, 82, "#241c1a")
            t.rect(106, 56, 40, 42, "#ffcf86", GLOW + 40)
            mul(t, 0.8, box(t, 106, 98, 40, 26))
            t.rect(106, 78, 40, 3, "#241c1a", 255)
            t.rect(76, 26, 102, 19, "#14101c")
            say(t, "ESPRESSO", 128, 28, "#ffe06a", 2, GLOW)
            t.circle(118, 88, 5, "#241a20", alpha=210)
            t.rect(113, 90, 11, 8, "#241a20", 210)
        foot(t, 18, 0.4)
        out(t, name)


# ---------------------------------------------------------------- small pictures share a sheet, so a whole street of them is drawn in one go
SHEETS = {  # size, then for each kind: where it starts, how many to a row, the size of one. SHEET in city.gd reads them back
    "hoard_sheet": (256, 268, {"hoard": (0, 0, 2, 128, 48), "shutter": (0, 192, 2, 78, 38)}),
    "throw_sheet": (144, 240, {"throw": (0, 0, 1, 144, 56), "tag": (0, 168, 3, 48, 24)}),
}
KEPT = {}


def keep(t, name, crush=True):
    """The sheet is halved as a whole, so what is already small enough goes in at double size."""
    KEPT[name] = t.a if crush else t.a.repeat(2, 0).repeat(2, 1)


def sheets():
    for name, (w, h, kinds) in SHEETS.items():
        s = new(w * 2, h * 2, "#808080", name, 0)
        for kind, (x0, y0, n, cw, ch) in kinds.items():
            for i in range(sum(k.startswith(kind + "_") for k in KEPT)):
                x, y = (x0 + i % n * cw) * 2, (y0 + i // n * ch) * 2
                s.a[y : y + ch * 2, x : x + cw * 2] = KEPT["%s_%d" % (kind, i)]
        out(s, name)


def build():
    for fn in (shutters, tags, murals, murals_nyc, murals_paris, gables, boards, boards_nyc, boards_paris, hoardings, lanes, sheets):
        fn()


if __name__ == "__main__":
    build()
