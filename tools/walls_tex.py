"""Weathered walls and shopfronts, painted at 16 texels to a metre: brick by brick, windows with depth, dirt where rain and tires leave it.
They are saved at half that, 8 to a metre, which is what the rest of the world is drawn at. SHARP=1 keeps the full size.
The city painters call win() and shop() from here, and everything else that stands outside goes through weather() on its way out.
Dirt that is bigger than one storey is not in here: shaders/psx.gdshaderinc lays "grimemap" over whole streets."""

import os
import sys
import zlib
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texlib import Tex, rgb

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
GLOW = 40
LIT = ["#ffd27a", "#ffe6b0", "#ffcf86", "#ff9a5c"]
CRUSH = os.environ.get("SHARP") != "1"
INK = "#14101c"
RAINBOW = ["#e8302a", "#f08a24", "#f4d22a", "#3aa84a", "#2a5ac8", "#7a3aa8"]
GOODS = [
    ("#5a3a4a", "#3a4a5a", "#6a4a2a"),
    ("#c8302a", "#2a8a4a", "#e8a02a", "#2a5aa8"),
    ("#c8884a", "#a8662e", "#e8bc7a"),
    ("#8a2a34", "#2a4a6a", "#4a6a3a", "#d8b86a"),
    ("#3a5a3a", "#6a2a34", "#c8a86a"),
]


def new(w, h, color, name, alpha=255):
    return Tex(w, h, color, alpha, zlib.crc32(name.encode()))


