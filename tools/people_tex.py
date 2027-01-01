"""Faces, skin, tattoos and hair of the playable characters (assets/characters.json). Gus is painted in make_textures.py. Imported by make_textures.py.
face_<id> is 128 x 128 and wraps round the head: x = 64 the nose, 32 the right ear, 96 the left ear, 0 the back. Rows: 0-35 scalp, 47 eyebrows, 60 eyes, 76 nose, 91 mouth, 120 chin.
skin_<id> is everything bare, arm_<id> (64 x 64) the tattooed bits: right arm and left shin. hair_<id> is 64 x 64: strands hang down it, tips at the bottom.
mask_<id> says what on a face is hair (red) or eyes (green), for opponents, who dye theirs: shaders/psx.gdshaderinc. hair_pale is hair of any color."""
import os
import numpy as np
from texlib import Tex, rgb
from bags_tex import blob
from tops_tex import say, dark

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
def out(t, name): t.save(os.path.join(ROOT, "textures", name + ".png"))


def soft(t, x, y, w, h, color, k):
    """A blush: strongest in the middle."""
    yy, xx = np.mgrid[0:t.h, 0:t.w]; d = np.clip(1 - ((xx + .5 - x) / w) ** 2 - ((yy + .5 - y) / h) ** 2, 0, 1)[..., None] * k; t.a[..., :3] = t.a[..., :3] * (1 - d) + rgb(color) * d

def hair(name, color, light, seed, tips=None):
    t = Tex(64, 64, color, seed=seed); r = t.r
    for x in range(64):
        k = r.uniform(-1, 1); t.rect(x, 0, 1, 64, light if k > 0 else dark(color, .55), mix=abs(k) * .55)
        if r.random() < .35: y = r.integers(0, 50); t.rect(x, y, 1, r.integers(6, 22), light, mix=.5)
    if tips: [t.rect(x, 46 + r.integers(0, 10), 1, 20, tips, mix=.8) for x in range(64)]
    t.noise(5); out(t, name)

