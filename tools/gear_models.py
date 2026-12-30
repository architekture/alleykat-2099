"""Race helmets, low-tops and slip-ons. Called from rider() in build_models.py. Their paint: racers() in hats_tex.py, and shoes_tex.py, which explain the sheets."""
from math import exp, sin, cos, pi, tau, radians, copysign
import numpy as np
from mathutils import Matrix, Vector
from meshlib import Mesh


# ------------------------------------------------------------ race helmets. A place on the shell: (degrees from right ear over the top to the left, 0 at the forehead to 1 at the back)
def surface(wide, front, back, high, rim, blunt=.52, crown=.45, square=.9, tail=None):
    """rim: heights of the lower edge from front to back. blunt: smaller is less of a beak. crown: where from front to back it is highest."""
    ts = np.linspace(0, 1, len(rim))
    def at(deg, t, off=0.0):
        a = radians(deg); c, s = cos(a), sin(a); th = pi * t; r = max(0, sin(th)) ** blunt; y = cos(th); low = float(np.interp(t, ts, rim))
        k = copysign(abs(c) ** square, c); up = abs(s) ** square; peak = high - .10 * max(0, t - crown) ** 2 - .16 * max(0, crown - t) ** 2
        p = Vector((k * r * wide, y * (front if y > 0 else back) - .006, low + up * r * (peak - low)))
        if tail and t > tail[0]: p.y = max(p.y, -tail[1])                              # cut off square, like the back of a truck
        n = Vector((k * r / wide, y / front, up * r / .12)); return p + n.normalized() * off if n.length > 1e-6 else p
    return at

def vented(name, tex, at, lanes, vents, steps=20, thick=.015, smooth=True):
    """A shell with holes right through it, so you see the net under it, and a little of what is under that. lanes: degrees where the ribs begin and end, right half; vents: (from lane, to lane, from t, to t), mirrored."""
    lanes = sorted(set(lanes) | {180 - d for d in lanes}); N = len(lanes) - 1; m = Mesh()
    U = lambda d, t: (1 - t, .125 + .875 * d / 180)
    def hole(i, j):
        if not (0 <= i < N and 0 <= j < steps): return False
        d, t = (lanes[i] + lanes[i + 1]) / 2, (j + .5) / steps; d = min(d, 180 - d); return any(a < d < b and u < t < v for a, b, u, v in vents)
    for i in range(N):
        for j in range(steps):
            d0, d1, t0, t1 = lanes[i], lanes[i + 1], j / steps, (j + 1) / steps
            inner = [at(d, t, -thick) for d, t in ((d0, t0), (d1, t0), (d1, t1), (d0, t1))]
            if hole(i, j) or any(hole(i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)): m.face(inner, [(t * 5, d / 180 * 6) for d, t in ((d0, t0), (d1, t0), (d1, t1), (d0, t1))], "cut_vent")
            if hole(i, j): continue
            m.face([at(d, t) for d, t in ((d0, t0), (d1, t0), (d1, t1), (d0, t1))], [U(d0, t0), U(d1, t0), U(d1, t1), U(d0, t1)], tex, smooth)
            for (a, b), (di, dj) in ((((d0, t0), (d0, t1)), (-1, 0)), (((d1, t1), (d1, t0)), (1, 0)), (((d1, t0), (d0, t0)), (0, -1)), (((d0, t1), (d1, t1)), (0, 1))):
                if hole(i + di, j + dj): w = [(1 - q, .09) for q in (a[1], b[1], b[1], a[1])]; m.face([at(*a, -.0004), at(*b, -.0004), at(*b, -thick), at(*a, -thick)], w, tex); m.face([at(*a, -thick), at(*b, -thick), at(*b, -.0008), at(*a, -.0008)], w, tex)
    for d in (0, 180):                                                                    # the edge, all the way round
        for j in range(steps):
            a, b = j / steps, (j + 1) / steps; q = [at(d, a, .001), at(d, b, .001), at(d, b, -thick), at(d, a, -thick)]
            m.quad(*[p + Vector((0, 0, .001)) for p in q], tex, (0, .02, 1, .05), double=True)
            up = Vector((0, 0, .007)); a, b = at(d, a, .0015), at(d, b, .0015); m.quad(a, b, b + up, a + up, tex, (0, .02, 1, .05), double=True)
    straps(m); m.build(name)

