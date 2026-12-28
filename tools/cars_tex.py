"""Everything on wheels: car paint, glass, wheels and lamps, and the bus or tram of every city.
Painted at twice the size and halved, like the walls. car_skin() in cities_models.py lays "carpaint" over a body by where each face points."""

import numpy as np

from texlib import rgb, text_mask
from street_art_tex import tag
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
# Alpha in "carpaint": how much of a texel takes the colour of the car. Rubber, rust, dust, number plates and stickers do not.
ROWS = ["saloon", "pickup", "hatch", "van"]
DOORS = {"saloon": (82, 124, 168), "pickup": (112, 172), "hatch": (92, 130, 172), "van": (60, 128, 196, 230)}
SHEET_H = 448  # the right side of each kind, the left side of each, then 64 rows of top, nose and tail. See car_skin()


def raw(t, m, c, mix=1.0):
    """put(), in its own colour on any car."""
    put(t, m, c, mix)
    t.a[m, 3] *= 1 - mix


def slab(t, x, y, w, h, c, mix=1.0):
    raw(t, box(t, x, y, w, h), c, mix)


def grime(t, x, y, w, h, high, k, but=None):
    """Road, thrown up from below. but: where somebody has wiped it off."""
    edge = high * (1 + 0.5 * cloud(t.r, t.h, t.w, 5))
    f = ((np.arange(t.h)[:, None] - (y + h - edge)) / edge).clip(0, 1) ** 1.3 * k * box(t, x, y, w, h)
    if but is not None:
        f = np.where(but, f * 0.1, f)
    t.a[..., :3] = t.a[..., :3] * (1 - f[..., None]) + rgb(DUST) * 0.8 * f[..., None]
    t.a[..., 3] *= 1 - f


def rust(t, x, y, r, within):
    """Eaten through: a dark middle, an orange edge, a stain below."""
    m = (ellipse(t, x, y, r * 1.5, r) | ellipse(t, x + r, y + r * 0.5, r, r * 0.8)) & within
    raw(t, m, "#a8582a", 0.85)
    raw(t, ellipse(t, x, y, r * 0.8, r * 0.5) & within, "#4a2618", 0.9)
    for k in range(int(r)):
        raw(t, box(t, int(x - r + k * 2), int(y + r * 0.6), 1, int(t.r.integers(3, 10))) & within, "#8a4a26", 0.5)


def dent(t, x, y, r, within):
    mul(t, 0.72, ellipse(t, x, y - r * 0.25, r, r * 0.6) & within)
    mul(t, 1.28, ellipse(t, x, y + r * 0.35, r * 0.8, r * 0.3) & within)


def stickers(t, x, y, n):
    for k in range(n):
        c = ["#ffe83a", "#ff5a8a", "#38c8e8", "#f4f0ec", "#7ac85a", "#ff8a3a"][int(t.r.integers(6))]
        w = int(t.r.integers(3, 6)) * 2
        slab(t, x, y, w, 6, c)
        slab(t, x + 2, y + 2, w - 4, 2, "#1c1c24")
        x += w + 2


