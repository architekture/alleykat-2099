"""Pedestrians: eighteen kinds of adult on one sheet of pictures (tools/crowd_tex.py). Each has three looks: a for any day, b for the heat, c for the cold.
Heights are fractions of the person's own height, so scripts/crowd.gd can find the joints: hip .50, knee .27, shoulder .80, elbow .63, neck .845.
Everybody has a phone, folded away until they look at it. Parts are named Ped<number><look>x<height in cm>_<bone>, modelled standing at the origin.
Colours #fefefe and #fdfdfd mean "top" and "bottom": those get a different colour on every copy."""
from math import sin, cos, pi, radians
from mathutils import Matrix, Vector
from meshlib import Mesh, reset, export
from crowd_tex import CELLS, ROWS

TOP, BOT = "fefefe", "fdfdfd"
RIGHT = (1, 5, 12, 13)                                       # who holds their phone in the right hand: the others carry something in it

class Bones:
    def __init__(self): self.m = {}
    def __call__(self, bone, shape, cell, col, *a, **k):
        m = self.m.setdefault(bone, Mesh()); n = len(m.uv); getattr(m, shape)(*a, "peds#" + col, **k)
        i = CELLS.index(cell); x, y = i % 8, i // 8; f = lambda v: min(.985, max(.015, v))
        for j in range(n, len(m.uv)): m.uv[j] = [((x + f(u)) / 8, 1 - (y + 1 - f(v)) / ROWS) for u, v in m.uv[j]]
        return self

HIGH, LOW = (0, .5, 1, 1), (0, 0, 1, .5)                     # sleeves and trouser legs: above the joint, and below it

