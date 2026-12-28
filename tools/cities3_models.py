"""Landmarks, vehicles and street furniture of the four climbing cities of the third tour, one .glb each. Run by build_models.py.
Same rules as cities_models.py: fronts face -Y (south in the game at yaw 0), anything that spans a street has the road along Y.
Tall things have foundations below 0 wherever the ground slopes."""
import random
from math import sin, cos, pi, tau, radians
from mathutils import Matrix, Vector
from meshlib import Mesh, reset, export, dome, wall, block, columns
from cities_models import N, RED, AMBER, WHITE, shift, gable, pyramid, cone, sphere, sign, clocks, girders, truss, ferris, cards, vault, arch_front, figure, hill, coach, tyres, car_skin
from cities2_models import spin, window, tree, small_car


def cable(m, a, b, sag, r, mat, n=8):
    """Hangs between two points: sag = how far the middle is below the straight line"""
    a, b = Vector(a), Vector(b); P = [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    for p, q in zip(P, P[1:]): m.tube(p, q, r, mat, n=4)
    return P
def battlements(m, x0, y0, x1, y1, z, mat, every=2.4, size=1.1, h=1.5, thick=.7):
    """Teeth along the top of a wall"""
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5; n = max(1, int(L / every)); along = abs(x1 - x0) > abs(y1 - y0)
    for i in range(n): f = (i + .5) / n; m.box((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, z + h / 2), (size, thick, h) if along else (thick, size, h), mat, (0, 0, .2, .2))
def pine(m, x, y, h, spread, leaf="pinheiro", trunk="bark", seed=1):
    """An umbrella pine: a bare leaning trunk under a flat cushion of needles"""
    q = random.Random(seed); lean = q.uniform(-.8, .8), q.uniform(-.8, .8); top = (x + lean[0], y + lean[1], h * .84); m.tube((x, y, -.6), top, .26, trunk, .15, 6)
    for i in range(3):
        a = pi * i / 3 + q.uniform(0, .5); c, s = cos(a) * spread / 2, sin(a) * spread / 2; m.quad((top[0] - c, top[1] - s, h * .74), (top[0] + c, top[1] + s, h * .74), (top[0] + c, top[1] + s, h * .74 + spread * .62), (top[0] - c, top[1] - s, h * .74 + spread * .62), leaf, double=True)
        m.tube((x + lean[0] * .8, y + lean[1] * .8, h * .66), (top[0] + c * .5, top[1] + s * .5, h * .9), .1, trunk, .05, 4)
    r = spread * .46; m.quad((top[0] - r, top[1] - r, h * .93), (top[0] + r, top[1] - r, h * .91), (top[0] + r, top[1] + r, h * .93), (top[0] - r, top[1] + r, h * .91), leaf, double=True)


# ---------------------------------------------------------------- Lisbon
def lisbon():
    reset(); R = N + "c8402c"; S = "ashlar#ece4d0"; M = "moorstone"; L = "lattice#d04a34"
    m = Mesh(); X, T, D = 175, 118, 44                                           # the red bridge, along X. Water at 0
    for s in (-1, 1):
        for y in (-9, 9): m.box((s * X, y, T / 2 - 4), (5, 4, T + 8), R, taper=(.7, .8))
        for z in (30, 62, 84, 106): m.box((s * X, 0, z), (3.4, 16, 3), R)
        for z0, z1 in ((47, 61), (63, 83), (85, 105)): [m.tube((s * X, -8, a), (s * X, 8, b), .7, R, n=4) for a, b in ((z0, z1), (z1, z0))]
        m.box((s * X, 0, 1), (20, 34, 14), "ashlar#d0c8b8", (0, 0, 3, 2), taper=(.85, .9)); m.box((s * X, 0, T + 2), (1.6, 1.6, 1.6), RED); m.box((s * 372, 0, 18), (26, 24, 46), "ashlar#d8d0bc", (0, 0, 3, 6))
        for y in (-9, 9):
            cable(m, (s * X, y, T), (s * 360, y, D + 3), 8, .8, R, 8)
            for k in range(1, 9): f = k / 9; x = s * (X + 185 * f); m.tube((x, y, D), (x, y, T + (D + 3 - T) * f - 8 * 4 * f * (1 - f)), .22, R, n=3)
    for y in (-9, 9):
        cable(m, (-X, y, T), (X, y, T), T - D - 5, .8, R, 16); [m.tube((-X + 2 * X * k / 20, y, D), (-X + 2 * X * k / 20, y, T - (T - D - 5) * 4 * (k / 20) * (1 - k / 20)), .22, R, n=3) for k in range(1, 20)]
        truss(m, -372, 372, y, lambda x: D - 9, lambda x: D, L, 12)
    m.box((0, 0, D + .5), (744, 19, 1.2), N + "a03424"); m.box((0, 0, D - 9), (744, 17, .8), N + "8a2c20"); [m.box((x, y, D + 2), (.9, .9, .9), AMBER) for x in range(-360, 361, 24) for y in (-9.6, 9.6)]; m.build("Ponte25")
    m = Mesh(); hill(m, ((0, 0, 40, 150), (110, 20, 30, 120), (-130, 10, 26, 120)), "meadow#a8b880", "cliff#d8b898", 4, 14); C = "ashlar#f0e8d8"                    # arms out on the other bank
    [m.box((a * 8, b * 6, 66), (4.4, 4.4, 64), C, (0, 0, 1, 12), taper=(.8, .8)) for a in (-1, 1) for b in (-1, 1)]; m.box((0, 0, 98), (22, 17, 5), C); m.box((0, 0, 101), (16, 13, 2), C)
    m.loft([(101, 4.4, 3.6), (112, 3.4, 2.8), (121, 4.2, 2.8), (124, 1.4, 1.4), (125, 1.8, 1.9), (128.4, 1.6, 1.8), (130, .5, .5)], N + "f8f0e0", 9); [m.tube((s * 3, 0, 120.6), (s * 14, -.4, 121.6), 1.6, N + "f8f0e0", 1.0, 6, caps=True) for s in (-1, 1)]
    [m.face([(s * 3, -.2, 119.6), (s * 13, -.5, 120.8), (s * 11, -.4, 116.4), (s * 4, -.2, 111)][::s], [(0, 0)] * 4, N + "ece4d4") for s in (-1, 1)]; [m.face([(s * 3, .2, 119.6), (s * 13, .1, 120.8), (s * 11, .1, 116.4), (s * 4, .2, 111)][::-s], [(0, 0)] * 4, N + "ece4d4") for s in (-1, 1)]; m.build("CristoRei")
    m = Mesh(); arch_front(m, 17, 7.2, 11, 25, -5, S, 10, 10, 6); m.box((0, 0, 25.6), (36, 12, 1.4), S); m.box((0, 0, 28.6), (26, 9, 4.8), "comercio#fff8ec", (0, .1, 3, .5)); m.box((0, 0, 31.4), (27.4, 10, .9), S)     # road along Y
    [columns(m, [s * 9.4, s * 14.8], y, 0, 21.4, 1.1, "column#f0e8d8") for s in (-1, 1) for y in (-6, 6)]; [m.box((s * 12, y, 22.6), (9, 3, 2.4), S) for s in (-1, 1) for y in (-6, 6)]
    [figure(m, x, -5.6, 23.6, 5, "ashlar#e8dcc4", (.1, -.2, .1)) for x in (-14.6, -9.6, 9.6, 14.6)]; figure(m, 0, 0, 31.8, 9, "ashlar#f4ecd8", (.34, -.1, .06)); [figure(m, s * 5.4, 0, 31.8, 5.4, "ashlar#f4ecd8", (s * .2, -.2, .02)) for s in (-1, 1)]; m.build("ArcoAugusta")
    m = Mesh(); block(m, 0, 0, 104, 14, -1, 14, "comercio", None, 16, 15); gable(m, 0, 0, 104, 14, 14, 3.6, "tileroof", N + "f0c860", "x"); block(m, -46, 0, 15, 18, -1, 21, "comercio", "roof", 15, 11); pyramid(m, -46, 0, 16.4, 19.4, 21, 7, "tileroof", .3); m.box((-46, 0, 21.2), (16.6, 19.6, .8), S); m.build("Comercio")      # one yellow wing of the square
    m = Mesh(); [m.box((0, 0, .3 + k * .8), (13 - k * 2.4, 15 - k * 2.4, .8), S) for k in range(3)]; m.box((0, 0, 5.4), (4.4, 7.4, 6.4), S, (0, 0, 1, 1), taper=(.86, .9)); K = "metal#4a7a68"                                                        # the king on his horse
    m.loft([(-2.9, .5, .6, 0, 11.4), (-1.6, .95, 1.1, 0, 11.4), (.4, .9, 1.05, 0, 11.6), (1.6, .7, .9, 0, 12.4), (2.3, .42, .7, 0, 13.8), (2.9, .32, .4, 0, 14.6), (3.9, .2, .26, 0, 14.1)], K, 8, axis="y"); [m.tube((s * .55, y, 11), (s * .55, y + d, 8.6), .26, K, .16, 5) for s, y, d in ((-1, -2, .2), (1, -2, -.3), (-1, 1.5, .3), (1, 1.5, 1.1))]; figure(m, 0, -.2, 11.6, 4.6, K, (.2, .3, .05)); m.build("DomJose")
    m = Mesh(); W, H = 78, 60                                                    # the castle: a ring of wall, towers, and pines inside
    for x0, y0, x1, y1 in ((-W / 2, -H / 2, W / 2, -H / 2), (W / 2, -H / 2, W / 2, H / 2), (W / 2, H / 2, -W / 2, H / 2), (-W / 2, H / 2, -W / 2, -H / 2)):
        wall(m, x0, y0, x1, y1, -22, 13, M, 8, 8); s = (1 if x1 < x0 else -1) if y0 == y1 else (1 if y1 > y0 else -1); inner = [(x1, y1), (x0, y0)]; wall(m, *inner[0], *inner[1], 5, 13, M + "#b8b0a0", 8, 8); battlements(m, x0, y0, x1, y1, 13, M)
    m.quad((-W / 2, -H / 2, 6), (W / 2, -H / 2, 6), (W / 2, H / 2, 6), (-W / 2, H / 2, 6), "meadow#c0b890", (0, 0, 8, 6))
    for x, y, w, h in ((-39, -30, 11, 21), (0, -31, 10, 24), (39, -30, 11, 20), (39, 4, 10, 19), (39, 30, 12, 23), (-6, 30, 10, 20), (-39, 30, 11, 26), (-39, 2, 10, 19), (12, 8, 13, 28)): block(m, x, y, w, w, -22, h, M, "roof", 8, 8); [battlements(m, x + a[0] * w / 2, y + a[1] * w / 2, x + b[0] * w / 2, y + b[1] * w / 2, h, M) for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]
    m.quad((-24, -30.1, -3), (-17, -30.1, -3), (-17, -30.1, 6), (-24, -30.1, 6), N + "2a2018"); [m.quad((x - .4, -36.6, 12), (x + .4, -36.6, 12), (x + .4, -36.6, 15), (x - .4, -36.6, 15), AMBER) for x in (-41, -37, 37, 41)]
    m.tube((12, 8, 28), (12, 8, 41), .18, "metal", n=4); [m.quad((12, 8, 37 + dz), (17.4, 8.4, 37 + dz), (17.4, 8.4, 37 + dz + h), (12, 8, 37 + dz + h), N + c, double=True) for dz, h, c in ((0, 3.4, "c8202c"),)]; m.quad((12, 7.98, 37), (14.2, 8.14, 37), (14.2, 8.14, 40.4), (12, 7.98, 40.4), N + "1c7a3c", double=True)
    [pine(m, x, y, h + 6, 11, seed=i) for i, (x, y, h) in enumerate(((-22, -8, 13), (-14, 14, 15), (26, -14, 13), (25, 18, 14), (-28, 16, 12)))]; m.build("Castelo")
    m = Mesh(); block(m, 0, 22, 20, 36, -8, 17, M, None, 8, 8); gable(m, 0, 22, 20, 36, 17, 5, "tileroof", M); block(m, 0, 26, 38, 12, -8, 17, M, None, 8, 8); gable(m, 0, 26, 38, 12, 17, 4.6, "tileroof", M, "x")                              # the cathedral, built to be shot at from
    for s in (-1, 1): block(m, s * 11, 4, 9.6, 9.6, -8, 29, M, "roof", 8, 8); [battlements(m, s * 11 + a[0] * 4.8, 4 + a[1] * 4.8, s * 11 + b[0] * 4.8, 4 + b[1] * 4.8, 29, M) for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]; [m.quad((s * 11 + k * 2.2 - 1, -.86, 21), (s * 11 + k * 2.2 + 1, -.86, 21), (s * 11 + k * 2.2 + 1, -.86, 26), (s * 11 + k * 2.2 - 1, -.86, 26), N + "2a2420") for k in (-1, 1)]
    block(m, 0, 4, 12.6, 8, -8, 22, M, "roof", 8, 8); battlements(m, -6, 0, 6, 0, 22, M); m.face([(4 * cos(tau * i / 14), -.1, 15 + 4 * sin(tau * i / 14)) for i in range(14)], [(0, 0)] * 14, M + "#fff0d8"); m.face([(3.2 * cos(tau * i / 14), -.16, 15 + 3.2 * sin(tau * i / 14)) for i in range(14)], [(0, 0)] * 14, AMBER); [m.tube((0, -.2, 15), (3.3 * cos(a), -.2, 15 + 3.3 * sin(a)), .16, M, n=3) for a in [tau * i / 12 for i in range(12)]]
    m.face([(-3.4, -.1, -8), (3.4, -.1, -8), (3.4, -.1, 6)] + [(3.4 * cos(pi * i / 8), -.1, 6 + 3.4 * sin(pi * i / 8)) for i in range(1, 8)] + [(-3.4, -.1, 6)], [(0, 0)] * 11, N + "2a2018"); m.build("Se")
    m = Mesh(); I = "santajusta"; block(m, 0, 0, 9, 9, -3, 40, I, None, 9, 18); [m.box((0, 0, z), (10, 10, .7), "metal#8a948c") for z in (0, 10, 20, 30, 40)]; block(m, 0, 0, 12.6, 12.6, 40, 44, I, "metal#8a948c", 8, 8); m.box((0, 0, 44.6), (14, 14, .5), "metal#8a948c")
    [m.quad(*[Matrix.Rotation(k * pi / 2, 3, "Z") @ Vector(p) for p in ((-7, -7, 44.8), (7, -7, 44.8), (7, -7, 46), (-7, -7, 46))], "gg_rail#8a948c", (0, 0, 10, 1), double=True) for k in range(4)]; block(m, 0, 0, 5, 5, 44.6, 49, I, "roof", 8, 8); pyramid(m, 0, 0, 6, 6, 49, 3, "metal#5a7a68", .1); [m.box((a * 6, b * 6, 46.4), (.7, .7, .7), AMBER) for a in (-1, 1) for b in (-1, 1)]
    m.box((-24, 0, 40.6), (36, 3.4, .5), "metal#6a746e"); truss(m, -42, -6, -1.7, lambda x: 37.6, lambda x: 40.6, "lattice#7a847c", 4); truss(m, -42, -6, 1.7, lambda x: 37.6, lambda x: 40.6, "lattice#7a847c", 4); [m.quad((-42, y, 40.8), (-6, y, 40.8), (-6, y, 42), (-42, y, 42), "gg_rail#8a948c", (0, 0, 24, 1), double=True) for y in (-1.7, 1.7)]; m.tube((-34, 0, 0), (-34, 0, 38), .9, "lattice#7a847c", .7, 6, (0, 0, 8, 1)); m.build("SantaJusta")
    m = Mesh(); P = "ashlar#f8f4ea"; block(m, 0, 0, 30, 30, -20, 19, P, "roof", 8, 8); [block(m, a * 14, b * 14, 11, 11, -20, 21, P, "roof", 8, 8) for a in (-1, 1) for b in (-1, 1)]; m.box((0, 0, 19.6), (31, 31, 1.2), P); [columns(m, [x], -15.6, 0, 15, .8, "column#f8f4ea") for x in (-6, -2.4, 2.4, 6)]; m.quad((-2, -15.2, 0), (2, -15.2, 0), (2, -15.2, 7), (-2, -15.2, 7), N + "4a3428")
    dome(m, [(10.6, 19), (10.6, 29)], "colonnade#f8f4ea", 16, 8); dome(m, [(11.4, 29), (11, 33), (9, 38), (5.6, 42), (2, 44), (1.8, 48), (.1, 50)], P, 16, 8); [m.box((9.6 * cos(a), 9.6 * sin(a), 26), (.5, .5, 1.6), AMBER) for a in [tau * (i + .5) / 8 for i in range(8)]]; m.build("Panteao")
    m = Mesh(); F = N + "f8f4ec"; block(m, 0, 12, 18, 30, -9, 14, "f_pombal#fff8f0", None, 8, 8); gable(m, 0, 12, 18, 30, 14, 5, "tileroof", F); block(m, 14, -.4, 7.4, 7.4, -9, 24, F, None); m.box((14, -.4, 24.3), (8.2, 8.2, .8), S); dome(m, [(3.7, 24.6), (3.4, 27), (1.6, 29), (.1, 31.6)], "tileroof#e8e0d8", 8, 4, 14, -.4); [m.quad((14 - 1.3, -4.14, 18), (14 + 1.3, -4.14, 18), (14 + 1.3, -4.14, 22), (14 - 1.3, -4.14, 22), N + "2a2420") for _ in (0,)]      # church next to the lookout
    m.quad((-1.8, -3.1, 0), (1.8, -3.1, 0), (1.8, -3.1, 5.4), (-1.8, -3.1, 5.4), N + "6a2a22"); m.face([(-9, -3.06, 14), (9, -3.06, 14), (5, -3.06, 17.6), (0, -3.06, 20.4), (-5, -3.06, 17.6)], [(0, 0)] * 5, F); window(m, 0, -3.12, 8.4, 2.4, 3.4); m.build("IgrejaGraca")
    m = Mesh(); block(m, 0, 0, 176, 25, 1, 15, "cruise#e8eef8", N + "e8ecf0", 22, 14)                                                                              # it is only here for the day
    m.loft([(-112, .3, 3, 0, 12), (-104, 3.6, 5.6, 0, 9.6), (-88, 9, 7.4, 0, 7), (-60, 12.6, 8, 0, 6.4), (88, 12.6, 8, 0, 6.4), (96, 11, 6.4, 0, 7)], N + "1c3a6a", 8, axis="x", power=.8)
    [block(m, 4 - k * 2, 0, 150 - k * 14, 22 - k * 1.4, 15 + k * 4.2, 19.2 + k * 4.2, "cruise", N + "e8ecf0", 22, 6) for k in range(5)]; m.box((46, 0, 41), (10, 8, 11), N + "f0a02a", taper=(.7, .8)); m.box((-62, 0, 37), (2, 30, 3), "carglass"); sign(m, -4, -12.72, 8.6, 60, 5, "notahotel", False); m.quad((26, 12.72, 8.6), (-34, 12.72, 8.6), (-34, 12.72, 13.6), (26, 12.72, 13.6), "notahotel"); [m.box((x, s * 13, 14), (8, 1.4, 1.6), N + "f08a2a") for x in range(-60, 70, 16) for s in (-1, 1)]; m.build("Cruise")
    m = Mesh(); m.loft([(-13, 1.7, 1.4, 0, 1.6), (-9, 3.4, 1.9, 0, 1.4), (10, 3.4, 1.9, 0, 1.4), (14, .4, 1.6, 0, 2.2)], N + "e87a1c", 8, axis="y"); block(m, 0, -1, 6, 19, 2.6, 5.4, "ferryside", N + "f4f0e4", 8, 3); block(m, 0, 1, 4.6, 11, 5.4, 7.8, "ferryside", N + "f4f0e4", 8, 3); m.tube((0, -2, 7.6), (0, -2.3, 10), .8, N + "1c1c24", n=7, caps=True); m.build("Cacilheiro")
    m = Mesh(); m.box((0, 0, .4), (3, 13, 1), "ashlar"); [m.tube((0, y, .8), (0, y, 3), .16, "metal", n=5) for y in (-3, 3)]; B = N + "8ab0c8"                                                       # the city's real coat of arms
    m.loft([(-6.6, .1, .2, 0, 4.6), (-5, .35, .7, 0, 4.4), (-2, .8, 1.35, 0, 4.3), (2, .9, 1.45, 0, 4.3), (4.4, .7, 1.1, 0, 4.4), (6.4, .15, .3, 0, 4.6)], "hexes#b8d0e0", 9, (0, 0, 6, 3), axis="y"); [m.face([(0, -6.2, 4.6), (0, -8.6, 4.6 + s * 2), (0, -7.4, 4.6)][::k], [(0, 0)] * 3, B) for s in (-1, 1) for k in (-1, 1)]; [m.face([(0, -1, 5.6), (0, 1.4, 5.7), (0, -.6, 6.9)][::k], [(0, 0)] * 3, B) for k in (-1, 1)]; [m.tube((s * .62, 4.8, 4.8), (s * .7, 4.8, 4.8), .36, N + "f8f4e8", n=8, caps=True) for s in (-1, 1)]; [m.tube((s * .7, 4.8, 4.8), (s * .74, 4.8, 4.8), .2, N + "101014", n=8, caps=True) for s in (-1, 1)]; m.build("Sardinha")
    m = Mesh(); coach(m, 10.4, 2.4, 3.1, "bus_side_lis", "bus_front_lis", N + "d8d0b8", .5); m.box((0, 0, 3.3), (1.7, 7.4, .5), N + "c8b888", taper=(.8, .94)); m.tube((0, .4, 3.5), (0, -4.6, 5.7), .05, N + "2a2a2a", n=4); m.box((0, 5.3, .7), (2.0, .3, .3), N + "3a3a40"); m.box((0, 5.24, 1.05), (.4, .1, .4), "headlight"); [m.box((s * .8, -5.24, .95), (.24, .08, .2), "taillight") for s in (-1, 1)]; m.build("Eletrico")
    m = Mesh(); H = "carpaint#2a8a6a"; m.box((0, -.35, .82), (1.36, 2.1, .8), H); m.box((0, 1.0, .8), (1.0, .8, .74), H, taper=(.8, .6)); m.box((0, -.3, 1.45), (1.24, 1.9, .5), N + "2a2620"); [m.tube((s * .62, y, 1.2), (s * .62, y, 1.9), .03, "metal", n=4) for s in (-1, 1) for y in (-1.3, .6)]; m.box((0, -.3, 1.94), (1.44, 2.3, .12), N + "f4ecd8", taper=(.9, .95)); car_skin(m, (-.95, 1.25), .42, 1.22, "hatch"); tyres(m, 1.4, (-.95,), .27); m.tube((-.09, 1.25, .27), (.09, 1.25, .27), .27, N + "17171c", n=10, caps=True); m.box((0, 1.4, .85), (.3, .08, .24), "carlight"); [m.box((s * .5, -1.43, .62), (.18, .05, .14), "taillight") for s in (-1, 1)]; m.build("TukTuk")
    m = Mesh(); pine(m, 0, 0, 7.4, 6.4, seed=8); m.build("Pinheiro")
    m = Mesh(); tree(m, "bark", "jacaranda", 5.8, 5.0, 5, 21); m.build("Jacaranda")
    m = Mesh(); G = N + "1c4a34"; m.tube((0, 0, -.1), (0, 0, 2.7), 1.3, G, n=6, caps=True); [m.quad(*[Matrix.Rotation(k * pi / 3 + pi / 6, 3, "Z") @ Vector(p) for p in ((-.5, -1.14, 1.2), (.5, -1.14, 1.2), (.5, -1.14, 2.2), (-.5, -1.14, 2.2))], AMBER) for k in range(6)]; dome(m, [(2.1, 2.6), (1.5, 3.1), (.5, 3.5), (.4, 4), (.05, 4.6)], G, 6, 4); sign(m, 0, -1.9, 2.45, 2.0, .5, "miradouro"); m.build("Quiosque")
    m = Mesh(); m.tube((-2.6, -.9, 5.7), (2.6, -.9, 5.7), .02, "metal", n=3); m.quad((-2.6, -.9, 4.2), (2.6, -.9, 4.2), (2.6, -.9, 5.74), (-2.6, -.9, 5.74), "washing", double=True); [m.box((s * 2.6, -.45, 5.7), (.06, .95, .06), "metal") for s in (-1, 1)]; m.build("Estendal")
    m = Mesh(); gable(m, 0, 0, 7.9, 15.8, 0, 2.6, "tileroof", N + "f0e8dc", over=.3); m.box((2, -3, 2.6), (1.2, 1.2, 2.8), N + "f0e8dc"); m.box((2, -3, 4.1), (1.5, 1.5, .2), "tileroof"); m.box((-1.6, 4.6, 1.6), (1.8, 2.4, 1.8), N + "f4ece0", mats={"+y": AMBER}); m.build("Telhado")
    m = Mesh(); [m.tube((x, y, 0), (x, y, .74), .04, "metal", n=4) for x, y in ((-1.2, 0), (1.2, .3))]; [m.tube((x, y, .74), (x, y, .78), .42, N + "e8e4dc", n=8, caps=True) for x, y in ((-1.2, 0), (1.2, .3))]; [m.box((x + a, y, .45), (.4, .4, .06), N + "c8402c") for x, y in ((-1.2, 0), (1.2, .3)) for a in (-.75, .75)]; [m.box((x + a * 1.25, y, .75), (.05, .4, .6), N + "c8402c") for x, y in ((-1.2, 0), (1.2, .3)) for a in (-.75, .75)]; m.tube((0, .2, 0), (0, .2, 2.4), .04, "metal", n=4); cone(m, 0, .2, 1.7, 2.1, .6, N + "f0c02a", 8); m.build("Esplanada")
    m = Mesh(); block(m, 0, 2, 44, 24, -3, 15, "f_pombal#fff4e0", None, 11, 8); gable(m, 0, 2, 44, 24, 15, 4, "tileroof", N + "f4ecd8", "x"); m.box((0, -10.6, 14.6), (20, 5, 1.6), S); columns(m, [-8.4, -5, -1.7, 1.7, 5, 8.4], -12.2, 1, 13.8, .8, "column#f4ecd8"); m.face([(-10, -13, 15.4), (10, -13, 15.4), (0, -13, 19.4)], [(0, 0), (3, 0), (1.5, 1)], S); m.box((0, -11, .4), (22, 7, 1.2), S); figure(m, 0, -12.4, 19, 3.4, S); m.build("Teatro")
    m = Mesh(); [m.tube((0, 0, k * .7 - .3), (0, 0, k * .7 + .7), 3.6 - k * .7, S, n=8, caps=True) for k in range(3)]; m.box((0, 0, 4), (2.8, 2.8, 4), S, (0, 0, .6, 1)); m.tube((0, 0, 6), (0, 0, 23), 1.05, "column#f4ecd8", .85, 10); m.box((0, 0, 23.6), (2.6, 2.6, 1.2), S); figure(m, 0, 0, 24.2, 4.4, "metal#4a5a50"); m.build("Coluna")
    export("lisbon")

# ---------------------------------------------------------------- Pittsburgh
def pittsburgh():
    reset(); Y = N + "f0b41c"; L = "lattice#f0b41c"; S = "ashlar#d0c4ac"
    m = Mesh()                                                                  # one of three identical sisters: 120 m along Y, chains either side of the road
    for s in (-1, 1):
        x = s * 11.1
        for t in (-1, 1): m.box((x, t * 33, 12), (1.6, 2.2, 25), Y, taper=(.8, .7)); m.box((x, t * 33, 25), (1.9, 2.4, .8), Y); m.box((x, t * 33, 25.8), (.6, .6, .7), AMBER); m.box((x, t * 33, -2), (4, 5, 6), "ashlar#b0aca4")
        for a, b, za, zb, sag in ((-60, -33, 2, 24, 1.6), (33, 60, 24, 2, 1.6), (-33, 33, 24, 24, 19)):
            P = cable(m, (x, a, za), (x, b, zb), sag, .42, Y, 10 if sag > 5 else 6); [m.tube((x, p.y, 0), p, .13, Y, n=3) for p in P[1:-1]]
        m.box((x, 0, -.2), (.9, 120, 1.4), Y)
    [m.box((0, t * 33, 19.6), (22.4, 1.1, 1.3), Y) for t in (-1, 1)]; m.build("SisterBridge")
    m = Mesh(); B = N + "4a6a8a"                                                # two steel lenses end to end, 140 m along Y
    for s in (-1, 1):
        x = s * 11.1
        for c in (-35, 35):
            K = 10; q = lambda i: c - 34 + 68 * i / K; up = lambda i: 6 + 7 * (1 - (2 * i / K - 1) ** 2); dn = lambda i: 6 - 5.4 * (1 - (2 * i / K - 1) ** 2)
            for i in range(K): m.tube((x, q(i), up(i)), (x, q(i + 1), up(i + 1)), .5, Y, n=4); m.tube((x, q(i), dn(i)), (x, q(i + 1), dn(i + 1)), .4, Y, n=4); m.tube((x, q(i), dn(i)), (x, q(i + 1), up(i + 1)), .16, B, n=3); m.tube((x, q(i), up(i)), (x, q(i + 1), dn(i + 1)), .16, B, n=3); i and m.tube((x, q(i), 0), (x, q(i), up(i)), .2, B, n=3)
        for y in (-69.4, 0, 69.4): m.box((x, y, 7), (2.4, 2.4, 15), B, taper=(.9, .9)); cone(m, x, y, 1.7, 14.4, 4, Y, 6)
    for y in (-69.4, 69.4): m.box((0, y, 12.6), (22, 1.4, 3), B); m.box((0, y, 14.4), (22, 1.7, .6), Y); [m.quad(*[(-7 * k, y - .75 * k, 11.6), (7 * k, y - .75 * k, 11.6), (7 * k, y - .75 * k, 13.6), (-7 * k, y - .75 * k, 13.6)], "street_156") for k in (1, -1)]
    m.build("SmithfieldBridge")
    m = Mesh(); arc = lambda y: 10 + 40 * (1 - (y / 115) ** 2)                   # the double-decked arch at the Point, along Y. Water at 0
    for s in (-1, 1):
        x = s * 13
        for i in range(16): a, b = -115 + 230 * i / 16, -115 + 230 * (i + 1) / 16; m.tube((x, a, arc(a)), (x, b, arc(b)), 1.0, Y, n=5); m.tube((x, a, arc(a) + 6 * (1 - (a / 118) ** 2)), (x, b, arc(b) + 6 * (1 - (b / 118) ** 2)), .7, Y, n=4); m.tube((x, a, arc(a)), (x, b, arc(b) + 6 * (1 - (b / 118) ** 2)), .3, Y, n=3); i and m.tube((x, a, 18), (x, a, arc(a)), .3, Y, n=3)
    for y0, y1 in ((-190, 190),): [m.box((0, 0, z), (26, y1 - y0, 1.4), N + "6a6a70") for z in (12, 19)]; [m.quad((s * 13, y0, 12) if s > 0 else (s * 13, y1, 12), (s * 13, y1, 12) if s > 0 else (s * 13, y0, 12), (s * 13, y1, 19) if s > 0 else (s * 13, y0, 19), (s * 13, y0, 19) if s > 0 else (s * 13, y1, 19), L, (0, 0, 40, 1), double=True) for s in (-1, 1)]
    [m.box((0, t * 118, 4), (32, 12, 20), "ashlar#b0aca4", (0, 0, 4, 3)) for t in (-1, 1)]; [m.box((s * 12.4, y, 21), (.7, .7, .7), AMBER) for y in range(-180, 181, 20) for s in (-1, 1)]; m.build("FortBridge")
    m = Mesh(); C = "corten"; R0 = [(34 * cos(tau * i / 3 + pi / 2 + d), 34 * sin(tau * i / 3 + pi / 2 + d)) for i in range(3) for d in (-.32, .32)]       # three sides, notched corners, 190 m
    for i in range(6): (x0, y0), (x1, y1) = R0[i], R0[(i + 1) % 6]; wall(m, x0, y0, x1, y1, -2, 188, C, 14, 14)
    m.face([(x, y, 188) for x, y in R0], [(x / 6, y / 6) for x, y in R0], "roof"); [m.tube((x * 1.02, y * 1.02, -2), (x * 1.02, y * 1.02, 190), 1.1, N + "6a4030", n=4) for x, y in R0]; m.box((0, 0, 191), (12, 10, 6), N + "4a3028"); [m.box((x, y, 191), (1.4, 1.4, 1.4), RED) for x, y in R0[::2]]; m.build("SteelTower")
    m = Mesh(); G = "ppg"                                                       # glass, with battlements
    def keep(x, y, w, h, spire):
        block(m, x, y, w, w, -2, h, G, "roof", 9, 9)
        for a in (-1, 1):
            for b in (-1, 1): m.box((x + a * w / 2, y + b * w / 2, h / 2), (2.6, 2.6, h + 3), G, (0, 0, .4, h / 9)); pyramid(m, x + a * w / 2, y + b * w / 2, 2.8, 2.8, h + 1.4, spire, G)
        for k in range(1, 4):
            for s in (-1, 1): [pyramid(m, x + p, y + q, 1.8, 1.8, h, spire * .5, G) for p, q in ((-w / 2 + w * k / 4, s * w / 2), (s * w / 2, -w / 2 + w * k / 4))]
    keep(0, 12, 34, 128, 12); [keep(s * 36, y, 16, 27, 5) for s in (-1, 1) for y in (-24, 16)]; m.tube((0, -24, -.2), (0, -24, .3), 12, "ashlar#b0aca4", n=16, caps=True); m.box((0, -24, 6), (2, 2, 12), "ashlar#e8a0a0", taper=(.2, .2)); m.build("GlassCastle")
    m = Mesh(); T = "f_terra"; block(m, 0, 0, 32, 32, -2, 96, T, "roof", 8, 8); block(m, 0, 0, 26, 26, 96, 118, T, "roof", 8, 8)                              # stepped pyramid that tells you the weather
    for k in range(6): w = 24 - k * 3.6; m.box((0, 0, 119.5 + k * 3), (w, w, 3), "ashlar#d8ccb4", (0, 0, 4, .5)); m.box((0, 0, 121 + k * 3), (w + .3, w + .3, .5), "headlight#38a8ff" if k % 2 else AMBER)
    m.box((0, 0, 139), (2, 2, 4), WHITE); m.build("WeatherTower")
    m = Mesh(); g = "gothic#d8ccb4"                                             # a university standing on its end
    for w, z0, z1 in ((44, -4, 52), (34, 52, 92), (24, 92, 122), (14, 122, 140)): block(m, 0, 0, w, w, z0, z1, g, "roof", 7, 12); [m.box((a * w * .47, b * w * .47, (z0 + z1) / 2 + 3), (w * .13, w * .13, z1 - z0 + 5), g, (0, 0, 1, (z1 - z0) / 10), taper=(.8, .8)) for a in (-1, 1) for b in (-1, 1)]
    block(m, 0, 0, 74, 26, -4, 18, g, "roof", 7, 12); m.box((0, 0, 142), (2, 2, 6), "ashlar#d8ccb4", taper=(.1, .1)); m.build("Cathedral")
    q = random.Random(12); m = Mesh(); humps = ((0, 0, 92, 170), (-190, 20, 84, 200), (120, 70, 80, 150), (-420, 40, 70, 210)); hill(m, humps, "meadow#c8a078", "cliff#a89078", 41, 18)                        # the wall of green, or brown, across the river
    for i in range(46): x = q.uniform(-430, 130); y = q.uniform(20, 70); z = 78 + q.uniform(-4, 6) - abs(x + 90) * .03; block(m, x, y, 9, 11, z - 16, z + q.choice((6, 9)), q.choice(("f_siding#c8d8d0", "f_siding#f0e0b8", "f_pghbrick", "f_siding#d8a898")), None, 8, 8); gable(m, x, y, 9, 11, z + 8, 3.4, "kawara#c4b4a8", N + "d8d0c4")
    m.build("MountWash")
    m = Mesh(); A, Z = Vector((0, -150, 2)), Vector((0, 0, 92))                 # the track up it: bottom station at the front
    for s in (-1, 1): [m.tube(A + Vector((s * 3.4 + k, 0, 0)), Z + Vector((s * 3.4 + k, 0, 0)), .22, "metal#c8b8a0", n=4) for k in (-1.4, 1.4)]; m.quad(tuple(A + Vector((s * 3.4 - 2.2, 0, -.4))), tuple(A + Vector((s * 3.4 + 2.2, 0, -.4))), tuple(Z + Vector((s * 3.4 + 2.2, 0, -.4))), tuple(Z + Vector((s * 3.4 - 2.2, 0, -.4))), "lattice#8a7a68", (0, 0, 1, 40), double=True)
    for k in range(1, 9): p = A.lerp(Z, k / 9); [m.tube((s * 5, p.y, p.z), (s * 5.6, p.y, p.z - 26), .5, "metal#8a7a68", n=4) for s in (-1, 1)]
    block(m, 0, -158, 18, 14, -4, 9, "f_ware", None, 8, 8); gable(m, 0, -158, 18, 14, 9, 5, "kawara#b09488", N + "8a5040"); sign(m, 0, -165.2, 5.4, 12, 2.6, "inclinesign", False); block(m, 0, 8, 18, 14, 70, 101, "f_ware", None, 8, 8); gable(m, 0, 8, 18, 14, 101, 5, "kawara#b09488", N + "8a5040"); sign(m, 0, .8, 95.6, 12, 2.6, "inclinesign", False); m.build("Incline")
    m = Mesh(); m.box((0, 0, 1.9), (3, 8, 3.4), "incline", (0, 0, 1, 1)); m.box((0, 0, 3.8), (3.3, 8.4, .4), N + "e8d8a8"); m.box((0, 0, .1), (2.6, 7, .5), "metal"); m.build("InclineCar")
    m = Mesh(); m.tube((0, 0, -.4), (0, 0, .7), 19, "ashlar#b0aca4", n=28, caps=True); m.tube((0, 0, .7), (0, 0, .76), 17.6, "water", n=28, caps=True); m.tube((0, 0, .7), (0, 0, 2), 4, "ashlar#b0aca4", n=12, caps=True); F = N + "f0f6ff"                                      # where the three rivers meet
    m.tube((0, 0, 1), (0, 0, 40), 1.0, F, .35, 7); [m.tube((0, 0, 40 - k * 5), (cos(a) * (1.6 + k), sin(a) * (1.6 + k), 24 - k * 5), .4, F, .1, 4) for k in range(3) for a in [tau * i / 7 + k for i in range(7)]]; [m.tube((15 * cos(a), 15 * sin(a), .7), (9 * cos(a), 9 * sin(a), 6), .16, F, .5, 4) for a in [tau * i / 18 for i in range(18)]]; m.build("PointFountain")
    m = Mesh(); K = "f_ware#e8d8c0"; I = "metal#3a5a8a"; block(m, 0, 40, 104, 13, -1, 17, K, "roof", 8, 8); block(m, -46, 4, 13, 60, -1, 17, K, "roof", 8, 8); block(m, 46, 14, 13, 40, -1, 17, K, "roof", 8, 8)                                                          # open towards the river and the skyline
    for x0, y0, x1, y1, n in ((-40, 33, 40, 33, (0, -1)), (-39, 34, -39, -20, (1, 0)), (39, -4, 39, 34, (-1, 0))): m.quad((x0 + n[0] * 14, y0 + n[1] * 14, 2), (x1 + n[0] * 14, y1 + n[1] * 14, 2), (x1, y1, 16), (x0, y0, 16), N + "2a4a7a", double=True)
    m.quad((-26, -22, .4), (26, -22, .4), (26, 20, .4), (-26, 20, .4), "grass#c8ffa0", (0, 0, 8, 6)); m.face([(0, 17, .5), (-14, 3, .5), (0, -11, .5), (14, 3, .5)], [(0, 0), (1, 0), (1, 1), (0, 1)], N + "c89a6a"); m.face([(0, 13, .56), (-10, 3, .56), (0, -7, .56), (10, 3, .56)], [(0, 0), (2, 0), (2, 2), (0, 2)], "grass#c8ffa0")
    for a in (-1, 1): [(m.tube((a * x, y, 0), (a * x, y, 38), .7, I, n=5), m.box((a * x, y, 38), (10 if y > 20 else 2, 2 if y > 20 else 10, 6), I), m.box((a * (x - (0 if y > 20 else 1)), y - (1.1 if y > 20 else 0), 38), (9 if y > 20 else .6, .6 if y > 20 else 9, 5), WHITE)) for x, y in ((40, 40), (46, 0))]
    sign(m, 0, 33.2, 18.6, 44, 5, "ballpark"); [m.tube((x, 34, 16), (x, 34, 19), .3, I, n=4) for x in (-18, 18)]; m.build("Ballpark")
    m = Mesh(); M = "millrust"                                                  # nobody turned it off
    for x in (-24, 20): a = len(m.v); m.loft([(-2, 7, 7), (14, 8.4, 8.4), (26, 7, 7), (44, 4.4, 4.4), (50, 5.4, 5.4)], M, 12, (0, 0, 4, 5), caps=(True, True)); m.loft([(3, 7.6, 7.6), (6, 7.8, 7.8)], "headlight#ff7a1e", 12, caps=(False, False)); shift(m, a, x); [m.tube((x + 4.4 * k, 0, 46), (x + 9 * k, 4, 58), 1.1, M, n=6) for k in (-1, 1)]; m.tube((x - 9, 4, 58), (x + 9, 4, 58), 1.2, M, n=6, caps=True); m.tube((x + 9, 4, 58), (x + 15, 12, 20), 1.2, M, n=6)
    for x in (-6, 0, 6): m.tube((x, 10, -2), (x, 10, 34), 2.8, M, n=9, caps=True); dome(m, [(2.8, 34), (2, 36), (.1, 37)], M, 9, 3, x, 10)
    for x, h in ((-40, 62), (38, 70), (46, 58)): m.tube((x, 14, -2), (x, 14, h), 2.0, N + "5a4438", 1.5, 9); m.box((x, 14, h), (1.2, 1.2, 1.2), RED)
    m.tube((24, -2, 0), (4, 4, 48), 1.2, L.split("#")[0] + "#6a5044", n=4); block(m, 0, 22, 96, 13, -2, 16, M, "roof", 8, 8); m.box((0, 15.4, 5), (70, .4, 5), "headlight#ff9a3a"); [m.box((x, 14.9, 5), (1.4, .8, 6), M) for x in range(-34, 35, 6)]; m.build("Furnace")
    m = Mesh(); block(m, 0, 10, 56, 20, -2, 21, "f_ware", "roof", 8, 8); [m.tube((x, 14, 21), (x, 14, 46), 1.7, "f_ware#c88a78", 1.2, 9) for x in (-20, 20)]; [m.tube((x, 4, 21), (x, 4, 27), .3, "metal", n=4) for x in (-7, 7)]; sign(m, 0, 3.6, 24.6, 20, 5, "ketchup")               # it pours, on the hour
    a = len(m.v); m.loft([(0, 2.6, 1.4), (7, 2.6, 1.4), (10, 1.2, .9), (13, 1.1, .9)], "headlight#ff3020", 8); m.loft([(13, 1.4, 1.1), (15, 1.4, 1.1)], N + "f4f4f0", 8); m.loft([(2.4, 2.7, 1.5), (6, 2.7, 1.5)], WHITE, 8, caps=(False, False)); shift(m, a, 15, 4, 23); m.build("KetchupWorks")
    for v, (h, roof) in enumerate(((0, "5a9a88"), (1, "c8a03a"))):               # every hill has one, and every one has a fish fry
        m = Mesh(); F = "f_pghbrick#f0d0b0"; block(m, 0, 20, 17, 34, -12, 13, F, None, 8, 8); gable(m, 0, 20, 17, 34, 13, 7, "kawara#c4b4a8", F); m.face([(3 * cos(tau * i / 10), 2.9, 14 + 3 * sin(tau * i / 10)) for i in range(10)], [(0, 0)] * 10, "headlight#6a9aff"); m.quad((-2, 2.88, 0), (2, 2.88, 0), (2, 2.88, 5), (-2, 2.88, 5), N + "4a2a20")
        for s in (-1, 1): block(m, s * 9, 6, 6.4, 6.4, -12, 23, F, None, 8, 8); m.box((s * 9, 6, 23.3), (7, 7, .7), S); dome(m, [(2.8, 23.6), (3.6, 26), (3, 28.6), (.9, 31), (.5, 33), (.1, 34)] if h == 0 else [(3.2, 23.6), (2.8, 26), (1.4, 28), (1.2, 30), (.1, 32)], N + roof, 9, 4, s * 9, 6); m.box((s * 9, 6, 35 if h == 0 else 33), (.24, .24, 2.6), "gold"); m.box((s * 9, 6, 35.4 if h == 0 else 33.4), (1.3, .24, .24), "gold"); window(m, s * 9, 2.72, 16, 2, 4, N + "2a2420")
        m.build("HillChurch%d" % v)
    m = Mesh(); D = N + "7a8a6a"; m.box((0, 0, .3), (4, 17, .8), S)                # Dippy, dressed for the weather
    m.loft([(-9.4, .08, .08, 0, 4.4), (-6, .3, .35, 0, 3.6), (-3, .85, 1.1, 0, 3.7), (0, 1.15, 1.5, 0, 3.9), (2, .85, 1.15, 0, 4.2), (4, .45, .55, 0, 5.4), (6.4, .32, .38, 0, 7.8), (7.4, .3, .32, 0, 9)], D, 8, axis="y"); m.box((0, 8.2, 9.3), (.6, 1.5, .6), D); [m.tube((s * .75, y, 3.6), (s * .8, y + .2, .7), .36, D, .3, 6) for s in (-1, 1) for y in (-2, 2)]
    [m.tube((0, 5.1 + k * .5, 6.4 + k * .58), (0, 5.5 + k * .5, 6.9 + k * .58), .62, N + ("17171c", "f0b41c")[k % 2], n=8, caps=True) for k in range(4)]; m.box((.5, 5.4, 5.2), (.12, .5, 2.4), N + "f0b41c"); m.build("Dippy")
    m = Mesh(); m.box((0, 14, 1.4), (9, 14, 3.4), N + "3a4a5a"); block(m, 0, 14, 6, 8, 3, 7.4, "ferryside", N + "e8e4d8", 8, 4); m.box((0, 12.6, 9), (4, 4, 2.6), "carglass"); m.box((0, 12.6, 10.4), (4.6, 4.6, .3), N + "e8e4d8"); [m.tube((s * 2, 18, 7), (s * 2, 18, 11), .5, N + "17171c", n=6) for s in (-1, 1)]
    for k in range(3): y = -6 - k * 25; m.box((0, y, .9), (10, 24, 3), N + "6a4a3a"); m.loft([(2.4, 4.6, 11.4), (4.2, 2.6, 8.6), (4.8, .8, 5)], N + "1c1c20", 8, power=.7)
    m.build("Barge")
    m = Mesh(); tree(m, "bark", "rustleaf", 5.8, 5.2, 5, 9); m.build("RustTree")
    m = Mesh(); C = N + "8a5a34"; m.box((0, 0, .46), (.46, .44, .05), C); [m.tube((a * .2, b * .19, 0), (a * .2, b * .19, .46 if b < 0 else 1.0), .025, C, n=4) for a in (-1, 1) for b in (-1, 1)]; [m.box((0, .19, z), (.4, .03, .09), C) for z in (.66, .82, .96)]; m.box((0, 0, .5), (.38, .36, .05), N + "c8281c"); m.build("ParkingChair")
    m = Mesh(); m.box((0, 0, .9), (2.0, 1.1, 1.0), N + "f0b41c"); m.box((0, 0, 1.44), (2.2, 1.3, .08), "metal"); [m.tube((s * .95, 0, 1.4), (s * .95, 0, 2.3), .03, "metal", n=4) for s in (-1, 1)]; m.box((0, 0, 2.36), (2.5, 1.8, .1), N + "17171c", taper=(.9, .8)); sign(m, 0, -.95, 1.95, 1.8, .5, "sign_109"); [m.tube((s * .7, .55, .32), (s * .7, .61, .32), .32, N + "17171c", n=8, caps=True) for s in (-1, 1)]; m.build("PierogiCart")
    m = Mesh(); [m.quad((-1.6 + i * .4, -1.3, 3.1), (-1.6 + (i + 1) * .4, -1.3, 3.1), (-1.6 + (i + 1) * .4, 0, 4.0), (-1.6 + i * .4, 0, 4.0), N + ("2a7a5a", "f4f0e4")[i % 2], double=True) for i in range(8)]; m.box((0, -.7, .3), (3.4, 1.5, .7), "ashlar"); m.box((0, -1.6, .1), (2.4, .5, .4), "ashlar"); [m.tube((s * 1.5, -1.3, .6), (s * 1.5, -1.3, 3.1), .04, "metal", n=4) for s in (-1, 1)]; m.build("Awning")
    m = Mesh(); gable(m, 0, 0, 7.9, 15.8, 0, 4.4, "kawara#c4b4a8", "f_siding", over=.35); m.box((0, 5.4, 1.6), (2.2, 2.6, 2.2), "f_siding", (0, 0, .2, .2), mats={"+y": AMBER}); gable(m, 0, 5.6, 2.2, 2.6, 2.7, 1.1, "kawara#c4b4a8", N + "e8e0d0", over=.2); m.box((2.2, -3, 3.4), (1, 1, 3.6), N + "8a4a3a"); m.build("Attic")
    export("pittsburgh")

# ---------------------------------------------------------------- Kigali
def moto(m, x, y, coat, two=True):
    """A moto-taxi, driver, and a passenger holding the spare helmet on with one hand. Front +Y"""
    a = len(m.v); K = N + "17171c"; V = N + coat; H = N + "c83028"
    [m.tube((-.05, w, .3), (.05, w, .3), .3, K, n=10, caps=True) for w in (-.62, .66)]; m.box((0, .05, .55), (.24, .8, .34), N + "8a8a90"); m.box((0, .2, .82), (.3, .5, .24), H, taper=(.8, .8)); m.box((0, -.42, .84), (.28, .95, .1), K); m.tube((0, .66, .3), (0, .4, 1.06), .04, "metal", n=4); m.tube((-.36, .38, 1.08), (.36, .38, 1.08), .025, K, n=4); m.box((0, .54, .92), (.18, .1, .18), "headlight"); m.box((0, -.92, .8), (.14, .05, .1), "taillight")
    for w, c, h in ((-.12, V, N + "e8c02a"), (-.56, N + "e8e0f0", N + "e8c02a"))[:2 if two else 1]:
        m.box((0, w, 1.18), (.38, .24, .56), c, taper=(.95, .9)); sphere(m, .15, 1.62, h, 8, 5, cy=w); [m.tube((s * .1, w, .92), (s * .2, w + .34, .7), .075, N + "2a3040", n=5) for s in (-1, 1)]; [m.tube((s * .2, w + .34, .7), (s * .2, w + .2, .34), .06, N + "2a3040", n=5) for s in (-1, 1)]
    [m.tube((s * .2, -.1, 1.36), (s * .33, .34, 1.1), .05, V, n=5) for s in (-1, 1)]; shift(m, a, x, y)
def kigali():
    reset(); T = "ironroof"
    m = Mesh(); G = "f_newglass"; m.loft([(-12, 44, 44), (7, 44, 44)], G, 30, (0, 0, 30, 2.4), caps=(False, False)); m.loft([(7, 45.4, 45.4), (8.2, 45.4, 45.4)], N + "f0f0ea", 30, caps=(True, True))                 # the dome everybody can see from every hill
    m.loft([(8 + 40 * sin(a), 34 * cos(a), 34 * cos(a)) for a in [pi / 2 * i / 9 for i in range(9)]] + [(48, 1.6, 1.6)], "kccdome", 30, (0, 0, 5, 1.4)); m.tube((0, 0, 47.6), (0, 0, 50), 2, N + "f0f0ea", n=10, caps=True); m.box((0, 0, 50.6), (.8, .8, .8), AMBER)
    m.box((0, -45, 5.2), (22, 9, .7), N + "f0f0ea"); [m.tube((s * 9.6, -48.6, -.4), (s * 9.6, -48.6, 5), .3, N + "f0f0ea", n=6) for s in (-1, 1)]; [window(m, x, -44.1, 0, 5, 4.2) for x in (-6, 0, 6)]; m.build("Convention")
    m = Mesh(); m.loft([(-9, 44, 34), (3, 44, 34), (6, 46, 36)], "f_newglass", 28, (0, 0, 26, 2), caps=(False, False))                       # the arena: a woven bowl in stripes
    for k in range(5): m.loft([(6 + k * 3.4, 46 + k * .7, 36 + k * .7), (9.4 + k * 3.4, 46.7 + k * .7, 36.7 + k * .7)], N + ("2a9a8a", "e8c83a", "2a6ab0", "e8e8e0", "2a9a8a")[k], 28, caps=(False, False))
    m.loft([(23, 49.5, 39.5), (28, 30, 23), (30, 8, 6)], N + "e4e8ea", 28); sign(m, 0, -37.4, 12.6, 34, 4.6, "arenasign"); [m.tube((s * 14, -36, 11), (s * 14, -37.2, 12.6), .3, "metal", n=4) for s in (-1, 1)]; [window(m, x, -34.3, 0, 6, 4) for x in range(-14, 15, 7)]; m.build("Arena")
    m = Mesh(); block(m, 0, 0, 26, 26, -10, 74, "f_newglass", "roof", 13, 13); block(m, 0, -2, 34, 34, -10, 15, "f_newglass#c8d8d0", "roof", 10, 10); m.face([(-13, -13, 74), (13, -13, 74), (13, -13, 78), (-13, -13, 92)], [(0, 0), (1, 0), (1, .3), (0, 1)], "carglass"); m.face([(-13, 13, 74), (-13, -13, 74), (-13, -13, 92)], [(0, 0), (1, 0), (1, 1)], "carglass"); m.face([(-13, -13, 92), (13, -13, 78), (13, 13, 74), (-13, 13, 74)], [(0, 0), (1, 0), (1, 1), (0, 1)], "carglass"); m.face([(13, -13, 74), (13, 13, 74), (13, -13, 78)], [(0, 0), (1, 0), (0, 1)], "carglass"); m.tube((-12, -12, 90), (-12, -12, 104), .3, "metal", n=4); m.box((-12, -12, 104), (.9, .9, .9), RED); m.build("CityTower")
    m = Mesh(); D = N + "3a3634"; L = N + "8a8a88"; m.loft([(-4, 5.4, 4.4), (1.4, 5, 4)], "imigongo", 10, (0, 0, 8, 1.3)); m.loft([(1.4, 4.4, 3.4), (2.4, 3.4, 2.6)], "andesrock", 9)            # a silverback, sitting on it
    m.loft([(2.2, 1.9, 1.7), (3.4, 2.1, 1.8), (5, 2.2, 1.5), (6.2, 1.9, 1.2), (6.8, 1, .9)], D, 10); m.box((0, 1.35, 4.4), (2.2, .6, 2), L, taper=(.8, .6)); a = len(m.v); m.loft([(6.4, .8, .85), (7.2, .95, 1), (8.1, .8, .9), (8.7, .35, .45)], D, 9); m.box((0, -.85, 6.95), (.9, .6, .7), N + "24211f", taper=(.8, .8)); m.box((0, -.85, 7.6), (1.1, .3, .22), N + "2c2826"); [m.box((s * .24, -.98, 7.42), (.14, .08, .1), N + "e8a83a") for s in (-1, 1)]; shift(m, a, 0, -.5)
    for s in (-1, 1): m.tube((s * 1.9, -.2, 5.9), (s * 2.5, -1.2, 4), .62, D, .5, 7); m.tube((s * 2.5, -1.2, 4), (s * 1.5, -2.2, 2.7), .5, D, .42, 7, caps=True); m.tube((s * 1.2, -.4, 2.9), (s * 1.9, -2.2, 3.3), .8, D, .5, 7); m.tube((s * 1.9, -2.2, 3.3), (s * 1.7, -2.6, 2.2), .5, D, .4, 7, caps=True)
    a = len(m.v); m.loft([(3, .5, .45), (3.9, .5, .4), (4.2, .3, .3)], D, 7); sphere(m, .42, 4.5, D, 8, 5); shift(m, a, .3, -2); m.build("Silverback")
    m = Mesh(); m.loft([(-4, 3.4, 3.4), (.9, 3, 3)], "ashlar", 14); m.loft([(.9, 2.2, 2.2), (2, 2.9, 2.9), (4, 3.1, 3.1), (5.4, 2.7, 2.7)], "basket", 18, (0, 0, 6, 1)); m.loft([(5.4, 2.95, 2.95), (5.8, 2.95, 2.95), (7.6, 1.6, 1.6), (10.4, .35, .35), (11, .08, .08)], "basket#ffe8c8", 18, (0, 0, 6, 1.3)); m.build("Agaseke")                          # the basket you bring a present in
    m = Mesh(); Q = N + "9aa0a8"; m.box((0, 0, -.5), (2.4, 3, 2.8), "imigongo", (0, 0, 1, 1)); [m.tube((s * .3, 0, .8), (s * .24, .1, 3.4), .07, N + "2a2a2c", n=5) for s in (-1, 1)]; m.loft([(-1.9, .1, .1, 0, 3.5), (-1, .5, .5, 0, 3.7), (.2, .62, .62, 0, 4), (1, .3, .34, 0, 4.4)], Q, 9, axis="y"); [m.face([(s * .5, .6, 4.3), (s * 2.9, .2, 6), (s * 2.7, -1, 5.4), (s * .5, -1, 4)][::k], [(0, 0)] * 4, N + "f0ece0") for s in (-1, 1) for k in (-1, 1)]                     # a grey crowned crane
    [m.face([(s * 2.9, .2, 6.02), (s * 2.7, -1, 5.42), (s * 1.8, -1.6, 4.7), (s * 1.9, -.4, 5.3)][::k], [(0, 0)] * 4, N + "4a2a24") for s in (-1, 1) for k in (-1, 1)]; m.tube((0, .9, 4.3), (0, 1.5, 6.1), .16, Q, .11, 7); sphere(m, .26, 6.25, N + "1c1c20", 8, 5, cy=1.6); m.box((0, 1.52, 6.2), (.54, .2, .22), WHITE); m.tube((0, 1.8, 6.22), (0, 2.3, 6.12), .06, N + "3a3a3c", .01, 4); [m.tube((0, 1.5, 6.45), (sin(a) * .34, 1.36, 6.45 + cos(a) * .5), .025, "gold", n=3) for a in (-.9, -.45, 0, .45, .9)]; m.box((0, 1.6, 5.9), (.12, .1, .24), RED); m.build("Crane")
    for v, (n, h) in enumerate(((3, 4.6), (2, 3.6))):
        m = Mesh(); q = random.Random(40 + v)
        for i in range(n):
            x, y, H = q.uniform(-1, 1), q.uniform(-1, 1), h * q.uniform(.7, 1); m.tube((x, y, -.4), (x, y, H * .62), .17, N + "7a7a44", .12, 6)
            for k in range(6): a = tau * k / 6 + q.uniform(0, .6); c, s = cos(a), sin(a); L = q.uniform(1.8, 2.5); w = .55; p, r = (x + c * L * .55, y + s * L * .55, H * .62 + L * .62), (x + c * L, y + s * L, H * .62 + L * .3); [m.quad((e[0] + s * w, e[1] - c * w, e[2]), (e[0] - s * w, e[1] + c * w, e[2]), (f[0] - s * w, f[1] + c * w, f[2]), (f[0] + s * w, f[1] - c * w, f[2]), "bananaleaf", (0, j * .5, 1, .5), double=True) for j, (e, f) in enumerate((((x, y, H * .6), p), (p, r)))]
            i == 0 and m.loft([(H * .4, .1, .1), (H * .5, .3, .3), (H * .6, .24, .24)], N + "a8c03a", 7)
        m.build("Banana%d" % v)
    m = Mesh(); pine(m, 0, 0, 7.4, 8.4, seed=9); m.build("Umunyinya"); m = Mesh(); tree(m, "bark", "flametree", 5.6, 6, 5, 3); m.build("FlameTree")
    m = Mesh(); moto(m, -.45, .95, "e8402a"); moto(m, .48, -1.0, "e8402a"); m.build("MotoTaxi")
    m = Mesh(); [moto(m, k * 1.15 - 1.15, .1 * (k % 2), "e8402a", False) for k in range(3)]; m.tube((-2, -1.6, 0), (-2, -1.6, 2.7), .04, "metal", n=5); cone(m, -2, -1.6, 1.5, 2.3, .6, N + "e8c02a", 8); m.build("MotoStand")
    m = Mesh(); block(m, 0, 0, 4.6, 3, -1, 2.7, N + "f4f8f8", None, 6, 4); m.box((0, -1.52, .5), (4.6, .06, 1), N + "2a7ab0"); m.quad((-1.7, -1.56, 1.05), (.6, -1.56, 1.05), (.6, -1.56, 2.2), (-1.7, -1.56, 2.2), AMBER); m.quad((1, -1.56, 0), (1.9, -1.56, 0), (1.9, -1.56, 2.2), (1, -1.56, 2.2), N + "1c4a7a"); m.quad((-2.5, -2.9, 2.5), (2.5, -2.9, 2.5), (2.5, 1.7, 3.2), (-2.5, 1.7, 3.2), T, (0, 0, 1.2, 1), double=True); sign(m, 0, -2.4, 3.3, 3.4, .85, "milkbar")
    [(m.tube((x, -2.1, 0), (x, -2.1, .55), .2, "metal#d8e0e4", .16, 8), m.tube((x, -2.1, .55), (x, -2.1, .72), .1, "metal#d8e0e4", .13, 8, caps=True)) for x in (-2, -1.5)]; m.build("MilkBar")
    m = Mesh(); q = random.Random(8); m.box((0, 0, .4), (2.6, 1.3, .8), "bark#c89a6a"); [sphere(m, q.uniform(.1, .16), .9, N + q.choice(("e8a02a", "c8c83a", "e85a2a", "6a9a3a", "7a2a4a")), 6, 4, cx=-1.1 + (i % 8) * .31, cy=-.4 + (i // 8) * .38) for i in range(24)]; m.tube((0, .2, .8), (0, .2, 2.5), .04, "metal", n=5); cone(m, 0, .2, 1.8, 2.2, .7, N + "e85a8a", 8); m.build("FruitStand")
    m = Mesh(); K = N + "2a2a2c"                                                # everything goes by bicycle, and all of it at once. Front +Y
    for w in (-.55, .55): m.tube((-.02, w, .34), (.02, w, .34), .34, K, n=12); m.tube((-.02, w, .34), (.02, w, .34), .06, "metal", n=6, caps=True); [m.tube((0, w, .34), (0, w + cos(a) * .32, .34 + sin(a) * .32), .01, "metal", n=3) for a in [tau * i / 6 for i in range(6)]]
    [m.tube(a, b, .025, N + "2a6a3a", n=4) for a, b in (((0, -.55, .34), (0, -.2, .82)), ((0, -.2, .82), (0, .4, .84)), ((0, -.55, .34), (0, -.1, .34)), ((0, -.1, .34), (0, .4, .8)), ((0, -.1, .34), (0, -.22, .9)), ((0, .55, .34), (0, .38, 1)))]; m.tube((-.28, .36, 1), (.28, .36, 1), .02, K, n=4); m.box((0, -.24, .95), (.14, .24, .06), K)
    for x, y, z in ((-.34, -.5, .72), (.34, -.5, .72), (0, -.6, 1.05), (-.24, -.3, 1.18), (.24, -.4, 1.2)): a = len(m.v); m.loft([(z - .26, .1, .1), (z, .24, .28), (z + .24, .1, .1)], N + "9ab83a", 7); shift(m, a, x, y)
    m.tube((.5, -.1, 0), (.1, -.2, .8), .025, "bark", n=4); m.build("BananaBike")
    m = Mesh(); dome(m, [(5.4, 0), (5.6, .5), (5, 2.6), (3.6, 4.6), (1.8, 6), (.3, 6.8), (.06, 8.2)], "bark#e0b870", 18, 9); m.box((0, -5, 1.2), (2, 1.6, 2.4), "imigongo", (0, 0, .5, .5)); m.quad((-.7, -5.83, 0), (.7, -5.83, 0), (.7, -5.83, 2), (-.7, -5.83, 2), N + "2a1a14"); [m.tube((cos(a) * 9, sin(a) * 9, -.4), (cos(a) * 9, sin(a) * 9, 1.7), .12, "bark#c89a6a", n=4) for a in [tau * i / 26 for i in range(26) if not 17 <= i <= 21]]; m.build("KingsHut")
    q = random.Random(21); m = Mesh(); hill(m, ((0, 0, 80, 190), (150, 50, 62, 150), (-160, 40, 56, 160)), "terraces", "terraces#e8d8b8", 6, 16)                                                       # and this is one of the other nine hundred and ninety
    for i in range(64):
        cx, H, R = q.choice(((0, 80, 190), (150, 62, 150), (-160, 56, 160))); a = q.uniform(pi, tau); f = q.uniform(.24, .85); z = H * (.32 + (.7 - f) / .28 * .36 if .42 < f < .7 else ((1 - f) / .3 * .32 if f >= .7 else .68 + (.42 - f) / .22 * .24)); x, y = cx + cos(a) * R * f, (0 if cx == 0 else 45) + sin(a) * R * f; w = q.uniform(6, 10); block(m, x, y, w, 6, z - 9, z + 4, N + q.choice(("e8d8b8", "c87a50", "f0ece0", "a8c0c8")), None); m.box((x, y, z + 4.6), (w + 1, 7, 1.2), T + q.choice(("", "#c86a4a", "#6a9ac0")), taper=(.9, .2)); i % 3 == 0 and window(m, x, y - 3.05, z + 1, 1.6, 1.6)
    m.build("Umusozi")
    m = Mesh(); gable(m, 0, 0, 7.9, 15.8, 0, 2.3, T, "f_painted", over=.45); m.build("TinRoof")
    m = Mesh(); m.quad((-1.9, -1.7, 2.9), (1.9, -1.7, 2.9), (1.9, 0, 3.5), (-1.9, 0, 3.5), T, (0, 0, 1, .5), double=True); [m.tube((s * 1.75, -1.6, 0), (s * 1.75, -1.6, 2.9), .05, N + "e8e0d0", n=5) for s in (-1, 1)]; m.box((0, -.5, .25), (1.7, .4, .5), "bark#c89a6a"); m.build("Veranda")
    m = Mesh(); m.quad((-3, -.06, .1), (3, -.06, .1), (3, -.06, 1.2), (-3, -.06, 1.2), "lasthill"); m.quad((3, .06, .1), (-3, .06, .1), (-3, .06, 1.2), (3, .06, 1.2), "lasthill"); [m.box((s * 2.4, 0, .1), (.08, .9, .16), "metal") for s in (-1, 1)]; m.build("Board")
    export("kigali")

# ---------------------------------------------------------------- Seoul
def eaves(m, cx, cy, w, d, z, h, out=2.4, ridge=.45, lift=1.0, mat="kawara#b4c0cc"):
    """A tiled palace roof, long side along X: it sags in the middle and turns up at the corners. Painted timber under it"""
    X, Y, R = w / 2 + out, d / 2 + out, w * ridge; P = lambda x, y, k: (cx + x, cy + y, k); m.box((cx, cy, z - .5), (w + out * .7, d + out * .7, 1.2), "dancheong", (0, 0, w / 5, 1))
    for s in (-1, 1):
        lo = [P(-X, s * Y, z + lift), P(-X * .55, s * Y, z + .1), P(X * .55, s * Y, z + .1), P(X, s * Y, z + lift)]; mid = [P(-R * 1.1, s * Y * .45, z + h * .42), P(-R * .5, s * Y * .45, z + h * .4), P(R * .5, s * Y * .45, z + h * .4), P(R * 1.1, s * Y * .45, z + h * .42)]; top = [P(-R, 0, z + h), P(-R * .5, 0, z + h * .97), P(R * .5, 0, z + h * .97), P(R, 0, z + h)]
        for a, b in ((lo, mid), (mid, top)): [m.quad(*((a[i], a[i + 1], b[i + 1], b[i]) if s < 0 else (a[i + 1], a[i], b[i], b[i + 1])), mat, (0, 0, w / 9, 1), double=True) for i in range(3)]
        e = [P(s * X, -Y, z + lift), P(s * X, Y, z + lift), P(s * R * 1.1, Y * .45, z + h * .42), P(s * R * 1.1, -Y * .45, z + h * .42)]; m.quad(*(e if s > 0 else (e[1], e[0], e[3], e[2])), mat, (0, 0, d / 9, 1), double=True)
        g = [P(s * R * 1.1, -Y * .45, z + h * .42), P(s * R * 1.1, Y * .45, z + h * .42), P(s * R, 0, z + h)]; m.face(g if s > 0 else g[::-1], [(0, 0), (1, 0), (.5, 1)], "dancheong")
    m.box((cx, cy, z + h), (R * 2 + .5, .6, .8), N + "e4dfd4"); [m.box((cx + s * R, cy, z + h + .7), (.6, .8, 1.3), N + "3a4048") for s in (-1, 1)]
def seoul():
    reset(); G = "gatestone"; W = N + "a8302a"; S = "ashlar#d8d4cc"
    def gate(name, w, d, base, arches, floors):
        m = Mesh(); xs = [x for a, r in arches for x in (a - r, a + r)]; e = [-w / 2] + xs + [w / 2]
        for i in range(0, len(e), 2): m.box(((e[i] + e[i + 1]) / 2, 0, base / 2 - 1), (e[i + 1] - e[i], d, base + 2), G, (0, 0, (e[i + 1] - e[i]) / 8, base / 8))
        for a, r in arches:
            for s in (-1, 1):
                K = 8; C = [(a + r * cos(pi * i / K), base * .5 + r * sin(pi * i / K)) for i in range(K + 1)]; [m.quad(*[(C[i][0], s * d / 2, C[i][1]), (C[i + 1][0], s * d / 2, C[i + 1][1]), (C[i + 1][0], s * d / 2, base), (C[i][0], s * d / 2, base)], G, (0, 0, .3, .4), double=True) for i in range(K)]
            [m.quad((C[i][0], -d / 2, C[i][1]), (C[i + 1][0], -d / 2, C[i + 1][1]), (C[i + 1][0], d / 2, C[i + 1][1]), (C[i][0], d / 2, C[i][1]), "dancheong", (0, 0, .3, 1), double=True) for i in range(K)]
        m.box((0, 0, base + .1), (w, d, .3), G); battlements(m, -w / 2, -d / 2 + .4, w / 2, -d / 2 + .4, base + .2, S, 2.2, 1.6, 1.1); battlements(m, -w / 2, d / 2 - .4, w / 2, d / 2 - .4, base + .2, S, 2.2, 1.6, 1.1); z = base
        for k in range(floors): q = 1 - k * .16; ww, dd = w * .72 * q, d * .56 * q; block(m, 0, 0, ww * .92, dd * .8, z, z + 4.4, N + "7a2a22", None); [m.tube((x, y, z), (x, y, z + 4.4), .34, W, n=7) for y in (-dd / 2, dd / 2) for x in [-ww / 2 + ww * i / 6 for i in range(7)]]; [window(m, x, -dd * .4 - .04, z + .8, ww * .1, 2.6, "f_hanok") for x in [-ww * .375 + ww * .15 * i for i in range(6)]]; eaves(m, 0, 0, ww, dd, z + 4.6, 5 if k == floors - 1 else 3.4); z += 7.2
        sign(m, 0, -d * .28 - 2.2, z - 2.7, 5, 1.3, N + "1c1c20", False); m.build(name)
    gate("Gwanghwamun", 40, 13, 8, ((-10, 2.4), (0, 3), (10, 2.4)), 2); gate("Namdaemun", 28, 12, 7, ((0, 2.8),), 2)
    m = Mesh()                                                                  # the throne hall on its terraces
    for k, (w, d) in enumerate(((62, 46), (54, 38))): m.box((0, 0, k * 1.8 - .1), (w, d, 2), S, (0, 0, 8, .5)); [m.box((x, s * d / 2, k * 1.8 + 1.4), (.5, .5, 1.1), S) for s in (-1, 1) for x in range(int(-w / 2), int(w / 2) + 1, 5)]
    block(m, 0, 0, 36, 22, 2.6, 9, "f_hanok#e8a890", None, 8, 6.4); [m.tube((x, s * 12.4, 2.6), (x, s * 12.4, 9), .5, W, n=8) for s in (-1, 1) for x in range(-18, 19, 6)]; eaves(m, 0, 0, 38, 25, 9.4, 5, 3.4, .42, 1.4); block(m, 0, 0, 28, 15, 13, 17, "f_hanok#e8a890", None, 8, 5); eaves(m, 0, 0, 29, 16, 17.4, 7.5, 3, .42, 1.4); m.build("ThroneHall")
    m = Mesh(); m.tube((0, 0, -30), (0, 0, 8), 9, S, 8.4, 20, caps=True); m.tube((0, 0, 8), (0, 0, 64), 3.6, N + "e4e8ec", 2.6, 16); [m.tube((0, 0, z), (0, 0, z + .5), 3.9, "headlight#58c8ff", n=16, caps=True) for z in range(14, 60, 9)]                                                       # you can see where the finish is from everywhere
    m.loft([(62, 3, 3), (66, 9.4, 9.4), (74, 10.4, 10.4), (78, 8.6, 8.6)], N + "dce2e8", 22); [m.loft([(z, 10.0 + k, 10.0 + k), (z + 2.2, 10.2 + k, 10.2 + k)], AMBER, 22, caps=(False, False)) for z, k in ((67, .1), (71, .4))]; m.tube((0, 0, 78), (0, 0, 90), 5.4, N + "c8d0d8", 4.6, 16, caps=True); m.tube((0, 0, 90), (0, 0, 92), 6, "headlight#38a8ff", 5.6, 16, caps=True)
    for i, (z0, z1, r) in enumerate(((92, 108, 2), (108, 124, 1.4), (124, 142, .8))): m.tube((0, 0, z0), (0, 0, z1), r, N + ("d83a2a", "f0f0f0", "d83a2a")[i], r * .7, 8, caps=True)
    m.box((0, 0, 142), (1.3, 1.3, 1.3), RED); m.build("NamsanTower")
    m = Mesh(); m.box((0, 0, .9), (6, .12, 1.8), "lovelocks", (0, 0, 2.4, .8)); [m.box((x, 0, 1), (.12, .2, 2), "metal") for x in (-3, 0, 3)]; m.build("LoveLocks")
    m = Mesh(); m.tube((0, 0, 0), (0, 0, 2.2), .1, "metal", n=5); [dome(m, [(1.5 - k * .32, .7 + k * .75), (.9 - k * .24, 1.9 + k * .7)], "lovelocks", 10, 3) for k in range(4)]; m.build("LockTree")
    m = Mesh(); m.loft([(-4, 31, 31), (60, 30, 30), (150, 25, 25), (230, 17, 17), (290, 8, 8), (304, 5.4, 5.4)], "lotte", 4, (0, 0, 4, 30), caps=(True, True), power=.55); [m.box((s * 3.4, 0, 306), (1.2, 9, 22), "headlight#cfe8ff", taper=(.4, .5)) for s in (-1, 1)]; m.box((0, 0, 318), (1.4, 1.4, 1.4), RED); m.build("LotteTower")
    m = Mesh(); m.loft([(-4, 22, 13), (30, 18.4, 11.4), (70, 17, 10.6), (112, 16.4, 10)], "f_gangnam#ffd070", 4, (0, 0, 6, 12), caps=(True, True), power=.5); m.box((0, 0, 114), (12, 8, 4), N + "8a6a2a"); m.box((0, 0, 119), (.5, .5, 8), "metal"); m.build("GoldTower")
    m = Mesh()                                                                  # a building with no straight lines, on purpose
    m.loft([(-52, 3, 3.4, 0, 3.4), (-42, 12, 7, 0, 7), (-24, 19, 9, -2, 9), (0, 17, 10.4, -1, 9.6), (22, 21, 8.6, 3, 9), (40, 15, 7, 6, 8.4), (52, 4, 4, 9, 8)], "ddp", 24, (0, 0, 6, 10), axis="x"); m.loft([(-46, 15, .5, 0, .4), (0, 24, .5, 0, .4), (48, 19, .5, 3, .4)], N + "9aa0a4", 12, axis="x"); m.quad((-20, -19.4, .2), (16, -19.2, .2), (13, -18.6, 4.4), (-17, -18.8, 4.4), "carglass"); [m.box((x, -20.6, 2), (.4, .4, 4), "headlight#cfe8ff") for x in (-14, -4, 6)]; m.build("DesignPlaza")
    m = Mesh(); m.box((0, 0, .6), (9, 5, 1.6), "ashlar#b0aca4"); A = "gold"            # two fists, crossed, for a song everybody is tired of
    for s in (-1, 1): m.tube((s * 4.6, .7 * s, 1.2), (-s * 1.3, .7 * s, 5.4), 1.0, A, .8, 10); m.tube((s * 5, .7 * s, .8), (s * 3.6, .7 * s, 2.4), 1.35, N + "17171c", 1.2, 10); a = len(m.v); sphere(m, 1.25, 0, A, 10, 6); shift(m, a, -s * 1.9, .7 * s, 6); [m.tube((-s * 2.5 + k * .42, .7 * s - 1.0, 6.6 - k * .1), (-s * 2.5 + k * .42, .7 * s - 1.1, 5.7 - k * .1), .25, A, n=6, caps=True) for k in range(4)]
    sign(m, 0, -2.56, .1, 8.6, 1.1, "handsign", False); m.build("Hands")
    m = Mesh(); m.box((0, 0, 1.4), (5.6, 5.6, 4.4), "ashlar#b0aca4", (0, 0, 1, 1)); B = N + "b8863a"; m.box((0, .7, 5.4), (4.4, 1, 3.8), B); m.box((0, 0, 4.4), (4.2, 3, 1.4), B); m.loft([(4.4, 1.6, 1.4), (6, 1.4, 1), (7.4, 1.2, .8), (7.8, .4, .4)], B, 9); m.tube((0, -1.2, 5.4), (0, -1.9, 3.7), 1.0, B, .8, 8); a = len(m.v); m.loft([(7.8, .42, .44), (8.5, .52, .54), (9, .5, .5), (9.3, .56, .5), (9.6, .3, .3)], B, 9); [m.box((s * .75, .1, 9.1), (.6, .1, .24), B) for s in (-1, 1)]; [m.tube((s * 1.2, -.1, 7), (s * 1.5, -1.3, 5.7), .34, B, .3, 6) for s in (-1, 1)]; m.box((1.4, -1.7, 5.7), (1.1, .8, .14), N + "e8c878"); m.build("KingSejong")                                       # he invented the alphabet. He would like you to read the signs
    m = Mesh(); C = ["headlight#" + c for c in ("ff4a5a", "ff9a3a", "ffe84a", "58e878", "38c8ff", "7a6aff", "e85ae8")]                                                                              # Banpo bridge, 130 m along Y, water at -4: it hoses the river in seven colours
    for s in (-1, 1):
        m.box((s * 11.1, 0, -.3), (1, 130, 1.6), N + "c8ccd2"); m.box((s * 11.1, 0, .9), (.12, 130, .1), "metal"); [m.box((s * 11.1, y, .6), (.12, .12, .8), "metal") for y in range(-64, 65, 4)]
        for i in range(32):
            y = -62 + i * 4; P = [Vector((s * (11.6 + k * 2.4), y, .9 + k * 2.7 - k * k * .72)) for k in range(6)]; [m.quad(p + Vector((0, -.5, 0)), p + Vector((0, .5, 0)), q + Vector((0, .7, 0)), q + Vector((0, -.7, 0)), C[i // 2 % 7], double=True) for p, q in zip(P, P[1:])]
    [m.box((0, y, -3), (20, 3, 5), "ashlar#b0aca4") for y in (-50, -17, 17, 50)]; m.build("RainbowBridge")
    m = Mesh()                                                                  # three glass islands that float
    for x, r, h, c in ((-26, 15, 14, "ff5ac8"), (8, 19, 19, "38e8ff"), (40, 11, 10, "a8ff48")):
        a = len(m.v); m.loft([(-.6, r + 3, r * .8 + 3), (.7, r + 3, r * .8 + 3)], N + "8a9298", 18); m.loft([(.7, r, r * .8), (h * .55, r * 1.08, r * .85), (h * .85, r * .84, r * .62), (h, r * .4, r * .3)], "carglass", 14)
        [m.tube((r * 1.09 * cos(t), r * .86 * sin(t), h * .55), (r * 1.09 * cos(t + tau / 14), r * .86 * sin(t + tau / 14), h * .55), .3, "headlight#" + c, n=4) for t in [tau * k / 14 for k in range(14)]]; shift(m, a, x)
    m.build("FloatingIslands")
    m = Mesh(); hill(m, ((0, 0, 150, 260), (190, 60, 110, 220), (-210, 50, 120, 230)), "andes#b8c0a8", "cliff#c8c0b8", 9, 16); m.build("Bugaksan")
    m = Mesh(); O = N + "e8622a"; m.box((0, 0, 1.0), (4.4, 2.4, 2.0), O, (0, 0, 1, 1)); m.box((0, 0, 2.25), (4.8, 2.8, .5), O, taper=(.86, .6)); m.quad((-1.9, -1.24, .8), (1.9, -1.24, .8), (1.9, -1.24, 1.8), (-1.9, -1.24, 1.8), AMBER); sign(m, 0, -1.42, 2.06, 2.8, .6, "tentsign", False); [(m.tube((x, -1.9, 0), (x, -1.9, .42), .16, N + "c83028", n=7, caps=True)) for x in (-1.4, -.5, .5, 1.4)]; [m.tube((x, -1.28, .84), (x, -1.28, 1.14), .05, N + "2a9a5a", .03, 5) for x in (-1.2, -.9, .2, 1.3)]; m.build("SojuTent")
    m = Mesh(); tree(m, "bark", "ginkgo", 7.4, 5, 5, 6); m.build("Ginkgo")
    m = Mesh(); P = "carpaint#e8702a"; small_car(m, 4.5, 1.8, P, ((-2.25, .4, .95), (-1.9, .3, 1.02), (1.1, .3, .98), (2.0, .34, .86), (2.25, .42, .7)), (-1.6, 1.0, .95, 1.5), roof=P); m.box((0, -.2, 1.64), (.7, .26, .2), AMBER); m.build("OrangeTaxi")
    m = Mesh(); eaves(m, 0, 0, 7, 14.6, 0, 3, 1.1, .3, .5); m.build("HanokRoof")
    m = Mesh(); [m.box((-1.4 + i * .7, -.5, 1.4 + (i % 2) * .4), (.5, .5, .62), "headlight#" + ("ff5a3a", "ffd84a", "58c8ff", "ff7ab8", "a8e85a")[i], taper=(.7, .7)) for i in range(5)]; m.tube((-2, -.5, 2.6), (2, -.5, 2.6), .02, N + "2a2a2a", n=3); [m.tube((-1.4 + i * .7, -.5, 2.6), (-1.4 + i * .7, -.5, 1.9), .01, N + "2a2a2a", n=3) for i in range(5)]; [m.tube((s * 2, -.5, 0), (s * 2, -.5, 2.7), .05, "bark", n=5) for s in (-1, 1)]; m.build("Lanterns")
    m = Mesh(); K = N + "17171c"; H = N + "38b8b0"; [m.tube((-.05, w, .25), (.05, w, .25), .25, K, n=10, caps=True) for w in (-.6, .6)]; m.box((0, -.2, .55), (.34, .8, .34), H, taper=(.9, .9)); m.box((0, .5, .7), (.36, .12, .6), H); m.box((0, -.2, .78), (.3, .7, .1), K); m.box((0, -.55, 1.12), (.5, .5, .56), H); m.tube((-.32, .42, 1.08), (.32, .42, 1.08), .025, K, n=4); m.tube((0, .6, .3), (0, .42, 1.08), .035, "metal", n=4); m.build("Scooter")
    m = Mesh(); a = N + "a8a49c"; m.box((0, 0, .8), (2, 3.2, 2.4), G, (0, 0, .4, .3)); m.loft([(-1.2, .5, .6, 0, 2.9), (0, .8, .9, 0, 3), (1, .7, 1, 0, 3.2)], a, 8, axis="y"); [m.tube((s * .45, 1.1, 3), (s * .45, 1.3, 2), .24, a, n=6, caps=True) for s in (-1, 1)]; b = len(m.v); sphere(m, .85, 0, a, 9, 6); shift(m, b, 0, 1.3, 4.3); m.box((0, 2.05, 4.0), (.9, .5, .3), N + "8a867e"); [m.box((s * .36, 2.0, 4.6), (.26, .2, .22), WHITE) for s in (-1, 1)]; m.build("Haetae")
    export("seoul")

CITIES = (lisbon, pittsburgh, kigali, seoul)
