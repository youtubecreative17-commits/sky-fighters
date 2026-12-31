"""Is every face of the cockpit seen from its front? Roblox does not draw backs.   python3 check_cockpit.py <out dir>
Rays go from the eye of the pilot and from points outside; a hit on the back of a face is a mistake."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
K = 1.745
bpy.ops.wm.open_mainfile(filepath=sys.argv[1] + '/model.blend')
o = bpy.data.objects['Cockpit']; me = o.data
at = me.attributes['paint'].data
V = [o.matrix_world @ v.co for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]
t = BVHTree.FromPolygons(V, F)
to = lambda x, s, z: Vector((x * K, (geo.MID - s) * K, (z + geo.LIFT) * K))
eye = to(0, geo.EYE[0] - .16, geo.EYE[1])
names = {v: k for k, v in vars(geo).items() if k.isupper() and isinstance(v, int) and v < 17 and k not in 'GQ'}
def test(p, dirs):
    n, bad, seen = 0, {}, {}
    for d in dirs:
        h = t.ray_cast(p, d)
        if h[0] is None: continue
        k = names[at[h[2]].value]; n += 1; seen[k] = seen.get(k, 0) + 1
        if d.dot(h[1]) > 0: bad[k] = bad.get(k, 0) + 1
    return n, bad, seen
sph = []
for i in range(6000):
    z = 1 - 2 * (i + .5) / 6000; a = i * 2.39996; r = math.sqrt(1 - z * z); sph.append(Vector((r * math.cos(a), r * math.sin(a), z)))
print('from the eye', *test(eye, sph))
c = to(0, 4.9, .9)
for n, p in {'left': (-3, 4.6, 2), 'right': (3, 4.6, 2), 'front': (.4, 1.5, 2.2), 'above': (0, 4.7, 5), 'back': (1.0, 6.5, 2.4)}.items():
    p = to(*p); d0 = c - p
    print(n, *test(p, [(d0.normalized() + q * .35).normalized() for q in sph]))
for k in ('SCREEN',):      # screens look back at the pilot
    print(k, 'normal . direction to the eye', sorted({round((eye - o.matrix_world @ p.center).normalized().dot(p.normal), 2) for p in me.polygons if names[at[p.index].value] == k}))
hel = [p for p in me.polygons if names[at[p.index].value] == 'HELMET']; m = sum((p.center for p in hel), Vector()) / len(hel)
print('helmet faces outward', sum((p.center - m).dot(p.normal) > 0 for p in hel), 'of', len(hel))
