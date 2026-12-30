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
    """The simple ones: 64 x 64, the same paint round every tube."""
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

def dusk():
    """The sky over a velodrome, on a frame that has been to a few: amber at the back, ember red at the front. Under a coat with a little pearl in it, see Psx.COATS."""
    C = np.array([rgb(c) for c in ("#d89a48", "#cc6e34", "#b8482e", "#942c30")]); t = sheet("#b8482e", 531, 3)
    for y in range(128):                                                          # the lower half is the whole bike from back to front, the upper one the stretch of it that the down tube covers
        x = np.arange(256) + 5 * np.sin(y * .2); x = np.clip((x if y >= 64 else 107 + x * .45) / 255 * 3, 0, 2.999); i = x.astype(int); t.a[y, :, :3] = C[i] * (1 - x % 1)[:, None] + C[np.minimum(i + 1, 3)] * (x % 1)[:, None]
    word(t, "YUYAKE", 128, "#f6ecd0"); r = t.r
    for _ in range(70): x, y = r.integers(0, 250), r.integers(0, 126); w, h = r.integers(2, 6), r.integers(2, 5); t.rect(x, y, w, h, "#54261f"); t.rect(x + 1, y + 1, w - 2, h - 2, "#b4aca0")      # chips, down to the steel
    for top in (0, 64): [blot(t, x, top + 32, w, 9, "#f0d0a0", .55) for x, w in ((58, 30), (150, 18), (206, 24))]; [t.rect(x, top, 2, 64, "#6a2c24", mix=.55) for x in (22, 236)]      # rubbed pale where a knee and a lock have been; tape used to be there
    t.scratches(44, ["#e8c090", "#6a2a22", "#b0a89c"], 9).noise(4).noise(3, 3); out(t, "dusk_yuyake")

def blot(t, x, y, w, h, color, k):
    yy, xx = np.mgrid[0:t.h, 0:t.w]; m = (k * np.clip(1 - ((xx - x) / w) ** 2 - ((yy - y) / h) ** 2, 0, 1))[..., None]; t.a[..., :3] = t.a[..., :3] * (1 - m) + rgb(color) * m

def sulk():
    """TANTRUM, the morning after: black with glitter in it, and hardly a word."""
    t = sheet("#1a1a21", 532, 2)
    for top in (0, 64): [t.rect(x, top, 4, 64, "#34343e") for x in (40, 212)]
    word(t, "SULK", 128, "#8c8c9c"); out(t, "flake_sulk")

def perm():
    R, C = "#a84a62", "#f4e6d8"; t = sheet(R, 533, 3)
    for top in (0, 64): [t.rect(x, top, w, 64, c) for x, w, c in ((52, 7, C), (62, 2, C), (192, 2, C), (197, 7, C))]
    word(t, "COIFFURE", 128, C); out(t, "satin_perm")

def bend():
    t = sheet("#6a2ab0", 505, 3); a, b = rgb("#7a28c0"), rgb("#18b8b0"); x = np.linspace(0, 1, 256)[None, :, None]; t.a[..., :3] = a * (1 - x) + b * x; t.noise(4)
    for top in (0, 64): [t.rect(x0, top, 4, 64, "#f4f0ff") for x0 in (40, 212)]
    word(t, "TANTRUM", 128, "#f4f0ff"); out(t, "frame_keirin_bend")

def bold(s, sx=3, sy=6): m = text_mask(s).repeat(sy, 0).repeat(sx, 1); m = np.pad(m, ((0, 0), (0, 1))); return m | np.roll(m, 1, 1)
def flash(t, y, side, slant, *bands):
    """Bands across both sides of a blade(), further along the deeper they go. bands: (color, from, to)."""
    for c, a, b in bands: shard(t, y, side, c, (a, 0), (b, 0), (b + slant if b < t.w else b, side), (a + slant, side))

def wind():
    """256 x 640, laid out for blade() like fudge(). Matt black, bare weave, one orange flash: the national-team look."""
    O, W = "#ff6a14", "#f0f0ee"; t = Tex(256, 640, "#17181c", seed=506).noise(3)
    for k in range(-640, 256, 4): t.line(k, 0, k + 639, 639, "#1e2026")
    flash(t, 64, 64, 22, (W, 212, 216), (O, 219, 256)); sign(t, bold("KOGARASHI"), 50, 64, 64, 1, 1, 0, W)
    flash(t, 576, 64, 14, (O, 0, 96), (W, 101, 106)); shard(t, 576, 64, O, (0, 0), (20, 0), (20, 64), (0, 64))
    flash(t, 192, 64, -10, (O, 206, 236), (W, 240, 244)); flash(t, 448, 64, 14, (O, 176, 206), (W, 210, 214))
    flash(t, 288, 32, 6, (O, 62, 76), (W, 79, 81), (O, 176, 192), (W, 195, 197)); flash(t, 352, 32, 6, (O, 34, 54), (W, 58, 61)); out(t, "frame_lopro_wind")

