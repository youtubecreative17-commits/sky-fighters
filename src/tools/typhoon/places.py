"""Hinges of the moving pieces for Studio -> places.json: studs from the middle of the jet, right = +x, up = +y, nose = -z.
python3 places.py <out dir>   """
import bpy, sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
OUT = sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=OUT + '/model.blend')
swap = lambda p: [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]            # Blender (nose +y, up +z) -> game
pivot = {o.name: swap(o.location) for o in bpy.data.objects if o.type == 'MESH'}


def unit(v):
    n = math.sqrt(sum(c * c for c in v)); return [round(c / n, 4) for c in v]


a, b = [geo.up_fin(q, geo.RHINGE(q), 0) for q in (geo.RUD0, geo.RUD1)]
axis = {'Rudder': unit((0, b[2] - a[2], b[1] - a[1]))}                                                 # upwards along the hinge
for n, x0, x1 in (('Flaperon', geo.F0, geo.F1), ('Aileron', geo.F2, geo.F3)):
    q = unit((x1 - x0, geo.WZ(x1) - geo.WZ(x0), geo.HINGE(x1) - geo.HINGE(x0)))                        # to the right; game z = back = s
    axis[n + 'R'] = q; axis[n + 'L'] = [q[0], -q[1], -q[2]]
d = geo.DROP; axis['StabR'] = unit((math.cos(d), -math.sin(d), 0)); axis['StabL'] = unit((math.cos(d), math.sin(d), 0))
b = bpy.data.objects['Body']; q = [b.matrix_world @ v.co for v in b.data.vertices]
size = lambda q: [(round(min(v[i] for v in q), 2), round(max(v[i] for v in q), 2)) for i in range(3)]
print('middle of Body', swap([(min(v[i] for v in q) + max(v[i] for v in q)) / 2 for i in range(3)]))      # to compare with Studio
low = min((o.matrix_world @ v.co).z for o in bpy.data.objects if o.name.startswith('Gear') and o.name != 'GearWells' for v in o.data.vertices); print('wheels', round(low, 3))
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type == 'MESH': print(o.name, size([o.matrix_world @ v.co for v in o.data.vertices]))
json.dump({'pivot': pivot, 'axis': axis}, open(OUT + '/places.json', 'w'), indent=1)
print(json.dumps({'pivot': {k: v for k, v in pivot.items() if v != [0, 0, 0]}, 'axis': axis}))
