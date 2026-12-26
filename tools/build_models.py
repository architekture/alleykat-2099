"""Builds every model.  blender -b --factory-startup -P tools/build_models.py"""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import sin, cos, pi, tau, radians, copysign, sqrt
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from meshlib import Mesh, reset, export, dome, wall, block, columns
import cities_models, cities2_models, people_models, gear_models


# ============================================================ RIDER
# PS1-style rigid segments. Every limb's origin is its joint and it hangs down -Z; scripts/rider_rig.gd poses them with IK.
def rider(also=True):
    reset()
    ROW = lambda r: 1 - r / 256                                                  # the sheets of tools/bottoms_tex.py: rows 0-47 the seat, from 48 the legs, right one first
    hips = [(-.11, .13, .10), (-.05, .165, .13, 0, -.01), (0, .155, .115, 0, -.006), (.05, .130, .085)]      # pelvis. The top tapers in so it stays under the shirt
    for look, tex, f in (("cutoffs", "cut_blue", 0), ("cargo", "cargo_olive", .006), ("work", "work_tan", 0), ("runner", "run_green", .003), ("lycra", "lycra_91", -.003)):
        m = Mesh(); m.loft([(z, x + f, y + f, *o) for z, x, y, *o in hips], tex, 10, (0, ROW(47), 1, ROW(.5)), power=.85); m.build("Pelvis_" + look)
        # the right back pocket with a U-lock in it, seen from the lock: its bend is at -.05. Only there when the lock is
        m = Mesh(); m.loft([(-.066, .034, .010), (-.052, .058, .019), (-.010, .069, .023), (.055, .071, .021)], tex, 10, (.002, ROW(47), .213, ROW(16)), power=.7, start=pi / 2); m.build("Pocket_" + look)

    tee = [(.03, .172, .125), (.08, .158, .112), (.20, .168, .116), (.32, .19, .125), (.41, .20, .118), (.46, .165, .095), (.495, .075, .065)]
    neck = lambda m: m.loft([(.48, .052, .055), (.57, .048, .052, 0, .012)], "skin", 8, caps=(False, False))
    m = Mesh(); m.loft(tee, "shirt", 12, power=.85); neck(m); m.build("Torso_tee")
    bare = [(z, x - .007, y - .007) for z, x, y in tee]
    m = Mesh(); m.loft(bare, "skin", 12, power=.85); neck(m); m.loft(tee[:-1] + [(.488, .100, .076)], "tank", 12, caps=(False, False), power=.85); m.build("Torso_tank")
    m = Mesh(); m.loft(bare[:-2] + [(.445, .150, .080), (.475, .060, .050)], "skin", 12, power=.85); neck(m); m.loft([(-.01, .178, .132)] + tee[1:-1] + [(.492, .070, .066), (.53, .063, .066, 0, .004)], "jersey", 12, caps=(False, False), power=.85); m.build("Torso_jersey")
    # jackets. The cloth stays under 1 cm from the T-shirt's between hem and shoulder, so the bag straps still lie on top
    m = Mesh(); m.loft([(-.030, .188, .139), (-.012, .200, .148), (.08, .167, .121), (.20, .175, .123), (.32, .197, .132), (.41, .207, .125), (.46, .170, .100), (.495, .080, .070), (.545, .068, .070, 0, .004)], "wind_grey", 12, caps=(True, False), power=.85); neck(m); m.build("Torso_wind")
    m = Mesh(); m.loft([(-.034, .192, .143), (-.004, .194, .145), (.006, .202, .152), (.08, .168, .122), (.20, .176, .124), (.32, .198, .133), (.41, .208, .126), (.46, .172, .102), (.500, .084, .076)], "hoodie_grey", 12, power=.85); neck(m); H = "hoodie_grey_arm"
    ring = [((.030, .092, .468), .012), ((.066, .070, .492), .020), ((.092, .020, .507), .027), ((.090, -.040, .510), .034), ((.052, -.088, .506), .042)]; ring += [((-x, y, z), r) for (x, y, z), r in ring[::-1]]      # the hood, down: a thick roll of cloth round the neck
    for (a, r0), (b, r1) in zip(ring, ring[1:]): m.tube(a, b, r0, H, r1, 7, (0, .62, 1, .92), True)
    m.loft([(.375, .030, .010, 0, -.128), (.415, .074, .026, 0, -.128), (.465, .098, .044, 0, -.112), (.515, .088, .044, 0, -.090), (.530, .060, .026, 0, -.082)], H, 8, (0, .62, 1, .92), caps=(True, False)); m.loft([(.530, .060, .026, 0, -.082), (.505, .040, .012, 0, -.080)], H, 8, (0, .01, 1, .08), caps=(False, True)); m.build("Torso_hoodie")
    m = Mesh(); m.loft([(-.036, .206, .154), (.08, .168, .121), (.20, .176, .124), (.32, .198, .133), (.41, .208, .126), (.46, .172, .102), (.497, .080, .070)], "surplus_olive", 12, power=.85); neck(m)
    for k in range(10):                                                          # collar: stands up, folds over, open at the throat
        a0, a1 = (radians(90 + 24 + 312 * i / 10) for i in (k, k + 1)); C = lambda a, r, z: (cos(a) * r * 1.04, sin(a) * r, z); h = lambda a: .012 * max(0, sin(a)); o0, o1 = (.112 + .022 * max(0, sin(a)) for a in (a0, a1))
        m.quad(C(a0, .070, .528), C(a1, .070, .528), C(a1, o1, .478 - h(a1)), C(a0, o0, .478 - h(a0)), "surplus_olive_arm", (k / 10, .55, (k + 1) / 10, .72), double=True); m.quad(C(a0, .074, .492), C(a1, .074, .492), C(a1, .070, .528), C(a0, .070, .528), "surplus_olive_arm", (0, .02, 1, .10), double=True)
    m.build("Torso_surplus")
    body = Mesh(); body.loft([(-.01, .178, .132)] + tee, "x", 12, power=.85); body = BVHTree.FromPolygons([Vector(v) for v in body.v], body.f)
    def lie(p, gap): at, n, *_ = body.find_nearest(Vector(p)); return at + n * gap, n                  # nearest point on the shirt, just off the cloth
    def belt(m, path, half, gap=.012, n=4):                                     # webbing that follows the shirt. Returns points along the middle
        if Mesh.bend: n *= 2; gap += .003                                                     # over somebody with more of a shape
        q = [Vector(a).lerp(Vector(b), k / n) for a, b in zip(path, path[1:]) for k in range(n)] + [Vector(path[-1])]; mid = [lie(p, gap) for p in q]; rows = []
        for i, (c, nrm) in enumerate(mid):
            along = (mid[min(i + 1, len(mid) - 1)][0] - mid[max(i - 1, 0)][0]).normalized(); side = nrm.cross(along).normalized() * half; rows.append((lie(c - side, gap)[0], lie(c + side, gap)[0]))
        for (a, b), (d, e) in zip(rows, rows[1:]): m.quad(a, d, e, b, "strap", (0, 0, 1, 1), double=True)
        return mid
    def sling(m, buckle="buckle", end=()):                                              # strap across the chest, seat-belt style buckle lying flat on it
        mid = belt(m, [(.13, -.10, .42), (.150, -.02, .487), (.125, .080, .458), (.06, .140, .36), (-.02, .152, .27), (-.10, .142, .185), (-.170, .072, .115), (-.186, -.04, .085), (-.15, -.11, .08), *end], .024)
        d = 2 if Mesh.bend else 1; k = 13 * d; c, nrm = mid[k]; t = (mid[k + d][0] - mid[k - d][0]).normalized(); t = (t - nrm * t.dot(nrm)).normalized(); m.box(c + nrm * .004, (.070, .016, .054), buckle, rot=Matrix((t, nrm, t.cross(nrm))).transposed())

    # messenger bag, slung diagonally on the back: with two straps down the front, or a plain flap with room for a picture
    rot = Matrix.Rotation(radians(-16), 3, "Y"); c = Vector((.0, -.215, .27))
    def P(x, y, z): return c + rot @ Vector((x, y, z))
    prof = [(-.17, -.055, .235), (-.12, -.105, .262), (.06, -.115, .275), (.155, -.07, .262)]   # z, bulge y, half width
    BACK = "noise#2e3038"                                                          # padding against the rider: you see it when a bag turns on the rack
    for look in ("", "_flap"):
        m = Mesh(); sling(m)
        for i in range(3):
            z0, y0, w0 = prof[i]; z1, y1, w1 = prof[i + 1]
            m.quad(P(-w0, y0, z0), P(w0, y0, z0), P(w1, y1, z1), P(-w1, y1, z1), "bag", (0, i / 3, 1, (i + 1) / 3))
            for s in (1, -1):
                q = [P(s * w0, y0, z0), P(s * (w0 - .02), .095, z0), P(s * (w1 - .02), .095, z1), P(s * w1, y1, z1)]
                m.quad(*(q if s > 0 else q[::-1]), "bag", (.02, .1, .2, .3))
        m.quad(P(-.262, -.07, .155), P(.262, -.07, .155), P(.24, .095, .17), P(-.24, .095, .17), "bag", (0, .75, 1, .95))
        m.quad(P(-.215, .095, -.17), P(.215, .095, -.17), P(.235, -.055, -.17), P(-.235, -.055, -.17), "bag", (.3, .05, .6, .15))
        if look == "": m.box(P(-.13, -.13, .02), (.05, .02, .2), "strap", rot=rot); m.box(P(.13, -.13, .02), (.05, .02, .2), "strap", rot=rot)
        for (z0, _, w0), (z1, _, w1) in zip(prof, prof[1:]): m.quad(P(w0 - .02, .095, z0), P(-w0 + .02, .095, z0), P(-w1 + .02, .095, z1), P(w1 - .02, .095, z1), BACK)
        m.build("Bag_messenger" + look)
    rot = Matrix.Rotation(radians(-30), 3, "Y"); c = Vector((.015, -.185, .25))                          # small sling pack, worn tight and steep
    m = Mesh(); sling(m, "buckle#8090a0", [(-.10, -.125, .13)])
    def Q(x, y, z): return c + rot @ Vector((x, y, z))
    prof2 = [(-.115, -.035, .15), (-.075, -.085, .185), (.05, -.092, .19), (.11, -.05, .165)]
    for i in range(3):
        z0, y0, w0 = prof2[i]; z1, y1, w1 = prof2[i + 1]; m.quad(Q(-w0, y0, z0), Q(w0, y0, z0), Q(w1, y1, z1), Q(-w1, y1, z1), "bag_c", (0, i / 3, 1, (i + 1) / 3))
        for s in (1, -1): q = [Q(s * w0, y0, z0), Q(s * (w0 - .015), .07, z0), Q(s * (w1 - .015), .07, z1), Q(s * w1, y1, z1)]; m.quad(*(q if s > 0 else q[::-1]), "bag_c", (.02, .1, .2, .3))
    m.quad(Q(-.165, -.05, .11), Q(.165, -.05, .11), Q(.15, .07, .115), Q(-.15, .07, .115), "bag_c", (0, .75, 1, .95)); m.quad(Q(-.135, .07, -.115), Q(.135, .07, -.115), Q(.15, -.035, -.115), Q(-.15, -.035, -.115), "bag_c", (.3, .05, .6, .15))
    for (z0, _, w0), (z1, _, w1) in zip(prof2, prof2[1:]): m.quad(Q(w0 - .015, .07, z0), Q(-w0 + .015, .07, z0), Q(-w1 + .015, .07, z1), Q(w1 - .015, .07, z1), BACK)
    m.build("Bag_sling")
    for look in ("", "_neat"):                                                   # roll-top backpack: two straps, collar rolled over and buckled down. "neat": the roll shows only the top of the texture
        m = Mesh()
        for i, (z0, y0, w0, z1, y1, w1) in enumerate(((.02, -.24, .135, .08, -.285, .150), (.08, -.285, .150, .36, -.29, .158), (.36, -.29, .158, .47, -.255, .165))):
            v = ((0, .1), (.1, .72), (.72, 1))[i]; m.quad((-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1), "bag_roll", (0, v[0], 1, v[1]))
            for s in (1, -1): q = [(s * w0, y0, z0), (s * (w0 - .015), -.10, z0), (s * (w1 - .015), -.10, z1), (s * w1, y1, z1)]; m.quad(*(q if s > 0 else q[::-1]), "bag_roll", (.02, v[0], .2, v[1]))
            m.quad((w0 - .015, -.10, z0), (-w0 + .015, -.10, z0), (-w1 + .015, -.10, z1), (w1 - .015, -.10, z1), BACK)
        m.quad((-.12, -.10, .02), (.12, -.10, .02), (.135, -.24, .02), (-.135, -.24, .02), "noise#17171c"); m.tube((-.172, -.19, .485), (.172, -.19, .485), .046, "bag_roll", n=8, uv=(0, .8, 1, 1) if look == "" else (.87, 0, 1, 1), caps=True); m.tube((-.176, -.19, .485), (-.170, -.19, .485), .020, "noise#17171c", n=6, caps=True)
        m.box((0, -.262, .40), (.030, .066, .19), "strap"); m.box((0, -.298, .36), (.046, .012, .040), "buckle#8090a0")
        for s in (-1, 1):
            belt(m, [(s * .11, -.10, .44), (s * .115, -.03, .478), (s * .118, .045, .452), (s * .122, .118, .385), (s * .128, .126, .28), (s * .150, .098, .16), (s * .176, .0, .09), (s * .15, -.10, .07)], .022)
        z = .382 if Mesh.bend else .335; belt(m, [(-.118, .139, z), (0, .15, z), (.118, .139, z)], .009, .006 if Mesh.bend else .016)      # above the chest, where there is one
        m.build("Bag_rolltop" + look)

    m = Mesh()                                                                  # head + cap with brim flipped up
    H = [(-.01, .040, .045, 0, .02), (.03, .062, .078, 0, .022), (.075, .074, .092, 0, .014), (.13, .083, .102, 0, .006), (.19, .084, .106), (.24, .070, .088), (.265, .035, .045)]
    m.loft(H, "face", 12, power=.9)
    m.box((0, .118, .10), (.026, .036, .045), "skin", taper=(.6, .45))
    for s in (-1, 1): m.box((s * .087, -.004, .105), (.016, .034, .05), "skin")
    m.build("Head")

    # a short fro nobody has combed. Follows the head from the hairline (high at the front, over the ears, low in the neck), as thick as `grow` says, and no two lumps alike
    def fro(name, thick, top=None, front=True, seed=3, fuzz=.009):
        r = np.random.default_rng(seed); N, R = 18, 7; C, UP = .165, .100
        def line(a):                                                             # where it starts, seen from above: pi/2 is the forehead
            f = sin(a); side = abs(cos(a)); return .190 if f > .62 else (.150 if f > -.12 else .064 + .03 * side)
        lump = r.uniform(-.008, .010, (N, R + 1)) * min(1, thick / .03); edge = r.uniform(-.007, .007, N)
        if not top: lump[r.integers(0, N, 12), r.integers(2, R + 1, 12)] += .014 * min(1, thick / .03)                                        # tufts
        def at(i, k, out):
            a = tau * i / N - pi / 2; lo = line(a) + edge[i % N]; hi = top or C + UP + thick; z = lo + (hi - lo) * (k / R) ** (1 if top else .85)
            j = next(q for q in range(len(H) - 1) if z <= H[q + 1][0] or q == len(H) - 2); f = min(1, max(0, (z - H[j][0]) / (H[j + 1][0] - H[j][0])))
            rx, ry, oy = ((H[j][q] if q < len(H[j]) else 0) * (1 - f) + (H[j + 1][q] if q < len(H[j + 1]) else 0) * f for q in (1, 2, 4))
            g = thick * min(1, .12 + 3.2 * k / R) + (lump[i % N, k] if 0 < k else 0) + (out if k else -.004)
            if top: g *= min(1, max(.25, (.162 - z) / .022))                        # flat where the hat grips it
            if z > C and not top:                                                # the dome
                s = sqrt(max(0, 1 - ((z - C) / (UP + thick + .004)) ** 2)); rx, ry, oy = .084 * s, .106 * s, 0; g *= max(.25, s); z += (lump[i % N, k] + out) * (1 - s)
            return (cos(a) * (rx + g), sin(a) * (ry + g) + oy, z)
        m = Mesh()
        for mat, out in (("fro", 0), ("fro_fuzz", fuzz)):
            for i in range(N):
                if not front and sin(tau * (i + .5) / N - pi / 2) > .05: continue       # under a hat: only behind the ears
                for k in range(R):
                    m.face([at(i, k, out), at(i + 1, k, out), at(i + 1, k + 1, out), at(i, k + 1, out)], [(3 * u / N, v * .22) for u, v in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))], mat, True)
            if not top: m.face([at(i, R, out) for i in range(N)], [(.5 + .3 * cos(tau * i / N), .5 + .3 * sin(tau * i / N)) for i in range(N)], mat, True)
        m.build(name)
    fro("Hair", .044, fuzz=.012); fro("Hair_hat", .017, top=.176, front=False, seed=5, fuzz=.006); fro("Hair_net", .010, seed=7, fuzz=.004)

    m = Mesh()                                                                  # hats share the head's origin: racing cap with the brim flipped up
    m.loft([(.165, .092, .115), (.215, .093, .115), (.262, .074, .09), (.285, .03, .036)], "cap", 12, (0, 0, 1, .98), caps=(False, True), power=.9)
    N = 6
    for i in range(N):
        a0, a1 = (radians(90 + 58 - 116 * k / N) for k in (i, i + 1))
        def B(a, out, z): return (cos(a) * (.092 + out), sin(a) * (.115 + out), z)
        e0, e1 = (.072 * (1 - abs(2 * k / N - 1) ** 2.4) + .012 for k in (i, i + 1))
        m.quad(B(a1, .003, .178), B(a0, .003, .178), B(a0, .030, .178 + e0), B(a1, .030, .178 + e1), "brim", (1 - (i + 1) / N, 0, 1 - i / N, 1), double=True)
    m.build("Hat_cap")
    m = Mesh(); m.loft([(.158, .096, .119), (.205, .100, .123), (.206, .094, .116), (.258, .080, .097), (.296, .048, .058), (.310, .012, .014)], "knit", 12, caps=(False, True), power=.9); m.build("Hat_beanie")
    m = Mesh(); m.loft([(.158, .096, .119), (.205, .100, .123), (.206, .094, .116), (.262, .080, .097), (.302, .046, .056), (.314, .010, .012)], "knit", 12, caps=(False, True), power=.9)
    m.loft([(.306, .012, .012), (.316, .030, .030), (.336, .037, .037), (.356, .029, .029), (.366, .010, .010)], "knit", 8, (0, .93, 1, .99)); m.build("Hat_beanie_pom")
    m = Mesh(); m.loft([(.165, .095, .118), (.262, .082, .100), (.272, .070, .086)], "bucket", 12, caps=(False, True), power=.9)
    for i in range(12):                                                         # drooping brim, seen from both sides
        a0, a1 = (tau * k / 12 - pi / 2 for k in (i, i + 1)); O = lambda a: (cos(a) * .150, sin(a) * .176, .148); I = lambda a: (cos(a) * .094, sin(a) * .117, .182)
        m.quad(O(a0), O(a1), I(a1), I(a0), "bucket", (i / 12, 0, (i + 1) / 12, .4), double=True)
    m.build("Hat_bucket")
    m = Mesh(); m.box((0, 0, .190), (.29, .31, .022), "cone", (.05, .03, .95, .17)); m.loft([(.20, .108, .125), (.30, .080, .092), (.50, .022, .024)], "cone", 10, caps=(False, True)); m.build("Hat_cone")
    m = Mesh(); m.loft([(.150, .104, .127, 0, -.010), (.178, .114, .138, 0, -.007), (.222, .118, .142, 0, -.006), (.268, .109, .132, 0, -.006), (.310, .080, .098, 0, -.008), (.332, .034, .042, 0, -.009)], "helmet", 12, (0, 0, 1, .98), power=.88)                # city helmet: round shell, short visor
    for i in range(6):
        a0, a1 = (radians(90 + 52 - 104 * k / 6) for k in (i, i + 1)); I = lambda a: (cos(a) * .112, sin(a) * .136 - .006, .192); O = lambda a, k: (cos(a) * (.112 + .026 * k), sin(a) * (.136 + .034 * k) - .006, .180)
        k0, k1 = (1 - abs(2 * k / 6 - 1) ** 3 for k in (i, i + 1)); m.quad(O(a0, k0), O(a1, k1), I(a1), I(a0), "helmet", (.4, .02, .6, .1), double=True)
    for s in (-1, 1): m.path([(s * .096, .035, .15), (s * .080, .050, .06), (s * .030, .072, -.012)], .0042, "noise#17171c", 4); m.path([(s * .096, -.05, .15), (s * .080, .045, .06)], .0042, "noise#17171c", 4)
    m.box((0, .076, -.016), (.05, .016, .014), "noise#17171c"); m.build("Hat_helmet")
    # what they raced in before helmets: padded leather sausages. The hair goes where it likes
    m = Mesh(); ring = [(cos(tau * i / 14) * .101, sin(tau * i / 14) * .124 - .002, .176) for i in range(15)]; [m.tube(a, b, .0125, "leather", n=6) for a, b in zip(ring, ring[1:])]
    for x in (-.058, -.020, .020, .058):
        k = sqrt(1 - (x / .101) ** 2); arc = [(x * (1 - .12 * sin(pi * i / 8)), cos(pi * i / 8) * .124 * k - .002, .176 + sin(pi * i / 8) * (.118 - 4 * x * x)) for i in range(9)]; [m.tube(a, b, .0125, "leather", n=6) for a, b in zip(arc, arc[1:])]
    over = [(cos(pi * i / 8) * .104, -.004, .176 + sin(pi * i / 8) * .122) for i in range(9)]; [m.tube(a, b, .009, "leather", n=5) for a, b in zip(over, over[1:])]
    for s in (-1, 1): m.path([(s * .102, .020, .172), (s * .088, .050, .06), (s * .030, .072, -.012)], .0045, "leather", 4)
    m.box((0, .076, -.016), (.05, .016, .014), "leather"); m.build("Hat_helmet_hairnet")
    if also: gear_models.helmets()

    def hand(m, s):                                                              # glove, thumb, knuckles
        m.box((0, .004, -.30), (.044, .062, .075), "noise#26262a", taper=(.9, .9)); m.box((-s * .03, .028, -.285), (.022, .026, .05), "skin"); m.box((0, .040, -.315), (.042, .022, .045), "skin")
    for S, s in (("L", -1), ("R", 1)):
        m = Mesh()
        m.loft([(.044, .018, .022), (.032, .040, .045), (0, .066, .070), (-.09, .070, .070), (-.17, .073, .072)], "shirt_arm", 8, (0, .985, 1, .015))
        ink = "arm" if s > 0 else "skin"
        m.loft([(-.12, .046, .048), (-.22, .043, .045), (-.32, .036, .038)], ink, 8, (0, 1, 1, .3)); m.build("UpperArm" + S + "_tee")
        naked = [(.045, .028, .034), (.02, .052, .056), (-.05, .055, .058), (-.13, .048, .050), (-.22, .043, .045), (-.32, .036, .038)]
        m = Mesh(); m.loft(naked, ink, 8, (0, 1, 1, .1)); m.build("UpperArm" + S + "_tank")
        m = Mesh(); m.loft([(.022, .028, .034), (0, .052, .056)] + naked[2:], ink, 8, (0, 1, 1, .1)); m.loft([(.052, .018, .022), (.040, .040, .045), (.005, .064, .068), (-.09, .064, .066), (-.19, .062, .064)], "jersey_arm", 8, (0, .985, 1, 0), caps=(True, False)); m.build("UpperArm" + S + "_jersey")
        for look, tex, f in (("wind", "wind_grey_arm", 0), ("hoodie", "hoodie_grey_arm", .005)):                    # long sleeves: the texture runs on from upper arm to forearm
            m = Mesh(); m.loft([(.056, .016, .020), (.045, .036, .042), (.008, .068 + f, .072 + f), (-.09, .067 + f, .069 + f), (-.20, .059 + f, .061 + f), (-.325, .050 + f, .052 + f)], tex, 8, (0, .985, 1, .424)); m.build("UpperArm" + S + "_" + look)
            m = Mesh(); m.loft([(.036, .036, .038), (.012, .050 + f, .052 + f), (-.07, .050 + f, .051 + f), (-.17, .043 + f, .044 + f), (-.232, .040 + f, .042 + f), (-.240, .032 + f / 2, .035 + f / 2), (-.268, .031 + f / 2, .034 + f / 2)], tex, 8, (0, .424, 1, 0)); hand(m, s); m.build("Forearm" + S + "_" + look)
        m = Mesh(); m.loft([(.056, .016, .020), (.045, .036, .042), (.008, .070, .074), (-.09, .070, .072), (-.20, .064, .066), (-.262, .060, .062)], "surplus_olive_arm", 8, (0, .985, 1, .17), caps=(True, False)); m.loft([(-.17, .044, .046), (-.24, .042, .044), (-.32, .036, .038)], ink, 8, (0, .8, 1, .1))
        m.loft([(-.228, .062, .064), (-.234, .072, .074), (-.300, .068, .070), (-.304, .052, .054)], "surplus_olive_arm", 8, (0, .165, 1, 0)); m.build("UpperArm" + S + "_surplus")                               # rolled to the elbow, lining out
        m = Mesh()
        m.loft([(.015, .036, .037), (-.07, .041, .043), (-.17, .033, .034), (-.265, .024, .027)], "arm", 8, (0, 1, 1, 0))
        m.loft([(-.225, .029, .032), (-.262, .029, .033)], "noise#e8641c" if s > 0 else "noise#26262a", 8, caps=(False, False))   # sweatband / glove cuff
        hand(m, s); m.build("Forearm" + S)
        side = (0, .5) if s > 0 else (.5, 1); LEG = lambda a, b: (side[0], ROW(a), side[1], ROW(b))                                      # rows of the sheet from top to bottom
        knee = [(-.24, .062, .068), (-.34, .053, .060, 0, .002), (-.435, .046, .050, 0, .004)]; bare = [(-.02, .080, .086), (-.14, .072, .078)] + knee      # skin all the way up, where cloth has holes
        def leg(look, rings, tex, end, skin): m = Mesh(); m.loft(rings, tex, 8, LEG(48.5, end), caps=(True, False)); m.loft(skin, "skin", 8, caps=(False, True)); return m
        leg("cutoffs", [(.05, .075, .085), (-.02, .096, .102), (-.16, .088, .094), (-.33, .078, .083), (-.355, .082, .087)], "cut_blue", 138, bare).build("Thigh" + S + "_cutoffs")
        m = leg("cargo", [(.05, .078, .088), (-.02, .102, .108), (-.18, .102, .108), (-.38, .104, .110), (-.405, .106, .112)], "cargo_olive", 149, bare)      # wide, long, pockets full of zip ties
        m.box((s * .112, 0, -.21), (.030, .125, .150), "cargo_olive", (0, ROW(207.5), 47.5 / 256, ROW(160.5))); m.build("Thigh" + S + "_cargo")
        leg("lycra", [(.05, .073, .083), (-.02, .092, .099), (-.14, .080, .087), (-.262, .066, .073)], "lycra_91", 117, knee).build("Thigh" + S + "_lycra")
        leg("runner", [(.05, .077, .087), (-.02, .099, .106), (-.09, .102, .110), (-.150, .108, .117)], "run_green", 92, [(-.02, .088, .095)] + bare[1:]).build("Thigh" + S + "_runner")
        m = Mesh(); m.loft([(.05, .076, .086), (-.02, .096, .103), (-.18, .086, .092), (-.36, .070, .076), (-.44, .064, .068, 0, .004)], "work_tan", 8, LEG(48.5, 157)); m.build("Thigh" + S + "_work")
        m = Mesh()
        m.loft([(.02, .048, .052, 0, .004), (-.10, .054, .062, 0, -.014), (-.20, .046, .052, 0, -.012), (-.33, .034, .038)], "arm" if s < 0 else "skin", 8, (0, 1, 1, 0))
        m.loft([(-.24, .044, .049, 0, -.006), (-.38, .038, .042)], "sock", 8, (0, 1, 1, 0), caps=(False, False)); m.build("Shin" + S)
        if s < 0: m = Mesh(); m.loft([(.03, .062, .066, 0, .004), (-.10, .062, .070, 0, -.010), (-.25, .058, .064, 0, -.006), (-.372, .060, .068, 0, .004)], "work_tan", 8, LEG(157, 245.5), caps=(True, False)); m.loft([(-.30, .040, .045), (-.40, .037, .041)], "sock", 8, (0, 1, 1, 0), caps=(False, False)); m.build("Shin" + S + "_work")
        else:                                                                   # chain-side leg rolled up, as is right and proper
            m = Mesh(); m.loft([(.03, .062, .066, 0, .004), (-.06, .063, .070, 0, -.006)], "work_tan", 8, LEG(157, 177), caps=(True, False)); m.loft([(-.045, .068, .076, 0, -.008), (-.105, .067, .075, 0, -.012)], "work_tan", 8, LEG(246.5, 255.5), caps=(False, False))
            m.loft([(-.06, .052, .060, 0, -.010), (-.20, .046, .052, 0, -.012), (-.33, .034, .038)], "skin", 8, (0, 1, 1, 0)); m.loft([(-.24, .044, .049, 0, -.006), (-.38, .038, .042)], "sock", 8, (0, 1, 1, 0), caps=(False, False)); m.build("Shin" + S + "_work")
        m = Mesh()                                                              # canvas high-tops: white sole, toe cap, star patch
        m.loft([(.075, .047, .052, 0, -.004), (.03, .044, .050, 0, -.004), (-.03, .042, .060, 0, .004)], "canvas", 8, (0, 1, 1, .4), caps=(False, False))
        m.loft([(-.075, .036, .034, 0, -.045), (-.02, .043, .044, 0, -.038), (.06, .046, .034, 0, -.050), (.125, .045, .024, 0, -.062)], "canvas", 8, (0, .3, 1, .9), axis="y", power=.8, start=-pi / 2)
        m.loft([(.112, .047, .026, 0, -.063), (.155, .040, .022, 0, -.066), (.178, .020, .014, 0, -.070)], "rubber", 8, axis="y", power=.8)
        m.loft([(-.098, .046, .128, 0, .045), (-.074, .049, .132, 0, .045)], "rubber", 10, power=.75)
        m.quad((-.022, .058, .040), (.022, .058, .040), (.022, .050, .070), (-.022, .050, .070), "laces")
        m.quad((.026, .105, -.034), (-.026, .105, -.034), (-.026, .052, .02), (.026, .052, .02), "laces", double=True)
        for q in (1, -1):
            pts = [(q * .0475, -.028, .008), (q * .0475, .030, .008), (q * .0475, .030, .064), (q * .0475, -.028, .064)]
            m.quad(*(pts if q > 0 else pts[::-1]), "patch")
        m.build("Foot" + S + "_hitop")
        ankle = lambda m: m.loft([(.095, .037, .041, 0, -.004), (.01, .038, .044, 0, -.002)], "sock", 8, (0, .4, 1, .6), caps=(False, False))
        m = Mesh(); ankle(m)                                                     # leather low-tops: shell toe, slashes on the side, gum sole
        m.loft([(.022, .046, .056, 0, -.002), (-.012, .046, .060, 0, .002), (-.05, .043, .062, 0, .004)], "lowtop", 8, (0, 1, 1, .3), caps=(False, False))
        m.loft([(-.078, .034, .034, 0, -.045), (-.02, .043, .040, 0, -.044), (.06, .046, .033, 0, -.052), (.120, .046, .025, 0, -.062)], "lowtop", 8, (0, .3, 1, .7), axis="y", power=.8, start=-pi / 2)
        m.loft([(.105, .048, .031, 0, -.060), (.150, .043, .028, 0, -.062), (.180, .022, .016, 0, -.068)], "rubber", 8, axis="y", power=.7)
        m.loft([(-.100, .047, .130, 0, .046), (-.074, .050, .134, 0, .046)], "noise#b8854a", 10, power=.75)
        m.quad((.024, .108, -.032), (-.024, .108, -.032), (-.024, .050, -.004), (.024, .050, -.004), "lowlaces", double=True); m.box((0, .046, .012), (.044, .012, .046), "noise#f1efe8")
        for q in (1, -1): pts = [(q * .0495, -.030, -.070), (q * .0495, .058, -.070), (q * .0475, .044, -.018), (q * .0475, -.024, -.018)]; m.quad(*(pts if q > 0 else pts[::-1]), "stripes", double=True)
        m.build("Foot" + S + "_lowtop")
        m = Mesh(); ankle(m)                                                     # road shoes: slim, stiff, ratchet dial, cleat that clacks
        m.loft([(.012, .042, .050, 0, -.004), (-.05, .040, .058, 0, .002)], "roadshoe", 8, (0, 1, 1, .4), caps=(False, False))
        m.loft([(-.076, .030, .032, 0, -.046), (-.02, .040, .040, 0, -.044), (.06, .043, .031, 0, -.054), (.125, .041, .023, 0, -.064), (.178, .018, .012, 0, -.072)], "roadshoe", 8, (0, .1, 1, .8), axis="y", power=.85, start=-pi / 2)
        m.loft([(-.092, .040, .126, 0, .048), (-.080, .042, .129, 0, .048)], "noise#17171c", 10, power=.8); m.box((0, .082, -.100), (.036, .050, .014), "noise#d8241c")
        for y, z in ((.052, -.014), (.092, -.028)): m.box((0, y, z), (.082, .020, .012), "noise#17171c", rot=Matrix.Rotation(radians(-22), 3, "X"))
        m.tube((s * .036, .058, -.010), (s * .046, .060, -.002), .011, "noise#d8241c", n=8, caps=True); m.build("Foot" + S + "_road")
        gear_models.shoes(S)

    m = Mesh()                                                                  # U-lock: held at the shackle, crossbar is the business end
    arc = [(cos(a) * .052, 0, .05 * sin(a)) for a in (0, pi / 4, pi / 2, 3 * pi / 4, pi)]
    m.path([(.052, 0, -.19)] + arc + [(-.052, 0, -.19)], .0095, "noise#2a2c30", 6)
    m.tube((-.088, 0, -.20), (.088, 0, -.20), .020, "noise#e8a01c", n=8, caps=True); m.tube((-.02, 0, -.20), (.02, 0, -.20), .0215, "noise#202024", n=8)
    m.build("ULock")
    m = Mesh(); m.box((0, 0, .02), (.040, .016, .115), "wrapper"); m.build("Bar")                              # nutrition bar
    if also: export("rider")

