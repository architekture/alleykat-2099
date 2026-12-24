"""Textures for the six cities of the second tour. Imported by make_textures.py, after cities_tex.py. Each city owns a run of numbers:
city j (Melbourne = 0 ... Warsaw = 5) has sign_66+6j.., mural_30+3j.., street_81+10j.. and ad_18+2j, 19+2j (see scripts/level_*.gd)."""
import numpy as np
from texlib import Tex
from cities_tex import GLOW, LIT, out, new, shop, win, signs, murals, ads, streets, bus, blob, neon

def graffiti(name, first, words, door):
    """A laneway wall: brick you can no longer see under twenty years of paint"""
    t = new(128, 64, "#4a3430").noise(8); t.a[np.arange(64) % 4 == 0, :, :3] *= .82; c = ["#ff4a8a", "#38e8d8", "#ffd83a", "#8a5af0", "#ff7a2a", "#5ae05a", "#f0f0f0", "#2a6af0"]
    for k in range(26): x, y = t.r.integers(0, 128), t.r.integers(4, 58); t.circle(x, y, t.r.uniform(3, 12), c[t.r.integers(8)], t.r.choice([0, 0, 3]))
    for k in range(18): x, y = t.r.integers(0, 120), t.r.integers(4, 60); t.line(x, y, x + t.r.integers(-22, 22), y + t.r.integers(-14, 14), c[t.r.integers(8)], t.r.integers(1, 4))
    for i, w in enumerate(words): x, y = (24, 104)[i], (12, 26)[(i + first) % 2]; [t.text(w, x + dx, y + dy, "#14101c", 2, center=True) for dx in (-2, 0, 2) for dy in (-2, 0, 2)]; t.text(w, x, y, c[(first + i * 3) % 8], 2, center=True)
    if door: t.rect(50, 24, 26, 40, "#241c1a"); t.rect(53, 28, 20, 20, "#ffcf86", GLOW + 40); t.rect(53, 40, 20, 2, "#241c1a", 255); t.rect(38, 14, 50, 9, "#14101c"); t.text("ESPRESSO", 63, 15, "#ffe06a", alpha=GLOW, center=True)
    else: t.rect(86, 36, 34, 28, "#8a8e94"); [t.rect(86, y, 34, 1, "#5a5e64") for y in range(36, 64, 3)]; t.circle(100, 50, 9, c[first % 8], 6)
    t.noise(6); out(t, name)

