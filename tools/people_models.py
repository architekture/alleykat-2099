"""Playable characters: bodies, heads and hair. Who there is, and every measurement of their bodies, is in assets/characters.json.

ADD A CHARACTER: an entry in assets/characters.json; a face, skin and tattoos in tools/people_tex.py; a head and a haircut in PEOPLE below. Then run
make_textures.py and `build_models.py -- riders`. That makes assets/models/rider_<id>.glb: the whole wardrobe of rider(), bent to fit the new body.

Every body is measured in metres on its own. Gus, the first, is the one the clothes were drawn on: whatever was on his skin goes on theirs, and what
hung loose hangs as loose. Heights are Gus's (z = 0 is the joint the part hangs on), so the same row is the same place on everybody:
  trunk  [height, half the width, front, back, how far the middle is forward], hips up. Hips, tops, bag straps and hoods all follow it
  thigh, shin, upper, fore  [height, side, front, back]: how far the skin is from the bone
  bulges  [x, height, how wide, how tall, how far out (minus: at the back)], left and right: chest, seat
  leg, arm, spine, head, foot, hand  sizes, next to his      hip  half the distance between the hips      stance  how they stand (RiderRig.idle)
scripts/riders.gd reads the same numbers."""
import json, os, sys
from math import sin, cos, atan2, exp, hypot, pi, tau, radians, degrees
import numpy as np
from mathutils import Vector
from meshlib import Mesh, ROOT, reset, export

ALL = json.load(open(os.path.join(ROOT, "characters.json")))
BACK, CHEST_H = .12, .27                                                          # where a bag rests on Gus


def table(rows, z):
    """Straight lines between the rows, by height."""
    rows = sorted(rows); return [float(np.interp(z, [r[0] for r in rows], [r[k] for r in rows])) for k in range(1, len(rows[0]))]

def bend(body):
    """A function that moves a point of one of Gus's parts to where this body wants it. Same sums in scripts/riders.gd."""
    G = ALL[0]["body"]
    def trunk(p):
        x, y, z = p; w, f, b, _ = table(G["trunk"], z); W, F, B, mid = table(body["trunk"], z); x *= W / w; y *= F / f if y > 0 else B / b
        for bx, bz, wide, tall, out in body["bulges"]:
            if y * out > 0: y += out * exp(-((abs(x) - bx) / wide) ** 2 - ((z - bz) / tall) ** 2) * min(1, abs(y) / .05)
        return (x, y + mid, z * (body["spine"] if z > 0 else 1))
    def back(q): r = table(q["trunk"], CHEST_H); return r[2] / table(G["trunk"], CHEST_H)[2] * BACK - r[3]
    lift = Vector((0, BACK - back(body), CHEST_H * (body["spine"] - 1)))
    def limb(key, length, tip=-9):
        def skin(q, z, c, s): r = table(q[key], z); return hypot(c * r[0], s * r[1 if s > 0 else 2])
        def move(p):
            x, y, z = p; r = hypot(x, y)
            if key == "upper" and z > 0: z0, z = z, z * .5; k = (skin(body, z0, 1, 0) + (r - skin(G, z0, 1, 0))) / max(r, 1e-6); return (x * k, y * k, z)       # shoulders slope: no sleeve stands up above them
            if z < tip: return (x * body["hand"], y * body["hand"], z * body[length])
            if r < 1e-6: return (x, y, z * body[length])
            k = (skin(body, z, x / r, y / r) + (r - skin(G, z, x / r, y / r))) / r; return (x * k, y * k, z * body[length])
        return move
    parts = {"Thigh": limb("thigh", "leg"), "Shin": limb("shin", "leg"), "UpperArm": limb("upper", "arm"), "Forearm": limb("fore", "arm", -.27), "Torso": trunk, "Pelvis": trunk, "Foot": lambda p: (p[0] * body["foot"], p[1] * body["foot"], p[2])}
    def move(name, p, mat):
        if name.startswith("Bag"): return trunk(p) if mat.startswith(("strap", "buckle")) and p[1] > -.14 else tuple(Vector(p) + lift)      # straps follow the body, the bag only moves up to it
        return next(f for k, f in parts.items() if name.startswith(k))(p)
    return move
WEAR = ("Pelvis", "Torso", "Bag", "UpperArm", "Forearm", "Thigh", "Shin", "Foot")


