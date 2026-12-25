"""Glowing lines of the skins as thin strips on the fixed airframe -> glow_<skin>.json.   python3 glow.py <out dir>"""
import bpy, sys, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT = sys.argv[1]; sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from paint import GLOW
import geo
K, MID, LIFT, UP = 1.745, 9.2, .30, .03
bpy.ops.wm.open_mainfile(filepath=OUT + '/model.blend')
fixed = {'Body'}; V, F, own = [], [], []
for ob in bpy.data.objects:
    if ob.type != 'MESH' or ob.name.startswith(('Gear', 'Door', 'Rocket', 'Glass', 'Cockpit', 'Tank', 'Bomb')): continue
    n = len(V); V += [ob.matrix_world @ v.co for v in ob.data.vertices]; F += [[n + i for i in p.vertices] for p in ob.data.polygons]; own += [ob.name] * len(ob.data.polygons)
T = BVHTree.FromPolygons(V, F)


def place(view, a, b, e):
    if view == 'top': o, d, up = Vector((a * e * K, (MID - b) * K, 8)), Vector((0, 0, -1)), Vector((0, 0, UP))
    else:       # square on to the slanted fin, from outside
        q = geo.up_fin(b, a, 1.); r = geo.up_fin(b, a, 0.); to = lambda p: Vector((p[0] * e * K, (MID - p[1]) * K, (p[2] + LIFT) * K))
        o = to(q); d = (to(r) - o).normalized(); up = -d * UP
    p, n, i, _ = T.ray_cast(o, d)
    if p is None or own[i] not in fixed or abs(n.dot(d)) < .5: return None
    return p + up


for skin, sets in GLOW.items():
    res = {}
    for color, lines in sets.items():
        v, f = [], []
        for view, pts, w in lines:
            w *= .8
            for e in (1, -1):
                q = []
                for p, r in zip(pts, pts[1:]):
                    m = max(1, int(np.ceil(np.hypot(r[0] - p[0], r[1] - p[1]) / .16)))
                    q += [(p[0] + (r[0] - p[0]) * k / m, p[1] + (r[1] - p[1]) * k / m) for k in range(m)]
                q.append(tuple(pts[-1])); prev = None
                for i, p in enumerate(q):
                    a, b = q[max(i - 1, 0)], q[min(i + 1, len(q) - 1)]; d = np.array([b[0] - a[0], b[1] - a[1]]); d /= np.hypot(*d); h = w / 2 * (1 if 0 < i < len(q) - 1 else .25)
                    A, B = place(view, p[0] - d[1] * h, p[1] + d[0] * h, e), place(view, p[0] + d[1] * h, p[1] - d[0] * h, e)
                    cur = None
                    if A and B and (A - B).length < w * K * 2:
                        cur = len(v); v += [tuple(A), tuple(B)]
                        if prev is not None and (Vector(v[prev]) - A).length < .8:
                            quad = [prev, prev + 1, cur + 1, cur]; g = (Vector(v[prev + 1]) - Vector(v[prev])).cross(A - Vector(v[prev]))
                            f.append(quad if g.dot(Vector((0, 0, 1)) if view == 'top' else Vector((e, 0, 0))) > 0 else quad[::-1])
                    prev = cur
        res[color] = (v, f); print(skin, color, 'tris', 2 * len(f))
    json.dump(res, open(f'{OUT}/glow_{skin}.json', 'w'))