def face(who, skin, seed, scalp, hue, brow, eyes, lips, lid="#3a241a", lash=0, brow_w=3, arch=1, shade=.80, extra=None, mouth=91, bones=False, mood="", apart=11, smile=0):
    """scalp(t): what grows on it, in the color hue. lash: how much make-up. bones: light on the chin and cheekbones, shadow under them, for a head with a jaw of its own.
    mood: a second face for the poses (scripts/poses.gd, party.gd): "wink", "doubt" or "laugh". Goes in face_<id>_<mood>. apart: how far the eyes are from the middle. smile: how far the corners of the mouth go up when nothing is going on."""
    t = Tex(128, 128, skin, seed=seed); D, L = dark(skin, shade), dark(skin, 1.12); t.noise(3).noise(3, 2)
    if bones:
        for s in (-1, 1): [soft(t, 64 + s * (12 + 3 * k), 121 - 3.2 * k, 7, 6, D, .30) for k in range(8)]; soft(t, 64 + s * 20, 76, 9, 5, L, .40)      # along the jaw, up to the ear
        soft(t, 64, 114, 8, 6, L, .45); t.rect(0, 125, 128, 3, D, mix=.8)              # the underside is in the shade
    else: soft(t, 64, 114, 26, 12, D, .55)
    soft(t, 64, 34, 30, 14, L, .35); [soft(t, 64 + s * 24, 84, 10, 18, D, .45) for s in (-1, 1)]; [soft(t, 64 + s * apart, 57, 11, 9, D, .55) for s in (-1, 1)]; [soft(t, 64 + s * 15, 73, 9, 7, "#d0604a", .16) for s in (-1, 1)]      # brow, jaw, cheeks, sockets
    bald = t.a[..., :3].copy(); scalp(t); H = rgb(hue) - rgb(skin); grown = np.clip((t.a[..., :3] - bald) @ H / (H @ H), 0, 1); grown[grown < .25] = 0
    if not mood: mask(who, grown, [(64 + s * apart - 7, 56, 15, 7) for s in (-1, 1)], np.where(grown > .95, np.clip(t.a[..., :3].mean(-1) / rgb(hue).mean(), .55, 1.1), 1))
    for s in (-1, 1):
        cx = 64 + s * apart; shut = mood == "laugh" or mood == "wink" and s > 0; lift = {"doubt": -4 if s > 0 else 3, "wink": 1 if s > 0 else -2, "laugh": -3}.get(mood, 0)
        if shut: [t.rect(cx + k, round(61.5 - 2.4 * (1 - (k / 7.6) ** 2)), 1, 2, lid) for k in range(-7, 8)]
        for k in range(-7, 8) if not shut else ():                                                    # eye: an almond, higher at the outside
            h = 3.3 * (1 - (k / 7.6) ** 2) ** .6; y = 59.5 - (.10 + .06 * (lash > 0)) * k * s; t.rect(cx + k, round(y - h), 1, max(1, round(2 * h)), "#f0eae0"); t.rect(cx + k, round(y - h) - 1, 1, 2 if lash else 1, lid)
        if not shut: blob(t, cx, 59.5, 3.0, 3.6, eyes); blob(t, cx, 59.5, 1.5, 1.9, "#0c0808"); t.rect(cx - 2, 57, 1, 1, "#ffffff"); t.rect(cx - 6, 56, 13, 1, lid); t.rect(cx - 5, 63, 11, 1, D, mix=.7)
        if mood == "doubt": t.rect(cx - 7, 55, 15, 2 if s > 0 else 3, dark(skin, .86)); t.rect(cx - 7, 57 if s > 0 else 58, 15, 1, lid)      # half a lid down
        if lash: [t.rect(cx + s * (6 + k), 57 - k, 1, 2, lid) for k in range(1 + lash)]
        for k in range(-8, 8): y = 48.5 - arch * (1 - ((k * s - 2) / 8) ** 2) * 1.6 + .10 * abs(k) + lift; t.rect(cx + k, round(y), 1, max(1, brow_w - (1 if k * s > 4 else 0)), brow)
    t.rect(59, 62, 1, 12, D, mix=.35); t.rect(68, 62, 1, 12, D, mix=.35); n = 86 if bones else 78; t.rect(59, n, 10, 2, D); t.rect(60, n, 2, 2, dark(skin, .5)); t.rect(66, n, 2, 2, dark(skin, .5))
    w = 9; top, low = lips
    curl = {"wink": lambda k: -round(4.5 * (k / w) ** 2), "doubt": lambda k: round(-4 * k / w)}.get(mood, lambda k: -round(smile * (k / w) ** 2))      # a grin, or a mouth to one side
    if mood == "laugh":                                                                                # wide open: teeth on top, a tongue at the bottom
        for k in range(-12, 13): c = 1 - (k / 12.6) ** 2; y = round(mouth - 4 + 3 * (1 - c)); h = max(1, round(12 * c ** .6)); t.rect(64 + k, y - 1, 1, h + 3, top); t.rect(64 + k, y, 1, h, "#3a1014"); t.rect(64 + k, y, 1, min(h, 3), "#f4eee0"); t.rect(64 + k, y + h - 3, 1, 3 if h > 8 else 0, "#c8545a")
    else:
        for k in range(-w, w + 1): c = 1 - (k / (w + .6)) ** 2; dip = 1 if abs(k) < 2 else 0; y = mouth + curl(k); t.rect(64 + k, round(y - 2.2 * c) + dip, 1, max(1, round(2.2 * c) - dip), top); t.rect(64 + k, y + 1, 1, max(1, round(3.2 * c)), low)
        for k in range(-w, w + 1): t.rect(64 + k, mouth + curl(k), 1, 1, dark(top, .45))
    soft(t, 64, mouth + 7, 7, 2.5, D, .6)
    if extra: extra(t)
    out(t, "face_" + who + ("_" + mood if mood else ""))
    if not mood: gilt(t, who)
    if mood: return
    neck("neck_" + who, skin, bald[112:124].mean(0), seed + 2)
    out(Tex(32, 32, skin, seed=seed + 1).noise(5).shade_v(1.05, .90), "skin_" + who)

def gilt(t, who):
    """The same face as a casting, for the trophies: scripts/trophy.gd says in which metal."""
    g = t.a[..., :3] @ np.array([.3, .59, .11]); t = Tex(t.w, t.h, seed=311); t.a[..., :3] = (np.clip(g / np.percentile(g, 85), 0, 1.02) ** .8 * 250)[..., None]; out(t, "shine_face_" + who)


