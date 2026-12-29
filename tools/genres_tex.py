"""Ways of painting a wall, one function each, for street_art_tex.py: stencils, paste-ups, light and shadow, facets, engraving, wildstyle, chrome,
roller letters, signs from another century, stripes, op art. Heads, hands and skulls are modelled as solids and lit, so one head can be printed in any
of those ways. Nobody in particular sat for them, and no piece is after anybody's real one. A function that leaves the wall alone somewhere lets it show."""

import numpy as np

from critters import curve, grow, poly, shift
from texlib import rgb
from walls_tex import INK, box, cloud, ellipse, mul, put, run


# ---------------------------------------------------------------- solids: distance to the surface, at many points at once
def _n(*v):
    return np.sqrt(sum(a * a for a in v))


def ball(p, c, r):
    r = (r, r, r) if np.isscalar(r) else r
    return (_n(*[(p[i] - c[i]) / r[i] for i in range(3)]) - 1) * min(r)


def rod(p, a, b, ra, rb=None):
    d = [b[i] - a[i] for i in range(3)]
    k = (sum((p[i] - a[i]) * d[i] for i in range(3)) / sum(q * q for q in d)).clip(0, 1)
    return _n(*[p[i] - a[i] - k * d[i] for i in range(3)]) - (ra + (ra if rb is None else rb - ra) * k if rb is not None else ra)


