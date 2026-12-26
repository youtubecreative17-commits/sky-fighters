"""Places for the emblem (both sides of each fin, two pieces: the fins turn) and the stickers (nose), -> SF_SU57_patches.glb.   python3 patches.py <out dir>
u goes to the nose on both sides, v up, as on the patches of the F/A-18."""
import bpy, sys, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
OUT = sys.argv[1]; sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
import geo
K, MID, LIFT = 1.745, 11.2, .30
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


SE, HE, WE = 16.53, .79, .74                      # emblem: middle along the jet, height on the fin, size in metres
def fin(e, side):
    """on the outer (side 1) or inner side of a fin, below the number"""
    N = tree('RudderR' if e > 0 else 'RudderL'); out = Vector((e * math.cos(geo.CANT), 0, -math.sin(geo.CANT))) * side
    def at(u, w):
        x, s, z = geo.up_fin(HE + (w - .5) * WE, SE + (.5 - u) * WE, 0)
        p, _, _, _ = N.ray_cast(Vector((x * e * K, (MID - s) * K, (z + LIFT) * K)) + out * 2, -out)
        return None if p is None else p + out * .03
    return at


for name, e in (('Emblem', 1), ('EmblemL', -1)):      # they turn with the fins
    v, uv, f = [], [], []
    for side in (1, -1):
        a, c, g = grid(fin(e, side), 8, 8, e * side < 0)
        n = len(v); v += a; uv += c; f += [[n + i for i in q] for q in g]
    mesh(name, v, uv, f)

SS, LS, HS, ZS = 3.15, 1.75, .62, -.05                        # sticker: middle, length, height, level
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
bpy.ops.export_scene.gltf(filepath=OUT + '/SF_SU57_patches.glb', export_format='GLB', export_materials='PLACEHOLDER', export_yup=True, use_selection=True)
for o in made:
    ns = [p.normal for p in o.data.polygons]; c = [p.center for p in o.data.polygons]
    print(o.name, [round(x, 2) for x in o.dimensions], 'facing out', sum(n.x * q.x > 0 for n, q in zip(ns, c)) / len(ns))