def riders():
    """Everybody else you can play: tools/people_models.py."""
    people_models.build(lambda: rider(False))


# ============================================================ BIKE (parts swap in the garage)
AX_R, AX_F, BB = (0, -.485, .34), (0, .505, .34), (0, -.075, .295)
SEAT, HT, HB, STEER = (0, -.235, .80), (0, .345, .845), (0, .388, .69), (0, .36, .78)

def bike():
    reset()
    def frame(name, tex, r, flat, seat_top, extra):
        m = Mesh()
        m.tube(seat_top, HT, r, tex, flat=flat); m.tube(BB, HB, r * 1.25, tex, flat=flat); m.tube(BB, seat_top, r * 1.05, tex, flat=flat)
        m.tube(HB, HT, .021, tex, n=8); m.tube((0, .392, .675), HB, .024, "metal", n=8); m.tube(HT, (0, .342, .858), .024, "metal", n=8)
        for s in (-1, 1):
            m.tube((s * .022, BB[1] - .03, BB[2]), (s * .058, AX_R[1], AX_R[2]), r * .62, tex, r * .5, 5)
            m.tube((s * .015, seat_top[1], seat_top[2] - .01), (s * .058, AX_R[1], AX_R[2]), r * .5, tex, r * .42, 5)
            m.box((s * .06, AX_R[1] - .012, AX_R[2]), (.008, .06, .03), "metal"); m.tube((s * .05, AX_R[1], AX_R[2]), (s * .078, AX_R[1], AX_R[2]), .013, "metal", n=6, caps=True)
        m.tube((-.036, BB[1], BB[2]), (.036, BB[1], BB[2]), .024, "metal", n=8, caps=True)
        m.tube(seat_top, (0, -.262, .925), .0135, "metal"); m.box((0, -.262, .932), (.03, .09, .02), "metal")
        # saddle
        sd = [(-.385, .062, .018, 0, .965), (-.33, .070, .022, 0, .958), (-.24, .038, .020, 0, .952), (-.13, .018, .015, 0, .950), (-.105, .010, .010, 0, .946)]
        m.loft(sd, "noise#2a2a2e" if extra != "keirin" else "noise#a86a3a", 8, axis="y")
        # chain runs from the chainring (r~.09) back to the cog (r~.032)
        for z0, z1 in ((.088, .032), (-.088, -.032)): m.tube((.046, BB[1], BB[2] + z0), (.046, AX_R[1], AX_R[2] + z1), .0055, "noise#6a5a4a", n=4)
        m.tube((.040, AX_R[1], AX_R[2]), (.052, AX_R[1], AX_R[2]), .034, "metal", n=10, caps=True)
        if extra == "beater":                                                   # taped-up tubes, spoke card holder
            m.tube((0, .02, .825), (0, .10, .835), r * 1.35, "noise#26262a"); m.tube((0, .14, .47), (0, .19, .52), r * 1.55, "noise#c8c8c0"); m.tube((0, -.17, .59), (0, -.18, .64), r * 1.4, "noise#e8641c")
        if extra == "lopro":
            m.quad((0, -.19, .60), (0, -.11, .40), (0, -.02, .36), (0, -.10, .52), tex, double=True)
        m.build(name)
        f = Mesh()                                                              # matching fork, origin on the steering axis
        f.tube((0, .388, .69), (0, .398, .665), .024, tex)
        for s in (-1, 1):
            f.tube((s * .012, .396, .672), (s * .046, .404, .650), r * .85, tex, n=5, caps=True); f.tube((s * .046, .404, .650), (s * .050, .505, .34), r * .85, tex, r * .5, 5, flat=flat)
            f.tube((s * .05, .505, .34), (s * .07, .505, .34), .012, "metal", n=6, caps=True)
        f.build(name.replace("Frame", "Fork"), STEER)
    frame("Frame_beater", "frame_beater", .0165, 1.0, SEAT, "beater")
    frame("Frame_keirin", "frame_keirin", .0155, 1.0, (0, -.237, .81), "keirin")
    frame("Frame_lopro", "frame_lopro", .026, .55, (0, -.222, .76), "lopro")

    def bars(name, build, stem_to, stem_mat="metal"):
        m = Mesh(); m.tube((0, .343, .850), (0, .340, .905), .018, stem_mat, n=6, caps=True); m.tube((0, .342, .885), stem_to, .015, stem_mat, n=6, caps=True); build(m); m.build(name, STEER)
    def chop(m):                                                                # hacksawed flats, mismatched grips
        for s, g in ((-1, "noise#c2271f"), (1, "noise#26262a")):
            m.path([(0, .425, .90), (s * .09, .420, .905)], .0125, "metal"); m.tube((s * .085, .420, .905), (s * .205, .400, .910), .0175, g, n=7, caps=True); m.tube((s * .205, .400, .910), (s * .213, .399, .910), .0195, "metal", n=7, caps=True)
    def bull(m):
        for s in (-1, 1):
            m.path([(0, .43, .90), (s * .19, .43, .90), (s * .20, .47, .905)], .0125, "metal"); m.path([(s * .20, .47, .905), (s * .20, .56, .935), (s * .20, .60, .965)], .017, "noise#e8e0cc")
    def drop(m):
        for s in (-1, 1):
            m.path([(0, .43, .895), (s * .15, .44, .885), (s * .19, .50, .875)], .0125, "metal"); m.path([(s * .19, .50, .875), (s * .20, .555, .83), (s * .20, .545, .775), (s * .20, .48, .755), (s * .20, .40, .755)], .0165, "noise#1f8a8a")
    bars("Bars_chop", chop, (0, .425, .90)); bars("Bars_bull", bull, (0, .43, .90)); bars("Bars_drop", drop, (0, .43, .895))

    def wheel(name, rim_mat, r_in, kind):
        m = Mesh()
        m.wheel_ring([(.0105, .322), (.0135, .331), (.007, .3395), (-.007, .3395), (-.0135, .331), (-.0105, .322)], "tread#202022", 20)
        m.wheel_ring([(.011, r_in), (.0125, .322), (-.0125, .322), (-.011, r_in), (.011, r_in)], rim_mat, 20)
        if kind == "tri":
            for k in range(3):
                a = tau * k / 3; d = Vector((0, cos(a), sin(a))); t = Vector((0, -sin(a), cos(a)))
                for s in (1, -1):
                    q = [d * .02 - t * .045, d * .30 - t * .075, d * .30 + t * .035, d * .02 + t * .045]
                    q = [Vector((s * .011, 0, 0)) + p for p in q]
                    m.quad(*(q if s > 0 else q[::-1]), rim_mat)
                m.quad(Vector((.011, 0, 0)) + d * .02 - t * .045, Vector((-.011, 0, 0)) + d * .02 - t * .045, Vector((-.011, 0, 0)) + d * .30 - t * .075, Vector((.011, 0, 0)) + d * .30 - t * .075, rim_mat, double=True)
        else:
            m.disc(.007, r_in + .006, "spokes" if kind == "wire" else "spokes_dark"); m.disc(-.007, r_in + .006, "spokes" if kind == "wire" else "spokes_dark")
        m.tube((-.042, 0, 0), (.042, 0, 0), .016, "metal", n=8, caps=True)
        if name == "Wheel_box": m.quad((.009, .06, .10), (.009, .16, .06), (.009, .21, .15), (.009, .11, .20), "brim", double=True)   # spoke card
        m.build(name)
    wheel("Wheel_box", "metal", .306, "wire"); wheel("Wheel_deep", "noise#c43a8a", .270, "blade"); wheel("Wheel_tri", "noise#d8dce2", .300, "tri")

    def crank(name, ring, arm, r):
        m = Mesh(); m.disc(.046, r, ring); m.tube((-.062, 0, 0), (.062, 0, 0), .014, "metal", n=6, caps=True)
        for s in (1, -1): m.tube((s * .064, 0, 0), (s * .074, 0, -s * .165), .0145, arm, .0105, 5, caps=True, flat=.6)
        m.build(name)
    crank("Crank_steel", "ring_steel", "metal", .088); crank("Crank_alloy", "ring_alloy", "noise#dfe4ea", .096); crank("Crank_disc", "ring_disc", "noise#2c303a", .104)
    m = Mesh(); m.box((0, 0, 0), (.085, .075, .018), "metal"); m.box((0, .045, .012), (.07, .03, .012), "metal")
    m.quad((-.044, .02, 0), (-.044, .05, .0), (-.03, .045, .075), (-.03, .015, .075), "strap", double=True); m.quad((.044, .02, 0), (.044, .05, .0), (.03, .045, .075), (.03, .015, .075), "strap", double=True)
    m.quad((-.03, .015, .075), (.03, .015, .075), (.03, .045, .075), (-.03, .045, .075), "strap", double=True); m.build("Pedal")
    export("bike")


