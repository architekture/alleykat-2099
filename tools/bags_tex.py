"""Textures for the bags that came with 0.3. Imported by make_textures.py. The first ones (bag, bag_b, bag_c, bag_roll) are painted there.
A bag's face bends over the load, and the model gives every bend the same share of the texture whatever its real size. So these are painted flat,
at true proportions, and `wrap` stretches each stretch of cloth to where the model expects it."""
import os
import numpy as np
from texlib import Tex, text_mask, rgb

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
INK = "#17171c"


def wrap(t, name, cuts, share, h, side=None):
    """cuts: rows of the painting where the cloth bends, top to bottom. share: how much of the texture each stretch gets. side(t): paints over the bottom left corner afterwards, which is what the sides show."""
    at = np.concatenate([[0], np.cumsum(share)]); rows = np.interp((np.arange(h) + .5) / h, at / at[-1], cuts).astype(int).clip(0, t.h - 1)
    t.a = t.a[rows]; t.h = h
    if side: side(t)
    t.save(os.path.join(ROOT, "textures", name + ".png"))

def messenger(t, name, side=None): wrap(t, name, (0, 49, 132, 166), (1, 1, 1), 252, side)       # 256 x 166. Leaning over the bars shows mostly the underside, from row 132. The lid also shows rows 7 to 37, the sides the bottom left corner: 5-51, 176-227 once wrapped
def sling(t, name, side=None): wrap(t, name, (0, 24, 66, 87), (1, 1, 1), 126, side)      # 128 x 87. The sides: 3-25, 88-113 once wrapped
def rolltop(t, name): wrap(t, name, (0, 48, 165, 196), (.28, .62, .10), 190)    # 128 x 196. The roll shows the top 22


def worn(t, x, y, w, h, seed, k=1.0, grease="#2a2422", bare="#ffffff"):
    """Years of use on part of a painting: weave, shadows in the folds, grease where hands and walls have been, and threads rubbed pale."""
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w]; s = t.a[y:y + h, x:x + w, :3]; fold = np.zeros((h, w))
    for _ in range(6): fx, fy, p = r.uniform(.08, .5), r.uniform(.08, .5), r.uniform(0, 6); fold += np.sin(xx * fx * r.choice((-1, 1)) + yy * fy + p)
    s *= (1 + k * (.035 * fold + .07 * ((xx + yy) % 2 - .5) + r.normal(0, .035, (h, w))))[..., None]
    for c, n, lo, hi, m in ((grease, int(w * h / 90), .8, 4.5, .20), (bare, int(w * h / 200), .6, 2.2, .18)):
        for _ in range(n):
            cx, cy, rx, ry, a = r.uniform(0, w), r.uniform(0, h), r.uniform(lo, hi), r.uniform(lo, hi) * .5, r.uniform(-.8, .8); u, v = xx - cx, yy - cy; co, si = np.cos(a), np.sin(a)
            q = ((u * co + v * si) / rx) ** 2 + ((v * co - u * si) / ry) ** 2 <= 1; s[q] = s[q] * (1 - m * k) + rgb(c) * m * k
    for _ in range(int(w * h / 160 * k)):                                          # scratches, short ones
        cx, cy, a, n = r.integers(0, w), r.integers(0, h), r.uniform(-.7, .7), r.integers(3, 9); c = rgb(grease if r.uniform() < .55 else bare)
        for q in range(n):
            i, j = int(cx + q * np.cos(a)), int(cy + q * np.sin(a))
            if 0 <= i < w and 0 <= j < h: s[j, i] = s[j, i] * .68 + c * .32

def sewn(t, cx, cy, turn, P):
    """Puts the painting P on t, its middle at cx, cy, turned (radians). What is clear in P stays clear."""
    c, s = np.cos(turn), np.sin(turn); yy, xx = np.mgrid[0:t.h, 0:t.w]; u, v = xx + .5 - cx, yy + .5 - cy
    i, j = np.floor(u * c + v * s + P.w / 2).astype(int), np.floor(v * c - u * s + P.h / 2).astype(int); on = (i >= 0) & (i < P.w) & (j >= 0) & (j < P.h); on[on] &= P.a[j[on], i[on], 3] > 0
    t.a[on, :3] = P.a[j[on], i[on], :3]; return on

def cloth(w, h, color, seed, weave=7): return Tex(w, h, color, seed=seed).noise(weave).noise(5, 2)

def stitch(t, pts, color, dash=4, gap=3, width=1):
    """A dashed line through these points."""
    n = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = int(np.hypot(x1 - x0, y1 - y0))
        for k in range(L):
            if n % (dash + gap) < dash: t.rect(round(x0 + (x1 - x0) * k / L), round(y0 + (y1 - y0) * k / L), width, width, color)
            n += 1

