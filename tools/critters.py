"""Things to paint on walls and billboards, all drawn for this game. Each is a function (t, x, y, s, flip) that draws round x, y;
at size 1 it is about 50 texels wide and 40 high. Pen turns its measurements into places on the canvas."""

import numpy as np

from walls_tex import INK, cloud, ellipse, put
from texlib import rgb


def poly(t, pts):
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    x, y = x + 0.5, y + 0.5
    m = np.zeros((t.h, t.w), bool)
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if ay != by:
            m ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
    return m


def shift(m, dx, dy):
    o = np.zeros_like(m)
    h, w = m.shape
    o[max(0, dy) : h + min(0, dy), max(0, dx) : w + min(0, dx)] = m[
        max(0, -dy) : h - max(0, dy), max(0, -dx) : w - max(0, dx)
    ]
    return o


def grow(m, r):
    o = m.copy()
    n = int(np.ceil(r))
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            if dx * dx + dy * dy <= r * r + 0.3:
                o |= shift(m, dx, dy)
    return o


def shape(t, m, c, line=INK, w=2):
    if line:
        put(t, grow(m, w), line)
    put(t, m, c)


def curve(t, pts, c, w=2.0):
    p = np.array(pts, float)
    m = np.zeros((t.h, t.w), bool)
    k = np.linspace(0, 1, 160)
    n = len(p) - 1
    b = np.zeros((160, 2))
    f = 1
    for i in range(n + 1):
        b += (f * k**i * (1 - k) ** (n - i))[:, None] * p[i]
        f = f * (n - i) // (i + 1)
    for x, y in b:
        if 0 <= x < t.w and 0 <= y < t.h:
            m[int(y), int(x)] = True
    put(t, grow(m, w / 2), c)


class Pen:
    ink = False  # True: black and white line work, whatever colours are asked for

    def __init__(self, t, x, y, s=1.0, flip=1):
        self.t, self.x, self.y, self.s, self.f = t, x, y, s, flip

    def c(self, color):
        if not Pen.ink:
            return color
        return "#f0ece4" if rgb(color).mean() > 70 else INK

    def at(self, p):
        return self.x + self.f * p[0] * self.s, self.y + p[1] * self.s

    def e(self, x, y, rx, ry, color, turn=0.0, line=2):
        """An ellipse."""
        cx, cy = self.at((x, y))
        m = ellipse(self.t, cx, cy, max(rx * self.s, 0.5), max(ry * self.s, 0.5), turn * self.f)
        shape(self.t, m, self.c(color), INK if line else None, line)

    def p(self, color, *pts, line=2):
        """A shape with corners."""
        shape(self.t, poly(self.t, [self.at(q) for q in pts]), self.c(color), INK if line else None, line)

    def l(self, color, w, *pts, line=0):
        """A stroke that bends towards the points between its ends."""
        q = [self.at(p) for p in pts]
        if line:
            curve(self.t, q, INK, w * self.s + 2 * line)
        curve(self.t, q, self.c(color), max(1, w * self.s))

    def eye(self, x, y, r=2.4, color="#ffffff"):
        self.e(x, y, r, r, color, line=1)
        self.e(x + r * 0.3, y, r * 0.5, r * 0.5, INK, line=0)


