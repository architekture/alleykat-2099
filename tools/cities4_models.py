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


CITIES = (hongkong,)
