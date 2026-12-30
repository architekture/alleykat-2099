"""What the trophies are made of: gilt plastic, gilt faces, printed marble, prism tape, somebody else's plaques, and the sticker over them."""
import os
import numpy as np
from texlib import Tex, rgb

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures")
# what each of them was for. The home-made ones say so on masking tape
PLAQUES = {"austin": ["PROPERTY", "OF THE CITY", "OF AUSTIN"], "tucson": ["DO NOT", "WATER"], "sf": ("TUESDAY LANES", "1978", "HIGH GAME 112"), "montreal": ("PEEWEE HOCKEY", "1994", "BEST ATTITUDE"),
    "seattle": ["LEFT ONE", "ONLY"], "tokyo": ["PLAYER 1"], "barcelona": ("UNDER 8s SOCCER", "SPRING 1991", "TEAM SPIRIT"), "london": ("DARTS NIGHT", "1983", "RUNNER-UP"),
    "milan": ["SIZE 42", "DO NOT PIN"], "bogota": ("SPEED SKATING", "1997", "500 METERS"), "melbourne": ["FOR SPRING"], "jakarta": ("BADMINTON", "MIXED DOUBLES", "1989"),
    "cdmx": ["BATH TOY", "(RETIRED)"], "paris": ("TINY TIGERS", "KARATE 1987", "MOST IMPROVED"), "nyc": ["FOR SERVICE", "TO THE LEDGE"], "warsaw": ("VOLLEYBALL", "AUTUMN 1986", "BEST SETTER"),
    "lisbon": ("SOUVENIR", "HAND PAINTED", "MOSTLY"), "pittsburgh": ["MADE ON", "MY LUNCH"], "kigali": ("HILL CLIMB", "2003", "FASTEST LAP"), "seoul": ("DANCE BATTLE", "2002", "TOP ROCK"),
    "hongkong": ["WIND GENTLY", "RUNS 2 FEET"], "valparaiso": ("DOG SHOW 1992", "BEST IN CLASS", "(CLASS OF 1)"), "la": ("SKATE JAM", "1999", "BEST BAIL"), "rome": ["DO NOT WAKE"]}
out = lambda t, name: t.save(os.path.join(OUT, name + ".png"))


def smooth(r, h, w, cells):
    """Soft noise that tiles, 0 to 1."""
    g = r.random((cells, cells)); g = np.pad(g, (0, 1), mode="wrap")
    y, x = np.arange(h) / h * cells, np.arange(w) / w * cells; i, j = y.astype(int), x.astype(int); a, b = (y - i)[:, None], (x - j)[None]; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (g[i][:, j] * (1 - b) + g[i][:, j + 1] * b) * (1 - a) + (g[i + 1][:, j] * (1 - b) + g[i + 1][:, j + 1] * b) * a


