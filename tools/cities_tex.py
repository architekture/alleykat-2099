"""Textures for the seven world-tour cities. Imported by make_textures.py. Each city owns a run of numbers:
city k (Montreal = 0 ... Bogota = 6) has sign_24+6k.., mural_9+3k.. and street_21+8k.. (see scripts/level_*.gd)."""
import os
import numpy as np
from texlib import Tex

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
GLOW = 40
LIT = ["#ffd27a", "#ffe6b0", "#ffcf86", "#ff9a5c"]
_seed = [300]
def out(t, name): t.save(os.path.join(ROOT, "textures", name + ".png"))
def new(w, h, color, alpha=255):
    _seed[0] += 1; return Tex(w, h, color, alpha, _seed[0])

# ---------------------------------------------------------------- shared
def shop(name, wall, awn, sign, inside="#ffcf86", alt="#f0e8d8", ink="#ffd24a", board="#181418", style="awning"):
    """One 4 m ground floor. style: awning, shutters (pub-like panels), arches, open (street kitchen)"""
    t = new(128, 64, wall).noise(8)
    if style == "arches":
        for x in (4, 46, 88): t.rect(x, 26, 34, 38, "#2a2420"); t.circle(x + 17, 28, 17, "#2a2420"); t.rect(x + 3, 28, 28, 34, inside, GLOW + 40); t.circle(x + 17, 29, 14, inside, alpha=GLOW + 40); t.rect(x + 16, 16, 2, 48, "#2a2420", 255); t.rect(x, 40, 34, 1, "#2a2420", 255)
    else:
        t.rect(4, 22, 78, 36, inside, GLOW + 30)
        for x in ((4, 30, 56, 81) if style != "shutters" else range(4, 83, 13)): t.rect(x, 22, 2, 36, "#2a2622", 255)
        if style == "open": [t.circle(12 + i * 13, 27, 4, "#e8302a", alpha=GLOW + 30) for i in range(6)]; t.rect(4, 44, 78, 3, "#6a4a2a", 255)
        for i in range(9): t.rect(8 + i * 8, 45 + t.r.integers(-4, 3), 5, 13, ["#5a3a4a", "#3a4a5a", "#6a4a2a"][i % 3], 200)
        t.rect(4, 58, 78, 6, wall); t.rect(4, 58, 78, 6, "#000000", mix=.35)
        t.rect(90, 20, 22, 44, "#241c1a"); t.rect(93, 24, 16, 26, inside, GLOW + 50); t.rect(108, 42, 2, 5, "#d8c060")
        if style != "shutters":
            for x in range(0, 128, 8): t.rect(x, 12, 8, 9, awn if x // 8 % 2 else alt)
        else: t.rect(0, 12, 128, 8, awn); t.rect(0, 12, 128, 1, "#d8b04a"); t.rect(0, 19, 128, 1, "#d8b04a")
    t.rect(0, 0, 128, 11, board); t.text(sign, 64, 2, ink, alpha=GLOW, center=True); out(t, name)

def win(name, base, frame, glass, nx, ny, ww, wh, lit=.25, arch=False, shut=None, balcony=None, brick=False, band=None, sash=False, extra=None, size=64):
    """Upper floors: a grid of windows. shut = shutter colour, balcony = railing colour, band = string course per floor"""
    t = new(size, size, base).noise(6).noise(5, 4)
    if brick: t.a[np.arange(size) % 4 == 0, :, :3] *= .86
    cw, ch = size // nx, size // ny
    for j in range(ny):
        if band: t.rect(0, j * ch, size, 2, band); t.rect(0, j * ch + 2, size, 1, "#000000", mix=.3)
        for i in range(nx):
            x, y = i * cw + (cw - ww) // 2, j * ch + (ch - wh) // 2 + (1 if band else 0); on = t.r.random() < lit
            if shut: t.rect(x - 4, y, 3, wh, shut); t.rect(x + ww + 1, y, 3, wh, shut)
            t.rect(x - 1, y - 1, ww + 2, wh + 2, frame)
            if arch: t.circle(x + ww / 2, y, ww / 2 + 1, frame)
            c, a = (LIT[t.r.integers(4)], GLOW + int(t.r.integers(0, 60))) if on else (glass, 255)
            t.rect(x, y, ww, wh, c, a)
            if arch: t.circle(x + ww / 2, y, ww / 2, c, alpha=a)
            if sash: t.rect(x, y + wh // 2, ww, 1, frame, 255); t.rect(x + ww // 2, y, 1, wh, frame, 255)
            elif not on: t.line(x + 1, y + wh - 2, x + ww - 3, y + 1, "#6a86a0")
            if balcony: t.rect(x - 3, y + wh - 5, ww + 6, 1, balcony, 255); [t.rect(k, y + wh - 5, 1, 6, balcony, 255) for k in range(x - 3, x + ww + 3, 2)]; t.rect(x - 3, y + wh + 1, ww + 6, 1, "#000000", 255, .5)
    if extra: extra(t)
    out(t, name)

def signs(first, items):
    for i, (w, c) in enumerate(items):
        t = new(64, 32, "#14101c")
        for r in ((1, 1, 62, 1), (1, 30, 62, 1), (1, 1, 1, 30), (62, 1, 1, 30)): t.rect(*r, c, GLOW)
        two = w.split("/")
        if len(two) == 2: t.text(two[0], 32, 6, c, 1, GLOW, True); t.text(two[1], 32, 18, "#ffffff", 1, GLOW, True)
        else: sc = 2 if len(w) <= 5 else 1; t.text(w, 32, 16 - 4 * sc + (sc == 1), c, sc, GLOW, True)
        out(t, "sign_%d" % (first + i))

def murals(first, items):
    for i, (a, b, c1, c2, c3) in enumerate(items):
        t = new(128, 64, c1)
        if i == 0: [t.line(k, 0, k - 64, 64, c2, 9) for k in range(0, 200, 24)]; t.circle(100, 26, 18, c3); t.circle(100, 26, 13, c1); t.circle(100, 26, 7, c3)
        elif i == 1:
            for k in range(7): t.circle(104, 70, 62 - k * 9, [c2, c1, c3][k % 3])
        else:
            for k in range(9): x, y = t.r.integers(70, 124), t.r.integers(4, 60); t.circle(x, y, 9, c2); t.circle(x, y, 5, c3); t.rect(x, y + 5, 2, 30, "#2a5a3a", mix=.8)
            [t.line(k, 63, k + 20, 48, c3, 3) for k in range(-10, 130, 22)]
        t.rect(4, 12, 72, 40, "#161218"); t.text(a, 40, 17, c3, 2 if len(a) < 6 else 1, center=True); t.text(b, 40, 38, "#ffffff", center=True); t.noise(8).noise(6, 4); out(t, "mural_%d" % (first + i))

def ads(first, items):
    """Holograms on the towers and the sides of vans. Two a city: ad_4+2k and ad_5+2k"""
    for i, (a, b, c, bg) in enumerate(items):
        t = Tex(128, 64, bg, GLOW + 40).noise(5); [t.rect(0, y, 128, 1, "#000000", mix=.35) for y in range(0, 64, 4)]; t.circle(108, 40, 26, c, 23, GLOW)
        t.text(a, 64, 14, c, 2 if len(a) < 10 else 1, GLOW, True); t.text(b, 64, 40, "#ffffff", 1, GLOW, True); out(t, "ad_%d" % (first + i))

def streets(first, names, bg="#1d6b3a", ink="#f4f4ec", edge="#e8e8e0", glow=130):
    for i, w in enumerate(names):
        assert len(w) <= 10, w
        t = new(64, 16, bg, GLOW + glow); t.rect(0, 0, 64, 1, edge); t.rect(0, 15, 64, 1, edge); t.text(w, 32, 5, ink, alpha=GLOW + 60, center=True); out(t, "street_%d" % (first + i))

def bus(suffix, body, stripe, side, front, ink="#ffffff", low=None, windows=14):
    t = new(128, 32, body).noise(5); t.rect(0, 4, 128, 13, "#1c2834")
    for x in range(0, 128, windows): t.rect(x, 4, 2, 13, body)
    for x in (16, 44, 86, 100): t.rect(x, 6, 9, 9, "#ffe0a0", GLOW + 60)
    if low: t.rect(0, 18, 128, 14, low)
    t.rect(0, 19, 128, 8, stripe); t.text(side, 64, 20, ink, center=True); out(t, "bus_side_" + suffix)
    t = new(64, 64, body).noise(5); t.rect(4, 14, 56, 28, "#1c2834"); t.rect(8, 3, 48, 9, "#101010"); t.text(front, 32, 4, "#ffa020", alpha=GLOW, center=True)
    if low: t.rect(0, 46, 64, 18, low)
    t.rect(0, 45, 64, 3, stripe); t.rect(4, 51, 9, 6, "#fff4d0", GLOW); t.rect(51, 51, 9, 6, "#fff4d0", GLOW); out(t, "bus_front_" + suffix)

def blob(name, cols, sx, sy, n, big=6., spots=None):
    t = new(64, 64, cols[0], 0)
    for _ in range(n): a, d = t.r.uniform(0, 6.28), t.r.uniform(0, 21); t.circle(32 + np.cos(a) * d * sx, 32 + np.sin(a) * d * sy, t.r.uniform(2, big), cols[t.r.integers(len(cols))], alpha=255)
    t.a[..., :3] += t.r.uniform(-8, 8, (64, 64))[..., None]; out(t, name)

def neon(name, w, h, bg, rows, edge=None, noise=0):
    """rows: (text, y, colour, scale)"""
    t = new(w, h, bg)
    if noise: t.noise(noise)
    if edge: [t.rect(*r, edge, GLOW) for r in ((1, 1, w - 2, 1), (1, h - 2, w - 2, 1), (1, 1, 1, h - 2), (w - 2, 1, 1, h - 2))]
    for s, y, c, k in rows: t.text(s, w // 2, y, c, k, GLOW, True)
    out(t, name)

def common():
    t = new(64, 64, "#efece6").noise(5)                                         # carved stone, for anything with pinnacles. Tinted by the model
    for x in (0, 16, 32, 48): t.rect(x, 0, 2, 64, "#ffffff"); t.rect(x + 2, 0, 1, 64, "#a49c94"); t.rect(x + 5, 14, 8, 38, "#4a4650"); t.circle(x + 9, 14, 4, "#4a4650"); t.rect(x + 8, 10, 2, 42, "#c8c0b4"); t.rect(x + 5, 30, 8, 1, "#c8c0b4")
    for x in (21, 53): t.rect(x, 16, 3, 34, "#ffd890", GLOW + 60); t.rect(x + 3, 16, 2, 34, "#c8c0b4", 255)
    t.rect(0, 58, 64, 3, "#ffffff"); t.rect(0, 61, 64, 2, "#948c84"); [t.rect(x, 2, 4, 3, "#a49c94") for x in range(4, 64, 8)]; out(t, "gothic")
    t = new(32, 32, "#ffffff", 0)                                               # girders
    for r in ((0, 0, 32, 3), (0, 29, 32, 3), (0, 0, 3, 32), (29, 0, 3, 32)): t.rect(*r, "#ffffff", 255)
    t.line(1, 1, 29, 29, "#e0e0e0", 3, 255); t.line(29, 1, 1, 29, "#e0e0e0", 3, 255); out(t, "lattice")
    t = new(32, 32, "#ffffff", 0); t.rect(0, 0, 32, 2, "#ffffff", 255); t.rect(0, 16, 32, 2, "#ffffff", 255)
    for a, b, c, d in ((0, 0, 16, 16), (16, 16, 31, 0), (0, 31, 16, 17), (16, 17, 31, 31)): t.line(a, b, c, d, "#e4e4e4", 2, 255)
    out(t, "geodesic")
    t = new(64, 64, "#7c7674").noise(7)                                         # setts
    for y in range(0, 64, 8):
        t.rect(0, y, 64, 1, "#5a5654")
        for x in range((y // 8 % 2) * 4, 64, 8): t.rect(x, y, 1, 8, "#5a5654"); t.rect(x + 1, y + 1, 7, 7, ["#8a8482", "#74706e", "#807a78", "#6c6866"][t.r.integers(4)], mix=.6)
    t.noise(5); out(t, "cobble")
    t = new(32, 32, "#b8b2a8").noise(7); [t.rect(0, y, 32, 1, "#8e8880") for y in range(0, 32, 16)]; t.rect(8, 0, 1, 16, "#8e8880"); t.rect(24, 16, 1, 16, "#8e8880"); out(t, "ashlar")

# ---------------------------------------------------------------- Montreal
def montreal():
    win("f_triplex", "#8a4636", "#d8cbb4", "#27303a", 3, 2, 9, 19, .35, brick=True, balcony="#1c1a20")
    win("f_greystone", "#a8a49c", "#d8d4cc", "#28303c", 3, 2, 9, 19, .35, arch=True, band="#c8c4bc")
    t = new(128, 64, "#7e4032").noise(7); t.a[np.arange(64) % 4 == 0, :, :3] *= .86     # triplex ground floor: three doors and a window
    for x, c in ((8, "#2a5a4a"), (30, "#8a2a2a"), (100, "#2a3a6a")): t.rect(x - 2, 14, 18, 50, "#d8cbb4"); t.rect(x, 17, 14, 47, c); t.rect(x + 3, 21, 8, 16, "#ffd890", GLOW + 40); t.rect(x + 11, 40, 2, 3, "#d8c060")
    t.rect(56, 20, 34, 28, "#d8cbb4"); t.rect(58, 22, 30, 24, "#ffd890", GLOW + 40); t.rect(72, 22, 2, 24, "#d8cbb4", 255); t.rect(0, 0, 128, 4, "#c8baa0"); t.rect(0, 58, 128, 6, "#e8ecf4"); out(t, "s_mtl1")
    shop("s_mtl2", "#6a3a30", "#c2271f", "DEPANNEUR 24H"); shop("s_mtl3", "#3a4a5a", "#2a5a9a", "BAGELS AU FEU DE BOIS", "#ffb05a"); shop("s_mtl4", "#8a8478", "#e8641c", "ROI DE LA POUTINE", "#ffe0a0")
    shop("s_mtl5", "#2c2a30", "#4a2a5a", "CAFE CROCHE", "#ffdca0"); shop("s_mtl6", "#7a4030", "#1c5a3c", "SMOKED MEAT")
    signs(24, [("POUTINE", "#ffb03a"), ("BAGEL", "#ffe83a"), ("BIERE/FROIDE", "#38e8ff"), ("METRO", "#48b0ff"), ("DISCO/ROUGE", "#ff3a5a"), ("OUVERT", "#a8ff48")])
    murals(9, [("LEO", "HALLELUJAH", "#28406a", "#c2483a", "#f0d8a0"), ("TABAR", "NAK", "#5a2a7a", "#38b8c8", "#ffe06a"), ("PLATEAU", "MON AMOUR", "#c85a3a", "#f4a0b0", "#f8f0d8")])
    streets(21, ["LA COMMUNE", "ST-DENIS", "NOTRE-DAME", "UNIVERSITY", "STE-CATH", "ST-LAURENT", "MONT-ROYAL", "OLMSTED"], "#e8ecf4", "#1a2a5a", "#c2271f", 160)
    bus("mtl", "#e8ecf0", "#1a86d0", "99 DE LA MONTAGNE", "11 MONT")
    t = new(64, 64, "#dfe6f2").noise(5).noise(5, 6); t.scratches(8, ["#c0cce0", "#f6faff"], 10); out(t, "snow")
    t = new(64, 64, "#7a7c88").noise(12).noise(9, 5); [t.rect(t.r.integers(0, 56), t.r.integers(0, 60), t.r.integers(5, 18), t.r.integers(2, 6), "#dfe6f2") for _ in range(16)]; out(t, "snowrock")
    t = new(64, 64, "#9a98a4").noise(7); [t.rect(*r, "#74727e") for r in ((0, 0, 64, 1), (0, 32, 64, 1), (0, 0, 1, 64), (32, 0, 1, 64))]     # shovelled, more or less
    [t.circle(t.r.integers(0, 64), t.r.integers(0, 64), t.r.integers(2, 7), "#dce4f0") for _ in range(9)]; out(t, "pave_snow")
    t = new(64, 64, "#4a4048", 0)                                               # bare branches, snow on top
    def branch(x, y, a, l, w):
        x1, y1 = x + np.cos(a) * l, y - np.sin(a) * l; t.line(x, y, x1, y1, "#4a4048", w, 255); t.line(x, y - 1, x1, y1 - 1, "#e8eef8", 1, 255)
        if l > 4: [branch(x1, y1, a + d + t.r.uniform(-.2, .2), l * .72, max(1, w - 1)) for d in (-.5, .45)]
    for a in (.7, 1.2, 1.7, 2.4): branch(32, 62, a, 17, 3)
    out(t, "bare")
    t = new(64, 64, "#1c3a30", 0)
    for y in range(4, 62):
        w = (y % 14) * .55 + y * .36; t.rect(32 - w, y, 2 * w, 1, ["#1c3a30", "#24483a"][y % 2], 255)
        if y % 14 < 5: t.rect(32 - w + 1, y, 2 * w - 2 - t.r.integers(0, 4), 1, "#e4ecf6", 255)
    out(t, "fir")
    neon("farine", 128, 64, "#141018", [("FARINE", 5, "#ff3a2a", 3), ("FIVE FLATS", 36, "#ff3a2a", 2)])
    t = new(64, 128, "#c4beb2").noise(6)                                        # basilica front: three arches under a gallery
    for x in (3, 23, 43): t.rect(x, 56, 18, 72, "#3a3640"); t.circle(x + 9, 57, 9, "#3a3640"); t.rect(x + 3, 80, 12, 48, "#ffb868", GLOW + 40); t.rect(x + 8, 80, 2, 48, "#3a3640", 255)
    t.rect(0, 0, 64, 4, "#e0dacc"); t.rect(0, 40, 64, 4, "#e0dacc")
    for x in range(4, 62, 10): t.rect(x, 14, 6, 24, "#4a4650"); t.circle(x + 3, 14, 3, "#4a4650")
    out(t, "basilica")
    neon("milk", 64, 32, "#f0f0ea", [], None, 4)

# ---------------------------------------------------------------- Seattle
def seattle():
    win("f_seabrick", "#7a3e30", "#c8b494", "#28323c", 3, 2, 11, 20, .4, brick=True, arch=True, band="#a88a6a")
    win("f_condo", "#5a626a", "#8a929a", "#30465a", 4, 4, 12, 9, .45, band="#a06a3a")
    win("f_craft", "#6a8a80", "#f0ece0", "#2a343c", 2, 2, 14, 13, .4, sash=True, extra=lambda t: [t.rect(0, y, 64, 1, "#000000", mix=.16) for y in range(0, 64, 4)])
    shop("s_sea1", "#3a3230", "#1c5a3c", "COFFEE BEFORE COFFEE", "#ffdca0"); shop("s_sea2", "#2a3a48", "#2a7a9a", "FLYING FISH CO", "#c8f0ff"); shop("s_sea3", "#5a3a2c", "#8a6a2a", "GRUNGE + FLANNEL", "#ffcf86")
    shop("s_sea4", "#4a2c30", "#c2271f", "TERIYAKI", "#ffe0a0"); shop("s_sea5", "#3c4a44", "#e8a03a", "CHOWDER HOUSE", "#ffe6b0"); shop("s_sea6", "#2c2c38", "#6a3a8a", "RECORDS + REGRETS", "#ffb0e0")
    signs(30, [("COFFEE", "#a8ff48"), ("FISH", "#38e8ff"), ("GRUNGE", "#ff7a2a"), ("OPEN/LATE", "#ff5ac8"), ("PHO", "#ffe83a"), ("VINYL", "#c86aff")])
    murals(12, [("RAIN", "OR SHINE", "#2a4a5a", "#3a7a7a", "#c8e8e0"), ("SALMON", "RUN", "#1a3a4a", "#e8604a", "#f4b8a0"), ("LOUD", "AND SAD", "#3a4a34", "#c8a03a", "#f0e0b0")])
    streets(29, ["KING ST", "1ST AVE", "MADISON", "ALASKAN WY", "PIKE ST", "BROADWAY", "PINE ST", "5TH AVE"])
    streets(77, ["MERCER ST"])
    bus("sea", "#e8e4d0", "#1c6a5a", "RAPID-ISH RIDE", "44 WET", low="#2a8a78")
    neon("pikemarket", 128, 32, "#17141c", [("PUBLIC MARKET", 4, "#ff3a2a", 1), ("CENTER", 15, "#ff3a2a", 2)])
    neon("pikeside", 128, 32, "#2a5a48", [("FARMERS MARKET", 4, "#ff5a3a", 1), ("FISH  FLOWERS  FRUIT", 18, "#ffe6b0", 1)])
    t = new(64, 64, "#1a2c28", 0)
    for y in range(3, 63): w = (y % 12) * .6 + y * .36; t.rect(32 - w, y, 2 * w, 1, ["#1e4034", "#285040", "#18342c"][y % 3], 255)
    out(t, "fir_wet")
    t = new(128, 32, "#f0f0ea").noise(4); t.rect(0, 5, 128, 12, "#20303c"); [t.rect(x, 5, 3, 12, "#f0f0ea") for x in range(0, 128, 16)]; [t.rect(x, 7, 9, 8, "#ffe0a0", GLOW + 60) for x in range(5, 128, 32)]; t.rect(0, 19, 128, 6, "#c2271f"); out(t, "mono")
    t = new(128, 64, "#eef0ea").noise(4)                                        # ferry
    for y in (8, 24): t.rect(0, y, 128, 8, "#24343c"); [t.rect(x, y + 1, 5, 6, "#ffe0a0", GLOW + 60) for x in range(4, 128, 12)]
    t.rect(0, 40, 128, 14, "#1c5a48"); [t.rect(x, 42, 14, 12, "#141c20") for x in range(8, 128, 24)]; out(t, "ferryside")

# ---------------------------------------------------------------- Tokyo
KANA = {"RA": ".#####. ....... ####### ......# .....#. ....#.. ..##...", "-": "....... ....... ....... ####### ....... ....... .......", "ME": "......# .....#. .#..#.. ..##... ..###.. .#...#. #......", "N": "##..... ..#...# ......# .....#. ....#.. ..##... ##.....",
        "KA": "..#.... ..#.... ####### ..#...# ..#...# .#....# #...##.", "O": "....#.. ####### ....#.. ...##.. ..#.#.. ##..#.. ...##..", "KE": ".#..... .#..... .###### #...#.. ....#.. ...#... .##....", "SU": "######. .....#. .....#. ....#.. ...##.. ..#..#. ##....#",
        "SHI": "##..... ......# ##....# .....#. ....#.. ..##... ##.....", "TO": "..#.... ..#.... ..##... ..#.##. ..#.... ..#.... ..#....", "TA": "..#.... ..##### .#....# #.###.# ....##. ...#... .##....", "KU": "..#.... ..##### .#....# #.....# .....#. ....#.. .###...",
        "SA": ".#...#. .#...#. ####### .#...#. .....#. ....#.. ..##...", "KI": "...#... ####### ...#... ...#... ####### ...#... ...#...", "YO": "####### ......# ......# .###### ......# ......# #######", "RO": "####### #.....# #.....# #.....# #.....# #.....# #######",
        "HI": "#...... #...... #...##. ####... #...... #...... .######", "yo": "....... ....... ####### ......# .###### ......# #######", "BI": "#...#.# #...... #...##. ####... #...... #...... .######", "RU": ".#.#... .#.#... .#.#... .#.#..# .#.#.#. #..##.. #..#..."}
def kana(t, word, x, y, color, scale=1, down=False, alpha=GLOW):
    for k in word.split():
        m = np.array([[c == "#" for c in r] for r in KANA[k].split()], bool).repeat(scale, 0).repeat(scale, 1)
        if down and k == "-": m = m.T
        t.mask(m, x, y, color, alpha)
        if down: y += 8 * scale
        else: x += 8 * scale

def tokyo():
    C = ["#ff3a5a", "#38e8ff", "#ffe83a", "#ff5ac8", "#a8ff48", "#ffffff", "#ff8a2a"]
    W = ["KA RA O KE", "RA - ME N", "SU SHI", "SA KE", "TA KU SHI -", "HI - RO -"]
    for n, base in ((1, "#4a4c58"), (2, "#5c4c50"), (3, "#3c4a54")):               # narrow buildings with a different bar on every floor
        t = new(64, 64, base).noise(6)
        for y in (0, 32):
            t.rect(0, y, 64, 3, "#24222c"); t.rect(4, y + 7, 40, 20, "#1c2430"); [t.rect(x, y + 8, 11, 18, LIT[t.r.integers(4)] if t.r.random() < .6 else "#2a4050", GLOW + 30 if t.r.random() < .7 else 255) for x in (5, 18, 31)]
            c = C[t.r.integers(7)]; t.rect(48, y + 3, 14, 28, "#17121c"); t.rect(48, y + 3, 14, 1, c, GLOW); t.rect(48, y + 30, 14, 1, c, GLOW); w = W[(n + y // 32) % 6].split()[:3]; kana(t, " ".join(w), 51, y + 5, c, 1, True)
        out(t, "f_tokyo%d" % n)
    win("f_panel", "#b8b4b0", "#8a8688", "#2c3c4a", 4, 4, 11, 8, .5, band="#a09c9c")
    def kshop(name, wall, sign, c, inside, style="open"): shop(name, wall, c, sign, inside, "#f4f0ec", c, "#14101c", style)
    kshop("s_tyo1", "#2a2028", "RAMEN  YOKOCHO", "#ff5a3a", "#ffcf86"); kshop("s_tyo2", "#e8ecf0", "KONBINI 24H", "#3ae0a0", "#f0ffff", "awning"); kshop("s_tyo3", "#1c1a2c", "GAME CENTER", "#ff5ac8", "#a8c8ff", "shutters")
    kshop("s_tyo4", "#3a2a20", "YAKITORI", "#ffb03a", "#ffb868"); kshop("s_tyo5", "#242838", "PACHINKO  LUCKY 7", "#ffe83a", "#ffa0e0", "shutters"); kshop("s_tyo6", "#4a4440", "KISSATEN COFFEE", "#ffe0b0", "#ffd890", "arches")
    for i, (w, c) in enumerate((("RA - ME N", "#ff5a3a"), ("SU SHI", "#38e8ff"), ("KA RA O KE", "#ff5ac8"), ("SA KE", "#ffe83a"), ("BI - RU", "#a8ff48"), ("TO - KI yo -", "#ffffff"))):
        t = new(64, 32, "#14101c"); [t.rect(*r, c, GLOW) for r in ((1, 1, 62, 1), (1, 30, 62, 1), (1, 1, 1, 30), (62, 1, 1, 30))]
        k = len(w.split()); sc = 2 if k < 4 else 1; kana(t, w, 32 - k * 4 * sc, 16 - 4 * sc, c, sc); out(t, "sign_%d" % (36 + i))
    murals(15, [("NEO", "SHIBUYA", "#2a1a4a", "#ff3a7a", "#38e8ff"), ("KAWAII", "OR DIE", "#f0a0c8", "#ffffff", "#5ac8e8"), ("KAIJU", "PARKING ONLY", "#1a3a3a", "#e8502a", "#a8ff48")])
    streets(37, ["MEIJI-DORI", "OMOTESANDO", "GAIEN-DORI", "YASUKUNI", "CHUO-DORI", "EITAI-DORI", "ASAKUSA", "ROPPONGI"], "#1a4aa0", "#ffffff", "#ffffff", 120)
    streets(78, ["SAKURADORI", "SHIBA PARK"], "#1a4aa0", "#ffffff", "#ffffff", 120)
    bus("tyo", "#e8ecea", "#3a9a5a", "TOKYO METRO-ISH", "SHIBUYA")
    t = new(128, 128, "#3b3a42").noise(9).noise(5, 4)                           # the scramble: stripes round the edge and corner to corner
    for k in range(4, 124, 8):
        t.rect(k, 2, 4, 15, "#d0cec6", mix=.85); t.rect(k, 111, 4, 15, "#d0cec6", mix=.85); t.rect(2, k, 15, 4, "#d0cec6", mix=.85); t.rect(111, k, 15, 4, "#d0cec6", mix=.85)
    for k in range(24, 104, 8): t.line(k - 6, k + 6, k + 6, k - 6, "#d0cec6", 3); t.line(127 - k - 6, k - 6, 127 - k + 6, k + 6, "#d0cec6", 3)
    out(t, "scramble")
    for i, (bg, c) in enumerate((("#1a3aa8", "#38e8ff"), ("#a81a5a", "#ffe83a"), ("#0c4a3a", "#a8ff48"))):      # screens the size of a building
        t = new(64, 96, bg, GLOW + 20).noise(8); [t.rect(0, y, 64, 1, "#000000", mix=.3) for y in range(0, 96, 3)]
        if i == 0: t.circle(32, 40, 20, "#ffd8c0"); t.rect(12, 18, 40, 14, "#ff5ac8"); t.circle(24, 42, 4, "#1a1030"); t.circle(40, 42, 4, "#1a1030"); t.rect(28, 52, 8, 2, "#c2271f")      # pop star
        elif i == 1: [t.circle(32, 40, 26 - k * 5, [c, "#ff5a8a", "#ffffff"][k % 3]) for k in range(5)]
        else: t.line(8, 60, 22, 30, c, 4); t.line(22, 30, 34, 48, c, 4); t.line(34, 48, 56, 14, c, 4)
        t.rect(0, 70, 64, 26, "#0c0a14"); kana(t, ["SU SHI", "SA KE", "RA - ME N"][i], [16, 16, 0][i] + 1, 75, c, 2); out(t, "screen_%d" % i)
    for i, (w, c) in enumerate((("KA RA O KE", "#ff5ac8"), ("RA - ME N", "#ffe83a"), ("SA KE BA", "#38e8ff"), ("SU SHI TA RO", "#ff5a3a"))):      # signs that hang off the buildings
        w = w.replace(" BA", ""); n = len(w.split()); t = new(16, 16 * n + 4, "#17121c"); [t.rect(*r, c, GLOW) for r in ((0, 0, 16, 1), (0, 16 * n + 3, 16, 1), (0, 0, 1, 16 * n + 4), (15, 0, 1, 16 * n + 4))]
        kana(t, w, 1, 3, "#ffffff" if i % 2 else c, 2, True); out(t, "vneon_%d" % i)
    t = new(32, 64, "#c2271f", GLOW + 120).noise(6); [t.rect(0, y, 32, 1, "#8a1a14") for y in range(0, 64, 5)]; t.rect(0, 0, 32, 5, "#1a1418", 255); t.rect(0, 59, 32, 5, "#1a1418", 255); [t.rect(*r, "#1a1418", 200) for r in ((8, 14, 16, 3), (15, 10, 3, 22), (8, 24, 16, 3), (8, 36, 3, 16), (21, 36, 3, 16), (8, 36, 16, 3), (8, 44, 16, 2))]; out(t, "chochin")
    blob("sakura", ["#f4b8cc", "#f8d0dc", "#e89ab4", "#ffe4ec"], 1.3, .95, 95, 5.5)
    t = new(128, 32, "#c8ccd0").noise(4); t.rect(0, 5, 128, 12, "#1c2834"); [t.rect(x, 5, 4, 12, "#c8ccd0") for x in range(0, 128, 16)]; [t.rect(x, 7, 9, 8, "#ffe8b0", GLOW + 50) for x in range(5, 128, 16)]; t.rect(0, 19, 128, 5, "#7ac040"); out(t, "traingreen")
    t = new(32, 64, "#e8ecf0").noise(3); t.rect(3, 4, 26, 34, "#c8f0ff", GLOW + 20)
    for y in range(6, 34, 9): [t.rect(x, y, 4, 7, C[t.r.integers(7)], GLOW + 60) for x in range(5, 27, 6)]
    t.rect(6, 48, 20, 8, "#2a3038"); t.rect(0, 0, 32, 3, "#c2271f"); out(t, "vending")
    t = new(64, 64, "#c23a24").noise(5); [t.rect(x, 0, 3, 64, "#8a2418") for x in range(0, 64, 16)]; t.rect(0, 20, 64, 26, "#e8dcc4"); [t.rect(x, 20, 1, 26, "#5a3a2a") for x in range(3, 64, 5)]; t.rect(0, 20, 64, 2, "#5a3a2a"); t.rect(0, 44, 64, 2, "#5a3a2a"); [t.rect(x, 24, 14, 16, "#ffd890", GLOW + 60) for x in (3, 35)]; out(t, "templewall")
    t = new(64, 64, "#3a4650").noise(7); [t.rect(0, y, 64, 2, "#22303a") for y in range(0, 64, 8)]; [t.rect(x, 0, 2, 64, "#566874") for x in range(0, 64, 8)]; out(t, "kawara")

# ---------------------------------------------------------------- Barcelona
def barcelona():
    win("f_eixample", "#d8b48c", "#f0dcc0", "#3a3a44", 3, 2, 9, 22, .3, balcony="#2a2420", band="#ecd4b4", shut="#8a6a4a")
    win("f_moderna", "#c89878", "#f4e4cc", "#34404a", 3, 2, 10, 19, .35, arch=True, balcony="#3a2a24", band="#e8c8a0", extra=lambda t: [t.rect(x, y, 3, 3, c) for x, y, c in zip(range(2, 64, 7), [29, 61] * 5, ["#3a8a8a", "#c8583a", "#e8b83a"] * 4)])
    win("f_gotic", "#a08a70", "#c4ae90", "#2a2c34", 3, 2, 8, 17, .3, balcony="#241e1c", shut="#4a5a4a")
    shop("s_bcn1", "#b08a68", "#c2271f", "TAPAS + VERMUT", "#ffd890"); shop("s_bcn2", "#8a6a50", "#e8a03a", "CHURROS XOCOLATA", "#ffe0a8"); shop("s_bcn3", "#c8a888", "#2a7a8a", "GRANJA DEL BARRI", "#ffe6b8", style="arches")
    shop("s_bcn4", "#6a4a3c", "#8a2a3a", "BODEGA 1899", "#ffb868", style="shutters"); shop("s_bcn5", "#d0b898", "#3a6a4a", "FORN DE PA", "#ffe0a0"); shop("s_bcn6", "#5a5460", "#e85a3a", "BICIS FIXES", "#c8f0e0")
    signs(42, [("TAPAS", "#ffb03a"), ("GELAT", "#ff8ac8"), ("FARMACIA", "#48ff8a"), ("VERMUT", "#ff4a3a"), ("CAVA/BAR", "#ffe83a"), ("PLATJA", "#38e8ff")])
    murals(18, [("GRACIA", "RESISTEIX", "#c8482a", "#f4c03a", "#2a5a8a"), ("SOL", "I SALITRE", "#2a7a9a", "#f48a3a", "#ffe08a"), ("NO SURT", "EL TREN", "#8a2a5a", "#f4c8a0", "#48c8b8")])
    streets(45, ["PG MARITIM", "LA RAMBLA", "GRAN VIA", "PG GRACIA", "DIAGONAL", "ST JOAN", "PRINCESA", "MARINA"], "#efe8dc", "#2a2a34", "#8a8278", 170)
    streets(80, ["MALLORCA"], "#efe8dc", "#2a2a34", "#8a8278", 170)
    bus("bcn", "#d8dce0", "#c2271f", "TRANSPORT DE BARNA", "V15 MAR", low="#c2271f")
    t = new(64, 64, "#a89c94").noise(6)                                         # the flower paving slab
    for x in range(0, 64, 16):
        for y in range(0, 64, 16): t.rect(x, y, 16, 1, "#847a74"); t.rect(x, y, 1, 16, "#847a74"); [t.circle(x + 8 + dx, y + 8 + dy, 2.4, "#8e847c") for dx, dy in ((-3, -3), (3, -3), (-3, 3), (3, 3))]; t.circle(x + 8, y + 8, 1.4, "#b8aca4")
    out(t, "panot")
    t = new(64, 64, "#cfa884").noise(5)                                         # La Rambla's waves
    yy, xx = np.mgrid[0:64, 0:64]; m = (yy + np.round(5 * np.sin(xx / 64 * 6.283 * 2))) % 16 < 6; t.a[m, :3] = [126, 104, 100]; t.noise(7); out(t, "ramblapave")
    t = new(64, 128, "#6a9aa8").noise(8)                                        # house of bones
    for _ in range(170): t.circle(t.r.integers(0, 64), t.r.integers(0, 96), t.r.uniform(1, 2.4), ["#3a7a9a", "#8ac0b0", "#c8a0b8", "#e8c86a", "#c87a5a"][t.r.integers(5)])
    for y in (14, 38, 62):
        for x in (8, 38): t.rect(x, y, 18, 14, "#f0e4c8"); t.rect(x + 2, y + 2, 14, 11, "#ffd890" if (x + y) % 4 else "#2a3444", GLOW + 40 if (x + y) % 4 else 255); t.circle(x + 9, y + 15, 9, "#f0e4c8"); t.circle(x + 5, y + 14, 2, "#2a2a30"); t.circle(x + 13, y + 14, 2, "#2a2a30"); t.rect(x, y + 6, 18, 3, "#f0e4c8", 255) if y == 14 else None
    t.rect(0, 88, 64, 40, "#e8d8b8"); [t.circle(x, 100, 9, "#ffd890", alpha=GLOW + 40) for x in (11, 32, 53)]; [t.rect(x, 108, 14, 20, "#3a3030") for x in (4, 25, 46)]; [t.rect(x, 86, 4, 42, "#f6ead0", 255) for x in (0, 20, 41, 60)]; out(t, "batllo")
    t = new(64, 32, "#d8c8ac").noise(6)                                         # the quarry: one wavy storey
    m = (np.mgrid[0:32, 0:64][0] + np.round(2 * np.sin(np.mgrid[0:32, 0:64][1] / 64 * 6.283 * 2))) % 32 < 4; t.a[m, :3] = [160, 144, 120]
    for x in (4, 24, 44): t.rect(x, 10, 14, 16, "#2c3038"); t.circle(x + 7, 11, 7, "#2c3038"); t.rect(x + 8, 11, 5, 14, "#ffd890", GLOW + 60); [t.line(k, 27, k + 3, 20, "#1c1a1c", 1, 255) for k in range(x - 2, x + 14, 2)]
    out(t, "pedrera")
    t = new(64, 64, "#c0a078").noise(7)                                         # Sagrada Familia: honeycomb of slits
    for y in range(0, 64, 8): [t.rect(x + (y // 8 % 2) * 4, y + 1, 3, 6, "#5a4634") for x in range(0, 64, 8)]
    for _ in range(10): t.rect(8 * t.r.integers(0, 8), 16 * t.r.integers(0, 4) + 1, 3, 6, "#ffcf86", GLOW + 40)
    out(t, "sagrada")
    t = new(64, 64, "#b89468").noise(9).noise(9, 4)                             # nativity front
    for x, w in ((4, 14), (22, 20), (46, 14)): t.rect(x, 26, w, 38, "#3a2a20"); t.circle(x + w / 2, 27, w / 2, "#3a2a20"); t.rect(x + 3, 34, w - 6, 30, "#ffb868", GLOW + 40); t.circle(x + w / 2, 20, w / 2 + 1, "#d8b888", w / 2 - 2)
    [t.circle(t.r.integers(0, 64), t.r.integers(0, 24), 2, ["#d8b888", "#8a6a48"][k % 2]) for k in range(40)]; out(t, "nativity")
    t = new(64, 64, "#4a2a5a", GLOW + 120)                                      # Torre Glories pixels
    for x in range(0, 64, 4): [t.rect(x, y, 3, 3, ["#c2274a", "#2a5ac8", "#e8508a", "#3a2a7a", "#48a0e8"][t.r.integers(5)], GLOW + int(t.r.integers(0, 120))) for y in range(0, 64, 4)]
    out(t, "glories")
    t = new(64, 64, "#b8603c").noise(6); t.a[np.arange(64) % 4 == 0, :, :3] *= .86; [t.rect(x, 0, 6, 64, "#d08a5a") for x in (0, 29, 58)]; t.rect(0, 28, 64, 5, "#e8d8b0"); [t.circle(x, 30, 2, "#3a7a9a") for x in range(4, 64, 8)]; out(t, "arctriomf")
    neon("boqueria", 128, 32, "#2a3a4a", [("MERCAT", 3, "#ffe08a", 1), ("BOQUERIA", 13, "#ff8a4a", 2)])
    t = new(64, 64, "#e0c08c").noise(9).noise(5, 4); t.scratches(14, ["#c8a470", "#f0d8a8"], 5); out(t, "beach")

# ---------------------------------------------------------------- London
def london():
    win("f_georgian", "#8a6a50", "#f0ece4", "#28303a", 3, 2, 9, 19, .35, brick=True, sash=True)
    win("f_portland", "#ccc6ba", "#e8e4da", "#2c343e", 3, 2, 10, 20, .35, band="#e4dfd4", sash=True)
    win("f_council", "#9a8f84", "#e4e0d8", "#34424e", 2, 4, 20, 8, .5, band="#78706a")
    win("f_redbrick", "#a04434", "#f0e8dc", "#2a3038", 3, 2, 10, 18, .4, brick=True, band="#e8dcc8", arch=True)
    shop("s_ldn1", "#1c2a24", "#1c4a34", "THE FLAT TYRE", "#ffb868", style="shutters"); shop("s_ldn2", "#2a2c3c", "#c2271f", "CHICKEN SHOP", "#fff0c0"); shop("s_ldn3", "#3a1c20", "#7a1c24", "THE KING'S CRANK", "#ffb868", style="shutters")
    shop("s_ldn4", "#d8d0c0", "#2a4a8a", "PROPER CHIPPY", "#e8f4ff"); shop("s_ldn5", "#8a7a6a", "#3a3a40", "TEA + SYMPATHY", "#ffe6b0"); shop("s_ldn6", "#20242c", "#e8a03a", "KEBAB PALACE", "#ffd890")
    signs(48, [("PUB", "#ffb03a"), ("CHIPS", "#38e8ff"), ("KEBAB", "#ff4a3a"), ("MIND/THE GAP", "#48b0ff"), ("CURRY/HOUSE", "#ffe83a"), ("OFF/LICENCE", "#a8ff48")])
    murals(21, [("KEEP", "PEDALLING", "#8a1c24", "#c2473a", "#f4ecd8"), ("GRIME", "TIME", "#2c2c34", "#5a5a68", "#a8ff48"), ("RATS", "RULE THE CITY", "#4a4a52", "#c8c4bc", "#e83a5a")])
    streets(53, ["WHITEHALL", "OXFORD ST", "KINGSWAY", "FLEET ST", "BISHOPSGTE", "ALDGATE", "TOWER BDG", "SOUTHWARK"], "#f0eee6", "#17171c", "#c2271f", 170)
    t = new(128, 48, "#c21c20").noise(5)
    for y in (4, 25): t.rect(0, y, 128, 11, "#1c2430"); [t.rect(x, y, 2, 11, "#c21c20") for x in range(0, 128, 16)]; [t.rect(x, y + 2, 11, 8, "#ffe0a0", GLOW + 60) for x in range(4, 128, 32)]
    t.rect(24, 16, 80, 9, "#f0e8d0"); t.text("GIN O'CLOCK", 64, 17, "#1c3a6a", center=True); t.rect(0, 38, 128, 1, "#e8dcc0"); out(t, "bus_side_ldn")
    t = new(64, 96, "#c21c20").noise(5); t.rect(5, 8, 54, 22, "#1c2430"); t.rect(5, 44, 54, 26, "#1c2430"); t.rect(6, 32, 52, 10, "#101010"); t.text("38 AGAIN", 32, 34, "#ffd020", alpha=GLOW, center=True); t.rect(5, 78, 9, 6, "#fff4d0", GLOW); t.rect(50, 78, 9, 6, "#fff4d0", GLOW); t.rect(20, 76, 24, 8, "#1c1c20"); out(t, "bus_front_ldn")
    t = new(32, 64, "#c21c20").noise(4); t.rect(3, 10, 26, 46, "#ffe6b0", GLOW + 60); [t.rect(x, 10, 2, 46, "#c21c20", 255) for x in (3, 11, 19, 27)]; [t.rect(3, y, 26, 2, "#c21c20", 255) for y in range(10, 58, 8)]; t.rect(3, 2, 26, 6, "#f0ece0", GLOW + 60); t.rect(6, 4, 20, 2, "#17171c", 255); out(t, "phonebox")
    t = new(64, 64, "#2c4a50").noise(4)                                         # Gherkin diamonds
    for k in range(-64, 128, 16): t.line(k, 0, k + 64, 64, "#a8c0c4", 2); t.line(k, 64, k + 64, 0, "#a8c0c4", 2)
    for x, y in ((8, 16), (40, 48), (24, 32)): t.rect(x - 3, y - 3, 6, 6, "#ffd890", GLOW + 40)
    out(t, "diamond")
    t = new(64, 64, "#7a98a8").noise(5); [t.rect(0, y, 64, 1, "#5a7484") for y in range(0, 64, 4)]; [t.rect(t.r.integers(0, 54), 4 * t.r.integers(0, 16) + 1, t.r.integers(4, 12), 3, "#ffe0a8", GLOW + 60) for _ in range(9)]; [t.rect(x, 0, 1, 64, "#c0d4dc") for x in (0, 21, 42)]; out(t, "shardglass")
    t = new(64, 64, "#cfc8ba").noise(5)                                         # colonnade
    for x in range(0, 64, 16): t.rect(x + 5, 8, 11, 48, "#6a6458"); t.rect(x + 8, 18, 5, 22, "#ffd890", GLOW + 80); t.rect(x, 8, 5, 48, "#e8e2d6"); t.rect(x + 4, 8, 1, 48, "#a09888")
    t.rect(0, 0, 64, 6, "#e4ded2"); t.rect(0, 57, 64, 7, "#b4ac9c"); out(t, "colonnade")

# ---------------------------------------------------------------- Milan
def milan():
    win("f_milano", "#d8a45c", "#f0dcb4", "#34363e", 3, 2, 8, 19, .3, shut="#4a5a3e", band="#ecc88c")
    win("f_palazzo", "#c8b8a0", "#e8dcc8", "#2c3038", 3, 2, 10, 19, .35, arch=True, balcony="#2a2622", band="#e4d8c4")
    win("f_ringhiera", "#c87a4a", "#e8c8a0", "#34363e", 3, 2, 8, 20, .35, extra=lambda t: [(t.rect(0, y + 20, 64, 1, "#2a2420", 255), [t.rect(x, y + 20, 1, 8, "#2a2420", 255) for x in range(0, 64, 3)], t.rect(0, y + 28, 64, 2, "#8a6a50", 255)) for y in (0, 32)])
    shop("s_mil1", "#b88a58", "#c2471f", "APERITIVO", "#ffb868", style="arches"); shop("s_mil2", "#d8c4a0", "#3a7a5a", "GELATERIA", "#fff0f4"); shop("s_mil3", "#2a2a30", "#17171c", "MODA  MODA  MODA", "#f4f0ff", alt="#2a2a30", ink="#ffffff", style="shutters")
    shop("s_mil4", "#a86a48", "#2a4a3a", "ESPRESSO AL BANCO", "#ffe0a0"); shop("s_mil5", "#c8a878", "#8a2a2a", "PANZEROTTI", "#ffd890"); shop("s_mil6", "#6a5a50", "#c8a03a", "BICI + BALERA", "#d8f0c0")
    signs(54, [("SPRITZ", "#ff7a2a"), ("BAR", "#38e8ff"), ("PIZZA", "#ff4a3a"), ("TABACCHI", "#48b0ff"), ("MODA", "#ff5ac8"), ("GELATO", "#a8ffd8")])
    murals(24, [("CIAO", "BELLA CIAO", "#8a2430", "#c8503a", "#f4e4c0"), ("TUTTO", "ESAURITO", "#2a4a6a", "#e8b83a", "#f8e8c8"), ("NAVIGLI", "FOR EVER", "#2a6a5a", "#e87a4a", "#f4d88a")])
    streets(61, ["GIOIA", "MANZONI", "MOSCOVA", "GALLERIA", "DUOMO", "VIA DANTE", "SEMPIONE", "NAVIGLIO"], "#f0ece2", "#26262c", "#26262c", 170)
    t = new(128, 64, "#3b3a42").noise(9).noise(5, 4)                            # tram lines
    for x in (62, 65): t.rect(x, 0, 2, 64, "#c8c4ba", mix=.7)
    for x in (3, 123): t.rect(x, 0, 2, 64, "#a09e98", mix=.7)
    for x in (12, 24, 101, 113): t.rect(x, 0, 2, 64, "#8e949c"); t.rect(x + 2, 0, 1, 64, "#1c1c20")
    out(t, "road_tram")
    t = new(128, 32, "#e8b83a").noise(4); t.rect(0, 5, 128, 12, "#2a2420"); [t.rect(x, 5, 3, 12, "#f0e0b0") for x in range(0, 128, 13)]; [t.rect(x, 7, 8, 8, "#ffe6b0", GLOW + 50) for x in range(4, 128, 26)]; t.rect(0, 0, 128, 4, "#f0e0b0"); t.rect(0, 19, 128, 1, "#8a5a20"); t.text("ATM...FORSE", 64, 22, "#6a3a18", center=True); out(t, "bus_side_mil")
    t = new(64, 64, "#e8b83a").noise(4); t.rect(4, 14, 56, 26, "#2a2420"); t.rect(20, 14, 3, 26, "#e8b83a"); t.rect(41, 14, 3, 26, "#e8b83a"); t.rect(14, 2, 36, 10, "#101010"); t.text("1 TRAM", 32, 4, "#ffd890", alpha=GLOW, center=True); t.circle(32, 50, 6, "#fff4d0", alpha=GLOW); t.rect(0, 60, 64, 4, "#3a2a1c"); out(t, "bus_front_mil")
    t = new(128, 128, "#ece4dc").noise(5)                                       # Duomo front
    for k, (x, w, top) in enumerate(((2, 18, 66), (26, 18, 46), (50, 28, 24), (84, 18, 46), (108, 18, 66))):
        t.rect(x, top, w, 128 - top, "#d4c8c0"); t.rect(x + w // 2 - 4, 96, 8, 32, "#5a3a2a"); t.circle(x + w / 2, 96, 4, "#5a3a2a"); t.rect(x + w // 2 - 4, top + 12, 8, 26, "#ffd890", GLOW + 50); t.circle(x + w / 2, top + 12, 4, "#ffd890", alpha=GLOW + 50); t.rect(x + w // 2, top + 9, 1, 29, "#d4c8c0", 255)
    t.rect(56, 88, 16, 40, "#5a3a2a"); t.circle(64, 88, 8, "#5a3a2a")
    for x in (0, 21, 45, 80, 103, 124): t.rect(x, 0, 4, 128, "#ffffff"); t.rect(x + 4, 0, 1, 128, "#a89c98"); [t.rect(x, y, 4, 2, "#b8aca8") for y in range(6, 128, 14)]
    out(t, "duomo")
    t = new(64, 64, "#8a8e94").noise(5)                                         # Bosco Verticale
    for y in (0, 21, 42): t.rect(0, y, 64, 15, "#2c343c"); [t.rect(x, y + 2, 9, 12, "#ffd890", GLOW + 60) for x in t.r.integers(0, 54, 2)]; t.rect(0, y + 15, 64, 5, "#e4e4e0")
    for _ in range(46): x, y = t.r.integers(0, 64), t.r.integers(0, 3) * 21 + t.r.integers(5, 17); t.circle(x, y, t.r.uniform(1.5, 4.5), ["#3a5a30", "#4c6e38", "#2c4828", "#8a7a34", "#a8602c"][t.r.integers(5)], alpha=255)
    out(t, "bosco")
    t = new(64, 64, "#a8583c").noise(7); t.a[np.arange(64) % 4 == 0, :, :3] *= .85; [t.rect(x, 14, 6, 16, "#2a2420") for x in (13, 45)]; [t.circle(x + 3, 14, 3, "#2a2420") for x in (13, 45)]; out(t, "castello")
    t = new(64, 128, "#d8c4a4").noise(6); t.rect(8, 24, 48, 104, "#ffd890", GLOW + 70); t.circle(32, 34, 24, "#ffd890", alpha=GLOW + 70); [t.rect(x, 12, 1, 116, "#5a4a3a", 255) for x in range(8, 57, 8)]; [t.rect(8, y, 48, 1, "#5a4a3a", 255) for y in range(24, 128, 12)]; t.rect(0, 0, 64, 6, "#f0e0c4"); out(t, "galleria")
    t = new(64, 64, "#c0d0d8").noise(3); [t.rect(x, 0, 2, 64, "#5a4a3a") for x in range(0, 64, 8)]; [t.rect(0, y, 64, 1, "#5a4a3a") for y in range(0, 64, 8)]; t.a[..., 3] = np.where(t.a[..., 0] > 150, GLOW + 90, 255); out(t, "glassroof")
    t = new(64, 64, "#b8b4b0").noise(5); [t.rect(0, y, 64, 6, "#8a8682") for y in range(0, 64, 12)]; [t.rect(x, y, 5, 4, "#ffe8b0", GLOW + 40) for y in range(1, 64, 12) for x in range(4, 64, 16)]; out(t, "sansiro")

# ---------------------------------------------------------------- Bogota
def bogota():
    win("f_ladrillo", "#a8553a", "#e8d8c0", "#2c3844", 3, 4, 14, 8, .4, brick=True, band="#8a4430")
    win("f_colonial", "#f4efe4", "#3a6a4a", "#2a2c30", 2, 2, 11, 17, .3, extra=lambda t: [(t.rect(x - 4, y + 13, 26, 1, "#3a6a4a", 255), [t.rect(k, y + 13, 1, 11, "#3a6a4a", 255) for k in range(x - 4, x + 22, 3)], t.rect(x - 4, y + 24, 26, 2, "#6a4a30", 255)) for x in (7, 39) for y in (4, 36)])
    win("f_concreto", "#98948c", "#c0bcb0", "#34404c", 4, 4, 11, 9, .4, band="#7c7870")
    shop("s_bog1", "#e8e0d0", "#c8442c", "AREPAS DE LA ABUELA", "#ffe0a0"); shop("s_bog2", "#d8a03a", "#2a5a9a", "TINTO + AROMATICA", "#ffd890"); shop("s_bog3", "#3a7a6a", "#e8c83a", "AJIACO SANTAFERENO", "#ffe6b0")
    shop("s_bog4", "#a8483a", "#f4c83a", "CICLO LOCO", "#d8f0c8"); shop("s_bog5", "#4a4a5a", "#c83a7a", "SALSA HASTA LAS 5", "#ff9ad0", style="shutters"); shop("s_bog6", "#c8b8a0", "#3a8a4a", "JUGOS + EMPANADAS", "#fff0b0", style="open")
    signs(60, [("TINTO", "#ffb03a"), ("SALSA", "#ff3a7a"), ("AREPA", "#ffe83a"), ("JUGOS/FRESCOS", "#a8ff48"), ("MINUTOS/CELULAR", "#38e8ff"), ("CUMBIA", "#ff7a2a")])
    murals(27, [("BACHUE", "VIVE", "#1a5a6a", "#e8a02a", "#f4e8b0"), ("COLIBRI", "2600 M", "#c83a5a", "#38b8a0", "#ffe45a"), ("DALE", "PARCE", "#2a3a7a", "#f07a2a", "#ffe08a")])
    streets(69, ["CALLE 85", "CARRERA 7", "CALLE 53", "CARACAS", "AV JIMENEZ", "SEPTIMA", "CALLE 10", "MONSERRATE"], "#1c6a3c", "#ffffff", "#ffffff", 130)
    t = new(128, 32, "#c8201c").noise(5); t.rect(0, 4, 128, 13, "#1c2834"); [t.rect(x, 4, 2, 13, "#c8201c") for x in range(0, 128, 14)]; [t.rect(x, 6, 9, 9, "#ffe0a0", GLOW + 60) for x in (16, 44, 86, 100)]; t.rect(61, 0, 7, 32, "#24242a"); [t.rect(x, 0, 1, 32, "#4a4a52") for x in (62, 64, 66)]; t.rect(0, 19, 128, 2, "#f4c83a"); t.text("TRANSMI", 28, 23, "#ffffff", center=True); t.text("LENTO", 98, 23, "#ffffff", center=True); out(t, "bus_side_bog")
    t = new(64, 64, "#c8201c").noise(5); t.rect(4, 14, 56, 28, "#1c2834"); t.rect(8, 3, 48, 9, "#101010"); t.text("B99 7A", 32, 4, "#ffa020", alpha=GLOW, center=True); t.rect(0, 46, 64, 2, "#f4c83a"); t.rect(4, 51, 9, 6, "#fff4d0", GLOW); t.rect(51, 51, 9, 6, "#fff4d0", GLOW); out(t, "bus_front_bog")
    t = new(64, 64, "#3c5a32").noise(13).noise(10, 4)                           # cloud-forest slope, red earth showing through
    [t.circle(t.r.integers(0, 64), t.r.integers(0, 64), t.r.uniform(2, 5), ["#4c6e3a", "#2e4a2c", "#5c7a42"][t.r.integers(3)]) for _ in range(30)]; t.scratches(6, ["#7a5038"], 8); out(t, "andes")
    t = new(64, 64, "#6a5444").noise(12).noise(10, 5); t.scratches(22, ["#4a3a30", "#8a6e58", "#3c5a32"], 10); out(t, "andesrock")
    t = new(64, 128, "#d8c8a4").noise(6)                                        # cathedral bay
    t.rect(16, 70, 32, 58, "#8a7858"); t.circle(32, 72, 16, "#8a7858"); t.rect(20, 76, 24, 52, "#4a2e20"); t.rect(31, 76, 2, 52, "#2a1a14"); t.rect(20, 18, 24, 28, "#4a4640"); t.circle(32, 18, 12, "#4a4640"); t.rect(24, 20, 16, 24, "#ffd890", GLOW + 60)
    for x in (2, 56): t.rect(x, 0, 6, 128, "#ece0c0"); t.rect(x + 6 if x < 30 else x - 1, 0, 1, 128, "#a08c68")
    t.rect(0, 54, 64, 5, "#ece0c0"); t.rect(0, 0, 64, 4, "#ece0c0"); out(t, "catedral")
    t = new(64, 64, "#17181e").noise(3); [t.rect(x, 0, 5, 64, "#d8d8d4") for x in range(0, 64, 16)]; [t.rect(x + 7, y, 6, 3, "#ffd890", GLOW + 50) for x in range(0, 64, 16) for y in range(2, 64, 9) if t.r.random() < .5]; out(t, "colpatria")
    t = new(64, 64, "#a4482e").noise(6); t.a[np.arange(64) % 4 == 0, :, :3] *= .85
    for x in (2, 23, 44): t.rect(x, 18, 17, 40, "#e8d8b8"); t.rect(x + 3, 24, 11, 34, "#3a2620"); t.circle(x + 8.5, 24, 5.5, "#3a2620")
    t.rect(0, 0, 64, 4, "#e8d8b8"); out(t, "toros")

def build():
    ads(4, [("SIROP", "NOW BY THE LITRE", "#ffb03a", "#2a1c10"), ("PONTS", "REPAIRS UNTIL 2140", "#38e8ff", "#101c3c"),                      # Montreal
            ("CLOUD", "THE OTHER KIND", "#a8d8ff", "#1a2a3a"), ("PRIME AIR", "WE SELL AIR NOW", "#ffb03a", "#28164a"),                          # Seattle
            ("SLEEP", "3 MINUTE HOTEL", "#ff5ac8", "#1c1030"), ("GENKI-X", "9 LIVES PER CAN", "#a8ff48", "#102a24"),                          # Tokyo
            ("SIESTA+", "NAP SUBSCRIPTION", "#ffb03a", "#3a1430"), ("TOURISTS", "PLEASE WALK FASTER", "#ff4a4a", "#1c1030"),                  # Barcelona
            ("TEA", "IT WILL BE FINE", "#ffb03a", "#2a1c10"), ("ZONE 9", "FLATS FROM 4 MILLION", "#ff5ac8", "#101c3c"),                      # London
            ("SCIARPA", "SCARVES ALL YEAR", "#ffffff", "#2a1020"), ("AREA C", "NICE TRY, CAR", "#a8ff48", "#102a24"),                          # Milan
            ("2600 M", "OXYGEN DELIVERED", "#38e8ff", "#101c3c"), ("PICO", "Y PLACA FOREVER", "#ffe83a", "#28164a")])                         # Bogota
    for fn in (common, montreal, seattle, tokyo, barcelona, london, milan, bogota): fn()