# ============================================================ TRAFFIC
def vehicles():
    reset()
    def wheels(m, w, ys, r=.33):
        for y in ys:
            for s in (-1, 1):
                x = s * (w / 2 + .005)
                q = [(x, y - r, 0), (x, y + r, 0), (x, y + r, 2 * r), (x, y - r, 2 * r)]
                m.quad(*(q if s > 0 else q[::-1]), "carwheel"); m.box((s * (w / 2 - .12), y, r), (.2, r * 1.7, r * 1.7), "noise#141416")
    def lights(m, w, yf, yr, z, sz=(.36, .16)):
        for s in (-1, 1):
            x = s * (w / 2 - .28)
            m.quad((x + sz[0] / 2, yf + .012, z - sz[1] / 2), (x - sz[0] / 2, yf + .012, z - sz[1] / 2), (x - sz[0] / 2, yf + .012, z + sz[1] / 2), (x + sz[0] / 2, yf + .012, z + sz[1] / 2), "headlight")
            m.quad((x - sz[0] / 2, yr - .012, z - sz[1] / 2), (x + sz[0] / 2, yr - .012, z - sz[1] / 2), (x + sz[0] / 2, yr - .012, z + sz[1] / 2), (x - sz[0] / 2, yr - .012, z + sz[1] / 2), "taillight")
    def glow(m, w, l, c):                                                       # 2099 = underglow
        m.quad((-w / 2, -l / 2, .13), (w / 2, -l / 2, .13), (w / 2, l / 2, .13), (-w / 2, l / 2, .13), "headlight#" + c, double=True)
    def body(m, prof, w, paint, taper=.9):
        """prof: list of (y, z_bottom, z_top) slices"""
        L = []
        for y, z0, z1 in prof: L.append([(-w / 2, y, z0), (w / 2, y, z0), (w / 2, y, (z0 + z1) / 2 + .08), (w / 2 * taper, y, z1), (-w / 2 * taper, y, z1), (-w / 2, y, (z0 + z1) / 2 + .08)])
        for a, b in zip(L, L[1:]):
            for i in range(6):
                j = (i + 1) % 6; m.quad(a[j], a[i], b[i], b[j], paint, (0, .1 + .12 * i, 1, .22 + .12 * i))
        m.face(L[0], [(.5, .3)] * 6, paint); m.face(L[-1][::-1], [(.5, .3)] * 6, paint)
    def cabin(m, y0, y1, z0, z1, w, roof, tf=.55, tr=.35):
        b = [(-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z0), (-w / 2, y1, z0)]; k = .8
        t = [(-w / 2 * k, y0 + tr, z1), (w / 2 * k, y0 + tr, z1), (w / 2 * k, y1 - tf, z1), (-w / 2 * k, y1 - tf, z1)]
        for i in range(4): j = (i + 1) % 4; m.quad(b[i], b[j], t[j], t[i], "carglass")
        m.quad(*t, roof)
        for i in (1, 3):                                                        # pillars
            j = (i + 1) % 4; a = Vector(b[i]).lerp(Vector(b[j]), .5); c = Vector(t[i]).lerp(Vector(t[j]), .5); d = Vector((.012 if i == 1 else -.012, 0, 0)); e = Vector((0, .05 if i == 1 else -.05, 0))
            m.quad(a - e + d, a + e + d, c + e + d, c - e + d, roof)
    m = Mesh(); body(m, [(-2.2, .32, .82), (-2.1, .22, .92), (-1.2, .2, .95), (.9, .2, .92), (2.0, .22, .78), (2.2, .32, .66)], 1.84, "carpaint"); cabin(m, -1.75, 1.05, .92, 1.42, 1.6, "carpaint")
    wheels(m, 1.84, (-1.35, 1.35)); lights(m, 1.84, 2.2, -2.2, .62); m.quad((.4, 2.21, .36), (-.4, 2.21, .36), (-.4, 2.21, .56), (.4, 2.21, .56), "grille"); glow(m, 1.5, 3.6, "38e8ff"); m.build("Sedan")
    m = Mesh(); body(m, [(-2.7, .45, 1.02), (-2.6, .4, 1.08), (.2, .4, 1.1), (1.2, .4, 1.12), (2.5, .4, 1.06), (2.7, .45, .98)], 2.0, "carpaint", .96); cabin(m, -.75, 1.35, 1.1, 1.85, 1.85, "carpaint", .5, .12)
    m.quad((-.82, -2.55, 1.095), (.82, -2.55, 1.095), (.82, -.85, 1.115), (-.82, -.85, 1.115), "noise#1c1c20"); m.box((-.3, -1.6, 1.24), (.8, 1.0, .3), "foodtruck", (.8, .5, 1, .9)); m.box((.45, -2.0, 1.2), (.4, .5, .22), "noise#c2271f")
    wheels(m, 2.0, (-1.7, 1.75), .41); lights(m, 2.0, 2.7, -2.7, .82, (.4, .22)); m.quad((.55, 2.72, .52), (-.55, 2.72, .52), (-.55, 2.72, .92), (.55, 2.72, .92), "grille"); glow(m, 1.6, 4.4, "ff8a3a"); m.build("Pickup")
    m = Mesh(); body(m, [(-1.9, .35, 1.0), (-1.75, .22, 1.2), (1.4, .22, 1.2), (1.9, .35, .85)], 1.8, "carpaint", .97); cabin(m, -1.75, 1.7, 1.18, 1.78, 1.72, "carpaint", .75, .4)
    m.box((0, -.1, 1.88), (.8, .22, .2), "sign_10", mats={"+x": "headlight#ffe83a", "-x": "headlight#ffe83a", "+z": "noise#202020", "-z": "noise#202020"})
    wheels(m, 1.8, (-1.2, 1.2), .3); lights(m, 1.8, 1.9, -1.9, .68, (.5, .07)); glow(m, 1.5, 3.2, "a8ff48"); m.build("Robotaxi")
    m = Mesh(); m.box((0, -.55, 1.45), (2.15, 4.1, 2.1), "carpaint", mats={"-z": "noise#202020"}); body(m, [(1.5, .4, 1.5), (2.55, .4, 1.35), (2.75, .45, 1.0)], 2.05, "carpaint", .96); cabin(m, 1.45, 2.6, 1.42, 2.25, 1.95, "carpaint", .55, 0)
    m.box((1.082, -.55, 1.6), (.012, 2.4, 1.2), "ad_0", mats={}); m.box((-1.082, -.55, 1.6), (.012, 2.4, 1.2), "ad_1"); wheels(m, 2.1, (-1.75, 1.8), .38); lights(m, 2.05, 2.75, -2.6, .75); glow(m, 1.6, 4.4, "ff5ac8"); m.build("Van")
    m = Mesh(); m.box((0, 0, 1.68), (2.55, 11.6, 2.75), "bus_side", mats={"+y": "bus_front", "-y": "bus_front", "+z": "noise#c8ccd0", "-z": "noise#202020"})
    m.box((0, -1.5, 3.15), (1.7, 3.4, .28), "noise#8d9298"); wheels(m, 2.55, (-3.6, 3.7), .5); lights(m, 2.55, 5.8, -5.8, .75, (.3, .2)); glow(m, 2.0, 10, "3a8aff"); m.build("Bus")
    export("vehicles")


