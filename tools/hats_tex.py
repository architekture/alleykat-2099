"""Textures for hats and hair. Imported by make_textures.py; the first ones (cap, cap_dots, knit, bucket, cone, helmet) are painted there.
Everything wraps right round the head: x = 0 is the back, the middle is the forehead, a quarter and three quarters the sides. Row 0 is the crown.
A cap is 128 x 64: rows 37-63 are the upright side, where words go, twice as tall as wide. Its brim is 64 x 32 and flipped up, so you read the underside."""
import os
import numpy as np
from texlib import Tex, rgb
from bags_tex import blob, stitch, worn
from tops_tex import say, dark, UCI, CREAM
from bottoms_tex import tiger

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
def out(t, name): t.save(os.path.join(ROOT, "textures", name + ".png"))
def smear(t, spots, color="#1c1a1a", k=.3): [blob(t, x, y, w, h, color, .3, k) for x, y, w, h in spots]
def dirt(t, n, seed=1, color="#5e4a30"):
    r = np.random.default_rng(seed)
    for _ in range(n): blob(t, r.integers(0, t.w), t.h - abs(r.normal(0, t.h * .3)), r.uniform(.5, 1.6), r.uniform(.5, 2.2), color, 0, .5)


# ------------------------------------------------------------ hair
def hair():
    r = np.random.default_rng(70); t = Tex(64, 64, "#1d1411", seed=70).noise(7)
    for _ in range(230):                                                          # curls: little hooks, lit from above
        x, y, c = r.integers(0, 64), r.integers(0, 64), ("#3a2a22", "#4a362a", "#0d0908", "#2c1f19")[r.integers(4)]
        for dx, dy in ((0, 1), (0, 0), (1, -1), (2, -1), (3, 0), (3, 1))[:r.integers(3, 7)]: t.a[(y + dy) % 64, (x + dx) % 64, :3] = rgb(c)
    pale = lambda name: (p := Tex(64, 64), p.a.__setitem__(slice(None), t.a), p.a.__setitem__((..., slice(0, 3)), t.a[..., :3].mean(-1, keepdims=True) * 1.6 + 130), out(p, name))       # for opponents: any color goes on top
    out(t, "fro"); pale("fro_pale"); keep = np.zeros((64, 64), bool)
    for _ in range(150):                                                          # the loose ones, which stand off the rest
        x, y = r.integers(0, 64, 2)
        for dx, dy in ((0, 1), (0, 0), (1, -1), (2, -1), (3, 0), (3, 1), (2, 2))[:r.integers(3, 8)]: keep[(y + dy) % 64, (x + dx) % 64] = True
    t.a[~keep, 3] = 0; out(t, "fro_fuzz"); pale("fro_fuzz_pale")


# ------------------------------------------------------------ racing caps
def cap(name, color, seed, paint=None, band=None, brim=None, under=None, after=None):
    """under(t): what is on the brim."""
    t = Tex(128, 64, color, seed=seed); L = dark(color, .68)
    if paint: paint(t)
    for x in (0, 27, 101): t.rect(x, 0, 1, 56, L, mix=.8)                              # four panels
    b = band or color; t.rect(0, 56, 128, 8, b); t.rect(0, 56, 128, 1, dark(b, .7)); t.noise(5).noise(4, 2)
    if after: after(t)
    t.shade_v(1.06, .9); out(t, "cap_" + name)
    c = brim or b; u = Tex(64, 32, c, seed=seed + 50)
    if under: under(u)
    for y in (3, 28): stitch(u, [(2, y), (62, y)], dark(c, 1.35), 2, 1)
    u.noise(5)
    if after: after(u)
    out(u, "brim_" + name)

