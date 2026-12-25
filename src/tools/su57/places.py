"""Places for the template of the game -> places.json, in studs as in the glb (x right, y up, z to the tail).   python3 places.py <out dir>
Rail / Pylon = where rocket or bomb number n leaves (rockets use the 4 places of the bays again and again, as JetParts shows them),
Hinge = [X axis, Y axis] of the Motor6D of a piece whose axis is not simply along x, y, z."""
import sys, json, math
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
import geo
K, MID, LIFT = 1.745, 11.2, .30
at = lambda x, s, z: [round(x * K, 3), round((z + LIFT) * K, 3), round((s - MID) * K, 3)]
def unit(v):
    n = math.sqrt(sum(q * q for q in v)); return [round(q / n, 4) for q in v]


o = {'Rocket': [at(q[0], q[1], q[2]) for q in geo.ROCKETS], 'Bomb': [at(x, s + 1.1, z) for x, s, z in geo.BOMBS]}
for i in range(11): o[f'Rail{i + 1}'] = o['Rocket'][i % 4]
for i in range(2): o[f'Pylon{i + 1}'] = o['Bomb'][i]
o['Nozzles'] = [at(e * geo.EX, 19.0, geo.EZ) for e in (-1, 1)]
H = {}
for e, k in (('R', 1), ('L', -1)):
    # x axis of a wing surface: along its hinge, always to the right
    for n, a, b in (('Flaperon', geo.F0, geo.F2), ('Aileron', geo.F2, geo.F2 + 1)):
        H[n + e] = [unit([b - a, k * (geo.WZ(b) - geo.WZ(a)), k * (geo.HINGE(b) - geo.HINGE(a))]), [0, 1, 0]]
    H['Levcon' + e] = [unit([geo.VX1 - geo.VX0, 0, k * (geo.VTE(geo.VX1) - geo.VTE(geo.VX0))]), [0, 1, 0]]
    H['Rudder' + e] = [unit([math.cos(geo.CANT), -k * math.sin(geo.CANT), 0]), unit([k * math.sin(geo.CANT), math.cos(geo.CANT), 0])]
o['Hinge'] = H
json.dump(o, open(sys.argv[1] + '/places.json', 'w'), indent=1); print(json.dumps(o))
