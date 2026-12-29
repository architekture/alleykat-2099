"""The three trophies, as sold by the shop next to the dry cleaner: a sprayed plastic somebody on a column on a block. Called from build_models.py. Fronts face -Y, and scripts/trophy.gd puts the sticker on."""
from math import sin, cos, pi, tau
from mathutils import Vector
from meshlib import Mesh, reset, export

METAL = ["shine_gold"]                                           # what the one being made is sprayed with: first gold, second silver, third bronze


def ball(m, c, r, n=10, k=6, tall=1.0):
    mat = METAL[0]; c = Vector(c); P = lambda i, j: c + Vector((sin(pi * j / k) * cos(tau * i / n), sin(pi * j / k) * sin(tau * i / n), -cos(pi * j / k) * tall)) * r
    for i in range(n):
        for j in range(k):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; t = [(i / n, j / k), ((i + 1) / n, j / k), ((i + 1) / n, (j + 1) / k), (i / n, (j + 1) / k)]
            if j == 0: q.pop(1); t.pop(1)
            elif j == k - 1: q.pop(2); t.pop(2)
            m.face(q, t, mat, True)


class Figure:
    """Somebody one unit tall, standing at z and made k times as big. x: to their left as you look at them, so on your right."""
    def __init__(self, m, z, k): self.m, self.k, self.o = m, k, Vector((0, 0, z))
    def at(self, p): return self.o + Vector(p) * self.k
    def limb(self, *pts):                                       # (x, y, z, radius) from joint to joint, round at each
        for a, b in zip(pts, pts[1:]): self.m.tube(self.at(a[:3]), self.at(b[:3]), a[3] * self.k, METAL[0], b[3] * self.k, 8, caps=True)
        for p in pts[1:-1]: ball(self.m, self.at(p[:3]), p[3] * self.k * .98, n=8, k=4)
    def ball(self, p, r, tall=1.0, n=10): ball(self.m, self.at(p), r * self.k, n, 6, tall)
    def shoe(self, p, d, size=.13):                             # heel at p, pointing along d
        d = Vector(d).normalized(); a = Vector(p); self.m.tube(self.at(a - d * .03), self.at(a + d * size), .038 * self.k, METAL[0], .026 * self.k, 7, caps=True)
    def head(self, p, hair=.012):
        self.ball(p, .074, 1.15); x, y, z = p; self.ball((x, y + .014, z + .022), .074 + hair, 1.0); self.m.box(self.at((x, y - .078, z - .008)), (.016 * self.k, .02 * self.k, .026 * self.k), METAL[0])


def plinth(m, w, d, h, mat, z=0, chip=None):
    """A block with a metal plate on it. chip: the corner that hit the floor, (-1 or 1, -1 or 1)."""
    m.box((0, 0, z + h / 2), (w, d, h), mat); m.box((0, 0, z + h + .003), (w * .84, d * .84, .006), METAL[0])
    if chip:
        x, y = chip[0] * (w / 2 + .0008), chip[1] * (d / 2 + .0008); t = z + h + .0008; c = "noise#cfc8bc"      # what is under the print
        for p in ([(x, y, t), (x - chip[0] * .024, y, t), (x, y, t - .020)], [(x, y, t), (x, y - chip[1] * .017, t), (x, y, t - .020)], [(x, y, t), (x - chip[0] * .024, y, t), (x, y - chip[1] * .017, t)]):
            m.face(p, [(0, 0), (1, 0), (0, 1)], c); m.face([tuple(Vector(q) - Vector((chip[0], chip[1], 1)) * .0003) for q in p[::-1]], [(0, 0), (1, 0), (0, 1)], c)


def tag(m, x, y, z, r=.019):                                    # what it cost
    m.quad((x - r, y, z - r * .8), (x + r * .9, y, z - r), (x + r, y, z + r * .8), (x - r * .9, y, z + r), "pricetag")


