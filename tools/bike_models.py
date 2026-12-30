"""Every bike part the garage has. Called from bike() in build_models.py; the paint is in bike_tex.py.
A part is named <What>_<key>, with the key it has in Game.PARTS. All frames share their axles, cranks, saddle and steering axis, so everybody fits on every one."""
from math import sin, cos, tan, pi, tau, radians, asin, hypot, atan2
from mathutils import Vector
from meshlib import Mesh

AX_R, AX_F, BB = (0, -.485, .34), (0, .505, .34), (0, -.075, .295)
SEAT, HT, HB, STEER = (0, -.235, .80), (0, .345, .845), (0, .388, .69), (0, .36, .78)
CHAIN_X, COG = .046, .032
TYRE = .3395                                                                      # how far out the tread is
CHROME = "shine#c4ccd8"
DOWN, REST = (1, 0, .5, 1), (.5, 0, 0, 1)                                         # where on its sheet a tube finds its paint
ALL = (1, 0, 0, 1)                                                                # the small ones have one paint for every tube


# ------------------------------------------------------------ frames
def bow(a, b, c, n=6):
    """From a to c, pulled toward b on the way."""
    a, b, c = Vector(a), Vector(b), Vector(c); return [a.lerp(b, k / n).lerp(b.lerp(c, k / n), k / n) for k in range(n + 1)]

def down(r, gap=.0125, foot=(-.082, .303)):
    """Both ends of a straight down tube this thick: from the bottom bracket past the front tire, with this much daylight, to the head tube."""
    y, z = AX_F[1] - foot[0], AX_F[2] - foot[1]; slope = tan(atan2(z, y) + asin((TYRE + gap + r) / hypot(y, z))); lean = (HT[1] - HB[1]) / (HT[2] - HB[2])
    top = (foot[1] + slope * (HB[1] - lean * HB[2] - foot[0])) / (1 - slope * lean); return Vector((0, *foot)), Vector((0, HB[1] + lean * (top - HB[2]), top))

def bent(m, pts, r, tex, uv, r1=None, n=6, flat=1.0):
    """A tube through these points, mitered where it bends, with one stretch of paint from end to end."""
    N = len(pts) - 1; r1 = r if r1 is None else r1; pts = [Vector(p) for p in pts]; rings = []
    for k, p in enumerate(pts):
        d = (pts[min(k + 1, N)] - pts[max(k - 1, 0)]).normalized(); s = d.cross(Vector((1, 0, 0))).normalized(); t = d.cross(s); q = r + (r1 - r) * k / N
        rings.append([p + s * cos(tau * i / n) * q + t * sin(tau * i / n) * q * flat for i in range(n)])
    for k in range(N):
        va, vb = (uv[1] + (uv[3] - uv[1]) * (k + j) / N for j in (0, 1))
        for i in range(n):
            j = (i + 1) % n; ua, ub = (uv[0] + (uv[2] - uv[0]) * h / n for h in (i, i + 1)); m.face([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]], [(va, ua), (va, ub), (vb, ub), (vb, ua)], tex, True)

def finish(m, top, saddle="2a2a2e", aero=False, whole=True):
    """What every frame has: dropouts, bottom bracket, headset, seatpost, saddle and the cog. whole: False without the headset and the seatpost."""
    for s in (-1, 1):
        m.box((s * .06, AX_R[1] - .012, AX_R[2]), (.008, .06, .03), "metal"); m.tube((s * .05, AX_R[1], AX_R[2]), (s * .078, AX_R[1], AX_R[2]), .013, "metal", n=6, caps=True)
    m.tube((-.036, BB[1], BB[2]), (.036, BB[1], BB[2]), .024, "metal", n=8, caps=True)
    if whole: m.tube((0, .392, .675), HB, .024, "metal", n=8); m.tube(HT, (0, .342, .858), .024, "metal", n=8); m.tube(top, (0, -.262, .93), .027, "noise#1c1e24", .023, 8, flat=.42) if aero else m.tube(top, (0, -.262, .925), .0135, "metal")
    m.box((0, -.262, .932), (.03, .09, .02), "metal")
    m.loft([(-.385, .062, .018, 0, .965), (-.33, .070, .022, 0, .958), (-.24, .038, .020, 0, .952), (-.13, .018, .015, 0, .950), (-.105, .010, .010, 0, .946)], "noise#" + saddle, 8, axis="y")
    m.tube((.040, AX_R[1], AX_R[2]), (.052, AX_R[1], AX_R[2]), COG + .002, "metal", n=10, caps=True)

def stays(m, top, r, tex, uv=ALL, chrome=False):
    for s in (-1, 1):
        m.tube((s * .022, BB[1] - .03, BB[2]), (s * .058, AX_R[1], AX_R[2]), r * .62, CHROME if chrome and s > 0 else tex, r * .5, 5, uv)
        if top: m.tube((s * .015, top[1], top[2] - .01), (s * .058, AX_R[1], AX_R[2]), r * .5, tex, r * .42, 5, uv)

def fork(name, tex, r, uv=ALL, flat=1.0, tips=None, extra=None):
    """tips: another material for the lower half of the legs."""
    f = Mesh(); f.tube((0, .388, .69), (0, .398, .665), .024, tex, uv=uv)
    for s in (-1, 1):
        a, b = Vector((s * .046, .404, .650)), Vector((s * .050, .505, .34)); half = a.lerp(b, .42)
        f.tube((s * .012, .396, .672), a, r * .85, tex, n=5, uv=uv, caps=True)
        if tips: f.tube(a, half, r * .85, tex, r * .72, 5, uv, flat=flat); f.tube(half, b, r * .73, tips, r * .5, 5, flat=flat)
        else: f.tube(a, b, r * .85, tex, r * .5, 5, uv, flat=flat)
        f.tube((s * .05, .505, .34), (s * .07, .505, .34), .012, "metal", n=6, caps=True)
    if extra: extra(f)
    f.build("Fork_" + name, STEER)

def straight(key, r, flat=1.0, top=SEAT, uv=ALL, rest=ALL, saddle="2a2a2e", extra=None, tips=None, chrome=False, tex=None, back=stays, wash=False):
    """Two triangles, as frames have been since 1890. wash: see across()."""
    tex = tex or "frame_" + key; m = Mesh()
    m.tube(top, HT, r, tex, uv=rest, flat=flat); m.tube(*down(r * 1.25), r * 1.25, tex, uv=uv, flat=flat); m.tube(BB, top, r * 1.05, tex, uv=rest, flat=flat); m.tube(HB, HT, .021, tex, n=8, uv=rest)
    back(m, top, r, tex, rest, chrome); finish(m, top, saddle)
    if extra: extra(m, tex)
    if wash: across(m, tex)
    m.build("Frame_" + key); fork(key, tex, r, rest, flat, tips, (lambda f: across(f, tex)) if wash else None)

def across(m, tex):
    """One wash of color from the back axle to the front one: what is painted from the lower half of the sheet takes its place along it from where it is, not from its tube."""
    for f, uv, k in zip(m.f, m.uv, m.m):
        if m.mats[k] == tex and max(v for _, v in uv) <= .5: uv[:] = [((m.v[j][1] + .50) / 1.02, v) for j, (_, v) in zip(f, uv)]

