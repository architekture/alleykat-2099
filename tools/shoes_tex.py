"""Textures for shoes. Imported by make_textures.py; the first of each kind (canvas, lowtop, roadshoe) is painted there. A shoe is mirrored, so both sides match.

LOW SHOES AND SLIP-ONS (one 64 x 128 sheet each, for gear_models.py):
  rows 0-63 the upper, toe at the top, heel at the bottom; rows 64-95 the sole, the same way; across is right round it: the middle is the top of the foot, the edges are underneath.
    Painted by a function of y, how far forward of the ankle in metres (-.09 to .18), and h, how far up the side (0 underneath, .5 halfway, 1 on top)
  rows 96-120 the laces, 121-127 the tongue
HIGH-TOPS (64 x 32): rows 0-24 the cloth, 25-31 the rubber."""
import os
import numpy as np
from texlib import Tex, rgb, text_mask
from tops_tex import dark
from bags_tex import blob

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
def out(t, name): t.save(os.path.join(ROOT, "textures", name + ".png"))
W, K, GUM = "#f3f1ea", "#1b1b1f", "#b8854a"


def shoe(name, seed, upper, sole, cloth=W, lace=W, tongue=None, noise=4):
    """upper(y, h), sole(y, h): a colour."""
    t = Tex(64, 128, cloth, seed=seed)
    for x in range(64):
        h = 1 - abs((x + .5) / 32 - 1)
        for r in range(64): t.a[r, x, :3] = rgb(upper(-.088 + .270 * (63.5 - r) / 64, h))
        for r in range(32): t.a[64 + r, x, :3] = rgb(sole(-.095 + .283 * (31.5 - r) / 32, h))
    t.rect(0, 96, 64, 32, tongue or dark(cloth, .9))
    for y in range(98, 120, 5): t.rect(8, y, 48, 2, lace); t.rect(8, y + 2, 48, 1, dark(tongue or cloth, .6))
    t.noise(noise); out(t, name)

def inside(y, h, at=.80, front=.036): return h > at and -.066 < y < front      # the hole your foot goes in

def bolt(y, h, wide=.085):
    """A streak of lightning lying down: where it is thickest in the middle."""
    pts = ((-.060, .80), (-.012, .46), (-.004, .60), (.062, .30))
    for (y0, h0), (y1, h1) in zip(pts, pts[1:]):
        if y0 <= y <= y1: return abs(h - (h0 + (h1 - h0) * (y - y0) / (y1 - y0))) < wide * (.55 if y1 == pts[-1][0] and y > .035 else 1)
    return False

# foam runners from the seventies, flat-soled indoor soccer shoes, slim ones for a racing driver
def lows():
    def runner(name, seed, base, mark, trim, stripe):
        def up(y, h):
            if inside(y, h): return dark(mark, .55)
            if bolt(y, h): return mark
            if y < -.066 or (y > .150 and h < .80): return trim
            if .036 < y < .110 and .70 < h < .80: return dark(base, .84)          # round the laces
            return base if (int(y * 400) + int(h * 32)) % 9 else dark(base, .93)
        shoe(name, seed, up, lambda y, h: K if h < .30 else (stripe if .46 < h < .58 and y < .10 else W), base, W if base != W else "#e4e2da", base)
    runner("low_tape", 820, W, "#d2281e", "#2456b0", "#2456b0")
    runner("low_rider", 821, "#232327", W, K, W)
    runner("low_lawn", 822, "#2f7a3c", "#ffd83a", "#235e2e", "#ffd83a")
    runner("low_cola", 823, "#7a1c2a", "#f0dcb8", "#5c1420", "#7a1c2a")
    def hall(name, seed, base, bars, toe, gum=GUM):
        def up(y, h):
            if inside(y, h): return dark(bars, .8)
            if y < -.068: return bars
            if y > .118 or (y > .092 and h > .72): return toe                     # suede on the toe, up to the laces
            if .034 < y < .092 and .68 < h < .80: return dark(base, .84)
            if .24 < h < .78 and any(abs(y - (c + (h - .5) * -.055)) < .0075 for c in (.004, .030)): return bars
            return base
        shoe(name, seed, up, lambda y, h: dark(gum, .8) if h < .32 or (int(y * 220) % 2 and h < .42) else gum, base, bars if base == W else W, base)
    hall("low_five", 824, "#232327", W, "#8d8a88")
    hall("low_away", 825, W, "#2a5cc8", "#b8c4d4")
    hall("low_keeper", 826, "#f0c81e", K, "#c89a10")
    hall("low_wall", 827, "#c42a30", W, "#9a1c24", "#e8dcc0")
    def pit(name, seed, base, band, sole):
        def up(y, h):
            if inside(y, h, .80, .034): return dark(band, .75)
            c = .26 + .52 * max(0, (.066 - y) / .140) ** 1.7                      # down from the heel, out over the ball of the foot
            if -.074 < y < .084 and abs(h - c) < .070 + .42 * max(0, .030 - abs(y + .035)): return band
            if y > .110 and abs(h - .80) < .025 or abs(y - .112) < .003 and h > .5: return dark(base, .8)
            return base
        shoe(name, seed, up, lambda y, h: dark(sole, .8) if h < .3 else sole, base, W, base)
    pit("low_pit", 828, "#d0241e", W, K)
    pit("low_photo", 829, "#222226", "#e8b83a", K)
    pit("low_powder", 830, "#8ec4e8", W, W)
    pit("low_line", 831, "#ffce1e", K, K)