def straps(m, z=.155):
    for s in (-1, 1): m.path([(s * .092, .035, z), (s * .080, .050, .06), (s * .030, .072, -.012)], .0042, "noise#17171c", 4); m.path([(s * .092, -.05, z), (s * .080, .045, .06)], .0042, "noise#17171c", 4)
    m.box((0, .076, -.016), (.05, .016, .014), "noise#17171c")

def helmets():
    # two shells, one turning inside the other, and more air than either
    vented("Hat_racer_orb", "racer_white", surface(.112, .144, .150, .318, (.180, .172, .160, .146, .140)), (0, 14, 26, 33, 47, 53, 67, 73, 80, 86),
        [(33, 47, .10, .40), (33, 47, .50, .80), (53, 67, .05, .35), (53, 67, .40, .60), (53, 67, .65, .90), (73, 107, .15, .30), (73, 107, .35, .65), (73, 107, .70, .85)])
    # round and smooth as something from a gumball machine, low at the back
    vented("Hat_racer_drop", "racer_gum", surface(.118, .142, .158, .322, (.182, .176, .156, .132, .124), .50, .5, .84), (0, 16, 30, 40, 52, 62, 76, 86),
        [(40, 62, .05, .20), (76, 104, .10, .25), (30, 52, .30, .50), (62, 76, .30, .45), (76, 104, .35, .60), (40, 62, .60, .75), (76, 104, .70, .85), (16, 30, .60, .75)])
    # folded, not moulded: flat faces with a crease between them
    vented("Hat_racer_edge", "racer_fjord", surface(.116, .146, .152, .316, (.184, .172, .158, .140, .138), .46, .42, .74), (0, 24, 38, 52, 66, 78),
        [(24, 38, 1 / 12, 4 / 12), (52, 66, 1 / 12, 5 / 12), (78, 102, 2 / 12, 5 / 12), (38, 52, 6 / 12, 9 / 12), (66, 78, 6 / 12, 10 / 12), (78, 102, 7 / 12, 9 / 12)], 12, smooth=False)
    # one long curve from front to back, and four slots to breathe through
    vented("Hat_racer_aero", "racer_watt", surface(.113, .152, .176, .312, (.184, .170, .152, .138, .150), .50, .36, .92, tail=(.7, .166)), (0, 18, 34, 46, 58, 70, 80, 86),
        [(46, 58, .10, .25), (70, 80, .05, .25), (58, 80, .80, .90)])
    bubble()

def bubble():
    """For time trials: a fishbowl worn backwards, visor down to the nose."""
    m = Mesh(); N, R = 28, 12; Z = [(.02, .118, .150, .132), (.06, .132, .176, .146), (.11, .143, .198, .158), (.16, .148, .208, .166), (.20, .147, .204, .170), (.25, .136, .180, .162), (.29, .114, .142, .138), (.32, .078, .092, .096), (.336, .040, .046, .050), (.340, .0, .0, .0)]
    rim = lambda a: float(np.interp(abs((a - 90 + 180) % 360 - 180), [0, 40, 75, 110, 150, 180], [.022, .024, .046, .050, .078, .088]))      # 0 is straight ahead
    def at(a, k, off=0.0):
        t = k / R; lo = rim(a); z = lo + (.340 - lo) * sin(t * pi / 2) ** .92; rx, f, b = (float(np.interp(z, [r[0] for r in Z], [r[q] for r in Z])) for q in (1, 2, 3)); c, s = cos(radians(a)), sin(radians(a))
        return Vector((c * abs(c) ** -.12 * (rx + off) if abs(c) > 1e-6 else 0, (s * (f if s > 0 else b) + off * s), z + (off * .5 if t > .8 else 0)))
    lens = lambda i, k: abs(((i + .5) * 360 / N) - 90) < 78 and k < 6
    for i in range(N):
        a0, a1 = 360 * i / N, 360 * (i + 1) / N; x = lambda a: ((a + 90) % 360) / 360
        for k in range(R):
            on = lens(i, k); off = .0 if on else .004; u0, u1 = x(a0), x(a1) or 1.0
            if on: u0, u1 = ((a + 90 - 102) / 156 for a in (a0, a1))
            v = (lambda q: .4 * q / 6) if on else (lambda q: .45 + .55 * q / R)
            m.face([at(a0, k, off), at(a1, k, off), at(a1, k + 1, off), at(a0, k + 1, off)] if k < R - 1 else [at(a0, k, off), at(a1, k, off), at(a0, R, off)], [(u0, v(k)), (u1, v(k)), (u1, v(k + 1)), (u0, v(k + 1))][:4 if k < R - 1 else 3], "racer_bowl", True)
            if k < R - 1: m.face([at(a1, k, -.014), at(a0, k, -.014), at(a0, k + 1, -.014), at(a1, k + 1, -.014)], [(.5, .42)] * 4, "racer_bowl", True)      # the inside, for whoever looks up into it
        q = [at(a0, 0, .004), at(a1, 0, .004), at(a1, 0, -.014), at(a0, 0, -.014)]; m.quad(*q, "racer_bowl", (.5, .41, .6, .43), double=True)
    m.box((0, .076, -.016), (.05, .016, .014), "noise#17171c")
    for s in (-1, 1): m.path([(s * .098, .030, .075), (s * .030, .072, -.012)], .0042, "noise#17171c", 4)
    m.build("Hat_racer_bowl")


