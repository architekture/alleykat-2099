"""Landmarks, vehicles and street furniture of the seven world-tour cities, one .glb each. Run by build_models.py.
Fronts face -Y (south in the game at yaw 0). Tall things have foundations below 0 wherever the ground slopes."""
import random
from math import sin, cos, pi, tau, radians
from mathutils import Matrix, Vector
from meshlib import Mesh, reset, export, dome, wall, block, columns

N = "noise#"
RED, AMBER, WHITE = "headlight#ff3020", "headlight#ffd070", "headlight#fff0dc"

# ---------------------------------------------------------------- shared shapes
def shift(m, since, dx=0., dy=0., dz=0., k=1., z0=0.):
    """Moves (and scales by k about height z0) everything added since len(m.v) was `since`"""
    m.v[since:] = [(p[0] * k + dx, p[1] * k + dy, (p[2] - z0) * k + z0 + dz) for p in m.v[since:]]
def gable(m, cx, cy, w, d, z, h, mat, end=None, along="y", over=.6, urep=6.):
    """Pitched roof over a block of the same cx, cy, w (along X) and d (along Y). along = direction of the ridge."""
    R = (lambda x, y, zz: (cx + x, cy + y, zz)) if along == "y" else (lambda x, y, zz: (cx - y, cy + x, zz))
    hw, hd = (w / 2, d / 2) if along == "y" else (d / 2, w / 2)
    for s in (-1, 1): m.quad(R(s * (hw + over), -s * (hd + over), z - over * h / hw), R(s * (hw + over), s * (hd + over), z - over * h / hw), R(0, s * (hd + over), z + h), R(0, -s * (hd + over), z + h), mat, (0, 0, 2 * hd / urep, hw / urep), double=True)
    if end:
        for s, back in ((-1, 0), (1, 0), (-1, .02), (1, .02)): m.face([R(s * hw, s * (hd - back), z), R(-s * hw, s * (hd - back), z), R(0, s * (hd - back), z + h)][::-1 if back else 1], [(0, 0), (w / 8, 0), (w / 16, h / 8)][::-1 if back else 1], end)
def pyramid(m, cx, cy, w, d, z, h, mat, tip=.02, urep=6.):
    a = [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]; m.quad(*[(*p, z) for p in a[::-1]], mat, (0, 0, w / urep, d / urep))
    for i in range(4):
        p, q = a[i], a[(i + 1) % 4]; t = lambda k: (cx + (k[0] - cx) * tip, cy + (k[1] - cy) * tip, z + h); m.quad((*p, z), (*q, z), t(q), t(p), mat, (0, 0, w / urep, h / urep))
def cone(m, cx, cy, r, z, h, mat, n=8, tip=.05, urep=4): dome(m, [(r, z), (tip, z + h)], mat, n, urep, cx, cy)
def sphere(m, R, z, mat, n=14, k=7, urep=8, cx=0, cy=0, lo=-pi / 2, vrep=1., inside=False):
    q = [(R * cos(lo + (pi / 2 - lo) * i / k) + .001, z + R * sin(lo + (pi / 2 - lo) * i / k)) for i in range(k + 1)]; a = len(m.f); dome(m, q, mat, n, urep, cx, cy)
    if inside: m.f[a:] = [f[::-1] for f in m.f[a:]]; m.uv[a:] = [u[::-1] for u in m.uv[a:]]
def sign(m, cx, y, z, w, h, mat, back=True):
    m.quad((cx - w / 2, y, z), (cx + w / 2, y, z), (cx + w / 2, y, z + h), (cx - w / 2, y, z + h), mat)
    if back: m.quad((cx + w / 2, y + .1, z), (cx - w / 2, y + .1, z), (cx - w / 2, y + .1, z + h), (cx + w / 2, y + .1, z + h), mat)
def disc(m, x, y, z, r, mat, n=16): m.face([(x + r * cos(tau * (i + .5) / n), y, z + r * sin(tau * (i + .5) / n)) for i in range(n)], [(.5 + .5 * cos(tau * (i + .5) / n), .5 + .5 * sin(tau * (i + .5) / n)) for i in range(n)], mat)
def fanlight(m, x, y, z, r, mat, k=12): m.face([(x - r * cos(pi * i / k), y, z + r * sin(pi * i / k)) for i in range(k + 1)][::-1], [(.5 - .5 * cos(pi * i / k), sin(pi * i / k)) for i in range(k + 1)][::-1], mat)
def clocks(m, cx, cy, half, z, r, mat="clock"):
    for i in range(4): R = Matrix.Rotation(i * pi / 2, 3, "Z"); m.quad(*[R @ Vector(p) + Vector((cx, cy, z)) for p in ((-r, -half, -r), (r, -half, -r), (r, -half, r), (-r, -half, r))], mat)
def girders(m, levels, mats, cx=0, cy=0, twist=0, n=4, urep=1.):
    """Lattice tower: levels = [(z, half width)...]"""
    for k in range(len(levels) - 1):
        (z0, a), (z1, b) = levels[k], levels[k + 1]; mat = mats[k % len(mats)]
        for i in range(n):
            P = lambda q, r, z: (cx + r * cos(tau * (q + .5) / n + twist) * 1.414, cy + r * sin(tau * (q + .5) / n + twist) * 1.414, z); m.quad(P(i, a, z0), P(i + 1, a, z0), P(i + 1, b, z1), P(i, b, z1), mat, (0, 0, urep, max(1, round((z1 - z0) / (a + b)))), double=True)
def truss(m, x0, x1, y, zlo, zhi, mat, step=12.):
    """Side of a big bridge along X. zlo, zhi = functions of x"""
    k = max(1, round(abs(x1 - x0) / step))
    for i in range(k): a, b = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k; m.quad((a, y, zlo(a)), (b, y, zlo(b)), (b, y, zhi(b)), (a, y, zhi(a)), mat, double=True)
def ferris(m, R, hub, n, rim, cab, glow, depth=2.4, legs=1., size=2.2):
    """Big wheel facing -Y"""
    P = lambda i, r, y: (r * cos(tau * i / n), y, hub + r * sin(tau * i / n))
    for i in range(n):
        for y in (-depth / 2, depth / 2): m.tube(P(i, R, y), P(i + 1, R, y), R * .011, rim, n=4); m.tube(P(i, R * .92, y), P(i + 1, R * .92, y), R * .008, glow, n=4)
        if i % 2 == 0: m.tube(P(i, 0, 0), P(i, R, 0), R * .005, rim, n=3)
        m.tube(P(i, R, -depth / 2), P(i, R, depth / 2), R * .009, rim, n=3)
        x, _, z = P(i, R + size * .75, 0); m.box((x, 0, z), (size, depth * 1.1, size), cab, taper=(.8, .8)); m.box((x, 0, z), (size * 1.02, depth * 1.12, size * .4), glow)
    m.tube((0, -depth, hub), (0, depth, hub), R * .05, rim, n=8, caps=True)
    for y in (-1, 1): [m.tube((s * R * .42 * legs, y * (depth + R * .12), 0), (0, y * depth, hub), R * .018, rim, n=5) for s in (-1, 1)]
def boulder(tex):
    """Of the same stone as the hills it rolled down from. Cities without their own get the red one from Tucson"""
    m = Mesh(); m.loft([(-.3, 1.0, .85), (.35, 1.1, .9, .1, 0), (.85, .7, .55, -.1, .1), (1.1, .25, .2)], tex, 7, (0, 0, 1, .5), smooth=False); m.build("Boulder")
def cards(m, mat, z, w, h, n=3, lean=0.):
    for i in range(n): a = pi * i / n; c, s = cos(a) * w / 2, sin(a) * w / 2; m.quad((lean - c, -s, z - h / 2), (lean + c, s, z - h / 2), (lean + c, s, z + h / 2), (lean - c, -s, z + h / 2), mat, double=True)
def vault(m, r, y0, y1, z, mat, k=8, urep=3., vrep=8., inside=False):
    """Barrel roof along Y"""
    for i in range(k):
        a, b = pi * i / k, pi * (i + 1) / k; n = max(1, round((y1 - y0) / 14))
        for j in range(n):
            p, q = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n; f = [(r * cos(a), p, z + r * sin(a)), (r * cos(a), q, z + r * sin(a)), (r * cos(b), q, z + r * sin(b)), (r * cos(b), p, z + r * sin(b))]; u = (p / vrep, i * urep / k, q / vrep, (i + 1) * urep / k)
            if inside: f = [f[1], f[0], f[3], f[2]]
            m.quad(*f, mat, u)
def arch_front(m, half, inner, z, top, y, mat, d=0., k=8, su=8.):
    """Wall with a round-headed opening, facing -Y (and +Y if d > 0, that far behind). inner = half width, z = springing height"""
    for yy, s in ((y, 1), (y + d, -1))[:2 if d else 1]:
        Q = lambda pts: m.face(pts if s > 0 else pts[::-1], [(p[0] / su, p[2] / su) for p in (pts if s > 0 else pts[::-1])], mat)
        Q([(-half, yy, 0), (-inner, yy, 0), (-inner, yy, z), (-half, yy, z)]); Q([(inner, yy, 0), (half, yy, 0), (half, yy, z), (inner, yy, z)])
        pt = [(-inner * cos(pi * i / k), yy, z + inner * sin(pi * i / k)) for i in range(k + 1)]
        for i in range(k):
            a, b = pt[i], pt[i + 1]; ta, tb = (-half + 2 * half * i / k, yy, top), (-half + 2 * half * (i + 1) / k, yy, top); Q([a, b, tb, ta])
        Q([(-half, yy, z), (-inner, yy, z), (-half, yy, top)]); Q([(inner, yy, z), (half, yy, z), (half, yy, top)])
    if d:
        for s in (-1, 1): m.quad((s * inner, y + (0 if s < 0 else d), 0), (s * inner, y + (d if s < 0 else 0), 0), (s * inner, y + (d if s < 0 else 0), z), (s * inner, y + (0 if s < 0 else d), z), mat, (0, 0, d / su, z / su)); m.quad((s * half, y + (d if s < 0 else 0), 0), (s * half, y + (0 if s < 0 else d), 0), (s * half, y + (0 if s < 0 else d), top), (s * half, y + (d if s < 0 else 0), top), mat, (0, 0, d / su, top / su))
        for i in range(k): a, b = pt[i], pt[i + 1]; m.quad((a[0], y, a[2]), (a[0], y + d, a[2]), (b[0], y + d, b[2]), (b[0], y, b[2]), mat, (0, 0, d / su, .3))
        m.quad((-half, y, top), (half, y, top), (half, y + d, top), (-half, y + d, top), "roof", (0, 0, half / 3, d / 6))
def figure(m, x, y, z, h, mat, arm=None):
    a = len(m.v); m.loft([(z, h * .14, h * .11), (z + h * .45, h * .12, h * .09), (z + h * .8, h * .15, h * .09), (z + h * .84, h * .05, h * .05), (z + h * .87, h * .07, h * .08), (z + h, h * .05, h * .06)], mat, 6); shift(m, a, x, y)
    if arm: m.tube((x, y, z + h * .76), (x + arm[0] * h, y + arm[1] * h, z + h * (.76 + arm[2])), h * .04, mat, n=4, caps=True)
def hill(m, humps, soil, rock, seed=1, n=14):
    q = random.Random(seed)
    for cx, cy, H, R in humps:
        ring = [[(cx + R * f * cos(tau * i / n) * q.uniform(.9, 1.1), cy + R * f * sin(tau * i / n) * q.uniform(.9, 1.1), H * z + (q.uniform(-.04, .04) * H if z else -14)) for i in range(n)] for f, z in ((1, 0), (.7, .32), (.42, .68), (.2, .92), (.07, 1))]
        for k in range(4):
            for i in range(n): j = (i + 1) % n; m.quad(ring[k][i], ring[k][j], ring[k + 1][j], ring[k + 1][i], rock if k == 1 else soil, (0, 0, 5, 4))
        m.face(ring[-1], [(.5, .5)] * n, soil)
def coach(m, l, w, h, side, front, roof, z=.45):
    m.box((0, 0, z + (h - z) / 2), (w, l, h - z), side, mats={"+y": front, "-y": front, "+z": roof, "-z": N + "202020"}); m.box((0, 0, z * .55), (w * .8, l * .92, z * .9), N + "17171c")
def tyres(m, w, ys, r=.45):
    for y in ys:
        for s in (-1, 1):
            x = s * (w / 2 + .034); m.tube((s * (w / 2 - .22), y, r), (s * (w / 2 + .03), y, r), r, N + "17171c", n=10, caps=True)
            m.quad((x, y - s * r, 0), (x, y + s * r, 0), (x, y + s * r, 2 * r), (x, y - s * r, 2 * r), "carwheel")
SIDES = ("saloon", "pickup", "hatch", "van")
def car_skin(m, wheels, z0, z1, side="saloon"):
    """Lays "carpaint" and "carglass" (tools/cars_tex.py) over everything painted so far, by where each face points.
    wheels: how far back and how far forward, so the arches land on them; z0, z1: sill and shoulder."""
    mid, half = (wheels[0] + wheels[-1]) / 2, (wheels[-1] - wheels[0]) / 2; row = SIDES.index(side); w = max(abs(p[0]) for p in m.v)
    clip = lambda a, lo=.02, hi=.98: min(hi, max(lo, a))
    for k, f in enumerate(m.f):
        mat = m.mats[m.m[k]].partition("#")[0]
        if mat not in ("carpaint", "carglass"): continue
        P = [Vector(m.v[i]) for i in f]; n = sum(((P[i] - P[0]).cross(P[i + 1] - P[0]) for i in range(1, len(P) - 1)), Vector()).normalized(); aside = abs(n.x) > max(abs(n.y), abs(n.z) * .7)
        if mat == "carglass":
            m.uv[k] = [((1 if aside else 0 if n.y > 0 else 2) / 3 + (1 - u % 1.0001 if aside and n.x < 0 else u % 1.0001) / 3, v) for u, v in m.uv[k]]; continue
        along = [clip(.5 + (p.y - mid) / half * .3) for p in P]; up = [clip((p.z - z0) / (z1 - z0), .03, .93) for p in P]; across = [clip(.5 + p.x / w * .5) for p in P]
        if n.z < -.6: m.uv[k] = [(.2, 1 - (row * 48 + 45) / 448)] * len(P)
        elif aside: m.uv[k] = [(u, 1 - (row + (4 if n.x < 0 else 0) + 1 - v) * 48 / 448) for u, v in zip(along, up)]
        elif n.z > .6: m.uv[k] = [(u * .5, v / 7) for u, v in zip(along, across)]
        else: m.uv[k] = [((.5 if n.y > 0 else .75) + u * .25, v / 7) for u, v in zip(across, up)]
