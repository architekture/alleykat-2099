"""The trophies: for every city something to go on top, either out of a thrift store or made by somebody in a garage, and four kinds of base in three heights, taller the better you did.
Called from build_models.py. Fronts face -Y. scripts/trophy.gd puts them together, sprays them gold, silver or bronze, and sticks the sticker on."""
from math import sin, cos, pi, tau, radians
from mathutils import Vector, Matrix
from meshlib import Mesh, reset, export
from trophy_people import Person, part
from trophy_tex import PLAQUES

METAL = "shine_gold"
FRONT = .060                                                     # every bottom block is as deep as this, so the sticker fits them all: FRONT in scripts/trophy.gd


def ball(m, c, r, n=10, k=6, tall=1.0, mat=METAL):
    c = Vector(c); P = lambda i, j: c + Vector((sin(pi * j / k) * cos(tau * i / n), sin(pi * j / k) * sin(tau * i / n), -cos(pi * j / k) * tall)) * r
    for i in range(n):
        for j in range(k):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; t = [(i / n, j / k), ((i + 1) / n, j / k), ((i + 1) / n, (j + 1) / k), (i / n, (j + 1) / k)]
            if j == 0: q.pop(1); t.pop(1)
            elif j == k - 1: q.pop(2); t.pop(2)
            m.face(q, t, mat, True)


def plinth(m, w, d, h, mat, z=0, chip=None):
    """A block with a metal plate on it. chip: the corner that hit the floor, (-1 or 1, -1 or 1)."""
    m.box((0, 0, z + h / 2), (w, d, h), mat); m.box((0, 0, z + h + .003), (w * .84, d * .84, .006), METAL)
    if chip:
        x, y = chip[0] * (w / 2 + .0008), chip[1] * (d / 2 + .0008); t = z + h + .0008; c = "noise#cfc8bc"      # what is under the print
        for p in ([(x, y, t), (x - chip[0] * .024, y, t), (x, y, t - .020)], [(x, y, t), (x, y - chip[1] * .017, t), (x, y, t - .020)], [(x, y, t), (x - chip[0] * .024, y, t), (x, y - chip[1] * .017, t)]):
            m.face(p, [(0, 0), (1, 0), (0, 1)], c); m.face([tuple(Vector(q) - Vector((chip[0], chip[1], 1)) * .0003) for q in p[::-1]], [(0, 0), (1, 0), (0, 1)], c)


def tag(m, x, y, z, r=.019):                                    # what it cost
    m.quad((x - r, y, z - r * .8), (x + r * .9, y, z - r), (x + r, y, z + r * .8), (x - r * .9, y, z + r), "pricetag")


def star(m, x, z, r=.017):                                      # on a stalk, at the corner of a tier
    m.tube((x, 0, z), (x, 0, z + .018), .0035, METAL, n=6); c = z + .018 + r; p = [(x + sin(tau * i / 10) * r * (1 if i % 2 == 0 else .45), 0, c + cos(tau * i / 10) * r * (1 if i % 2 == 0 else .45)) for i in range(10)]
    for i in range(10):
        a, b = p[i], p[(i + 1) % 10]; m.face([b, a, (x, -.006, c)], [(0, 0), (1, 0), (.5, 1)], METAL); m.face([a, b, (x, .006, c)], [(0, 0), (1, 0), (.5, 1)], METAL)


def column(m, z, h, r, x=0):
    m.tube((x, 0, z), (x, 0, z + h), r, "oil_prism", n=12, uv=(0, 0, 2, h * 45))
    for y in (z, z + h): m.tube((x, 0, y - .004), (x, 0, y + .004), r * 1.35, METAL, n=12, caps=True)


def cap(m, z, r):                                               # what the figure screws into
    m.tube((0, 0, z), (0, 0, z + .010), r, METAL, r * .8, 12, caps=True); m.tube((0, 0, z + .010), (0, 0, z + .020), r * .55, METAL, r * .7, 12, caps=True); return z + .020



def ring(m, z, r, h, mat=METAL, n=12, x=0, y=0): m.tube((x, y, z), (x, y, z + h), r, mat, n=n, caps=True)


def cup(m, z, k=1.0, mat=METAL, x=0, y=0):                       # nobody could drink from it
    P = lambda q: (x + q[0] * k, y, z + q[1] * k)
    m.loft([(z + h * k, r * k, r * k, x, y) for h, r in ((0, .022), (.008, .014), (.014, .006), (.036, .006), (.044, .014), (.056, .023), (.074, .027), (.082, .025))], mat, 12)
    for s in (-1, 1): m.path([P((s * a, b)) for a, b in ((.024, .074), (.040, .070), (.038, .056), (.020, .050))], .003 * k, mat, 5)


