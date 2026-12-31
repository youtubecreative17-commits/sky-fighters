"""F-4E: geo.py -> Blender meshes, UV, model.blend.   python3 build.py <out dir>"""
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
import numpy as np
OUT = sys.argv[1]
K = 1.745      # studs in a metre, the same as on the F/A-18
MID = 9.5      # metres from the nose tip to the middle
LIFT = -.39     # the middle of the jet is this much above the wing, so the wheels stand as deep as on the other planes
PAINT = {'Body', 'Rudder'} | {n + e for n in ('Flaperon', 'Aileron', 'Stab', 'Tank', 'DoorNose', 'DoorMain') for e in 'LR'}

bpy.ops.wm.read_factory_settings(use_empty=True)
P = geo.build()
to = lambda p: (p[0] * K, (MID - p[1]) * K, (p[2] + LIFT) * K)
objs = {}
for name, p in P.items():
    me = bpy.data.meshes.new(name)
    piv = to(p.pivot)
    me.from_pydata([tuple(a - b for a, b in zip(to(v), piv)) for v in p.v], [], [q[::-1] for q in p.f])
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
    if name not in ('Glass', 'GearWells', 'Cockpit'):
        bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.mesh.quads_convert_to_tris(quad_method='SHORTEST_DIAGONAL')
    bpy.ops.object.mode_set(mode='OBJECT')
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(40))
# Roblox draws only the front of a face.  Closed bodies: outside is outside.  Open surfaces (ducts, dishes of the wheels, tub, glass, wells):
# the front is the side from which one can look further.
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import random
vv, ff = [], []
for n, o in objs.items():
    if n.startswith(('Glass', 'Rocket', 'Bomb', 'GearWells', 'Door')): continue
    k = len(vv); vv += [v.co + o.location for v in o.data.vertices]; ff += [tuple(i + k for i in q.vertices) for q in o.data.polygons]
tree = BVHTree.FromPolygons(vv, ff); rnd = random.Random(4)
dirs = [Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized() for _ in range(32)]


def sight(p, n, up):
    """up = only look upwards: the pit is seen from above"""
    s = 0
    for d in dirs:
        d = d if d.dot(n) > 0 else -d
        if up and d.z < .25: continue
        h = tree.ray_cast(p + n * .012, d, 30)[3]; s += 30 if h is None else h
    return s


for name, o in objs.items():
    if name.startswith(('Rocket', 'Bomb')): continue
    bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.faces.layers.int['paint']; left, turned = set(bm.faces), 0
    kind = lambda f: f[lay] in (geo.INTAKE, geo.HUB)
    while left:
        f0 = left.pop(); isle, todo = [], [f0]
        while todo:
            f = todo.pop(); isle.append(f)
            for ed in f.edges:
                for g in ed.link_faces:
                    if g in left and kind(g) == kind(f0): left.discard(g); todo.append(g)
        own = set(isle)
        if all(len(ed.link_faces) == 2 and own.issuperset(ed.link_faces) for f in isle for ed in f.edges):
            bmesh.ops.recalc_face_normals(bm, faces=isle); continue
        if name == 'Body' and len(isle) > 6000: continue                 # the skin itself
        bmesh.ops.recalc_face_normals(bm, faces=isle)
        vote = 0
        for f in rnd.sample(isle, min(60, len(isle))):
            c = f.calc_center_median() + o.location; vote += (sight(c, f.normal, name == 'Cockpit') - sight(c, -f.normal, name == 'Cockpit')) * f.calc_area()
        if vote < 0: bmesh.ops.reverse_faces(bm, faces=isle); turned += 1
    if turned: print(name, 'open surfaces turned', turned)
    bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=math.radians(40))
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