def half(t):
    t.a = t.a.reshape(t.h // 2, 2, t.w // 2, 2, 4).mean((1, 3))
    t.h, t.w = t.a.shape[:2]


def say(t, words, x, y, color, k=2, alpha=None):
    """Centred text that keeps its edges when the picture is halved."""
    x -= (len(words) * 6 - 1) * k // 2
    t.text(words, x // 2 * 2, y // 2 * 2, color, k, alpha)


def out(t, name, crush=True):
    if CRUSH and crush:
        half(t)
    t.save(os.path.join(ROOT, "textures", name + ".png"))


# ---------------------------------------------------------------- what surfaces are made of
def cloud(r, h, w, size):
    """Smooth noise that tiles, about -1..1, with blots `size` texels across."""
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None]
    n = np.fft.ifft2(
        np.fft.fft2(r.normal(size=(h, w)))
        * np.exp(-(fy**2 + fx**2) * (size * 2.2) ** 2)
    ).real
    return np.clip(n / (n.std() + 1e-9) / 2, -1, 1)


def mul(t, k, where=None):
    """Darkens or lightens paint, never light."""
    on = t.a[..., 3] == 255
    if where is not None:
        on = on & where
    k = np.broadcast_to(np.asarray(k, float), (t.h, t.w))
    t.a[on, :3] *= k[on][:, None]


def tone(t, m, color, mix):
    on = m & (t.a[..., 3] == 255)
    t.a[on, :3] = t.a[on, :3] * (1 - mix) + rgb(color) * mix


def ellipse(t, cx, cy, rx, ry, turn=0.0):
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    x, y = x + 0.5 - cx, y + 0.5 - cy
    c, s = np.cos(turn), np.sin(turn)
    return ((x * c + y * s) / rx) ** 2 + ((y * c - x * s) / ry) ** 2 <= 1


def put(t, m, c, mix=1.0):
    t.a[m, :3] = t.a[m, :3] * (1 - mix) + (rgb(c) if isinstance(c, str) else c) * mix


def brick(t, bw=8, bh=4, deep=0.24, vary=0.09, joint=None):
    rows, cols = t.h // bh, t.w // bw
    each = t.r.normal(1, vary, (rows, cols)).clip(0.7, 1.25)
    warm = t.r.normal(0, 4, (rows, cols))
    burnt = t.r.random((rows, cols)) < 0.05
    each[burnt] *= 1 - 2.4 * vary
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    row = y // bh
    x = x + (row % 2) * (bw // 2)
    col = x // bw % cols
    t.a[..., :3] *= each[row, col][..., None]
    t.a[..., 0] += warm[row, col]
    t.a[..., 2] -= warm[row, col]
    gap = (y % bh == bh - 1) | (x % bw == bw - 1)
    if joint:
        tone(t, gap, joint, 0.5)
    else:
        mul(t, 1 - deep, gap)
    mul(t, 1.10, (y % bh == 0) & ~gap)
    t.noise(5)


def stone(t, bw=16, bh=8, vary=0.035, deep=0.15):
    brick(t, bw, bh, deep, vary)
    mul(t, 1 + 0.05 * cloud(t.r, t.h, t.w, 5))


def plaster(t, under=None):
    mul(t, 1 + 0.07 * cloud(t.r, t.h, t.w, 9) + 0.035 * cloud(t.r, t.h, t.w, 2))
    t.noise(4)
    if under:  # where it has come off, the brick shows
        bare = (cloud(t.r, t.h, t.w, 6) > 0.8) & (cloud(t.r, t.h, t.w, 20) > 0.1)
        b = Tex(t.w, t.h, under, 255, 5)
        brick(b)
        edge = bare & ~np.roll(bare, 1, 0)
        t.a[bare, :3] = b.a[bare, :3] * 0.6 + t.a[bare, :3] * 0.4
        mul(t, 0.6, edge)
        mul(t, 1.12, np.roll(bare, 1, 0) & ~bare)
    for _ in range(3):
        crack(t)


def concrete(t):
    mul(t, 1 + 0.07 * cloud(t.r, t.h, t.w, 7))
    t.noise(6)
    y, x = np.mgrid[0 : t.h, 0 : t.w]
    mul(t, 0.84, (y % 32 == 0) | (x % 64 == 0))
    mul(t, 1.07, (y % 32 == 1) | (x % 64 == 1))
    mul(t, 0.74, (y % 32 == 8) & (x % 16 == 4))


def crack(t):
    x, y = t.r.integers(0, t.w), t.r.integers(0, t.h)
    for _ in range(int(t.r.integers(10, 26))):
        if t.a[y % t.h, x % t.w, 3] == 255:
            t.a[y % t.h, x % t.w, :3] *= 0.76
        y += 1
        x += int(t.r.integers(-1, 2))


def run(t, x, y, n, k=0.3, color=None, w=1):
    """What water leaves below whatever it drips from. It carries on at the top of the next tile."""
    for i in range(n):
        for j in range(w):
            p = t.a[(y + i) % t.h, (x + j) % t.w]
            if p[3] != 255:
                continue
            f = k * (1 - i / n) * t.r.uniform(0.6, 1)
            p[:3] = p[:3] * (1 - f) + (rgb(color) if color else p[:3] * 0.35) * f


# ---------------------------------------------------------------- windows
def pane(t, x, y, w, h, lit, glass, sash, frame, ledge=True, lamps=LIT):
    """One window, w x h texels of glass from x, y: set into the wall, with somebody living behind it."""
    r = t.r
    s = t.a[y : y + h, x : x + w]
    v = np.linspace(0, 1, h)[:, None, None]
    if lit:
        c = rgb(lamps[r.integers(len(lamps))])
        s[..., :3] = c * (1.08 - 0.24 * v)
        s[..., 3] = GLOW + r.integers(0, 60)
        kind = r.integers(5)
        if kind == 0:  # curtains
            k = max(2, w // 4)
            s[:, :k, :3] *= 0.74
            s[:, w - k :, :3] *= 0.74
            s[:, 1:k:2, :3] *= 0.86
            s[:, w - k : w : 2, :3] *= 0.86
        elif kind == 1:
            s[: h // 2 : 2, :, :3] *= 0.84  # blinds, half down
        elif kind == 2:  # a plant on the sill
            for _ in range(10):
                px, py = r.integers(0, w), h - 1 - int(abs(r.normal(0, h * 0.16)))
                s[max(py, 0), px, :3] = rgb("#3a5a34")
            s[h - 2 :, w // 3 : w * 2 // 3, :3] = rgb("#6a3a2a")
        elif kind == 3 and w > 6:  # somebody
            m = w // 2 + int(r.integers(-2, 3))
            s[h * 5 // 9 :, max(0, m - 3) : m + 3, :3] *= 0.34
            s[h * 2 // 5 : h * 5 // 9, max(0, m - 1) : m + 2, :3] *= 0.34
        s[h - 1 :, :, :3] *= 0.7
    else:
        c = rgb(glass)
        s[..., :3] = c * (0.86 + 0.1 * v)
        s[..., 3] = 255
        up = r.uniform(0.12, 0.40)
        s[..., :3] = (
            s[..., :3] * (1 - up * (1 - v) ** 1.5)
            + rgb("#8c90c0") * up * (1 - v) ** 1.5
        )  # the sky in it
        if r.random() < 0.5:  # and the house across the road
            yy, xx = np.mgrid[0:h, 0:w]
            a = r.uniform(0, w)
            b = (yy * 0.6 + xx > a + w * 0.3) & (
                yy * 0.6 + xx < a + w * 0.3 + r.integers(2, 5)
            )
            s[b, :3] += 20
        kind = r.integers(6)
        if kind == 0:
            k = max(1, w // 5)
            s[:, :k, :3] = s[:, :k, :3] * 0.5 + rgb("#b8b0a8") * 0.5
            s[:, w - k :, :3] = s[:, w - k :, :3] * 0.5 + rgb("#b8b0a8") * 0.5
        elif kind == 1:
            n = int(h * r.uniform(0.25, 0.7))
            s[:n, :, :3] = s[:n, :, :3] * 0.45 + rgb("#c4bcac") * 0.55
            s[1:n:3, :, :3] *= 0.82
        s[:2, :, :3] *= 0.5
        s[:, :1, :3] *= 0.62  # the wall is thick
    if sash:
        t.rect(x, y + h // 2 - 1, w, 2, frame, 255)
        t.rect(x + w // 2, y, 1, h, frame, 255)
        t.rect(x, y + h // 2 + 1, w, 1, "#000000", 255, 0.5)
    if ledge:
        t.rect(x - 3, y + h + 1, w + 6, 2, frame)
        mul(t, 1.14, box(t, x - 3, y + h + 1, w + 6, 1))
        mul(t, 0.58, box(t, x - 3, y + h + 3, w + 6, 1))
        mul(t, 0.8, box(t, x - 2, y + h + 4, w + 4, 2))


def box(t, x, y, w, h):
    m = np.zeros((t.h, t.w), bool)
    m[max(0, y) : max(0, y + h), max(0, x) : max(0, x + w)] = True
    return m


def front(
    name,
    base,
    frame,
    glass,
    nx,
    ny,
    ww,
    wh,
    lit=0.3,
    wall="plaster",
    under=None,
    arch=False,
    shut=None,
    rail=None,
    band=None,
    sash=False,
    extra=None,
    wet=0.3,
):
    """The floors above a shop, 128 texels square. Window sizes in texels."""
    t = new(128, 128, base, name)
    r = t.r
    cw, ch = 128 // nx, 128 // ny
    {
        "brick": brick,
        "stone": stone,
        "concrete": concrete,
        "plaster": lambda q: plaster(q, under),
    }[wall](t)
    spots = [
        (i * cw + (cw - ww) // 2, j * ch + (ch - wh) // 2 + (2 if band else 0))
        for j in range(ny)
        for i in range(nx)
    ]
    for x, y in spots:  # rain runs off both ends of every sill
        for e in (x - 3, x + ww + 1):
            run(
                t,
                e,
                y + wh + 3,
                int(r.integers(10, 34)),
                wet * r.uniform(0.6, 1.3),
                w=int(r.integers(1, 3)),
            )
        for _ in range(2):
            run(
                t,
                x + int(r.integers(0, ww)),
                y + wh + 3,
                int(r.integers(5, 14)),
                wet * 0.7,
            )
    if band:
        for j in range(ny):
            y = j * ch
            t.rect(0, y, 128, 4, band)
            mul(t, 1.10, box(t, 0, y, 128, 1))
            mul(t, 0.55, box(t, 0, y + 4, 128, 1))
            mul(t, 0.82, box(t, 0, y + 5, 128, 2))
            mul(t, 1 + 0.05 * cloud(r, 128, 128, 4), box(t, 0, y, 128, 4))
            for _ in range(5):
                run(
                    t, int(r.integers(0, 128)), y + 4, int(r.integers(8, 26)), wet * 0.8
                )
    on_ = set(
        r.permutation(len(spots))[: round(lit * len(spots))]
    )  # as many lamps as asked for, whatever the dice say
    for k, (x, y) in enumerate(spots):
        on = k in on_
        if shut:
            for e in (x - 9, x + ww + 2):
                t.rect(e, y - 1, 7, wh + 2, shut)
                mul(
                    t, 0.8, box(t, e + 1, y, 5, wh) & (np.arange(128)[:, None] % 2 == 0)
                )
                mul(t, 0.6, box(t, e + 6, y, 1, wh + 2))
                mul(t, 0.7, box(t, e, y + wh // 2, 7, 1))
        t.rect(x - 2, y - 2, ww + 4, wh + 4, frame)
        mul(t, 1.1, box(t, x - 2, y - 2, ww + 4, 1))
        mul(t, 0.78, box(t, x + ww + 1, y - 1, 1, wh + 2))
        if arch:
            t.circle(x + ww / 2, y + 1, ww / 2 + 2, frame)
            t.circle(x + ww / 2, y + 1, ww / 2, glass)
        pane(t, x, y, ww, wh, on, glass, sash, frame)
        if rail:
            t.rect(x - 5, y + wh - 10, ww + 10, 1, rail, 255)
            t.rect(x - 5, y + wh - 1, ww + 10, 2, rail, 255)
            for e in range(x - 5, x + ww + 5, 3):
                t.rect(e, y + wh - 10, 1, 11, rail, 255)
            for e in range(x - 4, x + ww + 4, 6):
                t.rect(e, y + wh - 6, 2, 1, rail, 255)
            for e in (x - 4, x + ww + 3):
                run(t, e, y + wh + 2, int(r.integers(8, 22)), 0.34, "#7a4a2c")
    if extra:
        extra(t, spots, ww, wh)
    out(t, name)
    blank(name, base, wall, under, band, ny)


def blank(name, base, wall, under=None, band=None, ny=2):
    """The same house where nobody put any windows: what end walls are made of, and where the big paintings go. "f_x" gets "b_x"."""
    t = new(128, 128, base, "b" + name[1:])
    r = t.r
    {
        "brick": brick,
        "stone": stone,
        "concrete": concrete,
        "metal": lambda q: mul(q, np.where(np.arange(128) % 8 < 1, 0.7, np.where(np.arange(128) % 8 < 2, 1.12, 1.0))[None]),
        "plaster": lambda q: plaster(q, under),
    }[wall](t)
    x, y = int(r.integers(14, 80)), int(r.integers(12, 72))  # there was one once, long filled in
    mul(t, 0.93, box(t, x, y, 26, 36))
    mul(t, 0.76, box(t, x - 1, y - 2, 28, 1) | box(t, x - 1, y, 1, 36) | box(t, x + 26, y, 1, 36))
    mul(t, 1.1, box(t, x - 2, y + 36, 30, 2))
    if band:
        for j in range(ny):
            y = j * (128 // ny)
            t.rect(0, y, 128, 4, band)
            mul(t, 1.10, box(t, 0, y, 128, 1))
            mul(t, 0.55, box(t, 0, y + 4, 128, 1))
    for _ in range(16):
        run(t, int(r.integers(0, 128)), int(r.choice([0, 4, 64])), int(r.integers(16, 60)), r.uniform(0.08, 0.26), w=int(r.integers(1, 4)))
    out(t, "b" + name[1:])


def tower(name, base, frame, glass, nx, ny, lit=0.25, spandrel=None):
    """Curtain wall: glass from edge to edge, no two panes quite the same."""
    t = new(128, 128, base, name)
    r = t.r
    cw, ch = 128 // nx, 128 // ny
    sky = cloud(r, 128, 128, 14)
    on = set(r.permutation(nx * ny)[: round(lit * nx * ny)])
    for j in range(ny):
        for i in range(nx):
            x, y = i * cw + 1, j * ch + 2
            w, h = cw - 2, ch - 3
            pane(
                t,
                x,
                y,
                w,
                h,
                j * nx + i in on,
                glass,
                False,
                frame,
                False,
                LIT + ["#8fe8e0"] * 2,
            )
            mul(t, r.uniform(0.84, 1.14), box(t, x, y, w, h))
            if spandrel:
                t.rect(x, y + h - ch // 4, w, ch // 4, spandrel, 255)
                mul(t, 0.8, box(t, x, y + h - ch // 4, w, 1))
    mul(t, 1 + 0.20 * sky)
    y, x = np.mgrid[0:128, 0:128]
    bars = (x % cw == 0) | (y % ch < 2) | (x % cw == cw - 1)
    t.a[bars, :3] = rgb(frame)
    t.a[bars, 3] = 255
    mul(t, 1.2, bars & (y % ch == 0))
    mul(t, 0.7, bars & (x % cw == cw - 1))
    for _ in range(26):
        run(
            t,
            int(r.integers(0, nx)) * cw + int(r.integers(-1, 2)),
            int(r.integers(0, ny)) * ch + 2,
            int(r.integers(10, 40)),
            0.3,
        )
    out(t, name)


# ---------------------------------------------------------------- ground floors, 8 x 4.2 m
def shop(
    name,
    wall,
    awn,
    sign,
    inside="#ffcf86",
    alt="#f0e8d8",
    ink="#ffd24a",
    board="#181418",
    style="awning",
    fabric=None,
    under="#8a4a38",
    goods=None,
):
    """One 8 x 4.2 m ground floor. style: awning, shutters (pub-like panels), arches, open (street kitchen)."""
    t = new(256, 128, wall, name)
    r = t.r
    red, green, blue = rgb(wall)
    if fabric is None:
        fabric = "brick" if red > green * 1.45 and red < 180 else "plaster"
    goods = goods or GOODS[r.integers(len(GOODS))]
    {
        "brick": lambda: brick(t),
        "stone": lambda: stone(t, 32, 16),
        "plaster": lambda: plaster(t, under),
    }[fabric]()
    if style == "arches":
        return arcade(t, name, wall, sign, inside, ink, board)
    # the window, with things in it
    x0, x1, y0, y1 = 8, 164, 44, 114
    t.rect(x0 - 2, y0 - 2, x1 - x0 + 4, y1 - y0 + 4, "#2a2622")
    s = t.a[y0:y1, x0:x1]
    v = np.linspace(0, 1, y1 - y0)[:, None]
    u = np.linspace(-1, 1, x1 - x0)[None]
    lamp = 1.18 - 0.38 * v - 0.10 * np.abs(np.sin(u * 7))
    s[..., :3] = (rgb(inside)[None, None] * lamp[..., None]).clip(0, 255)
    s[..., 3] = GLOW + 24
    for shelf in (0.44, 0.70):  # shelves, stocked
        y = y0 + int((y1 - y0) * shelf)
        x = x0 + 3
        while x < x1 - 6:
            w, h = int(r.integers(3, 8)), int(r.integers(5, 15))
            c = goods[r.integers(len(goods))]
            if r.random() < 0.8:
                t.rect(x, y - h, w, h, c, GLOW + 130, 0.82)
                t.rect(x, y - h, w, 1, "#ffffff", GLOW + 130, 0.22)
            x += w + int(r.integers(1, 4))
        t.rect(x0, y, x1 - x0, 1, "#4a3020", 200)
    if r.random() < 0.8:
        m = int(r.integers(30, 140))
        t.rect(m - 5, y1 - 36, 11, 36, "#241a20", 210)
        t.circle(m + 0.5, y1 - 41, 5, "#241a20", alpha=210)  # somebody at the counter
    if style == "open":
        for i in range(6):
            t.circle(24 + i * 25, y0 + 9, 7, "#e8302a", alpha=GLOW + 30)
            t.rect(24 + i * 25 - 1, y0, 1, 3, INK, 255)
        t.rect(x0, y1 - 24, x1 - x0, 5, "#6a4a2a", 255)
        mul(t, 1.2, box(t, x0, y1 - 24, x1 - x0, 1))
    for x in (8, 60, 112, 163) if style != "shutters" else range(8, 170, 26):
        t.rect(x, y0, 3, y1 - y0, "#2a2622", 255)
        t.rect(x, y0, 1, y1 - y0, "#5a5248", 255)
    t.rect(x0, y0 + 12, x1 - x0, 1, "#2a2622", 255)
    yy, xx = np.mgrid[0:128, 0:256]
    shine = (
        (np.abs((xx + yy * 0.7) % 104 - 30) < 5)
        & box(t, x0, y0, x1 - x0, y1 - y0)
        & (t.a[..., 3] < 255)
    )
    t.a[shine, :3] = t.a[shine, :3] * 0.84 + 38
    for _ in range(3):  # notes stuck to the glass
        x, y = int(r.integers(x0 + 6, x1 - 14)), int(r.integers(y0 + 40, y1 - 14))
        t.rect(
            x,
            y,
            8,
            10,
            ["#f0e8d0", "#ffe83a", "#ff8ac4", "#a8e0f0"][r.integers(4)],
            230,
        )
        [
            t.rect(x + 1, y + q, int(r.integers(3, 7)), 1, "#4a4048", 230)
            for q in (2, 4, 6)
        ]
    # the wall under it, and the door
    t.rect(x0 - 2, y1, x1 - x0 + 4, 14, wall)
    mul(t, 0.62, box(t, x0 - 2, y1, x1 - x0 + 4, 14))
    mul(t, 1.4, box(t, x0 - 2, y1, x1 - x0 + 4, 1))
    [mul(t, 0.7, box(t, x, y1 + 2, 1, 10)) for x in range(x0 + 24, x1, 26)]
    t.rect(180, 38, 44, 90, "#241c1a")
    t.rect(180, 38, 1, 90, "#5a4a40")
    d = t.a[48:102, 186:218]
    d[..., :3] = rgb(inside) * (1.04 - 0.4 * np.linspace(0, 1, 54)[:, None, None])
    d[..., 3] = GLOW + 50
    t.rect(201, 48, 2, 54, "#241c1a", 255)
    t.rect(186, 60, 32, 1, "#241c1a", 255)
    t.rect(216, 82, 3, 12, "#d8c060")
    t.rect(186, 112, 32, 10, "#5a5450")
    mul(t, 1.3, box(t, 186, 112, 32, 1))
    t.rect(190, 66, 9, 6, "#f04a3a", GLOW + 60)
    t.rect(182, 124, 40, 4, "#4a4448")
    # pipe, meter, stickers
    t.rect(242, 24, 5, 104, "#6a6664")
    mul(t, 1.3, box(t, 243, 24, 1, 104))
    mul(t, 0.6, box(t, 247, 24, 2, 104))
    [t.rect(241, y, 7, 2, "#4a4644") for y in (50, 90)]
    run(t, 244, 92, 34, 0.4, "#7a4a2c", 2)
    t.rect(228, 72, 9, 14, "#8a8684")
    mul(t, 0.6, box(t, 228, 86, 10, 2))
    t.rect(230, 75, 5, 4, "#2a3038")
    for _ in range(7):
        t.rect(
            int(r.integers(168, 178))
            if r.random() < 0.5
            else int(r.integers(226, 238)),
            int(r.integers(56, 116)),
            int(r.integers(3, 7)),
            int(r.integers(3, 6)),
            ["#f0f0e8", "#ff4a8a", "#ffd83a", "#38b8d8", "#2a2a34"][r.integers(5)],
        )
    # awning or panels, with their shadow
    if style != "shutters":
        for x in range(0, 256, 16):
            c = RAINBOW[x // 16 % 6] if awn == "rainbow" else awn if x // 16 % 2 else alt
            t.rect(x, 24, 16, 18, c)
            t.circle(x + 8, 41, 5, c)
        fold = np.where(np.arange(256) % 16 < 2, 0.82, 1.0) * (
            1 + 0.05 * cloud(r, 1, 256, 3)[0]
        )
        mul(
            t,
            fold[None] * np.linspace(1.12, 0.80, 128 // 4 + 0).repeat(4)[:, None],
            box(t, 0, 24, 256, 22),
        )
        mul(t, 1 + 0.08 * cloud(r, 128, 256, 4), box(t, 0, 24, 256, 22))
        for x in range(0, 256):
            mul(t, 0.52, box(t, x, 46 if x % 16 in range(3, 13) else 43, 1, 3))
        for _ in range(9):
            run(t, int(r.integers(0, 256)), 25, int(r.integers(6, 16)), 0.3)
    else:
        t.rect(0, 24, 256, 16, awn)
        [
            (t.rect(0, y, 256, 2, "#d8b04a"), mul(t, 0.7, box(t, 0, y + 2, 256, 1)))
            for y in (24, 38)
        ]
        mul(t, 0.5, box(t, 0, 41, 256, 3))
    fascia(t, sign, ink, board)
    foot(t)
    out(t, name)


def fascia(t, sign, ink, board):
    t.rect(0, 0, 256, 22, board)
    mul(t, 1 + 0.10 * cloud(t.r, 128, 256, 5), box(t, 0, 0, 256, 22))
    t.rect(0, 0, 256, 1, "#6a6068")
    t.rect(0, 20, 256, 2, "#0a080c")
    say(t, sign, 128, 4, ink, 2, GLOW)
    for x in (4, 250):
        t.rect(x, 9, 2, 2, "#8a8088")


def arcade(t, name, wall, sign, inside, ink, board):
    yy, xx = np.mgrid[0:128, 0:256] + 0.5
    for i, x in enumerate((10, 94, 178)):
        for grown, c in ((7, None), (3, "#2a2420"), (0, inside)):
            m = (np.abs(xx - x - 34) < 31 + grown) & (yy > 62)
            m |= np.hypot(xx - x - 34, yy - 62) < 31 + grown
            if c is None:  # the stones round the arch
                mul(t, 1.12 - 0.16 * (((xx + yy) // 8) % 2), m)
                continue
            t.a[m, :3] = rgb(c)
            if c == inside:
                t.a[m, :3] *= (1.12 - 0.5 * ((yy[m] - 30) / 98))[:, None]
                t.a[m, 3] = GLOW + 30 + 14 * i
        t.rect(x + 33, 28, 3, 100, "#2a2420", 255)
        t.rect(x + 3, 76, 63, 2, "#2a2420", 255)
        for _ in range(2):  # tables, and who is at them
            p = x + int(t.r.integers(10, 56))
            t.rect(p - 4, 92, 9, 36, "#241a20", 210)
            t.circle(p + 0.5, 88, 4.4, "#241a20", alpha=210)
        t.rect(x + 3, 114, 63, 14, "#3a2c26", 255)
        mul(t, 1.4, box(t, x + 3, 114, 63, 1))
        for e in (x - 4, x + 72):
            run(t, e, 74, int(t.r.integers(14, 40)), 0.35)
    fascia(t, sign, ink, board)
    foot(t)
    out(t, name)


class Half:
    """The drawing calls of a 64 texel canvas, on one of 128."""

    def __init__(self, t):
        self.t, self.r = t, t.r

    def rect(self, x, y, w, h, color, alpha=None, mix=1.0):
        self.t.rect(x * 2, y * 2, w * 2, h * 2, color, alpha, mix)

    def circle(self, x, y, r, color, inner=0, alpha=None):
        self.t.circle(x * 2, y * 2, r * 2, color, inner * 2, alpha)

    def line(self, x0, y0, x1, y1, color, width=1, alpha=None):
        self.t.line(x0 * 2, y0 * 2, x1 * 2, y1 * 2, color, width * 2, alpha)


def win(
    name,
    base,
    frame,
    glass,
    nx,
    ny,
    ww,
    wh,
    lit=0.25,
    arch=False,
    shut=None,
    balcony=None,
    brick=False,
    band=None,
    sash=False,
    extra=None,
    wall=None,
    under="#8a5a44",
):
    """front(), for the city painters: sizes in 64ths of the picture. extra draws on top, in the same measure."""
    front(
        name,
        base,
        frame,
        glass,
        nx,
        ny,
        ww * 2,
        wh * 2,
        lit,
        wall or ("brick" if brick else "plaster"),
        under,
        arch,
        shut,
        balcony,
        band,
        sash,
        (lambda t, *_: extra(Half(t))) if extra else None,
    )


# ---------------------------------------------------------------- everything else that stands outside
WEATHER = {
    "brick": "castello catmex flinders sansiro s_uabrick s_mtl1 vicmarket_ pikemarket_ brickpath redsteps toros",
    "stone": "arctriomf ashlar basilica catedral colonnade colpatria comercio empire garnier galleria gatestone gothic istiqlal moorstone "
    "notredame papel_ pkin sagrada santajusta schist tezontle column templewall unam nativity oldmain zamek pedrera chrysler theatre s_campus flatiron duomo",
    "plaster": "f_adobe f_stucco f_vict f_azulejo f_azulejo2 f_azulejo3 f_hanok s_adobe s_vict casaazul bosco kiosk_ mosaic batllo ferry dancheong",
    "concrete": "f_tokyo1 f_tokyo2 f_tokyo3 beton mcg wisma narodowy f_ribbon fedsq towershaft ddp",
    "metal": "f_metal s_ware tinroof ironroof millrust corten kccdome grille pompidou lattice geodesic gg cruise mono hexes gold farine ballpark moulin cyclone traingreen incline",
    "glass": "lotte ppg glassroof shardglass glories diamond",
    "tiles": "tileroof kawara redearth_",
    "ground": "calcada panot ramblapave cobble setts setts_tram setts_red setts_worn setts_lava asphalt road road_tram crosswalk scramble curb",
}
KIND = {name: kind for kind, names in WEATHER.items() for name in names.split()}


def weather(t, name):
    """Years, on a picture that was painted clean. Leaves its size, its colours and its lamps alone."""
    if name not in KIND:
        return
    kind = KIND[name]
    if name.startswith("f_") and name != "f_ribbon":
        c = np.median(t.a[:, : t.w // 32, :3].reshape(-1, 3), 0).clip(0, 255).astype(int)  # between two windows it is all wall
        blank(name, "#%02x%02x%02x" % tuple(c), kind)
    d = new(t.w * 2, t.h * 2, "#808080", name)
    r = d.r
    {
        "brick": lambda: brick(d, deep=0.12),
        "stone": lambda: stone(d, deep=0.08),
        "plaster": lambda: d.noise(4),
        "concrete": lambda: mul(d, 1 + 0.08 * cloud(r, d.h, d.w, 6)),
        "metal": lambda: d.noise(6),
        "tiles": lambda: brick(d, 8, 8, 0.10, 0.10),
        "glass": lambda: mul(d, 1 + 0.10 * np.clip(cloud(r, d.h, d.w, 14) * 2, -1, 1)),
        "ground": lambda: d.noise(5),
    }[kind]()
    mul(d, 1 + 0.09 * cloud(r, d.h, d.w, 9) + 0.04 * cloud(r, d.h, d.w, 3))
    if kind == "ground":
        for _ in range(4):
            crack(d)
    half(d)
    paint = t.a[..., 3] == 255
    tint = d.a[..., :3] / 128
    t.a[paint, :3] *= (tint * 0.4 + tint.mean(2, keepdims=True) * 0.6)[paint]
    if kind != "ground":
        light = t.a[..., :3].mean(2)
        ledge = paint & np.roll(paint, -1, 0) & (light - np.roll(light, -1, 0) > 22)
        ys, xs = np.nonzero(ledge)
        for k in r.permutation(len(ys))[: t.w * t.h // 160]:  # rain, from whatever sticks out
            run(t, xs[k], ys[k] + 1, int(r.integers(3, 14)), r.uniform(0.15, 0.4), "#7a4426" if kind == "metal" else None)
    lamps(t)


def lamps(t):
    """No two lit windows alike: brighter at the top, some with a blind or a curtain half drawn."""
    todo = (t.a[..., 3] < 200) & (t.a[..., 3] >= GLOW)
    for y, x in zip(*np.nonzero(todo)):
        if not todo[y, x]:
            continue
        w = h = 1
        while x + w < t.w and todo[y, x + w]:
            w += 1
        while y + h < t.h and todo[y + h, x : x + w].all():
            h += 1
        todo[y : y + h, x : x + w] = False
        if w * h < 12 or w > 40:
            continue
        s = t.a[y : y + h, x : x + w, :3]
        s *= np.linspace(1.06, 0.82, h)[:, None, None]
        kind = t.r.integers(4)
        if kind == 0 and h > 4:
            s[: h // 2 : 2] *= 0.84
        elif kind == 1 and w > 4:
            s[:, : w // 4] *= 0.74
            s[:, w - w // 4 :] *= 0.74


def foot(t, high=26, k=0.42):
    """Splashes, soles, dogs."""
    y = np.arange(t.h)[:, None]
    edge = high * (1 + 0.5 * cloud(t.r, t.h, t.w, 7))
    f = ((y - (t.h - edge)) / edge).clip(0, 1)
    mul(t, 1 - k * f**1.4)
    t.noise(3)


# ---------------------------------------------------------------- the dirt over everything
def grimemap():
    """How dirty: 0 clean, 1 filthy, half on average. One tile is 32 m of street and 32 m up."""
    r = np.random.default_rng(77)
    n = 256
    g = 0.55 * cloud(r, n, n, 22) + 0.35 * cloud(r, n, n, 7) + 0.2 * cloud(r, n, n, 2.5)
    for _ in range(150):  # long runs down the wall
        x, y, l, w, k = (
            r.integers(0, n),
            r.integers(0, n),
            r.integers(20, 90),
            r.integers(1, 5),
            r.uniform(0.15, 0.6),
        )
        for i in range(l):
            g[(y + i) % n, (x + np.arange(w)) % n] += k * (1 - i / l)
    g = np.argsort(np.argsort(g.ravel())).reshape(n, n) / (n * n - 1.0)
    g = 0.5 + (g - 0.5) * 0.9 + r.uniform(-0.05, 0.05, (n, n))
    t = Tex(n, n)
    t.a[..., :3] = (g * 255)[..., None]
    out(t, "grimemap", False)


# ---------------------------------------------------------------- the finish
def finish_line():
    """Checks painted across 16 m of street, 3 m deep, a long time ago: rubbed away where wheels go, cracked, skidded on. Nothing is left where the street shows."""
    t = new(512, 96, "#d6d1c2", "checker_road")
    y, x = np.mgrid[0:96, 0:512]
    black = (x // 32 + y // 24) % 2 == 1
    put(t, black, "#1b1a1f")
    mul(t, 1 + 0.10 * cloud(t.r, 96, 512, 14))
    t.noise(9)
    tracks = sum(np.exp(-(((x - at) / 17.0) ** 2)) for at in (74, 150, 206, 306, 362, 438))
    grime = (0.45 * tracks + 0.35 * cloud(t.r, 96, 512, 9)).clip(0, 0.7)
    t.a[..., :3] = t.a[..., :3] * (1 - grime[..., None]) + rgb("#5a544c") * grime[..., None]
    for _ in range(5):  # somebody stopped, eventually
        at, lean, w = t.r.uniform(20, 490), t.r.uniform(-0.5, 0.5), t.r.uniform(2.5, 5)
        put(t, np.abs(x - at - lean * y - 5 * np.sin(y / 30 + at)) < w, "#141318", 0.62)
    rub = 0.62 * cloud(t.r, 96, 512, 5) + 0.45 * cloud(t.r, 96, 512, 1.6) + 0.42 * tracks + 0.25 * (np.minimum(y, 95 - y) < 5)
    gone = rub > 0.80
    for _ in range(9):
        cx, cy = t.r.uniform(0, 512), 0.0
        while cy < 96:
            gone |= ellipse(t, cx, cy, 1.5, 2.0)
            cx += t.r.uniform(-2.6, 2.6)
            cy += 1.6
    t.a[gone, 3] = 0
    out(t, "checker_road")


# ---------------------------------------------------------------- cities
def ground():
    blank("f_concrete", "#8c8880", "concrete")
    t = new(128, 128, "#8b8791", "sidewalk")
    mul(t, 1 + 0.06 * cloud(t.r, 128, 128, 10))
    t.noise(6)
    y, x = np.mgrid[0:128, 0:128]
    slab = t.r.uniform(0.93, 1.06, (2, 2))
    mul(t, slab[y // 64, x // 64])
    mul(t, 0.66, (y % 64 == 0) | (x % 64 == 0))
    mul(t, 1.10, (y % 64 == 1) | (x % 64 == 1))
    for _ in range(16):
        put(
            t,
            ellipse(
                t,
                t.r.integers(3, 125),
                t.r.integers(3, 125),
                t.r.uniform(0.8, 1.9),
                t.r.uniform(0.8, 1.6),
            ),
            "#5a5660",
            0.7,
        )  # gum
    for _ in range(3):
        crack(t)
    t.rect(80, 24, 9, 7, "#3f3d44")
    [t.rect(82 + k * 2, 25, 1, 5, "#1c1a20") for k in range(3)]
    out(t, "sidewalk")
    t = new(64, 64, "#58545c", "roof")
    mul(t, 1 + 0.10 * cloud(t.r, 64, 64, 7))
    t.noise(9)
    t.rect(0, 0, 64, 1, "#444048")
    [
        mul(
            t,
            0.84,
            ellipse(
                t,
                t.r.integers(8, 56),
                t.r.integers(8, 56),
                t.r.uniform(4, 9),
                t.r.uniform(3, 7),
            ),
        )
        for _ in range(3)
    ]
    out(t, "roof")
    t = new(256, 128, "#4a4854", "s_lobby")
    stone(t, 32, 16)
    for k, x in enumerate(range(4, 250, 42)):
        w = 36
        s = t.a[16:116, x : x + w]
        c = rgb("#ffe2a8" if k % 2 else "#a8dce8")
        s[..., :3] = c * (1.10 - 0.26 * np.linspace(0, 1, 100)[:, None, None])
        s[..., 3] = GLOW + 60
        t.rect(x + 17, 16, 2, 100, "#2c2a34", 255)
        t.rect(x, 48, w, 1, "#2c2a34", 255)
        t.rect(x, 78, w, 38, "#2a2430", 110, 0.22)
        if k % 3 == 1:
            t.rect(x + 7, 80, 7, 36, "#1c1820", 220)
            t.circle(x + 10.5, 76, 3.6, "#1c1820", alpha=220)
        t.rect(x - 2, 14, 2, 104, "#1c1a22", 255)
        t.rect(x + w, 14, 1, 104, "#6a6874", 255)
    t.rect(0, 0, 256, 12, "#25232c")
    mul(t, 1.5, box(t, 0, 11, 256, 1))
    foot(t, 14)
    out(t, "s_lobby")

    front(
        "f_office",
        "#8a8078",
        "#6a625a",
        "#33404e",
        4,
        4,
        20,
        18,
        0.28,
        "concrete",
        wet=0.4,
    )
    tower("f_glass", "#26384e", "#465a72", "#2e4a66", 4, 4, 0.24)
    tower("f_glass2", "#30283f", "#58506e", "#40335c", 8, 4, 0.3, "#2c2440")


def nyc():
    def escape(t, spots, w, h):  # iron stairs, and what they do to the brick
        I = "#1c1a1e"
        for y in (40, 104):
            t.rect(30, y + 20, 72, 3, I, 255)
            mul(t, 0.66, box(t, 30, y + 23, 72, 3))
            t.rect(30, y + 5, 72, 1, I, 255)
            [t.rect(x, y + 5, 1, 16, I, 255) for x in range(30, 103, 6)]
            t.line(38, y + 20, 80, (y - 41), I, 2, 255)
            t.line(46, y + 20, 88, (y - 41), I, 2, 255)
            [
                run(t, x, y + 24, int(t.r.integers(10, 30)), 0.45, "#7a3c22")
                for x in (31, 48, 66, 84, 100)
            ]

    def cool(t, spots, w, h):  # the box in the window
        for k in (1, 3):
            x, y = spots[k % len(spots)]
            t.rect(x + 2, y + h - 11, w - 4, 11, "#b0aca4", 255)
            [
                t.rect(x + 3, y + h - 9 + q, w - 6, 1, "#5a5854", 255)
                for q in (0, 2, 4, 6)
            ]
            mul(t, 0.6, box(t, x + 2, y + h, w - 4, 3))
            run(t, x + w // 2, y + h + 2, 26, 0.5)

    front(
        "f_brownstone",
        "#6e4636",
        "#8e6250",
        "#28303a",
        3,
        2,
        18,
        38,
        0.35,
        "stone",
        band="#8e6250",
        sash=True,
        extra=cool,
    )
    front(
        "f_tenement",
        "#9e4c3a",
        "#dccbb2",
        "#2a3038",
        3,
        2,
        18,
        34,
        0.35,
        "brick",
        band="#c8b89c",
        sash=True,
        extra=escape,
    )
    front(
        "f_limestone",
        "#c0b8a4",
        "#d4ccb8",
        "#2c3440",
        4,
        2,
        16,
        36,
        0.4,
        "stone",
        band="#aca08c",
        sash=True,
        wet=0.36,
    )
    front(
        "f_setback",
        "#a8a090",
        "#c4bcac",
        "#38424e",
        4,
        4,
        12,
        22,
        0.42,
        "stone",
        wet=0.34,
    )
    shop(
        "s_nyc1",
        "#c8b030",
        "#c8281c",
        "BODEGA * CAT INSIDE",
        "#fff0b0",
        goods=("#c8302a", "#2a8a4a", "#e8a02a", "#2a5aa8"),
        under="#8a4a38",
    )
    shop(
        "s_nyc2",
        "#a83a2c",
        "#2a7a3a",
        "$1.50 SLICE ($9)",
        "#ffe0a0",
        style="open",
        fabric="brick",
    )
    shop(
        "s_nyc3",
        "#d8d0c0",
        "#2a4a9a",
        "BAGELS + ATTITUDE",
        "#fff0d0",
        fabric="stone",
        goods=("#c88a4a", "#a86a34", "#e8c08a"),
    )
    shop(
        "s_nyc4",
        "#4e4e56",
        "#e8c83a",
        "PAWN * LOANS * REGRET",
        "#ffe06a",
        fabric="brick",
    )
    shop("s_nyc5", "#64402f", "#1c3a2c", "PASTRAMI ON WRY", "#ffdca0", fabric="brick")
    shop(
        "s_nyc6",
        "#d07a98",
        "#f0f0f0",
        "NAILS TO THE WALL",
        "#ffe0f0",
        goods=("#ff4a8a", "#b05aff", "#38b8d8"),
    )
    shop(
        "s_ts1",
        "#1c1c22",
        "#ff3a8a",
        "TICKETS TICKETS",
        "#ffe0ff",
        alt="#38e8ff",
        fabric="stone",
    )
    shop(
        "s_ts2",
        "#1e1e32",
        "#ffe83a",
        "I <3 GIFT SHOPS",
        "#fff0c0",
        alt="#ff3a3a",
        fabric="stone",
        goods=("#ff4a8a", "#38e8ff", "#ffe83a", "#58c85a"),
    )
    t = new(256, 128, "#6e4636", "s_stoop")
    stone(t, 32, 16)  # parlour floor
    for x in (92, 176):
        t.rect(x - 4, 26, 56, 76, "#8e6250")
        mul(t, 0.6, box(t, x - 4, 102, 56, 3))
        pane(t, x, 32, 24, 64, x == 92, "#2a3038", False, "#8e6250", False)
        pane(t, x + 26, 32, 22, 64, x == 92, "#2a3038", False, "#8e6250", False)
        t.rect(x, 62, 48, 2, "#8e6250", 255)
        [run(t, e, 104, 20, 0.4) for e in (x - 3, x + 50)]
    t.rect(20, 14, 48, 114, "#8e6250")
    t.rect(26, 26, 36, 102, "#3a2420")
    [t.rect(q, 34, 13, 40, "#54342c") for q in (29, 46)]
    t.rect(29, 34, 13, 24, "#ffd890", GLOW + 60)
    t.rect(46, 34, 13, 24, "#ffd890", GLOW + 60)
    t.rect(56, 84, 3, 5, "#d8c060")
    t.rect(0, 0, 256, 8, "#8e6250")
    mul(t, 0.55, box(t, 0, 8, 256, 2))
    foot(t, 24, 0.45)
    out(t, "s_stoop")


def paris():
    front(
        "f_haussmann",
        "#ead9b8",
        "#f6ead0",
        "#2c3440",
        3,
        2,
        16,
        40,
        0.5,
        "stone",
        rail="#1c1c22",
        band="#f2e6cc",
        sash=True,
        wet=0.24,
    )
    front(
        "f_faubourg",
        "#dacdb2",
        "#ece2ca",
        "#2a3038",
        3,
        2,
        16,
        36,
        0.5,
        "plaster",
        "#a87a60",
        shut="#dcd6c6",
        band="#bdb196",
        sash=True,
        wet=0.3,
    )
    front(
        "f_brique",
        "#ba8060",
        "#ece0c8",
        "#2c3440",
        3,
        2,
        20,
        34,
        0.5,
        "brick",
        arch=True,
        band="#d8ccb0",
        sash=True,
        wet=0.28,
    )
    shop(
        "s_par1",
        "#7a2028",
        "#8a1c24",
        "BISTRO DE L'EXCES",
        "#ffcf86",
        alt="#f4ecd8",
        goods=("#3a5a3a", "#6a2a34", "#c8a86a"),
    )
    shop(
        "s_par2",
        "#d0b278",
        "#2a4a6a",
        "BOULANGERIE",
        "#ffe0a0",
        fabric="stone",
        goods=("#c8884a", "#a8662e", "#e8bc7a"),
    )
    shop(
        "s_par3",
        "#1f3d2f",
        "#1c4a34",
        "TABAC * LOTO * PMU",
        "#ffd890",
        style="shutters",
        under="#4a3a30",
    )
    shop(
        "s_par4",
        "#2e3e5e",
        "#c8a03a",
        "FROMAGERIE DU PNEU",
        "#fff0c0",
        goods=("#f0c84a", "#f4e8c0", "#d8983a"),
    )
    shop(
        "s_par5",
        "#24242c",
        "#17171c",
        "LIBRAIRIE FERMEE",
        "#ffdca0",
        alt="#2c2c34",
        fabric="stone",
        goods=("#8a2a34", "#2a4a6a", "#4a6a3a", "#d8b86a"),
    )
    shop("s_par6", "#8a3050", "#f0e8d8", "CAFE DES FREINS", "#ffcf86")
    t = new(128, 128, "#78828e", "zinc")
    mul(t, 1 + 0.08 * cloud(t.r, 128, 128, 9))
    t.noise(4)
    y, x = np.mgrid[0:128, 0:128]
    mul(t, 0.72, x % 21 == 0)
    mul(t, 1.2, x % 21 == 1)
    mul(t, 0.74, y % 64 == 0)
    [
        run(
            t,
            int(t.r.integers(0, 128)),
            int(t.r.integers(0, 128)),
            int(t.r.integers(14, 50)),
            0.3,
            "#c8d0d4" if t.r.random() < 0.4 else None,
            2,
        )
        for _ in range(16)
    ]
    out(t, "zinc")
    t = new(128, 64, "#78828e", "attic")
    mul(t, 1 + 0.07 * cloud(t.r, 64, 128, 6))
    t.noise(4)
    mul(t, 0.74, (np.mgrid[0:64, 0:128][1] % 21 == 0))
    for x in (16, 80):
        t.rect(x, 12, 32, 52, "#d0c4a8")
        pane(t, x + 6, 20, 20, 40, x == 16, "#2c3440", True, "#d0c4a8", False)
        t.rect(x - 2, 8, 36, 5, "#e4d8c0")
        mul(t, 0.6, box(t, x - 2, 13, 36, 2))
        mul(t, 0.62, box(t, x + 32, 14, 3, 50))
    out(t, "attic")


def build():
    for fn in (grimemap, finish_line, ground, nyc, paris):
        fn()


if __name__ == "__main__":
    build()
