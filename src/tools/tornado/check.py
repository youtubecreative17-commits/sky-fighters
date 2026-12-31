"""Are all faces turned outwards?  Roblox does not draw backs of faces.   python3 check.py <out dir>
Closed bodies must have a positive volume; the screens and panels of the cockpit must look at their pilot."""
import bpy, bmesh, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
bpy.ops.wm.open_mainfile(filepath=sys.argv[1] + '/model.blend')
bad = 0
for o in bpy.data.objects:
    bm = bmesh.new(); bm.from_mesh(o.data); left = set(bm.faces); n = 0
    while left:
        isle, todo = [], [left.pop()]
        while todo:
            f = todo.pop(); isle.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in left: left.discard(g); todo.append(g)
        if all(len(e.link_faces) == 2 for f in isle for e in f.edges):
            v = sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in isle) / 6; n += 1
            if v < -1e-7: bad += 1; print('INSIDE OUT', o.name, len(isle), round(v, 6), 'paint', {f[bm.faces.layers.int['paint']] for f in isle}, 'middle', [round(sum(f.calc_center_median()[i] for f in isle) / len(isle) + o.location[i], 2) for i in range(3)])
    if o.name == 'Cockpit':
        lay = bm.faces.layers.int['paint']; t = {}
        for f in bm.faces:
            if f[lay] == geo.SCREEN:
                q = (o.matrix_world @ f.calc_center_median()); s = geo.MID - q.y / 1.745; k = ('front' if s < 3.6 else 'rear', 'to the pilot' if f.normal.y < 0 else 'AWAY'); t[k] = t.get(k, 0) + 1
        print('screens', t); bad += sum(v for k, v in t.items() if k[1] == 'AWAY')
print('bad', bad)
