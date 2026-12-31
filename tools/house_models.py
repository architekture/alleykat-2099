"""The house in the ending: a hallway full of bikes, a living room, and the kitchen everybody ends up in. Called from house() in build_models.py; textures in house_tex.py.
Blender axes: the couch wall is behind (+Y), the wall we film from in front (-Y). scripts/party.gd puts it all together and says who sits where.
  living room  x -4..4, y -3..3      kitchen  x -.6..4.6, y 3.1..6.1, through a wide opening      hallway  x -8.6..-4, y -1.7..-.1, the front door at its far end
Walls face the room only, so a camera may stand behind one. They are cut into small pieces, because light is worked out at the corners."""
from math import sin, cos, pi, tau, radians
from mathutils import Matrix, Vector
from meshlib import Mesh
from den_models import torus, pizza, can

K, WOOD = "noise#17171c", "deskwood"
H = 2.75                                        # ceilings
STEP = .45


def sheet(m, o, u, v, mat, tile):
    """A flat piece from corner `o` along `u` and `v` (right and up, seen from the front), in small squares. tile: metres to one picture, across and up."""
    o, u, v = Vector(o), Vector(u), Vector(v); a, b = max(1, round(u.length / STEP)), max(1, round(v.length / STEP)); P = lambda i, j: o + u * (i / a) + v * (j / b)
    for i in range(a):
        for j in range(b): s = lambda i, j: (u.length * i / a / tile[0], v.length * j / b / tile[1]); m.face([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], [s(i, j), s(i + 1, j), s(i + 1, j + 1), s(i, j + 1)], mat)


def wall(m, a, b, top=H, base=0.0, upper="house_paper", lower="house_wain"):
    """From a to b, (x, y), seen with a on the left. Painted boards to .95 m, a rail, paper above."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); u = b - a; out = Vector((u.y, -u.x, 0)).normalized()
    if base < .95: sheet(m, a + Vector((0, 0, base)), u, (0, 0, min(top, .95) - base), lower, (.95, .95))
    if top > .95:
        z = max(base, .95); sheet(m, a + Vector((0, 0, z)), u, (0, 0, top - z), upper, (.8, .8))
        if base < .95: c = (a + b) / 2 + out * .012 + Vector((0, 0, .965)); m.box(c, (abs(u.x) + abs(out.x) * .03, abs(u.y) + abs(out.y) * .03, .05), "noise#3c7268")
    if base == 0: c = (a + b) / 2 + out * .010 + Vector((0, 0, .06)); m.box(c, (abs(u.x) + abs(out.x) * .02, abs(u.y) + abs(out.y) * .02, .12), "noise#234a44")


def frame(m, a, b, top, mat="noise#e8dcc0", w=.09, base=0.0):
    """Woodwork round an opening in a wall."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); u = (b - a).normalized(); n = Vector((abs(u.y), abs(u.x), 0)) * .16; size = lambda l, z: (abs(u.x) * l + n.x, abs(u.y) * l + n.y, z)
    for p in (a, b): m.box(p + Vector((0, 0, (base + top) / 2)), size(w, top - base), mat)
    for z in (top,) + ((base,) if base else ()): m.box((a + b) / 2 + Vector((0, 0, z)), size((b - a).length + w, w), mat)


