"""The messenger house in the ending: walls, floors, what hangs on them, and the furniture. Imported by make_textures.py; models in house_models.py.
Alpha below 255 glows, as everywhere: the windows, the oven clock, the amplifier."""
import os
import numpy as np
from texlib import Tex, rgb
from den_tex import brush

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures")
out = lambda t, name: t.save(os.path.join(OUT, name + ".png"))
K, W, RED, YEL = "#17171c", "#f4ecd8", "#c2271f", "#ffd21e"


def stain(t, x, y, r, c, k=.35):
    yy, xx = np.mgrid[0:t.h, 0:t.w]; d = np.hypot(xx - x, (yy - y) * .8) + 2.5 * np.sin(np.arctan2(yy - y, xx - x) * 5 + x); m = np.where(d < r, k * .55, 0) + np.where(abs(d - r) < 1.3, k, 0)
    t.a[..., :3] = t.a[..., :3] * (1 - m[..., None]) + rgb(c) * m[..., None]


def surfaces():
    t = Tex(64, 64, "#d8a24a", seed=501).noise(5)                                     # wallpaper older than anybody at the party: chainrings, if you look
    for k in range(4):
        x, y = 16 + 32 * (k % 2), 8 + 16 * k; [t.circle(x + o, y, 6.4, "#b87a30", 4.8).circle(x + o, y, 1.8, "#b87a30") for o in (-64, 0, 64)]
        for a in range(5): t.line(x, y, x + 5 * np.cos(a * 1.2566), y + 5 * np.sin(a * 1.2566), "#b87a30")
    [t.rect(x, 0, 1, 64, "#e8b860", mix=.6) for x in (0, 32)]; t.noise(6); out(t, "house_paper")
    t = Tex(64, 64, "#2a5a52", seed=503).noise(6)                                     # painted boards up to the rail, scuffed by twenty handlebars
    for x in range(0, 64, 16): t.rect(x, 6, 1, 52, "#16342e"); t.rect(x + 1, 6, 1, 52, "#4a8074", mix=.7)
    t.rect(0, 0, 64, 5, "#3c7268").rect(0, 5, 64, 1, "#16342e").rect(0, 56, 64, 8, "#234a44").rect(0, 56, 64, 1, "#4a8074"); t.scratches(16, ["#7aa89c", "#17171c", "#b8a888"], 9); out(t, "house_wain")
    t = Tex(128, 128, "#9a6236", seed=504).noise(6)                                   # floorboards
    for j in range(8):
        t.rect(0, j * 16, 128, 16, ("#9a6236", "#8a5228", "#a86e40", "#925a30")[(j * 3 + 1) % 4], mix=.8); t.rect(0, j * 16, 128, 1, "#4a2814"); x = (j * 47) % 128; t.rect(x, j * 16, 1, 16, "#4a2814"); [t.rect(x + s, j * 16 + y, 1, 1, "#2a1408") for s in (-3, 3) for y in (4, 11)]
        for _ in range(7): x, y = t.r.integers(0, 110), j * 16 + t.r.integers(2, 15); t.rect(x, y, t.r.integers(8, 30), 1, "#6e4020", mix=.5)
    stain(t, 92, 40, 9, "#5a2c14"); stain(t, 30, 100, 6, "#5a2c14"); t.noise(8).scratches(12, ["#c08a58", "#3a2010"], 9); out(t, "house_floor")
    t = Tex(64, 64, "#d8d0b8", seed=505)                                              # kitchen floor
    [t.rect(x * 16, y * 16, 16, 16, "#d8d0b8" if (x + y) % 2 else "#8a3a30") for x in range(4) for y in range(4)]; stain(t, 40, 22, 8, "#6a4a30"); t.noise(9).scratches(9, ["#4a3028"], 7); out(t, "house_lino")
    t = Tex(64, 64, "#b8d0c0", seed=506).noise(5)                                     # kitchen wall
    for y in range(0, 64, 16): t.rect(0, y, 64, 1, "#7a9084")
    for x in range(0, 64, 16): t.rect(x, 0, 1, 64, "#7a9084")
    t.rect(17, 33, 15, 15, "#e8945a"); t.rect(49, 1, 15, 15, "#e8c85a"); t.noise(6); stain(t, 20, 14, 10, "#8a7a4a", .25); out(t, "house_tile")
    t = Tex(64, 64, "#cdbfa6", seed=507).noise(5).noise(4, 8); stain(t, 38, 26, 15, "#8a6a3a"); x, y = 4, 50                          # ceiling. The shower is above it
    for _ in range(14): n, q = x + t.r.integers(2, 6), y + t.r.integers(-5, 4); t.line(x, y, n, q, "#8a7a64"); x, y = n, q
    out(t, "house_ceiling")


