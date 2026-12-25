"""Textures for shorts and pants. Imported by make_textures.py.
One sheet of 256 x 256 a pair, about 4.5 mm to the pixel. Rows 0-47 are the seat, right round: x = 0 the spine, 128 the fly. Below that the right leg (x 0-127) and the
left one (128-255), each cut open at the back: 64 further along is its front. The outside seam is at x = 32 on the right leg and 224 on the left, the inside one at 96 and 160.
A leg starts at row 48. Its hem: running shorts 92, bike shorts 117, cutoffs 138, cargo shorts 149, work pants 246 (knee 157). Alpha 0 = skin."""
import os
import numpy as np
from texlib import Tex, rgb
from bags_tex import blob, poly, stitch, INK
from tops_tex import say, dark, UCI

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
LEGS = ((0, 32, 96), (128, 224, 160))                                              # where it starts, outside seam, inside seam
def out(t, name): t.save(os.path.join(ROOT, "textures", name + ".png"))

def cloth(color, seed, weave=9): return Tex(256, 256, color, seed=seed).noise(weave).noise(6, 2)
def light(t, x, y, w, h, k):
    """Lighter (k > 1) or darker in a soft oval: worn thighs, a shadow in the crease."""
    yy, xx = np.mgrid[0:t.h, 0:t.w]; d = np.clip(1 - ((xx + .5 - x) / w) ** 2 - ((yy + .5 - y) / h) ** 2, 0, 1); t.a[..., :3] = np.clip(t.a[..., :3] * (1 + (k - 1) * d[..., None]), 0, 255)

def seat(t, L, thread, pockets=True):
    """Waistband, fly, pockets front and back."""
    t.rect(0, 0, 256, 8, L, mix=.25); t.rect(0, 8, 256, 1, L); t.line(128, 8, 128, 44, L); stitch(t, [(133, 9), (133, 30), (128, 37)], thread, 2, 1)
    if not pockets: return
    for s in (-1, 1):
        t.line(128 + s * 22, 9, 128 + s * 44, 28, L); stitch(t, [(128 + s * 20, 9), (128 + s * 42, 28)], thread, 2, 1)
        x = 16 if s > 0 else 218; t.rect(x, 17, 23, 1, L); [t.rect(q, 17, 1, 24, L) for q in (x, x + 22)]; t.line(x, 41, x + 11, 46, L); t.line(x + 22, 41, x + 11, 46, L); t.rect(x + 1, 19, 21, 1, thread, mix=.7)

def seams(t, L, thread, end):
    for x0, o, i in LEGS:
        for x in (o, i): t.rect(x, 48, 1, end - 48, L)
        t.rect(o + 2, 48, 1, end - 48, thread, mix=.65)

def grease(t, spots):
    """Wiped off on the way past: a soft smear with a few fingers in it."""
    for x, y, w, h in spots: blob(t, x, y, w * 1.3, h, "#1c1a1a", .35, .16); [blob(t, x + k * w * .45 - w * .7, y + k * 1.5 - 2, w * .16, h * 1.1, "#1c1a1a", .25, .34) for k in range(4)]

def rip(t, x, y, w, h, pale, gaps=3):
    """A hole with a white edge. The threads that went across are mostly still there."""
    r = t.r; h = h * .72; w = w * 1.2; rows = list(range(int(y - h), int(y + h) + 1)); a0 = b0 = 0.0
    for n, q in enumerate(rows):
        k = max(0, 1 - ((q - y) / (h + .5)) ** 2) ** .8; a0 = a0 * .4 + r.normal(0, w * .16); b0 = b0 * .4 + r.normal(0, w * .16)      # ragged ends, each row a bit like the last
        a, b = int(x - w * k + a0), int(x + w * k + b0)
        if b - a < 2: continue
        t.rect(a - int(r.integers(1, 4)), q, b - a + int(r.integers(3, 7)), 1, pale)
        if n % gaps and 0 < n < len(rows) - 1: t.rect(a + 1, q, b - a - 1, 1, pale, 0)