def star(m, x, z, r=.017):                                      # on a stalk, at the corner of a tier
    m.tube((x, 0, z), (x, 0, z + .018), .0035, METAL[0], n=6); c = z + .018 + r; p = [(x + sin(tau * i / 10) * r * (1 if i % 2 == 0 else .45), 0, c + cos(tau * i / 10) * r * (1 if i % 2 == 0 else .45)) for i in range(10)]
    for i in range(10):
        a, b = p[i], p[(i + 1) % 10]; m.face([b, a, (x, -.006, c)], [(0, 0), (1, 0), (.5, 1)], METAL[0]); m.face([a, b, (x, .006, c)], [(0, 0), (1, 0), (.5, 1)], METAL[0])


def column(m, z, h, r, tint, x=0):
    m.tube((x, 0, z), (x, 0, z + h), r, "oil_prism#" + tint, n=12, uv=(0, 0, 2, h * 45))
    for y in (z, z + h): m.tube((x, 0, y - .004), (x, 0, y + .004), r * 1.35, METAL[0], n=12, caps=True)


def cap(m, z, r):                                               # what the figure screws into
    m.tube((0, 0, z), (0, 0, z + .010), r, METAL[0], r * .8, 12, caps=True); m.tube((0, 0, z + .010), (0, 0, z + .020), r * .55, METAL[0], r * .7, 12, caps=True); return z + .020


def plaque(m, name, d, z, w=.140, h=.058):
    y = -d / 2 - .0015; m.quad((-w / 2, y, z - h / 2), (w / 2, y, z - h / 2), (w / 2, y, z + h / 2), (-w / 2, y, z + h / 2), name)


