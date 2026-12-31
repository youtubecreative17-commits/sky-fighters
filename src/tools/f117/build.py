"""F-117: geo.py -> Blender meshes, UV, model.blend.   python3 build.py <out dir>"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
import numpy as np
import bmesh
from mathutils import Vector
OUT = sys.argv[1]
K = 1.745      # studs in a metre
MID = 10.4     # metres from the nose tip to the middle
LIFT = 0.     # the middle of the jet is this much below the wing root, so the wheels stand as deep as on the F-16
PAINT = {'Body', 'Wings', 'DoorNoseL'} | {n + e for n in ('Flaperon', 'Aileron', 'Rudder', 'DoorMain', 'Bay') for e in 'LR'}

bpy.ops.wm.read_factory_settings(use_empty=True)
P = geo.build()
ASIS = ('Glass', 'GearWells', 'Bays', 'Cockpit', 'Body', 'DuctL', 'DuctR')       # open surfaces: geo.py itself says which side is outside
to = lambda p: (p[0] * K, (MID - p[1]) * K, (p[2] + LIFT) * K)
objs = {}
for name, p in P.items():
    me = bpy.data.meshes.new(name)
    piv = to(p.pivot)
    me.from_pydata([tuple(a - b for a, b in zip(to(v), piv)) for v in p.v], [], [q if name in ASIS else q[::-1] for q in p.f])
    at = me.attributes.new('paint', 'INT', 'FACE')
    at.data.foreach_set('value', p.m)
    me.validate()
    ob = bpy.data.objects.new(name, me)
    ob.location = piv
    bpy.context.collection.objects.link(ob)
    objs[name] = ob
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=.0006)
    bpy.ops.mesh.dissolve_degenerate(threshold=.0004)
    if name not in ASIS:
        bpy.ops.mesh.normals_make_consistent(inside=False)
    if name in ('Cockpit', 'Bays', 'Body', 'DuctL', 'DuctR'):            # closed bodies among the open surfaces: outside is outside
        bm = bmesh.from_edit_mesh(me); left = set(bm.faces); fix = []
        while left:
            isle, todo = set(), [left.pop()]
            while todo:
                f = todo.pop(); isle.add(f)
                for ed in f.edges:
                    for g in ed.link_faces:
                        if g in left: left.discard(g); todo.append(g)
            if all(len(ed.link_faces) == 2 for f in isle for ed in f.edges): fix += list(isle)
        bmesh.ops.recalc_face_normals(bm, faces=fix); bmesh.update_edit_mesh(me)
    if name == 'Cockpit':          # open pieces: panel and screens look at the pilot, the cover of the panel to the nose, belts forward, the hose outwards
        bm = bmesh.from_edit_mesh(me); lay = bm.faces.layers.int['paint']; bad = []; fix = set(fix); hose = []
        for f in bm.faces:
            if f in fix: continue
            c = f.calc_center_median(); s, x, z = MID - (c.y + piv[1]) / K, (c.x + piv[0]) / K, (c.z + piv[2]) / K - LIFT
            if 3.60 < s < 3.72 and abs(f.normal.y) > .95 and (f.normal.y > 0) != (s < 3.67): bad.append(f)
            elif f[lay] == geo.STRAP and f.normal.y < 0: bad.append(f)
            elif f[lay] == geo.DARK and 4.50 < s < 4.62 and abs(x - .05) < .09 and 1.0 < z < 1.3: hose.append(f)
        if hose:
            m = sum((f.calc_center_median() for f in hose), Vector()) / len(hose); d = Vector((.10, .06, -.24)).normalized()
            out = lambda f: (lambda q: f.normal.dot(q - d * q.dot(d)))(f.calc_center_median() - m)
            if sum(map(out, hose)) < 0: bad += hose
        print('cockpit: turned', len(bad), 'hose', len(hose)); bmesh.ops.reverse_faces(bm, faces=bad); bmesh.update_edit_mesh(me)
    if name.startswith('Gear') and name != 'GearWells':      # the open dishes of the wheels
        bm = bmesh.from_edit_mesh(me); lay = bm.faces.layers.int['paint']; wx = 0 if name == 'GearNose' else 2.28 * K * (1 if name[-1] == 'R' else -1)
        bad = [f for f in bm.faces if f[lay] == geo.HUB and f.normal.x * (f.calc_center_median().x + piv[0] - wx) < 0]
        bmesh.ops.reverse_faces(bm, faces=bad); bmesh.update_edit_mesh(me)
    bpy.ops.mesh.quads_convert_to_tris(quad_method='SHORTEST_DIAGONAL')
    bpy.ops.object.mode_set(mode='OBJECT')
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(1.2 if name in PAINT | {'Bays'} else 40))      # flat facets with hard edges
# one UV map for everything that is painted, one for the rest
for key, names in (('Paint', PAINT), ('Detail', set(P) - PAINT - {'Glass'})):
    bpy.ops.object.select_all(action='DESELECT')
    for n in names:
        objs[n].select_set(True)
        objs[n].data.uv_layers.new(name='UV')
    bpy.context.view_layer.objects.active = objs[sorted(names)[0]]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=.0015, area_weight=.3, correct_aspect=False, scale_to_bounds=False)
    if key == 'Detail':
        # small parts that are seen from close by get more of the picture
        pass
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, margin=.002, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    m = bpy.data.materials.new(key)
    for n in names:
        objs[n].data.materials.append(m)
objs['Glass'].data.materials.append(bpy.data.materials.new('Glass'))
tot = 0
for n, o in objs.items():
    t = len(o.data.polygons)
    tot += t
    print(f'{n:12s} tris {t:5d}  size', [round(d, 2) for d in o.dimensions])
print('ALL', tot)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'model.blend'))
