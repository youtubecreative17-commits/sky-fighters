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


axis = {'Rudder': [0, 1, 0]}                                                 # the hinge of the rudder stands upright
for n, x0, x1 in (('Aileron', geo.F2, geo.F3), ('Flaperon', geo.F0, geo.F1)):      # to the right; game z = back = s
    a = unit((x1 - x0, geo.WZ(x1) - geo.WZ(x0), geo.HINGE(x1) - geo.HINGE(x0)))
    axis[n + 'R'] = a; axis[n + 'L'] = [a[0], -a[1], -a[2]]
a = unit((1.8, 1.8 * math.tan(geo.RISE), geo.SH(2.3) - geo.SH(.5))); axis['StabR'] = a; axis['StabL'] = [a[0], -a[1], -a[2]]      # elevators
b = bpy.data.objects['Body']; q = [b.matrix_world @ v.co for v in b.data.vertices]
mid = swap([(min(v[i] for v in q) + max(v[i] for v in q)) / 2 for i in range(3)]); print('middle of Body', mid)      # to compare with Studio
json.dump({'pivot': pivot, 'axis': axis}, open(OUT + '/places.json', 'w'), indent=1)
print(json.dumps({'pivot': pivot, 'axis': axis}))