def shell():
    m = Mesh()
    sheet(m, (-4, -3, 0), (8, 0, 0), (0, 6, 0), "house_floor", (1.9, 1.9)); sheet(m, (-8.6, -1.7, 0), (4.6, 0, 0), (0, 1.6, 0), "house_floor", (1.9, 1.9)); sheet(m, (-.6, 3, 0), (5.2, 0, 0), (0, 3.1, 0), "house_lino", (1.3, 1.3))
    for x, y, w, d in ((-4, -3, 8, 6), (-8.6, -1.7, 4.6, 1.6), (-.6, 3, 5.2, 3.1)): sheet(m, (x, y + d, H), (w, 0, 0), (0, -d, 0), "house_ceiling", (2.2, 2.2))
    # living room: the couch wall with the way into the kitchen, the window wall on the right, ours, and the left one with the way in from the hall
    wall(m, (-4, 3), (.75, 3)); wall(m, (3.35, 3), (4, 3)); wall(m, (.75, 3), (3.35, 3), base=2.25); frame(m, (.75, 3), (3.35, 3), 2.25)
    wall(m, (4, 3), (4, 1.75)); wall(m, (4, 1.75), (4, -.05), top=.95); wall(m, (4, 1.75), (4, -.05), base=2.2); wall(m, (4, -.05), (4, -3))
    wall(m, (4, -3), (-4, -3)); wall(m, (-4, -3), (-4, -1.55)); wall(m, (-4, -1.55), (-4, -.25), base=2.15); wall(m, (-4, -.25), (-4, 3)); frame(m, (-4, -1.55), (-4, -.25), 2.15)
    # hall
    wall(m, (-8.6, -.1), (-4, -.1)); wall(m, (-4, -1.7), (-8.6, -1.7)); wall(m, (-8.6, -1.7), (-8.6, -1.38)); wall(m, (-8.6, -.42), (-8.6, -.1)); wall(m, (-8.6, -1.38), (-8.6, -.42), base=2.1); frame(m, (-8.6, -1.38), (-8.6, -.42), 2.1)
    # kitchen
    k = dict(upper="house_tile", lower="house_tile"); wall(m, (-.6, 6.1), (4.6, 6.1), **k); wall(m, (4.6, 6.1), (4.6, 3.1), **k); wall(m, (-.6, 3.1), (-.6, 6.1), **k); wall(m, (.75, 3.1), (-.6, 3.1), **k); wall(m, (4.6, 3.1), (3.35, 3.1), **k); wall(m, (3.35, 3.1), (.75, 3.1), base=2.25, **k)
    m.build("House")
    m = Mesh(); m.quad((4.20, 1.75, .95), (4.20, -.05, .95), (4.20, -.05, 2.2), (4.20, 1.75, 2.2), "house_night"); frame(m, (4, 1.75), (4, -.05), 2.2, base=.95)      # the window
    m.box((4.0, .85, 1.58), (.05, .05, 1.25), "noise#e8dcc0"); m.box((3.94, .85, .93), (.26, 2.0, .04), "noise#e8dcc0")
    for y, s in ((1.92, 1), (-.22, -1)):                                          # curtains, which are a flag and a table cloth
        for i in range(5): a = y - s * i * .055; m.box((3.90 + .025 * (i % 2), a, 1.55), (.03, .06, 1.62), ("noise#c2271f", "noise#a81e18")[i % 2] if s > 0 else ("noise#2a8a8c", "noise#1e6e70")[i % 2])
    m.tube((3.90, 2.05, 2.38), (3.90, -.35, 2.38), .014, "metal", n=6, caps=True); m.build("Window")
    m = Mesh(); m.box((0, 0, 1.03), (.05, .92, 2.04), "house_door", mats={k: "noise#6a1c18" for k in ("+y", "-y", "+z", "-z")}); m.build("FrontDoor")


def cushion(m, c, s, mat, puff=.03):
    """A box that somebody has sat on: the top bulges."""
    x, y, z = c; w, d, h = (e / 2 for e in s); n = 4; f = lambda i, j: puff * (1 - (2 * i / n - 1) ** 2) * (1 - (2 * j / n - 1) ** 2)
    m.box(c, s, mat, mats={"+z": None}); P = lambda i, j: (x - w + 2 * w * i / n, y - d + 2 * d * j / n, z + h + f(i, j))
    for i in range(n):
        for j in range(n): m.face([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], [(a / n, b / n) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], mat, True)


