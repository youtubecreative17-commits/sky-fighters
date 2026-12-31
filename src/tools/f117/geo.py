"""Shape of the F-117 in metres: x = right wing, s = distance back from the nose tip, z = up (0 = the sharp edge all around).
Measured on the drawing of the real jet (aerospaceweb.org, f117_schem_01.gif; 20.09 x 13.2 x 3.78 m) and compared with the photos there.
The body is made of FLAT facets: facet() fills a flat outline, also one with holes (windows, intakes, weapon bays).
Tools (Part, missile, wheel...) come from the F-16, the pilot from the F/A-18; build.py turns the pieces into meshes."""
import math, os, importlib.util, bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon


def _load(name, *path):
    s = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', *path))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


g18 = _load('geo18', 'fa18', 'geo.py'); g16 = g18.g16
Part, missile, wheel, plate, cross = g16.Part, g16.missile, g16.wheel, g16.plate if hasattr(g16, 'plate') else g18.plate, g16.cross
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
BOMB, BAND, BAY, TILE = 17, 18, 19, 20
EX, EZ = 1.3, .15       # middle of the exhaust (fa18/paint.py asks for it)
G = -1.95            # the ground under the wheels
LENGTH, SPAN = 20.09, 13.2
sin, cos, pi, tan = math.sin, math.cos, math.pi, math.tan
lerp = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
mx = lambda p: (-p[0], p[1], p[2])

# ---- corners of the facets, right half ----
SW = 2.385                                  # sweep of the edge: 67.5 degrees
A = (0, 4.58, 2.04)                         # top of the cabin
N1 = (0, 2.44, .66)
C1, C2 = (.36, 3.22, 1.13), (.57, 3.47, .88)      # lower corners of the wind screen
D1 = lerp(A, (1.12, 8.70, 1.36), .575)                      # rear end of the cabin side
Q1, Q2, Q3 = (1.12, 8.70, 1.36), (1.86, 8.09, .98), (1.80, 11.35, .92)
R = (0, 13.30, 1.00)                        # here the ridge bends down
XC, LC = (2.42, 14.20, .27), (.30, 16.30, .30)    # upper lip of the exhaust
TE_ = (0, 17.40, .20)                       # end of the tail
edge = lambda s, d=0., z=0.: (s / SW - d, s, z)
LEP = [(0, 0, 0)] + [edge(s) for s in (1.66, 2.73, 4.10, 5.70, 6.75)]
BP = [None, edge(1.66, .17, .055), edge(2.73, .22, .085), edge(4.10, .25, .11), edge(5.70, .28, .14), edge(6.90, .34, .17)]     # foot of the facets
E1, E3 = (2.78, 8.98, .20), (2.83, 11.00, .165)
LO = (2.43, 14.64, .12)                     # lower lip of the exhaust, outer and inner corner
LT = (0, 17.10, .135)
V0, V1, V2, V3 = (0, 5.0, -.42), (1.93, 8.26, -.42), (1.93, 11.95, -.42), (0, 11.95, -.42)      # flat belly
EB, E3B = (2.83, 9.0, -.13), (2.83, 12.0, -.12)
BX0, BX1, MAIN, BTOP = .05, .88, (6.56, 11.20), .30         # weapon bays, across and along; their roof


def normal(P):
    n = [0, 0, 0]
    for a, b in zip(P, P[1:] + P[:1]):
        n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
    L = math.sqrt(sum(c * c for c in n)); return [c / L for c in n]


def solve(P, x=None, s=None, z=None):
    """the missing number of a place in the plane of three points"""
    n = normal(list(P[:3])); d = sum(a * b for a, b in zip(n, P[0]))
    if z is None: return (x, s, (d - n[0] * x - n[1] * s) / n[2])
    if x is None: return ((d - n[1] * s - n[2] * z) / n[0], s, z)
    return (x, (d - n[0] * x - n[2] * z) / n[1], z)


# the side facet with the intake is one flat piece: its other corners follow from three
HP = (BP[3], BP[5], Q2)
TI = solve(HP, 1.03, 5.22)
BP[4] = solve(HP, BP[4][0], BP[4][1])
INT = [solve(HP, *q) for q in ((1.45, 4.45), (2.00, 5.50), (1.61, 6.10), (1.07, 5.14))]         # opening: lower front, lower rear, upper rear, upper front
_c = lambda x, t: tuple(lerp(lerp((0, 3.22, 1.13), A, t), (1, *lerp((0, 3.22, 1.13), A, t)[1:]), x))
WF = [_c(-.27, .10), _c(.27, .10), _c(.055, .80), _c(-.055, .80)]                                          # front pane
_b = lambda a, b, c: tuple(a * p + b * q + c * r for p, q, r in zip(A, C1, C2))
WQ = [_b(.12, .74, .14), _b(.12, .14, .74), _b(.76, .06, .18), _b(.80, .11, .09)]                              # narrow pane beside it
WS = [solve((A, C2, D1), None, *q) for q in ((3.84, 1.17), (5.16, 1.43), (5.16, 1.72), (4.52, 1.80))]                  # side pane
TUR = [(x, 2.44 + (3.22 - 2.44) * t, N1[2] + (C1[2] - N1[2]) * t) for x, t in ((-.12, .50), (.12, .50), (.215, .74), (.12, .92), (-.12, .92), (-.215, .74))]      # eye of the sights