def turned(m, a, scale=1.0, up=0.0):
    """Everything so far: turned round to the right of whoever looks at it, and up."""
    T = Matrix.Translation((0, 0, up)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Scale(scale, 4); m.v = [tuple(T @ Vector(p)) for p in m.v]


def stood(m, r=.034):
    """What it screws into, with everything so far on top."""
    low = min(p[2] for p in m.v); m.v = [(x, y, z - low + .018) for x, y, z in m.v]; cap(m, 0, r)


# ------------------------------------------------------------ what they stand on
def bases():
    # shop: marble by the roll and prism tape, from the place next to the dry cleaner
    m = Mesh(); plinth(m, .230, .120, .092, "satin_marble", chip=(1, -1)); tag(m, .092, -.0612, .024)
    for x in (-.078, .078): column(m, .102, .094, .017, x)
    cup(m, .098, .94); plinth(m, .206, .086, .026, "satin_marble", .200); star(m, -.084, .232); m.tube((.084, 0, .232), (.084, 0, .241), .0025, "metal", n=5, caps=True)      # there used to be two
    column(m, .236, .048, .024); m.tube((0, 0, .256), (0, 0, .267), .0244, "noise#b8b4ac", n=12); m.build("Shop1")                      # the tape has let go here
    m = Mesh(); plinth(m, .205, .120, .090, "satin_marble_black", chip=(-1, -1)); tag(m, .082, -.0612, .022); plinth(m, .130, .080, .024, "satin_marble", .096); column(m, .130, .070, .022); m.build("Shop2")
    m = Mesh(); plinth(m, .225, .120, .088, "satin_marble", chip=(1, -1)); tag(m, .092, -.0612, .022); plinth(m, .150, .085, .024, "satin_marble_black", .094); m.build("Shop3")
    # club: wood, from a photograph of wood
    m = Mesh(); plinth(m, .235, .120, .090, "satin_veneer", chip=(-1, -1)); tag(m, .092, -.0612, .022)
    for x in (-.090, -.045, .045, .090): column(m, .100, .070, .010, x)
    ball(m, (0, 0, .128), .026); ring(m, .096, .016, .010); plinth(m, .216, .096, .026, "satin_veneer", .174); plinth(m, .160, .082, .026, "satin_veneer", .206); plinth(m, .110, .068, .026, "satin_veneer", .238); m.build("Club1")
    m = Mesh(); plinth(m, .215, .120, .090, "satin_veneer", chip=(1, -1)); tag(m, .084, -.0612, .022); plinth(m, .150, .088, .022, "satin_veneer", .096)
    for x in (-.046, .046): column(m, .128, .044, .012, x)
    plinth(m, .126, .076, .018, "satin_veneer", .176); m.build("Club2")
    m = Mesh(); plinth(m, .225, .120, .088, "satin_veneer", chip=(1, -1)); tag(m, .092, -.0612, .022); plinth(m, .160, .090, .022, "satin_veneer", .094); m.build("Club3")
    # shed: what was left over from building the shed
    def beam(m, z, w, d, h, a=0.0, x=0, col="ffffff"): m.box((x, 0, z + h / 2), (w, d, h), "satin_pine#" + col, rot=Matrix.Rotation(a, 3, "Z"), uv=(0, 0, 1, .6))
    def can(m, z, r, h, col, lid=True):                          # with a dent, and paint down the side
        m.loft([(z, r, r), (z + h * .45, r * .96, r), (z + h, r, r)], "noise#" + col, 14); [ring(m, z + q, r * 1.05, .005, "metal", 14) for q in (0, h - .005)]
        if lid: ring(m, z + h, r * .9, .004, METAL, 14)
    def drip(m, x, y, z, l): m.box((x, y - .002, z - l / 2), (.012, .006, l), METAL); m.box((x + .013, y - .002, z - l * .3), (.008, .006, l * .6), METAL)
    m = Mesh(); beam(m, 0, .235, .120, .090); beam(m, .090, .190, .100, .036, .10, col="e0c0a0"); can(m, .126, .046, .086, "d8dce4"); drip(m, .012, -.046, .208, .046); beam(m, .216, .130, .086, .020, -.12); beam(m, .236, .090, .080, .020, .2, col="e0c0a0"); ring(m, .256, .036, .012, METAL, 14)
    drip(m, -.080, -.0605, .090, .030); [m.tube((x, y, .088), (x, y, .094), .005, "metal", n=6, caps=True) for x, y in ((-.105, -.045), (.105, .045), (.105, -.045))]; m.build("Shed1")
    m = Mesh(); beam(m, 0, .215, .120, .090); can(m, .090, .052, .074, "3a6a4a"); drip(m, -.014, -.052, .160, .040); ring(m, .168, .044, .010, METAL, 14); drip(m, .088, -.0605, .090, .034); m.build("Shed2")
    m = Mesh(); beam(m, 0, .230, .120, .088); beam(m, .088, .150, .092, .030, .08, col="e0c0a0"); ring(m, .118, .046, .012, METAL, 14); drip(m, .092, -.0605, .088, .028); m.build("Shed3")
    # shop floor: what was in the parts bin
    def cog(m, z, r, teeth, h=.006, mat="metal"):
        p = [(cos(tau * i / (teeth * 2)) * r * (1 if i % 2 else .90), sin(tau * i / (teeth * 2)) * r * (1 if i % 2 else .90)) for i in range(teeth * 2)]
        m.face([(x, y, z + h) for x, y in p], [(.5 + x, .5 + y) for x, y in p], mat); m.face([(x, y, z) for x, y in p[::-1]], [(.5 + x, .5 + y) for x, y in p[::-1]], mat)
        for a, b in zip(p, p[1:] + p[:1]): m.quad((*a, z), (*b, z), (*b, z + h), (*a, z + h), mat)
    def brick(m, w, h):                                          # a paver, borrowed from a sidewalk
        m.box((0, 0, h / 2), (w, .120, h), "noise#9a958e"); m.box((0, 0, h + .001), (w * .97, .114, .004), "noise#b4aea4")
        for x, l in ((-w * .30, .030), (w * .12, .018)): m.box((x, -.0602, h - l / 2), (.003, .001, l), "noise#5e5a56", rot=Matrix.Rotation(.3, 3, "Y"))
    m = Mesh(); brick(m, .235, .090); cog(m, .092, .074, 22); [ring(m, .098 + i * .013, .024, .012, ("noise#d8242c", "metal", "noise#2458c8", "metal")[i % 4], 14) for i in range(6)]; cog(m, .176, .060, 18, mat=METAL)
    m.tube((0, 0, .182), (0, 0, .250), .016, "metal", n=12); m.box((0, 0, .216), (.050, .036, .026), "noise#2a2a34"); [m.tube((x, -.019, .216), (x, -.024, .216), .005, "metal", n=6, caps=True) for x in (-.016, .016)]; cog(m, .248, .046, 14, mat=METAL); ring(m, .254, .034, .010); m.build("Bin1")
    m = Mesh(); brick(m, .215, .090); cog(m, .092, .066, 20); m.tube((0, 0, .098), (0, 0, .160), .017, "metal", n=12); [ring(m, .108 + i * .014, .024, .009, ("noise#ff8a1e", "noise#2a2a34")[i % 2], 14) for i in range(3)]; cog(m, .160, .048, 15, mat=METAL); ring(m, .166, .036, .010); m.build("Bin2")
    m = Mesh(); brick(m, .225, .088); cog(m, .090, .070, 21); cog(m, .096, .056, 17, mat=METAL); ring(m, .102, .040, .012); m.build("Bin3")


# ------------------------------------------------------------ made by hand, or found as is
def austin(m):                                                   # it was out on the road until last week
    m.box((0, 0, .009), (.150, .150, .018), "noise#f0641e"); m.box((0, 0, .0155), (.152, .152, .010), METAL); r = lambda z: .057 - .040 * (z - .020) / .190
    m.loft([(.018, .064, .064), (.026, r(.026), r(.026)), (.210, r(.210), r(.210)), (.212, .010, .010)], METAL, 16)
    for a, b in ((.080, .118), (.134, .158)): m.loft([(a, r(a) + .0015, r(a) + .0015), (b, r(b) + .0015, r(b) + .0015)], "satin_marble#f4f4f8", 16, caps=(False, False))
    n = len(m.v); star(m, 0, 0, .030); m.v[n:] = [(x, y * 1.6, z + .205) for x, y, z in m.v[n:]]; turned(m, .35)

def tucson(m):                                                   # a saguaro, sweated together from half-inch pipe
    def pipe(pts, r=.0165):
        m.path(pts, r, METAL, 10)
        for p in pts[1:-1]: ball(m, p, r * 1.28, 10, 6)
        a, b = Vector(pts[-2]), Vector(pts[-1]); m.tube(b - (b - a).normalized() * .012, b + (b - a).normalized() * .006, r * 1.22, METAL, n=10, caps=True)
    pipe([(0, 0, .0), (0, 0, .12), (0, 0, .235)], .020); pipe([(0, 0, .095), (-.066, 0, .095), (-.066, 0, .170)]); pipe([(0, 0, .125), (.060, 0, .125), (.060, 0, .200)])
    ring(m, 0, .044, .008, "metal", 14); [ring(m, z, .0255, .014) for z in (.088, .118)]
    c = Vector((0, -.034, .060)); m.tube((0, -.016, .060), (0, -.036, .060), .006, "metal", n=8, caps=True); w = [c + Vector((cos(tau * i / 12) * .024, 0, sin(tau * i / 12) * .024)) for i in range(13)]; m.path(w, .004, "noise#d8242c", 6)      # turns nothing on
    for i in range(3): m.tube(c, w[i * 4], .003, "noise#d8242c", n=5)

def seattle(m):                                                  # the left one
    m.loft([(0, .036, .078, 0, -.034), (.012, .038, .082, 0, -.034), (.012, .035, .079, 0, -.034)], "noise#2a2a34", 16, power=.85)
    m.loft([(.012, .036, .079, 0, -.034), (.036, .036, .078, 0, -.032), (.054, .034, .064, 0, -.018), (.074, .033, .046, 0, .004), (.110, .034, .042, 0, .010), (.160, .038, .046, 0, .010), (.212, .043, .051, 0, .008)], METAL, 16, power=.95, caps=(True, False))
    m.loft([(.204, .0445, .0525, 0, .008), (.214, .0445, .0525, 0, .008), (.214, .038, .046, 0, .008), (.150, .034, .042, 0, .010)], METAL, 16, power=.95, caps=(False, False), bowl=True); m.loft([(.176, .037, .045, 0, .008), (.177, .010, .012, 0, .008)], "satin_marble_black#5a78a0", 16)      # still some in it
    for s in (-1, 1): m.path([(s * .044, .0, .200), (s * .046, .0, .232), (s * .046, .020, .232), (s * .044, .020, .200)], .004, METAL, 6)
    m.loft([(.0, .080, .100, .010, -.030), (.003, .076, .095, .010, -.030)], "satin_marble_black#7a98b8", 18); turned(m, .75)

def tokyo(m):                                                    # wired to nothing
    m.box((0, 0, .030), (.190, .130, .060), METAL, taper=(.94, .90)); m.box((0, 0, .061), (.166, .104, .004), "noise#2a2a34"); m.loft([(.062, .020, .020, -.046, 0), (.068, .016, .016, -.046, 0), (.074, .008, .008, -.046, 0)], "noise#17171c", 12)
    m.tube((-.046, 0, .066), (-.030, 0, .158), .007, "metal", n=8); ball(m, (-.026, 0, .184), .035, 16, 12, mat="satin_marble#f03040")
    for x, y, c in ((.018, -.020, "2458c8"), (.050, -.006, "ffd23a"), (.034, .024, "1c8a48"), (.068, .026, "f4f0e6")): ring(m, .062, .0145, .005, METAL, 14, x, y); ring(m, .066, .011, .007, "noise#" + c, 14, x, y)
    for x in (-.078, .078):
        for y in (-.044, .044): ring(m, .062, .004, .003, "metal", 6, x, y)
    m.path([(.060, .064, .020), (.092, .080, .008), (.118, .040, .005), (.112, -.020, .005), (.126, -.052, .005)], .004, "noise#17171c", 6)
    m.v = [(x, y, z + max(0, y + .065) * .40 * min(1, z / .058)) for x, y, z in m.v]; turned(m, -.3)      # slanted, for the wrists

def milan(m):                                                    # from the back room of a tailor who retired
    m.loft([(.062, .046, .036), (.078, .052, .042), (.100, .050, .040), (.128, .036, .030), (.150, .043, .036), (.172, .049, .041, 0, -.003), (.192, .050, .034), (.206, .044, .026), (.214, .024, .020), (.226, .018, .018), (.240, .018, .018)], METAL, 16, power=.92)
    ring(m, .240, .021, .006, "satin_veneer", 14); ball(m, (0, 0, .254), .010, 8, 6, mat="satin_veneer")
    m.tube((0, 0, .012), (0, 0, .064), .007, "satin_veneer", n=8)
    for i in range(3): a = tau * i / 3 - pi / 2; m.path([(0, 0, .034), (cos(a) * .034, sin(a) * .034, .022), (cos(a) * .056, sin(a) * .056, .004)], .006, "satin_veneer", 6)
    y = "noise#ffd838"
    for s, low in ((-1, .098), (1, .126)):                       # the tape, still round its neck
        p = [(s * .020, .012, .218), (s * .026, -.012, .214), (s * .026, -.036, .196), (s * .026, -.046, .172), (s * .024, -.041, .148), (s * .022, -.042, low)]
        for a, b in zip(p, p[1:]): m.quad((a[0] - .006, a[1], a[2]), (b[0] - .006, b[1], b[2]), (b[0] + .006, b[1], b[2]), (a[0] + .006, a[1], a[2]), y, double=True)
    m.quad((-.020, .0125, .213), (-.020, .0125, .224), (.020, .0125, .224), (.020, .0125, .213), y, double=True); [ball(m, (x, -.044, z), .003, 6, 4, mat="noise#" + c) for x, z, c in ((-.006, .186, "e82838"), (.004, .180, "2458c8"), (-.002, .172, "f4f0e6"))]; turned(m, .3)

def melbourne(m):                                                # what you wear in spring, when they swoop
    T = Matrix.Rotation(pi + .4, 4, "Z") @ Matrix.Scale(.68, 4) @ Matrix.Translation((0, 0, .10))
    for n in ("Head", "Hat_helmet"):
        v, f = part("gus", n); v = [T @ p for p in v]
        for mat, i, uv in f: m.face([v[j] for j in i], uv, "shine_face_gus" if mat.startswith("face") else "noise#2a2a34" if mat.startswith("strap") else METAL, True)
    m.loft([(.0, .046, .046), (.012, .044, .044), (.030, .030, .032, 0, -.004), (.090, .032, .034, 0, -.008)], METAL, 14)
    for a, e in ((0, 84), (20, 52), (70, 56), (120, 50), (170, 56), (215, 50), (250, 58), (295, 54), (335, 50), (45, 24), (135, 26), (190, 20), (232, 30), (308, 30), (350, 22)):      # all of them white, but for one
        w = radians(a); d = Vector((cos(w) * cos(radians(e)), sin(w) * cos(radians(e)), sin(radians(e)))); c = Vector((0, -.004, .170)); b = c + Vector((d.x * .060, d.y * .074, d.z * .078)); q = b + d * .072 + Vector((sin(w * 7) * .020, cos(w * 5) * .020, .004)); m.path([b, b.lerp(q, .5) + Vector((0, 0, .006)), q], .0032, "noise#f4f4f8" if a else "noise#ff3a9a", 5)
    turned(m, 0, .89)

def cdmx(m):                                                     # lives in a bathtub
    def blob(c, size, mat=METAL, n=16, k=10): i = len(m.v); ball(m, (0, 0, 0), 1, n, k, mat=mat); m.v[i:] = [tuple(c[a] + p[a] * size[a] for a in range(3)) for p in m.v[i:]]
    m.loft([(-.046, .010, .012, 0, .034), (-.030, .024, .021, 0, .030), (.000, .031, .026, 0, .031), (.030, .030, .026, 0, .034), (.055, .022, .020, 0, .040)], METAL, 14, axis="x"); blob((.074, 0, .050), (.040, .055, .034)); pink = "noise#ff7a9a"
    m.loft([(-.128, .002, .008, 0, .052), (-.105, .004, .024, 0, .048), (-.070, .007, .030, 0, .042), (-.030, .012, .026, 0, .040)], METAL, 10, axis="x")      # all tail
    for s in (-1, 1):
        for y, z, l in ((.020, .030, .046), (.046, .020, .052), (.052, .000, .044)):      # what it breathes with, if it did
            a = Vector((.058, s * y, .052 + z)); d = Vector((-.55, s * (.35 + y * 14), .2 + z * 26)).normalized(); b = a + d * l; m.tube(a - d * .008, b, .0095, METAL, .0050, 7, caps=True)
            for k in (.35, .6, .85): q = a.lerp(b, k); [m.tube(q, q + (d * .4 + e).normalized() * .017, .0055, pink, .0020, 5, caps=True) for e in (Vector((-1, 0, 0)), Vector((0, 0, 1)), Vector((0, 0, -1)), Vector((.6, 0, .4)))]
            ball(m, b, .0065, 8, 6, mat=pink)
        blob((.099, s * .036, .060), (.0062, .0062, .0072), "noise#17171c", 10, 8); blob((.1035, s * .034, .063), (.0022, .0022, .0022), "noise#f4f4f8", 6, 4)
        for x in (.040, -.026): m.path([(x, s * .022, .024), (x + .008, s * .046, .016), (x + .020, s * .054, .005)], .0085, METAL, 8); [m.tube((x + .018, s * .054, .005), (x + .034, s * (.054 + e), .003), .0036, METAL, n=5, caps=True) for e in (-.010, 0, .010)]
    m.path([(.074 + .0408 * cos(a) * .985, .0555 * sin(a) * .985, .043 + .010 * (sin(a) / .55) ** 2) for a in (radians(k) for k in range(-32, 33, 8))], .0022, "noise#17171c", 5)      # pleased with itself
    turned(m, -1.0, 1.16)

def nyc(m):                                                      # he was on the windowsill anyway
    m.loft([(.070, .004, .003, 0, .078), (.052, .020, .012, 0, .080), (.026, .034, .028, 0, .078), (-.006, .042, .040, 0, .076), (-.034, .038, .044, 0, .084), (-.052, .022, .030, 0, .098)], METAL, 14, axis="y")
    m.loft([(.086, .034, .032, 0, -.032), (.112, .025, .025, 0, -.040), (.136, .018, .019, 0, -.044), (.150, .019, .020, 0, -.046)], METAL, 12); ball(m, (0, -.049, .160), .023, 12, 8)
    m.box((0, .098, .074), (.040, .076, .008), METAL, rot=Matrix.Rotation(-.10, 3, "X"))
    for s in (-1, 1):
        n = len(m.v); ball(m, (0, 0, 0), .040, 12, 6); m.v[n:] = [(s * .036 + x * .28, y * 1.75 + .022, z * .72 + .084 - y * .12) for x, y, z in m.v[n:]]; ball(m, (s * .0195, -.056, .165), .0058, 8, 6, mat="noise#ff7a28"); ball(m, (s * .0232, -.058, .1655), .0030, 6, 4, mat="noise#17171c")
        a = (s * .018, -.004, .044); b = (s * .020, -.010, .004); m.tube(a, b, .0045, "noise#e8506a", n=6)
        for t in (-.5, 0, .5, pi): m.tube(b, (b[0] + sin(t) * .026, b[1] - cos(t) * (.028 if t < 3 else .016), .003), .0036, "noise#e8506a", .002, 5, caps=True)
    m.tube((0, -.068, .158), (0, -.092, .150), .0068, "noise#5a5660", .0015, 6); ball(m, (0, -.071, .163), .0062, 8, 6, mat="noise#f4f0e6")
    for s in (-1, 1): m.quad((s * .024 - .004, -.056, .140), (0 - .004, -.078, .098), (0 + .004, -.078, .098), (s * .024 + .004, -.056, .140), "noise#2458c8", double=True)      # a bottle cap, for service
    m.tube((0, -.076, .088), (0, -.082, .088), .013, METAL, n=14, caps=True); m.tube((0, -.081, .088), (0, -.083, .088), .009, "noise#d8242c", n=12, caps=True); turned(m, .85, 1.09)

def lisbon(m):                                                   # off the top of somebody's fridge
    red = "satin_marble#e83a30"; m.loft([(.0, .046, .046), (.014, .040, .040), (.030, .016, .016), (.050, .012, .014)], METAL, 14)
    m.loft([(-.060, .010, .012, 0, .122), (-.046, .026, .032, 0, .108), (-.016, .036, .042, 0, .092), (.018, .032, .036, 0, .094), (.044, .018, .022, 0, .112), (.060, .008, .012, 0, .128)], METAL, 14, axis="y")
    m.loft([(.112, .026, .026, 0, -.040), (.140, .019, .020, 0, -.048), (.168, .015, .016, 0, -.050), (.182, .017, .018, 0, -.052)], METAL, 12); ball(m, (0, -.054, .190), .019, 12, 8); m.tube((0, -.068, .190), (0, -.094, .183), .008, "noise#ffc83a", .001, 6)
    for i, (y, z, r) in enumerate(((-.066, .208, .010), (-.054, .216, .013), (-.040, .214, .012), (-.030, .204, .009))): n = len(m.v); ball(m, (0, 0, 0), r, 8, 6, 1.5, red); m.v[n:] = [(x * .5, a + y, b + z) for x, a, b in m.v[n:]]
    for s in (-1, 1): ball(m, (s * .006, -.070, .170), .008, 8, 6, 1.6, red); ball(m, (s * .017, -.060, .194), .0045, 6, 4, mat="noise#17171c")
    for i in range(6):                                           # the tail: feathers in a fan, each over and down
        a = .25 + i * .24; w = .010; p = [Vector((0, .046, .118)) + Vector(((i - 2.5) * .0035 * t * 3, cos(a) * .085 * t + .020 * t * t, sin(a) * .115 * t - .045 * t * t * (1.5 - a * .5))) for t in (0, .35, .7, 1)]
        for q, z, r in zip(p, p[1:], (.009, .011, .009)): m.tube(q, z, r, METAL if i % 2 else red, {.009: .011}.get(r, .008), 7, caps=True)
    for s in (-1, 1): n = len(m.v); ball(m, (0, 0, 0), .034, 12, 6); m.v[n:] = [(s * .032 + x * .28, y * 1.35 + .008, z * .75 + .100) for x, y, z in m.v[n:]]; [ball(m, (s * .042, .000 + t * .018, .104 - abs(t) * .008), .0055, 6, 4, mat=red) for t in (-1, 0, 1)]
    turned(m, .90, .90)

def pittsburgh(m):                                               # welded together on a lunch break
    def bolt(a, b, r=.0085): a, b = Vector(a), Vector(b); d = (b - a).normalized(); m.tube(a, b, r, METAL, n=8, caps=True); m.tube(b - d * .012, b, r * 1.75, METAL, n=6, caps=True); [m.tube(a + d * t, a + d * (t + .0015), r * 1.14, "metal", n=8, caps=True) for t in (.012, .016, .020, .024)]
    nut = lambda z, r, h, mat=METAL: m.tube((0, 0, z), (0, 0, z + h), r, mat, n=6, caps=True)
    for s in (-1, 1): bolt((s * .012, 0, .088), (s * .030, 0, .006), .0095); m.tube((s * .032, -.012, 0), (s * .032, -.012, .012), .024, METAL, n=6, caps=True)
    nut(.082, .030, .022); ring(m, .104, .034, .005, "metal", 16); nut(.109, .036, .028); ring(m, .137, .040, .005, "metal", 16); nut(.142, .032, .018); m.tube((0, 0, .160), (0, 0, .176), .010, METAL, n=8); ball(m, (0, 0, .197), .026, 14, 10); m.tube((0, 0, .214), (0, 0, .226), .022, METAL, n=6, caps=True)
    for s in (-1, 1): m.tube((s * .010, -.021, .201), (s * .010, -.029, .201), .0068, "metal", n=6, caps=True); m.tube((s * .010, -.028, .201), (s * .010, -.030, .201), .0030, "noise#17171c", n=6, caps=True); ball(m, (s * .034, 0, .148), .011, 8, 6)
    bolt((-.034, 0, .148), (-.074, -.006, .116)); bolt((.034, 0, .148), (.083, -.010, .176)); m.path([(-.012, -.024, .188), (0, -.026, .184), (.012, -.024, .188)], .0022, "noise#17171c", 5)
    a, b = Vector((.076, -.014, .130)), Vector((.076, -.014, .218)); m.tube(a, b, .0075, "metal", n=6, caps=True, flat=.6)      # his wrench
    for s in (-1, 1): m.tube(b, b + Vector((s * .013, 0, .013)), .0075, "metal", n=6, caps=True); m.tube(b + Vector((s * .013, 0, .010)), b + Vector((s * .010, 0, .028)), .0065, "metal", n=6, caps=True)
    m.tube(a - Vector((0, .005, .004)), a + Vector((0, .005, -.004)), .014, "metal", n=12, caps=True); turned(m, .25)

def hongkong(m):                                                 # a wind-up tram, two decks tall and hardly wider than its driver
    X, Y, dark, trim = .064, .0265, "noise#1c2030", "satin_marble#f4ead0"; red = "satin_marble#e83a30"
    for x in (-.030, .030):                                      # two axles, close together
        for s in (-1, 1): m.tube((x, s * .0170, .011), (x, s * .0235, .011), .011, "noise#2a2830", n=12, caps=True); m.tube((x, s * .0235, .011), (x, s * .0245, .011), .0052, METAL, n=10, caps=True)
    m.box((0, 0, .016), (.090, .030, .010), "noise#2a2830")
    def deck(z, h, long, win):                                   # sides, a row of windows, and round ends
        m.loft([(z, long, Y), (z + h, long, Y)], METAL, 20, power=.38, smooth=False); m.loft([(z + win, long + .0007, Y + .0007), (z + win + .022, long + .0007, Y + .0007)], dark, 20, power=.38, smooth=False)
        for i in range(6): [m.box((-long * .80 + long * 1.60 * i / 5, s * (Y + .0002), z + win + .011), (.0050, .0032, .0230), METAL) for s in (-1, 1)]
        for s in (-1, 1): [m.box((s * (long + .0002), y, z + win + .011), (.0032, .0045, .0230), METAL) for y in (-.0125, .0125)]
    deck(.020, .052, X, .023); m.loft([(.072, X + .0024, Y + .0022), (.077, X + .0024, Y + .0022)], trim, 20, power=.38, smooth=False); deck(.077, .046, X - .001, .016)
    m.loft([(.123, X + .003, Y + .003), (.127, X + .003, Y + .003), (.133, X - .006, Y - .007)], METAL, 20, power=.38, smooth=False)
    m.box((0, 0, .1365), (.052, .020, .007), METAL); m.path([(.012, 0, .139), (-.020, 0, .163), (.018, 0, .182)], .0022, "metal", 6); m.tube((.018, -.020, .182), (.018, .020, .182), .0024, "metal", n=6, caps=True)      # what it would run on
    m.box((0, -Y - .0012, .0325), (.086, .0014, .0040), red); m.box((0, Y + .0012, .0325), (.086, .0014, .0040), red); m.box((X + .0018, 0, .0850), (.0020, .026, .0090), "noise#f4f0e6"); m.box((X + .0030, 0, .0850), (.0010, .018, .0040), dark)      # where it says it goes
    for y in (-.014, .014): m.tube((X, y, .0320), (X + .0045, y, .0320), .0038, "headlight#fff0c0", n=10, caps=True)
    m.loft([(.0400, .0105, .0105, X + .010, 0), (.0430, .0095, .0095, X + .010, 0), (.0490, .0060, .0060, X + .010, 0), (.0510, .0012, .0012, X + .010, 0)], red, 12); m.box((X + .005, 0, .0395), (.022, .006, .0020), "metal")      # ding, and ding
    a, b = Vector((-.012, -Y, .053)), Vector((-.012, -Y - .020, .053)); m.tube(a, b, .0032, "metal", n=8, caps=True)      # the key
    for s in (-1, 1): m.path([b + Vector((sin(t) * .0085 * s + s * .0085, 0, cos(t) * .0085)) for t in (tau * i / 10 for i in range(11))], .0026, "metal", 6)
    turned(m, .62, 1.04)

def dog(m, y=0):
    m.loft([(.000, .036, .046, 0, .034), (.030, .040, .046, 0, .030), (.070, .034, .036, 0, .010), (.110, .029, .031, 0, -.012), (.138, .022, .023, 0, -.020)], METAL, 14); c = Vector((0, -.032, .164))
    ball(m, c, .031, 14, 8); m.loft([(-.092, .008, .008, 0, .154), (-.082, .014, .014, 0, .154), (-.056, .017, .017, 0, .158), (-.036, .022, .022, 0, .162)], METAL, 12, axis="y")

def valparaiso(m):                                               # best in some show
    dog(m); c = Vector((0, -.032, .164)); ball(m, (0, -.094, .159), .0075, 8, 6, mat="noise#17171c"); m.path([(-.008, -.078, .142), (0, -.090, .143), (.008, -.078, .142)], .0022, "noise#17171c", 4)
    for s in (-1, 1):
        ball(m, c + Vector((s * .0135, -.0265, .008)), .0045, 6, 4, mat="noise#17171c"); m.path([(s * .024, -.022, .136), (s * .020, -.034, .070), (s * .020, -.036, .010)], .0115, METAL, 8); ball(m, (s * .020, -.044, .009), .0125, 8, 6)      # sitting up straight, for the judge
        ball(m, (s * .034, .010, .026), .026, 10, 8, .95); m.tube((s * .040, .0, .008), (s * .042, -.026, .007), .0095, METAL, n=8, caps=True)
        e = Vector((s * .024, -.022, .188)); m.path([e, e + Vector((s * .014, -.002, .010)), e + Vector((s * (.024 if s < 0 else .020), -.010, -.012 if s < 0 else .026))], .0095, METAL, 7)      # one up, one down
    m.path([(0, .072, .010), (.024, .090, .018), (.044, .084, .042), (.040, .076, .062)], .0085, METAL, 7); red = "satin_marble#e84838"
    m.loft([(.124, .031, .033, 0, -.016), (.134, .032, .034, 0, -.018), (.142, .027, .028, 0, -.020)], red, 14, caps=(False, False)); m.face([(-.022, -.048, .130), (.004, -.054, .094), (.026, -.046, .130)], [(0, 1), (.5, 0), (1, 1)], red); turned(m, .7, 1.14)

def rome(m):                                                     # fourth place would have been fine too
    n = 16; stone = "satin_marble#f0e2cc"
    m.loft([(0, .060, .060), (.012, .060, .060), (.018, .052, .052)], stone, n); m.loft([(z, .050, .050) for z in (.016, .078)], stone, n)
    for i in range(12): a = tau * i / 12; m.tube((cos(a) * .049, sin(a) * .049, .018), (cos(a) * .049, sin(a) * .049, .070 + .008 * (i % 3)), .0072, stone, n=6, caps=True)      # fluted, and broken off
    k = len(m.v); m.loft([(-.056, .020, .018, 0, .020), (-.036, .029, .027, 0, .026), (.004, .029, .029, 0, .028), (.034, .025, .025, 0, .026), (.050, .016, .016, 0, .026)], METAL, 14, axis="x"); c = Vector((.052, -.006, .038)); ball(m, c, .0235, 14, 8, .92)      # asleep
    for s in (-1, 1):
        e = c + Vector((.002, s * .0135, .014)); m.tube(e, e + Vector((0, s * .005, .019)), .0085, METAL, .0008, 5); m.path([c + Vector((.0215 - t * t * .00025 * 4, s * (.0065 + t * .0022), .004 - .0012 * (4 - t * t) * .8)) for t in (-2, -1, 0, 1, 2)], .0014, "noise#17171c", 4)
        m.path([(.030, s * .020, .014), (.056, s * .020, .006), (.076, s * .015, .005)], .0080, METAL, 7)
    ball(m, c + Vector((.0235, 0, -.003)), .0035, 6, 4, mat="noise#ff8a9a"); ball(m, (-.034, -.018, .020), .021, 10, 8); m.path([(-.052, 0, .012), (-.066, -.022, .006), (-.058, -.050, -.002), (-.048, -.060, -.026), (-.054, -.062, -.046)], .0072, METAL, 7)
    m.v[k:] = [(x * 1.06, y * 1.06, z * 1.06 + .078) for x, y, z in m.v[k:]]; turned(m, -.35, 1.22)


# ------------------------------------------------------------ people
TALL = .235

def sf(m):                                                       # good form
    p = Person("walker", "tee work lowtop", (.72, .10, 0), (-.5, 0), (((0, .85, -.5), (0, -.2, -1)), ((-.10, -.5, -.85), (-.25, -.9, -.35), (0, .5, -.85))), (((-1, -.35, .25), (-1, -.3, .1)), ((.05, .45, -.9), (0, .75, -.6))))
    def held(g):
        c = p.hand(1, -.17); ball(g, c, .110, 16, 10); [g.tube(c + d * .104, c + d * .1115, .012, "noise#17171c", n=6, caps=True) for d in (Vector((.45, .35, .82)).normalized(), Vector((.25, .55, .80)).normalized(), Vector((.62, .60, .5)).normalized())]
    p.put(m, TALL, .95, extra=held); stood(m, .040)

def montreal(m):
    p = Person("vik", "hoodie work lowtop", (.62, 0, .10), (-.45, .1), (("to", (-.24, .16, -.76), (-.2, 1, .1)), ("to", (.25, -.24, -.76), (.3, 1, .1))), (("to", (-.08, .46, .12), (-1, 0, -.2)), ("to", (.12, .62, -.18), (1, -.4, 0))), "helmet_hairnet")
    def held(g):
        a, b = p.hand(0), p.hand(1); d = (b - a).normalized(); ice = min(q[2] for t, *_ in p.cast for q in t) - .05; e = a + d * ((a.z - ice - .04) / -d.z); g.tube(a - d * .10, e, .020, "satin_veneer", n=6, caps=True, flat=.7); f = Vector((d.x * .4, .9, 0)).normalized(); g.tube(e, e + f * .26, .034, "satin_veneer", .028, 6, caps=True, flat=.45); g.tube(e + f * .06, e + f * .20, .036, "noise#17171c", .032, 6, flat=.5)
        c = e + f * .36; g.tube((c.x, c.y, ice), (c.x, c.y, ice + .035), .055, "noise#17171c", n=14, caps=True); g.tube((c.x * .25, c.y * .25, ice - .03), (c.x * .25, c.y * .25, ice), .74, "satin_marble#dcecf8", n=20, caps=True)
        for T in p.ankle: g.box(T @ Vector((0, .04, -.125)), (.014, .30, .05), "metal", rot=T.to_3x3())
    p.put(m, TALL, .80, extra=held); stood(m, .044)

def barcelona(m):
    p = Person("sol", "tee runner lowtop", (-.12, -.12, .15), (.25, 0), (((-.10, .10, -1), (-.02, -.28, -1)), ((.12, .80, -.62), (0, .90, -.38), (0, .8, .55))), (((-.9, .35, -.35), (-.6, .8, .1)), ((.7, -.7, -.35), (.6, -.5, -.6))))
    def held(g):
        c = p.ankle[1] @ Vector((0, .27, .02)); ball(g, c, .112, 14, 10); from_ = Vector((0, .10, min(q[2] for t, *_ in p.cast for q in t))); g.path([from_ + Vector((0, -.05, .012)), from_ + Vector((c.x * .6, c.y * .72, .012)), c - Vector((0, 0, .08))], .017, "shine_gold", 6)
        for i in range(7): a = i * 2.4; d = Vector((cos(a) * sin(.5 + i * .4), sin(a) * sin(.5 + i * .4), cos(.5 + i * .4))); g.tube(c + d * .104, c + d * .1135, .030, "noise#2a2a34", n=5, caps=True)
    p.put(m, TALL, .85, extra=held); stood(m)

def london(m):                                                   # one eye shut
    p = Person("gus", "surplus work slipon_deck", (.16, 0, -.25), (.02, .15), (((-.10, -.18, -1), (-.06, -.30, -1)), ((.06, .30, -1), (.02, -.02, -1))), (((-.45, -.35, -.85), (.55, .55, -.35)), ((.12, .95, .16), (-.18, .05, 1))), "cap")
    def held(g): c = p.hand(1, -.10); d = Vector((-.05, 1, .10)).normalized(); g.tube(c - d * .10, c + d * .07, .013, METAL, n=6, caps=True); g.tube(c + d * .07, c + d * .16, .008, "metal", .002, 5); [g.quad(c - d * .10 + u * .0, c - d * .18 + u * .05, c - d * .24 + u * .05, c - d * .16, "noise#d8242c", double=True) for u in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 0, 1)), Vector((0, 0, -1)))]
    p.put(m, TALL * 1.04, -.75, extra=held); stood(m)