# ------------------------------------------------------------ heads. From the hat line (z = .165) up they are all the same size, so every hat fits
SKULL = [(-.01, .040, .045, 0, .02), (.03, .062, .078, 0, .022), (.075, .074, .092, 0, .014), (.13, .083, .102, 0, .006), (.19, .084, .106), (.24, .070, .088), (.265, .035, .045)]
def head(jaw=SKULL[:4], nose=(.026, .036, .045), at=.118, tip=(.6, .45), ear=1.0, chin=None, stud=False, ring=False):
    """chin: a jaw with bones in it instead of a round one. How far forward the chin is, how wide, how far out the corners are, how steep the jawline runs up to them."""
    m = Mesh(); m.loft(list(jaw) + SKULL[4:], "face", 18 if chin else 12, power=.9)
    if chin:
        out, wide, corner, rise = chin; low = jaw[0][0]
        def bone(p):
            x, y, z = p; k = max(0, 1 - (z - low) / .058)
            if y > 0: y += out * exp(-(x / wide) ** 2 - ((z - low - .006) / .021) ** 2) - .0025 * exp(-(x / .024) ** 2 - ((z - .036) / .008) ** 2) + .0035 * exp(-(x / .020) ** 2 - ((z - .058) / .012) ** 2)      # chin, the dip above it, lips
            x += (1 if x > 0 else -1) * corner * exp(-((y - .004) / .034) ** 2 - ((z - .024) / .026) ** 2) * min(1, abs(x) / .02)
            return (x, y, z + rise * min(max(.066 - y, 0), .070) * k)
        m.v = [bone(p) for p in m.v]
        w, d, h = nose; f = lambda z: float(np.interp(z, [r[0] for r in list(jaw) + SKULL[4:]], [r[2] + (list(r) + [0, 0])[4] for r in list(jaw) + SKULL[4:]]))      # the face, at this height
        z0, z1, z2 = .080, .087, .080 + h; B, T = (0, f(z2) - .002, z2), (0, f(z1) + d, z1); U = (0, f(z0) + d * .55, z0)
        for s in (-1, 1):                                                         # a nose: bridge, tip, wings, and the underside in shadow
            b, t, g, c = (s * w * .30, f(z2) - .006, z2), (s * w * .20, T[1] - .002, z1), (s * w * .5, f(z0) - .004, z0 + .003), (s * w * .62, f(z0) - .010, z1 + .012)
            for q, u in (((B, T, t, b), .80), ((b, t, g, c), .30), ((t, T, U, g), .03)): m.face(q if s < 0 else q[::-1], [(.4, u), (.6, u), (.6, u + .05), (.4, u + .05)], "skin")
        m.loft([(.005, .033, .038, 0, -.004), (.055, .033, .038, 0, -.004)], "skin", 12)      # the jaw no longer covers the top of the neck
        if stud: m.box((w * .50, f(z0) + .003, z1 + .002), (.005, .005, .005), "noise#f4f8ff")
        if ring: c = Vector((0, U[1] + .001, z0 - .001)); m.path([c + Vector((cos(a) * .0095, .002, sin(a) * .0095)) for a in (radians(k) for k in range(170, 371, 25))], .0026, "noise#6a7484", n=4)      # through the septum. Bigger and darker than life, or it is gone at this resolution
    else: m.box((0, at, .10), nose, "skin", taper=tip)
    for s in (-1, 1): m.box((s * .087, -.004, .105), (.016, .034 * ear, .05 * ear), "skin")
    m.build("Head")


# ------------------------------------------------------------ hair. A place on the head: (degrees, height, off): 0 is the right ear, 90 the nose, 180 the left ear; height .165 is the hat line, .265 the crown
def on(a, h, off=0.0):
    a = radians(a); c, s = cos(a), sin(a)
    if h <= .165:
        rx, ry, oy = (float(np.interp(h, [r[0] for r in SKULL], [(list(r) + [0, 0])[k] for r in SKULL])) for k in (1, 2, 4)); return Vector((c * (rx + off), s * (ry + off) + oy, h))
    e = min(1, (h - .165) / .1) * pi / 2; return Vector((c * (.0845 + off) * cos(e), s * (.107 + off) * cos(e), .165 + (.1 + off) * sin(e)))

class Hair:
    """Draw a haircut once: `made` leaves out what a hat covers, and presses flat what comes out from under it."""
    def __init__(self, hat, seed): self.m, self.hat, self.r = Mesh(), hat, np.random.default_rng(seed)
    def cap(self, mat, low, off, n=20, rows=7, ragged=.006, lump=.003, wrap=3):
        """Hair all over. low(a): where it ends; off(a, h): how thick."""
        top = .163 if self.hat else .265; L = self.r.uniform(-lump, lump, (n, rows + 1)); E = self.r.uniform(-ragged, ragged, n)
        def at(i, k):
            a = 360 * i / n; lo = low(a % 360) + E[i % n]; h = lo + (top - lo) * k / rows; o = off(a % 360, h) * min(1, .35 + 1.6 * k / rows) + (L[i % n, k] if k else 0)
            return on(a, h, min(o, .005 + max(0, .158 - h) * .8) if self.hat else o)
        for i in range(n):
            if self.hat and low(360 * (i + .5) / n) > .145: continue
            for k in range(rows): self.m.face([at(i, k), at(i + 1, k), at(i + 1, k + 1), at(i, k + 1)], [(wrap * u / n, v / rows) for u, v in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))], mat, True)
    def lock(self, mat, pts, wide, ridge=.007, u=None, steps=3):
        """A strand through these places, coming to a point. wide: its width at each of them."""
        q = [tuple(np.array(a) * (1 - k / steps) + np.array(b) * k / steps) + (w0 * (1 - k / steps) + w1 * k / steps,) for (a, b, w0, w1) in zip(pts, pts[1:], wide, wide[1:]) for k in range(steps)] + [(*pts[-1], wide[-1])]
        if self.hat:
            low = q[0][1] < .158; q = [p for p in q if p[1] < .158]
            if len(q) < 2 or q[-1][1] > .12: return                               # too short to come out
            q = ([] if low else [(q[0][0], .161, .002, q[0][3])]) + [(a, h, min(o, .006 + (.158 - h) * .9), w) for a, h, o, w in q]
        c = [on(a, h, o) for a, h, o, _ in q]; u = self.r.uniform(0, 1) if u is None else u; rows = []
        for i, (a, h, o, w) in enumerate(q):
            out = (on(a, h, o + .01) - on(a, h, o)).normalized(); along = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); side = along.cross(out).normalized() * w / 2
            rows.append((c[i] - side, c[i] + out * ridge * min(1, w / .02), c[i] + side))
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            v0, v1 = 1 - i / (len(rows) - 1), 1 - (i + 1) / (len(rows) - 1)
            for k in (0, 1): self.m.quad(b[k], b[k + 1], a[k + 1], a[k], mat, (u + k * .12, v1, u + k * .12 + .12, v0), double=True)

