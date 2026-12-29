"""What people put on walls: murals, end walls, tags, painted shutters, hoardings, adverts. All of it made up for this game: none of it is
after anybody's real piece, and nothing that is advertised exists. Painted at 16 texels to a metre and saved like walls_tex.py saves."""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import critters as C
import genres_tex as X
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


def shutters():
    """Closed. 4.9 x 2.4 m of corrugated steel, which nobody can leave alone."""
    art = [
        lambda t: piece(t, "NOPE", 78, 34, 5, ("#ffd83a", "#ff5a3a"), halo="#f0f0f0"),
        lambda t: X.chrome(t, "ZED", 24, 14, 104, 46, thick=14),
        lambda t: (tag(t, 10, 12, 60, 22, "#f0f0f0", 3), tag(t, 74, 28, 66, 22, "#ff4a8a", 3), tag(t, 24, 50, 50, 14, "#38d8d8", 2.4)),
        lambda t: X.bands(t, [(-10, 58), (40, 58), (84, 18), (170, 18)], ("#1c3a5a", "#2a8a8a", "#f4e0a8", "#e8703a"), 11, "#e8dcc8"),
        lit(X.levels, X.head("long", True, 3), 78, 38, 76, ("#1c1034", "#5a1c6a", "#e8407a", "#ffd0a0"), w=156, view=0.66, turn=0.4),
        lambda t: X.wildstyle(t, "NAH", 18, 14, 112, 44, ("#a8e83a", "#1c8a6a", "#f4f0ec"), thick=11),
        lambda t: (X.roller(t, "NO", 12, 8, 42, 26, "#e8641c", 8), X.roller(t, "BRAKES", 12, 40, 130, 24, "#f0ece4", 7)),
        lambda t: (flat(t, "#17151c"), lit(X.engrave, X.bones(), 78, 38, 76, "#e8e0d0", w=156, view=1.05, turn=-0.4)(t)),
        lambda t: X.hose(t, HAND, "ERK", 18, 10, 112, 38, "#ff5a2a", 6),
        lambda t: X.dazzle(t, "#e8b03a", "#2a1c4a", 9, (0.6, 0.5), 7.0),
    ]  # fmt: skip
    for i, f in enumerate(art):
        n = "shutter_%d" % i
        t = new(156, 76, ("#8a8e94", "#6a7a8a", "#94887a", "#7a8478")[i % 4], n)
        mul(t, 1 + 0.08 * cloud(t.r, 76, 156, 8))
        f(t)
        y = np.arange(76)[:, None]
        mul(t, np.where(y % 5 == 0, 0.62, np.where(y % 5 == 1, 1.16, np.where(y % 5 == 4, 0.86, 1.0))))
        for _ in range(9):
            run(t, int(t.r.integers(0, 156)), int(t.r.integers(0, 40)), int(t.r.integers(10, 34)), 0.5, "#7a4426")
        t.rect(0, 70, 156, 6, "#3a3a40")
        t.rect(70, 66, 16, 4, "#c8a83a")
        t.rect(0, 0, 156, 3, "#3a3a40")
        foot(t, 16, 0.4)
        keep(t, n)


def loose(name, w, h, c, paint):
    """Paint with nothing behind it, for any wall. c: what the edges fade into."""
    t = new(w, h, c, name, 0)
    t.a[..., :3] = t.a[..., :3] * 0.98 + 1.5
    blank = t.a.copy()
    paint(t)
    t.a[(t.a[..., :3] != blank[..., :3]).any(2), 3] = 255
    keep(t, name, False)


def stickers(t):
    for k, c in enumerate(("#f4f0ec", "#e8302a", "#38a8c8", "#ffd83a", "#17131f", "#f4f0ec", "#5ab84a")):
        x, y = 3 + k * 6 + int(t.r.integers(-1, 2)), int(t.r.integers(2, 13))
        w, h = int(t.r.integers(6, 11)), int(t.r.integers(5, 9))
        t.rect(x, y, w, h, c)
        t.rect(x + 1, y + 2, w - 2, 1 + k % 2, INK if k != 4 else "#f4f0ec")


def tags():
    """Names, stencils and stickers of 3 x 1.5 m, then letters of 9 x 3.5 m."""
    white, black = "#f4f0ec", "#17131f"
    name = lambda c, thick=1.2: (c, lambda t: tag(t, 4, 7, 34, 10, c, thick))
    small = [
        name(white), name(black), ("#ff3a7a", W("OMO", 23, 11, 2, "#ff3a7a", white, fat=1.1, deep=INK, lean=0.1)), name("#38c8e8"), name("#ffd83a", 1.8), name("#e8302a"), name(black, 1.8), name(white, 1.8),
        (black, D(X.rider, 23, 17, 0.62, black, 0.6, w=1.8)), (white, D(X.moth, 24, 12, 0.36, white)), ("#e8302a", D(X.hose, HAND, "ERK", 6, 4, 34, 13, "#e8302a", 2.2)),
        (white, stickers), (black, lit(X.stencil, X.head("hood"), 24, 12, 24, black, view=0.95, second=white, turn=0.3)), (black, D(X.roller, "NO", 8, 3, 30, 17, black, 4, drip=2)),
    ]  # fmt: skip
    for i, (c, f) in enumerate(small):
        loose("tag_%d" % i, 48, 24, c, f)
    big = [
        ("#c8d4e0", D(X.chrome, "ROAM", 10, 7, 122, 40, thick=12)), ("#ff8ac4", W("SOAP", 68, 27, 5, "#ff8ac4", "#ffd83a", deep="#3a1c5a", fat=3)), ("#5ae0c8", D(X.wildstyle, "HEFT", 14, 8, 112, 36, ("#5ae0c8", "#2a6af0", white), thick=10)),
        (white, D(X.roller, "LATE", 8, 8, 126, 38, white, 9)), ("#ffc83a", D(X.chrome, "ZED", 18, 7, 106, 40, tint="#ffc83a", thick=13)), ("#38c8e8", D(X.hose, HAND, "NOZE", 10, 8, 120, 26, "#38c8e8", 5)),
        (black, lambda t: [X.rider(t, 26 + k * 46, 36, 1.05, black, k * 0.8) for k in range(3)]), ("#e8302a", D(X.wildstyle, "ZONK", 14, 8, 112, 36, ("#e8302a", black, "#ffd83a"), thick=9, outer=white)),
    ]  # fmt: skip
    for i, (c, f) in enumerate(big):
        loose("throw_%d" % i, 144, 56, c, f)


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


def fill(c):
    return lambda t: flat(t, c)


def disc(t, x, y, r, c):
    put(t, ellipse(t, x, y, r, r), c)


def cactus(t, x, y, h, c="#180c24"):
    w = h * 0.075
    for a, b, q in (((x, y), (x, y - h), w), ((x, y - h * 0.35), (x - h * 0.24, y - h * 0.42), w * 0.75), ((x - h * 0.24, y - h * 0.42), (x - h * 0.24, y - h * 0.75), w * 0.75), ((x, y - h * 0.5), (x + h * 0.22, y - h * 0.56), w * 0.75), ((x + h * 0.22, y - h * 0.56), (x + h * 0.22, y - h * 0.88), w * 0.75)):
        curve(t, [a, b], c, q * 2)