def fender(m, axle, a0, a1, tex, n=9, r=.358, w=.027):
    for k in range(n):
        p = [[(x, axle[1] + q * cos(a), axle[2] + q * sin(a)) for x, q in ((-w, r - .010), (-w * .5, r), (w * .5, r), (w, r - .010))] for a in (radians(a0 + (a1 - a0) * (k + i) / n) for i in (0, 1))]
        for i in range(3): m.quad(p[0][i], p[0][i + 1], p[1][i + 1], p[1][i], tex, (i / 3, 0, (i + 1) / 3, 1), double=True)

def plate(m, outline, w, bevel, tex, box):
    """A slab with this outline (y, z), counter-clockwise seen from the right, its edges beveled. box: the y0, z0, y1, z1 its paint covers."""
    N = len(outline); P = [Vector(p) for p in outline]; inner = []
    for i in range(N):
        a, b = (P[i] - P[i - 1]).normalized(), (P[(i + 1) % N] - P[i]).normalized(); n = Vector((-(a.y + b.y), a.x + b.x)); inner.append(P[i] + n * bevel / max(n.length_squared / 2, .5))
    y0, z0, y1, z1 = box
    def uv(p, s): u, v = (p[0] - y0) / (y1 - y0), (p[1] - z0) / (z1 - z0); return (u, .5 + v / 2) if s > 0 else (1 - u, v / 2)
    for s in (1, -1):
        face = [(s * w, *p) for p in inner]; at = [uv(p, s) for p in inner]; m.face(face[::s], at[::s], tex)
        for i in range(N):
            j = (i + 1) % N; q = [(s * w * .45, *P[i]), (s * w * .45, *P[j]), (s * w, *inner[j]), (s * w, *inner[i])]; t = [uv(P[i], s), uv(P[j], s), uv(inner[j], s), uv(inner[i], s)]; m.face(q[::s], t[::s], tex)
    for i in range(N):
        j = (i + 1) % N; k = w * .45; m.face([(-k, *P[i]), (-k, *P[j]), (k, *P[j]), (k, *P[i])], [uv(P[i], 1), uv(P[j], 1), uv(P[j], 1), uv(P[i], 1)], tex)

def blade(m, st, tex, box, nose=0, ends=(True, True)):
    """An aero tube: a drop in section, blunt in front, cut off behind. st: (edge, other edge, half width[, x]) from end to end, the edges as (y, z).
    nose: which of the two is the front. box: the u0, v0, u1, v1 of its paint, v from the top of the sheet: the left side in the upper half, the right one below, first edge in the middle.
    ends: which ones are closed."""
    drop = [(0, .35), (.12, .82), (.38, 1), (1, .5)]; drop = [(1 - k, w) for k, w in drop[::-1]] if nose else drop
    st = [(Vector(a), Vector(b), w, (x or [0])[0]) for a, b, w, *x in st]; mid = [(a + b) / 2 for a, b, *_ in st]; run = [0]; u0, v0, u1, v1 = box
    for p, q in zip(mid, mid[1:]): run.append(run[-1] + (q - p).length)
    d, e = mid[1] - mid[0], st[0][1] - st[0][0]; turn = 1 if d.x * e.y - d.y * e.x < 0 else -1; rings = []
    for (a, b, w, x), r in zip(st, run):
        side = lambda s: [((x + s * w * t, *a.lerp(b, k)), (u0 + (u1 - u0) * r / run[-1], 1 - v0 - (v1 - v0) * (.5 + s * k * .49))) for k, t in drop]; rings.append((side(1), side(-1)))
    def skin(*c): m.face(*zip(*c[::turn]), tex, True)
    for (r0, l0), (r1, l1) in zip(rings, rings[1:]):
        for i in range(3): skin(r0[i], r0[i + 1], r1[i + 1], r1[i]); skin(l0[i + 1], l0[i], l1[i], l1[i + 1])
        skin(l0[0], r0[0], r1[0], l1[0]); skin(r0[3], (l0[3][0], r0[3][1]), (l1[3][0], r1[3][1]), r1[3])      # one line of paint across the far edge
    for (r, l), way, shut in ((rings[0], -1, ends[0]), (rings[-1], 1, ends[1])):
        if shut: m.face(*zip(*(r + l[::-1])[::way * turn]), tex)

