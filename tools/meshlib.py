"""Low-poly mesh helpers for Blender. Blender axes: +X right, +Y forward, +Z up  (becomes -Z forward in Godot)."""
import os
from math import sin, cos, pi, tau, copysign
import bpy
from mathutils import Vector, Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))


def material(name):
    """Material names are the contract with Godot (scripts/psx.gd): '<texture>' or '<texture>#rrggbb'."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 1.0
    tex, _, tint = name.partition("#")
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(ROOT, "textures", tex + ".png"), check_existing=True)
    img.interpolation = "Closest"
    out = img.outputs["Color"]
    if tint:
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        rgb = [(int(tint[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]
        sock = [s for s in mix.inputs if s.type == "RGBA"]
        sock[1].default_value = rgb
        nt.links.new(out, sock[0])
        out = next(s for s in mix.outputs if s.type == "RGBA")
    nt.links.new(out, bsdf.inputs["Base Color"])
    if tex.startswith(("spokes", "ring_", "cover_")) or tex in ("lens", "lens_clean", "leaves", "paloverde", "frond", "patch", "carwheel", "lattice", "geodesic", "bare", "fir", "fir_wet", "sakura", "cypress", "euc", "gg_rail", "gg_truss", "tank", "jersey", "jersey_arm", "stripes", "jacaranda", "maple", "pinheiro", "washing", "rustleaf", "bananaleaf", "flametree", "ginkgo", "papel", "fro_fuzz", "bamboo", "banyan", "buganvilla", "chaparral", "romepine"):
        nt.links.new(img.outputs["Alpha"], bsdf.inputs["Alpha"])
    return m


class Mesh:
    bend = keep = None                                     # see people_models.py: moves every point of a part, and says which parts to build

    def __init__(self):
        self.v, self.f, self.uv, self.m, self.mats, self.smooth = [], [], [], [], [], []

    def face(self, pts, uvs, mat, smooth=False):
        i = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.f.append(tuple(range(i, i + len(pts))))
        self.uv.append([tuple(u) for u in uvs])
        if mat not in self.mats: self.mats.append(mat)
        self.m.append(self.mats.index(mat)); self.smooth.append(smooth)
        return self

    def quad(self, a, b, c, d, mat, uv=(0, 0, 1, 1), double=False):
        """a,b,c,d counter-clockwise seen from the front, a = bottom-left. uv = u0,v0,u1,v1 (v up)."""
        u0, v0, u1, v1 = uv
        self.face([a, b, c, d], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mat)
        if double:                                          # nudge the back face so welding cannot merge the pair
            A, B, D = Vector(a), Vector(b), Vector(d); e = (B - A).cross(D - A).normalized() * -.002
            a, b, c, d = (tuple(Vector(p) + e) for p in (a, b, c, d))
            self.face([b, a, d, c], [(u1, v0), (u0, v0), (u0, v1), (u1, v1)], mat)
        return self

    def loft(self, rings, mat, n=8, uv=(0, 0, 1, 1), caps=(True, True), power=1.0, smooth=True, axis="z", start=-pi / 2, bowl=False):
        """rings: (pos, half_x, half_y[, off_x, off_y]) along axis. u starts at the back (-Y) so u=.5 is the front.
        bowl: over a rim and down the inside, so it is the inside that shows, where rings going down otherwise face out."""
        extra = [.001] * len(rings)
        if Mesh.bend:                                       # somebody else's body: more corners and rings, so its curves show
            n = {8: 12, 10: 14, 12: 18}.get(n, n); full = [list(r) + [0] * (5 - len(r)) for r in rings]; rings, extra = [full[0]], [0]
            for a, b in zip(full, full[1:]):
                k = max(1, round(abs(b[0] - a[0]) / .025)); rings += [[p + (q - p) * i / k for p, q in zip(a, b)] for i in range(1, k + 1)]; extra += [.001 / k] * k
        pts = []
        for r in rings:
            pos, rx, ry = r[:3]; ox, oy = (list(r[3:]) + [0, 0])[:2]
            ring = []
            for i in range(n):
                a = start + tau * i / n
                x = copysign(abs(cos(a)) ** power, cos(a)) * rx + ox
                y = copysign(abs(sin(a)) ** power, sin(a)) * ry + oy
                ring.append({"z": (x, y, pos), "y": (x, pos, y), "x": (pos, x, y)}[axis])
            pts.append(ring)
        flip = axis == "y"
        if rings[-1][0] < rings[0][0] and not bowl: flip = not flip
        u0, v0, u1, v1 = uv
        tot = [0]
        for k in range(1, len(rings)): tot.append(tot[-1] + abs(rings[k][0] - rings[k - 1][0]) + extra[k])
        for k in range(len(rings) - 1):
            va, vb = (v0 + (v1 - v0) * tot[j] / tot[-1] for j in (k, k + 1))
            for i in range(n):
                j = (i + 1) % n
                ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
                p = [pts[k][i], pts[k][j], pts[k + 1][j], pts[k + 1][i]]; t = [(ua, va), (ub, va), (ub, vb), (ua, vb)]
                if flip: p.reverse(); t.reverse()
                self.face(p, t, mat, smooth)
        for c, ring, rev in ((caps[0], pts[0], not flip), (caps[1], pts[-1], flip)):
            if c:
                r = ring[::-1] if rev else ring
                self.face(r, [(.5 + .1 * cos(tau * i / n), (v0 if ring is pts[0] else v1)) for i in range(n)], mat)
        return self

    def box(self, c, s, mat, uv=(0, 0, 1, 1), rot=None, taper=(1, 1), mats=None):
        """mats: optional overrides for faces '+x -x +y -y +z -z'. taper scales the top in x,y."""
        cx, cy, cz = c; hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        P = {}
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1):
                    t = taper if z > 0 else (1, 1)
                    p = Vector((x * hx * t[0], y * hy * t[1], z * hz))
                    if rot: p = rot @ p
                    P[x, y, z] = p + Vector((cx, cy, cz))
        F = {"+x": [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], "-x": [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)],
             "+y": [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], "-y": [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)],
             "+z": [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], "-z": [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)]}
        for k, idx in F.items():
            mm = (mats or {}).get(k, mat)
            if mm: self.quad(*[P[i] for i in idx], mm, uv)
        return self

    def tube(self, a, b, r0, mat, r1=None, n=6, uv=(0, 0, 1, 1), caps=False, flat=1.0):
        a, b = Vector(a), Vector(b); r1 = r0 if r1 is None else r1
        d = (b - a).normalized(); up = Vector((1, 0, 0)) if abs(d.x) < .9 else Vector((0, 0, 1))
        s = d.cross(up).normalized(); t = d.cross(s)      # t ~ across X, s ~ in the bike plane
        A, B = [], []
        for i in range(n):
            o = s * cos(tau * i / n) + t * sin(tau * i / n) * flat
            A.append(a + o * r0); B.append(b + o * r1)
        for i in range(n):
            j = (i + 1) % n; u0 = uv[0] + (uv[2] - uv[0]) * i / n; u1 = uv[0] + (uv[2] - uv[0]) * (i + 1) / n
            # texture runs along the tube in U so decals read lengthwise
            self.face([A[i], A[j], B[j], B[i]], [(uv[1], u0), (uv[1], u1), (uv[3], u1), (uv[3], u0)], mat, True)
        if caps:
            self.face(A[::-1], [(.5, .5)] * n, mat); self.face(B, [(.5, .5)] * n, mat)
        return self

    def path(self, pts, r, mat, n=6, caps=True):
        for i in range(len(pts) - 1): self.tube(pts[i], pts[i + 1], r, mat, n=n, caps=caps)
        return self

    def wheel_ring(self, prof, mat, n=18, x=0, urep=6):
        """Lathe a closed (x, radius) profile about the X axis."""
        for i in range(n):
            a0, a1 = tau * i / n, tau * (i + 1) / n
            for k in range(len(prof) - 1):
                (xa, ra), (xb, rb) = prof[k], prof[k + 1]
                P = [(x + xa, ra * cos(a0), ra * sin(a0)), (x + xa, ra * cos(a1), ra * sin(a1)), (x + xb, rb * cos(a1), rb * sin(a1)), (x + xb, rb * cos(a0), rb * sin(a0))]
                self.face(P, [(i * urep / n, k / (len(prof) - 1)), ((i + 1) * urep / n, k / (len(prof) - 1)), ((i + 1) * urep / n, (k + 1) / (len(prof) - 1)), (i * urep / n, (k + 1) / (len(prof) - 1))], mat, True)
        return self

    def disc(self, x, r, mat, double=True):
        self.quad((x, -r, -r), (x, r, -r), (x, r, r), (x, -r, r), mat, double=double)
        return self

    def build(self, name, origin=(0, 0, 0), parent=None):
        if Mesh.keep and not Mesh.keep(name): return
        if Mesh.bend:
            of = {i: self.mats[k] for f, k in zip(self.f, self.m) for i in f}; self.v = [Mesh.bend(name, p, of[i]) for i, p in enumerate(self.v)]
        me = bpy.data.meshes.new(name)
        o = Vector(origin)
        me.from_pydata([tuple(Vector(p) - o) for p in self.v], [], self.f)
        lay = me.uv_layers.new(name="UVMap")
        for poly, uvs, mi, sm in zip(me.polygons, self.uv, self.m, self.smooth):
            poly.material_index = mi; poly.use_smooth = sm
            for li, uv in zip(poly.loop_indices, uvs): lay.data[li].uv = uv
        for m in self.mats: me.materials.append(material(m))
        import bmesh                                        # weld for smooth normals, keeps UV seams
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(me); bm.free()
        if name == "Head" or "neck" in self.mats:           # head and neck are two parts: lit as if level where they meet, or the light would draw a line there
            light = [c.vector.copy() for c in me.corner_normals]
            for poly in me.polygons:
                part = self.mats[poly.material_index]
                for li in poly.loop_indices if poly.use_smooth and part in ("face", "neck") else ():
                    p = me.vertices[me.loops[li].vertex_index].co
                    light[li].z *= 0 if part == "neck" else 1 - min(max((.075 - p.z) / .045, 0), 1) * min(max((.045 - p.y) / .03, 0), 1); light[li].normalize()      # the chin keeps its shadow
            me.normals_split_custom_set(light)
        ob = bpy.data.objects.new(name, me)
        ob.location = o; bpy.context.collection.objects.link(ob)
        if parent: ob.parent = parent
        return ob


# ---------------------------------------------------------------- building shapes
def dome(m, prof, mat, n=16, urep=8, cx=0, cy=0):
    if prof[0][0] > .1: m.face([(cx + prof[0][0] * cos(-tau * i / n), cy + prof[0][0] * sin(-tau * i / n), prof[0][1]) for i in range(n)], [(cos(tau * i / n), sin(tau * i / n)) for i in range(n)], mat)      # its underside: eaves are seen from the street
    for i in range(n):
        a0, a1 = tau * i / n, tau * (i + 1) / n
        for k in range(len(prof) - 1):
            (r0, z0), (r1, z1) = prof[k], prof[k + 1]
            m.quad((cx + r0 * cos(a0), cy + r0 * sin(a0), z0), (cx + r0 * cos(a1), cy + r0 * sin(a1), z0), (cx + r1 * cos(a1), cy + r1 * sin(a1), z1), (cx + r1 * cos(a0), cy + r1 * sin(a0), z1), mat, (i * urep / n, k, (i + 1) * urep / n, k + 1))
def wall(m, x0, y0, x1, y1, z0, z1, mat, su=6., sv=6.):
    """subdivided wall, outward normal to the right of (x0,y0)->(x1,y1)"""
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5; n = max(1, round(L / 8)); k = max(1, round((z1 - z0) / 8))
    for i in range(n):
        for j in range(k):
            f0, f1, g0, g1 = i / n, (i + 1) / n, j / k, (j + 1) / k
            P = lambda f, g: (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, z0 + (z1 - z0) * g)
            m.quad(P(f0, g0), P(f1, g0), P(f1, g1), P(f0, g1), mat, (f0 * L / su, g0 * (z1 - z0) / sv, f1 * L / su, g1 * (z1 - z0) / sv))
def block(m, cx, cy, w, d, z0, z1, mat, roof="roof", su=6., sv=6.):
    a, b, c, e = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    wall(m, a, c, b, c, z0, z1, mat, su, sv); wall(m, b, c, b, e, z0, z1, mat, su, sv); wall(m, b, e, a, e, z0, z1, mat, su, sv); wall(m, a, e, a, c, z0, z1, mat, su, sv)
    if roof: m.quad((a, c, z1), (b, c, z1), (b, e, z1), (a, e, z1), roof, (0, 0, w / 6, d / 6))
def columns(m, xs, y, z0, z1, r, mat="column"):
    for x in xs: m.tube((x, y, z0), (x, y, z1), r, mat, n=8)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def export(name):
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blend", name + ".blend"), relative_remap=True, compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "models", name + ".glb"), export_format="GLB", export_yup=True,
                              export_image_format="NONE", export_animations=False)
    print("MODEL %-10s objects=%-3d tris=%d" % (name, len(bpy.data.objects), tris))