def blob(t, cx, cy, rx, ry, color, turn=0.0, mix=1.0):
    yy, xx = np.mgrid[0:t.h, 0:t.w]; x, y = xx + .5 - cx, yy + .5 - cy; c, s = np.cos(turn), np.sin(turn)
    m = ((x * c + y * s) / rx) ** 2 + ((y * c - x * s) / ry) ** 2 <= 1
    t.a[m, :3] = t.a[m, :3] * (1 - mix) + np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)]) * mix; return m

def poly(t, pts, color):
    yy, xx = np.mgrid[0:t.h, 0:t.w]; x, y = xx + .5, yy + .5; m = np.zeros((t.h, t.w), bool)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if y0 != y1: m ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    t.a[m, :3] = [int(color[i:i + 2], 16) for i in (1, 3, 5)]; return m

def u_line(t, x0, x1, top, bottom, r, color, width):
    """Down one side, round the corner, along the bottom and up the other."""
    t.rect(x0, top, width, bottom - r - top, color); t.rect(x1 - width + 1, top, width, bottom - r - top, color); t.rect(x0 + r, bottom - width + 1, x1 - x0 - 2 * r + 1, width, color)
    yy, xx = np.mgrid[0:t.h, 0:t.w]
    for cx, side in ((x0 + r, xx < x0 + r), (x1 - r, xx > x1 - r)):
        d = np.hypot(xx - cx, yy - (bottom - r)); m = side & (yy >= bottom - r) & (d <= r + .5) & (d > r + .5 - width); t.a[m, :3] = [int(color[i:i + 2], 16) for i in (1, 3, 5)]

def pin(t, x, y, r, color):
    """Button badge: shadow, rim, face, shine. Draw on it afterwards."""
    blob(t, x + 2, y + 2, r + 1, r + 1, "#000000", mix=.35); t.circle(x, y, r, "#e8ecf2"); t.circle(x, y, r - 1.5, color); blob(t, x - r * .35, y - r * .5, r * .4, r * .18, "#ffffff", -.6, .7)

def stencil(word):
    """The logo's own lettering (Faster One), drawn once by the game into logo_stencil.txt."""
    rows = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_stencil.txt")).read().split("\n"); k = rows.index(word) + 1; n = k
    while rows[n][:1] in "#." and rows[n]: n += 1
    return np.array([[c == "#" for c in r] for r in rows[k:n]])


# ------------------------------------------------------------ messenger bags
def grape():
    """Purple, white piping round the flap, button badges."""
    t = cloth(256, 166, "#bb79fc", 400); t.rect(0, 132, 256, 34, "#8a4fd0", mix=.75)
    u_line(t, 6, 249, 0, 124, 30, "#ffffff", 5); u_line(t, 7, 248, 0, 123, 29, "#d8c4f0", 1); u_line(t, 16, 239, 0, 114, 22, "#ffffff", 2)      # a fat line and a thin one
    for x in (54, 186): t.rect(x, 0, 20, 166, "#4a2a72"); t.rect(x + 2, 92, 16, 9, "#c6ccd4")
    t.rect(98, 84, 60, 14, "#ffffff"); stitch(t, [(100, 86), (155, 86), (155, 95), (100, 95), (100, 86)], "#bb79fc", 2, 2)
    pin(t, 218, 36, 14, "#ffd21e"); [t.rect(x, 30, 3, 6, INK) for x in (212, 221)]; [t.circle(218 + np.cos(a) * 8, 37 + np.sin(a) * 7, 1.2, INK) for a in np.linspace(.35, 2.8, 14)]      # smiley
    pin(t, 224, 72, 13, "#ff3a6a"); poly(t, [(224, 81), (215, 71), (217, 65), (221, 65), (224, 68), (227, 65), (231, 65), (233, 71)], "#ffffff")                                            # heart
    pin(t, 114, 34, 15, "#17171c"); poly(t, [(118, 21), (106, 36), (113, 36), (109, 48), (123, 31), (115, 31)], "#38e8ff")                                                                  # bolt
    pin(t, 143, 58, 13, "#2ac86a"); t.text("99", 143, 55, "#ffffff", center=True)
    pin(t, 34, 52, 13, "#ff7a1e"); [t.line(34 + s * 5, 47, 34 - s * 5, 57, "#ffffff", 2) for s in (-1, 1)]
    t.scratches(12, ["#9a58dc", "#d4a4ff"]); t.rect(0, 144, 256, 5, "#ffffff"); t.rect(0, 153, 256, 2, "#ffffff"); worn(t, 0, 0, 256, 132, 35, .3); messenger(t, "bag_grape", lambda t: worn(t, 0, 168, 256, 84, 36, .42))

