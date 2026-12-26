"""Race helmets, low-tops and slip-ons. Called from rider() in build_models.py. Their paint: racers() in hats_tex.py, and shoes_tex.py, which explain the sheets."""
from math import sin, cos, pi, tau, radians, copysign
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
    """A shell with holes right through it, so you see the liner. lanes: degrees where the ribs begin and end, right half; vents: (from lane, to lane, from t, to t), mirrored."""
    lanes = sorted(set(lanes) | {180 - d for d in lanes}); N = len(lanes) - 1; m = Mesh()
    U = lambda d, t: (1 - t, .125 + .875 * d / 180)
    def hole(i, j):
        if not (0 <= i < N and 0 <= j < steps): return False
        d, t = (lanes[i] + lanes[i + 1]) / 2, (j + .5) / steps; d = min(d, 180 - d); return any(a < d < b and u < t < v for a, b, u, v in vents)
    for i in range(N):
        for j in range(steps):
            d0, d1, t0, t1 = lanes[i], lanes[i + 1], j / steps, (j + 1) / steps
            inner = [at(d, t, -thick) for d, t in ((d0, t0), (d1, t0), (d1, t1), (d0, t1))]
            if hole(i, j) or any(hole(i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)): m.face(inner, [(u, .09) for u, _ in (U(d0, t0), U(d1, t0), U(d1, t1), U(d0, t1))], tex)
            if hole(i, j): continue
            m.face([at(d, t) for d, t in ((d0, t0), (d1, t0), (d1, t1), (d0, t1))], [U(d0, t0), U(d1, t0), U(d1, t1), U(d0, t1)], tex, smooth)
            for (a, b), (di, dj) in ((((d0, t0), (d0, t1)), (-1, 0)), (((d1, t1), (d1, t0)), (1, 0)), (((d1, t0), (d0, t0)), (0, -1)), (((d0, t1), (d1, t1)), (0, 1))):
                if hole(i + di, j + dj): m.face([at(*a, -.0004), at(*b, -.0004), at(*b, -thick), at(*a, -thick)], [U(*a), U(*b), U(*b), U(*a)], tex); m.face([at(*a, -thick), at(*b, -thick), at(*b, -.0008), at(*a, -.0008)], [U(*a), U(*b), U(*b), U(*a)], tex)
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

def shoe(name, tex, upper, sole, laces=None, sock=True, tab=None):
    m = Mesh()
    if sock: m.loft([(.095, .037, .041, 0, -.004), (.01, .038, .044, 0, -.002), (-.04, .037, .044, 0, 0)], "sock", 8, (0, .4, 1, .05), caps=(False, False))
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
