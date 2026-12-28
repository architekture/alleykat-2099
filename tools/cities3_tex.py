"""Textures for the four climbing cities of the third tour. Imported by make_textures.py, after cities2_tex.py. Each city owns a run of numbers:
city j (Lisbon = 0, Pittsburgh, Kigali, Seoul = 3) has sign_102+6j.., mural_48+3j.., ad_30+2j, 31+2j and streets from 141, 151, 163 and 171 (see scripts/level_*.gd).
Every city starts its own run of random seeds, so it can be made again by itself: python tools/cities3_tex.py lisbon"""
import sys
import numpy as np
import cities_tex
from texlib import Tex
from cities_tex import GLOW, LIT, out, new, shop, win, signs, murals, ads, streets, bus, blob, neon


def tiles(name, base, one, two, frame="#ece4d4", glass="#28303a", rail="#1c2a24", lit=.35):
    """A front covered in glazed tiles from the first floor up: two tall windows with stone round them, two floors"""
    t = new(64, 64, base).noise(4)
    for x in range(0, 64, 8):
        for y in range(0, 64, 8):
            t.circle(x + 4, y + 4, 3.6, one, 2.2); t.rect(x + 3, y + 3, 2, 2, two); [t.rect(x + a, y + b, 1, 1, two) for a, b in ((0, 0), (7, 0), (0, 7), (7, 7))]
    for y in (0, 32):
        t.rect(0, y, 64, 2, frame); t.rect(0, y + 2, 64, 1, "#000000", mix=.3)
        for x in (10, 42):
            on = t.r.random() < lit; t.rect(x - 2, y + 6, 16, 23, frame); t.rect(x, y + 8, 12, 20, LIT[t.r.integers(4)] if on else glass, GLOW + 40 if on else 255)
            t.rect(x + 5, y + 8, 2, 20, frame, 255); t.rect(x, y + 14, 12, 1, frame, 255)
            t.rect(x - 4, y + 22, 20, 1, rail, 255); [t.rect(k, y + 22, 1, 7, rail, 255) for k in range(x - 4, x + 16, 2)]; t.rect(x - 4, y + 29, 20, 2, frame, 255)
    out(t, name)


def tram(suffix, body, low, line, side, number, roof="#e8e0c8"):
    """Side and front of a little old tram"""
    t = new(128, 32, body).noise(4); t.rect(0, 0, 128, 2, roof); t.rect(0, 4, 128, 12, "#1c2834")
    for x in range(0, 128, 14): t.rect(x, 4, 3, 12, roof)
    [t.rect(x, 5, 9, 9, "#ffe0a0", GLOW + 60) for x in (18, 46, 74, 102)]; t.rect(0, 17, 128, 1, line); t.rect(0, 29, 128, 3, low); t.rect(0, 28, 128, 1, line); t.text(side, 64, 19, "#1c1c24", center=True); out(t, "bus_side_" + suffix)
    t = new(64, 64, body).noise(4); t.rect(0, 0, 64, 4, roof); [(t.rect(x, 14, 16, 24, roof), t.rect(x + 2, 16, 12, 20, "#1c2834")) for x in (4, 24, 44)]; t.rect(18, 3, 28, 10, "#101010"); t.text(number, 32, 4, "#ffe0a0", alpha=GLOW, center=True)
    t.circle(32, 47, 5, "#fff4d0", alpha=GLOW); t.circle(32, 47, 6.4, "#8a8a80", 5); t.rect(0, 40, 64, 1, line); t.rect(0, 56, 64, 8, low); out(t, "bus_front_" + suffix)


