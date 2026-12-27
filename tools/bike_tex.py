"""Paint for the bikes: frames, spokes, spoke cards, chainrings, chains. Imported by make_textures.py. The models that wear it: bike_models.py.
Most frames wear a sheet of 256 x 128. Its upper half goes round the down tube, its lower half round every other tube, back to front from left to right.
Going down either half you go from under the tube up its left side, over the top (the middle) and down the right side, which is the one with the chain."""
import os
import numpy as np
from texlib import Tex, text_mask, rgb

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
INK = "#17171c"
def out(t, name): t.save(os.path.join(ROOT, "textures", name + ".png"))


# ---------------------------------------------------------------- frames
def sheet(color, seed, noise=4): return Tex(256, 128, color, seed=seed).noise(noise)

def word(t, s, x, color, scale=2, top=0):
    """On both sides of a tube, the right way up on each. x: its middle. top: which half of the sheet."""
    m = text_mask(s, scale); h, w = m.shape
    t.mask(m, x - w // 2, top + 48 - h // 2, color); t.mask(m[::-1, ::-1], x - w // 2, top + 16 - h // 2, color)

def small():
    """The three frames everybody starts with, and those that share their models: 64 x 64, the same paint round every tube."""
    t = Tex(64, 64, "#6f8f86", seed=11).noise(10).noise(10, 4)                    # chips, rust, tape, stickers
    t.scratches(26, ["#b9bdb8", "#7a3c1c", "#5a2c14", "#3a4844"], 6)
    for _ in range(12): t.rect(t.r.integers(0, 60), t.r.integers(0, 60), t.r.integers(2, 6), t.r.integers(1, 5), "#8a4520")
    t.rect(6, 10, 26, 9, "#e9dfb4").text("NOPE", 8, 11, "#b01818"); t.rect(40, 34, 18, 9, "#1a1a1a").text("ATX", 41, 35, "#e8641c")
    t.rect(0, 50, 64, 5, "#2a2a2a"); out(t, "frame_beater")
    t = Tex(64, 64, "#8a3a2c", seed=14).noise(8)                                  # red oxide showing through grey, with the drips it came with
    for x in range(64):
        a, b = 8 + 5 * np.sin(x * .21) + t.r.integers(0, 4), 52 + 5 * np.sin(x * .16 + 2) - t.r.integers(0, 4); t.rect(x, a, 1, b - a, "#8c9094")
    for x, l in ((9, 7), (22, 11), (37, 5), (51, 9)): t.rect(x, 50, 2, l, "#8c9094")
    t.noise(9, 2).scratches(10, ["#6a2a1e", "#b0b4b8"], 5); t.rect(20, 13, 25, 9, "#f0d020").text("SOLD", 21, 14, INK); t.rect(3, 34, 28, 9, "#f4f4f0").text("HELLO", 3, 35, "#c02020"); out(t, "frame_beater_primer")
    t = Tex(64, 64, "#b3202c", seed=12).noise(6).shade_v(1.25, .75)
    t.rect(0, 26, 64, 12, "#f0e6cc").text("KEIRIN", 14, 28, "#b3202c"); t.scratches(5, ["#e2a0a0"], 4); out(t, "frame_keirin")
    t = Tex(64, 64, "#eceae4", seed=15).noise(4)                                  # a finish line round every tube
    [t.rect(i * 4, 26 + 4 * (i % 2), 4, 4, INK) for i in range(16)]
    t.rect(0, 24, 64, 2, INK).rect(0, 34, 64, 2, INK); [t.rect(x, 0, 10, 64, INK) for x in (0, 54)]; t.text("PHOTO", 17, 45, "#d02028"); t.mask(text_mask("PHOTO")[::-1, ::-1], 17, 12, "#d02028"); out(t, "frame_keirin_photo")
    t = Tex(64, 64, "#24262e", seed=13).noise(5)
    for i in range(0, 128, 8): t.line(i, 0, i - 64, 64, "#2f323c")
    t.rect(0, 28, 64, 2, "#28e0d0"); t.rect(0, 36, 64, 1, "#e83aa8"); t.text("LOPRO", 16, 46, "#28e0d0"); out(t, "frame_lopro")

def mixte():
    M, C = "#8fc8ae", "#f4ecd4"; t = sheet(M, 501, 5)
    for top in (0, 64): [t.rect(x, top, w, 64, C) for x, w in ((0, 26), (30, 3), (223, 3), (230, 26))]
    word(t, "BELLE-MERE", 128, "#b8402c"); t.scratches(12, ["#6a9a86", "#b9a488"], 4); out(t, "frame_beater_mixte")

def klunk():
    R, C = "#c22a20", "#f2e6c8"; t = sheet(R, 502, 6)
    for top in (0, 64): [t.rect(0, top + y, 256, 7, C) for y in (13, 45)]
    word(t, "ROUTE 9", 128, INK, 1); t.scratches(30, ["#7a2a1a", "#8a5a3a", "#a8a8a4"], 6); out(t, "frame_beater_klunk")
    t = Tex(64, 32, C, seed=503).noise(5).rect(0, 0, 64, 3, R).rect(0, 29, 64, 3, R).text("DAILY", 17, 7, R).text("DISASTER", 8, 17, INK); t.scratches(8, ["#b8a888", "#8a5a3a"], 5); out(t, "frame_tank")

def lugs():
    t = sheet("#1c4fa0", 504, 3).noise(5, 2)                                      # pearl blue
    for top in (0, 64): t.rect(0, top + 31, 256, 2, "#d8c070")
    word(t, "TSUKEMONO", 128, "#f0ead8"); out(t, "frame_keirin_lugs")

def bend():
    t = sheet("#6a2ab0", 505, 3); a, b = rgb("#7a28c0"), rgb("#18b8b0"); x = np.linspace(0, 1, 256)[None, :, None]; t.a[..., :3] = a * (1 - x) + b * x; t.noise(4)
    for top in (0, 64): [t.rect(x0, top, 4, 64, "#f4f0ff") for x0 in (40, 212)]
    word(t, "TANTRUM", 128, "#f4f0ff"); out(t, "frame_keirin_bend")

def wind():
    """Matt black, bare weave, one orange flash: the national-team look."""
    O = "#ff6a14"; t = sheet("#17181c", 506, 3)
    for k in range(-128, 256, 4): t.line(k, 0, k + 127, 127, "#1e2026")
    for y in range(64):
        x = 176 + abs(y - 32) * .9; t.rect(x, y, 14, 1, O); t.rect(x + 18, y, 4, 1, "#f0f0ee"); t.rect(x + 25, y, 256, 1, O)
        t.rect(204, 64 + y, 30, 1, O); t.rect(238, 64 + y, 3, 1, "#f0f0ee")
    word(t, "KOGARASHI", 98, "#f0f0ee"); out(t, "frame_lopro_wind")

def lime():
    """Frog green with a blue belly and white between them."""
    G, B, W = "#7fd01c", "#1c4cb4", "#f6f8f4"; t = sheet(G, 507, 3); yy, xx = np.mgrid[0:64, 0:256]
    under = np.abs(yy - 31.5)                                                     # 0 on top of the tube, 32 underneath
    for top in (0, 64):
        edge = (27 - 18 * np.clip((xx - 150) / 90, 0, 1) ** 1.3 - 14 * np.clip((40 - xx) / 40, 0, 1)) if top == 0 else (30 - 24 * np.clip((xx - 190) / 40, 0, 1))
        for grow, c in ((0, W), (6, B)): t.a[top:top + 64][under > edge + grow, :3] = rgb(c)
    [t.rect(36, y, 112, 20, W) for y in (6, 38)]; word(t, "LIQUIDATO", 92, B); t.noise(2); out(t, "frame_lopro_lime")

def mono():
    """Not a sheet for tubes: the right side of the frame above, the left side below, each 256 x 160 seen from its own side."""
    W, P, K = "#f2f2f0", "#ff2f7a", "#14141a"; half = Tex(256, 160, W, seed=508).noise(3)
    for k, c in enumerate((K, "#ffc81e", P, "#18b8e8")): [half.rect(x, 146 - k * 11 - .30 * x - 16 * np.sin(x / 256 * np.pi), 1, 7, c) for x in range(256)]
    t = Tex(256, 320, W); t.a[:160], t.a[160:] = half.a, half.a[:, ::-1]
    t.text("NEIN", 146, 94, K, 2).text("NEIN", 256 - 146 - 46, 160 + 94, K, 2); out(t, "frame_lopro_mono")


# ---------------------------------------------------------------- wheels
def spokes(name, pairs, size=64, hub="#8d959e", twist=.22, cross=None, width=1):
    """pairs: (how many, color, turn between them). cross: how far out two spokes wind round each other."""
    t = Tex(size, size, pairs[0][1], 0); c = size / 2; R = c - 1; h = 5 * size / 64
    for n, color, turn in pairs:
        for a in np.arange(n) * 2 * np.pi / n + turn:
            if cross:
                for s in (-1, 1):
                    p = [(h, s * twist), (cross * R, 0), ((cross + .12) * R, 0), (R, s * twist * .5)]
                    for (r0, d0), (r1, d1) in zip(p, p[1:]): t.line(c + np.cos(a + d0) * r0, c + np.sin(a + d0) * r0, c + np.cos(a + d1) * r1, c + np.sin(a + d1) * r1, color, width, 255)
            else: t.line(c + np.cos(a - twist) * h, c + np.sin(a - twist) * h, c + np.cos(a) * R, c + np.sin(a) * R, color, width, 255)
    t.circle(c, c, h, hub, alpha=255); out(t, name)

def cards():
    """What a checkpoint race hands you to stick in your wheel."""
    t = Tex(40, 56, "#f2c81c", seed=520).noise(4); t.rect(0, 0, 40, 12, INK).text("DEAD", 9, 3, "#f2c81c"); t.text("LETTER", 3, 15, INK).text("13", 9, 25, INK, 2).text("ATX 98", 3, 45, "#c02020"); out(t, "card_box")
    t = Tex(40, 56, "#f6f4ec", seed=521).noise(3); t.rect(1, 1, 38, 54, "#b8b4a8").rect(2, 2, 36, 52, "#f6f4ec")      # the ace of spades
    for y in range(22): w = (y * .62 if y < 15 else 9 - (y - 15) * .4); t.rect(20 - w, 14 + y, 2 * w, 1, INK)
    t.rect(19, 14 + 14, 2, 14, INK).rect(16, 40, 8, 2, INK).rect(17, 33, 6, 4, "#f6f4ec").rect(19, 31, 2, 10, INK)
    t.text("A", 4, 4, INK); t.mask(text_mask("A")[::-1, ::-1], 31, 45, INK); out(t, "card_box_polish")
    t = Tex(40, 56, "#2a2060", seed=522).noise(4); t.rect(2, 2, 36, 52, "#d8b048").rect(3, 3, 34, 50, "#2a2060")      # a tarot card: the pothole
    [t.rect(x, y, 1, 1, "#f4ecc0") for x, y in ((8, 9), (15, 6), (24, 10), (31, 7), (12, 16), (29, 17))]; t.circle(28, 12, 4, "#f4ecc0")
    t.rect(3, 26, 34, 15, "#6a6470"); [t.rect(20 - w, 29 + y, 2 * w, 1, "#120c20") for y, w in enumerate((5, 9, 11, 12, 11, 9, 5))]; t.circle(14, 24, 5, "#c8c8d0", 3.6); t.text("XVI", 12, 43, "#d8b048"); out(t, "card_box_snow")
    t = Tex(40, 56, "#e8402c", seed=523).noise(4); t.rect(0, 40, 40, 16, "#1c6a4a"); t.line(8, 36, 30, 8, "#f4f0e0", 2); t.line(32, 36, 10, 8, "#f4f0e0", 2); t.rect(4, 33, 9, 5, INK).rect(27, 33, 9, 5, INK).circle(20, 30, 4, "#ff9a1c"); t.text("3 V 3", 6, 44, "#f4f0e0"); out(t, "card_box_polo")

def covers():
    t = Tex(128, 128, "#f2d41c", 0, seed=524); t.circle(64, 64, 63, "#f2d41c", alpha=255)      # a lawn sign, cut round
    t.rect(0, 24, 128, 3, INK).rect(0, 101, 128, 3, INK); t.text("YARD", 64, 33, "#c41c1c", 3, center=True); t.text("SALE", 64, 72, "#c41c1c", 3, center=True); t.text("SAT 7AM", 64, 57, INK, center=True); t.text("NO EARLY BIRDS", 64, 108, INK, center=True); t.scratches(10, ["#b89c14", "#fff4a0"], 9); out(t, "cover_sale")
    t = Tex(128, 128, "#f4f2ee", seed=525); yy, xx = np.mgrid[0:128, 0:128] - 63.5; r, a = np.hypot(xx, yy), np.arctan2(yy, xx)
    t.a[np.sin(3 * a - r * .20) > 0, :3] = rgb("#16161c"); t.circle(64, 64, 9, "#ff2f8a"); t.noise(3); out(t, "wheel_hypno")
    t = Tex(64, 32, "#16181f", seed=526).noise(3); [t.rect(0, y, 64, 2, c) for y, c in ((3, "#28e0d0"), (27, "#e83aa8"))]; t.text("AFTER", 24, 12, "#e8e8f0"); out(t, "blade_night")
    t = Tex(16, 48, "#17181d", seed=527).noise(4); [t.rect(0, y, 16, h, c) for y, h, c in ((12, 1, "#e8e8ec"), (16, 8, "#c8ced6"), (32, 8, "#c8ced6"), (43, 1, "#e8e8ec"))]; out(t, "rim_pair")      # eight rows to each face of the rim: inside, left, left brake track, tire, right brake track, right


# ---------------------------------------------------------------- cranks and chain
def ring(key, color, edge="#202020", size=64, seed=1, draw=None):
    k = size / 64; t = Tex(size, size, color, 0, seed); c = size / 2
    t.circle(c, c, 31 * k, color, alpha=255); t.a[..., :3] += t.r.uniform(-14, 14, (size, size))[..., None]
    if draw: draw(t, c, k)
    t.circle(c, c, 29 * k, edge, 27.5 * k, 255); return t

def holes(n, at, r, turn=0.0):
    def draw(t, c, k): [t.circle(c + np.cos(a) * at * k, c + np.sin(a) * at * k, r * k, "#000000", alpha=0) for a in np.arange(n) * 2 * np.pi / n + turn]
    return draw

def rings():
    t = ring("steel", "#8a8580", draw=holes(5, 17, 7)); t.scratches(8, ["#7a3c1c"], 4); out(t, "ring_steel")
    t = ring("steel_creme", "#f08a28", "#8a4a14", seed=2, draw=holes(5, 17, 7)); t.scratches(6, ["#7a3c1c", "#ffc890"], 4); out(t, "ring_steel_creme")
    def drops(t, c, k):
        for a in np.arange(6) * np.pi / 3:
            for f in np.linspace(0, 1, 14): t.circle(c + np.cos(a) * (10 + 13 * f) * k, c + np.sin(a) * (10 + 13 * f) * k, (1.2 + 3.6 * f) * k, "#000000", alpha=0)
    out(ring("steel_bmx", "#b8bec6", "#50545c", 128, 3, drops), "ring_steel_bmx")
    def hearts(t, c, k):
        yy, xx = np.mgrid[0:t.h, 0:t.w] + .5 - c
        for a in np.arange(5) * 2 * np.pi / 5 - np.pi / 2:
            u, v = (-xx * np.sin(a) + yy * np.cos(a)) / (8.2 * k), (xx * np.cos(a) + yy * np.sin(a) - 17 * k) / (8.2 * k); t.a[(u * u + v * v - .45) ** 3 - 1.6 * u * u * v ** 3 < 0, 3] = 0
    out(ring("steel_heart", "#d8283c", "#5a1018", 128, 4, hearts), "ring_steel_heart")
    out(ring("alloy", "#dfe4ea", draw=holes(5, 17, 7)), "ring_alloy")
    out(ring("alloy_black", "#26282e", "#c8ced6", seed=5, draw=holes(5, 17, 7)), "ring_alloy_black")
    t = ring("disc", "#30343e"); t.circle(32, 32, 20, "#28e0d0", 18, 255); out(t, "ring_disc")
    def record(t, c, k):
        for r in np.arange(13, 27, 1.5): t.circle(c, c, r * k, "#33333c", (r - .5) * k)
        yy, xx = np.mgrid[0:t.h, 0:t.w] + .5 - c; a = np.arctan2(yy, xx); m = (np.abs(np.sin(a - .7)) < .16) & (np.hypot(xx, yy) > 13 * k); t.a[m, :3] += 34          # light on the grooves
        t.circle(c, c, 11.5 * k, "#f2c81c").circle(c, c, 11.5 * k, "#c02a20", 10.5 * k); t.text("SIDE", c, c - 17, INK, center=True).text("B", c, c + 9, INK, center=True)
    out(ring("disc_vinyl", "#17171c", "#0c0c10", 128, 7, record), "ring_disc_vinyl")
    def slots(t, c, k):
        for a in np.arange(6) * np.pi / 3:
            for f in np.linspace(0, 1, 40): t.circle(c + np.cos(a + f * .8) * (13 + 12 * f) * k, c + np.sin(a + f * .8) * (13 + 12 * f) * k, 1.3 * k, "#000000", alpha=0)
        t.circle(c, c, 11 * k, "#d8401c", 9.5 * k)
    out(ring("disc_saw", "#b4bac2", "#c8ced6", 128, 8, slots), "ring_disc_saw")

def links(name, noise, inner, gap):
    """One of each kind of link: the wide outer plates, then the inner ones with the rollers showing."""
    t = Tex(16, 8, "#ffffff", seed=530); t.rect(8, 0, 8, 8, inner).rect(8, 0, 8, 1, gap).rect(8, 7, 8, 1, gap).rect(10, 3, 4, 2, gap); t.rect(0, 0, 1, 8, gap)
    [t.rect(x, 3, 2, 2, "#808080") for x in (1, 6)]; t.noise(noise); out(t, name)


# ---------------------------------------------------------------- what the rack in the garage shows next to a name
def icons():
    def bike(key, tubes, main, accent="", lug=""):
        t = Tex(48, 32, "#0d0518"); at = lambda y, z: (4 + (y + .485) * 40, 29 - (z - .30) * 45)
        for k, (a, b) in enumerate(tubes): t.line(*at(*a), *at(*b), accent if accent and k == 0 else main, 2)
        if lug: [t.rect(*[v - 1 for v in at(*p)], 4, 4, lug) for p in ((-.235, .80), (.345, .82), (-.075, .33))]
        out(t, "icon_" + key)
    S, H, B, A, F = (-.235, .80), (.36, .80), (-.075, .31), (-.485, .34), (.505, .34); plain = [(B, H), (S, H), (S, B), (S, A), (B, A), (H, F)]
    for key, main, accent in (("beater", "#6f8f86", "#8a4520"), ("beater_primer", "#8c9094", "#8a3a2c"), ("keirin", "#b3202c", "#f0e6cc"), ("keirin_photo", "#eceae4", "#5a5a64"), ("lopro", "#3c404c", "#28e0d0")): bike(key, plain, main, accent)
    bike("keirin_lugs", plain, "#1c4fa0", "#1c4fa0", "#e8eef4"); bike("beater_mixte", [(B, H), ((.35, .82), A), (S, B), (S, A), (B, A), (H, F)], "#8fc8ae", "#f4ecd4")
    bike("beater_klunk", [((-.18, .62), (.38, .72)), (B, (.2, .5)), ((.2, .5), H), (S, (.05, .86)), ((.05, .86), H), (S, B), ((-.18, .62), A), (B, A), (H, F)], "#c22a20", "#f2e6c8")
    bike("keirin_bend", [(B, H), (S, H), (B, (-.07, .55)), ((-.07, .55), S), (S, A), (B, A), (H, F)], "#7a28c0", "#18b8b0")
    slab = [(B, H), ((-.03, .33), (.34, .72)), (S, H), (S, B), ((-.16, .58), A), (B, A), (H, F)]; bike("lopro_wind", slab, "#4a4c56", "#ff6a14"); bike("lopro_lime", slab, "#7fd01c", "#1c4cb4")
    bike("lopro_mono", [(B, H), ((-.05, .36), H), (S, (-.06, .5)), (B, (-.06, .5)), (B, A), (H, F)], "#f2f2f0", "#ff2f7a")
    for key, c in (("alloy_spider", "#8a2ce0"), ("alloy_gold", "#f0b830")):      # every other crank shows the picture of its ring
        t = Tex(64, 64, "#ffffff", 0); t.circle(32, 32, 31, c, 21, 255); [t.line(32, 32, 32 + np.cos(a) * 26, 32 + np.sin(a) * 26, "#dfe4ea", 4, 255) for a in np.arange(5) * 2 * np.pi / 5 - np.pi / 2]; out(t, "ring_" + key)
    M, D = "#9aa2aa", "#4a4e58"
    for key, a, b, wide, spoke in (("box", M, M, 1.6, M), ("box_polish", "#eef2f6", "#eef2f6", 1.6, D), ("box_snow", "#f0f0ee", "#f0f0ee", 1.6, "#d8283c"), ("box_polo", M, M, 1.6, M), ("deep", "#c43a8a", "#c43a8a", 4, D), ("deep_gold", "#f0b830", "#f0b830", 4, M), ("deep_odd", "#2466d8", "#ff7a1c", 4, M), ("deep_pair", "#3a3c46", "#3a3c46", 5, M),
                                   ("tri", "#d8dce2", "#d8dce2", 2.5, ""), ("tri_night", "#3a3e4c", "#3a3e4c", 2.5, ""), ("tri_five", "#f0b41c", "#f0b41c", 2.5, ""), ("tri_disc", "#d8dce2", "#d8dce2", 2.5, "")):
        t = Tex(48, 32, "#0d0518")
        for cx, c in ((12, a), (36, b)):                                         # the back one, the front one
            t.circle(cx, 16, 11.5, "#5a5a66", 10)
            for w in np.arange(5 if key == "tri_five" else 3 if spoke == "" else 8) * 2 * np.pi / (5 if key == "tri_five" else 3 if spoke == "" else 8): t.line(cx - 1, 15, cx - 1 + np.cos(w) * 9, 15 + np.sin(w) * 9, spoke or c, 1 if spoke else 3)
            t.circle(cx, 16, 10, c, 10 - wide)
        if key == "box_polo": t.circle(36, 16, 9, "#f2d41c").rect(30, 14, 12, 3, "#c41c1c")
        if key == "deep_pair": [t.circle(cx, 16, 10, "#e8ecf0", 9) for cx in (12, 36)]
        if key == "tri_disc": [t.circle(12, 16, r, c) for r, c in ((10, INK), (8, "#f4f2ee"), (6, INK), (4, "#f4f2ee"), (2, "#ff2f8a"))]
        out(t, "icon_" + key)


def build():
    for fn in (small, mixte, klunk, lugs, bend, wind, lime, mono, cards, covers, rings, icons): fn()
    spokes("spokes", [(16, "#d4dae0", 0)], 128, width=2); spokes("spokes_dark", [(10, "#4a4e58", 0)], 128, width=2)
    spokes("spokes_snow", [(9, "#d8283c", 0)], 128, "#d8283c", .30, .45); spokes("spokes_pair", [(8, "#d4dae0", 0), (8, "#d4dae0", .17)], 128, twist=.0)
    links("chain", 8, "#b0b0b0", "#606060"); links("shine_chain", 3, "#e0e0e0", "#909090"); out(Tex(16, 16, "#ffffff", seed=531).noise(5), "shine")
