"""People on trophies: the riders' own bodies and clothes, put in a pose and cast in one piece, the way plastic comes out of a mold. Only the head keeps its picture, so it has a face.
A person is described in their own space, in metres: x to their right, y ahead, z up. A limb is two directions (upper, lower), or a place for the wrist or ankle to be and where the elbow or knee points."""
import json, os
from math import pi, sqrt
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from meshlib import Mesh, ROOT
from people_models import ALL, bend

PEOPLE = {o["id"]: o["body"] for o in ALL}
LEG, ARM = (.42, .42), (.31, .30)
SKIN = ("skin", "neck", "arm", "face")
CLOTH = "shine_gold#b8aeaa"                                          # clothes and shoes, so you can tell where they end
_parts = {}


def part(who, name):
    """One piece of a rider: [corners, faces as (material, corner numbers, picture coordinates)]. Their own if there is one, else the one everybody shares."""
    key = "rider" if who == "gus" else "rider_" + who
    if (who, name) not in _parts:
        with bpy.data.libraries.load(os.path.join(ROOT, "blend", key + ".blend")) as (there, here): here.objects = [n for n in there.objects if n == name]
        if not here.objects: _parts[who, name] = part("gus", name); return _parts[who, name]
        ob = here.objects[0]; me = ob.data; uv = me.uv_layers[0].data
        _parts[who, name] = ([v.co.copy() for v in me.vertices], [(me.materials[p.material_index].name.split(".")[0], list(p.vertices), [tuple(uv[i].uv) for i in p.loop_indices]) for p in me.polygons])
        bpy.data.objects.remove(ob)
    return _parts[who, name]


def hang(a, along, front):
    """Where a part goes that hangs from a in this direction, its front to the front."""
    z = -Vector(along).normalized(); y = Vector(front); y = y - z * y.dot(z)
    if y.length < 1e-3: y = Vector((0, 0, 1)) - z * z.z
    y.normalize(); return Matrix.Translation(a) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()


def starts(cast): return [sum(len(c[0]) for c in cast[:i]) for i in range(len(cast))]


def melt(shells, voxel, tris):
    """Everything that touches becomes one skin."""
    bm = bmesh.new()
    for verts, faces in shells:
        b = bmesh.new(); vs = [b.verts.new(v) for v in verts]
        for f in faces:
            try: b.faces.new([vs[i] for i in f])
            except ValueError: pass
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=0); bmesh.ops.recalc_face_normals(b, faces=b.faces)
        me = bpy.data.meshes.new("shell"); b.to_mesh(me); b.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new("melt"); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new("melt", me); bpy.context.collection.objects.link(ob)
    r = ob.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel
    s = ob.modifiers.new("s", "SMOOTH"); s.factor = .4; s.iterations = 1
    d = ob.modifiers.new("d", "DECIMATE"); d.ratio = 1
    n = sum(len(p.vertices) - 2 for p in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons); d.ratio = min(1, tris / n)
    done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; out = [v.co.copy() for v in done.vertices], [list(p.vertices) for p in done.polygons]
    bpy.data.objects.remove(ob); return out


