"""Hinges for the template of the game -> places.json (studs; x right, y up, z to the tail, from the middle of the jet).
python3 places.py <out dir>     Hinge = [place, X axis, Y axis] of the Motor6D of each moving piece."""
import sys, json, math
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
import bpy
import geo


def unit(v):
    n = math.sqrt(sum(q * q for q in v)); return [round(q / n, 4) for q in v]


bpy.ops.wm.open_mainfile(filepath=sys.argv[1] + '/model.blend')
H, at = {}, {}
for ob in bpy.data.objects:
    if ob.type != 'MESH': continue
    x, y, z = ob.matrix_world.translation
    at[ob.name] = [round(x, 3), round(z, 3), round(-y, 3)]
for e, k in (('R', 1), ('L', -1)):
    for n, a, b in (('Flaperon', geo.F0, geo.F1), ('Aileron', geo.F2, geo.F3)):   # X axis along the hinge, always to the right
        H[n + e] = [at[n + e], unit([b - a, k * (geo.WZ(b) - geo.WZ(a)), k * (geo.HINGE(b) - geo.HINGE(a))]), [0, 1, 0]]
    # the hinge line of the rudder leans out with the fin and back
    p = [geo.up_fin(h, geo.RH(h), 0) for h in (.44, 1.68)]
    a, b = p
    up = unit([k * (b[0] - a[0]), b[2] - a[2], b[1] - a[1]])     # geo: x, back, up
    c = unit([up[1], -up[0], 0])
    H['Rudder' + e] = [at['Rudder' + e], c, up]
    for n in ('Stab', 'GearMain'): H[n + e] = [at[n + e], [1, 0, 0], [0, 1, 0]]
H['GearNose'] = [at['GearNose'], [1, 0, 0], [0, 1, 0]]
json.dump(dict(Hinge=H, At=at), open(sys.argv[1] + '/places.json', 'w'), indent=1)
for n in H: print(n, H[n])
print(at)