def mask(who, hair, eyes, shade=1.0):
    """hair and shade: 0..1 per pixel. eyes: rectangles."""
    h, w = hair.shape; t = Tex(w, h, "#000000", seed=880); t.a[..., 0] = hair * 255; t.a[..., 2] = 200 * shade
    for x in range(w): t.a[:, x, 2] += t.r.uniform(-45, 45)
    for x, y, ww, hh in eyes: t.a[y:y + hh, x:x + ww, 1] = 255
    out(t, "mask_" + who)

def neck(name, skin, jaw, seed):
    """From the shoulders' tone up to the jaw's, all the way round. jaw: a row of colors, u=.5 is the chin."""
    t = Tex(32, 32, skin, seed=seed).noise(3); k = np.clip((np.arange(32)[::-1] / 31 - .10) / .45, 0, 1)[:, None, None]; w = jaw.shape[0] // 32
    tone = jaw[:w * 32].reshape(32, w, 3).mean(1); tone = sum(np.roll(tone, s, 0) for s in range(-2, 3)) / 5
    t.a[..., :3] = np.clip(t.a[..., :3] * (1.05 * (1 - k) + k * tone[None] / rgb(skin)), 0, 255); out(t, name)

def arm(who, skin, seed, ink):
    t = Tex(64, 64, skin, seed=seed).noise(5).shade_v(1.05, .90); ink(t); out(t, "arm_" + who)


# ------------------------------------------------------------ Vik
def vik():
    S, H = "#a56d45", "#15100f"
    def scalp(t):
        t.rect(0, 0, 128, 34, H); t.rect(0, 34, 26, 44, H); t.rect(102, 34, 26, 44, H); t.rect(0, 78, 16, 12, H); t.rect(112, 78, 16, 12, H)
        for x in (33, 88): t.rect(x, 52, 7, 26, H, mix=.9)                        # sideburns, of course
    def stubble(t):
        r = t.r; soft(t, 64, 100, 34, 24, "#4a3630", .55)
        for _ in range(700): x, y = 64 + r.normal(0, 17), r.uniform(83, 122); (abs(x - 64) > 10 or not 88 < y < 98) and t.rect(x, y, 1, 1, "#33241e", mix=.34)
    for mood in ("", "laugh"): face("vik", S, 800, scalp, H, "#1a1210", "#4a2c18", ("#8a4c3a", "#a86450"), brow_w=4, arch=.8, extra=stubble, mood=mood)
    def ink(t):
        I = "#22282e"; say(t, "SIDE B", 32, 22, I, 1, 1); t.rect(12, 6, 40, 13, I); t.rect(14, 8, 36, 9, S); [(t.circle(x, 12, 3, I, 1.5)) for x in (23, 41)]; t.rect(27, 10, 10, 4, I)      # a cassette
        [t.rect(0, y, 64, 1, I) for y in (36, 39, 42, 45)]; [t.circle(x, y, 1.6, I) for x, y in ((8, 40), (20, 37), (33, 43), (46, 38), (56, 41))]      # four strings and a bass line
    arm("vik", S, 801, ink); hair("hair_vik", "#1a1413", "#4a3c38", 802); hair("hair_vik2", "#b8b4ae", "#efece6", 803)