# ============================================================ LANDMARKS + PROPS
def landmarks():
    reset()
    # State capitol (front faces -Y = south)
    m = Mesh(); block(m, 0, 0, 92, 26, 0, 17, "granite"); block(m, 0, 0, 30, 44, 0, 20, "granite"); block(m, -40, 0, 16, 34, 0, 18.5, "granite"); block(m, 40, 0, 16, 34, 0, 18.5, "granite")
    columns(m, [-9, -5.4, -1.8, 1.8, 5.4, 9], -24.5, 0, 16, .8); m.box((0, -24, 16.8), (22, 4.5, 1.6), "noise#d8b8a0")
    m.face([(-11, -26.2, 17.6), (11, -26.2, 17.6), (0, -26.2, 22.5)], [(0, 0), (2, 0), (1, 1)], "granite"); m.quad((11, -26.2, 17.6), (11, -20, 17.6), (0, -20, 22.5), (0, -26.2, 22.5), "roof"); m.quad((0, -26.2, 22.5), (0, -20, 22.5), (-11, -20, 17.6), (-11, -26.2, 17.6), "roof")
    for i in range(6): m.box((0, -27.5 - i * .7, 1.3 - i * .22), (20 + i, .7, 2.6 - i * .44), "noise#c8a890")
    dome(m, [(13, 20), (13, 24)], "granite"); dome(m, [(10.5, 24), (10.5, 34)], "granite", urep=10); dome(m, [(12, 33.5), (12, 35), (10.5, 35)], "noise#d8b8a0")
    for i in range(16): a = tau * (i + .5) / 16; m.tube((12 * cos(a), 12 * sin(a), 24), (12 * cos(a), 12 * sin(a), 33.5), .45, "column", n=5)
    dome(m, [(10.2, 35), (9.8, 39), (8.2, 43), (5.4, 46.2), (2.6, 47.8)], "column", urep=12); dome(m, [(2.4, 47.5), (2.4, 52), (1.6, 53.5), (.3, 55.5)], "granite", 10, 4); m.box((0, 0, 57), (.5, .5, 3.2), "orangeglow"); m.build("Capitol")
    # Campus clock tower (generic Beaux-Arts stand-in, glows orange)
    m = Mesh(); block(m, 0, 0, 64, 30, 0, 17, "f_lime", "tileroof", 5, 5); block(m, 0, 2, 30, 26, 17, 25, "f_lime", "tileroof", 5, 5); block(m, 0, 2, 15, 15, 25, 72, "towershaft", None, 8, 8); block(m, 0, 2, 16.5, 16.5, 72, 74, "noise#d6c49c", "roof")
    for s, ax in ((-1, "y"), (1, "y"), (-1, "x"), (1, "x")):
        h = 7.05; c0 = Vector((0, 2, 79))
        block_done = None
        if ax == "y": q = [(-s * 3.4 * -1, s * h, -3.4), (s * 3.4 * -1, s * h, -3.4), (s * 3.4 * -1, s * h, 3.4), (-s * 3.4 * -1, s * h, 3.4)]
        else: q = [(s * h, -s * 3.4, -3.4), (s * h, s * 3.4, -3.4), (s * h, s * 3.4, 3.4), (s * h, -s * 3.4, 3.4)]
        m.quad(*[c0 + Vector(p) for p in q], "clock")
    block(m, 0, 2, 14, 14, 74, 84, "orangeglow", "roof"); block(m, 0, 2, 9.5, 9.5, 84, 92, "orangeglow", "roof")
    for x in (-5.8, -2, 2, 5.8):
        for y in (-3.8, 7.8): m.tube((x, y, 84), (x, y, 91), .5, "column", n=6)
    m.box((0, 2, 92.5), (13.5, 13.5, 1.2), "noise#d6c49c")
    for i in range(4): a, b = pi / 4 + i * pi / 2, pi / 4 + (i + 1) * pi / 2; m.face([(8 * cos(a), 2 + 8 * sin(a), 93), (8 * cos(b), 2 + 8 * sin(b), 93), (0, 2, 101)], [(0, 0), (2, 0), (1, 2)], "tileroof")
    columns(m, [-13, -8, -3, 3, 8, 13], -16.5, 1, 14, .8); m.box((0, -16.8, 15), (32, 3.6, 2), "noise#d6c49c")
    for i in range(5): m.box((0, -19 - i * .8, .9 - i * .18), (34 + i, .8, 1.8 - i * .36), "noise#c8b48c")
    m.build("CampusTower")
    # Folded-crown glass tower (locals say it looks like an owl)
    m = Mesh(); block(m, 0, 0, 34, 34, 0, 12, "s_lobby", "roof", 12, 6); block(m, 0, 0, 30, 30, 12, 88, "f_glass", None, 12, 12)
    for i in range(4):
        r = Matrix.Rotation(i * pi / 2, 3, "Z"); R = lambda *p: r @ Vector(p)
        m.face([R(-15, -15, 88), R(15, -15, 88), R(9, -11, 108), R(0, -13, 98), R(-9, -11, 108)], [(0, 0), (4, 0), (3.2, 2), (2, 1), (.8, 2)], "f_glass2")
        m.face([R(15, -15, 88), R(11, -9, 108), R(9, -11, 108)], [(0, 0), (1, 2), (0, 2)], "f_glass2"); m.quad(R(-9, -10, 90), R(9, -10, 90), R(6, -6, 104), R(-6, -6, 104), "headlight#8fe8e0")
        for s in (-1, 1): e = R(s * 6.5, -15.05, 93.5); u, v = r @ Vector((2.2, 0, 0)), Vector((0, 0, 2.2)); m.quad(e - u - v, e + u - v, e + u + v, e - u + v, "clock")
    m.build("OwlTower")
    # Stacked, offset residential tower
    m = Mesh(); z = 0
    for i, (dx, dy, h) in enumerate([(0, 0, 26), (4, -3, 24), (-3, 3, 24), (4, 2, 22), (-2, -3, 20)]): block(m, dx, dy, 26, 26, z, z + h, "f_glass2" if i % 2 else "f_office", "roof", 12, 12); z += h; m.box((dx, dy, z + .3), (27, 27, .8), "headlight#ff5ac8" if i == 4 else "noise#3a3440")
    m.build("StackTower")
    # Props
    m = Mesh()                                                                  # moonlight tower
    for a in range(3):
        A = Vector((.55 * cos(tau * a / 3), .55 * sin(tau * a / 3), 0)); m.tube(A + Vector((0, 0, 4)), A + Vector((0, 0, 44)), .07, "noise#4a4650", n=4)
        B = Vector((.55 * cos(tau * (a + 1) / 3), .55 * sin(tau * (a + 1) / 3), 0))
        for k in range(10): m.tube(A + Vector((0, 0, 4 + 4 * k)), B + Vector((0, 0, 8 + 4 * k)), .035, "noise#4a4650", n=3)
    m.tube((0, 0, 0), (0, 0, 4.5), .3, "noise#4a4650", n=6)
    for a in range(6): c = (2.0 * cos(tau * a / 6), 2.0 * sin(tau * a / 6), 44); m.tube((0, 0, 43.5), c, .05, "noise#4a4650", n=3); m.box(c, (.7, .7, .7), "headlight#c8e8ff")
    m.build("MoonTower")
    m = Mesh(); m.tube((0, 0, 0), (0, 0, 6.2), .09, "noise#3c3a44", .06, 5); m.tube((0, 0, 6.2), (1.7, 0, 6.5), .05, "noise#3c3a44", n=4); m.box((1.8, 0, 6.42), (.8, .25, .1), "noise#3c3a44", mats={"-z": "headlight#ffd9a0"}); m.build("StreetLight")
    m = Mesh(); m.tube((0, 0, 0), (0, 0, 5.6), .1, "noise#3c3a44", .08, 5); m.tube((0, 0, 5.4), (4.6, 0, 5.6), .06, "noise#3c3a44", n=4)
    for x in (2.4, 4.4): m.box((x, 0, 5.1), (.38, .34, 1.0), "noise#c8962c")
    m.build("SignalPole")
    m = Mesh(); m.tube((0, 0, 0), (.1, 0, 2.4), .24, "bark", .17, 6, uv=(0, 0, 1, 2)); m.tube((.1, 0, 2.3), (1.1, .4, 3.6), .13, "bark", .08, 5); m.tube((.1, 0, 2.3), (-1.0, -.3, 3.7), .13, "bark", .08, 5)
    for (x, y, z, w, h, a) in ((0, 0, 4.4, 6.0, 3.6, 0), (0, 0, 4.4, 6.0, 3.6, pi / 2), (0, 0, 4.3, 5.4, 3.2, pi / 4), (0, 0, 4.3, 5.4, 3.2, -pi / 4)):
        c, s = cos(a) * w / 2, sin(a) * w / 2; m.quad((x - c, y - s, z - h / 2), (x + c, y + s, z - h / 2), (x + c, y + s, z + h / 2), (x - c, y - s, z + h / 2), "leaves", double=True)
    m.quad((-2.8, -2.8, 4.0), (2.8, -2.8, 4.0), (2.8, 2.8, 4.3), (-2.8, 2.8, 4.3), "leaves", double=True); m.build("Oak")
    m = Mesh(); m.box((0, 0, 1.65), (2.2, 5.0, 2.3), "foodtruck", mats={"+z": "noise#c8ccd0", "-z": "noise#202020", "+y": "noise#e8a03a", "-y": "noise#e8a03a"}); m.quad((1.1, -1.5, 2.45), (2.2, -1.5, 2.2), (2.2, 1.1, 2.2), (1.1, 1.1, 2.45), "barrier", double=True)
    for y in (-1.6, 1.6): m.tube((-1.12, y, .4), (1.12, y, .4), .4, "noise#18181a", n=8, caps=True)
    m.box((0, 1.0, 3.1), (1.8, .1, .9), "sign_0"); m.build("FoodTruck")
    m = Mesh(); m.box((0, 0, .75), (2.0, 1.2, 1.3), "noise#2f5a44", taper=(1.05, 1.15)); m.box((0, 0, 1.45), (2.15, 1.4, .1), "noise#1f3a2c"); m.build("Dumpster")
    m = Mesh(); m.box((0, 0, .95), (2.4, .12, .35), "barrier"); m.box((0, 0, .5), (2.4, .1, .25), "barrier"); [m.box((s * 1.0, 0, .55), (.1, .5, 1.1), "noise#d8d4c8", taper=(1, .2)) for s in (-1, 1)]; [m.box((s * 1.0, 0, 1.2), (.18, .1, .18), "headlight#ff9a28") for s in (-1, 1)]; m.build("Barrier")
    m = Mesh(); m.box((0, 0, .12), (.13, 1.0, .06), "noise#a8ff48"); m.tube((0, .45, .1), (0, .36, 1.1), .025, "noise#303038", n=5); m.tube((-.22, .36, 1.1), (.22, .36, 1.1), .02, "noise#303038", n=5, caps=True); [m.tube((-.03, y, .11), (.03, y, .11), .11, "noise#18181a", n=8, caps=True) for y in (-.5, .5)]; m.build("Scooter")
    m = Mesh(); m.tube((0, 0, 0), (0, 0, .95), .3, "noise#3a4a5a", .32, 8); m.tube((0, 0, .95), (0, 0, 1.0), .34, "noise#22282e", n=8, caps=True); m.build("Trash")
    export("landmarks")

