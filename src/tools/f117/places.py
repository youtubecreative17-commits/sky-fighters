"""Hinges of the moving pieces for Studio -> places.json: studs from the middle of the jet, right = +x, up = +y, nose = -z.
python3 places.py <out dir>   (zero of the glb is 0.93 below the middle: build_in_studio.luau takes that off)"""
import bpy, sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
OUT = sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=OUT + '/model.blend')
swap = lambda p: [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]            # Blender (nose +y, up +z) -> game
pivot = {o.name: swap(o.location) for o in bpy.data.objects if o.type == 'MESH'}


def unit(v):
    n = math.sqrt(sum(c * c for c in v)); return [round(c / n, 4) for c in v]


axis = {}
line = lambda n, x0, x1: axis.__setitem__(n + 'R', unit((x1 - x0, geo.WZ(x1) - geo.WZ(x0), geo.HINGE(x1) - geo.HINGE(x0))))     # to the right; game z = back = s
line('Flaperon', geo.F0, geo.F1); line('Aileron', geo.F2, geo.F3)
for n in ('Flaperon', 'Aileron'): a = axis[n + 'R']; axis[n + 'L'] = [a[0], -a[1], -a[2]]
p, q = (geo.up_fin(r, geo.RH(r), 0) for r in (geo.R0, geo.R1))
r = unit((q[0] - p[0], q[2] - p[2], q[1] - p[1])); axis['RudderR'] = r; axis['RudderL'] = [-r[0], r[1], r[2]]      # upwards, leaning outwards
b = [o for o in bpy.data.objects if o.name == 'Body'][0]; v = [b.matrix_world @ q.co for q in b.data.vertices]
print('BODY', swap([(min(q[i] for q in v) + max(q[i] for q in v)) / 2 for i in range(3)]))      # for build_in_studio.luau
json.dump({'pivot': pivot, 'axis': axis}, open(OUT + '/places.json', 'w'), indent=1)
for k in sorted(pivot): print(k, pivot[k], axis.get(k, ''))
