"""Finds flicker.  Needs numpy (Blender's Python has it).
  flicker.py frames <dir>...        percent of pixels that blink in the frames dumped by `shots.tscn -- <dir> creep`
  flicker.py overlaps <dir>         near-coplanar overlapping surfaces in the dumps from `shots.tscn -- <dir> tris`"""
import sys, os, glob
from collections import Counter, defaultdict
import numpy as np


def blink(path):
    raw = np.fromfile(path, np.uint8); w, h = np.frombuffer(raw[:8].tobytes(), "<u4"); f = raw[8:].reshape(-1, h, w, 3).astype(int)
    a, b, c = f[:-2], f[1:-1], f[2:]; back = np.abs(a - c).max(3); jump = np.minimum(np.abs(b - a).max(3), np.abs(b - c).max(3))
    m = (jump > 30) & (back < jump * .4); return m.mean() * 100, m.any(0), f[0]


def overlaps(path, gap):
    """Sample points in each triangle; count those lying within `gap` of another triangle that faces the same way."""
    names, T = [], []
    for line in open(path):
        o, i, p = line.rstrip().split("|"); names.append((o, i)); T.append([float(x) for x in p.split()])
    T = np.array(T).reshape(-1, 3, 3); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; n = np.cross(e1, e2); area = np.linalg.norm(n, axis=1) / 2; ok = area > 1e-6; n = n / np.maximum(area * 2, 1e-12)[:, None]
    W = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float); W /= W.sum(1, keepdims=True)
    groups = defaultdict(list)
    for i in np.nonzero(ok)[0]:
        lo, hi = (T[i].min(0) // 40).astype(int), (T[i].max(0) // 40).astype(int)
        for x in range(lo[0], hi[0] + 1):
            for z in range(lo[2], hi[2] + 1): groups[(names[i][0], x, z)].append(i)
    found = {}
    for g in groups.values():
        g = np.array(g); P = np.einsum("sk,tkc->tsc", W, T[g])                       # sample points, tri x sample x 3
        for j in g:                                                                 # j = the surface sampled against
            d = (P - T[j, 0]) @ n[j]; near = (np.abs(d) < gap) & ((n[g] @ n[j]) > .98)[:, None]
            if not near.any(): continue
            q = P - T[j, 0]; a, b = e1[j], e2[j]; aa, bb, ab = a @ a, b @ b, a @ b; qa, qb = q @ a, q @ b; D = aa * bb - ab * ab
            u, v = (bb * qa - ab * qb) / D, (aa * qb - ab * qa) / D; hit = near & (u > .01) & (v > .01) & (u + v < .99)
            for t, s in zip(*np.nonzero(hit)):
                if g[t] != j: found[(min(g[t], j), max(g[t], j))] = (abs(d[t, s]), min(area[g[t]], area[j]), P[t, s])
    total = defaultdict(lambda: [0, 0., 9., None])
    for (i, j), (d, a, p) in found.items():
        k = (names[i][0], *sorted((names[i][1], names[j][1]))); r = total[k]; r[0] += 1; r[1] += a; r[2] = min(r[2], d); r[3] = p.round(1).tolist()
    return sorted(total.items(), key=lambda kv: -kv[1][1])


if sys.argv[1] == "frames":
    for d in sys.argv[2:]:
        r = [(os.path.basename(p)[6:-4], blink(p)[0]) for p in sorted(glob.glob(d + "/creep_*.raw"))]
        print("%-22s mean %.3f%%  " % (os.path.basename(d), np.mean([x for _, x in r])), " ".join("%s:%.2f" % x for x in r))
else:
    for f, gap in [(os.path.basename(p)[:-4], .004 if "models" in p else .10) for p in sorted(glob.glob(sys.argv[2] + "/tris_*.txt"))]:
        print("==", f)
        for k, (c, a, d, p) in overlaps("%s/%s.txt" % (sys.argv[2], f), gap)[:int(sys.argv[3]) if len(sys.argv) > 3 else 28]: print("  %-46s pairs %5d  area %8.2f  gap %.4f  e.g. %s" % (" | ".join(k), c, a, d, p))