def things():
    t = Tex(64, 64, "#b8682a", seed=510).noise(8)                                     # the couch: found on a curb, carried home on two bikes
    for x, w, c in ((6, 9, "#6a3418"), (22, 3, "#e8c070"), (38, 9, "#6a3418"), (54, 3, "#e8c070")): t.rect(x, 0, w, 64, c, mix=.62); t.rect(0, x, 64, w, c, mix=.62)
    t.noise(9).scratches(10, ["#d8b080", "#3a1c10"], 5); out(t, "house_couch")
    t = Tex(32, 32, "#3a6a7a", seed=511).noise(12).noise(7, 2); t.scratches(8, ["#7ab0c0", "#1c3a44"], 4); out(t, "house_chair")
    t = Tex(128, 96, "#1a1446", seed=512)                                             # out of the window: the rest of the city, still up
    for y in range(96): t.rect(0, y, 128, 1, "#d84a8c", mix=max(0, (y - 26) / 70) ** 1.5 * .75)
    [t.rect(t.r.integers(0, 128), t.r.integers(0, 30), 1, 1, "#e8e0ff") for _ in range(16)]; t.circle(100, 18, 7, "#f4ecd0")
    t.a[..., 3] = 120
    for k, (x, w, h) in enumerate(((0, 18, 40), (16, 13, 58), (30, 20, 34), (47, 11, 66), (58, 19, 46), (76, 13, 60), (88, 22, 38), (109, 19, 52))):
        t.rect(x, 96 - h, w, h, ("#0e0a26", "#140e30")[k % 2], 200)
        for i in range(x + 2, x + w - 2, 3):
            for j in range(96 - h + 3, 94, 5):
                if t.r.random() < .42: t.rect(i, j, 2, 2, ("#ffd86a", "#ff9ad0", "#8ae8ff")[t.r.integers(3)], 60)
    t.rect(52, 26, 1, 5, "#ff3a4a", 40); out(t, "house_night")
    t = Tex(64, 128, "#e4dcc4", seed=513).noise(4)                                    # the fridge. Nobody knows whose photo that is
    t.rect(0, 40, 64, 2, "#8a8474").rect(5, 26, 3, 11, "#9a9aa4").rect(5, 46, 3, 20, "#9a9aa4")
    for x, y, w, h, c in ((16, 8, 14, 17, "#f8f4e8"), (35, 5, 27, 12, "#ff8ac0"), (40, 21, 12, 14, "#f8f4e8"), (18, 50, 18, 24, "#ffe83a"), (42, 56, 14, 17, "#f8f4e8"), (16, 84, 22, 14, "#8ad8ff"), (44, 86, 12, 16, "#f8f4e8")): t.rect(x + 1, y + 1, w, h, "#a8a08c").rect(x, y, w, h, c).rect(x + w // 2 - 1, y - 1, 3, 3, RED)
    for x, y, w, h, c in ((18, 11, 10, 9, "#4a6a9a"), (42, 24, 8, 7, "#3a5a3a"), (44, 59, 10, 9, "#b8583a"), (46, 89, 8, 8, "#2a2a3a")): t.rect(x, y, w, h, c); t.circle(x + w / 2, y + h / 2, 2.4, "#d8a37e")
    t.text("RENT", 38, 7, K); t.text("DID", 19, 52, K).text("U", 19, 60, K).text("EAT", 17, 66, K); t.text("GIG", 18, 87, RED); t.scratches(9, ["#b8b09a"], 6); out(t, "house_fridge")
    t = Tex(64, 64, "#c88a3a", seed=514).noise(6)                                     # cupboards, one door from another kitchen
    for x, c in ((0, "#c88a3a"), (32, "#5a8a8a")): t.rect(x + 1, 1, 30, 62, c); t.rect(x + 5, 6, 22, 52, K, mix=.18); t.rect(x + 6, 7, 20, 50, c); t.rect(x + 24, 28, 3, 7, "#e8e0c8")
    t.noise(7).scratches(9, ["#e8c890", "#4a2c14"], 6); out(t, "house_cupboard")
    t = Tex(64, 128, "#8a2c24", seed=515).noise(6)                                    # front door, inside: stickers, and a U-lock hook
    for y in (8, 68): t.rect(9, y, 20, 50, "#6a1c18").rect(35, y, 20, 50, "#6a1c18").rect(10, y + 1, 18, 48, "#9a362c").rect(36, y + 1, 18, 48, "#9a362c")
    t.rect(56, 62, 5, 5, "#e0b050"); t.rect(12, 72, 14, 8, "#ffe83a").rect(38, 20, 15, 9, "#38c8d8"); t.text("GO", 14, 73, K); t.text("99", 41, 21, K); t.scratches(12, ["#c8584a", "#3a100c"], 7); out(t, "house_door")
    t = Tex(64, 96, "#1c1c22", seed=516).noise(5)                                     # a speaker nobody has paid off
    for y, r in ((26, 13), (66, 24)): t.circle(32, y, r, "#0c0c10").circle(32, y, r - 2, "#3a3a44").circle(32, y, r * .72, "#26262e").circle(32, y, r * .3, "#5a5a66")
    t.rect(4, 90, 26, 3, "#c8c8d0"); t.text("LOUD", 38, 86, YEL); t.scratches(8, ["#5a5a64"], 6); out(t, "house_speaker")
    t = Tex(128, 32, "#2a2a30", seed=517); x = 0                                       # the records, from the side
    while x < 128: w = t.r.integers(2, 5); c = ("#ff3a9a", "#ffe83a", W, "#38c8d8", K, "#e8641c", "#6a3ab8", "#2a8a5a", RED)[t.r.integers(9)]; t.rect(x, t.r.integers(0, 3), w, 32, c); t.rect(x, 0, 1, 32, K, mix=.6); t.rect(x + 1, 8, 1, t.r.integers(6, 16), K if c == W else W, mix=.6); x += w
    t.noise(6); out(t, "house_records")
    t = Tex(64, 32, "#3a3a42", seed=518).noise(4); t.rect(2, 3, 60, 12, "#17171c"); [t.rect(5 + 4 * k, 13 - h, 3, h, "#4aff8a" if h < 7 else "#ff5a4a", 40) for k, h in enumerate((4, 7, 9, 6, 8, 5, 3, 6, 8, 4, 2, 5, 3))]; [t.circle(8 + 12 * k, 23, 4, "#c8c8d0").rect(8 + 12 * k, 19, 1, 4, K) for k in range(5)]; out(t, "house_amp")
    t = Tex(96, 128, "#24302a", seed=519).noise(6)                                    # chalk, by the kitchen door
    t.rect(0, 0, 96, 128, "#8a5a30").rect(4, 4, 88, 120, "#24302a"); t.text("HOUSE RULES", 48, 10, W, center=True); t.rect(14, 19, 68, 1, W, mix=.7)
    for k, s in enumerate(("1. WIPE YOUR", "TIRES", "2. NO TUBES", "IN THE SINK", "3. DOG PICKS", "FIRST", "4. THERE IS", "NO RULE 4", "5. DISHES!!")): t.text(s, 10 if s[1] == "." else 24, 25 + 11 * k, YEL if k == 8 else "#d8d8cc")
    t.noise(9); out(t, "house_rules")
    t = Tex(256, 56, "#d8d0c0", seed=520).noise(6).noise(7, 6)                         # a sheet, some house paint, not much planning
    for x in (0, 64, 128, 192): t.rect(x, 0, 1, 56, "#b8b0a0", mix=.7)
    brush(t, "NOBODY DIED", 12, 7, 3.25, RED, 1.5, .4); brush(t, "(PARTY)", 92, 38, 1.8, K, 1.2); out(t, "house_banner")
    t = Tex(64, 64, "#7a8088", seed=521).noise(8); t.rect(0, 0, 64, 6, "#a8b0b8").rect(0, 24, 64, 22, W).rect(0, 44, 64, 2, "#4a4e54"); t.text("DEGREASER", 32, 27, RED, center=True).text("5 GAL", 32, 36, K, center=True); t.scratches(9, ["#c8d0d8", "#3a3c40"], 7); out(t, "house_bucket")


def build():
    surfaces(); things()


if __name__ == "__main__": build()
