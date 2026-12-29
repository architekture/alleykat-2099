"""The medals: a flattened penny, a blown fuse, a chainring and a drain cover, each on a ribbon over a nail. The nail is the origin. Called from build_models.py. Fronts face -Y. scripts/medal.gd says in which metal."""
from math import sin, cos, pi, tau, radians
from meshlib import Mesh, reset, export

DROP = .23                                                       # from the nail to the middle of the medallion, as in scripts/medal.gd
EDGE = "shine_medal_edge"


def slab(m, shape, y0, y1, face, edge=EDGE, r=None, uv=None):
    """A flat piece of metal: shape is where its edge goes, (x, z) counter-clockwise seen from the front."""
    r = r or max(max(abs(x), abs(z)) for x, z in shape); uv = uv or (lambda x, z: (.5 + x / r / 2, .5 + z / r / 2)); n = len(shape)
    m.face([(x, y0, z - DROP) for x, z in shape], [uv(x, z) for x, z in shape], face); m.face([(x, y1, z - DROP) for x, z in shape[::-1]], [uv(x, z) for x, z in shape[::-1]], edge)
    for (xa, za), (xb, zb), i in zip(shape, shape[1:] + shape[:1], range(n)): m.quad((xb, y0, zb - DROP), (xa, y0, za - DROP), (xa, y1, za - DROP), (xb, y1, zb - DROP), edge, (0, 0, .2, .2))


circle = lambda r, n=28, k=1.0: [(cos(tau * i / n) * r, sin(tau * i / n) * r * k) for i in range(n)]


def hoop(m, z, r=.0075, tube=.0017):                             # what the ribbon goes through
    m.path([(cos(tau * i / 12) * r, -.0005, z + sin(tau * i / 12) * r - DROP) for i in range(13)], tube, EDGE, 6, False)


def ribbon(cup, top):
    """Down from the nail on both sides, and together through the hoop."""
    m = Mesh(); mat = "ribbon_" + cup; W = .013
    for s in (-1, 1):
        p = [(s * .002, .012), (s * .013, .004), (s * .021, -.030), (s * .021, -.075), (s * .010, -DROP + top + .010), (s * .002, -DROP + top + .001)]; y = .0012 * s
        for i, ((xa, za), (xb, zb)) in enumerate(zip(p, p[1:])): m.quad((xb - W, y, zb), (xb + W, y, zb), (xa + W, y, za), (xa - W, y, za), mat, (0, 1 - (i + 1) / 5, 1, 1 - i / 5), double=True)
    m.box((0, .003, .010), (.006, .016, .006), "metal"); m.build("Ribbon_" + cup)


def medals():
    reset(); T = .004
    m = Mesh(); s = [(cos(a) * .037 * (1 + .05 * sin(a * 3 + .6)), sin(a) * .062 * (1 + .04 * sin(a * 2 + 1) + .03 * sin(a * 5))) for a in (tau * i / 32 for i in range(32))]      # flat: it was round before the 4:15 came through
    slab(m, s, -.0012, .0012, "shine_medal_flat", uv=lambda x, z: (.5 + x / .080, .5 + z / .134)); hoop(m, .068); m.build("Medal_flat"); ribbon("flat", .074)
    m = Mesh(); slab(m, circle(.050), -T, T, "shine_medal_rolling"); n = 28                                            # rolling: a bezel, and glass that bulges
    m.loft([(0, .042, .042), (.003, .040, .040), (.0032, .036, .036)], EDGE, n, caps=(False, False)); m.v[-n * 3:] = [(x, -T - z, y - DROP) for x, y, z in m.v[-n * 3:]]
    P = lambda r, i, y: (cos(tau * i / n) * r, y, sin(tau * i / n) * r - DROP); U = lambda r, i: (.5 + cos(tau * i / n) * r / .074, .5 + sin(tau * i / n) * r / .074)
    for i in range(n):
        for (ra, ya), (rb, yb) in (((.037, -T - .002), (.020, -T - .0055)), ((.020, -T - .0055), (0, -T - .0065))):
            q, u = [P(ra, i, ya), P(ra, i + 1, ya), P(rb, i + 1, yb), P(rb, i, yb)], [U(ra, i), U(ra, i + 1), U(rb, i + 1), U(rb, i)]
            m.face(q[:3] if rb == 0 else q, u[:3] if rb == 0 else u, "oil_medal_fuse", True)
    hoop(m, .056); m.build("Medal_rolling"); ribbon("rolling", .062)
    m = Mesh(); k = 46; teeth = [(cos(tau * i / k / 4) * r, sin(tau * i / k / 4) * r) for i, r in ((j, (.0500, .0540, .0540, .0500)[j % 4]) for j in range(k * 4))]      # hills: 46 teeth. Count them
    inner = [(cos(tau * i / k / 4) * .042, sin(tau * i / k / 4) * .042) for i in range(k * 4)]
    for i in range(k * 4):
        j = (i + 1) % (k * 4); a, b, c, d = teeth[i], teeth[j], inner[j], inner[i]; at = lambda p, y: (p[0], y, p[1] - DROP); u = (0, 0, .15, .3)
        m.quad(at(d, -.0018), at(a, -.0018), at(b, -.0018), at(c, -.0018), EDGE, u); m.quad(at(c, .0018), at(b, .0018), at(a, .0018), at(d, .0018), EDGE, u); m.quad(at(b, -.0018), at(a, -.0018), at(a, .0018), at(b, .0018), EDGE, u); m.quad(at(d, -.0018), at(c, -.0018), at(c, .0018), at(d, .0018), EDGE, u)
    for i in range(5): a = pi / 2 + tau * (i + .5) / 5; m.tube((cos(a) * .025, 0, sin(a) * .025 - DROP), (cos(a) * .043, 0, sin(a) * .043 - DROP), .0045, EDGE, .0030, 6, flat=.5); m.tube((cos(a) * .0405, -.0032, sin(a) * .0405 - DROP), (cos(a) * .0405, .0032, sin(a) * .0405 - DROP), .0030, EDGE, n=8, caps=True)
    slab(m, circle(.032), -.0028, .0028, "shine_medal_hills"); hoop(m, .060); m.build("Medal_hills"); ribbon("hills", .066)
    m = Mesh(); slab(m, circle(.052), -T, T, "shine_medal_grime"); [m.box((s * .0525, 0, -DROP), (.006, .005, .012), EDGE) for s in (-1, 1)]; hoop(m, .058); m.build("Medal_grime"); ribbon("grime", .064)      # grime
    export("medals")
