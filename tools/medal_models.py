"""The medals: a piggy bank that has been broken into, a light bulb that gave up, a chainring and an old sewer cover. Each has a ribbon twice: hanging over a nail (Ribbon_), and thrown on a table (Lay_).
The nail is the origin. Called from build_models.py. Fronts face -Y; lying down, the table is at y = TABLE. scripts/medal.gd says in which metal."""
from math import sin, cos, pi, tau, radians, hypot
import numpy as np
from mathutils import Vector, Matrix
from meshlib import Mesh, reset, export

DROP = .23                                                       # from the nail to the middle of the medallion, as in scripts/medal.gd
TABLE = .0045
EDGE, DARK = "shine_medal_edge", "noise#17131a"
W = .0145                                                        # half a ribbon


def slab(m, shape, y0, y1, face, edge=EDGE, r=None, uv=None, bevel=0.0):
    """A flat piece of metal: shape is where its edge goes, (x, z) counter-clockwise seen from the front. bevel: how much of that edge is filed off."""
    r = r or max(max(abs(x), abs(z)) for x, z in shape); uv = uv or (lambda x, z: (.5 + x / r / 2, .5 + z / r / 2)); n = len(shape); top = shape
    if bevel:
        top = []
        for i, (x, z) in enumerate(shape):
            (xa, za), (xb, zb) = shape[i - 1], shape[(i + 1) % n]; t = Vector((xb - xa, zb - za)).normalized(); top.append((x - t.y * bevel, z + t.x * bevel))
    m.face([(x, y0, z - DROP) for x, z in top], [uv(x, z) for x, z in top], face); m.face([(x, y1, z - DROP) for x, z in shape[::-1]], [uv(x, z) for x, z in shape[::-1]], edge)
    for (xa, za), (xb, zb), (ta, sa), (tb, sb) in zip(shape, shape[1:] + shape[:1], top, top[1:] + top[:1]):
        k = y0 + bevel
        if bevel: m.quad((tb, y0, sb - DROP), (ta, y0, sa - DROP), (xa, k, za - DROP), (xb, k, zb - DROP), edge, (0, 0, .2, .2))
        m.quad((xb, k, zb - DROP), (xa, k, za - DROP), (xa, y1, za - DROP), (xb, y1, zb - DROP), edge, (0, 0, .2, .2))


circle = lambda r, n=28, k=1.0: [(cos(tau * i / n) * r, sin(tau * i / n) * r * k) for i in range(n)]


def egg(m, c, r, mat=EDGE, n=20, k=10, uv=None):
    """A ball, longer one way than another, with its back sawn off flat."""
    P = lambda i, j: (c[0] + sin(pi * j / k) * cos(tau * i / n) * r[0], min(c[1] - cos(pi * j / k) * r[1], TABLE), c[2] + sin(pi * j / k) * sin(tau * i / n) * r[2])
    for j in range(k):
        if P(0, j)[1] >= TABLE and P(0, j + 1)[1] >= TABLE: break
        for i in range(n):
            q = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)]; q = q[:3] if j == 0 else q      # the first ring is the point nearest to you
            m.face([(x, y, z - DROP) for x, y, z in q], [uv(x, z) if uv else (.5 + x * 6, .5 + z * 6) for x, y, z in q], mat, True)


def hoop(m, z, r=.0062, tube=.0016):
    """A ring, and the wire the ribbon goes over. Gives back how high that is."""
    m.path([(cos(tau * i / 12) * r, -.0005, z + sin(tau * i / 12) * r - DROP) for i in range(13)], tube, EDGE, 6, False)
    a = z + r - .001; b = a + .0105; w = W + .0015; m.path([(x, -.0005, h - DROP) for x, h in ((0, a), (w * .55, a + .003), (w, b - .003), (w, b), (-w, b), (-w, b - .003), (-w * .55, a + .003), (0, a))], .0013, EDGE, 6)
    return b


# ------------------------------------------------------------ ribbons: rows of points from one edge to the other, [(where, how far along), ...]
def weave(m, rows, mat, flip=False):
    """Cloth through these rows, with a front and a back."""
    def normal(i, j):
        a, b = Vector(rows[max(i - 1, 0)][j][0]), Vector(rows[min(i + 1, len(rows) - 1)][j][0]); c, d = Vector(rows[i][max(j - 1, 0)][0]), Vector(rows[i][min(j + 1, len(rows[i]) - 1)][0])
        n = (b - a).cross(d - c); return n.normalized() if n.length > 1e-12 else Vector((0, 1, 0))
    k = len(rows[0]) - 1
    for side in (1, -1):
        at = [[Vector(p) + normal(i, j) * .00045 * side for j, (p, _) in enumerate(r)] for i, r in enumerate(rows)]
        for i in range(len(rows) - 1):
            for j in range(k):
                q = [(at[i][j], (j / k, rows[i][j][1])), (at[i][j + 1], ((j + 1) / k, rows[i][j + 1][1])), (at[i + 1][j + 1], ((j + 1) / k, rows[i + 1][j + 1][1])), (at[i + 1][j], (j / k, rows[i + 1][j][1]))]
                q = q[::-1] if side > 0 else q; m.face([p for p, _ in q], [u for _, u in q], mat, True)


