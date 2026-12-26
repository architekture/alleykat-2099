"""Generates every texture and the bitmap font.  Run via tools/build_assets.sh
Facade/sign textures store an emission mask in alpha: 255 = unlit, lower = glowing."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from texlib import Tex, text_mask, glyph
import bags_tex, cities_tex, cities2_tex, tops_tex, bottoms_tex, hats_tex, shoes_tex, people_tex, pads_tex

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
GLOW = 40
def out(t, name): t.save(os.path.join(ROOT, "textures", name + ".png"))

# ---------------------------------------------------------------- font
def fine(m):
    """The same letter on a grid twice as fine. Where two dots touch only at a corner, the stairs between them become a slope; square corners stay square."""
    p = np.pad(m, 1)
    f = m.repeat(2, 0).repeat(2, 1)
    for y, x in zip(*np.nonzero(~m)):
        for dy, dx in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            if p[y + 1 + dy, x + 1] and p[y + 1, x + 1 + dx] and not p[y + 1 + dy, x + 1 + dx]:
                f[y * 2 + (dy > 0), x * 2 + (dx > 0)] = True
    return f


def font(name="alley", k=1):
    """alley: 5x7 dots, for screens inside the world. alley2: the same letters on a grid twice as fine, for text over it."""
    cols, cw, ch = 16, 6 * k, 9 * k
    t = Tex(cols * cw, 4 * ch + 4, "#ffffff", 0)
    lines = ['info face="%s" size=%d bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=0,0' % (name, 8 * k),
             'common lineHeight=%d base=%d scaleW=%d scaleH=%d pages=1 packed=0' % (10 * k, 8 * k, t.w, t.h), 'page id=0 file="%s.png"' % name]
    chars = []
    for i in range(64):
        x, y = (i % cols) * cw, (i // cols) * ch
        g = glyph(chr(32 + i))
        t.mask(fine(g) if k == 2 else g, x, y, "#ffffff", 255)
        ids = [32 + i] + ([64 + i] if 33 <= i <= 58 else [])   # lowercase reuses caps
        for c in ids:
            chars.append("char id=%d x=%d y=%d width=%d height=%d xoffset=0 yoffset=%d xadvance=%d page=0 chnl=15" % (c, x, y, 5 * k, 7 * k, k, 6 * k))
    lines += ["chars count=%d" % len(chars)] + chars
    t.save(os.path.join(ROOT, "fonts", name + ".png"))
    open(os.path.join(ROOT, "fonts", name + ".fnt"), "w").write("\n".join(lines) + "\n")


def fonts():
    font()
    font("alley2", 2)
    pads_tex.sheet(1, lambda g: g).save(os.path.join(ROOT, "fonts", "pads.png"))
    pads_tex.sheet(2, fine).save(os.path.join(ROOT, "fonts", "pads2.png"))

# ---------------------------------------------------------------- rider
def rider():
    t = Tex(32, 32, "#1b1b20").noise(8).shade_v(1.1, .85).rect(0, 29, 32, 2, "#34343c"); out(t, "shirt_arm")
    t = Tex(64, 64, "#48688f", seed=5).noise(12).noise(8, 2)
    for x in (0, 32): t.rect(x, 0, 1, 64, "#2c4468"); t.rect(x + 2, 0, 1, 64, "#b08a45", mix=.5)
    t.rect(12, 18, 12, 16, "#7f9fc0", mix=.5); t.rect(40, 30, 9, 7, "#c9b79a")   # worn patch + hole
    for x in range(40, 49, 2): t.rect(x, 30, 1, 7, "#dfe6ee")
    for x in range(64): t.rect(x, 64 - t.r.integers(2, 9), 1, 9, "#dfe6ee")      # frayed hem
    out(t, "denim")
    t = Tex(32, 32, "#c98f6b").noise(7).shade_v(1.05, .88); out(t, "skin")
    t = Tex(64, 64, "#c98f6b", seed=8).noise(6).shade_v(1.05, .9)                # tattooed forearm
    ink = "#2b3a4a"
    t.circle(16, 20, 8, ink, 6); t.line(16, 12, 16, 28, ink); t.line(8, 20, 24, 20, ink)
    t.text("SKID", 34, 14, ink); t.text("LIFE", 34, 23, ink); t.rect(0, 40, 64, 3, ink); t.rect(0, 46, 64, 1, ink)
    t.line(4, 34, 28, 30, ink, 2); out(t, "arm")
    # head wrap: u=.5 is the face
    t = Tex(64, 64, "#c98f6b", seed=9).noise(5)
    t.rect(0, 0, 17, 46, "#2a1a12"); t.rect(47, 0, 17, 46, "#2a1a12"); t.rect(0, 0, 64, 18, "#2a1a12")
    t.rect(17, 34, 3, 12, "#3a261a"); t.rect(44, 34, 3, 12, "#3a261a")            # sideburns
    t.rect(22, 42, 20, 14, "#8a5f48", mix=.55)                                    # stubble
    for x in (23, 34):
        t.rect(x, 24, 7, 2, "#24160e"); t.rect(x, 28, 7, 4, "#efe8dc"); t.rect(x + 2, 28, 3, 4, "#2d4a34"); t.rect(x + 3, 29, 1, 2, "#080808")
        t.rect(x, 27, 7, 1, "#6b4632")
    t.rect(30, 30, 4, 9, "#b87d5b"); t.rect(29, 38, 6, 2, "#8f5b41")
    t.rect(27, 45, 10, 2, "#7d3a32"); t.rect(28, 47, 8, 1, "#d39a7c"); out(t, "face")
    grown = np.zeros((64, 64)); grown[:46, :17] = grown[:46, 47:] = grown[:18] = grown[34:46, 17:20] = grown[34:46, 44:47] = 1; people_tex.mask("gus", grown, [(23, 28, 7, 4), (34, 28, 7, 4)])
    t = Tex(64, 32, "#d8d2c0", seed=4).noise(8)
    t.rect(26, 0, 12, 32, "#c2271f"); t.rect(30, 0, 4, 32, "#1c2f66")
    for x in (0, 13, 51): t.rect(x, 0, 1, 32, "#8d8878")
    t.rect(0, 28, 64, 4, "#1c2f66"); out(t, "cap")
    t = Tex(32, 16, "#1c2f66").noise(6).text("ATX99", 2, 4, "#f0ead8"); out(t, "brim")
    t = Tex(64, 32, "#f2eee2", seed=4).noise(6)                                   # climber's cap: big red dots
    for y in range(3): [t.circle(5 + x * 11 + (y % 2) * 5, 5 + y * 11, 3.6, "#d0241c") for x in range(6)]
    t.rect(0, 28, 64, 4, "#d0241c"); out(t, "cap_dots")
    t = Tex(32, 16, "#d0241c").noise(6).text("CLIMB", 2, 4, "#f2eee2"); out(t, "brim_dots")
    t = Tex(64, 32, "#3c7a4a", seed=6).noise(8)                                   # knit: ribs, folded cuff, woven label
    for x in range(0, 64, 3): t.rect(x, 0, 1, 32, "#24502e", mix=.6)
    t.rect(0, 13, 64, 1, "#1c4024"); t.rect(28, 19, 9, 6, "#e8d9a0"); t.rect(30, 21, 5, 2, "#3a2a1a"); out(t, "knit")
    t = Tex(64, 32, "#c9a86a", seed=7).noise(9)                                   # bucket hat: duck-hunter camo
    for k in range(26): t.circle(t.r.integers(0, 64), t.r.integers(0, 32), t.r.integers(2, 5), ("#5f6b3a", "#7a5a34", "#39452a")[k % 3])
    out(t, "bucket")
    t = Tex(32, 32, "#f0641c", seed=8).noise(9).rect(0, 7, 32, 6, "#f4f0e6").rect(0, 17, 32, 6, "#f4f0e6").shade_v(1.05, .9)
    t.scratches(7, ["#8a3a14", "#4a4040"], 5); out(t, "cone")
    t = Tex(32, 64, "#7a2ad0", seed=9).noise(5); t.rect(0, 0, 32, 12, "#b07a42")  # energy bar: bitten end, foil edge, loud wrapper
    for k in range(16): t.rect(t.r.integers(0, 31), t.r.integers(0, 11), 2, 1, "#6a4020")
    t.rect(0, 12, 32, 2, "#e8ecf0"); t.rect(0, 58, 32, 6, "#d0d4dc"); t.rect(4, 18, 24, 36, "#ffe83a")
    for k, ch in enumerate("BONK"): t.text(ch, 14, 19 + k * 9, "#d0246a")
    out(t, "wrapper")
    t = Tex(32, 32, "#e9e6dc").noise(5).rect(0, 6, 32, 3, "#c2271f").rect(0, 11, 32, 3, "#c2271f"); out(t, "sock")
    t = Tex(64, 32, "#1e1e22", seed=2).noise(9)                                   # canvas hi-top
    t.rect(0, 25, 64, 7, "#ece8dc"); t.rect(0, 27, 64, 1, "#b3261e")
    for x in range(4, 60, 7): t.rect(x, 21, 1, 3, "#d8d4c8")
    out(t, "canvas")
    t = Tex(32, 32, "#1e1e22").noise(7)
    for y in range(2, 30, 5): t.rect(6, y, 20, 2, "#efece2"); t.rect(4, y, 2, 2, "#a0a0a0"); t.rect(26, y, 2, 2, "#a0a0a0")
    out(t, "laces")
    t = Tex(16, 16, "#ece8dc").noise(6).rect(0, 13, 16, 1, "#b9b4a5"); out(t, "rubber")
    t = Tex(32, 32, "#1e1e22", 0); t.circle(16, 16, 15, "#f0ece0", alpha=255)
    for a in range(5):
        th = -np.pi / 2 + a * 2 * np.pi / 5
        for s in np.linspace(0, 11, 24):
            w = int((11 - s) * .42); t.rect(16 + np.cos(th) * s - w / 2, 16 + np.sin(th) * s - w / 2, w + 1, w + 1, "#22408c", 255)
    out(t, "patch")
    t = Tex(128, 64, "#1f2126", seed=6).noise(8).noise(5, 2)                      # messenger bag: flap face
    [t.rect(*r, "#ffd21e") for r in ((0, 0, 128, 3), (4, 50, 120, 3), (4, 3, 2, 48), (122, 3, 2, 48))]      # yellow piping
    for x in (28, 92): t.rect(x, 0, 9, 64, "#34373f"); t.rect(x + 1, 44, 7, 5, "#c6ccd4")
    t.rect(44, 38, 41, 6, "#cfd6de"); t.rect(44, 40, 41, 1, "#9aa4b0")            # reflective strip
    t.rect(47, 12, 35, 18, "#101114"); t.text("RUSH", 65, 15, "#e8641c", center=True); t.text("99", 65, 23, "#cfd6de", center=True)
    t.scratches(14, ["#3c4048", "#2a2c32"]); out(t, "bag")
    t = Tex(16, 32, "#2b2d33").noise(6).rect(1, 0, 1, 32, "#555a63").rect(14, 0, 1, 32, "#555a63"); out(t, "strap")
    t = Tex(32, 16, "#aeb6bf").noise(10).rect(1, 1, 30, 1, "#eef2f6").rect(11, 4, 10, 8, "#c2271f").rect(12, 5, 8, 2, "#ef6a58"); out(t, "buckle")

# ---------------------------------------------------------------- bike
def bike():
    t = Tex(64, 64, "#6f8f86", seed=11).noise(10).noise(10, 4)                    # beater: chips, rust, tape, stickers
    t.scratches(26, ["#b9bdb8", "#7a3c1c", "#5a2c14", "#3a4844"], 6)
    for _ in range(12): t.rect(t.r.integers(0, 60), t.r.integers(0, 60), t.r.integers(2, 6), t.r.integers(1, 5), "#8a4520")
    t.rect(6, 10, 26, 9, "#e9dfb4").text("NOPE", 8, 11, "#b01818"); t.rect(40, 34, 18, 9, "#1a1a1a").text("ATX", 41, 35, "#e8641c")
    t.rect(0, 50, 64, 5, "#2a2a2a"); out(t, "frame_beater")
    t = Tex(64, 64, "#b3202c", seed=12).noise(6).shade_v(1.25, .75)
    t.rect(0, 26, 64, 12, "#f0e6cc").text("KEIRIN", 14, 28, "#b3202c"); t.scratches(5, ["#e2a0a0"], 4); out(t, "frame_keirin")
    t = Tex(64, 64, "#24262e", seed=13).noise(5)
    for i in range(0, 128, 8): t.line(i, 0, i - 64, 64, "#2f323c")
    t.rect(0, 28, 64, 2, "#28e0d0"); t.rect(0, 36, 64, 1, "#e83aa8"); t.text("LOPRO", 16, 46, "#28e0d0"); out(t, "frame_lopro")
    t = Tex(16, 16, "#9aa2aa").noise(14).rect(0, 3, 16, 2, "#dfe6ec").rect(0, 11, 16, 2, "#5f666e"); out(t, "metal")
    t = Tex(16, 16, "#ffffff").noise(9); out(t, "noise")
    t = Tex(16, 16, "#d8d8d8").noise(10).rect(0, 0, 16, 1, "#707070").rect(0, 8, 16, 1, "#8a8a8a"); out(t, "tread")
    for name, n, c in (("spokes", 16, "#d4dae0"), ("spokes_dark", 10, "#4a4e58")):
        t = Tex(64, 64, c, 0)
        for a in np.arange(n) * 2 * np.pi / n:
            off = .22
            t.line(32 + np.cos(a - off) * 5, 32 + np.sin(a - off) * 5, 32 + np.cos(a) * 31, 32 + np.sin(a) * 31, c, 1, 255)
        t.circle(32, 32, 5, "#8d959e", alpha=255); out(t, name)
    for name, c, holes in (("ring_steel", "#8a8580", 5), ("ring_alloy", "#dfe4ea", 5), ("ring_disc", "#30343e", 0)):
        t = Tex(64, 64, c, 0); t.circle(32, 32, 31, c, alpha=255); t.a[..., :3] += t.r.uniform(-14, 14, (64, 64))[..., None]
        for a in np.arange(holes) * 2 * np.pi / max(holes, 1): t.circle(32 + np.cos(a) * 17, 32 + np.sin(a) * 17, 7, c, alpha=0)
        t.circle(32, 32, 29, "#202020", 27.5, 255)
        if not holes: t.circle(32, 32, 20, "#28e0d0", 18, 255)
        if name == "ring_steel": t.scratches(8, ["#7a3c1c"], 4)
        out(t, name)

# ---------------------------------------------------------------- city surfaces
def ground():
    def asphalt(w, h, s=1): return Tex(w, h, "#3b3a42", seed=s).noise(9).noise(5, 4)
    t = asphalt(64, 64, 20); t.scratches(4, ["#2a2930"], 14); out(t, "asphalt")
    t = asphalt(128, 64, 21)                                                     # full road width in U: 2 lanes each way
    for x in (62, 65): t.rect(x, 0, 2, 64, "#c79a2c")
    for x in (33, 94): t.rect(x, 0, 2, 26, "#b8b6ae")
    for x in (3, 123): t.rect(x, 0, 2, 64, "#a09e98", mix=.7)
    t.rect(20, 40, 9, 6, "#33323a"); out(t, "road")
    t = asphalt(64, 32, 22)
    for x in range(2, 64, 8): t.rect(x, 3, 4, 26, "#bdbbb2", mix=.85)
    out(t, "crosswalk")
    t = Tex(64, 64, "#8b8791", seed=23).noise(7).rect(0, 0, 64, 1, "#5f5c66").rect(0, 32, 64, 1, "#5f5c66").rect(0, 0, 1, 64, "#5f5c66").rect(32, 0, 1, 64, "#5f5c66")
    t.rect(40, 12, 4, 3, "#3f3d44"); out(t, "sidewalk")
    t = Tex(16, 16, "#a29ea6").noise(8).rect(0, 12, 16, 4, "#6d6a72"); out(t, "curb")
    t = Tex(64, 64, "#3f5a34", seed=24).noise(14).noise(8, 3); out(t, "grass")
    t = Tex(64, 64, "#9c5a44", seed=25).noise(8)
    for y in range(0, 64, 8):
        t.rect(0, y, 64, 1, "#87503e")
        for x in range((y // 8 % 2) * 8, 64, 16): t.rect(x, y, 1, 8, "#87503e")
    out(t, "brickpath")
    t = Tex(64, 64, "#1d3a4c", seed=26).noise(8, 2)
    for _ in range(26): t.rect(t.r.integers(0, 64), t.r.integers(0, 64), t.r.integers(3, 12), 1, ["#c8587a", "#e89050", "#3f7c90"][t.r.integers(3)])
    out(t, "water")
    t = Tex(32, 32, "#58545c", seed=27).noise(8).rect(0, 0, 32, 1, "#444048"); out(t, "roof")
    t = Tex(64, 64, "#a84e34", seed=28).noise(8)
    for y in range(0, 64, 8): t.rect(0, y, 64, 2, "#74301f")
    for x in range(0, 64, 8): t.rect(x, 0, 1, 64, "#8a3c28")
    out(t, "tileroof")

def facades():
    LIT = ["#ffd27a", "#ffe6b0", "#8fe8e0", "#ff9a5c"]
    def windows(name, base, frame, glass, nx, ny, ww, wh, lit=.25, seed=1, extra=None):
        t = Tex(64, 64, base, seed=seed).noise(7).noise(5, 4)
        cw, ch = 64 // nx, 64 // ny
        for j in range(ny):
            for i in range(nx):
                x, y = i * cw + (cw - ww) // 2, j * ch + (ch - wh) // 2
                on = t.r.random() < lit
                t.rect(x - 1, y - 1, ww + 2, wh + 2, frame)
                t.rect(x, y, ww, wh, LIT[t.r.integers(4)] if on else glass, GLOW + t.r.integers(0, 60) if on else 255)
                if on: t.rect(x, y + wh - 2, ww, 2, "#7a5a3a", 255)
                else: t.line(x + 1, y + wh - 2, x + ww - 3, y + 1, "#6a86a0")
        if extra: extra(t)
        out(t, name)
    windows("f_glass", "#26384e", "#41566e", "#2e4a66", 4, 4, 14, 13, .22, 31)
    windows("f_glass2", "#30283f", "#54486a", "#40335c", 8, 4, 6, 13, .3, 32)
    windows("f_office", "#8a8078", "#5c544e", "#33404e", 4, 4, 9, 9, .28, 33)
    def bricks(t):
        m = (np.arange(64) % 4 == 0)[:, None] & (t.a[..., 3] == 255); t.a[m, :3] *= .86
    windows("f_brick", "#8c4a38", "#d0bfa4", "#27303a", 4, 2, 8, 18, .3, 34, bricks)
    windows("f_lime", "#c8b48c", "#96805a", "#2c3440", 2, 2, 12, 22, .3, 35, bricks)
    windows("f_east", "#4f8a86", "#e6dcc0", "#2a2f38", 2, 2, 12, 14, .35, 36)
    t = Tex(64, 64, "#8f9298", seed=37).noise(6)
    for x in range(0, 64, 4): t.rect(x, 0, 1, 64, "#5e6168"); t.rect(x + 1, 0, 1, 64, "#b4b7bd")
    for _ in range(9): t.rect(t.r.integers(0, 60), t.r.integers(0, 40), 2, t.r.integers(6, 24), "#8a5434", mix=.6)
    out(t, "f_metal")
    # ground floors, one texture = one 4 m bay pair
    def shop(name, wall, awn, sign, seed, inside="#ffcf86"):
        t = Tex(128, 64, wall, seed=seed).noise(8)
        t.rect(4, 22, 78, 36, inside, GLOW + 30); t.rect(4, 22, 78, 1, "#ffffff", GLOW)
        for x in (4, 30, 56, 81): t.rect(x, 22, 2, 36, "#2a2622", 255)
        for i in range(9): t.rect(8 + i * 8, 44 + t.r.integers(-4, 3), 5, 14, ["#5a3a4a", "#3a4a5a", "#6a4a2a"][i % 3], 200)
        t.rect(90, 20, 22, 44, "#241c1a"); t.rect(93, 24, 16, 26, inside, GLOW + 50); t.rect(108, 42, 2, 5, "#d8c060")
        for x in range(0, 128, 8): t.rect(x, 12, 8, 9, awn if x // 8 % 2 else "#e8dfcc")
        t.rect(0, 0, 128, 11, "#181418"); t.text(sign, 64, 2, "#ffb347", alpha=GLOW, center=True)
        out(t, name)
    shop("s_drag1", "#b7a27c", "#b8501e", "VINYL * TEES * BOOKS", 41)
    shop("s_drag2", "#7a4334", "#2c6a5c", "LATE NIGHT COFFEE", 42, "#ffe0a0")
    shop("s_bar1", "#3a2230", "#7a1e4a", "DIRTY SIX SALOON", 43, "#ff5a8a")
    shop("s_bar2", "#22303c", "#1e5a7a", "SHOTS $99", 44, "#58d8e8")
    shop("s_east1", "#c8683c", "#2a8a7a", "TAQUERIA PEDERNALES", 45)
    shop("s_east2", "#4a6a4c", "#c89a2c", "FIXED GEAR REPAIR", 46, "#d8f0a0")
    t = Tex(128, 64, "#4a4854", seed=47).noise(6)
    for x in range(2, 128, 21): t.rect(x, 8, 18, 50, "#ffe2a8" if x % 2 else "#a8dce8", GLOW + 70); t.rect(x + 8, 8, 1, 50, "#2c2a34", 255)
    t.rect(0, 0, 128, 6, "#25232c"); out(t, "s_lobby")
    t = Tex(128, 64, "#c8b48c", seed=48).noise(7)
    for x in range(0, 128, 32): t.rect(x + 6, 20, 20, 44, "#4a3a30"); t.circle(x + 16, 21, 10, "#4a3a30"); t.rect(x + 13, 30, 6, 6, "#ffd48a", GLOW + 20)
    t.rect(0, 0, 128, 4, "#96805a"); out(t, "s_campus")
    t = Tex(128, 64, "#8f9298", seed=49).noise(6)
    t.rect(8, 12, 52, 52, "#5a5e68")
    for y in range(12, 64, 5): t.rect(8, y, 52, 1, "#3c4048")
    t.text("NO", 16, 26, "#e8641c", 2); t.text("BRAKES", 16, 44, "#28e0d0")
    t.rect(76, 22, 20, 42, "#3a3230"); t.rect(104, 20, 18, 14, "#ffcf86", GLOW + 40); out(t, "s_ware")

def signs():
    items = [("TACOS", "#ff5a3c"), ("BAR", "#ff3a9a"), ("LIVE MUSIC", "#38e8ff"), ("STAY WEIRD", "#a8ff48"), ("RAMEN 24HR", "#ffb03a"),
             ("PIZZA", "#ff4a4a"), ("TATTOO", "#c86aff"), ("KARAOKE", "#38ffb0"), ("BBQ", "#ff7a2a"), ("BIKES", "#48b0ff"),
             ("ARCADE", "#ffe83a"), ("HOTEL", "#ff5ac8")]
    for i, (s, c) in enumerate(items):
        words = s.split(" "); w = 64; h = 32
        t = Tex(w, h, "#14101c"); t.rect(1, 1, w - 2, 1, c, GLOW).rect(1, h - 2, w - 2, 1, c, GLOW).rect(1, 1, 1, h - 2, c, GLOW).rect(w - 2, 1, 1, h - 2, c, GLOW)
        if len(words) == 1:
            sc = 2 if len(s) <= 5 else 1; t.text(s, 32, 16 - 4 * sc + (1 if sc == 1 else 0), c, sc, GLOW, True)
        else:
            t.text(words[0], 32, 6, c, 1, GLOW, True); t.text(words[1], 32, 18, "#ffffff", 1, GLOW, True)
        out(t, "sign_%d" % i)
    ads = [("DRINK", "LONE STAR-SHIP", "#ff8a3a", "#28164a"), ("MOPAC EXPRESS", "NOW ONLY 4 HOURS", "#38e8ff", "#101c3c"), ("CONDOS", "FROM $99 MILLION", "#ff5ac8", "#1c1030"), ("Y'ALL", "MEANS ALL", "#a8ff48", "#102a24")]
    for i, (a, b, c, bg) in enumerate(ads):
        t = Tex(128, 64, bg, GLOW + 40).noise(5)
        for y in range(0, 64, 4): t.rect(0, y, 128, 1, "#000000", mix=.35)
        t.circle(108, 40, 26, c, 23, GLOW)
        t.text(a, 64, 14, c, 2 if len(a) < 10 else 1, GLOW, True); t.text(b, 64, 40, "#ffffff", 1, GLOW, True); out(t, "ad_%d" % i)
    murals = [("HOLA", "EAST AUSTIN", "#e8562a", "#1f8a8a", "#f4c542"), ("RIDE", "OR CRY", "#5a2a8a", "#ff5a9a", "#38d8c8"), ("DILLO", "FOREVER", "#24489a", "#f07a28", "#f0e0b0")]
    for i, (a, b, c1, c2, c3) in enumerate(murals):
        t = Tex(128, 64, c1, seed=60 + i)
        for k in range(0, 200, 24): t.line(k, 0, k - 64, 64, c2, 9)
        t.circle(100, 26, 18, c3); t.circle(100, 26, 13, c1); t.circle(100, 26, 7, c3)
        t.rect(4, 12, 72, 40, "#161218"); t.text(a, 40, 17, c3, 2 if len(a) < 6 else 1, center=True); t.text(b, 40, 38, "#ffffff", center=True)
        t.noise(8).noise(6, 4); out(t, "mural_%d" % i)
    t = Tex(64, 32, "#1d6b3a").rect(1, 1, 62, 30, "#1d6b3a")
    for i, s in enumerate(["GUADALUPE", "CONGRESS", "E 6TH ST", "CHICON", "E 4TH", "PEDERNALES", "11TH ST", "21ST ST"]):
        t = Tex(64, 16, "#1d6b3a", GLOW + 130); t.rect(0, 0, 64, 1, "#e8e8e0"); t.rect(0, 15, 64, 1, "#e8e8e0"); t.text(s, 32, 5, "#f4f4ec", alpha=GLOW + 60, center=True); out(t, "street_%d" % i)
    t = Tex(64, 32, "#120c1c", GLOW + 20)
    for x in range(-16, 64, 16):
        for w in range(6): t.line(x + w, 2, x + 12 + w, 16, "#ff9a28", 1, GLOW); t.line(x + 12 + w, 16, x + w, 30, "#ff9a28", 1, GLOW)
    out(t, "arrows")
    t = Tex(128, 32, "#f0f0e8", GLOW + 60)
    for y in range(0, 32, 8):
        for x in range((y // 8 % 2) * 8, 128, 16): t.rect(x, y, 8, 8, "#141414")
    out(t, "checker")
    t = Tex(128, 32, "#141018"); t.rect(0, 0, 128, 2, "#ff3a9a", GLOW); t.rect(0, 30, 128, 2, "#28e0d0", GLOW); t.text("ALLEYKAT 2099", 64, 6, "#ffffff", 1, GLOW, True); t.text("START", 64, 17, "#ffe83a", 1, GLOW, True); out(t, "banner_start")
    t = Tex(128, 32, "#141018"); t.rect(0, 0, 128, 2, "#a8ff48", GLOW); t.rect(0, 30, 128, 2, "#ff3a9a", GLOW); t.text("FINISH", 64, 9, "#a8ff48", 2, GLOW, True); out(t, "banner_finish")
    t = Tex(32, 32, "#e8641c")
    for x in range(-32, 64, 16): t.line(x, 0, x + 32, 32, "#f0ece0", 7)
    out(t, "barrier")

def props():
    t = Tex(64, 64, "#35502c", 0, seed=70)                                        # live-oak foliage cutout
    for _ in range(70):
        a, d = t.r.uniform(0, 6.28), t.r.uniform(0, 21)
        t.circle(32 + np.cos(a) * d * 1.25, 32 + np.sin(a) * d, t.r.uniform(3, 7), ["#2c4626", "#3d5c30", "#4c6c38", "#263c24"][t.r.integers(4)], alpha=255)
    t.a[..., :3] += t.r.uniform(-10, 10, (64, 64))[..., None]; out(t, "leaves")
    t = Tex(16, 32, "#54443a").noise(12)
    for x in range(0, 16, 4): t.rect(x, 0, 1, 32, "#3c3028")
    out(t, "bark")
    t = Tex(32, 32, "#d8d8d8", seed=71).noise(6).shade_v(1.1, .72).rect(0, 15, 32, 1, "#909090"); out(t, "carpaint")
    t = Tex(32, 32, "#1a2430").noise(4).line(4, 28, 24, 4, "#48627a", 3).rect(0, 0, 32, 1, "#0c1218"); out(t, "carglass")
    t = Tex(32, 32, "#1a1a1c", 0); t.circle(16, 16, 15, "#1a1a1c", alpha=255); t.circle(16, 16, 9, "#9aa0a8", alpha=255); t.circle(16, 16, 3, "#404448", alpha=255)
    for a in range(5): t.line(16, 16, 16 + np.cos(a * 1.257) * 8, 16 + np.sin(a * 1.257) * 8, "#404448", 1, 255)
    out(t, "carwheel")
    t = Tex(16, 16, "#fff4d0", GLOW); out(t, "headlight")
    t = Tex(16, 16, "#ff2020", GLOW); out(t, "taillight")
    t = Tex(32, 16, "#1c1c20").noise(5)
    for y in range(2, 14, 3): t.rect(3, y, 26, 1, "#6a6e76")
    t.rect(10, 5, 12, 6, "#e8e4d8").text("TX", 11, 5, "#1c2f66"); out(t, "grille")
    t = Tex(128, 32, "#dfe3e6", seed=72).noise(5)                                 # bus side
    t.rect(0, 4, 128, 13, "#1c2834")
    for x in range(0, 128, 14): t.rect(x, 4, 2, 13, "#c8ccd0")
    for x in (16, 44, 86, 100): t.rect(x, 6, 9, 9, "#ffe0a0", GLOW + 60)
    t.rect(0, 20, 128, 5, "#2458b8"); t.rect(0, 26, 128, 2, "#d02c2c"); t.text("CAP CITY", 40, 19, "#ffffff"); out(t, "bus_side")
    t = Tex(64, 64, "#dfe3e6").noise(5); t.rect(4, 14, 56, 28, "#1c2834"); t.rect(8, 3, 48, 9, "#101010"); t.text("99 DRAG", 32, 4, "#ffa020", alpha=GLOW, center=True)
    t.rect(4, 50, 9, 6, "#fff4d0", GLOW); t.rect(51, 50, 9, 6, "#fff4d0", GLOW); t.rect(0, 46, 64, 2, "#2458b8"); out(t, "bus_front")
    t = Tex(128, 64, "#e8a03a", seed=73).noise(6)                                 # food truck
    t.rect(30, 14, 60, 24, "#ffe6a8", GLOW + 40); t.rect(28, 8, 64, 6, "#c2271f"); t.rect(28, 38, 64, 3, "#8d9298")
    t.text("BREAKFAST", 60, 44, "#7a1e14", center=True); t.text("TACOS", 60, 53, "#7a1e14", center=True); t.rect(100, 16, 16, 14, "#1c2834"); out(t, "foodtruck")
    t = Tex(64, 64, "#d8b8a0", seed=74).noise(6)                                  # capitol pink granite
    for x in (4, 25, 46): t.rect(x, 8, 12, 22, "#3c3438"); t.rect(x + 2, 10, 8, 18, "#ffd890", GLOW + 60); t.rect(x, 40, 12, 18, "#3c3438"); t.rect(x + 2, 42, 8, 14, "#54404a")
    t.rect(0, 0, 64, 3, "#a88870"); t.rect(0, 33, 64, 3, "#a88870"); out(t, "granite")
    t = Tex(32, 32, "#d8b8a0", seed=75).noise(5)
    for x in range(0, 32, 8): t.rect(x, 0, 2, 32, "#a88870")
    out(t, "column")
    t = Tex(64, 64, "#d6c49c", seed=76).noise(5)                                  # campus tower shaft
    for x in range(6, 64, 16): t.rect(x, 0, 6, 64, "#3a3834"); [t.rect(x, y, 6, 3, "#b8a47c") for y in range(0, 64, 11)]
    for _ in range(6): t.rect(6 + 16 * t.r.integers(0, 4), 3 + 11 * t.r.integers(0, 5), 6, 8, "#ffcf86", GLOW + 40)
    out(t, "towershaft")
    t = Tex(64, 64, "#ff9a3c", GLOW + 70).noise(5); t.circle(32, 32, 26, "#2a1c14", alpha=255); t.circle(32, 32, 24, "#fff2d8", alpha=GLOW)
    for a in range(12): t.rect(31 + np.cos(a * .5236) * 20, 31 + np.sin(a * .5236) * 20, 2, 2, "#2a1c14", 255)
    t.line(32, 32, 32, 15, "#2a1c14", 2, 255); t.line(32, 32, 43, 38, "#2a1c14", 2, 255); out(t, "clock")
    t = Tex(16, 16, "#ff9a3c", GLOW).noise(8); out(t, "orangeglow")
    t = Tex(32, 32, "#ffffff", 0)
    yy, xx = np.mgrid[0:32, 0:32]; d = np.hypot(xx - 15.5, yy - 15.5) / 16
    t.a[..., 3] = np.clip(1 - d, 0, 1) * 255; out(t, "soft")
    for name, seed, big, n in (("blood_splat", 850, 7.5, 13), ("blood_drip", 851, 7.0, 4)):      # stains on the road: scripts/blood.gd
        t = Tex(32, 32, "#7a0a12", 0, seed); r = t.r; c = 16
        for k in range(9): a = r.uniform(0, 2 * np.pi); t.circle(c + np.cos(a) * big * .6, c + np.sin(a) * big * .6, big * r.uniform(.35, .7), "#7a0a12", alpha=255)
        t.circle(c, c, big, "#7a0a12", alpha=255)
        for k in range(n):                                                        # thrown off the edge, smaller the further they got
            a, d = r.uniform(0, 2 * np.pi), r.uniform(1.1, 2.0) * big; d = min(d, 14); t.line(c + np.cos(a) * big * .7, c + np.sin(a) * big * .7, c + np.cos(a) * d * .8, c + np.sin(a) * d * .8, "#7a0a12", 1, 255); t.circle(c + np.cos(a) * d, c + np.sin(a) * d, r.uniform(.7, 1.9), "#7a0a12", alpha=255)
        t.circle(c - 2, c - 2, big * .45, "#9a1620"); t.noise(5); out(t, name)
    t = Tex(16, 8, "#0a0810", 0); t.line(0, 1, 7, 5, "#0a0810", 2, 255); t.line(15, 1, 8, 5, "#0a0810", 2, 255); out(t, "bat")

def tucson():
    t = Tex(64, 64, "#e6ddcc", seed=80).noise(6).noise(6, 5)                      # plaster adobe, tinted per building
    for x in (10, 42):
        t.rect(x, 18, 13, 18, "#7a6a58"); t.rect(x + 2, 20, 9, 14, "#2c3038" if x == 10 else "#ffd27a", 255 if x == 10 else GLOW + 40); t.rect(x + 6, 20, 1, 14, "#4a3a2c", 255)
    for x in range(4, 64, 12): t.rect(x, 4, 4, 4, "#5a3c26")                      # vigas
    t.rect(0, 0, 64, 2, "#b8ac98"); out(t, "f_adobe")
    t = Tex(128, 64, "#e6ddcc", seed=81).noise(6).noise(6, 5)
    t.rect(8, 20, 18, 44, "#1f7a80"); t.rect(11, 24, 12, 16, "#155a60"); t.rect(22, 42, 2, 3, "#e8c860")
    for x in (40, 96): t.rect(x, 24, 20, 20, "#1f7a80"); t.rect(x + 2, 26, 16, 16, "#ffd27a", GLOW + 40); t.rect(x + 9, 26, 2, 16, "#1f7a80", 255)
    t.rect(70, 18, 18, 46, "#8a3a22"); t.rect(73, 22, 12, 38, "#5a2414")
    for x in range(4, 128, 12): t.rect(x, 6, 4, 4, "#5a3c26")
    t.rect(0, 56, 128, 8, "#b88a6a", mix=.5); out(t, "s_adobe")
    def shop(name, wall, awn, sign, seed, inside):
        t = Tex(128, 64, wall, seed=seed).noise(8); t.rect(4, 22, 78, 34, inside, GLOW + 30)
        for x in (4, 42, 81): t.rect(x, 22, 2, 34, "#2a2622", 255)
        for i in range(9): t.rect(8 + i * 8, 42 + t.r.integers(-4, 3), 5, 14, ["#5a3a4a", "#3a4a5a", "#6a4a2a"][i % 3], 200)
        t.rect(90, 20, 22, 44, "#241c1a"); t.rect(93, 24, 16, 26, inside, GLOW + 50)
        for x in range(0, 128, 8): t.rect(x, 12, 8, 9, awn if x // 8 % 2 else "#f0e6d0")
        t.rect(0, 0, 128, 11, "#181418"); t.text(sign, 64, 2, "#ffd24a", alpha=GLOW, center=True); out(t, name)
    shop("s_tuc1", "#d88a5a", "#c2271f", "PANADERIA LA LUNA", 82, "#ffdc9a"); shop("s_tuc2", "#3a8a8a", "#e8b02a", "SONORAN DOGS", 83, "#ffcf86")
    shop("s_tuc3", "#6a3a5a", "#2a6a9a", "RECORDS * TATTOO", 84, "#c89aff"); shop("s_tuc4", "#40302a", "#7a1e2a", "MEZCAL + NEON", 85, "#ff7a5a")
    t = Tex(128, 64, "#9a4a36", seed=86).noise(8)                                  # red-brick campus arcade
    for y in range(0, 64, 4): t.rect(0, y, 128, 1, "#7a3628")
    for x in range(0, 128, 32): t.rect(x + 6, 22, 20, 42, "#d8c8a8"); t.rect(x + 8, 26, 16, 38, "#3a2a26"); t.rect(x + 13, 32, 6, 6, "#ffd48a", GLOW + 20)
    t.rect(0, 0, 128, 4, "#d8c8a8"); out(t, "s_uabrick")
    t = Tex(64, 64, "#b07a52", seed=87).noise(12).noise(9, 4)                      # desert floor
    for _ in range(46): t.rect(t.r.integers(0, 62), t.r.integers(0, 62), t.r.integers(1, 4), t.r.integers(1, 3), ["#7a7a42", "#8a5a3a", "#d0a074", "#5a6a38"][t.r.integers(4)])
    out(t, "desert")
    t = Tex(64, 64, "#8a5442", seed=88).noise(12).noise(12, 5)
    for y in range(0, 64, 7): t.rect(0, y + int(t.r.integers(0, 3)), 64, 1, "#5e3830"); t.rect(t.r.integers(0, 40), y + 3, 22, 1, "#b0745a")
    t.scratches(18, ["#4e2e2a", "#b87c60"], 10); out(t, "rock")
    t = Tex(64, 64, "#c4a07a", seed=89).noise(7).noise(6, 6); t.scratches(20, ["#a8845e", "#d8b896"], 14); out(t, "sand")
    t = Tex(32, 64, "#4e7a44", seed=90).noise(8)
    for x in range(0, 32, 4): t.rect(x, 0, 1, 64, "#2f5230"); t.rect(x + 2, 0, 1, 64, "#76a060"); [t.rect(x + 2, y, 1, 1, "#e8e0b8") for y in range(x % 8 // 2, 64, 5)]
    out(t, "saguaro")
    t = Tex(64, 64, "#7a9a3a", 0, seed=91)                                         # airy palo verde / palm cutouts
    for _ in range(150):
        a, d = t.r.uniform(0, 6.28), t.r.uniform(0, 27); t.circle(32 + np.cos(a) * d, 32 + np.sin(a) * d * .8, t.r.uniform(1, 2.8), ["#8aa844", "#a8b84a", "#6a8a38", "#d8c848"][t.r.integers(4)], alpha=255)
    out(t, "paloverde")
    t = Tex(64, 32, "#5a7a3a", 0, seed=92); t.line(0, 14, 40, 8, "#6a5a30", 2, 255); t.line(40, 8, 62, 20, "#6a5a30", 2, 255)
    for x in range(4, 62, 3): y = 14 - 6 * min(x, 40) / 40 + max(0, x - 40) * .55; t.line(x, y, x + 3, y + 11, "#4e7a3a", 1, 255); t.line(x, y, x + 3, y - 6, "#6a963e", 1, 255)
    out(t, "frond")
    t = Tex(32, 32, "#2a9aa0", seed=93)                                            # tiled courthouse dome
    for y in range(0, 32, 4):
        for x in range(0, 32, 4): t.rect(x, y, 3, 3, ["#2a9aa0", "#e8b83a", "#d8603a", "#58c0b8", "#2a6a9a"][t.r.integers(5)])
    out(t, "mosaic")
    t = Tex(64, 32, "#9a4a36", seed=94).noise(6); t.rect(0, 0, 64, 32, "#e8d8b8", mix=.0)
    for y in range(0, 32, 4): t.rect(0, y, 64, 1, "#7a3628")
    for x in (6, 28, 50): t.rect(x, 8, 8, 18, "#e8dcc4"); t.rect(x + 1, 10, 6, 15, "#ffd890" if x == 28 else "#33302e", GLOW + 50 if x == 28 else 255)
    out(t, "oldmain")
    for i, (w, c) in enumerate((("MEZCAL", "#a8ff48"), ("TAMALES", "#ff7a2a"), ("RASPADOS", "#38e8ff"), ("BIRRIA", "#ff4a4a"), ("VINYL", "#c86aff"), ("MOTEL", "#ff5ac8"))):
        t = Tex(64, 32, "#14101c")
        for r in ((1, 1, 62, 1), (1, 30, 62, 1), (1, 1, 1, 30), (62, 1, 1, 30)): t.rect(*r, c, GLOW)
        sc = 2 if len(w) <= 5 else 1; t.text(w, 32, 16 - 4 * sc + (sc == 1), c, sc, GLOW, True); out(t, "sign_%d" % (12 + i))
    for i, (a, b, c1, c2, c3) in enumerate((("VIVA", "HOLLYWOOD", "#d8482a", "#f0a030", "#2ac0b0"), ("520", "TIL I DIE", "#3a2a7a", "#e85a8a", "#f4c542"), ("AGUA", "ES VIDA", "#1a7a8a", "#58c8c0", "#f0e0b0"))):
        t = Tex(128, 64, c1, seed=95 + i)
        for k in range(0, 14): a0 = k * .46; t.line(100, 40, 100 + np.cos(a0) * 90, 40 + np.sin(a0) * 90, c2, 5)
        t.circle(100, 40, 17, c3); t.circle(100, 40, 12, c1); t.rect(4, 12, 72, 40, "#161218"); t.text(a, 40, 17, c3, 2, center=True); t.text(b, 40, 38, "#ffffff", center=True)
        t.noise(8).noise(6, 4); out(t, "mural_%d" % (3 + i))
    for i, w in enumerate(["UNIVERSITY", "4TH AVE", "CONGRESS", "GRANDE", "SPEEDWAY", "GATES PASS"]):
        t = Tex(64, 16, "#1d6b3a", GLOW + 130); t.rect(0, 0, 64, 1, "#e8e8e0"); t.rect(0, 15, 64, 1, "#e8e8e0"); t.text(w, 32, 5, "#f4f4ec", alpha=GLOW + 60, center=True); out(t, "street_%d" % (8 + i))
    t = Tex(128, 32, "#f0ece0", seed=98).noise(5); t.rect(0, 4, 128, 13, "#1c2834")
    for x in range(0, 128, 14): t.rect(x, 4, 2, 13, "#c8ccd0")
    for x in (16, 44, 86, 100): t.rect(x, 6, 9, 9, "#ffe0a0", GLOW + 60)
    t.rect(0, 19, 128, 9, "#e8782a"); t.rect(0, 28, 128, 2, "#f4c542"); t.text("SUN LINE", 40, 20, "#ffffff"); out(t, "bus_side_t")
    t = Tex(64, 64, "#f0ece0").noise(5); t.rect(4, 14, 56, 28, "#1c2834"); t.rect(8, 3, 48, 9, "#101010"); t.text("4 SPDWY", 32, 4, "#ffa020", alpha=GLOW, center=True)
    t.rect(4, 50, 9, 6, "#fff4d0", GLOW); t.rect(51, 50, 9, 6, "#fff4d0", GLOW); t.rect(0, 46, 64, 3, "#e8782a"); out(t, "bus_front_t")

def sanfran():
    RAINBOW = ["#e8302a", "#f08a24", "#f4d22a", "#3aa84a", "#2a5ac8", "#7a3aa8"]
    # painted ladies: near-white so each house gets its own colour
    t = Tex(64, 64, "#f0ece4", seed=110).noise(5)
    for y in range(0, 64, 3): t.rect(0, y, 64, 1, "#d4cec4")                       # clapboard
    for j in (0, 32):
        t.rect(0, j, 64, 3, "#ffffff"); t.rect(0, j + 3, 64, 1, "#8a8078")
        for x in range(2, 64, 5): t.rect(x, j + 4, 2, 2, "#ffffff")                # dentils
        for i, x in enumerate((5, 26, 47)):
            on = (i + j) % 3 == 1; t.rect(x, j + 8, 12, 21, "#ffffff"); t.rect(x + 2, j + 10, 8, 17, "#ffd890" if on else "#2a323e", GLOW + 40 if on else 255); t.rect(x + 2, j + 18, 8, 1, "#ffffff", 255); t.rect(x - 1, j + 7, 14, 1, "#8a8078")
    out(t, "f_vict")
    t = Tex(128, 64, "#f0ece4", seed=111).noise(5)                                 # garage, stoop, front door
    for y in range(0, 64, 4): t.rect(0, y, 128, 1, "#d8d2c8")
    t.rect(0, 0, 128, 4, "#ffffff"); t.rect(8, 22, 50, 42, "#ffffff"); t.rect(11, 25, 44, 39, "#c8c0b4")
    for y in range(25, 64, 10): t.rect(11, y, 44, 1, "#8a8278")
    for x in range(14, 52, 10): t.rect(x, 28, 7, 5, "#39424e")
    for i in range(8): t.rect(78 - i * 1.5, 62 - i * 3, 34 + i * 1.5, 3, "#b8b0a6" if i % 2 else "#9a9288")
    t.rect(84, 8, 22, 32, "#ffffff"); t.rect(87, 11, 16, 29, "#5a2420"); t.rect(89, 13, 12, 10, "#ffd890", GLOW + 30); t.rect(112, 10, 10, 18, "#ffffff"); t.rect(114, 12, 6, 14, "#2a323e"); out(t, "s_vict")
    t = Tex(64, 64, "#f0e6d6", seed=112).noise(6).noise(5, 5)                      # marina stucco
    for j in (0, 32):
        for i, x in enumerate((6, 36)):
            on = (i + j // 32) % 2; t.rect(x, j + 8, 21, 17, "#8a5a44"); [t.rect(x + 2 + k * 6, j + 10, 5, 13, "#ffcf86" if on else "#2c3642", GLOW + 40 if on else 255) for k in range(3)]
        t.rect(0, j, 64, 2, "#c8b8a0")
    out(t, "f_stucco")
    def shop(name, wall, awn, sign, seed, inside, alt="#f4ecdc"):
        t = Tex(128, 64, wall, seed=seed).noise(8); t.rect(4, 22, 78, 34, inside, GLOW + 30)
        for x in (4, 30, 56, 81): t.rect(x, 22, 2, 34, "#2a2622", 255)
        for i in range(9): t.rect(8 + i * 8, 42 + t.r.integers(-4, 3), 5, 14, ["#5a3a4a", "#3a4a5a", "#6a4a2a"][i % 3], 200)
        t.rect(90, 20, 22, 44, "#241c1a"); t.rect(93, 24, 16, 26, inside, GLOW + 50)
        for x in range(0, 128, 8): t.rect(x, 12, 8, 9, (RAINBOW[x // 8 % 6] if awn == "rainbow" else awn) if awn == "rainbow" or x // 8 % 2 else alt)
        t.rect(0, 0, 128, 11, "#181418"); t.text(sign, 64, 2, "#ffd24a", alpha=GLOW, center=True); out(t, name)
    shop("s_sf1", "#4a2a4a", "rainbow", "DISCO DONUTS", 113, "#ff8ac8"); shop("s_sf2", "#2a4a5a", "rainbow", "CAMERAS + COFFEE", 114, "#ffe0a0"); shop("s_sf3", "#6a2a2a", "#c2271f", "BURRITOS TIL 3AM", 115, "#ffcf86")
    shop("s_sf4", "#c8b48c", "#2a5a9a", "SOURDOUGH + SONS", 116, "#ffe6b0"); shop("s_sf5", "#3a6a6a", "#e86a3a", "CRAB SHACK", 117, "#a8f0e0"); shop("s_sf6", "#28283a", "#38b0c8", "AI JUICE BAR", 118, "#b0ffd0")
    t = Tex(64, 32, "#3b3a42", seed=119).noise(9)                                  # rainbow crosswalk
    for k, c in enumerate(RAINBOW): t.rect(0, 2 + k * 4.7, 64, 5, c, mix=.88)
    t.noise(8); out(t, "crosswalk_pride")
    t = Tex(64, 32, "#ffffff", 0, seed=120); [t.rect(0, 2 + k * 4.7, 64, 5, c, 255) for k, c in enumerate(RAINBOW)]; out(t, "prideflag")
    t = Tex(64, 64, "#6a7a3e", seed=121).noise(12).noise(9, 4)                     # presidio meadow and coastal cliff
    for _ in range(60): t.rect(t.r.integers(0, 62), t.r.integers(0, 62), 1, t.r.integers(1, 4), ["#9aa04e", "#4e6432", "#c0b060", "#e88a30"][t.r.integers(4)])
    out(t, "meadow")
    t = Tex(64, 64, "#77705a", seed=122).noise(12).noise(12, 5); t.scratches(26, ["#4c4a3c", "#9a9478", "#5e6e44"], 10); out(t, "cliff")
    for name, cols, sx, sy, n, seed in (("cypress", ["#20382a", "#2c4a34", "#182c22", "#3a5a3c"], 1.35, .62, 90, 123), ("euc", ["#5a7058", "#6e866a", "#465a48", "#88987a"], .8, 1.15, 75, 124)):
        t = Tex(64, 64, cols[0], 0, seed=seed)
        for _ in range(n): a, d = t.r.uniform(0, 6.28), t.r.uniform(0, 21); t.circle(32 + np.cos(a) * d * sx, 32 + np.sin(a) * d * sy, t.r.uniform(2, 6), cols[t.r.integers(4)], alpha=255)
        t.a[..., :3] += t.r.uniform(-8, 8, (64, 64))[..., None]; out(t, name)
    t = Tex(16, 64, "#c8b8a4", seed=125).noise(8); [t.rect(t.r.integers(0, 14), t.r.integers(0, 60), 3, t.r.integers(6, 18), ["#8a7462", "#e0d4c4", "#a88c74"][k % 3]) for k in range(10)]; out(t, "eucbark")
    O = "#c8442c"                                                                  # international orange
    t = Tex(32, 32, O, seed=126).noise(6); t.rect(0, 0, 32, 1, "#8a2c1e"); t.rect(0, 0, 1, 32, "#8a2c1e"); [t.rect(x, y, 1, 1, "#e87a5a") for x in range(3, 32, 7) for y in range(3, 32, 7)]; out(t, "gg")
    t = Tex(32, 32, O, 0, seed=127); t.rect(0, 0, 32, 3, O, 255); t.rect(0, 29, 32, 3, O, 255); [t.rect(x, 0, 2, 32, O, 255) for x in range(0, 32, 5)]; out(t, "gg_rail")
    t = Tex(64, 32, O, 0, seed=128); t.rect(0, 0, 64, 4, O, 255); t.rect(0, 28, 64, 4, O, 255)
    for x in (0, 32): t.line(x, 2, x + 16, 29, O, 3, 255); t.line(x + 16, 29, x + 31, 2, O, 3, 255); t.rect(x, 0, 3, 32, O, 255)
    out(t, "gg_truss")
    t = Tex(64, 64, "#e8dcc8", seed=129).noise(5)                                  # ferry building arcade / clock tower stone
    for x in (4, 36): t.rect(x, 18, 24, 46, "#c8b8a0"); t.circle(x + 12, 20, 12, "#c8b8a0"); t.rect(x + 3, 22, 18, 42, "#ffd890", GLOW + 50); t.rect(x + 11, 22, 2, 42, "#5a4a3a", 255); t.rect(x + 3, 42, 18, 2, "#5a4a3a", 255)
    t.rect(0, 0, 64, 4, "#b8a890"); out(t, "ferry")
    t = Tex(64, 64, "#e0dcd4", seed=130).noise(5)                                  # pyramid / slim tower windows
    for y in range(2, 64, 5): t.rect(0, y, 64, 3, "#3a4250"); [t.rect(int(x), y, 5, 3, "#ffd890", GLOW + 40) for x in t.r.integers(0, 58, 3)]
    out(t, "f_ribbon")
    t = Tex(64, 128, "#d8c49a", seed=131).noise(5)                                 # movie palace front
    t.rect(0, 0, 64, 6, "#a88a5a"); t.rect(12, 14, 40, 56, "#b89a68"); t.rect(16, 20, 32, 46, "#8a3a4a"); t.circle(32, 22, 16, "#8a3a4a"); t.rect(20, 28, 24, 34, "#ffd890", GLOW + 40); [t.rect(x, 28, 1, 34, "#6a4a2a", 255) for x in range(20, 45, 6)]
    t.rect(2, 86, 60, 13, "#fff2d0", GLOW + 20); t.text("BIKE NITE", 32, 89, "#c2271f", center=True, alpha=255); t.rect(8, 102, 48, 26, "#ffcf86", GLOW + 40); [t.rect(x, 102, 2, 26, "#3a2a22", 255) for x in range(8, 57, 8)]; out(t, "theatre")
    t = Tex(16, 96, "#2a1420", seed=132); t.rect(0, 0, 16, 96, "#c2271f"); t.rect(1, 1, 14, 94, "#28101c")
    for k, ch in enumerate("CASTRO"): t.text(ch, 6, 6 + k * 15, "#ff5a8a", 1, GLOW); t.rect(3, 15 + k * 15, 10, 1, "#ffe83a", GLOW)
    out(t, "blade")
    for i, (w, c) in enumerate((("DIM SUM", "#ff4a4a"), ("DISCO", "#ff5ac8"), ("OYSTERS", "#38e8ff"), ("FOG CITY", "#c8d8ff"), ("TIKI", "#a8ff48"), ("VINYL", "#ffb03a"))):
        t = Tex(64, 32, "#14101c")
        for r in ((1, 1, 62, 1), (1, 30, 62, 1), (1, 1, 1, 30), (62, 1, 1, 30)): t.rect(*r, c, GLOW)
        sc = 2 if len(w) <= 5 else 1; t.text(w, 32, 16 - 4 * sc + (sc == 1), c, sc, GLOW, True); out(t, "sign_%d" % (18 + i))
    for i, (a, b, c1, c2, c3) in enumerate((("KARL", "THE FOG", "#6a7a9a", "#a8b8d0", "#f0f0ff"), ("LOVE", "IS LOVE", "#8a2a7a", "#f08a24", "#f4d22a"), ("BOMB", "THE HILLS", "#1a5a6a", "#e8562a", "#f4c542"))):
        t = Tex(128, 64, c1, seed=133 + i)
        for k in range(6): t.circle(104, 74, 60 - k * 8, RAINBOW[k] if i == 1 else (c2 if k % 2 else c1))
        if i != 1: t.circle(100, 24, 12, c3)
        t.rect(4, 12, 72, 40, "#161218"); t.text(a, 40, 17, c3, 2, center=True); t.text(b, 40, 38, "#ffffff", center=True); t.noise(8).noise(6, 4); out(t, "mural_%d" % (6 + i))
    for i, w in enumerate(["MARKET ST", "CASTRO ST", "18TH ST", "DIVISADERO", "LOMBARD", "PRESIDIO", "GOLDEN GATE"]):
        w2 = w if len(w) < 11 else "GG BRIDGE"
        t = Tex(64, 16, "#1d6b3a", GLOW + 130); t.rect(0, 0, 64, 1, "#e8e8e0"); t.rect(0, 15, 64, 1, "#e8e8e0"); t.text(w2, 32, 5, "#f4f4ec", alpha=GLOW + 60, center=True); out(t, "street_%d" % (14 + i))
    t = Tex(128, 32, "#e8dcb8", seed=137).noise(5); t.rect(0, 4, 128, 13, "#1c2834")      # vintage streetcar
    for x in range(0, 128, 9): t.rect(x, 4, 2, 13, "#e8dcb8")
    for x in (11, 29, 65, 92, 110): t.rect(x, 6, 7, 9, "#ffe0a0", GLOW + 60)
    t.rect(0, 18, 128, 14, "#1f5a3a"); t.rect(0, 18, 128, 1, "#c8a03a"); t.text("F MARKET", 40, 21, "#e8c860"); out(t, "bus_side_sf")
    t = Tex(64, 64, "#e8dcb8").noise(5); [t.rect(x, 14, 17, 26, "#1c2834") for x in (4, 23, 43)]; t.rect(12, 3, 40, 9, "#101010"); t.text("F LINE", 32, 4, "#ffa020", alpha=GLOW, center=True); t.rect(0, 43, 64, 21, "#1f5a3a"); t.circle(32, 52, 5, "#fff4d0", alpha=GLOW); out(t, "bus_front_sf")

def fits():
    # ---- tops. Layers over bare skin, so cut-outs are real holes. u=.5 is the chest, u=.25/.75 the sides
    t = Tex(128, 64, "#e9e4d6", seed=140).noise(5)
    for x in range(0, 128, 3): t.rect(x, 0, 1, 64, "#cfc8b6")                      # ribbed
    t.text("NO", 64, 24, "#1c2f66", 1, center=True); t.text("BRAKES", 64, 33, "#1c2f66", 1, center=True); t.rect(46, 42, 37, 1, "#c2271f"); t.scratches(5, ["#8a7a5a"], 6)
    for cx in (32, 96): t.circle(cx, 6, 14, "#c2271f", alpha=255); t.circle(cx, 6, 12.6, "#e9e4d6", alpha=0)
    t.circle(64, -1, 15, "#c2271f", alpha=255); t.circle(64, -1, 13.6, "#e9e4d6", alpha=0)
    t.circle(0, -3, 12, "#e9e4d6", alpha=0); t.circle(128, -3, 12, "#e9e4d6", alpha=0); out(t, "tank")
    P = ["#ff2a8a", "#18c8c0", "#ffd21e", "#7a2ae0", "#ff7a1e"]                    # '90s team kit: every colour, all at once
    t = Tex(128, 64, "#18c8c0", seed=141)
    for k in range(-2, 9): t.line(k * 18, 64, k * 18 + 30, 0, P[k % 5], 9)
    for k in range(22):
        x, y = t.r.integers(0, 128), t.r.integers(0, 64); c = ["#111118", "#ffffff", "#ffd21e", "#ff2a8a"][k % 4]
        if k % 3 == 0: t.line(x, y, x + 5, y - 4, c, 2); t.line(x + 5, y - 4, x + 9, y + 1, c, 2); t.line(x + 9, y + 1, x + 14, y - 4, c, 2)
        elif k % 3 == 1: t.circle(x, y, 3, c, 1.6)
        else: [t.rect(x + i, y + i, 6 - 2 * i, 1, c) for i in range(3)]
    t.rect(34, 21, 61, 13, "#111118"); t.rect(34, 21, 61, 1, "#ffffff"); t.rect(34, 33, 61, 1, "#ffffff"); t.text("TURBO", 64, 24, "#ffd21e", 1, center=True); t.text("GEL", 64, 38, "#ffffff", 1, center=True)
    t.rect(63, 0, 2, 18, "#c8ccd4"); t.rect(0, 0, 128, 4, "#ff2a8a"); t.rect(104, 44, 24, 1, "#111118"); t.rect(0, 44, 24, 1, "#111118"); [t.rect(x, 44, 1, 14, "#111118") for x in (8, 120)]      # zip, collar, back pockets
    for x, y, w, h in ((38, 43, 14, 5), (42, 48, 17, 4), (49, 52, 8, 3), (75, 9, 5, 9), (78, 14, 7, 7), (82, 42, 6, 14), (87, 47, 5, 6), (12, 24, 12, 4), (16, 28, 9, 3), (108, 16, 4, 10)):                                          # crashed in it, twice
        t.rect(x - 1, y - 1, w + 2, h + 2, "#e8e0d0"); t.rect(x, y, w, h, "#e8e0d0", 0); [t.rect(x + i, y, 1, h, "#e8e0d0", 255) for i in range(5, w, 9) if w == 17]
    for x in range(0, 128, 2): t.rect(x, 64 - t.r.integers(0, 6) * (1 if 60 < x < 100 or x < 14 else 0), 2, 8, "#e8e0d0", 0)
    t.noise(5); out(t, "jersey")
    t = Tex(32, 32, "#ff2a8a", seed=142)
    for k in range(-1, 4): t.line(k * 12, 32, k * 12 + 16, 0, P[(k + 1) % 5], 5)
    for x in range(0, 32, 2): t.rect(x, 32 - t.r.integers(1, 10), 2, 12, "#e8e0d0", 0)
    t.rect(10, 8, 7, 4, "#e8e0d0", 0); t.noise(5); out(t, "jersey_arm")
    # ---- cloth of cargo shorts and work pants, for what hangs on the rail (the ones people wear: bottoms_tex.py)
    t = Tex(64, 64, "#6e7148", seed=143).noise(9).noise(7, 3)
    for x in (0, 32): t.rect(x, 0, 1, 64, "#4a4c30"); t.rect(x + 2, 0, 1, 64, "#8c8f62", mix=.6)
    t.rect(0, 58, 64, 1, "#4a4c30"); t.rect(0, 62, 64, 2, "#55583a"); out(t, "cargo")
    t = Tex(64, 64, "#8a6f4a", seed=146).noise(8).noise(6, 3)
    for x in (0, 32): t.rect(x, 0, 1, 64, "#5c4830"); t.rect(x + 2, 0, 1, 64, "#b89a6c", mix=.6)
    t.rect(8, 30, 15, 20, "#7a613f"); t.rect(8, 30, 15, 1, "#b89a6c"); t.rect(8, 49, 15, 1, "#b89a6c"); t.scratches(9, ["#33291c", "#2a2a2a"], 6); out(t, "canvaspant")
    # ---- shoes
    t = Tex(64, 32, "#f1efe8", seed=147).noise(5); t.rect(0, 0, 64, 5, "#1c5a3c"); t.rect(0, 26, 64, 1, "#c9c4b6")
    for x in range(2, 64, 5): t.rect(x, 7, 2, 1, "#c9c4b6")
    out(t, "lowtop")
    t = Tex(32, 32, "#f1efe8").noise(5).rect(4, 0, 24, 32, "#1c5a3c")
    for y in range(2, 30, 5): t.rect(6, y, 20, 2, "#ffffff"); t.rect(4, y, 2, 2, "#c8b46a"); t.rect(26, y, 2, 2, "#c8b46a")
    out(t, "lowlaces")
    t = Tex(32, 32, "#1c5a3c", 0); [t.line(x, 31, x + 9, 0, "#1c5a3c", 5, 255) for x in (0, 11, 22)]; out(t, "stripes")
    t = Tex(64, 32, "#eceff4", seed=148).noise(4)
    for k in range(-1, 5): t.line(k * 16, 32, k * 16 + 12, 0, "#ff5a1e" if k % 2 else "#18181e", 3)
    [t.rect(x, 18, 3, 2, "#18181e") for x in range(3, 64, 8)]; t.rect(0, 0, 64, 4, "#18181e"); out(t, "roadshoe")
    # ---- bags
    t = Tex(128, 64, "#b8301f", seed=149).noise(8).noise(5, 2); t.rect(0, 0, 128, 21, "#efe4c8"); t.rect(0, 21, 128, 3, "#17171c")    # colour-blocked paper-route bag
    t.rect(4, 58, 120, 2, "#efe4c8"); t.text("DAILY GRIND", 64, 7, "#17171c", 1, center=True)
    for x in (28, 92): t.rect(x, 0, 9, 64, "#17171c"); t.rect(x + 1, 46, 7, 5, "#c6ccd4")
    t.scratches(10, ["#7a1c10", "#d8644c"]); out(t, "bag_b")
    t = Tex(128, 64, "#2c3a30", seed=150).noise(6)                                                                                     # camo sling
    for k in range(60): t.circle(t.r.integers(0, 128), t.r.integers(0, 64), t.r.integers(3, 8), ("#4c5c3a", "#1a2420", "#77734a", "#2c3a30")[k % 4])
    t.noise(6); t.rect(0, 48, 128, 3, "#ff7a1e"); t.rect(56, 0, 14, 64, "#17171c"); t.rect(57, 42, 12, 7, "#c6ccd4"); t.rect(84, 14, 30, 15, "#ff7a1e"); t.text("SF99", 87, 18, "#17171c"); out(t, "bag_c")
    t = Tex(128, 64, "#e0b21e", seed=151).noise(6).noise(5, 2)                                                                         # rolltop: welded tarp
    t.rect(0, 0, 128, 14, "#c89a14"); [t.rect(0, y, 128, 1, "#8a6a0c") for y in (4, 9, 13)]; t.rect(30, 24, 68, 34, "#d2a418"); t.rect(30, 24, 68, 1, "#8a6a0c"); t.rect(30, 57, 68, 1, "#8a6a0c")
    t.rect(34, 40, 60, 4, "#e6ecf2"); t.text("WET CARGO", 64, 29, "#17171c", center=True); t.rect(0, 60, 128, 4, "#17171c"); t.scratches(12, ["#a07c10", "#f0cc50", "#5a5040"]); out(t, "bag_roll")
    # ---- city helmet: matte shell, vents, visor
    t = Tex(64, 32, "#d9dcd6", seed=152).noise(4)
    for x in (2, 10, 18, 26, 34, 42, 50, 58): t.rect(x, 9, 3, 6, "#26282c"); t.rect(x, 8, 3, 1, "#f4f6f2")
    t.rect(0, 29, 64, 3, "#26282c"); t.rect(50, 20, 9, 4, "#e8641c"); t.scratches(6, ["#8a8c88"], 5); out(t, "helmet")

def garage():
    # ---- globe: longitude across, latitude up
    W, H = 256, 128; t = Tex(W, H, "#3f8f92", seed=160).noise(6).noise(5, 4); LAND = [
        ("#e0b46a", [(-168, 66), (-156, 71), (-141, 70), (-128, 70), (-115, 68), (-95, 69), (-82, 68), (-85, 63), (-94, 60), (-92, 57), (-82, 55), (-80, 51), (-78, 55), (-77, 62), (-70, 61), (-64, 59), (-56, 52), (-66, 50), (-60, 46), (-66, 44), (-70, 42), (-74, 40), (-76, 35), (-81, 31), (-80, 26), (-82, 28), (-85, 30), (-90, 29), (-94, 29.5), (-97, 27), (-97, 21), (-95, 18.5), (-91, 19), (-90, 21), (-87, 21), (-88, 16), (-83, 15), (-83, 10), (-79, 9), (-78, 7), (-83, 8), (-87, 13), (-95, 16), (-105, 20), (-106, 23), (-109, 26), (-113, 31), (-114.5, 31), (-111, 25), (-110, 23), (-113, 27), (-117, 32.5), (-121, 35), (-124, 40), (-124, 48), (-130, 54), (-138, 59), (-150, 60), (-158, 57), (-163, 55), (-158, 59), (-165, 61)]),
        ("#e8e0cc", [(-60, 82), (-30, 83), (-18, 76), (-25, 70), (-42, 60), (-51, 64), (-55, 70), (-68, 77)]), ("#c8d08a", [(-84, 22), (-75, 20), (-74, 21), (-82, 23.5)]), ("#e8e0cc", [(-24, 66), (-14, 66), (-14, 64), (-22, 63.5)]),
        ("#8fae62", [(-78, 8), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-35, -6), (-39, -16), (-48, -26), (-58, -35), (-62, -40), (-66, -46), (-69, -54), (-74, -52), (-73, -40), (-70, -20), (-77, -12), (-81, -5), (-78, 2)]),
        ("#d89a5a", [(-6, 36), (10, 37), (20, 32), (32, 31), (35, 27), (43, 12), (51, 12), (42, -2), (40, -15), (35, -22), (32, -28), (26, -34), (18, -34), (12, -17), (13, -6), (9, 4), (-5, 5), (-13, 9), (-17, 15), (-16, 22), (-10, 30)]),
        ("#d8c890", [(-9, 37), (-9, 43), (-2, 44), (-4, 48), (2, 51), (8, 54), (11, 57), (5, 61), (14, 68), (25, 71), (40, 67), (60, 69), (75, 73), (100, 77), (130, 72), (160, 70), (180, 69), (178, 63), (163, 60), (157, 52), (155, 58), (142, 59), (135, 54), (141, 51), (131, 43), (127, 39), (129, 35), (126, 35), (124, 40), (118, 39), (122, 37), (119, 35), (122, 30), (116, 23), (108, 21), (109, 12), (105, 9), (100, 13), (103, 2), (98, 9), (97, 17), (91, 22), (80, 15), (77, 8), (73, 17), (72, 21), (66, 25), (57, 26), (50, 30), (56, 25), (59, 22), (52, 16), (43, 13), (35, 28), (35, 36), (27, 37), (23, 37), (19, 42), (13, 45), (18, 40), (16, 38), (8, 44), (3, 42), (-1, 37)]),
        ("#d07a5a", [(114, -22), (122, -18), (130, -12), (136, -12), (139, -17), (142, -11), (146, -19), (153, -27), (150, -37), (140, -38), (131, -32), (115, -34)]), ("#c8d08a", [(-5, 50), (1, 52), (-2, 57), (-5, 58), (-4, 54)]), ("#c8d08a", [(131, 33), (140, 36), (142, 43), (145, 44), (141, 39), (140, 35)]),
        ("#8fae62", [(44, -25), (47, -25), (50, -16), (44, -18)]), ("#8fae62", [(95, 5), (106, -6), (103, -3)]), ("#8fae62", [(109, 1), (117, 7), (119, 2), (115, -4), (110, -3)]), ("#8fae62", [(131, -1), (141, -3), (150, -10), (140, -8)]), ("#c8d08a", [(167, -46), (174, -41), (178, -38), (172, -44)]), ("#efeae0", [(-180, -70), (-60, -64), (-40, -76), (0, -70), (100, -66), (180, -72), (180, -90), (-180, -90)])]
    xx, yy = np.meshgrid((np.arange(W) + .5) / W * 360 - 180, 90 - (np.arange(H) + .5) / H * 180); land = np.zeros((H, W), bool)
    for c, p in LAND:
        m = np.zeros((H, W), bool)
        for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]): m ^= ((y0 > yy) != (y1 > yy)) & (xx < (x1 - x0) * (yy - y0) / (y1 - y0 + 1e-9) + x0)
        t.mask(m, 0, 0, c); land |= m
    P = lambda lon, lat: (int((lon + 180) / 360 * W), int((90 - lat) / 180 * H))
    edge = land & ~(np.roll(land, 1, 0) & np.roll(land, -1, 0) & np.roll(land, 1, 1) & np.roll(land, -1, 1)); t.mask(edge, 0, 0, "#6a4a2a")
    for pts in ([(-123, 49), (-95, 49), (-83, 46), (-75, 45), (-68, 47)], [(-117, 32), (-106, 31.5), (-103, 29), (-97, 26)]): [t.line(*P(*a), *P(*b), "#a0482a") for a, b in zip(pts, pts[1:])]     # borders
    for lon in range(-180, 180, 30): t.rect(P(lon, 0)[0], 0, 1, H, "#1f4a50", mix=.35)
    for lat in range(-60, 90, 30): t.rect(0, P(0, lat)[1], W, 1, "#1f4a50", mix=.35)
    t.rect(0, P(0, 0)[1], W, 1, "#c2271f", mix=.7); t.noise(6).noise(6, 3); out(t, "globe")
    t = Tex(16, 16, "#ffd21e", 150).noise(4); t.rect(0, 0, 16, 5, "#fff2a0"); out(t, "gold")
    # ---- furniture
    t = Tex(128, 64, "#7a5230", seed=161).noise(9)
    for y in range(0, 64, 13): t.rect(0, y, 128, 1, "#3e2816"); [t.line(t.r.integers(0, 128), y + 3 + k * 3, t.r.integers(0, 128), y + 3 + k * 3, "#65421f") for k in range(3)]
    t.circle(34, 22, 8, "#4a2f18", 6.4); t.circle(92, 44, 7, "#4a2f18", 5.6); t.scratches(26, ["#b48a5c", "#3a2412", "#c8a070"], 14); t.rect(100, 6, 14, 6, "#2a1a10", mix=.6); out(t, "deskwood")
    t = Tex(64, 64, "#6a4628", seed=162).noise(9); [t.rect(3, y, 58, 18, "#7a5230") for y in (2, 23, 44)]; [t.rect(3, y + 17, 58, 1, "#3a2412") for y in (2, 23, 44)]; [t.rect(27, y + 7, 10, 3, "#c8a04a") for y in (2, 23, 44)]
    t.rect(40, 26, 16, 8, "#ffd21e"); t.text("99", 43, 26, "#17171c"); t.scratches(16, ["#a87a4c", "#33200f"], 10); out(t, "drawers")
    t = Tex(128, 64, "#b08a58", seed=163).noise(6)                                                                                     # pegboard with tools
    for y in range(4, 64, 6): [t.rect(x, y, 1, 1, "#4a3620") for x in range(3, 128, 6)]
    for x, L in ((12, 26), (20, 30), (28, 22), (36, 34)): t.rect(x, 12, 3, L, "#9aa2aa"); t.circle(x + 1.5, 12, 4, "#9aa2aa", 1.8); t.circle(x + 1.5, 12 + L, 3.4, "#9aa2aa", 1.4)
    t.circle(66, 26, 14, "#3a3e46", 11.5); t.circle(66, 26, 10, "#8a9098", 8.6); t.line(92, 14, 104, 44, "#2458b8", 3); t.line(104, 14, 94, 44, "#2458b8", 3); t.rect(112, 12, 4, 30, "#d8a040"); t.rect(108, 10, 12, 6, "#5a5e66"); out(t, "pegboard")
    t = Tex(128, 128, "#a2947c", seed=167).noise(7).noise(6, 5)                                                                        # workshop wall: painted brick, two tone, never repainted
    t.rect(0, 72, 128, 56, "#2c5558"); t.rect(0, 70, 128, 2, "#d8a040"); t.noise(6)
    for k, y in enumerate(range(0, 128, 6)): t.rect(0, y, 128, 1, "#2a2424", mix=.32); [t.rect(x, y, 1, 6, "#2a2424", mix=.28) for x in range(k % 2 * 8, 128, 16)]
    for k in range(26): x, y = t.r.integers(0, 8) * 16, t.r.integers(0, 21) * 6; t.rect(x + y // 6 % 2 * 8 + 1, y + 1, t.r.integers(4, 15), 5, "#7c3a2c", mix=.75)
    for k in range(9): t.rect(t.r.integers(0, 128), 0, 1, t.r.integers(14, 66), "#4a3c30", mix=.35)
    t.rect(0, 118, 128, 10, "#17171c", mix=.4); out(t, "workshop")
    t = Tex(64, 64, "#efe6d0", seed=164).noise(5)                                                                                      # paper: hand-drawn route map
    for k in range(5): t.line(4, 8 + k * 12, 60, 6 + k * 12, "#b8ab90"); t.line(8 + k * 12, 3, 6 + k * 12, 60, "#b8ab90")
    for a, b in zip([(8, 52), (20, 50), (22, 30), (44, 28), (46, 12)], [(20, 50), (22, 30), (44, 28), (46, 12), (56, 10)]): t.line(*a, *b, "#c2271f", 2)
    t.text("X", 53, 6, "#c2271f"); t.text("NO COPS", 5, 40, "#1c2f66"); t.circle(48, 48, 8, "#b89a6a", 6.8); out(t, "routemap")
    t = Tex(64, 64, "#3a2230", seed=165).noise(8)                                                                                      # threadbare rug
    for k, c in enumerate(("#a8442a", "#d8a040", "#2a6a6a", "#a8442a")): t.rect(4 + k * 6, 4 + k * 6, 56 - k * 12, 56 - k * 12, c); t.rect(6 + k * 6, 6 + k * 6, 52 - k * 12, 52 - k * 12, "#3a2230")
    t.noise(14).scratches(20, ["#6a5a50"], 6); out(t, "rug")
    t = Tex(116, 256, "#d9d2bd", seed=91)                                            # height chart. The lines are where the garage camera sees them behind somebody that tall
    at = lambda feet: 256 * (1 - (1.02 + (feet * .3048 - 1.02) * 1.35) / 2.55)
    for k in range(10, 28):
        y = round(at(k / 4)); full = k % 4 == 0; half = k % 2 == 0
        for x0 in ((0,) if full else (0, 90 if half else 100)): t.rect(x0, y, 116 if full else (26 if half else 16), 2 if full else 1, "#2a2430")
        if full: [t.text("%d" % (k // 4), x, y - 17, "#c2271f" if k == 24 else "#2a2430", 2) for x in (6, 100)]
    t.noise(10).scratches(14, ["#b8ae94"], 8); out(t, "heights")
    # ---- the bedroom corner
    t = Tex(64, 64, "#4a3a78", seed=300).noise(7)                                                                                      # duvet cover: little bolts, one bleach stain
    for k in range(8):
        for j in range(4): x, y = j * 16 + k % 2 * 8 + 4, k * 8 + 2; t.line(x + 2, y, x, y + 2, "#ffd21e"); t.line(x, y + 2, x + 2, y + 2, "#ffd21e"); t.line(x + 2, y + 2, x, y + 5, "#ffd21e")
    t.rect(0, 0, 64, 64, "#4a3a78", mix=.35); t.circle(47, 40, 7, "#a08aa8"); t.noise(8); out(t, "duvet")
    t = Tex(64, 64, "#d8cdb4", seed=301).noise(6); [t.rect(x, 0, 2, 64, "#4a6a9a", mix=.7) for x in range(3, 64, 10)]; t.circle(20, 44, 9, "#b89a6a", 7.4); t.scratches(8, ["#c0b498"], 10); out(t, "ticking")
    t = Tex(192, 128, "#4c4a52", seed=302).noise(5)                                                                                    # laptop deck: keys down to the switches, stickers over the cracks
    t.rect(10, 6, 172, 66, "#17171c")
    rows = ("1234567890-=", "QWERTYUIOP[]", "ASDFGHJKL;' ", "ZXCVBNM,./  ")
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = 13 + i * 14, 8 + j * 13
            if (i, j) in ((4, 0), (9, 1), (2, 3), (10, 2)): t.rect(x + 3, y + 3, 6, 5, "#0a0a0e"); t.rect(x + 5, y + 4, 2, 3, "#c8c8d0"); continue
            t.rect(x, y, 12, 11, "#33333c"); t.rect(x, y, 12, 1, "#5a5a66"); t.text(ch, x + 3, y + 2, "#b8b4a8" if (i + j) % 5 else "#5a5850")
    t.rect(13, 60, 26, 10, "#33333c"); t.rect(41, 60, 86, 10, "#3a3a44"); t.rect(41, 60, 86, 1, "#62626e"); t.rect(129, 60, 50, 10, "#33333c"); t.rect(130, 34, 12, 11, "#c8323c")
    t.rect(68, 80, 56, 36, "#3a383f"); t.rect(68, 80, 56, 1, "#1c1c22"); t.rect(68, 106, 56, 1, "#1c1c22"); t.rect(82, 88, 24, 10, "#44424a")                    # trackpad, polished in the middle
    t.rect(8, 82, 50, 18, "#ff3a9a"); t.text("NO BRKS", 12, 88, "#ffe83a"); t.circle(38, 112, 10, "#ffe83a"); t.text("99", 33, 109, "#17171c")
    t.rect(132, 78, 52, 14, "#38e8ff"); t.text("KATATK", 140, 82, "#17171c"); t.rect(144, 97, 30, 22, "#f4ecd8"); t.text("RENT", 148, 100, "#c2271f"); t.text("DUE", 151, 109, "#c2271f")
    t.scratches(26, ["#7a7882", "#2c2a30"], 12); t.circle(118, 116, 5, "#8a7a68", 3.6); out(t, "laptop")
    t = Tex(64, 64, "#c89a64", seed=303).noise(6); t.rect(4, 4, 56, 56, "#d8ac74"); t.circle(32, 30, 20, "#c2271f", 17); t.text("SLICE", 17, 21, "#c2271f"); t.text("OR DIE", 15, 32, "#c2271f"); t.circle(48, 52, 6, "#a8743c"); t.circle(12, 50, 4, "#a8743c"); out(t, "pizzabox")
    t = Tex(64, 64, "#e8b04a", seed=304).noise(12); t.circle(32, 32, 31, "#d89038", 27); [t.circle(x, y, 4.4, "#a82a20") for x, y in ((18, 22), (38, 14), (44, 36), (24, 42), (34, 28), (14, 34))]; t.noise(8); out(t, "pizza")
    t = Tex(64, 96, "#17171c", seed=305).noise(5); t.rect(4, 4, 56, 88, "#c2271f"); t.text("DEAD", 9, 10, "#f4ecd8", 2); t.text("SPOKES", 15, 28, "#f4ecd8"); t.circle(32, 56, 17, "#f4ecd8", 14.5); [t.line(32, 56, 32 + 15 * np.cos(a), 56 + 15 * np.sin(a), "#f4ecd8") for a in np.arange(0, 5.2, .7)]; t.rect(8, 80, 48, 10, "#17171c"); t.text("SOLD OUT", 9, 82, "#ffd21e"); t.scratches(10, ["#e8a08a", "#7a1a14"], 8); out(t, "poster_a")
    t = Tex(64, 96, "#1c5a5c", seed=306).noise(5); t.circle(32, 40, 24, "#ff7a1e"); [t.rect(4, y, 56, 2, "#1c5a5c") for y in (42, 48, 54, 60)]; t.line(8, 76, 24, 56, "#17171c", 3); t.line(24, 56, 42, 70, "#17171c", 3); t.line(42, 70, 56, 52, "#17171c", 3); t.text("CHAIN", 17, 6, "#f4ecd8"); t.text("WITCH", 17, 82, "#f4ecd8"); t.scratches(10, ["#3a8a8c", "#103a3c"], 8); out(t, "poster_b")
    t = Tex(32, 32, "#2a66b8", seed=166).noise(5).shade_v(1.15, .85).scratches(5, ["#7aa8e0", "#1a3a6a"], 5); out(t, "standblue")

def peds():
    """One sheet for every pedestrian: 4 x 8 cells of 32 px. Mostly greys, so models tint them. Cell order is CELLS in build_models.py."""
    T = Tex(128, 256, "#ffffff", seed=170)
    def cell(i, t): x, y = i % 4 * 32, i // 4 * 32; T.a[y:y + 32, x:x + 32] = t.a
    def face(brow="#5a4a44", lip="#b06a5e", old=0, lash=0, glasses=None, stubble=0, visor=0):
        t = Tex(32, 32, "#f4ece6", seed=171 + old + lash * 2).noise(4)                       # u wraps the head, so the face is the middle third
        for x in (12, 18): t.rect(x, 14, 3, 2, "#ffffff"); t.rect(x + 1, 14, 1, 2, "#1a1a20"); t.rect(x - (1 if lash else 0), 13 if lash else 12, 4 if lash else 3, 1, brow if not lash else "#1a1414")
        if lash: [t.rect(x, 11, 3, 1, brow) for x in (12, 18)]
        t.rect(15, 14, 2, 6, "#d8c4ba"); t.rect(14, 23, 5, 1, lip); t.rect(14, 24, 5, 1, lip, mix=.5 if not lash else 1)
        if old: [t.rect(x, y, w, 1, "#c4aca0") for x, y, w in ((11, 17, 4), (18, 17, 4), (12, 9, 8), (13, 7, 6), (11, 21, 2), (20, 21, 2), (12, 26, 7))]
        if stubble: t.rect(10, 21, 13, 7, "#8a7a74", mix=stubble); t.rect(14, 23, 5, 1, lip)
        if glasses: [(t.rect(x - 1, 13, 5, 4, glasses[0]), t.rect(x, 14, 3, 2, glasses[1])) for x in (12, 18)]; t.rect(8, 14, 16, 1, glasses[0], mix=.8)
        if visor: t.rect(8, 11, 17, 6, "#1a1a22"); t.rect(10, 13, 13, 2, "#38e8ff", 0)
        return t
    cell(0, face()); cell(1, face(lash=1, lip="#c03a4a")); cell(2, face("#d8d4cc", "#a8786e", old=1)); cell(3, face("#b8b0a8", "#b84a54", old=1, lash=1))
    cell(4, face("#3a2a22", stubble=.75)); cell(5, face(glasses=("#1a1a1e", "#dfe8f0"))); cell(6, face(lash=1, lip="#8a2a4a", glasses=("#141418", "#2a2a34"))); cell(7, face(stubble=.3, visor=1))
    folds = lambda seed: [t := Tex(32, 32, "#eeeeee", seed=seed).noise(7), [t.rect(t.r.integers(0, 32), t.r.integers(0, 26), 1, t.r.integers(4, 12), "#b8b8b8", mix=.6) for _ in range(9)]][0]
    cell(8, folds(180)); t = folds(181); [t.rect(0, y, 32, 3, "#6a6a72") for y in range(2, 32, 7)]; cell(9, t)
    t = folds(182); [t.rect(0, y, 32, 3, "#7a7a7a", mix=.6) for y in range(1, 32, 8)]; [t.rect(x, 0, 3, 32, "#6a6a6a", mix=.6) for x in range(1, 32, 8)]; [t.rect(x + 5, 0, 1, 32, "#fff4c0") for x in range(0, 32, 8)]; cell(10, t)
    t = folds(183); [(t.circle(x, y, 3, "#fff2b0"), t.circle(x, y, 1.2, "#d85a3a"), t.line(x + 2, y + 2, x + 5, y + 4, "#4a7a4a")) for x, y in ((4, 5), (14, 11), (25, 4), (8, 20), (20, 22), (29, 15), (13, 29), (27, 28))]; cell(11, t)
    t = Tex(32, 32, "#f4f4f0", seed=184).noise(3); t.rect(14, 3, 4, 26, "#a02a2a"); t.rect(13, 0, 6, 4, "#8a2020"); t.line(1, 0, 11, 12, "#cfcfca", 2); t.line(30, 0, 20, 12, "#cfcfca", 2); cell(12, t)
    t = Tex(32, 32, "#e8f01e", seed=185).noise(6); [t.rect(0, y, 32, 4, "#e8ecf0") for y in (12, 23)]; [t.rect(x, 0, 3, 32, "#e8ecf0") for x in (9, 20)]; [t.rect(0, y, 32, 1, "#e8641c") for y in (11, 16, 22, 27)]; t.rect(15, 0, 1, 32, "#50540e"); cell(13, t)
    t = Tex(32, 32, "#e6e6ea", seed=186).noise(12); [t.rect(x, 0, 1, 32, "#b0b0b4") for x in (0, 16)]; t.rect(17, 0, 1, 32, "#fff0c8", mix=.6); cell(14, t)
    t = Tex(32, 32, "#eeeeee", seed=187).noise(8); [t.rect(x, y, 2, 2, "#b4b4b4") for x in range(0, 32, 4) for y in range(x // 4 % 2 * 2, 32, 4)]; cell(15, t)
    t = Tex(32, 32, "#e4e4e8", seed=188).noise(6); t.rect(15, 0, 2, 32, "#6a6a72"); [t.rect(15, y, 2, 1, "#ffffff") for y in range(0, 32, 2)]; t.line(3, 6, 13, 14, "#8a8a92"); t.line(28, 6, 18, 14, "#8a8a92"); [t.rect(x, 20, 6, 1, "#8a8a92") for x in (5, 21)]; t.scratches(6, ["#ffffff", "#a0a0a8"], 5); cell(16, t)
    t = Tex(32, 32, "#f0f0f0", seed=189).noise(5); [(t.rect(0, y, 32, 1, "#8a8a92"), t.rect(0, y + 1, 32, 1, "#ffffff")) for y in range(3, 32, 6)]; t.rect(15, 0, 2, 32, "#5a5a62"); cell(17, t)
    t = folds(190); t.line(10, 0, 16, 8, "#9a9a9a", 1); t.line(22, 0, 16, 8, "#9a9a9a", 1); t.rect(19, 12, 6, 6, "#d0d0d0"); t.rect(19, 12, 6, 1, "#9a9a9a"); cell(18, t)
    t = folds(191); [t.circle(x + y % 2 * 4, y * 5 + 2, 1.6, "#ffffff" if (x // 8 + y) % 3 else "#3a3a44") for y in range(7) for x in range(2, 32, 8)]; cell(19, t)
    t = Tex(32, 32, "#e0e0e0", seed=192); [t.rect(x, 0, 1, 32, ("#a8a8a8", "#ffffff", "#c4c4c4")[x % 3]) for x in range(32)]; cell(20, t.noise(10))
    t = Tex(32, 32, "#d8d8d8", seed=193).noise(20, 2); [t.circle(t.r.integers(0, 32), t.r.integers(0, 32), 2.4, "#ffffff" if k % 2 else "#a0a0a0", 1.3) for k in range(34)]; cell(21, t.noise(8))
    t = Tex(32, 32, "#dcdcdc", seed=194).noise(8); t.rect(0, 0, 32, 3, "#ffffff"); t.rect(0, 28, 32, 4, "#7a7a7a"); [t.rect(11, y, 10, 1, "#ffffff") for y in (8, 12, 16)]; cell(22, t)
    cell(23, Tex(32, 32, "#d8b48a", seed=195).noise(16, 3).noise(8))
    t = folds(196); t.text("2099", 16, 10, "#22222a", 1, center=True); t.rect(6, 19, 20, 1, "#d8403a"); cell(24, t)
    t = Tex(32, 32, "#ececec", seed=197).noise(9); [t.rect(x, 0, 1, 32, "#c4c4c4") for x in range(0, 32, 3)]; t.rect(15, 0, 3, 32, "#9a9a9a"); [t.rect(16, y, 1, 1, "#ffe8a0") for y in range(3, 32, 6)]; cell(25, t)
    t = folds(198); t.rect(7, 16, 18, 10, "#d4d4d4"); t.rect(7, 16, 18, 1, "#9a9a9a"); t.rect(16, 16, 1, 10, "#9a9a9a"); [t.circle(x, y, 1.6, "#a8604a") for x, y in ((9, 6), (21, 11), (13, 28))]; cell(26, t)
    t = Tex(32, 32, "#ffffff", seed=199); [t.circle(16, 14, r, c, r - 2) for r, c in ((20, "#ffd21e"), (18, "#ff7a1e"), (16, "#ff2a8a"), (14, "#7a2ae0"), (12, "#2a8ae0"), (10, "#18c8a0"), (8, "#ffd21e"), (6, "#ff7a1e"), (4, "#ff2a8a"), (2, "#7a2ae0"))]; cell(27, t.noise(16))
    t = folds(200); [t.rect(x, 0, 2, 32, "#ffffff") for x in (6, 9, 22, 25)]; [t.rect(x, 0, 1, 32, "#5a5a62") for x in (5, 8, 11, 21, 24, 27)]; cell(28, t)
    t = Tex(32, 32, "#eeeeee", seed=201).noise(5); [(t.rect(x, 0, 1, 32, "#a4a4a4"), t.rect(x + 1, 0, 1, 32, "#ffffff")) for x in range(0, 32, 4)]; cell(29, t)
    t = Tex(32, 32, "#d8d8d8", seed=202).noise(10); t.rect(0, 0, 32, 10, "#ececec"); t.rect(0, 10, 32, 1, "#7a7a7a"); t.rect(13, 8, 6, 5, "#c8b46a"); cell(30, t)
    cell(31, Tex(32, 32, "#bfeaff", 0, seed=203).noise(6)); out(T, "peds")

for fn in (fonts, rider, bike, ground, facades, signs, props, tucson, sanfran, fits, garage, peds, bags_tex.build, tops_tex.build, bottoms_tex.build, hats_tex.build, shoes_tex.build, people_tex.build, cities_tex.build, cities2_tex.build): fn()
print("textures:", len(os.listdir(os.path.join(ROOT, "textures"))))
