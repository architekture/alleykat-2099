"""The medals: what is struck, stamped or painted on each medallion, in grays, because scripts/medal.gd says in which metal, and a striped ribbon for every cup."""
import os
import numpy as np
from texlib import Tex, rgb, text_mask

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures")
N = 128
Y, X = np.mgrid[0:N, 0:N]; R = np.hypot(X - 63.5, Y - 63.5); A = np.arctan2(Y - 63.5, X - 63.5)
# across the ribbon: [color, how wide]
RIBBONS = {"flat": [("#c8202c", 5), ("#f4f0e6", 2), ("#1c3a9a", 10), ("#f4f0e6", 2), ("#c8202c", 5)], "rolling": [("#17171c", 3), ("#ffd21e", 5), ("#17171c", 2), ("#ffd21e", 4), ("#17171c", 2), ("#ffd21e", 5), ("#17171c", 3)],
    "hills": [("#0e9a90", 7), ("#f4f0e6", 1), ("#ff6e5a", 8), ("#f4f0e6", 1), ("#0e9a90", 7)], "grime": [("#6a2aa8", 6), ("#a8e02a", 3), ("#6a2aa8", 6), ("#a8e02a", 3), ("#6a2aa8", 6)]}
out = lambda t, name: t.save(os.path.join(OUT, name + ".png"))


def words(h, s, cx, cy, up, sx=1, sy=1):
    """Letters standing `up` out of the metal, stretched sx by sy."""
    m = np.kron(text_mask(s), np.ones((sy, sx))) > 0; y, x = int(cy - m.shape[0] / 2), int(cx - m.shape[1] / 2); h[y:y + m.shape[0], x:x + m.shape[1]] += m * up


def struck(h, seed, base=236):
    """A height map, lit from the top left, as metal in grays."""
    t = Tex(N, N, "#ffffff", seed=seed); s = h + np.roll(h, 1, 0) + np.roll(h, 1, 1) + np.roll(h, 1, (0, 1)); g = (s - np.roll(s, 2, (0, 1))) * 15
    t.a[..., :3] = np.clip(base + g + t.r.normal(0, 4, (N, N)), 40, 255)[..., None]; return t


def build():
    h = np.zeros((N, N))                                                             # flat: a coin, after the train
    for r in (56, 57): h[np.abs(R - r) < 1] += 1
    h[(np.abs(R - 50) < 1.6) & (np.sin(A * 34) > 0)] += 1; words(h, "ONE", 63, 40, 2, 3, 3); words(h, "CENT", 64, 74, 2, 3, 4)
    t = struck(h, 401); t.scratches(26, ("#e8e8e8", "#8a8a8a"), 26); out(t, "shine_medal_flat")
    h = np.zeros((N, N)); h[(R < 56) & (R > 53)] += 2; words(h, "FINAL", 64, 53, 2, 3, 3); words(h, "NOTICE", 64, 79, 2, 3, 3)      # hills: stamped into the middle of a chainring
    t = struck(-h, 402); t.scratches(12, ("#e8e8e8", "#9a9a9a"), 14); out(t, "shine_medal_hills")
    h = np.zeros((N, N)); h[(R < 60) & (R > 55)] += 2                                 # grime: a drain cover, and where somebody wiped it
    h[(R < 53) & (((X // 7 + Y // 7) % 2 == 0) & (X % 7 > 1) & (Y % 7 > 1))] += 2; h[(R < 19)] = 0; h[(R < 19) & (R > 16.5)] += 2
    t = struck(h, 403); wipe = np.hypot((X - 64) / 30, (Y - 63) / 25) + .05 * np.sin(A * 3 + .5) + .025 * np.sin(A * 7 + 1); dirt = np.clip((wipe - .92) * 7, 0, 1)[..., None] * (.60 + .10 * np.sin(X * .21 + 2 * np.sin(Y * .13)))[..., None]
    t.a[..., :3] = t.a[..., :3] * (1 - dirt) + rgb("#3a2e20") * dirt; k = text_mask("46") > 0
    t.a[60:60 + k.shape[0], 64 - k.shape[1] // 2:64 - k.shape[1] // 2 + k.shape[1], :3][k] = 90; out(t, "shine_medal_grime")
    t = struck(np.where(np.sin(A * 48) > 0, 1.0, 0.0) * (R > 46), 404); out(t, "shine_medal_rolling")      # rolling: the milled rim of a fuse
    t = Tex(64, 64, "#efe6cc", seed=405).noise(5); y, x = np.mgrid[0:64, 0:64]; c = np.hypot(x - 33, y - 31)                       # and what is left behind the glass
    t.rect(4, 27, 16, 9, "#a8a8b0").rect(44, 27, 16, 9, "#a8a8b0").line(20, 31, 27, 29, "#7a7a84", 3).line(44, 32, 38, 35, "#7a7a84", 3).text("15 AMP", 32, 45, "#c2271f", center=True)
    soot = np.clip(1.25 - c / (17 + 5 * np.sin(np.arctan2(y - 31, x - 33) * 7) + 3 * np.sin(np.arctan2(y - 31, x - 33) * 3)), 0, 1)[..., None]; t.a[..., :3] = t.a[..., :3] * (1 - soot) + rgb("#1a1412") * soot
    for i in range(3): t.line(14 + i, 4, 4, 14 + i, "#ffffff")
    out(t, "oil_medal_fuse")
    out(Tex(32, 32, "#e0e0e0", seed=406).noise(8).scratches(8, ("#e8e8e8", "#8a8a8a"), 8), "shine_medal_edge")
    for cup, stripes in RIBBONS.items():
        wide = sum(w for _, w in stripes); t = Tex(wide, 32, "#ffffff", seed=410); x = 0
        for c, w in stripes: t.rect(x, 0, w, 32, c); x += w
        t.a[1::2, :, :3] *= .90; t.a[:, 1::2, :3] *= .95; t.noise(3); out(t, "ribbon_" + cup)      # woven


if __name__ == "__main__": build()