# ------------------------------------------------------------ nothing to tie
def slips():
    def deck(name, seed, paint, lining, line, gore=K, sole=W):
        def up(y, h):
            if inside(y, h, .80, .030): return lining
            if .004 < y < .034 and .52 < h < .80: return gore                     # elastic
            if y < -.070: return dark(paint(y, h), .85)
            return paint(y, h)
        shoe(name, seed, up, lambda y, h: line if .56 < h < .66 else ("#c8a070" if h < .22 else sole), W, noise=3)
    px = lambda y, h: (int((y + .1) / .0170), int(h * 8))
    deck("slip_check", 832, lambda y, h: W if sum(px(y, h)) % 2 else K, "#3a3a40", K)
    deck("slip_blackout", 833, lambda y, h: "#242428", K, K, "#141416", "#1c1c20")
    def fire(y, h):
        a = (y - .180) + .16 + .030 * np.sin(h * 26) + .012 * np.sin(h * 61 + 1)      # tongues that start at the toe and lick back
        return K if a < .065 else ("#e83a14" if a < .080 else ("#ff8a14" if a < .105 else "#ffd83a"))
    deck("slip_fire", 834, fire, "#3a3a40", "#e83a14")
    deck("slip_pool", 835, lambda y, h: "#e8f6f4" if int((y + .1) / .0085) % 4 == 0 or int(h * 32) % 5 == 0 else "#2ab4bc", "#e8f6f4", "#2ab4bc", "#17707a")
    def rope(name, seed, paint, lining="#d8c8a8", sole="#d8c39a", toe=.82):
        def up(y, h):
            c = paint(y, h)
            if inside(y, h, .80, .024): return lining
            if .012 < y < .044 and h > .60 + (y - .012) * 6: return dark(c, .55)      # a V of elastic
            if y > .088 and int(abs(np.arctan2(h - .55, (y - .080) * 9)) * 14) % 3 == 0 and h > .45: return dark(c, toe)      # gathered at the toe
            if h < .30 or abs(h - .86) < .02 and y < -.02: return dark(c, .86)
            return c
        shoe(name, seed, up, lambda y, h: dark(sole, .72) if (int((y + .1) / .00885) + int(h * 9)) % 2 else sole, noise=7)
    rope("slip_oat", 836, lambda y, h: "#d9cfb4")
    rope("slip_navy", 837, lambda y, h: "#2c3c64", "#c8b890")
    rope("slip_deckchair", 838, lambda y, h: "#d8382e" if int((y + .1) / .0127) % 2 else W, W, toe=.92)
    rope("slip_abroad", 839, lambda y, h: "#6e7a4a", "#e0c890")