# ------------------------------------------------------------ Sol
def sol():
    S, H = "#bd8157", "#e8248c"
    def scalp(t):
        t.rect(0, 0, 128, 34, dark(H, .75)); t.rect(0, 34, 27, 44, dark(H, .6)); r = t.r
        fuzz = [(x, y) for x in range(69, 128) for y in range(80) if y < 34 or x > 99 or (x > 90 and y < 50)]
        for x, y in fuzz: t.a[y, x, :3] = (rgb(S) * .55 + rgb(H) * .45) * (.80 + .26 * r.random())      # clipped short, dyed as well
        for k in range(3):                                                       # the lines: from the temple to behind the ear
            for x in range(78, 128): y = 24 + k * 7 + (x - 78) * .20 + (3 if x > 108 else 0) * ((x - 108) / 20); t.rect(x, int(y), 1, 2, S)
        t.rect(91, 50, 5, 14, H, mix=.35)
    def stud(t): t.rect(86, 47, 1, 5, S); [t.rect(x, 70 + (x % 3), 1, 1, dark(S, .7)) for x in (48, 52, 55, 73, 76, 80)]      # nose stud, a slit in the brow, freckles
    for mood in ("", "laugh"): face("sol", S, 810, scalp, H, "#3a1a20", "#5a3418", ("#9a3a44", "#c05a5c"), lash=1, brow_w=3, arch=1.5, extra=stud, mouth=97, bones=True, mood=mood)
    def ink(t):
        I, R, G = "#26303a", "#c83a48", "#3a7a58"
        blob(t, 32, 14, 8, 8, R); [t.circle(32 + dx, 14 + dy, rr, dark(R, .6), rr - 1.2) for dx, dy, rr in ((0, 0, 7.5), (1, 0, 5), (0, 1, 2.6))]; blob(t, 21, 22, 6, 2.6, G, .5); blob(t, 43, 22, 6, 2.6, G, -.5)      # a rose
        t.line(4, 44, 20, 38, I, 2); t.line(20, 38, 17, 46, I, 2); t.line(17, 46, 34, 39, I, 2); say(t, "TIG", 48, 38, I)                                  # lightning, and how she welds
        t.rect(0, 52, 64, 2, I); t.rect(0, 56, 64, 1, I)
    arm("sol", S, 811, ink); hair("hair_sol", "#e6208a", "#ff7ac4", 812); hair("hair_sol2", "#7a1850", "#c8287c", 813)

# ------------------------------------------------------------ Mina
def mina():
    S, H = "#e0b189", "#17151c"
    def scalp(t):
        r = t.r
        for y in range(0, 74):
            for x in range(128):
                edge = 34 if 39 < x < 89 else (52 if 28 < x < 100 else 72)
                if y < edge: t.a[y, x, :3] = (rgb(S) * .24 + rgb("#262026") * .76) * (.84 + .24 * r.random())                                    # a number three, a little skin showing through
    for mood in ("", "wink", "laugh"): face("mina", S, 820, scalp, "#2a2426", "#241c1e", "#2e1c14", ("#a03440", "#bc4a50"), lid="#120e12", lash=3, brow_w=2, arch=.9, extra=lambda t: t.rect(72, 91, 1, 2, "#5a3a2a"), mouth=97, bones=True, mood=mood)      # eyeliner like a stage light, a mole over the lip
    def ink(t):
        I = "#2a2c36"; [t.rect(x * 4, y * 4 + 40, 4, 4, I) for x in range(16) for y in range(3) if (x + y) % 2]; t.rect(0, 38, 64, 1, I); t.rect(0, 53, 64, 1, I)                 # two-tone, all the way round
        say(t, "1040", 32, 10, I, 1, 2); t.line(16, 30, 30, 26, I); t.line(48, 30, 34, 26, I); t.circle(16, 30, 1.6, I); t.circle(48, 30, 1.6, I)               # the tax form, over crossed drumsticks
    arm("mina", S, 821, ink); hair("hair_mina", "#17151c", "#48506a", 822)
    t = Tex(32, 32, "#6a5548", seed=823)
    for y in range(32):
        for x in range(32): t.a[y, x, :3] = (rgb(S) * .24 + rgb("#262026") * .76) * (.84 + .24 * t.r.random())      # same as on her face
    out(t, "buzz_mina")


