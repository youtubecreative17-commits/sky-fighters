"""Places for the emblem (outer side of both engines: the narrow fins are full of numbers) and the stickers (nose), -> SF_A10_patches.glb.   python3 patches.py <out dir>
u goes to the nose on both sides, v up, as on the patches of the F/A-18."""
import bpy, sys, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
OUT = sys.argv[1]; sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
import geo
K, MID, LIFT = 1.745, 8.1, .0
bpy.ops.wm.open_mainfile(filepath=OUT + '/model.blend')
def tree(name):
    b = bpy.data.objects[name]
    return BVHTree.FromPolygons([b.matrix_world @ v.co for v in b.data.vertices], [tuple(p.vertices) for p in b.data.polygons])


T = tree('Body')
made = []


def mesh(name, v, uv, f):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f)
    lay = me.uv_layers.new(name='UVMap')
    for l in me.loops: lay.data[l.index].uv = uv[l.vertex_index]
    me.polygons.foreach_set('use_smooth', [True] * len(f)); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); made.append(o); print(name, len(f), 'faces')


def grid(at, n, m, flip):
    """at(u, v) -> place or None; faces where all four corners are there"""
    P = {}; v, uv, f = [], [], []
    for i in range(n + 1):
        for j in range(m + 1):
            p = at(i / n, j / m)
            if p is not None: P[i, j] = len(v); v.append(tuple(p)); uv.append((i / n, j / m))
    for i in range(n):
        for j in range(m):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(k in P for k in q): f.append([P[k] for k in (q[::-1] if flip else q)])
    return v, uv, f


SE, WE, R = 11.42, 1.08, .78                       # emblem: middle, size, radius of the nacelle in metres
def nacelle(e):
    N = tree('NacelleR' if e > 0 else 'NacelleL')
    def at(u, w):
        s = SE + (.5 - u) * WE; a = (w - .5) * WE / R; c = Vector((geo.EX * e * K, (MID - s) * K, (geo.EZ(s) + LIFT) * K)); d = Vector((e * math.cos(a), 0, math.sin(a)))
        p, _, _, _ = N.ray_cast(c + d * 4, -d)
        return None if p is None else p + d * .03
    return at


v, uv, f = [], [], []
for e in (1, -1):
    a, c, g = grid(nacelle(e), 20, 20, e < 0)
    n = len(v); v += a; uv += c; f += [[n + i for i in q] for q in g]
mesh('Emblem', v, uv, f)

SS, LS, HS, ZS = 2.12, 2.05, .85, -.17                        # sticker: middle, length, height, level
def nose(e):
    rows = {}
    def at(u, w):
        s = SS + (.5 - u) * LS
        if u not in rows:
            y = (MID - s) * K; pts = []
            for t in np.radians(np.arange(-88, 80, 2.)):
                d = Vector((e * math.cos(t), 0, math.sin(t))); p, n, _, _ = T.ray_cast(Vector((0, y, ZS * K)) + d * 5, -d)
                if p is not None: pts.append((t, p, n))
            L = [0.]
            for q, r in zip(pts, pts[1:]): L.append(L[-1] + (r[1] - q[1]).length)
            i0 = min(range(len(pts)), key=lambda i: abs(pts[i][0]))
            rows[u] = ([l - L[i0] for l in L], [p + (n if n.dot(Vector((e, 0, 0))) > 0 else -n) * .03 for _, p, n in pts])
        L, P = rows[u]; a = (w - .5) * HS * K
        if not L or a < L[0] or a > L[-1]: return None
        i = min(np.searchsorted(L, a), len(L) - 1); i = max(i, 1); k = (a - L[i - 1]) / max(L[i] - L[i - 1], 1e-6)
        return P[i - 1].lerp(P[i], k)
    return at


for name, e in (('StickerA', -1), ('StickerB', 1)): mesh(name, *grid(nose(e), 24, 10, e < 0))

for o in bpy.data.objects: o.select_set(o in made)
bpy.ops.export_scene.gltf(filepath=OUT + '/SF_A10_patches.glb', export_format='GLB', export_materials='PLACEHOLDER', export_yup=True, use_selection=True)
for o in made:
    ns = [p.normal for p in o.data.polygons]; c = [p.center for p in o.data.polygons]
    print(o.name, [round(x, 2) for x in o.dimensions], 'facing out', sum(n.x * q.x > 0 for n, q in zip(ns, c)) / len(ns))
