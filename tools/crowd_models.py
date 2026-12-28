"""Pedestrians: eighteen kinds of adult on one sheet of pictures (tools/crowd_tex.py). Each has up to three looks: a for any day, b for the heat, c for the cold.
Heights are fractions of the person's own height, so scripts/crowd.gd can find the joints: hip .50, knee .27, shoulder .80, elbow .63, neck .845.
Everybody has a phone, folded away until they look at it. Parts are named Ped<number><look>x<height in cm>_<bone>, modelled standing at the origin.
Colours #fefefe and #fdfdfd mean "top" and "bottom": those get a different colour on every copy."""
from math import sin, cos, pi, radians
from mathutils import Matrix, Vector
from meshlib import Mesh, reset, export
from crowd_tex import CELLS

TOP, BOT = "fefefe", "fdfdfd"
RIGHT = (1, 5, 12, 13)                                       # who holds their phone in the right hand: the others carry something in it

class Bones:
    def __init__(self): self.m = {}
    def __call__(self, bone, shape, cell, col, *a, **k):
        m = self.m.setdefault(bone, Mesh()); n = len(m.uv); getattr(m, shape)(*a, "peds#" + col, **k)
        i = CELLS.index(cell); x, y = i % 8, i // 8; f = lambda v: min(.985, max(.015, v))
        for j in range(n, len(m.uv)): m.uv[j] = [((x + f(u)) / 8, 1 - (y + 1 - f(v)) / 12) for u, v in m.uv[j]]
        return self

HIGH, LOW = (0, .5, 1, 1), (0, 0, 1, .5)                     # sleeves and trouser legs: above the joint, and below it