def seats():
    C = "house_couch"; m = Mesh()                                                 # origin: on the floor, in the middle, y = 0 is the front edge. You sit at .43
    m.box((0, .46, .19), (2.16, .84, .22), C); [m.box((s * .98, .04 + .8 * f, .04), (.07, .07, .08), WOOD) for s in (-1, 1) for f in (0, 1)]
    for i in (-1, 0, 1): cushion(m, (i * .62, .36, .355), (.61, .70, .13), C)
    m.box((0, .82, .56), (2.16, .22, .56), C, taper=(1, .75)); [m.box((i * .62, .70, .62), (.60, .16, .40), C, rot=Matrix.Rotation(-.16, 3, "X"), taper=(.95, .8)) for i in (-1, 0, 1)]
    for s in (-1, 1): m.box((s * 1.01, .42, .40), (.20, .84, .42), C); m.tube((s * 1.01, 0, .61), (s * 1.01, .84, .61), .11, C, n=8, caps=True)
    m.box((.30, .30, .44), (.10, .16, .012), "noise#c8c8d0", rot=Matrix.Rotation(.4, 3, "Z")); m.build("Couch")                     # duct tape
    A = "house_chair"; m = Mesh(); m.box((0, .42, .20), (.78, .74, .22), A); cushion(m, (0, .34, .37), (.58, .60, .13), A); m.box((0, .74, .66), (.78, .20, .74), A, rot=Matrix.Rotation(-.12, 3, "X"), taper=(.9, .8))
    for s in (-1, 1): m.box((s * .36, .38, .44), (.16, .74, .30), A, taper=(.9, 1)); [m.box((s * .32, .08 + .62 * f, .045), (.05, .05, .09), WOOD) for f in (0, 1)]
    m.build("Armchair")
    m = Mesh()                                                                    # a cable drum, on its side: everybody's first table
    for z in (.03, .47): m.tube((0, 0, z - .025), (0, 0, z + .025), .52, WOOD, n=18, caps=True)
    m.tube((0, 0, .05), (0, 0, .45), .22, WOOD, n=12); [m.tube((.40 * cos(a), .40 * sin(a), .495), (.40 * cos(a), .40 * sin(a), .502), .022, "metal", n=6, caps=True) for a in (radians(d) for d in (20, 140, 260))]; m.build("Spool")
    m = Mesh(); C = "noise#c8442a"; w, h = .36, .40                                # a milk crate, upside down, to sit on
    for z in (.05, .14, .23, .32): [m.box(c, s, C) for c, s in (((0, -w / 2, z), (w, .012, .045)), ((0, w / 2, z), (w, .012, .045)), ((-w / 2, 0, z), (.012, w, .045)), ((w / 2, 0, z), (.012, w, .045)))]
    [m.box((x * w / 2, y * w / 2, h / 2), (.026, .026, h), C) for x in (-1, 1) for y in (-1, 1)]; m.box((0, 0, h - .008), (w, w, .016), C); m.box((0, 0, .03), (w * .9, w * .9, .01), K); m.build("CrateSeat")


def noise():
    m = Mesh()                                                                    # the stereo: two speakers, an amplifier, a turntable, on a door on cinder blocks
    for x in (-.62, .62): [m.box((x, .02, .10 + .19 * k), (.38, .18, .18), "noise#9a969c") for k in range(2)]
    m.box((0, 0, .41), (1.66, .48, .045), WOOD)
    for s in (-1, 1): m.box((s * .60, .02, .43 + .42), (.42, .36, .84), K, mats={"-y": "house_speaker"})
    m.box((0, .02, .50), (.60, .34, .13), K, mats={"-y": "house_amp"}); m.box((0, .02, .60), (.62, .38, .07), "noise#8a5a34"); m.build("Stereo")
    m = Mesh(); m.tube((0, 0, 0), (0, 0, .012), .150, "noise#101014", n=20, caps=True); m.tube((0, 0, .012), (0, 0, .0135), .052, "noise#ff3a9a", n=12, caps=True); m.box((.09, 0, .0130), (.055, .004, .002), "noise#5a5a68"); m.tube((0, 0, .012), (0, 0, .024), .004, "metal", n=5, caps=True); m.build("Record")
    m = Mesh(); m.box((0, 0, .18), (.52, .36, .36), WOOD, mats={"+z": None}); m.box((0, 0, .27), (.48, .31, .30), "house_records", mats={"+z": "house_records"}); m.build("RecordCrate")
    m = Mesh(); m.box((0, 0, .02), (.28, .28, .03), K); m.tube((0, 0, .03), (0, 0, 1.52), .014, "metal", n=6); m.tube((0, 0, 1.48), (0, 0, 1.78), .20, "headlight#ffd898", .12, 12); m.tube((0, 0, 1.50), (0, 0, 1.60), .05, "headlight#fff0c8", n=8, caps=True); m.build("FloorLamp")
    m = Mesh(); m.tube((0, 0, 0), (0, 0, .36), .145, "house_bucket", .158, 14); m.tube((0, 0, .355), (0, 0, .36), .155, "noise#8a9098", n=14, caps=True); m.build("Bucket")
    m = Mesh(); m.tube((0, 0, -.10), (0, 0, .28), .0085, "noise#e0b878", .006, 6, caps=True); m.build("Stick")