def hanging(cup, top):
    """Over the nail and down both sides, with a wave in each, and a twist in one of them that nobody took out."""
    m = Mesh(); L = DROP - top; n = 26
    for s in (-1, 1):
        rows = []
        for i in range(n + 1):
            t = i / n; z = .010 - (L + .010) * t; out = .0200 * sin(pi * min(1, t * 1.25 + .10)) ** .7 * (1 - t * .55) if t < 1 else 0; out = max(out, .0015) * (1 - max(0, t - .85) / .15 * .9)
            roll = pi * (lambda k: k * k * (3 - 2 * k))(min(1, max(0, (t - .30) / .36))) if s > 0 else .30 * sin(t * 9) * sin(pi * t); c = Vector((s * out, (-.0140 * sin(pi * min(1, max(0, (t - .12) / .80))) - .0050) if s > 0 else (.0035 * sin(t * 11) * sin(pi * t) + .0010), z)); wide = Vector((cos(roll), -sin(roll), .12 * s * sin(pi * t)))
            rows.append([(tuple(c + wide * W * u * (1 - .25 * (1 - min(1, t * 6))) + Vector((0, -.0018 * sin(t * 19 + u * 1.6) * sin(pi * t) * (1 if s < 0 else .5), 0))), t * 5) for u in (-1, -.5, 0, .5, 1)])
        weave(m, rows, "satin_ribbon_" + cup)
    m.box((0, .003, .010), (.006, .016, .006), "metal"); m.build("Ribbon_" + cup)


def lying(cup, top, turns, waves, seed):
    """Thrown on a table: from the wire round and back to it. turns: [how far, bending how much, and the way it folds to next], in metres and degrees. The first and the last piece grow or shrink until it is a loop again."""
    r = .0016; ends = (Vector((-.0010, top)), Vector((.0010, top)))
    def walk(first, last, rows=None):
        p, a, s, up, side = Vector(ends[0]), radians(turns[0][3]), 0.0, .0012, 1
        for i, (far, bend, to, *_) in enumerate(turns):
            far = first if i == 0 else last if i == len(turns) - 1 else far; n = max(6, round(far / .006)); step = far / n; hi = waves[i]
            a1 = a + radians(bend); cut0 = cut
            for k in range(n + 1):
                t = k / n; b = a + radians(bend) * t
                if k: p = p + Vector((cos(b - radians(bend) / n / 2), sin(b - radians(bend) / n / 2))) * step
                if rows is None: continue
                d, q = Vector((cos(b), sin(b))), Vector((-sin(b), cos(b))) * side; row = []
                for u in (-1, -.5, 0, .5, 1):
                    lean = 0.0                                    # the ends of a piece run along the crease, not straight across
                    if i > 0: lean += cut0[i - 1][1] * u * max(0, 1 - t * far / .030)
                    if to is not None: lean += cut0[i][0] * u * max(0, 1 - (1 - t) * far / .030)
                    calm = min(1, t * far / .028) * min(1, (1 - t) * far / .028); h = up + (.0012 - up) * t ** (4 if i else 1) + (.0040 * t if i == len(turns) - 1 else 0) + hi * (min(1, max(0, t - .55) * 4) if i == 0 else 1) * calm * (.5 + .5 * sin(t * far * 95 + seed + i * 2 + u * .9)) + (hi * .5 if i else 0) * calm * max(0, sin(t * pi * 2 + i)) * (1 + u) / 2
                    if i == 0: h += .0052 * max(0, 1 - t * far / .022) ** 2      # up from over the wire
                    row.append((p + q * W * u + d * lean, h, (s + t * far + lean) / .045))
                rows.append([((x.x, TABLE - h, x.y - DROP), v) for x, h, v in row])
            s += far; a = a1
            if to is None: break
            b = radians(to); c = (a + b) / 2; crease = Vector((cos(c), sin(c))); over = Vector((cos(a), sin(a))); over = (over - crease * over.dot(crease)).normalized(); up = .0012 + 2 * r      # it lies on top of itself from here
            if rows is not None:
                base = rows[-1]
                for k in range(1, 6): t = pi * k / 6; rows.append([((x + over.x * r * 1.6 * sin(t), y - (r - r * cos(t)), z + over.y * r * 1.6 * sin(t)), v) for (x, y, z), v in base])
            a = b; side = -side
        return p
    cut = []                                                     # how far the crease leans, seen from before and from after it, for half a ribbon
    a = radians(turns[0][3]); side = 1
    for far, bend, to, *_ in turns:
        a += radians(bend)
        if to is None: break
        b = radians(to); c = (a + b) / 2; k = W / sin(c - a) * cos(c - a) * side; cut.append((k, -W / sin(c - b) * cos(c - b) * side)); a = b; side = -side
    x = np.array([turns[0][0], turns[-1][0]], float)
    for _ in range(40):                                          # until both ends meet
        f = lambda v: np.array(walk(*v) - ends[1]); e = f(x); J = np.array([(f(x + d) - e) / 1e-5 for d in np.eye(2) * 1e-5]).T; x = x - np.linalg.solve(J, e)
        if hypot(*e) < 1e-7: break
    assert min(x) > .03, (cup, x)
    rows = []; walk(*x, rows); a, b = rows[-1], rows[0]            # and round the wire, where it goes through
    rows += [[(tuple(Vector(p) + (Vector(q) - Vector(p)) * t / 5 - Vector((0, 0, .0028 * sin(pi * t / 5)))), v + t * .02) for (p, v), (q, _) in zip(a, b)] for t in range(1, 6)]; m = Mesh(); weave(m, rows, "satin_ribbon_" + cup); m.build("Lay_" + cup); print("RIBBON", cup, [round(float(v), 3) for v in x])


