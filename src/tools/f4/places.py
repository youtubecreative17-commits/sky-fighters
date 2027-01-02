"""Hinges of the moving pieces for Studio -> places.json: studs from the middle of the jet, right = +x, up = +y, nose = -z.
python3 places.py <out dir>   """
import bpy, sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
OUT = sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=OUT + '/model.blend')
swap = lambda p: [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]            # Blender (nose +y, up +z) -> game
ob = [o for o in bpy.data.objects if o.type == 'MESH']
pivot = {o.name: swap(o.location) for o in ob}
pts = lambda o: [o.matrix_world @ v.co for v in o.data.vertices]
def unit(v): n = math.sqrt(sum(c * c for c in v)); return [round(c / n, 4) for c in v]
axis = {'Rudder': unit((0, geo.RUD1 - geo.RUD0, geo.RHINGE(geo.RUD1) - geo.RHINGE(geo.RUD0)))}      # upwards along the hinge
for n, a, b in (('Flaperon', geo.F0, geo.F1), ('Aileron', geo.F2, geo.F3)):      # to the right; game z = back = s
    r = unit((b - a, geo.WZ(b) - geo.WZ(a), geo.HINGE(b) - geo.HINGE(a))); axis[n + 'R'] = r; axis[n + 'L'] = [r[0], -r[1], -r[2]]
q = pts(bpy.data.objects['Body']); print('middle of Body', swap([(min(v[i] for v in q) + max(v[i] for v in q)) / 2 for i in range(3)]))      # to compare with Studio
print('wheels', round(min(v.z for o in ob if o.name.startswith('Gear') and o.name != 'GearWells' for v in pts(o)), 3))
print('end of the nozzle', round(-min(v.y for v in pts(bpy.data.objects['NozzleR'])), 3))
for n in ('Rocket1', 'Rocket3', 'Rocket5', 'Rocket7', 'Bomb1', 'Glass', 'StabR', 'Body'):
    q = pts(bpy.data.objects[n]); print(n, swap([min(v[i] for v in q) for i in range(3)]), swap([max(v[i] for v in q) for i in range(3)]))
json.dump({'pivot': pivot, 'axis': axis}, open(OUT + '/places.json', 'w'), indent=1)
print(json.dumps({'pivot': {k: v for k, v in pivot.items() if v != [0, 0, 0]}, 'axis': axis}))
