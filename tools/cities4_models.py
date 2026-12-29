"""Landmarks for the four cities of the fourth tour (Hong Kong, Valparaiso, Los Angeles, Rome). Imported by build_models.py; Blender axes: +X right, +Y forward, +Z up.
Props that hang on a front have the wall at y = 0 and stick out towards -Y."""
import random
from math import sin, cos, pi, tau
from mathutils import Matrix, Vector
from meshlib import Mesh, reset, export, dome, block
from cities_models import boulder, N, RED, AMBER, WHITE, shift, gable, sphere, sign, clocks, ferris, hill, coach, tyres
from cities2_models import tree, small_car
from cities3_models import eaves


# ---------------------------------------------------------------- Hong Kong
def hongkong():
    reset(); GR, W, D = N + "1c6a48", N + "f0f0e8", N + "24282e"
    m = Mesh()                                                                  # the pier: a hall on legs, open to the water, with a clock that is right
    block(m, 0, 0, 44, 26, -5, 4.6, "f_portland", None, 8, 5); block(m, 0, 0, 44, 26, 5.2, 10, "f_portland#e8f4ec", "roof", 8, 5); [m.box((0, 0, z), (46, 28, .7), GR) for z in (4.9, 10.2)]; sign(m, 0, -14.1, 6.2, 22, 2.75, "starsign", False)
    [m.quad((x - 2.6, -13.06, .1), (x + 2.6, -13.06, .1), (x + 2.6, -13.06, 3.8), (x - 2.6, -13.06, 3.8), AMBER) for x in (-15, -7.5, 0, 7.5, 15)]; block(m, 0, 2, 9, 9, 10, 19, "f_portland", None, 9, 9); clocks(m, 0, 2, 4.6, 15.4, 2.6); m.box((0, 2, 19.3), (10.4, 10.4, .8), GR); dome(m, [(4.6, 19.6), (4, 21.6), (1.6, 23.4), (.1, 26)], GR, 8, 4, 0, 2); m.build("StarPier")
    m = Mesh()                                                                  # the same at both ends, so it never has to turn round
    m.loft([(-19, 1.4, .9, 0, .3), (-14, 4.2, 1.6), (0, 4.9, 1.8), (14, 4.2, 1.6), (19, 1.4, .9, 0, .3)], GR, 8, axis="y"); m.box((0, 0, 1.75), (9.8, 33, .5), W); m.box((0, 0, 4.3), (9, 29, 5), "starferry", (0, 0, 1.6, 1), mats={"+y": "starferry", "-y": "starferry"}); m.box((0, 0, 7), (10, 31, .4), W)
    m.box((0, 0, 8.2), (4, 9, 2.2), W); [m.box((0, s * 10, 8.3), (4.4, 3, 2.4), W, mats={"+y": "carglass", "-y": "carglass"}) for s in (-1, 1)]; m.tube((0, 0, 9), (0, 0, 13), 1.2, GR, 1.1, 10, caps=True); m.tube((0, 0, 12), (0, 0, 13.1), 1.24, D, 1.2, 10, caps=True); m.build("StarFerry")
    m = Mesh(); T = N + "4a2a1c"; m.loft([(-11, 2.6, 2, 0, 2.4), (-6, 3.4, 2, 0, .8), (4, 3, 1.8, 0, .6), (11, .8, 1.1, 0, 2)], T, 8, axis="y"); m.box((0, -7.4, 3.4), (4.6, 5, 2.4), N + "7a4a2a", mats={"-y": AMBER}); R = N + "b8281c"
    for y, h, w in ((-7, 14, 5.4), (0, 20, 8), (7.4, 13, 5)):
        m.tube((0, y, 1), (0, y, h + 2), .16, T, .1, 5); P = lambda k, s: (0.12, y + s * w * (.52 - .16 * (k / 5) ** 2) - (.8 if s < 0 else 0) * k / 5, 2.6 + (h - 2.6) * k / 5 * (1 if s < 0 else .86))
        for k in range(5): m.quad(P(k, -1), P(k, 1), P(k + 1, 1), P(k + 1, -1), R, double=True); m.tube(P(k, -1), P(k, 1), .09, T, n=3)
    m.build("Junk")
    m = Mesh(); a = 25                                                          # four glass wedges, each higher than the last
    C = [(-a, -a), (a, -a), (a, a), (-a, a)]; H = (76, 128, 228, 176)
    for i in range(4):
        p, q, h = C[i], C[(i + 1) % 4], H[i]; k = round(h / 26)
        for j in range(k): z0, z1 = h * j / k, h * (j + 1) / k; m.quad((*p, z0), (*q, z0), (*q, z1), (*p, z1), "prism", (0, 0, 2, 1))
        m.face([(*p, h), (*q, h), (0, 0, h + 26)], [(0, 0), (2, 0), (1, 1)], "prism"); low = H[(i - 1) % 4]
        for w, g in ((p, low), (q, H[(i + 1) % 4])):
            if g < h: m.quad((*w, g), (0, 0, g + 26), (0, 0, h + 26), (*w, h), "prism", (0, 0, 1.4, (h - g) / 26), double=True)
    [m.tube((x, 8, 214), (x, 8, 292), .9, W, .15, 6) for x in (-5, 5)]; m.box((-5, 8, 292), (1.2, 1.2, 1.2), RED); block(m, 0, 0, 51.6, 51.6, -2, 8.4, "s_lobby", None, 8, 4.2); m.box((0, 0, 8.7), (53.4, 53.4, .7), "ashlar#a8a8b0", (0, 0, 8, .2)); m.build("PrismTower")
    m = Mesh(); L = N + "c8d0d8"                                                # hung from its own masts, like washing
    block(m, 0, 0, 50, 30, 9, 104, "ribs", "roof", 12.5, 12); block(m, 0, 0, 40, 22, -2, 9, "s_lobby", None, 8, 4.2); [m.tube((x, y, -1), (x, y, 118), 1.3, L, n=6, caps=True) for x in (-27, -9, 9, 27) for y in (-16.4, 16.4)]
    for z in (30, 56, 82, 104): [(m.path([(-27, y, z - 9), (-18, y, z), (-9, y, z - 9), (0, y, z), (9, y, z - 9), (18, y, z), (27, y, z - 9)], .7, L, 5), m.box((0, y, z), (56, .9, 1.2), L)) for y in (-16.6, 16.6)]
    [m.box((x, 0, 121), (1, 14, 1), N + "c84a2a") for x in (-20, 20)]; [m.box((x, 0, 112), (1.4, 1.4, 16), N + "c84a2a") for x in (-20, 20)]; m.build("RibTower")
    m = Mesh()                                                                  # the tall one, with claws on top
    for w, z0, z1 in ((44, -2, 150), (40, 150, 222), (35, 222, 268)): block(m, 0, 0, w, w, z0, z1, "fins", "roof", 16, 16); [block(m, s * w * .5, 0, 2.4, w * .55, z0, z1 + 3, "fins#e0f0ff", None, 16, 16) for s in (-1, 1)]; [block(m, 0, s * w * .5, w * .55, 2.4, z0, z1 + 3, "fins#e0f0ff", None, 16, 16) for s in (-1, 1)]
    for i in range(4):
        R4 = Matrix.Rotation(i * pi / 2, 3, "Z"); [m.quad(*[R4 @ Vector(p) for p in ((x - 1.2, -17.5, 268), (x + 1.2, -17.5, 268), (x * .8 + .3, -12.5, 288 - abs(x) * .5), (x * .8 - .3, -12.5, 288 - abs(x) * .5))], "headlight#dcecff", double=True) for x in range(-15, 16, 5)]
    m.box((0, 0, 289), (1.6, 1.6, 1.6), RED); m.build("FinTower")
    m = Mesh(); q = random.Random(4)                                            # the other side of the harbour, which is a city of its own
    for i in range(30):
        x = -640 + i * 44 + q.uniform(-14, 14); w, h = q.uniform(26, 40), q.uniform(40, 128); block(m, x, q.uniform(-20, 40), w, w, -6, h, q.choice(("f_harbor", "f_pencil", "f_pencil#c8dce8", "f_glass", "f_tonglau")), "roof", 24, 24)
        if i % 4 == 0: m.box((x, -24, h * .8), (w * .7, 1, 9), "headlight#" + ("ff5a4a", "38c8ff", "ffb03a", "58e8a0")[i // 4 % 4])
    m.loft([(-6, 27, 27), (200, 24, 24), (246, 20, 20), (262, 12, 12)], "fins#b8d0e0", 4, (0, 0, 8, 16), caps=(False, True), power=.6); m.box((0, 0, 264), (2, 2, 2), RED); hill(m, ((-420, 520, 170, 420), (60, 620, 230, 460), (520, 540, 180, 420)), "andes#8a9a9a", "cliff#98a0a0", 6, 14); m.build("Kowloon")
    m = Mesh(); a = len(m.v); ferris(m, 28, 33, 24, W, "carglass", "headlight#8ad8ff", 2.2, size=2.0); [m.tube((s * 14, y, 0), (0, y * .3, 33), .8, W, .6, 7) for s in (-1, 1) for y in (-9, 9)]; m.tube((0, -3.4, 33), (0, 3.4, 33), 1.6, W, n=10, caps=True); m.box((0, 0, .5), (34, 22, 1.4), "ashlar"); m.build("HarborWheel")
    m = Mesh()                                                                  # the finish: a building shaped like the pan it was probably drawn next to
    block(m, 0, 4, 40, 26, -14, 11, "f_glass", "roof", 13, 11); m.box((0, 4, 11.4), (43, 29, 1), W); [block(m, s * 9, 4, 7, 12, 11, 27, "f_portland", None, 7, 8) for s in (-1, 1)]; [m.quad((-5.4, 4 + s * 5, 13), (5.4, 4 + s * 5, 13), (5.4, 4 + s * 5, 26), (-5.4, 4 + s * 5, 26), "carglass", double=True) for s in (-1, 1)]
    B = [(33 * sin(t), 47 - 20 * cos(t)) for t in [-pi * .47 + pi * .94 * i / 12 for i in range(13)]]; UC = N + "c8ccd0"
    for (x0, z0), (x1, z1) in zip(B, B[1:]): m.quad((x0, 16, z0), (x1, 16, z1), (x1, -8, z1), (x0, -8, z0), UC); [m.quad((x0, y, z0), (x1, y, z1), (x1, y, 44), (x0, y, 44), UC, double=True) for y in (-8, 16)]
    m.quad((-32, -8, 44), (32, -8, 44), (32, 16, 44), (-32, 16, 44), "roof"); [m.box((0, y, 41.4), (60, .5, 2.6), AMBER) for y in (-8.2, 16.2)]; [m.box((0, y, 38), (50, .4, .5), "headlight#ff5a8a") for y in (-8.3, 16.3)]; [m.box((x, 4, 46), (.3, 24, .3), "metal") for x in (-31, 31)]; m.build("PeakTower")
    m = Mesh(); M = N + "8a2024"; m.box((0, 0, 1.7), (2.7, 14, 2.6), M); [m.quad((s * 1.37, -s * 6.6, 1.7), (s * 1.37, s * 6.6, 1.7), (s * 1.37, s * 6.6, 2.75), (s * 1.37, -s * 6.6, 2.75), AMBER) for s in (-1, 1)]; [m.box((s * 1.38, y, 2.2), (.06, .3, 1.1), M) for s in (-1, 1) for y in (-4.4, -2.2, 0, 2.2, 4.4)]; m.box((0, 0, 3.1), (2.9, 14.4, .24), W); m.quad((1.1, 7.04, 1.6), (-1.1, 7.04, 1.6), (-1.1, 7.04, 2.7), (1.1, 7.04, 2.7), "carglass"); sign(m, 0, -7.06, .7, 2.4, .6, "peaktram", False); m.build("PeakTram")
    m = Mesh(); m.box((0, 0, .2), (9.6, 7.6, 1), "ashlar"); [m.tube((x, y, .6), (x, y, 4.2), .26, N + "a8302a", n=8) for x in (-4, 0, 4) for y in (-3, 3)]; [m.box((x, 3, 1.1), (3.6, .16, .7), "ashlar") for x in (-2, 2)]; eaves(m, 0, 0, 8, 6, 4.6, 2.8, 1.5, .4, .8, "kawara#4aa878"); m.build("Pavilion")
    m = Mesh(); K = "cobble#8a94a0"; block(m, 0, 0, 24, 18, -1, 6.4, K, None, 8, 6); m.quad((-2.4, -9.06, 0), (2.4, -9.06, 0), (2.4, -9.06, 4.2), (-2.4, -9.06, 4.2), "headlight#ffb868"); [m.box((s * 2.6, -9.2, 2.2), (.5, .5, 4.6), N + "a8302a") for s in (-1, 1)]; sign(m, 0, -9.3, 4.5, 5, 1.1, N + "1c1c20", False); eaves(m, 0, 0, 25, 19, 7, 5, 1.6, .42, 1.2, "kawara#4aa878")
    [m.tube((x, -10.2, 4.6), (x, -10.2, 5.7), .5, "headlight#ff4a2a", n=8, caps=True) for x in (-9, -6, 6, 9)]; m.build("OldTemple")
    for k in range(3):                                                          # neon on an arm, over the pavement
        m = Mesh(); X = .14; t = "hkneon%d" % (k + 1); m.box((0, -2.5, 8.7), (.22, 3.5, 6.9), D, mats={"+x": None, "-x": None}); [m.quad((s * X, -2.5 + s * -1.7, 5.3), (s * X, -2.5 + s * 1.7, 5.3), (s * X, -2.5 + s * 1.7, 12.1), (s * X, -2.5 + s * -1.7, 12.1), t) for s in (-1, 1)]; [m.tube((0, 0, z), (0, -.9, z), .07, "metal", n=4) for z in (6.4, 11)]; m.tube((0, 0, 14.4), (0, -3.6, 12.1), .04, "metal", n=3); m.build("HKNeon%d" % (k + 1))
    m = Mesh(); m.quad((-3.9, -1.3, 4.3), (3.9, -1.3, 4.3), (3.9, -1.3, 16.2), (-3.9, -1.3, 16.2), "bamboo", (0, 0, 1.5, 2.3), double=True); [m.quad((s * 3.9, -1.3, 4.3), (s * 3.9, 0, 4.3), (s * 3.9, 0, 16.2), (s * 3.9, -1.3, 16.2), "bamboo", (0, 0, .25, 2.3), double=True) for s in (-1, 1)]; [m.box((0, -.7, z), (7.8, 1.1, .08), N + "b88a4a") for z in (4.4, 8.4, 12.4)]; m.build("Scaffold")
    m = Mesh(); coach(m, 11, 2.3, 4.5, "bus_side_hkg", "bus_front_hkg", N + "d8d8cc", .4); [m.box((0, y, .35), (1.9, 1.6, .5), D) for y in (-1.6, 1.6)]; m.tube((0, .8, 4.5), (0, -1.6, 5.9), .05, D, n=4); m.box((0, -1.6, 5.9), (1.3, .08, .06), "metal"); m.box((0, 5.54, .9), (.44, .08, .36), "headlight"); [m.box((s * .85, -5.54, .8), (.22, .08, .2), "taillight") for s in (-1, 1)]; m.build("DingDing")
    m = Mesh(); P = "carpaint#d02420"; small_car(m, 4.6, 1.76, P, ((-2.3, .4, .94), (-1.9, .3, 1.0), (1.05, .3, .96), (2.05, .34, .86), (2.3, .42, .72)), (-1.7, .95, .94, 1.48), roof=N + "d8dce0"); m.box((0, -.3, 1.62), (.62, .24, .2), AMBER); m.build("RedTaxi")
    m = Mesh(); tree(m, "bark#b0a898", "banyan", 7.0, 6.4, 5, 9); q = random.Random(3); [m.tube((x, y, q.uniform(.2, 1.6)), (x * .8, y * .8, 4), .045, "bark#b0a898", n=3) for x, y in [(cos(i * .9) * q.uniform(.5, 1.7), sin(i * .9) * q.uniform(.5, 1.7)) for i in range(9)]]; m.build("Banyan")
    m = Mesh(); m.box((0, 0, .28), (.72, 1.3, .07), N + "3a7ac8"); [m.tube((x - .03, y, .11), (x + .03, y, .11), .11, D, n=8, caps=True) for x in (-.3, .3) for y in (-.5, .5)]; m.path([(-.32, -.62, .3), (-.32, -.8, 1.1), (.32, -.8, 1.1), (.32, -.62, .3)], .025, "metal", 4); m.box((-.02, .1, .6), (.6, .8, .56), N + "b88a58"); m.box((.04, .22, 1.06), (.5, .5, .36), N + "c89a68"); m.box((0, .22, 1.06), (.54, .06, .38), N + "e8e0c8"); m.build("GoodsTrolley")
    m = Mesh(); G = N + "1c5a3c"; m.box((0, 0, 1.0), (3.6, 1.8, 1.9), G, mats={"-y": "metal"}); m.box((0, -.1, 2.7), (4.4, 2.8, .12), G); [m.tube((x, y, 1.9), (x, y, 2.7), .04, "metal", n=4) for x in (-1.7, 1.7) for y in (-.8, .8)]; m.quad((-1.7, .3, 1.96), (1.7, .3, 1.96), (1.7, .3, 2.6), (-1.7, .3, 2.6), AMBER, double=True); sign(m, 0, -1.52, 2.36, 2.4, .6, "daipai", False)
    [(m.tube((x, -2.4, 0), (x, -2.4, .72), .05, "metal", n=5), m.tube((x, -2.4, .72), (x, -2.4, .77), .5, W, n=10, caps=True), [m.tube((x + s * .75, -2.4, 0), (x + s * .75, -2.4, .42), .15, N + "c8382c", .17, 7, caps=True) for s in (-1, 1)]) for x in (-1.2, 1.2)]; m.build("DaiPaiDong")
    m = Mesh(); O = "metal#6a5a3a"; m.box((0, 0, .6), (2.2, 4.4, 1.4), "ashlar#a8a4a0", (0, 0, 1, .4)); m.loft([(-1.9, .5, .5, 0, 1.9), (-.8, .75, .72, 0, 2), (.9, .8, .85, 0, 2.1), (1.5, .6, .7, 0, 2.6)], O, 8, axis="y"); a = len(m.v); sphere(m, .92, 0, O, 10, 6); shift(m, a, 0, 1.7, 3.2); m.box((0, 2.5, 2.95), (.7, .6, .5), O); [m.box((s * .55, 2.1, 1.5), (.42, 1.6, .4), O) for s in (-1, 1)]; [m.box((s * .3, 2.52, 3.45), (.16, .1, .1), N + "17171c") for s in (-1, 1)]; m.build("BankLion")
    m = Mesh(); hill(m, ((-160, 0, 190, 300), (170, 60, 240, 340), (430, -20, 150, 260)), "andes#a8b8a0", "cliff#a8b0a0", 12, 14); m.build("PeakRidge")
    boulder("andesrock"); export("hongkong")


# ---------------------------------------------------------------- Valparaiso
def fronds(m, x, y, z, r, n=11, drop=2.2, w=.8, seed=1):
    q = random.Random(seed)
    for i in range(n):
        a = tau * i / n + q.uniform(-.1, .1); c, s = cos(a), sin(a); d = q.uniform(0, 1.2); P = lambda k, h, zz: (x + c * k - s * h, y + s * k + c * h, zz)
        m.quad(P(0, -w, z), P(0, w, z), P(r * .55, w, z + 1.7 - d), P(r * .55, -w, z + 1.7 - d), "frond", (0, 0, 1, .55), double=True); m.quad(P(r * .55, -w, z + 1.7 - d), P(r * .55, w, z + 1.7 - d), P(r, w * .5, z + .6 - drop - d), P(r, -w * .5, z + .6 - drop - d), "frond", (0, .55, 1, 1), double=True)


def valparaiso():
    reset(); D = N + "24262c"; W = N + "f4f0e4"; T = "tinroof"
    m = Mesh()                                                                  # a wedge of a building with a clock at the thin end
    pts = [(-4, -20), (4, -20), (15, 18), (-15, 18)]
    for i in range(4):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 4]; L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5; k = max(1, round(L / 8)); [m.quad((x0 + (x1 - x0) * j / k, y0 + (y1 - y0) * j / k, z0), (x0 + (x1 - x0) * (j + 1) / k, y0 + (y1 - y0) * (j + 1) / k, z0), (x0 + (x1 - x0) * (j + 1) / k, y0 + (y1 - y0) * (j + 1) / k, z0 + 8), (x0 + (x1 - x0) * j / k, y0 + (y1 - y0) * j / k, z0 + 8), "f_plan", (0, 0, 1, 1)) for j in range(k) for z0 in (-1, 7, 15)]
    m.face([(*p, 23) for p in pts], [(0, 0), (1, 0), (3, 5), (0, 5)], "roof"); block(m, 0, -15.6, 8.6, 8.6, 23, 32, "f_plan", None, 8, 9); clocks(m, 0, -15.6, 4.4, 28.4, 2.6); dome(m, [(5, 32), (4.4, 34.6), (2.6, 37), (1.2, 38), (1.1, 41), (.1, 45)], N + "4a7a6a", 10, 4, 0, -15.6); m.build("RelojTurri")
    m = Mesh(); Q = "f_alegre#f0e0a8"                                           # a palace that could not decide, so it has one of everything
    block(m, 0, 0, 26, 16, -2, 10, Q, None, 8, 8); gable(m, 0, 0, 26, 16, 10, 6.5, "kawara#7a5a5a", Q, "x"); [(block(m, s * 9, -8.6, 7, 4, -2, 13, Q, None, 7, 8), gable(m, s * 9, -8.6, 7, 4, 13, 4.6, "kawara#7a5a5a", Q)) for s in (-1, 1)]; block(m, 14, 5, 7, 7, -2, 18, Q, None, 7, 8); dome(m, [(5, 18), (3.4, 21), (1, 25), (.1, 28)], "kawara#7a5a5a", 8, 4, 14, 5); m.box((0, -10.6, 3.6), (11, 4.4, .4), W); [m.tube((x, -12.4, -1), (x, -12.4, 3.5), .2, W, n=6) for x in (-5, -1.7, 1.7, 5)]; m.build("Palacio")
    m = Mesh(); block(m, 0, 9, 13, 26, -2, 10, "f_plan#f4f0e8", None, 8, 10); gable(m, 0, 9, 13, 26, 10, 7, "tileroof", "ashlar#f0ece0"); block(m, 0, -5, 6.4, 6, -2, 19, "ashlar#f0ece0", None, 6, 8); m.quad((-1.4, -8.06, 0), (1.4, -8.06, 0), (1.4, -8.06, 4), (-1.4, -8.06, 4), N + "4a2a1c"); clocks(m, 0, -5, 3.24, 15, 1.4); dome(m, [(4.2, 19), (2.2, 25), (.05, 36)], N + "5a8a78", 8, 5, 0, -5); m.build("Iglesia")
    m = Mesh(); A = "f_lata#f0c83a"; block(m, 0, 0, 12, 8, -18, 7, A, None, 8, 8); gable(m, 0, 0, 12, 8, 7, 3.2, T, A, "x"); m.quad((-3, 4.05, .2), (3, 4.05, .2), (3, 4.05, 3.8), (-3, 4.05, 3.8), D); sign(m, 0, -4.06, 4.2, 9, 1.2, "reina"); [m.box((s * 7, 0, -.2), (2.6, 8, .3), N + "8a5a34") for s in (-1, 1)]; [m.tube((s * 7.8, y, -18), (s * 7.8, y, -.2), .16, N + "8a5a34", n=5) for s in (-1, 1) for y in (-3.6, 3.6)]; m.build("AscensorTop")
    m = Mesh(); block(m, 0, 0, 12, 7, -1, 5.4, "f_plan#a8d0c8", None, 8, 8); m.quad((-3, -3.56, 0), (3, -3.56, 0), (3, -3.56, 3.6), (-3, -3.56, 3.6), D); sign(m, 0, -3.62, 3.9, 9, 1.2, "reina", False); gable(m, 0, 0, 12, 7, 5.4, 2.6, T, "f_plan#a8d0c8", "x"); m.build("AscensorBase")
    m = Mesh(); m.box((0, 0, 1.7), (2.5, 3.4, 2.7), "ascensor", (0, 0, 1, 1)); m.box((0, 0, 3.2), (2.8, 3.8, .3), N + "e8d8b8"); m.box((0, 0, .1), (2.2, 3, .5), "metal"); m.build("AscensorCar")
    for name, c in (("PortCrane", "e8a02a"), ("PortCrane2", "2a7ac8")):         # container cranes: legs over the quay, boom over the water (+Y)
        m = Mesh(); K = N + c; [m.box((x, y, 14), (1.5, 1.5, 30), K) for x in (-9, 9) for y in (-9, 9)]; [m.box((0, y, z), (19.5, 1.1, 1.6), K) for y in (-9, 9) for z in (13, 28)]; [m.box((x, 0, z), (1.1, 19, 1.4), K) for x in (-9, 9) for z in (13, 28)]; [m.box((x, 14, 31), (1.2, 66, 1.8), K) for x in (-2.6, 2.6)]; [m.tube((0, y, 31), (0, 5, 50), .3, K, n=4) for y in (-17, 26, 45)]; m.box((0, 5, 41), (1.4, 1.4, 20), K); [m.box((0, y, 31.4), (6, .8, .8), K) for y in range(-16, 47, 9)]; m.box((0, -14, 33.6), (6, 7, 4), W); m.box((3.8, 14, 28.6), (2.2, 3, 2.6), "carglass"); m.box((0, 5, 51.4), (1.1, 1.1, 1.1), RED); [m.tube((x, 24, 30), (x, 24, 17), .08, D, n=3) for x in (-2.4, 2.4)]; m.box((0, 24, 15.6), (6.1, 2.4, 2.6), "container#2a6ab0", (0, 0, 2, 1)); m.build(name)
    m = Mesh(); q = random.Random(8); tint = ("c8482a", "2a6ab0", "e0a82a", "3a8a5a", "e8e4dc", "8a3a5a")
    for x in range(4):
        for y in range(2): [m.box((x * 6.4 - 9.6, y * 2.7 - 1.35, k * 2.6 + 1.3), (6.1, 2.45, 2.58), "container#" + q.choice(tint), (0, 0, 2, 1)) for k in range(q.choice((2, 3, 3, 4)))]
    m.build("Containers")
    m = Mesh(); m.loft([(-62, 6, 3.4, 0, 3), (-56, 10, 4.6, 0, 1.8), (44, 10, 4.6, 0, 1.8), (62, .8, 3.4, 0, 4)], N + "2a4a7a", 10, axis="y"); m.box((0, -4, 6.6), (18.4, 104, 1), N + "a83a2a"); block(m, 0, -50, 16, 9, 7, 24, "f_lata2#ffffff", "roof", 8, 8); m.box((0, -50, 25.4), (21, 5, 3), W, mats={"+y": "carglass", "-y": "carglass"}); m.tube((0, -57, 7), (0, -57, 27), 2, N + "d8843a", 1.7, 9, caps=True)
    for y in range(-38, 44, 7): [m.box((x, y, 8.4 + k * 2.6), (2.45, 6.2, 2.58), "container#" + q.choice(tint), (0, 0, 2, 1)) for x in (-6.3, -3.15, 0, 3.15, 6.3) for k in range(q.choice((1, 2, 3)))]
    m.build("CargoShip")
    m = Mesh(); m.loft([(-4.4, 1.1, .7, 0, .5), (-2, 1.6, .9, 0, .2), (2, 1.4, .9, 0, .2), (4.6, .2, .5, 0, .9)], N + "e8b02a", 8, axis="y"); m.box((0, -.4, .9), (2.6, 6, .14), W); m.box((0, -1.4, 1.7), (1.5, 1.7, 1.5), N + "c8382a", mats={"+y": "carglass"}); m.box((0, -1.4, 2.5), (1.8, 2.1, .12), W); m.build("Lancha")
    m = Mesh(); S = N + "5a4434"; m.box((0, 0, .2), (7, 5, 1), "curb"); q = random.Random(2)                                                                   # they were here before the port
    for x, y, a in ((-1.8, -.8, .3), (.6, .9, 2.2), (2.1, -1.1, 4.4), (-1.2, 1.5, 5.4)):
        k = len(m.v); m.loft([(-1.1, .12, .1, 0, .16), (-.3, .42, .36, 0, .38), (.35, .36, .42, 0, .56), (.7, .2, .28, 0, 1.1), (.95, .16, .16, 0, 1.36), (1.2, .06, .07, 0, 1.34)], S, 7, axis="y"); [m.quad((s * .3, .1, .3), (s * .3, .5, .3), (s * .9, .3, .02), (s * .9, 0, .02), S, double=True) for s in (-1, 1)]; c, s_ = cos(a), sin(a); m.v[k:] = [(p[0] * c - p[1] * s_ + x, p[0] * s_ + p[1] * c + y, p[2] + .7) for p in m.v[k:]]
    m.build("SeaLions")
    m = Mesh(); H = 9.6; n = 20                                                 # painted stairs to a lookout, up to +Y
    for i in range(n): z0, z1, y0, y1 = H * i / n, H * (i + 1) / n, i * .62, (i + 1) * .62; v = (i % 8) / 8; m.quad((-4, y0, z0 - .02), (4, y0, z0 - .02), (4, y0, z1), (-4, y0, z1), "stairs", (0, 1 - v - .125, 2, 1 - v - .03)); m.quad((-4, y0, z1), (4, y0, z1), (4, y1, z1), (-4, y1, z1), "curb", (0, 0, 2, .2))
    [m.quad((s * 4, 0 if s > 0 else n * .62, -1 if s > 0 else -1), (s * 4, n * .62 if s > 0 else 0, -1), (s * 4, n * .62 if s > 0 else 0, H if s > 0 else 0), (s * 4, 0 if s > 0 else n * .62, 0 if s > 0 else H), "curb", (0, 0, 3, 2)) for s in (-1, 1)]; [m.tube((s * 3.8, 0, 1), (s * 3.8, n * .62, H + 1), .05, "metal", n=4) for s in (-1, 1)]
    m.box((0, n * .62 + 4, H - 5), (12, 8, 10.4), "curb", (0, 0, 2, 2)); m.box((0, n * .62 + 7.9, H + 2), (12, .3, 4), "mural_75", mats={"+y": "curb"}); [m.box((s * 5.9, n * .62 + 4, H + .8), (.1, 7.8, 1), "metal") for s in (-1, 1)]; m.build("PaintedStairs")
    m = Mesh(); C = N + "c89a62"; m.loft([(-.52, .1, .08, 0, .1), (-.3, .17, .14, 0, .14), (.15, .16, .14, 0, .14), (.4, .1, .1, 0, .13)], C, 7, axis="y"); m.loft([(.36, .08, .09, .06, .12), (.52, .1, .09, .08, .1), (.72, .04, .045, .1, .07)], C, 7, axis="y"); [m.box((.08 + s * .08, .46, .2), (.05, .08, .07), N + "7a5230") for s in (-1, 1)]; [m.tube((.12, y, .07), (.42, y + .05, .05), .04, C, .03, 5) for y in (-.3, -.18, .18, .3)]; m.tube((0, -.5, .1), (.3, -.66, .04), .03, C, n=4); m.build("DogNap")
    m = Mesh(); m.tube((0, 0, -.3), (0, 0, 8.4), .16, "bark#8a7a6a", .12, 6); q = random.Random(5); [m.box((0, 0, z), (1.9, .1, .1), "bark#8a7a6a") for z in (7.2, 7.8)]; m.tube((.3, 0, 6.2), (.3, 0, 7), .24, "metal", n=7, caps=True)                                                              # more cable than pole
    for i in range(11): z = q.uniform(6.6, 7.9); x = q.uniform(-.9, .9); m.path([(x, s * k * 3.75, z - .9 * (1 - (1 - k / 2) ** 2) * q.uniform(.7, 1.3)) for s in (q.choice((-1, 1)),) for k in range(3)], .025, D, 3, False)
    [m.tube((.2 * cos(a), .2 * sin(a), 6.7), (.45 * cos(a + 1), .45 * sin(a + 1), 5.6 + (a % 1)), .03, D, n=3) for a in range(7)]; m.build("Poste")
    m = Mesh(); q = "bark#a89888"; [m.tube((0, 0, z), (0, 0, z + 2.05), r, q, r2, 9, (0, 0, 1, 1)) for z, r, r2 in ((-.3, .5, .56), (1.75, .56, .52), (3.8, .52, .4), (5.85, .4, .3))]; fronds(m, 0, 0, 7.8, 3.6, 12, 1.2, .55, 4); m.build("Palmera")
    m = Mesh(); m.tube((0, 0, -.2), (.2, 0, 2.2), .12, "bark", .08, 5); [m.quad((x - w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x - w, y, z + h), "buganvilla", double=True) for x, y, z, w, h, d in ((0, 0, .9, 1.5, 2.6, .5), (.2, .3, 1.1, 1.3, 2.4, -.9), (0, -.2, .3, 1.0, 1.8, 1.1))]; m.build("Buganvilla")
    m = Mesh(); coach(m, 11, 2.5, 3.15, "bus_side_vap", "bus_front_vap", N + "d8d4c8", .45); tyres(m, 2.5, (-3.4, 3.4), .48); [m.tube((s * .35, .6, 3.15), (s * .5, -5.2, 5.6), .04, D, n=4) for s in (-1, 1)]; m.box((0, .7, 3.3), (1.4, 2.2, .3), N + "b8b4a8"); [m.box((s * .85, 5.54, .85), (.34, .08, .24), "headlight") for s in (-1, 1)]; [m.box((s * .9, -5.54, .9), (.24, .08, .22), "taillight") for s in (-1, 1)]; m.build("Trole")
    m = Mesh(); P = "carpaint#1c1c22"; small_car(m, 4.3, 1.72, P, ((-2.15, .4, .92), (-1.8, .3, .98), (1.0, .3, .94), (1.95, .34, .84), (2.15, .42, .7)), (-1.6, .95, .92, 1.46), roof=N + "f0b81c"); m.box((0, -.2, 1.62), (.7, .26, .22), AMBER); m.build("Colectivo")
    m = Mesh(); m.tube((-3, -.9, 5.7), (3, -.9, 5.7), .02, "metal", n=3); m.quad((-3, -.9, 4.2), (3, -.9, 4.2), (3, -.9, 5.74), (-3, -.9, 5.74), "washing", double=True); [m.box((s * 3, -.45, 5.7), (.06, .95, .06), "metal") for s in (-1, 1)]; m.build("Estendal")
    m = Mesh(); m.box((0, -.7, 4.36), (7, 1.4, .16), N + "8a5a34"); [m.tube((s * 3.4, -1.3, 4.4), (s * 3.4, -1.3, 7.2), .07, W, n=4) for s in (-1, 0, 1)]; [m.box((0, -1.3, z), (7, .07, .07), W) for z in (5.0, 5.4)]; [m.quad((x - .8, -1.36, 4.5), (x + .8, -1.36, 4.5), (x + .8, -1.36, 5.7), (x - .8, -1.36, 5.7), "buganvilla", double=True) for x in (-2.2, 1.9)]; m.quad((-3.7, -1.5, 7.1), (3.7, -1.5, 7.1), (3.7, 0, 7.9), (-3.7, 0, 7.9), T, (0, 0, 2, .5), double=True); m.build("Balcon")
    m = Mesh(); gable(m, 0, 0, 7.9, 15.8, 0, 2.3, T, "f_lata#ffffff", over=.3); m.box((2, -3, 2.2), (1, 1, 2.4), N + "9a5a40"); m.build("LataRoof")
    m = Mesh(); hill(m, ((-420, 60, 150, 330), (0, 0, 190, 420), (420, 40, 160, 340)), "andes#c0b890", "cliff#b8a888", 21, 14); q = random.Random(3)            # the hills go on, and so do the houses
    for i in range(170):
        cx, cy, H, R = ((-420, 60, 150, 330), (0, 0, 190, 420), (420, 40, 160, 340))[i % 3]; a = q.uniform(pi * 1.05, pi * 1.95); f = q.uniform(.45, .9); z = H * (1 - f) ** 1.1; x, y = cx + R * f * cos(a), cy + R * f * sin(a); w = q.uniform(9, 15); m.box((x, y, z + 2), (w, w, 14), "f_lata#" + q.choice(("f0a090", "f0d080", "90c8d0", "e890b0", "a0d0a0", "f8f4e8", "b8a0e0", "f0b070")), (0, 0, 2, 2), mats={"+z": T, "-z": None})
    m.build("Cerros")
    boulder("andesrock"); export("valparaiso")


# ---------------------------------------------------------------- Los Angeles
STROKES = {"H": "0 0 0 1/1 0 1 1/0 .5 1 .5", "I": ".5 0 .5 1", "L": "0 0 0 1/0 0 1 0", "Y": ".5 0 .5 .5/.5 .5 0 1/.5 .5 1 1", "W": "0 1 .22 0/.22 0 .5 .8/.5 .8 .78 0/.78 0 1 1", "O": "0 0 0 1/1 0 1 1/0 0 1 0/0 1 1 1", "D": "0 0 0 1/0 0 .7 0/0 1 .7 1/.7 0 1 .3/1 .3 1 .7/1 .7 .7 1"}


def letter(m, ch, at, a, w, h, t, mat):
    """One letter of sheet metal, facing outwards from the middle of a circle, on two posts"""
    ox, oy, oz = at; P = lambda u, v, d=0.: (ox + (u - .5) * w * cos(a) + d * sin(a), oy + (u - .5) * w * sin(a) - d * cos(a), oz + v * h)
    for x0, z0, x1, z1 in [map(float, k.split()) for k in STROKES[ch].split("/")]:
        dx, dz = (x1 - x0) * w, (z1 - z0) * h; L = (dx * dx + dz * dz) ** .5; nx, nz = -dz / L * t / 2, dx / L * t / 2; ex, ez = dx / L * t / 2, dz / L * t / 2
        Q = [((x0 * w - ex + s * nx) / w, (z0 * h - ez + s * nz) / h) for s in (-1, 1)] + [((x1 * w + ex + s * nx) / w, (z1 * h + ez + s * nz) / h) for s in (1, -1)]
        m.quad(P(*Q[0]), P(*Q[3]), P(*Q[2]), P(*Q[1]), mat, double=True)
    [m.tube(P(u, -.7, -.6), P(u, .8, -.6), .35, "metal", n=4) for u in (.1, .9)]


def la():
    reset(); D = N + "24262c"; W = N + "f4f0e8"; MET = N + "8a8e94"; O = "headlight#ffd8a0"
    m = Mesh(); q = random.Random(4); humps = ((0, 0, 170, 430), (-300, 90, 120, 260), (310, 70, 130, 280)); hill(m, humps, "meadow#d8c090", "cliff#d0b898", 9, 18)      # the letters, on the hill they are always on
    for i, ch in enumerate("HILLYWOOD"): a = (i - 4) * .135; letter(m, ch, (238 * sin(a), -238 * cos(a), 92 + q.uniform(-2, 2)), a, 23, 40, 8, "headlight#fff4e8")
    m.tube((40, 20, 168), (40, 20, 215), 1.2, "metal", .3, 4); m.box((40, 20, 215), (1.6, 1.6, 1.6), RED); m.build("HillySign")
    m = Mesh(); C = "ashlar#f4ecdc"; G = N + "4a8a78"                             # the finish: three domes and a terrace
    block(m, 0, 2, 58, 16, -16, 7, C, "roof", 8, 8); block(m, 0, -5, 17, 14, -16, 10, C, "roof", 8, 8); m.box((0, 2, 7.3), (60, 17.4, .7), W); m.box((0, -5, 10.3), (18.4, 15.2, .7), W); [m.quad((x - .8, -6.06 + (0 if abs(x) > 9 else -6.02), 1.6), (x + .8, -6.06 + (0 if abs(x) > 9 else -6.02), 1.6), (x + .8, -6.06 + (0 if abs(x) > 9 else -6.02), 6), (x - .8, -6.06 + (0 if abs(x) > 9 else -6.02), 6), O) for x in (-26, -22, -18, -14, -6, 6, 14, 18, 22, 26)]
    m.quad((-2.2, -12.08, 0), (2.2, -12.08, 0), (2.2, -12.08, 6.4), (-2.2, -12.08, 6.4), O); dome(m, [(8.6, 10.6), (8.6, 14.4)], C, 18, 6, 0, -3); dome(m, [(9.2, 14.4), (8.8, 17.4), (7, 20.6), (4, 22.8), (.1, 23.8)], G, 18, 6, 0, -3); m.quad((-.9, -11.9, 15), (.9, -11.9, 15), (.5, -7, 21.9), (-.5, -7, 21.9), D)
    for s in (-1, 1): dome(m, [(5.4, 7.6), (5.4, 9.8)], C, 14, 6, s * 23, 2); dome(m, [(5.8, 9.8), (5.4, 12), (3.8, 14.2), (.1, 15.4)], G, 14, 6, s * 23, 2)
    m.box((0, -13, -8.2), (74, 20, 16.4), "ashlar#d8d0c0", (0, 0, 8, 2)); [m.box((x, -22.8, .5), (.5, .4, 1.1), C) for x in range(-36, 37, 6) if abs(x) > 6]; [m.box((s * 21.5, -22.8, 1.1), (30, .5, .25), C) for s in (-1, 1)]; m.build("Observatory")
    m = Mesh(); K = "bark#a08a70"                                                # the pier runs out to sea, -Y
    m.box((0, -86, -.35), (28, 172, .7), K, (0, 0, 2, 12), mats={"+z": "pierdeck"}); [m.tube((x, y, -7), (x, y, -.6), .5, K, n=5) for x in (-12, 0, 12) for y in range(-168, 0, 14)]; [m.box((s * 13.8, -86, .75), (.12, 172, .1), W) for s in (-1, 1)]; [m.box((s * 13.8, y, .4), (.14, .14, .9), W) for s in (-1, 1) for y in range(-170, 0, 6)]; m.box((0, -171.8, .75), (28, .12, .1), W)
    [m.box((s * 6.4, -3, 3.4), (.7, .7, 7), N + "1c4a7a") for s in (-1, 1)]; m.box((0, -3, 8), (14.4, .5, 3.4), N + "1c4a7a", mats={"+y": "pierarch", "-y": "pierarch"})
    a = len(m.v); ferris(m, 17, 21, 16, W, N + "e8483a", "headlight#ff8ab0", 2.0, size=2.4); shift(m, a, 0, -128, 0); m.box((6, -30, 2.6), (13, 18, 5.2), "f_deco#f8d8c0", (0, 0, 2, 1)); gable(m, 6, -30, 13, 18, 5.2, 3, "tinroof#e85a5a", N + "f8d8c0"); m.build("LAPier")
    m = Mesh(); P = lambda f: (-60 * cos(tau * f) * .5, -14 * sin(tau * f) * .5, 7 + 6.5 * sin(tau * f * 2 + .6) * (1 if f < .5 else .4)); n = 36                      # a coaster that has never once been closed for the weather
    R = N + "f0b81c"
    for i in range(n):
        a, b = Vector(P(i / n)), Vector(P((i + 1) / n)); [m.tube(a + Vector((0, 0, z)), b + Vector((0, 0, z)), .22, R, n=4) for z in (0, .9)]
        if i % 2 == 0: m.tube((a.x, a.y, -.3), a, .2, W, n=4)
    for i in range(4): p = Vector(P((3 + i * .55) / n)); m.box((p.x, p.y, p.z + 1.7), (1.5, 1.4, 1.3), N + "d82a4a")
    m.build("PierCoaster")
    m = Mesh(); C = N + "ece6d8"                                                # thirteen floors, stacked like records
    [(m.tube((0, 0, z), (0, 0, z + 2.3), 12, "carglass", n=24), m.tube((0, 0, z + 2.3), (0, 0, z + 3.5), 13.6, C, 13.6, 24, caps=True)) for z in [4 + k * 3.5 for k in range(12)]]; block(m, 0, 0, 30, 30, -3, 4.2, "s_lobby", "roof", 8, 4.2); m.tube((0, 0, 46), (0, 0, 49), 7, C, n=18, caps=True); m.tube((0, 0, 49), (3, 0, 66), .7, "metal", .15, 6); m.box((3, 0, 66), (.9, .9, .9), RED); m.build("RecordStack")
    m = Mesh(); C = "f_deco#f0c8a8"; T = N + "2a7a78"                            # the picture palace
    block(m, 0, 11, 34, 22, -3, 17, C, "roof", 8, 8); block(m, 0, 1.4, 11, 5, -3, 25, C, None, 8, 8); [m.box((x, -1.3, 15), (.7, .5, 26 - abs(x) * 1.7), T) for x in (-4.6, -2.3, 0, 2.3, 4.6)]; pts = [(5.2, 25), (3.4, 28), (3.2, 31), (1.2, 35), (.1, 42)]; dome(m, pts, T, 8, 4, 0, 1.4)
    m.box((0, -3, 5.6), (22, 6, 2.9), N + "c2271f", mats={"-y": "marquee", "+x": "marquee", "-x": "marquee"}); m.box((0, -3, 4.06), (21, 5.6, .1), O); sign(m, 0, -6.1, 7.8, 13, 2.4, "palace"); [m.quad((x - 2, -.06, 0), (x + 2, -.06, 0), (x + 2, -.06, 3.7), (x - 2, -.06, 3.7), O) for x in (-13, -8.6, 8.6, 13)]; m.box((0, -1.2, 1.4), (2.6, 2, 2.8), "carglass"); [m.quad((x - 2.2, -.08, 8), (x + 2.2, -.08, 8), (x + 2.2, -.08, 14), (x - 2.2, -.08, 14), "ts_%d" % k) for x, k in ((-12, 1), (12, 4))]; m.build("MoviePalace")
    m = Mesh(); block(m, 0, 0, 13, 9, -2, 4.3, "ashlar#f4ecdc", "roof", 8, 4); m.quad((-5.4, -4.56, .9), (5.4, -4.56, .9), (5.4, -4.56, 3), (-5.4, -4.56, 3), O); m.box((0, -5, 3.7), (13.6, 1.6, .9), N + "c2271f", mats={"-y": "donuts"}); q = random.Random(6); [m.tube((x, 0, 4), (x, 0, 7), .25, D, n=5) for x in (-3, 3)]      # visible from the air, which is the idea
    ring = lambda r0, r1, mat, y0, y1, z=0: [m.quad(*[((r0 + r1 * cos(b)) * cos(a), r1 * sin(b) * 1.0, 12.4 + (r0 + r1 * cos(b)) * sin(a)) for a, b in ((a0, b0), (a0, b1), (a1, b1), (a1, b0))], mat) for i in range(18) for j in range(y0, y1) for a0, a1, b0, b1 in ((tau * i / 18, tau * (i + 1) / 18, tau * j / 8, tau * (j + 1) / 8),)]
    ring(4.4, 2.3, N + "c88a48", 0, 8); ring(4.4, 2.42, N + "f07aa8", 4, 8)
    for _ in range(46): a, b = q.uniform(0, tau), -q.uniform(.5, 2.6); r = 4.4 + 2.5 * cos(b); m.box((r * cos(a), 2.5 * sin(b), 12.4 + r * sin(a)), (.5, .2, .18) if q.random() < .5 else (.18, .2, .5), N + q.choice(("ffe83a", "38c8ff", "ffffff", "58e868")))
    m.build("DonutShop")
    m = Mesh(); C = "f_mission#f8ecd8"; [(block(m, s * 9, 0, 6, 6, -2, 9, "ashlar#f0e4cc", None, 6, 6), m.box((s * 9, 0, 9.3), (7, 7, .6), W), dome(m, [(3, 9.6), (2.6, 11), (.1, 12.6)], "tileroof", 8, 4, s * 9, 0)) for s in (-1, 1)]; m.box((0, 0, 8), (13, 2, 2.4), "ashlar#f0e4cc", mats={"-y": "lot", "+y": "lot"}); m.box((0, -.6, 1), (11.6, .2, .16), RED); m.box((-6.9, -4.6, 1.5), (1.8, 1.8, 3), "carglass"); m.box((-6.9, -4.6, 3.1), (2.2, 2.2, .2), W); m.build("StudioGate")
    m = Mesh(); C = N + "d8c8a8"; block(m, 0, 0, 34, 44, -3, 11, "f_metal#f0e0c0", None, 17, 14)
    for i in range(8): a0, a1 = pi * i / 8, pi * (i + 1) / 8; m.quad((17 * cos(a0), -22, 11 + 5 * sin(a0)), (17 * cos(a0), 22, 11 + 5 * sin(a0)), (17 * cos(a1), 22, 11 + 5 * sin(a1)), (17 * cos(a1), -22, 11 + 5 * sin(a1)), "tinroof", (0, 0, 5, 1), double=True)
    [m.face([(s * 17 * cos(pi * i / 8) * 1.0, s * 22, 11 + 5 * sin(pi * i / 8)) for i in range(9)], [(i / 4, sin(pi * i / 8)) for i in range(9)], C) for s in (-1, 1)]; [m.face([(17 * cos(pi * i / 8), -22, 11 + 5 * sin(pi * i / 8)) for i in range(8, -1, -1)], [(0, 0)] * 9, C)]; m.quad((-7, -22.08, 0), (7, -22.08, 0), (7, -22.08, 8.4), (-7, -22.08, 8.4), N + "4a6a7a"); sign(m, 11.6, -22.1, 5, 5, 5, N + "1c2a3a", False); [m.box((s * 17.1, y, 4), (.3, 3, 8), C) for s in (-1, 1) for y in (-14, 0, 14)]; m.build("SoundStage")
    m = Mesh(); [m.tube((x, y, -2), (x * .7, y * .7, 22), .35, MET, .28, 5) for x in (-5, 5) for y in (-5, 5)]; [m.path([(5, -5, z), (5, 5, z), (-5, 5, z), (-5, -5, z), (5, -5, z)], .14, MET, 4) for z in (6, 13)]; m.tube((0, 0, 21.6), (0, 0, 31), 5.4, N + "f0e4c8", 5.4, 14, caps=True); dome(m, [(5.8, 31), (3, 34), (.1, 35.4)], N + "c2271f", 14, 4); [m.quad((-4.6, s * 5.5, 24), (4.6, s * 5.5, 24), (4.6, s * 5.5, 29), (-4.6, s * 5.5, 29), "lot", double=True) for s in (-1, 1)]; m.build("LotTank")
    m = Mesh(); F = N + "4a3426"; TAR = N + "15131a"; m.tube((0, 0, -.6), (0, 0, .12), 19, "curb", 19, 20, caps=True); m.tube((0, 0, -.5), (0, 0, .2), 17.6, TAR, 17.6, 20, caps=True); q = random.Random(2); [sphere(m, r, .2, N + "2a2630", 8, 4, cx=x, cy=y) for x, y, r in ((-8, -6, .9), (6, -9, .6), (3, 8, 1.1), (-3, -11, .5))]
    for x, y, k, a, z in ((5, 2, 1.0, 1.9, -.2), (-7, 4, .62, -.4, .2), (-9.5, -1.5, .9, 1.4, -1.9)):                          # one of them has already worked out what is happening
        i = len(m.v); m.loft([(-2.6, .7, .9, 0, 2.7), (-1.6, 1.4, 1.5, 0, 3.0), (.6, 1.6, 1.8, 0, 3.6), (1.9, 1.0, 1.2, 0, 4.2)], F, 9, axis="y"); sphere(m, 1.15, 4.6, F, 9, 6, cy=2.9); [m.tube((sx * .9, sy, 2.8), (sx * .9, sy, 0), .5, F, .44, 6) for sx in (-1, 1) for sy in (-1.5, 1.3)]; m.path([(0, 3.8, 4.4), (0, 4.6, 3.2), (0, 4.7, 1.9), (0, 5.3, 1.2)], .28, F, 6); [m.path([(sx * .55, 3.6, 3.9), (sx * 1.1, 4.8, 3.2), (sx * 1.0, 5.9, 3.6), (sx * .4, 6.3, 4.4)], .15, N + "f0e8d0", 5) for sx in (-1, 1)]; [m.quad((sx * .9, 2.7, 5.2), (sx * 2.0, 2.3, 5.0), (sx * 1.9, 2.2, 3.7), (sx * .9, 2.7, 4.0), F, double=True) for sx in (-1, 1)]
        c, s_ = cos(a), sin(a); m.v[i:] = [((p[0] * c - p[1] * s_) * k + x, (p[0] * s_ + p[1] * c) * k + y, p[2] * k + z) for p in m.v[i:]]
    m.build("TarPit")
    m = Mesh()                                                                  # downtown, five miles off in the haze
    for x, y, w, h, mat in ((-150, 10, 44, 120, "f_office"), (-95, -20, 40, 168, "f_glass"), (-50, 20, 46, 210, "f_office"), (62, 24, 44, 236, "f_glass"), (108, -10, 46, 182, "f_office"), (158, 14, 40, 140, "f_glass"), (205, 0, 50, 92, "f_deco"), (-205, 0, 52, 84, "f_deco")): block(m, x, y, w, w, -10, h, mat, "roof", 28, 28); m.box((x, y, h + 1), (w * .5, w * .5, 5), D)
    for r, z0, z1 in ((27, -10, 170), (24, 170, 232), (20, 232, 262)): m.tube((4, 0, z0), (4, 0, z1), r, "f_office#f4e8d8", r, 14, (0, 0, 7, (z1 - z0) / 28), caps=True)
    dome(m, [(20, 262), (19, 272), (14, 280)], "headlight#ffe0b0", 14, 4, 4, 0); m.build("Downtown")
    m = Mesh(); q = random.Random(12)                                           # every lane, both ways, any time of day
    for x, f in ((-7.6, 1), (-3.8, 1), (3.8, -1), (7.6, -1)):
        y = -23 + q.uniform(0, 3)
        while y < 21: L = q.choice((4.2, 4.6, 5.2)); h = q.choice((.5, .55, .9)); c = "carpaint#" + q.choice(("e8e8e4", "2a2c34", "8a8e98", "b8302a", "2a5a8a", "d8c8a0")); m.box((x, y, .75), (1.85, L, .8), c); m.box((x, y - .2 * f, 1.15 + h / 2), (1.6, L * .5, h), "carglass", taper=(.85, .75), mats={"+z": c}); m.box((x, y - f * L / 2, .8), (1.6, .06, .2), "taillight"); m.box((x, y + f * L / 2, .75), (1.6, .06, .2), "headlight"); y += L + q.uniform(1.2, 3)
    m.build("FreewayJam")
    m = Mesh(); m.box((0, 0, 4), (17, 9, .5), W); m.box((0, 0, 5.6), (15.6, 7.6, 2.8), "carglass"); m.box((0, -.6, 7.2), (18.4, 11, .4), W); m.box((-5, 2, 5.6), (4, 4.4, 3), "corten"); m.quad((-7.6, -3.86, 4.4), (7.6, -3.86, 4.4), (7.6, -3.86, 6.9), (-7.6, -3.86, 6.9), "headlight#ffcf90"); [m.box((x, -3.9, 5.6), (.14, .1, 2.8), D) for x in (-5, -2.5, 0, 2.5, 5)]; [m.tube((x, -3.6, -9), (x, -3.6, 4), .22, MET, n=5) for x in (-7, -2.4, 2.4, 7)]; [m.tube((a, -3.6, -5), (a + 4.6, -3.6, 3.6), .1, MET, n=4) for a in (-7, 2.4)]; m.box((0, -4.9, 4.9), (16.8, .06, 1), "metal"); m.build("StiltHouse")
    for name, h, r, lean, seed in (("SkyPalm", 17.5, 2.5, .5, 3), ("SkyPalm2", 13.5, 2.4, -.7, 5)):            # taller than anything they were planted in front of
        m = Mesh(); q = "bark#b0a08c"; P = [(lean * (z / h) ** 2, 0, z) for z in (-.3, h * .3, h * .65, h)]; [m.tube(a, b, ra, q, rb, 6, (0, 0, 1, 3)) for a, b, ra, rb in zip(P, P[1:], (.34, .22, .18), (.22, .18, .16))]; m.loft([(h - 1.9, .5, .5, lean * .9, 0), (h - .4, .7, .7, lean, 0), (h + .1, .3, .3, lean, 0)], N + "8a7048", 6); fronds(m, lean, 0, h, r, 10, 1.0, .5, seed); m.build(name)
    m = Mesh(); [m.quad((-w * cos(a), -w * sin(a), -.7), (w * cos(a), w * sin(a), -.7), (w * cos(a), w * sin(a), h), (-w * cos(a), -w * sin(a), h), "chaparral", double=True) for a, w, h in ((.2, 2.3, 2.9), (1.3, 2.0, 2.6), (2.4, 2.1, 2.3))]; m.build("Chaparral")
    m = Mesh(); B = N + "5ab8d8"; [m.tube((x, y, -.4), (x * .9, y * .9, 2.2), .13, W, n=5) for x in (-1.9, 1.9) for y in (-1.6, 1.6)]; m.box((0, 0, 2.3), (5.4, 4.8, .2), W); m.box((0, .3, 3.6), (3.6, 3, 2.5), B, mats={"-y": "carglass"}); m.quad((-2.3, -1.9, 5.3), (2.3, -1.9, 5.3), (2.3, 2.2, 4.7), (-2.3, 2.2, 4.7), W, double=True); m.quad((2.7, -.8, 2.3), (6.6, -.8, 0), (6.6, .8, 0), (2.7, .8, 2.3), "pierdeck", double=True); m.tube((-2.4, -2.1, 2.3), (-2.4, -2.1, 6.4), .05, "metal", n=4); m.quad((-2.4, -2.1, 5.6), (-1.1, -2.1, 5.6), (-1.1, -2.1, 6.4), (-2.4, -2.1, 6.4), N + "f0c81c", double=True); m.build("LifeguardHut")
    m = Mesh(); m.tube((0, 0, 0), (.2, 0, 2.3), .04, W, n=4); a = len(m.v); [m.face([(.2, 0, 2.6), (.2 + 1.5 * cos(tau * i / 8), 1.5 * sin(tau * i / 8), 2.0), (.2 + 1.5 * cos(tau * (i + 1) / 8), 1.5 * sin(tau * (i + 1) / 8), 2.0)], [(.5, 1), (0, 0), (1, 0)], N + ("f05a8a" if i % 2 else "fff4e0")) for i in range(8)]; m.box((1.4, .3, .06), (.9, 1.9, .05), N + "38b8b0"); m.build("BeachBrolly")
    m = Mesh(); m.tube((0, 0, 0), (0, 0, 3.7), .045, "metal", n=5); m.quad((-.42, -.06, 1.5), (.42, -.06, 1.5), (.42, -.06, 3.7), (-.42, -.06, 3.7), "parkingrules", double=True); m.build("ParkingSign")
    m = Mesh(); coach(m, 12, 2.55, 3.2, "bus_side_lax", "bus_front_lax", N + "e8e4dc", .45); tyres(m, 2.55, (-3.6, 3.8), .5); m.box((0, -1.5, 3.4), (1.8, 5, .4), N + "d8d4c8"); [m.box((s * .85, 6.04, .85), (.34, .08, .24), "headlight") for s in (-1, 1)]; [m.box((s * .9, -6.04, .9), (.24, .08, .22), "taillight") for s in (-1, 1)]; m.build("MetroLocal")
    m = Mesh(); P = "carpaint#f07aa0"; small_car(m, 5.2, 1.86, P, ((-2.6, .42, .98), (-2.2, .3, 1.02), (1.0, .3, .94), (2.3, .34, .88), (2.6, .42, .74)), (-.5, .95, .92, 1.05)); m.quad((-.78, .5, .95), (.78, .5, .95), (.7, .2, 1.46), (-.7, .2, 1.46), "carglass", double=True); [m.box((x, y, 1.02), (.62, .5, .42), N + "f4ecdc") for x in (-.38, .38) for y in (-.4, -1.2)]; [m.box((s * .8, -2.35, 1.12), (.1, .7, .3), P) for s in (-1, 1)]; m.build("PinkRagtop")
    m = Mesh(); Y = "headlight#ffd24a"; [m.quad((cos(a) * .16 - sin(a) * .05, -.16, 6.6 + sin(a) * .16 + cos(a) * .05), (cos(a) * r, -.16, 6.6 + sin(a) * r), (cos(a) * r, -.15, 6.6 + sin(a) * r), (cos(a) * .16 + sin(a) * .05, -.16, 6.6 + sin(a) * .16 - cos(a) * .05), Y, double=True) for a, r in [(tau * i / 16, 1.5 if i % 2 else .9) for i in range(16)]]; m.tube((0, -.1, 6.6), (0, -.2, 6.6), .22, Y, n=8, caps=True); [m.box((x, -.5, 4.7), (.1, .9, .1), "metal") for x in (-3, 3)]; m.box((0, -.9, 4.7), (6.6, .1, .5), N + "38a8a0"); m.build("BladeStar")
    boulder("cliff"); export("la")


CITIES = (hongkong, valparaiso, la)