def vik(h):
    """Shaggy, all of it combed over to one side by a wind machine nobody else can see. One grey streak at the front."""
    H = "hair_vik"; front = lambda a: 35 < a < 145
    h.cap(H, lambda a: .185 if front(a) else (.118 if a <= 200 or a >= 340 else .058), lambda a, z: .017 + .010 * max(0, sin(radians(a))) * (z > .2), ragged=.008)
    for a0, a1, z1, w in ((150, 92, .152, .040), (140, 72, .141, .042), (130, 50, .126, .042), (118, 30, .108, .040), (104, 14, .088, .036)):      # the swoop, from a parting over the left eye
        h.lock(H, [(a0, .236, .016), ((a0 * .55 + a1 * .45), .206, .032), (a1 + 6, z1 + .028, .027), (a1 - 5, z1, .021)], (.030, w * 1.1, w, .004), .010)
    h.lock("hair_vik2", [(136, .240, .024), (106, .209, .040), (74, .168, .034), (62, .142, .026)], (.012, .019, .015, .003), .006)
    for a, z, off, w in ((168, .080, .020, .034), (183, .066, .026, .034), (198, .046, .026, .034), (12, .076, .024, .034), (-3, .062, .027, .034), (-18, .044, .026, .034)): h.lock(H, [(a + 4, .225, .014), (a, .150, .024), (a - 3, z, off)], (.030, w, .004))      # over the ears
    for k, a in enumerate(range(212, 340, 16)): h.lock(H, [(a, .20, .018), (a + 2, .100, .022), (a + (5 if k % 2 else -5), .012 + .012 * (k % 3), .030)], (.034, .040, .004))      # over the collar
    for a, z, d in ((70, .252, -34), (255, .245, -28), (300, .240, 26), (200, .240, 24)): h.lock(H, [(a, z, .016), (a + d, z - .022, .031), (a + 1.5 * d, z - .045, .038)], (.026, .024, .003))      # what will not lie down

def sol(h):
    """One side chopped to the jaw, the other shaved: the lines in it are painted on her face texture."""
    H = "hair_sol"; shaved = lambda a: 122 < a < 262
    h.cap(H, lambda a: .252 if shaved(a) else (.205 if a > 48 and a <= 122 else .075), lambda a, z: .006 if shaved(a) else .021, ragged=.004)
    for a0, a1, z1, off, w in ((134, 84, .176, .030, .034), (128, 58, .140, .034, .040), (120, 38, .098, .032, .042), (108, 24, .050, .030, .042)):      # thrown over from the parting, clear of the eyes
        h.lock(H, [(a0, .244, .012), (a0 * .5 + a1 * .5, .226, .040), (a1 + 5, .4 * z1 + .115, off + .004), (a1 - 4, z1, off - .006)], (.032, w * 1.15, w, .003), .012)
    for k, a in enumerate(range(12, -98, -11)): z = (.018, .052, .004, .036, -.006)[k % 5]; h.lock(H, [(a + 6, .246, .020), (a + 2, .165, .032), (a, .085, .034), (a + (6 if k % 2 else -6), z, .024 + .014 * (k % 2))], (.028, .042, .036, .003), .010)      # hacked off at home, no two the same length
    for a, d, z, off in ((140, -46, .222, .046), (235, 52, .222, .044), (182, -76, .234, .050), (100, -48, .216, .050)): h.lock(H if d > 0 else "hair_sol2", [(a, .246, .006), (a + d * .5, .254, .026), (a + d, z, off)], (.022, .028, .003), .009)      # and the top stands up

