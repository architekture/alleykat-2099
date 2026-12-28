"""Textures for the tops that came with 0.3. Imported by make_textures.py; the first ones (shirt, tank, jersey) are painted there.
A torso is 256 x 128 and wraps right round: x = 128 is the chest, 64 and 192 the sides, 0 the spine. y = 0 is the collar. From straight ahead you see about 100 across,
and words read well up to 78. Every top <name> has its sleeves in <name>_arm: 64 wide, x = 32 is the front of the arm. A tank top has its shoulder straps there."""
import os
import numpy as np
from texlib import Tex, text_mask, rgb
from bags_tex import blob, poly, stitch, INK

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
CREAM = "#ece4cc"
def out(t, name): t.save(os.path.join(ROOT, "textures", name + ".png"))
def dark(c, k=.72): return "#%02x%02x%02x" % tuple(int(min(255, v * k)) for v in rgb(c))


# ------------------------------------------------------------ cloth and print
def cloth(color, seed, w=256, h=128, weave=6): return Tex(w, h, color, seed=seed).noise(weave).noise(5, 2)

def folds(t, amount=.05):
    """Long soft creases, and a little shade under the arms."""
    x = np.arange(t.w) / t.w * 2 * np.pi; y = np.arange(t.h)[:, None] / t.h
    t.a[..., :3] *= (1 + amount * np.sin(x * 9 + 3 * np.sin(y * 5)) * y - amount * 1.6 * np.abs(np.sin(x)) ** 6)[..., None]; return t

