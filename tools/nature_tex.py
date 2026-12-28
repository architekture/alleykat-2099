"""Everything that grows, and the ground it grows in. Ground is painted at 256 and saved at 128, a tile of 12 m, the same
size of texel as the walls. Each kind of country has four: the soil, the rock where it gets steep, <soil>_mix for in between
and <soil>_edge for the strip along the road, whose left side lies against the asphalt."""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texlib import rgb
from walls_tex import cloud, crack, ellipse, half, mul, new, out

N = 256


def ramp(v, cols):
    """Paint for every v from 0 to 1, in steps, the way a small palette has it."""
    c = np.array([rgb(k) for k in cols])
    p = np.round(np.clip(v, 0, 1) * (len(c) - 1) * 3) / 3
    i = np.minimum(p.astype(int), len(c) - 2)
    f = (p - i)[..., None]
    return c[i] * (1 - f) + c[i + 1] * f


def rough(t, size, small, grain=0.10):
    """How high the ground lies, about 0 to 1."""
    r = t.r
    return (
        0.5
        + 0.24 * cloud(r, t.h, t.w, size)
        + 0.13 * cloud(r, t.h, t.w, small)
        + r.uniform(-grain, grain, (t.h, t.w))
    )


def relief(t, h, k):
    """Light from the top left over a surface that is h high."""
    d = 2 * h - np.roll(h, 1, 0) - np.roll(h, 1, 1)
    mul(t, np.clip(1 - k * d, 0.55, 1.4))


def stones(t, n, cols, big, where=None):
    """Lit on top, with a shadow under them. They wrap round the edges of the tile."""
    r = t.r
    for _ in range(n):
        x, y, s = r.integers(0, t.w), r.integers(0, t.h), r.uniform(1, big)
        if where is not None and not where[y, x]:
            continue
        c = rgb(cols[r.integers(len(cols))]) * r.uniform(0.85, 1.12)
        k = int(s) + 2
        for j in range(-k, k + 1):
            for i in range(-k, k + 1):
                d, under = np.hypot(i / 1.3, j), np.hypot((i - 1) / 1.3, j - 1.5)
                p = t.a[(y + j) % t.h, (x + i) % t.w]
                if d <= s:
                    p[:3] = c * (1.0 - 0.32 * (i + 2 * j) / (2.2 * s + 1))
                elif under <= s:
                    p[:3] *= 0.62


def blades(t, n, v, cols, tall=(3, 8), where=None, lift=0.25):
    """Grass, tuft by tuft: a dark root and a light tip."""
    r = t.r
    ys, xs = np.nonzero(np.ones((t.h, t.w), bool) if where is None else where)
    for k in r.integers(0, len(ys), n):
        x, y = xs[k], ys[k]
        c = ramp(np.array(v[y, x] + r.uniform(-0.25, lift)), cols)
        n_, lean = int(r.integers(*tall)), r.uniform(-0.35, 0.35)
        for k in range(n_):
            t.a[(y - k) % t.h, int(x + lean * k) % t.w, :3] = c * (
                0.72 + 0.42 * k / n_
            )


def grassy(name, cols, bare, dots=(), worn=0.86, n=9000):
    t = new(N, N, cols[1], name)
    v = rough(t, 16, 4)
    t.a[..., :3] = ramp(v, cols)
    thin = cloud(t.r, N, N, 11) + 0.3 * cloud(t.r, N, N, 3) > worn
    t.a[thin, :3] = ramp(v, bare)[thin]
    relief(t, v, 0.35)
    stones(t, 260, bare, 2.4, thin)
    blades(t, n, v, cols, where=~thin)
    blades(t, 260, v, cols, where=thin)
    for c in dots:  # whatever is in flower, a few together
        for _ in range(9):
            x, y = t.r.integers(0, N, 2)
            for _ in range(7):
                i, j = (t.r.normal(0, 7, 2) + (x, y)).astype(int) % N
                t.a[j : j + 2, i : i + 2, :3] = rgb(c) * t.r.uniform(0.8, 1.1)
    return t


