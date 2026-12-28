"""Weathered walls, shopfronts and street art, 16 texels to a metre: brick by brick, windows with depth, dirt where rain and tires leave it.
Run it on its own for the cities listed in CITIES. CRUSH=1 saves everything at half size, 8 texels to a metre.
Dirt that is bigger than one storey is not in here: shaders/psx.gdshaderinc lays "grimemap" over whole streets."""
import os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texlib import Tex, rgb, text_mask, glyph

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
GLOW = 40
LIT = ["#ffd27a", "#ffe6b0", "#ffcf86", "#ff9a5c"]
CRUSH = os.environ.get("CRUSH") == "1"
INK = "#14101c"


def new(w, h, color, name, alpha=255): return Tex(w, h, color, alpha, zlib.crc32(name.encode()))


def out(t, name, crush=True):
    if CRUSH and crush:
        a = t.a.reshape(t.h // 2, 2, t.w // 2, 2, 4).mean((1, 3)); t.h, t.w = a.shape[:2]; t.a = a
    t.save(os.path.join(ROOT, "textures", name + ".png"))


# ---------------------------------------------------------------- what surfaces are made of
def cloud(r, h, w, size):
    """Smooth noise that tiles, about -1..1, with blots `size` texels across."""
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None]
    n = np.fft.ifft2(np.fft.fft2(r.normal(size=(h, w))) * np.exp(-(fy ** 2 + fx ** 2) * (size * 2.2) ** 2)).real
    return np.clip(n / (n.std() + 1e-9) / 2, -1, 1)


def mul(t, k, where=None):
    """Darkens or lightens paint, never light."""
    on = t.a[..., 3] == 255
    if where is not None: on = on & where
    k = np.broadcast_to(np.asarray(k, float), (t.h, t.w))
    t.a[on, :3] *= k[on][:, None]


def tone(t, m, color, mix):
    on = m & (t.a[..., 3] == 255); t.a[on, :3] = t.a[on, :3] * (1 - mix) + rgb(color) * mix


def brick(t, bw=8, bh=4, deep=.24, vary=.09, joint=None):
    rows, cols = t.h // bh, t.w // bw
    each = t.r.normal(1, vary, (rows, cols)).clip(.7, 1.25); warm = t.r.normal(0, 4, (rows, cols))
    burnt = t.r.random((rows, cols)) < .05; each[burnt] *= 1 - 2.4 * vary
    y, x = np.mgrid[0:t.h, 0:t.w]; row = y // bh; x = x + (row % 2) * (bw // 2); col = x // bw % cols
    t.a[..., :3] *= each[row, col][..., None]; t.a[..., 0] += warm[row, col]; t.a[..., 2] -= warm[row, col]
    gap = (y % bh == bh - 1) | (x % bw == bw - 1)
    if joint: tone(t, gap, joint, .5)
    else: mul(t, 1 - deep, gap)
    mul(t, 1.10, (y % bh == 0) & ~gap)
    t.noise(5)


def stone(t, bw=16, bh=8, vary=.035, deep=.15):
    brick(t, bw, bh, deep, vary); mul(t, 1 + .05 * cloud(t.r, t.h, t.w, 5))


def plaster(t, under=None):
    mul(t, 1 + .07 * cloud(t.r, t.h, t.w, 9) + .035 * cloud(t.r, t.h, t.w, 2)); t.noise(4)
    if under:                                                      # where it has come off, the brick shows
        bare = cloud(t.r, t.h, t.w, 5) > .86; b = Tex(t.w, t.h, under, 255, 5); brick(b)
        edge = bare & ~np.roll(bare, 1, 0); t.a[bare, :3] = b.a[bare, :3]; mul(t, .6, edge); mul(t, 1.12, np.roll(bare, 1, 0) & ~bare)
    for _ in range(3): crack(t)


def concrete(t):
    mul(t, 1 + .07 * cloud(t.r, t.h, t.w, 7)); t.noise(6)
    y, x = np.mgrid[0:t.h, 0:t.w]; mul(t, .84, (y % 32 == 0) | (x % 64 == 0)); mul(t, 1.07, (y % 32 == 1) | (x % 64 == 1)); mul(t, .74, (y % 32 == 8) & (x % 16 == 4))


def crack(t):
    x, y = t.r.integers(0, t.w), t.r.integers(0, t.h)
    for _ in range(int(t.r.integers(10, 26))):
        if t.a[y % t.h, x % t.w, 3] == 255: t.a[y % t.h, x % t.w, :3] *= .76
        y += 1; x += int(t.r.integers(-1, 2))


def run(t, x, y, n, k=.3, color=None, w=1):
    """What water leaves below whatever it drips from. It carries on at the top of the next tile."""
    for i in range(n):
        for j in range(w):
            p = t.a[(y + i) % t.h, (x + j) % t.w]
            if p[3] != 255: continue
            f = k * (1 - i / n) * t.r.uniform(.6, 1)
            p[:3] = p[:3] * (1 - f) + (rgb(color) if color else p[:3] * .35) * f