def lime():
    """White first, frog green at the ends, a blue line wherever they meet."""
    G, B, W = "#7fd01c", "#1c4cb4", "#f6f8f4"; t = Tex(256, 640, W, seed=507)
    flash(t, 64, 64, 22, (B, 211, 216), (G, 219, 256)); sign(t, bold("LIQUIDATO"), 50, 64, 64, 1, 1, 0, B)
    t.rect(0, 512, 256, 128, G); shard(t, 576, 64, W, (176, 0), (256, 0), (256, 64), (150, 64)); shard(t, 576, 64, B, (166, 0), (173, 0), (147, 64), (140, 64))
    flash(t, 192, 64, -12, (B, 196, 202)); shard(t, 192, 64, G, (206, 0), (256, 0), (256, 64), (194, 64)); flash(t, 448, 64, 30, (B, 148, 155), (G, 159, 256))
    flash(t, 288, 32, 6, (B, 180, 183)); shard(t, 288, 32, G, (185, 0), (228, 0), (228, 32), (191, 32))
    shard(t, 352, 32, G, (0, 0), (84, 0), (72, 32), (0, 32)); shard(t, 352, 32, B, (87, 0), (92, 0), (80, 32), (75, 32)); t.noise(3); out(t, "frame_lopro_lime")

FAT = {"F": "######## ######## ###..... ######.. ######.. ###..... ###.....", "U": "###..### ###..### ###..### ###..### ###..### ######## .######.", "D": "######.. ###.###. ###..### ###..### ###..### ###.###. ######..",
    "G": ".####### ######## ###..... ###.#### ###..### ######## .#######", "E": "######## ######## ###..... ######.. ###..... ######## ########"}
def fat_mask(s): return np.array([[c == "#" for c in ".".join(FAT[g].split()[r] for g in s)] for r in range(7)])

def oil(w, h):
    """What a drop of oil does on a puddle."""
    C = np.array([rgb(c) for c in ("#ffb070", "#ff8898", "#c888f0", "#60a8ff", "#50e0c0", "#c8e868", "#ffc858")]); yy, xx = np.mgrid[0:h, 0:w]; k = (xx * .05 + yy * .09 + .9 * np.sin(xx * .045)) % len(C); i = k.astype(int); return C[i] * (1 - k % 1)[..., None] + C[(i + 1) % len(C)] * (k % 1)[..., None]