def facet(part, out, m=SKIN, holes=(), mid=None, inward=False):
    """flat piece; holes = outlines inside it. It looks away from the middle of the jet (build.py mirrors s, so the order is turned here)"""
    loops = [[Vector(p) for p in q] for q in (out, *holes)]; v = [tuple(p) for q in loops for p in q]
    c = [sum(p[k] for p in out) / len(out) for k in range(3)]; mid = mid or (0, c[1], .10)
    n = normal(list(out)); f = []
    want = sum(n[k] * (c[k] - mid[k]) for k in range(3)) > 0; want = want != inward
    n = n if want else [-q for q in n]                         # n = the side to be seen
    for t in tessellate_polygon(loops):
        q = cross([v[t[1]][k] - v[t[0]][k] for k in range(3)], [v[t[2]][k] - v[t[0]][k] for k in range(3)])
        f.append(tuple(t) if sum(a * b for a, b in zip(q, n)) < 0 else tuple(reversed(t)))
    part.add(v, f, m)


def both(part, out, m=SKIN, holes=(), **k):
    facet(part, out, m, holes, **k); facet(part, [mx(p) for p in out], m, [[mx(p) for p in h] for h in holes], **k)


def walls(part, a, b, m, mid):
    """strip between two outlines, looks to mid"""
    n = len(a)
    for i in range(n): facet(part, [a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], m, mid=mid, inward=True)


def sink(P, d, n=None):
    """outline moved into the jet by d"""
    n = n or normal(list(P)); c = [sum(p[k] for p in P) / len(P) for k in range(3)]
    if sum(n[k] * (c[k] - (0, c[1], .1)[k]) for k in range(3)) > 0: n = [-q for q in n]
    return [tuple(p[k] + n[k] * d for k in range(3)) for p in P]


# ---- wing: flat strips along the span ----
LE = lambda x: SW * x
TIP, KNEE = 6.60, 5.88
TE = lambda x: 13.67 + 1.124 * (x - 2.65) if x < KNEE else 17.30 - 1.04 * (x - KNEE)
HINGE = lambda x: 12.60 + 1.444 * (x - 3.0)
WZ = lambda x: 0.
F0, F1, F2, F3 = 2.90, 4.24, 4.250, 5.70
TH = lambda x: .185 + (.055 - .185) * (x - 2.83) / (KNEE - 2.83) if x < KNEE else .055 - .042 * (x - KNEE) / (TIP - KNEE)
PROF = [(0, .02), (.09, .46), (.34, 1.), (.62, .74), (1, .05)]


def prof(c):
    for a, b in zip(PROF, PROF[1:]):
        if c <= b[0] + 1e-9: return a[1] + (b[1] - a[1]) * (c - a[0]) / (b[0] - a[0])


def fsurf(part, st, c0, c1, put, th, low=.66, m=SKIN):
    """wing-like solid of flat strips; st = (span, front, back); c0, c1 = part of the chord at every station; th = half thickness"""
    rings = []
    inner = [c for c, _ in PROF if max(c0) + .004 < c < min(c1) - .004]
    for (x, a, b), p, q in zip(st, c0, c1):
        cc = [p] + inner + [q]; t = th(x)
        rings.append([put(x, a + (b - a) * c, prof(c) * t) for c in cc] + [put(x, a + (b - a) * c, -prof(c) * t * low) for c in reversed(cc)])
    part.loft(rings, m, True, True)


def wing(part, fl, al):
    put = lambda x, s, h: (x, s, h); full = lambda x: (x, LE(x), TE(x)); cut = lambda x: (HINGE(x) - LE(x)) / (TE(x) - LE(x)); g = .012
    def go(p, xs, a, b): fsurf(p, [full(x) for x in xs], [a(x) for x in xs], [b(x) for x in xs], put, TH)
    one, nul = lambda x: 1., lambda x: 0.
    go(part, (2.62, F0 - g), nul, one); go(part, (F0 - g, F3 + g), nul, cut)
    go(part, (F3 + g, KNEE), nul, one); go(part, (KNEE, TIP), nul, one)
    go(fl, (F0, F1), lambda x: cut(x) + .004, one); go(al, (F2, F3), lambda x: cut(x) + .006, one)


