"""What hangs and lies around the garage: spoke cards from old alleycats, xeroxed gig flyers, a bed sheet with a slogan, a tag, and stickers on anything flat."""
import os
import numpy as np
from texlib import Tex, rgb, text_mask

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures")
out = lambda t, name: t.save(os.path.join(OUT, name + ".png"))
K, W = "#17171c", "#f4ecd8"


def wheel(t, x, y, r, c, n=8, a=.2):
    t.circle(x, y, r, c, r - 1.6); [t.line(x, y, x + r * .85 * np.cos(k * 2 * np.pi / n + a), y + r * .85 * np.sin(k * 2 * np.pi / n + a), c) for k in range(n)]


def bolt(t, x, y, s, c): [t.line(x + a * s, y + b * s, x + p * s, y + q * s, c, 2) for a, b, p, q in ((2, -6, -2, 0), (-2, 0, 2, 0), (2, 0, -2, 6))]


def cat(t, x, y, c, eye):
    t.circle(x, y, 8, c); [t.rect(x + s * 5 - 2 + (k if s < 0 else 0) * .5, y - 11 + k, 1 + k, 1, c) for s in (-1, 1) for k in range(6)]
    t.rect(x - 5, y - 2, 3, 2, eye).rect(x + 2, y - 2, 3, 2, eye).rect(x - 1, y + 2, 2, 1, eye)