# ------------------------------------------------------------ high-tops
def highs():
    def high(name, seed, cloth, line):
        t = Tex(64, 32, cloth, seed=seed).noise(7)
        t.rect(0, 25, 64, 7, "#ece8dc"); t.rect(0, 27, 64, 1, line)
        for x in range(4, 60, 7): t.rect(x, 21, 1, 3, "#d8d4c8")
        out(t, name)
    high("hi_red", 840, "#c4221e", "#c4221e"); high("hi_blue", 841, "#2250b8", "#2250b8")
    t = Tex(128, 128, W, seed=842).noise(4)                                       # white tiger, on a finer sheet. Across is round the foot: stripes come up from the sole and down from the laces, and never meet
    r = np.random.default_rng(12)
    for k, y in enumerate(range(4, 100, 9)):
        for x0, way in ((4, 1), (124, -1)) if k % 2 else ((66, 1), (62, -1)):
            n = r.integers(34, 44) if k % 2 else r.integers(26, 34); p = r.uniform(0, 6)
            for i in range(n): w = 7.0 * (1 - i / n) ** .7; t.rect((x0 + way * i) % 128, round(y + 2.2 * np.sin(i * .16 + p) - w / 2), 1, max(1, round(w)), K)
    t.rect(0, 100, 128, 28, "#ece8dc"); t.rect(0, 108, 128, 4, K); out(t, "hi_tiger")
    def tongue(name, cloth, lace):
        t = Tex(32, 32, cloth).noise(6)
        for y in range(2, 30, 5): t.rect(6, y, 20, 2, lace); t.rect(4, y, 2, 2, "#a0a0a0"); t.rect(26, y, 2, 2, "#a0a0a0")
        out(t, name)
    tongue("hi_red_laces", "#c4221e", W); tongue("hi_blue_laces", "#2250b8", W); tongue("hi_tiger_laces", W, K)


# for clipping in. The painting is only the skin of it: dials, straps and knobs are real, see gear_models.py
def clicks():
    def pearl(y, h):                                                              # blue at the toe, purple at the heel, and the coat on top of it never makes up its mind
        if inside(y, h): return "#20203a"
        k = min(1, max(0, (y + .088) / .25 + .25 * (h - .5))); c = "#%02x%02x%02x" % tuple(int(a + (b - a) * k) for a, b in zip((118, 62, 196), (58, 112, 226)))
        if y < -.064 and h < .74: return "#2a2a4c"
        if .10 < y < .15 and h > .55 and int(y * 300) % 3 == 0 and int(h * 40) % 3 == 0: return dark(c, .5)      # holes over the toes
        return dark(c, 1.22) if abs(h - (.40 + 1.6 * abs(y - .02))) < .025 else c
    shoe("pearl_road", 840, pearl, lambda y, h: "#26263a" if h < .62 else "#7a78b4", "#7a5ad0", W, "#20203a", noise=2)
    def mud(y, h):
        if inside(y, h, .80, .030): return "#1e1e20"
        if y > .134 or y < -.070 or (y > .108 and h < .58) or h < .20: return "#26272a"      # rubber where rocks are
        if .020 < y < .036 and h > .5: return "#4a4c36"
        if abs(h - .50 - .9 * (y - .02)) < .030 and -.066 < y < .10: return "#e8a83c"
        r = np.random.default_rng(int((y + 1) * 5000) * 97 + int(h * 100)); return "#5c4a34" if h < .42 and r.uniform() < (.42 - h) * 1.6 else "#777a56"
    shoe("road_mud", 841, mud, lambda y, h: "#26272a" if h > .3 else "#151517", "#777a56", "#e8a83c", "#4a4c36")
    def lace(y, h):                                                               # black leather, white at the heel, punched like a cheese grater
        if inside(y, h, .80, .030): return "#4a3a2c"
        if y < -.060: return "#ece8dc"
        if .034 < y < .128 and .66 < h < .80: return "#2e2e34"
        if .038 < y < .140 and .30 < h < .64 and int(y * 230) % 2 == 0 and int(h * 31) % 2 == 0: return "#5a5a64"
        if abs(y + .034 - .05 * (h - .5)) < .004 or abs(y - .142) < .003 and h > .4: return "#3a3a42"
        return "#1d1d21"
    shoe("road_lace", 842, lace, lambda y, h: "#b8854a" if h > .4 else "#8a6234", "#1d1d21", "#ece8dc", "#1d1d21")


# ------------------------------------------------------------ socks. 64 x 64, the cuff at the top, the shoe at the bottom, x = 32 the shin, 16 and 48 the sides
def knit(name, color, seed, paint=None, cuff=None, ribs=True):
    t = Tex(64, 64, color, seed=seed)
    if cuff: t.rect(0, 0, 64, 7, cuff)
    if paint: paint(t)
    if ribs: t.a[:, ::4, :3] *= .92; t.a[:, 1::4, :3] *= 1.03
    t.noise(4); out(t, name)