def car_side(t, y, kind, age, odd):
    here = box(t, 0, y, 256, 48)
    doors = DOORS[kind]
    mul(t, np.linspace(1.10, 0.80, 48)[(np.arange(t.h) - y) % 48][:, None], here)
    if odd:  # off another car
        k = int(t.r.integers(len(doors) - 1))
        door = box(t, doors[k], y + 1, doors[k + 1] - doors[k], 38)
        shade = t.a[..., :3] / 220
        raw(t, door, odd)
        t.a[door, :3] *= shade[door]
    crease = y + (20 if kind != "van" else 30)
    mul(t, 1.10 if age else 1.2, box(t, 0, crease - 2, 256, 2))
    mul(t, 0.78, box(t, 0, crease, 256, 2))
    for x in doors:
        groove(t, x, y + 2, 2, 38)
    groove(t, doors[0], y + 38, doors[-1] - doors[0], 2)
    for _ in range((0, 1, 4)[age]):
        dent(t, t.r.integers(16, 240), y + t.r.integers(12, 34), t.r.uniform(4, 9), here)
    for _ in range((0, 4, 9)[age]):  # shopping trolleys
        x, yy, n = t.r.integers(0, 225), y + t.r.integers(8, 34), t.r.integers(8, 28)
        t.line(x, yy, x + n, yy + t.r.integers(-2, 3), "#a0a0a0" if t.r.random() < 0.5 else "#f8f8f8", 1)
    for x in doors[1:] if kind != "van" else (128, 230):
        slab(t, x - 14, y + 10, 10, 4, "#3a3a40")
        slab(t, x - 14, y + 10, 10, 2, "#c8ccd4")
    slab(t, 0, y + 42, 256, 6, "#2c2c32")
    if kind in ("pickup", "hatch"):
        slab(t, 0, y + 30, 256, 3, "#3c3c44")
    for x in (4, 246):
        slab(t, x, y + 14, 6, 6, "#f0903a" if x > 9 else "#e84a3a")
    mul(t, 0.76, box(t, 30, y + 6, 10, 10))
    mul(t, 0.5, box(t, 30, y + 6, 10, 1) | box(t, 30, y + 6, 1, 10))  # fuel cap
    for x in t.r.integers(0, 256, (0, 10, 22)[age]):
        run(t, x, y + 3, int(t.r.integers(8, 28)), 0.2)
    grime(t, 0, y, 256, 48, (7, 20, 32)[age], (0.35, 0.65, 0.85)[age])
    for cx in (51, 205):
        cy, r, rz = (y + 47, 23, 11) if kind == "van" else (y + 42, 26, 26)
        below = here & (np.arange(t.h)[:, None] >= y + 4)
        raw(t, ellipse(t, cx, cy, r + 3, rz + 3) & below, "#6a6a70", 0.35)
        raw(t, ellipse(t, cx, cy, r, rz) & below, "#101013")
        if age == 2 and t.r.random() < 0.8:
            a = t.r.uniform(3.5, 5.6)
            rust(t, cx + (r + 5) * np.cos(a), cy + (rz + 5) * np.sin(a), t.r.uniform(4, 7), here & ~ellipse(t, cx, cy, r, rz))
    if age == 2:
        rust(t, t.r.integers(90, 165), y + 37, t.r.uniform(3, 6), here)
    if age and t.r.random() < 0.6:
        stickers(t, 14, y + 22, int(t.r.integers(1, 3)))