def frames():
    def taped(m, tex):
        r = .0165; a, b = down(r * 1.25); m.tube((0, .02, .825), (0, .10, .835), r * 1.35, "noise#26262a"); m.tube(a.lerp(b, .38), a.lerp(b, .48), r * 1.42, "noise#c8c8c0"); m.tube((0, -.17, .59), (0, -.18, .64), r * 1.4, "noise#e8641c")
    def gusset(m, tex): m.quad((0, -.19, .60), (0, -.11, .40), (0, -.02, .36), (0, -.10, .52), tex, double=True)
    def locked(m, tex): m.tube((0, -.13, .44), (0, -.145, .485), .024, "noise#1c1c20"); m.tube((0, .06, .826), (0, .13, .832), .021, "noise#d8c020")      # a frame lock's leftover bracket, tape
    P = (0, -.237, .81)
    straight("beater", .0165, extra=taped); straight("beater_primer", .0165, extra=locked, saddle="6a4a3a")
    straight("keirin_dusk", .0155, top=P, uv=DOWN, rest=REST, saddle="7a4426", tex="dusk_yuyake", wash=True)
    straight("lopro", .026, .55, (0, -.222, .76), extra=gusset)

    def lugs(m, tex, metal=CHROME):                                               # a sleeve on every joint, drawn out to a point
        r = .0155; foot, join = down(r * 1.25)
        for a, b, k in ((HT, P, 1), (join, foot, 1.25), (P, HT, 1), (foot, join, 1.25), (P, BB, 1.05), (BB, P, 1.05)):
            a, b = Vector(a), Vector(b); d = (b - a).normalized(); m.tube(a, a + d * .052, r * k * 1.30, metal, r * k * 1.16, 8); m.tube(a + d * .052, a + d * .088, r * k * 1.16, metal, r * k * .98, 8)
        for a, b, k in ((HB, HT, .42), (HT, HB, .24)): a, b = Vector(a), Vector(b); m.tube(a, a.lerp(b, k), .0245, metal, .0235, 8)
    straight("keirin_lugs", .0155, top=P, uv=DOWN, rest=REST, saddle="8a4a26", extra=lugs, tips=CHROME, chrome=True)

    candy = "satin#18b0b0"
    straight("keirin_speckle", .0160, top=P, uv=DOWN, rest=REST, saddle="ff5a7a", extra=lambda m, tex: lugs(m, tex, candy), tips=candy, tex="satin_speckle")
    def curly(m, top, r, tex, uv, chrome):                                        # stays with a wave in them: older than anyone who can explain why
        for s in (-1, 1):
            for a, b, w, size in (((s * .015, top[1], top[2] - .01), (s * .058, AX_R[1], AX_R[2]), .026, r * .5), ((s * .022, BB[1] - .03, BB[2]), (s * .058, AX_R[1], AX_R[2]), .013, r * .62)):
                a, b = Vector(a), Vector(b); d = (b - a).normalized(); n = Vector((0, -d.z, d.y)); bent(m, [a.lerp(b, k / 14) + n * w * sin(tau * k / 14) * sin(pi * k / 14) for k in range(15)], size, tex, uv, size * .85, 5)
    brass = "shine#d8b050"; straight("keirin_curl", .0155, top=P, uv=DOWN, rest=REST, saddle="a86a3a", extra=lambda m, tex: lugs(m, tex, brass), tips=brass, back=curly)
    straight("keirin_curl_perm", .0155, top=P, uv=DOWN, rest=REST, saddle="f0e6da", extra=lugs, tips=CHROME, back=curly, tex="satin_perm")

    def crate(m, tex):                                                            # a rack, and a crate that belongs to somebody
        for s in (-1, 1): m.tube((s * .060, AX_R[1] - .01, AX_R[2] + .02), (s * .055, -.55, .712), .006, "metal", n=5); m.tube((s * .055, -.30, .712), (s * .055, -.70, .712), .006, "metal", n=5)
        for y in (-.40, -.55, -.69): m.tube((-.055, y, .712), (.055, y, .712), .005, "metal", n=5)
        x, y0, y1, z0, z1 = .125, -.70, -.415, .722, .900; p = [(x, y0), (x, y1), (-x, y1), (-x, y0)]
        for (ax, ay), (bx, by) in zip(p, p[1:] + p[:1]): m.quad((ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1), "cover_crate"); m.quad((bx * .96, by, z0), (ax * .96, ay, z0), (ax * .96, ay, z1), (bx * .96, by, z1), "cover_crate")
        m.quad((-x, y0, z0), (x, y0, z0), (x, y1, z0), (-x, y1, z0), "noise#1c4694", double=True)
        for k, (cx, cy) in enumerate(((-.06, -.62), (.05, -.63), (-.05, -.50), (.06, -.49))): m.tube((cx, cy, z0), (cx, cy, z0 + .15), .036, "noise#f4f2ea", n=8); m.tube((cx, cy, z0 + .15), (cx, cy, z0 + .20), .036, "noise#f4f2ea", .018, 8); m.tube((cx, cy, z0 + .20), (cx, cy, z0 + .215), .021, "noise#" + ("d8302c", "2a9a4a")[k % 2], n=8, caps=True)
    straight("beater_milk", .0170, uv=DOWN, rest=REST, saddle="f0dcb0", extra=crate)

    for key, tex, saddle in (("keirin_bend", "frame_keirin_bend", "f0eef4"), ("keirin_bend_black", "flake_sulk", "1c1c22")):      # the seat tube makes room for the wheel
        m = Mesh(); top = (0, -.237, .80)
        m.tube(top, HT, .0165, tex, uv=REST); m.tube(*down(.024), .024, tex, uv=DOWN, n=8); bent(m, bow(BB, (0, -.015, .60), top, 8), .0175, tex, REST, n=8); m.tube(HB, HT, .022, tex, n=8, uv=REST)
        for s in (-1, 1):
            m.tube((s * .022, BB[1] - .03, BB[2]), (s * .058, AX_R[1], AX_R[2]), .0105, tex, .008, 5, REST); bent(m, bow((s * .015, -.225, .785), (s * .060, -.40, .66), (s * .058, AX_R[1], AX_R[2]), 5), .009, tex, REST, .007, 5)
        finish(m, top, saddle); m.build("Frame_" + key); fork(key, tex, .0165, REST)

    key = "beater_mixte"; tex = "frame_" + key; m = Mesh()                        # no top tube: a thin one on either side, all the way to the axle
    m.tube(*down(.0185, .030), .0185, tex, uv=DOWN); m.tube(BB, SEAT, .0165, tex, uv=REST); m.tube(HB, HT, .021, tex, n=8, uv=REST); stays(m, SEAT, .0165, tex, REST)
    for s in (-1, 1): m.tube((s * .020, .350, .815), (s * .058, AX_R[1], AX_R[2]), .0085, tex, .0075, 5, REST)
    fender(m, AX_R, 40, 188, "noise#f0e8d0"); finish(m, SEAT, "8a4a26"); m.build("Frame_" + key)
    fork(key, tex, .0165, REST, extra=lambda f: fender(f, AX_F, 72, 206, "noise#f0e8d0"))

    key = "beater_klunk"; tex = "frame_" + key; m = Mesh(); top = (0, -.228, .775)       # a paper boy's bike: everything is bent, with a tank to hold nothing
    bent(m, bow(top, (0, .08, .915), (0, .347, .838)), .0175, tex, REST, n=8); bent(m, bow(down(0)[0], (0, .210, .632), (0, .381, .714), 8), .0205, tex, DOWN, n=8); m.tube(BB, top, .0175, tex, uv=REST); m.tube(HB, HT, .024, tex, n=8, uv=REST)
    for s in (-1, 1):
        bent(m, bow((s * .012, .372, .745), (s * .030, .10, .725), (s * .026, -.17, .625)), .0095, tex, REST); bent(m, bow((s * .026, -.17, .625), (s * .042, -.37, .55), (s * .058, AX_R[1], AX_R[2])), .0095, tex, REST, .008)
        q = [(s * .019, -.10, .690), (s * .019, .30, .762), (s * .019, .30, .838), (s * .019, -.07, .826)]; m.quad(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), "frame_tank")
    stays(m, None, .0175, tex, REST); finish(m, top, "3a2418"); m.build("Frame_" + key); fork(key, tex, .0175, REST)

    for key in ("lopro_wind", "lopro_lime"):                                      # a pursuit frame: a top tube that is taller than the stem behind it, a seat tube cut round the back wheel, stays that run on from the seat in one line, a fork as deep as the down tube
        tex = "frame_" + key; m = Mesh(); row = lambda r0, r1, u0=0, u1=1: (u0, r0 / 640, u1, r1 / 640)
        foot, join = down(0, .0165, (-.030, .272)); d = (join - foot).normalized(); up = Vector((0, -d.z, d.y)); low = lambda k: foot.lerp(join, k); pair = lambda k, deep, w: (tuple((low(k) + up * deep)[1:]), tuple(low(k)[1:]), w)
        blade(m, [((-.128, .352), (-.076, .232), .026), ((-.074, .392), (-.040, .262), .027), pair(.10, .098, .025), pair(.35, .090, .024), pair(.70, .086, .024), pair(.94, .092, .025)], tex, row(0, 128), nose=1, ends=(True, False))
        blade(m, [((-.236, .826), (-.226, .716), .013), ((-.176, .832), (-.166, .716), .0165), ((-.138, .836), (-.132, .744), .018), ((-.100, .839), (-.096, .772), .019), ((-.050, .843), (-.048, .785), .0195), ((.080, .851), (.080, .795), .0195), ((.210, .858), (.208, .800), .0205), ((.262, .861), (.256, .788), .0215), ((.314, .863), (.310, .764), .022)], tex, row(128, 256))
        blade(m, [pair(.86, .088, .0245), ((.262, .752), (.402, .694), .0275), ((.268, .800), (.394, .752), .0275), ((.290, .828), (.384, .806), .026), ((.300, .836), (.376, .826), .021)], tex, row(512, 640), nose=1, ends=(False, True))
        blade(m, [((-.044, .300), (-.120, .262), .0255), ((-.058, .356), (-.134, .360), .024), ((-.090, .420), (-.137, .420), .020), ((-.108, .490), (-.150, .478), .0175), ((-.121, .560), (-.176, .540), .0165), ((-.132, .630), (-.208, .600), .016), ((-.142, .690), (-.236, .650), .0155), ((-.152, .745), (-.244, .722), .015), ((-.165, .800), (-.238, .806), .014)], tex, row(256, 320, 0, .4))
        blade(m, [((-.176, .800), (-.228, .800), .010), ((-.206, .880), (-.262, .880), .011), ((-.212, .908), (-.284, .908), .012), ((-.206, .926), (-.306, .926), .012)], tex, row(256, 320, .9, 1))
        for s in (-1, 1):
            blade(m, [((-.236, .812), (-.180, .690), .0085, s * .0065), ((-.262, .766), (-.216, .642), .0095, s * .011), ((-.312, .678), (-.262, .596), .0095, s * .026), ((-.390, .542), (-.336, .488), .0085, s * .042), ((-.488, .372), (-.430, .352), .007, s * .060)], tex, row(256, 320, .4, .85))
            blade(m, [((-.532, .366), (-.528, .318), .007, s * .060), ((-.440, .362), (-.420, .292), .008, s * .055), ((-.240, .352), (-.226, .256), .009, s * .034), ((-.148, .356), (-.136, .240), .011, s * .020), ((-.090, .360), (-.072, .232), .012, s * .013)], tex, row(320, 384))
        m.tube((0, .3445, .826), (0, .341, .858), .0165, CHROME, n=10, caps=True)      # the steerer shows between frame and stem, as it does on the real ones
        finish(m, None, "141418", whole=False); m.build("Frame_" + key)
        f = Mesh()
        for s in (-1, 1):
            blade(f, [((.408, .690), (.330, .660), .015, s * .011), ((.424, .656), (.346, .634), .012, s * .032), ((.448, .590), (.372, .568), .0105, s * .038), ((.500, .442), (.424, .424), .010, s * .044), ((.532, .346), (.462, .334), .008, s * .048), ((.530, .318), (.484, .314), .007, s * .048)], tex, row(384, 512)); f.tube((s * .04, .505, .34), (s * .060, .505, .34), .012, "metal", n=6, caps=True)
        f.build("Fork_" + key, STEER)

    for key, tex in (("lopro_fudge", "satin_fudge"), ("lopro_fudge_viz", "frame_fudge_viz")):      # one drop of carbon after another, webbed at the joints, tight round both wheels
        m = Mesh(); row = lambda r0, r1, u0=0, u1=1: (u0, r0 / 640, u1, r1 / 640)
        blade(m, [((-.100, .424), (-.066, .262), .029), ((-.040, .424), (-.012, .345), .027), ((-.004, .434), (.038, .391), .023), ((.135, .575), (.185, .525), .022), ((.275, .717), (.330, .657), .023)], tex, row(0, 128), nose=1, ends=(True, False))
        blade(m, [((-.262, .818), (-.232, .668), .018), ((-.195, .820), (-.162, .692), .019), ((-.098, .826), (-.088, .794), .017), ((.232, .845), (.230, .811), .017), ((.284, .851), (.272, .774), .015), ((.330, .857), (.322, .770), .010)], tex, row(128, 256))
        blade(m, [((.275, .717), (.330, .657), .023), ((.267, .748), (.406, .694), .027), ((.270, .790), (.390, .764), .027), ((.284, .852), (.366, .864), .025)], tex, row(512, 640), nose=1, ends=(False, True))
        blade(m, [((-.050, .300), (-.130, .345), .026), ((-.100, .430), (-.141, .437), .020), ((-.122, .500), (-.169, .510), .017), ((-.148, .575), (-.207, .580), .016), ((-.162, .640), (-.227, .628), .016), ((-.170, .690), (-.235, .674), .006)], tex, row(256, 320, 0, .4))
        blade(m, [((-.186, .780), (-.254, .780), .013), ((-.212, .880), (-.280, .880), .012), ((-.218, .908), (-.290, .908), .012), ((-.212, .926), (-.312, .926), .012)], tex, row(256, 320, .9, 1))
        for s in (-1, 1):
            blade(m, [((-.532, .380), (-.532, .312), .007, s * .060), ((-.400, .356), (-.400, .306), .008, s * .054), ((-.190, .340), (-.190, .284), .009, s * .034), ((-.085, .335), (-.085, .258), .012, s * .020)], tex, row(320, 384))
            blade(m, [((-.186, .672), (-.176, .600), .012, s * .007), ((-.245, .664), (-.220, .592), .012, s * .020), ((-.300, .612), (-.262, .556), .010, s * .033), ((-.530, .382), (-.474, .360), .007, s * .060)], tex, row(256, 320, .4, .85))
        finish(m, None, "141418", whole=False); m.build("Frame_" + key)
        f = Mesh()
        for s in (-1, 1):
            blade(f, [((.408, .696), (.329, .659), .015, s * .011), ((.422, .660), (.345, .630), .012, s * .033), ((.470, .505), (.410, .490), .010, s * .040), ((.527, .348), (.480, .338), .008, s * .047), ((.516, .322), (.492, .320), .007, s * .047)], tex, row(384, 512)); f.tube((s * .04, .505, .34), (s * .058, .505, .34), .012, "metal", n=6, caps=True)
        f.build("Fork_" + key, STEER)

    for key, tex, seat in (("lopro_gas", "oil_gas", "141418"), ("lopro_gas_pearl", "pearl_gas", "e8e6ee")):      # the opposite: a down tube cut round the front wheel, and a fork that nearly rubs it
        m = Mesh()
        hug = [(AX_F[1] + .366 * cos(radians(a)), AX_F[2] + .366 * sin(radians(a))) for a in (184, 170, 156, 142, 128, 113)]
        out = [(-.118, .262), (-.05, .240), (.05, .262)] + hug + [(.388, .690), (.366, .868), (.300, .868), (.276, .770), (.190, .640), (.090, .505), (-.010, .415), (-.092, .390)]
        plate(m, out, .020, .012, tex + "_plate", (-.14, .22, .42, .90)); m.tube((0, -.208, .792), (0, .325, .838), .027, tex, .027, 8, REST, flat=.5); m.tube(BB, (0, -.226, .800), .047, tex, .034, 8, REST, caps=True, flat=.36)
        for s in (-1, 1):
            m.tube((s * .018, BB[1] - .01, BB[2] + .008), (s * .058, AX_R[1], AX_R[2]), .033, tex, .016, 8, REST, caps=True, flat=.38); m.tube((s * .012, -.140, .548), (s * .034, -.235, .492), .016, tex, .015, 6, REST, flat=.45); m.tube((s * .034, -.235, .492), (s * .058, AX_R[1], AX_R[2]), .015, tex, .012, 6, REST, flat=.45)
        finish(m, (0, -.226, .800), seat, True); m.build("Frame_" + key)
        f = Mesh(); f.tube((0, .418, .676), (0, .386, .866), .026, tex, .020, 8, REST, caps=True, flat=.62)
        for s in (-1, 1): f.tube((s * .024, .404, .712), (s * .030, .505, .328), .038, tex, .025, 8, REST, caps=True, flat=.24); f.tube((s * .02, .505, .34), (s * .056, .505, .34), .012, "metal", n=6, caps=True)
        f.build("Fork_" + key, STEER)

    key = "lopro_mono"; tex = "frame_" + key; m = Mesh()                          # one slab, half a fork
    hug = [(AX_R[1] + .362 * cos(radians(a)), AX_R[2] + .362 * sin(radians(a))) for a in (-10, 5, 20, 35, 48, 58)]
    front = [(AX_F[1] + .366 * cos(radians(a)), AX_F[2] + .366 * sin(radians(a))) for a in (184, 170, 156, 142, 128, 113)]
    out = [(-.125, .250), (-.05, .238), (.05, .262)] + front + [(.392, .692), (.372, .866), (.312, .866), (.262, .790), (.16, .655), (.05, .565), (-.05, .570), (-.115, .660), (-.190, .812), (-.262, .812), (-.335, .690)] + hug[::-1]
    plate(m, out, .021, .013, tex, (-.52, .22, .42, .90)); m.tube((0, .394, .676), HT, .027, "noise#14141a", n=8)
    for s in (-1, 1): m.tube((s * .020, BB[1] - .01, BB[2] + .010), (s * .058, AX_R[1], AX_R[2]), .036, "noise#14141a", .018, 6, flat=.36)
    finish(m, (0, -.226, .795), "ff2f7a", True); m.build("Frame_" + key)
    f = Mesh(); f.tube((0, .386, .700), (0, .402, .660), .032, "noise#14141a", n=8, caps=True); f.tube((0, .398, .680), (-.062, .406, .650), .026, "noise#14141a", .030, 6, caps=True)
    f.tube((-.062, .404, .672), (-.062, .505, .325), .036, "noise#f2f2f0", .024, 8, caps=True, flat=.40); f.tube((-.07, .505, .34), (.050, .505, .34), .012, "metal", n=6, caps=True); f.build("Fork_" + key, STEER)


