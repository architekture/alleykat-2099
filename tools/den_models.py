"""The garage of somebody who rides for a living: a pedicab, a shelf of planks and cinder blocks, tires, a pump, things on nails. Called from garage() in build_models.py. The wall is behind (+Y), the room is at -Y."""
from math import sin, cos, pi, tau, radians
from mathutils import Matrix, Vector
from meshlib import Mesh

K = "noise#17171c"


def torus(m, c, r, w, mat, axis="x", n=16, k=6, tilt=None):
    """A tire: lying down (axis z) or standing (axis x or y)."""
    c = Vector(c)
    def P(i, j):
        a, b = tau * i / n, tau * j / k; q = r + w * cos(b); u, v, t = q * cos(a), q * sin(a), w * sin(b)
        p = Vector({"x": (t, u, v), "y": (u, -t, v), "z": (u, v, t)}[axis]); return c + (tilt @ p if tilt else p)
    for i in range(n):
        for j in range(k): m.face([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], [(i / 2, j / k), ((i + 1) / 2, j / k), ((i + 1) / 2, (j + 1) / k), (i / 2, (j + 1) / k)], mat, True)


def wheel(m, c, r, axis="x", tilt=None, w=.016, spokes="spokes"):
    c = Vector(c); torus(m, c, r - w, w, K, axis, tilt=tilt); torus(m, c, r - w * 2.2, w * .55, "metal", axis, tilt=tilt); q = r - w * 2
    U = {"x": ((0, 1, 0), (0, 0, 1)), "y": ((1, 0, 0), (0, 0, 1))}[axis]; u, v = (Vector(a) * q for a in U); u, v = (tilt @ u, tilt @ v) if tilt else (u, v)
    m.quad(c - u - v, c + u - v, c + u + v, c - u + v, spokes, double=True); d = u.cross(v).normalized() * .035; m.tube(c - d, c + d, .016, "metal", n=8, caps=True)