def carpaint(name, age, odd=(), wash=False):
    """age: 0 just washed, 1 a normal week, 2 a normal decade. odd: a door that came off something else, right and left. wash: advice, on the tail."""
    t = new(256, SHEET_H, "#dcdcdc", name)
    t.noise(3)
    mul(t, 1 + (0.02, 0.05, 0.08)[age] * cloud(t.r, SHEET_H, 256, 14))
    odd = dict(odd)
    for i, kind in enumerate(ROWS * 2):
        car_side(t, i * 48, kind, age, odd.get(i // 4))
    y = 384  # from above, nose to the right
    top = box(t, 0, y, 128, 64)
    t.rect(0, y, 128, 64, "#e4e4e4")
    mul(t, 1 + 0.07 * age * cloud(t.r, SHEET_H, 256, 6), top)
    if age == 2:  # the sun got it
        raw(t, (cloud(t.r, SHEET_H, 256, 7) > 0.25) & top, "#d8d0c4", 0.55)
        dent(t, 108, y + 34, 8, top)
        rust(t, 30, y + 54, 4, top)
    groove(t, 90, y + 4, 2, 56)
    groove(t, 24, y + 4, 2, 56)
    for yy in (y + 14, y + 48):
        groove(t, 92, yy, 34, 2)
    slab(t, 86, y + 6, 4, 52, "#2c2c32")
    if age:
        raw(t, ellipse(t, 104, y + 22, 3, 2) | ellipse(t, 107, y + 26, 1.5, 2.5) | ellipse(t, 60, y + 40, 2.5, 3), "#f4f4f0", 0.9)  # a pigeon was here
        raw(t, ellipse(t, 112, y + 38, 5, 3.5) | ellipse(t, 40, y + 38, 6, 4), DUST, 0.3)
    for x, rear in ((128, False), (192, True)):
        here = box(t, x, y, 64, 64)
        t.rect(x, y, 64, 64, "#d0d0d0")
        mul(t, np.linspace(1.12, 0.8, 64)[(np.arange(SHEET_H) - y) % 64][:, None], here)
        groove(t, x + 6, y + (30 if rear else 12), 52, 2)
        if rear:
            slab(t, x + 27, y + 22, 10, 4, "#6a6a72")
        else:
            slab(t, x + 16, y + 18, 32, 14, "#1a1a1e")
            for k in range(20, 32, 4):
                slab(t, x + 17, y + k, 30, 2, "#8a8a92")
        if age == 2:
            dent(t, x + (14 if rear else 50), y + 36, 8, here)
        letters = np.zeros((SHEET_H, 256), bool)
        if rear and wash:
            for words, yy in (("WASH", 2), ("ME", 16)):
                m = text_mask(words, 2)
                letters[y + yy : y + yy + m.shape[0], x + 32 - m.shape[1] // 2 :][: m.shape[0], : m.shape[1]] = m
        if rear and wash:
            raw(t, box(t, x, y, 64, 34) & ~letters, "#a89a84", 0.5)
        grime(t, x, y, 64, 64, (8, 26, 60)[age] * (1.6 if rear and wash else 1), (0.3, 0.55, 0.8)[age], letters)
        slab(t, x, y + 40, 64, 12, "#3a3a42")
        slab(t, x, y + 40, 64, 2, "#8a8a94")
        slab(t, x + 20, y + 40, 24, 10, "#ece8da")
        for k in range(23, 41, 4):
            slab(t, x + k, y + 43, 2, 5, "#1c2f66")
        slab(t, x, y + 56, 64, 8, "#1c1c20")
        if rear:
            slab(t, x + 8, y + 54, 8, 5, "#0c0c0e")
            raw(t, ellipse(t, x + 13, y + 48, 8, 8) & here, "#1a1816", 0.35 * age * 0.5)
        if rear and age:
            stickers(t, x + 4, y + 33, 1 + age)
    out(t, name)


SKINS = ["#e8b88a", "#a86a44", "#6a4028", "#d89a6a"]
SHIRTS = ["#c84a4a", "#4a7ac8", "#e8c85a", "#5a9a6a", "#c8c4bc", "#8a5ab0"]


def rider(t, x, y, h, thin, back=False):
    """Somebody in a car, down to the chest: enough of them to tell that the car is not empty. thin: panes are laid over windows wider than they are drawn."""
    skin, shirt, hair = (q[int(t.r.integers(len(q)))] for q in (SKINS, SHIRTS, ["#1c1618", "#3a2418", "#8a5a2a", "#b8b4b0"]))
    down = np.arange(t.h)[:, None] < y
    put(t, ellipse(t, x, y, h * 0.42 * thin, h * 0.42) & down, shirt, 0.62)
    put(t, ellipse(t, x, y - h * 0.62, h * 0.22 * thin, h * 0.25), hair if back else skin, 0.72)
    put(t, ellipse(t, x, y - h * 0.76, h * 0.24 * thin, h * 0.16), hair, 0.8)


def dog(t, cx, cy, s, thin):
    e = lambda x, y, a, b: ellipse(t, cx + x * s * thin, cy + y * s, a * s * thin, b * s)
    for m, c in (
        (e(0, 0, 7, 9), "#b8783a"),
        (e(0, -9, 6, 5.4), "#c88a48"),
        (e(-5.4, -9, 1.8, 5) | e(5.4, -9, 1.8, 5), "#7a4a24"),
        (e(0, -6.6, 3, 2.4), "#f0dcc0"),
        (e(0, -7.6, 1.4, 1) | e(-2.4, -10.6, 0.9, 0.9) | e(2.4, -10.6, 0.9, 0.9), "#141012"),
    ):
        put(t, m, c, 0.85)


def junk(t, x, y):
    """Everything they own."""
    for a, b, w, h, c in ((0, -16, 22, 16, "#b88a58"), (24, -12, 18, 12, "#c89a68"), (6, -28, 20, 12, "#a87a4a"), (28, -22, 12, 10, "#8a3a4a")):
        t.rect(x + a, y + b, w, h, c, mix=0.8)
        t.rect(x + a + w // 2 - 1, y + b, 3, h, "#e8d8a8", mix=0.6)


def glass(name, driver=True, passenger=False, behind=None, old=False):
    """Three panes: the windscreen, one side (the front window on the right), the back."""
    t = new(192, 64, GLASS, name)
    t.noise(3)
    t.rect(4, 48, 56, 16, "#101418")  # dashboard
    for x in (74, 102):  # seats
        t.rect(x + 2, 26, 8, 14, "#0c1016")
        t.rect(x - 2, 38, 14, 26, "#0c1016")
    for x in (142, 164):
        t.rect(x, 34, 14, 10, "#0c1016")
    if driver:
        rider(t, 44, 56, 38, 0.75)
        t.rect(35, 50, 20, 4, "#080c12")
        rider(t, 113, 62, 44, 0.45)
        rider(t, 149, 60, 34, 0.75, True)
    else:  # nobody. It says hello
        t.rect(12, 38, 40, 12, "#38e8d8", GLOW)
        for x in (20, 40):
            t.rect(x, 40, 4, 6, "#0c2a2c")
        t.rect(28, 46, 8, 2, "#0c2a2c")
        t.rect(106, 46, 12, 8, "#38e8d8", GLOW)
    if passenger:
        rider(t, 18, 56, 36, 0.75)
        rider(t, 171, 60, 32, 0.75, True)
        rider(t, 82, 62, 40, 0.45)
    if behind == "dog":
        dog(t, 82, 50, 1.5, 0.5)
        dog(t, 170, 50, 1.4, 0.8)
    elif behind == "junk":
        junk(t, 134, 60)
        junk(t, 68, 60)
    t.rect(26, 8, 12, 5, "#080c12")
    if behind:
        for y, c in ((12, "#3a3a44"), (17, "#ff5a8a")):  # something swinging from the mirror
            t.rect(31, y, 2 if y < 17 else 5, 5, c)
    for x, w in ((4, 56), (68, 27), (98, 26), (132, 56)):
        sheen(t, x, 4, w, 56)
    if old:
        put(t, ellipse(t, 22, 60, 24, 30) & ~ellipse(t, 22, 60, 21, 27) & box(t, 4, 30, 56, 34), "#6a7078", 0.5)  # as far as the wiper goes
        for a in (0.5, 1.4, 2.6, 3.9, 5.1):
            t.line(52, 20, int(52 + 11 * np.cos(a)), int(20 + 9 * np.sin(a)), "#c8d0d8", 1)
        t.rect(70, 8, 22, 5, "#b8b4a8", mix=0.8)  # tape
        dust(t, 0, 0, 192, 64, 34, 0.7)
    for x in (0, 64, 128):
        for q in ((x, 0, 64, 4), (x, 60, 64, 4), (x, 0, 4, 64), (x + 60, 0, 4, 64)):
            t.rect(*q, "#0c0e12", 255)
        t.rect(x + 4, 59, 56, 1, "#9aa0a8")
    t.rect(95, 0, 4, 64, "#0c0e12", 255)
    dust(t, 0, 0, 192, 64, 14, 0.3)
    out(t, name)


def wheel(name, rim, spoke, brown, steel=False):
    t = new(64, 64, "#1c1c1f", name, 0)
    t.circle(32, 32, 30, "#1c1c1f", alpha=255)
    t.circle(32, 32, 27, "#28282c", 25)
    t.circle(32, 32, 20, "#0c0c0e")
    t.circle(32, 32, 18.5, rim)
    t.circle(32, 32, 16, spoke)
    for a in np.arange(8 if steel else 5) * (0.7854 if steel else 1.2566):
        if steel:
            t.circle(32 + np.cos(a) * 12, 32 + np.sin(a) * 12, 2.2, "#0c0c0e")
            continue
        put(t, ellipse(t, 32 + np.cos(a) * 11, 32 + np.sin(a) * 11, 4.4, 2.8, a), "#16161a")
        t.circle(32 + np.cos(a + 0.63) * 6.5, 32 + np.sin(a + 0.63) * 6.5, 1.3, "#3a3c40")
    t.circle(32, 32, 7 if steel else 4, "#5a4a40" if steel else "#c4c8ce")
    t.circle(32, 32, 2, "#5a5e64")
    y, x = np.mgrid[0:64, 0:64]
    mul(t, 1.12 - 0.3 * (y / 63))
    tone(t, (cloud(t.r, 64, 64, 4) > 0.1) & ellipse(t, 32, 32, 19, 19), "#8a4a28" if steel else "#6a4a34", brown)
    t.noise(5)
    out(t, name)


def vansigns():
    """Boards on the sides of a van, painted by a cousin."""
    for i, (a, b, bg, ink, line) in enumerate((
        ("SLOW", "MOVERS", "#f0e4c4", "#b8302a", "#2a5a8a"),
        ("LIVE BEES", "DO NOT TAP", "#ffd83a", "#1c1c24", "#1c1c24"),
        ("CAKE", "DRIVE NICE", "#ffb0cc", "#7a2a5a", "#f8f0e4"),
        ("KEYS CUT", "DOORS TOO", "#2a4a6a", "#ffe07a", "#f0e4c4"),
        ("ICE", "MOSTLY", "#c8ecf4", "#1c5a8a", "#ffffff"),
        ("PIANOS", "ONE FLOOR UP", "#3a5a3a", "#f0e4c4", "#c8a03a"),
    )):
        for tagged in ("", "_t"):
            t = new(160, 80, bg, "vansign_%d%s" % (i, tagged))
            mul(t, 1 + 0.05 * cloud(t.r, 80, 160, 9))
            for q in ((4, 4, 152, 2), (4, 74, 152, 2), (4, 4, 2, 72), (154, 4, 2, 72)):
                t.rect(*q, line)
            big = 4 if len(a) < 6 else 2 if len(a) * 18 > 150 else 3
            t.text(a, 80, 40 - big * 8, ink, big, None, True)
            say(t, b, 80, 52, ink)
            for _ in range(12):
                run(t, int(t.r.integers(0, 160)), int(t.r.integers(0, 40)), int(t.r.integers(10, 40)), 0.2)
            if tagged:
                tag(t, 14, 16, 80, 34, "#17131f", 3)
                tag(t, 84, 44, 60, 20, "#ff4a8a", 2.4)
            dust(t, 0, 0, 160, 80, 26, 0.75 if tagged else 0.5)
            out(t, "vansign_%d%s" % (i, tagged))


def cars():
    carpaint("carpaint_new", 0)
    carpaint("carpaint", 1)
    carpaint("carpaint_b", 1)
    carpaint("carpaint_old", 2, [(0, "#a8a49c")], True)
    carpaint("carpaint_old_b", 2, [(1, "#d8c8a0")])
    glass("carglass")
    glass("carglass_two", passenger=True)
    glass("carglass_dog", behind="dog")
    glass("carglass_old", behind="junk", old=True)
    glass("carglass_none", driver=False)
    wheel("carwheel_new", "#d4d8e0", "#a4a9b2", 0.0)
    wheel("carwheel", "#a4aab2", "#83888f", 0.35)
    wheel("carwheel_old", "#4a4a50", "#3a3a3e", 0.55, True)
    vansigns()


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
    cars()
    lamps()
    for suffix, style, body, stripe, low, line, ink, words, sign in COACHES:
        side(suffix, style, body, stripe, low, line, ink, words)
        front(suffix, style, body, stripe, low, line, ink, sign)
    london()


if __name__ == "__main__":
    build()