def earth(name, cols, rocks, green, tufts=260, n=420, big=3.2):
    t = new(N, N, cols[1], name)
    v = rough(t, 18, 5)
    t.a[..., :3] = ramp(v, cols)
    relief(t, v, 0.55)
    for _ in range(9):
        crack(t)
    stones(t, n, rocks, big)
    for _ in range(tufts // 14):  # it grows in clumps, or not at all
        x, y = t.r.integers(0, N, 2)
        near = np.zeros((N, N), bool)
        near[ellipse(t, x, y, t.r.uniform(5, 15), t.r.uniform(4, 9))] = True
        mul(t, 0.8, near)
        blades(t, near.sum() // 5, v, green, (3, 8), near)
    return t


def rock(name, cols, layer=0.0, step=22, moss=None, cracks=26, runs=0.0):
    """layer: how much of it is beds of stone. runs: how much of it is what rain cuts, straight down."""
    t = new(N, N, cols[1], name)
    r = t.r
    y, x = np.mgrid[0:N, 0:N]
    h = (
        0.5
        + 0.22 * cloud(r, N, N, 18)
        + 0.17 * cloud(r, N, N, 6)
        + 0.08 * cloud(r, N, N, 2)
    )
    if layer:
        beds = N // step
        at = y * beds / N + 0.55 * cloud(r, N, N, 30) + 0.12 * cloud(r, N, N, 5)
        k = np.floor(at).astype(int) % beds
        h = (
            h * (1 - layer * 0.5)
            + layer * (r.uniform(-0.16, 0.16, beds)[k])
            + layer * 0.30 * (0.5 - at % 1.0)
        )
    if runs:
        gully = np.abs(cloud(r, 1, N, 5).repeat(N, 0) + 0.5 * cloud(r, N, N, 12))
        h = h - runs * np.clip(0.35 - gully, 0, 1)
    t.a[..., :3] = ramp(h + r.uniform(-0.07, 0.07, (N, N)), cols)
    relief(t, h, 2.0)
    for _ in range(cracks):
        crack(t)
    if moss:
        on = cloud(r, N, N, 9) + 0.4 * cloud(r, N, N, 2) > 0.62
        blades(t, 1100, h, moss, (2, 6), on)
    return t


def snow(name):
    t = new(N, N, "#dfe6f2", name)
    h = 0.62 + 0.22 * cloud(t.r, N, N, 22) + 0.08 * cloud(t.r, N, N, 7)
    y, x = np.mgrid[0:N, 0:N]
    h = h + 0.05 * cloud(t.r, N, N, 9) * np.sin((y * 6 + 90 * cloud(t.r, N, N, 26)) * 2 * np.pi / 64)
    t.a[..., :3] = ramp(
        h + t.r.uniform(-0.05, 0.05, (N, N)), ["#aebbd4", "#d2dbeb", "#e6ecf6", "#f4f8ff"]
    )
    relief(t, h, 1.1)
    blades(t, 150, h, ["#6a5c50", "#8a7a64", "#a8946e"], (4, 9), cloud(t.r, N, N, 7) > 0.9)  # last summer's grass
    stones(t, 16, ["#6a6c78", "#7c7e8a"], 3)
    return t


def snowrock(name):
    t = rock(name, ["#4a4c58", "#6a6c78", "#868894", "#a2a4b0"], 0.7, 30, cracks=30)
    light = t.a[..., :3].mean(2)
    lies = 0.6 * cloud(t.r, N, N, 7) + (light - light.mean()) / 45 > 0.28
    t.a[lies, :3] = rgb("#dfe6f2") * t.r.uniform(0.92, 1.05, (N, N, 1))[lies]
    mul(t, 0.7, ~lies & np.roll(lies, 1, 0))
    return t


def terraces(name):
    """Hillsides cut into steps, each with something growing on it."""
    green = ["#2c4c24", "#4c8038", "#6aa044", "#86b850"]
    t = new(N, N, green[1], name)
    r = t.r
    v = rough(t, 14, 4)
    t.a[..., :3] = ramp(v, green)
    wave = (4 * cloud(r, 1, N, 20)[0]).round().astype(int)
    for k, top in enumerate(range(0, N, 32)):
        crop = k % 4
        for x in range(N):
            y0 = top + wave[x]
            for d in range(32):
                p = t.a[(y0 + d) % N, x]
                if d < 8:  # the bank, red earth with roots hanging over it
                    p[:3] = rgb("#94502e") * (1.1 - 0.07 * d) * r.uniform(0.86, 1.12)
                    if d < 2 + (x * 7 + k) % 5 // 2:
                        p[:3] = rgb(green[1 + x % 2])
                elif d < 11:
                    p[:3] *= 0.6
        if crop == 3:  # lying fallow
            on = (np.mgrid[0:N, 0:N][0] - top - 11) % N < 20
            t.a[on, :3] = ramp(v, ["#6a3c24", "#94502e", "#a8643c"])[on]
            continue
        gap = (6, 9, 13)[crop]
        for row in (17, 24, 31):
            for x in range(r.integers(0, gap), N, gap):
                if r.random() < 0.08:
                    continue
                c = rgb(green[r.integers(1, 4)]) * r.uniform(0.9, 1.15)
                for j in range(-3, 3):
                    for i in range(-2, 3):
                        if abs(i) + abs(j) < 4 and r.random() < 0.85:
                            q = (top + row + wave[x] + j) % N, (x + i) % N
                            t.a[q][:3] = c * (0.8 - 0.09 * j)
    return t


def country(soil, steep, a, b, gravel):
    """The four pictures of one kind of country, from the soil and the rock."""
    half(a), half(b)
    n = a.w
    m = new(n, n, "#000000", soil + "_mix")
    show = 0.8 * cloud(m.r, n, n, 9) + 0.5 * cloud(m.r, n, n, 3) > 0.05
    m.a[..., :3] = np.where(show[..., None], b.a[..., :3], a.a[..., :3])
    mul(m, 0.74, show & ~np.roll(show, 1, 0))
    e = new(n // 2, n, "#000000", soil + "_edge")
    e.a[..., :3] = a.a[:, : n // 2, :3]
    far = np.arange(n // 2)[None] + 7 * cloud(e.r, n, n // 2, 6) + e.r.uniform(-5, 5, (n, n // 2))
    grit = ramp(rough(e, 6, 2, 0.3), gravel)
    e.a[far < 13, :3] = grit[far < 13]
    thin = (far >= 13) & (far < 21)
    e.a[thin, :3] = e.a[thin, :3] * 0.55 + grit[thin] * 0.45
    mul(e, 0.8, np.broadcast_to(np.arange(n // 2)[None] < 2, (n, n // 2)))
    for t, name in ((a, soil), (b, steep), (m, soil + "_mix"), (e, soil + "_edge")):
        out(t, name, False)


def grounds():
    grit = ["#3c3a3e", "#5c5852", "#7c766a", "#a09888"]
    a = grassy("meadow", ["#3e5230", "#5e7038", "#7e8a44", "#b0a858"],
               ["#6a5a3e", "#8a7650", "#a48e62"], ["#e88a30", "#e8c850"])
    b = rock("cliff", ["#4c4a3e", "#736c56", "#908870", "#b4ac8e"], 0.6, 28, ["#4e5a34", "#66703e", "#8a8a4c"])
    country("meadow", "cliff", a, b, grit)
    a = grassy("andes", ["#223a22", "#345430", "#4a6e3a", "#6a8a48"],
               ["#4a3626", "#6a5038", "#7e6248"], ["#c8b04a"], 0.9)
    b = rock("andesrock", ["#423229", "#665041", "#806652", "#a0826a"], 0.25, 32,
             ["#2e4426", "#40603a", "#5a7a44"], runs=0.5)
    country("andes", "andesrock", a, b, ["#38322e", "#544a42", "#74685a", "#948672"])
    a = earth("desert", ["#8a5a3a", "#a87048", "#b88258", "#d0a074"],
              ["#8a5a3a", "#a4785a", "#6e4a38", "#c89a74"], ["#5a5a32", "#7a7a42", "#a09a5a"])
    b = rock("rock", ["#6a3e34", "#925846", "#b07058", "#d08e70"], 0.9, 24, cracks=34)
    country("desert", "rock", a, b, ["#6a4838", "#8a6248", "#a87e5e", "#c49c78"])
    a = earth("redearth", ["#7a3820", "#9a4a2a", "#b05a34", "#c47446"],
              ["#7a3a24", "#a85a3a", "#c88058"], ["#3a6430", "#4a7a34", "#6c9a40"], 420, 300, 2.6)
    country("redearth", "terraces", a, terraces("terraces"), ["#6a3420", "#8a4a2c", "#a86a44", "#c08860"])
    country("snow", "snowrock", snow("snow"), snowrock("snowrock"), ["#6a6a78", "#8c8e9c", "#b4b8c8", "#d8deea"])
    out(grassy("grass", ["#28401f", "#3a5630", "#4c6a3a", "#667e46"], ["#4e4230", "#685840", "#7c6c50"], ["#c8c080"], 0.88), "grass")
    t = earth("sand", ["#a07a52", "#bc966e", "#cca880", "#dcc09c"], ["#a8845e", "#8a6a4c", "#d8b896"], ["#6a6a3a", "#8a8a4a"], 60, 160, 2.2)
    y, x = np.mgrid[0:N, 0:N]  # where the last flood ran
    mul(t, 1 + 0.10 * cloud(t.r, N, N, 12) * np.sin((x * 6 + 110 * cloud(t.r, N, N, 26)) * 2 * np.pi / 128))
    out(t, "sand")
    t = new(N, N, "#1d3a4c", "water")
    h = 0.5 + 0.3 * cloud(t.r, N * 4, N, 12)[::4] + 0.12 * cloud(t.r, N * 4, N, 5)[::4]
    t.a[..., :3] = ramp(h + t.r.uniform(-0.04, 0.04, (N, N)), ["#122836", "#1a3546", "#224456", "#34627a"])
    for y, x in zip(*np.nonzero((h > 0.72) & (t.r.random((N, N)) < 0.045))):  # the city, in the crests of the waves
        c = rgb(["#c8587a", "#e89050", "#3f7c90", "#3f7c90"][t.r.integers(4)])
        for i in range(t.r.integers(4, 20)):
            t.a[y : y + 2, (x + i) % N, :3] = c * t.r.uniform(0.8, 1.05)
    out(t, "water")


# ---------------------------------------------------------------- what grows: cutouts, lit from above
def light(cols):
    return sorted(cols, key=lambda c: rgb(c).sum())


def canopy(name, cols, sx, sy, n, big=6.0, small=2.0, reach=21, gaps=0.05):
    """Clumps of leaves from the top down, so that each lies in front of the shade under the one above it."""
    cols = light(cols)
    t = new(64, 64, cols[0], name, 0)
    r = t.r
    shades = [rgb(cols[0]) * 0.62] + [rgb(c) for c in cols] + [rgb(cols[-1]) * 1.12]
    yy, xx = np.mgrid[0:64, 0:64] + 0.5
    a, d = r.uniform(0, 2 * np.pi, n), r.uniform(0, reach, n)
    X, Y = 32 + np.cos(a) * d * sx, 32 + np.sin(a) * d * sy
    for k in np.argsort(Y + r.normal(0, 4, n)):
        s = r.uniform(small, big)
        dx, dy = xx - X[k], yy - Y[k]
        turn = np.arctan2(dy, dx)
        edge = s * (1 + 0.22 * np.sin(turn * 3 + r.uniform(0, 6)) + 0.16 * np.sin(turn * 7 + r.uniform(0, 6)))
        on = np.hypot(dx, dy) + r.uniform(-0.7, 0.7, (64, 64)) < edge
        up = 0.52 - 0.34 * dy / s - 0.14 * dx / s - 0.22 * (Y[k] - 32) / (reach * sy)
        q = np.clip((up + r.uniform(-0.2, 0.2, (64, 64))) * len(shades), 0, len(shades) - 1).astype(int)
        t.a[on, :3] = np.array(shades)[q][on]
        t.a[on, 3] = 255
    solid = t.a[..., 3] > 0
    t.a[solid & (r.random((64, 64)) < gaps), 3] = 0  # sky between the leaves
    rim = solid & ~(np.roll(solid, 2, 0) & np.roll(solid, -2, 0) & np.roll(solid, 2, 1) & np.roll(solid, -2, 1))
    t.a[rim & (r.random((64, 64)) < 0.3), 3] = 0
    t.a[[0, -1]] = t.a[:, [0, -1]] = (*rgb(cols[0]), 0)
    out(t, name, False)


def fir(name, cols, tiers, top, snowy):
    """Boughs that hang over the ones below, no two sides alike."""
    t = new(64, 64, cols[0], name, 0)
    r = t.r
    for y in range(top + 4, 62):  # dark between the boughs
        w = 1 + (y / 63) * 17
        t.rect(32 - w, y, 2 * w, 1, cols[0], 255)
    for k in reversed(range(tiers)):
        y0, deep = top + k * (54 - top) / tiers, 11 + 5 * k / tiers
        for side in (-1, 1):
            wide = (3.5 + ((y0 + deep) / 63) ** 1.15 * 26) * r.uniform(0.80, 1.06)
            droop = r.uniform(0.45, 0.75)
            heavy = r.uniform(0.15, 0.6)
            for x in range(int(wide) + 1):
                f = x / wide
                high = y0 + deep * droop * f**1.3
                low = y0 + deep * (0.62 + 0.38 * f) + 2.4 * abs(np.sin(x * 0.8 + k)) + r.uniform(-1.6, 1.6) - 3 * f**6
                for y in range(int(high), int(min(low, 62)) + 1):
                    g = (y - high) / max(low - high, 1)
                    c = rgb(cols[min(int((1 - g) * len(cols) + r.uniform(-0.4, 0.8)), len(cols) - 1)])
                    if snowy and g < heavy * (0.75 + 0.6 * np.sin(x * 0.7 + k * 2.3)) + r.uniform(-0.12, 0.12):
                        c = rgb("#e4ecf6") * (1.0 - 0.45 * g)
                    i = 32 + side * x
                    if 0 <= i < 64:
                        t.a[y, i] = (*c, 255)
    t.a[:, [0, -1], 3] = 0
    t.a[-1, :, 3] = 0
    out(t, name, False)


def tuft(name, cols, n, tall, spread, wide=1, twigs=0.0, foot=None):
    """What stands knee-high beside the road. twigs: how much of it forks instead of bending over."""
    t = new(32, 32, cols[1], name, 0)
    r = t.r
    for k in range(n):
        x, a = 16 + r.normal(0, 2.4), r.normal(0, spread)
        long = tall * r.uniform(0.55, 1.0)
        y, steps, c = 31.0, int(long), rgb(cols[r.integers(len(cols))])
        for s in range(steps):
            f = s / steps
            if r.random() < twigs:
                a += r.choice((-0.7, 0.7))
            x, y = x + np.sin(a) * 1.0, y - np.cos(a) * 1.0
            a += 0.0 if twigs else np.sign(a) * 0.025
            for i in range(wide if f < 0.7 else 1):
                if 0 < int(x) + i < 31 and 0 < int(y) < 32:
                    t.a[int(y), int(x) + i] = (*(c * (0.6 + 0.6 * f)), 255)
    if foot:
        for x in range(4, 28):
            h = 3.5 * np.sin((x - 4) / 24 * np.pi) + r.uniform(0, 1.5)
            t.rect(x, 32 - h, 1, h, foot, 255)
    out(t, name, False)


def plants():
    tuft("tuft_meadow", ["#5e7038", "#8a8a44", "#b0a858", "#c8bc78"], 38, 28, 0.28)
    tuft("tuft_andes", ["#2c4a28", "#3e6436", "#5a7e42"], 24, 25, 0.42, 2)
    tuft("tuft_desert", ["#6a5a3a", "#8a7a48", "#7a7a42", "#a89a62"], 26, 22, 0.42, 1, 0.12)
    tuft("tuft_redearth", ["#3c6c30", "#4c8038", "#6aa044", "#8ab850"], 26, 27, 0.34, 2)
    tuft("tuft_snow", ["#6a5c50", "#8a7a64", "#a8946e"], 16, 26, 0.3, 1, 0.03, "#dfe6f2")
    canopy("leaves", ["#2c4626", "#3d5c30", "#4c6c38", "#263c24"], 1.25, 1.0, 74, 7, 3)
    canopy("cypress", ["#20382a", "#2c4a34", "#182c22", "#3a5a3c"], 1.35, 0.62, 90)
    canopy("euc", ["#5a7058", "#6e866a", "#465a48", "#88987a"], 0.8, 1.15, 78, 5.4)
    canopy("paloverde", ["#8aa844", "#a8b84a", "#6a8a38", "#d8c848"], 1.0, 0.8, 170, 2.6, 1, 27, 0.12)
    fir("fir", ["#122a22", "#1c3a30", "#24483a", "#34604a"], 5, 1, True)
    fir("fir_wet", ["#12261f", "#1a3a2e", "#245040", "#346452"], 6, 1, False)

    t = new(64, 64, "#4a4048", "bare", 0)  # bare branches, snow on top
    def branch(x, y, a, l, w):
        x1, y1 = x + np.cos(a) * l, y - np.sin(a) * l
        t.line(x, y, x1, y1, "#4a4048", w, 255)
        if w > 1:
            t.line(x + w - 1, y, x1 + w - 1, y1, "#2e2830", 1, 255)
        for f in np.arange(0, 1, 0.08):  # it has slid off here and there
            if t.r.random() < 0.72:
                t.rect(x + (x1 - x) * f, y + (y1 - y) * f - 1, 1, 1, "#e8eef8", 255)
        if l > 3.4:
            for d in (-0.5, 0.45):
                branch(x1, y1, a + d + t.r.uniform(-0.25, 0.25), l * t.r.uniform(0.62, 0.78), max(1, w - 1))
    for a in (0.65, 1.15, 1.45, 1.9, 2.5):
        branch(32, 62, a, 17, 3)
    t.a[[0, -1], :, 3] = 0
    t.a[:, [0, -1], 3] = 0
    out(t, "bare", False)

    t = new(64, 32, "#4e7a3a", "frond", 0)
    r = t.r
    spine = lambda x: 14 - 6 * min(x, 40) / 40 + max(0, x - 40) * 0.55
    for x in np.arange(3, 62, 2.4):
        y = spine(x)
        long = 11 * np.sin(np.clip(x / 62, 0.05, 1) * np.pi) ** 0.5 + r.uniform(-2, 1.5)
        dead = r.random() < 0.10
        t.line(x, y, x + 4, y + long, "#9a8a4a" if dead else ["#355a2c", "#4e7a3a"][r.integers(2)], 1, 255)
        t.line(x, y, x + 4, max(y - long * 0.55, 1), "#a89a54" if dead else ["#6a963e", "#82aa4c"][r.integers(2)], 1, 255)
    for x in range(62):
        t.rect(x, spine(x), 1, 2 if x < 34 else 1, "#6a5a30", 255)
    out(t, "frond", False)

    t = new(64, 64, "#3c7a2c", "bananaleaf", 0)  # torn by the wind, brown where it tore
    r = t.r
    tears = [(s, r.uniform(8, 58), r.uniform(0.25, 0.8)) for s in (-1, 1) for _ in range(6)]
    for y in range(2, 63):
        w = 15 * np.sin((y / 64) ** 0.8 * np.pi) + 1
        for x in range(int(-w), int(w) + 1):
            f, s = abs(x) / w, 1 if x > 0 else -1
            cut = min(abs(y - x * s * 0.35 - q) if f > g and z == s else 9 for z, q, g in tears)
            if cut < 0.8:
                continue
            vein = (y - abs(x) * 0.5) % 4 < 1
            c = rgb("#5c9c3c" if s > 0 else "#46802f") * (0.84 if vein else r.uniform(0.95, 1.1))
            if cut < 2.0 or f > 0.93:
                c = c * 0.45 + rgb("#8a6a34") * 0.55
            t.a[y, 32 + x] = (*c, 255)
    t.rect(31, 0, 2, 64, "#c8d070", 255)
    out(t, "bananaleaf", False)

    t = new(32, 64, "#4e7a44", "saguaro")
    x = np.arange(32) % 4
    mul(t, np.array([0.56, 0.95, 1.28, 0.88])[x][None])
    mul(t, 1 + 0.12 * cloud(t.r, 64, 32, 7))
    t.noise(6)
    for k in range(2, 32, 4):
        for y in range(k % 8 // 2 + t.r.integers(0, 2), 64, 5):
            t.a[y, k, :3] = rgb("#ded6ac") * t.r.uniform(0.75, 1.05)
    for _ in range(4):  # where a woodpecker lived, and what the frost did
        cx, cy = t.r.integers(3, 28), t.r.integers(4, 60)
        t.circle(cx, cy, 2.6, "#8a7a58"), t.circle(cx, cy, 1.4, "#241c18")
    for _ in range(10):
        t.rect(t.r.integers(0, 30), t.r.integers(0, 60), 2, t.r.integers(2, 7), "#9a8a62", mix=0.45)
    out(t, "saguaro", False)

    t = new(32, 64, "#5a493e", "bark")
    h = cloud(t.r, 64, 32 * 5, 4)[:, ::5] * 0.6 + 0.4 * cloud(t.r, 64, 32, 4)
    t.a[..., :3] = ramp(0.55 + 0.4 * h, ["#261e1a", "#40342c", "#56463a", "#6e5c4a"])
    relief(t, h, 0.18)
    half(t)
    out(t, "bark", False)

    t = new(32, 128, "#c8b8a4", "eucbark")
    h = cloud(t.r, 128, 32 * 3, 7)[:, ::3] + 0.4 * cloud(t.r, 128, 32, 2)
    t.a[..., :3] = ramp(0.5 + 0.4 * h, ["#8a7462", "#b8a690", "#cbbda9", "#e0d4c4"])
    peel = cloud(t.r, 128, 32 * 4, 9)[:, ::4] > 0.75  # it comes off in strips
    t.a[peel, :3] = rgb("#7e6654") * t.r.uniform(0.85, 1.15, (128, 32, 1))[peel]
    mul(t, 0.7, peel & ~np.roll(peel, 1, 1))
    out(t, "eucbark")


def build():
    grounds()
    plants()


if __name__ == "__main__":
    build()
