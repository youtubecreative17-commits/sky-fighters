"""Are all faces turned outwards?  Roblox does not draw backs of faces.   python3 check.py <out dir>      Must say `bad 0`.
Closed bodies: positive volume.  Open surfaces: the front is the side from which one can look further.  Screens look at the pilot."""
import bpy, bmesh, sys, os, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
bpy.ops.wm.open_mainfile(filepath=sys.argv[1] + '/model.blend')
objs = [o for o in bpy.data.objects if o.type == 'MESH']; vv, ff = [], []
for o in objs:
    if o.name.startswith(('Glass', 'Rocket', 'Bomb', 'Door')): continue
    k = len(vv); vv += [v.co + o.location for v in o.data.vertices]; ff += [tuple(i + k for i in q.vertices) for q in o.data.polygons]
tree = BVHTree.FromPolygons(vv, ff); rnd = random.Random(4); bad = 0
dirs = [Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized() for _ in range(32)]


def sight(p, n, up):
    s = 0
    for d in dirs:
        d = d if d.dot(n) > 0 else -d
        if up and d.z < .25: continue
        h = tree.ray_cast(p + n * .012, d, 30)[3]; s += 30 if h is None else h
    return s


for o in objs:
    bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.faces.layers.int['paint']; left = set(bm.faces)
    kind = lambda f: f[lay] in (geo.INTAKE, geo.HUB)
    while left:
        f0 = left.pop(); isle, todo = [], [f0]
        while todo:
            f = todo.pop(); isle.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in left and kind(g) == kind(f0): left.discard(g); todo.append(g)
        own = set(isle); mid = [round(sum(f.calc_center_median()[i] for f in isle) / len(isle) + o.location[i], 2) for i in range(3)]
        what = (o.name, len(isle), 'paint', {f[lay] for f in isle}, 'middle', mid)
        if all(len(e.link_faces) == 2 and own.issuperset(e.link_faces) for f in isle for e in f.edges):
            c = Vector(isle[0].verts[0].co); v = sum((f.verts[0].co - c).dot((f.verts[1].co - c).cross(f.verts[2].co - c)) for f in isle) / 6
            if v < -1e-7: bad += 1; print('INSIDE OUT', round(v, 6), *what)
        elif o.name != 'Glass' and not (o.name == 'Body' and len(isle) > 6000):
            vote = tot = 0
            for f in rnd.sample(isle, min(60, len(isle))):
                c = f.calc_center_median() + o.location; a, b = sight(c, f.normal, o.name == 'Cockpit'), sight(c, -f.normal, o.name == 'Cockpit'); vote += (a - b) * f.calc_area(); tot += (a + b) * f.calc_area()
            c = sum((f.calc_center_median() for f in isle), Vector()) / len(isle); v = sum((f.verts[0].co - c).dot((f.verts[1].co - c).cross(f.verts[2].co - c)) for f in isle) / 6
            if abs(vote) < .07 * tot and v > 1e-5: continue                    # the hole lies inside another piece
            if {f[lay] for f in isle} == {geo.STRAP} and all(f.normal.y > 0 for f in isle): continue      # the belts lie on the pilot
            if vote < 0: bad += 1; print('OPEN, WRONG SIDE', round(vote / max(tot, 1e-9), 2), *what)
    if o.name == 'Cockpit':
        n = [f.normal.y < 0 for f in bm.faces if f[lay] == geo.SCREEN]; print('screens to the pilot', sum(n), 'away', len(n) - sum(n)); bad += len(n) - sum(n)
print('bad', bad)