def pizza(m, at, turn):
    """What is left of it: an open box, a round one with two slices gone and a third on its way out. `at` is where the box stands."""
    R = Matrix.Rotation(turn, 3, "Z"); o = Vector(at); P = lambda x, y, z: o + R @ Vector((x, y, z)); card, side = "noise#d8ac74", "noise#b8884e"; H = .178
    m.quad(P(-H, -H, .004), P(H, -H, .004), P(H, H, .004), P(-H, H, .004), "pizzapaper")
    for a in range(4):                                                                                                     # the sides of the tray
        q = R @ Matrix.Rotation(a * pi / 2, 3, "Z"); m.box(o + q @ Vector((0, -H, .020)), (2 * H, .006, .040), card, rot=q, mats={"+z": side})
    lid = R @ Matrix.Rotation(-1.12, 3, "X"); hinge = P(0, H, .040); L = lambda x, y, z: hinge + lid @ Vector((x, y - 2 * H, z))      # leaning back, its inside to the room
    m.box(L(0, H, 0), (2 * H, 2 * H, .006), "pizzabox", rot=lid, mats={k: side for k in ("+x", "-x", "+y", "-y")})
    for x in (-H, H): m.box(L(x, H, .015), (.005, 2 * H, .030), card, rot=lid)
    m.box(L(0, .003, .015), (2 * H, .005, .030), card, rot=lid)
    n, r = 8, .150
    for i in range(n):                                                                                                      # a slice each: sauce, cheese, crust
        if i in (5, 6): continue
        out = .034 if i == 4 else 0.0; a, b = (tau * (i + e) / n for e in (.02, .98)); mid = (a + b) / 2; c = Vector((out * cos(mid), out * sin(mid), .010 if out else .006)); S = lambda q, u, z: P(*(c + Vector((u * cos(q), u * sin(q), z))))
        arc = [a + (b - a) * k / 3 for k in range(4)]; uv = lambda q, u: (.5 + .5 * u / r * cos(q), .5 + .5 * u / r * sin(q))
        for p, q in zip(arc, arc[1:]):
            m.face([S(p, 0, .012), S(p, r * .90, .013), S(q, r * .90, .013), S(q, 0, .012)], [uv(p, 0), uv(p, r * .9), uv(q, r * .9), uv(q, 0)], "pizza")
            prof = ((.86, .010), (.90, .024), (.97, .026), (1.03, .014), (1.02, 0))
            for (u, z), (w, y) in zip(prof, prof[1:]): m.face([S(p, r * u, z), S(p, r * w, y), S(q, r * w, y), S(q, r * u, z)], [(0, u), (0, w), (1, w), (1, u)], "noise#c07a34", True)
        for e in (a, b): m.face([S(e, 0, 0), S(e, r, 0), S(e, r, .016), S(e, 0, .012)][::1 if e == a else -1], [(0, 0), (1, 0), (1, 1), (0, 1)], "noise#d89a4a")
        for k, (u, t) in enumerate(((.42, .5), (.70, .24), (.70, .78))):
            if (i + k) % 5: d = S(a + (b - a) * t, r * u, .012); m.tube(d, d + Vector((0, 0, .005)), .0165, "noise#8a2018", .0150, 9); m.tube(d + Vector((0, 0, .0049)), d + Vector((0, 0, .0050)), .0150, "noise#b83a24", n=9, caps=True)
        if out: [m.path([S(e, r * u, .010), S(e, r * u, .002) - R @ Vector((.016 * cos(mid), .016 * sin(mid), 0)), S(e, r * u, .008) - R @ Vector((.034 * cos(mid), .034 * sin(mid), 0))], .0022, "noise#f0c050", 4) for e in (a, b) for u in (.35, .55, .72)]      # it does not want to go
        if i % 3 == 0: d = S(mid, r * .55, .016); m.box(d, (.026, .013, .002), "noise#2e6a34", rot=Matrix.Rotation(mid + .6, 3, "Z"))
    for u, w, q in ((.055, -.140, .3), (.10, -.115, 1.2)): m.path([P(u + .034 * cos(q + k * .5), w + .034 * sin(q + k * .5), .014) for k in range(4)], .0105, "noise#c07a34", 6)      # two crusts, somebody's
    for k in range(9): m.box(P(.03 + .11 * sin(k * 2.3), -.10 + .05 * cos(k * 3.7), .007), (.006, .005, .004), "noise#a86a2c")
    d = P(-.140, -.140, .004); m.tube(d, d + Vector((0, 0, .022)), .021, "noise#e8e4d8", .024, 10); m.tube(d + Vector((0, 0, .0215)), d + Vector((0, 0, .022)), .022, "noise#c8a03a", n=10, caps=True)      # garlic dip


def can(m, at, turn, roll, tex):
    """An empty on its side. `at` is its middle, `roll` turns the label up."""
    q = Matrix.Rotation(turn, 3, "Z") @ Matrix.Rotation(pi / 2, 3, "Y") @ Matrix.Rotation(roll, 3, "Z"); o = Vector(at); n = 14; P = lambda a, r, z: o + q @ Vector((r * cos(a), r * sin(a), z))
    prof = ((-.061, .024, None), (-.055, .031, "metal"), (.052, .031, tex), (.061, .024, "metal"), (.063, .025, "metal"))
    for (z, r, _), (y, s, mat) in zip(prof, prof[1:]):
        for i in range(n): a, b = tau * i / n, tau * (i + 1) / n; m.face([P(a, r, z), P(b, r, z), P(b, s, y), P(a, s, y)], [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)], mat, True)
    ring = [tau * i / n for i in range(n)]; m.face([P(a, .024, -.061) for a in ring[::-1]], [(.5, .5)] * n, "metal"); m.face([P(a, .024, .0605) for a in ring], [(.5, .5)] * n, "noise#9a9aa4")
    m.face([P(a, .009, .0610) + q @ Vector((.012, 0, 0)) for a in ring], [(.5, .5)] * n, "noise#0c0c10"); m.box(o + q @ Vector((-.005, 0, .0625)), (.016, .010, .002), "metal", rot=q)      # the hole and the tab


