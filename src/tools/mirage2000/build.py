"""Mirage 2000: geo.py -> Blender meshes, UV, model.blend.   python3 build.py <out dir>"""
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
import numpy as np
OUT = sys.argv[1]
K = 1.745      # studs in a metre, the same as on the F/A-18
MID, LIFT = geo.MID, geo.LIFT
PAINT = {'Body', 'Rudder', 'Tank'} | {n + e for n in ('Flaperon', 'Aileron', 'DoorNose', 'DoorMain') for e in 'LR'}

ASIS = ('Glass', 'GearWells', 'Cockpit')       # open surfaces: geo.py itself says which side is outside

bpy.ops.wm.read_factory_settings(use_empty=True)
P = geo.build()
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
    bm = bmesh.from_edit_mesh(me); lay = bm.faces.layers.int['paint']
    if name == 'Cockpit':            # closed bodies among the open surfaces: outside is outside
        left, fix = set(bm.faces), []
        while left:
            isle, todo = set(), [left.pop()]
            while todo:
                f = todo.pop(); isle.add(f)
                for ed in f.edges:
                    for g in ed.link_faces:
                        if g in left: left.discard(g); todo.append(g)
            if all(len(ed.link_faces) == 2 for f in isle for ed in f.edges): fix += list(isle)
        bmesh.ops.recalc_face_normals(bm, faces=fix)
    # open surfaces get their side here, not from the order of the points: Roblox shows a face from one side only
    bad = []
    place = lambda f: (lambda c: ((c.x + piv[0]) / K, MID - (c.y + piv[1]) / K, (c.z + piv[2]) / K - LIFT))(f.calc_center_median())
    if name == 'Cockpit':            # everything looks at the eye of the pilot, only the back of the instrument panel looks to the nose
        eye = to((0, geo.EYE[0], geo.EYE[1])); fix = set(fix)
        for f in bm.faces:
            if f in fix: continue
            c = f.calc_center_median(); d = sum(n_ * (e_ - c_ - p_) for n_, e_, c_, p_ in zip(f.normal, eye, c, piv)); s = place(f)[1]
            if geo.PANEL - .05 < s < geo.PANEL and abs(f.normal.y) > .7: d = f.normal.y
            if d < 0: bad.append(f)
    if name == 'Glass':
        for f in bm.faces:
            x, s, z = place(f); w, tp = geo.table(geo.CANOPY, s)
            if abs(x) < .08 and z < tp - .10 and 4.0 < s < 4.2: d = f.normal.y * (1 if s < 4.101 else -1)      # the pane of the sight
            else: d = f.normal.x * x + f.normal.z * (z - .75)
            if d < 0: bad.append(f)
    if name == 'GearWells': bad = [f for f in bm.faces if f.normal.z > 0]
    if name == 'Body':               # the ducts are seen from inside
        for e in (1, -1):
            duct = [f for f in bm.faces if f[lay] == geo.INTAKE and f.calc_center_median().x * e > 0]
            if sum(f.normal.x * (f.calc_center_median().x - e * .80 * K) * f.calc_area() for f in duct) > 0: bad += duct
    if name.startswith('Gear') and name != 'GearWells':      # the open dishes of the wheels
        wx = {'GearNose': (.135, -.135), 'GearMainR': (1.70,), 'GearMainL': (-1.70,)}[name]
        def off(f):
            x = f.calc_center_median().x + piv[0]; return x - min((q * K for q in wx), key=lambda q: abs(q - x))
        bad = [f for f in bm.faces if f[lay] == geo.HUB and f.normal.x * off(f) < 0]
    bmesh.ops.reverse_faces(bm, faces=bad); bmesh.update_edit_mesh(me)
    bpy.ops.mesh.quads_convert_to_tris(quad_method='SHORTEST_DIAGONAL')
    bpy.ops.object.mode_set(mode='OBJECT')
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(40))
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