# ---- tail: two slanted fins, their upper part turns as a whole ----
CANT = math.radians(40.6)
FX, FZ, FH = .40, .62, 2.04
up_fin = lambda h, s, t: (FX + h * sin(CANT) + t * cos(CANT), s, FZ + h * cos(CANT) - t * sin(CANT))
FLE = lambda h: 14.20 + 2.23 * h
FTE = lambda h: 17.84 + 1.083 * h
R0, R1 = .36, FH
RH = lambda h: 16.9 + 1.0 * h                 # its axle
FT = lambda h: .085 - .030 * h
CREW = (.27, .47)
ROCKETS = [(.245, 7.05, .125, 2.90, .064, 'heat'), (.70, 7.05, .125, 2.90, .064, 'heat')]
ROCKETS += [(-q[0],) + q[1:] for q in ROCKETS]
BOMBS = [(.47, 6.86, -.115), (-.47, 6.86, -.115)]


def bomb(p, x, s, z, L=3.95, r=.165):
    """big laser-guided bomb"""
    at = lambda t: (x, s + t, z)
    p.spin(at(0), at(.52), [(0, .045), (.04, .062), (.30, .066), (.32, .085), (.75, .092), (1, .115)], METAL, 8)
    p.ball((x, s + .02, z), (.052, .05, .052), VISOR, 6, 4)
    p.spin(at(.52), at(3.30), [(0, .115), (.05, .145), (.12, r), (.88, r), (1, .125)], BOMB, 12)
    for a in (.70, .82): p.spin(at(a), at(a + .05), [(0, .150 + (a - .7) * .1), (1, .155 + (a - .7) * .1)], BAND, 12, False)
    p.spin(at(3.28), at(L), [(0, .118), (.3, .125), (1, .125)], METAL, 10); p.tube(at(L - .004), at(L + .01), .09, .08, DARK, 8)
    for q in range(4):
        w = pi / 4 + q * pi / 2; d = (cos(w), sin(w)); n = (-d[1] * .009, d[0] * .009)
        for (s0, s1, s2, s3), r0, r1 in (((.10, .40, .40, .26), .06, .25), ((3.18, 3.93, 3.93, 3.52), .11, .335)):
            v = [(x + d[0] * a + e * n[0], s + b, z + d[1] * a + e * n[1]) for e in (1, -1) for a, b in ((r0, s0), (r0, s1), (r1, s2), (r1, s3))]
            p.add(v, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], METAL)
    for t in (1.45, 2.15): p.box(x - .02, x + .02, s + t - .04, s + t + .04, z + r - .01, z + r + .05, STEEL)


def bays(w):
    s0, s1 = MAIN; ss = [s0 + (s1 - s0) * i / 10 for i in range(11)]; zb = V0[2]; mid = ((BX0 + BX1) / 2, sum(MAIN) / 2, -.05)
    two = lambda P: facet(w, P, BAY, mid=mid, inward=True)
    for x in (BX0, BX1): two([(x, s0, zb), (x, s1, zb), (x, s1, BTOP), (x, s0, BTOP)])
    two([(BX0, s0, BTOP), (BX1, s0, BTOP), (BX1, s1, BTOP), (BX0, s1, BTOP)])
    for s in (s0, s1): two([(BX0, s, zb), (BX1, s, zb), (BX1, s, BTOP), (BX0, s, BTOP)])
    for i in range(1, 10):
        for x0, x1 in ((BX0, BX0 + .035), (BX1 - .035, BX1)): w.box(x0, x1, ss[i] - .02, ss[i] + .02, zb + .03, BTOP, BAY)
        w.box(BX0 + .035, BX1 - .035, ss[i] - .02, ss[i] + .02, BTOP - .045, BTOP, BAY)
    for x, r, m, z in ((BX0 + .045, .013, STEEL, -.02), (BX0 + .05, .017, SEEKER, -.10), (BX1 - .045, .013, STEEL, -.02), (BX1 - .05, .017, SEEKER, -.10), (BX1 - .045, .010, DARK, -.18), (.36, .012, DARK, BTOP - .055), (.58, .012, STEEL, BTOP - .055)):
        w.tube((x, s0 + .05, z), (x, s1 - .05, z), r, r, m, 3)
    x, s, z = BOMBS[0]
    w.box(x - .055, x + .055, 7.75, 9.65, z + .20, BTOP - .02, STEEL, .75, .1)              # rack of the bomb with four arms
    for q in (7.95, 9.35):
        for e in (1, -1): w.tube((x, q, z + .235), (x + e * .13, q, z + .155), .016, .013, WHITE, 4)
    for x, s, z, L, r, _ in ROCKETS[:2]:
        w.box(x - .035, x + .035, s + .5, s + 2.5, z + r + .010, z + r + .075, STEEL, .8, .06)
        for q in (.75, 2.15): w.box(x - .05, x + .05, s + q - .07, s + q + .07, z + r + .05, BTOP - .01, DARK, .85)


def teeth(x0, x1, s0, s1, d=.10):
    """outline of a door with sawtooth front and back edge"""
    n = 3; w = (x1 - x0) / n
    f = [(x0 + w * i / 2, s0 + (d if i % 2 else 0)) for i in range(2 * n + 1)]
    return f + [(x, s1 - (s - s0)) for x, s in reversed(f)]