def bogota(m):                                                   # five wheels, no brakes
    p = Person("odarka", "jersey lycra lowtop", (1.12, 0, .05), (-.95, 0), (((-.05, .80, -.62), (-.02, -.45, -.90)), ((.42, -.30, -.85), (.55, -.62, -.55), (.35, .85, -.30))), (((-.35, -.75, .15), (.75, -.25, .25)), ((.55, .35, -.70), (.20, .95, -.10))), "helmet")
    def held(g):
        for T in p.ankle:
            R = T.to_3x3(); g.box(T @ Vector((0, .05, -.112)), (.022, .30, .028), "metal", rot=R)
            for k in range(4): c = T @ Vector((0, -.06 + k * .075, -.148)); x = R @ Vector((.014, 0, 0)); g.tube(c - x, c + x, .036, "noise#ff3a5a", n=10, caps=True)
    p.put(m, TALL * 1.12, 1.0, extra=held); stood(m)

def jakarta(m):                                                  # that is a sport, and a fast one
    p = Person("vik", "tee runner lowtop", (-.22, -.22, .55), (-.40, -.35), (((-.18, .55, -.80), (-.10, -.60, -.75), (0, .75, -.65)), ((.22, -.25, -1), (.12, -.95, -.35), (0, .3, -.95))), (((-.75, .55, .55), (-.35, .45, .85)), ((.45, -.35, .85), (.10, -.55, .65))))
    def held(g):
        W = p.wrist[1]; a = p.hand(1, -.06); d = Vector((.10, -.35, 1)).normalized(); n = Vector((0, 1, .35)).normalized(); x = d.cross(n).normalized(); c = a + d * .48; g.tube(a - d * .06, a + d * .10, .022, "noise#2458c8", n=6, caps=True); g.tube(a + d * .08, a + d * .36, .013, METAL, n=6)
        o = [c + x * cos(tau * i / 14) * .110 + d * sin(tau * i / 14) * .135 for i in range(15)]; g.path(o, .015, METAL, 6)
        for t in (-.066, -.022, .022, .066): h = .135 * (1 - (t / .11) ** 2) ** .5; g.tube(c + x * t - d * h, c + x * t + d * h, .0050, "noise#f4f4f8", n=4); w = .110 * (1 - (t / .135) ** 2) ** .5; g.tube(c + d * t * 1.2 - x * w, c + d * t * 1.2 + x * w, .0050, "noise#f4f4f8", n=4)
        f = min((T.translation for T in p.ankle), key=lambda q: q.z); g.tube((f.x * .4, f.y * .3, f.z - .46), f - Vector((0, 0, .02)), .034, METAL, .020, 8, caps=True)      # airborne, more or less
        s = c + Vector((-.10, .40, .10)); e = Vector((.1, .8, .55)).normalized(); ball(g, s, .032, 8, 6, mat="noise#f4f0e6"); g.tube(s, s - e * .12, .024, "noise#f4f4f8", .060, 8, caps=True); g.path([c + d * .13, c + Vector((-.05, .24, .20)), s], .008, METAL, 5)
    p.put(m, TALL * .88, .60, extra=held); stood(m)