def mina(h):
    """Clipped, but not lately: it has started to stand up on top. Long only at the edges: a short fringe, strands by the ears, and a tail down the neck that is a mullet, on purpose."""
    H = "hair_mina"
    h.cap("buzz_mina", lambda a: .205 if 40 < a < 140 else (.112 if 190 < a < 350 else .150), lambda a, z: .006 + .011 * max(0, (z - .19) / .075), n=16, rows=5, ragged=0, lump=.0015)
    if not h.hat:                                                                 # short tufts, a finger wide, each with a mind of its own
        for row, (z, n, off) in enumerate(((.182, 22, .0095), (.200, 22, .0125), (.217, 18, .0155), (.233, 15, .0180), (.247, 11, .0200), (.259, 6, .0210))):
            for k in range(n):
                a = 360 * (k + .5 * (row % 2)) / n + (5, -4, 0, 7)[k % 4]; d = (9, -11, 5, -7, 12)[(k + row) % 5]
                if row or not 30 < a % 360 < 150: h.lock("buzz_mina", [(a, z - .012, .005), (a + d * .5, z - .002, .45 * off + .005), (a + d, z + .004, off + .0020 * ((k + row) % 3 - 1))], (.024, .020, .002), .004)
    for k, a in enumerate(range(46, 142, 10)): h.lock(H, [(a * .85 + 13.5, .222, .003), (a * .95 + 4.5, .196, .012), (a + (3 if k % 2 else -3), .152 + .010 * (k % 3), .012)], (.018, .021, .003), .004)
    for s in (0, 1):
        for da, z, w in ((29, .030, .019), (17, .046, .019), (6, .100, .016)): a = 180 - da if s else da; h.lock(H, [(a, .186, .003), (a, .150, .010), (a, .5 * z + .07, .013), (a + (4 if s else -4), z, .008)], (.012, w, w, .003), .005)
    for k, a in enumerate(range(224, 322, 8)): e = abs(a - 270) / 46; h.lock(H, [(a, .150 - .030 * e - .014 * (k % 3), .003), (a, .092 - .02 * e, .014), (a * .8 + 54, .026, .023), (a * .66 + 91.8, -.040 + .030 * e, .032), (a * .66 + 91.8 + (5 if k % 2 else -5), -.068 + .036 * e - .012 * (k % 3), .046)], (.004, .022, .025, .020, .003), .007)      # and it kicks out at the end

def odarka(h):
    """Wheat, combed back in a hurry into a ponytail down to the shoulders. Some of it got away at the front."""
    H = "hair_odarka"; tie = .122 if h.hat else .188
    h.cap(H, lambda a: .200 if 48 < a < 132 else (.140 if a < 200 or a > 340 else .072), lambda a, z: .013 + .005 * max(0, sin(radians(a + 180))), ragged=.005)
    for a0 in range(44, 138, 13): s = -88 if a0 < 90 else 268; h.lock(H, [(a0, .206, .005), (a0 * .7 + s * .3, .246, .017), (a0 * .25 + s * .75, .236, .021), (s, .190, .020)], (.014, .024, .022, .010), .006)      # swept back over the top
    for s in (0, 1):
        for a0, z in ((30, .186), (14, .160), (-6, .128), (-30, .098)): p = [(a0, z, .005), (a0 * .5 - 42, z * .5 + .092, .017), (-86, .186, .018)]; h.lock(H, [(180 - a, *q) for a, *q in p] if s else p, (.016, .026, .012), .006)      # and past the ears
    c = on(270, tie, .024); h.m.box(c, (.030, .024, .032), "noise#33344a")
    tail = [(tie, .030), (tie + .004, .062), (tie - .055, .078), (tie - .125, .066), (-.035, .050)] if not h.hat else [(tie, .022), (.100, .044), (.050, .058), (.0, .054), (-.035, .048)]
    pts = [on(270, z, o) for z, o in tail]
    rings = [[p + Vector((cos(tau * i / 8) * r, sin(tau * i / 8) * r * .8, 0)) for i in range(8)] for p, r in zip(pts, (.012, .023, .025, .018, .003))]
    for k, (a, b) in enumerate(zip(rings, rings[1:])):                            # the thick of it
        for i in range(8): j = (i + 1) % 8; h.m.face([b[i], b[j], a[j], a[i]], [(i / 8, .8 - k / 5), (i / 8 + .125, .8 - k / 5), (i / 8 + .125, 1 - k / 5), (i / 8, 1 - k / 5)], H, True)
    for k, d in enumerate((-15, 13, -9, 17, -4, 8, -19, 3)):                       # messy: no two hairs agree
        z1 = -.052 + .017 * (k % 4); o = .012 * (k % 3 - 1); h.lock(H, [(270 + d * .25, tail[0][0], tail[0][1] + .004), (270 + d * .7, tail[1][0], tail[1][1] + .012 + o), (270 + d, tail[2][0], tail[2][1] + .016 + o), (270 + d * 1.1, tail[3][0], tail[3][1] + .016), (270 + d * 1.5, z1, tail[4][1] + .010 - o)], (.010, .024, .026, .022, .003), .008)
    for a, d, z, w in ((84, 7, .150, .013), (97, -9, .158, .014), (108, 12, .150, .010), (66, -16, .116, .016), (116, 15, .108, .017), (60, -26, .074, .013), (124, 30, .060, .015)): h.lock(H, [(a, .222, .006), (a + d * .3, .200, .020), (a + d * .8, .5 * z + .092, .019), (a + d * 1.15, z, .013)], (.008, w, w * .9, .002), .004)      # bangs, what there is of them
    for s in (0, 1): a = 172 if s else 8; h.lock(H, [(a, .165, .012), (a, .110, .022), (a + (5 if s else -5), .034, .016)], (.008, .011, .002), .004)

