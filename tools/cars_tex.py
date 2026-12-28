"""Everything on wheels: car paint, glass, wheels and lamps, and the bus or tram of every city.
Painted at twice the size and halved, like the walls. car_skin() in cities_models.py lays "carpaint" over a body by where each face points."""

import numpy as np

from texlib import rgb
from walls_tex import GLOW, box, cloud, ellipse, mul, new, out, put, run, say, tone

GLASS = "#1c2834"
AMBER = "#ffa020"
DUST = "#8a7a68"

# suffix, style, body, stripe, lower half, line, ink, words on the side, words on the front
COACHES = [
    ("", "bus", "#dfe3e6", "#2458b8", None, "#d02c2c", "#ffffff", "CAP CITY", "99 DRAG"),
    ("_t", "bus", "#f0ece0", "#e8782a", None, "#f4c542", "#ffffff", "SUN LINE", "4 SPDWY"),
    ("_sf", "tram", "#e8dcb8", "#1f5a3a", "#1f5a3a", "#c8a03a", "#e8c860", "F MARKET", "F LINE"),
    ("_mtl", "bus", "#e8ecf0", "#1a86d0", None, None, "#ffffff", "99 DE LA MONTAGNE", "11 MONT"),
    ("_sea", "bus", "#e8e4d0", "#1c6a5a", "#2a8a78", None, "#ffffff", "RAPID-ISH RIDE", "44 WET"),
    ("_tyo", "bus", "#e8ecea", "#3a9a5a", None, None, "#ffffff", "TOKYO METRO-ISH", "SHIBUYA"),
    ("_bcn", "bus", "#d8dce0", "#c2271f", "#c2271f", None, "#ffffff", "TRANSPORT DE BARNA", "V15 MAR"),
    ("_mil", "tram", "#e8b83a", "#e8b83a", None, "#8a5a20", "#6a3a18", "ATM...FORSE", "1 TRAM"),
    ("_bog", "bendy", "#c8201c", "#c8201c", None, "#f4c83a", "#ffffff", "TRANSMI LENTO", "B99 7A"),
    ("_mel", "tram", "#f0ede0", "#1c7a3c", "#1c7a3c", "#f0c82a", "#ffffff", "96 ST KILDA-ISH", "96"),
    ("_mex", "bendy", "#c82020", "#c82020", None, "#f0ece0", "#ffffff", "METRO BUSOTE", "INDIOS V"),
    ("_jkt", "bus", "#2a62c8", "#f0f4f8", None, None, "#1a3a8a", "TRANS-JKT * SABAR YA", "1 KOTA"),
    ("_par", "bus", "#eef0ec", "#3ab8a0", None, None, "#17323a", "69 BASTILLE-OU-PAS", "69"),
    ("_waw", "tram", "#f0c82a", "#c8281c", "#c8281c", None, "#ffffff", "9 GOCLAWEK, POWOLI", "9"),
    ("_nyc", "bus", "#e8ecf0", "#1a5ac0", None, None, "#ffffff", "M42 * WALKING SPEED", "M42 X"),
    ("_lis", "tram", "#f0c02a", "#f0c02a", None, "#f8f0dc", "#1c1c24", "28 * A SUBIR", "28 E"),
    ("_pit", "bus", "#e8e4d8", "#f0b81c", None, None, "#17171c", "61C * YINZ LATE", "61C"),
    ("_kgl", "bus", "#f4f4ee", "#2a8a5a", None, None, "#ffffff", "UP * THEN UP AGAIN", "302 UP"),
    ("_seo", "bus", "#2a62c8", "#1c4aa0", "#2456b4", None, "#ffffff", "402 * STAND UP", "402"),
]


def groove(t, x, y, w, h):
    """A gap between two sheets of metal: dark, with the light catching the far edge."""
    mul(t, 0.56, box(t, x, y, w, h))
    mul(t, 1.10, box(t, x + 2, y, w, h) if h > w else box(t, x, y + 2, w, h))