# ------------------------------------------------------------ bars
GOLD, BLACK, CARBON = "shine#eaa81c", "shine#34343f", "satin_carbon"

def bars():
    def bar(name, build, stem_to, metal="metal", *grips):
        """metal: the bar and its stem. grips: what is wrapped round the ends, always "noise#...": BikeVisual puts another color on whatever is called that."""
        m = Mesh(); m.tube((0, .343, .850), (0, .340, .905), .018, metal, n=6, caps=True); m.tube((0, .342, .885), stem_to, .015, metal, n=6, caps=True); build(m, metal, *grips)
        if metal != "metal": m.tube((-.021, *stem_to[1:]), (.021, *stem_to[1:]), .0185, metal, n=10, caps=True)      # a clamp round the middle
        m.build("Bars_" + name, STEER)
    def wrap(m, pts, r, tape, n=7):                                             # the pattern repeats every 8 cm, however the bar bends
        long = [(Vector(b) - Vector(a)).length / .08 for a, b in zip(pts, pts[1:])]
        for k, (a, b) in enumerate(zip(pts, pts[1:])): m.tube(a, b, r, tape, n=n, caps=True, uv=(0, sum(long[:k]), 1, sum(long[:k + 1])))
    def chop(m, metal, left, right, end="metal"):                               # hacksawed flats, mismatched grips
        for s, g in ((-1, left), (1, right)):
            m.path([(0, .425, .90), (s * .09, .420, .905)], .0125, metal); wrap(m, [(s * .085, .420, .905), (s * .205, .400, .910)], .0175, g); m.tube((s * .205, .400, .910), (s * .213, .399, .910), .0195, end, n=7, caps=True)
    def rise(m, metal, grip):                                                   # up a little on the way out, then sawed off all the same
        for s in (-1, 1):
            bent(m, [(0, .425, .900), (s * .034, .425, .900), (s * .046, .424, .903), (s * .074, .418, .935), (s * .088, .416, .940), (s * .100, .414, .941)], .0125, metal, ALL, n=8)
            wrap(m, [(s * .097, .4145, .941), (s * .207, .398, .946)], .0175, grip, 8); [m.tube((s * x, .4145 - (x - .097) * .15, .941 + (x - .097) * .045), (s * (x + .007), .4145 - (x - .090) * .15, .941 + (x - .090) * .045), .0198, grip, n=8, caps=True) for x in (.097, .200)]
    def bull(m, metal, tape):
        for s in (-1, 1):
            m.path([(0, .43, .90), (s * .19, .43, .90), (s * .20, .47, .905)], .0125, metal); wrap(m, [(s * .20, .47, .905), (s * .20, .56, .935), (s * .20, .60, .965)], .017, tape)
    def drop(m, metal, tape):
        for s in (-1, 1):
            m.path([(0, .43, .895), (s * .15, .44, .885), (s * .19, .50, .875)], .0125, metal); wrap(m, [(s * .19, .50, .875), (s * .20, .555, .83), (s * .20, .545, .775), (s * .20, .48, .755), (s * .20, .40, .755)], .0165, tape)
    grey = "noise#26262a"; soot = "noise#2b2b32"
    bar("chop", chop, (0, .425, .90), "metal", "noise#c2271f", grey); bar("chop_rise", rise, (0, .425, .90), CHROME, "noise#b8783c")
    bar("chop_black", chop, (0, .425, .90), BLACK, soot, soot, BLACK); bar("chop_gold", chop, (0, .425, .90), GOLD, soot, soot, GOLD)
    bar("bull", bull, (0, .43, .90), "metal", "noise#e8e0cc"); bar("bull_black", bull, (0, .43, .90), BLACK, soot); bar("bull_gold", bull, (0, .43, .90), GOLD, soot)
    bar("drop", drop, (0, .43, .895), "metal", "noise#1f8a8a"); bar("drop_black", drop, (0, .43, .895), BLACK, soot); bar("drop_gold", drop, (0, .43, .895), GOLD, soot)

    m = Mesh(); K = CARBON                                                        # stem and bar in one piece: a wing on top, hooks that grow out of it
    m.tube((0, .3435, .848), (0, .3415, .884), .025, K, .024, 10, (0, 0, 2, .5))
    blade(m, [((.312, .908), (.318, .882), .014), ((.332, .914), (.334, .874), .023), ((.372, .912), (.372, .876), .022), ((.412, .908), (.414, .880), .026), ((.436, .902), (.440, .886), .040)], K, (0, 0, 2.5, 2))
    for s in (-1, 1):
        m.loft([(0, .030, .0125, .434, .895), (s * .045, .029, .0115, .434, .895), (s * .100, .025, .0100, .440, .892), (s * .145, .020, .0100, .454, .887), (s * .172, .0155, .0115, .473, .882), (s * .186, .0135, .0130, .492, .877)], K, 10, (0, 0, 2, 5), axis="x", caps=(False, True))
        hook = [(s * .184, .488, .878), (s * .194, .520, .866), (s * .199, .544, .845), (s * .200, .556, .818), (s * .200, .553, .790), (s * .200, .535, .768), (s * .200, .505, .757), (s * .200, .465, .754)]
        bent(m, hook, .0135, K, (0, 0, 2, 7), n=8); bent(m, [hook[3], hook[4], hook[5], hook[6], hook[7], (s * .200, .395, .754)], .0160, soot, (0, 0, 1, 2.5), n=8); m.tube((s * .200, .397, .754), (s * .200, .390, .754), .0165, K, n=8, caps=True)
    m.build("Bars_drop_aero", STEER)