def pigeon():
    """Yellow under a blue flap. The patch: a pigeon in a racing cap with an opinion about your driving."""
    t = cloth(256, 166, "#fae452", 401); t.rect(0, 0, 256, 56, "#4ca7fc"); t.noise(4); t.rect(0, 56, 256, 4, "#2a6ab8"); stitch(t, [(0, 51), (255, 51)], "#d8ecff", 5, 3)
    t.rect(0, 146, 256, 3, "#c8a820"); t.scratches(16, ["#d8b82a", "#fff4a0", "#b89a20"])
    cx, cy = 128, 73
    blob(t, cx + 3, cy + 3, 64, 58, "#000000", mix=.25); blob(t, cx, cy, 64, 58, "#d8203a"); blob(t, cx, cy, 57, 51, "#fff2d4")                                  # merrowed edge
    for a in np.arange(0, 2 * np.pi, .085): t.line(cx + np.cos(a) * 58, cy + np.sin(a) * 52, cx + np.cos(a + .05) * 63.5, cy + np.sin(a + .05) * 57.5, "#ff5a6a" if int(a / .085) % 2 else "#a01428")
    for a in np.arange(.1, 6.2, .45): blob(t, cx + np.cos(a) * 46, cy + np.sin(a) * 40, 2, 2, "#ffd21e")                                                          # stars, more or less
    O = "#22222e"
    poly(t, [(74, 92), (92, 74), (100, 84), (84, 104)], O); poly(t, [(78, 93), (92, 79), (97, 85), (84, 99)], "#6a7890")                                           # tail
    blob(t, 112, 82, 28, 23, O); blob(t, 112, 82, 25, 20, "#8a9ab4"); blob(t, 118, 90, 17, 11, "#b8c4d8")                                                          # body
    blob(t, 124, 62, 15, 17, O); blob(t, 124, 62, 12, 14, "#2aa08a"); blob(t, 122, 69, 11, 7, "#a05ac8")                                                          # neck, with the shine
    blob(t, 127, 47, 16, 14, O); blob(t, 127, 47, 13, 11, "#8a9ab4")
    poly(t, [(139, 46), (157, 52), (139, 57)], O); poly(t, [(140, 48), (153, 52), (140, 54)], "#ff9a1e")                                                          # beak
    t.circle(131, 46, 5.5, O); t.circle(131, 46, 4.3, "#ffffff"); t.circle(133, 47, 2, INK); t.line(124, 39, 137, 42, O, 2)                                       # unimpressed
    poly(t, [(112, 40), (116, 30), (128, 26), (140, 31), (142, 40)], O); poly(t, [(115, 38), (118, 31), (128, 28), (137, 32), (139, 38)], "#ff3a9a"); t.rect(125, 28, 5, 10, "#ffffff"); poly(t, [(138, 40), (152, 28), (155, 32), (143, 42)], O)      # cap, brim up
    poly(t, [(126, 82), (146, 92), (160, 86), (156, 70), (142, 72)], O); poly(t, [(130, 82), (146, 89), (157, 84), (153, 73), (142, 75)], "#6a7890")              # the wing comes up
    blob(t, 157, 50, 7.5, 21, O); blob(t, 157, 50, 5, 18.5, "#9fb0cc"); blob(t, 157, 36, 3, 4, "#dfe6f2")                                                          # one feather up
    for x, y in ((143, 66), (170, 67), (178, 73)): blob(t, x, y, 7.5, 8.5, O); blob(t, x, y, 5, 6, "#8a9ab4"); blob(t, x, y - 2, 2.5, 2, "#b8c4d8")                # the rest folded
    blob(t, 160, 78, 20, 10, O); blob(t, 160, 78, 17.5, 7.5, "#6a7890"); blob(t, 146, 74, 5, 4, "#8a9ab4")
    [(t.line(x, 102, x, 109, "#e85a3a", 2), t.line(x - 4, 109, x + 6, 109, "#e85a3a", 2)) for x in (106, 117)]
    poly(t, [(66, 108), (190, 108), (182, 118), (190, 129), (66, 129), (74, 118)], "#0e2a5a"); poly(t, [(71, 110), (185, 110), (178, 118), (185, 127), (71, 127), (78, 118)], "#2a5ac8")
    t.text("COO YOU", 128, 112, "#ffffff", 2, center=True); stitch(t, [(80, 111), (176, 111)], "#8ab4ff", 3, 2)
    t.rect(208, 74, 30, 26, "#ff5a9a"); stitch(t, [(206, 72), (239, 72), (239, 101), (206, 101), (206, 72)], INK, 5, 3, 2); [t.rect(x, y, 2, 26 if y == 74 else 2, "#ffffff", mix=.5) for x, y in ((214, 74), (223, 74), (232, 74))]     # mended, by hand
    [t.line(x, 88, x + 9, 97, "#d8203a", 2) or t.line(x + 9, 88, x, 97, "#d8203a", 2) for x in (18, 33)]; t.line(14, 92, 46, 93, "#6a5a10")
    t.rect(0, 150, 256, 16, "#4ca7fc"); stitch(t, [(0, 153), (255, 153)], "#d8ecff", 5, 3); worn(t, 0, 0, 256, 132, 37, .3); messenger(t, "bag_pigeon", lambda t: worn(t, 0, 168, 256, 84, 38, .42))