# ---------------------------------------------------------------- windows
def pane(t, x, y, w, h, lit, glass, sash, frame, ledge=True, lamps=LIT):
    """One window, w x h texels of glass from x, y: set into the wall, with somebody living behind it."""
    r = t.r; s = t.a[y:y + h, x:x + w]; v = np.linspace(0, 1, h)[:, None, None]
    if lit:
        c = rgb(lamps[r.integers(len(lamps))]); s[..., :3] = c * (1.08 - .24 * v); s[..., 3] = GLOW + r.integers(0, 60)
        kind = r.integers(5)
        if kind == 0:                                              # curtains
            k = max(2, w // 4); s[:, :k, :3] *= .74; s[:, w - k:, :3] *= .74; s[:, 1:k:2, :3] *= .86; s[:, w - k:w:2, :3] *= .86
        elif kind == 1: s[:h // 2:2, :, :3] *= .84                  # blinds, half down
        elif kind == 2:                                            # a plant on the sill
            for _ in range(10): px, py = r.integers(0, w), h - 1 - int(abs(r.normal(0, h * .16))); s[max(py, 0), px, :3] = rgb("#3a5a34")
            s[h - 2:, w // 3:w * 2 // 3, :3] = rgb("#6a3a2a")
        elif kind == 3 and w > 6:                                  # somebody
            m = w // 2 + int(r.integers(-2, 3)); s[h * 5 // 9:, max(0, m - 3):m + 3, :3] *= .34; s[h * 2 // 5:h * 5 // 9, max(0, m - 1):m + 2, :3] *= .34
        s[h - 1:, :, :3] *= .7
    else:
        c = rgb(glass); s[..., :3] = c * (.86 + .1 * v); s[..., 3] = 255
        up = r.uniform(.12, .40); s[..., :3] = s[..., :3] * (1 - up * (1 - v) ** 1.5) + rgb("#8c90c0") * up * (1 - v) ** 1.5      # the sky in it
        if r.random() < .5:                                        # and the house across the road
            yy, xx = np.mgrid[0:h, 0:w]; a = r.uniform(0, w); b = (yy * .6 + xx > a + w * .3) & (yy * .6 + xx < a + w * .3 + r.integers(2, 5)); s[b, :3] += 20
        kind = r.integers(6)
        if kind == 0: k = max(1, w // 5); s[:, :k, :3] = s[:, :k, :3] * .5 + rgb("#b8b0a8") * .5; s[:, w - k:, :3] = s[:, w - k:, :3] * .5 + rgb("#b8b0a8") * .5
        elif kind == 1: n = int(h * r.uniform(.25, .7)); s[:n, :, :3] = s[:n, :, :3] * .45 + rgb("#c4bcac") * .55; s[1:n:3, :, :3] *= .82
        s[:2, :, :3] *= .5; s[:, :1, :3] *= .62                     # the wall is thick
    if sash: t.rect(x, y + h // 2 - 1, w, 2, frame, 255); t.rect(x + w // 2, y, 1, h, frame, 255); t.rect(x, y + h // 2 + 1, w, 1, "#000000", 255, .5)
    if ledge:
        t.rect(x - 3, y + h + 1, w + 6, 2, frame); mul(t, 1.14, box(t, x - 3, y + h + 1, w + 6, 1)); mul(t, .58, box(t, x - 3, y + h + 3, w + 6, 1)); mul(t, .8, box(t, x - 2, y + h + 4, w + 4, 2))


def box(t, x, y, w, h):
    m = np.zeros((t.h, t.w), bool); m[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = True; return m


def front(name, base, frame, glass, nx, ny, ww, wh, lit=.3, wall="plaster", under=None, arch=False, shut=None, rail=None, band=None, sash=False, extra=None, wet=.3):
    """The floors above a shop, 128 texels square. Window sizes in texels."""
    t = new(128, 128, base, name); r = t.r; cw, ch = 128 // nx, 128 // ny
    {"brick": brick, "stone": stone, "concrete": concrete, "plaster": lambda q: plaster(q, under)}[wall](t)
    spots = [(i * cw + (cw - ww) // 2, j * ch + (ch - wh) // 2 + (2 if band else 0)) for j in range(ny) for i in range(nx)]
    for x, y in spots:                                             # rain runs off both ends of every sill
        for e in (x - 3, x + ww + 1): run(t, e, y + wh + 3, int(r.integers(10, 34)), wet * r.uniform(.6, 1.3), w=int(r.integers(1, 3)))
        for _ in range(2): run(t, x + int(r.integers(0, ww)), y + wh + 3, int(r.integers(5, 14)), wet * .7)
    if band:
        for j in range(ny):
            y = j * ch; t.rect(0, y, 128, 4, band); mul(t, 1.10, box(t, 0, y, 128, 1)); mul(t, .55, box(t, 0, y + 4, 128, 1)); mul(t, .82, box(t, 0, y + 5, 128, 2))
            mul(t, 1 + .05 * cloud(r, 128, 128, 4), box(t, 0, y, 128, 4))
            for _ in range(5): run(t, int(r.integers(0, 128)), y + 4, int(r.integers(8, 26)), wet * .8)
    on_ = set(r.permutation(len(spots))[:round(lit * len(spots))])       # as many lamps as asked for, whatever the dice say
    for k, (x, y) in enumerate(spots):
        on = k in on_
        if shut:
            for e in (x - 9, x + ww + 2): t.rect(e, y - 1, 7, wh + 2, shut); mul(t, .8, box(t, e + 1, y, 5, wh) & (np.arange(128)[:, None] % 2 == 0)); mul(t, .6, box(t, e + 6, y, 1, wh + 2)); mul(t, .7, box(t, e, y + wh // 2, 7, 1))
        t.rect(x - 2, y - 2, ww + 4, wh + 4, frame); mul(t, 1.1, box(t, x - 2, y - 2, ww + 4, 1)); mul(t, .78, box(t, x + ww + 1, y - 1, 1, wh + 2))
        if arch: t.circle(x + ww / 2, y + 1, ww / 2 + 2, frame); t.circle(x + ww / 2, y + 1, ww / 2, glass)
        pane(t, x, y, ww, wh, on, glass, sash, frame)
        if rail:
            t.rect(x - 5, y + wh - 10, ww + 10, 1, rail, 255); t.rect(x - 5, y + wh - 1, ww + 10, 2, rail, 255)
            for e in range(x - 5, x + ww + 5, 3): t.rect(e, y + wh - 10, 1, 11, rail, 255)
            for e in range(x - 4, x + ww + 4, 6): t.rect(e, y + wh - 6, 2, 1, rail, 255)
            for e in (x - 4, x + ww + 3): run(t, e, y + wh + 2, int(r.integers(8, 22)), .34, "#7a4a2c")
    if extra: extra(t, spots, ww, wh)
    out(t, name)


def tower(name, base, frame, glass, nx, ny, lit=.25, spandrel=None):
    """Curtain wall: glass from edge to edge, no two panes quite the same."""
    t = new(128, 128, base, name); r = t.r; cw, ch = 128 // nx, 128 // ny; sky = cloud(r, 128, 128, 14); on = set(r.permutation(nx * ny)[:round(lit * nx * ny)])
    for j in range(ny):
        for i in range(nx):
            x, y = i * cw + 1, j * ch + 2; w, h = cw - 2, ch - 3; pane(t, x, y, w, h, j * nx + i in on, glass, False, frame, False, LIT + ["#8fe8e0"] * 2)
            mul(t, r.uniform(.84, 1.14), box(t, x, y, w, h))
            if spandrel: t.rect(x, y + h - ch // 4, w, ch // 4, spandrel, 255); mul(t, .8, box(t, x, y + h - ch // 4, w, 1))
    mul(t, 1 + .20 * sky); y, x = np.mgrid[0:128, 0:128]
    bars = (x % cw == 0) | (y % ch < 2) | (x % cw == cw - 1); t.a[bars, :3] = rgb(frame); t.a[bars, 3] = 255; mul(t, 1.2, bars & (y % ch == 0)); mul(t, .7, bars & (x % cw == cw - 1))
    for _ in range(26): run(t, int(r.integers(0, nx)) * cw + int(r.integers(-1, 2)), int(r.integers(0, ny)) * ch + 2, int(r.integers(10, 40)), .3)
    out(t, name)


# ---------------------------------------------------------------- ground floors, 8 x 4.2 m
def shop(name, wall, awn, sign, inside="#ffcf86", alt="#f0e8d8", ink="#ffd24a", board="#181418", style="awning", fabric="plaster", under="#8a4a38", goods=("#5a3a4a", "#3a4a5a", "#6a4a2a")):
    t = new(256, 128, wall, name); r = t.r
    {"brick": lambda: brick(t), "stone": lambda: stone(t, 32, 16), "plaster": lambda: plaster(t, under)}[fabric]()
    # the window, with things in it
    x0, x1, y0, y1 = 8, 164, 44, 114; t.rect(x0 - 2, y0 - 2, x1 - x0 + 4, y1 - y0 + 4, "#2a2622")
    s = t.a[y0:y1, x0:x1]; v = np.linspace(0, 1, y1 - y0)[:, None]; u = np.linspace(-1, 1, x1 - x0)[None]
    lamp = 1.10 - .42 * v - .10 * np.abs(np.sin(u * 7)); s[..., :3] = (rgb(inside)[None, None] * lamp[..., None]).clip(0, 255); s[..., 3] = GLOW + 24
    for shelf in (.44, .70):                                       # shelves, stocked
        y = y0 + int((y1 - y0) * shelf); x = x0 + 3
        while x < x1 - 6:
            w, h = int(r.integers(3, 8)), int(r.integers(5, 15)); c = goods[r.integers(len(goods))]
            if r.random() < .8: t.rect(x, y - h, w, h, c, GLOW + 130, .82); t.rect(x, y - h, w, 1, "#ffffff", GLOW + 130, .22)
            x += w + int(r.integers(1, 4))
        t.rect(x0, y, x1 - x0, 1, "#4a3020", 200)
    if r.random() < .8: m = int(r.integers(30, 140)); t.rect(m - 5, y1 - 36, 11, 36, "#241a20", 210); t.circle(m + .5, y1 - 41, 5, "#241a20", alpha=210)      # somebody at the counter
    if style == "open":
        for i in range(6): t.circle(24 + i * 25, y0 + 9, 7, "#e8302a", alpha=GLOW + 30); t.rect(24 + i * 25 - 1, y0, 1, 3, INK, 255)
        t.rect(x0, y1 - 24, x1 - x0, 5, "#6a4a2a", 255); mul(t, 1.2, box(t, x0, y1 - 24, x1 - x0, 1))
    for x in ((8, 60, 112, 163) if style != "shutters" else range(8, 170, 26)): t.rect(x, y0, 3, y1 - y0, "#2a2622", 255); t.rect(x, y0, 1, y1 - y0, "#5a5248", 255)
    t.rect(x0, y0 + 12, x1 - x0, 1, "#2a2622", 255)
    yy, xx = np.mgrid[0:128, 0:256]; shine = (np.abs((xx + yy * .7) % 104 - 30) < 5) & box(t, x0, y0, x1 - x0, y1 - y0) & (t.a[..., 3] < 255); t.a[shine, :3] = t.a[shine, :3] * .84 + 38
    for _ in range(3):                                             # notes stuck to the glass
        x, y = int(r.integers(x0 + 6, x1 - 14)), int(r.integers(y0 + 40, y1 - 14)); t.rect(x, y, 8, 10, ["#f0e8d0", "#ffe83a", "#ff8ac4", "#a8e0f0"][r.integers(4)], 230); [t.rect(x + 1, y + q, int(r.integers(3, 7)), 1, "#4a4048", 230) for q in (2, 4, 6)]
    # the wall under it, and the door
    t.rect(x0 - 2, y1, x1 - x0 + 4, 14, wall); mul(t, .62, box(t, x0 - 2, y1, x1 - x0 + 4, 14)); mul(t, 1.4, box(t, x0 - 2, y1, x1 - x0 + 4, 1)); [mul(t, .7, box(t, x, y1 + 2, 1, 10)) for x in range(x0 + 24, x1, 26)]
    t.rect(180, 38, 44, 90, "#241c1a"); t.rect(180, 38, 1, 90, "#5a4a40"); d = t.a[48:102, 186:218]; d[..., :3] = rgb(inside) * (1.04 - .4 * np.linspace(0, 1, 54)[:, None, None]); d[..., 3] = GLOW + 50
    t.rect(201, 48, 2, 54, "#241c1a", 255); t.rect(186, 60, 32, 1, "#241c1a", 255); t.rect(216, 82, 3, 12, "#d8c060"); t.rect(186, 112, 32, 10, "#5a5450"); mul(t, 1.3, box(t, 186, 112, 32, 1)); t.rect(190, 66, 9, 6, "#f04a3a", GLOW + 60); t.rect(182, 124, 40, 4, "#4a4448")
    # pipe, meter, stickers
    t.rect(242, 24, 5, 104, "#6a6664"); mul(t, 1.3, box(t, 243, 24, 1, 104)); mul(t, .6, box(t, 247, 24, 2, 104)); [t.rect(241, y, 7, 2, "#4a4644") for y in (50, 90)]; run(t, 244, 92, 34, .4, "#7a4a2c", 2)
    t.rect(228, 72, 9, 14, "#8a8684"); mul(t, .6, box(t, 228, 86, 10, 2)); t.rect(230, 75, 5, 4, "#2a3038")
    for _ in range(7): t.rect(int(r.integers(168, 178)) if r.random() < .5 else int(r.integers(226, 238)), int(r.integers(56, 116)), int(r.integers(3, 7)), int(r.integers(3, 6)), ["#f0f0e8", "#ff4a8a", "#ffd83a", "#38b8d8", "#2a2a34"][r.integers(5)])
    # awning or panels, with their shadow
    if style != "shutters":
        for x in range(0, 256, 16): t.rect(x, 24, 16, 18, awn if x // 16 % 2 else alt); t.circle(x + 8, 41, 5, awn if x // 16 % 2 else alt)
        fold = np.where(np.arange(256) % 16 < 2, .82, 1.) * (1 + .05 * cloud(r, 1, 256, 3)[0]); mul(t, fold[None] * np.linspace(1.12, .80, 128 // 4 + 0).repeat(4)[:, None], box(t, 0, 24, 256, 22)); mul(t, 1 + .08 * cloud(r, 128, 256, 4), box(t, 0, 24, 256, 22))
        for x in range(0, 256): mul(t, .52, box(t, x, 46 if x % 16 in range(3, 13) else 43, 1, 3))
        for _ in range(9): run(t, int(r.integers(0, 256)), 25, int(r.integers(6, 16)), .3)
    else: t.rect(0, 24, 256, 16, awn); [(t.rect(0, y, 256, 2, "#d8b04a"), mul(t, .7, box(t, 0, y + 2, 256, 1))) for y in (24, 38)]; mul(t, .5, box(t, 0, 41, 256, 3))
    t.rect(0, 0, 256, 22, board); mul(t, 1 + .10 * cloud(r, 128, 256, 5), box(t, 0, 0, 256, 22)); t.rect(0, 0, 256, 1, "#6a6068"); t.rect(0, 21, 256, 2, "#0a080c")
    t.text(sign, 129, 5, "#000000", 2, 255, True); t.text(sign, 128, 4, ink, 2, GLOW, True)
    for x in (4, 250): t.rect(x, 9, 2, 2, "#8a8088")
    foot(t); out(t, name)


def foot(t, high=26, k=.42):
    """Splashes, soles, dogs."""
    y = np.arange(t.h)[:, None]; edge = high * (1 + .5 * cloud(t.r, t.h, t.w, 7)); f = ((y - (t.h - edge)) / edge).clip(0, 1)
    mul(t, 1 - k * f ** 1.4); t.noise(3)


# ---------------------------------------------------------------- the dirt over everything
def grimemap():
    """How dirty: 0 clean, 1 filthy, half on average. One tile is 32 m of street and 32 m up."""
    r = np.random.default_rng(77); n = 256; g = .55 * cloud(r, n, n, 22) + .35 * cloud(r, n, n, 7) + .2 * cloud(r, n, n, 2.5)
    for _ in range(150):                                           # long runs down the wall
        x, y, l, w, k = r.integers(0, n), r.integers(0, n), r.integers(20, 90), r.integers(1, 5), r.uniform(.15, .6)
        for i in range(l): g[(y + i) % n, (x + np.arange(w)) % n] += k * (1 - i / l)
    g = np.argsort(np.argsort(g.ravel())).reshape(n, n) / (n * n - 1.); g = .5 + (g - .5) * .9 + r.uniform(-.05, .05, (n, n))
    t = Tex(n, n); t.a[..., :3] = (g * 255)[..., None]; out(t, "grimemap", False)


# ---------------------------------------------------------------- drawing
def ellipse(t, cx, cy, rx, ry, turn=0.):
    y, x = np.mgrid[0:t.h, 0:t.w]; x, y = x + .5 - cx, y + .5 - cy; c, s = np.cos(turn), np.sin(turn); return ((x * c + y * s) / rx) ** 2 + ((y * c - x * s) / ry) ** 2 <= 1


def poly(t, pts):
    y, x = np.mgrid[0:t.h, 0:t.w]; x, y = x + .5, y + .5; m = np.zeros((t.h, t.w), bool)
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if ay != by: m ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
    return m


def grow(m, r):
    o = m.copy(); n = int(np.ceil(r))
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            if dx * dx + dy * dy <= r * r + .3: o |= shift(m, dx, dy)
    return o


def shift(m, dx, dy):
    o = np.zeros_like(m); h, w = m.shape; o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]; return o


def put(t, m, c, mix=1.): t.a[m, :3] = t.a[m, :3] * (1 - mix) + (rgb(c) if isinstance(c, str) else c) * mix


def shape(t, m, c, line=INK, w=2):
    if line: put(t, grow(m, w), line)
    put(t, m, c)


def curve(t, pts, c, w=2.):
    p = np.array(pts, float); m = np.zeros((t.h, t.w), bool); k = np.linspace(0, 1, 160); n = len(p) - 1
    b = np.zeros((160, 2)); f = 1
    for i in range(n + 1): b += (f * k ** i * (1 - k) ** (n - i))[:, None] * p[i]; f = f * (n - i) // (i + 1)
    for x, y in b:
        if 0 <= x < t.w and 0 <= y < t.h: m[int(y), int(x)] = True
    put(t, grow(m, w / 2), c)


def spray(t, m, k=.5):
    """The paint sits on the wall: the joints show through, and the edge of the can's reach is soft."""
    return m & (t.r.random((t.h, t.w)) < k)


def piece(t, word, cx, cy, s, fill, line=INK, halo=None, deep="#2a1c4a", lean=.18, fat=None):
    """Bubble letters, each one shoving the next. fill: two colours, top to bottom."""
    r = t.r; fat = fat or s * .55; step = 5.1 * s; x = cx - step * len(word) / 2 + s * .2; all_ = []
    for ch in word:
        g = glyph(ch).repeat(s, 0).repeat(s, 1); m = np.zeros((t.h, t.w), bool); up = int(r.integers(-s, s + 1)); k = lean + r.uniform(-.12, .12)
        for y in range(g.shape[0]):
            row = np.nonzero(g[y])[0] + int(round(x + (g.shape[0] / 2 - y) * k)); yy = int(cy - g.shape[0] / 2 + y + up)
            if 0 <= yy < t.h: m[yy, row[(row >= 0) & (row < t.w)]] = True
        all_.append(grow(m, fat)); x += step
    whole = np.any(all_, 0)
    if halo: put(t, grow(whole, s * 1.3), halo)
    for d in range(1, int(s * 1.1) + 1): put(t, shift(grow(whole, 1.5), d, d), deep)
    a, b = rgb(fill[0]), rgb(fill[1]); ys = np.nonzero(whole.any(1))[0]; v = ((np.arange(t.h) - ys[0]) / max(1, ys[-1] - ys[0])).clip(0, 1)[:, None, None]; paint = np.broadcast_to(a * (1 - v) + b * v, (t.h, t.w, 3))
    for m in all_:
        put(t, grow(m, 1.6), line); t.a[m, :3] = paint[m]
        shine = m & ~shift(m, max(1, s // 3), max(1, s // 3)); put(t, shine & (cloud(r, t.h, t.w, 3) > -.2), "#ffffff", .75)
    for _ in range(4):                                             # drips
        xs = np.nonzero(whole.any(0))[0]; dx = int(r.choice(xs)); dy = int(np.nonzero(whole[:, dx])[0][-1]); t.rect(dx, dy, 1, int(r.integers(4, 14)), fill[1])


def tag(t, x, y, w, h, c, thick=1.6):
    """A name nobody can read: tall strokes and loops in one go, a tail that comes back under it, a halo or a crown."""
    r = t.r; n = int(r.integers(4, 6)); k = np.linspace(0, 1, 900); beat = k * n; which = np.minimum(beat.astype(int), n - 1); f = beat - which
    high = r.uniform(.45, 1, n); high[0] = 1; loop = r.uniform(.5, 1.5, n) * r.choice([1, 1, -1], n)
    px = x + w * (k + loop[which] / n * .45 * np.sin(f * 2 * np.pi)) + (h * .22) * np.cos(f * 2 * np.pi) * high[which]; py = y + h * (1 - high[which] * (.5 - .5 * np.cos(f * 2 * np.pi)))
    m = np.zeros((t.h, t.w), bool); q = (px >= 0) & (px < t.w) & (py >= 0) & (py < t.h); m[py[q].astype(int), px[q].astype(int)] = True; put(t, grow(m, thick / 2), c)
    curve(t, [(x + w, y + h), (x + w * 1.25, y + h * 1.5), (x + w * .3, y + h * 1.12), (x - w * .06, y + h * 1.4)], c, thick)
    if r.random() < .5: curve(t, [(x, y - 1), (x + w * .1, y - h * .28), (x + w * .24, y - 1)], c, thick)
    else: [curve(t, [(x + w * 1.02 + a, y), (x + w * 1.02 + a, y + h * .16)], c, thick) for a in (0, w * .08)]


# ---------------------------------------------------------------- murals, 14 x 4.4 m, and what gets sprayed over shutters
def wall(name, base, fabric="brick", w=256, h=80):
    t = new(w, h, base, name); brick(t) if fabric == "brick" else plaster(t, "#8a4a38"); return t


def finish(t, name, under):
    """Years of weather: the joints of the wall come through, corners flake, the bottom is filthy."""
    k = under.a[..., :3].mean(2); k = k / k.mean(); t.a[..., :3] *= (1 + (k - 1) * .55)[..., None]
    gone = (cloud(t.r, t.h, t.w, 3) > .9) & (cloud(t.r, t.h, t.w, 16) > .25); t.a[gone, :3] = under.a[gone, :3]; t.noise(5); foot(t, 14, .45); out(t, name)


def pigeon(t, x, y, s, body="#7a86a8", facing=1):
    f = facing; e = lambda dx, dy, rx, ry, a=0.: ellipse(t, x + f * dx * s, y + dy * s, rx * s, ry * s, a * f)
    for k in (-3, 1): curve(t, [(x + k * s, y + 9 * s), (x + k * s, y + 15 * s)], "#e86a5a", s * .9); curve(t, [(x + (k - 1.6) * s, y + 15 * s), (x + (k + 2.4) * s, y + 15 * s)], "#e86a5a", s * .8)
    shape(t, poly(t, [(x - f * 9 * s, y - 2 * s), (x - f * 24 * s, y + 5 * s), (x - f * 22 * s, y + 9 * s), (x - f * 8 * s, y + 6 * s)]), "#4a5478")
    shape(t, e(0, 0, 13, 9.5, .25), body); shape(t, e(-3, 0, 10, 6, .35), "#98a4c4"); [put(t, e(-6 - k * 3.4, 2.4 + k * .6, 1.3, 5, .9), "#3a4264") for k in range(3)]
    neck = e(10, -9, 5.2, 8, .3); shape(t, neck, "#3aa88a"); put(t, neck & e(12, -6, 4, 4), "#b85ac8"); shape(t, e(13, -17, 6, 5.6), body); put(t, neck & e(11, -12, 5, 4), "#3aa88a")
    shape(t, poly(t, [(x + f * 18 * s, y - 18.5 * s), (x + f * 25 * s, y - 15.5 * s), (x + f * 18 * s, y - 14 * s)]), "#f0c890", w=1); shape(t, e(14.6, -18, 2.4, 2.4), "#ffb03a", w=1); put(t, e(15, -18, 1.1, 1.1), INK)


def crown(t, x, y, s, c="#ffd83a"): shape(t, poly(t, [(x - 7 * s, y), (x - 8 * s, y - 8 * s), (x - 3.5 * s, y - 4 * s), (x, y - 10 * s), (x + 3.5 * s, y - 4 * s), (x + 8 * s, y - 8 * s), (x + 7 * s, y)]), c)


def rat(t, x, y, s, c="#8a8490"):
    e = lambda dx, dy, rx, ry, a=0.: ellipse(t, x + dx * s, y + dy * s, rx * s, ry * s, a)
    curve(t, [(x - 12 * s, y + 5 * s), (x - 26 * s, y + 10 * s), (x - 24 * s, y - 10 * s), (x - 36 * s, y - 4 * s)], INK, s * 3.4); curve(t, [(x - 12 * s, y + 5 * s), (x - 26 * s, y + 10 * s), (x - 24 * s, y - 10 * s), (x - 36 * s, y - 4 * s)], "#e89aa0", s * 1.8)
    shape(t, e(-3, 0, 14, 9, -.12), c); shape(t, e(12, -4, 9, 6, .25), c); shape(t, e(7, -11, 4, 4), "#e89aa0"); put(t, e(-5, 4, 9, 4), "#b4aeb8"); shape(t, e(20.5, -1.4, 1.8, 1.6), "#e8607a", w=1); shape(t, e(13.5, -6, 1.9, 1.9), "#ffffff", w=1); put(t, e(14.2, -6, .9, .9), INK)
    for k in (-1, 0, 1): curve(t, [(x + 18 * s, y), (x + 25 * s, y + k * 3 * s)], INK, 1)
    for dx in (-9, 6): shape(t, e(dx, 9, 4, 1.8), "#e89aa0", w=1)


def slice_(t, x, y, s):
    shape(t, poly(t, [(x, y - 7 * s), (x + 26 * s, y - 9 * s), (x + 26 * s, y + 9 * s)]), "#ffc83a"); shape(t, poly(t, [(x + 25 * s, y - 10 * s), (x + 29 * s, y - 10 * s), (x + 29 * s, y + 10 * s), (x + 25 * s, y + 10 * s)]), "#c87a3a"); [put(t, ellipse(t, x + a * s, y + b * s, 2.6 * s, 2.6 * s), "#d8302a") for a, b in ((12, -5), (20, 0), (19, -6), (22, 5.5))]
    for a in (9, 16): t.rect(int(x + a * s), int(y - 1 * s), max(2, int(s * 1.5)), int(8 * s), "#ffc83a")


def rooster(t, x, y, s):
    e = lambda dx, dy, rx, ry, a=0.: ellipse(t, x + dx * s, y + dy * s, rx * s, ry * s, a)
    for k, c in enumerate(("#1c3a8a", "#2a8a9a", "#f0e8d8", "#e8a83a", "#d8302a")): curve(t, [(x - 8 * s, y + 1 * s), (x - (16 + k * 2) * s, y - (22 - k * 2) * s), (x - (28 + k) * s, y - (12 - k * 5) * s), (x - (25 + k) * s, y + (k * 2 - 1) * s)], INK, s * 5); curve(t, [(x - 8 * s, y + 1 * s), (x - (16 + k * 2) * s, y - (22 - k * 2) * s), (x - (28 + k) * s, y - (12 - k * 5) * s), (x - (25 + k) * s, y + (k * 2 - 1) * s)], c, s * 3)
    for d in (-2, 3): curve(t, [(x + d * s, y + 8 * s), (x + d * s, y + 15 * s), (x + (d + 5) * s, y + 15.4 * s)], "#e8a83a", s * 1.5)
    shape(t, e(0, 1, 12, 9, -.35), "#1c3a8a"); shape(t, e(9, -9, 5, 9, .45), "#f0e8d8"); shape(t, e(-2, 1, 7, 5, -.2), "#d8302a"); shape(t, e(14, -18, 5, 4.6), "#f0e8d8")
    [shape(t, e(11 + k * 3, -24 + abs(k - 1) * 1.2, 2.2, 3), "#d8302a", w=1) for k in range(3)]; shape(t, poly(t, [(x + 18 * s, y - 20 * s), (x + 25 * s, y - 17 * s), (x + 18 * s, y - 15.6 * s)]), "#e8a83a", w=1); shape(t, e(18, -12.6, 1.8, 2.8), "#d8302a", w=1); put(t, e(15.4, -19, 1.2, 1.2), INK)


def face(t, x, y, s):
    """Somebody looking up the street, in cut paper."""
    P = lambda *q: poly(t, [(x + a * s, y + b * s) for a, b in q])
    shape(t, ellipse(t, x - 5 * s, y - 3 * s, 19 * s, 21 * s), "#e83a6a"); shape(t, ellipse(t, x - 16 * s, y + 6 * s, 11 * s, 14 * s), "#b8285a"); shape(t, P((-6, 14), (8, 13), (12, 30), (-14, 30)), "#e8a878")
    shape(t, P((-9, -14), (6, -17), (12, -6), (17.5, 3), (12.6, 5), (13, 10), (9, 16), (-2, 17), (-9, 8)), "#f8c898"); put(t, P((-9, -14), (-2, -15), (-3, 17), (-9, 8)), "#e09a70"); put(t, P((10, 8), (14.5, 8.4), (10, 11.4)), "#d8304a")
    curve(t, [(x + 3 * s, y - 8 * s), (x + 7 * s, y - 11 * s), (x + 11 * s, y - 7 * s)], INK, s * 1.4); shape(t, P((3, -4), (8, -6), (11, -3), (7, -1.6)), "#ffffff", w=1); put(t, ellipse(t, x + 8 * s, y - 3.8 * s, 1.7 * s, 1.9 * s), "#1c6a9a")
    put(t, ellipse(t, x + 3 * s, y + 5 * s, 3 * s, 2 * s), "#f08a7a", .7)


def leaf(t, x, y, l, a, c):
    m = ellipse(t, x + np.cos(a) * l / 2, y + np.sin(a) * l / 2, l / 2, l * .2, a); shape(t, m, c, w=1); curve(t, [(x, y), (x + np.cos(a) * l * .9, y + np.sin(a) * l * .9)], INK, 1)


def murals_nyc():
    n = "mural_42"; t = wall(n, "#8a4436"); u = wall(n, "#8a4436"); r = t.r                                   # the king of the ledge
    put(t, np.ones((80, 256), bool), "#f07a4a"); [put(t, ellipse(t, 190, 84, 92 - k * 17, 74 - k * 14), c) for k, c in enumerate(("#f8a04a", "#ffc85a", "#ffe08a"))]
    for k in range(11): x = k * 25 - 8; h = int(r.integers(14, 40)); t.rect(x, 80 - h, 22, h, "#5a2a5a"); [t.rect(x + a, 80 - h + b, 3, 4, "#ffd87a" if r.random() < .4 else "#3a1c44") for a in (4, 13) for b in range(4, h, 8)]
    pigeon(t, 186, 42, 1.75); crown(t, 208, 6, .55)
    piece(t, "COO", 66, 34, 6, ("#ffffff", "#5ad8f0"), halo="#1c2a6a", deep="#1c2a6a"); tag(t, 22, 63, 60, 9, "#ffffff"); finish(t, n, u)
    n = "mural_43"; t = wall(n, "#9a5040"); u = wall(n, "#9a5040")                                            # a proper burner
    b = cloud(t.r, 80, 256, 12); put(t, b > -.55, "#2a9ab8"); put(t, b > .05, "#5ad0c8"); put(t, b > .6, "#c8f0d8"); [put(t, ellipse(t, int(t.r.integers(0, 256)), int(t.r.integers(0, 80)), q, q), "#ffffff", .8) for q in (2, 3, 1.6, 4, 2, 1.4, 3)]
    piece(t, "BKLYN", 126, 40, 7, ("#ffe83a", "#ff3a7a"), halo="#f0f0f0", deep="#4a1c6a", fat=4.4); [poly_star(t, x, y, q, "#ffffff") for x, y, q in ((28, 16, 7), (228, 60, 8), (236, 18, 5))]; tag(t, 196, 66, 48, 8, INK); finish(t, n, u)
    n = "mural_44"; t = wall(n, "#7a4a3c"); u = wall(n, "#7a4a3c")                                            # dinner
    put(t, ellipse(t, 128, 44, 122, 40) | (cloud(t.r, 80, 256, 6) > .5), "#2c6a4a"); put(t, ellipse(t, 118, 46, 104, 32), "#3a8a5a")
    rat(t, 96, 46, 1.7); slice_(t, 142, 44, 1.75); piece(t, "MINE", 214, 22, 3, ("#ffffff", "#ffd0e0"), fat=1.8, deep="#1c3a2a"); tag(t, 14, 12, 44, 10, "#ffd83a"); finish(t, n, u)


def poly_star(t, x, y, q, c): put(t, poly(t, [(x + np.cos(a) * (q if i % 2 == 0 else q * .28), y + np.sin(a) * (q if i % 2 == 0 else q * .28)) for i, a in enumerate(np.arange(8) * np.pi / 4)]), c)


def murals_paris():
    n = "mural_39"; t = wall(n, "#d0c4a8", "plaster"); u = wall(n, "#d0c4a8", "plaster"); r = t.r            # paste-ups, layer on layer
    says = [("NON", "#f0e8d8", "#c8282c"), ("GREVE", "#e8c83a", INK), ("BAL", "#38a8b8", "#f8f0e0"), ("RIEN", "#f0e8d8", INK), ("VELO", "#e85a7a", "#f8f0e0"), ("NON", "#c8282c", "#f8f0e0"), ("LUNDI", "#f0e8d8", "#1c3a8a"), ("ICI", "#5a8a4a", "#f8f0e0")]
    for k in range(17):
        w, c, i = says[int(r.integers(8))] if k < 9 else says[k % 8]; x, y, a, b = k * 27 % 232 + int(r.integers(-6, 6)), int(r.integers(4, 26)), int(r.integers(30, 42)), int(r.integers(36, 50))
        t.rect(x + 2, y + 2, a, b, "#000000", mix=.4); t.rect(x, y, a, b, c); q = t.a[max(0, y):y + b, max(0, x):x + a]; q[..., :3] *= 1 + .07 * cloud(r, q.shape[0], q.shape[1], 4)[..., None]
        t.text(w, x + a // 2, y + 5, i, 1 if len(w) > 3 else 2, center=True); [t.rect(x + 4, y + z, int(r.integers(a // 2, a - 6)), 2, i, mix=.6) for z in range(24, b - 5, 5)]
        if r.random() < .6: d = poly(t, [(x + a, y + b), (x + a - r.integers(8, 20), y + b), (x + a, y + b - r.integers(10, 26))]); t.a[d, :3] = u.a[d, :3]      # a corner gone
    tag(t, 60, 20, 70, 24, INK, 2.4); tag(t, 160, 30, 60, 20, "#d8284a", 2.4); finish(t, n, u)
    n = "mural_40"; t = wall(n, "#c8b898", "plaster"); u = wall(n, "#c8b898", "plaster")                     # the neighbour's rooster
    put(t, np.ones((80, 256), bool), "#f0b8a0"); [put(t, ellipse(t, 176, 40, 66 - k * 14, 66 - k * 14), c) for k, c in enumerate(("#f8d8b0", "#f07a6a", "#f8d8b0"))]
    [leaf(t, 90 + k * 13, 82, 24 + k * 5 % 11, -1.57 + (k % 3 - 1) * .5, ["#2a7a6a", "#1c5a5a", "#5aa86a"][k % 3]) for k in range(13)]; rooster(t, 180, 46, 1.55); piece(t, "COCO", 54, 34, 5, ("#fff4d8", "#ffd83a"), deep="#1c3a8a"); finish(t, n, u)
    n = "mural_41"; t = wall(n, "#c4b8a0", "plaster"); u = wall(n, "#c4b8a0", "plaster")                     # seven in the morning, Line 13
    put(t, np.ones((80, 256), bool), "#1c4a6a"); [put(t, poly(t, [(70, 40), (70 + 260 * np.cos(a), 40 + 260 * np.sin(a)), (70 + 260 * np.cos(a + .13), 40 + 260 * np.sin(a + .13))]), "#2a6a8a") for a in np.arange(0, 6.2, .26)]
    [leaf(t, 104 + k * 17, 84 - k % 2 * 6, 30, -1.2 - k % 3 * .4, ["#f0a83a", "#e85a5a", "#f8d8a0"][k % 3]) for k in range(10)]; face(t, 66, 42, 1.75); piece(t, "REVE", 184, 32, 6, ("#fff4e0", "#f8b0c0"), deep="#0c2a44"); finish(t, n, u)


def shutters():
    """Closed. 4.9 x 2.4 m of corrugated steel, which nobody can leave alone."""
    art = [lambda t: piece(t, "NOPE", 78, 34, 5, ("#ffd83a", "#ff5a3a"), halo="#f0f0f0"), lambda t: (piece(t, "ZZZ", 60, 30, 6, ("#c8f0ff", "#5a8af0"), deep="#1c2a5a"), tag(t, 92, 52, 50, 12, "#ff4a8a", 2)),
           lambda t: (tag(t, 10, 12, 60, 22, "#f0f0f0", 3), tag(t, 74, 28, 66, 22, "#ff4a8a", 3), tag(t, 24, 50, 50, 14, "#38d8d8", 2.4)), lambda t: (put(t, ellipse(t, 80, 40, 44, 28), "#3a2a6a"), pigeon(t, 74, 40, 1.35, "#e87aa8"))]
    for i, f in enumerate(art):
        n = "shutter_%d" % i; t = new(156, 76, ["#8a8e94", "#6a7a8a", "#94887a", "#7a8478"][i], n); mul(t, 1 + .08 * cloud(t.r, 76, 156, 8)); f(t); y = np.arange(76)[:, None]
        mul(t, np.where(y % 5 == 0, .62, np.where(y % 5 == 1, 1.16, np.where(y % 5 == 4, .86, 1.)))); [run(t, int(t.r.integers(0, 156)), int(t.r.integers(0, 40)), int(t.r.integers(10, 34)), .5, "#7a4426") for _ in range(9)]
        t.rect(0, 70, 156, 6, "#3a3a40"); t.rect(70, 66, 16, 4, "#c8a83a"); t.rect(0, 0, 156, 3, "#3a3a40"); foot(t, 16, .4); out(t, n)


def tags():
    """Loose paint for any wall: 3 x 1.5 m, nothing behind it."""
    cols = ["#f4f0ec", "#17131f", "#ff3a7a", "#38c8e8", "#ffd83a", "#58c85a", "#17131f", "#f4f0ec"]
    for i, c in enumerate(cols):
        n = "tag_%d" % i; t = new(48, 24, c, n, 0); blank = t.a.copy(); t.a[..., :3] = -1
        if i in (2, 5): piece(t, ["OMO", "YUP"][i == 5], 23, 11, 2, (c, "#f4f0ec"), fat=1.1, deep=INK, lean=.1)
        else: tag(t, 6, 5, 32, 11, c, 1.5 if i % 2 else 2)
        on = t.a[..., 0] >= 0; t.a[~on] = blank[~on]; t.a[on, 3] = 255; [run(t, int(t.r.integers(4, 44)), 12, 8, .2) for _ in range(2)]; out(t, n, False)
    for i, (w, a, b, d) in enumerate((("ROAM", "#f4f0ec", "#b8c8d8", "#17131f"), ("SOAP", "#ff8ac4", "#ffd83a", "#3a1c5a"), ("HEFT", "#5ae0c8", "#2a6af0", "#17131f"))):      # rooftop size: 9 x 3.5 m
        n = "throw_%d" % i; t = new(144, 56, a, n, 0); blank = t.a.copy(); t.a[..., :3] = -1; piece(t, w, 68, 27, 5, (a, b), deep=d, fat=3); on = t.a[..., 0] >= 0; t.a[~on] = blank[~on]; t.a[on, 3] = 255; out(t, n, False)


# ---------------------------------------------------------------- billboards, 12 x 6 m
def board(name, bg, paint):
    t = new(256, 128, bg, name, GLOW + 60); mul_ = t.a[..., :3]; paint(t)
    seams = np.zeros((128, 256), bool); seams[:, ::64] = True; seams[::64] = True; mul_[seams] *= .86; t.a[..., :3] *= (1 - .10 * (cloud(t.r, 128, 256, 18) > .1) * cloud(t.r, 128, 256, 18))[..., None]
    t.rect(0, 0, 256, 3, "#3a3640", 255); t.rect(0, 125, 256, 3, "#3a3640", 255); t.rect(0, 0, 3, 128, "#3a3640", 255); t.rect(253, 0, 3, 128, "#3a3640", 255); t.noise(3); out(t, name)


def boards_paris():
    def parfum(t):
        t.a[..., :3] *= np.linspace(1.25, .6, 256)[None, :, None]; put(t, ellipse(t, 190, 70, 62, 62), "#f0a8b8", .35); shape(t, poly(t, [(160, 48), (220, 48), (228, 112), (152, 112)]), "#f8d8a8", "#5a2a3a"); put(t, poly(t, [(158, 74), (222, 74), (227, 110), (154, 110)]), "#e8a03a"); put(t, poly(t, [(164, 52), (172, 52), (168, 108), (160, 108)]), "#ffffff", .7)
        shape(t, poly(t, [(180, 36), (200, 36), (200, 47), (180, 47)]), "#c8a040", "#5a2a3a"); shape(t, ellipse(t, 190, 28, 13, 10), "#e8c860", "#5a2a3a"); t.rect(172, 82, 37, 16, "#fff4e0"); t.text("M 13", 190, 87, "#5a2a3a", 1, center=True)
        [put(t, ellipse(t, 214 + a, 22 + b, q, q), "#ffffff", .5) for a, b, q in ((0, 0, 3), (9, -6, 4), (18, 4, 5), (28, -4, 6))]; t.text("PARFUM", 72, 38, "#fff4e8", 3, GLOW, True); t.text("EAU DE METRO", 74, 74, "#ffd8c8", 1, GLOW, True); t.rect(20, 68, 104, 1, "#ffd8c8", GLOW)
    board("ad_24", "#8a2a4a", parfum)
    def vacances(t):
        t.rect(0, 0, 256, 76, "#6ac8e8"); t.rect(0, 60, 256, 26, "#2a8ab8"); [t.rect(int(t.r.integers(0, 240)), int(t.r.integers(62, 84)), 12, 1, "#c8f0f8") for _ in range(26)]; t.rect(0, 86, 256, 42, "#f8d890"); put(t, ellipse(t, 214, 26, 15, 15), "#fff4b0")
        curve(t, [(182, 34), (190, 106)], "#f4ecd8", 4)
        for k in range(6): a = np.pi + k * np.pi / 6 - .16; b = a + np.pi / 6; shape(t, poly(t, [(181, 40), (181 + 58 * np.cos(a), 46 + 34 * np.sin(a)), (181 + 58 * np.cos(b), 46 + 34 * np.sin(b))]), ["#e8302a", "#fff4e0"][k % 2], None)
        shape(t, poly(t, [(140, 100), (176, 100), (168, 106), (134, 106)]), "#2a5ac8", "#1c2a4a", 1); shape(t, poly(t, [(168, 106), (190, 84), (194, 86), (176, 106)]), "#2a5ac8", "#1c2a4a", 1); [t.rect(x, 104, 2, 12, "#6a4a2a") for x in (140, 172)]
        t.text("AOUT", 72, 14, "#ffffff", 4, GLOW, True); t.rect(14, 94, 118, 22, "#e8302a"); t.text("CLOSED", 73, 98, "#ffffff", 2, GLOW, True)
    board("ad_25", "#6ac8e8", vacances)


def boards_nyc():
    def broker(t):
        t.a[..., :3] *= np.linspace(1.2, .75, 128)[:, None, None]; [put(t, ellipse(t, 46, 64, q, q), c, .5) for q, c in ((58, "#ffe86a"), (44, "#ffd03a"))]
        shape(t, ellipse(t, 46, 74, 23, 26), "#2a3a5a"); shape(t, poly(t, [(36, 50), (56, 50), (51, 90), (46, 96), (41, 90)]), "#f4f0e8", None); put(t, poly(t, [(44, 54), (49, 54), (51, 84), (46, 92), (42, 84)]), "#c8302a"); shape(t, ellipse(t, 46, 34, 14, 17), "#e8b088"); put(t, ellipse(t, 46, 24, 15, 9), "#3a2418"); put(t, poly(t, [(36, 40), (56, 40), (50, 47), (42, 47)]), "#ffffff"); [t.rect(x, 31, 4, 3, INK) for x in (38, 50)]
        t.rect(2, 100, 252, 26, "#c8302a"); t.text("BROKER", 164, 18, INK, 4, None, True); t.text("BROKER", 162, 16, "#ffffff", 4, GLOW, True); t.text("FEE FOR THE FEE", 164, 62, INK, 1, None, True); t.text("ALSO A FEE", 128, 106, "#ffffff", 2, GLOW, True); t.rect(94, 74, 140, 1, INK)
    board("ad_26", "#e8a01c", broker)
    def shoebox(t):
        t.a[..., :3] *= np.linspace(1.3, .7, 128)[:, None, None]; shape(t, poly(t, [(24, 54), (112, 44), (118, 108), (28, 114)]), "#c89a62"); shape(t, poly(t, [(112, 44), (138, 56), (140, 104), (118, 108)]), "#96683a"); shape(t, poly(t, [(16, 40), (112, 28), (144, 44), (140, 58), (112, 46), (20, 58)]), "#e8b878")
        for x, y in ((38, 66), (84, 61)): shape(t, poly(t, [(x, y), (x + 17, y - 2), (x + 18, y + 17), (x + 1, y + 19)]), "#ffe89a", w=1); t.rect(x + 8, y - 1, 1, 19, INK); t.rect(x, y + 8, 18, 1, INK)
        shape(t, poly(t, [(60, 82), (76, 80), (77, 110), (61, 111)]), "#c8302a", w=1); put(t, ellipse(t, 73, 97, 1.5, 1.5), "#ffd83a"); t.text("STUDIO", 200, 18, "#ffffff", 2, GLOW, True); t.text("$6900", 200, 44, "#ffe83a", 3, GLOW, True); t.text("COZY", 200, 78, "#ffffff", 2, GLOW, True); t.rect(158, 102, 84, 14, "#ff5a8a"); t.text("NO SHOES", 200, 106, "#ffffff", 1, GLOW, True)
    board("ad_27", "#1c4a8a", shoebox)


# ---------------------------------------------------------------- cities
def ground():
    t = new(128, 128, "#8b8791", "sidewalk"); mul(t, 1 + .06 * cloud(t.r, 128, 128, 10)); t.noise(6); y, x = np.mgrid[0:128, 0:128]
    slab = t.r.uniform(.93, 1.06, (2, 2)); mul(t, slab[y // 64, x // 64]); mul(t, .66, (y % 64 == 0) | (x % 64 == 0)); mul(t, 1.10, (y % 64 == 1) | (x % 64 == 1))
    for _ in range(16): put(t, ellipse(t, t.r.integers(3, 125), t.r.integers(3, 125), t.r.uniform(.8, 1.9), t.r.uniform(.8, 1.6)), "#5a5660", .7)      # gum
    for _ in range(3): crack(t)
    t.rect(80, 24, 9, 7, "#3f3d44"); [t.rect(82 + k * 2, 25, 1, 5, "#1c1a20") for k in range(3)]; out(t, "sidewalk")
    t = new(64, 64, "#58545c", "roof"); mul(t, 1 + .10 * cloud(t.r, 64, 64, 7)); t.noise(9); t.rect(0, 0, 64, 1, "#444048"); [mul(t, .84, ellipse(t, t.r.integers(8, 56), t.r.integers(8, 56), t.r.uniform(4, 9), t.r.uniform(3, 7))) for _ in range(3)]; out(t, "roof")
    t = new(256, 128, "#4a4854", "s_lobby"); stone(t, 32, 16)
    for k, x in enumerate(range(4, 250, 42)):
        w = 36; s = t.a[16:116, x:x + w]; c = rgb("#ffe2a8" if k % 2 else "#a8dce8"); s[..., :3] = c * (1.10 - .26 * np.linspace(0, 1, 100)[:, None, None]); s[..., 3] = GLOW + 60; t.rect(x + 17, 16, 2, 100, "#2c2a34", 255); t.rect(x, 48, w, 1, "#2c2a34", 255); t.rect(x, 78, w, 38, "#2a2430", 110, .22)
        if k % 3 == 1: t.rect(x + 7, 80, 7, 36, "#1c1820", 220); t.circle(x + 10.5, 76, 3.6, "#1c1820", alpha=220)
        t.rect(x - 2, 14, 2, 104, "#1c1a22", 255); t.rect(x + w, 14, 1, 104, "#6a6874", 255)
    t.rect(0, 0, 256, 12, "#25232c"); mul(t, 1.5, box(t, 0, 11, 256, 1)); foot(t, 14); out(t, "s_lobby")


def nyc():
    def escape(t, spots, w, h):                                    # iron stairs, and what they do to the brick
        I = "#1c1a1e"
        for y in (40, 104):
            t.rect(30, y + 20, 72, 3, I, 255); mul(t, .66, box(t, 30, y + 23, 72, 3)); t.rect(30, y + 5, 72, 1, I, 255); [t.rect(x, y + 5, 1, 16, I, 255) for x in range(30, 103, 6)]; t.line(38, y + 20, 80, (y - 41), I, 2, 255); t.line(46, y + 20, 88, (y - 41), I, 2, 255)
            [run(t, x, y + 24, int(t.r.integers(10, 30)), .45, "#7a3c22") for x in (31, 48, 66, 84, 100)]
    def cool(t, spots, w, h):                                      # the box in the window
        for k in (1, 3): x, y = spots[k % len(spots)]; t.rect(x + 2, y + h - 11, w - 4, 11, "#b0aca4", 255); [t.rect(x + 3, y + h - 9 + q, w - 6, 1, "#5a5854", 255) for q in (0, 2, 4, 6)]; mul(t, .6, box(t, x + 2, y + h, w - 4, 3)); run(t, x + w // 2, y + h + 2, 26, .5)
    front("f_brownstone", "#6e4636", "#8e6250", "#28303a", 3, 2, 18, 38, .35, "stone", band="#8e6250", sash=True, extra=cool)
    front("f_tenement", "#9e4c3a", "#dccbb2", "#2a3038", 3, 2, 18, 34, .35, "brick", band="#c8b89c", sash=True, extra=escape)
    front("f_limestone", "#c0b8a4", "#d4ccb8", "#2c3440", 4, 2, 16, 36, .4, "stone", band="#aca08c", sash=True, wet=.36)
    front("f_setback", "#a8a090", "#c4bcac", "#38424e", 4, 4, 12, 22, .42, "stone", wet=.34)
    front("f_office", "#8a8078", "#6a625a", "#33404e", 4, 4, 20, 18, .28, "concrete", wet=.4)
    tower("f_glass", "#26384e", "#465a72", "#2e4a66", 4, 4, .24); tower("f_glass2", "#30283f", "#58506e", "#40335c", 8, 4, .3, "#2c2440")
    shop("s_nyc1", "#c8b030", "#c8281c", "BODEGA * CAT INSIDE", "#fff0b0", goods=("#c8302a", "#2a8a4a", "#e8a02a", "#2a5aa8"), under="#8a4a38"); shop("s_nyc2", "#a83a2c", "#2a7a3a", "$1.50 SLICE ($9)", "#ffe0a0", style="open", fabric="brick"); shop("s_nyc3", "#d8d0c0", "#2a4a9a", "BAGELS + ATTITUDE", "#fff0d0", fabric="stone", goods=("#c88a4a", "#a86a34", "#e8c08a"))
    shop("s_nyc4", "#4e4e56", "#e8c83a", "PAWN * LOANS * REGRET", "#ffe06a", fabric="brick"); shop("s_nyc5", "#64402f", "#1c3a2c", "PASTRAMI ON WRY", "#ffdca0", fabric="brick"); shop("s_nyc6", "#d07a98", "#f0f0f0", "NAILS TO THE WALL", "#ffe0f0", goods=("#ff4a8a", "#b05aff", "#38b8d8"))
    shop("s_ts1", "#1c1c22", "#ff3a8a", "TICKETS TICKETS", "#ffe0ff", alt="#38e8ff", fabric="stone"); shop("s_ts2", "#1e1e32", "#ffe83a", "I <3 GIFT SHOPS", "#fff0c0", alt="#ff3a3a", fabric="stone", goods=("#ff4a8a", "#38e8ff", "#ffe83a", "#58c85a"))
    t = new(256, 128, "#6e4636", "s_stoop"); stone(t, 32, 16)                # parlour floor
    for x in (92, 176):
        t.rect(x - 4, 26, 56, 76, "#8e6250"); mul(t, .6, box(t, x - 4, 102, 56, 3)); pane(t, x, 32, 24, 64, x == 92, "#2a3038", False, "#8e6250", False); pane(t, x + 26, 32, 22, 64, x == 92, "#2a3038", False, "#8e6250", False); t.rect(x, 62, 48, 2, "#8e6250", 255); [run(t, e, 104, 20, .4) for e in (x - 3, x + 50)]
    t.rect(20, 14, 48, 114, "#8e6250"); t.rect(26, 26, 36, 102, "#3a2420"); [t.rect(q, 34, 13, 40, "#54342c") for q in (29, 46)]; t.rect(29, 34, 13, 24, "#ffd890", GLOW + 60); t.rect(46, 34, 13, 24, "#ffd890", GLOW + 60); t.rect(56, 84, 3, 5, "#d8c060"); t.rect(0, 0, 256, 8, "#8e6250"); mul(t, .55, box(t, 0, 8, 256, 2)); foot(t, 24, .45); out(t, "s_stoop")
    murals_nyc(); boards_nyc()


def paris():
    front("f_haussmann", "#ead9b8", "#f6ead0", "#2c3440", 3, 2, 16, 40, .5, "stone", rail="#1c1c22", band="#f2e6cc", sash=True, wet=.24)
    front("f_faubourg", "#dacdb2", "#ece2ca", "#2a3038", 3, 2, 16, 36, .5, "plaster", "#a87a60", shut="#dcd6c6", band="#bdb196", sash=True, wet=.3)
    front("f_brique", "#ba8060", "#ece0c8", "#2c3440", 3, 2, 20, 34, .5, "brick", arch=True, band="#d8ccb0", sash=True, wet=.28)
    shop("s_par1", "#7a2028", "#8a1c24", "BISTRO DE L'EXCES", "#ffcf86", alt="#f4ecd8", goods=("#3a5a3a", "#6a2a34", "#c8a86a")); shop("s_par2", "#d0b278", "#2a4a6a", "BOULANGERIE", "#ffe0a0", fabric="stone", goods=("#c8884a", "#a8662e", "#e8bc7a")); shop("s_par3", "#1f3d2f", "#1c4a34", "TABAC * LOTO * PMU", "#ffd890", style="shutters", under="#4a3a30")
    shop("s_par4", "#2e3e5e", "#c8a03a", "FROMAGERIE DU PNEU", "#fff0c0", goods=("#f0c84a", "#f4e8c0", "#d8983a")); shop("s_par5", "#24242c", "#17171c", "LIBRAIRIE FERMEE", "#ffdca0", alt="#2c2c34", fabric="stone", goods=("#8a2a34", "#2a4a6a", "#4a6a3a", "#d8b86a")); shop("s_par6", "#8a3050", "#f0e8d8", "CAFE DES FREINS", "#ffcf86")
    t = new(128, 128, "#78828e", "zinc"); mul(t, 1 + .08 * cloud(t.r, 128, 128, 9)); t.noise(4); y, x = np.mgrid[0:128, 0:128]; mul(t, .72, x % 21 == 0); mul(t, 1.2, x % 21 == 1); mul(t, .74, y % 64 == 0); [run(t, int(t.r.integers(0, 128)), int(t.r.integers(0, 128)), int(t.r.integers(14, 50)), .3, "#c8d0d4" if t.r.random() < .4 else None, 2) for _ in range(16)]; out(t, "zinc")
    t = new(128, 64, "#78828e", "attic"); mul(t, 1 + .07 * cloud(t.r, 64, 128, 6)); t.noise(4); mul(t, .74, (np.mgrid[0:64, 0:128][1] % 21 == 0))
    for x in (16, 80): t.rect(x, 12, 32, 52, "#d0c4a8"); pane(t, x + 6, 20, 20, 40, x == 16, "#2c3440", True, "#d0c4a8", False); t.rect(x - 2, 8, 36, 5, "#e4d8c0"); mul(t, .6, box(t, x - 2, 13, 36, 2)); mul(t, .62, box(t, x + 32, 14, 3, 50))
    out(t, "attic"); murals_paris(); boards_paris()


CITIES = (nyc, paris)
if __name__ == "__main__":
    for fn in (grimemap, ground, shutters, tags) + CITIES: fn()