def tucson():
    reset()
    # Old main building: brick, wraparound veranda, big hipped roof. Front faces -Y.
    m = Mesh(); block(m, 0, 0, 44, 20, 0, 4, "noise#c8b090", None, 4, 4); block(m, 0, 0, 40, 16, 4, 11, "oldmain", None, 12, 7)
    m.box((0, 0, 4.1), (52, 28, .4), "noise#d8c8a8"); m.box((0, 0, 7.6), (52, 28, .35), "noise#8a3a28")
    for x in range(-25, 26, 5):
        for y in (-13.6, 13.6): m.tube((x, y, 0), (x, y, 7.6), .22, "noise#e8dcc4", n=5)
    for y in range(-9, 10, 6):
        for x in (-25.6, 25.6): m.tube((x, y, 0), (x, y, 7.6), .22, "noise#e8dcc4", n=5)
    def hip(w, d, z, h, top, mat):
        a = [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)]; b = [(-w / 2 + top, -d * .06, z + h), (w / 2 - top, -d * .06, z + h), (w / 2 - top, d * .06, z + h), (-w / 2 + top, d * .06, z + h)]
        for i in range(4): j = (i + 1) % 4; m.quad(a[i], a[j], b[j], b[i], mat, (0, 0, 6, 2))
        m.quad(*b, mat)
    hip(54, 30, 7.8, 2.4, 6, "tileroof"); hip(43, 19, 11, 6, 8, "tileroof"); m.box((0, 0, 18), (6, 3, 3), "oldmain"); m.tube((0, 0, 19), (0, 0, 26), .1, "metal", n=4)
    for i in range(7): m.box((0, -14.4 - i * .6, 1.9 - i * .28), (9 + i * .4, .6, 3.8 - i * .56), "noise#b8a084")
    m.tube((0, -26, 0), (0, -26, 1), 5, "noise#c8b090", n=12, caps=True); m.tube((0, -26, 1), (0, -26, 1.02), 4.4, "water", n=12, caps=True); m.build("OldMain")
    # Corner hotel with rooftop neon
    m = Mesh(); block(m, 0, 0, 36, 24, 0, 4.4, "s_tuc4", None, 8, 4.4); block(m, 0, 0, 36, 24, 4.4, 12.4, "f_brick", "roof", 12, 8); m.box((0, 0, 12.7), (37, 25, .7), "noise#d8c8a8")
    for x in (-9, 9): m.tube((x, -9, 13), (x, -9, 16), .12, "metal", n=4)
    m.box((0, -9, 17.2), (22, .3, 4.4), "sign_11"); m.box((0, -12.6, 4.4), (12, 2.4, .3), "noise#8a2a22"); m.build("Hotel")
    # Pink courthouse with a mosaic dome
    m = Mesh(); P = "f_adobe#e89a86"; block(m, 0, 0, 60, 22, 0, 11, P, "tileroof", 8, 8); block(m, 0, 0, 20, 26, 0, 14, P, "roof", 8, 8)
    dome(m, [(7.6, 14), (7.6, 18)], "column#f0b0a0"); dome(m, [(7.8, 18), (7.4, 21), (5.8, 24), (3.2, 26), (.6, 26.8)], "mosaic", urep=10); m.tube((0, 0, 26.5), (0, 0, 29), .3, "noise#e8d8b8", n=5)
    columns(m, [-27, -22, -17, -12, 12, 17, 22, 27], -12.5, 0, 5, .4, "noise#f0d0c0"); m.box((-19.5, -12.5, 5.4), (17, 1.6, .9), "noise#e89a86"); m.box((19.5, -12.5, 5.4), (17, 1.6, .9), "noise#e89a86"); m.build("Courthouse")
    # Sunset overlook ramada
    m = Mesh(); m.box((0, 0, .15), (9, 6, .3), "rock"); m.box((0, 2.7, 1.5), (9, .6, 2.6), "rock")
    for x in (-4, 0, 4): m.box((x, -2.6, 1.5), (.9, .7, 2.6), "rock", taper=(.85, .85))
    m.box((0, 0, 3.0), (10, 7, .35), "bark", (0, 0, 4, 4)); m.build("Ramada")
    # The hill with the letter on it (letter faces +X, toward town)
    import random; q = random.Random(4); m = Mesh(); N = 20; R = [(175, 0), (128, 26), (88, 58), (48, 88), (18, 106)]; ring = []
    for r, z in R: ring.append([(r * cos(tau * i / N) * q.uniform(.92, 1.08), r * sin(tau * i / N) * q.uniform(.92, 1.08), z + (q.uniform(-5, 5) if z else -3)) for i in range(N)])
    for k in range(4):
        for i in range(N): j = (i + 1) % N; m.quad(ring[k][i], ring[k][j], ring[k + 1][j], ring[k + 1][i], "rock" if k % 2 else "desert", (0, 0, 4, 3))
    m.face(ring[-1], [(.5, .5)] * N, "rock")
    def on(y, z): return (171 - z * 1.25, y, z)
    def bar(y0, z0, y1, z1, w=4.2): m.quad(on(y0 - w, z0), on(y0 + w, z0), on(y1 + w, z1), on(y1 - w, z1), "headlight#f0ece0", double=True)
    bar(-15, 40, 0, 78); bar(15, 40, 0, 78); bar(-9, 53, 9, 53, 0); m.quad(on(-9, 52), on(9, 52), on(7.5, 57), on(-7.5, 57), "headlight#f0ece0", double=True); m.build("AMountain")
    # Desert plants
    def arm(m, side, z0, out, z1, r):
        m.tube((0, 0, z0), (side * out, 0, z0 + .25), r, "saguaro", r, 7); m.tube((side * out, 0, z0 + .1), (side * out, 0, z1), r, "saguaro", r * .9, 7); m.tube((side * out, 0, z1), (side * out, 0, z1 + r), r * .9, "saguaro", r * .3, 7)
    for name, H, arms in (("Saguaro", 5.6, [(1, 2.2, .85, 4.2), (-1, 2.9, .8, 4.6)]), ("SaguaroYoung", 3.4, [])):
        m = Mesh(); m.tube((0, 0, -.3), (0, 0, H * .5), .27, "saguaro", .32, 8); m.tube((0, 0, H * .5), (0, 0, H), .32, "saguaro", .26, 8); m.tube((0, 0, H), (0, 0, H + .28), .26, "saguaro", .08, 8, caps=True)
        for a in arms: arm(m, *a, .19)
        m.build(name)
    m = Mesh()
    for i in range(9): a = tau * i / 9; m.tube((0, 0, -.1), (cos(a) * .9, sin(a) * .9, 2.6 + .5 * (i % 3)), .035, "noise#5a6a3a", .025, 4); m.box((cos(a) * .93, sin(a) * .93, 2.8 + .5 * (i % 3)), (.09, .09, .3), "noise#e8482a")
    m.build("Ocotillo")
    m = Mesh()
    for x, y, z, w, a in ((0, 0, .3, .5, 0), (.3, .1, .75, .42, .6), (-.32, 0, .7, .4, -.5), (.1, -.3, .6, .36, 1.4), (0, .1, 1.1, .32, .2)): m.box((x, y, z), (w, .1, w * 1.25), "saguaro", rot=Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(a * .5, 3, "Y"), taper=(.8, 1))
    m.box((.3, .1, 1.06), (.1, .1, .1), "noise#d83a7a"); m.build("PricklyPear")
    m = Mesh(); m.loft([(-.3, 1.0, .85), (.35, 1.1, .9, .1, 0), (.85, .7, .55, -.1, .1), (1.1, .25, .2)], "rock", 7, (0, 0, 2, 1), smooth=False); m.build("Boulder")
    m = Mesh(); m.tube((0, 0, 0), (.15, 0, 1.6), .16, "noise#7a8a3a", .11, 6); m.tube((.15, 0, 1.5), (1.0, .3, 3.0), .09, "noise#7a8a3a", .05, 5); m.tube((.15, 0, 1.5), (-.8, -.3, 3.1), .09, "noise#7a8a3a", .05, 5)
    for a in (0, pi / 3, -pi / 3): c, s = cos(a) * 2.4, sin(a) * 2.4; m.quad((-c, -s, 2.0), (c, s, 2.0), (c, s, 5.0), (-c, -s, 5.0), "paloverde", double=True)
    m.quad((-2.2, -2.2, 3.5), (2.2, -2.2, 3.5), (2.2, 2.2, 3.7), (-2.2, 2.2, 3.7), "paloverde", double=True); m.build("PaloVerde")
    m = Mesh(); m.tube((0, 0, 0), (.2, 0, 5), .2, "bark", .15, 6, uv=(0, 0, 1, 4)); m.tube((.2, 0, 5), (.25, 0, 10), .15, "bark", .12, 6, uv=(0, 0, 1, 4)); m.tube((.25, 0, 9.1), (.25, 0, 10), .32, "noise#8a7048", .22, 6)
    for i in range(9): a = tau * i / 9; c, s = cos(a), sin(a); m.quad((.25 - s * .6, c * .6, 9.2), (.25 + c * 3 - s * .6, s * 3 + c * .6, 9.0), (.25 + c * 3 + s * .6, s * 3 - c * .6, 10.6), (.25 + s * .6, -c * .6, 10.8), "frond", double=True)
    m.build("Palm")
    m = Mesh(); m.box((0, 0, .75), (1.1, 2.4, 1.0), "foodtruck", (.2, .05, .8, .35), mats={"+z": "metal"}); m.box((0, 0, 1.3), (1.2, 2.5, .08), "metal"); m.tube((0, 0, 1.2), (0, 0, 2.6), .03, "metal", n=4)
    for i in range(8): a, b = tau * i / 8, tau * (i + 1) / 8; m.face([(1.7 * cos(a), 1.7 * sin(a), 2.4), (1.7 * cos(b), 1.7 * sin(b), 2.4), (0, 0, 2.95)], [(0, 0), (1, 0), (.5, 1)], "noise#c2271f" if i % 2 else "noise#f0e6d0")
    for y in (-.8, .8): m.tube((-.58, y, .28), (.58, y, .28), .28, "noise#18181a", n=8, caps=True)
    m.box((.62, 0, 1.75), (.06, 1.8, .6), "s_tuc2", (.0, .82, 1, 1)); m.build("DogCart")
    export("tucson")

def sanfran():
    reset(); STONE = "noise#d8ccb4"
    # Ferry terminal: long arcade, clock tower. Front faces -Y. Everything here has deep foundations, because the ground slopes.
    m = Mesh(); block(m, 0, 0, 110, 22, -3, 11, "ferry", "roof", 8, 8); m.box((0, 0, 11.4), (112, 24, .8), STONE); block(m, 0, 0, 26, 25, 11, 16, "ferry", "roof", 8, 5)
    block(m, 0, -3, 9, 9, 16, 42, "ferry", None, 9, 13); m.box((0, -3, 42.4), (10.5, 10.5, .8), STONE); block(m, 0, -3, 8.6, 8.6, 42.8, 51, STONE, None)
    for s in (-1, 1): m.quad((-3.3 * s, -3 - s * -4.36, 43.6), (3.3 * s, -3 - s * -4.36, 43.6), (3.3 * s, -3 - s * -4.36, 50.2), (-3.3 * s, -3 - s * -4.36, 50.2), "clock") if s < 0 else m.quad((3.3, -3 + 4.36, 43.6), (-3.3, -3 + 4.36, 43.6), (-3.3, -3 + 4.36, 50.2), (3.3, -3 + 4.36, 50.2), "clock")
    for s in (-1, 1): m.quad(*[(s * 4.36, -3 + s * y, z) for y, z in ((-3.3, 43.6), (3.3, 43.6), (3.3, 50.2), (-3.3, 50.2))], "clock")
    m.box((0, -3, 51.4), (10, 10, .8), STONE); block(m, 0, -3, 6, 6, 51.8, 58, "ferry", None, 3, 6); dome(m, [(4.2, 58), (3.4, 60.5), (1.6, 62.5), (.2, 66)], "noise#7a9a8a", 8, 4); m.tube((0, -3, 65), (0, -3, 73), .15, "metal", n=4)
    m.box((0, -12.6, 13.6), (36, .4, 3.4), "noise#2a2420"); m.box((0, -12.9, 13.6), (34, .2, 2.4), "headlight#ff9a5c"); m.build("FerryBuilding")
    # Pyramid tower with its two fins
    m = Mesh(); H = 190; b0 = 21
    for i in range(4):
        r = Matrix.Rotation(i * pi / 2, 3, "Z"); K = 9
        for k in range(K):
            z0, z1 = 8 + (H - 8) * k / K, 8 + (H - 8) * (k + 1) / K; w0, w1 = b0 * (1 - z0 / H) + .3, b0 * (1 - z1 / H) + .3
            m.quad(*[r @ Vector(p) for p in ((-w0, -w0, z0), (w0, -w0, z0), (w1, -w1, z1), (-w1, -w1, z1))], "f_ribbon" if k < K - 1 else "noise#e8e4dc", (0, 0, w0 / 6, (z1 - z0) / 13))
    for s in (-1, 1): m.face([(s * 14, -1.6, 62), (s * 18.2, -1.6, 62), (s * 4, -1.6, 176)][::s], [(0, 0)] * 3, "noise#e0dcd4"); m.face([(s * 14, 1.6, 62), (s * 4, 1.6, 176), (s * 18.2, 1.6, 62)][::s], [(0, 0)] * 3, "noise#e0dcd4"); m.quad(*[(s * 18.2, -1.6 * s, 62), (s * 18.2, 1.6 * s, 62), (s * 4, 1.6 * s, 176), (s * 4, -1.6 * s, 176)], "noise#e0dcd4")
    for i in range(5): m.path([(-20 + i * 10, -20.5, -3), (-15 + i * 10, -20.5, 8)] if i < 4 else [(20, -20.5, -3), (20, -20.5, 8)], .7, "noise#e0dcd4", 5); m.path([(-20 + i * 10, 20.5, -3), (-15 + i * 10, 20.5, 8)] if i < 4 else [(20, 20.5, -3), (20, 20.5, 8)], .7, "noise#e0dcd4", 5)
    block(m, 0, 0, 30, 30, -3, 8.5, "s_lobby", "roof", 12, 6); m.box((0, 0, 188), (.8, .8, 6), "headlight#ff4a4a"); m.build("Pyramid")
    # Rounded glass tower, glowing crown
    m = Mesh(); L = [(-3, 17, 17), (110, 17, 17), (140, 16, 16), (160, 13.5, 13.5), (172, 10, 10)]; m.loft(L[:3], "f_glass", 12, (0, 0, 8, 12), caps=(False, False), power=.55); m.loft(L[2:], "f_glass2", 12, (0, 0, 8, 3), caps=(False, True), power=.55)
    m.loft([(158, 13.9, 13.9), (171, 10.6, 10.6)], "headlight#ff8ad8", 12, (0, 0, 8, 1), caps=(False, False), power=.55); m.build("GlassBullet")
    # Movie palace. Front faces -Y
    m = Mesh(); block(m, 0, 4, 22, 26, -4, 13, "noise#c8a878", "roof"); m.quad((-11, -9.05, 0), (11, -9.05, 0), (11, -9.05, 19), (-11, -9.05, 19), "theatre"); m.box((0, -8.5, 16), (22.4, 1, 6.4), "noise#c8a878", mats={"-y": None}); m.box((0, -9, 19.3), (23, 1.6, .7), "noise#a88a5a")
    m.box((0, -10.8, 5.2), (17, 3.6, 1.6), "headlight#ffe0a0", mats={"+z": "noise#5a2a30", "-z": "headlight#ffd070"}); m.box((0, -10.3, 12.5), (.7, 2.3, 13), "noise#c2271f", mats={"-y": "headlight#ff5a8a", "+x": "blade", "-x": "blade"}); m.build("CastroTheatre")
    # Domed rotunda and colonnade by a lagoon
    m = Mesh()
    for i in range(8):
        a = tau * (i + .5) / 8; x, y = 12 * cos(a), 12 * sin(a); m.box((x, y, 6), (3.4, 3.4, 18), "column#f0c8a0", rot=Matrix.Rotation(a, 3, "Z"))
        for s in (-1, 1): m.tube((14.6 * cos(a + s * .1), 14.6 * sin(a + s * .1), -2), (14.6 * cos(a + s * .1), 14.6 * sin(a + s * .1), 14), .6, "column", n=6)
    dome(m, [(15.5, 14.5), (15.5, 18.5)], "granite", 16, 10); dome(m, [(16, 18.5), (13.5, 19.5)], "noise#d8b890"); dome(m, [(13.2, 19.5), (12.4, 24), (9.6, 28.4), (5, 31), (.4, 32)], "tileroof#f0b080", 16, 8)
    for i in range(14):
        for s in (-1, 1): a = radians(20 + i * 4.6); x, y = s * 34 * cos(a) , 34 * sin(a) - 2; m.tube((x, y, -3), (x, y, 11), .7, "column", n=6); m.box((x, y, 11.6 + .02 * (i % 2)), (2.6, 2.6, 1.4), "noise#d8b890")
    m.tube((0, -28, -.6), (0, -28, .15), 19, "noise#c8b090", n=16); m.tube((0, -28, .1), (0, -28, .16), 18, "water", n=16, caps=True); m.build("FineArts")
    # Suspension bridge tower. Origin on the deck, road along Y
    m = Mesh(); X = 12.2
    for s in (-1, 1):
        for z0, z1, w, d in ((-58, 0, 6.2, 8.5), (0, 27, 5.0, 7.4), (27, 52, 4.4, 6.6), (52, 75, 3.8, 5.8), (75, 96, 3.2, 5.0)): m.box((s * X, 0, (z0 + z1) / 2), (w, d, z1 - z0), "gg", (0, 0, 2, (z1 - z0) / 6))
        for z0, z1, w in ((0, 27, 5.0), (27, 52, 4.4), (52, 75, 3.8), (75, 96, 3.2)):                                # stepped art-deco flutes
            for q in (-1, 1): m.box((s * X, q * 3.3 * (w / 5), (z0 + z1) / 2), (w * .45, 1.2, z1 - z0 - 1), "gg#e0a090", (0, 0, 1, 4))
        m.box((s * X, 0, 97), (4, 6, 2), "gg#e0a090"); m.box((s * X, 0, 98.6), (.8, .8, 1.2), "headlight#ff3020")
    for z, h in ((23, 6), (48, 5.5), (71.5, 5), (92.5, 5)): m.box((0, 0, z), (2 * X, 4.6, h), "gg", (0, 0, 5, 1)); [m.box((s * 6.6, q * 2.4, z - h / 2 - 1.2), (3, .5, 2.4), "gg", taper=(2.2, 1)) for s in (-1, 1) for q in (-1, 1)]
    for z in (-14, -34): m.box((0, 0, z), (2 * X, 4.6, 4), "gg", (0, 0, 5, 1))
    m.box((0, 0, -56), (44, 22, 14), "noise#a8a090"); m.build("GGTower")
    # Twin hills with the red-and-white mast
    import random; q = random.Random(9); m = Mesh()
    for cx, cy, H, RR in ((-70, 0, 92, 190), (85, 25, 84, 170), (0, -150, 58, 160)):
        N = 14; ring = []
        for f, z in ((1, 0), (.7, .3), (.42, .66), (.2, .9), (.07, 1)): ring.append([(cx + RR * f * cos(tau * i / N) * q.uniform(.92, 1.08), cy + RR * f * sin(tau * i / N) * q.uniform(.92, 1.08), H * z + (q.uniform(-3, 3) if z else -14)) for i in range(N)])
        for k in range(4):
            for i in range(N): j = (i + 1) % N; m.quad(ring[k][i], ring[k][j], ring[k + 1][j], ring[k + 1][i], "meadow" if k != 1 else "cliff", (0, 0, 5, 4))
        m.face(ring[-1], [(.5, .5)] * N, "meadow")
    for i in range(3):
        a = tau * i / 3; P = lambda r, z: (-70 + r * cos(a), r * sin(a), z)
        for k, (r0, z0, r1, z1) in enumerate(((13, 84, 8, 112), (8, 112, 5, 140), (5, 140, 9, 160), (9, 160, 9, 200))): m.tube(P(r0, z0), P(r1, z1), 1.3, "noise#e8e4dc" if k % 2 else "noise#d8382a", n=5)
        m.box(P(9, 200.5), (1.6, 1.6, 1.6), "headlight#ff3020")
    for z, r in ((112, 8), (140, 5), (160, 9), (185, 9)): [m.tube((-70 + r * cos(tau * i / 3), r * sin(tau * i / 3), z), (-70 + r * cos(tau * (i + 1) / 3), r * sin(tau * (i + 1) / 3), z), .9, "noise#d8382a", n=4) for i in range(3)]
    m.build("SutroHill")
    m = Mesh(); N = 14; dome(m, [(70, -8), (52, 12), (30, 26), (12, 31), (.5, 31.5)], "meadow", N, 14); m.tube((0, 0, 30), (0, 0, 62), 4.4, "column#f0e8d8", 4.0, 14, (0, 0, 4, 1)); m.tube((0, 0, 62), (0, 0, 67), 3.6, "column#f0e8d8", 3.6, 14, (0, 0, 1, 1), caps=True); m.build("CoitHill")
    m = Mesh(); dome(m, [(90, -6), (72, 9), (40, 16), (20, 18), (.5, 18)], "cliff", 12, 12); block(m, 0, 0, 74, 18, 12, 27, "f_office#e8dcc8", "roof", 10, 8); block(m, 48, 14, 16, 12, 6, 18, "f_office#e8dcc8", "roof", 8, 8); m.tube((-46, 0, 10), (-46, 0, 42), 2, "noise#e8e4dc", 1.5, 8); m.box((-46, 0, 43), (2.6, 2.6, 2.6), "headlight#fff0c0"); m.build("Alcatraz")
    m = Mesh(); m.box((0, 0, .9), (2.3, 8.2, .9), "noise#7a1e24"); m.box((0, 0, 1.5), (2.4, 8.4, .25), "noise#c8a03a"); m.box((0, 1.6, 2.4), (2.2, 4.4, 1.6), "carglass"); m.box((0, 0, 3.35), (2.5, 8.2, .25), "noise#e8dcb8"); m.box((0, 0, 3.7), (1.4, 6, .45), "noise#7a1e24")
    for x in (-1.05, 1.05): [m.tube((x, y, 1.6), (x, y, 3.3), .05, "noise#c8a03a", n=4) for y in (-3.9, -2.4, -.8)]; m.box((x * .8, -2.4, 1.85), (.4, 3, .5), "bark")
    m.box((0, -4.12, 1.0), (.5, .1, .4), "headlight"); m.box((1.17, 1.6, 1.0), (.03, 4, .5), "street_14"); m.box((-1.17, 1.6, 1.0), (.03, 4, .5), "street_14"); m.build("CableCar")
    def cards(m, mat, z, w, h, n=3, lean=0.):
        for i in range(n): a = pi * i / n; c, s = cos(a) * w / 2, sin(a) * w / 2; m.quad((lean - c, -s, z - h / 2), (lean + c, s, z - h / 2), (lean + c, s, z + h / 2), (lean - c, -s, z + h / 2), mat, double=True)
    m = Mesh(); m.tube((0, 0, -1), (.9, 0, 4), .34, "bark", .24, 6, (0, 0, 1, 3)); m.tube((.9, 0, 3.8), (2.6, .5, 6.2), .2, "bark", .1, 5); m.tube((.9, 0, 3.8), (-.8, -.5, 6.0), .2, "bark", .1, 5); cards(m, "cypress", 6.6, 8.6, 4.2, 3, 1.3); m.quad((-3, -3.6, 6.5), (5.4, -3.6, 6.8), (5.4, 3.6, 6.8), (-3, 3.6, 6.5), "cypress", double=True); m.build("Cypress")
    m = Mesh(); m.tube((0, 0, -1), (.3, 0, 9), .36, "eucbark", .24, 6, (0, 0, 1, 4)); m.tube((.3, 0, 8.5), (1.6, .4, 13), .18, "eucbark", .08, 5); m.tube((.3, 0, 8.5), (-1.1, -.3, 14), .18, "eucbark", .08, 5); cards(m, "euc", 13.2, 6.4, 9.0, 3, .2); cards(m, "euc", 9.2, 4.2, 4.2, 2, .9); m.build("Eucalyptus")
    m = Mesh(); block(m, 0, 0, 34, 12, -5, 8, "f_vict#f4e8d8", None, 8, 8); block(m, 0, -7, 34, 2.4, -5, .4, "noise#c8b8a0", "noise#8a7a68"); m.box((0, -7.2, 4.2), (34.4, 3, .25), "noise#e8e0d0"); [m.tube((x, -8.2, .3), (x, -8.2, 7.6), .16, "noise#f0ece0", n=4) for x in range(-16, 17, 4)]
    for s in (-1, 1): m.quad(*[(-18 * s, s * 9, 7.8), (18 * s, s * 9, 7.8), (18 * s, 0, 12.4), (-18 * s, 0, 12.4)], "tileroof", (0, 0, 8, 2)); m.face([(s * 17, -s * 6, 8), (s * 17, s * 6, 8), (s * 17, 0, 12)], [(0, 0), (1, 0), (.5, 1)], "noise#f0e6d6")
    m.build("Barracks")
    m = Mesh(); m.tube((0, 0, -.3), (0, 0, 7.4), .07, "metal", n=5); m.quad((.08, 0, 5.4), (2.9, .15, 5.3), (2.9, .15, 7.0), (.08, 0, 7.1), "prideflag", double=True); m.build("PrideFlag")
    export("sf")