def house():
    """The logo's colours and the logo itself."""
    t = cloth(256, 166, "#38e8ff", 402); H, D = "#ff3a9a", "#0f1830"
    t.rect(0, 0, 256, 8, H); t.rect(0, 11, 256, 2, H); t.rect(0, 126, 256, 5, H); t.rect(0, 134, 256, 2, H); t.rect(0, 142, 256, 24, "#18a8c8", mix=.8)
    for k, y in enumerate(range(24, 118, 7)): t.rect(0, y, 14 + (k * 37) % 23, 2, H); t.rect(242 - (k * 29) % 19, y + 3, 40, 2, H)                             # speed lines run off both edges
    def word(w, x, y, color): m = stencil(w); [t.mask(m, x + d, y + d, D) for d in (3, 2, 1)]; t.mask(m, x, y, color)
    word("ALLEY", 26, 20, H); word("KAT", 26, 63, H); word("2099", 160, 109, "#ffffff")
    cx, cy = 192, 84                                                              # the kat: spoked wheels for eyes
    for g, c in ((4, D), (0, H)):
        poly(t, [(cx - 29 - g, cy - 26 - g), (cx - 6, cy - 12 - g), (cx - 24 - g, cy + 6)], c); poly(t, [(cx + 29 + g, cy - 26 - g), (cx + 6, cy - 12 - g), (cx + 24 + g, cy + 6)], c); blob(t, cx, cy + 1, 28 + g, 19 + g, c)
    for s in (-1, 1): x = cx + s * 12; t.circle(x, cy, 8.5, D); t.circle(x, cy, 7, "#ffffff"); t.circle(x, cy, 5.5, D); [t.line(x, cy, x + np.cos(a) * 5, cy + np.sin(a) * 5, "#38e8ff") for a in np.arange(0, 6.2, np.pi / 3)]
    poly(t, [(cx - 3, cy + 9), (cx + 3, cy + 9), (cx, cy + 13)], D); [t.line(cx + s * 15, cy + 9 + k * 4, cx + s * 33, cy + 7 + k * 6, D) for s in (-1, 1) for k in (0, 1)]
    t.scratches(8, ["#a8f8ff", "#18b8d8"]); t.rect(0, 144, 256, 11, H); t.rect(0, 158, 256, 3, H)
    worn(t, 0, 0, 256, 132, 30, .18)
    def side(t):
        """The stripes off the front, carried round, with a seam to hold them."""
        x, y, w = 0, 168, 56; t.rect(x, y, w, 84, H); t.rect(x, 194, w, 11, "#38e8ff"); [t.rect(x, q, w, 2, "#38e8ff") for q in (190, 207)]; [stitch(t, [(x, q), (w - 1, q)], "#ff6cb4", 3, 2) for q in (184, 213)]
        t.rect(50, y, 1, 84, "#d82a80"); worn(t, 0, y, 256, 84, 31, .22)
    messenger(t, "bag_house", side)


# ------------------------------------------------------------ slings
def primary():
    t = cloth(128, 87, "#e0261e", 410); t.rect(0, 0, 128, 24, "#1e54d8"); t.rect(0, 24, 128, 4, "#ffd21e"); t.noise(4)
    t.rect(56, 0, 14, 87, INK); t.rect(57, 57, 12, 7, "#c6ccd4"); t.circle(98, 46, 13, "#ffd21e"); t.text("1", 99, 39, "#1e54d8", 2, center=True); t.rect(12, 38, 28, 16, "#ffffff"); t.text("ABC", 26, 43, "#e0261e", center=True); t.rect(0, 70, 128, 3, "#ffd21e")
    t.scratches(8, ["#a01810", "#ff6a5a"]); sling(t, "bag_abc")