def cards():
    """Eight of them on a sheet, 32 x 48 each: what you get between your spokes for paying the five dollars."""
    t = Tex(128, 96, K, seed=401)
    for i, (paper, ink, head, foot) in enumerate((("#ff3a9a", W, "SKID", "07"), ("#ffe83a", K, "RAT", "RACE"), (W, "#c2271f", "KATS", "13"), ("#38c8d8", K, "LOST", "42"), ("#1c1c24", "#a8ff48", "DEAD", "END"), ("#e8641c", W, "HALF", "FAST"), ("#6a3ab8", "#ffe83a", "FULL", "MOON"), ("#2a8a5a", W, "LAST", "CALL"))):
        x, y = (i % 4) * 32, (i // 4) * 48; t.rect(x + 1, y + 1, 30, 46, paper).rect(x + 3, y + 3, 26, 42, ink).rect(x + 4, y + 4, 24, 40, paper)
        t.text(head, x + 16, y + 6, ink, center=True).text(foot, x + 16, y + 36, ink, center=True); cx, cy = x + 16, y + 25
        if i in (0, 5): bolt(t, cx, cy, 1.4, ink)
        elif i in (1, 4): cat(t, cx, cy + 1, ink, paper)
        elif i == 6: t.circle(cx, cy, 8, ink).circle(cx - 3, cy - 2, 2, paper).circle(cx + 3, cy + 3, 1.5, paper)
        elif i == 3: [t.line(cx - 8 + 5 * k, cy - 7, cx - 3 + 5 * k, cy + 7, ink) for k in range(3)]; t.line(cx - 8, cy + 3, cx + 8, cy - 4, ink, 2)
        elif i == 7: t.rect(cx - 5, cy - 7, 10, 15, ink).rect(cx - 5, cy - 3, 10, 6, paper).rect(cx - 2, cy - 1, 4, 2, ink)
        else: wheel(t, cx, cy, 8, ink)
    t.noise(8).scratches(14, ["#e8e4d4", "#4a4650"], 5); out(t, "spokecards")


def flyers():
    """Six, 42 x 64: one night only, five bucks, bring your own light. The bands are the ones on the soundtrack."""
    t = Tex(128, 128, W, seed=402)
    for i, (paper, lines, foot) in enumerate((("#f0ece0", ("DEAD", "SPOKES"), "FRI $5"), ("#ff8ac0", ("CHAIN", "WITCH"), "FREE"), ("#d8ff5a", ("U-LOCK", "CLAN"), "SAT 9"), ("#ffb04a", ("PARTS", "BIN"), "$4 ADV"), ("#f0ece0", ("FLAT", "TIRES"), "3 BUX"), ("#8ad8ff", ("TWO $", "TUBES"), "LOFT"))):
        x, y = (i % 3) * 43, (i // 3) * 64; t.rect(x, y, 42, 64, paper); yy, xx = np.mgrid[0:26, 0:42]
        d = np.hypot((xx - 21) / 1.15, yy - 13 + (i % 2) * 3); m = ((xx + yy * (i % 3 + 1)) % 4 < 1 + 2.6 * np.clip(1.2 - d / 15, 0, 1)) & (d < 17)      # a photograph of something, copied nine times
        t.mask(m, x, y + 22, K); [t.text(s, x + 21, y + 3 + 9 * j, K, center=True) for j, s in enumerate(lines)]; t.rect(x, y + 51, 42, 10, K).text(foot, x + 21, y + 53, paper, center=True)
    t.noise(9).scratches(22, ["#ffffff", "#8a8478"], 6); out(t, "flyers")


def brush(t, s, x, y, scale, c, wob, drip=0, alpha=None):
    """Lettering with a wide brush and no ruler."""
    for i, ch in enumerate(s):
        m = text_mask(ch, 1); ox, oy = x + i * 6 * scale, y + t.r.uniform(-wob, wob); lean = t.r.uniform(-.12, .12)
        for j, k in zip(*np.nonzero(m)):
            px, py = ox + (k + (3 - j) * lean) * scale, oy + j * scale; t.circle(px + scale / 2, py + scale / 2, scale * .72 + t.r.uniform(-.2, .3), c, alpha=alpha)
            if drip and j == 6 and t.r.random() < drip: t.rect(px + scale / 2, py + scale, 1, t.r.integers(3, 11), c, alpha)


def cans():
    """Three cheap beers off the bottom shelf, 128 x 64 each: the way round is across, the top of the can is up, and the label is on it twice."""
    G, CREAM, RED, NAVY = "#d8a83a", "#f0e2bc", "#b8201c", "#1c3a86"
    t = Tex(128, 64, "#f4f0e4", seed=411)                                            # the national beer of one gear
    t.rect(0, 0, 128, 7, RED).rect(0, 8, 128, 1, G).rect(0, 57, 128, 7, NAVY).rect(0, 55, 128, 1, G)
    for x in (32, 96):
        t.circle(x, 23, 13, RED); [t.circle(x + 13 * np.cos(k * np.pi / 6), 23 + 13 * np.sin(k * np.pi / 6), 1.7, RED) for k in range(12)]; t.circle(x, 23, 9, "#f4f0e4").circle(x, 23, 7.5, RED).circle(x, 23, 2.4, "#f4f0e4")
        t.text("LONE COG", x, 40, NAVY, center=True).rect(x - 20, 49, 41, 1, G); t.rect(x - 12, 51, 25, 2, RED)
    t.noise(5); out(t, "can_cog")
    t = Tex(128, 64, "#e8e8ec", seed=412)                                            # first prize, some county fair, a long time ago
    t.rect(0, 0, 128, 5, NAVY).rect(0, 59, 128, 5, NAVY)
    for x in (0, 64): [t.line(x + k, 5, x + k - 14, 58, "#c4c8d4") for k in (2, 6)]
    for x in (32, 96):
        t.circle(x, 28, 21, "#ffffff").circle(x, 28, 21, NAVY, 19.6)
        t.circle(x, 17, 5.5, RED).circle(x, 17, 2.2, "#ffffff"); t.rect(x - 24, 24, 49, 11, RED); t.text("PATCH", x, 26, "#ffffff", center=True); t.text("BLUE", x, 37, NAVY, center=True)
        t.rect(x - 14, 46, 29, 10, NAVY).text("TUBE", x, 48, "#ffffff", center=True)
    t.noise(5); out(t, "can_patch")
    t = Tex(128, 64, "#dcb866", seed=413).noise(5)                                   # mountains, a waterfall, somebody's car door
    t.rect(0, 0, 128, 4, "#8a5a1c").rect(0, 60, 128, 4, "#8a5a1c").rect(0, 5, 128, 1, CREAM).rect(0, 58, 128, 1, CREAM)
    for x in (32, 96):
        for k, (px, h, w) in enumerate(((-15, 11, 11), (13, 13, 12), (-1, 17, 13))): [t.rect(x + px - w * j / h, 8 + 17 - h + j, 2 * w * j / h + 1, 1, "#8a5a1c" if j > h * .34 else CREAM) for j in range(h)]
        t.rect(x - 1, 18, 2, 7, CREAM); t.rect(x - 24, 26, 49, 12, CREAM).rect(x - 23, 27, 47, 10, RED).text("DOORS", x, 29, CREAM, center=True); t.text("ORIGINAL", x, 41, "#5a3410", center=True); t.rect(x - 16, 51, 33, 1, RED).rect(x - 10, 54, 21, 1, RED)
    t.noise(4); out(t, "can_doors")


def build():
    cans()
    cards(); flyers()
    t = Tex(192, 64, "#d8d0c0", seed=403).noise(6).noise(7, 6)                       # the sheet
    for x in (0, 48, 96, 144): t.rect(x, 0, 1, 64, "#b8b0a0", mix=.7)
    brush(t, "SHIFTLESS", 6, 7, 3.3, "#c2271f", 1.6, .5); brush(t, "ONE GEAR. NO EXCUSES.", 30, 47, 1.05, K, .8); out(t, "bedsheet")
    t = Tex(128, 48, "#38e8ff", 0, seed=404); brush(t, "SKID OR DIE", 3, 14, 1.85, "#38e8ff", 2.2, .6, alpha=255); t.line(6, 36, 118, 33, "#38e8ff", 2, 255); out(t, "cut_tag")      # sprayed: cut out, see CUTOUT in scripts/psx.gd
    t = Tex(64, 64, "#2a2a32", seed=405)                                             # stickers on stickers
    for i in range(34):
        x, y, w, h = t.r.integers(-6, 58), t.r.integers(-4, 60), t.r.integers(12, 24), t.r.integers(8, 14); c, k = [("#ff3a9a", W), ("#ffe83a", K), (W, "#c2271f"), ("#38c8d8", K), (K, "#a8ff48"), ("#e8641c", W), ("#f4f4f4", "#2458c8")][i % 7]
        t.rect(x, y, w, h, c).rect(x, y + h - 1, w, 1, K, mix=.4); s = ("99", "FIXED", "NO", "OW", "KAT", "GO", "RIDE", "MESS")[i % 8]; t.text(s if len(s) * 6 <= w else s[:max(1, w // 6)], x + w // 2, y + h // 2 - 3, k, center=True)
    t.noise(6).scratches(12, ["#c8c4b8", "#17171c"], 6); out(t, "stickers")
    t = Tex(64, 32, W, seed=406).noise(5); t.rect(0, 0, 64, 2, "#c2271f").rect(0, 30, 64, 2, "#c2271f"); t.text("TIPS", 32, 5, "#c2271f", center=True).text("= SPEED", 32, 17, K, center=True); out(t, "tips")
    t = Tex(128, 128, "#e8a838", seed=408).noise(10); yy, xx = np.mgrid[0:128, 0:128]; d = np.hypot(xx - 64, yy - 64)      # cheese, from above
    for _ in range(46): a, r = t.r.uniform(0, 6.28), 56 * t.r.uniform(0, 1) ** .5; t.circle(64 + r * np.cos(a), 64 + r * np.sin(a), t.r.uniform(3, 9), ("#f6cc62", "#f0b848", "#d8842c", "#f8da84")[t.r.integers(4)])
    for _ in range(16): a, r = t.r.uniform(0, 6.28), 54 * t.r.uniform(.2, 1); t.circle(64 + r * np.cos(a), 64 + r * np.sin(a), t.r.uniform(1, 2.6), "#9a4a1c")      # where it blistered
    m = d + 2.5 * np.sin(np.arctan2(yy - 64, xx - 64) * 11) > 54; t.a[m, :3] = rgb("#b8321c"); t.noise(9); out(t, "pizza")
    t = Tex(64, 64, "#e8dcc0", seed=409).noise(5)                                     # the paper under it
    for x, y, r in ((30, 32, 22), (44, 48, 9), (14, 46, 7), (52, 16, 5)): t.circle(x, y, r, "#cfae74")
    for _ in range(9): t.circle(t.r.uniform(6, 58), t.r.uniform(6, 58), t.r.uniform(.8, 2), "#b8321c")
    t.scratches(8, ["#d8c8a4"], 14).noise(5); out(t, "pizzapaper")
    t = Tex(128, 64, "#f4ecd8", seed=410).noise(4); t.rect(0, 10, 128, 40, "#c2271f").rect(0, 8, 128, 1, "#c2271f").rect(0, 51, 128, 1, "#c2271f")                  # the cup, all the way round
    for x in (32, 96): t.circle(x, 30, 17, "#ffc81e"); bolt(t, x, 30, 1.9, K)
    for x in (0, 64): t.text("HOT", x + 2, 16, W).text("99C", x + 2, 26, W).text("CUP", x + 2, 36, "#ffc81e")
    t.shade_v(1.04, .88).noise(4); out(t, "noodlecup")
    t = Tex(48, 64, "#8a5a30", seed=407).noise(6); t.rect(4, 8, 40, 52, W).rect(16, 2, 16, 8, "#9a9aa4").text("RUNS", 24, 12, "#c2271f", center=True)      # a clipboard: today's work
    for i in range(6): t.rect(8, 23 + i * 6, 3, 3, K); t.rect(14, 24 + i * 6, t.r.integers(14, 26), 1, "#4a4a5a"); i < 4 and t.line(7, 23 + i * 6, 11, 27 + i * 6, "#c2271f")
    out(t, "manifest")


if __name__ == "__main__": build()