def build():
    for name, metal, worn, bare in (("gold", "#f0bc34", "#a87c34", "#6e5028"), ("silver", "#d4dae6", "#9a9aa4", "#66626a"), ("bronze", "#c87840", "#8a4c28", "#4e3020")):
        t = Tex(64, 64, metal, seed=301).noise(5)                                    # metal by the spray can, rubbed off here and there
        n = .6 * smooth(t.r, 64, 64, 6) + .4 * smooth(t.r, 64, 64, 14)
        t.a[..., :3] *= (.80 + .34 * smooth(t.r, 64, 64, 3))[..., None]; t.a[n > .74, :3] = rgb(worn); t.a[n > .80, :3] = rgb(bare)
        out(t, "shine_" + name)
    for name, ground, vein, seed in (("satin_marble", "#e6e2dc", "#8c8890", 302), ("satin_marble_black", "#1c1a20", "#a8a4a0", 303)):      # marble by the roll, printed on plastic
        t = Tex(64, 64, ground, seed=seed).noise(4); w = smooth(t.r, 64, 64, 4) * 14 + smooth(t.r, 64, 64, 9) * 6
        y, x = np.mgrid[0:64, 0:64]; v = np.abs(np.sin((x + y * .6) * np.pi / 32 + w)); k = np.clip(1 - v * 9, 0, 1)[..., None] * .8
        t.a[..., :3] = t.a[..., :3] * (1 - k) + rgb(vein) * k; out(t, name)
    t = Tex(32, 32, "#ffffff", seed=304)                                             # prism tape: little squares that each catch another light
    for y in range(0, 32, 4):
        for x in range(0, 32, 4):
            for i in range(4):
                for j in range(4): t.a[y + j, x + i, :3] = 150 + 105 * ((i + j + (x // 4 + y // 4) * 3) % 7) / 6
    out(t, "oil_prism")
    t = Tex(64, 32, "#6a4a2c", seed=305)                                             # wood, from a photograph of wood
    y, x = np.mgrid[0:32, 0:64]; t.a[..., :3] *= (.82 + .3 * np.abs(np.sin(y * .9 + 3 * smooth(t.r, 32, 64, 3))))[..., None]; out(t, "satin_veneer")
    t = Tex(64, 32, "#e8c488", seed=312).noise(4)                                    # and some that is
    y, x = np.mgrid[0:32, 0:64]; t.a[..., :3] *= (.86 + .16 * np.abs(np.sin(y * .55 + 2.4 * smooth(t.r, 32, 64, 3))))[..., None]
    for x, y in ((14, 9), (45, 21)): t.circle(x, y, 2.6, "#a87840"); t.circle(x, y, 1.4, "#7a5028")
    out(t, "satin_pine")
    sheet = Tex(384, 240, "#000000", seed=0)
    for i, lines in enumerate(PLAQUES.values()):
        tape = isinstance(lines, list); t = Tex(96, 40, "#e8dcb8" if tape else "#c8a03c", seed=320 + i).noise(6)
        if not tape:
            t.rect(0, 0, 96, 1, "#7a5a20").rect(0, 39, 96, 1, "#7a5a20").rect(0, 0, 1, 40, "#7a5a20").rect(95, 0, 1, 40, "#7a5a20")
        for k, s in enumerate(lines): t.text(s, 48, 20 - len(lines) * 6 + 3 + k * 12, "#2a2840" if tape else "#3a2810", center=True)
        t.scratches(9, ("#f4ecd0", "#c8b890") if tape else ("#e8cc70", "#8a6a28"), 10); sheet.a[i // 4 * 40:i // 4 * 40 + 40, i % 4 * 96:i % 4 * 96 + 96] = t.a
    out(sheet, "plaques")
    t = Tex(32, 32, "#ff8a1e", seed=309).noise(4); t.rect(0, 0, 32, 9, "#ffe83a").rect(0, 31, 32, 1, "#a85008").text("AS IS", 16, 1, "#17171c", center=True).text("$2.99", 16, 13, "#17171c", center=True).text("FINAL", 17, 23, "#7a3008", center=True)
    out(t, "pricetag")
    for place, c in ((1, "#d8242c"), (2, "#2458c8"), (3, "#1c8a48")):                # the sticker: scripts/trophy.gd writes on it
        t = Tex(96, 64, "#f4f0e6", seed=310 + place).noise(3); t.rect(0, 0, 96, 21, c).rect(0, 59, 96, 5, c).rect(0, 0, 2, 64, c).rect(94, 0, 2, 64, c)
        t.text("HELLO", 48, 3, "#ffffff", center=True).text("MY PLACE IS", 48, 12, "#ffffff", center=True)
        y, x = np.mgrid[0:64, 0:96]
        t.a[(95 - x) + y < 9, :3] = rgb("#c8c2b4"); t.a[(95 - x) + y == 9, :3] = rgb("#8a8478")      # a corner that never stuck
        out(t, "sticker_%d" % place)


if __name__ == "__main__": build()