def kitchen():
    m = Mesh(); C = "house_cupboard"                                              # along the back wall: origin on the floor in the middle of it, the wall at y = 0
    for i in range(4): x = -1.55 + i * .80; m.box((x, -.31, .46), (.80, .60, .82), C, mats={"+z": None}); m.box((x, -.17, 1.92), (.80, .34, .66), C)
    m.box((-.35, -.32, .895), (3.24, .66, .05), "noise#b8b0a0"); m.box((-.35, -.02, 1.05), (3.24, .03, .28), "house_tile")
    m.box((-.35, -.32, .915), (.62, .42, .02), "metal"); m.box((-.35, -.32, .922), (.52, .32, .01), "noise#4a4c54"); m.path([(-.35, -.08, .92), (-.35, -.08, 1.20), (-.35, -.16, 1.24), (-.35, -.26, 1.18)], .014, "metal", 6)
    for k, (x, y, z) in enumerate(((-.48, -.34, .95), (-.44, -.30, .975), (-.24, -.36, .95))): m.tube((x, y, z - .02), (x, y, z), .085, "noise#f0ece0" if k else "noise#8ab8d0", .11, 10)                      # dishes. See the rules
    m.box((1.62, -.33, .46), (.62, .64, .90), "noise#e8e4d8"); m.box((1.62, -.655, .42), (.50, .012, .46), "noise#26262e"); m.box((1.62, -.07, 1.02), (.62, .08, .22), "noise#d8d4c8"); m.quad((1.52, -.112, .98), (1.72, -.112, .98), (1.72, -.112, 1.06), (1.52, -.112, 1.06), "house_amp", (.05, .5, .6, .95))
    for x in (1.47, 1.77): [m.tube((x, y, .912), (x, y, .920), .085, K, n=10, caps=True) for y in (-.20, -.46)]
    m.tube((1.47, -.46, .92), (1.47, -.46, 1.10), .11, "metal", .12, 12, caps=True); m.path([(1.47, -.58, 1.05), (1.44, -.82, 1.07)], .012, K, 5); m.build("Counter")
    m = Mesh(); m.box((0, 0, .86), (.74, .70, 1.72), "noise#e0d8c0", mats={"-y": "house_fridge"}); m.box((.10, 0, 1.80), (.40, .36, .16), "noise#c89a64"); m.build("Fridge")
    m = Mesh(); R = .30; m.loft([(0, R * .75, R * .7), (.12, R, R * .95), (.36, R * .95, R * .9), (.54, R * .5, R * .45), (.60, R * .16, R * .15), (.68, R * .30, R * .28)], "noise#2a2a34", 10, power=.8); m.build("TrashBag")