def join(a, b, k=0.1):
    h = (0.5 + 0.5 * (b - a) / k).clip(0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def carve(a, b, k=0.1):
    return -join(-a, b, k)


def light(solid, dark, w, h, view=1.5, at=(0.0, 0.0), turn=0.0, nod=0.0, sun=(-0.65, 0.45, 0.6)):
    """How bright every texel of the solid is, 0 to 1, and where it is. view: half the height, in the solid's own units. dark: what takes less light."""
    y, x = np.mgrid[0:h, 0:w]
    x, y = (x - w / 2 + 0.5) / h * 2 * view + at[0], -(y - h / 2 + 0.5) / h * 2 * view + at[1]
    ct, st, cn, sn = np.cos(turn), np.sin(turn), np.cos(nod), np.sin(nod)

    def spin(q):
        a, b, c = q
        b, c = b * cn - c * sn, b * sn + c * cn
        return a * ct + c * st, b, -a * st + c * ct

    z = np.full(x.shape, 3.0)
    for _ in range(46):
        z -= solid(spin((x, y, z))) * 0.85
        z = z.clip(-4, 4)
    d = solid(spin((x, y, z)))
    on = d < 0.03
    e = 0.012
    g = [solid(spin((x + e * i, y + e * j, z + e * k))) - d for i, j, k in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    s = _n(*g) + 1e-9
    f = sum(a / s * b for a, b in zip(g, np.array(sun) / np.linalg.norm(sun)))
    lum = (0.10 + 0.95 * f.clip(0, 1) + 0.16 * (-g[0] / s * sun[0] * -1).clip(0, 1)).clip(0, 1)
    return (lum * dark(spin((x, y, z)))).clip(0, 1), on


# wide and long jaw, how far the nose comes out and how wide it is, how full the lips are, how deep the eyes lie, a beard, lines
FACES = (
    (0.50, 0.0, 0.94, 0.11, 1.0, 0.17, False, False),
    (0.60, -0.03, 0.96, 0.15, 1.1, 0.19, True, False),
    (0.46, -0.10, 1.05, 0.13, 0.7, 0.21, False, True),
    (0.57, 0.05, 0.90, 0.16, 1.45, 0.15, False, False),
    (0.62, -0.08, 1.00, 0.16, 0.8, 0.20, False, True),
    (0.52, -0.05, 0.97, 0.13, 0.9, 0.18, True, True),
)


def head(hair="crop", shades=False, who=0):
    jaw, chin, nose, nostril, lip, deep, beard, lines = FACES[who]

    def hairy(p):
        if hair == "bald":
            return np.full_like(p[0], 9.0)
        if hair == "cap":
            dome = np.maximum(ball(p, (0, 0.42, -0.12), (0.82, 0.72, 0.90)), 0.40 - p[1] + 0.1 * p[2])
            return np.minimum(dome, ball(p, (0, 0.50, 0.92), (0.50, 0.05, 0.42)))
        cap = ball(p, (0, 0.38, -0.16), (0.86, 0.80, 0.92))
        cap = carve(cap, ball(p, (0, -0.22, 0.95), (0.74, 0.86, 0.66)), 0.05)
        if hair == "bun":
            return join(cap, ball(p, (0, 1.32, -0.35), 0.36), 0.08)
        if hair == "long":
            return join(cap, join(rod(p, (-0.72, 0.2, -0.2), (-0.8, -1.5, -0.05), 0.24, 0.3), rod(p, (0.72, 0.2, -0.2), (0.8, -1.5, -0.05), 0.24, 0.3), 0.05), 0.15)
        if hair == "afro":
            return carve(ball(p, (0, 0.55, -0.25), (1.22, 1.08, 1.05)), ball(p, (0, -0.25, 1.0), (0.72, 0.92, 0.85)), 0.06)
        if hair == "hood":
            return carve(ball(p, (0, 0.0, -0.2), (1.02, 1.22, 1.0)), ball(p, (0, -0.1, 0.9), (0.66, 0.92, 0.9)), 0.06)
        return cap

    def solid(p):
        ax = np.abs(p[0])
        q = (ax, p[1], p[2])
        d = join(ball(p, (0, 0.2, -0.1), (0.72, 0.90, 0.86)), ball(p, (0, -0.46 + chin, 0.12), (jaw, 0.54, 0.56)), 0.28)
        d = join(d, rod(q, (0.0, 0.24, 0.70), (0.34, 0.22, 0.60), 0.10), 0.12)
        d = join(d, ball(q, (0.36, -0.20, 0.50), 0.21), 0.16)
        d = carve(d, ball(q, (0.29, 0.04, 0.88), deep), 0.12)
        d = join(d, ball(q, (0.28, 0.03, 0.60), 0.155), 0.02)
        d = join(d, rod(p, (0, 0.16, 0.74), (0, -0.20, nose), 0.06, nostril), 0.07)
        d = join(d, ball(q, (nostril * 0.85, -0.23, 0.82), nostril * 0.68), 0.05)
        d = join(d, ball(p, (0, -0.47, 0.70), (0.22, 0.055 * lip, 0.11 * lip)), 0.03)
        d = join(d, ball(p, (0, -0.585, 0.67), (0.18, 0.07 * lip, 0.12 * lip)), 0.03)
        d = join(d, ball(p, (0, -0.86 + chin, 0.50), 0.17 + (jaw - 0.5) * 0.5), 0.14)
        d = join(d, rod(p, (0, -0.8, -0.12), (0, -1.8, -0.25), 0.36, 0.42), 0.1)
        d = join(d, ball(p, (0, -2.25, -0.3), (1.6, 0.62, 0.6)), 0.25)
        if shades:
            d = np.minimum(d, ball(q, (0.30, 0.06, 0.74), (0.32, 0.17, 0.2)))
        return np.minimum(d, hairy(p))

    def dark(p):
        q = np.abs(p[0])
        strand = 0.34 + 0.13 * np.sin(np.arctan2(p[0], p[2] + 0.4) * 34 + p[1] * 5) if hair in ("long", "bun", "crop") else 0.34
        k = np.where(hairy(p) < 0.03, strand, 1.0)
        face_ = (p[2] > 0.1) & (k == 1.0)
        if lines:
            for y0, a in ((0.52, 0.15), (0.62, 0.12)):
                k = np.where(face_ & (np.abs(p[1] - y0 + a * q**2) < 0.016) & (q < 0.36), 0.5, k)
            k = np.where(face_ & (np.abs(q - 0.17 - (-0.24 - p[1]) * 0.55) < 0.02) & (p[1] < -0.22) & (p[1] > -0.56), 0.45, k)
        if beard:
            k = np.where(face_ & ((p[1] < -0.62 + 0.75 * q) | ((np.abs(p[1] + 0.385) < 0.045) & (q < 0.27))) & (p[1] < 0.02) & (p[1] > -1.12), 0.3, k)
        lips = (np.abs(p[1] + 0.525) < 0.12 - 0.35 * q**2) & (q < 0.24) & (p[2] > 0.5)
        k = np.where(lips, 0.62, k)
        k = np.where((np.abs(p[1] + 0.525) < 0.014) & (q < 0.22) & (p[2] > 0.5), 0.1, k)
        k = np.where((np.abs(p[1] - 0.25 - 0.10 * (q - 0.3)) < 0.045) & (q > 0.12) & (q < 0.52) & (p[2] > 0.4), 0.22, k)
        if shades:
            k = np.where((ball((q, p[1], p[2]), (0.30, 0.06, 0.74), (0.32, 0.17, 0.2)) < 0.03), 0.16 + 0.9 * (np.abs(p[1] - 0.13 + 0.3 * (q - 0.3)) < 0.03), k)
        else:
            eye = _n(q - 0.28, (p[1] - 0.03) * 1.0)
            k = np.where((eye < 0.075) & (p[2] > 0.5), 0.12, k)
            k = np.where((np.abs(p[1] - 0.115 + (q - 0.28) ** 2 * 2.6) < 0.022) & (np.abs(q - 0.28) < 0.17) & (p[2] > 0.5), 0.08, k)
        return k

    return solid, dark


def bones():
    """A skull."""

    def solid(p):
        q = (np.abs(p[0]), p[1], p[2])
        d = ball(p, (0, 0.32, -0.1), (0.80, 0.80, 0.92))
        d = join(d, ball(p, (0, -0.42, 0.28), (0.42, 0.34, 0.42)), 0.2)
        d = join(d, rod(q, (0.30, -0.12, 0.66), (0.62, -0.05, 0.3), 0.12), 0.08)
        d = carve(d, ball(q, (0.31, 0.08, 0.78), (0.22, 0.21, 0.36)), 0.05)
        d = carve(d, ball(p, (0, -0.24, 0.78), (0.10, 0.15, 0.3)), 0.03)
        jaw = join(rod(q, (0, -0.98, 0.52), (0.42, -0.72, 0.12), 0.13), rod(q, (0.42, -0.72, 0.12), (0.5, -0.3, -0.05), 0.09), 0.05)
        return np.minimum(d, jaw)

    def dark(p):
        teeth = (np.abs(p[1] + 0.68) < 0.12) & (np.abs(p[0]) < 0.36) & (p[2] > 0.3)
        gap = (np.abs((p[0] * 7.0) % 1 - 0.5) > 0.36) | (np.abs(p[1] + 0.70) < 0.02)
        return np.where(teeth & gap, 0.1, 1.0)

    return solid, dark


def hand(bend=(0.0, 0.0, 0.0, 0.0), thumb=0.7):
    """Palm towards us, fingers up. bend: each finger from the first, 0 straight to 1 folded away."""
    fingers = []
    for k, b in enumerate(bend):
        x, long = -0.42 + k * 0.28, (0.80, 0.92, 0.85, 0.66)[k]
        a = (x, 0.42 - abs(k - 1.2) * 0.05, 0)
        lean = (k - 1.4) * 0.10
        m = (x + lean * 0.5, a[1] + long * 0.5 * (1 - b * 0.75), 0.42 * b)
        e = (x + lean, m[1] + long * 0.5 * (1 - b * 1.9), 0.42 * b + 0.10 * b)
        fingers.append((a, m, e))

    def solid(p):
        d = ball(p, (0, -0.05, -0.02), (0.60, 0.62, 0.26))
        d = join(d, ball(p, (-0.34, -0.25, 0.08), (0.30, 0.38, 0.24)), 0.1)
        d = join(d, rod(p, (0, -0.5, 0), (0.0, -1.9, -0.05), 0.36, 0.42), 0.18)
        for a, m, e in fingers:
            d = join(d, join(rod(p, a, m, 0.145, 0.13), rod(p, m, e, 0.13, 0.11), 0.03), 0.035)
        t = (-0.62 - 0.42 * thumb, 0.18 + 0.1 * thumb, 0.14)
        return join(d, join(rod(p, (-0.42, -0.28, 0.06), t, 0.17, 0.14), rod(p, t, (t[0] - 0.10, t[1] + 0.38, 0.16), 0.14, 0.11), 0.04), 0.07)

    def dark(p):
        k = np.ones_like(p[0])
        for y0, a in ((0.12, 0.25), (-0.08, -0.2)):
            k = np.where((np.abs(p[1] - y0 - a * p[0]) < 0.02) & (np.abs(p[0]) < 0.42) & (p[2] > 0.1), 0.45, k)
        return k

    return solid, dark


def shot(t, model, x, y, h, w=None, **k):
    """One of the solids, lit, on a canvas as big as t: its middle at x, y and h texels high."""
    w = w or h
    a, m = light(*model, w, h, **k)
    lum, on = np.ones((t.h, t.w)), np.zeros((t.h, t.w), bool)
    x0, y0 = int(x - w // 2), int(y - h // 2)
    sy, sx = slice(max(0, y0), min(t.h, y0 + h)), slice(max(0, x0), min(t.w, x0 + w))
    src = slice(sy.start - y0, sy.stop - y0), slice(sx.start - x0, sx.stop - x0)
    lum[sy, sx], on[sy, sx] = a[src], m[src]
    return lum, on


# ---------------------------------------------------------------- ways of printing one
def levels(t, s, cols, edge=None):
    """Light and shadow in a few flat colours, dark to bright."""
    lum, on = s
    if edge:
        put(t, grow(on, 3), edge)
    f = (lum + 0.03 * cloud(t.r, t.h, t.w, 5)).clip(0, 0.999) ** 0.85
    for k, c in enumerate(cols):
        if c:
            put(t, on & ((f * len(cols)).astype(int) == k), c)


def stencil(t, s, ink, cut=0.42, second=None):
    """One sheet of card and one can, held a little too far away. second: another sheet, for the lights."""
    lum, on = s
    m = on & (lum < cut)
    if second:
        put(t, grow(on, 1), second)
    mist = grow(m, 5)
    put(t, mist & (t.r.random((t.h, t.w)) < 0.35), ink, 0.30)
    put(t, m, ink)
    ys, xs = np.nonzero(m & ~shift(m, 0, -1))
    for i in t.r.integers(0, max(1, len(xs)), 5) if len(xs) else ():
        t.rect(xs[i], ys[i], 2, int(t.r.integers(6, 18)), ink)


def sheets_of(t, x, y, w, h, c="#ece6d8", tile=48):
    """Paper on a wall: printed in pieces, pasted up crooked, and already coming off."""
    edge = 3.5 * cloud(t.r, t.h, t.w, 5)
    yy, xx = np.mgrid[0 : t.h, 0 : t.w]
    m = (xx > x + 3 + edge) & (xx < x + w - 3 + edge) & (yy > y + 3 + edge) & (yy < y + h - 3 + edge)
    m &= ~((cloud(t.r, t.h, t.w, 7) > 0.72) & ~box(t, x + w // 5, y + h // 5, w * 3 // 5, h * 3 // 5))
    put(t, shift(m, 2, 2) & ~m, "#000000", 0.4)
    put(t, m, c)
    mul(t, 1 + 0.10 * cloud(t.r, t.h, t.w, 3), m)
    for k in range(x + tile, x + w - 8, tile):
        mul(t, 0.82, m & (np.abs(xx - k - yy * 0.02) < 1.1))
    for k in range(y + tile, y + h - 8, tile):
        mul(t, 0.82, m & (np.abs(yy - k) < 1.1))
    return m


def halftone(t, s, ink="#17151c", cell=6.0, turn=0.6, within=None):
    lum, on = s[0] ** 0.75, s[1]
    on = on if within is None else on & within
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    u, v = (x * np.cos(turn) + y * np.sin(turn)) / cell, (y * np.cos(turn) - x * np.sin(turn)) / cell
    d = np.hypot(u % 1 - 0.5, v % 1 - 0.5)
    put(t, on & (d < 0.74 * np.sqrt((1.02 - lum).clip(0, 1))), ink)


def engrave(t, s, ink="#f0ece4", step=6.0, turn=0.5, under=None):
    """Lines that swell in the light (or in the shade, with a dark ink over something pale)."""
    lum, on = s
    f = lum if under is None else 1 - lum
    if under:
        put(t, on, under)
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    a = (x * np.sin(turn) + y * np.cos(turn) + lum * step * 2.2) / step
    put(t, on & (np.abs(a % 1 - 0.5) < 0.52 * f**0.9), ink)
    b = (x * np.cos(turn) - y * np.sin(turn) + lum * step) / step
    put(t, on & (np.abs(b % 1 - 0.5) < 0.42 * (f - 0.55)), ink)
    put(t, grow(on, 2) & ~on, ink)


def facet(t, s, cols, size=18, lead=INK):
    """Cut out of flat pieces. cols: pairs, dark to bright; neighbours take one or the other."""
    lum, on = s
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    gy, gx = np.gradient(lum)
    busy = grow(on, 2) * (0.05 + sum(shift(np.hypot(gx, gy), a, b) for a, b in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2)))).ravel().reshape(on.shape)
    pick = t.r.choice(on.size, int(on.sum() / size**2 * 2), False, (busy / busy.sum()).ravel())
    pts = [(k % t.w + 0.5, k // t.w + 0.5) for k in pick]
    d = np.stack([np.hypot(x - a, (y - b) * 0.9) for a, b in pts])
    near = d.argmin(0)
    two = np.partition(d, 1, 0)
    for k in range(len(pts)):
        m = on & (near == k)
        if m.any():
            put(t, m, cols[int((lum[m].mean() ** 0.8 * len(cols)).clip(0, len(cols) - 1))][k % 2])
    if lead:
        put(t, on & (two[1] - two[0] < 2.0), lead)
        put(t, grow(on, 2) & ~on, lead)


def torn(t, s, a, b, c):
    """The same picture three times over, slipping: two inks out of step and strips pulled sideways."""
    lum, on = s
    for dx, ink, cut in ((-7, a, 0.62), (7, b, 0.62), (0, c, 0.36)):
        m = shift(on & (lum < cut), dx, 0)
        put(t, m, ink, 0.85)
    y = 0
    while y < t.h:
        n = int(t.r.integers(4, 16))
        if t.r.random() < 0.45:
            t.a[y : y + n] = np.roll(t.a[y : y + n], int(t.r.integers(-22, 22)), 1)
        y += n


def dabs(t, s, cols, n=900, size=7):
    """A wide brush, and no patience."""
    lum, on = s
    gy, gx = np.gradient(lum)
    ys, xs = np.nonzero(on)
    for i in t.r.integers(0, len(xs), n):
        x, y = xs[i], ys[i]
        a = np.arctan2(gy[y, x], gx[y, x]) + np.pi / 2 + t.r.normal() * 0.35
        k = int((lum[y, x] + t.r.normal() * 0.07).clip(0, 0.999) * len(cols))
        put(t, ellipse(t, x, y, size, size * 0.32, a), cols[k])


# ---------------------------------------------------------------- letters, stroke by stroke, 0 to 1 from the top left
STROKES = {
    "A": [[(0, 1), (0.42, 0), (0.58, 0), (1, 1)], [(0.2, 0.68), (0.8, 0.68)]], "B": [[(0, 0), (0, 1), (0.8, 1), (1, 0.75), (0.75, 0.48), (0, 0.48)], [(0, 0), (0.75, 0), (0.9, 0.24), (0.75, 0.48)]],
    "C": [[(1, 0.12), (0.75, 0), (0.2, 0), (0, 0.25), (0, 0.75), (0.2, 1), (0.75, 1), (1, 0.88)]], "D": [[(0, 0), (0, 1), (0.65, 1), (1, 0.7), (1, 0.3), (0.65, 0), (0, 0)]],
    "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, 0.5), (0.8, 0.5)]], "F": [[(1, 0), (0, 0), (0, 1)], [(0, 0.5), (0.8, 0.5)]],
    "G": [[(1, 0.12), (0.75, 0), (0.2, 0), (0, 0.25), (0, 0.75), (0.2, 1), (1, 1), (1, 0.55), (0.55, 0.55)]], "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]],
    "I": [[(0.5, 0), (0.5, 1)]], "J": [[(1, 0), (1, 0.75), (0.75, 1), (0.2, 1), (0, 0.75)]], "K": [[(0, 0), (0, 1)], [(1, 0), (0.1, 0.52), (1, 1)]], "L": [[(0, 0), (0, 1), (1, 1)]],
    "M": [[(0, 1), (0, 0), (0.5, 0.6), (1, 0), (1, 1)]], "N": [[(0, 1), (0, 0), (1, 1), (1, 0)]], "O": [[(0.25, 0), (0, 0.25), (0, 0.75), (0.25, 1), (0.75, 1), (1, 0.75), (1, 0.25), (0.75, 0), (0.25, 0)]],
    "P": [[(0, 1), (0, 0), (0.8, 0), (1, 0.26), (0.8, 0.54), (0, 0.54)]], "Q": [[(0.25, 0), (0, 0.25), (0, 0.75), (0.25, 1), (0.75, 1), (1, 0.75), (1, 0.25), (0.75, 0), (0.25, 0)], [(0.6, 0.7), (1.05, 1.08)]],
    "R": [[(0, 1), (0, 0), (0.8, 0), (1, 0.24), (0.8, 0.5), (0, 0.5)], [(0.45, 0.5), (1, 1)]], "S": [[(1, 0.1), (0.8, 0), (0.2, 0), (0, 0.24), (0.2, 0.47), (0.8, 0.53), (1, 0.76), (0.8, 1), (0.2, 1), (0, 0.9)]],
    "T": [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]], "U": [[(0, 0), (0, 0.75), (0.25, 1), (0.75, 1), (1, 0.75), (1, 0)]], "V": [[(0, 0), (0.5, 1), (1, 0)]], "W": [[(0, 0), (0.22, 1), (0.5, 0.35), (0.78, 1), (1, 0)]],
    "X": [[(0, 0), (1, 1)], [(1, 0), (0, 1)]], "Y": [[(0, 0), (0.5, 0.5), (1, 0)], [(0.5, 0.5), (0.5, 1)]], "Z": [[(0, 0), (1, 0), (0, 1), (1, 1)]], "&": [[(1, 1), (0.2, 0.25), (0.45, 0), (0.7, 0.2), (0, 0.7), (0.3, 1), (1, 0.55)]],
}  # fmt: skip
SLIM = {"I": 0.35, "M": 1.3, "W": 1.35, " ": 0.55, "L": 0.85, "J": 0.8}


def stroke(t, a, b, wx, wy, cap=1.0):
    """A straight piece of a letter: wx thick where it stands, wy where it lies."""
    (ax, ay), (bx, by) = a, b
    d = np.hypot(bx - ax, by - ay) + 1e-6
    ux, uy = (bx - ax) / d, (by - ay) / d
    w = np.hypot(wx * uy, wy * ux) / 2
    e = w * cap * 0.98
    return poly(t, [(ax - ux * e - uy * w, ay - uy * e + ux * w), (ax - ux * e + uy * w, ay - uy * e - ux * w), (bx + ux * e + uy * w, by + uy * e - ux * w), (bx + ux * e - uy * w, by + uy * e + ux * w)])


def letters(t, word, x, y, w, h, thick, thin=None, lean=0.0, gap=0.35, wild=0.0, serif=0.0, tips=True):
    """Masks of the letters of a word that fills a box. gap: between them, as part of a letter (below 0 they overlap). wild: how far each goes its own way."""
    thin = thin or thick
    wide = [SLIM.get(c, 1.0) for c in word]
    one = w / (sum(wide) + gap * (len(word) - 1))
    out, at = [], x
    for c, k in zip(word, wide):
        m = np.zeros((t.h, t.w), bool)
        up, big, tip = t.r.uniform(-1, 1) * wild * h * 0.12, 1 + t.r.uniform(-0.1, 0.16) * wild, lean + t.r.uniform(-0.12, 0.12) * wild
        in_w, in_h = max(1, one * k - thick), h * big - thin
        put_ = lambda q: (at + thick / 2 + q[0] * in_w + (0.5 - q[1]) * tip * h, y + thin / 2 + up + q[1] * in_h)
        for line in STROKES.get(c, []):
            pts = [put_(q) for q in line]
            for a, b in zip(pts, pts[1:]):
                m |= stroke(t, a, b, thick, thin)
            if serif:
                for q in (pts[0], pts[-1]):
                    m |= box(t, int(q[0] - thick / 2 - serif), int(q[1] - thin / 2), int(thick + 2 * serif), max(2, int(thin)))
            if wild and tips and t.r.random() < 0.55:  # an arrow on the end of it
                a, b = pts[-2], pts[-1]
                d = np.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6
                ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
                n = thick * 1.05
                m |= poly(t, [(b[0] - uy * n, b[1] + ux * n), (b[0] + uy * n, b[1] - ux * n), (b[0] + ux * n * 1.7, b[1] + uy * n * 1.7)])
        out.append(m)
        at += one * (k + gap)
    return out


def wildstyle(t, word, x, y, w, h, fills, line=INK, outer="#f4f0ec", deep="#2a1c4a", thick=13, lean=0.22):
    """Sharp letters locked into each other. Reading it is your problem."""
    ms = letters(t, word, x, y, w, h, thick, thick * 0.85, lean, -0.16, 1.0)
    every = np.any(ms, 0)
    back = every.copy()
    for k in range(1, 9):
        back |= shift(every, k, k)
    put(t, grow(back, 5), outer)
    put(t, grow(back, 2), line)
    put(t, back & ~every, deep)
    yy, xx = np.mgrid[0 : t.h, 0 : t.w]
    for i in t.r.permutation(len(ms)):
        m = ms[i]
        put(t, grow(m, 2), line)
        put(t, m, fills[i % len(fills)])
        put(t, m & ((xx + yy * 1.3 + i * 17) % 46 < 15), fills[(i + 1) % len(fills)])
        put(t, m & (yy > y + h * 0.62 + 4 * np.sin(xx * 0.2 + i)), fills[(i + 2) % len(fills)])
        put(t, m & ~shift(m, 2, 2), "#ffffff", 0.85)


def chrome(t, word, x, y, w, h, line=INK, tint="#c8d4e0", thick=17, halo=None):
    """Two cans, silver and black, and somebody keeping watch."""
    ms = letters(t, word, x, y, w, h, thick, thick * 0.9, 0.12, 0.06, 0.25, tips=False)
    ms = [grow(m, 2) for m in ms]
    yy, xx = np.mgrid[0 : t.h, 0 : t.w]
    if halo:
        put(t, grow(np.any(ms, 0), 8), halo)
    for m in ms:
        put(t, shift(grow(m, 3), 4, 4), line)
        put(t, grow(m, 3), line)
        put(t, m, tint)
        f = (yy - y) / h + 0.05 * np.sin(xx * 0.09)
        put(t, m & (f > 0.46) & (f < 0.58), "#4a5868")
        put(t, m & (f >= 0.58), "#9aa8b4")
        put(t, m & (f < 0.12), "#ffffff")
        put(t, m & ~shift(m, 3, 3), "#ffffff", 0.7)
        put(t, m & (cloud(t.r, t.h, t.w, 5) > 0.75), "#7a828a", 0.6)


def roller(t, word, x, y, w, h, c="#f0ece4", thick=11, gap=0.3, drip=6):
    """House paint on a long pole."""
    m = np.any(letters(t, word, x, y, w, h, thick, thick * 0.9, 0.0, gap, 0.25, tips=False), 0)
    edge = cloud(t.r, t.h, t.w, 2)
    m = (m & (edge > -0.97)) | (grow(m, 1) & (edge > 0.55))
    dry = t.r.uniform(0, 1, (t.h, t.w // 2 + 1)).repeat(2, 1)[:, : t.w]
    dry = (dry + np.roll(dry, 1, 0) + np.roll(dry, 2, 0) + np.roll(dry, 3, 0)) / 4
    put(t, m & (dry < 0.78), c)
    ys, xs = np.nonzero(m & ~shift(m, 0, -1))
    for i in t.r.integers(0, len(xs), drip):
        t.rect(xs[i], ys[i], 2, int(t.r.integers(5, 20)), c)


def ghost(t, lines, ink="#f0e4c8", ground=None, mix=0.62, frame=True):
    """What the building sold a hundred years ago. lines: words, where from the top, how high, how thick."""
    left = (0.55 + 0.45 * cloud(t.r, t.h, t.w, 7) - 0.5 * (cloud(t.r, t.h, t.w, 2) > 0.5)).clip(0, 1)
    base = t.a[..., :3].copy()
    if ground:
        put(t, np.ones((t.h, t.w), bool), ground)
    if frame:
        for q in (4, 9):
            put(t, box(t, q, q, t.w - 2 * q, t.h - 2 * q) & ~box(t, q + 2, q + 2, t.w - 2 * q - 4, t.h - 2 * q - 4), ink)
    for word, y, h, thick, inset in lines:
        put(t, np.any(letters(t, word, inset, y, t.w - 2 * inset, h, thick, max(2, thick * 0.34), 0, 0.42, 0, thick * 0.3), 0), ink)
    k = (left * mix * 1.5).clip(0, 0.92)[..., None]
    t.a[..., :3] = base * (1 - k) + t.a[..., :3] * k


def hose(t, hand_, word, x, y, w, h, c, thick=7):
    """A fire extinguisher filled with paint: it does not do small. hand_: the letters of tag()."""
    fresh = t.a.copy()
    t.a[..., :3] = -1
    step = w / len(word)
    for k, ch in enumerate(word):
        for q in hand_[ch]:
            curve(t, [(x + step * (k + q[i] * 0.9) + (1 - q[i + 1]) * h * 0.2, y + q[i + 1] * h) for i in (0, 2, 4)], c, thick)
    m = t.a[..., 0] >= 0
    t.a = fresh
    mist = np.zeros(m.shape)
    for k in (3, 6, 10):
        mist += grow(m, k) * 0.22
    put(t, t.r.random(m.shape) < mist, c, 0.55)
    put(t, m, c)
    ys, xs = np.nonzero(m & ~shift(m, 0, -1))
    for i in t.r.integers(0, len(xs), 22):
        t.rect(xs[i], ys[i], 2, int(t.r.integers(8, 46)), c)


def buffed(t, cols, tag_=None):
    """The council was here, four times, with whatever was left in the van."""
    for k in range(9):
        w, h = int(t.r.integers(34, 84)), int(t.r.integers(20, 48))
        x, y = int(t.r.integers(-4, t.w - 30)), int(t.r.integers(4, max(6, t.h - h)))
        m = box(t, x, y, w, h)
        put(t, m, cols[k % len(cols)], 0.93)
        mul(t, 1 + 0.05 * cloud(t.r, t.h, t.w, 3), m)
        for _ in range(3):
            t.rect(x + int(t.r.integers(0, w)), y + h, 2, int(t.r.integers(3, 12)), cols[k % len(cols)])
    if tag_:
        tag_(t)


# ---------------------------------------------------------------- pictures without anybody in them
def bands(t, pts, cols, wide=9, bg=None):
    """Stripes side by side that run along a line and turn with it."""
    if bg:
        put(t, np.ones((t.h, t.w), bool), bg)
    y, x = np.mgrid[0 : t.h, 0 : t.w] + 0.5
    best, side = np.full(x.shape, 1e9), np.zeros(x.shape)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        k = (((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)).clip(0, 1)
        d = np.hypot(x - ax - k * dx, y - ay - k * dy)
        s = np.sign((x - ax) * dy - (y - ay) * dx)
        near = d < best - 1e-6
        best, side = np.where(near, d, best), np.where(near, s, side)
    f = best * side / wide + len(cols) / 2
    for k, c in enumerate(cols):
        if c:
            put(t, (f >= k) & (f < k + 1), c)


def dazzle(t, a, b, step=11, at=(0.35, 0.5), wave=9.0):
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    cx, cy = at[0] * t.w, at[1] * t.h
    r = np.hypot(x - cx, y - cy)
    f = r + wave * np.sin(np.arctan2(y - cy, x - cx) * 5 + r * 0.045)
    put(t, np.ones((t.h, t.w), bool), a)
    put(t, (f / step) % 2 < 1, b)


def folds(t, a, b, step=10):
    """A flat striped wall that looks like cloth."""
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    f = y + 13 * np.sin(x * 0.045) + 7 * np.sin(x * 0.11 + 1.3)
    put(t, np.ones((t.h, t.w), bool), a)
    put(t, (f / step) % 2 < 1, b)
    mul(t, 1 + 0.28 * np.cos(x * 0.045 + 0.4) + 0.1 * np.cos(x * 0.11 + 1.3))


def heights(t, bg, line, fills=(), n=7, size=20):
    """A map of somewhere steep."""
    f = cloud(t.r, t.h, t.w, size) * 0.5 + 0.5
    put(t, np.ones((t.h, t.w), bool), bg)
    for k, c in enumerate(fills):
        put(t, f > (k + 1) / (len(fills) + 1), c)
    gy, gx = np.gradient(f * n)
    put(t, np.abs((f * n) % 1 - 0.5) < 1.1 * np.hypot(gx, gy) + 0.01, line)


def blocks(t, cols, cell=40):
    """Quarter circles, half circles and squares, one to a tile."""
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    for i in range(-(-t.w // cell)):
        for j in range(-(-t.h // cell)):
            q = box(t, i * cell, j * cell, cell, cell)
            a, b, c = t.r.permutation(len(cols))[:3]
            put(t, q, cols[a])
            cx, cy = i * cell + cell * t.r.integers(2), j * cell + cell * t.r.integers(2)
            kind = t.r.integers(5)
            d = np.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if kind < 2:
                put(t, q & (d < cell), cols[b])
                put(t, q & (d < cell * 0.5), cols[c])
            elif kind == 2:
                put(t, q & (np.hypot(x + 0.5 - (i + 0.5) * cell, y + 0.5 - (j + 0.5) * cell) < cell * 0.36), cols[b])
            elif kind == 3:
                put(t, q & ((x - i * cell) + (y - j * cell) < cell), cols[b])
            else:
                put(t, q & ((y // (cell // 5)) % 2 == 0), cols[b])


def stitch(t, rows, cols, k=4, x0=0, y0=0):
    """A pattern written out in letters, one square of paint each, repeated over the wall."""
    g = np.array([[" .xo#".index(c) for c in r] for r in rows])
    yy, xx = np.mgrid[0 : t.h, 0 : t.w]
    m = g[(yy // k + y0) % g.shape[0], (xx // k + x0) % g.shape[1]]
    for i, c in enumerate(cols):
        if c:
            put(t, m == i, c)


def scales(t, a, b, c, cell=32):
    """The sea, as rows of overlapping rings."""
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    for j in range(-1, t.h // (cell // 4) + 6):
        for i in range(-1, t.w // cell + 2):
            d = np.hypot(x + 0.5 - (i + (j % 2) / 2) * cell, y + 0.5 - j * cell / 4 - cell * 0.4)
            for k, ink in enumerate((a, b, a, c, a, b)):
                put(t, d < cell * 0.5 * (1 - k / 6), ink)


def lobes(t, bg, a, b, cell=40):
    """Four petals to a tile, over and over."""
    put(t, np.ones((t.h, t.w), bool), bg)
    for i in range(-1, t.w // cell + 2):
        for j in range(-1, t.h // cell + 2):
            x, y = i * cell, j * cell
            for k in range(4):
                an = np.pi / 4 + k * np.pi / 2
                cx, cy = x + np.cos(an) * cell * 0.34, y + np.sin(an) * cell * 0.34
                put(t, ellipse(t, cx, cy, cell * 0.30, cell * 0.17, an), a)
                put(t, ellipse(t, cx, cy, cell * 0.17, cell * 0.06, an), b)
            put(t, ellipse(t, x, y, 3, 3), b)


def ridges(t, sky, cols, sunny=None, seed=1.0, rough=1.0):
    """A screen print of the way home: a few flat inks, one behind the other."""
    for k, c in enumerate(sky):
        put(t, box(t, 0, t.h * k // len(sky), t.w, t.h // len(sky) + 1), c)
    if sunny:
        put(t, ellipse(t, sunny[0] * t.w, sunny[1] * t.h, sunny[2] * t.h, sunny[2] * t.h), sunny[3])
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    for k, c in enumerate(cols):
        f = (k + 1) / (len(cols) + 0.6)
        top = t.h * (0.28 + 0.62 * f) - rough * t.h * 0.13 * (np.sin(x * 0.021 * (1 + k * 0.4) + seed * (k + 2)) + 0.6 * np.sin(x * 0.053 + seed * 3 * k) + 0.25 * np.sin(x * 0.17 + k))
        put(t, y > top, c)


def mirrored(t, bg, cols, n=34):
    """Folded down the middle and painted on both sides at once."""
    put(t, np.ones((t.h, t.w), bool), bg)
    c = t.w / 2
    for k in range(n):
        f = 1 - k / n
        x, y = t.r.uniform(0, 0.46) * t.w * (0.4 + f * 0.6), t.r.uniform(0.04, 0.96) * t.h
        r, a, kind, ink = (3 + 15 * f) * t.h / 100 + 2, t.r.uniform(0, np.pi), t.r.integers(4), cols[int(t.r.integers(len(cols)))]
        for s in (-1, 1):
            if kind == 0:
                put(t, ellipse(t, c + s * x, y, r, r), ink)
                put(t, ellipse(t, c + s * x, y, r * 0.55, r * 0.55), bg)
                put(t, ellipse(t, c + s * x, y, r * 0.28, r * 0.28), cols[(k + 1) % len(cols)])
            elif kind == 1:
                put(t, ellipse(t, c + s * x, y, r * 1.7, r * 0.5, s * a), ink)
            elif kind == 2:
                put(t, poly(t, [(c + s * x, y - r), (c + s * (x + r), y + r), (c + s * (x - r), y + r)]), ink)
            else:
                for q in range(4):
                    put(t, ellipse(t, c + s * (x + q * r * 0.8), y, r * 0.24, r * 0.24), ink)


def leaves_ink(t, ink, bg=None, vein=None, n=9):
    """Big leaves, one colour, veins left out."""
    if bg:
        put(t, np.ones((t.h, t.w), bool), bg)
    for k in range(n):
        x, y = (k + t.r.uniform(0.2, 0.8)) * t.w / n, t.h * t.r.uniform(0.75, 1.08)
        a, l = -np.pi / 2 + t.r.normal() * 0.5, t.h * t.r.uniform(0.75, 1.15)
        ca, sa = np.cos(a), np.sin(a)
        m = ellipse(t, x + ca * l / 2, y + sa * l / 2, l / 2, l * 0.21, a)
        old = t.a[..., :3].copy()
        halo = grow(m, 2) & ~m
        if bg:
            put(t, halo, bg)
        put(t, m, ink[k % len(ink)])
        gone = np.zeros_like(m)
        yy, xx = np.mgrid[0 : t.h, 0 : t.w]
        u, v = (xx - x) * ca + (yy - y) * sa, -(xx - x) * sa + (yy - y) * ca
        gone |= np.abs(v) < 1.2
        gone |= np.abs((u - np.abs(v) * 0.9) % 13 - 6.5) < 1.3
        put(t, m & gone, vein or bg) if (vein or bg) else t.a.__setitem__((m & gone, slice(0, 3)), old[m & gone])


def serpent(t, c, spots, belly, line=INK, thick=15, waves=2.4, eye="#ffd83a"):
    """From one end of the wall to the other."""
    xs = np.linspace(-6, t.w * 0.86, 220)
    ys = t.h * 0.5 + t.h * 0.27 * np.sin(xs / t.w * waves * 2 * np.pi)
    yy, xx = np.mgrid[0 : t.h, 0 : t.w]
    d = np.full((t.h, t.w), 1e9)
    along = np.zeros((t.h, t.w))
    for k, (x, y) in enumerate(zip(xs, ys)):
        q = np.hypot(xx - x, yy - y) - thick * (0.35 + 0.65 * min(1, k / 60)) * 0.9
        along = np.where(q < d, k, along)
        d = np.minimum(d, q)
    x, y = xs[-1], ys[-1]
    skull_ = ellipse(t, x + 12, y - 1, 19, 12, 0.1)
    put(t, (d < 3) | grow(skull_, 3), line)
    put(t, d < 0, c)
    put(t, (d < 0) & ((along // 9) % 2 == 0) & (d > -thick * 0.55), spots)
    put(t, (d < 0) & (d > -3.4) & ((along // 3) % 2 == 0), belly)
    put(t, skull_, c)
    put(t, ellipse(t, x + 16, y - 5, 4, 3.4), eye)
    put(t, ellipse(t, x + 17, y - 5, 1.2, 3.2), line)
    for s in (-1, 1):
        curve(t, [(x + 30, y + 2), (x + 38, y + 2), (x + 46, y + 2 + s * 5)], "#e8303a", 2)


def moth(t, x, y, s, ink="#f0ece4", eye=None):
    """Pinned out flat."""
    for f in (-1, 1):
        P = lambda *q: poly(t, [(x + f * a * s, y + b * s) for a, b in q])
        for wing, spot, r in ((P((2, -10), (18, -30), (46, -36), (50, -26), (38, -4), (20, 4), (3, 2)), (34, -20), 6.5), (P((3, 1), (20, 4), (32, 12), (26, 30), (16, 34), (6, 18)), (20, 16), 5)):
            put(t, grow(wing, 2), ink)
            put(t, wing, INK)
            yy, xx = np.mgrid[0 : t.h, 0 : t.w]
            d = np.hypot(xx - x, yy - y + 4 * s)
            put(t, wing & ((d / s) % 5 < 2.0), ink)
            q = ellipse(t, x + f * spot[0] * s, y + spot[1] * s, r * s, r * s)
            put(t, grow(q, 2), INK)
            put(t, q, eye or ink)
            put(t, ellipse(t, x + f * spot[0] * s, y + spot[1] * s, r * 0.5 * s, r * 0.5 * s), INK)
        curve(t, [(x, y - 14 * s), (x + f * 6 * s, y - 26 * s), (x + f * 15 * s, y - 30 * s)], ink, 2)
    put(t, ellipse(t, x, y + 2 * s, 4.4 * s, 17 * s), ink)
    for k in range(5):
        put(t, box(t, int(x - 4 * s), int(y + (2 + k * 3.4) * s), int(8 * s), max(1, int(s))), INK)


def wires(t, c, birds, s=1.5):
    """birds: where along the wall, which wire, facing left or right."""
    sag = lambda k, x: 26 + k * 28 + 36 * x / t.w * (1 - x / t.w)
    for k in range(2):
        curve(t, [(0, 26 + k * 28), (t.w / 2, 44 + k * 28), (t.w, 26 + k * 28)], c, 2)
    for x, k, f in birds:
        y = sag(k, x) - 8 * s
        put(t, ellipse(t, x, y, 9 * s, 5 * s, f * -0.6), c)
        put(t, ellipse(t, x + f * 7 * s, y - 7 * s, 3.8 * s, 3.6 * s), c)
        put(t, poly(t, [(x + f * 10 * s, y - 8.5 * s), (x + f * 15 * s, y - 6.5 * s), (x + f * 10 * s, y - 5 * s)]), c)
        put(t, poly(t, [(x - f * 5 * s, y + 1 * s), (x - f * 15 * s, y + 13 * s), (x - f * 11 * s, y + 15 * s), (x - f * 2 * s, y + 5 * s)]), c)
        t.rect(int(x) - 1, int(y + 4 * s), 2, int(4 * s) + 1, c)


def rider(t, x, y, s, c, turn=0.0, f=1, w=2.6, wheels=None):
    """Somebody on a track bike from the side, x, y the crank. turn: where the pedals are."""
    q = lambda a, b: (x + f * a * s, y + b * s)
    rear, front, seat, bars, neck = q(-10, -1), q(14, -1), q(-4, -15), q(12, -16), q(9.5, -15)
    for hub in (rear, front):
        put(t, ellipse(t, *hub, 9 * s, 9 * s) & ~ellipse(t, *hub, 9 * s - w * 0.75, 9 * s - w * 0.75), wheels or c)
    for a, b in ((rear, q(0, 0)), (rear, seat), (q(0, 0), seat), (q(0, 0), neck), (seat, neck), (neck, front), (neck, bars)):
        curve(t, [a, b], c, w * 0.7)
    hip, shoulder, grip = q(-5, -19), q(5.5, -29.5), q(13, -17)
    for side in (0, np.pi):
        foot_ = (x + f * np.cos(turn + side) * 4 * s, y + np.sin(turn + side) * 4 * s)
        dx, dy = foot_[0] - hip[0], foot_[1] - hip[1]
        d = np.hypot(dx, dy)
        k = np.sqrt(max(0, (11.6 * s) ** 2 - d * d / 4))
        knee = (hip[0] + dx / 2 + f * dy / d * k * 1.0, hip[1] + dy / 2 - f * dx / d * k)
        curve(t, [hip, knee], c, w * 1.7)
        curve(t, [knee, foot_], c, w * 1.3)
        curve(t, [foot_, (foot_[0] + f * 3 * s, foot_[1])], c, w * 1.2)
    for k in np.linspace(0, 1, 5):
        put(t, ellipse(t, hip[0] + (shoulder[0] - hip[0]) * k, hip[1] + (shoulder[1] - hip[1]) * k - np.sin(k * np.pi) * 1.4 * s, 3.4 * s, 3.2 * s), c)
    curve(t, [shoulder, q(8, -21), grip], c, w * 1.3)
    put(t, ellipse(t, *q(9.5, -34), 3.2 * s, 3.7 * s), c)
    put(t, ellipse(t, *q(-1.5, -28), 4.6 * s, 3.4 * s, -f * 0.7), c)  # the bag


def plans(t, bg="#1c3a7a", ink="#dce8ff"):
    """A bike, as the people who weld it would like it explained."""
    put(t, np.ones((t.h, t.w), bool), bg)
    for k in range(0, t.w, 16):
        mul(t, 1.16, box(t, k, 0, 1, t.h))
    for k in range(0, t.h, 16):
        mul(t, 1.16, box(t, 0, k, t.w, 1))
    s = min(t.h / 80, t.w / 126)
    x, y = t.w * (0.42 if t.w > t.h else 0.5), t.h * 0.60
    q = lambda a, b: (x + a * s, y + b * s)
    rear, front, seat, neck, crank = q(-42, 4), q(48, 4), q(-14, -36), q(32, -35), q(0, 8)
    for hub in (rear, front):
        for r in (23, 20):
            put(t, ellipse(t, *hub, r * s, r * s) & ~ellipse(t, *hub, r * s - 1.6, r * s - 1.6), ink)
        for a in np.arange(8) * np.pi / 4 + 0.2:
            curve(t, [hub, (hub[0] + np.cos(a) * 20 * s, hub[1] + np.sin(a) * 20 * s)], ink, 1)
    for a, b in ((rear, crank), (rear, seat), (crank, seat), (crank, neck), (seat, neck), (neck, front)):
        d = np.hypot(b[0] - a[0], b[1] - a[1])
        ox, oy = -(b[1] - a[1]) / d * 1.9, (b[0] - a[0]) / d * 1.9
        for e in (-1, 1):
            curve(t, [(a[0] + ox * e, a[1] + oy * e), (b[0] + ox * e, b[1] + oy * e)], ink, 1.5)
    for r in (7, 3):
        put(t, ellipse(t, *crank, r * s, r * s) & ~ellipse(t, *crank, r * s - 1.6, r * s - 1.6), ink)
    curve(t, [q(-20, -39), q(-8, -39)], ink, 3)
    curve(t, [neck, q(34, -41), q(46, -41), q(49, -32), q(42, -29)], ink, 2.4)
    for a, b in ((q(-42, 32), q(48, 32)), (q(78, -36), q(78, 8))):
        curve(t, [a, b], ink, 1)
        for e in (a, b):
            put(t, ellipse(t, *e, 2.4, 2.4), ink)
    t.text("993", int(x), int(y + 25 * s), ink, 1)
    for k, n in enumerate((44, 34, 40, 26)):
        t.rect(int(t.w * 0.80), int(t.h * (0.2 if t.w > t.h else 0.06)) + k * 9, n, 2, ink)


def types(t, bg, ink, accent, word, small=()):
    """A poster by somebody who owns one typeface and is very sure about it."""
    put(t, np.ones((t.h, t.w), bool), bg)
    put(t, np.any(letters(t, word, t.w * 0.05, t.h * 0.42, t.w * 0.90, t.h * 0.52, min(t.h * 0.17, t.w * 0.17 / len(word) * 2), t.h * 0.12, 0, 0.12), 0), ink)
    t.rect(0, int(t.h * 0.08), int(t.w * 0.62), int(t.h * 0.08), accent)
    put(t, ellipse(t, t.w * 0.84, t.h * 0.24, t.h * 0.17, t.h * 0.17), accent)
    for k, n in enumerate(small):
        t.rect(int(t.w * 0.05), int(t.h * 0.2) + k * 5, n, 2, ink)