def person(num, H, skin, face, hair, haircol, top, bottom, shoes="2a2420", w=.20, chest=.115, waist=.15, belly=.11, gut=0, hips=.155, seat=.115, limb=1.0, topcol=TOP, botcol=BOT, sleeve="long", leg="long", extra=None, head=1.0,
           look="a", arms=None, legs=None, shoe="low", tuck=False, tail=None, bulk=1.0, gloves=None, shins=None, over=False):
    """arms, legs: cells for sleeves and trouser legs, else the same as top and bottom. shoe: low, boot or sandal. tuck: the shirt goes into the trousers. tail: the skirt of a long coat. bulk: how much a coat adds. shins: [cell, colour] for bare legs. over: the top hangs over the skirt, else it goes into it."""
    p = Bones(); h = lambda f: f * H; k = .97 * head * (.94 + .06 * H / 1.75); W = w; B = bulk
    # torso, neck, head
    rows = [(h(.475), hips * .96 * B, seat * B), (h(.53), hips * B, seat * B, 0, -.008), (h(.60), waist * B, belly * B, 0, gut), (h(.69), (waist + w) * .5 * B, (belly + chest) * .5 * B, 0, gut * .5), (h(.765), w * .98 * B, chest * B), (h(.800), w * .92, chest * .92 * B), (h(.825), w * .70, chest * .70), (h(.846), w * .38, .064)]
    dress = leg in ("skirt", "gown", "mini")
    if (dress or tail) and not over: rows = [(z_, a * .68, b * .68, *o) for z_, a, b, *o in rows[:2]] + rows[2:]
    lap = lambda rows: rows[:-1] + [(h(.555), hips * .90, seat * .88, 0, 0)] if over else rows
    if tuck: p("Body", "loft", "trousers", botcol, [(h(.475), hips * .96, seat), (h(.53), hips, seat, 0, -.008), (h(.578), waist * 1.03, belly * 1.03, 0, gut * .8)], n=8, power=.85, uv=(0, .8, 1, 1)); p("Body", "loft", "plain", "2a2020", [(h(.572), waist * 1.05, belly * 1.05, 0, gut * .8), (h(.588), waist * 1.05, belly * 1.05, 0, gut * .9)], n=8, power=.85, caps=(False, False)); p("Body", "box", "plain", "d8c070", (0, belly * 1.05 + gut * .85, h(.580)), (.035, .012, .026)); rows = [(h(.575), waist, belly, 0, gut * .8)] + rows[2:]
    p("Body", "loft", top, topcol, rows, n=8, power=.85, uv=(0, .27 if tuck else 0, 1, 1), caps=(False, True))
    p("Body", "loft", "plain", skin, [(h(.822), .066, .066), (h(.88), .056, .060, 0, .008)], n=6, caps=(False, False)); z = h(1) - .262 * k; f = lambda *r: [(z + a * k, b * k, c * k, 0, d * k) for a, b, c, d in r]
    p("Body", "loft", face, skin, f((-.01, .042, .048, .018), (.03, .064, .080, .020), (.10, .080, .098, .010), (.19, .084, .106, 0), (.245, .066, .084, 0), (.262, .030, .040, 0)), n=10, power=.9, caps=(False, True)); p("Body", "box", "plain", skin, (0, (.118) * k, z + .098 * k), (.024, .034, .042), taper=(.6, .45))
    for s in (-1, 1): p("Body", "box", "plain", skin, (s * .086 * k, -.004, z + .105 * k), (.014, .03, .046))
    cap = lambda grow, cell, col, lo=.12, rows=None: p("Body", "loft", cell, col, rows or f((lo, .088 + grow, .106 + grow, -.016), (.19, .092 + grow, .110 + grow, -.013), (.25, .074 + grow, .094 + grow, -.006), (.278 + grow, .034, .044, -.004)), n=8, power=.9)
    back = lambda lo, grow=.012, cell="hair", wide=.088: p("Body", "loft", cell, haircol, f((lo, wide * .8, .050, -.075), (.06, wide, .060 + grow, -.060), (.20, wide, .070 + grow, -.040)), n=6)
    if hair == "short": cap(.004, "hair", haircol, .135)
    elif hair == "ring": p("Body", "loft", "hair", haircol, f((.07, .088, .050, -.060), (.15, .094, .066, -.050)), n=8)
    elif hair == "curls": cap(.020, "curls", haircol, .105); back(.04, .02, "curls", .100)
    elif hair == "afro": cap(0, "curls", haircol, rows=f((.09, .120, .110, -.045), (.16, .160, .160, -.025), (.25, .160, .160, -.012), (.33, .110, .115, -.010), (.36, .045, .050, -.010)))
    elif hair == "bun": cap(.006, "hair", haircol, .125); back(.08); p("Body", "loft", "hair", haircol, f((.20, .030, .030, -.125), (.235, .052, .050, -.130), (.275, .030, .030, -.125)), n=6)
    elif hair == "long": cap(.010, "hair", haircol, .125); back(-.12, .015, "hair", .096)
    elif hair == "bob": cap(.012, "hair", haircol, .155); back(.00, .02, "hair", .100)
    elif hair == "pony": cap(.004, "hair", haircol, .130); p("Body", "tube", "hair", haircol, (0, -.105 * k, z + .20 * k), (0, -.175 * k, z - .02 * k), .034, r1=.014, n=5)
    elif hair == "mohawk":
        for i in range(5): a = radians(35 + i * 32); p("Body", "box", "hair", haircol, (0, cos(a) * .13 * k, z + (.16 + sin(a) * .13) * k), (.022, .070, .085), rot=Matrix.Rotation(a - pi / 2, 3, "X"))
    elif hair == "dreads":
        cap(.012, "curls", haircol, .125)
        for i in range(7): a = radians(180 + 30 * i); p("Body", "tube", "curls", haircol, (cos(a) * .088 * k, sin(a) * .085 * k, z + .16 * k), (cos(a) * .115 * k, sin(a) * .115 * k - .01, z - .12 * k), .018, n=4)
    # legs
    hx = hips * .52; r = .072 * limb; bare = leg in ("short", "skirt", "mini"); ra = .046 * limb; shin = shins or ["plain", skin]; tight = leg == "tight"
    for S, s in (("L", -1), ("R", 1)):
        x = s * hx * .95
        if leg in ("skirt", "mini"): p("Thigh" + S, "loft", shin[0], shin[1], [(h(.44), r * 1.02, r * 1.05, s * hx, 0), (h(.262), r * .80, r * .86, x, 0)][::-1], n=6, uv=HIGH)
        elif leg != "gown": g = 1.12 if leg == "short" else 1.0; p("Thigh" + S, "loft", legs or bottom, botcol, [(h(.262 if not leg == "short" else .275), r * (.82 if leg != "short" else 1.04), r * (.90 if leg != "short" else 1.10), x, 0), (h(.40), r * 1.08 * g, r * 1.14, s * hx, 0), (h(.515), r * 1.12 * g, r * 1.20, s * hx, 0)], n=6, uv=HIGH, caps=(False, False))
        if bare: p("Shin" + S, "loft", *shin, [(h(.040), r * .50, r * .54, x, -.004), (h(.195), r * .80, r * .90, x, -.014), (h(.290), r * .78, r * .86, x, 0)], n=6, uv=LOW, caps=(False, False))
        else: n_ = r * (.62 if tight or leg == "gown" else .86); p("Shin" + S, "loft", legs or (bottom if leg != "gown" else "plain"), botcol if leg != "gown" else (shins or [0, "2a2430"])[1], [(h(.030), n_, n_ * 1.10, x, 0), (h(.19), r * .80, r * .92, x, -.010), (h(.288), r * .82, r * .90, x, 0)], n=6, uv=LOW, caps=(False, False))
        u, d = (.92 + .08 * limb), .012
        p("Shin" + S, "loft", "plain", {"low": "4a4038", "boot": "2e2a30", "sandal": "6a4a34"}[shoe], [(0, .041 * u, .124, x, .046), (.020, .042 * u, .126, x, .046)], n=8, power=.75, caps=(False, shoe == "sandal"))
        if shoe == "boot": p("Shin" + S, "loft", "boot", shoes, [(.018, .040 * u, .120, x, .044), (.050, .040 * u, .106, x, .034), (.086, .038 * u, .058, x, -.002), (h(.165), r * .92, r * 1.04, x, -.010)], n=8, power=.8, caps=(False, False))
        elif shoe == "sandal": p("Shin" + S, "loft", "sandal", "ffffff", [(.018, .036 * u, .112, x, .042), (.044, .037 * u, .092, x, .030), (h(.095), r * .56, r * .60, x, -.004)], n=8, power=.8, caps=(False, False))
        else: p("Shin" + S, "loft", "brogue", shoes, [(.018, .040 * u, .121, x, .044), (.046, .040 * u, .104, x, .032), (h(.030) + .026, .032 * u, .046, x, -.008)], n=8, power=.8, caps=(False, True))
        a, e, q = s * (W - .024) * (1 + (B - 1) * .6), s * (W + .028) * (1 + (B - 1) * .6), s * (W + .038) * (1 + (B - 1) * .6); g = 1 + (B - 1) * 1.6; cloth, col = (arms or top, topcol) if sleeve != "none" else ("plain", skin)
        cap = [(h(.785), ra * 1.20 * g, ra * 1.26 * g, a, 0), (h(.812), ra * 1.02 * g, ra * 1.12 * g, a - s * .010, 0), (h(.829), ra * .60, ra * .72, a - s * .024, 0)]      # the shoulder runs into the torso
        if sleeve == "short": p("Arm" + S, "loft", "plain", skin, [(h(.622), ra * .84, ra * .90, e, 0), (h(.71), ra * .92, ra, (a + e) / 2, 0)], n=6, caps=(True, False)); p("Arm" + S, "loft", cloth, col, [(h(.672), ra * 1.24, ra * 1.32, e * .7 + a * .3, 0)] + cap, n=6)
        else: p("Arm" + S, "loft", cloth, col, [(h(.622), ra * .94 * g, ra * g, e, 0), (h(.71), ra * 1.06 * g, ra * 1.14 * g, (a + e) / 2, 0)] + cap, n=6, uv=HIGH if arms else (0, 0, 1, 1), caps=(False, False))
        p("Fore" + S, "loft", cloth if sleeve == "long" else "plain", col if sleeve == "long" else skin, [(h(.487), ra * (.78 * g if sleeve == "long" else .58), ra * (.84 * g if sleeve == "long" else .66), q, .006), (h(.575), ra * .88 * g, ra * .94 * g, (q + e) / 2, .002), (h(.642), ra * .90 * g, ra * .96 * g, e, 0)], n=6, uv=LOW if arms else (0, 0, 1, 1), caps=(False, False))
        glove = gloves or skin
        p("Fore" + S, "loft", "plain", glove, [(h(.462) - .052, .010, .020, q - s * .010, .022), (h(.462) - .008, .018, .038, q - s * .002, .013), (h(.490), .020, .026, q, .006)], n=6, caps=(True, False)); p("Fore" + S, "box", "plain", glove, (q - s * .014, .046, h(.462) - .004), (.016, .020, .044), taper=(1, .7))
    if leg == "skirt": p("Skirt", "loft", bottom, botcol, lap([(h(.27), hips * 1.18, seat * 1.35), (h(.42), hips * 1.10, seat * 1.18), (h(.60), waist * 1.03, belly * 1.05, 0, gut)]), n=8, power=.9)
    if leg == "mini": p("Skirt", "loft", bottom, botcol, [(h(.345), hips * 1.30, seat * 1.50), (h(.45), hips * 1.14, seat * 1.22), (h(.60), waist * 1.03, belly * 1.05, 0, gut)], n=8, power=.9)
    if leg == "gown": p("Skirt", "loft", bottom, botcol, [(h(.055), hips * 1.35, seat * 1.75), (h(.30), hips * 1.18, seat * 1.40), (h(.60), waist * 1.03, belly * 1.05, 0, gut)], n=8, power=.9)
    if tail: p("Skirt", "loft", tail, topcol, [(h(.235), hips * 1.30 * B, seat * 1.50 * B), (h(.42), hips * 1.12 * B, seat * 1.20 * B), (h(.605 if leg == "gown" else .56), max(waist, hips * (.80 if leg == "gown" else .94)) * 1.02 * B, max(belly, seat * .92) * 1.03 * B, 0, gut)], n=8, power=.9, caps=(False, False))
    hand = lambda s: (s * (W + .038) * (1 + (B - 1) * .6), .02, h(.462))
    if extra: extra(p, h, z, k, hand, f)
    s = 1 if num in RIGHT else -1; x, y, z = hand(s); b = "Phone" + ("R" if s > 0 else "L")                # the screen is in front of a hanging hand, so it looks you in the face once the arm is up
    p(b, "box", "plain", ("f4f4f8", "ff3a9a", "2a2a34", "38e8ff")[num % 4], (x, y + .035, z - .055), (.095, .020, .185)); p(b, "box", "glow", "ffffff", (x, y + .047, z - .055), (.083, .006, .165))
    for bone, m in p.m.items(): m.build("Ped%02d%sx%d_%s" % (num, look, round(H * 100), bone))

