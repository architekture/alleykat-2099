"""The medals: what is struck, cast or painted on each medallion, in grays, because scripts/medal.gd says in which metal, and a striped ribbon for every cup."""
import os
import numpy as np
from texlib import Tex, rgb, text_mask

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures")
# across the ribbon: [color, how wide]
RIBBONS = {"flat": [("#f01c34", 5), ("#ffffff", 2), ("#1450ff", 6), ("#ffffff", 1), ("#ffd400", 4), ("#ffffff", 1), ("#1450ff", 6), ("#ffffff", 2), ("#f01c34", 5)],
    "rolling": [("#ffe000", 6), ("#1a1420", 3), ("#ff7a00", 5), ("#ff2a7a", 4), ("#ff7a00", 5), ("#1a1420", 3), ("#ffe000", 6)],
    "hills": [("#00c8b4", 7), ("#ffffff", 1), ("#ffe04a", 3), ("#ff5a48", 10), ("#ffe04a", 3), ("#ffffff", 1), ("#00c8b4", 7)],
    "grime": [("#8a2cf0", 6), ("#b4ff14", 4), ("#ff3cb4", 3), ("#8a2cf0", 6), ("#ff3cb4", 3), ("#b4ff14", 4), ("#8a2cf0", 6)]}
out = lambda t, name: t.save(os.path.join(OUT, name + ".png"))


def grid(n):
    """x, y, how far from the middle, and which way."""
    y, x = np.mgrid[0:n, 0:n]; c = (n - 1) / 2; return x, y, np.hypot(x - c, y - c), np.arctan2(y - c, x - c)


def words(h, s, cx, cy, up, sx=1, sy=1):
    """Letters standing `up` out of the metal, stretched sx by sy."""
    m = np.kron(text_mask(s), np.ones((sy, sx))) > 0; y, x = int(cy - m.shape[0] / 2), int(cx - m.shape[1] / 2); h[y:y + m.shape[0], x:x + m.shape[1]] += m * up


def around(h, s, r, up, k=3, foot=False):
    """The same along a circle: over the top, or, with `foot`, along the bottom so it still reads left to right."""
    n = len(h); x, y, R, A = grid(n); m = np.pad(np.kron(text_mask(s), np.ones((k, k))), 2); m = (m + np.roll(m, 1, 0) + np.roll(m, 1, 1) + np.roll(m, 1, (0, 1))) / 4      # a pattern maker rounds the corners off
    along = (np.angle(np.exp(1j * (A + np.pi / 2))) if not foot else -np.angle(np.exp(1j * (A - np.pi / 2)))) * r + m.shape[1] / 2; high = (r - R if not foot else R - r) + m.shape[0] / 2
    i, j = high.astype(int), along.astype(int); ok = (high >= 0) & (along >= 0) & (i < m.shape[0]) & (j < m.shape[1]); h[ok] += m[i[ok], j[ok]] * up


def struck(h, seed, base=236, deep=15):
    """A height map, lit from the top left, as metal in grays."""
    n = len(h); t = Tex(n, n, "#ffffff", seed=seed); s = h + np.roll(h, 1, 0) + np.roll(h, 1, 1) + np.roll(h, 1, (0, 1)); g = (s - np.roll(s, 2, (0, 1))) * deep
    t.a[..., :3] = np.clip(base + g + t.r.normal(0, 4, (n, n)), 40, 255)[..., None]; return t