def sides(t, draw): [draw(cx) for cx in (32, 96)]
def ribbon(t, c, w, edge=None):
    """The stripe over the top, forehead to neck."""
    for cx in (64, 0, 128):
        if edge: t.rect(cx - w // 2 - 2, 0, w + 4, 56, edge)
        t.rect(cx - w // 2, 0, w, 56, c)
def word(s, c, sx=2, sy=3, y=6): return lambda u: say(u, s, 32, y, c, sx, sy, bold=sx > 1)

def caps():
    # the five that go with a jersey
    P, C, Y, V, O = "#ff2a8a", "#18c8c0", "#ffd21e", "#7a2ae0", "#ff7a1e"
    def turbo(t):
        for k in range(-2, 11): t.line(k * 14, 64, k * 14 + 26, 0, (P, C, Y, V, O)[k % 5], 8)
        for k in range(22):
            x, y, c = t.r.integers(0, 128), t.r.integers(4, 52), ("#111118", "#ffffff", Y, P)[k % 4]
            if k % 2: t.line(x, y, x + 4, y - 5, c, 2); t.line(x + 4, y - 5, x + 8, y + 1, c, 2)
            else: t.circle(x, y, 3, c, 1.5)
    cap("turbo", C, 700, turbo, P, "#111118", word("TURBO", Y))
    N, W, R = "#1e2238", "#f4ecd8", "#c4662c"
    def molto(t): ribbon(t, N, 14, "#e8dcc4"); sides(t, lambda x: say(t, "MOLTO", x, 39, W, 1, 2))
    cap("molto", R, 701, molto, N, N, word("MOLTO", W))
    def champ(t): [t.rect(x + s * (k * 5 - 12) - (2 if s > 0 else 3), 0, 5, 56, c) for x, s in ((64, 1), (0, -1), (128, -1)) for k, c in enumerate(UCI)]      # over the top, from the forehead to the neck
    def worn(t): dirt(t, t.w // 3, 5); smear(t, [(t.w * .3, t.h * .8, 14, 7), (t.w * .9, t.h * .5, 9, 9)], "#8a7650", .2)
    cap("rainbow", "#eceae4", 702, champ, "#eceae4", "#eceae4", after=worn)
    B, E, S = "#22356e", "#cc2c38", "#eef0f4"
    def post(t):
        t.rect(44, 0, 40, 56, S)
        for x in range(128): s = 3 * np.cos(x / 128 * 4 * np.pi); t.rect(x, 26 + s, 1, 4, E); t.rect(x, 30 + s, 1, 2, S)
        sides(t, lambda x: say(t, "LATE", x, 39, S, 1, 2))
    cap("post", B, 703, post, E, S, lambda u: (say(u, "RETURN TO", 32, 5, B), say(u, "SENDER", 32, 15, E, 1, 2)))
    G, F, A, K = "#16784a", "#d8322c", "#f08a28", "#f2efe6"
    def never(t): t.rect(0, 0, 128, 18, F); t.rect(0, 18, 128, 3, A); sides(t, lambda x: say(t, "9", x, 25, F, 3, 4, bold=True)); say(t, "NEVER", 0, 38, G, 1, 2)
    cap("never", K, 704, never, G, G, word("NEVER", K))
    # and the rest
    cap("black", "#26262b", 705, None, "#1c1c21", "#26262b", after=lambda t: (smear(t, [(t.w * .72, t.h * .6, 12, 9), (t.w * .78, t.h * .4, 5, 12)], "#6a625a", .35), smear(t, [(t.w * .2, t.h * .85, 20, 4)], "#a8a49a", .25)))      # sweat dries white
    def hickory(t): [t.rect(x, 0, 2, 64, "#e4e4dc") for x in range(0, t.w, 5)]
    cap("hickory", "#34486c", 706, hickory, "#34486c", "#34486c", hickory)
    def check(t): [t.rect(x * 8, y * 14, 8, 14, "#f0ece0") for x in range(16) for y in range(4) if (x + y) % 2]
    cap("check", "#1a1a1e", 707, check, "#1a1a1e", "#c8281e")
    cap("pink", "#ff4a9a", 708, lambda t: ribbon(t, "#f8f0e4", 6), "#ff4a9a", "#50d8b8", word("FIRED", "#f8f0e4"))
    def court(t):
        t.rect(28, 0, 73, 56, CREAM)
        def crossed(x):
            for d in (-1, 1): t.line(x - 7 * d, 22, x + 7 * d, 48, "#7a5a34", 2); t.rect(x + 7 * d - 4, 47, 9, 5, "#2a2a2e")
            blob(t, x, 25, 3, 5, "#e8782c")
        t.rect(20, 0, 90, 56, CREAM); sides(t, crossed)
    cap("court", "#2c5a3c", 709, court, "#2c5a3c", "#2c5a3c", word("POLO", CREAM))


# ------------------------------------------------------------ knits. Rows 0-4 are also the pom, rows 38-63 the cuff
def knit(name, color, seed, paint=None, cuff=None, label=None, after=None):
    t = Tex(128, 64, color, seed=seed)
    if paint: paint(t)
    if cuff: t.rect(0, 38, 128, 26, cuff)
    t.noise(7)
    for x in range(0, 128, 4): t.rect(x, 5, 1, 59, "#000000", mix=.28); t.rect(x + 2, 5, 1, 59, "#ffffff", mix=.07)
    for y in range(6, 64, 3): t.rect(0, y, 128, 1, "#000000", mix=.09)
    t.rect(0, 36, 128, 2, "#000000", mix=.4)
    if label: t.rect(57, 45, 14, 11, label[0]); t.rect(60, 49, 8, 3, label[1])
    if after: after(t)
    t.shade_v(1.06, .92); out(t, "knit_" + name)

def knits():
    knit("black", "#24242a", 720)
    knit("orange", "#ff6a1c", 721, label=("#1c1c20", "#ffd23c"))
    def moths(t): [(blob(t, x, y, w + 1.2, h + 1.6, "#a8a8a4"), blob(t, x, y, w, h, "#1d1411")) for x, y, w, h in ((40, 24, 3, 4), (47, 30, 1.6, 2), (92, 18, 2.4, 3.4), (12, 28, 3.4, 4), (76, 50, 2, 3))]
    knit("grey", "#7e8086", 722, after=moths)
    knit("mustard", "#c8962c", 723, label=("#5a2a1c", "#e8d9a0"))
    M, W, Y = "#7a2434", "#ece4cc", "#d8a238"
    def gran(t): [t.rect(0, y, 128, 5, c) for y, c in zip(range(5, 40, 5), (M, W, Y, M, W, Y, M))]; t.rect(0, 0, 128, 5, W)
    knit("gran", M, 724, gran, M)
    def ski(t):
        t.rect(0, 0, 128, 5, "#d8323c"); [t.rect(x, 12 + 2 * abs((x // 2) % 6 - 3), 2, 3, W) for x in range(0, 128, 2)]
        for cx in range(8, 128, 16): t.rect(cx - 1, 22, 2, 13, W); t.rect(cx - 5, 27, 10, 3, W); [t.rect(cx + dx, 28 + dy, 2, 2, W) for dx, dy in ((-4, -5), (2, -5), (-4, 5), (2, 5))]
    knit("ski", "#22365e", 725, ski, "#d8323c")


# ------------------------------------------------------------ bucket hats. The brim shows rows 38-63
def bucket(name, color, seed, paint=None, thread=None, after=None):
    t = Tex(128, 64, color, seed=seed).noise(7)
    if paint: paint(t)
    for y in (40, 46, 52, 58): stitch(t, [(0, y), (128, y)], thread or dark(color, .7), 3, 1)
    t.rect(0, 36, 128, 1, "#000000", mix=.35); t.noise(5)
    if after: after(t)
    t.shade_v(1.05, .9); out(t, "bucket_" + name)

def buckets():
    bucket("black", "#37373c", 740, after=lambda t: smear(t, [(30, 50, 26, 5), (100, 20, 14, 10)], "#8a8a8c", .28))
    bucket("denim", "#5a7ca8", 741, lambda t: smear(t, [(64, 24, 30, 14), (0, 24, 20, 12), (128, 24, 20, 12)], "#a8c0d8", .35), "#d89a4c")
    def stripes(t): tiger(big := Tex(256, 256, "#8a8a5e", seed=742)); t.a = big.a[40:104, 30:158].copy()
    bucket("tiger", "#8a8a5e", 742, stripes, "#4a4a34")
    def towel(t): [t.rect(x, 0, 8, 64, ("#f4ecd8", "#38b0b8", "#f4ecd8", "#f0843c")[(x // 8) % 4]) for x in range(0, 128, 8)]; t.noise(12)
    bucket("towel", "#f4ecd8", 743, towel, "#c8b898")
    def moquette(t):
        r = np.random.default_rng(12)
        for y in range(0, 64, 16):
            for x in range(0, 128, 16):
                c = ("#e8503c", "#f0b43c", "#38b0b8", "#c84a90"); k = r.integers(3); ox, oy = x + r.integers(0, 6), y + r.integers(0, 6)
                if k == 0: [t.rect(ox + i, oy + (i // 3) % 2 * 3, 3, 3, c[r.integers(4)]) for i in range(0, 12, 3)]
                elif k == 1: t.circle(ox + 4, oy + 4, 4, c[r.integers(4)], 2)
                else: t.line(ox, oy + 9, ox + 9, oy, c[r.integers(4)], 3)
    bucket("bus", "#24346c", 744, moquette, "#18244c")


# ------------------------------------------------------------ cones. Rows 25-31 are the foot
def cones():
    def cone(name, color, band, seed, after=None):
        t = Tex(64, 64, color, seed=seed).noise(8); t.rect(0, 13, 64, 12, band); t.rect(0, 32, 64, 12, band); t.scratches(9, [dark(color, .5), "#4a4040"], 6)
        if after: after(t)
        t.shade_v(1.05, .88); out(t, "cone_" + name)
    cone("lime", "#b8e82c", "#f4f4ec", 760)
    def wreck(t): dirt(t, 90, 3, "#2a2624"); [t.line(x, 60 - x // 2, x + 5, 50 - x // 2, "#26262a", 3) for x in range(0, 60, 7)]; smear(t, [(20, 52, 20, 8), (50, 24, 9, 14)], "#2a2624", .4)
    cone("wreck", "#c85a28", "#b8b0a0", 761, wreck)


def knocked(t, seed, h, chip, dark="#2a2422", k=1.0, n=26):
    """A hard shell after a few winters: light from above, a film of road, hairlines, and chips down to what is underneath. The top h rows."""
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:t.w]; s = t.a[:h, :, :3]; W = 2 * np.pi / t.w
    film = sum(np.sin(xx * W * r.integers(1, 7) + yy * r.uniform(.05, .35) + r.uniform(0, 6)) for _ in range(7)) / 7
    s *= (1 + k * (.13 * film + r.normal(0, .025, (h, t.w))))[..., None]
    for _ in range(int(n * 1.6)): x, y = r.integers(0, t.w), h - abs(r.normal(0, h * .35)); blob(t, x, y, r.uniform(2, 9), r.uniform(1, 3), dark, r.uniform(-.3, .3), .09 * k)
    for _ in range(n): x, y, a, L = r.integers(0, t.w), r.integers(2, h), r.uniform(-.6, .6), r.integers(4, 13); c = rgb(dark if r.uniform() < .5 else "#ffffff"); [s.__setitem__((min(h - 1, max(0, int(y + q * np.sin(a)))), int(x + q * np.cos(a)) % t.w), s[min(h - 1, max(0, int(y + q * np.sin(a)))), int(x + q * np.cos(a)) % t.w] * .68 + c * .32) for q in range(L)]
    for _ in range(n // 2): x, y = r.integers(0, t.w - 3), r.integers(3, h - 2); t.rect(x, y, r.integers(1, 4), r.integers(1, 3), chip, mix=.8); t.rect(x, y + 1, 1, 1, dark, mix=.5)

def nicked(t, seed, h, chip, dark, n):
    """Looked after, but ridden: clean paint with a few hairlines and a nick or two. Nothing near the ends, where the sheet is gathered to a point and a dot becomes a streak."""
    r = np.random.default_rng(seed); s = t.a[:h, :, :3]
    for k in range(n):
        x, y, a, L = r.integers(18, t.w - 30), r.integers(h // 2 + 6, h - 4), r.uniform(-.5, .5), r.integers(4, 10); c = rgb("#ffffff" if k % 3 else dark)
        for q in range(L): i, j = int(x + q * np.cos(a)), min(h - 1, int(y + q * np.sin(a))); s[j, i] = s[j, i] * .76 + c * .24
    for _ in range(n // 2): x, y = r.integers(18, t.w - 20), r.integers(h // 2 + 6, h - 3); t.rect(x, y, r.integers(1, 3), 1, chip, mix=.65)


# ------------------------------------------------------------ helmets. The visor shows the bottom three rows
def helmet(name, color, seed, paint=None, vent="#1c1e22", edge="#26282c", after=None, wear=None):
    t = Tex(128, 64, color, seed=seed).noise(3)
    if paint: paint(t)
    if wear: knocked(t, seed, 58, **wear)
    if vent: [(t.rect(x, 18, 6, 12, vent), t.rect(x, 16, 6, 2, "#ffffff", mix=.35)) for x in range(4, 128, 16)]
    if vent and wear: [(t.rect(x - 1, 18, 1, 12, "#000000", mix=.3), t.rect(x + 1, 30, 4, 5, "#2a2422", mix=.14), t.rect(x + 2, 35, 2, 4, "#2a2422", mix=.1)) for x in range(4, 128, 16)]      # what runs out of them in the rain
    t.rect(0, 58, 128, 6, edge)
    if after: after(t)
    out(t, "helmet_" + name)

def helmets():
    helmet("black", "#2a2c32", 780, vent="#0e0f12", after=lambda t: (t.scratches(10, ["#5a5c62"], 8), t.rect(94, 40, 14, 8, "#e8e4d4"), say(t, "OW", 101, 41, "#17171c")))
    W = "#e8e6de"
    def tape(t):
        for a, b in (((36, 14), (52, 30)), ((52, 30), (46, 44)), ((46, 44), (60, 56)), ((112, 20), (122, 40))): t.line(*a, *b, "#2a2a2c", 2)
        for x, y, w, h in ((34, 24, 34, 10), (42, 40, 26, 8), (106, 26, 22, 10)): 
            r = np.random.default_rng(x); t.rect(x - 1, y + 1, w + 2, h, "#3a3630", mix=.6); t.rect(x, y, w, h, "#8c9098")
            for k in range(h): t.rect(x, y + k, w, 1, ("#9aa0a8", "#7e848e", "#8c929a")[k % 3]); [t.rect(x + q, y + k, 1, 1, "#6c727c", mix=.5) for q in range(k % 2, w, 2)]      # the cloth in it
            for _ in range(w // 5): q = r.integers(1, w - 3); a = r.integers(0, h - 2); t.line(x + q, y + a, x + q + r.integers(-2, 3), min(y + h - 1, y + a + r.integers(2, 6)), ("#c4cad2", "#626872")[r.integers(2)])      # creases, going round a corner it was not made for
            for k in range(h): q = r.integers(0, 3); t.rect(x, y + k, q, 1, W, mix=.8); t.rect(x + w - r.integers(0, 3), y + k, 3, 1, "#c8c2b0", mix=.8)                         # torn, not cut
        dirt(t, 50, 9)
    helmet("tape", W, 781, after=tape, wear=dict(chip="#b8b0a0", k=.75, n=24))
    def stuck(t):
        r = np.random.default_rng(31)
        for k, s in enumerate(("SKID", "ATX", "NO", "99", "U-LOCK", "HOT", "DOOM", "FREE", "TUBES", "LATE", "POLO", "SF")):
            x, y = (k * 31) % 128, 8 + (k * 17) % 42; w = len(s) * 6 + 3; c, i = (("#ff3a8c", "#ffffff"), ("#ffd21e", "#17171c"), ("#f4f0e6", "#c8281e"), ("#18a8a0", "#ffffff"), ("#17171c", "#ffd21e"), ("#e8641c", "#17171c"))[k % 6]
            for q in range(w): t.rect((x + q) % 128, y, 1, 11, c)
            say(t, s, (x + w // 2) % 128, y + 2, i); t.rect((x + 1) % 128, y + 11, w - 1, 1, "#000000", mix=.35)
            for q, u in ((0, 0), (w - 1, 0), (0, 10), (w - 1, 10)):                # corners that somebody has picked at
                if r.uniform() < .6: n = r.integers(1, 4); [t.rect((x + q - (m if q else -m)) % 128, y + u, 1, 1, "#d8d4c8") or t.rect((x + q) % 128, y + u + (-m if u else m), 1, 1, "#d8d4c8") for m in range(n)]
            for _ in range(w // 4): t.rect((x + r.integers(1, w - 1)) % 128, y + r.integers(0, 11), r.integers(1, 3), 1, "#e8e4d8" if r.uniform() < .5 else "#2a2422", mix=.45)
        t.scratches(8, ["#c8c8c0"], 6)
    helmet("stickers", "#3a4a5c", 782, after=stuck, wear=dict(chip="#8a98a8", k=1.3, n=34))
    def melon(t):
        for k in range(10):
            for y in range(64): s = 2.4 * np.sin(y * .5 + k) + 1.4 * np.sin(y * 1.1 + k * 2); t.rect((k * 12.8 + s) % 128, y, 5, 1, "#1c4a24")
    helmet("melon", "#5ca03c", 783, melon, None, "#e83a4a")
    def site(t):
        r = np.random.default_rng(8); t.rect(0, 40, 128, 7, "#dfe6ee"); [t.rect(x + y % 2, 40 + y, 1, 1, "#b4bec8") for y in range(7) for x in range(0, 128, 2)]; t.rect(0, 47, 128, 1, "#a83c08", mix=.7)      # the stripe is made of little mirrors
        for _ in range(9): x, w = r.integers(0, 124), r.integers(2, 6); t.rect(x, 40 + r.integers(0, 6), w, r.integers(1, 3), "#ff6418" if r.uniform() < .6 else "#8a8478", mix=.75)                      # where it has come off
        for x in (34, 98): t.line(x, 6, x + 9, 15, "#a83c08"); t.line(x + 1, 6, x + 10, 15, "#ffb080")                                                                                                  # met a door
    helmet("pylon", "#ff6418", 784, site, edge="#3a3f46", wear=dict(chip="#ffd8b8", dark="#3a2018", k=1.2, n=34))
    t = Tex(64, 32, "#5e3820", seed=785).noise(9); [t.rect(x, 0, 1, 32, "#3a2010") for x in range(0, 64, 16)]; [t.rect(0, y, 64, 1, "#8a5a34", mix=.6) for y in (6, 25)]; t.scratches(8, ["#8a6240", "#2c180c"], 5); out(t, "leather")


# ------------------------------------------------------------ race helmets, 128 x 128. Left to right is back to front. Rows 0-111 go over the head: 111 is the edge over the right ear, 56 the crown.
# paint(t) does the right half and the left one mirrors it; words go on afterwards, so they can be read on both sides. Rows 112-119 are the foam you see in the thickness of a vent, 120-127 the edge
def gloss(t, deep, seed):
    """Clear coat over colour, like a boiled sweet: lighter on the crown, deeper toward the ear, pearl in it, a seam where the two halves of the mould met, and a bar of light that was in the paint, not in the sky."""
    r = np.random.default_rng(seed + 50); yy = np.arange(56, 112); k = ((yy - 56) / 56)[:, None, None]; s = t.a[56:112, :, :3]; s *= 1.06 - .10 * k; s[:] = s * (1 - .34 * k ** 2) + rgb(deep) * .34 * k ** 2
    s[r.uniform(size=s.shape[:2]) < .05] *= 1.06
    for x in range(128): y = 96 - 9 * np.sin(x / 127 * np.pi); t.rect(x, y, 1, 1, deep, mix=.45); t.rect(x, y + 1, 1, 1, "#ffffff", mix=.18)      # the seam
    for x in range(20, 104): y = 78 - 5 * np.sin((x - 20) / 84 * np.pi); t.rect(x, y, 1, 2, "#ffffff", mix=.16)

def racer(name, color, liner, edge, seed, paint=None, word=None, candy=None, nicks=5, chip="#e8e6de"):
    """word: what it says, how far along (0 is the back), which row, its colour"""
    t = Tex(128, 128, color, seed=seed).noise(2.5)
    if paint: paint(t)
    nicked(t, seed, 112, chip, "#2a2422", nicks)
    if candy: gloss(t, candy, seed)
    t.a[0:56] = t.a[56:112][::-1]
    if word:
        s, x, y, c = word; say(t, s, x, y, c); left = Tex(128, 128); left.a = t.a[::-1, ::-1]; say(left, s, 127 - x, y + 16, c)      # the other ear, seen the right way up
    t.rect(0, 112, 128, 8, liner); t.rect(0, 120, 128, 8, edge); out(t, name)

def sweep(t, color, f, x0=0, x1=128):
    """Everything below the curve f(0 at the back, 1 at the front) = how far up from the ear, 0 to 1."""
    for x in range(x0, x1): h = f(x / 127) * 56; t.rect(x, 112 - h, 1, h, color)

def racers():
    K, W = "#17181c", "#f4f5f2"
    low = lambda c, f: lambda t: sweep(t, c, f)
    racer("racer_white", W, "#c9ced4", "#2a2c32", 790, low("#dfe3e6", lambda x: .16), ("ORBITAL", 62, 97, K))
    racer("racer_night", "#26282e", "#d8341e", K, 791, low(K, lambda x: .16), ("ORBITAL", 62, 97, "#d8341e"))
    racer("racer_plunge", "#1f7f96", "#f0c83c", "#143c4c", 792, low("#175c74", lambda x: .16 + .5 * max(0, .4 - x)), ("ORBITAL", 62, 97, W))
    for k, (name, c, shade, word, deep) in enumerate((("gum", "#ff7ab8", "#ff5aa4", W, "#c42a74"), ("apple", "#a6ec3a", "#86d420", "#1f5a1c", "#4a9a10"), ("soda", "#ff8a1e", "#f86a0c", W, "#b83c04"), ("razz", "#38b4ff", "#1a8cf0", W, "#0c50b8"))):
        racer("racer_" + name, c, "#f7f4ee", "#f7f4ee", 793 + k, low(shade, lambda x: .20 + .12 * np.sin(x * 3)), ("YUM", 60, 100, word), candy=deep, nicks=8)
    def folds(hi, lo, line): return lambda t: (sweep(t, hi, lambda x: .72 - .45 * x), sweep(t, line, lambda x: .47 - .34 * x), sweep(t, lo, lambda x: .42 - .34 * x))
    racer("racer_fjord", "#7d93a4", "#1c2026", K, 797, folds("#6a8092", "#2b3a48", "#f2f4f0"))
    racer("racer_oslo", "#2c2d31", "#17181c", "#b98a3a", 798, folds("#242529", "#18191c", "#d8a64a"))
    racer("racer_sun", W, "#24262c", K, 799, folds("#e8eaea", "#ffd21e", "#24262c"))
    def watt(t): sweep(t, "#d8241c", lambda x: .55 - .75 * x if x < .7 else .02); sweep(t, W, lambda x: max(0, .49 - .75 * x)); sweep(t, "#d8241c", lambda x: max(0, .42 - .75 * x))
    racer("racer_watt", W, K, "#d8241c", 800, watt, ("4 WATTS", 80, 88, K))
    def smooth(t):
        for x in range(128): k = x / 127; t.rect(x, 0, 1, 128, "#%02x%02x%02x" % tuple(int(a + (b - a) * k) for a, b in zip((232, 60, 150), (66, 40, 150))))
        t.noise(3); sweep(t, K, lambda x: .17)
    racer("racer_smooth", "#8030a0", K, K, 801, smooth, ("NO THOUGHTS", 62, 103, "#f4c8ff"))
    # the fishbowl. Rows 0-69 are the shell, from the crown down, x going right round from the back; 77-127 the visor, right to left. What is see-through there glows
    def bowl(name, shell, second, word, color, lens, seed):
        t = Tex(128, 128, shell, seed=seed).noise(2.5)
        for x in range(128): d = abs(x - 64) / 64; h = 10 + 34 * d ** 2; t.rect(x, 70 - h * .55, 1, h, second)
        t.rect(60, 0, 8, 44, second)
        for x, w in zip((22, 105), word): say(t, w, x, 34, color)
        t.rect(0, 70, 128, 7, "#141418")
        L = [rgb(c) for c in lens]
        for y in range(77, 128):
            for x in range(128):
                k = min(.999, max(0, (y - 77) / 51 + .10 * np.sin(x * .05 + 1))) * (len(L) - 1); i = int(k); t.a[y, x, :3] = L[i] + (L[i + 1] - L[i]) * (k - i); t.a[y, x, 3] = 190
        for x0, w in ((26, 9), (39, 3)):                                          # the sky in it
            for y in range(80, 118): t.rect(x0 + (118 - y) * .45, y, w, 1, "#ffffff", 120, .55)
        out(t, name)
    bowl("racer_bowl", "#f7d21e", "#17181c", ("AERO", "AERO"), "#17181c", ("#2a1a50", "#8a2a9a", "#ff5a6a", "#ffc83c"), 802)
    bowl("racer_probe", "#f2f4f4", "#b8c0c8", ("THEY", "KNOW"), "#3a9a5a", ("#0c2a3a", "#0e8a7a", "#7af07a", "#d8ffb0"), 803)


def vent():
    """Behind the vents: black mesh, one stitch in four open, so whatever is under it stays a rumor."""
    t = Tex(16, 16, "#121216", seed=804).noise(3)
    for y in range(16):
        for x in range(16):
            if x % 2 == 0 and y % 2 == 0: t.a[y, x, 3] = 0
            elif (x + y) % 4 == 1: t.a[y, x, :3] = rgb("#1e1e26")
    out(t, "cut_vent")


def build(): hair(); caps(); knits(); buckets(); cones(); helmets(); racers(); vent()