def hands():
    """What people hold. The cup and the can stand on their origin; food lies on it."""
    m = Mesh(); m.tube((0, 0, 0), (0, 0, .115), .031, "noise#d8241c", .044, 12, caps=False); m.face([(.031 * cos(a), .031 * sin(a), .001) for a in (-tau * i / 12 for i in range(12))], [(.5, .5)] * 12, "noise#d8241c")
    m.tube((0, 0, .115), (0, 0, .012), .0425, "noise#f4f0e8", .030, 12); m.tube((0, 0, .0799), (0, 0, .080), .0395, "noise#e0a83a", n=12, caps=True); torus(m, (0, 0, .115), .044, .003, "noise#f4f0e8", "z", 12, 4); m.build("Cup")
    for t in ("cog", "patch", "doors"):
        m = Mesh(); can(m, (0, 0, .061), 0, 0, "can_" + t); m.v = [(y, z - .061, x + .061) for x, y, z in m.v]; m.build("Can_" + t)
    m = Mesh(); n, r = 24, .19                                                    # a whole pizza, as thrown. The middle is on the origin, its cheese up
    for i in range(n):
        a, b = tau * i / n, tau * (i + 1) / n; P = lambda q, u, z: (u * cos(q), u * sin(q), z); uv = lambda q, u: (.5 + .5 * u / r * cos(q), .5 + .5 * u / r * sin(q))
        m.face([P(a, r * .9, .012), P(b, r * .9, .012), P(0, 0, .012)], [uv(a, r * .9), uv(b, r * .9), (.5, .5)], "pizza"); m.face([P(b, r, 0), P(a, r, 0), P(0, 0, 0)], [(1, 0), (0, 0), (.5, 1)], "noise#d89a4a")
        for (u, z), (w, y) in (((.9, .012), (.95, .026)), ((.95, .026), (1.03, .014)), ((1.03, .014), (1.0, 0))): m.face([P(a, r * u, z), P(a, r * w, y), P(b, r * w, y), P(b, r * u, z)], [(0, 0), (0, 1), (1, 1), (1, 0)], "noise#c07a34", True)
    for k in range(9): a, u = k * 2.4, r * (.25 + .5 * ((k * .37) % 1)); m.tube((u * cos(a), u * sin(a), .012), (u * cos(a), u * sin(a), .017), .018, "noise#b83a24", .016, 9, caps=True)
    m.build("Pizza")
    m = Mesh(); L, w = .17, .075; m.face([(0, 0, .010), (w * .95, L * .9, .011), (-w * .95, L * .9, .011)], [(.5, .5), (.68, .94), (.32, .94)], "pizza"); m.face([(0, 0, .002), (-w, L, .002), (w, L, .002)], [(.5, 0), (0, 1), (1, 1)], "noise#d89a4a")
    m.tube((-w, L * .95, .010), (w, L * .95, .010), .014, "noise#c07a34", n=6, caps=True); [m.tube((x, y, .010), (x, y, .015), .016, "noise#b83a24", n=8, caps=True) for x, y in ((.02, .11), (-.022, .085))]
    for a, b in (((0, 0, .002), (w, L, .002)), ((-w, L, .002), (0, 0, .002))): m.quad(a, b, (b[0], b[1], .011), (a[0], a[1], .011), "noise#d89a4a", double=True)
    m.build("Slice")
    m = Mesh(); pizza(m, (0, 0, 0), .0); m.build("PizzaBox")
    m = Mesh(); s = .178; [m.box((.01 * (k % 2), .008 * (k % 3), .022 + .046 * k), (s * 2, s * 2, .043), "noise#b8884e", rot=Matrix.Rotation(.08 * (k % 3 - 1), 3, "Z"), mats={"+z": "pizzabox"}) for k in range(5)]; m.build("PizzaStack")


def lights():
    m = Mesh(); n = 30; L = 4.0; p = [(-L / 2 + L * i / n, 0, -.30 * (1 - (2 * ((i / 10) % 1) - 1) ** 2)) for i in range(n + 1)]; m.path(p, .005, K, 3, caps=False)      # bulbs on a wire, in three swags, hanging from the ceiling
    for i, q in enumerate(p): m.tube((q[0], 0, q[2] - .012), (q[0], 0, q[2] - .060), .021, "headlight#" + ("ff5ab0", "ffd86a", "6ae8ff", "a8ff6a", "ff8a3a")[i % 5], .008, 6, caps=True)
    m.build("Bulbs")
    m = Mesh()                                                                    # a hook in the wall for a bike, hung by its back wheel
    m.box((0, -.01, 0), (.08, .02, .16), WOOD); m.path([(0, -.02, .02), (0, -.12, .02), (0, -.14, .06)], .010, "noise#c2271f", 5); m.build("BikeHook")


def build():
    shell(); seats(); noise(); kitchen(); hands(); lights()