def dust(t, x, y, w, h, high, k=0.55):
    """Road, thrown up from below."""
    yy = np.arange(t.h)[:, None]
    edge = high * (1 + 0.5 * cloud(t.r, t.h, t.w, 5))
    f = ((yy - (y + h - edge)) / edge).clip(0, 1) * box(t, x, y, w, h)
    paint = t.a[..., 3] == 255
    f = (f**1.3 * k * paint)[..., None]
    t.a[..., :3] = t.a[..., :3] * (1 - f) + rgb(DUST) * 0.55 * f


def arch(t, cx, cy, r, top, bottom, high=1.0):
    """What a wheel sits in, and a rolled edge around it."""
    y = np.arange(t.h)[:, None]
    put(t, ellipse(t, cx, cy, r + 3, r * high + 3) & (y >= top) & (y < bottom), "#8a8a8a", 0.5)
    put(t, ellipse(t, cx, cy, r, r * high) & (y >= top) & (y < bottom), "#141416")


def sheen(t, x, y, w, h):
    """Sky in a flat piece of glass."""
    v = np.linspace(0, 1, h)[:, None, None]
    s = t.a[y : y + h, x : x + w]
    s[..., :3] = s[..., :3] * (1 - 0.34 * (1 - v)) + rgb("#8c90c0") * 0.34 * (1 - v)
    yy, xx = np.mgrid[0:h, 0:w]
    a = t.r.uniform(0.1, 0.8) * w
    for off, wide in ((0, h * 0.22), (h * 0.34, h * 0.08)):
        k = xx + yy * 0.7
        s[(k > a + off) & (k < a + off + wide), :3] += 22


def somebody(t, x, y, h, color="#0c1018", mix=0.75):
    """A head and shoulders, seen from outside."""
    yy = np.arange(t.h)[:, None]
    keep = t.a[..., 3].copy()
    put(t, ellipse(t, x, y - h * 0.62, h * 0.2, h * 0.25), color, mix)
    put(t, ellipse(t, x, y, h * 0.36, h * 0.42) & (yy < y), color, mix)
    t.a[..., 3] = keep


# ---------------------------------------------------------------- cars
ROWS = ["saloon", "pickup", "hatch", "van"]