def paris(m):                                                    # a side kick
    p = Person("mina", "wind work slipon_deck", (.02, .60, .25), (.05, .55), (((-.90, .10, .40), (-.95, .10, .42), (-.35, .5, .75)), ((.12, .05, -1), (.02, -.10, -1), (.8, .6, 0))), (((-.35, .55, -.75), (-.15, .65, .75)), ((.55, .35, -.75), (-.65, .75, .35))))
    def gi(g):
        S = p.spine; b = lambda *q: S @ Vector(q); z = .075; w = [b(cos(tau * i / 16) * .172, sin(tau * i / 16) * .128, z) for i in range(17)]; g.path(w, .021, "noise#17171c", 6)
        for s in (-1, 1): g.path([b(s * .01, .135, z), b(s * .055, .150, z - .10), b(s * .075, .150, z - .19)], .017, "noise#17171c", 6)
        for s in (-1, 1): p.melted.path([b(s * .062, .030, .505), b(s * .050, .098, .43), b(s * -.012, .128, .30), b(s * -.070, .125, .14)], .017, METAL, 6)      # crossed over the chest
        p.melted.loft([(-.085, .190, .150), (.06, .172, .132)], METAL, 14); k = len(p.melted.v) - 0; n0 = k - 14 * 4 - 28; p.melted.v[n0:] = [tuple(S @ Vector(q)) for q in p.melted.v[n0:]]
    p.put(m, TALL, .10, extra=gi); stood(m)