def fray(t, end, pale, rough):
    """The hem that scissors left behind."""
    r = t.r
    for x in range(256):
        up = int(r.integers(1, rough)); t.rect(x, end - up - 4, 1, up + 5, pale, mix=.75)
        k = int(r.integers(0, max(2, rough - 1))); t.rect(x, end - k, 1, k + 4, pale, 0)

def patch(t, x, y, w, h, color, thread):
    t.rect(x, y, w, h, color); t.a[y:y + h, x:x + w, :3] += t.r.uniform(-9, 9, (h, w, 1)); stitch(t, [(x - 1, y - 1), (x + w, y - 1), (x + w, y + h), (x - 1, y + h), (x - 1, y - 1)], thread, 3, 2)


# ------------------------------------------------------------ cutoffs
def jeans(name, color, seed, thread, pale, wear=1.2, rough=8, more=None):
    t = cloth(color, seed, 11); L = dark(color, .62); seat(t, L, thread); seams(t, L, thread, 138)
    for x0, o, i in LEGS:
        light(t, x0 + 64, 96, 24, 48, wear); light(t, x0 + 64, 52, 40, 10, .82); [t.line(x0 + 64 + s * 6, 60 + k * 6, x0 + 64 + s * 24, 56 + k * 7, pale, 1) for s in (-1, 1) for k in ()]
        for k in range(3): [t.rect(x0 + 64 + s * q, 58 + k * 5 - q // 7, 1, 1, pale, mix=.28) for s in (-1, 1) for q in range(6, 26)]                       # creases at the hip
    light(t, 28, 30, 18, 14, 1 + (wear - 1) * .8); light(t, 228, 30, 18, 14, 1 + (wear - 1) * .8)
    if more: more(t)
    fray(t, 138, pale, rough); out(t, name)

def cutoffs():
    W = "#dfe6ee"
    def blue(t): t.rect(76, 84, 22, 20, "#7f9fc0", mix=.5); rip(t, 186, 104, 9, 6, W)
    jeans("cut_blue", "#48688f", 600, "#b08a45", W, more=blue)
    def black(t):
        P = "#b8b4b0"; rip(t, 60, 98, 14, 11, P); rip(t, 72, 122, 8, 5, P); rip(t, 196, 82, 9, 6, P); rip(t, 184, 116, 13, 9, P); rip(t, 236, 100, 7, 7, P); patch(t, 16, 84, 20, 18, "#8c2c34", "#e8e0d0")
    jeans("cut_black", "#2a2a30", 601, "#54545c", "#9c989c", 1.5, 11, black)
    def faded(t):
        rip(t, 66, 92, 17, 8, "#f4f6f8", 2); rip(t, 58, 114, 12, 9, "#f4f6f8"); rip(t, 190, 106, 17, 14, "#f4f6f8"); rip(t, 20, 96, 9, 6, "#f4f6f8"); rip(t, 27, 32, 8, 5, "#f4f6f8"); patch(t, 200, 66, 18, 16, "#c8584c", "#fff4e0"); light(t, 64, 100, 34, 44, 1.12); light(t, 192, 100, 34, 44, 1.12)
    jeans("cut_faded", "#8fabc4", 602, "#c8a868", "#eef2f6", 1.18, 13, faded)
    jeans("cut_khaki", "#b49c6c", 603, "#e0cc9c", "#e8dcc0", 1.1, 5, lambda t: grease(t, [(90, 120, 9, 5)]))


# ------------------------------------------------------------ cargo shorts. The pocket on the leg: x 0-47, rows 160-207
def cargos(name, color, seed, worn=0, pattern=None, more=None, zip="#2c2c20"):
    t = cloth(color, seed); L, H = dark(color, .62), dark(color, 1.25)
    if pattern: pattern(t)
    seat(t, L, H); seams(t, L, H, 149); t.rect(0, 141, 256, 1, L); t.rect(0, 143, 256, 1, H, mix=.35)
    for x0, o, i in LEGS: light(t, x0 + 64, 100, 26, 44, 1.10 + .10 * worn); light(t, x0 + 64, 52, 44, 10, .84)
    t.rect(0, 160, 48, 48, L, mix=.12); t.rect(1, 161, 46, 15, H, mix=.30); t.rect(1, 176, 46, 2, dark(color, .5)); t.rect(20, 169, 8, 5, zip); t.rect(23, 178, 2, 30, L); stitch(t, [(3, 163), (44, 163), (44, 173), (3, 173)], H, 2, 2)
    [t.rect(q, 160, 1, 48, L) for q in (0, 47)]; t.rect(0, 206, 48, 2, L)
    if more: more(t)
    if worn > 1: fray(t, 149, dark(color, 1.4), 3 + 2 * worn)
    else: t.rect(0, 147, 256, 2, dark(color, .8))
    out(t, name)

def tiger(t):
    """Stripes that lie down and never quite meet."""
    r = np.random.default_rng(44)
    for c, n, thick in (("#5c6840", 110, 6), ("#6a4e34", 80, 4.4), ("#1e1e1a", 150, 4)):
        for _ in range(n):
            x, y, n2 = r.integers(0, 256), r.integers(-4, 212), r.integers(22, 58); w = r.uniform(.6, 1.1) * thick; p = r.uniform(0, 6)
            for k in range(n2): e = w * np.sin(np.pi * (k + 1) / (n2 + 1)) ** .6; X = int(x + k) % 256; Y = y + 3.4 * np.sin(k * .16 + p) + 1.2 * np.sin(k * .45 + p); t.rect(X, int(round(Y - e / 2)), 1, max(1, int(round(e))), c)

def cargo():
    cargos("cargo_olive", "#6e7148", 610)
    cargos("cargo_grey", "#83868a", 611, 1, more=lambda t: grease(t, [(100, 108, 10, 6), (150, 96, 6, 4)]))
    def hole(t): P = "#a8a4a4"; rip(t, 58, 126, 13, 7, P); rip(t, 196, 100, 10, 8, P); rip(t, 36, 118, 6, 5, P); light(t, 192, 110, 30, 30, 1.3)
    cargos("cargo_black", "#2c2c31", 612, 3, more=hole, zip="#8a8c94")
    cargos("cargo_tiger", "#8a8a5e", 613, 1, tiger)
    cargos("cargo_navy", "#35425c", 614, 0, zip="#c8a24c")
    def dirt(t):
        P = "#c0a684"; rip(t, 66, 104, 15, 10, P); rip(t, 76, 132, 9, 5, P); rip(t, 186, 118, 14, 9, P); rip(t, 226, 86, 6, 8, P); patch(t, 180, 74, 20, 17, "#5c6a78", "#e0d4b8"); r = t.r
        for _ in range(120): x, y = r.integers(0, 256), 149 - abs(r.normal(0, 26)); blob(t, x, y, r.uniform(.6, 2.2), r.uniform(.6, 2.6), "#3a2a1c", 0, .6)
    cargos("cargo_brown", "#75563c", 615, 3, more=dirt)
    cargos("cargo_rust", "#94503a", 616, 2, more=lambda t: rip(t, 188, 128, 10, 5, "#d8b4a0"))


# ------------------------------------------------------------ bike shorts
def lycra(name, color, seed, paint=None, grip=None):
    """paint(t, x of the outside seam, x of the front) once a leg, on top of plain cloth."""
    t = Tex(256, 256, color, seed=seed); L = dark(color, .6)
    for x0, o, i in LEGS:
        if paint: paint(t, o, x0 + 64)
        for x in (x0 + 46, x0 + 82, x0 + 10, x0 + 118): t.rect(x, 48, 1, 58, L, mix=.7)                                                                      # panels
    t.rect(0, 106, 256, 11, grip or dark(color, 1.5)); t.rect(0, 105, 256, 1, L); t.noise(4)
    for x0, o, i in LEGS: light(t, x0 + 64, 78, 16, 34, 1.22); light(t, x0 + 6, 70, 12, 30, 1.12)
    light(t, 24, 22, 18, 20, 1.15); light(t, 232, 22, 18, 20, 1.15); blob(t, 0, 40, 16, 14, L, 0, .35); blob(t, 256, 40, 16, 14, L, 0, .35); out(t, name)

def bibs():
    P, Y, C = "#ff2a8a", "#ffd21e", "#18c8c0"
    def turbo(t, o, f): t.rect(o - 12, 48, 24, 58, P); t.rect(o - 6, 48, 4, 58, Y); t.rect(o + 4, 48, 4, 58, C); say(t, "GRIP", o, 108, "#e8e4d4"); say(t, "GRIP", f + 6, 108, "#e8e4d4")
    lycra("lycra_91", "#17171c", 620, turbo, "#26262e")
    lycra("lycra_black", "#1d1d22", 621); lycra("lycra_navy", "#25304e", 622); lycra("lycra_grey", "#70747b", 623, grip="#4c5058")
    O, N = "#c4662c", "#1e2238"
    def molto(t, o, f): t.rect(o - 17, 48, 34, 58, O); [t.rect(o + s, 48, 1, 58, "#e8dcc4") for s in (-18, 17)]; say(t, "MOLTO", o, 78, N, 1, 2)
    lycra("lycra_molto", N, 624, molto, O)
    def champ(t, o, f): [t.rect((o // 128) * 128, 84 + k * 4, 128, 4, c) for k, c in enumerate(UCI)]
    lycra("lycra_rainbow", "#1c1c22", 625, champ, "#eceae4")
    def post(t, o, f): t.rect(o - 16, 48, 32, 58, "#eef0f4"); t.rect(o - 20, 48, 4, 58, "#cc2c38"); t.rect(o + 16, 48, 4, 58, "#cc2c38"); say(t, "LATE", o, 74, "#22356e", 1, 2)
    lycra("lycra_post", "#22356e", 626, post, "#cc2c38")
    def never(t, o, f): t.rect(o - 17, 48, 34, 58, "#f2efe6"); t.rect(o - 17, 48, 34, 12, "#d8322c"); t.rect(o - 17, 60, 34, 2, "#f08a28"); t.rect(o - 17, 94, 34, 12, "#16784a"); t.rect(o - 17, 92, 34, 2, "#f08a28"); say(t, "9", o, 68, "#d8322c", 3, 3)
    lycra("lycra_never", "#1c1c22", 627, never, "#16784a")


# ------------------------------------------------------------ work pants. The roll shows its lining: rows 246-255
def work(name, color, seed, lining, thread=None, more=None, pattern=None, knees=True):
    t = cloth(color, seed); L, H = dark(color, .62), thread or dark(color, 1.35)
    if pattern: pattern(t)
    seat(t, L, H); seams(t, L, H, 246)
    for x0, o, i in LEGS:
        light(t, x0 + 64, 92, 24, 40, 1.14); light(t, x0 + 64, 52, 44, 10, .84); light(t, x0 + 64, 158, 40, 9, .82)                                          # bends at the knee
        if knees: t.rect(x0 + 45, 112, 38, 62, L, mix=.18); stitch(t, [(x0 + 45, 112), (x0 + 82, 112), (x0 + 82, 174), (x0 + 45, 174), (x0 + 45, 112)], H, 3, 1)
        t.rect(o - 5 if o < 128 else o - 9, 92, 14, 22, L, mix=.22); t.rect(o - 5 if o < 128 else o - 9, 92, 14, 1, H)                                       # ruler pocket
    if more: more(t)
    t.scratches(14, [L, H], 6); t.rect(0, 238, 256, 1, L); t.rect(0, 246, 256, 10, lining); t.rect(0, 250, 256, 1, dark(lining, .8)); out(t, name)

def pants():
    work("work_tan", "#8a6f4a", 630, "#a88c60", more=lambda t: grease(t, [(88, 134, 9, 7)]) or t.scratches(12, ["#33291c", "#2a2a2a"], 6))
    work("work_black", "#2b2b30", 631, "#54545a"); work("work_grey", "#6c7076", 632, "#8e9298", more=lambda t: grease(t, [(78, 142, 11, 7), (204, 120, 7, 5)]))
    work("work_navy", "#2e3b56", 633, "#5a6a88", "#c89a4c")
    def hickory(t): t.rect(0, 0, 256, 246, "#3c5478"); [t.rect(x, 0, 2, 246, "#dce0e0") for x in range(0, 256, 5)]; t.noise(9)
    work("work_rail", "#46597a", 634, "#c8ccd0", "#e8e8e4", pattern=hickory)
    def painter(t):
        r = t.r; C = ("#3a8ac0", "#d8503c", "#e8b83c", "#4c9a6a", "#8a8c90", "#e88aa8")
        for _ in range(110): x, y, c = r.integers(0, 256), r.integers(10, 244), C[r.integers(6)]; e = r.uniform(.6, 3.2) * r.uniform(.4, 1); blob(t, x, y, e + .4, e + .4, c); (r.uniform() < .2) and t.rect(x, y, 1, r.integers(4, 14), c)
        for x, y in ((40, 74), (214, 80)): [t.rect(x + k * 4, y + (k % 2) * 2, 3, 13, C[0], mix=.8) for k in range(4)]                                       # wiped a hand on it
    work("work_paint", "#dcd8cc", 635, "#c4c0b4", "#a8a498", more=painter)
    def crew(t):
        for x0 in (0, 128): t.rect(x0, 184, 128, 14, "#d8e83c"); t.rect(x0, 188, 128, 6, "#d8dee4")
    work("work_orange", "#e8641c", 636, "#f09450", "#ffc890", more=crew, knees=False); work("work_yellow", "#dfae2c", 637, "#f0cc6c", "#8a6414", more=lambda t: grease(t, [(82, 128, 8, 6)]))


# ------------------------------------------------------------ running shorts
def runner(name, color, seed, stripe, trim=None, two=True):
    trim = trim or stripe; t = Tex(256, 256, color, seed=seed); L = dark(color, .7)
    t.rect(0, 0, 256, 9, trim); [t.rect(x, 0, 1, 9, dark(trim, .8)) for x in range(0, 256, 3)]; [t.rect(x, 6, 2, 26, "#f4f2ec") for x in (123, 131)]
    for q in range(0, 256, 128): light(t, q + 64, 66, 22, 26, 1.16); light(t, q + 8, 70, 14, 22, 1.1)
    for x0, o, i in LEGS:
        for a, w in (((-7, 4), (3, 4)) if two else ((-5, 10),)): t.rect(o + a, 48, w, 44, stripe)
        t.rect(x0, 88, 128, 4, trim)
        for k in range(15):                                                      # split up the side, piping round it
            w = 1 + k * 6 // 14; t.rect(o - w - 3, 78 + k, 2 * w + 7, 1, trim); t.rect(o - w, 80 + k, 2 * w + 1, 1, trim, 0)
        t.rect(i, 48, 1, 40, L)
    for a, b in ((0, 1),): t.rect(64, 9, 1, 39, stripe, mix=.0)
    for s in (62, 190): [t.rect(s + a, 9, w, 39, stripe) for a, w in ((-5, 4), (5, 4))] if two else t.rect(s - 3, 9, 10, 39, stripe)
    t.noise(4); t.rect(127, 32, 1, 16, L); out(t, name)

def running():
    runner("run_green", "#1c7a48", 640, "#f0ece0"); runner("run_pink", "#ff2a9a", 641, "#fff04c"); runner("run_blue", "#2c68c8", 642, "#f4b83c"); runner("run_red", "#c8302c", 643, "#f0ece0", two=False)
    runner("run_black", "#222228", 644, "#38e0d8"); runner("run_gold", "#dca428", 645, "#6c3a24", two=False)

def build():
    for fn in (cutoffs, cargo, bibs, pants, running): fn()
