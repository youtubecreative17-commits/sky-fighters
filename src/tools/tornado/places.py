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


axis = {'Rudder': unit((0, geo.RUD1 - geo.RUD0, geo.RHINGE(geo.RUD1) - geo.RHINGE(geo.RUD0)))}      # upwards along the hinge
a = unit((geo.F1 - geo.F0, geo.WZ(geo.F1) - geo.WZ(geo.F0), geo.HINGE(geo.F1) - geo.HINGE(geo.F0)))      # to the right; game z = back = s
axis['FlaperonR'] = a; axis['FlaperonL'] = [a[0], -a[1], -a[2]]
b = bpy.data.objects['Body']; q = [b.matrix_world @ v.co for v in b.data.vertices]
mid = swap([(min(v[i] for v in q) + max(v[i] for v in q)) / 2 for i in range(3)]); print('middle of Body', mid)      # to compare with Studio
low = min((o.matrix_world @ v.co).z for o in bpy.data.objects if o.name.startswith('Gear') and o.name != 'GearWells' for v in o.data.vertices); print('wheels', round(low, 3))
z = bpy.data.objects['NozzleR']; q = [z.matrix_world @ v.co for v in z.data.vertices]; print('end of the nozzle', round(-min(v.y for v in q), 3), 'radius at the end', round(max(v.x for v in q if v.y < min(w.y for w in q) + .1) - z.location.x, 3))
# rocket 1 on the right at half sweep: its place turns with the pylon
K = 1.745; hang = lambda d: [(p - r) * K for p, r in zip(geo.swept((geo.IX, geo.IS, 0), d)[:2], (geo.IX, geo.IS))]; print('pylon moves by', hang(46), hang(67))
json.dump({'pivot': pivot, 'axis': axis}, open(OUT + '/places.json', 'w'), indent=1)
print(json.dumps({'pivot': {k: v for k, v in pivot.items() if v != [0, 0, 0]}, 'axis': axis}))