# ------------------------------------------------------------ Odarka
def odarka():
    S, H = "#efc6a4", "#cda55c"
    def scalp(t): t.rect(0, 0, 128, 33, dark(H, .97)); [t.rect(x, 24, 1, 8 + x * 5 % 4, dark(H, .84 + .05 * (x * 3 % 5)), mix=.7) for x in range(30, 98)]; t.rect(0, 33, 27, 31, dark(H, .80)); t.rect(101, 33, 27, 31, dark(H, .80)); t.rect(0, 64, 14, 22, dark(H, .66)); t.rect(114, 64, 14, 22, dark(H, .66))
    def sun(t): [t.rect(x, 71 + (x * 7 % 4), 1, 1, dark(S, .80)) for x in (47, 50, 53, 56, 72, 75, 79, 82)]; [soft(t, 64 + s * 17, 75, 9, 6, "#e0705c", .22) for s in (-1, 1)]      # freckles, and pink from the wind
    for mood in ("", "doubt", "laugh"): face("odarka", S, 830, scalp, H, "#4a2f14" if mood == "doubt" else "#94703c", "#4686c4", ("#b25a58", "#d07c74"), lid="#5a3c2c", lash=1, brow_w=5 if mood == "doubt" else 2, arch=1.4, extra=sun, mouth=97, bones=True, mood=mood)
    def ink(t):
        I, R = "#2a2c38", "#b82c34"
        for x in range(0, 64, 8):                                                 # a cross-stitched band
            for k in range(4): t.rect(x + 3 - k, 40 + k, 1, 1, R); t.rect(x + 4 + k, 40 + k, 1, 1, R); t.rect(x + 3 - k, 47 - k, 1, 1, R); t.rect(x + 4 + k, 47 - k, 1, 1, R)
            t.rect(x + 3, 43, 2, 2, I); t.rect(x, 43, 1, 2, I); t.rect(x + 7, 43, 1, 2, I)
        t.rect(0, 37, 64, 1, I); t.rect(0, 50, 64, 1, I); say(t, "0DAY", 32, 26, I, 1, 1)
        for k in range(12): a = k * np.pi / 6; blob(t, 32 + 7.5 * np.cos(a), 12 + 7.5 * np.sin(a), 3.6, 1.7, "#e2a81c", a)      # a sunflower
        t.circle(32, 12, 4.6, "#4a2c1a"); t.circle(32, 12, 2, "#6a4426")
    arm("odarka", S, 831, ink); hair("hair_odarka", "#c89f56", "#f4dc9a", 832)

# ------------------------------------------------------------ Walker
def walker():
    S, H = "#dcab8a", "#5c3d28"
    def scalp(t):
        r = t.r; edge = lambda x: 5 + 17 * max(0, np.cos(x / 128 * 2 * np.pi)) ** 1.5      # bare above this: lowest at the back
        for x in range(128): low = 24 - 5 * np.exp(-((abs(x - 64) - 24) / 9) ** 2) + r.uniform(-1.5, 1.5); t.rect(x, edge(x), 1, low - edge(x) if 26 <= x < 102 else 34 - edge(x), dark(H, .92 + r.uniform(-.12, .2)))
        t.rect(0, 34, 26, 44, dark(H, .8)); t.rect(102, 34, 26, 44, dark(H, .8)); soft(t, 64, 6, 60, 9, "#f6d2b8", .45)      # it shines
        for _ in range(300): x = r.integers(0, 128); t.rect(x, max(3, edge(x) - abs(r.normal(0, 3))), 1, 2, dark(H, .9), mix=.55)
    def years(t):
        r = t.r; D, G = dark(S, .72), "#6a5a4c"
        soft(t, 64, 105, 32, 20, G, .42)
        for _ in range(620): x, y = 64 + r.normal(0, 17), r.uniform(85, 122); (abs(x - 64) > 10 or not 93 < y < 103) and t.rect(x, y, 1, 1, "#4a3c30" if r.random() < .72 else "#c4bcb0", mix=.42)      # three days of stubble, some of it grey
        for y, w in ((39, 15), (43, 18)): [t.rect(64 + k, y + round(1.2 * (k / w) ** 2), 1, 1, D, mix=.5) for k in range(-w, w + 1)]                      # forehead
        t.rect(62, 46, 1, 5, D, mix=.5); t.rect(66, 46, 1, 5, D, mix=.5)
        for s in (-1, 1):
            cx = 64 + s * 11; [t.rect(cx + k, 66 + round(1.6 * (1 - (k / 6) ** 2)), 1, 1, D, mix=.75) for k in range(-6, 7)]; soft(t, cx, 65, 7, 3, "#a06a70", .35)      # has not slept
            [t.line(cx + s * 9, 60 + k * 2, cx + s * 13, 59 + k * 4, dark(S, .80)) for k in (-1, 0, 1)]; t.line(64 + s * 8, 84, 64 + s * 13, 95, D)      # crow's feet, and the lines beside the mouth
            t.rect(cx - 6, 56, 13, 2, dark(S, .78))                                # heavy lids
    for mood in ("", "laugh"): face("walker", S, 840, scalp, H, "#4f3524", "#6f8a86", ("#94574c", "#b07466"), lid="#4a3226", brow_w=3, arch=.4, extra=years, mouth=97, bones=True, mood=mood)
    def ink(t):
        I = "#3a4a58"; say(t, "LAST CALL", 32, 8, I, 1, 2); t.rect(28, 28, 8, 14, I); t.rect(30, 22, 4, 7, I); t.rect(30, 31, 4, 6, S); t.rect(14, 41, 36, 1, I); say(t, "MEH", 32, 48, I)      # a bottle, and what he thinks of it
    arm("walker", S, 841, ink); hair("hair_walker", "#663f29", "#9c6642", 842)