# ------------------------------------------------------------ low shoes: an upper and a sole, both along the foot. The sole stands on z = -.100
def lofted(m, rows, tex, v0, v1, power):
    """rows: [how far forward, half the width, bottom, top]"""
    m.loft([(y, w, (hi - lo) / 2, 0, (hi + lo) / 2) for y, w, lo, hi in rows], tex, 10, (0, v0, 1, v1), axis="y", power=power, start=-pi / 2)

def shoe(name, tex, upper, sole, laces=None, tab=None, more=lambda m: None):
    m = Mesh(); more(m)
    lofted(m, upper, tex, 65 / 128, 127 / 128, .82); lofted(m, sole, tex, 33 / 128, 63 / 128, .5)      # a pixel in from the edges, or the next part of the sheet bleeds in
    if laces:
        (y0, z0), (y1, z1) = laces; m.quad((.023, y1, z1), (-.023, y1, z1), (-.025, y0, z0), (.025, y0, z0), tex, (0, .06, 1, .25), double=True)
        m.box((0, y0 - .004, z0 + .012), (.046, .011, .038), tex, (.1, .0, .9, .05), rot=Matrix.Rotation(radians(20), 3, "X"))
    if tab: m.box((0, tab[0], tab[1]), (.020, .004, .016), "noise#" + tab[2])
    m.build(name)

RUN = [(-.088, .016, -.066, -.022), (-.078, .033, -.082, -.004), (-.045, .043, -.086, .010), (0, .044, -.088, .008), (.040, .044, -.088, .002), (.075, .046, -.087, -.020), (.120, .044, -.085, -.040), (.155, .034, -.083, -.052), (.180, .014, -.080, -.064)]
SLIM = [(-.090, .014, -.070, -.024), (-.079, .031, -.086, -.006), (-.045, .040, -.090, .004), (0, .041, -.091, .001), (.040, .041, -.091, -.004), (.075, .044, -.090, -.028), (.120, .042, -.089, -.048), (.158, .031, -.087, -.059), (.184, .012, -.084, -.070)]
SLIP = [(-.087, .018, -.074, -.026), (-.077, .034, -.080, -.012), (-.045, .043, -.082, -.012), (0, .044, -.083, -.014), (.034, .045, -.083, .000), (.050, .045, -.083, -.004), (.085, .047, -.082, -.026), (.125, .046, -.081, -.042), (.158, .037, -.080, -.052), (.182, .016, -.078, -.064)]
ROPE = [(-.086, .017, -.078, -.026), (-.076, .032, -.086, -.012), (-.045, .040, -.088, -.012), (0, .041, -.089, -.014), (.030, .042, -.089, -.004), (.048, .043, -.089, -.008), (.085, .045, -.088, -.034), (.125, .043, -.087, -.050), (.158, .034, -.086, -.059), (.180, .014, -.084, -.069)]