def warsaw(m):                                                   # all the way up
    p = Person("odarka", "tee runner lowtop", (-.14, 0, .10), (-.75, 0), (((-.10, -.05, -1), (-.05, -.50, -.90), (0, .50, -.85)), ((.12, .28, -1), (.05, -.55, -.85), (0, .55, -.85))), (((-.30, .30, .95), (.12, .25, 1)), ((.30, .30, .95), (-.12, .25, 1))), None, ("open", "open"))
    def held(g):
        c = (p.hand(0, -.16) + p.hand(1, -.16)) / 2 + Vector((0, .05, .105)); ball(g, c, .125, 16, 10); R = Matrix.Rotation(.5, 3, "X")
        for ax in range(3): g.path([c + R @ Vector([(cos(t) * .1255, sin(t) * .1255, 0), (0, cos(t) * .1255, sin(t) * .1255), (sin(t) * .1255, 0, cos(t) * .1255)][ax]) for t in (tau * i / 16 for i in range(17))], .0045, "noise#5a5048", 4, False)
        f = min((T.translation for T in p.ankle), key=lambda q: q.z); g.tube((f.x * .4, f.y * .3, f.z - .40), f - Vector((0, 0, .02)), .034, METAL, .020, 8, caps=True)
    p.put(m, TALL * .96, .55, extra=held); stood(m)

