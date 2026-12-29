"""Textures for the four cities of the fourth tour. Imported by make_textures.py, after cities3_tex.py. Each city owns a run of numbers:
city j (Hong Kong = 0, Valparaiso, Los Angeles, Rome = 3) has sign_126+6j.., mural_72+3j.., gable_34+j, ad_60+2j, 61+2j and streets from 179, 188, 197 and 206.
Every city starts its own run of random seeds, so it can be made again by itself: python tools/cities4_tex.py hongkong"""
import sys
import numpy as np
import cities_tex
from cities_tex import GLOW, LIT, out, new, shop, tower, win, signs, streets, blob, neon

GLYPHS = {"up": "....#.... ....#.... ....#.... ....####. ....#.... ....#.... ....#.... #########", "hill": "....#.... ....#.... #...#...# #...#...# #...#...# #...#...# #...#...# #########",
          "big": "....#.... ....#.... ######### ....#.... ...###... ..##.##.. .##...##. ##.....##", "gold": "...###... ..##.##.. ##.....## ..#####.. ....#.... .#######. ..#.#.#.. #########",
          "sky": ".#######. ....#.... ######### ....#.... ...###... ..##.##.. .##...##. ##.....##", "middle": "....#.... ######### #...#...# #...#...# ######### ....#.... ....#.... ....#...."}


def glyph(t, word, x, y, c, k=2, alpha=GLOW):
    t.mask(np.array([[p == "#" for p in r] for r in GLYPHS[word].split()], bool).repeat(k, 0).repeat(k, 1), x, y, c, alpha)