# ---------------------------------------------------------------- Melbourne
def melbourne():
    lace = lambda t: [(t.rect(0, y + 21, 64, 2, "#f0ece0", 255), [t.rect(x, y + 23, 1, 6, "#f0ece0", 255) for x in range(0, 64, 3)], t.rect(0, y + 29, 64, 1, "#f0ece0", 255), [t.circle(x, y + 3, 2.4, "#f0ece0", 1, 255) for x in range(2, 64, 6)], t.rect(0, y, 64, 2, "#5a7a6a", 255), [t.rect(x, y, 1, 32, "#f0ece0", 255) for x in (0, 31, 63)]) for y in (0, 32)]
    win("f_terrace", "#c8a888", "#f0ece0", "#2a3038", 4, 2, 8, 19, .35, extra=lace)
    win("f_boom", "#c0a070", "#e8d4a8", "#2c3038", 4, 2, 7, 18, .35, arch=True, band="#e4cc98")                # gold-rush money
    win("f_wool", "#8a4a38", "#d8c8b0", "#28323a", 3, 2, 11, 17, .3, brick=True, band="#c8b898", sash=True)
    win("f_lane", "#5a4038", "#3a3432", "#28303a", 3, 2, 8, 13, .35, brick=True, extra=lambda t: [t.line(t.r.integers(0, 64), t.r.integers(0, 64), t.r.integers(0, 64), t.r.integers(0, 64), c, 2, 255) for c in ("#ff4a8a", "#38e8d8", "#ffd83a", "#8a5af0", "#f0f0f0")])
    shop("s_mel1", "#2a2c30", "#17171c", "FLAT WHITE ONLY", "#ffdca0", alt="#3a3c44"); shop("s_mel2", "#c8b898", "#2a6a4a", "PIE SHOP * EST. 1880", "#ffe0a8"); shop("s_mel3", "#e0d8c8", "#d8a02a", "BRUNCH TIL LATE", "#fff0d0")
    shop("s_mel4", "#4a2a2a", "#7a1c24", "THE DROP BEAR HOTEL", "#ffb868", style="shutters"); shop("s_mel5", "#3a5a6a", "#e8e0d0", "SOUVLAKI + LAMINGTONS", "#ffe6b0"); shop("s_mel6", "#b8885a", "#3a4a8a", "FOOTY TIPS + VINYL", "#d8f0ff")
    graffiti("s_lane1", 0, ("NEK", "YEAH"), True); graffiti("s_lane2", 1, ("OI", "NAH"), False); graffiti("s_lane3", 5, ("MOO", "RAT"), True)
    signs(66, [("PIES", "#ffb03a"), ("TRAMS", "#a8ff48"), ("LANEWAY/BAR", "#ff5ac8"), ("SMASHED/AVO", "#38ffb0"), ("COFFEE", "#ffe83a"), ("DIM SIMS", "#ff4a3a")])
    murals(30, [("NED", "SAYS G'DAY", "#1c4a5a", "#e8a83a", "#f4f0d8"), ("NOT", "SYDNEY", "#5a2a6a", "#38c8b8", "#ffe45a"), ("SWOOP", "SEASON", "#2a2c3c", "#e8e8f0", "#ff7a3a")])
    streets(81, ["VICTORIA", "ELIZABETH", "COLLINS ST", "HOSIER LN", "FLINDERS", "ST KILDA", "DOMAIN RD", "ESPLANADE", "SWANSTON", "SOUTHBANK"], "#f0f0ea", "#1a3a6a", "#1a3a6a", 160)
    t = new(128, 32, "#f0ede0").noise(4); t.rect(0, 4, 128, 13, "#1c2834"); [t.rect(x, 4, 3, 13, "#f0ede0") for x in range(0, 128, 18)]; [t.rect(x, 6, 12, 9, "#ffe0a0", GLOW + 60) for x in (22, 58, 94)]; t.rect(0, 18, 128, 14, "#1c7a3c"); t.rect(0, 17, 128, 2, "#f0c82a"); t.text("96 ST KILDA-ISH", 64, 22, "#ffffff", center=True); out(t, "bus_side_mel")
    t = new(64, 64, "#f0ede0").noise(4); t.rect(4, 13, 56, 28, "#1c2834"); t.rect(31, 13, 2, 28, "#f0ede0"); t.rect(12, 2, 40, 10, "#101010"); t.text("96", 32, 4, "#ffa020", alpha=GLOW, center=True); t.rect(0, 44, 64, 20, "#1c7a3c"); t.rect(0, 43, 64, 2, "#f0c82a"); t.circle(32, 53, 4, "#fff4d0", alpha=GLOW); t.rect(4, 51, 9, 5, "#fff4d0", GLOW); t.rect(51, 51, 9, 5, "#fff4d0", GLOW); out(t, "bus_front_mel")
    t = new(64, 128, "#d8a848").noise(6)                                        # the station: ochre and brick red
    for y in (0, 44, 84): t.rect(0, y, 64, 5, "#a8543a"); t.rect(0, y + 5, 64, 1, "#5a3020")
    for x in (6, 36): t.rect(x, 56, 22, 28, "#4a2e22"); t.circle(x + 11, 58, 11, "#4a2e22"); t.rect(x + 3, 58, 16, 24, "#ffd890", GLOW + 50); t.circle(x + 11, 59, 8, "#ffd890", alpha=GLOW + 50); t.rect(x + 10, 50, 2, 34, "#4a2e22", 255); t.rect(x, 90, 22, 34, "#4a2e22"); t.rect(x + 3, 94, 16, 26, "#ffcf86", GLOW + 40); t.rect(x + 10, 94, 2, 26, "#4a2e22", 255)
    for x in (4, 19, 34, 49): t.rect(x, 12, 11, 26, "#4a2e22"); t.rect(x + 2, 14, 7, 22, "#ffd890" if x % 2 else "#2a3038", GLOW + 60 if x % 2 else 255)
    [t.rect(x, 0, 3, 128, "#c08838") for x in (0, 31, 61)]; out(t, "flinders")
    t = new(64, 64, "#b89a78").noise(6)                                         # pinwheel tiles
    for x in range(0, 64, 16):
        for y in range(0, 64, 16):
            c = ["#8a8e98", "#c8a880", "#5a5e68", "#d8c0a0", "#a87a5a"]; [t.line(x + k, y, x + 15, y + 15 - k, c[t.r.integers(5)], 2) for k in range(0, 16, 2)]; t.line(x, y, x + 15, y + 15, "#3a3a40", 1); t.line(x, y + 15, x + 8, y, "#3a3a40", 1)
    [t.rect(t.r.integers(0, 58), t.r.integers(0, 58), 5, 5, "#ffd890", GLOW + 40) for _ in range(7)]; out(t, "fedsq")
    t = new(64, 64, "#8a929c").noise(5); [t.rect(0, y, 64, 7, "#3c444e") for y in range(4, 64, 16)]; [t.rect(x, y, 6, 5, "#ffe8b0", GLOW + 40) for y in range(5, 64, 16) for x in range(4, 64, 14)]; [t.rect(x, 0, 2, 64, "#d8dce0") for x in range(0, 64, 21)]; out(t, "mcg")
    t = new(128, 128, "#f4e4b8").noise(4)                                       # somebody decided this should be the entrance
    for x in (36, 92): t.circle(x, 44, 17, "#ffffff"); t.circle(x, 44, 17, "#8a2a1c", 15); t.circle(x + 2, 46, 9, "#2a7ac8"); t.circle(x + 2, 46, 5, "#101018"); t.circle(x - 1, 42, 2.4, "#ffffff", alpha=GLOW); t.line(x - 17, 24, x + 14, 18 if x < 64 else 30, "#8a2a1c", 5)
    for x in (18, 110): t.circle(x, 74, 13, "#f0886a")
    t.circle(64, 66, 10, "#e8a87a"); t.circle(64, 64, 8, "#f4c89a"); t.rect(8, 88, 112, 40, "#c2271f"); t.rect(12, 92, 104, 10, "#fffbe8", GLOW + 80); [t.rect(x, 92, 1, 10, "#a89c80", 255) for x in range(20, 116, 9)]; t.rect(24, 102, 80, 26, "#1c0c10"); out(t, "lunaface")
    neon("lunasign", 128, 16, "#c2271f", [("LUNATIC PARK", 5, "#ffe83a", 1)], "#ffe83a"); neon("vicmarket", 128, 16, "#e8e0cc", [("QUEEN VIC MARKET", 5, "#1a3a6a", 1)])
    neon("heatclock", 64, 32, "#17171c", [("11:58", 4, "#ff3a2a", 2), ("41C AGAIN", 22, "#ffffff", 1)], "#ff3a2a")
    neon("flindersign", 128, 16, "#5a2a1c", [("FLINDERS ST STATION", 5, "#ffe0a0", 1)])

