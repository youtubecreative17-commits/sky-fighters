"""Repair the 'Cockpit' pieces: no face may be seen from its back (Roblox does not draw backs). Shape and UV stay.
python3 fix.py OUT.glb SU25=/path/SF_Su25.glb F22=...      -> one glb with Cockpit_SU25, Cockpit_F22 ...
Closed bodies (pilot, seat, stick): outside is outside. Open sheets (tub, panel, screens, belts): a second copy looks the other way."""
import bpy, bmesh, sys, math

def fix(bm, name):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008); bm.normal_update()
    before = {f: f.normal.copy() for f in bm.faces}
    left, closed, sheets = set(bm.faces), [], []
    while left:
        isle, todo = [], [left.pop()]
        while todo:
            f = todo.pop(); isle.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in left: left.discard(g); todo.append(g)
        (closed if all(len(e.link_faces) == 2 for f in isle for e in f.edges) else sheets).append(isle)
    bmesh.ops.recalc_face_normals(bm, faces=[f for isle in closed for f in isle])
    turned = sum(1 for isle in closed for f in isle if f.normal.dot(before[f]) < 0)
    flat = [f for isle in sheets for f in isle]
    copy = [g for g in bmesh.ops.duplicate(bm, geom=flat)['geom'] if isinstance(g, bmesh.types.BMFace)]
    bmesh.ops.reverse_faces(bm, faces=copy); bm.normal_update()
    for w in {w for f in copy for w in f.verts}: w.co += w.normal * .003      # a hair apart
    print(f'{name}: {len(bm.faces)} faces now, bodies turned {turned}, second sides added {len(copy)}')

if __name__ == '__main__':
    out, jobs = sys.argv[1], [a.split('=', 1) for a in sys.argv[2:]]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, path in jobs:
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in old]
        c = next(o for o in new if o.name.split('.')[0] == 'Cockpit')
        bm = bmesh.new(); bm.from_mesh(c.data); fix(bm, name); bm.to_mesh(c.data); bm.free()
        if 'custom_normal' in c.data.attributes: c.data.attributes.remove(c.data.attributes['custom_normal'])
        c.data.polygons.foreach_set('use_smooth', [True] * len(c.data.polygons)); c.data.set_sharp_from_angle(angle=math.radians(40))
        for o in new:
            if o is not c: bpy.data.objects.remove(o)
        c.name = 'Cockpit_' + name
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_materials='PLACEHOLDER', export_yup=True)