def shoes(S):
    F = "Foot" + S
    shoe(F + "_lowtop_run", "low_tape", RUN, [(-.094, .028, -.096, -.060), (-.082, .044, -.100, -.056), (-.02, .043, -.100, -.064), (.05, .046, -.100, -.074), (.12, .047, -.100, -.076), (.162, .035, -.097, -.074), (.187, .014, -.090, -.070)], ((.050, .001), (.104, -.031)))      # wedge of foam, thickest at the heel
    shoe(F + "_lowtop_hall", "low_five", RUN, [(-.092, .028, -.100, -.078), (-.080, .044, -.100, -.077), (.04, .045, -.100, -.078), (.12, .048, -.100, -.078), (.162, .037, -.100, -.075), (.186, .016, -.098, -.072)], ((.046, .005), (.112, -.035)))      # flat gum, for indoor soccer
    shoe(F + "_lowtop_pit", "low_pit", SLIM, [(-.098, .018, -.092, -.040), (-.084, .038, -.100, -.062), (-.05, .040, -.100, -.084), (.04, .042, -.100, -.086), (.12, .045, -.100, -.086), (.164, .033, -.099, -.082), (.190, .013, -.094, -.076)], ((.046, -.004), (.106, -.040)))      # thin sole that runs up behind the heel
    shoe(F + "_slipon_deck", "slip_check", SLIP, [(-.094, .036, -.100, -.066), (-.082, .047, -.100, -.066), (.05, .048, -.100, -.067), (.13, .050, -.100, -.067), (.168, .041, -.100, -.064), (.190, .022, -.099, -.064)])      # two fingers of rubber
    shoe(F + "_slipon_rope", "slip_oat", ROPE, [(-.092, .032, -.100, -.081), (-.080, .042, -.100, -.080), (.05, .044, -.100, -.081), (.13, .046, -.100, -.081), (.166, .036, -.100, -.080), (.187, .017, -.098, -.078)], tab=(-.090, -.044, "f1efe8"))
    # for riding a bike and nothing else. The one with two dials, the one for mud, the one with laces
    def dials(m):
        for y, z, tilt in ((.030, .004, -14), (.092, -.034, -26)): m.box((0, y, z), (.088, .016, .010), "noise#d4d8e4", rot=Matrix.Rotation(radians(tilt), 3, "X"))
        k = 1 if S == "R" else -1
        for y, z in ((.030, -.004), (.092, -.044)): m.tube((k * .038, y, z), (k * .053, y + .002, z + .006), .0115, "noise#22242e", n=8, caps=True); m.tube((k * .053, y + .002, z + .006), (k * .055, y + .002, z + .007), .006, "noise#d4d8e4", n=6, caps=True)
        m.box((0, .082, -.104), (.036, .050, .012), "noise#17171c")
    shoe(F + "_road_dial", "pearl_road", SLIM, [(-.096, .024, -.096, -.076), (-.082, .038, -.099, -.076), (.04, .040, -.099, -.080), (.12, .044, -.099, -.082), (.164, .033, -.098, -.080), (.190, .013, -.092, -.076)], more=dials)
    def mud(m):
        for y, w in ((-.076, .070), (-.050, .078), (-.024, .072), (.052, .080), (.080, .086), (.108, .088), (.136, .080), (.160, .058)): m.box((0, y, -.104), (w, .015, .016), "noise#1b1b1f", taper=(1.0, 1.3))      # knobs
        for y, z, tilt in ((.034, .008, -12), (.066, -.012, -28), (.100, -.034, -26)): m.box((0, y, z), (.092, .021, .009), "noise#24262a", rot=Matrix.Rotation(radians(tilt), 3, "X")); m.box(((1 if S == "R" else -1) * .040, y, z - .006), (.016, .019, .016), "noise#e8a83c", rot=Matrix.Rotation(radians(tilt), 3, "X"))
    shoe(F + "_road_mud", "road_mud", RUN, [(-.098, .026, -.098, -.044), (-.084, .045, -.100, -.058), (-.02, .044, -.100, -.074), (.05, .047, -.100, -.076), (.12, .049, -.100, -.070), (.166, .039, -.098, -.050), (.194, .016, -.090, -.050)], more=mud)
    shoe(F + "_road_lace", "road_lace", SLIM, [(-.096, .022, -.098, -.074), (-.082, .038, -.100, -.078), (.04, .040, -.100, -.084), (.12, .044, -.100, -.085), (.164, .032, -.099, -.082), (.189, .013, -.094, -.076)], ((.040, .001), (.126, -.050)), more=lambda m: m.box((0, .082, -.104), (.034, .046, .012), "noise#b0b4bc"))