def carpaint():
    """Four sides, 48 rows each, wheels at a fifth and four fifths; then a bonnet-to-boot top, a nose and a tail."""
    t = new(256, 256, "#dcdcdc", "carpaint")
    t.noise(3)
    mul(t, 1 + 0.05 * cloud(t.r, 256, 256, 14))
    for i, kind in enumerate(ROWS):
        y = i * 48
        mul(t, np.linspace(1.10, 0.80, 48)[np.arange(256) % 48][:, None], box(t, 0, y, 256, 48))
        crease = y + (20 if kind != "van" else 30)
        mul(t, 1.10, box(t, 0, crease - 2, 256, 2))
        mul(t, 0.78, box(t, 0, crease, 256, 2))
        doors = {"saloon": (82, 124, 168), "pickup": (112, 172), "hatch": (92, 130, 172), "van": (60, 128, 196, 230)}[kind]
        for x in doors:
            groove(t, x, y + 2, 2, 38)
        groove(t, doors[0], y + 38, doors[-1] - doors[0], 2)
        for x in doors[1:] if kind != "van" else (128, 230):  # handles
            t.rect(x - 14, y + 10, 10, 4, "#4a4a50")
            t.rect(x - 14, y + 10, 10, 2, "#f4f4f4")
        t.rect(0, y + 43, 256, 5, "#3a3a40")
        t.rect(0, y + 30, 256, 3, "#6c6c72") if kind in ("pickup", "hatch") else None
        for x in (4, 246):
            t.rect(x, y + 14, 6, 6, "#f0903a" if x > 9 else "#e84a3a")
        t.rect(30, y + 6, 10, 10, "#a8a8a8")
        t.rect(30, y + 6, 10, 2, "#5a5a5e")  # fuel cap
        for _ in range(5):  # shopping trolleys
            x, yy, n = t.r.integers(0, 230), y + t.r.integers(8, 34), t.r.integers(8, 26)
            t.line(x, yy, x + n, yy + t.r.integers(-2, 3), "#a0a0a0" if t.r.random() < 0.5 else "#f8f8f8", 1)
        for x in (52, 206, 88, 170):
            put(t, ellipse(t, x + t.r.integers(-20, 20), y + 38, t.r.integers(2, 5), t.r.integers(2, 4)) & box(t, 0, y, 256, 48), "#7a4426", 0.55)
        for cx in (51, 205):
            arch(t, cx, y + 42, *((20, y + 4, y + 48, 0.62) if kind == "van" else (26, y + 4, y + 48)))
        for x in t.r.integers(0, 256, 12):
            run(t, x, y + 3, int(t.r.integers(8, 26)), 0.18)
        dust(t, 0, y, 256, 48, 22)
    y = 192  # from above, nose to the right
    t.rect(0, y, 128, 64, "#e4e4e4")
    mul(t, 1 + 0.07 * cloud(t.r, 256, 256, 6), box(t, 0, y, 128, 64))
    groove(t, 90, y + 4, 2, 56)
    groove(t, 24, y + 4, 2, 56)
    for yy in (y + 14, y + 48):
        groove(t, 92, yy, 34, 2)
    t.rect(86, y + 6, 4, 52, "#3a3a40")
    put(t, ellipse(t, 104, y + 22, 3, 2) | ellipse(t, 107, y + 26, 1.5, 2.5) | ellipse(t, 60, y + 40, 2.5, 3), "#ffffff", 0.9)  # a pigeon was here
    for x, r in ((112, 5), (40, 6)):
        put(t, ellipse(t, x, y + 38, r, r * 0.7), "#b0a090", 0.4)
    for x, rear in ((128, False), (192, True)):
        t.rect(x, y, 64, 64, "#d0d0d0")
        mul(t, np.linspace(1.08, 0.8, 256)[:, None], box(t, x, y, 64, 64))
        groove(t, x + 6, y + (30 if rear else 12), 52, 2)
        if rear:
            t.rect(x + 27, y + 22, 10, 4, "#5a5a60")
        else:
            t.rect(x + 16, y + 18, 32, 14, "#202024")
            for k in range(20, 32, 4):
                t.rect(x + 17, y + k, 30, 2, "#8a8a90")
        t.rect(x, y + 40, 64, 12, "#4a4a50")
        t.rect(x, y + 40, 64, 2, "#9a9aa0")
        t.rect(x + 20, y + 40, 24, 10, "#f0ecdc")
        for k in range(23, 41, 4):
            t.rect(x + k, y + 43, 2, 5, "#2a2a30")
        t.rect(x, y + 56, 64, 8, "#1c1c20")
        if rear:
            t.rect(x + 8, y + 54, 8, 5, "#0c0c0e")
            put(t, ellipse(t, x + 13, y + 48, 8, 8) & box(t, x, y, 64, 64), "#2a2622", 0.25)
        dust(t, x, y, 64, 64, 30, 0.45)
    out(t, "carpaint")


def glass():
    """Left half: a windscreen with somebody behind it. Right half: two side windows."""
    t = new(128, 64, GLASS, "carglass")
    t.noise(3)
    t.rect(4, 48, 56, 16, "#101418")  # dashboard
    somebody(t, 44, 56, 34, "#080c12")
    t.rect(36, 50, 18, 3, "#080c12")
    t.rect(26, 8, 12, 5, "#080c12")
    for x in (70, 98):  # seats
        t.rect(x + 14, 26, 8, 14, "#0c1016")
        t.rect(x + 10, 38, 14, 26, "#0c1016")
    for x, w in ((4, 56), (68, 27), (98, 26)):
        sheen(t, x, 4, w, 56)
    put(t, ellipse(t, 22, 60, 24, 30) & ~ellipse(t, 22, 60, 21, 27) & box(t, 4, 30, 56, 34), "#6a7078", 0.35)  # as far as the wiper goes
    t.line(24, 58, 46, 40, "#0a0a0c", 2)
    for x, w in ((0, 64), (64, 64)):
        t.rect(x, 0, w, 4, "#0c0e12")
        t.rect(x, 60, w, 4, "#0c0e12")
        t.rect(x, 0, 4, 64, "#0c0e12")
        t.rect(x + w - 4, 0, 4, 64, "#0c0e12")
        t.rect(x + 4, 59, w - 8, 1, "#9aa0a8")
    t.rect(95, 0, 4, 64, "#0c0e12")
    dust(t, 0, 0, 128, 64, 16, 0.35)
    out(t, "carglass")