def filthy():
    """Yellow once. No fenders, so the back wheel has drawn its line up the middle."""
    t = cloth(128, 87, "#f4c81e", 411); t.rect(0, 62, 128, 3, "#1e54d8"); t.rect(84, 18, 30, 16, "#1e54d8"); t.text("SF99", 87, 23, "#f4f0e0")
    t.rect(56, 0, 14, 87, INK); t.rect(57, 57, 12, 7, "#a8aeb4"); r = t.r; M = ("#4a3420", "#5e442a", "#33241a", "#6e5434")
    for _ in range(14): blob(t, r.integers(0, 128), r.integers(0, 87), r.integers(8, 22), r.integers(5, 12), "#8a6a30", r.uniform(0, 3), .22)                 # soaked in
    for _ in range(330):
        x = 63 + r.normal(0, 13); y = 87 - abs(r.normal(0, 40)); s = r.uniform(.6, 3.4) * (1 - abs(x - 63) / 90); blob(t, x, y, max(s, .7), max(s * r.uniform(1, 2.4), .8), M[r.integers(4)], r.normal(0, .3))
    for x, n in ((30, 22), (46, 30), (92, 26), (109, 15)): t.rect(x, 48, 2, n, M[1], mix=.8); blob(t, x + 1, 48 + n, 2, 2.5, M[0])                              # drips
    for k in range(4): blob(t, 14 + k * 5, 26 - (k in (1, 2)) * 3, 2, 6, "#2a2420", .15, .75)                                                                   # four greasy fingers
    blob(t, 21, 38, 9, 6, "#2a2420", 0, .55); sling(t, "bag_mud")

