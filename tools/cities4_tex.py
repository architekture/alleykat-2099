"""Textures for the four cities of the fourth tour. Imported by make_textures.py, after cities3_tex.py. Each city owns a run of numbers:
city j (Hong Kong = 0, Valparaiso, Los Angeles, Rome = 3) has sign_126+6j.., mural_72+3j.., gable_34+j, ad_60+2j, 61+2j and streets from 179, 188, 199 and 209.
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


# ---------------------------------------------------------------- Valparaiso
def valparaiso():
    tin = lambda every: lambda t: [(t.rect(x, 0, 1, 64, "#000000", mix=.17), t.rect(x + 1, 0, 1, 64, "#ffffff", mix=.12)) for x in range(0, 64, every)] + [t.rect(int(t.r.integers(0, 60)), int(t.r.integers(0, 50)), 2, int(t.r.integers(5, 14)), "#8a4a24", mix=.3) for _ in range(7)]
    win("f_lata", "#e4e0d4", "#fbf8ee", "#2a3440", 2, 2, 12, 16, .35, extra=tin(4)); win("f_lata2", "#d8d4c8", "#f4eee0", "#2c3844", 3, 2, 9, 14, .35, extra=tin(3))
    win("f_alegre", "#dcd8cc", "#ffffff", "#2a3a48", 3, 2, 10, 20, .35, sash=True, band="#f4f0e4", extra=lambda t: [t.rect(0, y, 64, 1, "#000000", mix=.13) for y in range(0, 64, 4)])
    win("f_plan", "#c8bca4", "#ece4d0", "#2c343e", 3, 2, 10, 20, .35, wall="stone", arch=True, balcony="#2a2826", band="#e4dac0")
    shop("s_vap1", "#e8c03a", "#c2271f", "COMPLETOS GIGANTES", "#ffe0a0"); shop("s_vap2", "#2a7a8a", "#e8e0c8", "LIBROS USADOS", "#ffe8c0", style="shutters"); shop("s_vap3", "#c85a4a", "#f0c03a", "EMPANADAS DEL CERRO", "#ffd890")
    shop("s_vap4", "#6a4a8a", "#f08aa8", "HELADOS + VISTA", "#fff0f8"); shop("s_vap5", "#3a4a5a", "#38a0a8", "FERRETERIA EL ANCLA", "#d8f0f0", style="open"); shop("s_vap6", "#3a7a4a", "#e8843a", "BAR LA ULTIMA CURVA", "#ffc070", style="shutters")
    signs(132, [("HOTEL", "#ff5a8a"), ("CAFE/ARTE", "#ffb03a"), ("MARISCOS", "#38c8ff"), ("LIBROS", "#a8ff48"), ("MIRADOR", "#ffe83a"), ("BAR", "#ff4a3a")])
    streets(188, ["ALEMANIA", "FERRARI", "YUGOSLAVO", "CUMMING", "TEMPLEMAN", "ECUADOR", "L ROSAS", "URRIOLA", "ESMERALDA"], "#1c4a7a", "#ffffff", "#f0c03a", 140); streets(197, ["ALMTE MONT", "ERRAZURIZ"], "#1c4a7a", "#ffffff", "#f0c03a", 140)
    t = new(64, 64, "#8a5a34").noise(8)                                         # the cabin of a funicular: planks, brass, somebody's initials
    for x in range(0, 64, 4): t.rect(x, 0, 1, 64, "#5a3820")
    for x in (4, 24, 44): t.rect(x, 12, 16, 24, "#f0e4c4"); t.rect(x + 1, 13, 14, 22, "#ffe0a0", GLOW + 60); t.rect(x + 7, 13, 2, 22, "#f0e4c4", 255)
    t.rect(0, 42, 64, 3, "#e8b83a"); t.rect(0, 5, 64, 3, "#e8b83a"); out(t, "ascensor")
    t = new(64, 64, "#b0aca0").noise(6)                                         # stairs, one colour a step
    C = ["#e8483a", "#f0843a", "#f0c83a", "#58a858", "#38a0b8", "#4a5ac0", "#a858b0", "#f08aa8"]
    for k in range(8): t.rect(0, k * 8, 64, 6, C[k]); t.rect(0, k * 8 + 6, 64, 2, "#5a5650"); t.rect(0, k * 8, 64, 1, "#ffffff", mix=.35)
    t.noise(7); out(t, "stairs")
    t = new(64, 64, "#e4e0d8").noise(5)                                         # what the port is for
    for x in range(0, 64, 4): t.rect(x, 0, 1, 64, "#000000", mix=.22); t.rect(x + 1, 0, 1, 64, "#ffffff", mix=.14)
    for y in (0, 61): t.rect(0, y, 64, 3, "#000000", mix=.3)
    out(t, "container")
    neon("reina", 128, 16, "#5a3820", [("REINA VICTORIA", 5, "#f0c83a", 1)]); neon("puerto", 128, 16, "#1c4a7a", [("PUERTO", 1, "#ffffff", 2)], noise=3)
    blob("buganvilla", ["#d82a8a", "#e84aa0", "#b81c70", "#3a7a3a", "#f068b0"], 1.0, .9, 86, 4.4)


# ---------------------------------------------------------------- Los Angeles
def la():
    fins = lambda c, every: lambda t: [(t.rect(x, 0, 2, 64, c, 255), t.rect(x + 2, 0, 1, 64, "#000000", mix=.2)) for x in range(0, 64, every)]
    win("f_deco", "#d8ccb4", "#e8c878", "#24404a", 4, 2, 9, 22, .35, wall="stone", band="#3a8a84", extra=fins("#ece0c8", 16))
    win("f_dingbat", "#e4dccc", "#f4f4f0", "#2c4450", 2, 2, 20, 11, .4, band="#c8bca8", extra=lambda t: [(t.rect(x, y, 5, 4, "#c8c8c0", 255), t.rect(x + 1, y + 1, 3, 2, "#6c7078", 255)) for x, y in ((3, 23), (37, 55))])
    win("f_mission", "#ecdcc0", "#6a4430", "#2a3438", 2, 2, 11, 18, .35, arch=True, band="#d8c4a0", extra=lambda t: [t.rect(x, y, 2, 1, "#000000", mix=.14) for x, y in zip(t.r.integers(0, 62, 40), t.r.integers(0, 64, 40))])
    shop("s_lax1", "#e8dcc8", "#e83a7a", "HEADSHOTS $49", "#fff0f8"); shop("s_lax2", "#2c3c44", "#38b8b0", "SURF + NOTARY", "#d8f8f0", style="open"); shop("s_lax3", "#d8b890", "#7a5ac0", "CRYSTALS & WIFI", "#f0e0ff")
    shop("s_lax4", "#f0e8dc", "#f08a3a", "24 HR DONUTS", "#ffe8b0"); shop("s_lax5", "#3a2c38", "#e8c03a", "SCRIPTS COPIED", "#ffd890", style="shutters"); shop("s_lax6", "#c8d4d0", "#3a7ac0", "VALET FOR VALETS", "#e8f4ff")
    signs(138, [("MOTEL", "#ff5a8a"), ("24 HR/GYM", "#38e8ff"), ("RECORDS", "#ffb03a"), ("BOWL", "#ff4a3a"), ("YOGA/ROOF", "#a8ff48"), ("TAROT", "#c87aff")])
    streets(199, ["OCEAN AVE", "WESTERN", "WILSHIRE", "FAIRFAX", "HOLLYWOOD", "LA BREA", "FRANKLIN", "CANYON DR"], "#1c5a9a", "#ffffff", "#ffffff", 140)
    t = new(64, 64, "#8a6e54").noise(9)                                         # a pier, one board at a time
    for y in range(0, 64, 4): t.rect(0, y, 64, 1, "#4a382a"); t.rect(int(t.r.integers(0, 60)), y + 1, int(t.r.integers(8, 30)), 3, ["#9a7e62", "#7a604a", "#a08a70"][t.r.integers(3)], mix=.6)
    out(t, "pierdeck")
    neon("marquee", 128, 48, "#f4ecd8", [("SEQUEL 9", 6, "#c2271f", 2), ("THE PREQUEL", 28, "#17171c", 1), ("NO SPOILERS", 38, "#17171c", 1)], edge="#ffb03a")
    neon("palace", 128, 24, "#3a0c1c", [("PALACE", 5, "#ffd24a", 2)], edge="#ff5a3a"); neon("pierarch", 128, 32, "#1c4a7a", [("LONG PIER", 4, "#fff4d8", 2), ("SHORT WALK", 22, "#ff8ab0", 1)], edge="#ffd24a")
    neon("donuts", 64, 16, "#c2271f", [("DONUTS", 5, "#ffffff", 1)]); neon("lot", 128, 24, "#1c2a3a", [("LOT 2099", 5, "#ffe8b0", 2)]); neon("fwyends", 128, 32, "#e87a1c", [("FREEWAY ENDS", 6, "#17171c", 1), ("SINCE 1974", 19, "#17171c", 1)])
    t = new(64, 64, "#f0f0ea").noise(4)                                         # when you may park here
    for y, a, c in ((0, "NO PARKING", "#c2271f"), (16, "EXCEPT TUE", "#1c6a3a"), (32, "TOW ZONE", "#c2271f"), (48, "GOOD LUCK", "#17171c")): t.rect(1, y + 1, 62, 14, c); t.rect(2, y + 2, 60, 12, "#f4f4ee"); t.text(a, 32, y + 5, c, 1, 255, True)
    out(t, "parkingrules")
    blob("chaparral", ["#5a6038", "#7a7a48", "#94905a", "#a89c68", "#6a5a3a"], 1.1, .7, 80, 3.6)


# ---------------------------------------------------------------- Rome
def rome():
    G = "#3a5a44"; B = "#6a4a34"
    win("f_ocra", "#e0a860", "#f0dcb8", "#2a3038", 3, 2, 10, 20, .3, shut=G, band="#f0dcb8"); win("f_ocra2", "#d88a5c", "#f0dcc0", "#2a3038", 3, 2, 10, 19, .3, shut=B, band="#c87848")
    win("f_travert", "#d8ccb4", "#efe6d0", "#26303a", 3, 2, 11, 21, .35, wall="stone", arch=True, band="#efe6d0")
    shop("s_rom1", "#8a4a34", "#2a6a4a", "BAR SPORT", "#ffe0a0"); shop("s_rom2", "#d8c8a4", "#8a2a2a", "GELATO, FORSE", "#fff0e0"); shop("s_rom3", "#5a4a3c", "#c8a03a", "FERRAMENTA", "#ffd890", style="open")
    shop("s_rom4", "#c89a64", "#3a5a8a", "BARBIERE GINO", "#f0f4ff", style="shutters"); shop("s_rom5", "#b86a44", "#e8dcc0", "TAVOLO TRA 3 ORE", "#ffd890"); shop("s_rom6", "#6a5a4a", "#6a2a4a", "LIBRI & POLVERE", "#ffe8c0", style="shutters")
    signs(144, [("BAR", "#ff4a3a"), ("HOTEL", "#38c8ff"), ("FARMACIA", "#48e878"), ("CINEMA", "#ffb03a"), ("APERTO/FORSE", "#ff5ac8"), ("LIBRI", "#ffe83a")])
    streets(209, ["LUNGOTEVER", "ANGELI", "CORSO", "SISTINA", "NAZIONALE", "CAVOUR", "FORI", "PORTA", "APPIA ANT"], "#ece6d8", "#2a2620", "#8a7a64", 110)
    t = new(64, 64, "#cdb48c").noise(8)                                         # one storey of an amphitheatre, two bays wide
    for y in range(0, 64, 7): t.rect(0, y, 64, 1, "#a88e68", mix=.5)
    for x in (0, 32):
        for r, c in ((11, "#e8d4ac"), (9, "#3a2c24")): t.circle(x + 16, 26, r, c); t.rect(x + 16 - r, 26, 2 * r, 30, c)
        for k in range(16): t.rect(x + 8, 40 + k, 16, 1, "#c87a3a", mix=k / 34)
        t.rect(x - 2 if x else 62, 6, 2, 50, "#e8d4ac"); t.rect(x, 6, 3, 50, "#dcc49a"); t.rect(x + 3, 6, 1, 50, "#8a7050")
    t.rect(0, 0, 64, 4, "#ecdcb8"); t.rect(0, 4, 64, 2, "#8a7050"); t.rect(0, 56, 64, 5, "#dcc49a"); t.rect(0, 61, 64, 3, "#947a58"); t.noise(7); out(t, "arcade")
    t = new(64, 64, "#b8764e").noise(10)                                        # long flat bricks, two thousand years of them
    for y in range(0, 64, 4):
        t.rect(0, y, 64, 1, "#d8c0a0", mix=.55)
        for x in range((y * 3) % 13, 64, 13): t.rect(x, y, 1, 4, "#d8c0a0", mix=.45)
    for _ in range(16): t.rect(int(t.r.integers(0, 58)), int(t.r.integers(0, 60)), int(t.r.integers(4, 12)), 3, ["#8a5236", "#d09468", "#6a7a4a"][t.r.integers(3)], mix=.45)
    t.noise(6); out(t, "romanbrick")
    neon("latin", 128, 16, "#d8ccb4", [("FESTINA LENTE", 5, "#5a4a38", 1)], noise=5)
    blob("romepine", ["#1e3a22", "#2c5230", "#42703a", "#5c8a48"], 1.5, .55, 96, 5.0)


CITIES = [("hongkong", hongkong), ("valparaiso", valparaiso), ("la", la), ("rome", rome)]


def build(only=()):
    for k, (name, fn) in enumerate(CITIES):
        if not only or name in only: cities_tex._seed[0] = 3800 + 200 * k; fn()


if __name__ == "__main__": build(sys.argv[1:])