# ------------------------------------------------------------ wheels. "Wheel_<key>_rear" where the back one is another; origin on the axle
def tyre(m):
    m.wheel_ring([(.0135, .331), (.007, TYRE), (-.007, TYRE), (-.0135, .331)], "tread#202022", 20)
    m.wheel_ring([(.0105, .322), (.0135, .331)], "sidewall#202022", 20); m.wheel_ring([(-.0135, .331), (-.0105, .322)], "sidewall#202022", 20)
    m.tube((-.042, 0, 0), (.042, 0, 0), .016, "metal", n=8, caps=True)

def rim(m, tex, deep, tip=.011):
    m.wheel_ring([(tip, deep), (.0125, .312), (.0125, .322), (-.0125, .322), (-.0125, .312), (-tip, deep), (tip, deep)], tex, 24)

def lettered(m, tex, deep=.268, tip=.0045):
    """The same rim with its faces outward, so there can be words on it. Its paint goes round twice, see stickers() in bike_tex.py."""
    m.wheel_ring([(tip, deep), (-tip, deep), (-.0125, .312), (-.0125, .322), (.0125, .322), (.0125, .312), (tip, deep)], tex, 24, urep=2)

def laced(m, tex, r, x=.007):
    m.disc(x, r, tex); m.disc(-x, r, tex)