def walker(h):
    """Long, straight and thin, parted a little to one side, with a bald spot at the crown that he has not been told about."""
    H = "hair_walker"; PART = 109
    def rim(a):
        """Where the bald spot starts, going up from here: an oval on the back half of the top, dipping down behind."""
        c, s = cos(radians(a)), sin(radians(a)); X, Y, y0 = .055, .054, -.049
        A, B, C = (c / X) ** 2 + (s / Y) ** 2, -2 * s * y0 / Y ** 2, (y0 / Y) ** 2 - 1; r = (-B + (B * B - 4 * A * C) ** .5) / (2 * A)
        return .165 + .1 * float(np.arccos(min(1, r / hypot(c * .0965, s * .119)))) / (pi / 2)
    low = lambda a: float(np.interp(abs((a % 360) - 90) if a % 360 < 270 else 450 - a % 360, [12, 34, 52, 90, 180], [.204, .212, .140, .108, .070]))
    def fall(a, z, flare=1.0):
        """Straight down from the hat line to z and a little away from the neck. The skull gets narrower down there, the hair does not."""
        side = lambda q: float(np.interp(q, [-.14, -.08, -.02, .05, .10, .165], [.0965 + .052 * flare, .0965 + .034 * flare, .0965 + .019 * flare, .106, .102, .0965])) - float(np.interp(q, [r[0] for r in SKULL], [r[1] for r in SKULL]))
        return [(a, q, side(q)) for q in (.165, .10, .05, .05 + (z - .05) * .5, z)]
    if h.hat: h.cap(H, low, lambda a, z: .007, ragged=.004)
    else:
        n = 30; jag = h.r.uniform(-.004, .004, n)
        def at(i, k): a = 360 * i / n; t = k / 6; return on(a, low(a) + (rim(a) + jag[i % n] - low(a)) * t, .012 - .002 * (k == 6))
        for i in range(n):                                                        # what covers the skin between the strands
            for k in range(6): h.m.face([at(i, k), at(i + 1, k), at(i + 1, k + 1), at(i, k + 1)], [(3 * u / n, v / 6) for u, v in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))], H, True)
    for k, a in enumerate(range(150, 392, 10)):                                   # the curtain, with gaps in it
        back = max(0, -sin(radians(a))); z = (-.128, -.084, -.116, -.098, -.138)[k % 5] + .030 * back
        h.lock(H, [(a, rim(a) - .002, .013), (a, .5 * rim(a) + .085, .015), *fall(a + (2 if k % 2 else -2), z, (1.0, .7, 1.25)[k % 3])], (.014, .020, .023, .021, .018, .014, .002), .004, steps=2)
    for a1, top, z in ((40, .206, -.112), (34, .218, -.134), (27, .230, -.096), (20, .243, -.120), (138, .206, -.120), (144, .218, -.090), (151, .230, -.130), (158, .243, -.104)):      # the front, off the parting and down past the cheeks
        h.lock(H, [(PART, top, .009), (PART * .65 + a1 * .35, top - .001, .017), (PART * .2 + a1 * .8, .55 * top + .083, .019), *fall(a1, z, .8)], (.022, .032, .028, .022, .019, .016, .012, .002), .004, steps=2)
    for a0, a1, z, w in ((100, 56, .118, .010), (103, 48, .074, .012), (114, 132, .098, .011)): h.lock(H, [(a0, .216, .013), (a0 * .5 + a1 * .5, .200, .020), (a1, z * .5 + .09, .017), (a1 - (4 if a1 < 90 else -4), z, .013)], (.010, w, w * .9, .002), .004)      # strings that did not stay there