def slab(part, out, d, m=SKIN):
    """thin plate: outline (made flat) and its thickness"""
    n = normal(list(out)); c = [sum(p[k] for p in out) / len(out) for k in range(3)]
    a = [tuple(p[k] - n[k] * sum(n[i] * (p[i] - c[i]) for i in range(3)) for k in range(3)) for p in out]; b = [tuple(p[k] + d * n[k] for k in range(3)) for p in a]
    c = [c[k] + n[k] * d / 2 for k in range(3)]; facet(part, a, m, mid=c); facet(part, b, m, mid=c)
    for i in range(len(a)): j = (i + 1) % len(a); facet(part, [a[i], a[j], b[j], b[i]], m, mid=c)


def bay_doors(P):
    s0, s1 = MAIN; d = Part('BayR', (BX0 + .012, (s0 + s1) / 2, V0[2] + .012)); lo, hi = BX0 + .008, BX1 - .008
    def door(out, z0, z1, m0, m1):
        a = [(x, s, z0) for x, s in out]; b = [(x, s, z1) for x, s in out]; c = ((lo + hi) / 2, (s0 + s1) / 2, (z0 + z1) / 2)
        facet(d, a, m0, mid=c); facet(d, b, m1, mid=c); n = len(a)
        for i in range(n): q = [a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]]; facet(d, q, m1, mid=c)
    door([(lo, s0 + .008), (hi, s0 + .008), (hi, s1 - .008), (lo, s1 - .008)], V0[2], V0[2] + .028, SKIN, BAY)
    ss = [s0 + (s1 - s0) * i / 9 for i in range(1, 9)]
    for s in ss: d.box(lo + .05, hi - .05, s - .016, s + .016, V0[2] + .026, V0[2] + .062, BAY)
    for x in (lo + .16, hi - .14): d.box(x - .014, x + .014, s0 + .08, s1 - .08, V0[2] + .026, V0[2] + .060, BAY)
    for s in ss[::2]: d.box(lo + .01, lo + .10, s - .045, s + .045, V0[2] + .026, V0[2] + .085, STEEL)
    P['BayR'], P['BayL'] = d, d.mirror('BayL')


def exhaust(z):
    """flat slot with vanes, hot tiles on the lower lip"""
    U = lambda t, dz=-.022, back=0.: (lambda p: (p[0], p[1] - back, p[2] + dz))(lerp((2.41, 14.195, .27), (.315, 16.275, .30), t))
    F = lambda t, back=0., zz=.055: (lambda p: (p[0], p[1] - back, zz))(U(t))
    L = lambda t: lerp((2.42, 14.645, .119), (.02, 17.075, .134), t)
    N = 13; tt = [i / (N - 1) for i in range(N)]
    for a, b in zip(tt, tt[1:]):
        c = lerp(U(a), U(b), .5); mid = (c[0], c[1] - .3, .15)
        facet(z, [U(a), U(b), U(b, -.03, 1.2), U(a, -.03, 1.2)], HOT, mid=mid, inward=True)
        facet(z, [F(a), F(b), F(b, 1.2, .03), F(a, 1.2, .03)], HOT, mid=mid, inward=True)
        facet(z, [F(a, 1.2, .03), F(b, 1.2, .03), U(b, -.03, 1.2), U(a, -.03, 1.2)], HOT, mid=mid, inward=True)
        p, q = lerp(F(a), L(a), .5), lerp(F(b), L(b), .5); up = (c[0], c[1], 5)
        facet(z, [F(a), F(b), q, p], TILE, mid=up, inward=True); facet(z, [p, q, L(b), L(a)], TILE, mid=up, inward=True)
    for t in (0, 1): facet(z, [U(t), F(t), F(t, 1.2, .03), U(t, -.03, 1.2)], HOT, mid=(1.3, 15, .15), inward=True)
    for w in (True, False):         # cheeks at both ends of the slot, seen from both sides
        facet(z, [U(0), F(0), L(0)], HOT, mid=(1.3, 15, .15), inward=w)
        a, b = U(1), F(1); facet(z, [a, b, (.301, 16.32, .05), (.301, 16.32, .27)], HOT, mid=(1.3, 15, .15), inward=w)
    for t in tt[1:-1]:
        a, b, c, d = F(t, .03, .045), F(t, .75, .035), U(t, -.02, .75), U(t, -.018, .03); w = .011
        v = [(p[0] + e * w, p[1], p[2]) for e in (1, -1) for p in (a, b, c, d)]
        z.add(v, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], METAL)


def grid(z):
    """the close grid over the intake and its middle bar"""
    g = sink(INT, .055); facet(z, g, INTAKE)
    a, b = lerp(g[0], g[1], .5), lerp(g[3], g[2], .5)                      # bar in the middle
    n = normal(list(INT)); n = n if n[2] > 0 else [-q for q in n]; k = [(g[1][i] - g[0][i]) for i in range(3)]; l = math.sqrt(sum(q * q for q in k)); k = [q / l * .022 for q in k]
    v = [tuple(p[i] + e * k[i] + h * n[i] for i in range(3)) for h in (-.01, .046) for p, e in ((a, -1), (a, 1), (b, 1), (b, -1))]
    z.add(v, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], STEEL)