def readable(m, x, a, b, c, d, tex):
    """A picture that reads the right way round from either side, x out from the middle on both."""
    o = Vector((x, 0, 0)); m.quad(*[p + o for p in (a, b, c, d)], tex); m.quad(*[p - o for p in (b, a, d, c)], tex)

def card(m, tex, deg=42, r=.195, w=.040, h=.056):
    a = radians(deg); d, t = Vector((0, cos(a), sin(a))), Vector((0, sin(a), -cos(a))); c = d * r; readable(m, .0105, c - t * w - d * h, c + t * w - d * h, c + t * w + d * h, c - t * w + d * h, tex)

def blades(m, n, tex, edge, foot, tip, x=.011):
    """foot, tip: how far a blade reaches either way, at the hub and at the rim."""
    for k in range(n):
        a = tau * k / n; d = Vector((0, cos(a), sin(a))); t = Vector((0, -sin(a), cos(a))); q = [d * .02 - t * foot[0], d * .305 - t * tip[0], d * .305 + t * tip[1], d * .02 + t * foot[1]]; o = Vector((x, 0, 0))
        m.quad(*[p + o for p in q], tex); m.quad(*[p - o for p in (q[1], q[0], q[3], q[2])], tex, (1, 0, 0, 1))
        for i, j in ((0, 1), (2, 3)): m.quad(q[i] + o, q[i] - o, q[j] - o, q[j] + o, edge, double=True)

def lens(m, tex, r=.314, n=24):
    """A closed wheel, thicker in the middle."""
    for s in (1, -1):
        for i in range(n):
            a = [tau * (i + k) / n for k in (0, 1)]; p = [(s * x, q * cos(b), q * sin(b)) for x, q, b in ((.026, .03, a[0]), (.012, r, a[0]), (.012, r, a[1]), (.026, .03, a[1]))]
            uv = [(.5 + s * y / r / 2, .5 + z / r / 2) for _, y, z in p]; m.face(p[::s], uv[::s], tex, True); m.face([(s * .026, 0, 0), p[0], p[3]][::s], [(.5, .5), uv[0], uv[3]][::s], tex, True)

