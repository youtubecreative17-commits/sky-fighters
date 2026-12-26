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
a = unit((geo.F1 - geo.F0, geo.WZ(geo.F1) - geo.WZ(geo.F0), geo.HINGE(geo.F1) - geo.HINGE(geo.F0)))     # to the right; game z = back = s
axis['FlaperonR'] = a; axis['FlaperonL'] = [a[0], -a[1], -a[2]]
p, q = (geo.up_fin(r, geo.FHI(r), 0) for r in (geo.R0, geo.R1))
r = unit((q[0] - p[0], q[2] - p[2], q[1] - p[1])); axis['RudderR'] = r; axis['RudderL'] = [-r[0], r[1], r[2]]      # upwards, leaning outwards
json.dump({'pivot': pivot, 'axis': axis}, open(OUT + '/places.json', 'w'), indent=1)
print(json.dumps({'pivot': pivot, 'axis': axis}))