PLAIN = (.17, .04, .3, .1)             # a patch of "carpaint" with nothing on it
RUBBER = N + "17171c"
def hull(m, slices, mats):
    """A body with six sides, nose to tail. slices: y, then half width and height of the sill, the waist and the shoulder; mats: under, below the waist, above it, on top"""
    L = [[(-a, y, za), (a, y, za), (b, y, zb), (c, y, zc), (-c, y, zc), (-b, y, zb)] for y, a, za, b, zb, c, zc in slices]; side = (mats[0], mats[1], mats[2], mats[3], mats[2], mats[1])
    for a, b in zip(L, L[1:]): [m.quad(a[(i + 1) % 6], a[i], b[i], b[(i + 1) % 6], side[i]) for i in range(6)]
    for q, f in ((L[0], 1), (L[-1], -1)):
        for ids, mat in (((0, 1, 2, 5), mats[1]), ((5, 2, 3, 4), mats[2])): m.face([q[i] for i in ids][::f], [(0, 0)] * 4, mat)
def greenhouse(m, pts, w0, w1, belt, mats, paint, posts=()):
    """The top half of an old car: pts is its outline from the tail (y, z); mats: what each stretch of that is made of; the sides are glass, with posts at those y"""
    high = max(z for _, z in pts); w = lambda z: w0 + (w1 - w0) * (z - belt) / (high - belt); y0, y1 = pts[0][0], pts[-1][0]; u = lambda y: (y - y0) / (y1 - y0)
    for ((ya, za), (yb, zb)), mat in zip(zip(pts, pts[1:]), mats):
        m.quad(*(((-w(za), ya, za), (w(za), ya, za), (w(zb), yb, zb), (-w(zb), yb, zb)) if mat != "carglass" or yb < 0 else ((w(zb), yb, zb), (-w(zb), yb, zb), (-w(za), ya, za), (w(za), ya, za))), mat)
        for s in (-1, 1): q = [(s * w0, ya, belt), (s * w0, yb, belt), (s * w(zb), yb, zb), (s * w(za), ya, za)]; t = [(u(ya), .06), (u(yb), .06), (u(yb), .06 + .88 * (zb - belt) / (high - belt)), (u(ya), .06 + .88 * (za - belt) / (high - belt))]; t = t if s > 0 else [(1 - a, b) for a, b in t]; m.face(q[::s], t[::s], "carglass")
    for y in posts:
        z = next(za + (zb - za) * (y - ya) / (yb - ya) for (ya, za), (yb, zb) in zip(pts, pts[1:]) if ya <= y <= yb)
        for s in (-1, 1): q = [(s * (w0 + .012), y - .04, belt), (s * (w0 + .012), y + .04, belt), (s * (w(z) + .012), y + .04, z), (s * (w(z) + .012), y - .04, z)]; m.face(q[::s], [(.2, .06)] * 4, paint)
def fender(m, s, y, r, x0, x1, paint, z=.31, flat=1.0):
    """A round one, over one wheel"""
    n = 6; P = [(y - cos(pi * i / n) * r * flat, z - .06 + sin(pi * i / n) * r) for i in range(n + 1)]; I = [(y - cos(pi * i / n) * r * .74 * flat, z - .06 + sin(pi * i / n) * r * .74) for i in range(n + 1)]
    for i in range(n): a, b, c, d = P[i], P[i + 1], I[i + 1], I[i]; q = [(s * x0, *a), (s * x1, *a), (s * x1, *b), (s * x0, *b)]; m.face(q[::s], [(PLAIN[0], .05), (PLAIN[2], .05), (PLAIN[2], .1), (PLAIN[0], .1)], paint); q = [(s * x1, *d), (s * x1, *c), (s * x1, *b), (s * x1, *a)]; m.face(q[::s], [(PLAIN[0], .05), (PLAIN[2], .05), (PLAIN[2], .1), (PLAIN[0], .1)], paint)
def round_lamp(m, x, y, z, r=.13): m.tube((x, y - .16, z), (x, y, z), r * .8, "metal", r, n=8); m.tube((x, y, z), (x, y + .02, z), r * .84, "carlight", n=8, caps=True)
def minibus(m, l, w, h, upper, lower, wheels, stripe=None, r=.34):
    """Sixteen seats, thirty people. l, w: half length and half width"""
    z = .34 + (h - .34) * .4; hull(m, [(-l, w * .93, .42, w * .97, z, w * .84, h * .95), (-l + .12, w * .97, .34, w, z, w * .88, h), (l * .74, w * .97, .34, w, z, w * .88, h), (l * .97, w * .95, .36, w * .97, z, w * .82, h * .92), (l, w * .92, .42, w * .94, z * .96, w * .8, h * .88)], (lower, lower, upper, upper))
    side = lambda q: w - w * .12 * (q - z) / (h - z) + .012; a, b = z + (h - z) * .16, z + (h - z) * .74
    for i in range(3):
        y0, y1 = -l * .9 + i * l * .56, -l * .9 + i * l * .56 + l * .5
        for s in (-1, 1): q = [(s * side(a), y0, a), (s * side(a), y1, a), (s * side(b), y1, b), (s * side(b), y0, b)]; m.quad(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), "carglass")
    for y, s in ((l + .012, 1), (-l - .012, -1)): m.quad((s * w * .78, y, a), (-s * w * .78, y, a), (-s * w * .74, y, b), (s * w * .74, y, b), "carglass")
    if stripe: m.box((0, -.05, z - .12), (w * 2 + .02, l * 1.7, .16), stripe)
    car_skin(m, wheels, .36, h, "van"); tyres(m, w * 2 - .04, wheels, r); [m.box((0, y, .42), (w * 1.9, .12, .16), RUBBER) for y in (-l - .02, l + .02)]; [m.box((s * w * .68, l + .02, .74), (.28, .06, .2), "carlight") for s in (-1, 1)]; [m.box((s * w * .8, -l - .02, .86), (.16, .06, .28), "taillight") for s in (-1, 1)]; mirrors(m, w * .95, l * .82, a + .1)
def wedge(m):
    """A pickup truck drawn with a ruler: three straight lines from the side, and the paint left off"""
    D = N + "17181b"; line = lambda pts: lambda y: next(a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if y <= b[0] + 1e-6)
    top, belt, wide = line([(-2.74, 1.32), (.05, 1.84), (2.7, .98)]), line([(-2.74, 1.14), (2.7, .92)]), line([(-2.74, .86), (.05, .64), (2.7, .9)])
    uv = lambda y, z: ((y + 2.75) / 5.5, 1 - (1.84 - z) / 1.4 * 64 / 96); sheet = lambda y0, y1: (.04 + (y0 + 2.75) / 12, .02, .04 + (y1 + 2.75) / 12, .3)
    ys = (-2.74, -1.05, .05, 1.5, 2.7); rim = lambda s, y, k=0.0: (s * (wide(y) + k), y, top(y)); edge = lambda s, y, k=0.0: (s * (.98 + k), y, belt(y))
    for s in (-1, 1):
        for a, b in zip(ys, ys[1:]):
            m.face([(s * .95, a, .5), (s * .95, b, .5), edge(s, b), edge(s, a)][::s], [uv(a, .5), uv(b, .5), uv(b, belt(b)), uv(a, belt(a))][::s], "steel")
            m.face([edge(s, a), edge(s, b), rim(s, b), rim(s, a)][::s], [uv(a, belt(a)), uv(b, belt(b)), uv(b, top(b)), uv(a, top(a))][::s], "steel")
        at = lambda y, k: tuple(p + (q - p) * k + d for p, q, d in zip(edge(s, y), rim(s, y), (s * .012, 0, .004)))
        for a, b, u in ((-1.0, .05, .34), (.05, 1.5, .5)): m.face([at(a, .14), at(b, .14), at(b, .86), at(a, .86)][::s], [(u, .1), (u + .15, .1), (u + .15, .9), (u, .9)][::s], "carglass")
        for y in (-1.72, 1.78): m.face([(s * .995, y + a, z) for a, z in ((-.66, .4), (.66, .4), (.46, .98), (-.46, .98))][::s], [(0, 0)] * 4, D)
        m.box((s * .97, .03, .46), (.06, 2.3, .16), D)
    for a, b, mat in ((-2.74, -1.05, N + "2c2e33"), (-1.05, .05, N + "121317"), (.05, 1.5, "carglass"), (1.5, 2.7, "steel")):
        m.quad(*((rim(-1, a), rim(1, a), rim(1, b), rim(-1, b)) if mat != "carglass" else (rim(1, b), rim(-1, b), rim(-1, a), rim(1, a))), mat, (.01, .06, .323, .94) if mat == "carglass" else sheet(a, b))
    m.face([(-.95, -2.74, .5), (.95, -2.74, .5), edge(1, -2.74), rim(1, -2.74), rim(-1, -2.74), edge(-1, -2.74)][::1], [(.02, .02), (.48, .02), (.48, .26), (.45, .3), (.05, .3), (.02, .26)], "steel")
    m.face([(.95, 2.7, .5), (-.95, 2.7, .5), edge(-1, 2.7), rim(-1, 2.7), rim(1, 2.7), edge(1, 2.7)], [(.52, .02), (.96, .02), (.96, .26), (.93, .3), (.55, .3), (.52, .26)], "steel")
    m.box((0, 2.72, .89), (1.7, .04, .05), "headlight#f0f8ff"); m.box((0, -2.76, 1.2), (1.6, .04, .05), "headlight#ff3020"); [m.box((0, y, .52), (1.92, .14, .24), D) for y in (-2.74, 2.7)]
    [m.box((s * .72, 2.74, .66), (.2, .06, .07), "carlight") for s in (-1, 1)]; m.box((0, -2.77, .84), (.44, .03, .14), N + "e8e4d8"); mirrors(m, .98, 1.16, 1.12)
def mirrors(m, x, y, z): [m.box((s * (x + .09), y, z), (.16, .08, .12), RUBBER) for s in (-1, 1)]