# ------------------------------------------------------------ socks. They go on over the shin and down into the shoe. A sheet runs from the cuff (top) to the shoe (bottom), the middle is the front
SOCKS = {"crew": [(-.236, .0455, .0515, 0, -.007), (-.244, .0450, .0500, 0, -.006), (-.33, .0385, .0425)], "ankle": [(-.352, .0385, .0425), (-.360, .0375, .0415)],
    "tall": [(-.150, .0545, .0625, 0, -.013), (-.158, .0535, .0612, 0, -.013), (-.20, .0495, .0555, 0, -.012), (-.27, .0425, .0475, 0, -.005), (-.33, .0385, .0425)]}
def socks(S):
    for kind, rings in SOCKS.items(): m = Mesh(); m.loft(rings + [(-.424, .0360, .0400)], "sock", 10, (0, 1, 1, 0), caps=(False, False)); m.build("ShinSock%s_%s" % (S, kind))


# ------------------------------------------------------------ gloves. The hand is a fist, always. s: 1 right, -1 left; the back of the hand is on the outside
def gloves(S, s):
    """Sheet, 64 x 64: rows 0-15 the cuff, 16-55 from the wrist to the fingertips, 56-63 the thumb. Across: 0 behind, 16 the back of the hand, 32 the fingers, 48 the palm, the same on both hands."""
    U = (0, 1) if s > 0 else (1, 0); V = lambda r: 1 - r / 64
    def done(m, kind): m.build("ForearmHand%s_%s" % (S, kind))
    def cuff(m, rings, tex="glove"): m.loft(rings, tex, 10, (U[0], V(.5), U[1], V(15.5)), caps=(False, False))
    def fist(m, rings, tex, row=55.5): m.loft(rings, tex, 10, (U[0], V(16.5), U[1], V(row)), power=.62)
    def thumb(m, tex, k=1.0): m.box((-s * .030, .028, -.285), (.022 * k, .026 * k, .050 * k), tex, (.05, V(62), .95, V(57)) if tex == "glove" else (0, 0, 1, 1))
    def fingers(m): m.box((0, .040, -.315), (.042, .022, .045), "skin")
    m = Mesh(); fist(m, [(-.255, .0215, .026, 0, .003), (-.268, .0220, .030, 0, .004), (-.300, .0225, .031, 0, .004), (-.337, .0200, .028, 0, .004)], "skin"); thumb(m, "skin"); fingers(m); done(m, "bare")
    for kind in ("mitt", "mitt_band"):                                          # fingers out. The first pair comes with a sweatband on the right wrist
        m = Mesh(); fist(m, [(-.255, .0225, .028, 0, .003), (-.268, .0230, .031, 0, .004), (-.300, .0235, .033, 0, .005), (-.330, .0215, .031, 0, .005), (-.338, .0180, .027, 0, .004)], "glove"); thumb(m, "skin"); fingers(m)
        if kind == "mitt_band" and s > 0: m.loft([(-.225, .029, .032), (-.262, .029, .033)], "noise#e8641c", 8, caps=(False, False))
        else: cuff(m, [(-.232, .0285, .0315), (-.264, .0285, .0325)])
        done(m, kind)
    full = [(-.255, .0225, .028, 0, .002), (-.270, .0245, .034, 0, .006), (-.298, .0250, .040, 0, .011), (-.322, .0245, .042, 0, .012), (-.338, .0215, .038, 0, .012), (-.343, .0160, .030, 0, .011)]
    m = Mesh(); fist(m, full, "glove"); thumb(m, "glove", 1.08); cuff(m, [(-.236, .0300, .0330), (-.262, .0285, .0325)]); done(m, "bmx")
    m = Mesh(); fist(m, [(z, x + .003, y + .003, a, b) for z, x, y, a, b in full], "glove"); thumb(m, "glove", 1.22); cuff(m, [(-.200, .0370, .0390), (-.206, .0380, .0400), (-.238, .0345, .0375), (-.264, .0315, .0355)]); done(m, "winter")      # long cuff, goes up under a sleeve