def kigali(m):                                                   # at last, one with a bike
    R, B = .335, -.60; rear, front, bb = Vector((0, -.42, B)), Vector((0, .58, B)), Vector((0, .0, B - .04)); seat, head = Vector((0, -.14, -.16)), Vector((0, .42, -.06))
    pedal = lambda s: bb + Vector((s * .10, s * -.02, s * -.165))
    p = Person("gus", "jersey lycra lowtop", (.10, 0, 0), (-.25, .1), tuple(("to", pedal(s) + Vector((s * .02, -.09, .115)), (s * .1, 1, .3)) for s in (-1, 1)), (((-.85, .05, .60), (-.40, .10, 1)), ((.85, .05, .60), (.40, .10, 1))), "helmet")
    def bike(g):
        for w in (rear, front): g.path([w + Vector((0, cos(tau * i / 20) * R, sin(tau * i / 20) * R)) for i in range(21)], .021, "noise#2a2a34", 6, False); [g.tube(w, w + Vector((0, cos(tau * i / 7), sin(tau * i / 7))) * R, .006, "metal", n=4) for i in range(7)]; g.tube(w - Vector((.04, 0, 0)), w + Vector((.04, 0, 0)), .026, METAL, n=8, caps=True)
        for a, b, r in ((bb, seat, .022), (bb, head - Vector((0, -.02, .10)), .025), (seat - Vector((0, 0, .05)), head, .022), (rear, bb, .014), (rear, seat - Vector((0, 0, .05)), .013), (head, front, .018), (head, head + Vector((0, .03, .06)), .018)): g.tube(a, b, r, METAL, n=8, caps=True)
        h = head + Vector((0, .05, .07)); g.path([h + Vector((s * x, y, z)) for s in (-1, 1) for x, y, z in (((.19, .02, -.12), (.19, .11, -.10), (.19, .10, 0), (.19, 0, 0), (0, 0, 0)) if s < 0 else ((0, 0, 0), (.19, 0, 0), (.19, .10, 0), (.19, .11, -.10), (.19, .02, -.12)))], .015, METAL, 6); g.box(seat + Vector((0, .02, .03)), (.09, .25, .04), "noise#2a2a34")
        g.tube(bb - Vector((.06, 0, 0)), bb + Vector((.06, 0, 0)), .075, METAL, n=14, caps=True)
        for s in (-1, 1): g.tube(bb + Vector((s * .06, 0, 0)), pedal(s), .014, "metal", n=6, caps=True); g.box(pedal(s) + Vector((s * .03, 0, 0)), (.09, .07, .02), "metal")
        for w in (rear, front): g.tube(w - Vector((0, 0, R + .06)), w - Vector((0, 0, R - .01)), .020, METAL, n=6, caps=True)
        g.box((0, .08, B - R - .06), (.16, 1.30, .05), METAL)
    p.put(m, TALL * .98, 1.05, extra=bike); stood(m, .050)