def lit(how, who, x, y, h, *a, w=None, second=None, under=None, **k):
    """Somebody (or some bones) done in one of the ways of genres_tex.py."""
    q = {n: v for n, v in (("second", second), ("under", under)) if v}
    return lambda t: how(t, X.shot(t, who, x, y, h, w, **k), *a, **q)


def pasted(who, x, y, h, w, cell=5, **k):
    """A photocopy as high as the wall, on whatever paper the copier had."""

    def f(t):
        m = X.sheets_of(t, x - w // 2, y - h // 2, w, h, ["#ece6d8", "#e0dccc", "#d8d4c8"][x % 3], max(40, h // 2))
        X.halftone(t, X.shot(t, who, x, y, h, w, **{"view": 0.95, **k}), cell=cell, within=m)

    return f


def pop(x, who, bg, ink, turn):
    def f(t):
        t.rect(x, 0, 64, 80, bg)
        X.halftone(t, X.shot(t, who, x + 32, 40, 80, 64, view=0.98, turn=turn), ink, 4.6)

    return f


def junk(t, x, y, s, c="#c8301c"):
    """Three sails with ribs in them, and just enough boat."""
    put(t, poly(t, [(x - 34 * s, y + 18 * s), (x + 36 * s, y + 14 * s), (x + 24 * s, y + 30 * s), (x - 24 * s, y + 30 * s)]), "#3a2018")
    for dx, h, w in ((-22, 26, 15), (2, 40, 22), (25, 24, 14)):
        a, b = x + dx * s, y + 14 * s
        put(t, poly(t, [(a - w * 0.5 * s, b), (a + w * 0.6 * s, b), (a + w * 0.7 * s, b - h * 0.6 * s), (a + w * 0.1 * s, b - h * s), (a - w * 0.4 * s, b - h * 0.8 * s)]), c)
        for k in range(1, 5):
            curve(t, [(a - w * 0.45 * s, b - k * h * 0.19 * s), (a + w * 0.62 * s, b - k * h * 0.17 * s)], "#5a1410", 1.4 * s)


def hillside(t, cols, sky="#58a8d8", cell=17):
    """More houses than hill."""
    flat(t, sky)
    for row in range(t.h // 13 + 1):
        y = 10 + row * 13
        for k in range(-1, t.w // cell + 2):
            x, h = int(k * cell + row * 7 % cell + t.r.integers(-2, 3)), int(t.r.integers(13, 20))
            c = cols[int(t.r.integers(len(cols)))]
            if t.r.random() < 0.08 + row * 0.3:
                t.rect(x, y - h // 2, cell - 1, h, c)
                t.rect(x, y - h // 2 - 2, cell - 1, 2, "#7a3a2a")
                for wx in (3, 10):
                    t.rect(x + wx, y - h // 2 + 3, 3, 5, "#ffe8a0" if t.r.random() < 0.4 else "#22303c")


BRICK, PALE = "#8a4a3a", "#cfc4ac"


def murals():
    S = scene
    S("mural_0", "#c89a6a", "plaster", bare, D(X.serpent, "#c8502a", "#f0d8a0", "#1c1830", thick=17, waves=2.2, eye="#a8ff48"))
    S("mural_1", BRICK, "brick", bare, *[pasted(X.head(h, g, f), x, 40, 78, turn=a, w=62) for h, g, f, x, a in (("long", False, 0, 40, 0.4), ("cap", True, 1, 98, -0.3), ("bald", False, 4, 156, 0.2), ("afro", False, 3, 214, -0.5))], T(150, 58, 60, 10, "#ff3a7a", 2.4))
    S("mural_2", BRICK, "brick", sun("#8a5aa0", "#d86a7a", "#f8925a", "#ffd07a", y=0.95, x=0.5), D(C.bridge, 128, 64, 1.1, c="#c8a890"), *[D(C.bat, x, y, s, c="#1c1030") for x, y, s in ((36, 20, 0.8), (66, 40, 0.6), (92, 14, 0.9), (128, 26, 1.2), (166, 12, 0.7), (190, 36, 0.9), (222, 18, 1.0), (240, 44, 0.5), (22, 48, 0.5))])
    S("mural_3", PALE, "plaster", D(X.ridges, ("#f8c070", "#f0905a", "#e06a50"), ("#b84a50", "#7a2a50", "#3c1840", "#180c24"), (0.68, 0.36, 0.26, "#fff0c0"), 2.0), *[D(cactus, x, y, h) for x, y, h in ((26, 78, 46), (92, 80, 28), (118, 78, 60), (232, 78, 50))])
    S("mural_4", BRICK, "brick", cloudy("#5a2a8a", "#e8508a", "#ffb0a0"), W("52O", 104, 38, 7.4, "#ffe83a", "#ff7a2a", halo="#1c1440", fat=4), D(C.saguaro, 218, 46, 1.2, c="#5ae0a0"), T(18, 64, 44, 8, "#ffffff"))
    S("mural_5", PALE, "plaster", fill("#f0b08a"), lit(X.levels, X.head("bun", False, 0), 128, 40, 80, ("#3a1c3a", "#8a2a4a", "#d85a3a", "#f8a04a", "#ffe8b0"), w=256, view=0.62, at=(0, 0.02), turn=0.55))
    S("mural_6", PALE, "plaster", leaves("#f8c0a0", "#2a7a5a", "#3aa86a", "#1c5a5a"), D(C.parrot, 150, 36, 1.5), D(C.parrot, 206, 40, 1.4, -1), W("SKRAA", 66, 26, 3, "#e8302a", "#8a1c3a", fat=2, halo="#fff4e0"))
    S("mural_7", PALE, "plaster", D(X.bands, [(-20, 66), (56, 66), (104, 18), (150, 18), (176, 44), (270, 44)], ("#8a2a2a", "#d8502a", "#f0983a", "#f8d080", "#2a6a6a"), 10, "#f4ead4"))
    S("mural_8", PALE, "plaster", fill("#f4ece0"), lit(X.torn, X.head("crop", False, 1), 128, 40, 80, "#f0305a", "#1ca8c0", "#1c1440", w=256, view=0.6, turn=-0.35))
    S("mural_9", BRICK, "brick", fill("#14202e"), lit(X.engrave, X.head("hood", False, 2), 76, 40, 80, "#dce8f0", w=150, view=0.85, turn=0.45), lambda t: [t.rect(int(x), int(y), 2, 2, "#dce8f0") for x, y in zip(t.r.uniform(150, 256, 60), t.r.uniform(0, 80, 60))])
    S("mural_10", BRICK, "brick", cloudy("#1c5ab0", "#38a8e0", "#e0f4ff"), W("ALLO", 124, 38, 7, "#ff5a5a", "#c81c4a", halo="#ffffff", fat=3.8), T(188, 66, 44, 7, "#ffffff"))
    S("mural_11", PALE, "plaster", fill("#e8e0d0"), lit(X.facet, X.head("crop", False, 4), 128, 40, 80, (("#1c1c3a", "#3a1c4a"), ("#2a5a8a", "#6a2a6a"), ("#38a0a0", "#c8405a"), ("#f0a03a", "#f8d8a0"), ("#fff0c8", "#f8c860")), 7, None, w=256, view=0.62, turn=0.3))
    S("mural_12", BRICK, "brick", waves("#f0d8b8", "#2a7a9a", "#38a0b0", "#1c5a7a"), *[D(C.salmon, x, y, s, 1) for x, y, s in ((60, 26, 1.7), (142, 48, 1.9), (218, 24, 1.4))])
    S("mural_13", BRICK, "brick", D(X.buffed, ("#98a0a0", "#8a9294", "#a8a49a", "#7e888c")), D(X.roller, "RAIN AGAIN", 14, 16, 230, 46, "#1c2a3a", 9))
    S("mural_14", BRICK, "brick", fill("#1a2a2c"), D(X.moth, 128, 42, 1.05, "#f0e4c8", "#e8703a"), D(X.moth, 44, 44, 0.7, "#f0e4c8"), D(X.moth, 212, 44, 0.7, "#f0e4c8"))
    S("mural_15", BRICK, "brick", fill("#12082a"), lit(X.levels, X.head("crop", True, 0), 128, 40, 80, ("#1c0c40", "#5a18a0", "#f0288a", "#ff8ad0", "#c8fff8"), w=256, view=0.60, turn=-0.4, sun=(0.9, 0.2, 0.4)), lit(X.levels, X.head("crop", True, 0), 128, 40, 80, (None, None, None, "#28d8f0", "#e0ffff"), w=256, view=0.60, turn=-0.4, sun=(-0.95, 0.1, 0.2)))
    S("mural_16", BRICK, "brick", cloudy("#2a1a6a", "#e83a9a", "#38d8f0"), W("NEO", 128, 38, 7.6, "#ffffff", "#38e8ff", halo="#ff3a7a", deep="#1c1040", fat=4), stars("#ffe83a", (30, 18, 8), (230, 58, 8), (214, 14, 5)))
    S("mural_17", PALE, "plaster", D(X.scales, "#f0e4d0", "#1c3a6a", "#2a5a98"), D(disc, 188, 36, 27, "#d83028"))
    S("mural_18", PALE, "plaster", glass("#2a7ab8", "#e8b83a", "#c8502a", "#3aa890", "#f0e0c0", "#8a3a6a"), D(C.dragon, 134, 42, 1.7, c="#3aa870", belly="#ffe08a", wing="#e8502a"))
    S("mural_19", PALE, "plaster", D(X.blocks, ("#e8402a", "#f0b03a", "#1c3a5a", "#f0e8d8", "#38988a")))
    S("mural_20", PALE, "plaster", fill("#d8c098"), lit(X.dabs, X.head("crop", False, 5), 128, 40, 80, ("#1c1c3a", "#24507a", "#a83a2a", "#e88a3a", "#fff0c0"), 2600, 6, w=256, view=0.62, turn=0.7))
    S("mural_21", "#9a5a44", "brick", bare, lit(X.stencil, X.hand((1, 1, 1, 1), 1.0), 40, 44, 76, "#17151c", view=1.45, second="#f0ece4"), *[D(X.rider, 104 + k * 56, 50, 1.25, "#17151c", k * 0.8, -1) for k in range(3)], D(disc, 156, 22, 5, "#d83028"))
    S("mural_22", BRICK, "brick", cloudy("#2c2c3c", "#5a5a78", "#a8ff48"), W("GRIME", 126, 38, 7.0, "#c8ff58", "#3ac84a", halo="#1c1c28", deep="#0c0c14", fat=2.8))
    S("mural_23", BRICK, "brick", *[pop(k * 64, X.head(h, g, f), bg, ink, a) for k, (h, g, f, bg, ink, a) in enumerate((("cap", False, 5, "#e8402a", "#1c1828", 0.3), ("afro", False, 3, "#f0c03a", "#1c3a7a", -0.3), ("long", True, 0, "#38a8a0", "#3a1030", 0.2), ("bald", False, 4, "#f0a0b8", "#1c1828", -0.5)))])
    S("mural_24", PALE, "plaster", D(X.types, "#d8302a", "#17151c", "#f4ecdc", "PRESTO", (40, 64, 28)))
    S("mural_25", PALE, "plaster", fill("#f0c83a"), lit(X.levels, X.head("long", False, 3), 128, 40, 80, ("#1c4a4a", "#1c4a4a", "#e8483a", "#f0c83a"), w=256, view=0.42, at=(0, 0.02), turn=0.12))
    S("mural_26", PALE, "plaster", stripes("#f8e0a8", "#f0c878", 26), D(C.scooter, 188, 40, 1.8), D(C.scooter, 76, 42, 1.6, c="#e85a4a"))
    S("mural_27", PALE, "plaster", D(X.leaves_ink, ("#0c4a3c", "#1c6a4a", "#2a7a3a"), "#f0dca8"), D(X.moth, 128, 38, 0.95, "#f0dca8", "#e8306a"))
    S("mural_28", BRICK, "brick", bare, D(X.wildstyle, "DALE", 26, 14, 196, 50, ("#ffd83a", "#e8306a", "#ff8a2a"), deep="#1c4a8a"))
    S("mural_29", PALE, "plaster", glass("#2a6a8a", "#38a088", "#f0c040", "#e8603a", "#1c4a6a"), D(C.mountain, 186, 44, 1.6, c="#3a5a9a"), D(face, 70, 42, 1.6))
    S("mural_30", "#94503e", "brick", bare, D(X.chrome, "NEK", 40, 13, 170, 50, halo="#d83a8a"))
    S("mural_31", "#c8b8a0", "plaster", sun("#e8743a", "#f8a04a", "#ffd07a", x=0.68, y=0.6), D(C.bucket, 174, 40, 1.65), W("YEAH", 70, 34, 4.4, "#2a7a8a", "#1c4a6a", halo="#fff4e0", fat=2.4))
    S("mural_32", BRICK, "brick", D(X.dazzle, "#f4f0e8", "#17151c", 10, (0.3, 0.5), 8.0), lit(X.levels, X.hand((0, 0, 0, 0)), 196, 46, 88, ("#17151c", "#e8402a", "#ff8a5a"), view=1.35))
    S("mural_33", PALE, "plaster", D(X.lobes, "#3a1c14", "#e0a858", "#f4e4c0", 36))
    S("mural_34", BRICK, "brick", cloudy("#c8302a", "#f0802a", "#ffe08a"), W("MACET", 126, 38, 6.6, "#ffffff", "#ffe83a", halo="#5a1c2a", fat=3.4))
    S("mural_35", PALE, "plaster", D(X.ridges, ("#f8a868", "#f08a68", "#d86a78"), (), None), D(X.wires, "#241430", [(30, 0, 1), (62, 0, 1), (112, 1, -1), (176, 0, -1), (214, 1, 1), (226, 0, -1)]))
    S("mural_36", PALE, "plaster", D(X.mirrored, "#1c1830", ("#e8302a", "#f0b03a", "#28a898", "#f4e8d0", "#e85a9a"), 46))
    S("mural_37", BRICK, "brick", rays("#5a1c6a", "#7a2a8a", x=0.5), D(C.skull, 128, 42, 1.65), *[D(C.flower, x, y, 1.6, c=c) for x, y, c in ((36, 24, "#ff8a2a"), (62, 58, "#ffd83a"), (196, 58, "#ffd83a"), (222, 24, "#ff8a2a"))])
    S("mural_38", BRICK, "brick", fill("#e8402a"), *[lit(X.engrave, X.hand(b, h), x, 48, 88, "#17151c", 5, 0.4, under="#f4e8d0", view=1.45) for x, b, h in ((46, (0, 0, 0, 0), 0.9), (128, (0, 0, 1, 1), 0.2), (210, (0, 1, 1, 0), 0.9))])
    S("mural_40", PALE, "plaster", bare, lit(X.stencil, X.head("cap", False, 1), 58, 40, 80, "#17151c", 0.45, view=0.92, turn=0.5, second="#f4ece0"), D(X.roller, "NON", 112, 16, 116, 48, "#c8282c", 12))
    S("mural_41", PALE, "plaster", D(X.ghost, [("VINS", 12, 28, 8, 66), ("& CHARBONS", 48, 18, 5, 26)], "#f0dcb0", "#7a2430", 0.7))
    S("mural_42", BRICK, "brick", bare, D(X.wildstyle, "ONKA", 22, 14, 200, 50, ("#e8302a", "#17151c", "#f0f0f0"), line="#17131f", outer="#ffc83a", deep="#8a1c1c"))
    S("mural_44", "#7a4a3c", "brick", D(X.buffed, ("#a87a60", "#988a80", "#b09078")), D(X.hose, HAND, "TROZ", 30, 10, 190, 38, "#d8e83a", 7))
    S("mural_45", BRICK, "brick", fill("#e8dcc0"), D(disc, 128, 40, 37, "#d83028"), lit(X.engrave, X.bones(), 128, 42, 84, "#17151c", 5, 0.5, under="#e8dcc0", view=1.12, turn=0.45))
    S("mural_46", PALE, "plaster", D(X.ridges, ("#e8c890", "#e0b080"), ("#6a8a80", "#3a5a62"), (0.24, 0.4, 0.24, "#d84a30"), 3.0), *[D(X.rider, 34 + k * 47, 60 - (k % 2) * 3, 1.15, "#1a1c28", k * 1.1) for k in range(5)])
    S("mural_47", BRICK, "brick", cloudy("#3a2a5a", "#c8502a", "#f0c03a"), W("PRAGA", 126, 38, 6.8, "#f8f0e0", "#f0b03a", halo="#2a1c3a", fat=2.2))
    S("mural_48", PALE, "plaster", rays("#f8c03a", "#fcd878", x=0.5, y=1.2), *[D(C.sardine, x, y, 1.35, f, c) for x, y, f, c in ((52, 20, 1, "#8ab8d0"), (128, 20, 1, "#e88a7a"), (204, 20, 1, "#8ab8d0"), (90, 42, -1, "#98c8a8"), (166, 42, -1, "#8ab8d0"), (52, 63, 1, "#f0d08a"), (128, 63, 1, "#8ab8d0"), (204, 63, 1, "#e88a7a"))])
    S("mural_49", PALE, "plaster", D(X.lobes, "#eef0ec", "#2a5aa8", "#7aa0d0", 28), D(disc, 128, 40, 48, "#eef0ec"), lit(X.levels, X.head("long", False, 0), 128, 40, 80, ("#12285a", "#2a5aa8", "#7aa0d0", "#dce8f0"), w=110, view=0.86, turn=0.4))
    S("mural_50", PALE, "plaster", D(X.ghost, [("CONSERVAS", 14, 26, 6, 18), ("DO MAR", 48, 18, 5, 62)], "#1c3a6a", "#d8b060", 0.7))
    S("mural_51", BRICK, "brick", D(X.ghost, [("BOLT & SONS", 13, 26, 7, 18), ("CHAIN  ROPE", 47, 18, 5, 40)], "#f4e8cc", "#2a3a44", 0.72))
    S("mural_52", BRICK, "brick", sun("#2a4a6a", "#4a7a98", "#f0a05a", "#ffd890", x=0.5, y=0.7), D(C.bridge, 80, 40, 1.5), D(C.bridge, 200, 52, 1.1), T(100, 12, 40, 8, "#ffffff"))
    S("mural_53", BRICK, "brick", bare, D(X.chrome, "YINZ", 30, 13, 190, 50, tint="#ffd048", halo="#17151c"))
    S("mural_54", PALE, "plaster", D(X.ridges, ("#f8e0a0", "#f4cc88"), ("#a8b868", "#5a9a5a", "#2a7a52", "#125040", "#0a2c2c"), (0.3, 0.3, 0.2, "#e8603a"), 1.4, 1.2))
    S("mural_55", "#b87a5a", "plaster", lambda t: C.imigongo(t, ("#8a2a1c", "#f0e4cc", "#2a1c1c", "#f0e4cc")))
    S("mural_56", "#c8906a", "plaster", D(X.bands, [(-20, 20), (40, 20), (70, 58), (128, 58), (158, 20), (190, 20), (216, 58), (276, 58)], ("#17151c", "#f4e8d0", "#b83a24", "#f4e8d0", "#17151c"), 8, "#d8a02a"))
    S("mural_57", BRICK, "brick", fill("#e8f0f0"), lit(X.torn, X.head("cap", True, 3), 128, 40, 80, "#4a3af0", "#20d090", "#1c1034", w=256, view=0.58, turn=0.3))
    S("mural_58", BRICK, "brick", D(X.heights, "#d8e4e0", "#1c3c50", ("#a0c8c0", "#58989a", "#28607a"), 8, 17))
    S("mural_59", BRICK, "brick", cloudy("#2a1c5a", "#e8407a", "#ffe0f0"), W("PALLI", 126, 38, 6.6, "#38e8ff", "#7a6af0", halo="#ffffff", fat=2.2))
    S("mural_72", BRICK, "brick", waves("#f8b070", "#1c5a7a", "#2a7a90", "#123c5a"), D(junk, 74, 32, 1.05), D(junk, 184, 36, 0.8, "#e8a03a"))
    S("mural_73", BRICK, "brick", cloudy("#14204a", "#e83a5a", "#ffd0a0"), W("LIFT", 126, 38, 7.2, "#48e8c8", "#1c8ab8", halo="#ffffff", deep="#14102c", fat=3.2))
    S("mural_74", PALE, "plaster", D(X.types, "#1c6a48", "#f4ecdc", "#ffb03a", "DING", (128,)))
    S("mural_75", PALE, "plaster", D(hillside, ("#e8483a", "#f0b03a", "#38a0a8", "#f08aa8", "#5a8a4a", "#f0e4cc", "#6a5ab0")))
    S("mural_76", PALE, "plaster", fill("#f8c84a"), lit(X.torn, X.head("long", False, 5), 128, 40, 80, "#e8306a", "#1c98a8", "#241440", w=256, view=0.6, turn=-0.3))
    S("mural_77", BRICK, "brick", cloudy("#1c4a9a", "#f05a3a", "#ffe07a"), W("VALPO", 126, 38, 6.4, "#ffffff", "#ffc83a", halo="#1c2a5a", fat=2.4))
    S("mural_78", PALE, "plaster", sun("#6a3a8a", "#e8507a", "#ff9a5a", "#ffe08a", x=0.5, y=0.9), *[D(C.palm, x, y, q) for x, y, q in ((38, 38, 1.5), (92, 46, 1.2), (176, 44, 1.3), (226, 38, 1.55))])
    S("mural_79", BRICK, "brick", bare, D(X.wildstyle, "SLAPS", 16, 14, 216, 50, ("#38b8e8", "#ff5a8a", "#ffe08a"), line="#17131f", outer="#f4f0ec", deep="#5a1c6a"))
    S("mural_80", PALE, "plaster", D(X.types, "#ffc83a", "#17151c", "#e8302a", "MERGE", (40, 64, 28)))
    S("mural_81", "#c8784a", "plaster", bare, lit(X.engrave, X.head("bun", False, 5), 66, 42, 78, "#f4ecdc", 4, 0.45, under="#8a4a34", w=130, view=1.2, turn=0.5), D(X.roller, "BOH", 136, 18, 100, 44, "#f4ecdc", 11))
    S("mural_82", "#d89a5a", "plaster", D(X.ghost, [("OTTICA", 14, 26, 6, 40), ("SARTORIA", 46, 20, 5, 46)], "#6a2a1c", "#e8b878", 0.7))
    S("mural_83", PALE, "plaster", fill("#e8a85a"), *[D(C.cat, x, y, q, f, c) for x, y, q, f, c in ((52, 44, 1.5, 1, "#2a2430"), (128, 42, 1.6, -1, "#c86a2a"), (204, 44, 1.5, 1, "#8a8a90"))])
    # painted by somebody passing through: any city may have these
    S("mural_60", "#a8604a", "brick", bare, *[D(X.rider, 38 + k * 60, 52, 1.35, "#17151c", k * 0.7) for k in range(4)])
    S("mural_61", BRICK, "brick", bare, D(X.hose, HAND, "ZONK", 24, 10, 200, 40, "#38c8e8", 7))
    S("mural_62", BRICK, "brick", bare, D(X.buffed, ("#a89a8a", "#98948c", "#b0a08a", "#8a8a88", "#a87a68")), T(52, 26, 96, 24, "#17131f", 2.6))
    S("mural_63", PALE, "plaster", bare, D(X.roller, "LATE", 24, 12, 206, 54, "#17151c", 13))
    S("mural_64", PALE, "plaster", D(X.plans))
    S("mural_65", PALE, "plaster", D(X.folds, "#f0e8d8", "#c8302a"))
    S("mural_66", BRICK, "brick", fill("#17151c"), lit(X.engrave, X.head("bald", False, 5), 128, 40, 80, "#f0ece4", 5, w=256, view=0.36, at=(0, 0.03), turn=0.1))
    S("mural_67", PALE, "plaster", fill("#f0e8d8"), *[D(disc, x, 40, r, c) for x, cs in ((44, ("#1c3a5a", "#e8b03a", "#f0e8d8", "#d8402a")), (128, ("#d8402a", "#f0e8d8", "#1c3a5a", "#e8b03a")), (212, ("#e8b03a", "#1c3a5a", "#d8402a", "#f0e8d8"))) for r, c in zip((46, 34, 22, 10), cs)])
    S("mural_68", BRICK, "brick", bare, D(X.wildstyle, "KROM", 24, 14, 196, 50, ("#38d8c8", "#2a6af0", "#f4f0ec"), line="#17131f", outer="#ff5a3a"))
    S("mural_69", BRICK, "brick", bare, pasted(X.hand((0, 0, 1, 1)), 60, 40, 78, view=1.4, w=84), pasted(X.bones(), 172, 40, 78, view=1.1, turn=-0.3, w=96))
    S("mural_70", "#8a4a3a", "brick", bare, *[lit(X.stencil, X.head("hood", False, f), x, 44, 72, c, 0.45, second="#f0ece4", view=1.0, turn=a) for x, c, a, f in ((48, "#17151c", 0.5, 1), (128, "#c8302a", 0.0, 2), (208, "#17151c", -0.5, 3))])
    S("mural_71", BRICK, "brick", bare, D(X.chrome, "ERK", 48, 13, 160, 50))


# ---------------------------------------------------------------- the blind end of a house, 14 x 14 m. One for every city, then those anybody may have
def gables():
    k = dict(w=224, h=224)
    G = lambda i, *a, **q: scene("gable_%d" % i, *a, **q, **k)
    G(0, BRICK, "brick", D(X.ghost, [("DRY", 24, 46, 13, 48), ("GOODS", 82, 46, 12, 22), ("BOOTS", 142, 26, 7, 50), ("& ROPE", 176, 26, 7, 50)], "#f4e4c4", "#2a4a44", 0.75))
    G(1, PALE, "plaster", D(X.heights, "#f4dcb0", "#6a2a24", ("#ecb07a", "#d8784a", "#a83c34"), 9, 26), D(disc, 154, 68, 34, "#fff0c8"))
    G(2, BRICK, "brick", leaves("#58b8d8", "#1c6a4a", "#3aa86a", "#f08ab0"), D(C.parrot, 112, 104, 3.6))
    G(3, BRICK, "brick", bare, pasted(X.head("bald", False, 5), 112, 112, 214, turn=0.45, w=176, cell=9), T(28, 180, 90, 18, "#d83a5a", 3))
    G(4, BRICK, "brick", fill("#14242c"), lit(X.engrave, X.hand((0, 0, 0, 0)), 112, 128, 210, "#e8e4d0", 9, w=224, view=1.42), lambda t: [t.rect(int(x), int(y), 2, 12, "#7ab0c0") for x, y in zip(t.r.uniform(0, 222, 70), t.r.uniform(0, 212, 70))])
    G(5, PALE, "plaster", fill("#f4ece4"), D(disc, 112, 100, 84, "#ffd83a"), lit(X.torn, X.head("crop", True, 1), 112, 112, 224, "#f0288a", "#20b8d8", "#1c1034", view=1.12, at=(0, -0.05), turn=-0.4))
    G(6, PALE, "plaster", glass("#2a7ab8", "#e8b83a", "#c8502a", "#3aa890", "#f0e0c0", size=30), D(C.dragon, 118, 116, 3.0, c="#e8483a"))
    G(7, "#94503e", "brick", bare, D(X.rider, 100, 172, 4.1, "#17151c", 0.5, w=8), D(disc, 94, 57, 8, "#d83028"))
    G(8, PALE, "plaster", fill("#1c5a5a"), lit(X.facet, X.head("crop", False, 4), 112, 112, 224, (("#14202c", "#1c3440"), ("#7a2a3a", "#a83a3a"), ("#e8703a", "#d8a03a"), ("#f8d890", "#fff4dc")), 15, None, view=1.12, at=(0, -0.05), turn=0.55))
    G(9, BRICK, "brick", leaves("#f8c060", "#1c6a5a", "#2a9a7a", "#e8406a"), D(C.hummingbird, 106, 106, 3.3))
    G(10, BRICK, "brick", sun("#e8743a", "#f8a850", "#ffe0a0", x=0.5, y=0.4), D(C.magpie, 108, 122, 3.6, -1))
    G(11, PALE, "plaster", fill("#e8b04a"), D(disc, 112, 96, 92, "#c83a2a"), lit(X.levels, X.head("long", False, 3), 112, 112, 224, ("#1c1024", "#4a1c34", "#8a3c34", "#d8804a", "#f8d090"), view=1.15, at=(0, -0.08), turn=-0.5))
    G(12, PALE, "plaster", rays("#7a2a8a", "#9a3aa0", x=0.5, y=0.45), D(C.skull, 112, 108, 3.9))
    G(13, PALE, "plaster", fill("#c8bca0"), lit(X.dabs, X.head("bun", False, 2), 112, 116, 224, ("#1c2440", "#3a5a8a", "#8a5a7a", "#e0a080", "#fff0d8"), 3200, 10, view=1.2, at=(0, 0.05), turn=0.6))
    G(14, BRICK, "brick", fill("#17151c"), lit(X.engrave, X.head("afro", False, 3), 112, 118, 224, "#f4ece0", 8, view=1.22, at=(0, 0.1), turn=-0.45))
    G(15, BRICK, "brick", fill("#e8dcc0"), D(disc, 112, 112, 100, "#d83028"), lit(X.halftone, X.bones(), 112, 116, 212, "#17151c", 7.0, view=1.15, turn=0.5))
    G(16, PALE, "plaster", D(X.mirrored, "#eef0ec", ("#12285a", "#2a5aa8", "#7aa0d0", "#e0b040"), 60))
    G(17, BRICK, "brick", fill("#17141a"), lit(X.levels, X.head("hood", False, 1), 112, 112, 224, ("#241a20", "#7a2418", "#e8582a", "#ffb03a", "#fff4c0"), view=1.15, at=(0, -0.05), turn=0.6))
    G(18, PALE, "plaster", D(X.stitch, ("#..##..#", ".o##o.x.", "..oo..x#", "#x..x#..", ".#oo#.xx", "..##..o."), (None, "#c8482a", "#f0dcb0", "#1c4a44", "#e8a83a"), 7), D(disc, 112, 104, 90, "#f0dcb0"), lit(X.levels, X.head("afro", False, 3), 112, 118, 212, ("#140c14", "#3a1c1c", "#6a3424", "#a85c34", "#e8a860"), view=1.25, at=(0, 0.1), turn=0.4))
    G(19, PALE, "plaster", D(X.folds, "#f4ece4", "#2a4ad8", 13), D(disc, 112, 112, 62, "#ff5a4a"))
    G(20, PALE, "plaster", lambda t: C.totem(t, ("#e8483a", "#f8e8c8", "#1c2a4a", "#38a8a0"), 0, 224, 0, 224))
    G(21, BRICK, "brick", lambda t: C.totem(t, ("#f0b83a", "#2a2440", "#e85a8a", "#f8f0e0", "#3a7ac8"), 44, 180, 6, 218))
    G(22, "#9a5a44", "brick", bare, D(X.moth, 112, 118, 2.15, "#f0ece4", "#e8b03a"))
    G(23, BRICK, "brick", bare, lit(X.stencil, X.bones(), 112, 112, 210, "#17151c", 0.45, second="#f0ece4", view=1.15, turn=-0.4))
    G(24, PALE, "plaster", glass("#e83a6a", "#38a8c8", "#ffd83a", "#5a3a9a", "#f8f0e0", "#3aa86a", size=34), D(C.eye, 112, 110, 3.6))
    G(25, PALE, "plaster", D(X.bands, [(40, -20), (40, 90), (112, 150), (180, 150), (244, 150)], ("#1c3a5a", "#2a8a8a", "#f4e0a8", "#f0983a", "#d8402a"), 17, "#f0e8d8"))
    G(26, PALE, "plaster", fill("#f0a8b0"), lit(X.levels, X.hand((0, 0, 1, 1), 0.1), 112, 124, 214, ("#1c2a6a", "#e8403a", "#f8d8c0"), view=1.42))
    G(27, PALE, "plaster", D(X.dazzle, "#f4f0e8", "#17151c", 14, (0.5, 0.45), 14.0))
    G(28, PALE, "plaster", D(X.plans, "#1c3a7a", "#dce8ff"))
    G(29, "#a8604a", "brick", bare, *[D(X.rider, 60 + (k % 2) * 100, 62 + k // 2 * 68, 1.9, "#f0ece4" if k == 3 else "#17151c", k * 0.9, w=4) for k in range(6)])
    G(30, BRICK, "brick", fill("#f0e4cc"), lit(X.facet, X.head("cap", False, 0), 112, 116, 224, (("#2a1440", "#1c2a5a"), ("#2a6a8a", "#8a2a6a"), ("#e84a4a", "#38a890"), ("#ffc84a", "#f8b0a8"), ("#fff0c0", "#ffd8c0")), 10, None, view=1.15, turn=-0.5))
    G(31, PALE, "plaster", D(X.blocks, ("#17151c", "#f0e8d8", "#d83a2a", "#8ab0b8"), 56))
    G(32, "#c8b490", "plaster", bare, D(X.serpent, "#1c1c28", "#e8c040", "#e8402a", thick=20, waves=1.5))
    G(33, BRICK, "brick", bare, *[pasted(X.head(h, False, k * 4), 112, 56 + k * 112, 106, turn=0.05, w=212, view=0.40, at=(0, 0.02), cell=6) for k, h in enumerate(("crop", "long"))])
    G(34, BRICK, "brick", leaves("#1c3a4a", "#1c6a4a", "#2a9a6a", "#58b86a"), D(C.tiger, 112, 112, 3.2))
    G(35, PALE, "plaster", rays("#38a8b0", "#58c0c0", x=0.5, y=0.5), D(C.dog, 112, 116, 3.7, 1, "#c88a4a"))
    G(36, PALE, "plaster", sun("#4a2a7a", "#e84a7a", "#ff9a5a", "#ffe08a", x=0.5, y=0.35), lit(X.levels, X.head("cap", True, 1), 112, 116, 224, ("#1c1030", "#5a1c5a", "#c83a6a", "#ff8a5a", "#ffe8a0"), view=1.2, turn=0.45))
    G(37, "#c8784a", "plaster", fill("#2a5a6a"), lit(X.levels, X.head("crop", False, 5), 112, 116, 224, ("#4a5a60", "#8a9494", "#c0c0b8", "#e4e0d4", "#ffffff"), view=1.15, at=(0, -0.05), turn=-0.5))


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
    A(35, "right", "#e87a2a", "#fff4d8", "MOTO!", "2 SEATS, 2 HELMETS", C.moto, s=1.6, accent="#ffe07a")
    A(36, "loud", "#8a3ad8", "#ffffff", "K-LEGS", "DEBUT ALBUM: LACTIC", lambda t, x, y, s: [C.person(t, x + k * 58, y, s, hair=h, shirt=c, skin="#f0c8a0") for k, h, c in ((-1, "#38e8ff", "#ffffff"), (1, "#ffe83a", "#ffffff"), (0, "#ff5ac8", "#2a2a3a"))], s=1.3, accent="#ff8ad8")
    A(37, "mini", "#e0e4ec", "#2a3448", "OFFICE", "LIVE. LAUGH. LOG IN.", C.chair, s=1.6)
    A(60, "right", "#1c5a48", "#fff0d0", "MICRO/FLAT", "BED OR DOOR. CHOOSE.", lambda t, x, y, s: C.key(t, x, y, s, c="#f0b83a"), accent="#e8d08a")
    A(61, "loud", "#2a7ac8", "#ffffff", "AIR CON", "BRING A SWEATER", C.fog, s=1.6, accent="#c8f0ff")
    A(62, "left", "#e8a02a", "#5a1c3a", "STAIRS", "PART OF THE COMMUTE", lambda t, x, y, s: C.shoe(t, x, y, s, c="#e8483a"), accent="#ffe8a8")
    A(63, "loud", "#c8382a", "#ffffff", "ASCENSOR", "UP, IF IT FEELS OK", C.tram, s=1.4, accent="#ffb05a")
    A(64, "sky", "#e87a6a", "#ffffff", "VALET", "WE PARK YOUR BIKE", C.scooter, s=1.7, accent="#6a3a7a")
    A(65, "mini", "#e0f0d0", "#1c4a2a", "GREEN 6", "SIX GREENS. NO JOY.", lambda t, x, y, s: C.bottle(t, x, y, s, c="#5aa83a"), s=1.5)
    A(66, "type", "#8a2a24", "#ffe8c0", "ALL ROADS/LEAD HERE", "MOST ARE DUG UP", None, accent="#ffc86a")
    A(67, "left", "#d8a04a", "#3a1c1c", "2 WHEELS", "PARKED SINCE 1987", lambda t, x, y, s: C.scooter(t, x, y, s, c="#c8301c"), s=1.8, accent="#fff0c8")


def tile(t, x, y, s):
    for i in range(3):
        for j in range(3):
            q = Pen(t, x + (i - 1) * 16 * s, y + (j - 1) * 16 * s, s)
            q.p("#f0f4f8", (-7.6, -7.6), (7.6, -7.6), (7.6, 7.6), (-7.6, 7.6), line=1)
            C.flower(t, q.x, q.y, s * 0.62, 1, ("#2a5ab0", "#e8a83a", "#3a9a8a")[(i + j) % 3], "#1c3a7a")


# ---------------------------------------------------------------- building sites, 8 x 3 m of boards with everybody's posters on
def prints():
    """What gets fly-posted: each paints a sheet of paper of any size."""

    def under(paint, word, c="#17151c", ink="#ffffff"):
        def f(p):
            paint(p)
            n = max(14, p.h // 5)
            p.rect(0, p.h - n, p.w, n, c)
            say(p, word, p.w // 2, p.h - n + (n - 14) // 2, ink, 2)

        return f

    def who(how, hair, face_, bg, *a, shades=False, view=0.95, turn=0.3, **k):
        return lambda p: (flat(p, bg), lit(how, X.head(hair, shades, face_), p.w // 2, p.h // 2, p.h, *a, w=p.w, view=view, turn=turn, **k)(p))

    pic = lambda what, bg: lambda p: (flat(p, bg), what(p, p.w / 2, p.h * 0.42, p.w / 58))
    return {
        "face": who(X.halftone, "cap", 1, "#ece6d8", "#17151c", 4.4), "pink": under(who(X.levels, "crop", 3, "#f0c83a", ("#1c1c5a", "#e8307a", "#f0c83a"), shades=True), "NITE", "#1c1c5a"), "red": under(who(X.halftone, "bald", 4, "#e8402a", "#17151c", 4.4, turn=-0.4), "LOUD"),
        "nein": D(X.types, "#f0e8d8", "#17151c", "#e8402a", "NO", (22, 30, 16)), "fest": D(X.types, "#2a5ae0", "#f4f0e8", "#ffd83a", "FEST", (26, 18)), "gig": under(D(X.dazzle, "#f4f0e8", "#17151c", 7, (0.5, 0.4), 5.0), "HUM"),
        "sea": under(D(X.ridges, ("#f8c890", "#f0a080"), ("#c85a5a", "#6a2a5a", "#241434"), (0.6, 0.35, 0.18, "#fff0d0")), "AWAY", "#241434"), "form": D(X.blocks, ("#e8402a", "#f0b03a", "#1c3a5a", "#f0e8d8", "#38988a"), 27), "road": under(D(X.bands, [(-6, 60), (20, 60), (40, 20), (90, 20)], ("#e8703a", "#f4d890", "#2a8a8a"), 8, "#f4ecdc"), "TOUR", "#2a8a8a"),
        "bone": lambda p: (flat(p, "#17151c"), lit(X.engrave, X.bones(), p.w // 2, p.h // 2, p.h, "#e8e0d0", 4.4, w=p.w, view=1.2, turn=0.4)(p)), "hand": lambda p: (flat(p, "#38a898"), lit(X.levels, X.hand((0, 0, 1, 1), 0.1), p.w // 2, int(p.h * 0.56), p.h, ("#17151c", "#e8503a", "#f8e0c8"), w=p.w, view=1.45)(p)), "moth": under(lambda p: (flat(p, "#4a1c3a"), X.moth(p, p.w / 2, p.h * 0.42, p.w / 116, "#f0dcb0")), "MOTH", "#f0dcb0", "#4a1c3a"),
        "cat": under(pic(C.cat, "#5a3a8a"), "LOST"), "shoe": under(pic(C.shoe, "#f0a878"), "WALK"), "chair": under(pic(C.chair, "#e8e4dc"), "SIT"),
    }  # fmt: skip


def hoardings():
    stock = prints()
    rows = [  # what hangs where: 54 x 74 unless it says otherwise
        ("face", "nein", "sea", "cat"), ("pink",) * 4, (("bone", 116, 84), "gig", "road"), ("form", "hand", "red", "shoe"), (("face", 78, 84),) * 3, ("moth", "moth", ("fest", 116, 84)), ("chair", "road", "gig", "nein"), ("red", "red", "hand", "hand"),
    ]  # fmt: skip
    for i, c in enumerate(("#2a5a7a", "#8a7a5a", "#4a6a4a", "#7a3a4a", "#5a5a68", "#a8743a", "#2a6a6a", "#6a4a7a")):
        name = "hoard_%d" % i
        t = new(256, 96, c, name)
        mul(t, 1 + 0.09 * cloud(t.r, 96, 256, 6))
        t.noise(5)
        for x in range(0, 256, 40):
            mul(t, 0.6, box(t, x, 0, 2, 96))
            mul(t, 1.15, box(t, x + 2, 0, 1, 96))
        at = 5
        for k, q in enumerate(rows[i]):
            kind, w, h = q if isinstance(q, tuple) else (q, 54, 74)
            x, y = at + int(t.r.integers(-2, 3)), (92 - h) // 2 + int(t.r.integers(-2, 4))
            at += w + 8
            t.rect(x - 3, y + 5, w, h, ("#d8d0c0", "#c85a4a", "#5a8a9a")[k % 3])  # last month's is still there underneath
            t.rect(x + 2, y + 2, w, h, "#000000", mix=0.35)
            p = new(w, h, c, name + kind + str(k))
            stock[kind](p)
            mul(p, 1 + 0.09 * cloud(p.r, h, w, 4))
            old = t.a[y : y + h, x : x + w].copy()
            gone = (cloud(p.r, h, w, 6) > 0.78) & (p.r.random() < 0.6)
            t.a[y : y + h, x : x + w] = np.where(gone[..., None], old * 0.9 + 18, p.a)
            if t.r.random() < 0.5:  # a corner somebody has pulled at
                q = int(t.r.integers(8, 20))
                put(t, poly(t, [(x + w, y), (x + w - q, y), (x + w, y + q)]), c)
        for _ in range(2):
            tag(t, int(t.r.integers(4, 190)), int(t.r.integers(30, 70)), int(t.r.integers(30, 50)), int(t.r.integers(8, 14)), ["#f4f0ec", INK, "#ff3a7a", "#38e8d8"][t.r.integers(4)], 1.8)
        foot(t, 18, 0.4)
        keep(t, name)


# ---------------------------------------------------------------- the lane: brick that nobody has seen for twenty years, 8 x 4.2 m
def lanes():
    c = ["#ff4a8a", "#38e8d8", "#ffd83a", "#8a5af0", "#ff7a2a", "#5ae05a", "#f0f0f0", "#2a6af0"]
    slab = lambda x, y, w, h, f: lambda t: (f(q := new(w, h, "#f0c83a", t.name + str(x))), t.a.__setitem__((slice(y, y + h), slice(x, x + w), slice(0, 3)), q.a[..., :3]))
    walls = [  # what went up last, on top of twenty years of everybody else; then what the door says, if there is one
        ((D(X.chrome, "NEK", 6, 26, 84, 44, thick=14, halo="#ff4a8a"), pasted(X.head("cap", False, 1), 208, 60, 96, w=78)), "ESPRESSO"),
        ((D(X.wildstyle, "KROM", 14, 18, 150, 54, (c[1], c[7], c[6])), lit(X.stencil, X.bones(), 214, 66, 90, INK, 0.45, view=1.15, second="#f0ece4", turn=-0.4)), ""),
        ((slab(0, 14, 92, 84, D(X.dazzle, "#f4f0e8", "#17151c", 10, (0.5, 0.5), 8.0)), D(X.hose, HAND, "ERK", 162, 26, 84, 40, c[4], 6)), "NOODLES"),
        ((slab(8, 10, 128, 88, lit(X.levels, X.head("long", False, 3), 64, 44, 88, ("#1c1034", "#5a1c6a", "#e8407a", "#ffd0a0"), w=128, view=0.8, turn=0.4)), W("SOAP", 200, 50, 5, c[2], c[0], halo="#f4f0ec")), ""),
        ((D(X.wildstyle, "ZED", 4, 24, 88, 50, (c[2], c[0], INK), thick=11), D(X.moth, 208, 62, 0.8, "#f0ece4", c[4])), "RECORDS"),
        ((slab(0, 8, 256, 80, D(X.bands, [(-10, 64), (70, 64), (116, 20), (180, 20), (266, 20)], ("#1c3a5a", "#2a8a8a", "#f4e0a8", "#f0983a", "#d8402a"), 11, "#e8dcc8")), D(X.rider, 66, 70, 1.5, INK, 0.6), T(150, 60, 80, 22, INK, 3)), ""),
        ((pasted(X.hand((0, 0, 1, 1)), 46, 58, 92, w=80, view=1.4), pasted(X.head("bald", False, 4), 212, 58, 92, w=76, turn=-0.4)), "BAR"),
        ((D(X.roller, "NEVER MIND", 10, 18, 236, 52, "#f0ece4", 9), D(X.serpent, "#2a8a5a", "#f0b03a", "#f0e8d8", thick=9, waves=2.5)), ""),
        ((slab(4, 8, 88, 88, D(X.blocks, ("#e8402a", "#f0b03a", "#1c3a5a", "#f0e8d8", "#38988a"), 22)), D(X.chrome, "ZOT", 162, 26, 82, 44, thick=13, tint="#ffc83a")), "VINYL"),
        ((slab(0, 6, 256, 88, D(X.ridges, ("#f8c070", "#f0905a", "#e06a50"), ("#b84a50", "#7a2a50", "#3c1840"), (0.6, 0.36, 0.22, "#fff0c0"), 2.6)), D(X.rider, 60, 74, 1.3, "#180c24", 0.2), D(X.rider, 128, 78, 1.3, "#180c24", 1.4), D(X.rider, 196, 74, 1.3, "#180c24", 2.4)), ""),
        ((pasted(X.head("afro", False, 3), 48, 56, 96, w=84, turn=0.4), D(X.wildstyle, "OMA", 160, 24, 84, 48, (c[5], c[7], INK), thick=11)), "PHO"),
        ((slab(10, 8, 110, 90, lambda t: (flat(t, "#17151c"), lit(X.engrave, X.bones(), 55, 44, 90, "#f0ece4", 5, w=110, view=1.15, turn=0.4)(t))), D(X.hose, HAND, "TROZ", 134, 22, 108, 44, c[1], 6)), ""),
        ((D(X.roller, "WHY", 6, 26, 86, 48, "#e8402a", 10), slab(160, 10, 90, 90, D(X.folds, "#f0e8d8", "#2a4ad8", 9))), "TOASTIES"),
        ((slab(136, 8, 116, 90, lit(X.levels, X.head("crop", True, 1), 58, 45, 90, ("#1c4a4a", "#2a8a7a", "#f0703a", "#ffe8b0"), w=116, view=0.85, turn=-0.4)), D(X.chrome, "HEFT", 6, 22, 122, 48, thick=13)), ""),
    ]  # fmt: skip
    for i, (last, door) in enumerate(walls):
        name = "s_lane%d" % (i + 1)
        t = wall(name, "#5a4038", "brick", 256, 128)
        u = wall(name, "#5a4038", "brick", 256, 128)
        for k in range(14):
            x, y, w = int(t.r.integers(-10, 230)), int(t.r.integers(4, 108)), int(t.r.integers(24, 60))
            if t.r.random() < 0.3:
                t.rect(x, y, w, w // 2, c[t.r.integers(8)], mix=0.7)
            else:
                tag(t, x, y, w, w // 3, c[t.r.integers(8)], 2)
        for f in last:
            f(t)
        for _ in range(3):
            tag(t, int(t.r.integers(4, 190)), int(t.r.integers(84, 106)), 40, 12, ["#ffffff", INK][t.r.integers(2)], 1.8)
        k = u.a[..., :3].mean(2)
        t.a[..., :3] *= (1 + (k / k.mean() - 1) * 0.5)[..., None]
        if door:
            t.rect(100, 46, 52, 82, "#241c1a")
            t.rect(106, 56, 40, 42, "#ffcf86", GLOW + 40)
            mul(t, 0.8, box(t, 106, 98, 40, 26))
            t.rect(106, 78, 40, 3, "#241c1a", 255)
            n = len(door) * 12 + 6
            t.rect(128 - n // 2, 26, n, 19, "#14101c")
            say(t, door, 128, 28, "#ffe06a", 2, GLOW)
            t.circle(118, 88, 5, "#241a20", alpha=210)
            t.rect(113, 90, 11, 8, "#241a20", 210)
        foot(t, 18, 0.4)
        out(t, name)


# ---------------------------------------------------------------- small pictures share a sheet, so a whole street of them is drawn in one go
SHEETS = {  # size, then for each kind: where it starts, how many to a row, the size of one. SHEET in city.gd reads them back
    "hoard_sheet": (256, 344, {"hoard": (0, 0, 2, 128, 48), "shutter": (0, 192, 3, 78, 38)}),
    "throw_sheet": (288, 296, {"throw": (0, 0, 2, 144, 56), "tag": (0, 224, 6, 48, 24)}),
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