def setts(name, tones, gap, rails=False):
    """A street of little stone blocks, 16 m of it, laid in rows"""
    t = new(128, 128, gap)
    for y in range(0, 128, 4):
        for x in range(-(y // 4 % 2) * 3, 128, 6): t.rect(x, y, 5, 3, tones[t.r.integers(len(tones))])
    t.noise(9).noise(7, 8); t.a[:, :3, :3] *= .8; t.a[:, -3:, :3] *= .8
    if rails: [(t.rect(x - 1, 0, 3, 128, "#3a3a40", mix=.6), t.rect(x, 0, 1, 128, "#c8ccd4")) for x in (28, 40, 87, 99)]
    out(t, name)


# ---------------------------------------------------------------- Lisbon
def lisbon():
    setts("setts", ["#8a8680", "#7a7670", "#96928a", "#6e6a66"], "#4a4644"); setts("setts_tram", ["#8a8680", "#7a7670", "#96928a", "#6e6a66"], "#4a4644", True)
    tiles("f_azulejo", "#e8eef4", "#2a5ab0", "#4a8ad0"); tiles("f_azulejo2", "#ece8d0", "#3a8a5a", "#d8a83a"); tiles("f_azulejo3", "#f0ead8", "#c8883a", "#3a6a9a")
    win("f_pombal", "#f4ecd8", "#fffaf0", "#2c3440", 4, 2, 8, 19, .35, balcony="#24302a", band="#fff6e4")
    win("f_alfama", "#f4ece0", "#e4dccc", "#2a2c32", 2, 2, 9, 15, .4, shut="#2a6a4a", balcony="#24302a",
        extra=lambda t: [t.rect(t.r.integers(0, 54), t.r.integers(0, 58), t.r.integers(4, 12), t.r.integers(2, 6), "#cfc4b0", 255, .5) for _ in range(7)])
    shop("s_lis1", "#e8eef4", "#2a5ab0", "PASTEIS DE NADA", "#ffe0a0"); shop("s_lis2", "#6a1c24", "#8a1c24", "GINJINHA SEM FUNDO", "#ffb868", style="shutters")
    shop("s_lis3", "#d8c89a", "#c8281c", "CONSERVAS & CONVERSAS", "#fff0c0", alt="#f0c83a"); shop("s_lis4", "#2a4a3a", "#1c4a34", "TASCA DO TRAVAO", "#ffcf86", style="arches")
    shop("s_lis5", "#f0d8c0", "#f0a83a", "BICA * TOSTA * BICA", "#ffe6b0"); shop("s_lis6", "#1c1c24", "#17171c", "FADO E ENFADO", "#ff9a5c", alt="#6a1c2a", style="shutters")
    signs(102, [("FADO", "#ff5a8a"), ("GINJA", "#ff4a3a"), ("PASTEIS", "#ffe08a"), ("SARDINHA/FRESCA", "#38e8ff"), ("BICA", "#ffb03a"), ("TASCA", "#a8ff48")])
    murals(48, [("SAUDADE", "DE TRAVOES", "#1c3a7a", "#e8c83a", "#f4f0e0"), ("SUBIR", "OUTRA VEZ", "#2a6a5a", "#f07a4a", "#fff0c8"), ("CRAVO", "SEMPRE", "#1c2a3a", "#e8283a", "#ff6a7a")])
    streets(141, ["RIB NAUS", "R ALECRIM", "R GLORIA", "R DA PRATA", "CONCEICAO", "ALFAMA", "APOLONIA", "GRACA", "ROSSIO", "CHIADO"], "#f0f4f8", "#1a3a8a", "#1a3a8a", 120)
    ads(30, [("TUK TUK", "CHEAPER THAN KNEES", "#a8ff48", "#102a3a"), ("AZULEJO", "YOUR WALL BUT LOUDER", "#38a8ff", "#101c3c")])
    tram("lis", "#f0c02a", "#c89a1c", "#f8f0dc", "28 * A SUBIR", "28 E")
    t = new(64, 64, "#e4dfd2").noise(9)                                         # calcada: little cubes of limestone, and a wave of basalt
    X, Y = np.meshgrid(np.arange(64), np.arange(64)); w = np.sin(X / 64 * 2 * np.pi) * 6
    t.a[((Y + w) % 32 < 11), :3] = np.array([62, 62, 70]) + t.r.uniform(-9, 9, (((Y + w) % 32 < 11).sum(), 1))
    t.a[(X % 4 == 0) | (Y % 4 == 0), :3] *= .88; out(t, "calcada")
    t = new(64, 64, "#f0c860").noise(5)                                         # the square by the river: yellow over white arches
    t.rect(0, 26, 64, 3, "#fff6e4"); t.rect(0, 0, 64, 4, "#fff6e4")
    for x in (0, 32):
        t.rect(x + 3, 38, 26, 26, "#fff6e4"); t.circle(x + 16, 42, 13, "#fff6e4"); t.rect(x + 7, 42, 18, 22, "#4a3c34"); t.circle(x + 16, 43, 9, "#4a3c34"); t.rect(x + 11, 48, 10, 16, "#ffcf86", GLOW + 60)
        [(t.rect(k, 8, 9, 15, "#fff6e4"), t.rect(k + 2, 10, 5, 12, "#ffd890" if t.r.random() < .4 else "#2c3440", GLOW + 60)) for k in (x + 3, x + 19)]
    out(t, "comercio")
    t = new(64, 64, "#c8b490").noise(8).noise(6, 4)                             # the old stone of the castle and the cathedral
    for y in range(0, 64, 8): t.rect(0, y, 64, 1, "#94805e"); [t.rect(x, y, 1, 8, "#94805e") for x in range((y // 8 % 2) * 6, 64, 13)]
    out(t, "moorstone")
    t = new(64, 128, "#5a625e").noise(4)                                        # the iron lift: pointed windows the whole way up
    for y in range(0, 128, 32):
        t.rect(0, y, 64, 3, "#8a948c")
        for x in range(0, 64, 16): t.rect(x + 3, y + 10, 10, 20, "#2a302e"); [t.line(x + 8, y + 5, x + 8 + s * 5, y + 11, "#8a948c", 1) for s in (-1, 1)]; t.rect(x + 5, y + 14, 6, 15, "#ffd890" if (x // 16 + y // 32) % 3 == 0 else "#3a4644", GLOW + 60 if (x // 16 + y // 32) % 3 == 0 else 255); t.rect(x + 7, y + 10, 1, 20, "#8a948c", 255); t.rect(x, y, 2, 32, "#8a948c")
    out(t, "santajusta")
    t = new(128, 64, "#f4f6f8").noise(3); t.rect(0, 50, 128, 14, "#1c3a6a")     # a ship with more rooms than the neighbourhood
    for y in range(4, 48, 9): t.rect(0, y + 7, 128, 1, "#b8c4d0"); [t.rect(x, y, 5, 5, "#ffe0a0" if t.r.random() < .5 else "#3a5068", GLOW + 60) for x in range(3, 128, 8)]
    out(t, "cruise")
    neon("notahotel", 128, 16, "#f4f6f8", [("NOT A HOTEL * AHOY", 5, "#1c3a6a", 1)]); neon("miradouro", 64, 16, "#2a5a3a", [("MIRADOURO", 5, "#fff0c8", 1)], "#fff0c8")
    t = new(64, 32, "#ffffff", 0); t.line(0, 3, 63, 6, "#2a2a30", 1, 255)       # washing
    for x, w, h, c in ((3, 9, 17, "#f4f4f0"), (14, 7, 12, "#e85a4a"), (23, 11, 20, "#58a8d8"), (36, 6, 10, "#f0c83a"), (44, 8, 18, "#f4e8e0"), (54, 7, 13, "#6a4a8a")): y = 4 + x // 21; t.rect(x, y, w, h, c, 255); t.rect(x, y, w, 1, "#ffffff", 255); t.rect(x + w - 2, y, 2, h, "#000000", 255, .15)
    out(t, "washing")
    blob("pinheiro", ["#3a6a3a", "#4a7a40", "#2c5230", "#5a8a48"], 1.25, .42, 90, 5)


# ---------------------------------------------------------------- Pittsburgh
def pittsburgh():
    setts("setts_red", ["#8a4a3a", "#7a4034", "#985444", "#6e3a30"], "#4a302a"); setts("setts_worn", ["#7c7468", "#6c6458", "#8a8274", "#5e564c"], "#3a362e")
    win("f_pghbrick", "#7a4034", "#e8e0d0", "#28303a", 3, 2, 9, 17, .35, brick=True, band="#b8a088", sash=True)
    win("f_siding", "#f0ece4", "#ffffff", "#2c3440", 2, 2, 11, 16, .4, sash=True, extra=lambda t: [t.rect(x, y, w, 1, "#000000", 255, .16) for y in range(0, 64, 4) for x, w in ((0, 9), (22, 20), (55, 9))])
    win("f_ware", "#84503e", "#4a3a34", "#30404a", 3, 2, 16, 19, .3, brick=True, band="#a87a60", extra=lambda t: [t.rect(x, y, 1, 19, "#4a3a34", 255) for y in (7, 39) for x in (5, 10, 26, 31, 47, 52)])
    win("f_terra", "#d8ccb4", "#efe6d0", "#2c3440", 4, 2, 8, 19, .4, band="#b8a888")
    shop("s_pit1", "#8a4a3a", "#f0f0e8", "PIEROGIES+PIEROGIES", "#ffe0a0"); shop("s_pit2", "#e8c83a", "#1c1c22", "FRIES INSIDE", "#fff0b0", alt="#e8b83a"); shop("s_pit3", "#3a2a24", "#1c4a34", "JAGOFF'S TAVERN", "#ffb868", style="shutters")
    shop("s_pit4", "#e8d8d0", "#e87a9a", "COOKIE TABLE BAKERY", "#fff0d8"); shop("s_pit5", "#5a6068", "#c8281c", "STEEL + DEAL HARDWARE", "#ffe6b0"); shop("s_pit6", "#2a2c30", "#f0c020", "COFFEE N'AT", "#ffdca0", alt="#17171c")
    signs(108, [("N'AT", "#ffe83a"), ("PIEROGI/BINGO", "#ff5ac8"), ("FRIES", "#ffb03a"), ("TAVERN", "#ff4a3a"), ("BOWL", "#38e8ff"), ("CHIPPED/HAM", "#a8ff48")])
    murals(51, [("YINZ", "ARE LATE", "#17171c", "#f0c020", "#fff6d0"), ("STEEL", "YOURSELF", "#3a4a5a", "#e8842a", "#ffd890"), ("446", "BRIDGES", "#1c4a6a", "#f0c020", "#f4f0e0")])
    streets(151, ["N SHORE DR", "6TH ST BR", "PENN AVE", "16TH ST", "BLVD ALLYS", "SMITHFIELD", "E CARSON", "SYCAMORE", "BEECHVIEW", "CANTON AVE", "GRANDVIEW", "GRANT ST"], "#17305a", "#f0c020", "#f0c020", 140)
    ads(32, [("KETCHUP", "NOW FOR YOUR HANDS", "#ff4a3a", "#2a0c10"), ("KNEES 2", "RENT TO OWN", "#ffe83a", "#1c2430")])
    bus("pit", "#e8e4d8", "#f0b81c", "61C * YINZ LATE", "61C", ink="#17171c")
    t = new(64, 64, "#5a3a2c").noise(5)                                         # the tallest tower, in steel that is meant to rust
    for x in range(0, 64, 8): t.rect(x, 0, 2, 64, "#7a4c38"); [t.rect(x + 3, y + 2, 4, 4, "#ffd890" if t.r.random() < .4 else "#2a2624", GLOW + 60) for y in range(0, 64, 8)]
    [t.rect(0, y, 64, 1, "#442a20") for y in range(0, 64, 8)]; out(t, "corten")
    t = new(64, 64, "#5a7a92").noise(3)                                         # a castle made of mirrors
    for x in range(0, 64, 8): t.rect(x, 0, 1, 64, "#1c2430"); t.rect(x + 1, 0, 2, 64, "#a8c8dc"); t.rect(x + 5, 0, 2, 64, "#38505f")
    for y in range(0, 64, 8): t.rect(0, y, 64, 1, "#1c2430"); [t.rect(x + 1, y + 1, 6, 6, "#ffe0a0", GLOW + 70, .7) for x in range(0, 64, 8) if t.r.random() < .16]
    out(t, "ppg")
    t = new(64, 32, "#b8281c").noise(4); t.rect(0, 3, 64, 2, "#f0d8a0"); t.rect(0, 27, 64, 2, "#f0d8a0")            # incline car
    for x in (3, 18, 33, 48): t.rect(x, 7, 13, 13, "#f0d8a0"); t.rect(x + 2, 9, 9, 10, "#ffe0a0", GLOW + 40)
    out(t, "incline")
    t = new(64, 64, "#6a4a3c").noise(12).noise(9, 6)                            # pipes, rust and a century of soot
    for x in (4, 20, 38, 54): t.rect(x, 0, 6, 64, "#4e3830"); t.rect(x + 1, 0, 1, 64, "#8a6450")
    for y in (10, 34, 52): t.rect(0, y, 64, 3, "#3a2c28"); [t.rect(x, y, 2, 3, "#8a6450") for x in range(0, 64, 6)]
    t.scratches(18, ["#a85a30", "#c8703a", "#2e2422"], 10); out(t, "millrust")
    neon("inclinesign", 64, 16, "#7a1c14", [("INCLINE", 5, "#ffe0a0", 1)], "#ffe0a0"); neon("ketchup", 64, 16, "#17171c", [("KETCHUP", 5, "#ff4a3a", 1)], "#ff4a3a"); neon("ballpark", 128, 16, "#17305a", [("NO BRAKES PARK", 5, "#f0c020", 1)])
    blob("rustleaf", ["#b8582a", "#d8883a", "#8a4428", "#c89a44", "#a83a24"], 1., .95, 80, 5.2)


# ---------------------------------------------------------------- Kigali
def zigzag(name, dark, light, red, step=16, band=32):
    """Imigongo: the spirals and lightning painted in cow dung and clay, squared off to fit the pixels"""
    t = new(64, 64, light); X, Y = np.meshgrid(np.arange(64), np.arange(64)); z = np.abs(X % step - step / 2) * 1.0; k = (Y + z) % band
    for lo, hi, c in ((0, 6, dark), (9, 12, dark), (15, 21, red), (24, 27, dark)): t.a[(k >= lo) & (k < hi), :3] = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    out(t.noise(7), name)


def kigali():
    setts("setts_lava", ["#5a5450", "#4c4844", "#68605a", "#443e3c"], "#7a4a34")
    win("f_clay", "#b4623e", "#e8d0b0", "#2c3034", 2, 2, 12, 14, .4, brick=True, band="#d8b48c")
    win("f_painted", "#f4efe2", "#ffffff", "#2c3a40", 3, 2, 11, 13, .4, band="#d8d0be", extra=lambda t: t.rect(0, 57, 64, 7, "#a8583a", 255, .45))
    win("f_newglass", "#4a7a86", "#d8e4e0", "#2a4a58", 4, 4, 12, 9, .3, band="#e8ece8")
    zigzag("imigongo", "#1c1816", "#f0e8d8", "#a83a24"); zigzag("basket", "#4a2a5a", "#f0dcae", "#c8702a", 8, 32)
    shop("s_kig1", "#e8c83a", "#2a6a3a", "THOUSAND HILLS CYCLES", "#ffe6a0", alt="#f0d02a"); shop("s_kig2", "#5a3424", "#a83a24", "IKAWA * COFFEE", "#ffd890"); shop("s_kig3", "#2a7ab0", "#1c4a7a", "MILK BAR", "#fff4e0", alt="#f8f8f4")
    shop("s_kig4", "#c84a3a", "#7a2418", "BROCHETTES & BRAKES", "#ffb868", style="shutters"); shop("s_kig5", "#3a9a5a", "#f0c83a", "SALOON DE LUXE", "#ffe0b0"); shop("s_kig6", "#e8e0d0", "#2a8aa8", "MOTO SPARES + PRAYERS", "#ffdca0", style="open")
    signs(114, [("IKAZE", "#ffe83a"), ("IKAWA", "#ffb03a"), ("MILK/BAR", "#f0f8ff"), ("MOTO", "#ff5a3a"), ("SALOON", "#ff5ac8"), ("BROCHETTE/NOW", "#a8ff48")])
    murals(54, [("KOMERA", "HOLD ON", "#1c5a4a", "#f0c02a", "#f4f0e0"), ("1000", "HILLS", "#2a6ab0", "#58b858", "#ffe07a"), ("IKAZE", "ALL OF YOU", "#5a2418", "#e8783a", "#ffe0b0")])
    streets(163, ["KN 5 RD", "KG 11 AVE", "KN 3 RD", "KG 7 AVE", "KN 8 AVE", "KG 2 AVE", "KIMIHURURA", "KG 624 ST"], "#1c5a3a", "#f4f4ec", "#e8c83a", 130)
    ads(34, [("GEARS?", "WE HAVE HILLS INSTEAD", "#58e878", "#0e2a24"), ("MOTO!", "TWO SEATS. ONE PRAYER", "#ffb03a", "#2c1410")])
    bus("kgl", "#f4f4ee", "#2a8a5a", "UP * THEN UP AGAIN", "302 UP")
    t = new(64, 64, "#a4502e").noise(11).noise(9, 5)                            # the red earth, with whatever has taken root in it
    [t.circle(t.r.integers(0, 64), t.r.integers(0, 64), t.r.uniform(1, 3.4), ["#4a7a34", "#5c8a3a", "#3a6430"][t.r.integers(3)]) for _ in range(15)]; t.scratches(10, ["#7a3820", "#c06a40"], 7); out(t, "redearth")
    t = new(64, 64, "#4c8038").noise(9).noise(8, 6)                             # hillsides cut into steps, each with something growing on it
    for y in range(0, 64, 16): t.rect(0, y, 64, 3, "#94502e"); t.rect(0, y + 3, 64, 1, "#2c4c24"); [t.rect(x, y + 6 + (x // 4) % 3 * 3, 3, 2, ["#6aa044", "#86b850", "#3c6c30"][t.r.integers(3)]) for x in range(0, 64, 4)]
    out(t, "terraces")
    t = new(64, 64, "#b8bcc0").noise(7)                                         # corrugated iron, some of it still shiny
    for x in range(0, 64, 4): t.rect(x, 0, 2, 64, "#8c9298")
    [t.rect(t.r.integers(0, 60), t.r.integers(0, 50), 4, t.r.integers(6, 20), "#a8643c", mix=.4) for _ in range(9)]; t.rect(0, 31, 64, 1, "#6a7076"); out(t, "ironroof")
    t = new(64, 64, "#10202c").noise(3)                                         # the dome's skin: ribs of light winding up round it
    X, Y = np.meshgrid(np.arange(64), np.arange(64))
    for d, cols in ((1, ("#38c8ff", "#ffe03a", "#48e878", "#ffffff")), (-1, ("#2a5a78",) * 4)):
        for i, c in enumerate(cols): on = (X * d + Y - i * 16) % 64 < 3; t.a[on, :3] = [int(c[k:k + 2], 16) for k in (1, 3, 5)]; t.a[on, 3] = GLOW if d > 0 else 255
    out(t, "kccdome")
    t = new(64, 64, "#3c7a2c", 0)                                               # one banana leaf, torn by the wind
    for y in range(2, 63):
        w = 15 * np.sin((y / 64) ** .8 * np.pi) + 1
        if y % 9 != 4: t.rect(int(32 - w), y, int(2 * w), 1, ["#4a8a34", "#5c9c3c", "#3e7a2e"][t.r.integers(3)], 255)
    t.rect(31, 0, 2, 64, "#c8d070", 255); out(t, "bananaleaf")
    blob("flametree", ["#e84a1c", "#f0702a", "#c83018", "#4a7a30", "#f89a3a"], 1.05, .75, 84, 4.8)
    neon("arenasign", 128, 16, "#101c2c", [("NO BRAKE ARENA", 5, "#58c8ff", 1)]); neon("milkbar", 64, 16, "#1c4a7a", [("MILK BAR", 5, "#ffffff", 1)], "#ffffff")
    t = new(128, 32, "#f4f4f0").noise(3)                                        # the boards along a championship finish
    for i, c in enumerate(("#2a6ad8", "#d8302a", "#1c1c20", "#f0c82a", "#2a9a4a")): t.rect(0, i * 3 + 1, 128, 3, c)
    t.text("LAST HILL. HONEST.", 64, 20, "#1c1c24", center=True); out(t, "lasthill")


# ---------------------------------------------------------------- Seoul
def seoul():
    win("f_gangnam", "#1c2c40", "#3a5470", "#16222e", 8, 8, 6, 6, .42)
    win("f_villa", "#98503c", "#e0d0bc", "#28303a", 2, 2, 13, 14, .45, brick=True, band="#c8b09a", balcony="#c0c4c8")
    win("f_seoul", "#c4c0b8", "#ece8e0", "#28323e", 3, 2, 14, 15, .5, band="#a09c94", extra=lambda t: [(t.rect(x, y, 7, 5, "#e8e8e4", 255), t.circle(x + 3, y + 2, 1.6, "#5a5e64", 255)) for x, y in ((2, 27), (44, 27), (23, 58))])
    t = new(64, 64, "#f0e8d8").noise(5)                                         # hanok: plaster between dark posts, paper windows with a light behind
    for x in (0, 30, 60): t.rect(x, 0, 4, 64, "#4a2e20")
    t.rect(0, 0, 64, 5, "#4a2e20"); t.rect(0, 52, 64, 12, "#8a8078"); [t.rect(x, 56 + (x // 8 % 2) * 3, 7, 1, "#5c5650") for x in range(0, 64, 8)]
    for x in (8, 38): t.rect(x, 14, 18, 30, "#5a3a28"); t.rect(x + 1, 15, 16, 28, "#ffe6b0", GLOW + 60); [t.rect(k, 15, 1, 28, "#5a3a28", 255) for k in range(x + 4, x + 17, 4)]; [t.rect(x + 1, k, 16, 1, "#5a3a28", 255) for k in range(18, 43, 5)]
    out(t, "f_hanok")
    t = new(64, 32, "#1c6a5a").noise(4)                                         # the painted timber under a palace roof
    for x in range(0, 64, 8): t.rect(x, 0, 6, 10, "#2a8a70"); t.circle(x + 3, 5, 2.4, "#f0e0c0"); t.circle(x + 3, 5, 1.3, "#d83a2a"); t.rect(x, 13, 3, 8, "#d8582a"); t.rect(x + 3, 13, 3, 8, "#2a5aa8"); t.rect(x + 6, 13, 2, 8, "#f0c84a")
    t.rect(0, 11, 64, 1, "#f0e0c0"); t.rect(0, 23, 64, 9, "#a8302a"); t.rect(0, 22, 64, 1, "#1c1c20"); out(t, "dancheong")
    t = new(64, 64, "#a8a49c").noise(8).noise(6, 5)                             # big square granite, the bottom half of every gate
    for y in range(0, 64, 16): t.rect(0, y, 64, 1, "#6c6860"); [t.rect(x, y, 1, 16, "#6c6860") for x in range((y // 16 % 2) * 10, 64, 21)]
    out(t, "gatestone")
    shop("s_seo1", "#2a2c34", "#e83a5a", "FRIED CHICKEN 24H", "#ffe0a0", alt="#f0c83a"); shop("s_seo2", "#e8e4da", "#3a8a5a", "GIMBAP HEAVEN", "#fff0d0"); shop("s_seo3", "#1c2a4a", "#38c8ff", "PC BANG * NO SUN", "#a8d8ff", alt="#17171c")
    shop("s_seo4", "#4a3024", "#7a2418", "MAKGEOLLI & MISTAKES", "#ffb868", style="shutters"); shop("s_seo5", "#f0d8dc", "#f07a9a", "TEN STEP SKINCARE", "#ffe8f0"); shop("s_seo6", "#5a5048", "#e8842a", "KOGI KOGI GRILL", "#ffb060", style="open")
    signs(120, [("SOJU", "#48e878"), ("NORAEBANG", "#ff5ac8"), ("CHICKEN/BEER", "#ffb03a"), ("PC/BANG", "#38c8ff"), ("SAUNA/24H", "#ff5a3a"), ("BBQ", "#ffe83a")])
    murals(57, [("PALLI", "PALLI", "#1c1c3a", "#e83a7a", "#f8f0e0"), ("AJUMMA", "POWER", "#5a2a6a", "#f0a02a", "#ffe0f0"), ("FIGHTING", "ON A BIKE", "#1c4a5a", "#38c8a8", "#f0f4e0")])
    streets(171, ["TEHERAN-RO", "BANPO BRDG", "ITAEWON-RO", "NAMDAEMUN", "EULJIRO", "SEJONG-DRO", "JONGNO", "NAMSAN"], "#1c4a8a", "#ffffff", "#f4f4f4", 140)
    ads(36, [("K-LEGS", "DEBUT ALBUM: LACTIC", "#ff5ac8", "#1c1030"), ("OFFICE", "LIVE. LAUGH. LOG IN.", "#38e8ff", "#0c1c30")])
    bus("seo", "#2a62c8", "#1c4aa0", "402 * STAND UP", "402", low="#2456b4")
    t = new(64, 64, "#b8c0c8").noise(3)                                         # a design museum that landed: panels, no two the same
    for y in range(0, 64, 8): t.rect(0, y, 64, 1, "#7c868f"); [(t.rect(x, y, 1, 8, "#8a949c"), t.rect(x + 2, y + 3, 2, 1, "#ffffff", GLOW + 40) if t.r.random() < .3 else None) for x in range((y // 8 % 2) * 6, 64, 12)]
    out(t, "ddp")
    t = new(64, 64, "#141c2c").noise(3)                                         # the tallest one, tapering, with a seam of light
    for x in range(0, 64, 4): t.rect(x, 0, 1, 64, "#8a98a8")
    for y in range(0, 64, 6): t.rect(0, y, 64, 1, "#4a5a6c"); [t.rect(x + 1, y + 2, 3, 3, "#cfe4ff", GLOW + 60) for x in range(0, 64, 4) if t.r.random() < .3]
    t.rect(30, 0, 4, 64, "#cfe8ff", GLOW + 20); out(t, "lotte")
    t = new(64, 64, "#3a4450")                                                  # thousands of padlocks, and what is left of a fence
    for _ in range(170): x, y = t.r.integers(0, 60), t.r.integers(0, 58); c = ["#e83a5a", "#f0c83a", "#38a8ff", "#e8e8e8", "#58c878", "#ff8ac0", "#c89a4a"][t.r.integers(7)]; t.rect(x + 1, y, 3, 2, "#c8ccd4"); t.rect(x, y + 2, 5, 4, c); t.rect(x, y + 5, 5, 1, "#000000", mix=.4)
    out(t, "lovelocks")
    neon("handsign", 128, 16, "#1c1030", [("MOSTLY PARKING", 5, "#ffe83a", 1)]); neon("tentsign", 64, 16, "#c8481c", [("SOJU TENT", 5, "#fff0d0", 1)]);
    blob("ginkgo", ["#f0c02a", "#e8a81c", "#f8d84a", "#d89a18", "#c8b03a"], .9, 1.05, 84, 4.8)


CITIES = [("lisbon", lisbon), ("pittsburgh", pittsburgh), ("kigali", kigali), ("seoul", seoul)]


def build(only=()):
    for k, (name, fn) in enumerate(CITIES):
        cities_tex._seed[0] = 3000 + 200 * k
        if not only or name in only: fn()


if __name__ == "__main__": build(sys.argv[1:])