def office():
    """Somebody's work bag, until they stopped going to work."""
    O, G = "#ff7a1e", "#5a6068"; t = cloth(128, 87, "#cfd2d6", 412, 5); t.rect(0, 0, 128, 2, O)
    poly(t, [(0, 87), (0, 66), (56, 52), (56, 73), (30, 87)], O); poly(t, [(0, 61), (56, 47), (56, 49), (0, 63)], O)
    t.rect(4, 25, 120, 1, "#9aa0a8"); t.rect(4, 26, 120, 6, "#a8aeb6"); t.rect(4, 32, 120, 1, "#858b94"); t.rect(6, 28, 116, 2, "#3a3e46"); [t.rect(x, 28 + x // 2 % 2, 1, 1, "#d8dde4") for x in range(6, 122, 2)]      # the zip, in its tape, right under the bend
    t.rect(56, 0, 14, 87, G); t.rect(57, 57, 12, 7, O); [t.rect(x, 0, 1, 87, "#4a5058") for x in (58, 67)]                                                       # the strap goes over it
    t.rect(12, 27, 6, 4, "#c6ccd4"); t.rect(12, 30, 6, 1, "#7a828c"); t.rect(14, 31, 2, 3, "#3a3e46"); t.rect(13, 34, 4, 9, O); t.rect(13, 42, 4, 1, "#a8480c")      # slider, cord, pull: zipped shut, at the far end
    t.rect(78, 9, 34, 12, "#f4f6f8"); t.text("NO.1", 95, 12, G, center=True); worn(t, 0, 0, 128, 87, 33, .25)
    P = Tex(56, 35, "#26406e", alpha=0, seed=413); r = P.r; P.rect(5, 5, 46, 25, "#26406e", 255); P.a[5:30, 5:51, :3] += np.where((np.add.outer(np.arange(25), np.arange(46)) % 3 == 0)[..., None], 22, 0); P.noise(7)      # old jeans, cut with the wrong scissors
    frayed = lambda: ("#a8bcd8", "#e8eef6", "#5a78a8")[r.integers(3)]
    for k in range(5, 51):
        for y, d in ((5, -1), (29, 1)): n = r.integers(0, 4); c = frayed(); [P.rect(k + (q > 1) * r.integers(-1, 2), y + d * (q + 1), 1, 1, c, 255) for q in range(n)]
    for k in range(5, 30):
        for x, d in ((5, -1), (50, 1)): n = r.integers(0, 4); c = frayed(); [P.rect(x + d * (q + 1), k, 1, 1, c, 255) for q in range(n)]
    P.text("OUT OF", 28, 9, "#fff4dc", center=True); P.text("OFFICE", 28, 19, "#fff4dc", center=True); shade = Tex(56, 35, "#4a4e56", alpha=0); shade.a[..., 3] = P.a[..., 3]
    for k in range(9, 50, 7): [P.line(k + r.integers(-1, 2), y - 2, k + r.integers(-1, 2), y + 1, O, 1, 255) for y in (5, 30)]                                # by hand, in whatever thread there was
    for k in range(10, 28, 6): [P.line(x - 2, k + r.integers(-1, 2), x + 1, k + r.integers(-1, 2), O, 1, 255) for x in (5, 50)]
    sewn(t, 99, 52, -.12, shade); sewn(t, 98, 50, -.12, P)
    def side(t):
        x, y, w, h = 0, 84, 28, 42; t.rect(x, y, w, h, O); t.rect(x, 95, w, 7, G); [t.rect(x, q, w, 1, "#3e434a") for q in (94, 102)]; stitch(t, [(x, 98), (w - 1, 98)], "#aab0b8", 2, 2)
        t.rect(21, y, 1, h, "#a8480c"); stitch(t, [(19, y), (19, 125)], "#ffd0a0", 2, 2); worn(t, x, y, w, h, 34, .35)
    sling(t, "bag_grey", side)


# ------------------------------------------------------------ rolltops
def royal():
    """Electric royal blue all over. The red, which leans pink, is only trim: a band under the roll, one round the bottom, and the hearts."""
    B, D, R, W = "#2038e0", "#1526a0", "#d83450", "#f4f0ff"; t = cloth(128, 196, B, 420, 5)
    [t.rect(0, y, 128, 1, D) for y in (11, 22, 33)]; t.rect(0, 39, 128, 7, R); t.rect(0, 47, 128, 1, W)
    t.rect(0, 174, 128, 7, R); t.rect(0, 172, 128, 1, W); stitch(t, [(8, 54), (8, 164), (119, 164), (119, 54)], "#7a90ff", 4, 3)
    for k, who in enumerate(("10", "J", "Q", "K", "A")):                            # the hand, fanned out
        a = np.radians((k - 2) * 19); c, n = np.cos(a), np.sin(a); at = lambda x, y: (64 + x * c - y * n, 158 + x * n + y * c)
        card = lambda g: [at(x, y) for x, y in ((-12 - g, -66 - g), (12 + g, -66 - g), (12 + g, -30 + g), (-12 - g, -30 + g))]
        poly(t, card(1.5), INK); poly(t, card(0), W); x, y = at(-6 if k < 4 else 0, -59); t.text(who, x + 1, y - 3, INK, center=True)
        poly(t, [at((-6 if k < 4 else 0) + p * (1 if k < 4 else 1.7), -45 + q * (1 if k < 4 else 1.7)) for p, q in ((0, 6), (-5, 0), (-4, -4), (-1.5, -4), (0, -2), (1.5, -4), (4, -4), (5, 0))], R)
    t.text("ALWAYS FOLDS", 64, 147, W, center=True); t.scratches(8, ["#5a70ff", D])
    flat = t.a[..., :3]; red = (flat[..., 0] > 150) & (flat[..., 1] < 100) & (flat[..., 2] < 130); print("bag_royal: %.0f%% red" % (red.mean() * 100)); rolltop(t, "bag_royal")

def pixels():
    """Pixel camouflage with blaze orange pulls: hidden, but not from the person who owns it."""
    t = Tex(128, 196, "#6e7048", seed=421); r = t.r
    for c, n, big in (("#3c4a30", 46, 5), ("#a89a6a", 34, 4), ("#22281e", 26, 4), ("#6e7048", 20, 3)):
        for _ in range(n):
            x, y = r.integers(-4, 32) * 4, r.integers(-2, 49) * 4
            for _ in range(big * 3): t.rect(x, y, 4 * r.integers(1, 4), 4, c); x += r.integers(-2, 3) * 4; y += r.integers(-1, 2) * 4
    t.noise(6); [t.rect(0, y, 128, 1, "#1a1e16") for y in (11, 22, 33, 46)]; t.rect(0, 190, 128, 6, "#1a1e16")
    for x in (24, 98): t.rect(x, 48, 6, 142, "#2a3022"); t.rect(x - 1, 96, 8, 8, "#17171c"); t.rect(x + 1, 104, 4, 20, "#ff6a1e")
    t.rect(40, 122, 48, 34, "#50583a"); t.rect(40, 122, 48, 2, "#1a1e16"); t.rect(40, 122, 2, 34, "#1a1e16"); t.rect(86, 122, 2, 34, "#1a1e16"); t.rect(60, 130, 8, 14, "#ff6a1e"); rolltop(t, "bag_pixel")

def thanks():
    """The corner shop's plastic bag, in a heavier plastic."""
    R = "#d8202c"; t = Tex(128, 196, "#f2f2ee", seed=422).noise(4); r = t.r
    for _ in range(26): x, y = r.integers(0, 128), r.integers(0, 196); t.line(x, y, x + r.integers(-14, 15), y + r.integers(8, 30), ("#d8dade", "#ffffff")[r.integers(2)])       # creases
    [t.rect(0, y, 128, 1, "#b8bcc4") for y in (11, 22, 33, 46)]
    t.text("THANK YOU", 64, 78, R, 2, center=True); t.text("THANK YOU", 64, 97, R, 2, center=True); t.text("THANK YOU", 64, 116, R, 2, center=True); t.text("HAVE A NICE DAY", 64, 139, R, 1, center=True)
    for c in (24, 104):                                                          # one either side of the buckle
        t.circle(c, 61, 10, R); t.circle(c, 61, 8, "#f2f2ee"); [t.rect(x, 56, 2, 5, R) for x in (c - 4, c + 3)]; [t.circle(c + np.cos(a) * 5, 61 + np.sin(a) * 4.5, .9, R) for a in np.linspace(.3, 2.85, 12)]
    t.rect(0, 152, 128, 2, R); t.rect(0, 156, 128, 1, R); rolltop(t, "bag_thanks")

# ------------------------------------------------------------ the one from school, see backpack() in gear_models.py
def school(name, G, sun, rain, B, light, dark, thread, seed, art):
    """Nylon that has been to a lot of classes, on a suede bottom that has been on a lot of floors. 256 x 256: 0-191 across the front, its middle at 96, 192-255 the sides. The pocket starts at row 121, the suede at 161, the dog ends at 48."""
    t = Tex(256, 256, G, seed=seed).noise(6).noise(6, 4); t.a[:, ::3, :3] *= .97; r = np.random.default_rng(seed)
    for _ in range(26): blob(t, r.integers(0, 256), r.integers(0, 156), r.uniform(8, 26), r.uniform(6, 16), sun if r.uniform() < .6 else rain, r.uniform(0, 3), .14)
    t.rect(0, 161, 256, 95, B, mix=.93); [blob(t, r.integers(0, 256), r.integers(166, 256), r.uniform(2, 7), r.uniform(1, 3), c, r.uniform(-.4, .4), .16) for c in (dark, light) * 60]
    t.rect(0, 160, 256, 2, dark); stitch(t, [(0, 166), (255, 166)], thread, 5, 3, 2); t.scratches(18, [light, dark], 9); art(t); t.shade_v(1.06, .92); t.save(os.path.join(ROOT, "textures", name + ".png"))

def patch(t, x, y, w, h, face, edge, thread=None):
    """Sewn on: its shadow, its border, its cloth."""
    t.rect(x + 2, y + 3, w, h, "#000000", mix=.35); t.rect(x, y, w, h, edge); t.rect(x + 2, y + 2, w - 4, h - 4, face)
    if thread: stitch(t, [(x + 3, y + 3), (x + w - 5, y + 3), (x + w - 5, y + h - 5), (x + 3, y + h - 5), (x + 3, y + 3)], thread, 3, 2)
def badge(t, x, y, r, face, edge): blob(t, x + 2, y + 3, r + 1, r + 1, "#000000", mix=.35); t.circle(x, y, r, edge); return blob(t, x, y, r - 2.5, r - 2.5, face)
def heart(t, x, y, k, c): poly(t, [(x, y + 6 * k), (x - 6 * k, y - k), (x - 5 * k, y - 4 * k), (x - 2 * k, y - 4 * k), (x, y - 2 * k), (x + 2 * k, y - 4 * k), (x + 5 * k, y - 4 * k), (x + 6 * k, y - k)], c)
def smiley(t, x, y): pin(t, x, y, 11, "#ffd21e"); [t.rect(x + k, y - 5, 2, 5, INK) for k in (-5, 3)]; [t.circle(x + np.cos(a) * 6, y + np.sin(a) * 5, 1, INK) for a in np.linspace(.35, 2.8, 12)]

def enzo(t):
    patch(t, 66, 58, 60, 36, "#8a5630", "#5c341a", "#d8b47a"); t.text("ENZO", 97, 70, "#3a1e0c", 2, center=True); t.text("ENZO", 96, 69, "#4a2812", 2, center=True)      # burned into the leather
    smiley(t, 50, 141); pin(t, 76, 146, 8, "#e8442c"); poly(t, [(79, 139), (71, 147), (75, 147), (73, 153), (81, 145), (77, 145)], "#ffffff")
def rusty(t):
    m = badge(t, 106, 80, 23, "#ff9a3a", "#f4ecd8"); yy, xx = np.mgrid[0:256, 0:256]                                                                  # somebody's national park
    for y, c in ((71, "#ff7a4a"), (78, "#e8447c")): t.a[m & (yy >= y), :3] = rgb(c)
    t.circle(106, 76, 8, "#ffe83a"); [t.a.__setitem__((m & (yy - 72 - q > abs(xx - x) * k), slice(0, 3)), rgb(c)) for x, q, k, c in ((96, 4, .9, "#6a2a5c"), (115, 8, .8, "#4a1c48"))]; t.a[m & (yy > 94), :3] = rgb("#2a1030")
    pin(t, 48, 142, 10, "#ff3a9a"); poly(t, [(51, 133), (42, 144), (47, 144), (45, 152), (54, 141), (49, 141)], "#ffffff"); pin(t, 73, 146, 9, "#17171c"); t.text("99", 73, 143, "#38e8ff", center=True)
    patch(t, 94, 130, 52, 21, "#f4ecd8", "#d8442c"); t.text("RUSTY", 120, 137, "#d8442c", center=True)
def biscuit(t):
    patch(t, 78, 62, 58, 30, "#2a62b8", "#f4ecd8"); [t.circle(x, y, 5, "#f8f2e4") for x in (92, 122) for y in (73, 81)]; t.rect(92, 73, 30, 9, "#f8f2e4")      # a bone, for reference
    badge(t, 52, 142, 12, "#f4ecd8", "#e8a02c"); heart(t, 52, 141, 1.2, "#e0344c"); pin(t, 77, 146, 8, "#2ac86a"); t.line(73, 146, 76, 149, "#ffffff", 2); t.line(76, 149, 81, 142, "#ffffff", 2)
    patch(t, 98, 128, 44, 26, "#f4ecd8", "#17171c"); [t.rect(100 + 5 * i, 130 + 5 * k, 5, 5 if k < 4 else 2, INK) for i in range(8) for k in range(5) if (i + k) % 2]                              # chequers: finished something once
def domino(t):
    patch(t, 88, 57, 38, 46, "#17171c", "#f4ecd8"); t.rect(93, 79, 28, 2, "#f4ecd8"); [t.circle(x, y, 2.8, "#f4ecd8") for x, y in ((98, 64), (107, 69), (116, 74), (98, 87), (116, 87), (98, 97), (116, 97))]      # three and four
    x, y = 53, 141; badge(t, x, y, 13, "#38e8ff", "#17171c"); poly(t, [(x - 8, y - 9), (x - 1, y - 4), (x - 7, y + 2)], "#ff3a9a"); poly(t, [(x + 8, y - 9), (x + 1, y - 4), (x + 7, y + 2)], "#ff3a9a"); blob(t, x, y + 1, 8, 6, "#ff3a9a"); [t.rect(x + k, y - 1, 2, 3, INK) for k in (-4, 3)]      # a cat. They have talked about it
    pin(t, 80, 146, 8, "#e8442c"); heart(t, 80, 146, .8, "#ffffff"); patch(t, 98, 131, 46, 20, "#ff3a9a", "#17171c"); t.text("GOOD?", 121, 138, "#ffffff", center=True)
def packs():
    school("bag_pack", "#2f5238", "#58735a", "#223c2a", "#7c4a28", "#9a6440", "#5c341a", "#d8b47a", 420, enzo)
    school("bag_pack_teal", "#1f6470", "#4a8a90", "#164a56", "#a06c3c", "#c08c58", "#7a4c26", "#f0d8a0", 430, rusty)
    school("bag_pack_wine", "#7a2438", "#a04a58", "#581828", "#4a382e", "#685244", "#30241e", "#d8b47a", 431, biscuit)
    school("bag_pack_gold", "#d8981c", "#ecb84c", "#b0741a", "#3a3a42", "#56565e", "#24242a", "#f4ecd8", 432, domino)

def fur():
    """A white dog; the others are dyed. The second sheet is loose curls with air between them, worn over the first."""
    r = np.random.default_rng(11); t = Tex(64, 64, "#f2eee6", seed=421)
    for _ in range(150): x, y, k = r.uniform(0, 64), r.uniform(0, 64), r.uniform(2, 4.5); c = ("#dcd4c6", "#ffffff", "#e8e0d2")[r.integers(3)]; [t.circle((x + k * np.cos(a)) % 64, (y + k * np.sin(a)) % 64, .9, c) for a in np.linspace(0, r.uniform(2.5, 5), 12)]
    t.noise(3); t.save(os.path.join(ROOT, "textures", "dogfur.png"))
    t = Tex(64, 64, "#fbf8f2", alpha=0, seed=422)
    for _ in range(170):
        x, y, k, a0 = r.uniform(0, 64), r.uniform(0, 64), r.uniform(1.5, 4), r.uniform(0, 6); c = ("#e6dfd2", "#ffffff", "#f4efe6", "#ffffff")[r.integers(4)]
        for a in np.linspace(a0, a0 + r.uniform(2.5, 5), 16):
            i, j = int(x + k * np.cos(a)) % 64, int(y + k * np.sin(a)) % 64; t.a[j, i, :3] = rgb(c); t.a[j, i, 3] = 255
    m = t.a[..., 3] > 0; print("cut_dogfuzz: %.0f%% covered" % (m.mean() * 100)); t.save(os.path.join(ROOT, "textures", "cut_dogfuzz.png"))
    yy, xx = np.mgrid[0:64, 0:64]; w = np.abs((xx + 5 * np.sin(yy * np.pi / 16) + 3 * np.sin(yy * np.pi / 32 + 2)) % 32 - 16) < 3.2                                   # black, and white where the light got in: streaks from top to bottom
    k = t.a[..., :3] / 255; t.a[..., :3] = k * np.where(w[..., None], rgb("#f4f0ea"), rgb("#3a343e")); t.save(os.path.join(ROOT, "textures", "cut_dogstreak.png"))


def build():
    for fn in (packs, fur, grape, pigeon, house, primary, filthy, office, royal, pixels, thanks): fn()