# ------------------------------------------------------------ the school backpack, and who is in it
PUP = (-.070, -.241, .360); DOG = 1.10                                           # the dog's neck, and how big a dog: NECK and SIZE in scripts/pup.gd
def backpack(belt):
    """A teardrop with a pocket on it, unzipped as far as a dog needs. Sheet: the upper 5/8 the body from the zip down, the rest the suede under it; the left 3/4 the front, the right quarter the sides."""
    m = Mesh(); T = "bag_pack"; V = lambda z: float(np.interp(z, [.015, .115, .400], [.004, .370, .996])); U = lambda x: .375 + .36 * x / .146
    plain = lambda pts, v=.70: m.face(pts, [(.80 + .15 * (k in (1, 2)), v + .10 * (k > 1)) for k in range(4)], T)
    # The outline of the bag at each height, from one side round the front to the other. Near the top the cloth goes round the dog as well, like cloth would: the shortest way
    def outline(w, y):
        side = [(-w, a, .98 - .21 * k / 3) for k, a in enumerate(np.linspace(-.10, y + .032, 4))]; front = [(x, y, -1) for x in np.linspace(-w + .030, w - .030, 13)]
        return side + [(-w + .010, y + .016, .70), (-w + .030, y, .66)] + front + [(w - .010, y + .016, .70)] + [(w, a, .77 + .21 * k / 3) for k, a in enumerate(np.linspace(y + .032, -.10, 4))]
    Q = np.array((0., -.165)); E = [(PUP[0] + .069 * cos(a), PUP[1] + .004 + .052 * sin(a)) for a in np.linspace(0, tau, 40, endpoint=False)]
    def hull(pts):
        pts = sorted(set(pts)); out = []
        for run in (pts, pts[::-1]):
            h = []
            for q in run:
                while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0: h.pop()
                h.append(q)
            out += h[:-1]
        return out
    def reach(h, d):                                       # how far from Q to the edge of h, that way
        best = 0
        for a, b in zip(h, h[1:] + h[:1]):
            a, e = np.array(a) - Q, np.array(b) - np.array(a); k = d[0] * e[1] - d[1] * e[0]
            if abs(k) > 1e-9:
                t, u = (a[0] * e[1] - a[1] * e[0]) / k, (a[0] * d[1] - a[1] * d[0]) / k
                if t > 0 and -1e-6 <= u <= 1 + 1e-6: best = max(best, t)
        return best
    rings = []
    for z, w, y, k in ((.015, .118, -.215, 0), (.030, .138, -.248, 0), (.115, .146, -.262, 0), (.200, .144, -.260, 0), (.245, .141, -.257, .10), (.285, .133, -.250, .62), (.320, .124, -.240, .95), (.350, .110, -.228, 1)):      # height, half the width, how far back, how much dog
        o = outline(w, y); h = hull([(a, b) for a, b, _ in o] + E); ring = []
        for a, b, u in o:
            d = np.array((a, b)) - Q; r = np.hypot(*d); g = max(r, reach(h, d / r)); x, yy = Q + d / r * (r + (g - r) * k)
            sag = .008 * exp(-((x - PUP[0]) / .050) ** 2) * (yy < -.20) if z == .350 else 0; ring.append(((x, yy, z - sag), U(x) if u < 0 else u, V(z)))      # what is painted on the front stays where it is, however the cloth is pulled
        rings.append(ring)
    for lo, hi in zip(rings, rings[1:]):
        for k, (a, b, c, d) in enumerate(zip(lo, lo[1:], hi[1:], hi)):
            if k != 5: m.face([a[0], b[0], c[0], d[0]], [q[1:] for q in (a, b, c, d)], T, True)
        m.quad(lo[-1][0], lo[0][0], hi[0][0], hi[-1][0], "noise#1c1c20")
    under = [q[0] for k, q in enumerate(rings[0]) if k != 5][::-1]; m.face(under, [(.4 + .2 * (k % 2), .05) for k in range(len(under))], T)      # underneath
    rim = [Vector(q[0]) for k, q in enumerate(rings[-1]) if k != 5]; back = lambda x: Vector((x, -.10, .358)); mid = lambda p: Vector((p[0] * .82 - .010, -.178 + (p[1] + .178) * .80, 0))
    # Inside: the lining goes down all round to a dark floor, and the dog stands on something under that
    open_ = [p for p in rim if p.x < .012]; edge = open_ + [Vector((.012, open_[-1].y, .350))]; loop = edge + [back(.012), back(-.045), Vector((-.110, -.10, .350))]; low = [mid(p) + Vector((0, 0, .300)) for p in loop]
    for a, b, c, d in zip(loop, loop[1:] + loop[:1], low[1:] + low[:1], low): m.quad(b, a, d, c, "noise#26262e")
    m.face(low, [(.5, .5)] * len(low), "noise#101014")
    # The half that is still zipped up: from the front edge to the back, a little fuller in the middle
    xs = np.linspace(.012, .110, 7); right = [p for p in rim if p.x >= -.01]; fy = [max(p.y for p in right if abs(p.x - .110) < 1e-3)] ; run = sorted(((p.x, p.y) for p in right if p.y < -.19), key=lambda q: q[0]); f = lambda x: float(np.interp(x, [q[0] for q in run], [q[1] for q in run]))
    at = lambda x, k: Vector((x, f(x) + (-.10 - f(x)) * k / 4, .350 + .008 * k / 4 + .013 * sin(pi * k / 4) * sin(pi * min(1, (.118 - x) / .075) / 2)))
    for a, b in zip(xs, xs[1:]):
        for k in range(4): plain([at(a, k), at(b, k), at(b, k + 1), at(a, k + 1)], .72)
    lip = [at(.012, k) for k in range(5)]
    for a, b in zip(lip, lip[1:]): m.quad(a, b, b - Vector((0, 0, .030)), a - Vector((0, 0, .030)), "noise#26262e", double=True)
    # The zip: tape all round the hole, brass teeth on it, and a pull where it stopped
    zip_ = [Vector((-.110, -.10, .352))] + open_[1:] + lip[:]; m.path(zip_, .0062, "noise#1c1c20", 6); m.path([p + Vector((0, 0, .0052)) for p in zip_], .0022, "noise#c8a24a", 4); m.path([back(-.108), back(.012)], .0062, "noise#1c1c20", 6)
    m.path([p for p in rim if p.x > .012 and p.y < -.13] + [Vector((.110, -.10, .352))], .0050, "noise#1c1c20", 6); q = lip[0]; m.box((q.x + .004, q.y - .008, q.z - .012), (.009, .004, .026), "noise#c8a24a")
    P = [(.045, .104, -.268), (.062, .110, -.290), (.150, .108, -.288), (.186, .096, -.268)]                              # the pocket: suede at the bottom like the rest
    for (z0, w0, y0), (z1, w1, y1) in zip(P, P[1:]):
        m.face([(-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1)], [(U(-w0), V(z0)), (U(w0), V(z0)), (U(w1), V(z1)), (U(-w1), V(z1))], T)
        for s in (1, -1): q = [(s * w0, y0, z0), (s * w0, -.25, z0), (s * w1, -.25, z1), (s * w1, y1, z1)]; t = [(.80, V(z0)), (.88, V(z0)), (.88, V(z1)), (.80, V(z1))]; m.face(q if s > 0 else q[::-1], t if s > 0 else t[::-1], T)
    z, w, y = P[-1]; plain([(-w, y, z), (w, y, z), (w, -.250, z + .004), (-w, -.250, z + .004)]); z, w, y = P[0]; plain([(-w, -.25, z), (w, -.25, z), (w, y, z), (-w, y, z)], .10)
    m.path([(-.092, -.271, .187), (.092, -.271, .187)], .0045, "noise#c8a24a", 4); m.box((.074, -.276, .176), (.008, .004, .024), "noise#c8a24a")      # brass zip, and its pull
    m.path([(-.022, -.104, .354), (-.018, -.108, .392), (.018, -.108, .392), (.022, -.104, .354)], .006, "noise#1c1c20", 6)                      # the loop you hang it up by
    for s in (-1, 1): belt(m, [(s * .070, -.10, .35), (s * .085, -.06, .465), (s * .112, -.03, .478), (s * .118, .045, .452), (s * .122, .118, .385), (s * .128, .126, .28), (s * .150, .098, .16), (s * .176, .0, .09), (s * .14, -.10, .06)], .024)
    m.build("Bag_pack")