def dave(h):
    """A mullet on purpose: short at the sides, spikes on top that needed product, less of it at the front than there used to be, a flick over the collar, and one rat tail nobody has talked him out of."""
    H = "hair_dave"
    h.cap(H, lambda a: .198 if 46 < a < 134 else (.138 if a <= 200 or a >= 340 else .064), lambda a, z: .004 + .012 * min(1, max(0, (z - .185) / .05)) + .008 * max(0, sin(radians(a + 180))), n=22, ragged=.004, lump=.002)
    def cut(pts, crown=False):                                                    # 27% off everything you see from the front. What is behind that stays as long as it was
        k = .73 if crown else 1 - .27 * min(1, max(0, sin(radians(pts[0][0])) + .75) / .6); a, z, o = pts[0]; return [(a + (b - a) * k, z + (y - z) * k, o + (q - o) * k) for b, y, q in pts]
    for k, a in enumerate(range(52, 134, 10)): h.lock(H, cut([(a, .188 + .006 * (k % 2), .002), (a + (3 if k % 2 else -4), .218, .028), (a + (7 if k % 2 else -9), .232 + .010 * (k % 3), .050 + .008 * (k % 2))]), (.026, .020, .002), .008)      # the front, up and away
    for row, (z, off, turn) in enumerate(((.226, .044, 12), (.246, .046, 20), (.259, .044, 34))):      # rows of spikes going back over the top
        for k, a in enumerate(range(20 + row * 14, 380 + row * 14, (30, 45, 72)[row])):
            if 215 < a % 360 < 325 and row == 0: continue
            h.lock(H, cut([(a, z - .012, .004), (a + turn * .4, z, .024), (a + turn * (1 if k % 2 else -.6), z + .004, off + .010 * (k % 3) - .004)], row > 0), (.026, .021, .002), .008)
    for s in (0, 1):
        for a0, z in ((24, .140), (10, .128), (-6, .108)): a = 180 - a0 if s else a0; h.lock(H, [(a, .196, .006), (a, .165, .009), (a + (-5 if s else 5) * .5, z, .006)], (.022, .022, .004), .004)      # tight at the sides
    for k, a in enumerate(range(208, 336, 14)): e = abs(a - 270) / 62; z = -.024 + .045 * e - .010 * (k % 3); h.lock(H, [(a, .240, .008), (a, .185, .017), (a, .115, .021), (a * .85 + 40.5, .040, .024), (a * .7 + 81, z + .026, .038), (a * .7 + 81 + (6 if k % 2 else -6), z + .004 * (k % 2), .070)], (.012, .034, .036, .032, .024, .002), .008)      # the party
    q = [on(262, z, o) for z, o in ((.030, .026), (-.022, .056), (-.066, .080), (-.118, .092), (-.172, .096))]
    for k, (a, b) in enumerate(zip(q, q[1:])):                                    # braided, more or less
        for i in range(3): c, d = a.lerp(b, i / 3), a.lerp(b, (i + 1) / 3); m_ = .0125; s = .0045 * (1 if (k * 3 + i) % 2 else -1); h.m.tube(c + Vector((s, 0, 0)), d + Vector((-s, 0, 0)), m_ - .0013 * k, H, m_ - .0022 - .0013 * k, 6, (0, .3, 1, .6), True)
    h.m.tube(q[-1] + Vector((0, 0, .010)), q[-1], .0072, "noise#e83a4a", n=6, caps=True); h.m.tube(q[-1], q[-1] - Vector((0, 0, .022)), .0060, H, .0010, 5, (0, .3, 1, .6))