def say(t, s, cx, y, color, sx=1, sy=1, bold=False, arch=0.0, edge=None):
    """Words, centred on cx. Letters one pixel wide are never bold, they would clog. arch: how many pixels the ends hang below the middle."""
    m = text_mask(s).repeat(sy, 0).repeat(sx, 1)
    if bold and sx > 1: m = np.pad(m, ((0, 0), (0, 1))); m[:, 1:] |= m[:, :-1].copy()
    h, w = m.shape
    for c, off in ([(edge, o) for o in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1))] if edge else []) + [(color, (0, 0))]:
        for j, i in zip(*np.nonzero(m)):
            yy = int(round(y + j + off[1] + arch * ((i - w / 2) / (w / 2)) ** 2)); xx = int(cx - w // 2 + i + off[0]) % t.w
            if 0 <= yy < t.h: t.a[yy, xx, :3] = rgb(c)
    return t

def spine(t, draw):
    """Draw on the back as if it were the chest."""
    t.a = np.roll(t.a, t.w // 2, 1); draw(t); t.a = np.roll(t.a, -(t.w // 2), 1); return t

def printed(t, draw, keep=.88, worn=.07):
    """A screen print that has been through the wash: cloth shows through all of it a bit, and in cracks and flakes completely."""
    before = t.a.copy(); draw(t); new = np.abs(t.a - before).max(2) > .5; r = t.r
    big = r.uniform(0, 1, (t.h // 8 + 2, t.w // 8 + 2)).repeat(8, 0).repeat(8, 1)[:t.h, :t.w]; fine = r.uniform(0, 1, (t.h, t.w))
    k = np.where(fine < worn * 2 * big, .22, keep - .22 * big); k = np.where(new, k, 0)[..., None]
    t.a = before * (1 - k) + t.a * k; return t

def tee(name, color, seed, front=None, rear=None, neck=None, arms=None, hem=None, **wear):
    """arms: colour of the sleeves, if another one."""
    t = folds(cloth(color, seed)); neck = neck or dark(color, .82)
    if front: printed(t, front, **wear)
    if rear: spine(t, lambda s: printed(s, rear, **wear))
    t.rect(0, 0, 256, 5, neck).rect(0, 5, 256, 1, dark(neck, .7)); t.rect(0, 123, 256, 1, hem or dark(color, .8)); t.shade_v(1.05, .84); out(t, name)
    a = cloth(arms or color, seed + 500, 64, 48); a.rect(0, 43, 64, 1, dark(arms or color, .75)); a.shade_v(1.08, .86); out(a, name + "_arm")


# ------------------------------------------------------------ bands
def skull_wheel(t, cx, cy, c):
    t.circle(cx, cy, 11, c, 9)
    for a in np.arange(0, np.pi, np.pi / 6):
        t.line(cx - np.cos(a) * 9, cy - np.sin(a) * 9, cx + np.cos(a) * 9, cy + np.sin(a) * 9, "#777777")
    t.circle(cx, cy - 1, 6, c); t.rect(cx - 3, cy + 4, 6, 3, c)
    t.rect(cx - 4, cy - 2, 3, 3, "#101010"); t.rect(cx + 1, cy - 2, 3, 3, "#101010")
    for i in (-2, 0, 2): t.rect(cx + i, cy + 5, 1, 2, "#101010")

def dead_spokes():
    """The one that was always there. The back print now fits on the back."""
    ink = "#e8e4d4"; t = Tex(128, 64, "#1b1b20", seed=3).noise(7).noise(6, 4)
    t.text("DEAD", 64, 8, ink, 1, center=True); skull_wheel(t, 64, 28, ink); t.text("SPOKES", 64, 42, ink, 1, center=True)
    for i, w in enumerate(("TOUR", "2099", "AUSTIN", "HOUSTON", "MARFA")): say(t, w, 0, 10 + i * 9, ink)
    t.rect(0, 0, 128, 2, ink, mix=.35).shade_v(1.08, .8); out(t, "shirt")

def tire(t, cx, cy, r, ink, bg):
    """A wheel locked solid, with the flat spot it has just worn."""
    for a in np.arange(0, 2 * np.pi, .21): blob(t, cx + np.cos(a) * r, cy + np.sin(a) * r, 2.6, 2.6, ink)                          # knobs
    t.circle(cx, cy, r + .5, ink, r - 6); t.circle(cx, cy, r - 8, ink, r - 9.4); t.circle(cx, cy, 3, ink)
    for a in np.arange(.2, 6.3, np.pi / 6): t.line(cx + np.cos(a) * 3, cy + np.sin(a) * 3, cx + np.cos(a) * (r - 9), cy + np.sin(a) * (r - 9), ink)
    t.rect(cx - 13, cy + r - 2, 27, 6, bg)

def skid():
    gold, red = "#e8b83c", "#6a1c28"
    def front(t):
        say(t, "SKID", 128, 17, gold, 2, 2, arch=3); tire(t, 128, 59, 23, gold, red)
        t.rect(80, 80, 60, 5, gold); r = t.r                                      # rubber left on the road, breaking up towards the end
        for _ in range(150): x = int(80 + r.beta(1, 3) * 60); t.rect(x, 80 + r.integers(0, 5), r.integers(1, 5), 1, red)
        [t.line(143 + k * 5, 78 - k * 6, 149 + k * 6, 72 - k * 7, gold, 2) for k in range(3)]                                       # smoke, sort of
        say(t, "PATCH", 128, 90, gold, 2, 2)
    def rear(t): say(t, "I WOULD STOP", 128, 28, gold, 1, 2); say(t, "BUT", 128, 48, gold, 1, 2); say(t, "I CAN'T", 128, 68, gold, 2, 2); t.rect(92, 88, 74, 3, gold); [t.rect(92 + k * 9, 88, 3 + k // 2, 3, red) for k in range(3, 9)]
    tee("shirt_c", red, 300, front, rear, neck="#a87c30", keep=.9)


# ------------------------------------------------------------ cities
def tucson():
    G, S = "#2f6a48", "#e0683a"
    def front(t):
        t.circle(128, 50, 29, S); [t.rect(96, 56 + k * 5, 64, 1 + k // 2, "#dfc9a0") for k in range(5)]                              # sun going down in slices
        def limb(x0, y0, x1, y1, r): [blob(t, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, r, r, G) for k in np.linspace(0, 1, 24)]
        limb(128, 27, 128, 78, 6); limb(110, 58, 126, 58, 4); limb(110, 42, 110, 57, 4.2); limb(130, 50, 146, 50, 4); limb(146, 33, 146, 49, 4.2)
        for x, a, b in ((126, 25, 78), (130, 25, 78), (110, 41, 56), (146, 32, 48)): stitch(t, [(x, a), (x, b)], "#8fbf7a", 2, 2)
        blob(t, 128, 21, 3, 2, "#fff2d0"); blob(t, 146, 28, 2, 1.6, "#fff2d0"); t.rect(94, 78, 69, 2, "#7a4a34")
        say(t, "HOTTER THAN", 128, 83, "#8a2e20", 1, 2, bold=True); say(t, "YOUR MOM", 128, 100, "#8a2e20", 1, 2, bold=True)
    def rear(t): say(t, "TUCSON", 128, 30, "#8a2e20", 2, 2, arch=5); say(t, "A DRY JOKE", 128, 56, "#8a2e20")
    tee("shirt_tucson", "#dfc9a0", 301, front, rear, neck="#b8683e")

def austin():
    B = "#33201c"
    def front(t):
        say(t, "AUSTIN", 128, 17, CREAM, 2, 2)
        cx, cy = 128, 50
        for s in (-1, 1):                                                         # bat, on its way back from the truck
            poly(t, [(cx, cy - 6), (cx + s * 14, cy - 13), (cx + s * 25, cy - 16), (cx + s * 41, cy - 7), (cx + s * 45, cy + 11), (cx + s * 36, cy + 4), (cx + s * 30, cy + 12), (cx + s * 21, cy + 4), (cx + s * 13, cy + 11), (cx, cy + 9)], B)
            [t.line(cx + s * 23, cy - 13, cx + s * a, cy + b, "#7a4430") for a, b in ((36, 3), (30, 10), (21, 3))]; poly(t, [(cx + s * 2, cy - 11), (cx + s * 9, cy - 21), (cx + s * 9, cy - 7)], B)
        blob(t, cx, cy + 3, 8, 12, B); blob(t, cx, cy - 7, 9, 8, B); [t.circle(cx + s * 3.5, cy - 8, 2.2, "#fff2d0") for s in (-1, 1)]; [t.circle(cx + s * 3, cy - 7.5, 1, B) for s in (-1, 1)]; [t.rect(cx + x, cy - 2, 1, 3, "#fff2d0") for x in (-3, 2)]
        blob(t, cx, cy + 16, 14, 9, "#4c9a4a"); [blob(t, cx + x, cy + 9, 3, 3, c) for x, c in ((-10, "#d8402c"), (-4, "#8ac850"), (3, "#d8402c"), (9, "#8ac850"))]
        blob(t, cx, cy + 18, 14, 9, "#f0c048"); t.rect(cx - 15, cy + 22, 31, 8, "#b4643a"); [t.rect(cx + x, cy + y, 2, 1, "#c08828") for x, y in ((-7, 15), (2, 13), (6, 18), (-2, 19))]
        say(t, "IS FULL.", 128, 77, CREAM, 1, 2, bold=True); say(t, "TRY DALLAS", 128, 95, CREAM, 1, 2, bold=True)
    tee("shirt_austin", "#b4643a", 302, front)

def barcelona():
    C = ("#e0503c", "#f0b83c", "#3a9ad0", "#4cae6a", "#f4ead0", "#e8804a", "#2c5a9a")
    def front(t):
        m = np.zeros((t.h, t.w), bool); keep = t.a.copy()                         # lizard seen from above, in broken tiles
        def limb(pts, r0, r1):
            n = 0; L = sum(np.hypot(c - a, d - b) for (a, b), (c, d) in zip(pts, pts[1:]))
            for (a, b), (c, d) in zip(pts, pts[1:]):
                q = np.hypot(c - a, d - b)
                for k in np.linspace(0, 1, 14): e = r0 + (r1 - r0) * (n + q * k) / L; m[blob(t, a + (c - a) * k, b + (d - b) * k, e, e, C[0])] = True
                n += q
        limb([(118, 54), (106, 55), (97, 52), (91, 45), (92, 37), (99, 34), (103, 39)], 7, 1.6); m |= blob(t, 129, 53, 18, 9.5, C[0]); limb([(142, 53), (152, 53)], 6.5, 6.5); m |= blob(t, 159, 53, 11, 8.5, C[0]); m |= blob(t, 167, 53, 6, 5, C[0])
        for s in (-1, 1):
            for x, k in ((142, 1), (118, -1)):
                limb([(x, 53 + s * 6), (x - k * 2, 53 + s * 16), (x + k * 7, 53 + s * 22)], 3.6, 2.6)
                for a in (-.7, 0, .7): limb([(x + k * 7, 53 + s * 22), (x + k * (7 + 7 * np.cos(a)), 53 + s * 22 + 7 * np.sin(a))], 1.5, 1.5)
        r = np.random.default_rng(9); p = r.uniform([80, 15], [184, 90], (190, 2)); yy, xx = np.mgrid[0:t.h, 0:t.w]; d = np.hypot(xx[..., None] - p[:, 0], yy[..., None] - p[:, 1]); o = np.sort(d, 2)
        tile = np.array([rgb(C[i % 7]) for i in range(190)])[d.argmin(2)]; tile[o[..., 1] - o[..., 0] < .9] = rgb("#28344a"); t.a = keep; t.a[m, :3] = tile[m]
        [t.circle(162, 53 + s * 5.5, 2.8, CREAM) and t.circle(163, 53 + s * 5.5, 1.5, INK) for s in (-1, 1)]
        say(t, "MY WALLET", 128, 13, CREAM); say(t, "LIVES IN", 128, 86, CREAM); say(t, "BARCELONA", 128, 98, CREAM, 1, 2, bold=True)
    tee("shirt_barca", "#5c86a8", 303, front, lambda t: say(t, "SO DOES", 128, 34, CREAM, 1, 2) and say(t, "MY PHONE", 128, 52, CREAM, 1, 2))

EAST = """.....#.....
###########
.....#.....
.#########.
.#...#...#.
.#########.
.#...#...#.
.#########.
...#.#.#...
..#..#..#..
##...#...##"""
CAPITAL = """.....#.....
###########
...........
..#######..
..#.....#..
..#######..
.....#.....
..#..#..#..
.#...#...#.
#....#....#
....##....."""

def tokyo():
    R = "#d84434"
    def front(t):
        t.circle(128, 47, 31, R)
        poly(t, [(108, 33), (112, 24), (144, 24), (148, 33), (148, 72), (108, 72)], CREAM); t.rect(111, 30, 34, 19, "#28304a"); t.rect(127, 30, 2, 19, CREAM); poly(t, [(113, 32), (120, 32), (114, 46), (113, 46)], "#7c8cb0")      # front of the train
        t.rect(108, 53, 41, 5, "#6aa84a"); [t.circle(x, 64, 3, "#f8d868") for x in (115, 141)]; t.rect(121, 24, 14, 5, "#28304a"); t.rect(123, 26, 10, 1, "#f8a83c"); t.rect(108, 72, 41, 3, "#28304a")
        [t.line(x, 76, 128 + (x - 128) * 1.9, 83, CREAM, 2) for x in (116, 140)]; [t.rect(128 - w, y, 2 * w + 1, 1, CREAM) for w, y in ((16, 78), (20, 81))]
        say(t, "LAST TRAIN", 128, 87, CREAM, 1, 2, bold=True); say(t, "WAS AT 12:09", 128, 105, CREAM)
    def rear(t):
        for rows, y in ((EAST, 24), (CAPITAL, 62)):
            m = np.array([[c == "#" for c in r] for r in rows.split("\n")]).repeat(3, 0).repeat(3, 1); t.mask(m, 112, y, CREAM)
    tee("shirt_tokyo", "#3c4a70", 304, front, rear)

def nyc():
    Y = "#f0b428"
    def front(t):
        say(t, "I'M RIDIN'", 128, 12, CREAM, 1, 2, bold=True)
        poly(t, [(99, 52), (107, 36), (149, 36), (157, 52)], Y); poly(t, [(105, 51), (111, 39), (145, 39), (151, 51)], "#2a3444"); poly(t, [(112, 50), (117, 40), (124, 40), (118, 50)], "#8a9cb4")                              # cab, much too close
        t.rect(115, 28, 27, 9, CREAM); say(t, "TAXI", 129, 29, INK); t.rect(92, 52, 73, 20, Y); t.rect(92, 60, 73, 2, "#b87c18"); t.rect(110, 55, 37, 9, "#3a3a40"); [t.rect(112 + k * 4, 56, 2, 7, "#b8bcc4") for k in range(9)]
        [t.circle(x, 59, 5, "#fff6d8") for x in (100, 157)]; t.rect(88, 68, 81, 6, "#c8ccd4"); [t.rect(x, 74, 11, 8, INK) for x in (94, 152)]; t.rect(114, 66, 29, 10, "#f4e8a8"); say(t, "2 L8", 129, 68, INK)
        say(t, "HERE!", 128, 86, CREAM, 2, 2, bold=True)
    tee("shirt_nyc", "#6c5a78", 305, front)

def sf():
    def front(t):
        D = "#34485a"; poly(t, [(82, 86), (174, 86), (174, 28)], D); t.line(82, 86, 174, 28, CREAM, 2)
        for k, c in enumerate(("#e89a8a", "#f0d08a", "#9ac8b0", "#d8a0c8")):                                                        # painted ladies, up the hill
            x = 100 + k * 18; y = 86 - (x - 82) * 58 / 92; t.rect(x, y - 21, 14, 25, c); poly(t, [(x - 1, y - 21), (x + 7, y - 30), (x + 15, y - 21)], dark(c, .6)); t.rect(x + 2, y - 17, 4, 6, D); t.rect(x + 8, y - 17, 4, 6, D); t.rect(x + 5, y - 7, 4, 9, CREAM); t.line(x - 1, y + 4, x + 14, y - 5, CREAM, 2)
        for cx, cy in ((86, 79), (98, 72)): t.circle(cx, cy, 5.5, "#c83a2c", 4)
        t.line(86, 79, 90, 69, "#c83a2c"); t.line(90, 69, 97, 65, "#c83a2c"); t.line(97, 65, 98, 72, "#c83a2c"); t.line(88, 67, 94, 59, "#c83a2c", 3); t.circle(97, 56, 3, "#c83a2c")
        for y, x0, x1 in ((24, 88, 126), (28, 80, 118), (40, 78, 102), (33, 100, 140)): t.rect(x0, y, x1 - x0, 2, "#eef2f2")          # fog
        say(t, "WHAT HILL?", 128, 91, "#c83a2c", 1, 2, bold=True); say(t, "SAN FRANCISCO", 128, 108, D)
    tee("shirt_sf", "#a9bcc0", 306, front)


# ------------------------------------------------------------ bike polo
def mallets(t, cx, cy, L, wood, head, w=3):
    for s in (-1, 1): t.line(cx - s * L, cy - L * .9, cx + s * L, cy + L * .9, wood, w); a = (cx + s * L, cy + L * .9); poly(t, [(a[0] + p * s, a[1] + q) for p, q in ((-12, 3), (6, -13), (12, -6), (-6, 10))], head); t.line(cx - s * L, cy - L * .9, cx - s * (L - 9), cy - L * .9 + 8, head, w + 1)

def polo():
    def front(t):
        say(t, "BIKE POLO", 128, 18, CREAM, 1, 2, bold=True, arch=5); mallets(t, 128, 58, 24, CREAM, "#2c4a34"); t.circle(128, 44, 6, "#f08a3c"); t.circle(126, 42, 1.6, "#ffe0b0")
        say(t, "HORSES", 128, 90, CREAM, 1, 1, bold=True); say(t, "COST EXTRA", 128, 100, CREAM, 1, 1, bold=True)
    tee("shirt_polo", "#6f9470", 307, front, lambda t: say(t, "3", 128, 30, CREAM, 5, 5) and say(t, "ON 3 ON 2", 128, 72, CREAM, 1, 2) and say(t, "WHEELS", 128, 89, CREAM, 1, 2), worn=.10)

def feet():
    def front(t):
        S = "#f0dcc8"; say(t, "NO FEET", 128, 15, S, 1, 2, bold=True); t.circle(128, 59, 27, S, 22)
        poly(t, [(117, 40), (131, 40), (132, 54), (146, 62), (148, 70), (112, 70), (113, 52)], S); t.rect(111, 71, 38, 4, "#e8a03c"); t.rect(117, 44, 14, 2, "#a4505e"); [t.line(128 + k * 5, 53 + k * 3, 133 + k * 5, 50 + k * 3, "#a4505e") for k in range(3)]      # sneaker
        for k in np.linspace(-1, 1, 90): blob(t, 128 + k * 17, 59 + k * 17, 2.2, 2.2, "#e8a03c")
        say(t, "TOUCH DOWN,", 128, 91, S, 1, 1, bold=True); say(t, "TAP OUT", 128, 101, S, 1, 1, bold=True)
    tee("shirt_feet", "#a4505e", 308, front, worn=.10)


# ------------------------------------------------------------ plain, striped, little league
def plain():
    for name, c, s in (("shirt_white", "#dcdad2", 310), ("shirt_black", "#2a2a31", 311), ("shirt_teal", "#5f8c8a", 312)): tee(name, c, s)

def striped(name, seed, bands, neck):
    """bands: [colour, height], repeated all the way down and across the sleeves."""
    def paint(t, y):
        while y < t.h:
            for c, h in bands: t.rect(0, y, t.w, h, c); y += h
    t = Tex(256, 128, bands[0][0], seed=seed); paint(t, 3); t.noise(6).noise(5, 2); folds(t); t.rect(0, 0, 256, 5, neck).rect(0, 5, 256, 1, dark(neck, .7)); t.rect(0, 123, 256, 1, INK, mix=.2); t.shade_v(1.05, .84); out(t, name)
    a = Tex(64, 48, bands[0][0], seed=seed + 500); paint(a, -4); a.noise(6).noise(5, 2); a.rect(0, 43, 64, 1, INK, mix=.25); a.shade_v(1.08, .86); out(a, name + "_arm")

def stripes():
    striped("shirt_couch", 313, (("#e2cfa2", 7), ("#b8562c", 8), ("#e2cfa2", 3), ("#d89a34", 8), ("#6c4430", 5), ("#3f7f7c", 7)), "#6c4430")
    striped("shirt_popsicle", 314, (("#f2ece0", 6), ("#ec5a7c", 6), ("#f2ece0", 6), ("#f4bc4c", 6), ("#f2ece0", 6), ("#4cb4c4", 6), ("#f2ece0", 6), ("#8c78c8", 6)), "#ec5a7c")

def league():
    """From the thrift store. Somebody's kid sat on a bench in these."""
    N = "#28408c"
    def lug(t):
        say(t, "LUG", 128, 22, N, 2, 2, bold=True); say(t, "NUTS", 128, 40, N, 2, 2, bold=True); poly(t, [(100, 60), (160, 55), (164, 59), (104, 64)], N)                          # tail under the name
        m = [(128 + np.cos(a) * 12, 80 + np.sin(a) * 12) for a in np.arange(0, 6.2, np.pi / 3)]; poly(t, m, N); t.circle(128, 80, 6, "#cfc8b4")
    tee("shirt_lug", "#cfc8b4", 315, lug, lambda t: say(t, "B. WARMER", 128, 22, N, 1, 2, bold=True) and say(t, "99", 128, 46, N, 5, 6, edge="#f4f0e4"), neck=N, arms=N, worn=.11)
    G = "#2c6440"
    def sal(t): say(t, "SAL'S", 128, 24, G, 2, 2, bold=True, arch=3); say(t, "SEPTIC", 128, 44, G, 2, 2, bold=True); t.rect(92, 64, 73, 2, G); say(t, "#1 IN #2", 128, 72, G, 1, 2)
    tee("shirt_sal", "#dcb04c", 316, sal, lambda t: say(t, "WHIFF", 128, 22, G, 1, 2, bold=True) and say(t, "OO", 128, 46, G, 5, 6, edge="#f4ecd0"), neck=G, arms=G, worn=.11)


# ------------------------------------------------------------ tank tops. Alpha 0 = skin
def tank(name, color, seed, front=None, trim=None, rib=0, after=None):
    t = cloth(color, seed); c = rgb(color)
    if rib: [t.rect(x, 0, 1, 128, dark(color, .9)) for x in range(0, 256, rib)]
    folds(t)
    if front: printed(t, front)
    t.rect(0, 122, 256, 1, dark(color, .8)); t.shade_v(1.04, .86)
    if after: after(t)
    for cx, cy, r in ((64, 12, 28), (192, 12, 28), (128, -2, 30), (0, -6, 24), (256, -6, 24)): t.circle(cx, cy, r, trim or dark(color, .78)); 
    for cx, cy, r in ((64, 12, 28), (192, 12, 28), (128, -2, 30), (0, -6, 24), (256, -6, 24)): t.circle(cx, cy, r - 2.4, color, alpha=0)
    out(t, name)
    t = cloth(color, seed, 16, 16); [t.rect(0, y, 16, 1, dark(color, .9)) for y in range(4, 13, 4) if rib]; [t.rect(0, y, 16, 3, trim or dark(color, .78)) for y in (0, 13)]; out(t, name + "_arm")      # over the shoulder, lengthwise

def tanks():
    tank("tank_black", "#26262c", 320, rib=4); tank("tank_coral", "#f0745c", 321)
    def rag(t):
        r = t.r; M = ("#4a3a28", "#5e4a30", "#2e2a24", "#6e5a3a")
        for _ in range(26): blob(t, r.integers(0, 256), r.integers(20, 128), r.integers(10, 30), r.integers(6, 18), "#7a6238", r.uniform(0, 3), .20)               # sweat, mostly
        for x, y, w, h in ((128, 66, 26, 14), (0, 60, 30, 22), (256, 60, 30, 22)): blob(t, x, y, w, h, "#4a5a5c", 0, .28)
        for _ in range(240): x, y = r.integers(0, 256), 128 - abs(r.normal(0, 34)); blob(t, x, y, r.uniform(.6, 2.4), r.uniform(.6, 3), M[r.integers(4)], 0, .8)
        for x in (122, 128, 134, 139): t.line(x, 84, x + 5, 101, "#2a2420", 3, None)                                                                              # wiped a chain here
        def hole(pts):
            m = poly(t, pts, "#e4ecec"); g = m.copy()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): g &= np.roll(m, (dy, dx), (0, 1))
            t.a[g, 3] = 0; ys = np.nonzero(g.any(1))[0]; [t.rect(np.nonzero(g[y])[0].min(), y, np.ptp(np.nonzero(g[y])[0]) + 1, 1, "#c8d4d4", 255) for y in ys[2::5]]          # threads hang across it
        hole([(142, 52), (166, 47), (170, 55), (160, 64), (146, 61)]); hole([(92, 100), (104, 92), (112, 106), (100, 116)]); hole([(14, 40), (36, 36), (40, 56), (28, 74), (18, 60)]); hole([(222, 88), (244, 82), (240, 98), (226, 100)]); hole([(172, 84), (180, 80), (182, 104), (175, 106)])
        for x in range(0, 256, 3): t.rect(x, 128 - r.integers(1, 9) - (12 if 146 < x < 170 else 0) - (9 if 20 < x < 44 else 0), 3, 40, color="#d0dada", alpha=0)       # hem gave up
    tank("tank_rag", "#93b0ba", 322, after=rag)
    def mash(t):
        B, P = "#5a3a24", "#d8a868"; say(t, "MASH", 128, 32, CREAM, 2, 2, bold=True)
        blob(t, 128, 66, 25, 15, B, -.12); blob(t, 128, 66, 23, 13, P, -.12); [blob(t, x, y, 1.6, 1.1, "#a87840") for x, y in ((112, 70), (120, 58), (140, 73), (146, 60), (128, 76), (109, 63))]                         # a potato with somewhere to be
        [t.line(x, 60, x + 6 * s, 57, B, 2) for x, s in ((131, -1), (138, 1))]; [t.circle(x, 64, 2, B) for x in (129, 141)]; t.line(130, 71, 140, 70, B, 2)
        for x in (112, 146): t.circle(x, 82, 8, CREAM, 6); t.circle(x, 82, 1.6, CREAM); [t.line(x, 82, x + np.cos(a) * 6, 82 + np.sin(a) * 6, CREAM) for a in np.arange(0, 6.2, np.pi / 3)]
        [t.rect(90 - k * 2, 58 + k * 7, 11, 2, CREAM) for k in range(3)]; say(t, "POTATOES", 128, 94, CREAM, 1, 2, bold=True)
    tank("tank_mash", "#4c7a54", 323, mash, CREAM)
    def tan(t):
        shirt = t.a.copy(); [t.circle(128, 74, 34 - k * 7, c) for k, c in enumerate(("#f8d868", "#f4a848", "#ec7048", "#d04868"))]; t.a[74:] = shirt[74:]
        [t.rect(96 + k * 4, 76 + k * 3, 64 - k * 8, 1, "#d04868") for k in range(4)]; say(t, "TAN LINE", 128, 88, "#a03050", 1, 2, bold=True); say(t, "SPECIALIST", 128, 105, "#a03050")
    tank("tank_tan", "#e8e0cc", 324, tan, "#d04868")


# ------------------------------------------------------------ jerseys. y: 0-9 collar, 28 armpit, 50 widest, 107 waist
def kit(name, color, seed, paint, collar=None, sleeve=None, zip=("#c8ccd4", 40), after=None):
    t = Tex(256, 128, color, seed=seed); paint(t); L = dark(color, .62)
    spine(t, lambda s: (s.rect(78, 88, 100, 1, L), [s.rect(x, 88, 1, 30, L) for x in (78, 110, 145, 177)]))                                                        # three back pockets
    t.rect(127, 0, 2, zip[1], zip[0]); t.rect(0, 0, 256, 9, collar or color); t.rect(0, 9, 256, 1, dark(collar or color, .75)); t.rect(127, 0, 2, 9, zip[0]); t.rect(0, 125, 256, 1, dark(color, .7)); t.noise(4).noise(4, 2); folds(t, .035)
    if after: after(t)
    t.shade_v(1.04, .88); out(t, name)
    a = Tex(64, 48, color, seed=seed + 500); (sleeve or (lambda a: None))(a); a.rect(0, 45, 64, 1, "#000000", mix=.25); a.noise(4).noise(4, 2)
    if after: after(a)
    a.shade_v(1.06, .9); out(a, name + "_arm")

UCI = ("#2a62c0", "#d42c34", "#1c1c22", "#f2c824", "#2c9a50")

def jerseys():
    def molto(t):
        t.rect(0, 40, 256, 23, "#1e2238"); t.rect(0, 39, 256, 1, "#e8dcc4"); t.rect(0, 63, 256, 1, "#e8dcc4")
        say(t, "MOLTO", 128, 45, "#f4ecd8", 2, 2, bold=True); say(t, "TARDI", 128, 70, "#1e2238", 1, 2, bold=True); spine(t, lambda s: say(s, "MOLTO", 128, 45, "#f4ecd8", 2, 2, bold=True))
    kit("jersey_molto", "#c4662c", 330, molto, "#1e2238", lambda a: a.rect(0, 39, 64, 9, "#1e2238"), ("#8a4018", 26))

    def bands(t, y, h): [t.rect(0, y + k * h, t.w, h, c) for k, c in enumerate(UCI)]
    def champ(t): bands(t, 44, 6)
    def dirty(t):
        r = t.r
        for _ in range(t.w // 16): blob(t, r.integers(0, t.w), r.integers(t.h // 3, t.h), r.integers(6, 18), r.integers(4, 10), "#8a7650", r.uniform(0, 3), .13)
        for _ in range(t.w // 5): x = r.integers(0, t.w); y = t.h - abs(r.normal(0, t.h * .22)); blob(t, x, y, r.uniform(.5, 1.5), r.uniform(.5, 2), "#5e4a30", 0, .55)
        if t.w > 64:
            for _ in range(46): x = r.normal(0, 7) % 256; blob(t, x, 118 - abs(r.normal(0, 30)), r.uniform(.6, 1.9), r.uniform(.8, 3), "#5e4a30", 0, .6)            # up the back, from the wheel
            [t.line(150 + k * 4, 88, 154 + k * 4, 99, "#3a3430", 2) for k in range(3)]
    def cuffs(a): [a.rect(0, 33 + k * 3, 64, 3, c) for k, c in enumerate(UCI)]
    kit("jersey_rainbow", "#eceae4", 331, champ, "#eceae4", cuffs, after=dirty)

    def post(t):
        N, R, W = "#22356e", "#cc2c38", "#eef0f4"; t.rect(0, 58, 256, 70, N)
        for x in range(256):                                                      # white and red sweep round the chest
            s = 5 * np.cos((x - 128) / 256 * 4 * np.pi) - 3; t.rect(x, 33 + s, 1, 23, W); t.rect(x, 56 + s, 1, 6, R); t.rect(x, 63 + s, 1, 1, W); t.rect(x, 29 + s, 1, 2, R)
        two = lambda s: say(s, "RETURN TO", 128, 38, N) and say(s, "SENDER", 128, 48, R); two(t); spine(t, two)
        t.rect(141, 76, 22, 17, W); t.rect(143, 78, 18, 13, "#7888b8"); say(t, "2C", 152, 81, W); [t.rect(116 + 0 * k, 78 + k * 4, 22, 1, W) for k in range(4)]                 # postage due
    kit("jersey_post", "#22356e", 332, post, "#cc2c38", lambda a: (a.rect(0, 26, 64, 9, "#eef0f4"), a.rect(0, 35, 64, 3, "#cc2c38")), ("#c8ccd4", 24))

    def never(t):
        G, R, O = "#16784a", "#d8322c", "#f08a28"; t.rect(0, 0, 256, 26, R); t.rect(0, 26, 256, 3, O); t.rect(0, 84, 256, 44, G); t.rect(0, 80, 256, 3, O)
        for f in (lambda d: d(t), lambda d: spine(t, d)): f(lambda s: (say(s, "9", 108, 35, R, 6, 6, bold=True), say(s, "TO", 145, 36, G, 1, 2), say(s, "NEVER", 145, 56, G, 1, 3)))
    kit("jersey_never", "#f2efe6", 333, never, "#16784a", lambda a: (a.rect(0, 0, 64, 22, "#d8322c"), a.rect(0, 22, 64, 3, "#f08a28"), a.rect(0, 40, 64, 8, "#16784a")), ("#f2efe6", 26))
    kit("jersey_blue", "#4a7cb4", 334, lambda t: None, "#eceae4", lambda a: a.rect(0, 40, 64, 8, "#eceae4")); kit("jersey_wine", "#6c2438", 335, lambda t: None, "#d8a83c", lambda a: a.rect(0, 40, 64, 8, "#d8a83c"), ("#d8a83c", 40))


# ------------------------------------------------------------ windbreakers. y: 0-11 collar, 30 armpit, 124 elastic. Long arms: 83 the elbow
def shell(name, color, seed, paint=None, arm=None, zip="#17171c", trim=None, tape="#d8dee4"):
    trim = trim or dark(color, .7); t = Tex(256, 128, color, seed=seed); a = Tex(64, 144, color, seed=seed + 500)
    if paint: paint(t)
    if arm: arm(a)
    for x, amt, y0 in ((40, .10, 40), (90, .12, 60), (104, .08, 30), (150, .10, 44), (168, .12, 70), (216, .10, 50), (240, .08, 30)):                                          # thin nylon creases
        for k in range(60): t.rect(x + 5 * np.sin(k * .12 + x), y0 + k, 2, 1, "#000000", mix=amt); t.rect(x + 2 + 5 * np.sin(k * .12 + x), y0 + k, 1, 1, "#ffffff", mix=amt * 1.4)
    for y in (24, 46, 70, 84, 96, 116): [a.rect(x, y + 3 * np.sin(x * .2 + y), 1, 2, "#000000", mix=.13) or a.rect(x, y + 2 + 3 * np.sin(x * .2 + y), 1, 1, "#ffffff", mix=.16) for x in range(64)]
    t.rect(0, 11, 256, 1, dark(color, .6)); spine(t, lambda s: (s.rect(76, 40, 104, 1, dark(color, .55)), s.rect(76, 41, 104, 1, "#000000", mix=.2)))                         # vent across the shoulders
    if tape: spine(t, lambda s: s.rect(88, 100, 80, 5, tape)); a.rect(0, 104, 64, 4, tape)
    t.rect(126, 0, 4, 124, trim); t.rect(127, 0, 2, 124, zip); t.rect(125, 13, 6, 5, "#c8ccd4"); t.rect(0, 122, 256, 6, trim); a.rect(0, 136, 64, 8, trim); t.noise(4); a.noise(4); t.shade_v(1.04, .9); a.shade_v(1.04, .94); out(t, name); out(a, name + "_arm")

def shells():
    shell("wind_hilite", "#d8f03c", 340, trim="#3a3f46"); shell("wind_grey", "#8e959c", 341, zip="#e8641c"); shell("wind_night", "#262a34", 342, zip="#5a6474")
    def chute(t): t.rect(0, 0, 256, 128, "#7a34b8"); [t.line(x, 56 + 10 * abs(((x / 32) % 2) - 1), x, 128, "#18b0a8") for x in range(256)]; [t.rect(x, 50 + 10 * abs(((x / 32) % 2) - 1), 1, 6, "#ffd23c") for x in range(256)]; t.rect(0, 0, 256, 20, "#ff3a8c")
    def chute_arm(a): a.rect(0, 0, 64, 144, "#ff3a8c"); a.rect(0, 50, 64, 6, "#ffd23c"); a.rect(0, 56, 64, 88, "#7a34b8"); a.rect(0, 110, 64, 34, "#18b0a8")
    shell("wind_chute", "#ff3a8c", 343, chute, chute_arm, zip="#ffd23c", trim="#17b0a8", tape=None)
    def moquette(t):                                                              # what every bus seat in the world is covered in
        r = np.random.default_rng(12); t.rect(0, 0, t.w, t.h, "#24346c")
        for y in range(0, t.h, 16):
            for x in range(0, t.w, 16):
                c = ("#e8503c", "#f0b43c", "#38b0b8", "#c84a90"); k = r.integers(4); ox, oy = x + r.integers(0, 6), y + r.integers(0, 6)
                if k == 0: [t.rect(ox + i, oy + (i // 3) % 2 * 3, 3, 3, c[r.integers(4)]) for i in range(0, 12, 3)]
                elif k == 1: poly(t, [(ox, oy + 8), (ox + 5, oy), (ox + 10, oy + 8)], c[r.integers(4)])
                elif k == 2: t.circle(ox + 5, oy + 5, 4, c[r.integers(4)], 2)
                else: t.line(ox, oy, ox + 9, oy + 7, c[r.integers(4)], 2)
    shell("wind_bus", "#24346c", 344, moquette, moquette, zip="#f0b43c", trim="#17204a", tape=None)
    def zebra(t):
        yy, xx = np.mgrid[0:t.h, 0:t.w]; p = xx / 256 * 2 * np.pi; v = np.sin(yy * .42 + 2.4 * np.sin(p * 3 + yy * .035) + 1.1 * np.sin(p * 7 - yy * .05)); t.a[v > .05, :3] = rgb("#1c1c22")
    shell("wind_zebra", "#e8e6e0", 345, zebra, zebra, zip="#ff3a8c", trim="#1c1c22", tape=None)


# ------------------------------------------------------------ zip hoodies. y: 26 armpit, 118 ribbing. The hood is cut from the upper arm, its lining from the cuff
def fleece(name, color, seed, rear=None, front=None, cord="#e8e4d8", lining=None):
    t = folds(cloth(color, seed, weave=9), .07); D = dark(color, .72); L = lining or dark(color, .55)
    if rear: spine(t, lambda s: printed(s, rear, .92, .05))
    if front: printed(t, front, .92, .05)
    for s in (-1, 1): cut = t.a.copy(); m = poly(t, [(128 + s * 5, 82), (128 + s * 22, 82), (128 + s * 36, 98), (128 + s * 36, 116), (128 + s * 5, 116)], color); t.a = cut; t.a[m, :3] *= .88; t.line(128 + s * 22, 82, 128 + s * 36, 98, D, 2)      # pouch
    t.rect(124, 0, 9, 128, dark(color, .88)); t.rect(127, 0, 2, 128, "#a8acb4"); t.rect(126, 16, 4, 5, "#d8dce4")
    for x in (117, 138): t.rect(x, 4, 2, 34, cord); t.rect(x, 38, 2, 4, "#a8acb4")
    t.rect(0, 118, 256, 10, D); [t.rect(x, 118, 1, 10, dark(color, .6)) for x in range(0, 256, 3)]; t.shade_v(1.04, .88); out(t, name)
    a = cloth(color, seed + 500, 64, 144, 9); a.rect(0, 130, 64, 14, L); [a.rect(x, 130, 1, 14, dark(L, .82)) for x in range(0, 64, 3)]; a.shade_v(1.04, .94); out(a, name + "_arm")

def hoodies():
    W = "#ece8dc"
    def hook(t):                                                                  # hardcore, from the bike lane. The road sign you never got to see
        say(t, "RIGHT", 128, 34, W, 2, 2, bold=True); R = "#e03a30"
        for r, c in ((23, W), (20, "#26262b")): poly(t, [(128, 72 - r), (128 + r * 1.5, 72), (128, 72 + r), (128 - r * 1.5, 72)], c)
        t.rect(115, 68, 7, 16, R); t.rect(115, 64, 20, 7, R); poly(t, [(133, 57), (147, 67.5), (133, 78)], R)
        say(t, "HOOK", 128, 98, W, 2, 2, bold=True)
    fleece("hoodie_hook", "#26262b", 350, hook, lambda t: t.rect(142, 42, 16, 3, "#d8342c") and say(t, "RIGHT", 152, 47, W) )
    def door(t):                                                                  # doom, from the parking lane
        Y = "#e8c83c"; say(t, "DOOR ZONE", 128, 34, Y, 1, 3, bold=True, arch=-5)
        poly(t, [(92, 86), (92, 74), (104, 72), (112, 60), (146, 60), (156, 72), (166, 76), (166, 86)], Y); poly(t, [(108, 72), (114, 63), (126, 63), (126, 72)], "#3c2458"); poly(t, [(130, 72), (130, 63), (144, 63), (151, 72)], "#3c2458"); [t.circle(x, 87, 7, "#3c2458") or t.circle(x, 87, 5, Y) for x in (106, 152)]
        poly(t, [(127, 72), (113, 80), (113, 100), (127, 88)], "#e85a4a"); poly(t, [(125, 75), (116, 80), (116, 87), (125, 82)], "#3c2458"); say(t, "EST. SUDDENLY", 128, 104, Y)                                                      # and the door
    fleece("hoodie_door", "#4c3068", 351, door)
    def court(t): say(t, "HARDCOURT", 128, 34, W, 1, 2, bold=True, arch=5); mallets(t, 128, 70, 19, W, "#e8a03c"); t.circle(128, 58, 5, "#f07a3c"); say(t, "SOCIAL CLUB", 128, 96, W, 1, 1, bold=True); say(t, "NO HORSES", 128, 107, "#e8a03c")
    fleece("hoodie_court", "#2c4c60", 352, court, lambda t: t.circle(150, 46, 5, "#f07a3c"))
    fleece("hoodie_grey", "#9c9ca0", 353); fleece("hoodie_brick", "#9c4434", 354); fleece("hoodie_teal", "#2c7472", 355, cord="#e8b84c")


# ------------------------------------------------------------ surplus jackets, sleeves rolled. y: 28 armpit. Arms: the last 16 rows are the roll
def drab(name, color, seed, lining, camo=None):
    t = folds(cloth(color, seed, weave=8), .06); a = cloth(color, seed + 500, 64, 96, 8); L, H = dark(color, .62), dark(color, 1.18)
    if camo: camo(t); camo(a)
    t.rect(122, 6, 13, 122, L, mix=.35); t.rect(122, 6, 1, 122, L); t.rect(134, 6, 1, 122, L); [t.circle(128.5, y, 1.8, "#2a2822") for y in (20, 38, 56, 74, 92, 110)]
    poly(t, [(117, 0), (140, 0), (128, 14)], "#c8c4b8")                                                                                                                       # T-shirt underneath
    for s in (-1, 1):
        for y, w, h, x in ((40, 21, 24, 22), (80, 26, 30, 27)):                   # two pockets up, two down
            x0 = 128 + s * x - w // 2; t.rect(x0 + 1, y + h, w, 1, "#000000", mix=.25); t.rect(x0, y, w, h, H, mix=.22); t.rect(x0, y, w, 1, L); [t.rect(q, y, 1, h, L) for q in (x0, x0 + w - 1)]; t.rect(x0, y + h - 1, w, 1, L); t.rect(x0, y + 8, w, 1, L); t.rect(x0, y + 9, w, 1, "#000000", mix=.2); t.circle(x0 + w / 2, y + 5.5, 1.6, "#2a2822")
    spine(t, lambda s: (s.rect(64, 34, 128, 1, L), s.rect(127, 34, 1, 90, L, mix=.6))); t.rect(0, 94, 256, 1, L, mix=.6); t.rect(0, 125, 256, 1, L); t.scratches(14, [H, L], 5); t.shade_v(1.05, .86); out(t, name)
    a.rect(0, 80, 64, 16, lining); a.rect(0, 80, 64, 1, L); a.rect(0, 87, 64, 1, dark(lining, .75)); a.rect(0, 94, 64, 2, dark(lining, .7)); a.noise(5); a.shade_v(1.05, .92); out(a, name + "_arm")

def surplus():
    drab("surplus_olive", "#66683f", 360, "#8c8c62"); drab("surplus_sand", "#a4926a", 361, "#c0b088"); drab("surplus_slate", "#5c6670", 362, "#828c94"); drab("surplus_mud", "#5e4836", 363, "#86705a")
    def leaves(t):
        r = np.random.default_rng(31)
        for c, n in (("#4a4634", 30), ("#7c7650", 26), ("#38402c", 24), ("#2a2820", 12)):
            for _ in range(int(n * t.w * t.h / 32768) + 3):
                x, y = r.integers(0, t.w), r.integers(0, t.h); q = r.uniform(0, 3)
                for k in range(4): X = x + np.cos(q) * k * 6 + r.normal(0, 2); Y = y + np.sin(q) * k * 5 + r.normal(0, 2); [blob(t, X + o, Y, r.uniform(4, 8), r.uniform(3, 5), c, q) for o in (0, t.w, -t.w)]
    drab("surplus_shrub", "#625c40", 364, "#8a8464", leaves)

def build():
    for fn in (dead_spokes, skid, tucson, austin, barcelona, tokyo, nyc, sf, polo, feet, plain, stripes, league, tanks, jerseys, shells, hoodies, surplus): fn()