def garage():
    reset()
    m = Mesh(); N, K = 24, 12; P = lambda i, k: (cos(pi * k / K - pi / 2) * sin(tau * i / N - pi), -cos(pi * k / K - pi / 2) * cos(tau * i / N - pi), sin(pi * k / K - pi / 2))
    for i in range(N):                                                          # unit globe. Longitude 0 faces -Y
        for k in range(K):
            q = [P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)]; t = [(i / N, k / K), ((i + 1) / N, k / K), ((i + 1) / N, (k + 1) / K), (i / N, (k + 1) / K)]
            if k == 0: q.pop(1); t.pop(1)
            elif k == K - 1: q.pop(2); t.pop(2)
            m.face(q, t, "globe", True)
    m.build("Globe")
    m = Mesh(); B = "metal#e0b050"; T = radians(23.4); r = 1.09; arc = [(sin(a + T) * r, 0, cos(a + T) * r) for a in (pi * k / 12 for k in range(13))]          # half ring on the right, axle tilted
    for a, b in zip(arc, arc[1:]): m.tube(a, b, .038, B, n=6)
    for s in (1, -1): m.tube((sin(T) * r * s, 0, cos(T) * r * s), (sin(T) * .97 * s, 0, cos(T) * .97 * s), .05, B, n=6, caps=True)
    m.tube((.0, 0, -1.45), (.0, 0, -1.08), .07, B, .05, 8); m.loft([(-1.58, .62, .62), (-1.50, .58, .58), (-1.44, .20, .20), (-1.38, .09, .09)], "deskwood", 14); m.build("GlobeStand")
    m = Mesh()                                                                  # five-pointed star, puffed up in the middle. Faces -Y
    pt = [(sin(tau * i / 10) * (1 if i % 2 == 0 else .42), 0, cos(tau * i / 10) * (1 if i % 2 == 0 else .42)) for i in range(10)]
    for i in range(10):
        a, b = pt[i], pt[(i + 1) % 10]; m.face([b, a, (0, -.30, 0)], [(0, 0), (1, 0), (.5, 1)], "gold"); m.face([a, b, (0, .30, 0)], [(0, 0), (1, 0), (.5, 1)], "gold")
    m.build("Star")
    m = Mesh(); W, D, H = 1.7, .85, .78                                          # desk that has been thrown out at least twice
    m.box((0, 0, H - .025), (W, D, .05), "deskwood", (0, 0, 1, 1)); m.box((.56, 0, .36), (.48, D - .08, .70), "deskwood", mats={"-y": "drawers"}); m.box((-.40, D / 2 - .08, .52), (1.4, .03, .42), "deskwood")
    for y in (-.36, .36): m.box((-.78, y, .365), (.07, .07, .73), "deskwood")
    m.box((-.77, -.36, .03), (.13, .13, .06), "routemap"); m.build("Desk")                       # folded paper under the short leg
    m = Mesh(); m.quad((-.32, -.24, .004), (.06, -.30, .004), (.11, .02, .004), (-.27, .08, .004), "routemap"); m.quad((-.40, -.36, .002), (-.10, -.40, .002), (-.08, -.20, .002), (-.38, -.16, .002), "routemap#d8c8b0")
    m.tube((-.62, -.10, 0), (-.62, -.10, .10), .040, "noise#e8e4d4", n=10); m.tube((-.62, -.10, .085), (-.62, -.10, .086), .036, "noise#3a2010", n=10, caps=True); m.path([(-.662, -.10, .08), (-.692, -.10, .07), (-.692, -.10, .035), (-.662, -.10, .022)], .008, "noise#e8e4d4", 5)
    m.box((-.52, .18, .035), (.17, .12, .07), "noise#e83aa8"); m.box((-.52, .115, .040), (.12, .008, .035), "noise#17171c"); m.box((-.30, -.33, .012), (.10, .064, .016), "noise#17171c", rot=Matrix.Rotation(.4, 3, "Z"))       # tape player, tape
    m.tube((.10, -.32, .008), (.26, -.28, .008), .006, "noise#ffd21e", n=5, caps=True); m.box((-.05, .28, .02), (.26, .18, .04), "noise#2a4a7a"); m.box((-.04, .28, .055), (.24, .17, .03), "noise#a8442a"); m.build("DeskClutter")
    m = Mesh(); C = "noise#a83224"; m.tube((0, 0, 0), (0, 0, .03), .10, C, n=10, caps=True); m.tube((0, 0, .03), (-.10, 0, .34), .012, "metal", n=5); m.tube((-.10, 0, .34), (.16, -.08, .56), .012, "metal", n=5)
    m.tube((.12, -.07, .58), (.24, -.12, .47), .045, C, .10, 10); m.tube((.235, -.118, .475), (.236, -.1185, .474), .092, "headlight#ffd9a0", n=10, caps=True); m.build("DeskLamp")
    m = Mesh(); U = "standblue"; L = .42; y, z = -.252, L + .885                 # shop repair stand. Bike coordinates: clamps the seatpost, column on the far side
    for a in (.45, 2.0, 3.6, 5.2): m.tube((-.42, y, .10), (-.42 + cos(a) * .52, y + sin(a) * .52, .03), .022, U, n=6, caps=True); m.box((-.42 + cos(a) * .52, y + sin(a) * .52, .02), (.07, .07, .04), "noise#17171c")
    m.tube((-.42, y, .06), (-.42, y, .95), .030, U, n=8); m.tube((-.42, y, .85), (-.42, y, z + .10), .022, "metal", n=8, caps=True); m.tube((-.42, y, .90), (-.42, y, .97), .042, "noise#17171c", n=8, caps=True); m.box((-.47, y, .93), (.06, .02, .02), "noise#17171c")
    m.tube((-.47, y, z), (-.10, y, z), .024, U, n=8, caps=True); m.box((-.06, y, z), (.09, .06, .11), U); m.box((.0, y + .030, z), (.075, .022, .10), "noise#17171c"); m.box((.0, y - .030, z), (.075, .022, .10), "noise#17171c")
    m.tube((-.14, y, z), (-.14, y - .15, z + .06), .008, "metal", n=5); m.tube((-.14, y - .14, z + .055), (-.14, y - .18, z + .075), .015, "noise#17171c", n=6, caps=True); m.build("BikeStand")
    m = Mesh(); m.box((0, 0, .44), (1.5, .55, .05), "deskwood"); [m.box((x, d, .21), (.07, .07, .42), "noise#5a5e66") for x in (-.68, .68) for d in (-.2, .2)]
    m.box((-.36, 0, .60), (.44, .24, .26), "noise#c2271f", taper=(.95, .85)); m.box((-.36, 0, .75), (.24, .04, .05), "noise#17171c"); m.box((.12, .05, .52), (.16, .22, .10), "noise#2a4a7a"); m.tube((.40, 0, .47), (.40, 0, .66), .045, "noise#ffd21e", n=8, caps=True); m.tube((.40, 0, .66), (.40, 0, .73), .012, "noise#17171c", n=5); m.build("Bench")
    m = Mesh(); X = .75                                                         # clothes rail and shoe boxes
    for x in (-X, X): m.tube((x, 0, .02), (x, 0, 1.75), .018, "metal", n=6); m.box((x, 0, .03), (.05, .5, .05), "noise#5a5e66")
    m.tube((-X, 0, 1.75), (X, 0, 1.75), .018, "metal", n=6)
    for i, (x, tex) in enumerate(((-.55, "shirt_tucson"), (-.36, "jersey"), (-.17, "shirt_c"), (.05, "canvaspant"), (.26, "shirt"), (.46, "cargo"))):
        m.path([(x, 0, 1.76), (x, 0, 1.69)], .005, "metal", 4); m.loft([(.95 + .03 * (i % 3), .035, .19), (1.45, .040, .20), (1.62, .030, .21), (1.68, .015, .06)], tex, 8, (.25, 0, 1.25, 1));
        n = 8 * 3 * 4 + 16; m.v[-n:] = [(p[0] + x, p[1], p[2]) for p in m.v[-n:]]
    for x, z, w, c in ((-.45, .09, .34, "c2271f"), (-.43, .23, .32, "1c5a3c"), (.0, .09, .34, "e8641c"), (.42, .09, .33, "2a4a7a"), (.40, .23, .33, "e8e4d4"), (.44, .37, .31, "17171c")): m.box((x, -.02, z), (w, .22, .13), "noise#" + c); m.box((x, -.02, z + .05), (w + .012, .232, .035), "noise#d8d2c4")
    m.build("Rail")
    bedroom(); export("garage")