# ---------------------------------------------------------------- animals
def armadillo(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    q.l("#b89a88", 3, (-17, 4), (-26, 8), (-34, 13), line=2)
    for k in (-9, -3, 7, 12):
        q.p("#b89a88", (k, 6), (k + 5, 6), (k + 4, 16), (k, 16))
    q.e(16, 3, 9, 5.5, "#c8a896", 0.3)
    q.e(13, -4, 2.4, 5, "#e8b8a8", 0.4)
    q.e(-2, 0, 17, 12, "#d8b8a0")
    for k in range(6):
        q.l("#7a5a50", 1.6, (-12 + k * 4, -10 + abs(k - 2.5)), (-9 + k * 4, 0), (-12 + k * 4, 10 - abs(k - 2.5)))
    q.eye(18, 1, 1.8)
    q.e(24.5, 5.5, 1.4, 1.2, "#5a3a3a", line=0)


def bat(t, x, y, s, f=1, c="#3a2450"):
    q = Pen(t, x, y, s, f)
    for k in (-1, 1):
        q.p(c, (0, -3), (k * 8, -9), (k * 20, -7), (k * 26, 3), (k * 18, 1), (k * 13, 6), (k * 8, 2), (0, 6), line=1)
    q.e(0, 0, 4, 6, c, line=0)
    q.p(c, (-4, -4), (-3, -10), (0, -5), (3, -10), (4, -4), line=0)
    for k in (-1.5, 1.5):
        q.e(k, -2.6, 0.9, 0.9, "#ffe83a", line=0)


def javelina(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    for k in (-13, -7, 6, 11):
        q.p("#4a3a40", (k, 6), (k + 4, 6), (k + 3, 17), (k, 17))
    q.e(-1, 0, 18, 11, "#6a545a")
    for k in range(9):
        q.l("#a88a88", 1.2, (-14 + k * 3.4, -10 + (k - 4) ** 2 * 0.2), (-16 + k * 3.4, -15 + (k - 4) ** 2 * 0.2))
    q.l("#f0e0d0", 2.4, (7, -9), (11, -2), (8, 8))
    q.p("#6a545a", (10, -9), (20, -5), (28, 1), (28, 7), (16, 9), (9, 6))
    q.e(28, 4, 2.2, 4, "#e8a0a0")
    q.p("#8a6a70", (10, -8), (9, -15), (15, -9))
    q.p("#ffffff", (21, 8), (23.5, 13), (25, 7.5), line=1)
    q.eye(17, -2.5, 1.8, "#ffd83a")


def parrot(t, x, y, s, f=1, body="#3ab84a", head="#e8302a", wing="#1c8a5a"):
    q = Pen(t, x, y, s, f)
    q.l("#6a4a2a", 3, (-24, 15), (0, 12), (26, 17), line=2)
    for k, c in enumerate((wing, "#2a6ac8", body)):
        q.p(c, (-4 + k, 8), (-13 + k * 4, 30 - k * 3), (-7 + k * 4, 31 - k * 3), (3 + k, 8), line=1)
    q.e(0, -1, 9, 15, body, 0.2)
    q.e(-3, 2, 6, 12, wing, 0.35)
    for k in range(3):
        q.l("#a8e05a", 1.4, (-7 + k * 1.6, -2 + k * 5), (-3, 0 + k * 5), (0, -3 + k * 5))
    q.e(6, -15, 8, 7.5, head)
    q.p("#f0d8a0", (12, -18), (19, -14), (16, -7), (11, -11), line=1)
    q.eye(8.5, -16.5, 2.4)
    for k in (1, 6):
        q.l("#e8a83a", 2, (k, 12), (k + 1, 16))


def beaver(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    q.e(-21, 11, 12, 5.5, "#5a3a2c", -0.4)
    for k in range(4):
        q.l("#8a604a", 1, (-29 + k * 4, 12 - k * 2), (-23 + k * 4, 16 - k * 3))
    q.e(-2, 5, 13, 14, "#9a6240")
    q.e(1, 8, 8, 10, "#c89468", line=0)
    q.e(3, -12, 11, 10, "#9a6240")
    for k in (-5, 11):
        q.e(k, -20, 3, 3, "#7a4a30", line=1)
    q.e(6, -8, 7, 5, "#d8a880", line=1)
    q.e(7, -12, 2.4, 1.8, INK, line=0)
    q.p("#ffffff", (4, -4), (9, -4), (9, 1.5), (4, 1.5), line=1)
    q.eye(1, -14, 2)
    q.eye(10, -14, 2)
    for k in (-8, 7):
        q.e(k, 19, 6, 2.6, "#5a3a2c")


def bagel(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    q.e(0, 0, 13, 11, "#d8924a")
    q.e(-1, -2, 10, 7, "#f0b468", line=0)
    q.e(0, 0, 4, 3.4, "#7a4424", line=1)
    for a in np.arange(0, 6.2, 0.42):
        q.e(np.cos(a) * (8 + (a * 7) % 2), np.sin(a) * 6.4, 1.1, 0.7, "#fff4d0", a, line=0)


def squirrel(t, x, y, s, f=1, c="#c86a34"):
    q = Pen(t, x, y, s, f)
    q.l(c, 11, (-5, 14), (-26, 14), (-24, -18), (-12, -18), line=2)
    q.l("#f0a060", 5, (-7, 13), (-25, 12), (-23, -15), (-13, -17))
    q.e(0, 6, 9, 11, c, 0.2)
    q.e(3, 8, 5, 8, "#f8dcb8", 0.2, line=0)
    q.e(7, -9, 8, 6.6, c, 0.15)
    q.p(c, (2, -14), (2, -22), (7, -15))
    q.e(14, -6.6, 1.4, 1.2, INK, line=0)
    q.eye(8.6, -10.5, 2)
    q.e(13, 3, 4, 4.6, "#8a5a2a")
    q.e(13, 0, 4.6, 2, "#5a3a1c", line=1)
    q.e(4, 17, 7, 2.6, c)


def salmon(t, x, y, s, f=1, body="#f07a6a", back="#5a7a8a"):
    q = Pen(t, x, y, s, f)
    q.p(body, (-17, 0), (-29, -9), (-25, 0), (-29, 9))
    q.p(back, (-4, -8), (2, -15), (7, -8))
    q.p(body, (-3, 7), (-7, 13), (4, 8))
    q.e(0, 0, 20, 8.6, body)
    q.e(-1, -4, 17, 4.4, back, line=0)
    q.e(0, 4, 15, 2.6, "#f8dcc8", line=0)
    for k in range(7):
        q.e(-12 + k * 4, -4 + k % 2 * 1.6, 0.9, 0.9, INK, line=0)
    q.l("#7a3a3a", 1.4, (10, -6), (13, 0), (10, 6))
    q.eye(15, -2, 2)


def octopus(t, x, y, s, f=1, c="#e85a8a"):
    q = Pen(t, x, y, s, f)
    for k in range(-3, 4):
        q.l(c, 4.2, (k * 3, 4), (k * 7, 16), (k * 10, 6 + abs(k) * 2), (k * 9 + 4, 20 - abs(k) * 4), line=2)
        for j in range(3):
            q.e(k * (4.6 + j * 1.7), 9 + j * 1.4 - abs(k) * 0.5, 0.9, 0.9, "#ffd0e0", line=0)
    q.e(0, -8, 12, 13, c)
    q.e(-4, -14, 4, 5, "#ff9ac0", line=0)
    for k in (-4.5, 4.5):
        q.eye(k, -4, 3)
    q.l(INK, 1.4, (-3, 2), (0, 4), (3, 2))


def kaiju(t, x, y, s, f=1, c="#3a9a6a"):
    q = Pen(t, x, y, s, f)
    q.l(c, 8, (-6, 14), (-22, 20), (-32, 8), (-34, 14), line=2)
    for k in range(6):
        q.p("#ff5a8a", (-3 - k * 2.6, -22 + k * 7), (-11 - k * 2.6, -20 + k * 7), (-5 - k * 2.6, -13 + k * 7), line=1)
    for k in (-7, 6):
        q.p(c, (k - 5, 8), (k + 5, 8), (k + 6, 22), (k - 5, 22))
    q.e(-1, 4, 12, 15, c)
    q.e(3, 6, 7, 12, "#d8e8a0", line=0)
    for k in range(5):
        q.l("#8aa85a", 1, (-3, -2 + k * 4), (9, -2 + k * 4))
    q.p(c, (-6, -24), (4, -28), (19, -21), (19, -16), (8, -14), (2, -8), (-7, -9))
    q.p("#8a1c2a", (7, -15.5), (19, -17), (16, -11), (7, -11), line=1)
    for k in range(4):
        q.p("#ffffff", (8 + k * 3, -16.6), (10.4 + k * 3, -16.8), (9 + k * 3, -13.6), line=0)
    q.eye(6, -21, 2.4, "#ffe83a")
    q.l(c, 3.6, (8, -3), (16, -5), (17, 1), line=2)


def lucky(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    q.e(0, 9, 13, 12, "#fff4e8")
    q.l("#fff4e8", 6, (10, 4), (20, 0), (16, -16), line=2)
    q.e(16, -18, 4.4, 4.4, "#fff4e8")
    q.e(0, -9, 13, 10, "#fff4e8")
    for k in (-1, 1):
        q.p("#fff4e8", (k * 12, -12), (k * 11, -23), (k * 3, -17))
        q.p("#f07a8a", (k * 10.6, -14), (k * 10, -20), (k * 5, -17), line=0)
        q.l(INK, 1.5, (k * 8, -10), (k * 5.4, -13), (k * 3, -10))
        for j in (-1, 1):
            q.l(INK, 0.8, (k * 9, -6 + j), (k * 15, -6 + j * 2.4))
    q.e(0, -7, 1.6, 1.2, "#e8405a", line=0)
    q.l(INK, 1, (-3, -5), (-1, -3), (0, -6), (1, -3), (3, -5))
    q.l("#e8302a", 3, (-10, 0), (0, 5), (10, 0), line=1)
    q.e(0, 3.4, 2.6, 2.6, "#ffd83a", line=1)
    q.e(-3, 13, 6, 7, "#ffd83a", line=1)
    q.l("#b8801c", 1.4, (-3, 9), (-3, 17))


def dragon(t, x, y, s, f=1, c="#e8562a", belly="#f8d85a", wing="#2a7a9a"):
    q = Pen(t, x, y, s, f)
    q.p(wing, (-2, -4), (-8, -26), (-16, -20), (-26, -22), (-24, -12), (-30, -6), (-14, 2))
    for k in ((-16, -20), (-24, -12)):
        q.l(INK, 1, (-4, -3), k)
    q.l(c, 9, (12, -10), (0, 0), (8, 18), (-14, 16), (-26, 18), (-32, 6), line=2)
    q.l(belly, 3, (11, -8), (1, 1), (8, 16), (-12, 15))
    q.p(c, (6, -18), (12, -23), (22, -20), (29, -15), (28, -11), (18, -9), (8, -8))
    q.p("#f8f0d8", (9, -20), (3, -28), (13, -23), line=1)
    q.eye(15, -17.6, 2.2, "#ffe83a")
    q.e(26, -15.6, 1, 0.8, INK, line=0)
    for k in range(3):
        q.p("#ffffff", (18 + k * 3, -10.4), (20.4 + k * 3, -11), (19.4 + k * 3, -7.6), line=0)
    q.p(c, (-30, 8), (-37, 2), (-34, -3), (-28, 3))


def fox(t, x, y, s, f=1, c="#f0782a"):
    q = Pen(t, x, y, s, f)
    q.l(c, 9, (-9, 12), (-28, 14), (-26, -8), line=2)
    q.l("#fff4e8", 6, (-26.4, -4), (-26, -10))
    q.e(-2, 6, 11, 13, c)
    q.e(3, 9, 5, 9, "#fff4e8", line=0)
    for k in (0, 6):
        q.p("#3a2430", (k, 10), (k + 3.6, 10), (k + 3.4, 20), (k - 0.4, 20))
    q.p(c, (-6, -9), (-6, -25), (1, -19), (9, -19), (16, -25), (16, -9), (6, 2))
    q.p("#fff4e8", (-6, -9), (1, -9), (5, -4), (9, -9), (16, -9), (5.6, 2), line=0)
    for k in (-3.6, 13.6):
        q.p("#3a2430", (k - 1.4, -17), (k - (1.4 if k < 0 else -1.4), -22), (k + 2, -18), line=0)
    for k in (0, 10):
        q.l(INK, 1.7, (k - 2, -11), (k, -13), (k + 2, -11))
    q.e(5, -1, 1.8, 1.5, INK, line=0)


def hummingbird(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    q.p("#2a5ac8", (-4, 2), (-22, 16), (-17, 18), (-20, 22), (0, 8))
    q.p("#38c8b8", (0, -2), (-6, -26), (-14, -24), (-18, -16), (-8, 0))
    q.p("#8a5af0", (1, -3), (4, -25), (-3, -26), (-8, -14), (-4, 0), line=1)
    q.e(1, 1, 10, 6.4, "#1ca88a", 0.75 - 1.5)
    q.e(3, 3, 6, 4, "#f0f0d8", 0.75 - 1.5, line=0)
    q.e(8, -8, 5.6, 5.2, "#1ca88a")
    q.e(8, -4.6, 4, 2.6, "#ff3a8a", line=0)
    q.l(INK, 1.7, (13, -9), (22, -11), (31, -10))
    q.eye(9.6, -9, 1.7)


def magpie(t, x, y, s, f=1):
    """Coming for the helmet."""
    q = Pen(t, x, y, s, f)
    q.p(INK, (-10, 0), (-28, -6), (-30, 0), (-26, 6), (-10, 6))
    q.p("#f8f4ec", (-26, -4), (-31, -4), (-31, 5), (-25, 5), line=1)
    q.p("#26242e", (-4, -3), (-14, -24), (-24, -25), (-18, -16), (-20, -14), (-10, 2))
    q.p("#f8f4ec", (-6, -6), (-13, -19), (-16, -17), (-9, -3), line=0)
    q.p("#26242e", (4, -4), (10, -27), (2, -28), (-4, -20), (-5, -2))
    q.p("#f8f4ec", (1, -8), (5, -21), (1, -20), (-2, -8), line=0)
    q.e(0, 1, 13, 6.6, "#26242e", 0.12)
    q.e(-2, -3, 7, 2.6, "#f8f4ec", 0.12, line=0)
    q.e(13, 0, 6.4, 5.6, "#26242e")
    q.p("#e8ecf4", (18, -2), (30, 4), (17, 5), line=1)
    q.eye(14.6, -1.4, 2.2, "#e8402a")
    for k in (0, 5):
        q.l(INK, 2, (k, 7), (k + 5, 13), (k + 8, 12))


def axolotl(t, x, y, s, f=1, c="#f8a0c0"):
    q = Pen(t, x, y, s, f)
    q.l(c, 8, (4, 8), (-12, 18), (-26, 10), (-30, 0), line=2)
    for k in (-1, 1):
        for j in range(3):
            q.l("#e8306a", 3, (k * 11, -6 + j * 4), (k * 18, -14 + j * 8), (k * (23 - j), -13 + j * 9), line=1)
    q.e(0, 9, 9, 9, c)
    q.e(0, -3, 15, 11, c)
    for k in (-1, 1):
        q.l(c, 3, (k * 7, 12), (k * 13, 14), (k * 13, 19), line=2)
        q.e(k * 8, -5, 2.2, 2.2, INK, line=0)
        q.e(k * 8 + 0.6, -5.7, 0.8, 0.8, "#ffffff", line=0)
        q.e(k * 9, 0, 2.6, 1.5, "#ff6a9a", line=0)
    q.l(INK, 1.4, (-6, -1), (0, 5), (6, -1))


def gorilla(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    q.p("#2c3040", (-26, 22), (-23, 4), (-11, -4), (11, -4), (23, 4), (26, 22))
    q.e(0, 14, 12, 9, "#4a5066", line=0)
    q.e(0, -10, 14, 14, "#2c3040")
    q.e(0, -20, 9, 7, "#2c3040", line=0)
    for k in (-14, 14):
        q.e(k, -8, 2.6, 3.8, "#5a5e74", line=1)
    q.e(0, -8, 10, 9, "#6a6e84", line=0)
    q.e(0, -2, 8.6, 6, "#7e8298", line=1)
    q.l(INK, 2.4, (-9, -13), (0, -16), (9, -13))
    for k in (-4.4, 4.4):
        q.e(k, -10, 2, 1.8, "#ffb03a", line=1)
        q.e(k, -10, 0.9, 0.9, INK, line=0)
        q.e(k * 0.55, -4.6, 1.3, 1, INK, line=0)
    q.l(INK, 1.4, (-5, 0), (0, 2), (5, 0))


def tiger(t, x, y, s, f=1, c="#f09a2a"):
    q = Pen(t, x, y, s, f)
    for k in (-1, 1):
        q.e(k * 13, -15, 5, 5, c)
        q.e(k * 13, -15, 2.4, 2.4, "#f8d0a0", line=0)
    q.e(0, 0, 19, 17, c)
    q.e(0, 8, 11, 8, "#fff4e4", line=0)
    for k in (-1, 1):
        q.e(k * 7, -5, 5, 4.4, "#fff4e4", line=0)
        q.eye(k * 7, -4.6, 3, "#ffe83a")
        for j in range(3):
            q.l(INK, 2.2, (k * 18, -5 + j * 6), (k * 14, -4 + j * 5.4), (k * 12, -5 + j * 6))
        q.l(INK, 2, (k * 2, -16), (k * 5, -12))
        q.l(INK, 0.8, (k * 7, 8), (k * 22, 5 + k))
        q.l(INK, 0.8, (k * 7, 10), (k * 21, 12))
        q.p("#ffffff", (k * 3, 11), (k * 5.4, 11), (k * 4.2, 15), line=1)
    q.l(INK, 2.4, (0, -17), (0, -11))
    q.p("#e8605a", (-3.4, 2), (3.4, 2), (0, 6), line=1)
    q.l(INK, 1.6, (-6, 10), (0, 13), (0, 6), (0, 13), (6, 10))


def sardine(t, x, y, s, f=1, c="#8ab8d0"):
    q = Pen(t, x, y, s, f)
    q.p("#4a7a9a", (-20, 0), (-28, -7), (-25, 0), (-28, 7))
    q.p(c, (-22, 0), (-8, -6), (10, -6.4), (20, -2), (22, 0), (18, 4), (4, 6.4), (-10, 5))
    q.p("#2a5a8a", (-20, -1), (-8, -6), (10, -6.4), (16, -4), (0, -2), line=0)
    for k in range(6):
        q.l("#f0f8fc", 1, (-12 + k * 4, 0), (-10 + k * 4, 2), (-12 + k * 4, 4))
    q.l("#2a4a6a", 1.4, (12, -5), (10, 0), (12, 4))
    q.eye(16, -1.4, 1.9)


def pigeonish(t, x, y, s, f=1, c="#38a8b8"):
    """A bird cut out of three pieces of paper."""
    q = Pen(t, x, y, s, f)
    q.l(INK, 2, (0, 10), (0, 22))
    q.l(INK, 2, (6, 10), (6, 22))
    q.p(c, (-26, 8), (-14, -8), (6, -10), (16, 2), (8, 13), (-10, 13))
    q.p("#fff4e0", (-20, 5), (-10, -5), (2, -4), (6, 4), (-6, 8))
    q.e(14, -13, 9, 8.6, c)
    q.p("#ffd83a", (21, -15), (31, -11), (21, -8))
    q.eye(16, -14, 2.8)


def cat(t, x, y, s, f=1, c="#3a3448", phones=None):
    q = Pen(t, x, y, s, f)
    q.p(c, (-13, 22), (-10, 6), (10, 6), (13, 22))
    q.e(0, -3, 14, 12, c)
    for k in (-1, 1):
        q.p(c, (k * 13, -7), (k * 12, -20), (k * 3, -13))
        q.e(k * 5.4, -4, 3.6, 3, "#a8ff48", line=1)
        q.e(k * 5.4, -4, 0.9, 2.6, INK, line=0)
        q.l("#e8e0f0", 0.8, (k * 6, 2), (k * 19, 0))
        q.l("#e8e0f0", 0.8, (k * 6, 4), (k * 18, 6))
    q.e(0, 1, 1.7, 1.3, "#ff8aa8", line=0)
    if phones:
        q.l(phones, 3, (-14, -4), (-14, -24), (14, -24), (14, -4), line=1)
        for k in (-14, 14):
            q.e(k, -2, 4, 6, phones)


def dog(t, x, y, s, f=1, c="#d8a868"):
    q = Pen(t, x, y, s, f)
    q.p(c, (-12, 24), (-9, 6), (9, 6), (12, 24))
    q.p("#f8f8f8", (-6, 8), (6, 8), (0, 17), line=1)
    q.p("#c8302a", (-2, 9), (2, 9), (3, 22), (0, 25), (-3, 22), line=1)
    q.e(0, -5, 12, 12, c)
    for k in (-1, 1):
        q.e(k * 12, -5, 4, 9, "#8a5a34", k * -0.2)
        q.e(k * 4.6, -7, 1.7, 1.9, INK, line=0)
    q.e(0, 1, 6.4, 5, "#f8e8d0", line=1)
    q.e(0, -1.6, 2.6, 1.9, INK, line=0)
    q.e(1, 5.4, 2.2, 3, "#ff7a8a", line=1)


# ---------------------------------------------------------------- people, plants, other company
def saguaro(t, x, y, s, f=1, c="#3a8a5a"):
    q = Pen(t, x, y, s, f)
    for k, top in ((-1, -8), (1, -14)):
        q.l(c, 6, (0, 6), (k * 14, 6), (k * 14, 2), (k * 14, top), line=2)
        q.l("#7ac87a", 1.4, (k * 13, 2), (k * 13, top))
    q.l(c, 10, (0, 24), (0, -22), line=2)
    for k in (-3, 0, 3):
        q.l("#7ac87a", 1.2, (k, 23), (k, -21))
    for k in (-3, 1, 4):
        q.e(k, -27 + abs(k), 2, 2, "#ff8ac0", line=1)


def sunface(t, x, y, s, f=1, c="#ffc83a"):
    q = Pen(t, x, y, s, f)
    for a in np.arange(0, 6.2, 0.524):
        q.p("#f0702a", *[(np.cos(a + d) * r, np.sin(a + d) * r) for d, r in ((-0.2, 15), (0, 25), (0.2, 15))], line=1)
    q.e(0, 0, 16, 16, c)
    q.p("#f0a02a", *[(np.cos(a) * 15.6, np.sin(a) * 15.6) for a in np.arange(-1.4, 1.5, 0.2)], (2, 8), (4, 3), (0, 1), (2, -8), line=0)
    for k in (-6, 6):
        q.e(k, -3, 3, 2, "#ffffff", line=1)
        q.e(k, -3, 1.3, 1.6, INK, line=0)
    q.l("#c8302a", 2, (-6, 7), (0, 11), (6, 7))


def fog(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    lumps = ((-20, 5, 10, 7), (-9, -3, 11, 9), (5, -7, 13, 11), (19, 2, 11, 8), (0, 7, 24, 7))
    for k in lumps:
        q.e(*k, "#e8f0fc")
    for k in lumps:
        q.e(*k, "#e8f0fc", line=0)
    q.e(-1, 10, 21, 3, "#b8c8e0", line=0)
    for k in (-3, 9):
        q.l(INK, 1.6, (k - 3, -4), (k, -1), (k + 3, -4))
    q.e(3, 3, 2, 2.4, "#6a7a9a", line=1)


def heart(t, x, y, s, f=1, cols=("#e8302a", "#f08a24", "#f4d22a", "#3aa84a", "#2a5ac8", "#7a3aa8")):
    q = Pen(t, x, y, s, f)
    n = len(cols)
    for k, c in enumerate(cols):
        z = 1 - k / n
        q.e(-8 * z, -6 * z, 10.4 * z, 10 * z, c, line=2 * (k == 0))
        q.e(8 * z, -6 * z, 10.4 * z, 10 * z, c, line=2 * (k == 0))
        q.p(c, (-17 * z, -1 * z), (0, 21 * z), (17 * z, -1 * z), (0, -8 * z), line=2 * (k == 0))
        q.e(-8 * z, -6 * z, 10.4 * z, 10 * z, c, line=0)


def ondel(t, x, y, s, f=1, c="#e8483a", hair=("#ffd83a", "#38c8b8", "#ff5a9a")):
    """A giant festival mask with a crown of paper stalks."""
    q = Pen(t, x, y, s, f)
    for k, a in enumerate(np.arange(-2.9, -0.2, 0.18)):
        q.l(hair[k % 3], 2, (0, -6), (np.cos(a) * 27, -6 + np.sin(a) * 25), line=1)
        q.e(np.cos(a) * 27, -6 + np.sin(a) * 25, 1.8, 1.8, hair[(k + 1) % 3], line=0)
    q.e(0, 3, 14, 16, c)
    q.p("#ffd83a", (-14, -8), (0, -17), (14, -8), (8, -5), (0, -9), (-8, -5), line=1)
    for k in (-1, 1):
        q.eye(k * 5.6, 0, 3.4)
        q.l(INK, 1.8, (k * 2, -5), (k * 6, -7), (k * 10, -4))
    q.p("#c8302a", (-2, 3), (2, 3), (3, 8), (-3, 8), line=1)
    q.l(INK, 3, (-7, 9), (0, 7), (7, 9))
    q.l("#ffffff", 2.4, (-5, 13), (0, 15), (5, 13), line=1)


def durian(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    for r, c in ((17, "#7a8a2a"), (12, "#a8b83a"), (7, "#c8d05a")):
        for a in np.arange(0, 6.2, 0.4):
            q.p(c, *[(np.cos(a + d) * k, np.sin(a + d) * k * 0.9) for d, k in ((-0.24, r - 2), (0, r + 5), (0.24, r - 2))], line=1)
        q.e(0, 0, r, r * 0.9, c, line=0)
    q.l("#6a4a2a", 4, (0, -15), (2, -24), line=1)
    for k in (-5, 5):
        q.eye(k, -1, 2.6)
    q.l(INK, 1.6, (-4, 6), (0, 4), (4, 6))


def flower(t, x, y, s, f=1, c="#ff5a8a", mid="#ffd83a", n=8):
    q = Pen(t, x, y, s, f)
    for a in np.arange(n) * 2 * np.pi / n:
        q.e(np.cos(a) * 6.4, np.sin(a) * 6.4, 4.6, 3, c, a, line=1)
    q.e(0, 0, 3.6, 3.6, mid, line=1)


def carnation(t, x, y, s, f=1, c="#e8283a"):
    q = Pen(t, x, y, s, f)
    q.l("#2a7a4a", 3, (0, 4), (-2, 16), (3, 30), line=1)
    for k in (-1, 1):
        q.p("#3a9a5a", (1, 18), (k * 12, 10), (k * 6, 20), line=1)
    for r, z in ((14, "#a81c2c"), (10, c), (6, "#ff6a74"), (2.6, "#ffb0b4")):
        for a in np.arange(0, 6.2, 0.7):
            q.e(np.cos(a + r) * r * 0.7, -4 + np.sin(a + r) * r * 0.55, r * 0.42, r * 0.36, z, a, line=1 if r > 9 else 0)
    q.p("#2a7a4a", (-6, 5), (6, 5), (3, 11), (-3, 11), line=1)


def skull(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    q.p("#fff8ec", (-9, 6), (9, 6), (7, 18), (-7, 18))
    q.e(0, -4, 15, 14, "#fff8ec")
    q.p("#fff8ec", (-8, 6), (8, 6), (6.6, 17), (-6.6, 17), line=0)
    for k in (-1, 1):
        flower(t, *q.at((k * 6.2, -3)), s * 0.52, 1, "#ff5a8a" if k < 0 else "#38b8c8", INK)
        q.l("#f07a2a", 1.2, (k * 11, 5), (k * 14, 2), (k * 11, 0))
    q.p(INK, (-1.8, 4), (0, 1), (1.8, 4), line=0)
    for k in range(-2, 3):
        q.l(INK, 1, (k * 2.6, 9), (k * 2.4, 15))
    q.l(INK, 1, (-7, 12), (7, 12))
    q.e(0, -13, 2.4, 2.4, "#ffd83a", line=1)
    for a in np.arange(-2.7, -0.3, 0.42):
        flower(t, *q.at((np.cos(a) * 16, -6 + np.sin(a) * 15)), s * 0.5, 1, ["#f07a2a", "#e83a6a", "#ffd83a"][int(a * 9) % 3])


def mermaid(t, x, y, s, f=1):
    """She keeps the river, with an oar."""
    q = Pen(t, x, y, s, f)
    q.l("#8a5a34", 2.2, (15, -26), (19, 14), line=1)
    q.e(19.6, 16, 3, 7, "#a87a4a")
    q.l("#2a9a8a", 11, (0, 6), (-4, 24), (-18, 20), (-24, 8), line=2)
    for k in range(4):
        q.l("#8ae0c8", 1, (-6 - k * 4, 14 + k), (-3 - k * 4, 17 + k), (-3 - k * 4, 13 + k))
    q.p("#2a9a8a", (-22, 10), (-33, 6), (-27, 1), (-24, -5), (-19, 3))
    q.p("#e8b898", (-6, -9), (6, -9), (7, 8), (-7, 8))
    q.p("#f0d85a", (-7, -5), (7, -5), (7, 2), (-7, 2), line=1)
    q.l("#e8b898", 3.4, (6, -7), (13, -4), (16, -8), line=2)
    q.e(-1, -17, 10, 10, "#c8502a")
    q.l("#c8502a", 7, (-8, -14), (-14, -4), (-10, 6), line=2)
    q.e(1, -16, 6.6, 7.6, "#f0c8a8", line=1)
    q.p("#c8502a", (-6, -18), (0, -25), (8, -19), (2, -20), line=0)
    for k in (-1.4, 4):
        q.e(k, -16, 1, 1.2, INK, line=0)
    q.l("#c8303a", 1.4, (0, -12), (3, -12))


def visor(t, x, y, s, f=1):
    """Permed, gloved, and going first."""
    q = Pen(t, x, y, s, f)
    q.p("#e83a8a", (-20, 24), (-14, 8), (14, 8), (20, 24))
    for k in range(4):
        flower(t, *q.at((-12 + k * 8, 18 + k % 2 * 3)), s * 0.42, 1, "#ffd83a", "#ffffff")
    for a in np.arange(0, 6.2, 0.55):
        q.e(np.cos(a) * 12, -9 + np.sin(a) * 11, 5.4, 5.4, "#3a2a34")
    q.e(0, -7, 11, 12, "#f0c8a0", line=0)
    q.e(0, -9, 15, 7, "#2a2a44")
    q.e(0, -11, 13, 3.4, "#6a5ac8", line=0)
    q.l("#38e8ff", 1.4, (-10, -8), (0, -5), (10, -8))
    q.l("#c83040", 2, (-3, 2), (1, 3.4), (5, 1))


def bucket(t, x, y, s, f=1):
    """Home-made armour. Suit yourself."""
    q = Pen(t, x, y, s, f)
    q.p("#5a6270", (-21, 25), (-17, 10), (17, 10), (21, 25))
    q.p("#7a8494", (-13, -20), (13, -20), (14, 13), (-14, 13))
    q.p("#a8b4c4", (-13, -20), (-7, -20), (-7, 13), (-14, 13), line=0)
    q.p(INK, (-11, -8), (12, -8), (12, -2.6), (-11, -2.6), line=0)
    for k in (-4.4, 5.4):
        q.e(k, -5.3, 1.7, 1.9, "#ffffff", line=0)
    for k in (-10, 10):
        for j in (-16, 8, 18):
            q.e(k * (1 if j < 10 else 1.4), j, 1.2, 1.2, "#2a303c", line=0)
    q.l("#3a4250", 1.4, (0, -1), (0, 12))
    q.e(0, -20, 13, 2.6, "#94a0b0", line=1)


# ---------------------------------------------------------------- things
def bridge(t, x, y, s, f=1, c="#f0c020"):
    q = Pen(t, x, y, s, f)
    q.l(c, 3.4, (-34, 10), (-14, -26), (14, -26), (34, 10), line=2)
    for k in range(-3, 4):
        q.l(c, 1.6, (k * 8, 9), (k * 8, -16 + k * k * 1.9), line=1)
    q.p(c, (-44, 9), (44, 9), (44, 14), (-44, 14))
    for k in (-34, 30):
        q.p("#8a8494", (k, 14), (k + 5, 14), (k + 5, 26), (k, 26))


def tram(t, x, y, s, f=1, c="#f0c02a"):
    q = Pen(t, x, y, s, f)
    q.l(INK, 1.4, (-2, -18), (8, -27), (14, -28))
    q.p(c, (-22, -14), (22, -14), (24, 12), (-24, 12))
    q.p("#f8f0dc", (-23, -17), (23, -17), (22, -12), (-22, -12))
    for k in range(5):
        q.p("#2a4a5a" if k != 2 else "#fff0b0", (-20 + k * 8.4, -9), (-14 + k * 8.4, -9), (-14 + k * 8.4, 0), (-20 + k * 8.4, 0), line=1)
    q.p("#c8302a", (-23.4, 4), (23.4, 4), (23.6, 7), (-23.6, 7), line=0)
    for k in (-12, 12):
        q.e(k, 13, 4, 4, "#4a4450")
    q.e(23, 5, 2, 2, "#ffffff", line=1)


def pickle(t, x, y, s, f=1, c="#5aa83a"):
    q = Pen(t, x, y, s, f)
    for k in (-5, 5):
        q.l(INK, 2.4, (k, 14), (k * 1.4, 22), (k * 1.4 + 4, 22))
    q.l(c, 4, (-9, 2), (-19, 4), (-20, -6), line=2)
    q.l(c, 4, (9, 2), (18, 0), (21, 9), line=2)
    q.e(0, -1, 11, 19, c, 0.08)
    q.e(-4, -5, 3, 11, "#8ad05a", 0.08, line=0)
    for a, b in ((-5, 8), (5, -12), (6, 6), (-1, -16), (1, 12), (8, -2)):
        q.e(a, b, 1.4, 1.2, "#2a6a2a", line=0)
    for k in (-3.6, 4):
        q.eye(k, -7, 2.8)
    q.l(INK, 1.8, (-4, 0), (0, 4), (5, -1))


def cup(t, x, y, s, f=1, c="#fff4e4"):
    q = Pen(t, x, y, s, f)
    for k in (-5, 2, 8):
        q.l("#ffffff", 2.4, (k, -14), (k - 5, -19), (k + 5, -24), (k, -30), line=1)
    q.e(16, 0, 7, 6, c)
    q.e(16, 0, 3.4, 3, "#8a6a5a", line=1)
    q.e(0, 14, 24, 4, "#e8302a")
    q.p(c, (-15, -9), (15, -9), (10, 11), (-10, 11))
    q.e(0, -9, 15, 4, "#5a2c1a")
    q.e(-3, -9.4, 7, 1.6, "#c8844a", line=0)


def scooter(t, x, y, s, f=1, c="#38b8a8"):
    q = Pen(t, x, y, s, f)
    for k in (-18, 18):
        q.e(k, 14, 7, 7, "#26222c")
        q.e(k, 14, 3, 3, "#d8d8e0", line=0)
    q.p(c, (-28, 6), (-24, -4), (-8, -6), (-4, 8), (10, 8), (12, -14), (16, -14), (20, 8), (24, 10), (12, 13), (-8, 13), (-12, 10))
    q.p("#5a2c24", (-24, -5), (-22, -9), (-8, -9), (-6, -5), line=1)
    q.l("#d8d8e0", 2, (13, -14), (10, -20), (5, -20), line=1)
    q.e(17, -12, 3, 3.4, "#fff4c0", line=1)
    q.p("#ffffff", (-22, 1), (-10, 0), (-9, 4), (-22, 4), line=0)


def umbrella(t, x, y, s, f=1, cols=("#e8302a", "#ffd83a")):
    q = Pen(t, x, y, s, f)
    q.l("#6a4a34", 2, (0, -18), (0, 17), (7, 23), (8, 14), line=1)
    n = 6
    rib = lambda u: [(u * 24 * np.sin(a), 0 - 20 * np.cos(a)) for a in np.linspace(0, 1.57, 7)]
    for k in range(n):
        q.p(cols[k % len(cols)], *rib(k * 2 / n - 1), *rib((k + 1) * 2 / n - 1)[::-1], line=1)


def phone(t, x, y, s, f=1, screen="#2a2a5a"):
    q = Pen(t, x, y, s, f)
    q.p("#1c1a24", (-11, -25), (11, -25), (11, 25), (-11, 25))
    q.p(screen, (-9, -22), (9, -22), (9, 20), (-9, 20), line=0)
    q.e(0, 22.6, 1.4, 1.2, "#8a8a9a", line=0)
    return q


def toaster(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    for k in (-7, 6):
        q.p("#c8843a", (k - 6, -10), (k - 7, -20), (k, -23), (k + 6, -20), (k + 5, -10))
        q.p("#f0c078", (k - 4, -10), (k - 4.6, -18), (k, -20), (k + 4, -18), (k + 3, -10), line=0)
    q.p("#c8d0dc", (-20, 12), (-19, -6), (-14, -11), (14, -11), (19, -6), (20, 12))
    q.p("#f4f8fc", (-16, -4), (-12, -8), (-9, -8), (-12, 10), (-16, 10), line=0)
    q.p("#1c2434", (-6, -4), (13, -4), (13, 6), (-6, 6), line=1)
    for k, r in enumerate((6, 4, 2)):
        q.l("#58e8a8", 1.2, (3.5 - r, 2 - r * 0.6), (3.5, -0.4 - r), (3.5 + r, 2 - r * 0.6))
    q.p("#5a6474", (-16, 12), (-10, 12), (-11, 15), (-15, 15), line=1)
    q.p("#5a6474", (10, 12), (16, 12), (15, 15), (11, 15), line=1)


def sock(t, x, y, s, f=1, c="#ff5a8a", band="#ffe83a"):
    q = Pen(t, x, y, s, f)
    q.p(c, (-8, -20), (5, -20), (5, 3), (17, 9), (18, 15), (14, 18), (-6, 15), (-9, 6))
    for k in range(3):
        q.p(band, (-8, -13 + k * 6), (5, -13 + k * 6), (5, -10 + k * 6), (-8.4, -10 + k * 6), line=0)
    q.p("#ffffff", (-8.6, -22), (5.6, -22), (5.6, -17), (-8.6, -17), line=1)
    q.p(band, (13, 8), (17, 9), (18, 15), (14, 18), (11, 17.6), line=0)


def fern(t, x, y, s, f=1, c="#3aa85a"):
    q = Pen(t, x, y, s, f)
    for k in range(-3, 4):
        q.l(c, 3, (0, 6), (k * 5, -22 + abs(k) * 3), (k * 9, -10 + abs(k) * 3), line=1)
        q.l("#8ae07a", 1, (0, 5), (k * 5, -21 + abs(k) * 3), (k * 9, -10 + abs(k) * 3))
    q.p("#d8683a", (-9, 5), (9, 5), (6, 21), (-6, 21))
    q.p("#e88a5a", (-11, 3), (11, 3), (11, 8), (-11, 8), line=1)
    for k in (-3, 3):
        q.e(k, 13, 1.2, 1.4, INK, line=0)
    q.l(INK, 1, (-2, 16), (0, 17.6), (2, 16))


def eye(t, x, y, s, f=1, c="#38a8c8"):
    q = Pen(t, x, y, s, f)
    for k in range(-3, 4):
        q.l(INK, 2, (k * 6, -10 + abs(k)), (k * 8, -20 + abs(k) * 2))
    q.p("#ffffff", (-26, 0), (-16, -9), (-4, -13), (8, -12), (18, -7), (26, 0), (16, 8), (2, 12), (-14, 9))
    q.e(0, -0.5, 11, 11, c, line=1)
    for a in np.arange(0, 6.2, 0.5):
        q.l("#a8e8f0", 1, (np.cos(a) * 5, np.sin(a) * 5), (np.cos(a) * 9.6, np.sin(a) * 9.6))
    q.e(0, -0.5, 5, 5, INK, line=0)
    q.e(3, -4, 2.2, 2.2, "#ffffff", line=0)


def duck(t, x, y, s, f=1, c="#ffd21e"):
    q = Pen(t, x, y, s, f)
    q.p(c, (-22, -5), (-14, 1), (12, 0), (18, 8), (10, 18), (-10, 18), (-20, 9))
    q.e(9, -10, 10, 9.4, c)
    q.e(4, 3, 10, 5, c, line=0)
    q.l("#d89a10", 1.8, (-12, 6), (-4, 13), (5, 5))
    q.p("#f0702a", (16, -11), (27, -10), (25, -5), (15, -5))
    q.eye(11, -12.4, 2.4)


def fridge(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    q.p("#a8e0d8", (-13, -26), (13, -26), (13, 24), (-13, 24))
    q.p("#d8f4f0", (-13, -26), (-8, -26), (-8, 24), (-13, 24), line=0)
    q.l(INK, 1.4, (-13, -8), (13, -8))
    for k in (-15, -1):
        q.p("#6a7a84", (8, k - 6), (10, k - 6), (10, k + 4), (8, k + 4), line=1)
    for k in (-5, 4):
        q.e(k, 4, 2, 2.6, INK, line=0)
    q.l(INK, 1.5, (-6, 13), (0, 9), (5, 13))
    q.e(-5, 8.6, 1.4, 2, "#38a8f0", line=0)


def key(t, x, y, s, f=1, c="#f0b83a"):
    q = Pen(t, x, y, s, f)
    q.p(c, (-6, -3), (24, -3), (24, 7), (19, 7), (19, 3), (15, 3), (15, 8), (10, 8), (10, 3), (-6, 3))
    q.e(-13, 0, 11, 11, c)
    q.e(-15, 0, 4, 4, "#5a4a5a", line=1)
    q.l("#fff4c0", 1.6, (-20, -5), (-16, -9), (-10, -8))


def soup(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    for k in (-8, 0, 8):
        q.l("#ffffff", 2, (k, -8), (k - 5, -14), (k + 5, -19), (k, -25))
    q.e(0, 3, 22, 17, "#e84a2a")
    q.p("#e84a2a", (-23, -8), (23, -8), (22, 5), (-22, 5), line=0)
    q.e(0, -5, 22, 6, "#ffe0a0")
    q.e(0, -5, 18, 4, "#f0902a", line=0)
    for a, b, c in ((-8, -6, "#5aa83a"), (5, -4, "#ffffff"), (10, -6, "#5aa83a"), (-2, -4, "#e8302a")):
        q.e(a, b, 2, 1.3, c, line=0)
    q.p("#c8d0dc", (12, -8), (24, -26), (26, -25), (15, -7), line=1)


def carton(t, x, y, s, f=1, c="#38a8d8", word=None):
    q = Pen(t, x, y, s, f)
    q.p("#f8f4e8", (-11, -12), (0, -24), (13, -22), (13, -12))
    q.p("#f8f4e8", (-3, -28), (11, -28), (13, -21), (-1, -21), line=1)
    q.p(c, (-12, -12), (7, -12), (7, 24), (-12, 24))
    q.p("#2a7aa8", (7, -12), (14, -13), (14, 21), (7, 24))
    q.e(-3, 6, 7, 9, "#f8e8b0", line=1)
    for k in (-6, 0):
        q.e(k, 4, 1, 1.4, INK, line=0)
    q.l(INK, 1.2, (-6, 9), (-3, 12), (0, 9))


def hat(t, x, y, s, f=1, c="#7a4ac8", band="#ffd83a"):
    q = Pen(t, x, y, s, f)
    q.e(0, 8, 25, 6, c)
    q.p(c, (-13, 7), (-11, -13), (-4, -17), (0, -14), (5, -17), (12, -12), (13, 7))
    q.p(band, (-13, 1), (13, 1), (13.4, 7), (-13.4, 7), line=1)
    q.p("#e8302a", (8, 4), (13, -14), (18, -18), (16, -5), line=1)


def chair(t, x, y, s, f=1, c="#e8743a"):
    q = Pen(t, x, y, s, f)
    q.l("#8a5a34", 2, (-10, 6), (-14, 24), line=1)
    q.l("#8a5a34", 2, (10, 6), (14, 24), line=1)
    q.p(c, (-13, -22), (9, -22), (12, 1), (-10, 3))
    q.p(c, (-12, 2), (13, 0), (18, 7), (-10, 9))
    q.p("#f8a87a", (-10, -19), (-5, -19), (-3, -2), (-8, -1), line=0)


def loaf(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    q.e(0, 2, 24, 14, "#c87a3a")
    q.e(-3, -2, 18, 8, "#e8a45a", line=0)
    for k in range(4):
        q.l("#fff0d0", 2.6, (-14 + k * 8, -7), (-10 + k * 8, -2), (-11 + k * 8, 4), line=1)
    for k in (-5, 6):
        q.e(k, 9, 1.4, 1.6, INK, line=0)


def bottle(t, x, y, s, f=1, c="#8ad8f0", label="#ffffff"):
    q = Pen(t, x, y, s, f)
    q.p("#3a3a4a", (-4, -28), (4, -28), (4, -22), (-4, -22), line=1)
    q.p(c, (-4, -22), (4, -22), (5, -14), (10, -7), (10, 23), (-10, 23), (-10, -7), (-5, -14))
    q.p("#ffffff", (-8, -5), (-5, -8), (-5, 20), (-8, 20), line=0)
    q.p(label, (-10, 0), (10, 0), (10, 13), (-10, 13), line=1)
    return q


def slab(t, x, y, s, f=1, c="#c8583a"):
    q = Pen(t, x, y, s, f)
    q.p(c, (-22, -4), (12, -4), (12, 13), (-22, 13))
    q.p("#e88a68", (-22, -4), (-12, -13), (22, -13), (12, -4))
    q.p("#8a3424", (12, -4), (22, -13), (22, 3), (12, 13))
    for k in (-13, -5, 3):
        q.e(k, 4.6, 2.6, 3.4, "#7a2c1c", line=1)


def bench(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    for k in (-18, 15):
        q.p("#4a4a58", (k, 4), (k + 3, 4), (k + 3, 20), (k, 20), line=1)
    for k in range(3):
        q.p("#b8783a", (-24, -12 + k * 6), (24, -12 + k * 6), (24, -8 + k * 6), (-24, -8 + k * 6), line=1)
    q.p("#d8985a", (-26, 5), (26, 5), (28, 9), (-28, 9), line=1)


def shoe(t, x, y, s, f=1, c="#e8302a"):
    q = Pen(t, x, y, s, f)
    q.p(c, (-20, -9), (-8, -10), (0, -2), (16, 3), (23, 9), (-20, 9))
    q.p("#ffffff", (-21, 8), (24, 8), (23, 13), (-20, 13), line=1)
    for k in range(3):
        q.l("#ffffff", 1.6, (-7 + k * 5, -5 + k * 2), (-3 + k * 5, -8 + k * 2))
    q.p("#ffe83a", (-16, 4), (0, 2), (-8, 6), line=0)


def pot(t, x, y, s, f=1, c="#c83a2a", lid="#ffffff"):
    """A jar of something, with a label."""
    q = Pen(t, x, y, s, f)
    q.p(c, (-13, -12), (13, -12), (14, 20), (-14, 20))
    q.p(lid, (-12, -20), (12, -20), (13, -12), (-13, -12))
    q.p("#fff4d8", (-13.4, -4), (13.4, -4), (13.8, 12), (-13.8, 12), line=1)
    q.p("#ffffff", (-11, -10), (-8, -10), (-8, -5), (-11, -5), line=0)
    return q


def person(t, x, y, s, f=1, skin="#c88a5a", hair="#2a1c24", shirt="#38b8a8", smile=True):
    q = Pen(t, x, y, s, f)
    q.p(shirt, (-19, 26), (-14, 12), (-5, 8), (5, 8), (14, 12), (19, 26))
    q.p(skin, (-4, 4), (4, 4), (4, 11), (0, 14), (-4, 11), line=1)
    q.e(0, -9, 12, 13, hair)
    q.e(0, -5, 9.4, 11, skin, line=1)
    q.p(hair, (-9.6, -8), (-6, -17), (5, -18), (10, -8), (4, -13), (-4, -12), line=0)
    for k in (-3.6, 3.6):
        q.e(k, -5, 1.2, 1.5, INK, line=0)
        q.l(hair, 1, (k - 2, -8), (k, -9.4), (k + 2, -8))
    if smile:
        q.p("#ffffff", (-4, 0), (4, 0), (2, 3.4), (-2, 3.4), line=1)
    else:
        q.l(INK, 1.4, (-3, 2), (3, 2))


def tower(t, x, y, s, f=1, c="#8a9ab8"):
    """A very thin block of flats."""
    q = Pen(t, x, y, s, f)
    q.p(c, (-6, -28), (6, -28), (6, 26), (-6, 26))
    q.p("#5a6a8a", (6, -28), (10, -25), (10, 26), (6, 26))
    for j in range(8):
        for i in range(2):
            on = (i * 3 + j * 5) % 4 < 2
            q.p("#ffe89a" if on else "#2a3448", (-4 + i * 5, -25 + j * 6), (-1 + i * 5, -25 + j * 6), (-1 + i * 5, -21 + j * 6), (-4 + i * 5, -21 + j * 6), line=0)


def mountain(t, x, y, s, f=1, c="#4a6a9a"):
    q = Pen(t, x, y, s, f)
    q.p(c, (-30, 18), (-10, -16), (-3, -6), (8, -22), (30, 18))
    q.p("#ffffff", (8, -22), (14, -11), (9, -13), (5, -9), (2, -13), line=0)
    q.p("#ffffff", (-10, -16), (-6, -10), (-10, -11), (-14, -9), line=0)
    q.p("#7a9ac8", (8, -22), (30, 18), (14, 18), (10, -4), line=0)


def palm(t, x, y, s, f=1):
    q = Pen(t, x, y, s, f)
    q.l("#a87a4a", 4, (0, 25), (-3, 5), (3, -12), line=1)
    for a in np.arange(-3.4, 0.5, 0.55):
        q.l("#3aa85a", 4, (3, -12), (3 + np.cos(a) * 12, -18 + np.sin(a) * 12), (3 + np.cos(a) * 23, -8 + np.sin(a) * 9), line=1)


def scarf(t, x, y, s, f=1, c="#e8302a"):
    q = Pen(t, x, y, s, f)
    q.p(c, (0, 2), (11, 0), (17, 25), (6, 27))
    q.p(c, (-10, 2), (0, 2), (2, 20), (-9, 21))
    q.e(0, -4, 21, 10, c)
    q.e(0, -9, 14, 5, "#8a1c1c", line=1)
    for k in range(3):
        q.p("#fff4e0", (2.6 + k * 1.6, 9 + k * 5), (13 + k * 1.4, 7.6 + k * 5), (13.6 + k * 1.4, 10 + k * 5), (3 + k * 1.6, 11.4 + k * 5), line=0)
        q.p("#fff4e0", (-9.8, 6 + k * 5), (0.4, 6 + k * 5), (0.8, 8.4 + k * 5), (-9.6, 8.4 + k * 5), line=0)
    for k in range(5):
        q.l("#fff4e0", 1.4, (7 + k * 2.4, 26), (7.4 + k * 2.4, 30))
        q.l("#fff4e0", 1.4, (-8 + k * 2.2, 21), (-8 + k * 2.2, 25))


def moto(t, x, y, s, f=1, c="#3aa84a"):
    q = Pen(t, x, y, s, f)
    scooter(t, x, y + 6 * s, s, f, c)
    for k, shirt in ((-13, "#e8302a"), (1, "#ffd83a")):
        q.p(shirt, (k - 5, 2), (k - 4, -10), (k + 5, -10), (k + 6, 2))
        q.e(k + 1, -16, 5.6, 5.8, c if k > 0 else "#ffffff")
        q.p("#26222c", (k + 1, -17), (k + 7, -17), (k + 6.4, -13), (k + 1, -13), line=0)


def facets(t, m, cols, size=16, lead=INK):
    """Stained glass inside a mask."""
    r = t.r
    n = max(6, t.w * t.h // (size * size))
    px, py = r.uniform(0, t.w, n), r.uniform(0, t.h, n)
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    d = (x[..., None] - px) ** 2 + (y[..., None] - py) ** 2
    near = d.argmin(2)
    c = np.array([rgb(cols[i % len(cols)]) * r.uniform(0.85, 1.12) for i in range(n)])
    t.a[m, :3] = c[near[m]]
    edge = (near != np.roll(near, 1, 0)) | (near != np.roll(near, 1, 1))
    put(t, grow(edge, 0.7) & m, lead)


def totem(t, cols, x0, x1, y0, y1):
    """Rows of shapes, the same on the left as on the right, in as few colours as the bucket had."""
    r = t.r
    mid = (x0 + x1) / 2
    y = y0
    while y < y1 - 6:
        h = int(r.integers(12, 30))
        kind = int(r.integers(6))
        a, b, c = (cols[i] for i in r.permutation(len(cols))[:3])
        w = (x1 - x0) / 2
        put(t, poly(t, [(x0, y), (x1, y), (x1, y + h), (x0, y + h)]), a)
        n = int(r.integers(2, 5))
        for f in (-1, 1):
            X = lambda q: mid + f * q * w
            for k in range(n):
                u, v = k / n, (k + 1) / n
                if kind == 0:
                    put(t, poly(t, [(X(u), y + h), (X((u + v) / 2), y + 2), (X(v), y + h)]), b)
                elif kind == 1:
                    put(t, ellipse(t, X((u + v) / 2), y + h / 2, w / n * 0.4, h * 0.4), b)
                    put(t, ellipse(t, X((u + v) / 2), y + h / 2, w / n * 0.2, h * 0.2), c)
                elif kind == 2:
                    put(t, poly(t, [(X(u), y), (X(v), y), (X(u), y + h)]), b)
                elif kind == 3:
                    put(t, poly(t, [(X(u), y + h * u), (X(1), y + h * u), (X(1), y + h * (u + 0.5 / n)), (X(u), y + h * (u + 0.5 / n))]), c)
                elif kind == 4:
                    put(t, poly(t, [(X(u), y + h / 2), (X((u + v) / 2), y + 2), (X(v), y + h / 2), (X((u + v) / 2), y + h - 2)]), c)
            if kind == 5:  # somebody is in there
                put(t, ellipse(t, X(0.45), y + h / 2, w * 0.3, h * 0.42), "#f8f0e0")
                put(t, ellipse(t, X(0.42), y + h / 2, w * 0.13, h * 0.3), INK)
        y += h
        put(t, poly(t, [(x0, y - 2), (x1, y - 2), (x1, y + 1), (x0, y + 1)]), INK)


def imigongo(t, cols, step=16):
    """Nested zigzags, as if in relief."""
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    d = (np.abs((x % (step * 4)) - step * 2) + y) // (step // 2)
    for k, c in enumerate(cols):
        put(t, d % len(cols) == k, c)
    f = np.abs((x % (step * 4)) - step * 2) + y
    put(t, f % (step // 2) == 0, "#ffffff", 0.3)
    put(t, f % (step // 2) == step // 2 - 1, INK, 0.45)