# ---------------------------------------------------------------- Jakarta
def jakarta():
    ac = lambda t: [(t.rect(x, y, 7, 4, "#e4e4e0", 255), t.rect(x + 1, y + 1, 3, 2, "#7a7a7a", 255)) for x, y in ((23, 20), (54, 21), (22, 52), (55, 52))]
    win("f_ruko", "#d8cdb8", "#a89c88", "#2c3844", 2, 2, 17, 13, .5, band="#b8a890", extra=ac)
    win("f_kampung", "#c8b8a0", "#6a5a48", "#2a2c30", 3, 2, 9, 12, .5, extra=lambda t: [t.line(0, 28 + k, 64, 26 + k, "#1c1a1c", 1, 255) for k in (0, 32)] + [t.rect(x, 28 + (x % 5) + k, 5, 7, c, 255) for k in (0, 32) for x, c in ((4, "#e85a4a"), (15, "#38a8c8"), (29, "#f0e8d8"), (44, "#e8b83a"), (54, "#7a5ab8"))])      # washing
    win("f_menara", "#3a5a78", "#5a86a8", "#1c3048", 5, 4, 10, 13, .4)
    win("f_batavia", "#f0e8d8", "#2a5a42", "#2a2c30", 3, 2, 8, 19, .3, shut="#2a5a42", band="#d8ccb8")
    shop("s_jkt1", "#c8a078", "#c2271f", "NASI PADANG SEDERHANA", "#ffe0a0", style="open"); shop("s_jkt2", "#5a8a7a", "#e8c83a", "INDOMIE 24 JAM", "#ffe6a0", style="open"); shop("s_jkt3", "#d8d0c0", "#2a6ac8", "PULSA * TOKEN * ATM", "#d8f0ff")
    shop("s_jkt4", "#6a4a38", "#4a2a1c", "KOPI TUBRUK", "#ffc880"); shop("s_jkt5", "#a8483a", "#e8b83a", "BAKSO GRANAT", "#ffe0b0", style="open"); shop("s_jkt6", "#3a2a4a", "#e83a8a", "KARAOKE + PIJAT", "#ff9ad0", style="shutters")
    signs(72, [("BAKSO", "#ffb03a"), ("SATE", "#ff4a3a"), ("ES TEH", "#38e8ff"), ("INDOMIE", "#ffe83a"), ("KARAOKE", "#ff5ac8"), ("BENGKEL/24 JAM", "#a8ff48")])
    murals(33, [("MACET", "LAGI, BOS", "#c2371f", "#f0a83a", "#fff0c8"), ("ONDEL", "ONDEL", "#1a5a7a", "#e85a8a", "#ffe45a"), ("SABAR", "INI UJIAN", "#2a5a3a", "#e8c83a", "#f4f0d8")])
    streets(91, ["SENAYAN", "SUDIRMAN", "MERDEKA S", "GAMBIR", "MERDEKA U", "HYM WURUK", "KOTA TUA", "PINTU AIR", "PELABUHAN", "THAMRIN"], "#1a5a3a", "#ffffff", "#ffffff", 130)
    bus("jkt", "#2a62c8", "#f0f4f8", "TRANS-JKT * SABAR YA", "1 KOTA", ink="#1a3a8a")
    t = new(64, 64, "#9a7a68").noise(9); t.a[:, np.arange(64) % 4 == 0, :3] *= .75; t.a[:, np.arange(64) % 4 == 2, :3] *= 1.1
    for c in ("#a85a3a", "#7a8a92", "#8a4a34", "#6a7a80"): x, y = t.r.integers(0, 40), t.r.integers(0, 40); t.rect(x, y, 22, 18, c, mix=.6)
    [t.rect(0, y, 64, 1, "#4a3a34") for y in (0, 32)]; out(t, "tinroof")
    t = new(64, 64, "#e8ecee").noise(4)                                         # the mosque: marble and long steel screens
    for x in range(0, 64, 8): t.rect(x + 2, 6, 5, 50, "#8a98a4"); [t.rect(x + 2, y, 5, 1, "#dce4e8") for y in range(8, 56, 4)]; t.rect(x + 3, 22, 3, 24, "#ffe0a0", GLOW + 60)
    t.rect(0, 0, 64, 5, "#ffffff"); t.rect(0, 57, 64, 7, "#c8d0d4"); out(t, "istiqlal")
    t = new(64, 64, "#e4e8ec").noise(3)
    for y in range(0, 64, 8): t.rect(0, y + 2, 64, 5, "#2a5a8a"); [t.rect(x, y + 3, 5, 3, "#ffe0a0", GLOW + 60) for x in range(0, 64, 9) if t.r.random() < .35]
    out(t, "wisma")
    t = new(32, 32, "#7a2a1c").noise(5)                                         # batik
    for x in range(0, 32, 8):
        for y in range(0, 32, 8): t.circle(x + 4, y + 4, 3.4, "#e8b84a", 2); t.circle(x + 4, y + 4, 1, "#f4e8c8"); t.rect(x, y, 1, 1, "#f4e8c8")
    out(t, "batik")
    for name, skin, dark in (("ondel_a", "#c83020", "#ffffff"), ("ondel_b", "#f4ece0", "#c83020")):
        t = new(32, 32, skin).noise(3); [(t.circle(x, 13, 4.4, "#ffffff"), t.circle(x, 13, 2, "#101018"), t.line(x - 5, 6 if x < 16 else 8, x + 4, 8 if x < 16 else 6, "#101018", 2)) for x in (9, 23)]; t.rect(14, 14, 4, 7, dark); t.rect(8, 24, 16, 4, "#101018" if name[-1] == "a" else "#c83020"); t.rect(10, 25, 12, 1, "#ffffff")
        if name[-1] == "a": t.rect(6, 21, 20, 2, "#101018")
        out(t, name)
    neon("bajajback", 32, 16, "#2a6ac8", [("SABAR", 5, "#ffffff", 1)])
    neon("warung", 64, 16, "#e8c83a", [("SOTO AYAM", 5, "#c2271f", 1)]); neon("paifang", 64, 16, "#8a1c14", [("GLODOK", 5, "#ffe06a", 1)], "#ffe06a")