# ------------------------------------------------------------ medallions
def pig(m):                                                      # flat: what was in it is gone
    uv = lambda x, z: (.5 + x / .110, .5 + z / .110)
    egg(m, (-.007, 0, .001), (.045, .0165, .034), "shine_medal_flat", 26, 14, uv)
    for x, z, a in ((-.034, -.026, -.12), (-.012, -.031, -.05), (.012, -.031, .05), (.030, -.026, .12)): m.tube((x, -.004, z - DROP), (x + a * .02, -.004, z - .014 - DROP), .0078, EDGE, .0088, 10, caps=True)
    c = (.027, -.009, .004); egg(m, c, (.0235, .0165, .0225), EDGE, 22, 12)
    m.tube((c[0] + .002, -.022, c[2] - .004 - DROP), (c[0] + .003, -.0285, c[2] - .004 - DROP), .0098, EDGE, .0092, 16, caps=True)
    for s in (-1, 1):
        m.tube((c[0] + .003 + s * .0036, -.0270, c[2] - .004 - DROP), (c[0] + .003 + s * .0036, -.0302, c[2] - .004 - DROP), .0019, DARK, n=8, caps=True); q = Vector((c[0] + s * .0095, -.0225, c[2] + .0075 - DROP)); m.tube(q, q + Vector((s * .0004, -.0016, .0002)), .0021, DARK, n=8, caps=True)
        e = Vector((c[0] + s * .012, -.012, c[2] + .0165 - DROP)); m.tube(e, e + Vector((s * .009, -.0045, .0135 if s < 0 else .006)), .0078, EDGE, .0010, 8, flat=.6)      # one ear up, one down
    m.path([(-.050, -.003, .006 - DROP), (-.057, -.004, .010 - DROP), (-.060, -.006, .004 - DROP), (-.055, -.007, .001 - DROP), (-.053, -.006, .009 - DROP), (-.060, -.004, .015 - DROP)], .0020, EDGE, 6)
    m.box((-.0235, -.0064, .0294 - DROP), (.021, .0034, .0050), DARK, rot=Matrix.Rotation(-.22, 3, "Y"))                                           # where the money went in