def bedroom():
    """The corner somebody sleeps in. Bed origin on the floor in the middle, headboard at +Y. The laptop stands where scripts/menu.gd puts it."""
    K = "noise#17171c"; m = Mesh(); W, L, T = 1.70, 2.0, .46
    m.box((0, 1.02, .55), (W + .10, .06, 1.10), "deskwood"); m.box((0, 0, .20), (W, L, .16), "deskwood"); [m.box((x, y, .06), (.09, .09, .12), "deskwood") for x in (-.78, .78) for y in (-.92, .92)]
    m.box((0, 0, .37), (W - .04, L - .04, .18), "ticking", (0, 0, 2, 2)); m.build("Bed")
    lap = (0.0, .10)
    def lie(x, y):                                                              # how high the duvet lies: ridges, a kicked-back edge, flat under the laptop
        a = abs(sin(x * 6.1 + y * 3.3 + 1.2 * sin(y * 4.7))); b = abs(sin(x * 3.1 - y * 7.4 + 1.6 * sin(x * 5.0))); c = abs(sin(x * 13 + y * 9 + 2 * sin(y * 11 - x * 4)))
        z = .025 + .085 * a ** 3 + .070 * b ** 4 + .022 * c + .10 * max(0, 1 - abs(y - .40) / .16) * (1 - .4 * sin(x * 8) ** 2)
        d = max(abs(x - lap[0]) / .30, abs(y - lap[1]) / .27); k = min(1, max(0, (d - .85) / .5))
        return T + .035 + (z - .035) * k
    m = Mesh(); N, M = 34, 26; g = {}
    for i in range(N + 1):
        for j in range(M + 1):
            x, y = -1.06 + 2.12 * i / N, -1.10 + (1.56 + .10 * sin(i * .55)) * j / M; h = lie(max(-.85, min(.85, x)), max(-1, y))
            if abs(x) > .86: s = abs(x) - .86; h = max(.14, h - s * 1.9 - .02 * sin(y * 17)); x = copysign(.86 + min(s, .05) + .025 * sin(y * 13 + i), x)
            if y < -1.0: h -= .12
            g[i, j] = (x, y, h)
    for i in range(N):
        for j in range(M): m.face([g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]], [(a * 3 / N, b * 2.4 / M) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], "duvet", True)
    m.build("Duvet")
    m = Mesh()
    for x, y, r, t, tex in ((-.46, .74, .12, .0, "ticking"), (.45, .78, -.20, .0, "noise#c8c2b4")):                                          # pillows with a dent in them
        q = Matrix.Rotation(r, 3, "Z"); P = lambda u, v, s: tuple(q @ Vector((.36 * u, .23 * v, 0)) + Vector((x, y, T + .085 + s * (.012 + .080 * (1 - u ** 4) * (1 - v ** 4) - (.050 if s > 0 else 0) * max(0, 1 - 2.4 * (u * u + v * v))))))
        n = 7; e = [2 * i / n - 1 for i in range(n + 1)]
        for i in range(n):
            for j in range(n):
                a, b, c, d = (e[i], e[j]), (e[i + 1], e[j]), (e[i + 1], e[j + 1]), (e[i], e[j + 1]); uv = [((u + 1) / 2, (v + 1) / 2) for u, v in (a, b, c, d)]
                m.face([P(*k, 1) for k in (a, b, c, d)], uv, tex, True); m.face([P(*k, -1) for k in (d, c, b, a)], uv[::-1], tex, True)
    m.build("Pillows")
    m = Mesh(); R = lambda a: Matrix.Rotation(a, 3, "Z"); at = lambda x, y, up=0: (x, y, lie(x, y) + up)
    c = at(.60, .20, .055); m.box(c, (.34, .34, .035), "noise#d8ac74", rot=R(.35), mats={"+z": "pizza"}); q = R(.35) @ Matrix.Rotation(-1.15, 3, "X"); o = R(.35) @ Vector((0, .17, .018)); m.box(tuple(Vector(c) + o + q @ Vector((0, 0, 0)) + R(.35) @ Vector((0, .07, .155))), (.34, .34, .012), "pizzabox", rot=q)
    for x, y, a, c in ((-.40, .02, .5, "c2271f"), (-.56, -.10, 1.9, "2a8a5a"), (.42, -.12, -.6, "2458b8")):                                  # cans, dead soldiers
        z = at(x, y, .038)[2]; d = Vector((cos(a), sin(a), 0)) * .055; p = Vector((x, y, z)); m.tube(p - d, p + d, .032, "noise#" + c, .030, 8); m.tube(p + d, p + d * 1.12, .030, "metal", .024, 8, caps=True); m.tube(p - d * 1.12, p - d, .024, "metal", .032, 8, caps=True)
    x, y = -.36, .24; z = lie(x, y); m.tube((x, y, z), (x, y, z + .105), .036, "noise#f4ecd8", .050, 10); m.tube((x, y, z + .035), (x, y, z + .070), .0425, "noise#c2271f", .0465, 10); m.tube((x, y, z + .088), (x, y, z + .089), .044, "noise#d8a040", n=10, caps=True); m.path([(x + .01, y, z + .08), (x + .07, y + .02, z + .21)], .004, "noise#d8b48a", 4)      # instant noodles
    c = Vector(at(.36, .30, .03)); m.box(c, (.09, .05, .028), "noise#8a8a94", rot=R(.5)); [m.tube(c + R(.5) @ Vector((s * .055, -.015, 0)), c + R(.5) @ Vector((s * .070, -.06, -.006)), .022, "noise#8a8a94", .015, 6, caps=True) for s in (-1, 1)]; [m.box(c + R(.5) @ Vector((x, .004, .016)), (.012, .012, .008), "noise#" + k, rot=R(.5)) for x, k in ((.040, "c2271f"), (.056, "ffd21e"), (-.050, "2a2a32"))]; m.path([c + Vector((0, .03, 0)), at(.30, .40, .02), at(.10, .46, .03), at(-.2, .44, .02)], .005, K, 4)      # gamepad
    m.path([at(-.62, .30, .02), at(-.54, .36, .025), at(-.50, .46, .02)], .034, "sock", 6); m.path([at(.74, -.16, .02), at(.66, -.24, .02), at(.68, -.36, .02)], .034, "noise#e8e4d4", 6)
    c = Vector(at(-.62, .08, .03)); m.loft([(0, .16, .12), (.03, .15, .13, .01, .01), (.055, .09, .06, -.03, .02), (.07, .03, .03, -.05, .02)], "shirt_lug", 9, (.25, 0, 1.25, 1)); n = 9 * 3 * 4 + 18; m.v[-n:] = [(p[0] + c.x, p[1] + c.y, p[2] + c.z - .015) for p in m.v[-n:]]      # yesterday's shirt
    m.path([(.20, lap[1] + .02, T + .05), at(.32, .02, .015), at(.50, -.06, .015), at(.66, -.02, .015), at(.80, .06, .02), (.95, .10, .30), (1.02, .20, .02)], .006, K, 4)                                   # charger
    m.build("BedMess")
    m = Mesh(); m.box((0, 0, .011), (.44, .30, .022), K, mats={"+z": None}); m.quad((-.22, -.15, .022), (.22, -.15, .022), (.22, .15, .022), (-.22, .15, .022), "laptop")
    q = Matrix.Rotation(-radians(20), 3, "X"); h = Vector((0, .145, .022)); P = lambda x, y, z: tuple(h + q @ Vector((x, y, z)))             # lid, 20 degrees past upright
    m.box(P(0, .006, .137), (.44, .012, .262), K, rot=q); [m.tube((x, .145, .024), (x + .05, .145, .024), .011, "noise#4c4a52", n=6, caps=True) for x in (-.19, .14)]
    for x0, x1, z0, z1, k in ((-.215, .215, .008, .0225, "4c4a52"), (-.215, .215, .2515, .266, "4c4a52"), (-.215, -.202, .0225, .2515, "4c4a52"), (.202, .215, .0225, .2515, "4c4a52")): m.quad(P(x0, -.0015, z0), P(x1, -.0015, z0), P(x1, -.0015, z1), P(x0, -.0015, z1), "noise#" + k)                   # bezel
    m.quad(P(.150, -.0022, .262), P(.150, -.0022, .240), P(.222, -.0022, .240), P(.222, -.0022, .262), "noise#c8c8c0"); m.quad(P(.196, -.0028, .190), P(.225, -.0028, .186), P(.225, -.0028, .250), P(.196, -.0028, .254), "noise#c8c8c0")                                # duct tape on the corner
    m.quad(P(-.236, -.0024, .018), P(-.190, -.0024, .010), P(-.182, -.0024, .054), P(-.228, -.0024, .062), "noise#ffe83a"); m.tube(P(0, -.002, .259), P(0, -.0021, .259), .003, "noise#17171c", n=6, caps=True); m.build("Laptop")
    m = Mesh(); F = "noise#24242c"; ring = [(cos(a) * .115, sin(a) * .085, .062 + .010 * sin(a * 2)) for a in (radians(d) for d in range(-30, 271, 25))]                     # alley cat, asleep, technically
    for i in range(len(ring) - 1): a = .058 + .030 * sin(pi * i / (len(ring) - 1)); b = .058 + .030 * sin(pi * (i + 1) / (len(ring) - 1)); m.tube(ring[i], ring[i + 1], a, F, b, 9, caps=i in (0, len(ring) - 2))
    m.path([(cos(radians(d)) * .150, sin(radians(d)) * .125, .030) for d in range(-120, 21, 28)], .018, F, 6); c = Vector((.095, -.095, .085)); m.loft([(-.055, .028, .026), (-.035, .055, .048), (.0, .064, .054), (.034, .048, .042), (.050, .020, .018)], F, 10); n = 10 * 4 * 4 + 20; m.v[-n:] = [(p[0] + c.x, p[1] + c.y, p[2] + c.z) for p in m.v[-n:]]
    for s in (-1, 1): b = c + Vector((s * .036, .004, .034)); m.tube(b, b + Vector((s * .014, .004, .052)), .024, F, .002, 4); m.box(c + Vector((s * .026, -.051, .008)), (.020, .006, .005), "noise#ffe83a"); [m.tube(c + Vector((s * .02, -.052, -.014)), c + Vector((s * .075, -.062, -.010 + k * .012)), .0012, "noise#c8c8d0", n=3) for k in (0, 1)]
    m.box(c + Vector((0, -.054, -.010)), (.012, .006, .008), "noise#ff8ab0"); m.build("Kat")
    m = Mesh(); m.box((0, 0, .17), (.36, .36, .34), "drawers"); m.box((0, 0, .35), (.40, .40, .03), "deskwood"); m.tube((-.06, .02, .365), (-.06, .02, .50), .045, "noise#2a8a8c", .025, 8); m.tube((-.06, .02, .49), (-.06, .02, .66), .15, "headlight#ffb878", .085, 10); m.tube((.10, -.08, .365), (.10, -.08, .47), .032, "noise#7a4a1a", .030, 8, caps=True); m.box((.04, -.12, .372), (.10, .07, .014), K, rot=R(.3)); m.build("Nightstand")
    m = Mesh(); p = [(-1.35 + 2.7 * i / 18, 0, .10 - .16 * abs(sin(pi * i / 6)) ) for i in range(19)]; m.path(p, .004, K, 3, caps=False)      # string lights
    for i, q in enumerate(p[::1]): m.tube((q[0], -.012, q[2] - .010), (q[0], -.012, q[2] - .042), .014, "headlight#" + ("ff5ab0", "ffd86a", "6ae8ff")[i % 3], .006, 5, caps=True)
    m.build("Lights")

# ============================================================ PEDESTRIANS
# Eighteen adults, one texture sheet. Heights are fractions of the person's own height, so scripts/crowd.gd can find the joints:
# hip .50, knee .27, shoulder .80, elbow .63, neck .845. Everybody has a phone, folded away until they look at it. Parts are named Ped<number>x<height in cm>_<bone>, modelled standing at the origin.
# Colours #fefefe and #fdfdfd mean "top" and "bottom": those get a different colour on every copy.
CELLS = "man woman oldman oldwoman beard specs shades visor plain stripe plaid floral tie hivis denim knit leather puffer scrubs dots hair curls shoe wood print cardigan apron tiedye track pleat bag glow".split()
TOP, BOT = "fefefe", "fdfdfd"
RIGHT = (1, 5, 12, 13)                                       # who holds their phone in the right hand: the others carry something in it

class Bones:
    def __init__(self): self.m = {}
    def __call__(self, bone, shape, cell, col, *a, **k):
        m = self.m.setdefault(bone, Mesh()); n = len(m.uv); getattr(m, shape)(*a, "peds#" + col, **k)
        i = CELLS.index(cell); x, y = i % 4, i // 4; f = lambda v: min(.97, max(.03, v))
        for j in range(n, len(m.uv)): m.uv[j] = [((x + f(u)) / 4, 1 - (y + 1 - f(v)) / 8) for u, v in m.uv[j]]
        return self

def person(num, H, skin, face, hair, haircol, top, bottom, shoes="2a2420", w=.20, chest=.115, waist=.15, belly=.11, gut=0, hips=.155, seat=.115, limb=1.0, topcol=TOP, botcol=BOT, sleeve="long", leg="long", extra=None, head=1.0):
    p = Bones(); h = lambda f: f * H; k = .97 * head * (.94 + .06 * H / 1.75)
    # torso, neck, head
    p("Body", "loft", top, topcol, [(h(.475), hips * .96, seat), (h(.53), hips, seat, 0, -.008), (h(.60), waist, belly, 0, gut), (h(.69), (waist + w) * .5, (belly + chest) * .5, 0, gut * .5), (h(.765), w, chest), (h(.81), w * .93, chest * .8), (h(.842), w * .42, .065)], n=8, power=.85)
    p("Body", "loft", "plain", skin, [(h(.822), .066, .066), (h(.88), .056, .060, 0, .008)], n=6, caps=(False, False)); z = h(1) - .262 * k; f = lambda *r: [(z + a * k, b * k, c * k, 0, d * k) for a, b, c, d in r]
    p("Body", "loft", face, skin, f((-.01, .042, .048, .018), (.03, .064, .080, .020), (.10, .080, .098, .010), (.19, .084, .106, 0), (.245, .066, .084, 0), (.262, .030, .040, 0)), n=10, power=.9); p("Body", "box", "plain", skin, (0, (.118) * k, z + .098 * k), (.024, .034, .042), taper=(.6, .45))
    for s in (-1, 1): p("Body", "box", "plain", skin, (s * .086 * k, -.004, z + .105 * k), (.014, .03, .046))
    cap = lambda grow, cell, col, lo=.12, rows=None: p("Body", "loft", cell, col, rows or f((lo, .088 + grow, .106 + grow, -.016), (.19, .092 + grow, .113 + grow, -.004), (.25, .074 + grow, .092 + grow, -.004), (.278 + grow, .034, .044, -.004)), n=8, power=.9)
    back = lambda lo, grow=.012, cell="hair", wide=.088: p("Body", "loft", cell, haircol, f((lo, wide * .8, .050, -.075), (.06, wide, .060 + grow, -.060), (.20, wide, .070 + grow, -.040)), n=6)
    if hair == "short": cap(.004, "hair", haircol, .135)
    elif hair == "ring": p("Body", "loft", "hair", haircol, f((.07, .088, .050, -.060), (.15, .094, .066, -.050)), n=8)
    elif hair == "curls": cap(.020, "curls", haircol, .105); back(.04, .02, "curls", .100)
    elif hair == "afro": cap(0, "curls", haircol, rows=f((.09, .120, .110, -.045), (.16, .160, .160, -.025), (.25, .160, .160, -.012), (.33, .110, .115, -.010), (.36, .045, .050, -.010)))
    elif hair == "bun": cap(.006, "hair", haircol, .125); back(.08); p("Body", "loft", "hair", haircol, f((.20, .030, .030, -.125), (.235, .052, .050, -.130), (.275, .030, .030, -.125)), n=6)
    elif hair == "long": cap(.010, "hair", haircol, .125); back(-.12, .015, "hair", .096)
    elif hair == "bob": cap(.014, "hair", haircol, .125); back(.00, .02, "hair", .100)
    elif hair == "pony": cap(.004, "hair", haircol, .130); p("Body", "tube", "hair", haircol, (0, -.105 * k, z + .20 * k), (0, -.175 * k, z - .02 * k), .034, r1=.014, n=5)
    elif hair == "mohawk":
        for i in range(5): a = radians(35 + i * 32); p("Body", "box", "hair", haircol, (0, cos(a) * .13 * k, z + (.16 + sin(a) * .13) * k), (.022, .070, .085), rot=Matrix.Rotation(a - pi / 2, 3, "X"))
    elif hair == "dreads":
        cap(.012, "curls", haircol, .125)
        for i in range(7): a = radians(180 + 30 * i); p("Body", "tube", "curls", haircol, (cos(a) * .088 * k, sin(a) * .085 * k, z + .16 * k), (cos(a) * .115 * k, sin(a) * .115 * k - .01, z - .12 * k), .018, n=4)
    # legs
    hx = hips * .52; r = .072 * limb
    for S, s in (("L", -1), ("R", 1)):
        bare = leg in ("short", "skirt"); cloth = bottom
        if leg != "gown": p("Thigh" + S, "loft", "plain" if leg == "skirt" else cloth, skin if leg == "skirt" else botcol, [(h(z_), rr * (1.0 if leg != "short" else 1.12), rr * 1.08, s * x_, 0) for z_, rr, x_ in ((.515, r * 1.12, hx), (.40, r * 1.08, hx), (.262, r * (.80 if leg != "short" else 1.02), hx * .95))], n=6)
        p("Shin" + S, "loft", "plain" if bare else cloth, skin if bare else botcol, [(h(.285), r * .80, r * .84, s * hx * .95, 0), (h(.20), r * .78, r * .86, s * hx * .95, -.010), (h(.045), r * (.54 if bare or leg in ("tight", "gown") else .82), r * (.56 if bare or leg in ("tight", "gown") else .90), s * hx * .95, 0)], n=6)
        p("Shin" + S, "box", "shoe", shoes, (s * hx * .95, .048, h(.022) + .004), (.082, .235, h(.050)), taper=(.86, .80))
        a = (s * (w - .022), 0, h(.80)); e = (s * (w + .030), 0, h(.63)); q = (s * (w + .040), .005, h(.485)); ra = .046 * limb
        p("Arm" + S, "tube", top if sleeve != "none" else "plain", topcol if sleeve != "none" else skin, (a[0], 0, h(.822)), e, ra * 1.22, r1=ra * (.92 if sleeve != "short" else 1.10), n=6, caps=True)
        p("Arm" + S, "tube", top if sleeve != "none" else "plain", topcol if sleeve != "none" else skin, (a[0] - s * .028, 0, h(.842)), (a[0], 0, h(.821)), ra * .62, r1=ra * 1.22, n=6, caps=True)      # round shoulders
        p("Fore" + S, "tube", top if sleeve == "long" else "plain", topcol if sleeve == "long" else skin, (e[0], 0, h(.64)), q, ra * .92, r1=ra * .66, n=6, caps=True); p("Fore" + S, "box", "plain", skin, (q[0], .008, h(.462)), (.040, .062, .085))
    if leg == "skirt": p("Skirt", "loft", bottom, botcol, [(h(.27), hips * 1.18, seat * 1.35), (h(.42), hips * 1.10, seat * 1.18), (h(.60), waist * 1.03, belly * 1.05, 0, gut)], n=8, power=.9)
    if leg == "gown": p("Skirt", "loft", bottom, botcol, [(h(.055), hips * 1.35, seat * 1.75), (h(.30), hips * 1.18, seat * 1.40), (h(.60), waist * 1.03, belly * 1.05, 0, gut)], n=8, power=.9)
    hand = lambda s: (s * (w + .040), .02, h(.462))
    if extra: extra(p, h, z, k, hand, f)
    s = 1 if num in RIGHT else -1; x, y, z = hand(s); b = "Phone" + ("R" if s > 0 else "L")                # the screen is in front of a hanging hand, so it looks you in the face once the arm is up
    p(b, "box", "plain", ("f4f4f8", "ff3a9a", "2a2a34", "38e8ff")[num % 4], (x, y + .035, z - .055), (.095, .020, .185)); p(b, "box", "glow", "ffffff", (x, y + .047, z - .055), (.083, .006, .165))
    for bone, m in p.m.items(): m.build("Ped%02dx%d_%s" % (num, round(H * 100), bone))