def trophies():
    reset()
    m = Mesh(); plinth(m, .230, .120, .092, "satin_marble", chip=(1, -1)); plaque(m, "plaque_1", .120, .047); tag(m, .092, -.0612, .024)      # first: a side kick, three storeys up
    for x in (-.074, .074): column(m, .102, .100, .017, "e02838", x)
    m.tube((0, 0, .098), (0, 0, .106), .022, METAL[0], .012, 10); m.tube((0, 0, .106), (0, 0, .135), .006, METAL[0], n=8); m.loft([(.135, .008, .008), (.150, .021, .021), (.172, .026, .026), (.180, .024, .024)], METAL[0], 12)      # a cup nobody could drink from
    for s in (-1, 1): m.path([(s * .023, 0, .172), (s * .038, 0, .168), (s * .036, 0, .154), (s * .019, 0, .148)], .003, METAL[0], 5)
    plinth(m, .200, .080, .026, "satin_marble", .206); star(m, -.080, .238); m.tube((.080, 0, .238), (.080, 0, .247), .0025, "metal", n=5, caps=True)      # there used to be two
    column(m, .242, .085, .021, "e02838"); m.tube((0, 0, .290), (0, 0, .303), .0214, "noise#b8b4ac", n=12)                                              # the tape has let go here
    f = Figure(m, cap(m, .331, .034), .190)
    f.limb((-.08, 0, .52, .070), (-.14, -.03, .27, .058), (-.10, 0, .05, .040)); f.shoe((-.10, .02, .03), (-.3, -1, 0))
    f.limb((.00, 0, .53, .074), (.24, -.01, .64, .060), (.47, 0, .75, .042)); f.shoe((.49, .0, .74), (-.1, -.1, 1), .11)
    f.limb((-.05, 0, .50, .100), (-.12, 0, .66, .090), (-.18, 0, .80, .100), (-.21, 0, .86, .040)); f.m.tube(f.at((-.03, 0, .43)), f.at((-.08, 0, .58)), .135 * f.k, METAL[0], .092 * f.k, 9)
    f.m.tube(f.at((-.075, 0, .565)), f.at((-.09, 0, .60)), .107 * f.k, METAL[0], n=9, caps=True); f.limb((-.06, -.10, .58, .017), (-.02, -.14, .42, .015)); f.limb((-.08, -.10, .58, .017), (-.12, -.15, .43, .015))
    f.limb((-.11, -.05, .81, .050), (.03, -.10, .72, .040), (.12, -.10, .84, .036)); f.ball((.13, -.10, .86), .045)
    f.limb((-.27, 0, .81, .050), (-.38, -.06, .68, .040), (-.27, -.14, .72, .036)); f.ball((-.25, -.15, .73), .045); f.head((-.235, -.01, .955)); m.build("Trophy1")

    METAL[0] = "shine_silver"; m = Mesh(); plinth(m, .205, .110, .090, "satin_marble_black", chip=(-1, -1)); plaque(m, "plaque_2", .110, .047); tag(m, .082, -.0562, .022)      # second: about to put it over the bar
    plinth(m, .130, .072, .024, "satin_marble", .096); column(m, .130, .095, .021, "2a68e8")
    f = Figure(m, cap(m, .229, .034), .185)
    f.limb((-.06, 0, .50, .072), (-.06, -.05, .27, .055), (-.09, 0, .05, .040)); f.shoe((-.09, .03, .03), (.25, -1, 0))
    f.limb((.05, 0, .50, .072), (.19, -.05, .32, .056), (.34, -.09, .15, .040)); f.shoe((.33, -.09, .13), (1, -.25, .2)); f.ball((.56, -.13, .13), .092)
    for a, b in (((-.06, 0, .52), (-.06, -.04, .34)), ((.05, 0, .52), (.15, -.04, .37))): f.m.tube(f.at(a), f.at(b), .080 * f.k, METAL[0], .088 * f.k, 8, caps=True)
    f.limb((0, 0, .50, .098), (-.03, 0, .64, .092), (-.06, 0, .80, .100), (-.07, 0, .87, .040)); f.head((-.075, -.01, .955), .018)
    f.limb((-.15, 0, .82, .046), (-.31, .03, .74, .038), (-.42, -.04, .86, .030)); f.ball((-.44, -.05, .88), .036); f.limb((.03, 0, .82, .046), (.17, .06, .71, .038), (.30, .05, .64, .030)); f.ball((.32, .05, .63), .036)
    m.tube(f.at((.56, -.13, -.02)), f.at((.56, -.13, .05)), .012 * f.k, METAL[0], n=5); m.tube((0, -.004, f.o.z - .004), f.at((.56, -.13, -.02)), .006, METAL[0], .004, 6, caps=True); m.build("Trophy2")

    METAL[0] = "shine_bronze"; m = Mesh(); plinth(m, .225, .125, .088, "satin_veneer", chip=(1, -1)); plaque(m, "plaque_3", .125, .046); tag(m, .092, -.0637, .022)      # third: no column, but good form
    plinth(m, .150, .085, .024, "satin_veneer", .094)
    f = Figure(m, cap(m, .124, .050), .195)
    f.limb((.02, -.03, .42, .078), (.21, -.05, .30, .060), (.17, -.04, .05, .042)); f.shoe((.15, -.04, .03), (1, 0, 0)); f.limb((-.03, .03, .42, .076), (-.21, .05, .22, .056), (-.45, .06, .07, .038)); f.shoe((-.46, .06, .06), (.75, 0, -.35), .10)
    f.limb((-.02, 0, .43, .102), (.05, 0, .56, .096), (.14, 0, .69, .098), (.20, 0, .75, .040)); f.head((.25, -.01, .83), .010)
    f.limb((.12, -.10, .70, .046), (.15, -.15, .53, .038), (.29, -.17, .37, .032)); f.ball((.35, -.17, .29), .086); f.limb((.10, .10, .70, .046), (-.06, .16, .76, .038), (-.22, .18, .82, .030)); f.ball((-.24, .18, .83), .036)
    f.m.tube(f.at((.147, -.145, .55)), f.at((.200, -.157, .48)), .046 * f.k, "noise#d8c89a", .043 * f.k, 8)                                        # an old break, taped
    for x, y in ((-.092, -.034), (.088, .036), (.097, .010)):                                                       # three pins still up
        z = .094; m.loft([(z + h, r, r, x, y) for h, r in ((0, .0045), (.014, .0085), (.030, .0040), (.038, .0052), (.043, .002))], "noise#f0ece0", 8); m.tube((x, y, z + .028), (x, y, z + .031), .0046, "noise#d8242c", n=8)
    m.build("Trophy3"); export("trophies")
