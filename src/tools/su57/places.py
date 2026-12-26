"""Slanted hinges for the template of the game -> places.json (x right, y up, z to the tail).   python3 places.py <out dir>
Hinge = [X axis, Y axis] of the Motor6D of a piece whose axis is not simply along x, y, z."""
import sys, json, math
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
import geo
def unit(v):
    n = math.sqrt(sum(q * q for q in v)); return [round(q / n, 4) for q in v]


o = {}
H = {}
for e, k in (('R', 1), ('L', -1)):
    # x axis of a wing surface: along its hinge, always to the right
    for n, a, b in (('Flaperon', geo.F0, geo.F2), ('Aileron', geo.F2, geo.F2 + 1)):
        H[n + e] = [unit([b - a, k * (geo.WZ(b) - geo.WZ(a)), k * (geo.HINGE(b) - geo.HINGE(a))]), [0, 1, 0]]
    H['Levcon' + e] = [unit([geo.VX1 - geo.VX0, 0, k * (geo.VTE(geo.VX1) - geo.VTE(geo.VX0))]), [0, 1, 0]]
    H['Rudder' + e] = [unit([math.cos(geo.CANT), -k * math.sin(geo.CANT), 0]), unit([k * math.sin(geo.CANT), math.cos(geo.CANT), 0])]
o['Hinge'] = H
json.dump(o, open(sys.argv[1] + '/places.json', 'w'), indent=1); print(json.dumps(o))