def pedestrians():
    reset()
    def brim(p, z, k, rx, ry, lift, cell, col, drop=0): p("Body", "loft", cell, col, [(z + (lift - drop) * k, rx, ry), (z + (lift + .012) * k, rx * .34, ry * .42)], n=10, caps=(True, False))
    def beard(p, z, k, col, low=-.05, cell="curls", deep=.02): p("Body", "loft", cell, col, [(z + low * k, .030, .030, 0, .058 * k), (z + .02 * k, .062 * k, .050, 0, .050 * k), (z + .068 * k, .070 * k, .052 + deep * .5, 0, .040 * k)], n=8)
    def purse(p, h, col, s=1, big=1.0, cell="bag"): p("Body", "box", cell, col, (s * .245, -.01, h(.50)), (.07 * big, .22 * big, .17 * big)); p("Body", "path", "plain", col, [(s * .235, 0, h(.55)), (s * .10, .10, h(.72)), (-s * .02, .03, h(.838))], .011, n=3)
    def held(p, at, dy, dz, size, cell, col, side="R"): p("Fore" + side, "box", cell, col, (at[0], at[1] + dy, at[2] + dz), size)
    def cup(p, at): p("ForeR", "tube", "plain", "f0ece0", (at[0], at[1] + .05, at[2] - .07), (at[0], at[1] + .05, at[2] + .05), .032, r1=.040, n=6, caps=True)

    def office(p, h, z, k, at, f): p("Body", "quad", "tie", "ffffff", (-.055, .121, h(.655)), (.055, .121, h(.655)), (.085, .104, h(.808)), (-.085, .104, h(.808))); held(p, at(1), 0, -.17, (.07, .36, .25), "bag", "5a3420")
    person(0, 1.80, "e0ac8c", "specs", "short", "4a3428", "plain", "plain", topcol="3a4254", botcol="3a4254", extra=office)                                                                  # salaryman, briefcase
    def boss(p, h, z, k, at, f): p("Body", "quad", "plain", "f4e8e0", (-.03, .112, h(.68)), (.03, .112, h(.68)), (.060, .098, h(.808)), (-.060, .098, h(.808))); purse(p, h, "8a2030", -1)
    person(1, 1.70, "8a5a40", "woman", "bun", "1c1614", "plain", "plain", shoes="8a2030", w=.175, chest=.110, waist=.120, belly=.095, hips=.165, leg="skirt", limb=.86, extra=boss)                    # exec
    def aloha(p, h, z, k, at, f): beard(p, z, k, "8a5a34"); held(p, at(1), .05, .02, (.09, .09, .06), "plaid", "f0d090")
    person(2, 1.78, "f0b898", "man", "short", "8a5a34", "floral", "plain", shoes="a87848", w=.245, chest=.150, waist=.235, belly=.205, gut=.055, hips=.215, seat=.155, limb=1.3, topcol=TOP, sleeve="short", leg="short", extra=aloha)      # big fella, taco
    def nana(p, h, z, k, at, f): p("ForeR", "path", "wood", "8a5a3a", [(at(1)[0], .10, .02), (at(1)[0], .06, h(.47)), (at(1)[0], -.03, h(.485))], .013, n=4); purse(p, h, "6a4a7a", -1, 1.1)
    person(3, 1.54, "f0c8b0", "oldwoman", "curls", "e8e4e8", "cardigan", "pleat", shoes="7a6a5a", w=.175, chest=.125, waist=.165, belly=.140, gut=.015, hips=.185, seat=.135, limb=.95, leg="skirt", extra=nana)     # cane and handbag
    def pops(p, h, z, k, at, f):
        for s in (-1, 1): p("Body", "path", "plain", "a83224", [(s * .10, .165, h(.56)), (s * .10, .150, h(.70)), (s * .09, .075, h(.822)), (s * .06, -.125, h(.70)), (s * .04, -.12, h(.56))], .013, n=3)
        brim(p, z, k, .105, .150, .185, "plaid", "9a9078"); p("Body", "loft", "plaid", "9a9078", f((.19, .104, .130, .008), (.235, .100, .124, .004), (.255, .055, .070, 0)), n=8)
    person(4, 1.68, "e8b8a0", "oldman", "ring", "e4e0dc", "plain", "plain", w=.195, chest=.125, waist=.190, belly=.170, gut=.045, hips=.170, topcol="e8e2d0", botcol=BOT, extra=pops)                             # braces, flat cap
    def jogger(p, h, z, k, at, f): p("Body", "loft", "plain", "ff3a9a", f((.165, .092, .114, 0), (.195, .092, .114, 0)), n=8, caps=(False, False)); held(p, at(-1), 0, .10, (.055, .065, .05), "plain", "ffffff", "L")
    person(5, 1.76, "6a4230", "woman", "pony", "17120f", "track", "track", shoes="38e8ff", w=.170, chest=.110, waist=.115, belly=.090, hips=.150, limb=.88, sleeve="none", leg="tight", botcol="26262e", extra=jogger)     # runner
    def hardhat(p, h, z, k, at, f): p("Body", "loft", "plain", "ffb01e", f((.165, .104, .130, .004), (.215, .104, .128, 0), (.275, .074, .092, 0), (.300, .030, .036, 0)), n=8); brim(p, z, k, .120, .165, .165, "plain", "ffb01e"); held(p, at(1), 0, -.12, (.16, .34, .16), "bag", "c23a24")
    person(6, 1.84, "b87850", "beard", "short", "2a1c14", "hivis", "denim", shoes="a86a34", w=.235, chest=.140, waist=.185, belly=.140, gut=.015, hips=.170, limb=1.2, topcol="ffffff", botcol="5a6a8a", sleeve="short", extra=hardhat)  # builder
    def punk(p, h, z, k, at, f): [p("Body", "box", "plain", "d8dce4", (s * .17, y, h(.822)), (.022, .022, .04), taper=(.2, .2)) for s in (-1, 1) for y in (-.05, 0, .05)]; p("Body", "path", "plain", "d8dce4", [(.15, .06, h(.52)), (.18, .04, h(.44)), (.13, -.10, h(.50))], .008, n=3)
    person(7, 1.74, "f4d0bc", "man", "mohawk", "3aff6a", "leather", "plaid", shoes="17171c", w=.185, chest=.105, waist=.130, belly=.095, hips=.135, limb=.82, topcol="2a2a32", botcol="b83a3a", leg="tight", extra=punk)
    def chef(p, h, z, k, at, f): p("Body", "loft", "plain", "f4f4f0", f((.17, .094, .116, 0), (.22, .092, .114, 0), (.24, .125, .140, 0), (.36, .130, .145, 0), (.39, .070, .080, 0)), n=8); p("Body", "quad", "apron", "ffffff", (-.14, .175, h(.33)), (.14, .175, h(.33)), (.12, .172, h(.72)), (-.12, .172, h(.72)), double=True); p("Body", "box", "hair", "1a1614", (0, .108 * k, z + .062 * k), (.085, .02, .016))
    person(8, 1.66, "c89068", "man", "short", "1a1614", "plain", "plaid", w=.200, chest=.130, waist=.180, belly=.155, gut=.015, hips=.170, limb=1.05, topcol="f0f0ec", botcol="8a8a92", extra=chef)              # cook on a break
    def nurse(p, h, z, k, at, f): p("Body", "path", "plain", "2a2a34", [(-.06, .02, h(.835)), (-.055, .118, h(.74)), (.02, .125, h(.70))], .009, n=3); p("Body", "box", "print", "ffffff", (.09, .122, h(.73)), (.05, .008, .07)); cup(p, at(1))
    person(9, 1.64, "d8a078", "woman", "bob", "2a1a1a", "scrubs", "scrubs", shoes="f0f0f0", w=.180, chest=.120, waist=.150, belly=.120, hips=.180, seat=.130, limb=1.0, sleeve="short", extra=nurse)
    def goth(p, h, z, k, at, f): brim(p, z, k, .26, .27, .195, "plain", "17141c"); p("Body", "loft", "plain", "17141c", f((.19, .096, .118, 0), (.31, .080, .098, 0), (.32, .050, .060, 0)), n=8); purse(p, h, "2a1a30", 1, .8)
    person(10, 1.72, "f4e4e0", "shades", "long", "17121a", "plain", "pleat", shoes="17141c", w=.165, chest=.105, waist=.110, belly=.085, hips=.150, limb=.80, topcol="221c2a", botcol="2a2034", leg="gown", extra=goth)
    def cowboy(p, h, z, k, at, f): brim(p, z, k, .22, .19, .190, "plain", "c8a878", -.02); p("Body", "loft", "plain", "c8a878", f((.18, .096, .120, 0), (.29, .086, .108, 0), (.335, .040, .090, 0)), n=8); p("Body", "box", "hair", "b8a898", (0, .112 * k, z + .058 * k), (.095, .024, .034)); p("Body", "box", "plain", "e8c860", (0, .125, h(.545)), (.075, .03, .055))
    person(11, 1.88, "d89a78", "oldman", "ring", "b8a898", "plaid", "denim", shoes="6a3a20", w=.205, chest=.115, waist=.150, belly=.115, hips=.145, limb=.95, botcol="6a7a9a", extra=cowboy)
    def sun(p, h, z, k, at, f): held(p, at(-1), 0, -.20, (.16, .30, .30), "stripe", "f0d8a0", "L"); p("Body", "path", "plain", "ffd21e", [(-.075, .07, h(.835)), (0, .13, h(.79)), (.075, .07, h(.835))], .013, n=4)
    person(12, 1.68, "5a3626", "woman", "afro", "17100c", "dots", "dots", shoes="ffb01e", w=.210, chest=.155, waist=.200, belly=.165, gut=.012, hips=.245, seat=.175, limb=1.3, botcol=TOP, sleeve="short", leg="skirt", extra=sun)      # sundress, shopping
    def turban(p, h, z, k, at, f): p("Body", "loft", "pleat", "e8641c", f((.135, .100, .122, -.006), (.20, .122, .140, -.008), (.27, .112, .128, -.006), (.325, .050, .060, 0)), n=8); beard(p, z, k, "c8c4c0", -.10)
    person(13, 1.77, "a86c48", "specs", "none", "c8c4c0", "puffer", "plain", w=.215, chest=.140, waist=.180, belly=.150, gut=.010, hips=.165, limb=1.05, extra=turban)
    def hijab(p, h, z, k, at, f): p("Body", "loft", "plain", TOP, f((-.10, .135, .115, -.010), (-.02, .100, .100, -.012), (.05, .096, .092, -.035), (.13, .098, .098, -.030), (.20, .098, .120, -.004), (.26, .078, .098, -.004), (.288, .030, .040, 0)), n=10); purse(p, h, "a87848", 1); cup(p, at(1))
    person(14, 1.65, "d0a080", "woman", "none", "000000", "plain", "plain", shoes="4a3a3a", w=.180, chest=.120, waist=.150, belly=.120, hips=.175, limb=.95, topcol="6a6a7e", botcol="6a6a7e", leg="gown", extra=hijab)
    def techbro(p, h, z, k, at, f): held(p, at(1), .03, -.06, (.20, .02, .14), "shoe", "a8acb4"); p("Body", "loft", "puffer", "4a4e5a", [(h(.52), .165, .128), (h(.66), .172, .132), (h(.80), .176, .110)], n=8, power=.85, caps=(False, False))
    person(15, 1.91, "f0c0a4", "visor", "short", "c89a5a", "plaid", "plain", shoes="e8e8ec", w=.185, chest=.100, waist=.135, belly=.098, hips=.135, limb=.82, topcol="c0d8f0", botcol="b0a084", extra=techbro)                          # visor and vest
    def tourist(p, h, z, k, at, f): brim(p, z, k, .165, .185, .165, "plain", "f0e8d0", .02); p("Body", "loft", "plain", "f0e8d0", f((.17, .096, .118, 0), (.255, .084, .102, 0), (.27, .050, .060, 0)), n=8); p("Body", "box", "bag", "38a8c8", (0, .185, h(.555)), (.20, .06, .09)); p("Body", "box", "shoe", "22222a", (0, .165, h(.695)), (.11, .06, .075)); p("Body", "path", "plain", "22222a", [(-.055, .15, h(.70)), (-.06, .06, h(.835))], .008, n=3); p("Body", "path", "plain", "22222a", [(.055, .15, h(.70)), (.06, .06, h(.835))], .008, n=3)
    person(16, 1.62, "f4b8a0", "shades", "bob", "d8a850", "tiedye", "denim", shoes="f0f0f0", w=.190, chest=.135, waist=.180, belly=.150, gut=.012, hips=.195, seat=.145, limb=1.1, topcol="ffffff", botcol="c8d0e0", sleeve="short", leg="short", extra=tourist)
    def dj(p, h, z, k, at, f): [p("Body", "box", "plain", "e83a3a", (s * .100 * k, -.004, z + .11 * k), (.030, .07, .075)) for s in (-1, 1)]; p("Body", "path", "plain", "2a2a32", [(-.098 * k, 0, z + .13 * k), (-.075 * k, 0, z + .27 * k), (0, 0, z + .305 * k), (.075 * k, 0, z + .27 * k), (.098 * k, 0, z + .13 * k)], .011, n=4); p("Body", "box", "bag", "3a4a6a", (0, -.20, h(.68)), (.27, .14, .38))
    person(17, 1.93, "4a2e22", "beard", "dreads", "2a1c14", "print", "track", shoes="ffffff", w=.205, chest=.115, waist=.140, belly=.105, hips=.145, limb=.95, sleeve="short", extra=dj)
    export("peds")

only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []              # e.g. `-- milan tokyo` rebuilds just those
for f in (rider, riders, bike, vehicles, landmarks, tucson, sanfran, garage, pedestrians) + cities_models.CITIES + cities2_models.CITIES:
    if not only or f.__name__ in only: f()