def body(b):
    # nose
    both(b, [LEP[0], LEP[1], BP[1]]); both(b, [LEP[0], BP[1], N1])
    for i in range(1, 4): both(b, [LEP[i], LEP[i + 1], BP[i + 1], BP[i]])
    both(b, [LEP[4], LEP[5], BP[5], BP[4]])
    facet(b, [N1, C1, mx(C1)], holes=[TUR])
    both(b, [N1, BP[1], C1]); both(b, [BP[1], C2, C1]); both(b, [BP[1], BP[2], C2])
    # cabin
    facet(b, [mx(C1), C1, A], holes=[WF]); both(b, [C1, C2, A], holes=[WQ]); both(b, [C2, D1, A], holes=[WS])
    # sides
    both(b, [BP[2], BP[3], C2]); both(b, [BP[3], TI, C2]); both(b, [C2, TI, D1]); both(b, [TI, Q1, D1])
    both(b, [BP[3], BP[4], BP[5], Q2, TI], holes=[INT]); both(b, [BP[5], E1, Q2])
    both(b, [TI, Q2, Q1])
    both(b, [Q1, Q2, Q3]); both(b, [Q2, E1, E3, Q3]); both(b, [Q3, E3, XC]); both(b, [E3, LO, XC])
    # back
    both(b, [A, D1, Q1, R]); both(b, [Q1, Q3, R]); both(b, [Q3, XC, R]); both(b, [XC, LC, R]); both(b, [LC, TE_, R])
    # foot: behind the wing root
    zz = lambda p, z: (p[0], p[1], z)
    both(b, [LEP[5], (2.83, 9.0, 0.), E1, BP[5]]); both(b, [(2.83, 9.0, 0.), E3, E1])
    both(b, [LEP[5], EB, (2.83, 9.0, 0.)]); both(b, [(2.83, 9.0, 0.), EB, E3B, E3]); both(b, [E3, E3B, zz(LO, .10), LO])
    # lips
    both(b, [XC, LC, zz(LC, LC[2] - .03), zz(XC, XC[2] - .03)], mid=(0, 12, .2))
    both(b, [LO, LT, zz(LT, .115), zz(LO, .10)], mid=(0, 12, .1))
    both(b, [LC, TE_, (0, 17.36, .13), (.30, 16.3, .05)], mid=(0, 16, .15))
    # belly
    both(b, LEP + [V0], mid=(0, 4, .5)); both(b, [V0, LEP[5], V1], mid=(0, 6, .5)); both(b, [V1, LEP[5], EB]); both(b, [V1, EB, E3B, V2])
    bay = [(BX0, MAIN[0], V0[2]), (BX1, MAIN[0], V0[2]), (BX1, MAIN[1], V0[2]), (BX0, MAIN[1], V0[2])]
    facet(b, [V0, V1, V2, V3, mx(V2), mx(V1)], holes=[bay, [mx(p) for p in bay]], mid=(0, 9, .5))
    lo, lt = zz(LO, .10), zz(LT, .115)
    both(b, [V2, E3B, lo], mid=(0, 12, .5)); both(b, [V2, lo, lt], mid=(0, 12, .5)); both(b, [V3, V2, lt], mid=(0, 12, .5))
    # rims of the windows and the intakes, eye of the sights
    for W in (WF, WQ, WS, [mx(p) for p in WQ], [mx(p) for p in WS]):
        c = [sum(p[k] for p in W) / len(W) for k in range(3)]; walls(b, W, sink(W, .022), DARK, c)
    for W in (INT, [mx(p) for p in INT]):
        c = [sum(p[k] for p in W) / len(W) for k in range(3)]; walls(b, W, sink(W, .06), SKIN, c)
    walls(b, TUR, sink(TUR, .25), DARK, (0, 3.0, .85)); facet(b, sink(TUR, .25), DARK)
    b.ball((0, 3.09, .815), (.155, .155, .155), STEEL, 9, 7); b.spin((0, 3.0, .87), (0, 2.90, .93), [(0, .085), (.9, .085), (1, .07)], VISOR, 8)
    q = Part('q'); grid(q); b.join(q); b.join(q.mirror('l'))
    # second eye below, right of the nose wheel
    x, s = .52, 3.55; z = solve((LEP[0], LEP[5], V0), x, s)[2]
    b.spin((x, s, z + .05), (x, s, z - .055), [(0, .13), (.5, .125), (.85, .085), (1, .03)], VISOR, 8)


