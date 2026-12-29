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


def build():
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
    t = Tex(48, 64, "#8a5a30", seed=407).noise(6); t.rect(4, 8, 40, 52, W).rect(16, 2, 16, 8, "#9a9aa4").text("RUNS", 24, 12, "#c2271f", center=True)      # a clipboard: today's work
    for i in range(6): t.rect(8, 23 + i * 6, 3, 3, K); t.rect(14, 24 + i * 6, t.r.integers(14, 26), 1, "#4a4a5a"); i < 4 and t.line(7, 23 + i * 6, 11, 27 + i * 6, "#c2271f")
    out(t, "manifest")


if __name__ == "__main__": build()