# ---------------------------------------------------------------- Mexico City
def cdmx():
    win("f_porfir", "#b8a48c", "#e0d4bc", "#2c3038", 3, 2, 9, 21, .35, balcony="#1c1a1c", band="#d0c0a4")
    win("f_vecindad", "#f0ece4", "#fff8e8", "#2a2c30", 2, 2, 10, 15, .4, balcony="#2a2a2e", band="#e0d8cc")
    win("f_roma", "#d8c8b0", "#8a4a3a", "#2c3844", 3, 2, 12, 12, .4, arch=True, band="#b08a6a")
    win("f_espejo", "#8a7a6a", "#a89478", "#4a4030", 4, 4, 14, 14, .35)
    shop("s_mex1", "#f0e0c8", "#e83a2a", "TACOS EL TROMPO", "#ffe0a0", style="open"); shop("s_mex2", "#4a8a6a", "#e84a8a", "PULQUERIA LA RISA", "#ffd0a0"); shop("s_mex3", "#f0c83a", "#2a6a3a", "TORTILLERIA LUPITA", "#fff0c0")
    shop("s_mex4", "#2a5a9a", "#f0e8d8", "ABARROTES DON BETO", "#e0f0ff"); shop("s_mex5", "#c83a6a", "#f0c83a", "MASCARAS + LUCHA", "#ffe6b0"); shop("s_mex6", "#8a4a2a", "#e87a2a", "MEZCAL * PAN DULCE", "#ffc880", style="arches")
    signs(78, [("TACOS", "#ff7a2a"), ("AL PASTOR", "#ff4a3a"), ("LUCHA", "#38e8ff"), ("PULQUE", "#a8ff48"), ("CERVEZA/FRIA", "#ffe83a"), ("MARIACHI/24 HRS", "#ff5ac8")])
    murals(36, [("VIVA", "LA CHILANGA", "#1a6a4a", "#e83a3a", "#f8f0d8"), ("CATRINA", "TE CUIDA", "#3a1a4a", "#f07a2a", "#f8e8d0"), ("AXOLOTL", "POWER", "#1a5a6a", "#f090b8", "#ffe0f0")])
    streets(101, ["REFORMA", "BUCARELI", "AV JUAREZ", "MADERO", "PINO SUARZ", "ALV OBREGN", "INSURGENTS", "COYOACAN", "EJE CENTRL", "XOCHIMILCO"], "#d81a6a", "#ffffff", "#ffffff", 130)
    t = new(128, 32, "#c82020").noise(5); t.rect(0, 4, 128, 13, "#1c2834"); [t.rect(x, 4, 2, 13, "#c82020") for x in range(0, 128, 14)]; [t.rect(x, 6, 9, 9, "#ffe0a0", GLOW + 60) for x in (16, 44, 86, 100)]; t.rect(61, 0, 7, 32, "#24242a"); [t.rect(x, 0, 1, 32, "#4a4a52") for x in (62, 64, 66)]; t.rect(0, 19, 128, 1, "#f0ece0"); t.text("METRO", 28, 23, "#ffffff", center=True); t.text("BUSOTE", 98, 23, "#ffffff", center=True); out(t, "bus_side_mex")
    t = new(64, 64, "#c82020").noise(5); t.rect(4, 14, 56, 28, "#1c2834"); t.rect(6, 3, 52, 9, "#101010"); t.text("INDIOS V", 32, 4, "#ffa020", alpha=GLOW, center=True); t.rect(0, 46, 64, 2, "#f0ece0"); t.rect(4, 51, 9, 6, "#fff4d0", GLOW); t.rect(51, 51, 9, 6, "#fff4d0", GLOW); out(t, "bus_front_mex")
    t = new(64, 64, "#7a3a34").noise(9)                                         # tezontle: red volcanic stone under pale window frames
    for y in range(0, 64, 8): t.rect(0, y, 64, 1, "#5a2a28"); [t.rect(x, y, 1, 8, "#5a2a28") for x in range((y // 8 % 2) * 5, 64, 11)]
    for x in (10, 42): t.rect(x, 16, 14, 32, "#e0d4b8"); t.rect(x + 3, 20, 8, 26, "#2c2c34"); t.rect(x + 3, 24, 8, 14, "#ffd890", GLOW + 60)
    t.rect(0, 0, 64, 4, "#e0d4b8"); t.rect(0, 58, 64, 6, "#b8a88c"); out(t, "tezontle")
    t = new(128, 128, "#c8b890").noise(7)                                       # the library: a whole cosmology in pebbles
    for cx, cy, r, c in ((64, 40, 26, "#3a6a8a"), (64, 40, 18, "#c8683a"), (64, 40, 10, "#e8c868"), (22, 96, 15, "#8a3a2a"), (106, 96, 15, "#2a5a5a"), (22, 96, 8, "#e8d8a8"), (106, 96, 8, "#e8d8a8")): t.circle(cx, cy, r, c)
    for k in range(210): x, y = t.r.integers(0, 126), t.r.integers(0, 126); t.rect(x, y, t.r.integers(2, 9), t.r.integers(2, 5), ["#3a6a8a", "#8a3a2a", "#e8d8a8", "#5a7a4a", "#c8683a", "#2a2c34"][t.r.integers(6)])
    for x in range(48, 82, 6): t.rect(x, 74, 3, 50, "#e8d8a8"); t.rect(x, 74, 3, 3, "#8a3a2a")
    t.noise(6); out(t, "unam")
    t = new(64, 64, "#c8ccd8").noise(3)                                         # sixteen thousand hexagons, or close
    for y in range(0, 64, 8): [(t.circle(x + (y // 8 % 2) * 4, y + 4, 4, ["#e8ecf8", "#a8b0c4", "#d8c8d8", "#b8c8d8"][t.r.integers(4)]), t.circle(x + (y // 8 % 2) * 4, y + 4, 4, "#7a8298", 3.2)) for x in range(0, 68, 8)]
    out(t, "hexes")
    t = new(64, 128, "#b0a48c").noise(7)                                        # cathedral bay
    t.rect(14, 66, 36, 62, "#d8ccb0"); t.rect(20, 80, 24, 48, "#3a2820"); t.circle(32, 81, 12, "#3a2820"); t.rect(31, 72, 2, 56, "#1c1410"); t.rect(20, 14, 24, 34, "#d8ccb0"); t.rect(24, 18, 16, 28, "#ffd890", GLOW + 60)
    for x in (2, 56): t.rect(x, 0, 6, 128, "#e0d8c0"); t.rect(x + 6 if x < 30 else x - 1, 0, 1, 128, "#7a7060")
    [t.rect(0, y, 64, 4, "#e0d8c0") for y in (0, 56)]; out(t, "catmex")
    t = new(64, 32, "#ffffff", 0)                                               # papel picado
    for i, c in enumerate(("#ff3a8a", "#38c8e8", "#ffd83a", "#5ae05a")):
        x = i * 16; t.rect(x + 1, 2, 14, 24, c, 255); [t.rect(x + 1 + k * 3, 26, 2, 3, c, 255) for k in range(5)]; [t.rect(x + a, b, 2, 2, "#000000", 0) for a, b in ((4, 6), (10, 6), (7, 10), (4, 15), (10, 15), (7, 20), (3, 20), (11, 20))]
    t.rect(0, 0, 64, 2, "#f0f0e8", 255); out(t, "papel")
    blob("jacaranda", ["#9a7ae0", "#b094f0", "#7a5ac8", "#c8b0ff"], 1.05, .9, 90, 5.5)
    t = new(64, 64, "#3a5ad0").noise(5); t.rect(0, 52, 64, 12, "#a83a2a"); t.rect(0, 0, 64, 5, "#a83a2a")   # the blue house
    for x in (8, 38): t.rect(x, 16, 18, 30, "#a83a2a"); t.rect(x + 3, 19, 12, 25, "#2a6a3a"); t.rect(x + 5, 21, 8, 20, "#ffd890", GLOW + 60); t.rect(x + 8, 19, 2, 25, "#2a6a3a", 255)
    out(t, "casaazul")
    neon("casasign", 64, 16, "#3a5ad0", [("CASA AZUL", 5, "#ffffff", 1)])
    for i, w in enumerate(("LUPITA", "DON CHUY", "LA GUERA")):
        t = new(128, 32, ["#e83a6a", "#2a8ac8", "#f0a82a"][i]); [t.circle(x, 6 + (x // 8 % 2) * 3, 5, ["#ffe83a", "#ff6ab0", "#58e070", "#ffffff"][(x // 8 + i) % 4]) for x in range(0, 132, 8)]; [t.circle(x, 6 + (x // 8 % 2) * 3, 2, "#c82a2a") for x in range(0, 132, 8)]; t.text(w, 64, 15, "#ffffff", 2, GLOW + 90, True); out(t, "barca_%d" % i)

# ---------------------------------------------------------------- Paris
def paris():
    win("f_haussmann", "#dccdae", "#efe4cc", "#2c3440", 3, 2, 8, 21, .35, balcony="#1c1c22", band="#efe4cc")
    win("f_faubourg", "#cfc4ac", "#e8dfc8", "#2a3038", 3, 2, 8, 18, .35, shut="#e8e4d8", band="#bdb196")
    win("f_brique", "#b07a5c", "#ece0c8", "#2c3440", 3, 2, 10, 18, .35, brick=True, band="#e0d4b8", arch=True)
    shop("s_par1", "#7a1c24", "#8a1c24", "BISTRO DE L'EXCES", "#ffcf86", alt="#f4ecd8"); shop("s_par2", "#d8b878", "#2a4a6a", "BOULANGERIE", "#ffe0a0"); shop("s_par3", "#1c3a2c", "#1c4a34", "TABAC * LOTO * PMU", "#ffd890", style="shutters")
    shop("s_par4", "#2a3a5a", "#c8a03a", "FROMAGERIE DU PNEU", "#fff0c0"); shop("s_par5", "#1c1c22", "#17171c", "LIBRAIRIE FERMEE", "#ffdca0", alt="#2c2c34"); shop("s_par6", "#8a2a4a", "#f0e8d8", "CAFE DES FREINS", "#ffcf86")
    signs(84, [("TABAC", "#ff4a3a"), ("HOTEL", "#ffe08a"), ("PHARMACIE", "#38ff6a"), ("CAVE A/VIN", "#ff5a8a"), ("CREPES", "#ffb03a"), ("CABARET", "#ff5ac8")])
    murals(39, [("NON", "MERCI", "#1c2a5a", "#e8e4d8", "#e83a3a"), ("GREVE", "SANS FIN", "#8a1c24", "#e8b83a", "#f8ecd0"), ("LIBERTE", "PIGNON FIXE", "#2a4a5a", "#f07a9a", "#f8f0d8")])
    streets(111, ["CLICHY", "OPERA", "HAUSSMANN", "ETOILE", "CHP ELYSEE", "CONCORDE", "RIVOLI", "PONT NEUF", "QUAI", "GRENELLE"], "#1c3a8a", "#ffffff", "#2a7a4a", 150)
    bus("par", "#eef0ec", "#3ab8a0", "69 BASTILLE-OU-PAS", "69", ink="#17323a")
    t = new(64, 64, "#78828e").noise(6); [t.rect(x, 0, 1, 64, "#5a6470") for x in range(0, 64, 10)]; [t.rect(x + 1, 0, 1, 64, "#98a4b0") for x in range(0, 64, 10)]; [t.rect(0, y, 64, 1, "#5a6470") for y in (0, 32)]; out(t, "zinc")
    t = new(64, 32, "#78828e").noise(5); [t.rect(x, 0, 1, 32, "#5a6470") for x in range(0, 64, 10)]                     # attic storey: little windows in the zinc
    for x in (8, 40): t.rect(x, 6, 16, 26, "#dccdae"); t.rect(x + 3, 10, 10, 20, "#ffd890" if x < 20 else "#2c3440", GLOW + 50 if x < 20 else 255); t.rect(x + 7, 10, 1, 20, "#dccdae", 255); t.rect(x - 1, 4, 18, 3, "#efe4cc")
    out(t, "attic")
    t = new(128, 128, "#d0c4a8").noise(6)                                       # Notre-Dame, west front
    for x in (8, 48, 88): w = 32; t.rect(x, 88, w, 40, "#a89c80"); t.circle(x + w / 2, 90, w / 2, "#a89c80"); t.circle(x + w / 2, 91, w / 2 - 5, "#5a4a38"); t.rect(x + 5, 91, w - 10, 37, "#5a4a38"); t.rect(x + w // 2 - 1, 80, 2, 48, "#d0c4a8")
    t.rect(0, 70, 128, 8, "#b8ac90"); [t.rect(x, 70, 3, 8, "#6a5e4c") for x in range(3, 128, 6)]; t.circle(64, 48, 17, "#a89c80"); t.circle(64, 48, 14, "#3a4a8a", alpha=GLOW + 60); [t.line(64, 48, 64 + 14 * np.cos(a), 48 + 14 * np.sin(a), "#d0c4a8", 1, 255) for a in np.arange(12) * .5236]; t.circle(64, 48, 4, "#e85a6a", alpha=GLOW + 60)
    for x in (14, 98): t.rect(x, 38, 16, 28, "#5a4a38"); t.rect(x + 7, 38, 2, 28, "#d0c4a8"); t.circle(x + 8, 38, 8, "#5a4a38")
    t.rect(0, 8, 128, 20, "#b8ac90"); [t.rect(x, 10, 3, 16, "#5a4e3c") for x in range(3, 128, 7)]; [t.rect(x, 0, 4, 128, "#e4dac0") for x in (0, 42, 82, 124)]; out(t, "notredame")
    t = new(64, 64, "#e8ecf0").noise(3)                                         # everything the plumber usually hides
    for x, c in ((4, "#2a6ac8"), (14, "#2a6ac8"), (24, "#2a9a5a"), (36, "#e8c02a"), (44, "#e8c02a"), (54, "#c82a2a")): t.rect(x, 0, 6, 64, c); t.rect(x + 1, 0, 1, 64, "#ffffff", mix=.4); [t.rect(x - 1, y, 8, 2, "#d8dce4") for y in (10, 42)]
    [t.rect(0, y, 64, 3, "#f4f6f8") for y in (0, 21, 43)]; [t.line(k, 0, k + 21, 21, "#c0c8d0", 1) for k in range(-20, 64, 21)]; [t.rect(x, y, 5, 8, "#ffe0a0", GLOW + 50) for x, y in ((31, 28), (0, 50), (49, 6))]; out(t, "pompidou")
    t = new(64, 128, "#e0d2b0").noise(6)                                        # Garnier: columns, busts, gilt
    for x in (0, 32): t.rect(x + 6, 78, 20, 50, "#4a3a2c"); t.circle(x + 16, 80, 10, "#4a3a2c"); t.rect(x + 9, 84, 14, 40, "#ffcf86", GLOW + 40); t.rect(x + 8, 26, 16, 40, "#4a3a2c"); t.rect(x + 10, 28, 12, 36, "#ffd890", GLOW + 40); [t.rect(k, 22, 4, 48, "#f4ead0") for k in (x + 1, x + 27)]; t.circle(x + 16, 30, 4, "#d8a83a")
    t.rect(0, 0, 64, 4, "#d8a83a"); t.rect(0, 14, 64, 5, "#d8a83a"); t.rect(0, 70, 64, 4, "#c4b490"); out(t, "garnier")
    t = new(128, 64, "#c81c20").noise(4); t.text("MOULIN", 64, 6, "#ffe08a", 2, GLOW, True); t.text("ROUILLE", 64, 24, "#ffe08a", 2, GLOW, True); t.rect(0, 44, 128, 20, "#4a0c10"); [t.rect(x, 48, 12, 16, "#ffcf86", GLOW + 40) for x in range(6, 128, 18)]; t.rect(0, 41, 128, 2, "#ffe08a", GLOW); out(t, "moulin")
    neon("metropo", 64, 16, "#1c4a34", [("METROPOLIT", 5, "#ffe08a", 1)]); t = new(32, 64, "#1c3a2c").noise(3); t.rect(3, 12, 26, 44, "#f0e0b8", GLOW + 60); t.text("CAN", 16, 18, "#c2271f", center=True); t.text("CAN", 16, 28, "#c2271f", center=True); t.circle(16, 45, 7, "#2a4a8a"); t.rect(0, 0, 32, 8, "#2a5a42"); out(t, "morris")

# ---------------------------------------------------------------- New York
def nyc():
    esc = lambda t: [(t.rect(16, y + 22, 34, 2, "#1c1a1e", 255), [t.rect(x, y + 14, 1, 8, "#1c1a1e", 255) for x in range(16, 50, 4)], t.rect(16, y + 14, 34, 1, "#1c1a1e", 255), t.line(20, y + 22, 40, y - 8, "#1c1a1e", 2, 255)) for y in (8, 40)]
    win("f_brownstone", "#6a4234", "#8a5a48", "#28303a", 3, 2, 9, 19, .35, band="#8a5a48", sash=True)
    win("f_tenement", "#9a4838", "#e0d0b8", "#2a3038", 3, 2, 9, 17, .35, brick=True, band="#d0c0a4", extra=esc)
    win("f_limestone", "#c0b8a4", "#d8d0bc", "#2c3440", 4, 2, 8, 18, .4, band="#a89c88")
    win("f_setback", "#a8a090", "#c8c0b0", "#38424e", 4, 4, 6, 12, .45)
    shop("s_nyc1", "#c8b030", "#c8281c", "BODEGA * CAT INSIDE", "#fff0b0"); shop("s_nyc2", "#c2271f", "#2a7a3a", "$1.50 SLICE ($9)", "#ffe0a0", style="open"); shop("s_nyc3", "#e8e0d0", "#2a4a9a", "BAGELS + ATTITUDE", "#fff0d0")
    shop("s_nyc4", "#4a4a52", "#e8c83a", "PAWN * LOANS * REGRET", "#ffe06a"); shop("s_nyc5", "#5a3a2c", "#1c3a2c", "PASTRAMI ON WRY", "#ffdca0"); shop("s_nyc6", "#d87a9a", "#f0f0f0", "NAILS TO THE WALL", "#ffe0f0")
    shop("s_ts1", "#17171c", "#ff3a8a", "TICKETS TICKETS", "#ffe0ff", alt="#38e8ff"); shop("s_ts2", "#1c1c30", "#ffe83a", "I <3 GIFT SHOPS", "#fff0c0", alt="#ff3a3a")
    t = new(128, 64, "#6a4234").noise(8); [t.rect(0, y, 128, 1, "#553228") for y in range(0, 64, 8)]                    # parlour floor
    for x in (46, 88): t.rect(x - 2, 14, 28, 36, "#8a5a48"); t.rect(x, 16, 24, 32, "#ffd890" if x == 46 else "#2a3038", GLOW + 50 if x == 46 else 255); t.rect(x + 11, 16, 2, 32, "#8a5a48", 255); t.rect(x, 31, 24, 1, "#8a5a48", 255)
    t.rect(10, 8, 24, 56, "#8a5a48"); t.rect(0, 0, 128, 4, "#8a5a48"); t.rect(0, 58, 128, 6, "#4a2c22"); out(t, "s_stoop")
    signs(90, [("PIZZA", "#ff4a3a"), ("DELI", "#ffe83a"), ("BAGELS", "#ffb03a"), ("PSYCHIC/$10", "#b05aff"), ("LIQUOR", "#38e8ff"), ("PARKING/LOL", "#a8ff48")])
    murals(42, [("STILL", "NOT MOVING", "#1c2a4a", "#e8c83a", "#f0f0e8"), ("BKLYN", "HAS NOTES", "#8a2a3a", "#38b8c8", "#f8e8c0"), ("HOWDY", "SAID NOBODY", "#2a4a3a", "#f07a5a", "#f8f0d0")])
    streets(121, ["ATLANTIC", "FLATBUSH", "FULTON ST", "BKLYN BRDG", "CANAL ST", "FIFTH AVE", "THE PARK", "59TH ST", "BROADWAY", "42ND ST"], "#1c7a44", "#ffffff", "#ffffff", 140)
    bus("nyc", "#e8ecf0", "#1a5ac0", "M42 * WALKING SPEED", "M42 X")
    for i, (bg, a, b, c, d) in enumerate((("#c81c50", "ALLEY", "KAT", "THE MUSICAL", "#ffe83a"), ("#101c8a", "NO", "FUN", "SPONSORED", "#38e8ff"), ("#e8a81c", "HOT", "SLICE", "$49.99", "#c81c1c"), ("#14141c", "CATS", "AGAIN", "SOLD OUT", "#58ff6a"), ("#5a1c9a", "BUY", "NOW", "REGRETS", "#ff8af0"), ("#e8ecf4", "LOOK", "UP", "TOO LATE", "#c81c50"))):
        t = Tex(64, 64, bg, GLOW + 20, 900 + i).noise(4); [t.line(k, 64, k + 40, 0, d, 5, GLOW + 20) for k in range(-40 + i * 5, 70, 34)]; t.rect(3, 10, 58, 34, bg, GLOW + 20); t.text(a, 32, 11, d if i != 5 else "#c81c50", 2, GLOW, True); t.text(b, 32, 28, "#ffffff" if i != 5 else "#101c8a", 2, GLOW, True); t.rect(0, 50, 64, 11, "#101014", GLOW + 40); t.text(c, 32, 52, "#ffffff", 1, GLOW, True)
        [t.rect(0, y, 64, 1, "#000000", mix=.25) for y in range(0, 64, 3)]; out(t, "ts_%d" % i)
    neon("cyclone", 64, 16, "#c81c20", [("CYCLONIC", 5, "#ffffff", 1)], "#ffe83a")
    neon("ticker", 160, 16, "#101014", [("RENT UP AGAIN * MORE AT 11", 5, "#ffb020", 1)]); neon("yearball", 32, 16, "#101014", [("2099", 5, "#ffe83a", 1)])
    t = new(64, 64, "#c4bcaa").noise(4)                                         # Empire State: limestone ribs, dark panes
    for x in range(0, 64, 8): t.rect(x + 3, 0, 4, 64, "#4a5058"); [t.rect(x + 3, y, 4, 2, "#7a7c7c") for y in range(0, 64, 8)]; [t.rect(x + 3, y + 3, 4, 4, "#ffd890", GLOW + 60) for y in range(0, 64, 8) if t.r.random() < .38]; t.rect(x, 0, 1, 64, "#e4decc")
    out(t, "empire")
    t = new(64, 64, "#c8ccd4").noise(4)                                         # Chrysler crown: sunbursts of triangles
    for r in (62, 48, 34, 20): t.circle(32, 64, r, "#eef2f8"); t.circle(32, 64, r - 3, "#8a929e"); [t.circle(32 - np.cos(a) * (r - 7), 64 - np.sin(a) * (r - 7), 2.6, "#fff0b0", alpha=GLOW) for a in np.arange(.2, 3.1, .34)]
    out(t, "chrysler")
    t = new(64, 64, "#5a5a62").noise(6); t.rect(0, 0, 64, 64, "#c8b48c", mix=.75)                              # Flatiron: rusticated, busy
    for y in range(0, 64, 16): t.rect(0, y, 64, 2, "#e0d0a8"); [t.rect(x, y + 5, 5, 8, "#ffd890" if t.r.random() < .4 else "#2c3440", GLOW + 60) for x in range(3, 64, 10)]; [t.rect(x + 7, y, 2, 16, "#a8946c") for x in range(1, 64, 20)]
    out(t, "flatiron")
    t = new(64, 16, "#c82020").noise(3); [t.rect(0, y, 64, 1, "#8a1010") for y in range(0, 16, 4)]; out(t, "redsteps")
    t = new(64, 64, "#6a6a62").noise(12).noise(8, 5); t.scratches(16, ["#8a8a80", "#4a4a46"], 12); out(t, "schist")

# ---------------------------------------------------------------- Warsaw
def warsaw():
    win("f_kamienica", "#f4f0e8", "#ffffff", "#2c3038", 2, 2, 9, 16, .4, band="#fff8e8", extra=lambda t: [t.rect(x, y, 13, 2, "#d8ccb4", 255) for x in (10, 42) for y in (4, 36)])
    win("f_socreal", "#b8ae98", "#d8d0bc", "#2c3440", 3, 2, 9, 20, .4, band="#cfc6b0")
    win("f_blok", "#c8c4b8", "#e8e4d8", "#34424e", 3, 4, 13, 9, .5, extra=lambda t: [t.rect(0, y, 64, 1, "#8a867c", 255) for y in range(0, 64, 16)] + [t.rect(x, 0, 1, 64, "#8a867c", 255) for x in (0, 21, 42)] + [t.rect(22, y + 9, 20, 6, c, 255) for y, c in ((0, "#d8843a"), (16, "#5a9a8a"), (32, "#d8843a"), (48, "#5a9a8a"))])
    win("f_praga", "#8a4a3a", "#a87a60", "#282c34", 3, 2, 9, 18, .35, brick=True, band="#a87a60", extra=lambda t: [t.rect(t.r.integers(0, 50), t.r.integers(0, 56), t.r.integers(6, 16), t.r.integers(3, 8), "#b8a890", 255, .7) for _ in range(5)])
    shop("s_waw1", "#d8e4e8", "#2a7ac8", "BAR MLECZNY", "#fff8e0"); shop("s_waw2", "#e8c878", "#c8281c", "PIEROGI U BABCI", "#ffe0a0"); shop("s_waw3", "#4a5a4a", "#e8b83a", "ZAPIEKANKI 24H", "#ffdca0", style="open")
    shop("s_waw4", "#c83a3a", "#f0f0f0", "SKLEP NOCNY", "#f0f8ff"); shop("s_waw5", "#3a2a3a", "#6a2a4a", "WODKA + SLEDZIK", "#ffb868", style="shutters"); shop("s_waw6", "#a8a090", "#2a6a5a", "SERWIS ROWEROWY", "#d8f0c8")
    signs(96, [("KINO", "#ff4a8a"), ("BAR", "#38e8ff"), ("KEBAB", "#ffb03a"), ("NOCLEGI", "#a8ff48"), ("DANCING", "#ff5ac8"), ("CEPELIA", "#ffe83a")])
    murals(45, [("PRAGA", "NIE SPI", "#1c3a4a", "#e8a03a", "#f0ece0"), ("SMOK", "TEZ NIE", "#3a5a2a", "#e85a3a", "#f8f0c8"), ("NEON", "MUZEUM", "#2a1c4a", "#38c8e8", "#ff8ad0")])
    streets(131, ["TARGOWA", "PONIATOWSK", "JEROZOLIMS", "JANA PAWLA", "SWIETOKRZY", "KRAKOWSKIE", "STAROWKA", "MARSZALKWS", "NOWY SWIAT", "WISLOSTRDA"], "#1c3a8a", "#ffffff", "#c8281c", 140)
    t = new(128, 32, "#f0c82a").noise(4); t.rect(0, 4, 128, 13, "#1c2834"); [t.rect(x, 4, 3, 13, "#f0c82a") for x in range(0, 128, 18)]; [t.rect(x, 6, 12, 9, "#ffe0a0", GLOW + 60) for x in (22, 58, 94)]; t.rect(0, 18, 128, 14, "#c8281c"); t.text("9 GOCLAWEK, POWOLI", 64, 22, "#ffffff", center=True); out(t, "bus_side_waw")
    t = new(64, 64, "#f0c82a").noise(4); t.rect(4, 13, 56, 28, "#1c2834"); t.rect(12, 2, 40, 10, "#101010"); t.text("9", 32, 4, "#ffa020", alpha=GLOW, center=True); t.rect(0, 44, 64, 20, "#c8281c"); t.circle(32, 53, 4, "#fff4d0", alpha=GLOW); t.rect(4, 51, 9, 5, "#fff4d0", GLOW); t.rect(51, 51, 9, 5, "#fff4d0", GLOW); out(t, "bus_front_waw")
    t = new(64, 64, "#c4b696").noise(5)                                         # a gift nobody could return
    for x in range(0, 64, 8): t.rect(x + 3, 0, 4, 64, "#5a5444"); [t.rect(x + 3, y, 4, 2, "#a8997a") for y in range(0, 64, 8)]; [t.rect(x + 3, y + 3, 4, 4, "#ffd890", GLOW + 60) for y in range(0, 64, 8) if t.r.random() < .42]; t.rect(x, 0, 1, 64, "#e0d4b4")
    out(t, "pkin")
    t = new(64, 64, "#e8e4e0").noise(3)                                         # stadium wrapped in the flag
    for x in range(0, 64, 8): c = ["#d82a30", "#f4f0ec", "#c82028", "#e03a3a"][x // 8 % 4]; t.rect(x, 0, 7, 64, c); t.rect(x + 7, 0, 1, 64, "#4a2a2c"); t.rect(x, 0, 1, 64, "#ffffff", mix=.3)
    [t.rect(0, y, 64, 1, "#5a3a3c", mix=.6) for y in range(0, 64, 16)]; out(t, "narodowy")
    t = new(64, 64, "#c06a4a").noise(5); [(t.rect(x, 12, 12, 26, "#f0e4cc"), t.rect(x + 2, 14, 8, 22, "#ffd890" if x % 3 else "#2c3038", GLOW + 60)) for x in (5, 26, 47)]; t.rect(0, 0, 64, 4, "#f0e4cc"); t.rect(0, 46, 64, 3, "#f0e4cc"); t.rect(0, 58, 64, 6, "#a89c88"); out(t, "zamek")
    neon("kiosk", 32, 16, "#2a6a5a", [("RUCH", 5, "#ffe83a", 1)])
    blob("maple", ["#e8a02a", "#d87a1c", "#f0c04a", "#b8581c", "#c8a83a"], 1., .95, 90, 5.5)
    t = new(128, 64, "#a8a498").noise(6); [t.line(k, 0, k + 14, 64, "#8a867c", 1) for k in range(-10, 128, 24)]; t.text("WWA", 64, 14, "#2a2a30", 3, center=True); t.text("<3 PKP", 64, 44, "#c8281c", center=True); out(t, "beton")

def build():
    ads(18, [("4 SEASONS", "SAME DAY DELIVERY", "#38e8ff", "#102a3a"), ("GOON", "IT COMES IN A BAG", "#ffb03a", "#3a1020"),                       # Melbourne
             ("GO-NGEBUT", "THERE IN 5 MINUTES", "#a8ff48", "#102a1c"), ("KOPI+", "NOW WITH MORE KOPI", "#ffb03a", "#2a1c10"),                   # Jakarta
             ("SALSA", "THE GREEN ONE LIES", "#a8ff48", "#3a1010"), ("LUCHA 99", "THIS SUNDAY! SUNDAY!", "#ff5ac8", "#101c3c"),                   # Mexico City
             ("PARFUM", "EAU DE METRO", "#ffb0e0", "#2a1030"), ("VACANCES", "CLOSED ALL AUGUST", "#ffe83a", "#101c3c"),                           # Paris
             ("BROKER", "FEE FOR THE FEE", "#ff4a4a", "#1c1030"), ("SHOE BOX", "STUDIO * $6900/MO", "#38e8ff", "#101c3c"),                         # New York
             ("PALMA", "IT IS PLASTIC", "#a8ff48", "#102a24"), ("OGORKI", "PICKLES FOR ATHLETES", "#58ff6a", "#1c2a10")])                          # Warsaw
    for fn in (melbourne, jakarta, cdmx, paris, nyc, warsaw): fn()