def saba(h):
    """Cornrows, straight back from the hairline all the way round, gathered at the back of the head into a bun that has had enough of being told what to do. Under a hat the bun is worn low."""
    H = "hair_saba"; m = h.m; bun, size = (on(270, .176, .0535), .0742) if not h.hat else (on(270, .074, .0410), .0474); knot = on(270, .174, .004) if not h.hat else on(270, .084, .006)
    def skull(p, off):
        """The place on the head nearest to p, and a little off it."""
        x, y, z = p
        if z <= .165: return on(degrees(atan2(y / 1.24, x)), z, off)
        k = 1 / ((x / .0845) ** 2 + (y / .107) ** 2 + ((z - .165) / .1) ** 2) ** .5; q = Vector((x * k, y * k, (z - .165) * k)); return q + Vector((0, 0, .165)) + Vector((q.x / .0845 ** 2, q.y / .107 ** 2, q.z / .01)).normalized() * off
    ends = [(a, .160) for a in range(372, 166, -17)] if h.hat else [(90, .199)] + [e for a, z in ((75, .199), (60, .196), (45, .186), (30, .168), (14, .152), (-4, .140), (-20, .104), (-38, .078), (-56, .064), (-75, .058)) for e in ((a, z), (180 - a, z))]
    for i, (a, z) in enumerate(ends):
        start = on(a, z); n = 7 if h.hat else 11; c = [skull(start.lerp(knot, k / n), .003) for k in range(n + 1)]; up = [(skull(start.lerp(knot, k / n), .02) - c[k]).normalized() for k in range(n + 1)]; rows = []
        for k in range(n + 1):
            along = (c[min(k + 1, n)] - c[max(k - 1, 0)]).normalized(); side = along.cross(up[k]).normalized(); w = (.0098 - .0036 * k / n) * (.55 if k == 0 else 1) * (1.12 if k % 2 else .90); t = .0105 * (.4 if k == 0 else 1) * (1.12 if k % 2 else .86)
            rows.append((c[k] - side * w, c[k] - side * w * .55 + up[k] * t, c[k] + side * w * .55 + up[k] * t, c[k] + side * w))
        for k, (p, q) in enumerate(zip(rows, rows[1:])):
            for j in range(3): m.face([p[j], p[j + 1], q[j + 1], q[j]], [(u / 3 * .5, 1 - v * .5) for u, v in ((j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1))], H, True)
    if not h.hat: m.face([Vector((cos(radians(a)) * .036, sin(radians(a)) * .046, .2656)) for a in range(0, 360, 30)], [(.5, .5)] * 12, "noise#42291d")      # the top of the skull, between the braids
    out = (bun - knot).normalized(); s = size / .056                              # the bun: a ball of it, frizz round that, and whatever got away altogether
    m.tube(knot - out * .004, knot + out * .014, size * .52, "noise#d8902c", size * .48, 10, caps=True)
    N, K = 14, 8; L = h.r.uniform(-.0075, .0075, (N, K + 1)) * s; F = h.r.uniform(-.004, .006, (4, N, K + 1)) * s
    for g, (mat, more) in enumerate((("fro", 0), ("fro_fuzz", .005 * s), ("fro_fuzz", .010 * s), ("fro_fuzz", .0160 * s))):
        def at(i, k): b = pi * k / K; r = size + more + (L[i % N, k] + (F[g, i % N, k] if g else 0) if 0 < k < K else 0); a = tau * i / N; return bun + Vector((cos(a) * sin(b) * r * 1.08, sin(a) * sin(b) * r * .90, cos(b) * r * .96))
        for i in range(N):
            for k in range(K): m.face([at(i, k + 1), at(i + 1, k + 1), at(i + 1, k), at(i, k)], [(4 * u / N + g * .37, 2 * (1 - v / K) + g * .23) for u, v in ((i, k + 1), (i + 1, k + 1), (i + 1, k), (i, k))], mat, True)
    for _ in range(48):                                                           # single curls, standing off it
        d = Vector(h.r.normal(size=3)).normalized()
        if d.dot(out) < -.35: continue
        side = d.cross(Vector(h.r.normal(size=3))).normalized(); p = bun + Vector((d.x * 1.08, d.y * .90, d.z * .96)) * size * .97; far = h.r.uniform(.014, .026) * s; w = side.cross(d).normalized() * .0022 * s; q = p + d * far * .6 + side * .004 * s; e = p + d * far + side * .012 * s
        for a, b, wa, wb in ((p, q, w * 1.3, w), (q, e, w, w * .25)): m.quad(a - wa, a + wa, b + wb, b - wb, "fro", (.1, .1, .2, .3), double=True)

def glasses(who):
    """Dave's: black, thick, bought once. The lenses are nearly nothing: a shine on each, and a crack in the right one. Saba's: about 1958, tortoiseshell, swept up at the corners with a diamond of mother-of-pearl in each, and looked after."""
    m = Mesh(); cat = who == "saba"; INK = "tortoise" if cat else "noise#1a191e"; SHELL = .046      # one picture of tortoiseshell covers this much of the rim
    if cat: rim = [(-.0215, .0150), (.0, .0180), (.0265, .0195), (.0285, .0090), (.0220, -.0095), (.0095, -.0170), (-.0085, -.0160), (-.0190, -.0065)]; wide = [(-.0045, .0045), (0, .0055), (.0125, .0085), (.0058, .0010), (.0040, -.0025), (.0020, -.0040), (-.0025, -.0040), (-.0042, -.0010)]
    else: rim = [(-.0235, .0150), (.0, .0185), (.0265, .0195), (.0275, .0080), (.0215, -.0100), (.0110, -.0180), (-.0080, -.0180), (-.0185, -.0090)]; wide = [(-.0050, .0060), (0, .0070), (.0085, .0065), (.0060, .0010), (.0045, -.0025), (.0025, -.0048), (-.0025, -.0048), (-.0045, -.0015)]
    for s in (-1, 1):
        O = Vector((s * .0365, .1055, .1355)); X = Vector((s * .93, -.37, 0)).normalized(); N = Vector((s * .37, .93, .06)).normalized(); Z = Vector((0, -.06, 1)).normalized()
        P = lambda u, v, d: O + X * u + Z * v + N * d; n = len(rim); a = [(u, v) for u, v in rim]; b = [(u + x, v + y) for (u, v), (x, y) in zip(rim, wide)]
        def quad(*q): w = [((p - O).dot(X) / SHELL + s * .21, (p - O).dot(Z) / SHELL) for p in q] if cat else [(0, 0), (1, 0), (1, 1), (0, 1)]; m.face(q if s > 0 else q[::-1], w if s > 0 else w[::-1], INK)
        for i in range(n):
            j = (i + 1) % n; quad(P(*b[i], .004), P(*b[j], .004), P(*a[j], .004), P(*a[i], .004)); quad(P(*b[j], -.004), P(*b[i], -.004), P(*a[i], -.004), P(*a[j], -.004)); quad(P(*b[j], .004), P(*b[i], .004), P(*b[i], -.004), P(*b[j], -.004)); quad(P(*a[i], .004), P(*a[j], .004), P(*a[j], -.004), P(*a[i], -.004))
        uv = lambda u, v: ((.5 + u / .058 * (1 if s > 0 else -1)) * .5 + (.5 if s < 0 else 0), .5 + v / .042); g = [P(u, v, 0) for u, v in rim]; w = [uv(u, v) for u, v in rim]; m.face(g if s > 0 else g[::-1], w if s > 0 else w[::-1], "lens_clean" if cat else "lens")
        hinge = P(.0330, .0165, -.002); m.path([hinge, Vector((s * .0830, .046, .1420)), Vector((s * .0920, -.004, .1360)), Vector((s * .0930, -.030, .1130))], .0042, INK, 5); m.box(hinge, (.010, .010, .012), INK, (.3, .5, .52, .76))
        if cat:                                                                   # the stud, four sides up to a point, each catching its own light
            c = Vector((.0325, .0230)); far = Vector((.86, .51)); side = Vector((-.51, .86)); tip = P(*c, .0072); q = [P(*(c + d), .0042) for d in (far * .0062, side * .0036, -far * .0062, -side * .0036)]
            for k in range(4): f = (q[k], q[(k + 1) % 4], tip); w = [(k / 4 + .02, .05), (k / 4 + .23, .05), (k / 4 + .125, .95)]; m.face(f if s < 0 else f[::-1], w if s < 0 else w[::-1], "nacre")
        else: m.tube(P(.0290, .0155, .0045), P(.0290, .0155, .0060), .0022, "metal", n=6, caps=True)
    m.box((0, .1165, .1430), (.026, .008, .0085), INK, (.1, .55, .66, .74)); m.build("Glasses")