# ---------------------------------------------------------------- Hong Kong
def hongkong():
    cool = lambda *at: lambda t: [(t.rect(x, y, 8, 5, "#dcdcd4", 255), t.rect(x + 1, y + 1, 4, 3, "#7c8088", 255), t.rect(x + 3, y + 5, 1, 9, "#5a5a54", mix=.5)) for x, y in at]
    win("f_tonglau", "#d4ccb4", "#f0ead8", "#2a3440", 3, 2, 13, 15, .5, wall="concrete", band="#a8a088", extra=cool((1, 26), (44, 26), (23, 58)))
    win("f_tonglau2", "#7aa08c", "#e0e4d4", "#24303a", 2, 2, 24, 14, .55, wall="concrete", band="#5a7a68", extra=lambda t: [[t.rect(x, y, 1, 13, "#3a4a44", 255) for x in range(2, 64, 4)] for y in (18, 50)])
    win("f_pencil", "#c8a8a0", "#ece0d8", "#30465a", 4, 4, 9, 9, .5, wall="concrete", band="#b08c84", extra=cool((14, 9), (46, 25), (30, 41), (14, 57)))
    tower("f_harbor", "#14283a", "#5a88a8", "#1c3a50", 8, 8, .45)
    shop("s_hkg1", "#c8b890", "#c2271f", "DIM SUM TIL NOON", "#ffe0a0"); shop("s_hkg2", "#2a3a4a", "#2a5a9a", "SUITS IN 24 HOURS", "#e8f0ff"); shop("s_hkg3", "#3a5a48", "#d8a03a", "HERBAL TEA * BITTER", "#ffd890", style="open")
    shop("s_hkg4", "#e0dccc", "#3a8a5a", "JADE & KEYS CUT", "#f0ffe8", style="shutters"); shop("s_hkg5", "#8ab0a0", "#e85a3a", "CHA CHAAN TENG", "#fff0d0"); shop("s_hkg6", "#24222c", "#e83a8a", "SNEAKER STREET", "#ffd0f0")
    signs(126, [("MAHJONG", "#48e878"), ("TAILOR", "#38c8ff"), ("TEA/HOUSE", "#ffb03a"), ("NOODLES", "#ff4a3a"), ("OPEN/LATE", "#ff5ac8"), ("JADE", "#a8ff48")])
    streets(179, ["CONNAUGHT", "POTTINGER", "DES VOEUX", "ABERDEEN", "HOLLYWOOD", "CAINE RD", "GLENEALY", "ROBINSON", "OLD PEAK"], "#f4f4ee", "#17171c", "#17171c", 150)
    for k, (word, c, edge, latin) in enumerate((("up", "#ff3a4a", "#ffe83a", "hill"), ("gold", "#ffb03a", "#ff3a4a", "big"), ("sky", "#38e8ff", "#ff5ac8", "middle"))):      # signs as tall as the building is wide
        t = new(32, 64, "#1a1220").noise(4); [t.rect(*r, edge, GLOW) for r in ((1, 1, 30, 1), (1, 62, 30, 1), (1, 1, 1, 62), (30, 1, 1, 62))]; [t.rect(*r, c, GLOW) for r in ((4, 4, 24, 1), (4, 59, 24, 1), (4, 4, 1, 56), (27, 4, 1, 56))]
        glyph(t, word, 7, 9, "#ffffff"); glyph(t, latin, 7, 34, c); out(t, "hkneon%d" % (k + 1))
    t = new(64, 64, "#ffffff", 0)                                               # bamboo and green net, tied by hand, forty floors up
    t.rect(0, 0, 64, 64, "#2a7a4a", 0)
    for y in range(0, 64, 2): t.rect((y // 2 % 2), y, 64, 1, "#3a8a5a", 255) if y % 16 > 5 else None
    for x in (5, 26, 47): t.rect(x, 0, 3, 64, "#c89a50", 255); t.rect(x + 2, 0, 1, 64, "#8a6428", 255)
    for y in (7, 28, 50): t.rect(0, y, 64, 3, "#d8a858", 255); t.rect(0, y + 2, 64, 1, "#8a6428", 255)
    t.line(0, 63, 63, 0, "#b88a40", 2, 255); out(t, "bamboo")
    t = new(128, 64, "#f0f0e8").noise(4)                                        # a ferry older than most of the skyline
    t.rect(0, 34, 128, 30, "#1c6a48"); t.rect(0, 33, 128, 2, "#ffffff"); t.rect(0, 2, 128, 3, "#1c6a48")
    for y, h in ((9, 10), (38, 11)): t.rect(0, y, 128, h, "#1c2a2c"); [t.rect(x, y + 1, 7, h - 2, "#ffe0a0", GLOW + 60) for x in range(3, 128, 11)]
    for x in range(0, 128, 11): t.rect(x, 5, 1, 28, "#1c6a48", 255)
    out(t, "starferry")
    t = new(64, 64, "#1c3448").noise(3)                                         # glass prisms with their crossed bones showing
    for y in range(0, 64, 4): t.rect(0, y, 64, 1, "#2c4c64")
    for x in range(0, 64, 8): t.rect(x, 0, 1, 64, "#2c4c64")
    for y in range(1, 64, 4): [t.rect(x + 2, y, 5, 2, "#ffe8b0", GLOW + 50) for x in range(0, 64, 8) if t.r.random() < .16]
    t.line(0, 0, 63, 63, "#f0f8ff", 3, GLOW + 70); t.line(63, 0, 0, 63, "#f0f8ff", 3, GLOW + 70); t.rect(0, 0, 64, 2, "#f0f8ff", GLOW + 70); out(t, "prism")
    t = new(64, 64, "#8a949c").noise(5)                                         # a bank that wears its girders outside
    for y in range(0, 64, 16): t.rect(4, y + 5, 56, 9, "#1c2a38"); [t.rect(x, y + 6, 6, 7, LIT[t.r.integers(4)], GLOW + 50) for x in range(5, 58, 8) if t.r.random() < .5]; t.rect(0, y, 64, 4, "#b8c0c8"); t.rect(0, y + 4, 64, 1, "#4a525a")
    for x in (0, 60): t.rect(x, 0, 4, 64, "#ccd4da"); t.rect(x + 3, 0, 1, 64, "#4a525a")
    out(t, "ribs")
    t = new(64, 64, "#7a98a8").noise(3)                                         # the tall one by the piers: pale fins, all the way up
    for x in range(0, 64, 4): t.rect(x, 0, 2, 64, "#c8dce4"); t.rect(x + 2, 0, 1, 64, "#4a6474")
    for y in range(0, 64, 8): t.rect(0, y, 64, 1, "#4a6474"); [t.rect(x + 2, y + 2, 2, 5, "#ffe8b0", GLOW + 60) for x in range(0, 64, 4) if t.r.random() < .3]
    out(t, "fins")
    neon("peaktram", 64, 16, "#7a1c20", [("PEAK TRAM", 5, "#fff0d0", 1)]); neon("starsign", 128, 16, "#1c6a48", [("STAR FERRY", 1, "#ffffff", 2)], noise=3); neon("daipai", 64, 16, "#1c5a3c", [("DAI PAI", 5, "#fff0d0", 1)])
    blob("banyan", ["#2a5a34", "#3a7040", "#1e4828", "#4a8048", "#32643a"], 1.0, .92, 92, 5.0)


CITIES = [("hongkong", hongkong)]


def build(only=()):
    for k, (name, fn) in enumerate(CITIES):
        if not only or name in only: cities_tex._seed[0] = 3800 + 200 * k; fn()


if __name__ == "__main__": build(sys.argv[1:])