def gear(P):
    N0 = 4.30; w0 = G + .29; ng = Part('GearNose', (0, N0, -.30))
    wheel(ng, (0, N0 + .06, w0), .29, .20)
    ng.tube((0, N0 - .04, -.28), (0, N0, -.95), .070, .064, WHITE, 11); ng.tube((0, N0, -.92), (0, N0 + .02, w0 + .36), .046, .046, STEEL, 9)
    for e in (1, -1):
        ng.box(min(e * .115, e * .155), max(e * .115, e * .155), N0 - .02, N0 + .12, w0 - .05, w0 + .36, WHITE, .9, .02)
        ng.spin((e * .13, N0 - .13, -.80), (e * .13, N0 - .03, -.80), [(0, .070), (1, .046)], LIGHT, 10)
        ng.tube((e * .15, N0 + .60, -.34), (e * .05, N0 + .04, -.84), .024, .024, WHITE, 7)
        ng.tube((e * .05, N0 + .07, -.35), (e * .06, N0 + .07, -1.35), .010, .010, DARK, 3)
    ng.box(-.155, .155, N0 - .03, N0 + .10, w0 + .34, w0 + .42, WHITE, .8, .02); ng.tube((-.16, N0 + .06, w0), (.16, N0 + .06, w0), .030, .030, STEEL, 7)
    ng.tube((-.14, N0 - .05, -.80), (.14, N0 - .05, -.80), .014, .014, WHITE, 5)
    for q in (-.55, -.90, -.97): ng.spin((0, N0, q), (0, N0, q - .045), [(0, .084), (1, .084)], STEEL, 10)
    for a, c in (((0, N0 + .05, -.94), (0, N0 + .22, -1.08)), ((0, N0 + .22, -1.08), (0, N0 + .06, w0 + .42))): ng.tube(a, c, .022, .018, STEEL, 5)
    P['GearNose'] = ng
    M, X = 10.15, 2.28; w1 = G + .42; mg = Part('GearMainR', (2.06, M, -.30)); y = M + .12
    wheel(mg, (X, y, w1), .42, .27)
    mg.tube((2.04, M - .02, -.26), (2.05, M + .02, -.98), .098, .088, WHITE, 12); mg.tube((2.05, M + .02, -.94), (2.06, y, w1 - .02), .060, .060, STEEL, 10)
    mg.tube((2.02, y, w1), (X + .14, y, w1), .062, .050, STEEL, 9)
    mg.tube((2.02, M - .85, -.32), (2.05, M - .02, -.86), .042, .036, WHITE, 8); mg.tube((1.74, M + .22, -.38), (2.02, M + .03, -.80), .034, .034, WHITE, 7)
    mg.spin((X - .17, y, w1), (X - .09, y, w1), [(0, .20), (.5, .235), (1, .235)], DARK, 12)
    for q in range(8):
        a = pi * q / 4; c = (y + .150 * cos(a), w1 + .150 * sin(a)); mg.tube((X + .07, *c), (X + .094, *c), .015, .015, STEEL, 3)
    for q in (-.52, -.86, -.95): mg.spin((2.048, M + .012, q), (2.048, M + .012, q - .05), [(0, .114), (1, .114)], STEEL, 10)
    for a, c in (((2.05, M + .11, -.96), (2.055, M + .32, -1.16)), ((2.055, M + .32, -1.16), (2.06, M + .18, w1 + .08))): mg.tube(a, c, .030, .024, STEEL, 5)
    mg.tube((2.14, M + .05, -.36), (2.14, M + .08, -1.40), .012, .012, DARK, 3); mg.tube((1.97, M - .05, -.36), (1.98, M + .02, -1.36), .012, .012, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseL', (-.30, 4.0, -.30))              # one door, on the left; teeth at both ends
    slab(dn, [(-.30, 2.95, -.23), (-.30, 3.05, -.29), (-.30, 4.65, -.42), (-.30, 4.80, -.38), (-.37, 4.72, -.70), (-.40, 4.60, -.86), (-.40, 3.20, -.78), (-.36, 3.02, -.55)], .024); P['DoorNoseL'] = dn
    dm = Part('DoorMainR', (2.44, 9.5, -.25))
    slab(dm, [(2.44, 8.42, -.26), (2.44, 10.62, -.25), (2.60, 10.50, -.88), (2.60, 9.60, -.95), (2.58, 8.62, -.78)], .024)
    leg = Part('x'); slab(leg, [(1.90, M + .24, -.42), (2.24, M + .24, -.38), (2.24, M + .34, -1.02), (2.12, M + .36, -1.16), (1.92, M + .34, -1.06)], .022); dm.join(leg)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    w = Part('GearWells'); pl = lambda T, x, s: (lambda q: (q[0], q[1], q[2] - .006))(solve(T, x, s))
    T = (LEP[0], LEP[5], V0)
    hexa = [(0, 2.92), (.17, 3.02), (.29, 3.10), (.29, 4.70), (.17, 4.78), (0, 4.88)]
    both(w, [pl(T, *q) for q in hexa], DARK, mid=(0, 4, .5))
    T2 = (V1, EB, V2)
    both(w, [pl(T2, *q) for q in ((1.95, 8.55), (2.20, 8.42), (2.43, 8.55), (2.43, 10.50), (2.20, 10.62), (1.95, 10.50))], DARK, mid=(0, 9, .5))
    P['GearWells'] = w


def build():
    P = {}
    b = Part('Body'); body(b); P['Body'] = b
    r = Part('Wings'); fl, al = Part('FlaperonR', (F0, HINGE(F0), 0)), Part('AileronR', (F2, HINGE(F2), 0)); wing(r, fl, al)
    rud = Part('RudderR', up_fin(R0, RH(R0), 0)); st = lambda h: (h, FLE(h), FTE(h)); put = up_fin
    fsurf(r, [st(-.55), st(R0 - .010)], [0, 0], [1, 1], put, FT, 1.)
    fsurf(rud, [st(R0 + .004), st(FH - .05)], [0, 0], [1, 1], put, FT, 1.)
    P['RudderR'], P['RudderL'] = rud, rud.mirror('RudderL')
    # four long air data probes on the nose
    for x, s, L in ((.115, .30, .62), (.43, 1.03, .62)):
        r.loft([[(x + w * a, s + d, z0 + w * c) for a, c in ((1, 0), (0, 1), (-1, 0), (0, -1))] for d, w, z0 in ((.42, .055, .0), (.05, .036, .004), (-L * .55, .013, .008), (-L, .004, .010))], SKIN, True, True)
    for x in (3.4, 4.9): r.tube((x, LE(x) + .9, -.02), (x, LE(x) + 1.02, -.14), .02, .012, STEEL, 4)          # drains below the wing
    r.join(r.mirror('l'))
    blade = lambda x, s, z, h, L: plate(r, [(x - .010, s, z), (x - .010, s + L, z), (x - .010, s + L * 1.25, z + h), (x - .010, s + L * .8, z + h)], (.020, 0, 0), SKIN)
    blade(0, 9.55, 1.40, .15, .15); blade(0, 5.6, -.40, -.14, .15)
    # radar reflectors are taken off in a fight; the joint of the cabin gets a thin raised strip
    P['Wings'] = r
    for q, l in ((fl, 'FlaperonL'), (al, 'AileronL')): P[q.name], P[l] = q, q.mirror(l)
    w = Part('Bays'); q = Part('x'); bays(q); w.join(q); w.join(q.mirror('l')); P['Bays'] = w
    bay_doors(P)
    # ---- glass ----
    g = Part('Glass')
    for W in (WF, WQ, WS, [mx(p) for p in WQ], [mx(p) for p in WS]): facet(g, sink(W, .012), 0)
    hud = [(-.09, 3.80, 1.25), (.09, 3.80, 1.25), (.08, 3.92, 1.45), (-.08, 3.92, 1.45)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0); P['Glass'] = g
    # ---- cockpit: inner side of the cabin walls, tub, pilot ----
    c = Part('Cockpit'); eye = (0, 4.75, 1.25)
    d_ = .022; pl = [sink(q, d_) for q in ([mx(C1), C1, A], [C1, C2, A], [C2, D1, A])]      # the three planes of the walls, moved inwards
    def meet(p, q, z):            # where two of them cross at this height, so the inner walls have no slits
        m, n = normal(list(p)), normal(list(q)); u, v = sum(m[k] * p[0][k] for k in range(3)) - m[2] * z, sum(n[k] * q[0][k] for k in range(3)) - n[2] * z
        D = m[0] * n[1] - m[1] * n[0]; return ((u * n[1] - v * m[1]) / D, (m[0] * v - n[0] * u) / D, z)
    zt = 1.89; c1, t1, c2, t2 = meet(pl[0], pl[1], C1[2]), meet(pl[0], pl[1], zt), meet(pl[1], pl[2], C2[2]), meet(pl[1], pl[2], zt)
    e1 = (A[2] - zt) / (A[2] - D1[2]); t3 = solve(pl[2], None, lerp(A, D1, e1)[1] - .07, zt); d1 = pl[2][1]
    for F, W, f_ in (([mx(C1), C1, A], WF, [mx(c1), c1, t1, mx(t1)]), ([C1, C2, A], WQ, [c1, c2, t2, t1]), ([C2, D1, A], WS, [c2, d1, t3, t2])):
        w_ = sink(W, d_)
        facet(c, f_, DARK, [w_], mid=eye, inward=True)
        if W is not WF: facet(c, [mx(p) for p in f_], DARK, [[mx(p) for p in w_]], mid=eye, inward=True)
    facet(c, [mx(t3), mx(t2), mx(t1), t1, t2, t3], DARK, mid=eye, inward=True)              # ceiling
    k1, k2 = (.28, 3.52, 1.01), (.28, 3.72, .97); up = (0, 4.4, 3.)                           # shelf below the wind screen
    facet(c, [mx(c1), c1, k1, mx(k1)], DARK, mid=up, inward=True); both(c, [c1, c2, k1], DARK, mid=up, inward=True); both(c, [c2, (.555, 3.80, .965), (.47, 3.76, .95)], DARK, mid=up, inward=True); both(c, [c2, (.47, 3.76, .95), k2, k1], DARK, mid=up, inward=True)
    ss = [3.30, 3.47, 4.2, 4.9, 5.62]; sill = lambda s: lerp(C2, D1, max(0, (s - C2[1]) / (D1[1] - C2[1])))
    top = lambda s: (sill(s)[0] - .085, s, sill(s)[2] + .012); out_ = lambda s: (sill(s)[0] - .035, s, sill(s)[2] + .03)
    for a, d in zip(ss, ss[1:]):
        both(c, [top(a), top(d), (.44, d, .55), (.44, a, .55)], COCKPIT, mid=(0, 4.5, 1.0), inward=True)
        both(c, [(.44, a, .55), (.44, d, .55), (0, d, .52), (0, a, .52)], DARK, mid=(0, 4.5, 1.0), inward=True)
        if a >= 3.47: both(c, [top(a), top(d), out_(d), out_(a)], DARK, mid=(0, 4.5, 3.0), inward=True)
    s = 5.62; e = lerp(A, Q1, (s - A[1]) / (Q1[1] - A[1])); q = sill(s); h = [(q[0] - .03, s, .5), (q[0] - .03, s, q[2] - .01), (e[0] - .02, s, e[2] - .05), (0, s, A[2] - (s - A[1]) * .1193 - .05)]
    h[1] = solve(pl[2], None, s, q[2] + .004); h[2] = solve(pl[2], None, s, h[2][2]); h[0] = (h[1][0], s, .5)      # reaches the inner walls, no slit
    facet(c, h + [mx(p) for p in reversed(h[:3])], DARK, mid=(0, 4.5, 1.2), inward=True)
    facet(c, [mx(t3), t3, h[3]], DARK, mid=eye, inward=True); both(c, [t3, h[2], h[3]], DARK, mid=eye, inward=True); both(c, [t3, d1, h[2]], DARK, mid=eye)      # ceiling behind the head
    facet(c, [(-.49, 3.30, .5), (.49, 3.30, .5), (.49, 3.30, .90), (.40, 3.30, 1.02), (-.40, 3.30, 1.02), (-.49, 3.30, .90)], DARK, mid=(0, 4.5, 1.2), inward=True)
    hood = [[(x, s, z) for x, z in ((-w, h - .12), (-w, h * .985), (-w * .55, h + .03), (w * .55, h + .03), (w, h * .985), (w, h - .12))] for s, w, h in ((3.44, .24, 1.06), (3.60, .31, 1.12), (3.70, .33, 1.17))]
    c.loft(hood, DARK, True, True)
    g18.crew(c, *CREW)
    c.box(-.36, .36, 5.06, 5.55, .55, 1.36, DARK, .8, .12)
    P['Cockpit'] = c
    z = Part('DuctR', (1.3, 15.2, .15)); exhaust(z); P['DuctR'], P['DuctL'] = z, z.mirror('DuctL')
    for i, q in enumerate(ROCKETS, 1): p = Part(f'Rocket{i}', (q[0], q[1] + q[3] / 2, q[2])); missile(p, *q); P[p.name] = p
    for i, q in enumerate(BOMBS, 1): p = Part(f'Bomb{i}', (q[0], q[1] + 2.0, q[2])); bomb(p, *q); P[p.name] = p
    gear(P)
    return P


if __name__ == '__main__':
    F = {'BP2-BP3-C2': (BP[2], BP[3], C2), 'BP3-TI-C2': (BP[3], TI, C2), 'C2-TI-D1': (C2, TI, D1), 'TI-Q1-D1': (TI, Q1, D1), 'H': HP, 'G2': (TI, Q2, Q1), 'top1': (A, Q1, R), 'top2': (Q1, Q3, R), 'top3': (Q3, XC, R), 'top4': (XC, LC, R), 'Qtri': (Q1, Q2, Q3), 'cab': (C2, D1, A), 'topD': (A, D1, Q1)}
    N = {k: normal(list(v)) for k, v in F.items()}; N = {k: [c if n[2] > 0 else -c for c in n] for k, n in N.items()}
    ang = lambda a, b: round(math.degrees(math.acos(min(1, sum(p * q for p, q in zip(N[a], N[b]))))), 1)
    print('TI', TI, 'E1', E1, 'BP4', BP[4]); ks = list(F)
    for a, b in (('BP2-BP3-C2', 'BP3-TI-C2'), ('BP3-TI-C2', 'C2-TI-D1'), ('C2-TI-D1', 'TI-Q1-D1'), ('BP3-TI-C2', 'H'), ('G2', 'H'), ('top1', 'top2'), ('top2', 'top3'), ('top3', 'top4'), ('C2-TI-D1', 'cab'), ('topD', 'top1')): print(a, b, ang(a, b))