# ------------------------------------------------------------ Dave
def dave():
    S, H = "#d8a37e", "#4a2f1e"
    def scalp(t):
        r = t.r; t.rect(0, 0, 128, 25, H); t.rect(0, 25, 26, 51, H); t.rect(102, 25, 26, 51, H)
        for x in range(26, 102): t.rect(x, 24, 1, r.integers(3, 9), H, mix=.8)
        for x in (31, 91): t.rect(x, 50, 6, 30, H, mix=.75)                       # sideburns, into the rest of it
    def scruff(t):
        r = t.r; W = "#5a3a26"; soft(t, 64, 106, 34, 19, W, .62); [soft(t, 64 + s * 27, 92, 10, 22, W, .45) for s in (-1, 1)]; soft(t, 64, 85, 13, 4.5, W, .60); soft(t, 64, 101, 6, 3, W, .55)
        def dots(n, x, y, c, k):
            for _ in range(n):
                px, py = x(), y()
                if abs(px - 64) > 11 or not 87 < py < 97: t.rect(px, py, 1, 1, c, mix=k)
        dots(1150, lambda: 64 + r.normal(0, 17), lambda: r.uniform(94, 121), "#3a2416", .50); dots(420, lambda: 64 + r.choice([-1, 1]) * r.uniform(21, 34), lambda: r.uniform(76, 112), "#3a2416", .42); dots(230, lambda: 64 + r.normal(0, 7), lambda: r.uniform(81, 88), "#3a2416", .50); dots(120, lambda: 64 + r.normal(0, 18), lambda: r.uniform(96, 120), "#9a6a42", .5)      # too long to be stubble, too short to be a decision
        for s in (-1, 1): cx = 64 + s * 12; t.rect(cx - 5, 64, 11, 1, "#f2c6a2", mix=.55); t.line(cx + s * 8, 63, cx + s * 11, 66, "#b98260")      # they crease when he smiles
        for s in (-1, 1): t.rect(64 + s * 10, 89, 2, 2, "#8a4a3c"); t.line(64 + s * 12, 84, 64 + s * 14, 90, "#b07a58")      # and he usually is
    for mood in ("", "doubt", "laugh"): face("dave", S, 860, scalp, H, "#3a2416", "#86692e", ("#a05e4c", "#c07c66"), lid="#4a2e20", brow_w=4, arch=1.1, extra=scruff, bones=True, mood=mood, apart=12)
    def ink(t):
        I = "#2c3c48"; say(t, "BRB", 32, 6, I, 1, 2); [t.rect(20 + k, 24 + k * 2, 24 - 2 * k, 2, I) for k in range(12)]; [t.rect(22 + k, 28 + k * 2, 20 - 2 * k, 1, S) for k in range(1, 9)]; [t.circle(x, y, 2, I) for x, y in ((28, 32), (36, 31), (32, 38))]; t.rect(18, 22, 28, 3, I); say(t, "FAMILY", 32, 50, I)      # a slice, and his priorities
    arm("dave", S, 861, ink); hair("hair_dave", "#4e3220", "#8e6440", 862)
    t = Tex(64, 32, "#ffffff", 0, seed=863)                                      # two lenses, seen through: only the shine and the crack are there
    for x0 in (0, 32):
        for k, w in ((0, 2), (4, 1)): [t.rect(x0 + 25 + k - y // 2, 4 + y, w, 1, "#dcecf4", 255) for y in range(0, 8)]
    for pts in (((6, 25), (10, 18), (9, 11), (13, 5)), ((10, 18), (17, 17), (21, 13)), ((6, 25), (14, 26), (19, 30))):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): t.line(x0, y0, x1, y1, "#f4faff", 1, 255)
    out(t, "lens")


# ------------------------------------------------------------ Saba
def saba():
    S, H = "#7a4a30", "#1a1210"
    def scalp(t):
        r = t.r; part = (rgb(S) * .42 + rgb(H) * .58)                            # between the braids: skin, with the start of hair in it
        for x in range(128):
            edge = np.interp(abs(x - 64), (0, 12, 18, 23, 28, 34, 40, 46, 52, 64), (26, 27, 32, 40, 47, 54, 60, 70, 77, 80))
            for y in range(int(edge)): t.a[y, x, :3] = part * (.86 + .22 * r.random())
            t.rect(x, int(edge), 1, r.integers(1, 4), H, mix=.35)                 # and the short ones along the edge
    def skin(t):
        for s in (-1, 1): soft(t, 64 + s * 19, 74, 10, 5, "#a8683f", .45); soft(t, 64 + s * 17, 78, 9, 6, "#a84a38", .16)
        soft(t, 64, 40, 18, 7, "#96603e", .35); soft(t, 64, 72, 3, 11, "#9a6240", .45)      # light on the cheekbones, the forehead and down the nose
    for mood in ("", "laugh"): face("saba", S, 870, scalp, H, "#17100d", "#5c3820", ("#743433", "#9c5450"), lid="#140c0a", lash=2, brow_w=2, arch=1.6, shade=.76, extra=skin, mouth=97, bones=True, mood=mood, apart=12, smile=2.4)
    def ink(t):
        I = "#1f1310"; t.rect(0, 26, 64, 2, I); [t.rect(x, 6, 3, 25, I) for x in (15, 46)]      # a bridge
        for x in range(64): d = min(abs(x - 16), abs(x - 47)); y = 7 + (d / 15.5) ** 1.6 * 15; t.rect(x, round(y), 1, 2, I); x % 4 == 0 and t.rect(x, round(y), 1, 26 - round(y), I, mix=.45)
        for k, h in enumerate((3, 6, 10, 7, 12, 5, 9, 14, 8, 11, 4, 7, 12, 6, 9, 3)): t.rect(k * 4, 46 - h // 2, 2, h, I)      # and what plays under it
    arm("saba", S, 871, ink)
    t = Tex(64, 64, H, seed=872); r = t.r                                          # braids: two strands crossing over a third, all the way down
    for y in range(64):
        for x in range(64): k = abs((x % 32) - 15.5) / 15.5; fold = ((y + k * 9) % 16) / 16; t.a[y, x, :3] = rgb(H) * (.70 + .8 * np.sin(fold * np.pi)) + rgb("#5a4238") * (.34 * max(0, np.sin(fold * np.pi)) ** 4 * (1 - .5 * k))
    t.noise(6); out(t, "hair_saba")
    t = Tex(64, 32, "#ffffff", 0, seed=873)                                       # Dave's lenses, in one piece
    for x0 in (0, 32): [t.rect(x0 + 25 + k - y // 2, 4 + y, w, 1, "#dcecf4", 255) for k, w in ((0, 2), (4, 1)) for y in range(0, 8)]
    out(t, "lens_clean")
    t = Tex(64, 64, "#dc9430", seed=874)                                          # her frames: honey with clouds in it that run into each other, nearly black in the middle. It repeats without a seam
    fy, fx = np.meshgrid(np.fft.fftfreq(64) * 64, np.fft.fftfreq(64) * 64, indexing="ij"); wave = np.hypot(fx * .8 + fy * .5, fy * 1.25 - fx * .35)
    f = np.fft.ifft2(np.fft.fft2(t.r.normal(size=(64, 64))) * np.exp(-(wave / 3.4) ** 2)).real; f = (f.ravel().argsort().argsort() / f.size).reshape(f.shape)      # 0 to 1, as much of each
    shades = [(0, "#f8c468"), (.22, "#e8a03c"), (.42, "#c87826"), (.56, "#7c3c14"), (.74, "#42200e"), (1, "#220e08")]
    for k in range(3): t.a[..., k] = np.interp(f, [at for at, _ in shades], [rgb(c)[k] for _, c in shades])
    t.noise(5); out(t, "tortoise")
    t = Tex(32, 16, "#f4f0ea", seed=875)                                          # mother-of-pearl: four facets, each its own shade of white
    for k, c in enumerate(("#fdf6ee", "#f0c8dc", "#bfe6e0", "#cdc8f4")): t.rect(k * 8, 0, 8, 16, c); t.rect(k * 8, 9, 8, 2, "#ffffff", mix=.6)
    t.noise(4); out(t, "nacre")


def build(): vik(); sol(); mina(); odarka(); walker(); dave(); saba(); hair("hair_pale", "#c8c8c8", "#ffffff", 850)