def seoul(m):                                                    # this way up
    p = Person("gus", "hoodie cargo hitop", (0, 0, 0), (-.25, .3), (((-.75, .55, -.35), (-.55, -.75, -.35), (.2, .4, -.9)), ((.45, .30, -.95), (.75, -.20, -.65), (.5, .7, -.5))), (((-.55, .35, .75), (-.05, .10, 1)), ((.85, .30, .35), (-.45, .55, .70))), "beanie", ("open", ""))
    T = Matrix.Rotation(2.72, 4, "Y") @ Matrix.Rotation(-.22, 4, "X")
    p.cast = [([T @ q for q in v], *f) for v, *f in p.cast]; p.head = [([T @ q for q in v], f) for v, f in p.head]; p.put(m, TALL * 1.02, .25); stood(m, .044)

def la(m):                                                       # landed it, once
    p = Person("sol", "tee cutoffs lowtop_hall", (.50, 0, -.35), (-.10, .85), (("to", (-.30, .06, -.60), (-.75, .75, .1)), ("to", (.32, -.02, -.60), (.75, .75, .1))), (((-1, .05, .15), (-.90, .25, .35)), ((1, -.10, .20), (.80, -.05, .60))), "cap", ("open", "open"))
    def board(g):
        z = min(q[2] for t, *_ in p.cast for q in t) - .012; prof = [(-.50, .070), (-.40, .010), (-.30, 0), (.30, 0), (.40, .010), (.50, .070)]
        for (a, za), (b, zb) in zip(prof, prof[1:]):
            wa, wb = (.105 if abs(t) < .45 else .060 for t in (a, b)); q = [Vector((a, -wa + .03, z + za)), Vector((b, -wb + .03, z + zb)), Vector((b, wb + .03, z + zb)), Vector((a, wa + .03, z + za))]; g.quad(*q, "noise#2a2a34"); u = [v - Vector((0, 0, .026)) for v in q]; g.quad(*u[::-1], METAL); g.quad(u[0], u[1], q[1], q[0], METAL); g.quad(u[2], u[3], q[3], q[2], METAL)
        for x in (-.28, .28): g.box((x, .03, z - .045), (.05, .15, .035), "metal"); [g.tube((x, .03 + s * .075, z - .072), (x, .03 + s * .120, z - .072), .036, "noise#f4f0e6", n=10, caps=True) for s in (-1, 1)]
    p.put(m, TALL * 1.08, .35, extra=board); stood(m)


def trophies():
    reset(); bases()
    for i, city in enumerate(PLAQUES):
        m = Mesh(); globals()[city](m); m.build("Top_" + city); u, v = i % 4 / 4, 1 - i // 4 / 6
        m = Mesh(); y, z = -FRONT - .0015, .047; m.quad((-.070, y, z - .029), (.070, y, z - .029), (.070, y, z + .029), (-.070, y, z + .029), "plaques", (u, v - 1 / 6, u + .25, v)); m.build("Plaque_" + city)
    export("trophies")