def socks():
    R = "#c2271f"
    knit("sock_gym", "#e9e6dc", 850, lambda t: (t.rect(0, 14, 64, 7, R), t.rect(0, 26, 64, 7, R)))
    knit("sock_black", "#1e1e22", 851, cuff="#2c2c32"); knit("sock_grey", "#8c9096", 852, lambda t: (t.rect(0, 12, 64, 3, "#3c6a4a"), t.rect(0, 18, 64, 3, "#3c6a4a")), cuff="#9ca0a6")
    knit("sock_low", "#1c1c20", 853, cuff="#34343c"); knit("sock_low_white", "#eceae2", 854, lambda t: t.rect(0, 44, 64, 20, "#c4c4c0"), cuff="#ffffff"); knit("sock_low_mint", "#8ed8b4", 855, lambda t: t.rect(0, 40, 64, 24, "#f0705a"), cuff="#f0705a")
    # and now the ones people wave at. 64 across is about 32 cm at the top and 25 at the ankle, 64 down is 27
    def eggs(t):
        for x, y, k in ((8, 14, 1), (30, 19, 1.1), (52, 12, .95), (18, 36, 1), (42, 39, 1.05), (60, 33, .9), (6, 56, .95), (29, 57, 1), (52, 58, 1)):
            for dx in (-64, 0, 64): blob(t, x + dx, y, 8.4 * k, 7 * k, "#ffffff", k * 3); blob(t, x + 4 * k + dx, y + 2, 5.5 * k, 6 * k, "#ffffff"); t.circle(x + dx, y, 3.7 * k, "#ffb81c"); t.circle(x + dx - 1, y - 1, 1.1, "#ffe89a")
    knit("sock_eggs", "#2a8a9a", 856, eggs, cuff="#ffb81c")
    def sprinkles(t):
        r = np.random.default_rng(5); c = ("#ffffff", "#ffe03c", "#3cc8e8", "#7a4ad8", "#5ad86a", "#e82a4a")
        for k in range(56): x, y = k % 8 * 8 + (k // 8) % 2 * 4 + r.integers(-1, 3), 10 + k // 8 * 8 + r.integers(-2, 3); a = r.uniform(0, 3.14); t.line(x, y, x + 5 * np.cos(a), y + 5 * np.sin(a), c[r.integers(6)], 2)
    knit("sock_sprinkles", "#ff86b4", 857, sprinkles, cuff="#6c4028")
    def quake(t):
        c = ("#ff5a2a", "#ffc21c", "#f4f0e4", "#18a890", "#4a2a8a")
        for x in range(64):
            for y in range(7, 64): t.rect(x, y, 1, 1, c[int((y + abs((x % 16) - 8) * 1.3) // 7) % 5])
    knit("sock_quake", "#4a2a8a", 858, quake, cuff="#4a2a8a")
    def bugs(t):
        for x, y in ((8, 16), (40, 16), (24, 30), (56, 30), (8, 44), (40, 44), (24, 58), (56, 58)):
            blob(t, x, y, 5.5, 6, "#17171c"); blob(t, x, y + .5, 4.6, 5, "#e8302a"); t.rect(x, y - 4, 1, 9, "#17171c"); t.circle(x, y - 5, 2.4, "#17171c"); [t.circle(x + a, y + b, 1.1, "#17171c") for a, b in ((-2.4, 0), (2.8, 0), (-1.8, 3.4), (2.4, 3.4))]
    knit("sock_bugs", "#a8dc5a", 859, bugs, cuff="#2c7a3c")
    knit("sock_odd", "#ffd21e", 860, lambda t: [t.circle(x + (y // 13) % 2 * 8, y, 3.6, "#2a5ad8") for y in range(14, 64, 13) for x in range(0, 65, 16)], cuff="#2a5ad8")      # left
    knit("sock_odd_r", "#2a5ad8", 861, lambda t: [t.rect(0, y, 64, 5, "#ff6ab0") for y in range(12, 64, 11)], cuff="#ffd21e")                                              # and right
    def aero(t):
        for x in (16, 48): [t.mask(text_mask(ch).repeat(2, 1), x - 5, 12 + k * 9, "#17171c") for k, ch in enumerate("WATTS")]
        for x in range(0, 64, 2): t.rect(x, 0, 1, 64, "#d4d8dc", mix=.5)
    knit("sock_aero", "#f4f4f2", 862, aero, cuff="#17171c", ribs=False); knit("sock_tall", "#1b1b20", 863, lambda t: t.rect(0, 9, 64, 2, "#e8e4d8"), cuff="#1b1b20")


def build(): lows(); slips(); highs(); clicks(); socks()