def noodles(m, at):
    """An instant cup: lid peeled back, half an egg, a fish cake, chopsticks standing in it like you should never do."""
    o = Vector(at); P = lambda x, y, z: o + Vector((x, y, z)); r0, r1, h = .043, .058, .128; face = lambda z: r0 + (r1 - r0) * z / h
    m.loft([(z, face(z), face(z)) for z in (0, .012, .118, h)], "noodlecup", 16, caps=(True, False)); n = 16 * 3 * 4 + 16; m.v[-n:] = [tuple(Vector(p) + o) for p in m.v[-n:]]
    torus(m, P(0, 0, h), r1, .0035, "noise#f4ecd8", "z", 16, 5)
    m.tube(P(0, 0, h - .001), P(0, 0, h - .022), r1 - .003, "noise#e8dcc4", face(h - .022) - .003, 16); m.tube(P(0, 0, h - .0205), P(0, 0, h - .020), face(h - .02) - .003, "noise#c87a2a", n=16, caps=True)      # and the broth
    for k in range(9): a = k * 2.4; q = .012 + .0036 * k; m.path([P(q * cos(a) + .012 * cos(a + e * 1.25), q * sin(a) + .012 * sin(a + e * 1.25), h - .017 + .004 * sin(e * 2 + k)) for e in range(6)], .0032, "noise#f0cf78", 5)
    c = P(-.022, -.018, h - .014); m.tube(c, c + Vector((0, 0, .010)), .0205, "noise#f4f0e4", .0195, 12); m.tube(c + Vector((0, 0, .0099)), c + Vector((0, 0, .010)), .0195, "noise#f4f0e4", n=12, caps=True); m.tube(c + Vector((0, 0, .009)), c + Vector((0, 0, .013)), .0115, "noise#ff9a1e", .0085, 10, caps=True)
    c = P(.022, -.026, h - .012); m.tube(c, c + Vector((0, 0, .006)), .0165, "noise#f4ecf0", n=12, caps=True); m.path([c + Vector((.0025 * e * cos(e * 1.1), .0025 * e * sin(e * 1.1), .0068)) for e in range(6)], .0018, "noise#ff5a9a", 4)
    for k in range(7): a = k * 1.9; c = P(.034 * cos(a) + .006, .030 * sin(a) + .008, h - .012); m.tube(c, c + Vector((0, 0, .004)), .0042, "noise#4a9a3a", n=6, caps=True)
    q = [P(0, r1 * .55 + s, h + z) for s, z in ((0, .004), (.034, .016), (.060, .040), (.070, .072))]; half = (.052, .050, .040, .020)                  # the lid, on its last bit of glue
    for a, b, u, w in zip(q, q[1:], half, half[1:]): m.quad(a - Vector((u, 0, 0)), a + Vector((u, 0, 0)), b + Vector((w, 0, 0)), b - Vector((w, 0, 0)), "noise#c8c8d0", double=True)
    for x, y in ((.020, .05), (.034, .035)): m.tube(P(x - .012, .004, h - .025), P(x + .062, y + .030, h + .125), .0032, "noise#c2271f", .0045, 6, caps=True)


def shelf():
    m = Mesh(); L, D = 1.86, .30                                                   # planks and cinder blocks, no screws. The tops are where scripts/menu.gd stands the trophies
    for z in (.20, .80, 1.40, 2.00): m.box((0, 0, z), (L, D, .036), "deskwood", (0, 0, 1, .3))
    for z0, z1 in ((0, .182), (.218, .782), (.818, 1.382), (1.418, 1.982)):
        n = max(1, round((z1 - z0) / .19)); h = (z1 - z0) / n
        for i in range(n):
            for x in (-L / 2 + .07, L / 2 - .07): m.box((x + .008 * ((i * 7 + int(z0 * 10)) % 3 - 1), 0, z0 + h * (i + .5)), (.11, D * .92, h - .006), "noise#9a969c"); m.box((x, -D * .46 - .001, z0 + h * (i + .5)), (.05, .004, h * .5), "noise#3a383e")
    c = "noise#c2271f"; m.box((-.52, 0, 2.115), (.46, .15, .19), K); m.box((-.52, -.078, 2.115), (.44, .01, .17), "noise#4a4a54")                 # a boom box
    for x in (-.66, -.38): m.tube((x, -.080, 2.105), (x, -.088, 2.105), .062, K, .050, 12, caps=True); m.tube((x, -.0885, 2.105), (x, -.0890, 2.105), .024, "metal", n=10, caps=True)
    m.box((-.52, -.086, 2.135), (.10, .008, .05), c); m.path([(-.72, 0, 2.20), (-.70, 0, 2.27), (-.34, 0, 2.27), (-.32, 0, 2.20)], .010, "metal", 6); m.tube((-.36, .05, 2.21), (-.20, .06, 2.62), .003, "metal", n=4, caps=True)
    for i, (x, w, t) in enumerate(((.12, .20, "stickers"), (.13, .17, "noise#2a4a7a"))): m.box((x, .01, 2.018 + .055 + i * .11), (w, .16, .108), t)                                                   # boxes of small parts
    m.tube((.46, 0, 2.018), (.46, 0, 2.13), .055, "noise#b85a34", .070, 10); m.tube((.46, 0, 2.12), (.46, 0, 2.121), .066, "noise#3a2818", n=10, caps=True)                                          # and a plant that is doing its best
    for i in range(11): a = i * 2.4; r = .10 + .05 * (i % 3); m.path([(.46, 0, 2.12), (.46 + r * .5 * cos(a), r * .5 * sin(a), 2.26 + .03 * (i % 2)), (.46 + r * 1.3 * cos(a), r * 1.0 * sin(a), 2.18 + .04 * (i % 4))], .010, "noise#3a7a3c" if i % 4 else "noise#a8904a", 4)
    m.build("Shelf")


