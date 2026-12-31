"""Typhoon: geo.py -> Blender meshes, UV, model.blend.   python3 build.py <out dir>"""
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
import numpy as np
OUT = sys.argv[1]
K = 1.745      # studs in a metre, the same as on the F/A-18
MID = 7.9      # metres from the nose tip to the middle
LIFT = -.633   # the middle of the jet is this much above the wing: so the wheels stand 4.333 studs below it, as on every jet of the game
PAINT = {'Body', 'Rudder'} | {n + e for n in ('Flaperon', 'Aileron', 'Stab', 'DoorNose', 'DoorMain') for e in 'LR'}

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
    if name == 'Cockpit': fix = set(fix)
    bad = [f for f in bm.faces if name == 'Cockpit' and f[lay] == geo.STRAP and f.normal.y < -.9 and f not in fix]
    if name == 'Cockpit':            # the instrument panel: screens and frames look at the pilot, its cover to the nose
        for f in bm.faces:
            d = MID - (f.calc_center_median().y + piv[1]) / K
            if f not in fix and 3.37 + geo.DS < d < 3.45 + geo.DS and abs(f.normal.y) > .7 and (f.normal.y > 0) != (d < 3.40 + geo.DS): bad.append(f)      # belts look forward
    if name == 'Body':               # the ducts are seen from inside
        duct = [f for f in bm.faces if f[lay] == geo.INTAKE]
        if sum(f.normal.x * f.calc_center_median().x * f.calc_area() for f in duct) > 0: bad += duct
    if name.startswith('Gear') and name != 'GearWells':      # the open dishes of the wheels
        wx = {'GearNose': (0,), 'GearMainR': (geo.MX,), 'GearMainL': (-geo.MX,)}[name]
        def off(f):
            x = f.calc_center_median().x + piv[0]; return x - min((q * K for q in wx), key=lambda q: abs(q - x))
        def shut(f):         # part of a closed body: normals_make_consistent has it right already
            seen, todo = {f}, [f]
            while todo:
                for ed in todo.pop().edges:
                    if len(ed.link_faces) != 2: return False
                    for g in ed.link_faces:
                        if g not in seen: seen.add(g); todo.append(g)
            return True
        bad = [f for f in bm.faces if f[lay] == geo.HUB and f.normal.x * off(f) < 0 and not shut(f)]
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