def wheels():
    def wheel(name, *parts):
        m = Mesh(); tyre(m); [p(m) for p in parts]; m.build("Wheel_" + name)
    box = lambda tex, deep=.300: lambda m: rim(m, tex, deep)
    vee = lambda tex, deep=.268: lambda m: rim(m, tex, deep, .0045)
    words = lambda tex: lambda m: lettered(m, tex)
    lace = lambda tex, r=.306, x=.007: lambda m: laced(m, tex, r, x)
    stuck = lambda key, deg=42: lambda m: card(m, "card_" + key, deg)
    wheel("box", box("metal"), lace("spokes"), stuck("box"))
    wheel("box_polish", box("shine#d4dae2"), lace("spokes_dark"), stuck("box_polish"))
    wheel("box_snow", box("noise#f0f0ee"), lace("spokes_snow"), stuck("box_snow"))
    q = [Vector((0, y * .285, z * .285)) for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; sign = lambda m: readable(m, .0125, *q, "cover_sale")
    wheel("box_polo", box("metal"), lace("spokes"), sign); wheel("box_polo_rear", box("metal"), lace("spokes"), stuck("box_polo"), stuck("box", 200))
    wheel("deep", vee("noise#c43a8a"), lace("spokes_dark", .272, .005)); wheel("deep_gold", vee("shine#eaa81c"), lace("spokes", .272, .005))
    wheel("deep_odd", vee("noise#e0a010"), lace("spokes_dark", .272, .005)); wheel("deep_odd_rear", vee("noise#b0122e"), lace("spokes", .272, .005))
    wheel("deep_pair", vee("rim_pair", .238), lace("spokes_pair", .242, .005))
    wheel("deep_white", words("satin#f4f3ee"), lace("spokes_dark", .272, .005)); wheel("deep_lime", words("rim_lime"), lace("spokes_dark", .272, .005)); wheel("deep_blue", words("rim_blue"), lace("spokes", .272, .005))
    wheel("tri", box("noise#d8dce2"), lambda m: blades(m, 3, "noise#d8dce2", "noise#d8dce2", (.045, .045), (.075, .035)))
    wheel("tri_night", box("noise#1a1c24"), lambda m: blades(m, 3, "blade_night", "noise#1a1c24", (.045, .045), (.075, .035)))
    wheel("tri_five", box("noise#f0b41c", .290), lambda m: blades(m, 5, "noise#f0b41c", "noise#c88a10", (.022, .022), (.034, .034)), lambda m: m.tube((-.024, 0, 0), (.024, 0, 0), .040, "noise#e8e8ec", n=10, caps=True))
    wheel("tri_disc", box("noise#d8dce2"), lambda m: blades(m, 3, "noise#d8dce2", "noise#d8dce2", (.045, .045), (.075, .035))); wheel("tri_disc_rear", box("noise#e8e6e2", .310), lambda m: lens(m, "wheel_hypno"))


# ------------------------------------------------------------ cranks, and the chain that fits round each
RINGS = {"steel": .088, "alloy": .096, "disc": .104}

def ring(m, x0, r0, x1, r1, tex, v0=0, v1=1, times=6, n=36):
    """One band of a disc seen from the right, from r0 out to r1, and from the back the same."""
    for i in range(n):
        a, b = tau * i / n, tau * (i + 1) / n; p = [(x0, r0 * cos(a), r0 * sin(a)), (x1, r1 * cos(a), r1 * sin(a)), (x1, r1 * cos(b), r1 * sin(b)), (x0, r0 * cos(b), r0 * sin(b))]; t = [(times * i / n, v0), (times * i / n, v1), (times * (i + 1) / n, v1), (times * (i + 1) / n, v0)]
        m.face(p, t, tex, True); m.face([(.0885 - x, y, z) for x, y, z in p[::-1]], t[::-1], tex, True)      # its middle is at .04425

def edge(m, r, x, tex, n=36, inward=False):
    """The rim of a disc or of a hole in one."""
    for i in range(n):
        a, b = tau * i / n, tau * (i + 1) / n; p = [(.0885 - x, r * cos(a), r * sin(a)), (.0885 - x, r * cos(b), r * sin(b)), (x, r * cos(b), r * sin(b)), (x, r * cos(a), r * sin(a))]; m.face(p[::-1] if inward else p, [(0, 0), (1, 0), (1, 1), (0, 1)], tex, True)

def arms(m, tex, inlay, wide=(.0170, .0105), thick=.0075):
    """Machined: flat faces with their edges taken off, and a pocket of another color down the middle."""
    def at(k): return Vector((.0605 + .0095 * k, 0, -.165 * k)), wide[0] + (wide[1] - wide[0]) * k
    for s in (1, -1):
        turned = lambda p: (s * p[0], p[1], s * p[2]); rings = []
        for k, f in ((-.085, .55), (-.05, .88), (0, 1), (.5, 1), (1, 1), (1.05, .85), (1.075, .5)): c, w = at(k); rings.append([turned(c + Vector((x * thick, y * w * f, 0))) for x, y in ((-1, -1), (.45, -1), (1, -.72), (1, .72), (.45, 1), (-1, 1))])
        for r, q in zip(rings, rings[1:]):
            for i in range(6): j = (i + 1) % 6; m.face([r[i], q[i], q[j], r[j]], [(0, 0), (1, 0), (1, 1), (0, 1)], tex)
        m.face(rings[0], [(.5, .5)] * 6, tex); m.face(rings[-1][::-1], [(.5, .5)] * 6, tex)
        m.face([turned(at(k)[0] + Vector((thick + .0006, y * at(k)[1] * .42, 0))) for k, y in ((.86, -1), (.86, 1), (.20, 1), (.20, -1))], [(0, 0), (0, 1), (1, 1), (1, 0)], inlay)
        m.tube((s * .060, 0, 0), (s * .0800, 0, 0), .0085, inlay, n=10, caps=True)      # the bolt that holds it

def fancy():
    """What people have who weigh their bolts: 53 teeth, three ways to pay for them."""
    def start(): m = Mesh(); m.tube((-.060, 0, 0), (.060, 0, 0), .0145, "metal", n=8, caps=True); return m
    m = start(); ring(m, .0520, .014, .0480, .084, CARBON, 0, 2, 8); ring(m, .0486, .084, .0486, .0885, GOLD); ring(m, .0480, .0885, .0465, .104, "satin#1c1c22"); edge(m, .104, .0465, "satin#1c1c22")      # a closed disc of carbon, a thin line of gold
    for k in range(5): a = tau * k / 5 + .3; o = Vector((0, cos(a) * .076, sin(a) * .076)); m.tube(o + Vector((.047, 0, 0)), o + Vector((.0505, 0, 0)), .0042, GOLD, n=8, caps=True)
    arms(m, CARBON, GOLD); m.build("Crank_disc_carbon")

    m = start(); S = "shine#d4dae2"; D = "satin#2a2c34"                             # one block of aluminum, most of it on the floor of the shop
    ring(m, .0490, .080, .0490, .092, S); ring(m, .0475, .092, .0465, .104, D); edge(m, .104, .0465, D); edge(m, .080, .0490, S, inward=True); ring(m, .0515, .012, .0515, .026, S, n=20); edge(m, .026, .0515, S, 20)
    for k in range(4):                                                            # four arms, each split in two
        a = tau * k / 4 + pi / 4
        for t in (-1, 1): p, q = (Vector((.0475, r * cos(a + t * w), r * sin(a + t * w))) for r, w in ((.022, .10), (.084, .30))); m.tube(p, q, .0070, S, .0055, 6, caps=True, flat=.55)
        o = Vector((0, cos(a) * .0855, sin(a) * .0855)); [m.tube(o * (1) + Vector((.0480, -sin(a) * t * .0245, cos(a) * t * .0245)), o + Vector((.0525, -sin(a) * t * .0245, cos(a) * t * .0245)), .0040, D, n=8, caps=True) for t in (-1, 1)]
    arms(m, S, D); m.build("Crank_disc_mill")

    m = start(); T = "shine_ti"                                                     # titanium that somebody held a torch to: straw in the middle, then plum, then blue
    ring(m, .0515, .014, .0495, .040, T, .98, .72, 1); ring(m, .0485, .070, .0465, .104, T, .45, .02, 1); edge(m, .104, .0465, "shine#8a94a8"); edge(m, .070, .0485, "shine#8a5ab0", inward=True); edge(m, .040, .0495, "shine#c09050")
    for k in range(7):                                                            # seven curved arms
        a = tau * k / 7; w = [(.036, 0), (.047, .10), (.059, .26), (.073, .48)]
        for (r0, d0), (r1, d1), v0, v1 in zip(w, w[1:], (.74, .64, .54), (.64, .54, .44)):
            h0, h1 = .0075 / r0, .0062 / r1; P = lambda r, b, x: (x, r * cos(b), r * sin(b)); q = [P(r0, a + d0 - h0, .0488), P(r1, a + d1 - h1, .0488), P(r1, a + d1 + h1, .0488), P(r0, a + d0 + h0, .0488)]; uv = [(0, v0), (0, v1), (1, v1), (1, v0)]
            m.face(q, uv, T, True); m.face([(.0397, y, z) for _, y, z in q[::-1]], uv[::-1], T, True)
            for i, j in ((1, 0), (3, 2)): m.face([q[i], q[j], (.0397, *q[j][1:]), (.0397, *q[i][1:])], [uv[i], uv[j], uv[j], uv[i]], T)
    arms(m, "shine#a8a49c", "shine#5a6cd8"); m.build("Crank_disc_ti")

def cranks():
    def crank(key, arm, extra=None, ring="", flat=.6, wide=(.0145, .0105)):
        m = Mesh(); m.tube((-.062, 0, 0), (.062, 0, 0), .014, "metal", n=6, caps=True)
        if ring: m.wheel_ring([(.0485, .066), (.0515, .073), (.0515, .083), (.0480, .091), (.0435, .091), (.0435, .066), (.0485, .066)], ring, 30)
        else: m.disc(.046, RINGS[key.split("_")[0]], "ring_" + key)
        if arm:
            for s in (1, -1): m.tube((s * .064, 0, 0), (s * .074, 0, -s * .165), wide[0], arm, wide[1], 5, caps=True, flat=flat)
        if extra: extra(m)
        m.build("Crank_" + key)
    crank("steel", "metal"); crank("steel_creme", "noise#f0e4cc"); crank("steel_heart", CHROME)
    def bar(m):                                                                   # one bar, bent twice; and a hoop to keep your trousers out
        for s in (1, -1): m.path([(s * .030, 0, 0), (s * .058, 0, -s * .014), (s * .066, 0, -s * .040), (s * .074, 0, -s * .165)], .0105, CHROME, n=7)
        m.wheel_ring([(.054, .092), (.060, .098), (.054, .104), (.048, .098), (.054, .092)], CHROME, 24)
    crank("steel_bmx", None, bar)
    crank("alloy", "noise#dfe4ea"); crank("alloy_black", "noise#1e2026")
    def spider(m):
        for k in range(5):
            a = tau * k / 5; d = Vector((0, cos(a), sin(a))); o = Vector((.050, 0, 0)); m.tube(o + d * .010, o + d * .080, .0100, "noise#dfe4ea", .0062, 5, caps=True, flat=.5); m.tube(d * .076 + Vector((.044, 0, 0)), d * .076 + Vector((.0555, 0, 0)), .0048, "metal", n=6, caps=True)
    crank("alloy_spider", "noise#dfe4ea", spider, "shine#9a3cf0"); crank("alloy_gold", "noise#dfe4ea", spider, "shine#eaa81c")
    for key, c in (("blue", "1c58f0"), ("red", "e01824"), ("green", "12a83c")): crank("alloy_" + key, "noise#dfe4ea", spider, "shine#" + c)
    crank("disc", "noise#2c303a"); fancy()
    def teeth(m, n=24):
        for k in range(n): a, b, c = (tau * (k + f) / n for f in (0, 1, .9)); m.quad(*[(.0445, q * cos(w), q * sin(w)) for q, w in ((.099, a), (.120, c), (.110, b), (.099, b))], "metal", double=True)
    crank("disc_saw", "noise#d8401c", teeth, flat=.35, wide=(.024, .013))
    m = Mesh(); m.box((0, 0, 0), (.085, .075, .018), "metal"); m.box((0, .045, .012), (.07, .03, .012), "metal")
    m.quad((-.044, .02, 0), (-.044, .05, .0), (-.03, .045, .075), (-.03, .015, .075), "strap", double=True); m.quad((.044, .02, 0), (.044, .05, .0), (.03, .045, .075), (.03, .015, .075), "strap", double=True)
    m.quad((-.03, .015, .075), (.03, .015, .075), (.03, .045, .075), (-.03, .045, .075), "strap", double=True); m.build("Pedal")

def chains(pitch=.040, half=.0045, tall=.0065):
    """pitch: metres to one repeat of the paint."""
    edge = [(0, 1, 1), (1, .4, .7), (1, -.4, .3), (0, -1, 0), (-1, -.4, .3), (-1, .4, .7)]      # round it once, with a slant to catch the light: sideways, outward, place in the paint
    for key, R in RINGS.items():
        dy, dz = AX_R[1] - BB[1], AX_R[2] - BB[2]; back = atan2(dz, dy); lean = pi / 2 - asin((R - COG) / hypot(dy, dz)); path = []      # lean: from the line between the axles to where the straight runs leave the ring
        for c, r, a0, a1, n in ((BB, R, back + lean, back + 2 * pi - lean, 18), (AX_R, COG, back - lean, back + lean, 8)): path += [(c[1], c[2], a0 + (a1 - a0) * k / n, r) for k in range(n + 1)]
        path = [(y + r * cos(a), z + r * sin(a), cos(a), sin(a)) for y, z, a, r in path]; path.append(path[0]); m = Mesh(); u = 0
        for p, q in zip(path, path[1:]):
            v = u + hypot(q[0] - p[0], q[1] - p[1]) / pitch; at = lambda e, side, out: (CHAIN_X + side * half, e[0] + e[2] * out * tall, e[1] + e[3] * out * tall)
            
            for (s0, o0, w0), (s1, o1, w1) in zip(edge, edge[1:] + edge[:1]): m.face([at(p, s0, o0), at(p, s1, o1), at(q, s1, o1), at(q, s0, o0)], [(u, w0), (u, w1), (v, w1), (v, w0)], "chain#6a5a4a", True)
            u = v
        m.build("Chain_" + key)

    folded(edge, pitch, half, tall)

def folded(edge, pitch, half, tall, runs=6, layers=3, gap=.0165, deep=.0115, long=.150):
    """A chain off the bike, folded up and down the way you carry one home, with the last bit hanging out and a twist tie round its middle."""
    path = []; r = gap / 2; wide = (runs - 1) * gap
    for l in range(layers):
        x = (l - (layers - 1) / 2) * deep
        for k in range(runs):
            up = 1 if k % 2 == 0 else -1; y = (-wide / 2 + k * gap) * (1 if l % 2 == 0 else -1); go = 1 if l % 2 == 0 else -1; end = long / 2 - .010 * ((k * 5 + l * 3) % 4) / 3      # no two folds end level
            path += [(x, y, up * end * (2 * q / 8 - 1), 0) for q in range(9)]
            last = k == runs - 1; dx = deep if last else 0
            if last and l == layers - 1: path += [(x, y + go * .004 * q ** 1.6, up * (end + .009 * q), 0) for q in range(1, 7)]; break
            for q in range(1, 6):                                          # over the top, or under: to the next run, and after the last one to the next layer
                a = pi * q / 6; path.append((x + dx * q / 6, y + go * (0 if last else r * (1 - cos(a))), up * (end + r * sin(a)), 0))
    pts = [Vector(p[:3]) for p in path]; m = Mesh(); u = 0; N = len(pts); side = Vector((1, 0, 0)); frame = []
    for k in range(N):
        d = (pts[min(k + 1, N - 1)] - pts[max(k - 1, 0)]).normalized(); out_ = d.cross(side).normalized(); frame.append((out_.cross(d), out_))
    for k in range(N - 1):
        v = u + (pts[k + 1] - pts[k]).length / pitch; at = lambda j, s, o: pts[j] + frame[j][0] * s * half + frame[j][1] * o * tall
        for (s0, o0, w0), (s1, o1, w1) in zip(edge, edge[1:] + edge[:1]): m.face([at(k, s0, o0), at(k, s1, o1), at(k + 1, s1, o1), at(k + 1, s0, o0)], [(u, w0), (u, w1), (v, w1), (v, w0)], "chain#6a5a4a", True)
        u = v
    X, Y = layers * deep / 2 + .003, wide / 2 + .010; ring = [(X, -Y), (X, Y), (-X, Y), (-X, -Y), (X, -Y)]
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]): m.quad((x0, y0, -.004), (x1, y1, -.004), (x1, y1, .004), (x0, y0, .004), "noise#f0ece0", double=True)
    for s in (-1, 1): m.tube((X, .004 * s, 0), (X + .010, .016 * s, .010 * s), .0022, "noise#f0ece0", n=4, caps=True)      # its two twisted ends
    m.build("Chain_folded")


def build():
    for fn in (frames, bars, wheels, cranks, chains): fn()