def pedicab():
    """Two passengers, one gear, a canopy with fringe. The front wheel points into the room."""
    m = Mesh(); R = "noise#d8242c"; Y = "noise#ffc81e"; S = Matrix.Rotation(.30, 3, "Z")
    wheel(m, (0, -1.02, .33), .33, "x", S)
    for x in (-.52, .52): wheel(m, (x, .62, .33), .33)
    m.tube((0, -.80, .98), (0, -.78, .86), .026, R, n=8)                                                                                          # head tube, fork, bars
    for s in (-1, 1): m.tube((s * .05, -.86, .80), Vector((0, -1.02, .33)) + S @ Vector((s * .06, 0, 0)), .016, R, n=6)
    b = Vector((0, -.80, 1.06)); m.tube((0, -.80, .98), b, .014, "metal", n=6); g = [b + S @ Vector(p) for p in ((-.30, .16, .04), (-.24, -.02, .06), (0, 0, 0), (.24, -.02, .06), (.30, .16, .04))]; m.path(g, .013, "metal", 6)
    for a, b_ in ((g[0], g[1]), (g[4], g[3])): m.tube(a, a.lerp(b_, .7), .019, K, n=6, caps=True)
    for i, c in enumerate(("ff3a9a", "ffe83a", "38e8ff")):                                                                                        # streamers
        for e, s in ((g[0], -1), (g[4], 1)): m.path([e, e + Vector((s * .03 * (i - 1), .05, -.09)), e + Vector((s * .05 * (i - 1), .04, -.20))], .004, "noise#" + c, 3)
    m.path([(0, -.79, .92), (0, -.28, .52), (0, .10, .42)], .028, R, 8); m.tube((0, -.79, .86), (0, -.24, .36), .024, R, n=8); m.tube((0, -.24, .34), (0, -.10, .92), .020, R, n=8)      # frame
    m.loft([(-.30, .020, .016, 0, .95), (-.20, .035, .024, 0, .95), (-.04, .085, .032, 0, .955), (.02, .080, .028, 0, .955)], K, 8, axis="y"); m.wheel_ring([(-.004, .10), (.004, .10), (.004, .02), (-.004, .02), (-.004, .10)], "metal", 14)
    n = 14 * 4 * 4; m.v[-n:] = [(p[0] + .04, p[1] - .24, p[2] + .34) for p in m.v[-n:]]
    for s in (-1, 1): m.tube((s * .04, -.24, .34), (s * .11, -.24, .34), .008, "metal", n=5); m.box((s * .12, -.24 + s * .14, .34 + s * .06), (.09, .07, .02), K); m.tube((s * .06, -.24, .34), (s * .07, -.24 + s * .14, .34 + s * .06), .010, "metal", n=5)
    m.box((0, .62, .44), (.96, .60, .05), "deskwood"); m.box((0, .30, .40), (.80, .30, .03), "deskwood"); m.box((0, .56, .58), (.90, .42, .22), R); m.box((0, .56, .70), (.88, .42, .05), Y, taper=(.95, .92))                  # floor, bench
    m.box((0, .82, .92), (.90, .08, .46), Y, rot=Matrix.Rotation(-.16, 3, "X"))
    for x in (-.30, -.10, .10, .30): m.box((x, .765, .92), (.012, .012, .42), R, rot=Matrix.Rotation(-.16, 3, "X"))
    for s in (-1, 1): m.box((s * .47, .56, .66), (.04, .50, .36), R); m.path([(s * .47, .22, .66), (s * .47, .22, .86), (s * .47, .80, .90)], .016, "metal", 6); m.path([(s * .47, .30, .84), (s * .47, .24, 1.70)], .012, "metal", 6); m.path([(s * .47, .88, .90), (s * .47, .92, 1.70)], .012, "metal", 6)
    for i in range(6):                                                                                                                             # canopy, and the fringe on it
        x0, x1 = -.54 + .18 * i, -.36 + .18 * i; c = R if i % 2 else "noise#f0ece0"; h = lambda x: 1.70 + .10 * (1 - (x / .54) ** 2)
        m.quad((x0, .10, h(x0)), (x1, .10, h(x1)), (x1, 1.04, h(x1)), (x0, 1.04, h(x0)), c, double=True)
        for y, e in ((.10, 1), (1.04, -1)): a = (x0, x1)[::e]; m.quad((a[0], y, h(a[0]) - .10), (a[1], y, h(a[1]) - .10), (a[1], y, h(a[1])), (a[0], y, h(a[0])), c, double=True)
        for k in range(4): x = x0 + .0225 + .045 * k; m.tube((x, .098, h(x) - .10), (x, .096, h(x) - .145), .007, Y, .003, 4)
    for i in range(9): x = -.50 + .125 * i; m.tube((x, .085, 1.70 + .10 * (1 - (x / .54) ** 2) - .02), (x, .085, 1.70 + .10 * (1 - (x / .54) ** 2) - .05), .014, "headlight#" + ("ff5ab0", "ffd86a", "6ae8ff")[i % 3], .008, 5, caps=True)
    m.box((0, .335, .57), (.44, .012, .18), "noise#f4ecd8", mats={"-y": "tips"}); m.quad((-.40, .347, .48), (-.24, .347, .48), (-.24, .347, .66), (-.40, .347, .66), "stickers"); m.quad((.24, .347, .48), (.42, .347, .48), (.42, .347, .66), (.24, .347, .66), "stickers", (.3, .2, 1, .9))
    m.build("Pedicab")