J = SKULL
PEOPLE = {      # head shape, haircut, seed
    "vik": (dict(jaw=[(-.012, .042, .044, 0, .024), (.03, .063, .078, 0, .023), (.075, .073, .092, 0, .014), J[3]], nose=(.027, .040, .050), tip=(.55, .40)), vik, 11),
    "sol": (dict(jaw=[(-.006, .036, .046, 0, .028), (.012, .051, .061, 0, .025), (.032, .063, .074, 0, .020), (.055, .071, .084, 0, .016), (.075, .074, .092, 0, .013), J[3]], nose=(.026, .019, .046), ear=.9, chin=(.013, .026, .005, .46), stud=True), sol, 12),
    "mina": (dict(jaw=[(-.008, .031, .043, 0, .028), (.012, .047, .059, 0, .025), (.032, .060, .073, 0, .020), (.055, .067, .083, 0, .016), (.075, .072, .091, 0, .013), J[3]], nose=(.024, .016, .042), ear=.88, chin=(.013, .024, .005, .50)), mina, 13),
    "odarka": (dict(jaw=[(-.007, .033, .044, 0, .028), (.012, .048, .060, 0, .025), (.032, .061, .073, 0, .020), (.055, .069, .084, 0, .016), (.075, .0745, .092, 0, .013), J[3]], nose=(.024, .018, .046), ear=.88, chin=(.013, .024, .005, .50), ring=True), odarka, 14),
    "walker": (dict(jaw=[(-.016, .040, .046, 0, .026), (.008, .054, .062, 0, .024), (.032, .065, .076, 0, .020), (.055, .071, .086, 0, .016), (.075, .074, .092, 0, .013), J[3]], nose=(.031, .026, .052), ear=1.1, chin=(.010, .034, .004, .40)), walker, 15),
    "dave": (dict(jaw=[(-.014, .040, .046, 0, .026), (.010, .055, .063, 0, .024), (.032, .066, .077, 0, .020), (.055, .0715, .087, 0, .016), (.075, .074, .092, 0, .013), J[3]], nose=(.027, .023, .046), chin=(.012, .032, .005, .42)), dave, 16),
    "saba": (dict(jaw=[(-.009, .032, .043, 0, .028), (.011, .047, .059, 0, .025), (.032, .060, .073, 0, .020), (.055, .068, .084, 0, .016), (.075, .0735, .092, 0, .013), J[3]], nose=(.028, .019, .044), ear=.90, chin=(.012, .025, .006, .48)), saba, 17),
}


def build(rider):
    """rider: builds Gus and everything there is to wear. `build_models.py -- riders mina` makes only her."""
    some = [who for who in ALL if who["id"] in sys.argv]
    for who in some or ALL:
        if who is ALL[0]: continue
        reset(); move = bend(who["body"]); Mesh.bend = move; Mesh.keep = lambda name: name.startswith(WEAR)
        try: rider()
        finally: Mesh.bend = Mesh.keep = None
        shape, cut, seed = PEOPLE[who["id"]]; head(**shape)
        for name, hat in (("Hair", False), ("Hair_hat", True)): h = Hair(hat, seed); cut(h); h.m.build(name)
        if who["id"] in ("dave", "saba"): glasses(who["id"])
        export("rider_" + who["id"])