# ---------------------------------------------------------------- Montreal
def montreal():
    reset(); S = N + "c4beb2"
    m = Mesh(); block(m, 0, 32, 34, 54, -3, 24, "gothic#b8b0a4", None, 8, 12); gable(m, 0, 32, 34, 54, 24, 13, "snow", S); m.quad((-9, -5, 0), (9, -5, 0), (9, -5, 34), (-9, -5, 34), "basilica"); block(m, 0, 0, 18, 9.8, -3, 34, S, "roof")
    for s in (-1, 1):
        block(m, s * 15, 0, 12, 12, -3, 58, S, "snow"); m.quad((s * 15 - 6, -6.06, 0), (s * 15 + 6, -6.06, 0), (s * 15 + 6, -6.06, 24), (s * 15 - 6, -6.06, 24), "basilica"); block(m, s * 15, 0, 12.2, 12.2, 26, 54, "gothic#c4bcb0", None, 12, 14)
        [m.box((s * 15 + a * 5.4, b * 5.4, 60), (2, 2, 6), "gothic#c4bcb0", taper=(.3, .3)) for a in (-1, 1) for b in (-1, 1)]
    m.build("Basilica")
    m = Mesh(); m.loft([(-4, 84, 64), (8, 96, 74), (24, 92, 70), (32, 62, 46), (35, 24, 18)], N + "e4e0d8", 24, (0, 0, 24, 6)); m.loft([(9, 97, 75), (13, 97, 75)], AMBER, 24, caps=(False, False))      # stadium with the tower that leans on purpose
    for i in range(24): a = tau * i / 24; m.path([(98 * cos(a), 76 * sin(a), 0), (93 * cos(a), 71 * sin(a), 25), (62 * cos(a), 46 * sin(a), 33)], 1.3, N + "c8c4bc", 4)
    L = [(-4, 30, 22, 0, 112), (40, 20, 15, 0, 96), (90, 13, 10, 0, 66), (135, 10, 8, 0, 34), (168, 10, 7, 0, 8), (174, 6, 5, 0, 4)]; m.loft(L, N + "eceae4", 8, (0, 0, 6, 20)); m.loft([(160, 10.4, 7.5, 0, 14), (166, 10.4, 7.5, 0, 9.4)], AMBER, 8, caps=(False, False))
    for i in range(9): m.tube((-8 + i * 2, 6, 166), (-44 + i * 11, -10 + 8 * abs(i - 4), 34), .35, N + "e8e8e8", n=3)
    m.build("Olympic")
    m = Mesh(); sphere(m, 38, 22, "geodesic#d0d8e4", 20, 11, 20, lo=-.62); sphere(m, 37.6, 22, "geodesic#8a94a8", 20, 11, 20, lo=-.62, inside=True); block(m, 0, 0, 30, 22, -4, 16, "f_office", "snow"); block(m, 8, 4, 18, 26, 16, 28, "f_glass", "roof"); m.build("Biosphere")
    q = random.Random(67); m = Mesh()                                            # concrete boxes stacked by an optimist
    for cx in (-72, -18, 40, 88):
        for lv in range(9):
            for k in range(max(1, 6 - lv // 2)): x, y = cx + q.choice((-1, 1)) * lv * 1.6 + k * 10 - 26 + lv * 3, q.uniform(-9, 9) + lv * 1.2; m.box((x, y, -1 + lv * 5.6 + k % 3 * .16), (11, q.choice((9, 14, 18)), 5.4), "f_council#d8d0c4", (0, 0, 1, .5), mats={"+z": "snow", "-z": S})
    m.build("Habitat")
    m = Mesh(); block(m, 0, 0, 70, 24, -6, 34, "ashlar#c0b8b0", "snow"); [m.tube((-28 + i * 14, -14, -6), (-28 + i * 14, -14, 40), 6.6, "ashlar#d0c8c0", n=10, caps=True) for i in range(5)]
    [m.tube((x, y, 34), (x, y, 66), .5, "metal", n=4) for x in range(-30, 31, 12) for y in (-3, 3)]; [m.tube((-30, 0, z), (30, 0, z), .4, "metal", n=4) for z in (44, 66)]; sign(m, 0, -3.6, 43, 60, 24, "farine"); m.build("Farine")
    m = Mesh(); ferris(m, 26, 32, 20, N + "e8ecf4", N + "e8ecf4", "headlight#a8c8ff", 2.6); m.build("GrandeRoue")
    m = Mesh(); G = "lattice#5a8a7a"; H = lambda x: 44 + 34 * max(0, 1 - abs(abs(x) - 110) / 62) ** 1.4                                                                       # cantilever bridge along X
    for y in (-9, 9): truss(m, -300, 300, y, lambda x: 40 - 14 * max(0, 1 - abs(abs(x) - 110) / 46), lambda x: H(x) + 8, G)
    m.box((0, 0, 40), (600, 17.6, 1.6), N + "4a5a58"); [m.box((x, 0, 12), (16, 24, 44), "ashlar", (0, 0, 3, 8), taper=(.8, .9)) for x in (-260, -110, 110, 260)]
    [m.box((x, y, H(110) + 9), (2.4, 2.4, 10), RED if y > 0 else N + "5a8a7a") for x in (-110, 110) for y in (-9, 9)]; [m.box((x, y, 43), (.8, .8, .8), AMBER) for x in range(-290, 300, 20) for y in (-9.6, 9.6)]; m.build("JCBridge")
    m = Mesh(); W = ["lattice#e8ecf4"]; girders(m, [(-4 + 6 * i, 1.7 - .07 * i) for i in range(7)], W)                    # the cross on the hill
    for s in (-1, 1): [m.quad((s * 1.2, y, 22), (s * 9, y, 22), (s * 9, y, 25.4), (s * 1.2, y, 25.4), W[0], (0, 0, 3, 1), double=True) for y in (-1.3, 1.3)]; m.box((s * 9, 0, 23.7), (.6, 2.8, 3.6), WHITE)
    for z in range(1, 33, 2): [m.box((s * 1.9, -1.5, z), (.5, .5, .5), WHITE) for s in (-1, 1)]
    for x in range(-9, 10, 2): [m.box((x, -1.7, z), (.5, .5, .5), WHITE) for z in (21.8, 25.6)]
    m.box((0, 0, 32.6), (3, 3, .6), WHITE); m.build("MountCross")
    m = Mesh(); block(m, 0, 0, 46, 18, -5, 9, "ashlar#c8b8a0", None, 6, 6); gable(m, 0, 0, 46, 18, 9, 7, "snow", "ashlar#c8b8a0", "x"); [m.quad((x - 2.4, -9.1, .4), (x + 2.4, -9.1, .4), (x + 2.4, -9.1, 7), (x - 2.4, -9.1, 7), "galleria") for x in range(-18, 19, 6)]; block(m, 0, -12, 60, 7, -6, .3, "ashlar", "snow"); m.build("Chalet")
    m = Mesh(); sphere(m, 8.5, 9, N + "f08a1e", 16, 9, 12); m.box((0, 0, 1.2), (18, 14, 2.6), N + "f0ece0"); m.loft([(7.6, 8.75, 8.75), (10.4, 8.75, 8.75)], "headlight#fff0c8", 16, caps=(False, False)); m.tube((0, 0, 17), (0, 0, 19), .5, N + "3a7a3a", n=5); m.build("Julep")
    m = Mesh(); [m.tube((s * 2.4, t * 2.4, 0), (s * 1.6, t * 1.6, 8), .22, "metal", n=4) for s in (-1, 1) for t in (-1, 1)]; m.loft([(8, 3, 3), (15, 3, 3), (18, 1.5, 1.5), (20, 1.4, 1.4), (20.6, 1.8, 1.8), (21.4, 1.8, 1.8)], N + "f0f0ea", 12); m.loft([(10.5, 3.05, 3.05), (12.5, 3.05, 3.05)], N + "c2271f", 12, caps=(False, False)); m.build("MilkBottle")
    m = Mesh(); block(m, 0, 0, 96, 16, -3, 14, "f_greystone", None, 8, 8); gable(m, 0, 0, 96, 16, 14, 5, "snow", S, "x"); block(m, 0, 0, 22, 20, -3, 18, "f_greystone", "snow", 8, 8); columns(m, [-8, -4, 0, 4, 8], -11, 0, 13, .7, "column#c8c4bc"); m.box((0, -11, 13.8), (20, 2, 1.8), S); dome(m, [(7, 18), (7, 26)], "gothic#d0c8bc", 14, 6); dome(m, [(7.8, 26), (7, 30), (4.6, 33.4), (1.2, 35.2), (1.1, 38), (.1, 39.5)], N + "b8c4d4", 14, 8); m.build("Bonsecours")
    m = Mesh()                                                                  # the outside staircase. Every one of them iced over
    for i in range(12): m.box((-2.6 + i * .42, -1.75, .22 + i * .35), (.46, 1.0, .07), "metal", mats={"+z": "snow"})
    for y in (-2.25, -1.25): m.tube((-2.9, y, .05), (2.3, y, 4.2), .05, N + "1c1a20", n=4); m.tube((-2.9, y, 1.0), (2.3, y, 5.15), .035, N + "1c1a20", n=4); [m.tube((-2.9 + i * .87, y, .1 + i * .69), (-2.9 + i * .87, y, 1.0 + i * .69), .025, N + "1c1a20", n=3) for i in range(7)]
    m.box((2.9, -1.1, 4.2), (1.7, 2.2, .1), N + "1c1a20", mats={"+z": "snow"}); m.path([(3.7, 0, 5.2), (3.7, -2.2, 5.2), (2.2, -2.2, 5.2)], .035, N + "1c1a20", 4); m.tube((3.6, -2.1, 0), (3.6, -2.1, 5.2), .05, N + "1c1a20", n=4); m.build("Stairs")
    m = Mesh(); m.box((0, 0, .03), (.44, .44, .06), N + "e8641c"); m.tube((0, 0, .06), (0, 0, .8), .17, N + "f0641c", .04, 8, caps=True); m.tube((0, 0, .34), (0, 0, .52), .125, N + "f4f4f0", .08, 8); m.build("Cone")
    m = Mesh(); m.tube((0, 0, -.4), (.1, 0, 3.2), .2, N + "4a4048", .14, 6); cards(m, "bare", 5.4, 5.6, 5.6, 3); m.build("BareTree")
    m = Mesh(); m.tube((0, 0, -1), (0, 0, 2), .22, "bark", n=5); cards(m, "fir", 5.6, 5.6, 9.6, 3); m.build("SnowFir")
    m = Mesh(); [sphere(m, r, z, "snow", 9, 5, 2) for r, z in ((.55, .45), (.4, 1.15), (.27, 1.68))]; m.tube((0, -.25, 1.68), (0, -.62, 1.64), .05, N + "f0801e", .01, 5); m.tube((0, 0, 1.88), (0, 0, 2.2), .2, N + "17171c", n=8, caps=True); m.tube((0, 0, 1.88), (0, 0, 1.91), .32, N + "17171c", n=8, caps=True); [m.tube((s * .35, 0, 1.2), (s * .95, -.1, 1.55), .03, "bark", n=3) for s in (-1, 1)]; [m.box((s * .09, -.25, 1.76), (.05, .04, .05), N + "17171c") for s in (-1, 1)]; m.build("Snowman")
    boulder("snowrock"); export("montreal")

# ---------------------------------------------------------------- Seattle
def seattle():
    reset(); W = N + "eceae2"
    m = Mesh()                                                                  # flying saucer on a tripod
    for i in range(3):
        a = tau * i / 3 + pi / 6; P = lambda r, z, o=0: (r * cos(a) - o * sin(a), r * sin(a) + o * cos(a), z)
        for o in (-1.7, 1.7): m.path([P(17, -4, o * 1.6), P(11.5, 24, o * 1.4), P(6.4, 62, o), P(4.4, 98, o * .8), P(5.4, 124, o), P(9, 148, o * 1.5)], 1.5, W, 6)
        for z, r in ((14, 13.6), (40, 9.2), (72, 5.8), (110, 4.8), (134, 6.8)): m.tube(P(r, z, -2), P(r, z, 2), .7, W, n=4)
    m.tube((0, 0, -4), (0, 0, 150), 2.3, "f_ribbon#c8ccd0", n=6, uv=(0, 0, 1, 16)); m.loft([(26, 5, 5), (28, 15, 15), (31, 15, 15), (32, 5, 5)], W, 18); m.loft([(28.4, 15.1, 15.1), (30.6, 15.1, 15.1)], AMBER, 18, caps=(False, False))
    m.loft([(145, 5, 5), (150, 15, 15), (152, 21, 21), (153, 21, 21)], W, 24, caps=(False, False)); m.loft([(153, 20, 20), (156.6, 19, 19)], AMBER, 24, caps=(False, False)); m.loft([(156.6, 21.5, 21.5), (158, 21, 21), (161, 12, 12), (164, 6.5, 6.5), (169, 3, 3), (171, 1, 1)], N + "e8a03a", 24, caps=(True, True)); m.tube((0, 0, 170), (0, 0, 188), .5, W, .15, 5); m.box((0, 0, 188), (1.4, 1.4, 1.4), RED); m.build("SpaceNeedle")
    m = Mesh(); block(m, 0, 4, 104, 18, -14, 5, "s_sea5", None, 13, 5); block(m, 0, 4, 104, 18, 5, 10, "f_seabrick", "roof", 8, 8); m.box((0, -7, 5.2), (106, 6, .3), N + "2a5a48", mats={"-z": AMBER}); [m.box((x, -5.3, 7.5), (24, .5, 3.4), "metal", mats={"-y": "pikeside"}) for x in (-34, 34)]
    [m.tube((x, 0, 9), (x, 0, 24), .3, "metal", n=4) for x in (-12, -4, 4, 12)]; m.box((0, 0, 14.4), (28, .8, 7.6), N + "17141c", mats={"-y": "pikemarket", "+y": "pikemarket"}); m.tube((0, -.7, 21.6), (0, .7, 21.6), 3.6, N + "c2271f", n=16, caps=True); [m.quad((-3.2 * s, s * -.8, 18.4), (3.2 * s, s * -.8, 18.4), (3.2 * s, s * -.8, 24.8), (-3.2 * s, s * -.8, 24.8), "clock") for s in (1, -1)]; m.build("PikeMarket")
    m = Mesh(); ferris(m, 25, 30, 18, N + "f0f4f8", N + "f0f4f8", "headlight#48c8ff", 2.6); m.build("GreatWheel")
    m = Mesh(); block(m, 0, 0, 34, 34, -8, 54, "f_office#f0ece4", "roof", 10, 12); block(m, 0, 0, 19, 19, 54, 100, "f_office#f0ece4", None, 10, 12); m.box((0, 0, 100.5), (21, 21, 1.4), W); pyramid(m, 0, 0, 19, 19, 101, 30, W, .12); pyramid(m, 0, 0, 2.6, 2.6, 129, 6, N + "3a6ad8"); m.box((0, 0, 136), (1.4, 1.4, 1.4), "headlight#48a0ff"); m.build("SmithTower")
    m = Mesh(); block(m, 0, 0, 150, 96, -6, 20, "f_seabrick", None, 8, 8); m.quad((-75, -48, 19), (75, -48, 19), (75, 48, 19), (-75, 48, 19), "grass", (0, 0, 9, 6))          # ball ground with two leaning roofs
    for s in (-1, 1):
        m.quad(*[(x, s * y, z) for x, y, z in ((-75, 48, 20), (75, 48, 20), (75, 30, 42), (-75, 30, 42))][::-s], "f_metal", (0, 0, 18, 3), double=True); K = 10
        for i in range(K): a, b = (-80 + 160 * j / K for j in (i, i + 1)); f = lambda x: 40 + 34 * (1 - (x / 80) ** 2); m.tube((a, s * 34, f(a)), (b, s * 34, f(b)), 1.4, W, n=5); m.quad((a, s * 34, 39), (b, s * 34, 39), (b, s * 34, f(b)), (a, s * 34, f(a)), "lattice", double=True); m.quad(*[(a, s * 52, 34), (b, s * 52, 34), (b, s * 20, 44), (a, s * 20, 44)][::-s], N + "d8dce0"); m.quad(*[(a, s * 20, 43.8), (b, s * 20, 43.8), (b, s * 52, 33.8), (a, s * 52, 33.8)][::-s], WHITE if i % 3 == 1 else N + "8a8e94")
    m.box((0, -48.4, 12), (40, .6, 7), N + "17171c", mats={"-y": "ad_1"}); m.build("Ballpark")
    m = Mesh()
    for i in range(4): y = -16.5 + i * 11; m.box((0, y, 1.55), (3.1, 10.7, 2.9), "mono", mats={"+z": W, "-z": N + "2a2a30", "+y": N + "2a2a30", "-y": N + "2a2a30"})
    for s in (-1, 1): m.box((0, s * 22.6, 1.35), (2.9, 1.9, 2.4), W, taper=(.8, .5)); m.box((0, s * 22.9, 1.9), (2.5, 1.6, 1.0), "carglass", taper=(.9, .7)); m.box((0, s * 23.6, .7), (2, .2, .3), "headlight" if s > 0 else "taillight")
    m.build("Monorail")
    m = Mesh(); m.box((0, 0, 2.2), (17, 74, 5), "ferryside", (0, 0, 3, .5), taper=(1.04, 1.03)); m.box((0, 0, 8.4), (16, 66, 7.4), "ferryside", (0, .1, 3, 1)); m.box((0, 0, 12.4), (17, 70, .5), W); [m.box((0, s * 26, 14.2), (9, 5, 3.4), "ferryside", (0, .4, .5, 1)) for s in (-1, 1)]; m.tube((0, 0, 12), (0, 0, 18.5), 2.4, N + "1c5a48", n=8, caps=True); m.build("Ferry")
    m = Mesh()
    for cx, cy, R in ((-19, 0, 14), (0, 3, 17), (19, 0, 13)): sphere(m, R, R * .62, "geodesic#e4ecf0", 14, 7, 12, cx, cy, -.65); sphere(m, R * .72, R * .5, "grass#a0ffa0", 10, 5, 5, cx, cy, -.4); sphere(m, R * .985, R * .62, "f_glass2#a0d8c0", 14, 7, 5, cx, cy, -.65, inside=True)
    m.build("Spheres")
    m = Mesh(); C = N + "8a8a84"                                                # something under the bridge has your car
    m.loft([(-1, 5.4, 3.2, 0, 1), (2.6, 4.4, 2.8, 0, .8), (4.2, 1.6, 1.4, 0, 0)], C, 8); m.loft([(3.4, 1.4, 1.3, 0, -.6), (5.2, 2.0, 1.9, 0, -.8), (6.8, 1.7, 1.6, 0, -.6), (7.4, .7, .7, 0, -.4)], C, 8); m.box((0, -2.7, 5.3), (.7, 1.3, 1.1), C, taper=(.7, .7)); m.box((.75, -2.55, 6.0), (.55, .2, .5), "headlight"); m.box((-.75, -2.55, 6.0), (.55, .2, .4), N + "3a3a38")
    for s in (-1, 1): m.path([(s * 4, 0, 2.6), (s * 5.2, -3.2, 2.2), (s * 4.2, -5.4, .6)], 1.0, C, 6); [m.box((s * 4.2 + k * .5 - .5, -6.3, .35), (.4, 1.2, .5), C) for k in range(3)]
    for k in range(7): m.tube((-1.4 + k * .46, -.4, 7.2), (-2.6 + k * .85, .2, 4.0), .3, N + "74746e", .1, 4)
    m.box((4.6, -6, 1.0), (2.0, 3.8, .9), N + "c2271f"); m.box((4.6, -5.8, 1.7), (1.7, 1.9, .6), "carglass", taper=(.8, .8)); m.build("Troll")
    m = Mesh(); [block(m, x, y, 24, 24, -8, h, "f_glass2#6a6a80", "roof", 14, 14) for x, y, h in ((-9, 0, 150), (6, 8, 178), (9, -9, 128))]; m.box((6, 8, 184), (.6, .6, 12), "metal"); m.box((6, 8, 190), (1.4, 1.4, 1.4), RED); m.build("DarkTower")
    m = Mesh(); O = N + "e8641c"; [m.box((x, y, 14), (1.6, 1.6, 34), O) for x in (-8, 8) for y in (-9, 9)]; [m.box((0, y, z), (17, 1.4, 1.6), O) for y in (-9, 9) for z in (10, 30)]; [m.box((x, 0, 30), (1.4, 19, 1.6), O) for x in (-8, 8)]; m.box((0, -14, 33), (5, 66, 2), O); [m.box((x, 2, 42), (1, 1, 18), O, taper=(1, 1)) for x in (-3, 3)]; [m.tube((x, 2, 50), (x * .6, y, 34), .25, O, n=3) for x in (-3, 3) for y in (-44, 17)]; m.box((0, -46, 34.6), (1, 1, 1), RED); m.build("PortCrane")
    q = random.Random(3); m = Mesh(); [m.box((q.uniform(-1, 1) + 13 * i - 26, 0, 1.3 + 2.6 * j), (12, 2.5, 2.55), "f_metal#" + q.choice(("e07050", "5a90c8", "c8b060", "70a080", "d8d8d8")), (0, 0, 3, .5)) for i in range(5) for j in range(q.choice((1, 2, 3)))]; m.build("Containers")
    m = Mesh(); m.tube((0, 0, -1), (0, 0, 2.4), .26, "bark", n=5); cards(m, "fir_wet", 7.4, 6.4, 13, 3); m.build("Fir")
    export("seattle")

# ---------------------------------------------------------------- Tokyo
def tokyo():
    reset(); O, WH = "lattice#ff5a2a", "lattice#ffffff"; V = N + "c2301e"
    m = Mesh(); girders(m, [(-2, 25), (12, 20), (26, 15.5), (42, 11.4), (60, 8.2)], [O], urep=2); girders(m, [(66, 6.4), (82, 5), (100, 3.9), (118, 3)], [WH, O]); girders(m, [(124, 2.2), (140, 1.5), (156, .9), (172, .4)], [O, WH])
    for i in range(4): a = tau * (i + .5) / 4; m.path([(r * 1.414 * cos(a), r * 1.414 * sin(a), z) for z, r in ((-2, 25), (12, 20), (26, 15.5), (42, 11.4), (60, 8.2), (82, 5), (118, 3))], .8, "headlight#ff7a2a", 4)
    m.box((0, 0, 63), (19, 19, 7), N + "f0f0f0"); m.box((0, 0, 63), (19.3, 19.3, 3.4), AMBER); m.box((0, 0, 121), (8.6, 8.6, 5), N + "f0f0f0"); m.box((0, 0, 121), (8.8, 8.8, 2), AMBER); m.box((0, 0, 173), (1.2, 1.2, 1.6), RED); block(m, 0, 0, 30, 30, 0, 9, "f_panel", "roof", 8, 8); m.build("TokyoTower")
    m = Mesh(); B = "lattice#9ab8e8"; girders(m, [(-4, 24), (40, 17), (90, 13), (140, 10.4), (176, 9)], [B], n=6, urep=2); m.tube((0, 0, 0), (0, 0, 176), 6, N + "7a94c0", n=8); [m.loft([(z, r * .7, r * .7), (z + 7, r, r), (z + 11, r, r), (z + 13, r * .6, r * .6)], N + "c8d8f0", 14) for z, r in ((176, 16), (212, 11.5))]; [m.loft([(z + 7.4, r + .15, r + .15), (z + 10.4, r + .15, r + .15)], "headlight#a8c8ff", 14, caps=(False, False)) for z, r in ((176, 16), (212, 11.5))]; girders(m, [(188, 6), (212, 5)], [B]); girders(m, [(224, 3), (250, 2), (282, .8)], [B]); m.build("Skytree")
    def eaves(m, cx, cy, w, d, z, h, lift=1.1, mat="kawara"):                    # tiled roof with turned-up corners
        a = [(-w / 2, -d / 2), (0, -d / 2 + .3), (w / 2, -d / 2), (w / 2 - .3, 0), (w / 2, d / 2), (0, d / 2 - .3), (-w / 2, d / 2), (-w / 2 + .3, 0)]; low = [(cx + x, cy + y, z + (lift if i % 2 == 0 else 0)) for i, (x, y) in enumerate(a)]; t = [(cx + x * .42, cy + y * .3, z + h) for x, y in a]
        for i in range(8): j = (i + 1) % 8; m.quad(low[i], low[j], t[j], t[i], mat, (0, 0, w / 10, h / 4)); m.quad(low[j], low[i], (t[i][0], t[i][1], z + .4), (t[j][0], t[j][1], z + .4), N + "8a2a1c")
        m.face(t, [(.5, .5)] * 8, mat)
    m = Mesh()                                                                  # thunder gate
    for s in (-1, 1): block(m, s * 7.6, 0, 5, 6, -.5, 9, V, None); m.quad((s * 7.6 - 1.7, -3.05, .6), (s * 7.6 + 1.7, -3.05, .6), (s * 7.6 + 1.7, -3.05, 6.6), (s * 7.6 - 1.7, -3.05, 6.6), "templewall")
    m.box((0, 0, 9.4), (21, 7, 1.6), V); m.box((0, 0, 10.6), (22, 7.6, .8), N + "e8c86a"); eaves(m, 0, 0, 27, 13, 11, 6.5, 1.6); m.box((0, 0, 17.8), (13, 1, 1.2), N + "2a343c"); m.loft([(2.2, 1.5, 1.5), (2.9, 2.2, 2.2), (6.6, 2.2, 2.2), (7.3, 1.5, 1.5)], "chochin", 12, (0, 0, 3, 1)); m.tube((0, 0, 7.2), (0, 0, 9), .2, N + "1a1418", n=5); m.build("ThunderGate")
    m = Mesh()
    for i in range(5): w = 13 - i * 1.5; z = 1 + i * 7.4; block(m, 0, 0, w, w, z, z + 5.4, "templewall", None, 8, 5.4); eaves(m, 0, 0, w + 8, w + 8, z + 5, 3.4, 1.2); m.box((0, 0, z + 4.9), (w + 1.4, w + 1.4, .5), N + "e8c86a")
    m.box((0, 0, 0), (20, 20, 2.4), "ashlar"); m.tube((0, 0, 40), (0, 0, 52), .25, "gold", n=5); [m.tube((0, 0, 42 + k * 1.2), (0, 0, 42.3 + k * 1.2), .9, "gold", n=8, caps=True) for k in range(7)]; m.build("Pagoda")
    m = Mesh(); [m.tube((s * 10.6, 0, -.5), (s * 9.8, 0, 13.6), .85, V, .72, 10) for s in (-1, 1)]; [m.tube((s * 10.6, 0, -.5), (s * 10.55, 0, 1.2), 1.05, N + "17171c", n=10, caps=True) for s in (-1, 1)]; m.box((0, 0, 10.6), (24, .9, 1.2), V); K = 6        # the great torii, over the avenue
    for i in range(K): a, b = (-14.5 + 29 * j / K for j in (i, i + 1)); f = lambda x: 13.6 + 1.3 * (x / 14.5) ** 2; m.quad((a, -.9, f(a)), (b, -.9, f(b)), (b, -.9, f(b) + 1.3), (a, -.9, f(a) + 1.3), V); m.quad((b, .9, f(b)), (a, .9, f(a)), (a, .9, f(a) + 1.3), (b, .9, f(b) + 1.3), V); m.quad((a, -1.2, f(a) + 1.3), (b, -1.2, f(b) + 1.3), (b, 1.2, f(b) + 1.3), (a, 1.2, f(a) + 1.3), "kawara"); m.quad((a, .9, f(a)), (b, .9, f(b)), (b, -.9, f(b)), (a, -.9, f(a)), V)
    m.box((0, 0, 12.1), (1.6, 1.0, 2.0), "gold"); m.build("GreatTorii")
    m = Mesh(); block(m, 0, 0, 30, 30, -.5, 44, "f_panel", "roof", 12, 12); block(m, 0, 0, 30.4, 30.4, 0, 5, "s_tyo3", None, 8, 5)                                          # the corner with the screens
    for i in range(4): R = Matrix.Rotation(i * pi / 2, 3, "Z"); m.quad(*[R @ Vector(p) for p in ((-11, -15.4, 9), (11, -15.4, 9), (11, -15.4, 40), (-11, -15.4, 40))], "screen_%d" % (i % 3)); [m.box(R @ Vector((s * 13.2, -15.6, 24)), (1.2, 1.2, 30), ("headlight#ff5ac8", "headlight#38e8ff")[(i + (s > 0)) % 2]) for s in (-1, 1)]
    m.box((0, 0, 48), (22, 1, 8), N + "17121c", mats={"-y": "sign_41", "+y": "sign_41"}); m.build("ScreenBlock")
    m = Mesh(); m.tube((0, 0, 0), (0, 0, 40), 9, "f_metal#d0d4dc", n=16, uv=(0, 0, 8, 10)); m.tube((0, 0, 40), (0, 0, 46), 9.4, "headlight#ff3a7a", n=16, caps=True); block(m, 0, 12, 30, 20, -.5, 32, "f_panel", "roof", 8, 8); m.tube((0, 0, 0), (0, 0, 5), 9.3, "s_tyo2", n=16, uv=(0, 0, 1, 7))
    for k in range(4): m.tube((0, 0, 9 + k * 7), (0, 0, 9.6 + k * 7), 9.2, "headlight#38e8ff", n=16)
    m.build("Cylinder")
    m = Mesh(); G = N + "4a6a52"                                                # it just wants to see the parade
    block(m, 0, 6, 34, 26, -.5, 30, "f_tokyo1", "roof"); a = len(m.v); m.loft([(26, 7, 7, 0, 4), (34, 5.6, 5.6, 0, 2), (39, 5, 5.4, 0, 0)], G, 8); m.box((0, -2, 41.5), (8.4, 11, 6), G, taper=(.8, .8)); m.box((0, -9.6, 40), (6, 7, 3.2), G, taper=(.8, .9)); m.box((0, -9, 37.2), (5.4, 7.4, 1.2), G); m.box((0, -8.4, 38.1), (5, 7, .9), "headlight#48b0ff")
    for s in (-1, 1): m.box((s * 3.2, -6.2, 43), (1.4, 1, 1.1), "headlight#ffb020"); m.path([(s * 6, 0, 32), (s * 9, -5, 31)], 1.6, G, 6); [m.box((s * 9 + k - 1, -7.4, 30.2), (.6, 2.4, .8), N + "e8e0c8") for k in range(3)]; [m.box((s * k * 2.2, -13, 38.6), (.5, .5, .9), N + "f4f0e0") for k in (0, 1)]
    for k in range(5): m.box((0, 2 + k * 1.6, 45 - k * 3), (.7, 3, 4), N + "7a9a8a", taper=(.3, .3))
    shift(m, a, 0, 0, 1, 1.55, 29); m.build("Kaiju")
    m = Mesh()
    for i in range(5): m.box((0, -40 + i * 20, 1.9), (2.9, 19.4, 3.0), "traingreen", (0, 0, 2, 1), mats={"+z": N + "8a9098", "-z": N + "202020", "+y": N + "2a2a30", "-y": N + "2a2a30"})
    [m.box((0, s * 49.8, 2.3), (2.6, .2, 1.4), "carglass") for s in (-1, 1)]; [m.box((x, 49.9, 1.0), (.5, .2, .3), "headlight") for x in (-1, 1)]; [m.box((x, -49.9, 1.0), (.5, .2, .3), "taillight") for x in (-1, 1)]; m.build("Train")
    m = Mesh(); R = N + "e8ecf4"; f = lambda x: 26 + 62 * min(1, abs(abs(x) - 0) / 115) ** 2 if abs(x) <= 115 else max(24, 88 - 62 * ((abs(x) - 115) / 110) ** .8)                # suspension bridge along X, lit in every colour
    for s in (-1, 1): [m.box((s * 115, y, 42), (5, 3, 96), R, (0, 0, 1, 8)) for y in (-8, 8)]; [m.box((s * 115, 0, z), (4, 15, 4), R) for z in (20, 58, 86)]; m.box((s * 115, 0, 89), (2, 2, 2), RED)
    truss(m, -300, 300, -9, lambda x: 14, lambda x: 23, "lattice#d8dce8", 14); truss(m, -300, 300, 9, lambda x: 14, lambda x: 23, "lattice#d8dce8", 14); m.box((0, 0, 23.4), (600, 19, 1), R)
    for i in range(48): a, b = -225 + i * 9.375, -225 + (i + 1) * 9.375; c = "headlight#" + ["ff5a5a", "ffb03a", "ffe83a", "5aff8a", "48b0ff", "c86aff"][i % 6]; [m.tube((a, y, f(a)), (b, y, f(b)), .55, R, n=4) for y in (-9, 9)]; m.box((a, -9.3, f(a)), (1.4, 1.4, 1.4), c); m.box((a, -9.6, 21), (5, .4, 1), c)
    m.build("RainbowBridge")
    q = random.Random(72); m = Mesh(); block(m, 0, 0, 14, 14, -.5, 52, N + "9a948c", "roof")                                                                                # a block of flats, by the washing machine
    for k in range(12):
        for x, y, r in ((-5, -8.6, 0), (0, -8.6, 0), (5, -8.6, 0), (8.6, -4, 1), (8.6, 2, 1), (-8.6, -4, 3), (-8.6, 2, 3), (-3, 8.6, 2), (3, 8.6, 2)):
            if q.random() < .1: continue
            z = 5.6 + k * 4; m.box((x, y, z), (4.4, 4.2, 3.6) if r % 2 == 0 else (4.2, 4.4, 3.6), N + "d8d2c8"); M = Matrix.Rotation(r * pi / 2, 3, "Z"); w = "headlight#ffd9a0" if q.random() < .5 else N + "24303c"; c = Vector((x, y, z)); m.face([c + M @ Vector((1.1 * cos(tau * i / 8), -2.12, 1.1 * sin(tau * i / 8))) for i in range(8)], [(.5, .5)] * 8, w)
    m.build("Capsules")
    for i, (z, h, w) in enumerate(((5, 9, 1.5), (6, 12, 1.7), (4.8, 6.5, 1.3), (7, 15, 1.8))):                                                                             # signs taller than the bars they advertise
        m = Mesh(); t = "vneon_%d" % i; m.box((0, -.35 - w / 2, z + h / 2), (.35, w, h), N + "17121c", mats={"+x": t, "-x": t}); [m.box((0, -.2, z + h * f), (.12, .5, .12), "metal") for f in (.15, .85)]; m.build("Blade%d" % i)
    m = Mesh(); m.box((0, 0, .95), (1.1, .75, 1.9), N + "e8ecf0", mats={"-y": "vending"}); m.build("Vending")
    m = Mesh(); m.tube((0, 0, 0), (0, 0, 3.4), .05, N + "2a1c18", n=5); m.tube((-.6, 0, 3.3), (.6, 0, 3.3), .04, N + "2a1c18", n=4); a = len(m.v); m.loft([(2.35, .14, .14), (2.5, .26, .26), (2.95, .26, .26), (3.1, .14, .14)], "chochin", 8, (0, 0, 2, 1)); shift(m, a, -.5); m.build("Lantern")
    m = Mesh(); m.tube((0, 0, -.3), (.15, 0, 2.2), .2, "bark", .15, 6); m.tube((.15, 0, 2.1), (1.2, .3, 3.5), .11, "bark", .06, 5); m.tube((.15, 0, 2.1), (-1.0, -.3, 3.6), .11, "bark", .06, 5); cards(m, "sakura", 4.2, 5.4, 3.6, 3); m.quad((-2.6, -2.6, 4.0), (2.6, -2.6, 4.0), (2.6, 2.6, 4.3), (-2.6, 2.6, 4.3), "sakura", double=True); m.build("Sakura")
    m = Mesh(); Z = "metal#8a7040"; m.box((0, 0, .7), (1.6, 1.6, 1.4), "ashlar"); m.box((0, .1, 1.75), (.5, .8, .75), Z, taper=(.8, .55)); m.box((0, -.28, 1.65), (.36, .2, .6), Z); m.box((0, -.3, 2.3), (.4, .5, .42), Z); m.box((0, -.62, 2.22), (.2, .3, .2), Z); [m.box((s * .14, -.2, 2.6), (.1, .1, .22), Z, taper=(.3, .3)) for s in (-1, 1)]; m.build("GoodDog")
    export("tokyo")

# ---------------------------------------------------------------- Barcelona
def barcelona():
    reset(); S = N + "c0a078"
    m = Mesh(); block(m, 0, 20, 44, 70, -2, 34, "sagrada", None, 8, 8); gable(m, 0, 20, 44, 70, 34, 13, "sagrada#d8c8b0", "sagrada"); m.quad((-18, -17.1, 0), (18, -17.1, 0), (18, -17.1, 34), (-18, -17.1, 34), "nativity"); block(m, 0, -15, 36, 4, -2, 34, S, "roof")
    def needle(x, y, r, h, top, mat="sagrada", tip="e8b83a"):
        a = len(m.v); m.loft([(-1, r, r), (h * .4, r * .95, r * .95), (h * .7, r * .74, r * .74), (h * .9, r * .38, r * .38), (h, r * .2, r * .2)], mat, 9, (0, 0, 4, h / 9)); shift(m, a, x, y)
        m.tube((x, y, h - .5), (x, y, h + top * .5), r * .24, N + tip, r * .12, 5); sphere(m, r * .3, h + top * .6, N + top_c(tip), 6, 4, 2, x, y); m.box((x, y, h + top * .6 + r * .5), (r * .5, r * .12, r * .5), "gold")
    top_c = lambda t: "e8e0c8" if t != "c2471f" else "f0c84a"
    for x, h in ((-15, 78), (-6, 92), (6, 92), (15, 78)): needle(x, -14, 4.2, h, 7, tip="c2471f")
    for x, h in ((-15, 74), (-6, 86), (6, 86), (15, 74)): needle(x, 54, 4.0, h, 7)
    needle(0, 20, 8.5, 146, 14); [needle(sx * 11, 20 + sy * 12, 5, 112, 8, tip="3a7a9a") for sx in (-1, 1) for sy in (-1, 1)]; needle(0, 40, 6, 122, 9)
    for x, y, h, a in ((-30, 30, 128, .5), (31, -2, 112, 2.4)):                  # finished in 2099. Mostly
        girders(m, [(0 + k * 16, .9) for k in range(int(h / 16) + 1)], ["lattice#f0c030"], x, y); c, s = cos(a), sin(a); m.tube((x - 12 * c, y - 12 * s, h), (x + 40 * c, y + 40 * s, h), .7, N + "f0c030", n=4); m.tube((x, y, h), (x, y, h + 8), .5, N + "f0c030", n=4); m.tube((x, y, h + 8), (x + 34 * c, y + 34 * s, h), .15, N + "303030", n=3); m.box((x, y, h + 9), (1, 1, 1), RED)
    m.build("Sagrada")
    m = Mesh(); block(m, 0, 8.5, 16, 16, -.2, 27, "f_eixample", "roof", 8, 8); m.quad((-8, .3, 0), (8, .3, 0), (8, .3, 27), (-8, .3, 27), "batllo"); K = 8
    for i in range(K):                                                          # the dragon's back
        a, b = -8 + 16 * i / K, -8 + 16 * (i + 1) / K; f = lambda x: 27 + 5.4 * max(0, cos((x + 1.5) / 8 * 1.45)) ** .7; m.quad((a, .3, 26.9), (b, .3, 26.9), (b, 2.2, f(b)), (a, 2.2, f(a)), "tileroof#5ac0b8", (i / 3, 0, (i + 1) / 3, .8)); m.quad((b, 9, 26.9), (a, 9, 26.9), (a, 2.2, f(a)), (b, 2.2, f(b)), "tileroof#c87a9a", (i / 3, 0, (i + 1) / 3, .8)); sphere(m, .75, f((a + b) / 2) + .2, N + ("3a9a8a", "e8a03a", "c8583a")[i % 3], 6, 4, 2, (a + b) / 2, 2.2)
    m.tube((-5.4, 2.4, 27), (-5.4, 2.4, 35), 1.3, N + "f0e8d8", .8, 8, caps=True); m.box((-5.4, 2.4, 36), (1.8, .5, .5), "gold"); m.box((-5.4, 2.4, 36), (.5, .5, 2.4), "gold"); m.build("Batllo")
    m = Mesh()                                                                  # La Pedrera: nothing straight in it
    P = lambda i, z: (lambda a, r: (r * copys(cos(a)) * 17, 1 + r * copys(sin(a)) * 17, z))(tau * i / 28, 1 + .045 * sin(i * 1.9 + z * .5)); copys = lambda v: (abs(v) ** .55) * (1 if v > 0 else -1)
    for k in range(6):
        for i in range(28): z0, z1 = k * 4.4 - (.3 if k == 0 else 0), (k + 1) * 4.4; m.quad(P(i, z0), P(i + 1, z0), P(i + 1, z1), P(i, z1), "pedrera", (i * .5, 0, (i + 1) * .5, 1))
    m.face([P(i, 26.4) for i in range(28)], [(p, p) for p in range(28)], N + "e8dcc4")
    for i in range(7): a = tau * i / 7; x, y = 10 * cos(a), 1 + 10 * sin(a); at = len(m.v); m.loft([(26, 1.1, 1.1), (29, .7, .7), (30.4, 1.2, 1.2), (32, .3, .3)], N + "f0e8d4", 7); shift(m, at, x, y)
    m.build("Pedrera")
    m = Mesh(); [m.tube((0, 0, k * .8 - .2), (0, 0, k * .8 + .8), 9 - k * 1.5, "ashlar", n=12, caps=True) for k in range(4)]; block(m, 0, 0, 6, 6, 3, 11, "gothic#d8ccb8", "roof", 6, 8); m.tube((0, 0, 11), (0, 0, 46), 1.5, "metal#7a6a5a", 1.2, 10); m.box((0, 0, 47), (4, 4, 2), "gold#c8a060"); sphere(m, 1.6, 49.4, "gold#c8a060", 8, 5, 2); figure(m, 0, 0, 50.6, 7, "metal#5a5a50", (.05, -.6, .06)); [m.box((s * 6.5, -5.5, 1.6), (1.4, 3.2, 1.8), "metal#4a4a44") for s in (-1, 1)]; m.build("Columbus")
    m = Mesh(); arch_front(m, 19, 12.6, 12, 28, -4, "arctriomf", 8); m.box((0, 0, 28.8), (39.4, 9.4, 1.6), N + "e8d8b8"); m.box((0, 0, 26), (38.6, 8.6, 1.2), N + "d8c8a4")
    for x in (-16, 16):
        for y in (-2.4, 2.4): a = len(m.v); m.loft([(28, 1.7, 1.7), (33, 1.7, 1.7), (34, 2.2, 2.2), (36, 1.2, 1.2), (37, .2, .2)], N + "d08a5a", 8); shift(m, a, x, y)
    m.build("ArcTriomf")
    m = Mesh(); m.loft([(-2, 17, 17), (30, 18.5, 18.5), (70, 18, 18), (104, 15, 15), (126, 9.5, 9.5), (136, 4.5, 4.5), (140, 1, 1)], "glories", 20, (0, 0, 14, 16)); m.build("Glories")
    m = Mesh(); K = 10                                                          # the sail
    F = lambda i: (-34 + 62 * i / K, 88 * (1 - (i / K) ** 2.6) + 6); 
    for i in range(K):
        (x0, h0), (x1, h1) = F(i), F(i + 1)
        for y, s in ((-9, 1), (9, -1)): m.quad(*[(x0, y, -2), (x1, y, -2), (x1, y, h1), (x0, y, h0)][::s], "f_glass#c8d8e8", (0, 0, .5, h0 / 14) if s > 0 else (0, h0 / 14, .5, 0)); 
        m.quad((x0, -9, h0), (x1, -9, h1), (x1, 9, h1), (x0, 9, h0), "f_glass#e0e8f0")
    m.quad((-34, 9, -2), (-34, -9, -2), (-34, -9, 94), (-34, 9, 94), "f_glass", (0, 0, 1, 6)); m.box((-34, 0, 95), (1, 14, 1), "headlight#38e8ff"); block(m, -4, 0, 84, 40, -4, 5, N + "d8d4cc", "roof"); m.build("SailHotel")
    m = Mesh(); L = "lattice#ffb040"                                            # a goldfish, 50 metres long
    rings = [(-26, 1, 5, 0, 12), (-18, 1.4, 2.4, 0, 13), (-8, 5, 7, 0, 14), (4, 6.6, 9, 0, 15), (14, 5, 7, 0, 13), (22, 1.4, 2, 0, 10)]; m.loft(rings, L, 10, (0, 0, 10, 12), axis="x", caps=(False, False)); m.loft([(p, a * .93, b * .93, c, d) for p, a, b, c, d in rings], N + "b06a20", 10, (0, 0, 4, 4), axis="x"); [m.tube((x, 0, -1), (x, 0, 10), .4, "metal", n=5) for x in (-10, 0, 10)]; m.build("GoldFish")
    m = Mesh(); hill(m, ((-140, 20, 120, 260), (120, 0, 150, 280), (380, 40, 110, 240)), "meadow#c8b090", "cliff#d8b8a0", 5, 16)                                                 # Tibidabo: church, big wheel, aerial
    block(m, 120, 0, 26, 26, 140, 166, "gothic#e8d8c0", "roof", 8, 10); [m.tube((120 + a * 11, b * 11, 160), (120 + a * 11, b * 11, 182), 2.4, "gothic#e8d8c0", .4, 6) for a in (-1, 1) for b in (-1, 1)]; m.tube((120, 0, 166), (120, 0, 198), 5, "gothic#e8d8c0", 1, 8); figure(m, 120, 0, 198, 9, "gold", None); m.tube((-140, 20, 110), (-140, 20, 214), 1.6, N + "d8dce4", .5, 6); a = len(m.v); m.loft([(150, 9, 9), (172, 9, 9)], "f_ribbon", 3); shift(m, a, -140, 20); m.box((-140, 20, 214), (2, 2, 2), RED); m.build("Tibidabo")
    m = Mesh(); arch_front(m, 9, 6.6, 7, 16.4, -1.2, N + "3a4a5a"); m.box((0, 5.2, 7), (17.6, 12, 15), N + "2a2420", ); m.box((0, -1.6, 15), (14, .6, 3.6), N + "2a3a4a", mats={"-y": "boqueria"}); fanlight(m, 0, -1, 7, 6.6, "fan_glass"); m.quad((-6.7, -.9, 0), (6.7, -.9, 0), (6.7, -.9, 7), (-6.7, -.9, 7), "litstall"); m.build("Boqueria")
    for v, (f, shop) in enumerate((("f_eixample", "s_bcn1"), ("f_moderna", "s_bcn3"), ("f_eixample#f0c8b0", "s_bcn5"))):                                                      # corner building with the corner sliced off (toward -X +Y)
        m = Mesh(); a = [(-8, 0), (-8, -8), (8, -8), (8, 8), (0, 8)]
        for i in range(5):
            (x0, y0), (x1, y1) = a[i], a[(i + 1) % 5]; l = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5; m.quad((x0, y0, -5), (x1, y1, -5), (x1, y1, 0), (x0, y0, 0), "curb"); m.quad((x0, y0, 0), (x1, y1, 0), (x1, y1, 4.2), (x0, y0, 4.2), shop, (0, 0, l / 8, 1)); m.quad((x0, y0, 4.2), (x1, y1, 4.2), (x1, y1, 24.2), (x0, y0, 24.2), f, (0, 0, round(l / 8 * 3) / 3, 2.5))
        m.face([(*p, 24.2) for p in a], [(p[0] / 6, p[1] / 6) for p in a], "tileroof"); b = [(x * 1.05, y * 1.05) for x, y in a]; [m.quad((*b[i], 23.8), (*b[(i + 1) % 5], 23.8), (*b[(i + 1) % 5], 24.7), (*b[i], 24.7), N + "e8d8bc") for i in range(5)]
        if v == 1: dome(m, [(3.4, 24), (3.4, 28), (2.8, 30.5), (1, 32.4), (.1, 35)], "tileroof#5aa0a0", 8, 4, -2, 2)
        if v == 2: m.box((-2.6, 2.6, 26), (5, 5, 3.4), "f_moderna", (0, 0, .5, .5)); pyramid(m, -2.6, 2.6, 5.6, 5.6, 27.7, 4.4, "tileroof")
        m.build("Chamfer%d" % v)
    m = Mesh(); m.tube((0, 0, 0), (0, 0, 2.5), .035, N + "e8e4d8", n=4); C = ("e8502a", "f4ecd8"); [m.face([(1.5 * cos(tau * i / 8), 1.5 * sin(tau * i / 8), 2.1), (1.5 * cos(tau * (i + 1) / 8), 1.5 * sin(tau * (i + 1) / 8), 2.1), (0, 0, 2.6)], [(0, 0)] * 3, N + C[i % 2]) for i in range(8)]; [m.face([(1.5 * cos(tau * (i + 1) / 8), 1.5 * sin(tau * (i + 1) / 8), 2.08), (1.5 * cos(tau * i / 8), 1.5 * sin(tau * i / 8), 2.08), (0, 0, 2.55)], [(0, 0)] * 3, N + "b8a888") for i in range(8)]; m.box((.9, 0, .25), (.7, 1.9, .1), N + "3a8ac8"); m.build("Parasol")
    m = Mesh(); m.loft([(-4.6, .2, .3, 0, 1.0), (-2.5, 1.0, .7, 0, .8), (2, 1.3, .8, 0, .8), (4, 1.0, .8, 0, .9)], N + "f0ece0", 8, axis="y"); m.tube((0, -.6, 1), (0, -.6, 13), .08, "metal", n=4); [m.face([(x, -.4, 2.4), (x, 4.2, 2.4), (x, -.4, 12.6)][::k], [(0, 0)] * 3, N + "f8f4e8") for x, k in ((.02, 1), (0, -1))]; m.build("Sailboat")
    m = Mesh(); m.box((0, 0, 1.5), (5.4, 3.4, 3), "s_bcn2", (0, 0, .7, 1)); m.box((0, 0, 3.2), (6.4, 4.6, .25), "bark", (0, 0, 3, 3)); m.box((0, -1.8, 3.7), (4, .15, 1.0), N + "17171c", mats={"-y": "sign_47", "+y": "sign_47"}); m.build("Chiringuito")
    export("barcelona")

# ---------------------------------------------------------------- London
def london():
    reset(); G = "gothic#d8b87c"; S = N + "d0c8b8"
    m = Mesh(); block(m, 0, 0, 13, 13, -3, 54, G, None, 13, 15); m.box((0, 0, 54.6), (14.6, 14.6, 1.6), N + "e0c48a"); block(m, 0, 0, 14, 14, 55, 67, N + "d0b074", None); clocks(m, 0, 0, 7.06, 61.2, 5.2); m.box((0, 0, 67.6), (15.2, 15.2, 1.4), N + "e0c48a"); pyramid(m, 0, 0, 14, 14, 68, 9, "kawara#8a94a0", .62); block(m, 0, 0, 8.6, 8.6, 77, 81, "headlight#ffe8a0", None); pyramid(m, 0, 0, 9.6, 9.6, 81, 15, "kawara#8a94a0", .03); m.tube((0, 0, 95), (0, 0, 100), .16, "gold", n=4); [m.box((a * 6.8, b * 6.8, 71), (1.2, 1.2, 6), "gold", taper=(.2, .2)) for a in (-1, 1) for b in (-1, 1)]; m.build("BigBen")
    m = Mesh(); block(m, 0, 0, 130, 26, -5, 22, G, None, 10, 13); gable(m, 0, 0, 130, 26, 22, 7, "kawara#707880", G, "x"); block(m, 62, 0, 19, 19, -5, 78, G, "roof", 12, 15); [m.tube((62 + a * 9, b * 9, -4), (62 + a * 9, b * 9, 86), 1.6, G, .8, 6) for a in (-1, 1) for b in (-1, 1)]; m.tube((62, 0, 78), (62, 0, 96), .2, "metal", n=4); m.quad((62, 0, 90), (69, .4, 90), (69, .4, 95), (62, 0, 95), N + "c2271f", double=True); block(m, -4, 0, 13, 13, 22, 44, G, None, 9, 11); pyramid(m, -4, 0, 13, 13, 44, 26, G, .04)
    for x in range(-64, 52, 8): [m.box((x, y, 24.5), (1.4, 1.4, 8), G, (0, 0, .2, .5), taper=(.15, .15)) for y in (-13, 13)]
    m.build("Parliament")
    m = Mesh(); ferris(m, 58, 66, 32, N + "f0f2f6", N + "e0e8f0", "headlight#ff5a8a", 4.4, .8, 4.6); m.build("LondonEye")
    m = Mesh(); block(m, 0, 24, 40, 88, -3, 26, "colonnade", None, 9, 13); gable(m, 0, 24, 40, 88, 26, 6, "kawara#8a929a", S); block(m, 0, 24, 80, 26, -3, 26, "colonnade", "roof", 9, 13); columns(m, [-13, -9, -5, 5, 9, 13], -22, 0, 13, 1.0, "column#d8d0c0"); columns(m, [-9, -5, 5, 9], -21.6, 14, 25, .85, "column#d8d0c0"); [m.box((0, -21.4, z), (30, 3, 1.4), S) for z in (13.6, 25.6)]; m.face([(-15, -22.8, 26.3), (15, -22.8, 26.3), (0, -22.8, 33)], [(0, 0), (3, 0), (1.5, 1)], S); gable(m, 0, -20, 30, 5.6, 26.3, 6.7, S, None)
    for s in (-1, 1): block(m, s * 18.5, -17, 10, 10, -3, 34, "colonnade", None, 8, 13); dome(m, [(4.6, 34), (4.6, 41), (5, 41.5), (3.4, 45), (1.4, 48), (.2, 53)], S, 8, 4, s * 18.5, -17); clocks(m, s * 18.5, -17, 5.05, 30, 2)
    dome(m, [(18, 24), (18, 32)], "colonnade", 20, 12, 0, 24); dome(m, [(16, 32), (16, 44)], "colonnade", 20, 12, 0, 24); dome(m, [(17, 44), (17, 45.4), (15, 45.4)], S, 20, 6, 0, 24); dome(m, [(15, 45), (14.4, 52), (12, 59), (8, 64.5), (3.2, 67.5)], "kawara#a8b4bc", 20, 10, 0, 24); dome(m, [(3, 67), (3, 74), (3.4, 74.4), (1.6, 78), (.3, 80)], S, 8, 4, 0, 24); sphere(m, 1.1, 81, "gold", 6, 4, 2, 0, 24); m.box((0, 24, 84), (.4, .4, 5), "gold"); m.box((0, 24, 84.6), (2.4, .4, .4), "gold"); m.build("StPauls")
    m = Mesh(); m.loft([(-3, 14, 14), (20, 17, 17), (55, 19.5, 19.5), (90, 17.5, 17.5), (118, 12, 12), (134, 5.5, 5.5), (139, .6, .6)], "diamond", 20, (0, 0, 10, 9)); m.build("Gherkin")
    m = Mesh(); H = 230                                                          # shards of glass that never quite meet
    for i in range(8):
        a, b = tau * i / 8, tau * (i + .93) / 8; top = H - 14 * ((i * 3) % 4); K = 6
        for k in range(K): z0, z1 = -3 + (top + 3) * k / K, -3 + (top + 3) * (k + 1) / K; r = lambda z: 27 * (1 - z / (H + 8)) + .5; m.quad((r(z0) * cos(a), r(z0) * sin(a), z0), (r(z0) * cos(b), r(z0) * sin(b), z0), (r(z1) * cos(b), r(z1) * sin(b), z1), (r(z1) * cos(a), r(z1) * sin(a), z1), "shardglass", (0, 0, r(z0) / 14, (z1 - z0) / 18))
    m.loft([(-2, 23, 23), (205, 2.2, 2.2)], AMBER, 8); m.box((0, 0, 216), (1, 1, 1.4), RED); m.build("Shard")
    m = Mesh(); m.loft([(-3, 17, 11, 0, 0), (40, 18, 12, 0, 0), (90, 22, 16, 0, 0), (124, 26, 19, 0, 0)], "f_glass#b8c8d0", 12, (0, 0, 7, 8), power=.6, caps=(False, False)); m.loft([(124, 26, 19), (132, 23, 15), (136, 14, 9)], "f_glass2", 12, (0, 0, 7, 1), power=.6); m.build("WalkieTalkie")
    m = Mesh(); [m.box((0, 0, .5 + k * 1), (15 - k * 3, 15 - k * 3, 1), "ashlar", (0, 0, 4, .3)) for k in range(3)]; block(m, 0, 0, 5.4, 5.4, 3, 11, "ashlar", "roof"); m.tube((0, 0, 11), (0, 0, 44), 1.7, "column#d0c8b8", 1.5, 12, (0, 0, 2, 1)); m.box((0, 0, 45), (4.6, 4.6, 2), S); figure(m, 0, 0, 46, 6.4, S)
    for a in range(4): R = Matrix.Rotation(a * pi / 2 + pi / 4, 3, "Z"); L = "metal#4a4640"; [m.box(R @ Vector(c), d, L, rot=R) for c, d in (((0, -10.6, .9), (2.8, 5.6, 1.8)), ((0, -10.4, 2.5), (1.5, 4.0, 1.4)), ((0, -12.3, 3.4), (1.8, 1.6, 1.8)), ((0, -13.2, 3.1), (.9, .9, .9)), ((-.6, -12.9, 1.9), (.5, 2, .4)), ((.6, -12.9, 1.9), (.5, 2, .4)))]
    m.build("Nelson")
    m = Mesh(); T = "gothic#d8c49c"; BL = "lattice#6ab0e0"                      # road along Y, towers either side of the middle
    for s in (-1, 1):
        y = s * 30
        for x in (-1, 1): block(m, x * 14.2, y, 7, 11, -8, 15, T, None, 8, 12)
        block(m, 0, y, 35.4, 11, 15, 40, T, None, 9, 12); m.quad((-10.7, y - 5.5, 15), (-10.7, y + 5.5, 15), (10.7, y + 5.5, 15), (10.7, y - 5.5, 15), "ashlar"); m.box((0, y, 40.6), (36.6, 12.2, 1.4), S); pyramid(m, 0, y, 28, 10, 41, 15, "kawara#8a94a0", .3)
        [(m.tube((a * 17, y + b * 5, -8), (a * 17, y + b * 5, 48), 1.9, T, n=7, uv=(0, 0, 2, 5)), cone(m, a * 17, y + b * 5, 2.3, 48, 10, "kawara#8a94a0", 7)) for a in (-1, 1) for b in (-1, 1)]
        for x in (-12.6, 12.6):
            m.box((x, 0, 35), (3, 50, 1), N + "4a90c0"); m.quad((x - 1.6, -25, 35), (x - 1.6, 25, 35), (x - 1.6, 25, 39.4), (x - 1.6, -25, 39.4), BL, (0, 0, 10, 1), double=True) if s > 0 else None; K = 5
            f = lambda t: 32 * (1 - t) ** 2 + 2.4
            for k in range(K): a, b = k / K, (k + 1) / K; X = x * .93; Y = lambda t: s * (35.5 + 31 * t); m.quad((X, Y(a), f(a) - 3 * (1 - a) - .6), (X, Y(b), f(b) - 3 * (1 - b) - .6), (X, Y(b), f(b)), (X, Y(a), f(a)), "lattice#5aa0d8", double=True); m.tube((X, Y(b), 1), (X, Y(b), f(b)), .16, N + "e8ecf0", n=3)
    m.build("TowerBridge")
    m = Mesh(); block(m, 0, 0, 34, 34, -2, 27, "ashlar#e8e0d0", "roof", 6, 6); [(m.box((a * 16, b * 16, 15), (8, 8, 36), "ashlar#e8e0d0", (0, 0, 1.5, 6)), dome(m, [(4.2, 33), (3.4, 36), (.8, 39), (.1, 42)], "kawara#8a94a0", 8, 4, a * 16, b * 16)) for a in (-1, 1) for b in (-1, 1)]; [m.quad(*[Matrix.Rotation(r * pi / 2, 3, "Z") @ Vector(p) for p in ((x - 1, -17.05, z), (x + 1, -17.05, z), (x + 1, -17.05, z + 4), (x - 1, -17.05, z + 4))], "litpane" if (x + z + r) % 3 == 0 else N + "2a2a30") for r in range(4) for x in (-8, 0, 8) for z in (8, 17)]
    for r in range(4): R = Matrix.Rotation(r * pi / 2, 3, "Z"); [m.box(R @ Vector((0, -36, 3.5)), (72, 2.4, 10), "ashlar", (0, 0, 12, 1.6), rot=R)]; [m.box(R @ Vector((x, -36, 9.2)), (2, 2.4, 1.4), "ashlar", rot=R) for x in range(-32, 33, 5)]; c = R @ Vector((-36, -36, 0)); m.tube((c.x, c.y, -2), (c.x, c.y, 13), 4.6, "ashlar", n=10, uv=(0, 0, 5, 2), caps=True)
    m.build("TheTower")
    m = Mesh(); m.tube((0, 0, -3), (0, 0, 100), 5, "f_ribbon#b0b8c0", n=10, uv=(0, 0, 3, 12)); [m.tube((0, 0, z), (0, 0, z + 4), 9, "f_glass", n=14, uv=(0, 0, 6, 1), caps=True) for z in (100, 106, 112)]; m.tube((0, 0, 118), (0, 0, 126), 9, "headlight#48b0ff", n=14, caps=True); m.tube((0, 0, 126), (0, 0, 150), 2, "lattice", 1, 6); m.build("PostTower")
    m = Mesh(); block(m, 0, 0, 62, 46, -4, 36, "f_redbrick#c8a088", "roof", 14, 18); block(m, 0, 0, 40, 30, 36, 44, N + "a07050", "roof"); [(block(m, a * 25, b * 17, 15, 15, -4, 50, N + "a8705a", "roof"), m.tube((a * 25, b * 17, 50), (a * 25, b * 17, 84), 4.6, N + "ece4d4", 3.8, 10, caps=True)) for a in (-1, 1) for b in (-1, 1)]; m.build("PowerStation")
    m = Mesh(); dome(m, [(15, -1), (15, 9)], "f_craft#fff8e8", 16, 14); dome(m, [(16.4, 8.4), (11, 13.4), (10.6, 12), (10.6, 8)], N + "a88a54", 16, 10); m.box((0, 5, 12), (9, 6, 7), "f_craft#fff8e8"); gable(m, 0, 5, 9, 6, 15.5, 3, N + "a88a54", N + "f0e8d8"); m.build("Playhouse")
    m = Mesh(); m.box((0, 0, 1.2), (.92, .92, 2.4), "phonebox"); m.box((0, 0, 2.46), (1.0, 1.0, .16), N + "b81a1c", taper=(.8, .8)); m.build("PhoneBox")
    m = Mesh(); coach(m, 10.9, 2.5, 4.35, "bus_side_ldn", "bus_front_ldn", N + "a81418"); tyres(m, 2.5, (-3.2, 3.4), .5); m.box((0, 5.5, 1.0), (1.9, .1, .3), "headlight"); m.box((0, -5.5, 1.1), (2.1, .1, .3), "taillight"); m.build("DoubleDecker")
    m = Mesh(); K = "carpaint#2c2c36"; m.box((0, .05, .72), (1.68, 3.8, .82), K, taper=(.97, .97)); m.box((0, -.3, 1.42), (1.5, 2.3, .66), "carglass", taper=(.88, .76)); m.box((0, -.3, 1.78), (1.34, 1.8, .08), K); m.box((0, .35, 1.88), (.62, .16, .16), "headlight#ffb020"); car_skin(m, (-1.15, 1.25), .31, 1.13); mirrors(m, .8, .78, 1.2); [m.box((0, y, .42), (1.62, .1, .12), "metal") for y in (-1.9, 2.0)]; tyres(m, 1.7, (-1.15, 1.25), .32); [m.box((s * .6, 1.95, .72), (.26, .06, .22), "carlight") for s in (-1, 1)]; [m.box((s * .66, -1.86, .8), (.2, .06, .22), "taillight") for s in (-1, 1)]; m.box((0, 1.95, .72), (.6, .05, .4), "grille"); m.build("BlackCab")
    export("london")

# ---------------------------------------------------------------- Milan
def milan():
    reset(); M = "gothic#f4e8e0"; S = N + "ece0d8"
    m = Mesh(); f = lambda x: 56 - abs(x) * .78                                 # cathedral: front steps up to a point, a forest of pinnacles behind
    K = 8
    for i in range(K): a, b = -34 + 68 * i / K, -34 + 68 * (i + 1) / K; m.quad((a, -8, 0), (b, -8, 0), (b, -8, f(b)), (a, -8, f(a)), "duomo", (i / K, 0, (i + 1) / K, f((a + b) / 2) / 58)); m.quad((b, -5, 0), (a, -5, 0), (a, -5, f(a)), (b, -5, f(b)), S); m.quad((a, -8, f(a)), (b, -8, f(b)), (b, -5, f(b)), (a, -5, f(a)), S)
    block(m, 0, 38, 62, 88, -2, 24, M, "roof", 9, 13); block(m, 0, 38, 42, 88, 24, 34, M, "roof", 9, 10); block(m, 0, 38, 20, 88, 34, 42, M, "roof", 9, 8); block(m, 0, 52, 86, 20, -2, 33.6, M, "roof", 9, 13)
    pin = lambda x, y, z, h: (m.box((x, y, z + h * .3), (1.5, 1.5, h * .6), M, (0, 0, .25, .5)), pyramid(m, x, y, 1.5, 1.5, z + h * .6, h * .5, S))
    for x in (-34, -21, -10.5, 10.5, 21, 34): pin(x, -6.5, f(x), 12)
    for y in range(0, 84, 8): [pin(s * x, y, z, h) for s in (-1, 1) for x, z, h in ((31, 24, 10), (21, 34, 9), (10, 42, 8))]
    m.tube((0, 52, 40), (0, 52, 62), 7, M, 5.4, 8, (0, 0, 3, 5)); m.tube((0, 52, 62), (0, 52, 92), 3.4, M, .4, 8, (0, 0, 2, 5)); figure(m, 0, 52, 92, 5, "gold"); [m.box((0, -9 - k * .8, .9 - k * .3), (72 + k * 2, .8, 1.8 - k * .6), S) for k in range(3)]; m.build("Duomo")
    m = Mesh(); L = 62; W = 11.6                                                # arcade over the street, road along Y
    for s in (-1, 1):
        k = 12
        for i in range(k): a, b = -L + 2 * L * i / k, -L + 2 * L * (i + 1) / k; m.quad(*[(s * W, a, 0), (s * W, b, 0), (s * W, b, 21), (s * W, a, 21)][::-s], "galleria", (0, 0, 1, 1) if s < 0 else (0, 1, 1, 0)); 
        wall(m, s * (W + 24), -s * L, s * (W + 24), s * L, -.5, 24, "f_palazzo", 8, 8); m.quad(*[(s * W, -L, 21), (s * (W + 24), -L, 24), (s * (W + 24), L, 24), (s * W, L, 21)][::s], "roof", (0, 0, 4, 20))
        for y in (-L, L): m.quad(*[(s * W, y, -.5), (s * (W + 24), y, -.5), (s * (W + 24), y, 24), (s * W, y, 21)][::(1 if s * y < 0 else -1)], "f_palazzo", (0, 0, 3, 3))
        [m.box((s * (W - .3), y, 10.5), (.8, 1.2, 21), N + "f0e0c4") for y in range(-60, 61, 12)]; [m.box((s * (W - .7), y + 6, 7), (.5, .5, .9), "headlight#ffd9a0") for y in range(-60, 60, 12)]
    vault(m, W, -L, L, 21, "glassroof", 8, 3, 8); vault(m, W - .1, -L, L, 21, "glassroof", 8, 3, 8, True); dome(m, [(W + 2, 26), (W + 2, 33), (W, 39), (7, 44), (2, 46.4), (2, 49), (.2, 51)], "glassroof", 16, 12)
    for s in (-1, 1):                                                           # triumphal arch at each end
        a = len(m.v); b = len(m.f); arch_front(m, W + 14, W - .8, 17, 37, 0, "ashlar#f0dcc0", 3); m.box((0, 1.5, 37.6), (54, 5, 1.4), S); m.box((0, 1.5, 34), (52.4, 4, .8), S); [m.tube((x, -.5, 0), (x, -.5, 33.6), .9, "column#f0dcc0", n=7) for x in (-24, -14, 14, 24)]; m.box((0, 1.5, 41), (24, 3, 5), "ashlar#f0dcc0"); m.v[a:] = [(p[0], -L - 3 + p[1], p[2]) if s < 0 else (-p[0], L + 3 - p[1], p[2]) for p in m.v[a:]]
    m.build("Galleria")
    m = Mesh(); C = "castello"; block(m, 0, 40, 124, 6, -1, 17, C, "roof", 8, 8); block(m, 0, 78, 124, 6, -1, 17, C, "roof", 8, 8); [block(m, s * 59, 59, 6, 32, -1, 17, C, "roof", 8, 8) for s in (-1, 1)]; [m.box((x, 37.2, 18.2), (2.4, 1, 2.6), N + "a8583c") for x in range(-58, 59, 5)]
    [(m.tube((s * 51.9, 40, -1), (s * 51.9, 40, 29), 10.5, "ashlar#c8a890", n=14, uv=(0, 0, 12, 5)), dome(m, [(10.4, 28), (11.6, 28), (11.6, 31), (8, 34), (1, 39)], "tileroof", 14, 12, s * 51.9, 40)) for s in (-1, 1)]
    for w, z0, z1 in ((17, -1, 26), (13, 26, 40), (8, 40, 50)): block(m, 0, 40, w, w, z0, z1, C, "tileroof", 8, 8); m.box((0, 40, z1), (w + 1.6, w + 1.6, 1.4), N + "b86848")
    m.quad((-4, 31.4, 0), (4, 31.4, 0), (4, 31.4, 10), (-4, 31.4, 10), N + "1c1412"); m.quad((-2.6, 31.3, 17), (2.6, 31.3, 17), (2.6, 31.3, 22.2), (-2.6, 31.3, 22.2), "clock"); pyramid(m, 0, 40, 8, 8, 50.7, 9, "tileroof"); m.build("Castello")
    m = Mesh(); K = 14                                                          # the curved one with the needle
    for i in range(K):
        a, b = radians(200 + 140 * i / K), radians(200 + 140 * (i + 1) / K); h = lambda t: 118 + 36 * ((t - radians(200)) / radians(140)); P = lambda t, r, z: (r * cos(t), 34 + r * sin(t), z)
        m.quad(P(a, 40, -2), P(b, 40, -2), P(b, 40, h(b)), P(a, 40, h(a)), "f_glass#c0d4e0", (i * .5, 0, i * .5 + .5, 9)); m.quad(P(b, 24, -2), P(a, 24, -2), P(a, 24, h(a)), P(b, 24, h(b)), "f_glass#a0b4c0", (i * .3, 0, i * .3 + .3, 9)); m.quad(P(a, 40, h(a)), P(b, 40, h(b)), P(b, 24, h(b)), P(a, 24, h(a)), "roof")
    for t, s in ((200, 1), (340, -1)): t = radians(t); h = 118 if s > 0 else 154; m.quad(*[(24 * cos(t), 34 + 24 * sin(t), -2), (40 * cos(t), 34 + 40 * sin(t), -2), (40 * cos(t), 34 + 40 * sin(t), h), (24 * cos(t), 34 + 24 * sin(t), h)][::s], "f_glass", (0, 0, 1, 9))
    x, y = 33 * cos(radians(330)), 34 + 33 * sin(radians(330)); m.tube((x, y, 150), (x, y, 232), 3.6, "lattice#e8f0ff", .2, 6, (0, 0, 14, 2)); m.tube((x, y, 150), (x, y, 230), 2.4, "headlight#d8ecff", .1, 5); m.build("NeedleTower")
    m = Mesh(); q = random.Random(2)
    for cx, cy, h in ((-19, 0, 74), (19, 8, 104)):
        block(m, cx, cy, 22, 22, -1, h, "bosco", "grass", 8, 8.2)
        for z in range(6, h, 7): r = q.randrange(4); R = Matrix.Rotation(r * pi / 2, 3, "Z"); x = q.uniform(-6, 6); c = R @ Vector((x, -12.4, z)); d = (10, 3, .5) if r % 2 == 0 else (3, 10, .5); m.box((cx + c.x, cy + c.y, z), d, N + "e4e4e0"); [m.quad(*[Vector((cx + c.x, cy + c.y, z + .3)) + Matrix.Rotation(t, 3, "Z") @ Vector(p) for p in ((-3.4, 0, 0), (3.4, 0, 0), (3.4, 0, 4.4), (-3.4, 0, 4.4))], "leaves", double=True) for t in (.4 + r * pi / 2, 1.9)]
    m.build("Bosco")
    m = Mesh(); block(m, 0, 0, 26, 22, -1, 62, "f_office#d8a898", None, 10, 12); [m.box((x, y, 58), (1.4, 1.4, 14), N + "b88878", taper=(3, 3)) for x in (-12, -4, 4, 12) for y in (-10.4, 10.4)]; pyramid(m, 0, 0, 26, 22, 61.9, 4.4, N + "a87868", 1.3); block(m, 0, 0, 34, 29, 66, 92, "f_office#d8a898", "roof", 10, 12); block(m, 0, 0, 18, 14, 92, 98, "tileroof", "tileroof"); m.build("Velasca")
    m = Mesh(); [m.quad(*p, "f_ribbon#c8d4dc", (0, 0, 5, 9)) for p in ([(-26, -4, -1), (26, -4, -1), (26, -4, 122), (-26, -4, 122)], [(26, 12, -1), (-26, 12, -1), (-26, 12, 122), (26, 12, 122)])]; [m.quad((s * 26, y0, -1), (s * 31, 4, -1), (s * 31, 4, 122), (s * 26, y0, 122), S).quad((s * 31, 4, -1), (s * 26, y1, -1), (s * 26, y1, 122), (s * 31, 4, 122), S) for s, y0, y1 in ((-1, 12, -4), (1, -4, 12))]; m.face([(-31, 4, 122), (-26, -4, 122), (26, -4, 122), (31, 4, 122), (26, 12, 122), (-26, 12, 122)], [(0, 0)] * 6, "roof"); m.box((0, 4, 126), (50, 14, .8), S); m.build("SlimTower")
    m = Mesh(); arch_front(m, 13, 4, 9, 21, -4.5, "ashlar#f0e8e0", 9); [m.quad((x - 1.9, y, 0), (x + 1.9, y, 0), (x + 1.9, y, 8), (x - 1.9, y, 8), N + "3a3430") if s > 0 else m.quad((x + 1.9, y, 0), (x - 1.9, y, 0), (x - 1.9, y, 8), (x + 1.9, y, 8), N + "3a3430") for x in (-8.6, 8.6) for y, s in ((-4.56, 1), (4.56, -1))]; [m.tube((x, y, 0), (x, y, 14.6), .7, "column#f0e8e0", n=7) for x in (-12, -5.2, 5.2, 12) for y in (-5.4, 5.4)]; m.box((0, 0, 15.4), (27.6, 12.4, 1.2), S); m.box((0, 0, 21.6), (27.4, 10.4, 1.2), S); Z = "metal#5a6a5a"
    for x in (-3.4, -1.2, 1.2, 3.4): m.box((x, -2.4, 24.6), (.9, 3.2, 1.6), Z); m.box((x, -4.2, 26), (.6, 1, 2.2), Z); [m.box((x + a * .3, -2.4 + b * 1.2, 23), (.25, .3, 2), Z) for a in (-1, 1) for b in (-1, 1)]
    m.box((0, 1.4, 24), (3.4, 3, 2.4), Z); figure(m, 0, 1.4, 24.6, 4.6, Z, (.4, 0, .3)); m.build("ArcoPace")
    m = Mesh(); m.loft([(-1, 74, 58), (12, 80, 64), (26, 86, 70), (30, 86, 70)], "sansiro", 20, (0, 0, 24, 4), caps=(False, False), power=.6); [(m.tube((a * 72, b * 58, -1), (a * 72, b * 58, 52), 6, "sansiro", n=12, uv=(0, 0, 5, 7)), m.tube((a * 72, b * 58, 52), (a * 72, b * 58, 55), 6.6, S, n=12, caps=True)) for a in (-1, 1) for b in (-1, 1)]; [m.box((x, 0, 46), (4, 132, 7), "gg", (0, 0, 1, 14)) for x in (-60, 60)]; m.box((0, 0, 47), (150, 128, 1.4), "f_metal"); m.box((0, 0, 32), (150, 118, .6), AMBER); m.build("SanSiro")
    m = Mesh(); coach(m, 11.4, 2.4, 3.3, "bus_side_mil", "bus_front_mil", N + "e8dcb0"); m.box((0, 0, 3.42), (1.9, 9.4, .3), N + "c8a860"); m.path([(0, .6, 3.5), (0, -.8, 4.6), (0, .6, 5.6)], .05, N + "2a2a2a", 4); m.box((0, .6, 5.65), (1.6, .12, .08), N + "2a2a2a"); m.box((0, 5.75, 1.0), (.4, .1, .4), "headlight"); m.box((0, -5.75, 1.1), (1.6, .1, .2), "taillight"); m.build("Tram")
    m = Mesh(); K = 10; g = lambda t: 1.4 + 3.4 * sin(pi * t)                    # iron footbridge along Y
    for i in range(K):
        a, b = i / K, (i + 1) / K; Y = lambda t: -11 + 22 * t; m.quad((-1.4, Y(a), g(a)), (1.4, Y(a), g(a)), (1.4, Y(b), g(b)), (-1.4, Y(b), g(b)), "bark", (0, 0, 2, 2), double=True); [m.quad((x, Y(a), g(a)), (x, Y(b), g(b)), (x, Y(b), g(b) + 1.1), (x, Y(a), g(a) + 1.1), "gg_rail#5a7a6a", (0, 0, 2, 1), double=True) for x in (-1.4, 1.4)]
    m.build("Footbridge")
    m = Mesh(); m.box((0, 0, .5), (2.6, 14, 1.4), N + "3a5a7a", taper=(1.1, 1.06)); m.box((0, 1, 2), (2.2, 9, 1.8), "s_mil1", (0, .3, 1, .9)); m.box((0, 1, 3), (2.6, 9.8, .15), N + "c2471f"); m.build("Barge")
    export("milan")

# ---------------------------------------------------------------- Bogota
def bogota():
    reset(); S = N + "e8dcbc"; W = N + "f4f0e6"
    m = Mesh(); block(m, 0, 24, 44, 56, -6, 26, "catedral", None, 11, 22); gable(m, 0, 24, 44, 56, 26, 7, "tileroof", S); [m.quad((x - 6, -4.1, 0), (x + 6, -4.1, 0), (x + 6, -4.1, 26), (x - 6, -4.1, 26), "catedral") for x in (0,)]; m.face([(-9, -4.1, 26), (9, -4.1, 26), (0, -4.1, 33)], [(0, 0), (2, 0), (1, 1)], S)
    for s in (-1, 1): block(m, s * 17, 1, 13, 13, -6, 30, "catedral", "roof", 13, 26); block(m, s * 17, 1, 10.4, 10.4, 30, 41, "ferry#f0e0c0", "roof", 10, 11); m.box((s * 17, 1, 41.4), (11.8, 11.8, 1), S); dome(m, [(5, 42), (4.8, 47), (3.4, 51), (1.4, 53.4), (1.2, 57), (.1, 60)], N + "b8885a", 8, 5, s * 17, 1); m.box((s * 17, 1, 61), (.3, .3, 3), "gold")
    dome(m, [(7, 30), (7, 38), (6, 43), (3, 46.4), (.3, 48)], N + "b8885a", 12, 7, 0, 38); [m.box((0, -6 - k, -.4 - k * .35), (48, 1, 2.2), S) for k in range(4)]; m.build("Catedral")
    m = Mesh(); block(m, 0, 10, 96, 20, -6, 15, "colonnade#f0d8a8", "roof", 9, 15); columns(m, [x * 4 - 14 for x in range(8)], -2, 0, 13.4, .9, "column#f0dcb0"); m.box((0, -1.4, 14.4), (32, 4, 2), N + "e8d0a0"); m.box((0, 10, 15.6), (98, 22, 1.2), N + "e8d0a0"); m.build("Capitolio")
    m = Mesh(); block(m, 0, 0, 30, 30, -6, 168, "colpatria", "roof", 10, 20); C = ("ffe020", "2a5aff", "ff2a2a")
    for k in range(9): m.box((0, 0, 110 + k * 6), (30.5, 30.5, 2.4), "headlight#" + C[k // 3 if k < 9 else 2])
    block(m, 0, 0, 20, 20, 168, 178, "colpatria", "roof"); m.tube((0, 0, 178), (0, 0, 196), .5, "metal", n=4); m.box((0, 0, 196), (1.4, 1.4, 1.4), RED); m.build("Colpatria")
    m = Mesh(); dome(m, [(31, -5), (31, 13)], "toros", 24, 24); dome(m, [(32, 13), (32, 14.6), (30, 14.6), (21, 4)], N + "e8d8b8", 24, 12); m.quad((-21, -21, 4), (21, -21, 4), (21, 21, 4), (-21, 21, 4), "sand", (0, 0, 5, 5)); [(block(m, s * 7, -31, 7, 7, -5, 21, "toros", None, 8, 8), pyramid(m, s * 7, -31, 8, 8, 21, 5, "tileroof")) for s in (-1, 1)]; block(m, 0, -31, 8, 6, 9, 17, "toros", "roof"); m.build("Plazatoros")
    m = Mesh(); block(m, 0, 8, 20, 46, -12, 14, W, None); gable(m, 0, 8, 20, 46, 14, 7, "tileroof", W); block(m, 0, -18, 13, 9, -12, 26, W, None); block(m, 0, -18, 9.6, 8, 26, 34, W, None); pyramid(m, 0, -18, 11, 9.6, 34, 8, "tileroof"); m.box((0, -18, 44), (.4, .4, 4), WHITE); m.box((0, -18, 44.6), (2.2, .4, .4), WHITE); m.quad((-2.4, -22.6, 0), (2.4, -22.6, 0), (2.4, -22.6, 8), (-2.4, -22.6, 8), N + "5a3420")   # the white church on the mountain
    [m.quad((x - 1.2, -22.6, z), (x + 1.2, -22.6, z), (x + 1.2, -22.6, z + 4), (x - 1.2, -22.6, z + 4), "litpane") for x, z in ((0, 12), (0, 19.6))]; [m.quad((x - 1.4, -22.1, 28), (x + 1.4, -22.1, 28), (x + 1.4, -22.1, 32.4), (x - 1.4, -22.1, 32.4), N + "2a2420") for x in (-2.4, 2.4)]
    for y in range(-6, 30, 8): [m.quad(*[(s * 10.05, y - s * 1.2, 4), (s * 10.05, y + s * 1.2, 4), (s * 10.05, y + s * 1.2, 9), (s * 10.05, y - s * 1.2, 9)], "litpane") for s in (-1, 1)]
    block(m, -20, 12, 18, 30, -12, 7, W, None); gable(m, -20, 12, 18, 30, 7, 5, "tileroof", W); block(m, 0, -26, 54, 14, -14, -.05, "ashlar#e8dcc8", "cobble"); m.build("Monserrate")
    m = Mesh(); m.box((0, 0, .5), (5, 30, 1.2), N + "a8a8a4"); [m.quad(*[(s * 2.4, -s * 14, 1.1), (s * 2.4, s * 14, 1.1), (s * 2.4, s * 14, 3.7), (s * 2.4, -s * 14, 3.7)], "f_glass#f0f8f8", (0, 0, 4, .3)) for s in (-1, 1)]; m.box((0, 0, 4.0), (6.4, 31, .4), N + "c8201c"); m.box((0, 0, 3.74), (5, 29, .1), WHITE); [m.quad(*[(-2.4 * s, s * -14, 1.1), (2.4 * s, s * -14, 1.1), (2.4 * s, s * -14, 3.7), (-2.4 * s, s * -14, 3.7)], "f_glass", (0, 0, .5, .3)) for s in (1, -1)]; m.box((0, 0, 4.7), (.3, 9, 1.1), N + "17171c", mats={"+x": "street_72", "-x": "street_72"}); m.build("Station")
    m = Mesh(); m.box((0, 0, 1.7), (3, 8, 2.6), N + "c8201c", mats={"+z": W}); m.box((0, 0, 2.1), (3.06, 7.4, 1.2), "carglass"); m.tube((0, 0, 3), (0, 0, 5.4), .12, "metal", n=4); m.build("Gondola")
    m = Mesh(); block(m, 0, 0, 5, 5, -.5, 5, "ashlar#d8d0c0", "roof"); m.box((0, 0, 5.4), (4, 4, .8), S); figure(m, 0, 0, 5.8, 4.4, "metal#4a5a4a", (-.2, -.35, .1)); m.build("Libertador")
    m = Mesh(); m.tube((0, 0, -1), (.2, 0, 13), .24, N + "c8c0b0", .17, 6, (0, 0, 1, 1))                                                                                   # wax palm: the national tree, and it knows it
    for i in range(10):
        a = tau * i / 10; c, s = cos(a), sin(a); d = (i % 2) * .8; P = lambda r, w, z: (.2 + c * r - s * w, s * r + c * w, z)
        m.quad(P(0, -.9, 12.9), P(0, .9, 12.9), P(2.8, .9, 14.6 - d), P(2.8, -.9, 14.6 - d), "frond", (0, 0, 1, .55), double=True); m.quad(P(2.8, -.9, 14.6 - d), P(2.8, .9, 14.6 - d), P(4.9, .5, 12.4 - d), P(4.9, -.5, 12.4 - d), "frond", (0, .55, 1, 1), double=True)
    m.build("WaxPalm")
    m = Mesh(); m.box((0, 0, .65), (1.3, .8, .5), "metal"); m.box((0, 0, 1.0), (1.4, .9, .2), N + "f4c83a"); [m.tube((s * .55, .42, .3), (s * .55, .48, .3), .3, N + "17171c", n=8, caps=True) for s in (-1, 1)]; [m.tube((s * .6, 0, 1), (s * .6, 0, 2.2), .025, "metal", n=4) for s in (-1, 1)]; pyramid(m, 0, 0, 1.9, 1.5, 2.1, .5, N + "e8442a", .1); [sphere(m, .13, 1.2, N + c, 5, 3, 1, x, y) for x, y, c in ((-.4, -.2, "f08a1e"), (-.1, -.25, "f08a1e"), (.2, -.2, "a8c83a"), (.45, -.1, "f4d23a"), (0, .1, "c83a3a"))]; m.build("FruitCart")
    boulder("andesrock"); export("bogota")

CITIES = (montreal, seattle, tokyo, barcelona, london, milan, bogota)