def sign(t, m, x, y, side, sx, sy, lean=0, color=None):
    """Lettering on both sides of a blade(), the right way up on each. y: the first edge of the tube, side: how deep it is. No color: oil."""
    m = np.pad(m.repeat(sy, 0).repeat(sx, 1), ((0, 0), (0, lean))); h, w = m.shape; m = np.array([np.roll(r, round(lean * (1 - j / h))) for j, r in enumerate(m)]); c = oil(w, h) if color is None else np.broadcast_to(rgb(color), (h, w, 3))
    for q, p, top in ((m, c, y + (side - h) // 2), (m[::-1, ::-1], c[::-1, ::-1], y - side + (side - h) // 2)): at = t.a[top:top + h, x:x + w]; at[q, :3] = p[q]

def shard(t, y, side, color, *pts):
    """A patch with these corners on both sides of a blade(): along the tube, and down from its first edge."""
    yy, xx = np.mgrid[0:side, 0:t.w] + .5; hit = np.zeros(yy.shape, bool)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if y0 != y1: hit ^= ((y0 <= yy) != (y1 <= yy)) & (xx < x0 + (yy - y0) / (y1 - y0) * (x1 - x0))
    t.a[y:y + side][hit, :3] = rgb(color); t.a[y - side:y][hit[::-1], :3] = rgb(color)

def fudge():
    """256 x 640, laid out for blade(), two sides each: down tube, top tube, seat tube with seat stays and post, chain stays, fork, head tube.
    Deep teal over black, lettered in oil. And what road crews wear, clawed by something."""
    t = Tex(256, 640, "#125a72", seed=509); K = "#1c2028"
    for y in range(64): glow = .55 * np.exp(-((y - 13) / 9) ** 2); [t.rect(0, q, 256, 1, "#58b8d0", mix=glow) for m in (64, 192, 576) for q in (m + y, m - 1 - y)]      # light along the shoulder of a tube
    t.rect(0, 0, 38, 128, K); sign(t, fat_mask("FUDGE"), 50, 64, 64, 4, 7, 12); sign(t, text_mask("L8"), 5, 192, 52, 2, 3)
    t.rect(0, 256, 256, 128, K); sign(t, text_mask("+/-3%"), 76, 352, 32, 3, 3, 5)
    x = np.linspace(0, 1, 256)[None, :, None]; t.a[384:512, :, :3] = rgb("#40a2c2") * (1 - x) + rgb("#1c6c88") * x; sign(t, fat_mask("FUDGE"), 74, 448, 64, 2, 4, 6, "#0c3444")
    t.noise(3); out(t, "satin_fudge")

    K = "#121214"; t = Tex(256, 640, "#dcf400", 215, seed=516)                    # alpha: it glows a little, as such colors do
    shard(t, 64, 64, K, (0, 0), (42, 0), (28, 64), (0, 64)); shard(t, 64, 64, K, (47, 0), (52, 0), (38, 64), (33, 64)); sign(t, fat_mask("FUDGE"), 54, 64, 64, 4, 7, 12, K); shard(t, 64, 64, K, (256, 20), (256, 64), (224, 64))
    shard(t, 576, 64, K, (0, 20), (70, 6), (55, 30), (140, 14), (120, 38), (256, 22), (256, 64), (0, 64))
    shard(t, 192, 64, K, (0, 64), (0, 40), (16, 30), (12, 46), (40, 34), (30, 64)); [shard(t, 192, 64, K, (x + 14, 0), (x + 14 + w, 0), (x + w, 64), (x, 64)) for x, w in ((84, 26), (118, 16), (142, 9), (158, 4))]
    shard(t, 288, 32, K, (0, 0), (74, 0), (62, 12), (82, 14), (64, 32), (0, 32)); [shard(t, 288, 32, K, (x + 10, 0), (x + 10 + w, 0), (x + w, 32), (x, 32)) for x, w in ((128, 4), (138, 8), (152, 14), (172, 40))]; t.rect(228, 256, 28, 64, K)
    shard(t, 352, 32, K, (0, 0), (30, 0), (20, 32), (0, 32)); shard(t, 352, 32, K, (35, 0), (40, 0), (30, 32), (25, 32)); sign(t, fat_mask("FUDGE"), 46, 352, 32, 2, 3, 6, K); shard(t, 352, 32, K, (166, 0), (256, 0), (256, 32), (154, 32))
    shard(t, 448, 64, K, (0, 0), (34, 0), (18, 26), (48, 22), (22, 64), (0, 64)); sign(t, fat_mask("FUDGE"), 64, 448, 64, 2, 4, 6, K); shard(t, 448, 64, K, (182, 0), (256, 0), (256, 64), (164, 64), (190, 40), (168, 38)); t.a[(t.a[..., :3] == rgb(K)).all(-1), 3] = 255
    t.noise(3); out(t, "frame_fudge_viz")

def gas():
    """Black glass with the light on inside: argon glows lilac. And the same in mother-of-pearl. Both get a clear coat that shimmers, see Psx.COATS."""
    for name, base, dim, bright, mid, ink, lit in (("oil_gas", "#141026", "#5a34b8", "#c8a4ff", "#8c5cf0", "#e4d0ff", 1), ("pearl_gas", "#ebe9f2", "#cfc8e0", "#a898d0", "#dcd4ec", "#5c4a90", 0)):
        a40, a60, a30 = (40, 60, 30) if lit else (255, 255, 255); t = Tex(256, 128, base, seed=510).noise(3)
        for top in (0, 64):
            for y in (4, 28, 36, 60): t.rect(0, top + y, 256, 1, dim)
            for y in (5, 58): t.rect(0, top + y, 256, 2, bright, a40)
            t.rect(0, top + 31, 256, 2, mid, a60)
        out(t, name)
        half = Tex(192, 224, base, seed=515).noise(3); at = lambda y, z: ((y + .14) / .56 * 192, (.90 - z) / .68 * 224)      # its down tube, laid out like the slab in mono()
        for off, c, glow in ((.386, dim, 255), (.392, bright, a40), (.420, mid, a60)):
            p = [at(.505 + off * np.cos(a), .34 + off * np.sin(a)) for a in np.radians(np.linspace(192, 112, 40))]; [half.line(*a, *b, c, 2, glow) for a, b in zip(p, p[1:])]
        t = Tex(192, 448, base); t.a[:224], t.a[224:] = half.a, half.a[:, ::-1]; t.text("18%", 46, 148, ink, 2, a30).text("18%", 192 - 46 - 34, 224 + 148, ink, 2, a30); out(t, name + "_plate")

def speckle():
    """A jawbreaker, four licks in."""
    t = sheet("#f4efe4", 511, 3); C = ("#ff3a7a", "#18b8d8", "#ffc21c", "#6a3ad0", "#3cc85a", "#ff7a1c", "#2450c8")
    for k in range(1150):
        x, y, r = t.r.integers(0, 256), t.r.integers(0, 128), (.8, 1.4, 1.9, 2.4, 3.0, 3.6)[t.r.integers(6)]; t.circle(x, y, r, C[t.r.integers(7)])
    [t.rect(76, y, 104, 20, "#f4efe4") for y in (6, 38)]; word(t, "JAWBREAK", 128, "#16808a"); out(t, "satin_speckle")

def curl():
    G, C = "#12452f", "#f0e4c4"; t = sheet(G, 512, 4)
    for top in (0, 64): [t.rect(x, top, w, 64, c) for x, w, c in ((58, 2, "#d8b050"), (62, 132, C), (196, 2, "#d8b050"))]
    word(t, "PATATE", 128, "#a02418"); out(t, "frame_keirin_curl")

def milk():
    O, B, C = "#d87a1c", "#5a2c14", "#f0dcb0"; t = sheet(O, 513, 6)                 # the seventies, in three stripes
    for top in (0, 64): [t.rect(x, top, 7, 64, c) for x, c in ((26, B), (35, C), (44, B), (206, B), (215, C), (224, B))]
    word(t, "DAIRY KING", 124, C, 1); t.scratches(34, ["#7a3c1c", "#a8a49c", "#8a4a14"], 6); out(t, "frame_beater_milk")
    t = Tex(48, 32, "#2458b8", 0, seed=514); t.rect(0, 0, 48, 32, "#2458b8", 255)      # a milk crate, mostly holes
    for x in range(4, 44, 8):
        for y in (18, 24): t.rect(x, y, 5, 4, "#000000", 0)
    t.rect(0, 0, 48, 3, "#3a70d0").rect(0, 29, 48, 3, "#1c4694").rect(4, 5, 40, 10, "#f0f0ea").text("MOO CO", 7, 7, "#2458b8"); t.noise(4); out(t, "cover_crate")

def mono():
    """Not a sheet for tubes: the right side of the frame above, the left side below, each 256 x 160 seen from its own side."""
    W, P, K = "#f2f2f0", "#ff2f7a", "#14141a"; half = Tex(256, 160, W, seed=508).noise(3)
    for k, c in enumerate((K, "#ffc81e", P, "#18b8e8")): [half.rect(x, 146 - k * 11 - .30 * x - 16 * np.sin(x / 256 * np.pi), 1, 7, c) for x in range(256)]
    t = Tex(256, 320, W); t.a[:160], t.a[160:] = half.a, half.a[:, ::-1]
    t.text("NEIN", 132, 94, K, 2).text("NEIN", 256 - 132 - 46, 160 + 94, K, 2); out(t, "frame_lopro_mono")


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


def stickers():
    """512 x 192, twice round the wheel, 32 rows to each face of lettered(): right, right brake track, tire, left brake track, left, inside. The right one goes on upside down."""
    def put(t, x, art):                                                           # art: 32 rows of a sticker, transparent where it is not
        h, w = art.a.shape[:2]
        for a, top in ((art.a[::-1, ::-1], (32 - h) // 2), (art.a, 128 + (32 - h) // 2)):
            at = 512 - x - w if top < 100 else x; q = a[..., 3] > 0; t.a[top:top + h, at:at + w][q, :3] = a[q][:, :3]
    def tag(s, paper, ink, scale=2, pad=5):
        m = text_mask(s, scale); a = Tex(m.shape[1] + 2 * pad, 26, paper); a.rect(1, 1, a.w - 2, 1, ink).rect(1, 24, a.w - 2, 1, ink); a.mask(m, pad, 13 - m.shape[0] // 2, ink); [a.rect(x, y, 1, 1, paper, 0) for x in (0, a.w - 1) for y in (0, 25)]; return a
    def bare(s, ink, scale=3): m = text_mask(s, scale); a = Tex(m.shape[1] + 1, m.shape[0], ink, 0); a.mask(m, 0, 0, ink, 255); a.mask(m, 1, 0, ink, 255); return a
    def dot(color, draw): a = Tex(28, 28, color, 0); a.circle(14, 14, 13.5, INK, alpha=255).circle(14, 14, 12, color); draw(a); return a
    def bolt(a): [a.rect(12 - k * .5 + (4 if k < 9 else 9) - 3, 4 + k, 6 if k < 9 else 4, 1, INK) for k in range(20)]; a.rect(9, 12, 10, 2, INK)
    def cherry(a): a.circle(10, 18, 4.5, "#e0202c").circle(18, 17, 4.5, "#e0202c"); a.line(10, 14, 16, 6, "#1c6a2a", 1); a.line(18, 13, 16, 6, "#1c6a2a", 1)
    def sad(a): a.rect(9, 9, 3, 4, INK).rect(16, 9, 3, 4, INK); [a.rect(14 + x, 18 + round(x * x * .10), 1, 2, INK) for x in range(-6, 7)]
    def eight(a): a.circle(14, 14, 7, "#f4f4f0"); a.text("8", 12, 11, INK)
    t = Tex(512, 192, "#86e018", seed=528).noise(3); [t.rect(0, y, 512, 1, "#5aa40c") for y in (1, 30, 129, 158)]
    for x, a in ((14, bare("LIME & PUNISHMENT", INK, 2)), (232, dot("#ffe21c", bolt)), (272, tag("NO BRAKES", "#f6f4ec", "#d0202c")), (398, dot("#f4f4f0", cherry)), (436, tag("SKID", INK, "#ffe21c"))): put(t, x, a)
    out(t, "rim_lime")
    t = Tex(512, 192, "#1484ff", seed=529).noise(3); [t.rect(0, y, 512, 1, "#0a58c0") for y in (1, 30, 129, 158)]
    for x, a in ((12, bare("FATAL ERROR", "#f4f8ff", 3)), (222, dot("#ffd21c", sad)), (264, tag("404 RIDER", "#ff5a1c", INK)), (394, dot(INK, eight)), (430, tag("ESC", "#f4f8ff", "#1030a0"))): put(t, x, a)
    out(t, "rim_blue")


# ---------------------------------------------------------------- cranks and chain
def fine():
    """Carbon, as a cloth, and titanium by how hot it got: silver at the top of the picture, then straw, plum and blue."""
    t = Tex(32, 32, "#26272d", seed=534)
    for y in range(32):
        for x in range(32): t.a[y, x, :3] = rgb("#3a3c45") if ((x // 4) + (y // 4)) % 4 < 2 else rgb("#202127")
    for y in range(0, 32, 4): t.rect(0, y, 32, 1, "#17181d", mix=.5)
    t.noise(4); out(t, "satin_carbon")
    C = np.array([rgb(c) for c in ("#d8d4c8", "#e0b860", "#c87838", "#a04890", "#5a40c8", "#2878e8", "#58c0e8", "#b8c4cc")]); t = Tex(16, 64, "#ffffff", seed=535)
    for y in range(64): k = y / 63 * 6.999; i = int(k); t.a[y, :, :3] = C[i] * (1 - k % 1) + C[i + 1] * (k % 1)
    t.noise(5); out(t, "shine_ti")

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
    def slots(t, c, k):
        for a in np.arange(6) * np.pi / 3:
            for f in np.linspace(0, 1, 40): t.circle(c + np.cos(a + f * .8) * (13 + 12 * f) * k, c + np.sin(a + f * .8) * (13 + 12 * f) * k, 1.3 * k, "#000000", alpha=0)
        t.circle(c, c, 11 * k, "#d8401c", 9.5 * k)
    out(ring("disc_saw", "#b4bac2", "#c8ced6", 128, 8, slots), "ring_disc_saw")

def tires():
    """One stretch in six of the way round. The lettering is painted backward: that is how it goes on."""
    t = Tex(16, 8, "#d8d8d8", seed=540).noise(10); out(t, "sidewall")
    t = Tex(128, 9, "#202022", seed=541).noise(4); m = text_mask("SKID ROW"); t.mask(m[:, ::-1], 12, 1, "#f0ece0"); m = text_mask("28C"); t.mask(m[:, ::-1], 92, 1, "#ffc81e"); out(t, "sidewall_letters")
    t = Tex(128, 9, "#232326", seed=543).noise(3); t.mask(text_mask("SOFT AS SIN")[:, ::-1], 30, 1, "#8a8a94"); out(t, "sidewall_soft")
    t = Tex(128, 32, "#ffffff", seed=542); yy, xx = np.mgrid[0:32, 0:128]; k = xx / 128 + .09 * np.sin(yy / 32 * 2 * np.pi) + .03 * np.sin(yy * .8 + xx * 2 * np.pi * 3 / 128)
    C = np.array([rgb(c) for c in ("#ff3a9a", "#ff9a1c", "#ffe63a", "#38e08c", "#38c8ff", "#9a4cf0")]); t.a[..., :3] = C[(np.floor(k * 12) % 6).astype(int)]; t.noise(8); out(t, "tread_dye")

def grips():
    """Bar tape, 8 cm of it from left to right, once round the bar from top to bottom. Every turn laps over the one before, on a slant."""
    y, x = np.mgrid[0:64, 0:64]; lap = (x + y / 2) % 16                              # half a tile further along after one time round: 4 turns, and it still meets itself
    def seams(t, x, y, period, dark, light):
        k = (x + y * period / t.h) % period; t.a[k < 1.5, :3] *= dark; t.a[(k >= 1.5) & (k < 3.5), :3] = np.minimum(t.a[(k >= 1.5) & (k < 3.5), :3] * light, 255); return t
    t = Tex(64, 64, "#dedede", seed=550).noise(7, 2); out(seams(t, x, y, 16, .52, 1.14), "grip")
    Y, X = np.mgrid[0:128, 0:128]; u, v = X / 128 * 2 * np.pi, Y / 128 * 2 * np.pi     # the lights of the menu, poured into each other
    k = (.5 + .30 * np.sin(u + 1.3 * np.sin(v) + .7 * np.sin(2 * u + v)) + .22 * np.sin(2 * v - u + 1.1 * np.sin(u + v))) * 6.5
    C = np.array([rgb(c) for c in ("#3a1a80", "#ff3a9a", "#ff8a5a", "#ffe83a", "#38e8ff", "#7a3ae0", "#ff3a9a")]); i = np.clip(k, 0, 5.999); j = i.astype(int); f = np.clip(((i % 1) - .5) * 4 + .5, 0, 1)[..., None]
    t = Tex(128, 128, "#ffffff", seed=551); t.a[..., :3] = C[j] * (1 - f) + C[j + 1] * f; t.noise(4); out(seams(t, X, Y, 32, .80, 1.05), "swirl")
    t = Tex(64, 64, "#262a5c", seed=552).noise(6, 2); b = .5 + .5 * np.sin(2 * np.pi * (x + 2 * y) / 64 + 1.2 * np.sin(2 * np.pi * y / 64)); t.a[..., :3] = t.a[..., :3] * (1 - b[..., None] * .5) + rgb("#5a2c78") * b[..., None] * .5; out(seams(t, x, y, 16, .60, 1.25), "petrol")
    t = Tex(64, 64, "#b08a3c", seed=553).noise(5, 2); K = "#17130e"                  # fans, one over the other, the way they did hotel lobbies in 1925
    for cy in range(-16, 81, 16):
        for cx in range(-16 + (cy // 16 % 2) * 16, 97, 32): t.circle(cx, cy, 16.5, "#b08a3c"); [t.circle(cx, cy, r, K, r - w) for r, w in ((16.5, 3), (10, 3), (4, 4))]
    t.noise(4); out(t, "brass")
    t = Tex(48, 32, "#c2271f", seed=554).noise(6); t.rect(24, 0, 24, 32, "#34343c"); [t.line(q, 0, q - 8, 31, "#17171c", 2) for q in (10, 22, 34, 46)]; t.rect(23, 0, 2, 32, "#0d0518"); out(t, "icon_stock")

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
    for key, main, accent in (("beater", "#6f8f86", "#8a4520"), ("beater_primer", "#8c9094", "#8a3a2c"), ("keirin_dusk", "#c86a38", "#942c30"), ("lopro", "#3c404c", "#28e0d0")): bike(key, plain, main, accent)
    bike("keirin_lugs", plain, "#1c4fa0", "#1c4fa0", "#e8eef4"); bike("beater_mixte", [(B, H), ((.35, .82), A), (S, B), (S, A), (B, A), (H, F)], "#8fc8ae", "#f4ecd4")
    bike("beater_klunk", [((-.18, .62), (.38, .72)), (B, (.2, .5)), ((.2, .5), H), (S, (.05, .86)), ((.05, .86), H), (S, B), ((-.18, .62), A), (B, A), (H, F)], "#c22a20", "#f2e6c8")
    bike("keirin_bend", [(B, H), (S, H), (B, (-.07, .55)), ((-.07, .55), S), (S, A), (B, A), (H, F)], "#7a28c0", "#18b8b0"); bike("keirin_bend_black", [(B, H), (S, H), (B, (-.07, .55)), ((-.07, .55), S), (S, A), (B, A), (H, F)], "#5a5a68", "#8a8a98")
    slab = [(B, H), ((-.03, .33), (.34, .72)), (S, H), ((S[0], S[1] - .02), (H[0], H[1] - .02)), (B, (-.12, .55)), ((-.12, .55), (-.19, .74)), (S, A), ((-.20, .74), (-.44, .34)), (B, A), ((-.08, .27), A), (H, F), ((.33, .72), (.45, .34))]; bike("lopro_wind", slab, "#4a4c56", "#ff6a14"); bike("lopro_lime", slab, "#f6f8f4", "#7fd01c")
    bike("lopro_fudge", [(B, H), (S, H), (S, B), ((-.16, .62), A), (B, A), (H, F)], "#2484a4", "#ffc0a8"); bike("lopro_fudge_viz", [(B, H), (S, H), (S, B), ((-.16, .62), A), (B, A), (H, F)], "#dcf400", "#6a6a74")
    curved = [(B, (.10, .42)), ((.10, .42), H), ((-.03, .33), (.30, .72)), (S, H), (S, B), ((-.16, .54), A), (B, A), (H, F)]; bike("lopro_gas", curved, "#7a50d8", "#58e0c0"); bike("lopro_gas_pearl", curved, "#f4f0fa", "#f0b8dc")
    bike("keirin_speckle", plain, "#f4efe4", "#ff3a7a", "#18b8b0"); bike("keirin_curl", plain[:3] + [(S, (-.27, .62)), ((-.27, .62), (-.38, .52)), ((-.38, .52), A), (B, A), (H, F)], "#1c6a48", "#f0e4c4", "#d8b050"); bike("keirin_curl_perm", plain[:3] + [(S, (-.27, .62)), ((-.27, .62), (-.38, .52)), ((-.38, .52), A), (B, A), (H, F)], "#c05a74", "#f4e6d8", "#e8eef4"); bike("beater_milk", plain + [((-.68, .74), (-.42, .74)), ((-.68, .80), (-.42, .80)), ((-.68, .86), (-.42, .86))], "#d87a1c", "#f0dcb0")
    bike("lopro_mono", [(B, H), ((-.05, .36), H), (S, (-.06, .5)), (B, (-.06, .5)), (B, A), (H, F)], "#f2f2f0", "#ff2f7a")
    for key, c in (("alloy_spider", "#8a2ce0"), ("alloy_gold", "#f0b830"), ("alloy_blue", "#2c68f8"), ("alloy_red", "#e82430"), ("alloy_green", "#18b044")):      # every other crank shows the picture of its ring
        t = Tex(64, 64, "#ffffff", 0); t.circle(32, 32, 31, c, 21, 255); [t.line(32, 32, 32 + np.cos(a) * 26, 32 + np.sin(a) * 26, "#dfe4ea", 4, 255) for a in np.arange(5) * 2 * np.pi / 5 - np.pi / 2]; out(t, "ring_" + key)
    t = Tex(64, 64, "#ffffff", 0); t.circle(32, 32, 31, "#2a2c34", alpha=255).circle(32, 32, 26, "#f0b830", 23.5).circle(32, 32, 23.5, "#3a3d48").circle(32, 32, 5, "#f0b830"); [t.line(32 + d, 10, 32 + d - 14, 54, "#4c505e", 1) for d in range(-8, 24, 5)]; out(t, "ring_disc_carbon")
    t = Tex(64, 64, "#ffffff", 0); t.circle(32, 32, 31, "#3a3d48", 26, 255).circle(32, 32, 27, "#e4eaf2", 21, 255).circle(32, 32, 7, "#e4eaf2", alpha=255); [t.line(32, 32, 32 + np.cos(a + w) * 24, 32 + np.sin(a + w) * 24, "#e4eaf2", 3, 255) for a in np.arange(4) * np.pi / 2 + np.pi / 4 for w in (-.28, .28)]; out(t, "ring_disc_mill")
    t = Tex(64, 64, "#ffffff", 0); [t.circle(32, 32, r1, c, r0, 255) for r1, r0, c in ((31, 27, "#58c0e8"), (27, 23, "#2878e8"), (23, 20, "#5a40c8"), (12, 7, "#c87838"), (7, 0, "#e0b860"))]; [t.line(32 + np.cos(a) * 11, 32 + np.sin(a) * 11, 32 + np.cos(a + .5) * 21, 32 + np.sin(a + .5) * 21, "#a04890", 3, 255) for a in np.arange(7) * 2 * np.pi / 7]; out(t, "ring_disc_ti")
    M, D = "#9aa2aa", "#4a4e58"
    for key, a, b, wide, spoke in (("box", M, M, 1.6, M), ("box_polish", "#eef2f6", "#eef2f6", 1.6, D), ("box_snow", "#f0f0ee", "#f0f0ee", 1.6, "#d8283c"), ("box_polo", M, M, 1.6, M), ("deep", "#c43a8a", "#c43a8a", 4, D), ("deep_gold", "#f0b830", "#f0b830", 4, M), ("deep_odd", "#b0122e", "#e0a010", 4, M), ("deep_pair", "#3a3c46", "#3a3c46", 5, M), ("deep_white", "#f4f3ee", "#f4f3ee", 4, D), ("deep_lime", "#86e018", "#86e018", 4, D), ("deep_blue", "#1484ff", "#1484ff", 4, M),
                                   ("tri", "#d8dce2", "#d8dce2", 2.5, ""), ("tri_night", "#3a3e4c", "#3a3e4c", 2.5, ""), ("tri_five", "#f0b41c", "#f0b41c", 2.5, ""), ("tri_disc", "#d8dce2", "#d8dce2", 2.5, "")):
        t = Tex(48, 32, "#0d0518")
        for cx, c in ((12, a), (36, b)):                                         # the back one, the front one
            t.circle(cx, 16, 11.5, "#5a5a66", 10)
            for w in np.arange(5 if key == "tri_five" else 3 if spoke == "" else 8) * 2 * np.pi / (5 if key == "tri_five" else 3 if spoke == "" else 8): t.line(cx - 1, 15, cx - 1 + np.cos(w) * 9, 15 + np.sin(w) * 9, spoke or c, 1 if spoke else 3)
            t.circle(cx, 16, 10, c, 10 - wide)
        if key == "box_polo": t.circle(36, 16, 9, "#f2d41c").rect(30, 14, 12, 3, "#c41c1c")
        if key in ("deep_lime", "deep_blue"): [t.rect(cx + np.cos(w) * 8 - 1, 16 + np.sin(w) * 8 - 1, 3, 3, c) for cx in (12, 36) for w, c in ((.6, INK), (2.2, "#f4f4f0"), (3.9, "#ff5a1c" if key == "deep_blue" else "#d0202c"), (5.3, "#ffe21c"))]
        if key == "deep_pair": [t.circle(cx, 16, 10, "#e8ecf0", 9) for cx in (12, 36)]
        if key == "tri_disc": [t.circle(12, 16, r, c) for r, c in ((10, INK), (8, "#f4f2ee"), (6, INK), (4, "#f4f2ee"), (2, "#ff2f8a"))]
        out(t, "icon_" + key)


    C, R, K2, G2, S2 = [(9, 15), (24, 18), (39, 15)], "#e0402c", "#5c5c6a", "#f0b830", "#3a3a44"
    horn, hook = [(8, 8), (12, 17), (24, 19), (36, 17), (40, 8)], [(16, 27), (9, 25), (9, 14), (24, 11), (39, 14), (39, 25), (32, 27)]
    for key, pts, tube, grip in (("chop", C, "#c4ccd8", R), ("chop_rise", [(7, 11), (15, 12), (19, 18), (29, 18), (33, 12), (41, 11)], "#dce4ee", "#c88848"), ("chop_black", C, K2, S2), ("chop_gold", C, G2, S2), ("bull", horn, "#c4ccd8", R), ("bull_black", horn, K2, S2), ("bull_gold", horn, G2, S2),
                                 ("drop", hook, "#c4ccd8", R), ("drop_black", hook, K2, S2), ("drop_gold", hook, G2, S2), ("drop_aero", hook, "#70748a", S2)):      # seen from the front
        t = Tex(48, 32, "#0d0518"); [t.line(*a, *b, tube, 5 if key == "drop_aero" and a[1] < 15 and b[1] < 15 else 3) for a, b in zip(pts, pts[1:])]; [t.line(*a, *b, grip, 4) for a, b in (pts[:2], pts[-2:])] if len(pts) != 3 else [t.line(x, 15, x + 7, 16 if x < 20 else 15, grip, 4) for x in (8, 33)]
        t.rect(22, pts[len(pts) // 2][1] - 2, 5, 8, "#8a929a" if tube == "#c4ccd8" else tube); out(t, "icon_" + key)
    Bk, T = "#3a3a42", "#c89858"
    for key, back, front in (("slick", (Bk, Bk), 0), ("slick_white", (Bk, "#e8e4d8"), 0), ("slick_letters", (Bk, "#a8a49c"), 0), ("gum", ("#a87840", "#a87840"), 0), ("gum_skin", (Bk, T), 0), ("gum_red", ("#b8282c", T), 0), ("gum_blue", ("#2c5cc0", T), 0),
                             ("pink", ("#e83aa8", "#e83aa8"), 0), ("pink_logo", ("#38e8ff", "#38e8ff"), ("#ff3a9a", "#ff3a9a")), ("pink_lime", ("#c8f020", "#c8f020"), 0), ("pink_black", (Bk, "#5a5a66"), 0), ("pink_white", ("#e8e6de", "#e8e6de"), 0), ("pink_dye", ("#ff9a1c", "#38c8ff"), ("#ff3a9a", "#ffe63a"))):
        t = Tex(48, 32, "#0d0518")
        for cx, (tread, wall) in ((12, back), (36, front or back)): t.circle(cx, 16, 12, tread, 9.5).circle(cx, 16, 9.5, wall, 7).circle(cx, 16, 7, "#7a828a", 6)
        out(t, "icon_" + key)


def build():
    for fn in (small, mixte, klunk, lugs, dusk, bend, sulk, wind, lime, fudge, gas, speckle, curl, perm, milk, mono, cards, covers, stickers, fine, rings, tires, grips, icons): fn()
    spokes("spokes", [(16, "#d4dae0", 0)], 128, width=2); spokes("spokes_dark", [(10, "#4a4e58", 0)], 128, width=2)
    spokes("spokes_snow", [(9, "#d8283c", 0)], 128, "#d8283c", .30, .45); spokes("spokes_pair", [(8, "#d4dae0", 0), (8, "#d4dae0", .17)], 128, twist=.0)
    links("chain", 8, "#b0b0b0", "#606060"); links("shine_chain", 3, "#e0e0e0", "#909090"); [out(Tex(16, 16, "#ffffff", seed=531).noise(5), name) for name in ("shine", "satin")]