def person(num, H, skin, face, hair, haircol, top, bottom, shoes="2a2420", w=.20, chest=.115, waist=.15, belly=.11, gut=0, hips=.155, seat=.115, limb=1.0, topcol=TOP, botcol=BOT, sleeve="long", leg="long", extra=None, head=1.0,
           look="a", arms=None, legs=None, shoe="low", tuck=False, tail=None, bulk=1.0, gloves=None, shins=None, over=False):
    """arms, legs: cells for sleeves and trouser legs, else the same as top and bottom. shoe: low, sneaker, boot or sandal. tuck: the shirt goes into the trousers. tail: the skirt of a long coat. bulk: how much a coat adds. shins: [cell, colour] for bare legs. over: the top hangs over the skirt, else it goes into it."""
    p = Bones(); h = lambda f: f * H; k = .97 * head * (.94 + .06 * H / 1.75); W = w; B = bulk
    # torso, neck, head
    rows = [(h(.468), hips * 1.05 * B, seat * 1.10 * B), (h(.53), hips * 1.04 * B, seat * 1.05 * B, 0, -.008), (h(.60), waist * B, belly * B, 0, gut), (h(.69), (waist + w) * .5 * B, (belly + chest) * .5 * B, 0, gut * .5), (h(.765), w * .98 * B, chest * B), (h(.800), w * .92, chest * .92 * B), (h(.825), w * .70, chest * .70), (h(.846), w * .38, .064)]
    dress = leg in ("skirt", "gown", "mini")
    if (dress or tail) and not over: rows = [(z_, a * .68, b * .68, *o) for z_, a, b, *o in rows[:2]] + rows[2:]
    lap = lambda rows: rows[:-1] + [(h(.555), hips * .90, seat * .88, 0, 0)] if over else rows
    if tuck: p("Body", "loft", legs or bottom, botcol, [(h(.475), hips * .96, seat), (h(.53), hips, seat, 0, -.008), (h(.578), waist * 1.03, belly * 1.03, 0, gut * .8)], n=8, power=.85, uv=(0, .8, 1, 1)); p("Body", "loft", "plain", "2a2020", [(h(.572), waist * 1.05, belly * 1.05, 0, gut * .8), (h(.588), waist * 1.05, belly * 1.05, 0, gut * .9)], n=8, power=.85, caps=(False, False)); p("Body", "box", "plain", "d8c070", (0, belly * 1.05 + gut * .85, h(.580)), (.035, .012, .026)); rows = [(h(.575), waist, belly, 0, gut * .8)] + rows[2:]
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
    elif hair == "under": back(.00, .02, "hair", .092)                # what comes out from under a hat
    elif hair in ("pony", "tail"):
        if hair == "pony": cap(.004, "hair", haircol, .130)
        p("Body", "tube", "hair", haircol, (0, -.105 * k, z + .20 * k), (0, -.175 * k, z - .02 * k), .034, r1=.014, n=5)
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
        p("Shin" + S, "loft", "plain", {"low": "4a4038", "sneaker": "f0ece4", "boot": "2e2a30", "sandal": "6a4a34"}[shoe], [(0, .041 * u, .124, x, .046), (.020, .042 * u, .126, x, .046)], n=8, power=.75, caps=(False, shoe == "sandal"))
        if shoe == "boot" and leg == "long": p("Shin" + S, "loft", "boot", shoes, [(.018, .043 * u, .124, x, .046), (.050, .043 * u, .110, x, .036), (h(.030) + .040, .038 * u, .058, x, -.004)], n=8, power=.8, caps=(False, False))      # under the trousers
        elif shoe == "boot": p("Shin" + S, "loft", "boot", shoes, [(.018, .040 * u, .120, x, .044), (.050, .040 * u, .106, x, .034), (.086, .038 * u, .058, x, -.002), (h(.165), r * .92, r * 1.04, x, -.010)], n=8, power=.8, caps=(False, False))
        elif shoe == "sandal": p("Shin" + S, "loft", "sandal", "ffffff", [(.018, .036 * u, .112, x, .042), (.044, .037 * u, .092, x, .030), (h(.095), r * .56, r * .60, x, -.004)], n=8, power=.8, caps=(False, False))
        else: p("Shin" + S, "loft", "sneaker" if shoe == "sneaker" else "brogue", shoes, [(.018, .040 * u, .121, x, .044), (.046, .040 * u, .104, x, .032), (h(.030) + .026, .032 * u, .046, x, -.008)], n=8, power=.8, caps=(False, True))
        a, e, q = s * (W - .024) * (1 + (B - 1) * .6), s * (W + .028) * (1 + (B - 1) * .6), s * (W + .038) * (1 + (B - 1) * .6); g = 1 + (B - 1) * 1.6; cloth, col = (arms or top, topcol) if sleeve != "none" else ("plain", skin)
        cap = [(h(.785), ra * 1.20 * g, ra * 1.26 * g, a, 0), (h(.812), ra * 1.02 * g, ra * 1.12 * g, a - s * .010, 0), (h(.829), ra * .60, ra * .72, a - s * .024, 0)]      # the shoulder runs into the torso
        if sleeve == "short": p("Arm" + S, "loft", "plain", skin, [(h(.622), ra * .84, ra * .90, e, 0), (h(.71), ra * .92, ra, (a + e) / 2, 0)], n=6, caps=(True, False)); p("Arm" + S, "loft", cloth, col, [(h(.672), ra * 1.24, ra * 1.32, e * .7 + a * .3, 0)] + cap, n=6)
        else: p("Arm" + S, "loft", cloth, col, [(h(.622), ra * .94 * g, ra * g, e, 0), (h(.71), ra * 1.06 * g, ra * 1.14 * g, (a + e) / 2, 0)] + cap, n=6, uv=HIGH if arms else (0, 0, 1, 1), caps=(False, False))
        p("Fore" + S, "loft", cloth if sleeve == "long" else "plain", col if sleeve == "long" else skin, [(h(.487), ra * (.78 * g if sleeve == "long" else .58), ra * (.84 * g if sleeve == "long" else .66), q, .006), (h(.575), ra * .88 * g, ra * .94 * g, (q + e) / 2, .002), (h(.642), ra * .90 * g, ra * .96 * g, e, 0)], n=6, uv=LOW if arms else (0, 0, 1, 1), caps=(False, False))
        glove = gloves or skin
        p("Fore" + S, "loft", "plain", glove, [(h(.462) - .052, .010, .020, q - s * .010, .022), (h(.462) - .008, .018, .038, q - s * .002, .013), (h(.490), .020, .026, q, .006)], n=6, caps=(True, False)); p("Fore" + S, "box", "plain", glove, (q - s * .014, .046, h(.462) - .004), (.016, .020, .044), taper=(1, .7))
    if leg == "skirt": p("Skirt", "loft", bottom, botcol, lap([(h(.27), hips * 1.18, seat * 1.35), (h(.42), hips * 1.10, seat * 1.18), (h(.60), waist * 1.03, belly * 1.05, 0, gut)]), n=8, power=.9)
    if leg == "mini": p("Skirt", "loft", bottom, botcol, [(h(.345), hips * 1.30, seat * 1.50), (h(.45), hips * 1.14, seat * 1.22), (h(.60), waist * 1.03, belly * 1.05, 0, gut)], n=8, power=.9)
    if leg == "gown": p("Skirt", "loft", bottom, botcol, [(h(.055), hips * 1.35, seat * 1.75), (h(.42), hips * 1.06, seat * 1.12) if tail else (h(.30), hips * 1.18, seat * 1.40), (h(.60), waist * 1.03, belly * 1.05, 0, gut)], n=8, power=.9)
    if tail: p("Skirt", "loft", tail, topcol, [(h(.235), hips * 1.30 * B, seat * 1.50 * B), (h(.42), hips * 1.12 * B, seat * 1.20 * B), (h(.605 if dress else .56), max(waist, hips * (.80 if dress else .94)) * 1.02 * B, max(belly, seat * .92) * 1.03 * B, 0, gut)], n=8, power=.9, caps=(False, False))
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
    def flatcap(p, z, k, f, col): brim(p, z, k, .105, .150, .185, "tweed", col); p("Body", "loft", "tweed", col, f((.17, .100, .124, .004), (.235, .100, .124, .004), (.258, .055, .070, 0)), n=8, caps=(False, True))
    def beanie(p, k, f, col): p("Body", "loft", "knit", col, f((.135, .096, .114, -.002), (.20, .099, .118, -.002), (.265, .080, .096, -.002), (.292, .038, .048, -.002)), n=8, power=.9, caps=(False, True))
    def straw(p, z, k, f, col, band, wide=.19): brim(p, z, k, wide, wide + .02, .175, "wood", col, .015); p("Body", "loft", "wood", col, f((.18, .096, .118, 0), (.262, .080, .098, 0), (.276, .050, .060, 0)), n=8, caps=(False, True)); p("Body", "loft", "plain", band, f((.184, .099, .121, 0), (.208, .094, .115, 0)), n=8, caps=(False, False))
    def phones(p, z, k, col): [p("Body", "tube", "plain", col, (s * .082 * k, -.004, z + .11 * k), (s * .118 * k, -.004, z + .11 * k), .036, n=6, caps=True) for s in (-1, 1)]; p("Body", "path", "plain", "3a3a44", [(-.098 * k, 0, z + .13 * k), (-.075 * k, 0, z + .27 * k), (.075 * k, 0, z + .27 * k), (.098 * k, 0, z + .13 * k)], .011, n=4, caps=False)
    collar = lambda p, h, cell, col, wide=.112: p("Body", "loft", cell, col, [(h(.826), wide, wide - .004, 0, .004), (h(.862), wide - .008, wide, 0, .010)], n=8, caps=(False, False))

    # ---- nana: the good cardigan; flowers and a straw hat; quilted, with a headscarf
    who = dict(num=3, H=1.54, w=.175, chest=.125, waist=.165, belly=.140, gut=.015, hips=.185, seat=.135, limb=.95, leg="skirt", bottom="pleat", shoes="7a6a5a")
    def cane(p, h, at): p("ForeR", "path", "wood", "a87048", [(at(1)[0], .10, .02), (at(1)[0], .06, h(.47)), (at(1)[0], -.03, h(.485))], .013, n=4)
    person(**who, skin="f0c8b0", face="f_nana", hair="curls", haircol="e8e4e8", top="cardi", arms="sleeve", shins=["tights", "c8a088"], over=True, extra=lambda p, h, z, k, at, f: (cane(p, h, at), purse(p, h, "6a4a7a", -1, 1.1)))
    person(**who, look="b", skin="a86c4c", face="f_nana_b", hair="ring", haircol="c8c4c8", top="floral", sleeve="short", extra=lambda p, h, z, k, at, f: (straw(p, z, k, f, "f0dca8", "c83a5a"), cane(p, h, at), purse(p, h, "d8a868", -1, 1.1)))
    def shawl(p, h, z, k, at, f): cane(p, h, at); purse(p, h, "6a4a7a", -1, 1.1); p("Body", "loft", "floral", "c8485a", f((-.045, .062, .066, .030), (.03, .090, .080, -.012), (.12, .096, .104, -.022), (.21, .098, .122, -.006), (.27, .072, .088, -.006), (.285, .028, .036, -.006)), n=8, caps=(False, True))
    person(**who, look="c", skin="f0c8b0", face="f_nana", hair="none", haircol="e8e4e8", top="quilt", arms="duvetsleeve", tail="quilt", shins=["tights", "5a4a54"], shoe="boot", bulk=1.07, gloves="8a3a4a", extra=shawl)
    # ---- pops: braces; string vest and the sports page; tweed
    who = dict(num=4, H=1.68, w=.195, chest=.125, waist=.186, belly=.165, gut=.045, hips=.170, haircol="e4e0dc", hair="ring")
    paper = lambda p, at: held(p, at(1), .02, -.05, (.05, .10, .26), "stripe", "e8e4d8")
    person(**who, skin="e8b8a0", face="f_pops", top="braces", bottom="trousers", arms="sleeve", topcol="e8e2d0", tuck=True, shoes="6a4028", extra=lambda p, h, z, k, at, f: (flatcap(p, z, k, f, "a89a80"), paper(p, at)))
    person(**who, look="b", skin="c08a64", face="f_pops_b", top="stringvest", bottom="cargoshorts", topcol="c08a64", sleeve="none", leg="short", tuck=True, shoe="sandal", extra=lambda p, h, z, k, at, f: (straw(p, z, k, f, "e8d8a8", "3a4a6a", .15), paper(p, at)))
    person(**who, look="c", skin="e8b8a0", face="f_pops", top="tweed", bottom="trousers", arms="sleeve", topcol="a89878", botcol="6a5a4a", bulk=1.05, gloves="5a3a28", shoe="boot", shoes="6a4028", extra=lambda p, h, z, k, at, f: (flatcap(p, z, k, f, "8a7a60"), scarf(p, h, "4a7a52"), paper(p, at)))
    # ---- jogger: vest and leggings; race day; shell, hat and gloves
    who = dict(num=5, H=1.76, hair="pony", w=.170, chest=.110, waist=.117, belly=.090, hips=.150, limb=.88, shoe="sneaker")
    band = lambda p, f, col: p("Body", "loft", "knit", col, f((.165, .092, .114, 0), (.200, .092, .114, 0)), n=8, caps=(False, False))
    timer = lambda p, h, at: p("ForeL", "box", "plain", "17171c", (at(-1)[0], .008, h(.498)), (.052, .062, .030))
    person(**who, skin="7a4c36", haircol="241a16", face="f_run", top="racer", bottom="leggings", topcol=TOP, botcol="3a3a4c", shoes="38e8ff", sleeve="none", leg="tight", extra=lambda p, h, z, k, at, f: (band(p, f, "ff3a9a"), timer(p, h, at)))
    person(**{**who, "hair": "tail"}, look="b", skin="e8b498", haircol="8a4a24", face="f_run", top="bib", bottom="cargoshorts", topcol=TOP, botcol="2a4a7a", shoes="ff7a3a", sleeve="none", leg="short", extra=lambda p, h, z, k, at, f: (cap(p, z, k, "f4f4f8", "38c8d8"), timer(p, h, at)))
    person(**{**who, "hair": "tail"}, look="c", skin="7a4c36", haircol="241a16", face="f_run", top="windbreaker", bottom="leggings", arms="sleeve", topcol=TOP, botcol="3a3a4c", shoes="ff3a9a", leg="tight", bulk=1.05, gloves="2a2a34", extra=lambda p, h, z, k, at, f: beanie(p, k, f, "ff3a9a"))
    # ---- foreman: hi-vis over a tee; less of it; more of it
    who = dict(num=6, H=1.84, w=.235, chest=.140, waist=.185, belly=.140, gut=.015, hips=.170, limb=1.2, hair="none", haircol="2a1c14", shoe="boot")
    def hardhat(p, z, k, f, at, col, box): p("Body", "loft", "plain", col, f((.150, .100, .124, .002), (.215, .104, .128, 0), (.275, .074, .092, 0), (.298, .030, .036, 0)), n=8, caps=(False, True)); brim(p, z, k, .120, .165, .165, "plain", col); p("Body", "box", "plain", col, (0, 0, z + .286 * k), (.030, .150, .030)); held(p, at(1), 0, -.13, (.16, .34, .15), "bag", box); held(p, at(1), 0, -.04, (.03, .16, .03), "plain", "2a2a34")
    person(**who, skin="b87850", face="f_build", top="hivis", bottom="jeans", topcol="5a6474", botcol="6a7a9c", shoes="b87840", sleeve="short", arms="shortsleeve", extra=lambda p, h, z, k, at, f: hardhat(p, z, k, f, at, "ffb01e", "c23a24"))
    person(**who, look="b", skin="e0a484", face="f_dad", top="hivis", bottom="cargoshorts", topcol="e0a484", botcol="a89470", shoes="b87840", sleeve="none", leg="short", extra=lambda p, h, z, k, at, f: hardhat(p, z, k, f, at, "f0f0f0", "2a5a9a"))
    person(**who, look="c", skin="b87850", face="f_build", top="hivisparka", bottom="jeans", arms="hivisarm", topcol="ffffff", botcol="4a5672", shoes="8a5a34", bulk=1.08, gloves="d8b060", extra=lambda p, h, z, k, at, f: (hardhat(p, z, k, f, at, "ffb01e", "c23a24"), collar(p, h, "knit", "3a3a46")))
    # ---- punk: the jacket; what is left of a shirt; the jacket, and a scarf from his mother
    who = dict(num=7, H=1.74, hair="mohawk", w=.185, chest=.105, waist=.130, belly=.095, hips=.135, limb=.84, shoe="boot", shoes="4a4450")
    def metal(p, h): [p("Body", "tube", "plain", "d8dce4", (s * x, 0, h(.812)), (s * x * 1.02, 0, h(.812) + .045), .014, r1=.002, n=4) for s in (-1, 1) for x in (.13, .165)]; p("Body", "path", "plain", "d8dce4", [(.13, .08, h(.54)), (.17, .04, h(.46)), (.13, -.09, h(.52))], .008, n=3, caps=False)
    person(**who, skin="f4d0bc", haircol="3aff6a", face="f_punk", top="biker", bottom="tartanlegs", arms="sleeve", topcol="54505e", botcol="c84444", leg="tight", extra=lambda p, h, z, k, at, f: metal(p, h))
    person(**who, look="b", skin="a8704c", haircol="ff3a9a", face="f_punk", top="ripped", bottom="tartanlegs", topcol="4a4654", botcol="8a62c8", sleeve="none", leg="tight", extra=lambda p, h, z, k, at, f: (metal(p, h), [p("Fore" + S, "tube", "plain", "2a2a34", (at(s)[0], .006, h(.492)), (at(s)[0], .006, h(.525)), .036, n=6) for S, s in (("L", -1), ("R", 1))]))
    person(**who, look="c", skin="f4d0bc", haircol="3aff6a", face="f_punk", top="biker", bottom="tartanlegs", arms="sleeve", topcol="54505e", botcol="c84444", leg="tight", bulk=1.08, gloves="2a2a34", extra=lambda p, h, z, k, at, f: (metal(p, h), scarf(p, h, "e8b83a"), [p("Body", "tube", "knit", "e8b83a", (s * .084 * k, -.004, z + .11 * k), (s * .118 * k, -.004, z + .11 * k), .040, n=6, caps=True) for s in (-1, 1)]))
    # ---- line cook, on a break: whites; tee and bandana; a big coat over the apron
    who = dict(num=8, H=1.66, haircol="1a1614", w=.200, chest=.130, waist=.180, belly=.155, gut=.015, hips=.170, limb=1.05, bottom="checkpants", botcol="b0b0b8", face="f_dad_b", shoes="4a4a54")
    pinny = lambda p, h, out=0.: p("Skirt", "loft", "apron", "f0ece4", [(h(.33), .200, .165, 0, .010 + out), (h(.48), .196, .168, 0, .010 + out), (h(.60), .188, .172, 0, .012 + out)], n=8, power=.85, caps=(False, False))
    def toque(p, h, z, k, at, f): p("Body", "loft", "plain", "f4f4f0", f((.165, .096, .118, 0), (.225, .094, .116, 0), (.25, .128, .142, 0), (.34, .130, .145, .01), (.375, .070, .080, .01)), n=8, caps=(False, True)); pinny(p, h)
    person(**who, skin="c89068", hair="short", top="whites", arms="sleeve", topcol="f4f4f0", extra=toque)
    person(**who, look="b", skin="e4b090", hair="ring", top="shortsleeve", topcol=TOP, sleeve="short", arms="shortsleeve", extra=lambda p, h, z, k, at, f: (p("Body", "loft", "floral", "c23a34", f((.155, .097, .119, -.004), (.215, .096, .118, -.004), (.27, .066, .080, -.006)), n=8, caps=(False, True)), pinny(p, h), cup(p, at(1))))
    person(**who, look="c", skin="c89068", hair="none", top="duvet", arms="duvetsleeve", topcol="4a5674", bulk=1.10, gloves="3a3a44", extra=lambda p, h, z, k, at, f: (beanie(p, k, f, "f0ece0"), pinny(p, h, .012), collar(p, h, "duvet", "4a5674"), cup(p, at(1))))
    # ---- nurse: scrubs; the ones with cats; a fleece on top
    who = dict(num=9, H=1.64, w=.180, chest=.120, waist=.150, belly=.120, hips=.176, seat=.130, bottom="trousers", shoe="sneaker", shoes="f0f0f0")
    steth = lambda p, h: p("Body", "path", "plain", "2a2a34", [(-.075, .03, h(.835)), (-.060, .124, h(.755)), (.02, .134, h(.70)), (.066, .118, h(.76)), (.075, .03, h(.835))], .009, n=3, caps=False)
    person(**who, skin="d8a078", face="f_nurse", hair="bob", haircol="3a2622", top="scrubs", arms="shortsleeve", topcol="4aa0a0", botcol="4aa0a0", sleeve="short", extra=lambda p, h, z, k, at, f: (steth(p, h), cup(p, at(1))))
    person(**who, look="b", skin="6e4530", face="f_nurse", hair="bun", haircol="1c1614", top="scrubsprint", arms="shortsleeve", topcol="6a7ac8", botcol="5a6ab0", sleeve="short", extra=lambda p, h, z, k, at, f: (steth(p, h), cup(p, at(1))))
    person(**who, look="c", skin="d8a078", face="f_nurse", hair="under", haircol="3a2622", top="fleece", arms="sleeve", topcol="7a6a9a", botcol="4aa0a0", bulk=1.08, gloves="4a4456", extra=lambda p, h, z, k, at, f: (beanie(p, k, f, "f0ece0"), scarf(p, h, "d87a9a"), cup(p, at(1))))
    # ---- cowboy: snaps and a bolo tie; a waistcoat; sheepskin
    who = dict(num=11, H=1.88, hair="ring", w=.205, chest=.118, waist=.150, belly=.115, hips=.145, limb=.95, shoe="boot")
    def stetson(p, z, k, f, col, band): brim(p, z, k, .215, .185, .190, "plain", col, -.02); p("Body", "loft", "plain", col, f((.18, .096, .120, 0), (.29, .086, .108, 0), (.335, .040, .090, 0)), n=8, caps=(False, True)); p("Body", "loft", "plain", band, f((.200, .099, .123, 0), (.222, .097, .120, 0)), n=8, caps=(False, False))
    buckle = lambda p, h: p("Body", "box", "plain", "e8c860", (0, .125, h(.545)), (.075, .03, .050))
    person(**who, skin="d89a78", haircol="b8a898", face="f_cowboy", top="western", bottom="jeans", arms="sleeve", botcol="7a8cb0", shoes="8a4a28", extra=lambda p, h, z, k, at, f: (stetson(p, z, k, f, "d0b080", "6a3a20"), buckle(p, h)))
    person(**who, look="b", skin="80543a", haircol="d0ccc8", face="f_pops_b", top="waistcoat", bottom="jeans", arms="sleeve", topcol="ece6d8", botcol="58627c", shoes="5a3020", extra=lambda p, h, z, k, at, f: (stetson(p, z, k, f, "5a4a48", "c8a050"), buckle(p, h)))
    person(**who, look="c", skin="d89a78", haircol="b8a898", face="f_cowboy", top="shearling", bottom="jeans", arms="coatsleeve", topcol="a8703c", botcol="7a8cb0", shoes="8a4a28", bulk=1.07, gloves="6a4028", extra=lambda p, h, z, k, at, f: (stetson(p, z, k, f, "d0b080", "6a3a20"), collar(p, h, "curls", "f4e8d0")))
    # ---- shopper: polka dots; diamonds and gold shades; a proper coat
    who = dict(num=12, H=1.68, w=.205, chest=.155, waist=.195, belly=.165, gut=.012, hips=.238, seat=.175, limb=1.25)
    def spree(p, at, a="f0a8c0", b="f0d8a0"): held(p, at(-1), .02, -.20, (.13, .28, .28), "stripe", a, "L"); held(p, at(-1), -.03, -.17, (.20, .18, .22), "plain", b, "L")
    beads = lambda p, h, c: p("Body", "path", "plain", c, [(-.075, .07, h(.835)), (0, .13, h(.79)), (.075, .07, h(.835))], .013, n=4, caps=False)
    person(**who, skin="6a4230", haircol="241a16", face="f_shop", hair="afro", top="sundress", bottom="dotskirt", botcol=TOP, arms="dotskirt", sleeve="short", leg="skirt", shoes="ffb01e", extra=lambda p, h, z, k, at, f: (spree(p, at), beads(p, h, "ffd21e")))
    person(**who, look="b", skin="dca688", haircol="6a3a24", face="f_shop_shades", hair="long", top="geo", bottom="geo", topcol="dca688", botcol="ffffff", sleeve="none", leg="gown", shins=["plain", "dca688"], shoe="sandal", extra=lambda p, h, z, k, at, f: (spree(p, at, "a8d8e0", "f4f0ea"), beads(p, h, "e8b83a")))
    person(**who, look="c", skin="6a4230", haircol="241a16", face="f_shop", hair="none", top="wrapcoat", bottom="tights", arms="coatsleeve", tail="coattail", topcol=TOP, botcol="3a3444", leg="tight", shoe="boot", shoes="7a4a34", bulk=1.05, gloves="e8b83a", extra=lambda p, h, z, k, at, f: (beanie(p, k, f, "e8b83a"), spree(p, at), scarf(p, h, "e8b83a")))
    # ---- commuter: sleeveless jumper; checked shirt; a puffer
    who = dict(num=13, H=1.77, skin="a86c48", face="f_commuter", hair="none", haircol="c8c4c0", w=.210, chest=.138, waist=.180, belly=.150, gut=.010, hips=.165, limb=1.05, bottom="trousers")
    def turban(p, z, k, f, col, grey="c8c4c0"): p("Body", "loft", "pleat", col, f((.135, .100, .122, -.006), (.20, .122, .140, -.008), (.27, .112, .128, -.006), (.325, .050, .060, 0)), n=8, caps=(False, True)); beard(p, z, k, grey, -.10)
    satchel = lambda p, h, c: purse(p, h, c, -1, 1.25)
    person(**who, top="sweatervest", arms="sleeve", topcol="7a4a5a", shoes="5a3426", botcol="7a7484", extra=lambda p, h, z, k, at, f: (turban(p, z, k, f, "e8641c"), satchel(p, h, "8a5a34")))
    person(**{**who, "face": "f_founder_b", "skin": "8a5638"}, look="b", top="checkshirt", arms="checkshirt", topcol="f4f4f4", botcol="b8a888", sleeve="short", tuck=True, shoe="sneaker", shoes="e8e4dc", extra=lambda p, h, z, k, at, f: (turban(p, z, k, f, "2a7a9a", "2a221e"), satchel(p, h, "4a5a6a")))
    person(**who, look="c", top="duvet", arms="duvetsleeve", botcol="5a5668", shoe="boot", shoes="5a4a44", bulk=1.08, gloves="3a3a44", extra=lambda p, h, z, k, at, f: (turban(p, z, k, f, "c23a4a"), collar(p, h, "duvet", TOP), satchel(p, h, "8a5a34")))
    # ---- teacher: long tunic and a lanyard; a lighter one; marking still to do, coat on
    who = dict(num=14, H=1.65, hair="none", haircol="000000", w=.180, chest=.120, waist=.150, belly=.120, hips=.175, limb=.95, leg="gown")
    def hijab(p, f, col): p("Body", "loft", "plain", col, f((-.10, .135, .115, -.010), (-.02, .100, .100, -.012), (.05, .096, .092, -.035), (.13, .098, .098, -.030), (.20, .098, .120, -.004), (.26, .078, .098, -.004), (.288, .030, .040, 0)), n=10, caps=(False, True))
    marking = lambda p, at: held(p, at(1), .02, -.02, (.035, .20, .27), "stripe", "f0ece0")
    person(**who, skin="d0a080", face="f_teacher", top="tunic", bottom="pleat", arms="sleeve", topcol="5a7a8a", botcol="4a6474", shoes="6a4a44", extra=lambda p, h, z, k, at, f: (hijab(p, f, TOP), purse(p, h, "a87848", -1), marking(p, at)))
    person(**who, look="b", skin="8a5a40", face="f_teacher_b", top="tunicprint", bottom="tunicprint", arms="tunicprint", topcol="c85a6a", botcol="c85a6a", shoe="sandal", extra=lambda p, h, z, k, at, f: (hijab(p, f, TOP), purse(p, h, "e8c890", -1), marking(p, at)))
    person(**who, look="c", skin="d0a080", face="f_teacher", top="overcoat", bottom="pleat", arms="coatsleeve", tail="coattail", topcol="7a8494", botcol="4a4a5e", shoe="boot", shoes="5a4a44", bulk=1.06, gloves="4a3a44", extra=lambda p, h, z, k, at, f: (hijab(p, f, TOP), purse(p, h, "a87848", -1), marking(p, at)))
    # ---- startup guy: the vest; the shirt of a company that is gone; the hood
    who = dict(num=15, H=1.91, w=.185, chest=.102, waist=.135, belly=.100, hips=.135, limb=.84, shoe="sneaker")
    def laptop(p, at): held(p, at(1), .03, -.06, (.026, .27, .19), "plain", "c0c4cc"); held(p, at(1), .03, -.06, (.032, .05, .04), "plain", "38e8ff")
    person(**who, skin="f0c0a4", face="f_founder", hair="short", haircol="c89a5a", top="gilet", bottom="trousers", arms="checkshirt", topcol="dce8f4", botcol="b8a888", shoes="e8e8ec", bulk=1.05, extra=lambda p, h, z, k, at, f: laptop(p, at))
    person(**who, look="b", skin="b8805c", face="f_founder_b", hair="curls", haircol="1c1614", top="startee", bottom="cargoshorts", arms="shortsleeve", topcol="e8e4ec", botcol="6a7484", sleeve="short", leg="short", shoes="a8b8a0", extra=lambda p, h, z, k, at, f: laptop(p, at))
    person(**who, look="c", skin="f0c0a4", face="f_founder", hair="none", haircol="c89a5a", top="hoodie", bottom="jeans", arms="sleeve", topcol="6a6a80", botcol="5a6680", shoes="e8e8ec", bulk=1.10, gloves="3a3a44", extra=lambda p, h, z, k, at, f: (laptop(p, at), p("Body", "loft", "plain", "5c5c70", f((-.05, .100, .092, -.012), (.05, .104, .092, -.040), (.13, .106, .104, -.036), (.21, .106, .124, -.012), (.275, .076, .092, -.010), (.292, .030, .040, -.010)), n=8, caps=(False, True))))
    # ---- tourist: tie-dye, sunburn, camera; the shirt from the gift shop; the poncho from the gift shop
    who = dict(num=16, H=1.62, hair="bob", haircol="d8a850", w=.190, chest=.135, waist=.178, belly=.150, gut=.012, hips=.192, seat=.145, limb=1.08, shoe="sneaker", shoes="f0f0f0")
    def camera(p, h, out=0.): p("Body", "box", "plain", "2a2a34", (0, .165 + out, h(.695)), (.11, .05, .072)); p("Body", "tube", "plain", "4a4a58", (0, .185 + out, h(.695)), (0, .225 + out, h(.695)), .028, n=6, caps=True); [p("Body", "tube", "plain", "2a2a34", (s * .055, .15 + out, h(.70)), (s * .06, .06, h(.835)), .008, n=3) for s in (-1, 1)]
    pouch = lambda p, h, c: p("Body", "box", "bag", c, (0, .185, h(.555)), (.20, .06, .09))
    person(**who, skin="f4b8a0", face="f_tourist", top="tiedye", bottom="cargoshorts", arms="tiedye", topcol="ffffff", botcol="c8b898", sleeve="short", leg="short", extra=lambda p, h, z, k, at, f: (straw(p, z, k, f, "f0e8d0", "38a8c8", .165), pouch(p, h, "38a8c8"), camera(p, h)))
    person(**{**who, "haircol": "3a2620", "hair": "under"}, look="b", skin="cc9470", face="f_shop_shades", top="heartee", bottom="cargoshorts", arms="shortsleeve", topcol="f4f0ec", botcol="6a8ab0", sleeve="short", leg="short", extra=lambda p, h, z, k, at, f: (cap(p, z, k, "38a86a", "f4f0ec"), camera(p, h)))
    person(**{**who, "hair": "under"}, look="c", skin="f4b8a0", face="f_tourist", top="poncho", bottom="jeans", arms="poncho", tail="poncho", topcol="e8d83a", botcol="7a8cb0", bulk=1.16, gloves="c23a4a", extra=lambda p, h, z, k, at, f: (beanie(p, k, f, "c23a4a"), camera(p, h, .02), collar(p, h, "poncho", "e8d83a", .120)))
    # ---- dj: varsity jacket; basketball vest; a duvet down to the knees. Never without the records
    who = dict(num=17, H=1.93, skin="5a3a2c", haircol="3a2820", face="f_dj", hair="dreads", w=.205, chest=.115, waist=.140, belly=.105, hips=.145, limb=.95, shoe="sneaker", shoes="ffffff")
    crate = lambda p, h, c, out=0.: p("Body", "box", "bag", c, (0, -.20 - out, h(.68)), (.32, .14, .34))
    person(**who, top="varsity", bottom="jeans", arms="sleeve", topcol=TOP, botcol="58627c", extra=lambda p, h, z, k, at, f: (phones(p, z, k, "e83a3a"), crate(p, h, "5a6a8a")))
    person(**{**who, "skin": "a87250"}, look="b", top="jersey", bottom="trackpants", topcol=TOP, botcol="4a4a5c", sleeve="none", extra=lambda p, h, z, k, at, f: (phones(p, z, k, "e8c83a"), crate(p, h, "8a4a5a")))
    person(**who, look="c", top="duvet", bottom="trackpants", arms="duvetsleeve", tail="duvetsleeve", topcol=TOP, botcol="4a4a5c", bulk=1.12, gloves="2a2a34", extra=lambda p, h, z, k, at, f: (phones(p, z, k, "e83a3a"), collar(p, h, "duvet", TOP), crate(p, h, "5a6a8a", .02)))
    export("peds")