class Person:
    def __init__(self, who, wear="tee cutoffs lowtop", spine=(0, 0, 0), look=(0, 0), legs=((), ()), arms=((), ()), hat=None, hands=("", "")):
        """wear: top, bottom, shoes. spine: how far forward, to their right, and round to their left it goes. look: head down, head to their left. legs, arms: left, right."""
        self.body, self.cast, self.gear, self.head = PEOPLE[who], [], Mesh(), []
        top, pants, shoes = wear.split(); b = self.body; move = bend(b) if who != "gus" else lambda n, p, m: p
        S = Matrix.Rotation(spine[2], 4, "Z") @ Matrix.Rotation(spine[1], 4, "Y") @ Matrix.Rotation(-spine[0], 4, "X"); self.spine = S
        self.add(who, "Torso_" + top, S); self.add(who, "Pelvis_" + pants, Quaternion().slerp(S.to_quaternion(), .8).to_matrix().to_4x4()); self.wrist, self.ankle = [], []
        for i, s in enumerate("LR"):
            k = i * 2 - 1; hip = Vector((k * b["hip"], 0, -.03)); out = Vector((k * .12, 1, .35)); knee, foot, f = self.limb(hip, legs[i], [n * b["leg"] for n in LEG], out, 1)
            self.add(who, "Thigh%s_%s" % (s, pants), hang(hip, knee - hip, f)); self.add(who, "Shin%s" % s + ("_work" if pants == "work" else ""), hang(knee, foot - knee, f)); self.add(who, "ShinSock%s_crew" % s, hang(knee, foot - knee, f))
            sole = legs[i][2] if len(legs[i]) > 2 else (0, 1, 0); y = Vector(sole).normalized(); x = y.cross(Vector((0, 0, 1)) if abs(y.z) < .9 else foot - knee).normalized() * (1 if abs(y.z) < .9 else -1); T = Matrix.Translation(foot) @ Matrix((x, y, x.cross(y))).transposed().to_4x4()
            self.add(who, "Foot%s_%s" % (s, shoes), T); self.ankle.append(T)
            a = S @ Vector(move("Torso_tee", (k * (.205 if who == "gus" else .194), 0, .435 if who == "gus" else .426), "")); elbow, hand, f = self.limb(a, arms[i], [n * b["arm"] for n in ARM], Vector((k * .6, -.6, -.6)), -1)
            sleeve = top if top in ("wind", "hoodie") else ""; self.add(who, "UpperArm%s_%s" % (s, top), hang(a, elbow - a, f)); W = hang(elbow, hand - elbow, f); self.add(who, "Forearm" + s + ("_" + sleeve if sleeve else ""), W); self.add(who, "ForearmHand%s_mitt_band" % s, W); T = Matrix.Translation(hand) @ W.to_3x3().to_4x4(); self.wrist.append(T)
            if hands[i]: self.add(who, "Sign_%s%s" % (hands[i], s), T @ Matrix.Diagonal((b["hand"], b["hand"], b["arm"], 1)))
        neck = Vector(move("Torso_tee", (0, 0, .545), "")) + Vector((0, .015, 0)); H = S @ Matrix.Translation(neck) @ Matrix.Rotation(look[1], 4, "Z") @ Matrix.Rotation(-look[0], 4, "X") @ Matrix.Scale(b["head"], 4); self.skull = H
        for n in ["Head"] + (["Hat_" + hat, "Hair_hat"] if hat else ["Hair"]):
            v, f = part(who, n); self.head.append(([H @ p for p in v], [(("shine_face_" + who) if m.startswith("face") else "metal", i, uv) for m, i, uv in f if m != "fro_fuzz"]))

    def limb(self, a, how, long, pole, knee):
        """Its middle joint, its end, and which way the front of it looks."""
        a = Vector(a)
        if how and how[0] == "to":
            d = Vector(how[1]) - a; l = min(max(d.length, .08), sum(long) - .002); d.normalize(); c = (long[0] ** 2 + l * l - long[1] ** 2) / (2 * long[0] * l); pole = Vector(how[2]) if len(how) > 2 and how[2] else pole
            p = (pole - d * pole.dot(d)).normalized(); m = a + d * long[0] * c + p * long[0] * sqrt(max(0, 1 - c * c)); return m, a + d * l, p * knee
        up, low = (Vector(v).normalized() for v in how[:2]); m = a + up * long[0]; e = m + low * long[1]; p = up - low; return m, e, (p if p.length > .15 else Vector((0, 1, 0)) * knee) * knee

    def add(self, who, name, T):
        v, f = part(who, name); self.cast.append(([T @ p for p in v], [i for _, i, _ in f], [m.startswith(SKIN) for m, _, _ in f]))

    def hand(self, i, z=-.06, y=.0): return self.wrist[i] @ Vector((0, y, z))

    def put(self, m, tall, face=0.0, at=(0, 0, 0), metal="shine_gold", tris=2000, voxel=.010, extra=lambda g: None):
        """Onto a trophy, standing at `at`, a person of 1.75 m being `tall`. face: how far round to the right of whoever looks at it. extra: draws what they hold, in their space. What is drawn in self.melted goes into the mold too."""
        k = tall / 1.75; more = Mesh(); self.melted = more; extra(self.gear); shells = [c[:2] for c in self.cast] + ([(more.v, more.f)] if more.f else []); v, f = melt(shells, voxel, tris)
        bare, worn = (BVHTree.FromPolygons([p for c in self.cast for p in c[0]], [[i + o for i in q] for c, o in zip(self.cast, starts(self.cast)) for q, s in zip(c[1], c[2]) if s == skin]) for skin in (True, False))
        near = lambda tree, p: tree.find_nearest(p)[3]; cloth = lambda q: near(worn, sum((v[i] for i in q), Vector()) / len(q)) <= near(bare, sum((v[i] for i in q), Vector()) / len(q))
        low = min([p.z for p in v] + [p[2] for p in self.gear.v] + [p.z for h, _ in self.head for p in h]); T = Matrix.Translation(at) @ Matrix.Rotation(pi + face, 4, "Z") @ Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -low)); self.place = T; u = lambda p: ((p.x + p.y * .7) * 1.2, p.z * 1.2)
        for q in f: m.face([T @ v[i] for i in q], [u(v[i]) for i in q], CLOTH if cloth(q) else metal, True)
        for hv, hf in self.head:
            for mat, i, uv in hf: m.face([T @ hv[j] for j in i], uv if mat != "metal" else [u(hv[j]) for j in i], metal if mat == "metal" else mat, True)
        g = self.gear
        for f, uv, mi, sm in zip(g.f, g.uv, g.m, g.smooth): m.face([T @ Vector(g.v[i]) for i in f], uv, g.mats[mi], sm)
        return self