def wheel():
    t = new(64, 64, "#1c1c1f", "carwheel", 0)
    t.circle(32, 32, 30, "#1c1c1f", alpha=255)
    t.circle(32, 32, 27, "#28282c", 25)
    t.circle(32, 32, 20, "#0c0c0e")
    t.circle(32, 32, 18.5, "#a4aab2")
    t.circle(32, 32, 16, "#83888f")
    for a in np.arange(5) * 1.2566:
        put(t, ellipse(t, 32 + np.cos(a) * 11, 32 + np.sin(a) * 11, 4.4, 2.8, a), "#16161a")
        t.circle(32 + np.cos(a + 0.63) * 6.5, 32 + np.sin(a + 0.63) * 6.5, 1.3, "#3a3c40")
    t.circle(32, 32, 4, "#c4c8ce")
    t.circle(32, 32, 2, "#5a5e64")
    y, x = np.mgrid[0:64, 0:64]
    mul(t, 1.12 - 0.3 * (y / 63))
    tone(t, (cloud(t.r, 64, 64, 4) > 0.1) & ellipse(t, 32, 32, 19, 19), "#6a4a34", 0.35)  # brake dust
    t.noise(5)
    out(t, "carwheel")


def lamps():
    for name, color, hot in (("carlight", "#fff0c8", "#ffffff"), ("taillight", "#e01818", "#ff6a4a")):
        t = new(32, 32, color, name, GLOW)
        for x in range(4, 28, 4):
            t.rect(x, 0, 2, 32, "#000000", mix=0.14)
        t.rect(8, 8, 12, 10, hot, mix=0.7)
        if name == "taillight":
            t.rect(22, 0, 10, 32, "#f08a24")
            t.rect(20, 0, 2, 32, "#3a0a0a")
        for r in ((0, 0, 32, 2), (0, 30, 32, 2), (0, 0, 2, 32), (30, 0, 2, 32)):
            t.rect(*r, "#3a3a40", 255)
        out(t, name)
    t = new(64, 32, "#17171b", "grille")
    for y in range(2, 30, 4):
        t.rect(2, y, 60, 2, "#7a7e86")
        t.rect(2, y + 2, 60, 1, "#0a0a0c")
    t.rect(6, 8, 52, 18, "#ece8da")
    say(t, "AK99", 32, 10, "#1c2f66")
    dust(t, 0, 0, 64, 32, 14, 0.4)
    out(t, "grille")