def pedestrians():
    reset()
    def brim(p, z, k, rx, ry, lift, cell, col, drop=0): p("Body", "loft", cell, col, [(z + (lift - drop) * k, rx, ry), (z + (lift + .012) * k, rx * .34, ry * .42)], n=10, caps=(True, False))
    def beard(p, z, k, col, low=-.05, cell="curls", deep=.02): p("Body", "loft", cell, col, [(z + low * k, .030, .030, 0, .058 * k), (z + .02 * k, .062 * k, .050, 0, .050 * k), (z + .068 * k, .070 * k, .052 + deep * .5, 0, .040 * k)], n=8)
    def purse(p, h, col, s=1, big=1.0, cell="bag"): p("Body", "box", cell, col, (s * .245, -.01, h(.50)), (.07 * big, .22 * big, .17 * big)); p("Body", "path", "plain", col, [(s * .235, 0, h(.55)), (s * .10, .10, h(.72)), (-s * .02, .03, h(.838))], .011, n=3)
    def held(p, at, dy, dz, size, cell, col, side="R"): p("Fore" + side, "box", cell, col, (at[0], at[1] + dy, at[2] + dz), size)
    def cup(p, at): p("ForeR", "tube", "plain", "f0ece0", (at[0], at[1] + .05, at[2] - .07), (at[0], at[1] + .05, at[2] + .05), .032, r1=.040, n=6, caps=True)
    f_ = lambda z, k, *r: [(z + a * k, b * k, c * k, 0, d * k) for a, b, c, d in r]
    def scarf(p, h, col): p("Body", "loft", "knit", col, [(h(.822), .098, .100, 0, .010), (h(.840), .104, .108, 0, .012), (h(.862), .088, .094, 0, .014)], n=8, caps=(False, True)); p("Body", "box", "knit", col, (.040, .118, h(.765)), (.060, .026, .200), rot=Matrix.Rotation(-.10, 3, "X"))

    # ---- office guy: suit and briefcase; tie and badge; overcoat, scarf and a hat somebody knitted
    who = dict(face="f_clerk", skin="e0ac8c", hair="short", haircol="4a3428", num=0, H=1.80, w=.195, waist=.158, belly=.120, gut=.010)
    case = lambda p, at: (held(p, at(1), 0, -.17, (.07, .36, .25), "bag", "6a4430"), held(p, at(1), 0, -.035, (.02, .10, .02), "plain", "2a2020"), held(p, at(1), .10, -.09, (.074, .03, .03), "plain", "d8c070"))
    person(**who, top="suit", bottom="trousers", arms="sleeve", topcol="5a6684", botcol="5a6684", shoes="3a2a26", extra=lambda p, h, z, k, at, f: case(p, at))
    def mug(p, h, z, k, at, f): cup(p, at(1)); [p("Body", "box", "hair", "241a16", (s * .024 * k, .1115 * k, z + .064 * k), (.040, .014, .012), rot=Matrix.Rotation(s * .25, 3, "Y")) for s in (-1, 1)]
    person(**{**who, "face": "f_temp", "skin": "8a5a3c", "haircol": "17110f"}, look="b", top="shirt_tie", bottom="trousers", arms="shortsleeve", topcol="d8e4f0", botcol="8a7a68", sleeve="short", tuck=True, shoes="5a3a2a", extra=mug)
    def cosy(p, h, z, k, at, f):
        case(p, at); p("Body", "loft", "knit", "b8443a", f((.135, .094, .112, -.002), (.20, .097, .116, -.002), (.26, .080, .096, -.002), (.292, .040, .050, -.002)), n=8, power=.9, caps=(False, True)); p("Body", "loft", "plain", "f0ece0", f((.30, .030, .030, 0), (.325, .040, .040, 0), (.350, .026, .026, 0)), n=6)
        scarf(p, h, "8a2e34")
    person(**{**who, "hair": "none"}, look="c", top="overcoat", bottom="trousers", arms="coatsleeve", tail="coattail", topcol="8e8072", botcol="4a4e60", bulk=1.08, gloves="2e2a34", shoe="boot", shoes="4a3830", extra=cosy)
    # ---- executive: blazer and skirt; silk blouse and shades; a wrap coat the price of a car
    who = dict(num=1, H=1.70, skin="8a5a40", haircol="1c1614", w=.172, chest=.112, waist=.122, belly=.097, hips=.160, limb=.88)
    pearls = lambda p, z, k, c="f0e8d8": [p("Body", "tube", "plain", c, (s * .096 * k, .004, z + .057 * k), (s * .096 * k, .004, z + .083 * k), .008, n=3) for s in (-1, 1)]
    person(**who, face="f_boss", hair="bun", top="blazer", bottom="pencil", arms="sleeve", shoes="a82838", leg="skirt", over=True, shins=["tights", "5a4438"], topcol="a83a4a", botcol="4a4456", extra=lambda p, h, z, k, at, f: (pearls(p, z, k), purse(p, h, "d8b48a", -1)))
    person(**{**who, "skin": "e8b89a", "haircol": "8a5a34"}, look="b", face="f_boss_shades", hair="bob", top="blouse", bottom="pencil", sleeve="none", shoes="d8b48a", leg="skirt", topcol="f0e4d4", botcol=BOT, extra=lambda p, h, z, k, at, f: (pearls(p, z, k, "e8c050"), purse(p, h, "8a2e34", -1)))
    person(**who, look="c", face="f_boss", hair="bun", top="wrapcoat", bottom="tights", arms="coatsleeve", tail="coattail", leg="tight", shoe="boot", shoes="5a3a30", topcol="c89a68", botcol="3a3444", bulk=1.07, gloves="6a2430", extra=lambda p, h, z, k, at, f: (pearls(p, z, k), purse(p, h, "8a2030", -1), scarf(p, h, "e8dcc8")))
    # ---- taco dad: the aloha shirt; the hot sauce shirt and a cap; a big coat, and still the shorts
    who = dict(num=2, H=1.78, w=.236, chest=.150, waist=.232, belly=.200, gut=.055, hips=.212, seat=.155, limb=1.28, leg="short")
    taco = lambda p, at: (held(p, at(1), .055, .012, (.045, .11, .075), "plain", "f0c050"), held(p, at(1), .055, .046, (.030, .095, .030), "curls", "7ab04a"), held(p, at(1), .02, .044, (.028, .02, .024), "plain", "d8382a"))
    def cap(p, z, k, c, c2): p("Body", "loft", "plain", c, f_(z, k, (.150, .096, .118, -.002), (.215, .094, .114, -.004), (.262, .070, .086, -.004), (.280, .030, .036, -.004)), n=8, power=.9); p("Body", "box", "plain", c2, (0, .150 * k, z + .166 * k), (.150 * k, .110 * k, .014), rot=Matrix.Rotation(-.12, 3, "X"), taper=(.92, .96))
    person(**who, skin="f0b898", face="f_dad", hair="short", haircol="8a5a34", top="aloha", arms="aloha_arm", bottom="cargoshorts", topcol="4a8a9a", botcol="b8a484", sleeve="short", shoe="sandal", extra=lambda p, h, z, k, at, f: (beard(p, z, k, "8a5a34"), taco(p, at)))
    person(**who, look="b", skin="a86c48", face="f_dad_b", hair="ring", haircol="17110f", top="saucetee", arms="shortsleeve", bottom="cargoshorts", sleeve="short", shoe="sandal", extra=lambda p, h, z, k, at, f: (cap(p, z, k, "c8382a", "e8b83a"), taco(p, at)))
    def brr(p, h, z, k, at, f): beard(p, z, k, "8a5a34"); taco(p, at); p("Body", "loft", "knit", TOP, f((.135, .096, .114, -.002), (.20, .100, .118, -.002), (.265, .082, .098, -.002), (.295, .040, .050, -.002)), n=8, power=.9, caps=(False, True)); p("Body", "loft", "duvet", TOP, [(h(.826), .112, .108, 0, .004), (h(.862), .104, .112, 0, .010)], n=8, caps=(False, False))
    person(**who, look="c", skin="f0b898", face="f_dad", hair="none", haircol="8a5a34", top="duvet", arms="duvetsleeve", bottom="cargoshorts", botcol="b8a484", shoe="boot", shoes="a87848", bulk=1.12, gloves="3a3a44", extra=brr)
    # ---- goth: lace and a corset; moth-eaten band shirt, ripped fishnets; frock coat with a fur collar
    who = dict(num=10, H=1.72, haircol="2a2430", w=.165, chest=.107, waist=.112, belly=.087, hips=.150, limb=.82)
    def hat(p, z, k, f): brim(p, z, k, .25, .26, .195, "plain", "2e2838"); p("Body", "loft", "plain", "2e2838", f((.19, .096, .118, 0), (.31, .080, .098, 0), (.32, .050, .060, 0)), n=8); p("Body", "loft", "plain", "7a2440", f((.200, .099, .121, 0), (.232, .094, .115, 0)), n=8, caps=(False, False)); p("Body", "box", "plain", "d0d4e0", (0, .118 * k, z + .216 * k), (.036, .010, .030))
    person(**who, skin="f4e4e0", face="f_goth", hair="long", top="corset", bottom="tiers", arms="lacesleeve", leg="gown", shoes="3a3444", shoe="boot", topcol="5a4a68", botcol="4e4260", extra=lambda p, h, z, k, at, f: (hat(p, z, k, f), purse(p, h, "7a2440", 1, .8)))
    def pit(p, h, z, k, at, f): purse(p, h, "4a4456", 1, .8); p("Body", "loft", "plain", "4a4456", [(h(.852), .064, .068, 0, .006), (h(.868), .063, .067, 0, .008)], n=6, caps=(False, False)); [p("Body", "box", "plain", "d0d4e0", (x, y, h(.860)), (.012, .012, .014)) for x, y in ((0, .078), (-.04, .060), (.04, .060))]
    person(**{**who, "haircol": "8a2a5a"}, look="b", skin="c89478", face="f_goth_b", hair="bob", top="bandtee", bottom="tiers", arms="shortsleeve", sleeve="short", leg="mini", shins=["fishnet", "c89478"], shoe="boot", shoes="4a4456", topcol="4e4858", botcol="6a3448", extra=pit)
    person(**who, look="c", skin="f4e4e0", face="f_goth", hair="long", top="frock", bottom="tiers", arms="coatsleeve", tail="coattail", leg="gown", shoe="boot", shoes="3a3444", topcol="7c5272", botcol="463c56", bulk=1.06, gloves="3a3444", extra=lambda p, h, z, k, at, f: (hat(p, z, k, f), purse(p, h, "7a2440", 1, .8)))
    # ---- the others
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