def build():
    n = 128; X, Y, R, A = grid(n)                                                    # flat: the side of the pig, and how they got in
    t = Tex(n, n, "#e8e8e8", seed=401).noise(5); soft = np.hypot(X - 44, Y - 62)
    a = np.arctan2(Y - 66, X - 40); d = np.hypot(X - 40, Y - 66); jag = 13 + 4.5 * np.sin(a * 5 + .6) + 2.5 * np.sin(a * 11 + 2); hole = d < jag
    for pts in (((28, 58), (20, 50), (23, 42), (15, 35)), ((44, 52), (50, 43), (46, 36), (55, 27)), ((53, 72), (62, 78), (60, 86), (70, 93)), ((34, 79), (30, 88), (35, 97)), ((50, 43), (60, 40)), ((23, 42), (32, 38))):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): t.line(x0 + 1, y0 + 1, x1 + 1, y1 + 1, "#ffffff", 1); t.line(x0, y0, x1, y1, "#33282c", 2)
    t.a[(d < jag + 2.5) & (Y > 60), :3] = 255; t.a[(d < jag + 2) & (Y <= 60), :3] = 130; t.a[hole, :3] = rgb("#191218"); t.a[hole & (d > jag - 3) & (Y < 62), :3] = rgb("#4a3a3c")
    out(t, "shine_medal_flat")
    h = np.zeros((n, n)); h[(R < 56) & (R > 53)] += 2; words(h, "FINAL", 64, 53, 2, 3, 3); words(h, "NOTICE", 64, 79, 2, 3, 3)      # hills: stamped into the middle of a chainring
    t = struck(-h, 402); t.scratches(12, ("#e8e8e8", "#9a9a9a"), 14); out(t, "shine_medal_hills")
    n = 256; X, Y, R, A = grid(n); h = np.zeros((n, n))                              # grime: a sewer cover from when they were cast by somebody with a mustache
    h[(R < 126) & (R > 118)] += 3; h[(R < 84) & (R > 78)] += 3; around(h, "GRIME TRIALS", 101, 3); around(h, "SEWER", 101, 3, foot=True)
    for s in (-1, 1):                                                                # a star between the words
        x, y = 127.5 + s * 98, 146; a = np.arctan2(Y - y, X - x); h[np.hypot(X - x, Y - y) < 6.5 + 4 * np.cos(a * 5 + np.pi / 2)] += 3
    q = [(np.cos(k * np.pi / 3) * (X - 127.5) + np.sin(k * np.pi / 3) * (Y - 127.5)) for k in range(3)]; tri = np.minimum.reduce([np.abs((v + 6) % 13 - 6) for v in q])
    h[(R < 75) & (R > 33) & (tri > 1.6)] += 2.4; h[(R < 33) & (R > 27)] += 3; h[(R < 9)] += 3
    t = struck(h, 403, 226, 9); low = np.clip(1 - h / 2.2, 0, 1)[..., None] * (.62 + .12 * np.sin(X * .10 + 2 * np.sin(Y * .07)))[..., None]; low[R > 127] = 0      # what a hundred years of street leave in the low places
    t.a[..., :3] = t.a[..., :3] * (1 - low) + rgb("#33261c") * low; out(t, "shine_medal_grime")
    n = 128; X, Y, _, _ = grid(n); t = Tex(n, n, "#d8c8a0", seed=405); up = (Y / n)[..., None]      # rolling: smoked glass, darkest where it went
    soot = np.clip(1.15 - np.hypot((X - 66) / 46, (Y - 84) / 44) + .10 * np.sin(np.arctan2(Y - 84, X - 66) * 5) + .06 * np.sin(X * .15 + Y * .1), 0, 1)[..., None]; t.a[..., :3] = t.a[..., :3] * (1 - soot * .92) + rgb("#1c1420") * soot * .92
    for x0, x1 in ((57, 44), (71, 84)): t.line(x0, 22, x0, 40, "#8c8890", 2); t.line(x0, 40, x1, 66, "#b8b4bc", 2)                      # what held the wire
    t.rect(54, 8, 22, 16, "#a8a090"); wire = [(44, 66), (48, 58), (51, 68), (55, 58), (57, 66)]; rest = [(84, 66), (80, 58), (77, 68), (74, 61)]
    for p in (wire, rest): [t.line(*a, *b, "#ffb02a", 2) for a, b in zip(p, p[1:])]
    t.rect(56, 65, 4, 4, "#fff0b0"); t.rect(72, 60, 4, 4, "#fff0b0"); t.line(55, 74, 52, 84, "#ffb02a", 2); t.noise(3)                  # and the bit that fell off
    out(t, "oil_medal_bulb")
    out(Tex(32, 32, "#e0e0e0", seed=406).noise(8).scratches(8, ("#e8e8e8", "#8a8a8a"), 8), "shine_medal_edge")
    for cup, stripes in RIBBONS.items():
        wide = sum(w for _, w in stripes); t = Tex(wide, 32, "#ffffff", seed=410); x = 0
        for c, w in stripes: t.rect(x, 0, w, 32, c); x += w
        t.a[1::2, :, :3] *= .93; t.a[:, 1::2, :3] *= .97; t.noise(3); out(t, "satin_ribbon_" + cup)      # woven


if __name__ == "__main__": build()