def dog():
    """Something fluffy, from the paws up, looking back the way you came. Fur over fur. White here, apricot at the ears; COATS in scripts/pup.gd dyes the others, so bib, paws, topknot and ears each have a white of their own."""
    r = np.random.default_rng(7); BIB, PAW, TOP = "dogfur#fffdfa", "dogfur#fefcfa", "dogfur#fdfbf8"
    def done(m, name): m.v = [tuple(c * DOG for c in p) for p in m.v]; m.build(name)
    def ball(m, c, rad, mat="dogfur", n=10, rows=6, lump=.004, fuzz=.007, squash=1.0):
        c = Vector(c); bump = r.uniform(-lump, lump, (rows + 1, n)); D = lambda i, k: Vector((cos(tau * i / n) * sin(pi * k / rows), sin(tau * i / n) * sin(pi * k / rows), -cos(pi * k / rows) * squash))
        for tex, out in ((mat, 0), ("cut_dogfuzz" + ("#" + mat.split("#")[1] if "#" in mat else ""), fuzz)) if fuzz else ((mat, 0),):
            at = lambda i, k: c + Vector(d * (q + out + bump[k, i % n] * sin(pi * k / rows)) for d, q in zip(D(i, k), rad))
            for i in range(n):
                for k in range(rows):
                    q = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]; q = q[1:] if k == 0 else q[:3] if k == rows - 1 else q
                    if k == 0: q = [(i, 0), (i + 1, 1), (i, 1)]
                    m.face([at(*p) for p in q], [(p[0] * 2 / n, p[1] * 1.0 / rows) for p in q], tex, True)
    K = "noise#17171c"
    m = Mesh(); ball(m, (0, .012, -.020), (.050, .042, .056)); ball(m, (0, -.012, -.010), (.034, .026, .034), BIB, rows=5, n=8)                     # chest and bib
    for s in (-1, 1): ball(m, (s * .033, -.030, -.004), (.0145, .030, .0125), PAW, n=8, rows=5, fuzz=.004); ball(m, (s * .033, -.0575, -.016), (.0150, .0115, .0185), PAW, n=8, rows=5, fuzz=.004)      # paws over the edge
    done(m, "Dog_body")
    m = Mesh(); ball(m, (0, 0, .050), (.049, .046, .045), n=12, rows=7); ball(m, (0, -.004, .088), (.030, .028, .017), TOP, n=8, rows=5, lump=.006)       # head, and a topknot that does what it wants
    ball(m, (0, -.042, .038), (.025, .025, .019), BIB, n=10, rows=6, lump=.002, fuzz=.004)                                                        # muzzle
    ball(m, (0, -.068, .046), (.0092, .0075, .0070), K, 8, 5, 0, 0); m.box((0, -.0665, .036), (.0025, .003, .010), K)
    for s in (-1, 1): ball(m, (s * .0215, -.0445, .0605), (.0078, .0062, .0084), "noise#17171d", 8, 5, 0, 0); m.box((s * .0195, -.0512, .0635), (.0030, .0016, .0030), "noise#ffffff")      # buttons, with a light in them
    m.path([(-.020, -.0655, .031), (-.010, -.0665, .0275), (0, -.0680, .031), (.010, -.0665, .0275), (.020, -.0655, .031)], .0014, K, 4); done(m, "Dog_head")
    m = Mesh()
    for s in (-1, 1): ball(m, (s * .055, .002, -.022), (.013, .023, .034), "dogfur#f6dcb8", 8, 6, .004, .007); ball(m, (s * .047, .002, .004), (.013, .018, .015), "dogfur#fbeedd", 8, 5, .002, .005)
    done(m, "Dog_ears")                                                          # they hang from (0, 0, .068) on the head
    m = Mesh(); ball(m, (0, -.006, -.010), (.0165, .018, .0085), K, 8, 5, 0, 0); ball(m, (0, -.006, -.0175), (.0185, .019, .0085), BIB, n=8, rows=5, lump=.001, fuzz=.003); m.quad((.0085, -.034, -.024), (-.0085, -.034, -.024), (-.0095, -.012, -.006), (.0095, -.012, -.006), "noise#f0708a", double=True); done(m, "Dog_mouth")      # open. From (0, -.036, .026)