# ---------------------------------------------------------------- buses and trams
def window(t, x, y, w, h, lit):
    t.rect(x - 2, y - 2, w + 4, h + 4, "#101216")
    if lit:
        t.rect(x, y, w, h, "#ffdc9a", GLOW + 50)
        t.a[y : y + h, x : x + w, :3] *= np.linspace(1.08, 0.80, h)[:, None, None]
        t.rect(x, y + 4, w, 2, "#a88a5a")
    else:
        t.rect(x, y, w, h, GLASS)
    for k in range(2):
        if t.r.random() < 0.42:
            keep = t.a.copy()
            somebody(t, x + w * (0.3 + 0.45 * k), y + h + 2, h * 0.8, "#3a2a2a" if lit else "#0c1018")
            m = box(t, x, y, w, h)
            t.a[~m] = keep[~m]
    if not lit:
        sheen(t, x, y, w, h)
    t.rect(x, y + h // 3, w, 1, "#0c0e12", 255)
    mul(t, 1.14, box(t, x - 2, y + h + 2, w + 4, 1))


def skirt(t, x, y, w, h):
    """The bottom of a bus: hatches, rivets, and years of the same puddles."""
    for k in range(x + 20, x + w - 20, 62):
        groove(t, k, y, 2, h)
    for k in range(x + 6, x + w, 10):
        t.rect(k, y + 2, 2, 2, "#000000", mix=0.3)


def panels(t, low, line, stripe, top, bottom):
    if low:
        t.rect(0, top, t.w, t.h - top, low)
    if stripe:
        t.rect(0, top, t.w, bottom - top, stripe)
    if line:
        t.rect(0, top - 2, t.w, 4, line)
        t.rect(0, bottom, t.w, 3, line)


def side(suffix, style, body, stripe, low, line, ink, words):
    t = new(512, 128, body, "bus_side" + suffix)
    t.noise(3)
    panels(t, low, line, stripe, 72, 104)
    mul(t, 1 + 0.06 * cloud(t.r, 128, 512, 12))
    mul(t, np.linspace(1.08, 0.9, 128)[:, None])
    t.rect(0, 0, 512, 3, "#000000", mix=0.35)
    groove(t, 0, 10, 512, 2)
    step = 38 if style == "tram" else 56
    gap = 9 if style == "tram" else 6
    n = 512 // step
    left = (512 - n * step) // 2
    door = {n // 2} if style == "bus" else set()
    for i in range(n):
        x = left + i * step + gap // 2
        if i in door:
            continue
        window(t, x, 18, step - gap, 46, t.r.random() < 0.45)
    skirt(t, 0, 108, 512, 20)
    if style == "bendy":
        t.rect(242, 0, 28, 128, "#26262c")
        for x in range(244, 270, 4):
            t.rect(x, 0, 2, 128, "#4c4c56")
        first, last = words.split()
        say(t, first, 122, 74, ink, 4)
        say(t, last, 390, 74, ink, 4)
    else:
        for x in door:
            x = left + x * step
            t.rect(x, 14, step, 60, "#1a1c22")
            for k in (0, 1):
                window(t, x + 4 + k * 26, 20, 20, 50, k == 0)
        say(t, words, 256, 74, ink, 4)
    if style != "tram":
        for cx in (97, 419) if suffix != "_ldn" else (106, 416):
            arch(t, cx, 128, 23, 74, 128)
    for _ in range(26):
        run(t, int(t.r.integers(0, 512)), int(t.r.choice([12, 68, 110])), int(t.r.integers(12, 46)), t.r.uniform(0.1, 0.3))
    for _ in range(5):
        x, y = t.r.integers(0, 470), t.r.integers(76, 120)
        t.line(x, y, x + t.r.integers(10, 40), y + t.r.integers(-2, 3), "#c8c8c4", 1)
    dust(t, 0, 0, 512, 128, 44, 0.6)
    out(t, "bus_side" + suffix)


def lamp(t, x, y, r=7):
    t.circle(x, y, r + 3, "#6a6e76")
    t.circle(x, y, r, "#fff4d0", alpha=GLOW)
    t.circle(x - 2, y - 2, r * 0.45, "#ffffff", alpha=GLOW)


def front(suffix, style, body, stripe, low, line, ink, words):
    t = new(128, 128, body, "bus_front" + suffix)
    t.noise(3)
    if low or stripe != body:
        t.rect(0, 88, 128, 40 if low else 8, low or stripe)
    if line:
        t.rect(0, 86, 128, 4, line)
    mul(t, 1 + 0.06 * cloud(t.r, 128, 128, 10))
    mul(t, np.linspace(1.06, 0.88, 128)[:, None])
    wide = max(60, len(words) * 12 + 8)
    t.rect(64 - wide // 2, 3, wide, 20, "#0c0c0e")
    say(t, words, 64, 6, AMBER, 2, GLOW)
    panes = [(8, 34), (47, 34), (86, 34)] if style == "tram" else [(8, 55), (65, 55)]
    for i, (x, w) in enumerate(panes):
        t.rect(x - 2, 26, w + 4, 56, "#0e1014")
        t.rect(x, 28, w, 52, GLASS)
        t.rect(x, 68, w, 12, "#0e1218")
        if i == len(panes) - 1:
            somebody(t, x + w // 2, 78, 40, "#080c12")
        sheen(t, x, 28, w, 52)
        t.line(x + 4, 78, x + w - 8, 58, "#08080a", 2)
    groove(t, 0, 84, 128, 2)
    if style == "tram":
        lamp(t, 64, 102, 9)
        for x in (14, 106):
            t.rect(x, 100, 8, 6, "#f08a24")
    else:
        for x in (14, 114):
            lamp(t, x, 104, 6)
            t.rect(x - 4, 92, 8, 4, "#f08a24")
        for y in range(94, 106, 4):
            t.rect(36, y, 56, 2, "#1c1c20")
        t.rect(48, 112, 32, 9, "#ece8da")
        for x in range(52, 76, 5):
            t.rect(x, 114, 3, 5, "#2a2a30")
    t.rect(0, 122, 128, 6, "#24242a")
    for _ in range(10):
        run(t, int(t.r.integers(0, 128)), int(t.r.choice([24, 84])), int(t.r.integers(10, 34)), t.r.uniform(0.1, 0.3))
    dust(t, 0, 0, 128, 128, 34, 0.5)
    out(t, "bus_front" + suffix)


def london():
    """Two floors."""
    t = new(512, 192, "#c21c20", "bus_side_ldn")
    t.noise(3)
    mul(t, 1 + 0.06 * cloud(t.r, 192, 512, 12))
    for y in (16, 102):
        for i in range(8):
            window(t, 4 + i * 64, y, 56, 42, t.r.random() < 0.45)
    t.rect(96, 64, 320, 34, "#f0e8d0")
    say(t, "GIN O'CLOCK", 256, 68, "#1c3a6a", 4)
    for y in (8, 62, 150):
        groove(t, 0, y, 512, 2)
    t.rect(0, 152, 512, 4, "#e8dcc0")
    skirt(t, 0, 158, 512, 34)
    for cx in (106, 416):
        arch(t, cx, 192, 28, 150, 192)
    for _ in range(30):
        run(t, int(t.r.integers(0, 512)), int(t.r.choice([10, 62, 152])), int(t.r.integers(12, 40)), t.r.uniform(0.1, 0.3))
    dust(t, 0, 0, 512, 192, 44, 0.6)
    out(t, "bus_side_ldn")
    t = new(128, 192, "#c21c20", "bus_front_ldn")
    t.noise(3)
    mul(t, 1 + 0.06 * cloud(t.r, 192, 128, 10))
    for y, h in ((16, 44), (88, 50)):
        for x in (10, 66):
            t.rect(x - 2, y - 2, 56, h + 4, "#0e1014")
            t.rect(x, y, 52, h, GLASS)
            sheen(t, x, y, 52, h)
    somebody(t, 92, 138, 40, "#080c12")
    t.rect(12, 63, 104, 20, "#101010")
    say(t, "38 AGAIN", 64, 66, "#ffd020", 2, GLOW)
    for y in range(152, 168, 4):
        t.rect(40, y, 48, 2, "#1c1c20")
    for x in (16, 112):
        lamp(t, x, 160, 7)
    t.rect(46, 172, 36, 9, "#f4d84a")
    for x in range(50, 78, 5):
        t.rect(x, 174, 3, 5, "#2a2a30")
    t.rect(0, 186, 128, 6, "#24242a")
    dust(t, 0, 0, 128, 192, 36, 0.5)
    out(t, "bus_front_ldn")


def build():
    carpaint()
    glass()
    wheel()
    lamps()
    for suffix, style, body, stripe, low, line, ink, words, sign in COACHES:
        side(suffix, style, body, stripe, low, line, ink, words)
        front(suffix, style, body, stripe, low, line, ink, sign)
    london()


if __name__ == "__main__":
    build()