def bulb(m):                                                     # rolling: it was fine yesterday
    out = [(0, -.056), (.0140, -.0540), (.0265, -.0465), (.0350, -.0350), (.0385, -.0210), (.0375, -.0080), (.0325, .0040), (.0255, .0140), (.0195, .0225), (.0168, .0300)]; shape = out + [(-x, z) for x, z in out[::-1][:-1]]
    uv = lambda x, z: (.5 + x / .084, .5 + (z + .013) / .092)
    slab(m, shape, -.0025, TABLE, EDGE, bevel=.0015); n = len(shape); mid = Vector((0, -.0200))                                 # a rim of metal, and glass that bulges out of it
    ring = lambda k: [mid + (Vector(p) - mid) * k for p in shape]
    levels = [(ring(k), y) for k, y in ((.915, -.0028), (.86, -.0068), (.72, -.0112), (.50, -.0142), (.25, -.0156))]
    for (a, ya), (b, yb) in zip(levels, levels[1:]):
        for i in range(n): j = (i + 1) % n; q = [(*a[i], ya), (*a[j], ya), (*b[j], yb), (*b[i], yb)]; m.face([(x, y, z - DROP) for x, z, y in q], [uv(x, z) for x, z, y in q], "oil_medal_bulb", True)
    a, y = levels[-1]
    for i in range(n): q = [(*a[i], y), (*a[(i + 1) % n], y), (mid.x, mid.y, -.0160)]; m.face([(x, yy, z - DROP) for x, z, yy in q], [uv(x, z) for x, z, yy in q], "oil_medal_bulb", True)
    for k in range(5): z = .0290 + k * .0052; m.tube((-.0172, -.002, z - DROP + .0012), (.0172, -.002, z - DROP), .0040, EDGE, n=10, caps=True, flat=1.6)      # the screw: threads at a slant
    m.box((0, -.001, .0420 - DROP), (.029, .011, .030), EDGE); m.tube((0, -.002, .0550 - DROP), (0, -.002, .0610 - DROP), .0115, DARK, .0080, 14, caps=True); m.tube((0, -.002, .0605 - DROP), (0, -.002, .0635 - DROP), .0052, EDGE, .0044, 10, caps=True)


def cog(m):                                                      # hills: 46 teeth. Count them
    k = 46; teeth = [(cos(tau * i / k / 4) * r, sin(tau * i / k / 4) * r) for i, r in ((j, (.0500, .0540, .0540, .0500)[j % 4]) for j in range(k * 4))]
    inner = [(cos(tau * i / k / 4) * .042, sin(tau * i / k / 4) * .042) for i in range(k * 4)]
    for i in range(k * 4):
        j = (i + 1) % (k * 4); a, b, c, d = teeth[i], teeth[j], inner[j], inner[i]; at = lambda p, y: (p[0], y, p[1] - DROP); u = (0, 0, .15, .3)
        m.quad(at(d, -.0018), at(a, -.0018), at(b, -.0018), at(c, -.0018), EDGE, u); m.quad(at(c, .0018), at(b, .0018), at(a, .0018), at(d, .0018), EDGE, u); m.quad(at(b, -.0018), at(a, -.0018), at(a, .0018), at(b, .0018), EDGE, u); m.quad(at(d, -.0018), at(c, -.0018), at(c, .0018), at(d, .0018), EDGE, u)
    for i in range(5): a = pi / 2 + tau * (i + .5) / 5; m.tube((cos(a) * .025, 0, sin(a) * .025 - DROP), (cos(a) * .043, 0, sin(a) * .043 - DROP), .0045, EDGE, .0030, 6, flat=.5); m.tube((cos(a) * .0405, -.0032, sin(a) * .0405 - DROP), (cos(a) * .0405, .0032, sin(a) * .0405 - DROP), .0030, EDGE, n=8, caps=True)
    slab(m, circle(.032), -.0028, .0028, "shine_medal_hills")


def cover(m):                                                    # grime: cast iron, 1899, and heavier than it looks
    slab(m, circle(.0535, 40), -.0052, TABLE, "shine_medal_grime", bevel=.0012)
    for a in (radians(90), radians(210), radians(330)): m.tube((cos(a) * .0150, -.0050, sin(a) * .0150 - DROP), (cos(a) * .0150, -.0054, sin(a) * .0150 - DROP), .0030, DARK, n=10, caps=True)      # to lift it by


# how each ribbon fell: [length, bend, the way it goes after the fold, and for the first the way it sets out], in metres and degrees; how high the waves are, and which
FALLS = {"flat": ([(.09, 40, 12, 97), (.088, -14, -142), (.09, 44, None)], (.009, .013, .009), 1.0), "rolling": ([(.09, -42, 170, 84), (.080, 16, -36), (.09, -46, None)], (.007, .014, .010), 2.2),
    "hills": ([(.09, 36, 4, 100), (.094, 12, -128), (.09, 32, None)], (.009, .012, .010), 3.6), "grime": ([(.09, -36, 176, 80), (.092, -12, -50), (.09, -34, None)], (.007, .013, .011), 5.0)}


def medals():
    reset()
    for cup, make, z in (("flat", pig, .0390), ("rolling", bulb, .0690), ("hills", cog, .0600), ("grime", cover, .0592)):
        m = Mesh(); make(m); top = hoop(m, z); m.build("Medal_" + cup); hanging(cup, top); lying(cup, top, *FALLS[cup])
    export("medals")