def odds():
    m = Mesh(); d = radians(9)                                                                                                                     # four dead tires and a cone
    for i, (x, y) in enumerate(((0, 0), (.02, -.015), (-.018, .01), (.012, .02))): torus(m, (x, y, .028 + i * .052), .30, .026, "noise#%s" % ("1c1c22", "26262e", "8a5a30", "1c1c22")[i], "z", 18)
    m.box((0, 0, .235), (.24, .24, .02), "noise#e8641c", rot=Matrix.Rotation(.3, 3, "Z")); m.tube((0, 0, .24), (0, 0, .56), .085, "noise#e8641c", .018, 10, caps=True); m.tube((0, 0, .36), (0, 0, .44), .0585, "noise#f4ecd8", .0415, 10); m.build("Tires")
    m = Mesh(); m.box((0, 0, .02), (.26, .10, .03), "noise#c2271f"); m.tube((0, 0, .03), (0, 0, .52), .020, "noise#c2271f", n=8); m.tube((0, 0, .52), (0, 0, .70), .007, "metal", n=6); m.tube((-.12, 0, .71), (.12, 0, .71), .016, "deskwood", n=8, caps=True)      # track pump
    m.tube((0, -.022, .11), (0, -.040, .11), .034, "noise#f4ecd8", n=10, caps=True); m.path([(.02, 0, .06), (.12, -.04, .10), (.13, -.03, .34), (.05, -.01, .46), (.02, -.01, .40)], .006, K, 5); m.build("Pump")
    m = Mesh(); C = "noise#2a66b8"; w, h = .33, .27                                                                                                # milk crate: cans, a chain, a lock
    for z in (.02, .10, .18, .25): [m.box(c, s, C) for c, s in (((0, -w / 2, z), (w, .012, .034)), ((0, w / 2, z), (w, .012, .034)), ((-w / 2, 0, z), (.012, w, .034)), ((w / 2, 0, z), (.012, w, .034)))]
    [m.box((x * w / 2, y * w / 2, h / 2), (.024, .024, h), C) for x in (-1, 1) for y in (-1, 1)]; m.box((0, 0, .015), (w, w, .012), C); m.quad((-.09, -w / 2 - .008, .06), (.10, -w / 2 - .008, .05), (.11, -w / 2 - .008, .20), (-.08, -w / 2 - .008, .21), "stickers")
    for x, y, c in ((-.09, -.08, "c2271f"), (.02, -.10, "ffd21e"), (.10, -.02, "c2271f"), (-.06, .06, "2a8a5a")): m.tube((x, y, .10), (x, y, .27), .033, "noise#" + c, n=9); m.tube((x, y, .27), (x, y, .28), .033, "metal", .026, 9, caps=True)
    m.path([(.06, .10, .16), (.06, .10, .40), (.075, .10, .43), (.11, .10, .43), (.125, .10, .40), (.125, .10, .16)], .009, K, 6); m.tube((.03, .10, .30), (.155, .10, .30), .017, "noise#ffd21e", n=8, caps=True); m.build("Crate")
    m = Mesh()                                                                                                                                     # race wheels on nails, too nice for this wall
    for x, y, s in ((-.30, -.02, "spokes_dark"), (.32, -.05, "spokes_pair")): wheel(m, (x, y, 0), .335, "y", spokes=s, w=.012); m.tube((x, .04, .31), (x, -.09, .325), .006, "metal", n=5, caps=True)
    m.build("Wheels")
    m = Mesh()                                                                                                                                     # what is left of twenty alleycats
    for i, (x, z, a) in enumerate(((-.15, .36, .10), (.02, .38, -.14), (.17, .33, .06), (-.11, .11, -.08), (.07, .13, .16), (-.16, -.14, .05), (.02, -.12, -.10), (.17, -.10, .12))):
        q = Matrix.Rotation(a, 3, "Y"); P = lambda u, v: tuple(Vector((x, -.004 * (i % 3), z)) + q @ Vector((u * .070, 0, v * .105))); u, v = (i % 4) / 4, 1 - (i // 4) / 2
        m.quad(P(-1, -1), P(1, -1), P(1, 1), P(-1, 1), "spokecards", (u, v - .5, u + .25, v)); m.box(P(0, .92), (.012, .010, .012), "noise#ffe83a")
    m.build("SpokeCards"); m = Mesh()
    for i, (x, z, a, s) in enumerate(((-.42, .02, .06, 1), (-.08, .10, -.05, 1.05), (.26, .0, .03, 1), (-.26, -.40, -.09, .95), (.10, -.38, .07, 1), (.42, -.42, -.03, 1.02))):
        q = Matrix.Rotation(a, 3, "Y"); P = lambda u, v: tuple(Vector((x, -.003 * (i % 3), z)) + q @ Vector((u * .15 * s, 0, v * .23 * s))); u, v = (i % 3) * 43 / 128, 1 - (i // 3) / 2
        m.quad(P(-1, -1), P(1, -1), P(1, 1), P(-1, 1), "flyers", (u, v - .5, u + 42 / 128, v)); [m.box(P(e, .93), (.05, .003, .022), "noise#d8d2b8", rot=q) for e in (-.8, .8)]
    m.build("Flyers")
    m = Mesh(); m.box((0, 0, .06), (.055, .032, .12), K); m.box((0, -.017, .085), (.040, .004, .035), "noise#3a3a44"); m.box((0, -.0195, .035), (.030, .003, .014), "noise#ffc81e"); m.tube((-.016, 0, .12), (-.016, 0, .22), .005, K, .004, 6, caps=True); m.tube((.014, 0, .12), (.014, 0, .135), .008, K, n=6, caps=True); m.tube((.024, -.017, .108), (.024, -.0175, .108), .004, "headlight#ff3a2a", n=6, caps=True); m.build("Radio")      # dispatch


def den():
    shelf(); pedicab(); odds()
