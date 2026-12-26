"""Shape of the F-22 in metres: x = right wing, s = distance back from the nose tip, z = up (0 = wing root).
Measured on the drawing of the real jet (aerospaceweb.org, f22_schem_01.jpg; 18.92 x 13.56 x 5.08 m); the reference sheet gives only the general look.
Tools (Part, surface, missile...) come from the F-16, the pilot from the F/A-18; build.py turns the pieces into meshes."""
import math, os, importlib.util


def _load(name, *path):
    s = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', *path))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


g18 = _load('geo18', 'fa18', 'geo.py'); g16 = g18.g16
Part, table, surface, missile, wheel, plate, shape = g16.Part, g16.table, g16.surface, g16.missile, g16.wheel, g16.plate, g16.shape
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
BAY = 19             # light paint inside the weapon bays
G = -2.10            # the ground under the wheels
LENGTH, SPAN = 18.92, 13.56
sin, cos, pi, tan = math.sin, math.cos, math.pi, math.tan
SW = tan(math.radians(42))

# ---- wing ----
WX = 2.20
LE = lambda x: 8.55 + SW * (x - WX)
TE = lambda x: 15.57 - .328 * (x - 2.93) if x > 2.93 else 15.57 - .75 * (2.93 - x)       # the inner corner of the flaperon is cut off
HF = lambda x: 14.30 - .25 * (x - 2.90)
HA = lambda x: 14.32 - .28 * (x - 4.55)
WZ = lambda x: -.040 * (x - WX)
F0, F1, F2, F3 = 2.24, 4.50, 4.525, 5.98      # flaperon, aileron
HINGE = lambda x: HF(x) if x < 4.51 else HA(x)
TIP, T = 6.78, .023

# ---- body ----
S0, S1 = 4.85, 6.70          # the intake begins, the body closes around it
SE = 14.95                   # the body ends, here the nozzles and the tail booms begin
NOSEX = [(0, .012), (.12, .070), (.5, .215), (1.0, .400), (1.64, .575), (2.5, .720), (3.5, .815), (S0, .870)]
# s, height of the edge, height of the back above it, two numbers for the roundness (1 = straight slope, 2 = round)
UP = [
    (0.00, -.150, .010, 2.0, 2.0), (0.12, -.142, .060, 2.0, 2.0), (0.50, -.120, .180, 2.0, 2.0), (1.40, -.060, .370, 2.0, 2.0),
    (2.00, -.020, .500, 2.0, 2.0), (2.50, .010, .610, 2.0, 2.0), (3.20, .040, .740, 2.0, 2.0), (4.20, .070, .900, 2.0, 2.0),
    (S0, .080, 1.00, 2.0, 2.0), (5.50, .062, 1.03, 1.9, 1.7), (S1, .035, .900, 1.6, 1.3), (8.00, .010, .770, 1.6, 1.25),
    (10.0, .000, .570, 2.0, 1.5), (12.0, .000, .500, 2.2, 1.6), (13.2, .000, .470, 2.3, 1.7), (14.2, .000, .360, 2.4, 1.8), (SE, .000, .240, 2.4, 1.8),
    (16.0, .000, .150, 2.4, 1.8), (17.3, .000, .070, 2.4, 1.8), (18.3, .000, .012, 2.4, 1.8)]
BACK = [(S0, .87), (5.3, 1.02), (5.78, 1.22), (6.4, 1.52), (7.0, 1.80), (7.8, 2.12), (8.4, 2.21), (30, 2.21)]      # half width of the back behind the cockpit
# s, half width of the keel, its height, roundness of the corner
KEEL = [(0, .006, -.155, .005), (.12, .03, -.215, .028), (.5, .09, -.330, .085), (1.4, .16, -.545, .15), (2.2, .21, -.700, .18), (3.2, .26, -.860, .16), (4.4, .32, -.980, .12), (5.6, .37, -1.0, .10), (S1, .42, -1.0, .08)]
BELLY = [(S1, 1.38, -1.0, .10), (8.0, 1.46, -1.0, .12), (11.3, 1.50, -1.0, .14), (12.4, 1.50, -.93, .22), (13.6, 1.48, -.76, .30), (SE, 1.45, -.56, .30), (16.2, 1.44, -.34, .20), (17.3, 1.44, -.16, .12), (18.3, 1.44, -.05, .05)]
COLS = (0, .10, .20, .31, .42, .54, .66, .77, .86, .93, .98)
SIDE_T = (0, .10, .20, .40, .60, .80, .90)
BELLY_X = (1.06, .82, .58, .34, .10)
BX0, BX1 = .10, 1.06                          # main bays, across
MAIN, SIDE, BTOP = (7.35, 11.15), (7.70, 10.75), -.53       # main and side bays, along; roof of the main ones


def edge(s):
    """half width at the sharp edge"""
    if s <= S0: return table(NOSEX, s)[0]
    pts = ((S0, .87), (5.78, 1.90), (8.65, WX), (15.0, WX), (15.25, 2.055), (30, 2.055))
    for a, b in zip(pts, pts[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0])


def thick(s):
    """half thickness of the edge: as the wing root, behind it as the tail plane"""
    w = 0
    if 8.55 < s < 15.03: w = shape((s - 8.55) / 6.48) * T * 6.48 + .004
    f = min(1, max(0, (s - 7.2) / 2.6)); g = min(1, max(0, (12 - s) / 1.5)); w = max(w, .150 * f * f * (3 - 2 * f) * (g > 0) * g)      # softly out of the body in front of the wing
    f = min(1, max(0, (s - 13.2) / 1.5)); b = .080 * f * f * (3 - 2 * f) * (1 - max(0, s - 17) / 1.6)
    return max(w, b, .008 if s > .3 else .001)


def half(s, up, x):
    x = abs(x)
    if not up:
        P = low(s); q = [(p[0], p[1]) for p in P[:len(P) // 2 + 1]]
        for a, b in zip(q, q[1:]):
            if b[0] <= x <= a[0]: return a[1] + (b[1] - a[1]) * (a[0] - x) / max(1e-9, a[0] - b[0])
        return q[-1][1]
    zc, H, p, q = table(UP, s); e = edge(s)
    h = min(e, table(BACK, s)[0]) if s > S0 else e; k = .34 * min(1, max(0, (s - S0) / .5)) * min(1, max(0, (8.4 - s) / 1.4))
    a = H * max(0, 1 - min(1, x / h)**p)**(1 / q); c = k * max(0, e - x)          # the back and the flat shoulder above the intake
    return zc + thick(s) + (a**3 + c**3)**(1 / 3)


def corner(A, C, d, ts, xs):
    """from the edge A down the straight side, round the corner C, along the flat bottom to the middle"""
    L = math.dist(A, C); d = min(d, L * .95); P0 = (C[0] + (A[0] - C[0]) * d / L, C[1] + (A[1] - C[1]) * d / L); P2 = (C[0] - d, C[1])
    out = [(A[0] + (P0[0] - A[0]) * t, A[1] + (P0[1] - A[1]) * t) for t in ts]
    for i in range(6):
        t = i / 5; out.append(tuple((1 - t)**2 * P0[k] + 2 * t * (1 - t) * C[k] + t * t * P2[k] for k in (0, 1)))
    return out + [(x if x > 1e-9 else 0, C[1]) for x in xs] + [(0, C[1])]


def low(s):
    """right half of the lower side (without mirror), from the edge to the middle, then the left half"""
    e, z = edge(s), table(UP, s)[0] - thick(s)
    if s < S1 - 1e-6:
        w, zk, d = table(KEEL, s)
        if s > S0 + 1e-6: e, z = .86, z - .05
        r = corner((e, z), (w, zk), d, SIDE_T, [(w - min(d, w * .95)) * f for f in (.66, .33)])
    else:
        w, zk, d = table(BELLY, s); r = corner((e, z), (w, zk), d, SIDE_T, BELLY_X)
    return r + [(-x, y) for x, y in reversed(r[:-1])]


def upper_ring(s):
    e = edge(s); xx = [e * c for c in COLS]
    r = [(e, table(UP, s)[0] + thick(s))] + [(x, half(s, True, x)) for x in reversed(xx)]
    return [(-x, s, z) for x, z in r[:-1]] + [(x, s, z) for x, z in reversed(r)]


lower_ring = lambda s: [(x, s, z) for x, z in low(s)]
NX = .65             # middle of an engine
EX = NX
vee = lambda x: max(0, 1 - abs(abs(x) - NX) / .55)


def pointed(ring, k):
    """the end of the body between the booms has two teeth"""
    return [(x, s - k * .28 * vee(x), z) for x, s, z in ring]


# ---- intake: lip corners (top inner, top outer, bottom outer, bottom inner) ----
LIP = [(.955, 4.93, .045), (1.90, 5.78, .052), (1.30, 6.42, -.94), (.505, 5.62, -.935)]


def cowl(t):
    """ring of the outer side of the intake: t = 0 the raked lip, 1 = the closed body at S1"""
    A, C = LIP[1], LIP[2]
    def line(P, Q, R, S, d):       # like corner(), but in space
        L = math.dist(P, Q); a = [tuple(P[k] + (Q[k] - P[k]) * (1 - d / L) * u for k in range(3)) for u in SIDE_T]
        P0 = tuple(Q[k] + (P[k] - Q[k]) * d / L for k in range(3)); M = math.dist(Q, R); P2 = tuple(Q[k] + (R[k] - Q[k]) * d / M for k in range(3))
        a += [tuple((1 - u)**2 * P0[k] + 2 * u * (1 - u) * Q[k] + u * u * P2[k] for k in range(3)) for u in (i / 5 for i in range(6))]
        a += [tuple(P2[k] + (R[k] - P2[k]) * u for k in range(3)) for u in (.33, .66, 1)]
        a += [tuple(R[k] + (S[k] - R[k]) * u for k in range(3)) for u in (.25, .5, .75, 1)]
        return a + [tuple(S[k] + (P[k] - S[k]) * u for k in range(3)) for u in (.25, .5, .75)]
    f = line(LIP[1], LIP[2], LIP[3], LIP[0], .05)
    e, z = edge(S1), table(UP, S1)[0] - thick(S1); w, zk, d = table(BELLY, S1); z0 = table(UP, S1)[0] - thick(S1) - .05
    b = line((e, S1, z), (w, S1, zk), (.42, S1, -1.0), (.86, S1, z0), d)
    return [tuple(p[k] + (q[k] - p[k]) * t for k in range(3)) for p, q in zip(f, b)]


def shrink(ring, d, ds=0.0):
    n = len(ring); c = [sum(p[k] for p in ring) / n for k in range(3)]
    out = []
    for p in ring:
        L = math.hypot(p[0] - c[0], p[2] - c[2]); out.append((p[0] - (p[0] - c[0]) * d / L, p[1] + ds, p[2] - (p[2] - c[2]) * d / L))
    return out


def duct(s, ti, to, bo, bi):
    """ring of the inner duct with as many points as cowl()"""
    P = lambda a, b, u: (a[0] + (b[0] - a[0]) * u, s, a[1] + (b[1] - a[1]) * u)
    return [P(to, bo, u) for u in SIDE_T] + [P(to, bo, .95 + .01 * i) for i in range(6)] + [P(bo, bi, u) for u in (.33, .66, 1)] + [P(bi, ti, u) for u in (.25, .5, .75, 1)] + [P(ti, to, u) for u in (.25, .5, .75)]


# ---- fins ----
CANT = math.radians(28)
FX, FZ, FH = 1.44, .20, 3.12
up_fin = lambda h, s, t: (FX + h * sin(CANT) + t * cos(CANT), s, FZ + h * cos(CANT) - t * sin(CANT))
FLE = lambda h: 13.0 + .41 * h
FTE = lambda h: 17.10 - .41 * h
RH = lambda h: 16.22 - .40 * h
R0, R1 = .32, 2.72                  # rudder, along the fin
# tail plane: span, front, back
STAB = [(2.070, 15.16, 18.24), (2.45, 15.50, 18.56), (2.87, 15.88, 18.92), (3.7, 16.62, 18.68), (4.36, 17.22, 18.49), (4.42, 17.36, 18.42)]
SP = 16.95           # its axis

CANOPY = [(2.50, .05, .650), (2.70, .20, .765), (3.0, .335, .935), (3.4, .445, 1.140), (3.8, .505, 1.285), (4.2, .525, 1.355), (4.6, .515, 1.350), (5.0, .455, 1.280), (5.3, .37, 1.20), (5.55, .25, 1.125), (5.75, .10, 1.075)]
CS = [2.50, 2.54, 2.62, 2.73] + [2.86 + .122 * i for i in range(21)]
GE = 5.18            # end of the glass
CREW = (-.42, .075)


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s)
    w, top = w + grow, top + grow
    zb = half(s, True, w) - .012; top = max(top, zb + .004)
    return [((lambda a: (w * cos(a) * (1 + .08 * sin(a)**3), s, zb + (top - zb) * sin(a)**.92))(pi * k / n)) for k in range(n + 1)]


def curved(part, pts, inner, m, back):
    """thin shell: pts = rows of points, inner = the same points moved inwards; m outside, back inside and on the edges"""
    r, c = len(pts), len(pts[0]); v = [p for q in pts for p in q] + [p for q in inner for p in q]; o = r * c
    f = [(i * c + k, i * c + k + 1, (i + 1) * c + k + 1, (i + 1) * c + k) for i in range(r - 1) for k in range(c - 1)]
    part.add(v, f, m)
    g = [tuple(o + i for i in reversed(q)) for q in f]
    rim = [k for k in range(c)] + [i * c + c - 1 for i in range(1, r)] + [(r - 1) * c + k for k in range(c - 2, -1, -1)] + [i * c for i in range(r - 2, 0, -1)]
    g += [(b, a, a + o, b + o) for a, b in zip(rim, rim[1:] + rim[:1])]
    part.add(v, g, back)


def side_at(s, t, d=0.0):
    """point of the side wall (t as in SIDE_T, d = depth below it), right side"""
    P = low(s); A, B = P[0], P[len(SIDE_T)]
    n = (B[1] - A[1], -(B[0] - A[0])); L = math.hypot(*n); n = (n[0] / L, n[1] / L)       # inwards and up
    if n[0] > 0: n = (-n[0], -n[1])
    return (A[0] + (B[0] - A[0]) * t + n[0] * d, s, A[1] + (B[1] - A[1]) * t + n[1] * d)


T0, T1, DEEP = SIDE_T[2], SIDE_T[5], .34
SR = (8.0, .50, .185, 2.70, .064)       # rocket of the side bay: front, place on the wall, depth, length, radius


def bays(w):
    s0, s1 = MAIN; ss = [s0 + (s1 - s0) * i / 10 for i in range(11)]; zb = -1.0
    def two(v, f, mid=((BX0 + BX1) / 2, sum(MAIN) / 2, -.77)):          # one wall, it looks to the middle of the bay
        a, b_, c_ = ([v[i][k] - v[0][k] for k in range(3)] for i in (1, 2, 0)); n = g16.cross(a, b_)
        w.add(v, [f if sum(n[k] * (mid[k] - v[0][k]) for k in range(3)) < 0 else f[::-1]], BAY)
    for x in (BX0, BX1):
        for a, b in zip(ss, ss[1:]): two([(x, a, zb), (x, b, zb), (x, b, BTOP), (x, a, BTOP)], (0, 1, 2, 3))
    two([(BX0, s0, BTOP), (BX1, s0, BTOP), (BX1, s1, BTOP), (BX0, s1, BTOP)], (0, 1, 2, 3))
    for s in (s0, s1): two([(BX0, s, zb), (BX1, s, zb), (BX1, s, BTOP), (BX0, s, BTOP)], (0, 1, 2, 3))
    for i in range(1, 10):
        for x0, x1 in ((BX0, BX0 + .04), (BX1 - .04, BX1)): w.box(x0, x1, ss[i] - .02, ss[i] + .02, zb + .03, BTOP, BAY)
        w.box(BX0 + .04, BX1 - .04, ss[i] - .018, ss[i] + .018, BTOP - .04, BTOP, BAY)
    for x, r, m, z in ((BX0 + .05, .014, STEEL, -.62), (BX0 + .055, .018, SEEKER, -.69), (BX1 - .05, .014, STEEL, -.62), (BX1 - .055, .018, SEEKER, -.69), (.42, .012, DARK, BTOP - .05), (.74, .012, DARK, BTOP - .05), (.45, .010, STEEL, BTOP - .045)):
        w.tube((x, s0 + .05, z), (x, s1 - .05, z), r, r, m, 3)
    for i, (x, s, z, L, r, k) in enumerate(ROCKETS[:3]):          # launchers
        c = s + L * .5
        w.box(x - .045, x + .045, c - .95, c + .95, BTOP - .09, BTOP - .01, STEEL, .8, .08)
        for d in (-.55, .55):
            w.box(x - .06, x + .06, c + d - .09, c + d + .09, z + r - .01, BTOP - .06, DARK, .8)
            w.tube((x, c + d + .10, BTOP - .05), (x, c + d + .34, z + r + .015), .016, .016, WHITE, 4)
    # side bay
    ms = side_at(sum(SIDE) / 2, .5, DEEP / 2); two_ = two; two = lambda v, f: two_(v, f, ms)
    s0, s1 = SIDE; ss = [s0 + (s1 - s0) * i / 8 for i in range(9)]
    for a, b in zip(ss, ss[1:]):
        two([side_at(a, T0), side_at(b, T0), side_at(b, T0, DEEP), side_at(a, T0, DEEP)], (0, 1, 2, 3))
        two([side_at(a, T1), side_at(b, T1), side_at(b, T1, DEEP), side_at(a, T1, DEEP)], (0, 1, 2, 3))
        two([side_at(a, T0, DEEP), side_at(b, T0, DEEP), side_at(b, T1, DEEP), side_at(a, T1, DEEP)], (0, 1, 2, 3))
    for s in (s0, s1): two([side_at(s, T0), side_at(s, T1), side_at(s, T1, DEEP), side_at(s, T0, DEEP)], (0, 1, 2, 3))
    def rib(sa, sb, t0, t1, d0, d1, m):
        v = [side_at(s, t, d) for s in (sa, sb) for t, d in ((t0, d0), (t1, d0), (t1, d1), (t0, d1))]
        w.add(v, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4) for i in range(4)], m)
    for s in ss[1:-1]: rib(s - .015, s + .015, T0 + .01, T1 - .01, DEEP - .035, DEEP, BAY)
    c = SR[0] + SR[3] * .55
    rib(c - .95, c + .85, SR[1] - .035, SR[1] + .035, SR[2] + SR[4] + .012, SR[2] + SR[4] + .06, STEEL)
    for d in (-.6, .5): rib(c + d - .07, c + d + .07, SR[1] - .055, SR[1] + .055, SR[2] + SR[4] + .05, DEEP, DARK)


def bay_doors(P):
    s0, s1 = MAIN; ss = [s0 + .008 + (s1 - s0 - .016) * i / 8 for i in range(9)]; m = (BX0 + BX1) / 2
    for name, xa, xb, hx in (('Bay1R', m + .005, BX1 - .006, BX1), ('Bay2R', BX0 + .006, m - .005, BX0)):
        d = Part(name, (hx, (s0 + s1) / 2, -.988)); lo, hi = min(xa, xb), max(xa, xb); inw = 1 if hx > m else -1
        xs = [[lo + (hi - lo) * t for t in (0, .33, .67, 1)] for s in ss]
        out = [[(x, s, -1.0) for x in r] for s, r in zip(ss, xs)]
        curved(d, out, [[(x, s, z + .022) for x, s, z in r] for r in out], SKIN, BAY)
        for i in range(1, 8): d.box(lo + .04, hi - .04, ss[i] - .014, ss[i] + .014, -.980, -.955, BAY)
        d.box(lo + .10, lo + .125, ss[0] + .05, ss[-1] - .05, -.980, -.957, BAY); d.box(hi - .125, hi - .10, ss[0] + .05, ss[-1] - .05, -.980, -.957, BAY)
        for i in (1, 3, 5, 7): d.box(hx - inw * .075 - .03, hx - inw * .075 + .03, ss[i] - .035, ss[i] + .035, -.982, -.93, STEEL)
        P[name], P[name[:-1] + 'L'] = d, d.mirror(name[:-1] + 'L')
    c = (SIDE[0] + SIDE[1]) / 2; h = side_at(c, T0, .012); d = Part('BaySideR', h)
    dd = [SIDE[0] + .008 + (SIDE[1] - SIDE[0] - .016) * i / 6 for i in range(7)]; tt = (T0 + .008, .40, .60, T1 - .008)
    curved(d, [[side_at(s, t) for t in tt] for s in dd], [[side_at(s, t, .022) for t in tt] for s in dd], SKIN, BAY)
    P['BaySideR'], P['BaySideL'] = d, d.mirror('BaySideL')


_r = side_at(SR[0] + SR[3] / 2, SR[1], SR[2])
ROCKETS = [(.26, 7.45, -.765, 3.50, .086, 'radar'), (.58, 7.58, -.765, 3.50, .086, 'radar'), (.90, 7.45, -.765, 3.50, .086, 'radar')]
ROCKETS += [(-q[0],) + q[1:] for q in ROCKETS] + [(_r[0], SR[0], _r[2], SR[3], SR[4], 'heat'), (-_r[0], SR[0], _r[2], SR[3], SR[4], 'heat')]

# ---- flat nozzles ----
XA, XB = .13, 1.17
UZ = [(0, .435), (.25, .405), (.55, .355), (.85, .298), (1, .272)]       # outer side of a flap: share of the length, distance from the middle of the engine
IZ = [(1, .258), (.75, .232), (.5, .200), (.3, .235), (.08, .345), (0, .350)]     # inner side, narrowest in the middle
EZ, NS = -.115, 14.93
nose_of = lambda x: NS - .28 * vee(x)                      # front and back edge are pointed
tail_of = lambda x: 16.26 + .52 * vee(x)


def flap(up):
    """upper or lower flap of the nozzle; it swings about its front edge and turns the thrust"""
    k = 1 if up else -1; p = Part('NozUpR' if up else 'NozLowR', (NX, NS, EZ + k * .40)); xs = [XA + .006 + (XB - XA - .012) * i / 10 for i in range(11)]
    def ring(x):
        a, b = nose_of(x), tail_of(x)
        return [(x, a + (b - a) * t, EZ + k * z) for t, z in UZ] + [(x, a + (b - a) * t, EZ + k * z) for t, z in IZ]
    rr = [ring(x) for x in xs]; n = len(rr[0]); v = [q for r in rr for q in r]
    for i in range(len(rr) - 1):
        for j in range(n): p.add([rr[i][j], rr[i + 1][j], rr[i + 1][(j + 1) % n], rr[i][(j + 1) % n]], [(0, 1, 2, 3)], HOT if len(UZ) <= j < n - 1 else METAL)
    p.add(rr[0], [tuple(range(n))], METAL); p.add(rr[-1], [tuple(range(n - 1, -1, -1))], METAL)
    for x in (.33, .49, .81, .97):          # stiffening ribs outside
        a, b = nose_of(x), tail_of(x); f = lambda t: EZ + k * (table(UZ, t)[0])
        p.loft([[(x - w, a + (b - a) * t, f(t) - k * .01), (x - w * .5, a + (b - a) * t, f(t) + k * h), (x + w * .5, a + (b - a) * t, f(t) + k * h), (x + w, a + (b - a) * t, f(t) - k * .01)] for t, w, h in ((.24, .012, 0), (.32, .02, .012), (.75, .02, .012), (.90, .010, 0))], METAL, True, True)
    return p


def nozzle():
    """what does not move: side walls, the hot duct and the turbine at its end"""
    z = Part('NozzleR', (NX, NS, EZ))
    for x0, x1 in ((XA - .035, XA), (XB, XB + .035)):
        prof = [(14.80, .39), (15.0, .385), (15.5, .31), (15.95, .20), (16.22, .07), (16.22, -.07), (15.95, -.20), (15.5, -.31), (15.0, -.385), (14.80, -.39)]
        z.loft([[(x, s, EZ + q) for s, q in prof] for x in (x0, x1)], METAL, True, True)
    N = 48; hw, hh = (XB - XA) / 2 - .004, .335
    def rect(s, g=0.0, w=0.0, r=.44):      # w = share of the circle
        out = []
        for i in range(N):
            a = 2 * pi * i / N; c, q = cos(a), sin(a); m = 1 / max(abs(c), abs(q)); x, y = (hw + g) * max(-1, min(1, c * m)), (hh + g) * max(-1, min(1, q * m))
            out.append((NX + x * (1 - w) + (r + g) * c * w, s, EZ + y * (1 - w) + (r + g) * q * w))
        return out
    z.loft([rect(13.2, .02, 1), rect(14.2, .02, .6), rect(14.78, .02), rect(14.80, .055 - .02), rect(15.02, .02), rect(15.02), rect(14.8), rect(14.2, 0, .6), rect(13.6, 0, 1), rect(13.6, -.26, 1), rect(13.42, -.37, 1)], HOT, True, True)
    at = lambda q, a, s: (NX + q * cos(a), s, EZ + q * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.10, a, 13.70), at(.42, a, 13.78), .013, .013, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.20, .32): z.loft([circ(13.86, q), circ(13.82, q - .022), circ(13.82, q + .022), circ(13.86, q)], STEEL)
    return z


def boom_ring(t, x0=1.205):
    """tail boom: the body goes on beside the nozzles; t = 0 at the end of the body, 1 at the slanted end"""
    f = SE + (18.3 - SE) * t; e = edge(f); xs = [x0 + (e - x0) * i / 6 for i in range(7)]
    at = lambda x: SE + (17.62 + .72 * (x - 1.2) - SE) * t
    up = [(x, at(x), half(f, True, x)) for x in xs]; up[-1] = (e, at(e), table(UP, f)[0] + thick(f))
    lo = [(x, at(x), half(f, False, x)) for x in xs]; lo[-1] = (e, at(e), table(UP, f)[0] - thick(f))
    return up + lo[::-1]


def wing(part, fl, al):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (q[2] - q[1])
    surface(part, [(1.98, 8.80, 14.45), (WX, LE(WX), 14.47), (F0 - .012, LE(F0 - .012), HF(F0) - .004)], [0] * 3, [1] * 3, put, T)      # its root lies inside the body
    mk = lambda xs: [full(x) for x in xs]
    a = mk((F0 - .012, 2.93, 3.7, F1 + .0125)); surface(part, a, [0] * 4, [cut(q) for q in a], put, T)
    a = mk((F1 + .0125, 5.2, F3 + .012)); surface(part, a, [0] * 3, [cut(q) for q in a], put, T)
    c = lambda x: TE(6.0) - (TE(6.0) - 13.80) * (x - 6.0) / (TIP - 6.0)
    surface(part, [(x, LE(x), c(x)) for x in (F3 + .012, 6.3, 6.6)] + [(6.74, LE(6.74), c(6.74)), (TIP, LE(TIP) + .05, 13.78)], [0] * 5, [1] * 5, put, T)
    for p, xs in ((fl, (F0, 2.93, 3.7, F1)), (al, (F2, 5.2, F3))):
        a = mk(xs); surface(p, a, [cut(q) + .007 for q in a], [1] * len(a), put, T)


def build():
    P = {}
    b = Part('Body')
    ss = [0, .04, .12, .25, .5, .75, 1.0, 1.3, 1.64, 2.0, 2.25, 2.5, 2.75, 3.1, 3.5, 3.9, 4.2, 4.55, S0, 4.93, 5.0, 5.2, 5.5, 5.78, 6.1, 6.4, S1, 7.0, MAIN[0], SIDE[0], 8.1, 8.5, 8.57, 8.65, 8.8, 9.05, 9.4, 9.8, 10.25, SIDE[1], MAIN[1], 11.6, 12.0, 12.4, 12.9, 13.4, 13.9, 14.3, 14.65, SE]
    up = [upper_ring(s) for s in ss]; up[-1] = pointed(up[-1], 1); up[-2] = pointed(up[-2], .45)
    n = len(up[0]); m = n // 2; c0, c1 = ss.index(3.1), ss.index(5.0); C = COLS.index(.42)
    b.loft(up, SKIN, closed=False, skip=lambda i, k: c0 <= i < c1 and m - C <= k < m + C)
    i0, i1 = ss.index(S0), ss.index(S1)
    b.loft([lower_ring(s) for s in ss[:i0 + 1]], SKIN, closed=False)
    b.add([p for p in up[0]] + lower_ring(0)[1:-1], [tuple(range(len(up[0]) + len(lower_ring(0)) - 2))[::1]], SKIN)
    lo = []                                      # beside the intakes: with the roof of the slot between body and intake
    for s in [S0 + .001] + ss[i0 + 1:i1] + [S1 - .001]:
        r = lower_ring(s); q = edge(s); zz = table(UP, s)[0] - .012; lo.append([(q, s, zz)] + r + [(-q, s, zz)])
    b.loft(lo, SKIN, closed=False); b.loft([lower_ring(S0), lo[0][1:-1]], SKIN, closed=False)
    aft = [lower_ring(s) for s in ss[i1:]]; aft[-1] = pointed(aft[-1], 1); aft[-2] = pointed(aft[-2], .45); sa = ss[i1:]
    nl = len(aft[0]); bx = len(SIDE_T) + 6; k0, k1 = bx, bx + len(BELLY_X) - 1       # columns of the main bay (1.06 .. .10)
    inmain = lambda i: MAIN[0] - 1e-6 <= sa[i] < MAIN[1] - 1e-6; inside = lambda i: SIDE[0] - 1e-6 <= sa[i] < SIDE[1] - 1e-6
    mir = lambda k: nl - 2 - k
    b.loft(aft, SKIN, closed=False, skip=lambda i, k: (inmain(i) and (k0 <= k < k1 or k0 <= mir(k) < k1)) or (inside(i) and (2 <= k < 5 or 2 <= mir(k) < 5)))
    for q, k in ((up[-1], -1), (aft[-1], 1)):           # rim of the open end, above and below the nozzles
        b.loft([q, [(x, s - .02, z + k * min(.07, .8 * abs(z + .115))) for x, s, z in q]], DARK, closed=False)
    for e in (1, -1):               # the narrow edge itself
        q = [[(e * edge(s), s, table(UP, s)[0] + k * thick(s) - (.012 if k < 0 and S0 < s < S1 else 0)) for k in (1, -1)] for s in ss]
        b.loft(q if e > 0 else [r[::-1] for r in q], SKIN, closed=False)
    # ---- intakes ----
    c = Part('c'); o = cowl(0)
    lip = [shrink(o, .034, .055), shrink(o, .027, -.006), shrink(o, .017, -.020), shrink(o, .007, -.018), shrink(o, .001, .0)]
    c.loft(lip + [cowl(t) for t in (.04, .25, .5, .75, 1)], SKIN, skip=lambda i, k: i >= len(lip) and k >= len(o) - 4)        # its roof is the back of the jet
    c.loft([shrink(o, .036, .050), shrink(cowl(.35), .05), duct(6.80, (.985, .0), (1.74, -.01), (1.40, -.72), (.72, -.74)), duct(7.32, (.80, .14), (1.42, .12), (1.32, -.47), (.76, -.48)), duct(8.2, (.66, .16), (1.16, .16), (1.14, -.36), (.68, -.36)), duct(9.2, (.62, .16), (1.02, .16), (1.02, -.26), (.62, -.26))][::-1], INTAKE)
    c.add(duct(9.2, (.62, .16), (1.02, .16), (1.02, -.26), (.62, -.26)), [tuple(range(len(o)))], INTAKE)
    # ---- tail booms ----
    c.loft([boom_ring(t) for t in (0, .04, .08, .16, .26, .38, .5, .62, .74, .86, .95, 1)], SKIN, False, True)
    b.join(c); b.join(c.mirror('l'))
    # beam between the nozzles
    b.loft([[(-w, s, zb), (-w, s, zt - .03), (-w * .5, s, zt), (w * .5, s, zt), (w, s, zt - .03), (w, s, zb), (w * .5, s, zb - .03), (-w * .5, s, zb - .03)] for s, w, zt, zb in
            ((14.45, .094, .34, -.60), (14.9, .094, .322, -.53), (15.5, .094, .27, -.44), (16.2, .088, .17, -.32), (16.8, .07, .07, -.22), (17.15, .02, -.03, -.12))], SKIN, True, True)
    P['Body'] = b

    r = Part('r'); fl, al = Part('FlaperonR', (F0, HF(F0), WZ(F0))), Part('AileronR', (F2, HA(F2), WZ(F2)))
    wing(r, fl, al)
    # fin: fixed part and rudder
    rud = Part('RudderR', up_fin(R0, RH(R0), 0)); ft = lambda h: (h, FLE(h), FTE(h)); cut = lambda h: (RH(h) - FLE(h)) / (FTE(h) - FLE(h)); TF = .020
    surface(r, [(-.26, 13.1, 16.95), ft(0), ft(R0 - .012)], [0] * 3, [1] * 3, up_fin, TF)
    a = [R0 - .012, 1.1, 1.9, R1 + .012]; surface(r, [ft(h) for h in a], [0] * 4, [cut(h) for h in a], up_fin, TF)
    surface(r, [ft(R1 + .012), ft(FH - .05), (FH, FLE(FH) + .05, FTE(FH) - .03)], [0] * 3, [1] * 3, up_fin, TF)
    a = [R0, 1.1, 1.9, R1]; surface(rud, [ft(h) for h in a], [cut(h) + .010 for h in a], [1] * 4, up_fin, TF)
    P['RudderR'], P['RudderL'] = rud, rud.mirror('RudderL')
    # fairings of the flap drives below the wing
    for x, s0_, s1_, w, h in ((3.05, 13.55, 14.75, .10, .10), (4.52, 13.15, 14.55, .09, .10)):
        z0 = WZ(x) - .045
        r.loft([[(x + w * k * cos(a_), s0_ + (s1_ - s0_) * t, z0 - h * k * sin(a_)) for a_ in (pi * j / 8 for j in range(9))] for t, k in ((0, .05), (.12, .5), (.35, .95), (.6, 1), (.85, .6), (1, .06))], SKIN, True, True)
    # air data probes, wicks
    r.spin((.40, 1.42, -.17), (.52, 1.28, -.20), [(0, .020), (.6, .013), (1, .005)], STEEL, 5)
    for x in (4.9, 5.5): r.tube((x, TE(x) - .01, WZ(x)), (x, TE(x) + .13, WZ(x) - .01), .006, .003, DARK, 3)
    r.name = 'Wings'; r.join(r.mirror('l'))
    # frame of the canopy: a closed strip around the glass
    for e in (1, -1):
        rows = []
        for s in CS:
            cw = table(CANOPY, s)[0]; z, z2 = half(s, True, cw), half(s, True, cw + .05)
            k = max(.12, min(1, (s - 2.46) / .30, (5.42 - s) / .30))            # thin at both ends
            rows.append([(e * (cw + .050 * k), s, z2 - .014), (e * (cw + .026 * k), s, z + .010 * k), (e * (cw + .004), s, z + .036 * k), (e * max(.002, cw - .028), s, z + .036 * k), (e * max(.002, cw - .028), s, z - .03)])
        r.loft(rows, SKIN, True, True)
    hs = [GE, 5.27, 5.36, 5.45, 5.55, 5.65, 5.75]                 # metal rear end of the canopy, runs into the back
    r.loft([[(x, GE, z) for x, _, z in canopy_ring(GE, -.03)]] + [canopy_ring(s, .012) for s in hs] + [[(x * .8, s, z - .06) for x, s, z in canopy_ring(5.75, .012)], [(x, GE + .02, z - .01) for x, _, z in canopy_ring(GE, -.05)]], SKIN)
    # small blade aerials
    blade = lambda x, s, z, h, L: plate(r, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    blade(0, 6.55, half(6.55, True, 0) - .02, .13, .16)
    P['Wings'] = r
    for q, l in ((fl, 'FlaperonL'), (al, 'AileronL')): P[q.name], P[l] = q, q.mirror(l)
    sr = Part('StabR', (2.070, SP, 0))
    surface(sr, STAB, [0] * len(STAB), [1] * len(STAB), lambda x, s, h: (x, s, h), .020)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')
    w = Part('Bays'); q = Part('x'); bays(q); w.join(q); w.join(q.mirror('l')); P['Bays'] = w
    bay_doors(P)

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS if s < GE - .02] + [canopy_ring(GE)], 0, closed=False)
    hud = [(-.085, 2.86, .755), (.085, 2.86, .755), (.075, 2.98, .935), (-.075, 2.98, .935)]
    hud = [(x, s + .02, z - .03) for x, s, z in hud]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g
    # ---- cockpit ----
    c = Part('Cockpit')
    def tub(s, w, z0, z1):            # its rim goes out to the frame of the canopy
        cw = table(CANOPY, s)[0] - .012; w = min(w, cw - .03); z = half(s, True, cw) + .02
        return [(cw, s, z), (w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1), (-cw, s, z)]
    tt = [tub(2.90, .30, .06, .60), tub(3.15, .33, .02, .64), tub(3.4, .345, 0, .68), tub(3.8, .36, 0, .73), tub(4.2, .37, 0, .78), tub(4.7, .40, .02, .85), tub(5.14, .43, .05, .92)]
    c.loft(tt[::-1], COCKPIT, closed=False); c.add(tt[0], [(5, 4, 3, 2, 1, 0)], COCKPIT)
    back = [(x, 5.15, z) for x, _, z in canopy_ring(5.15, -.02)]; c.add(back + [(-.40, 5.15, .05), (.40, 5.15, .05)], [tuple(range(len(back) + 1, -1, -1))], DARK)
    hood = [[(x, s, z) for x, z in ((-w, h - .12), (-w, h * .97), (-w * .55, h + .04), (w * .55, h + .04), (w, h * .97), (w, h - .12))] for s, w, h in ((2.66, .13, .64), (2.86, .23, .69), (3.02, .28, .735))]
    c.loft(hood, DARK, True, True)
    g18.crew(c, *CREW)
    c.box(-.33, .33, 4.62, 5.10, .05, .93, DARK, .9, .10)
    for q in range(3): c.box(-.22 + q * .16, -.10 + q * .16, 4.75, 5.02, .93, .985, COCKPIT, .85)
    P['Cockpit'] = c

    z = nozzle(); P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')
    for u in (True, False): q = flap(u); P[q.name], P[q.name[:-1] + 'L'] = q, q.mirror(q.name[:-1] + 'L')
    for i, q in enumerate(ROCKETS, 1):
        p = Part(f'Rocket{i}', (q[0], q[1] + q[3] / 2, q[2])); missile(p, *q); P[p.name] = p

    # ---- landing gear ----
    N0 = 5.42; ng = Part('GearNose', (0, N0, -.95)); w0 = G + .30
    wheel(ng, (0, N0 + .08, w0), .30, .20)
    ng.tube((0, N0, -.92), (0, N0 + .02, -1.42), .070, .064, WHITE, 11); ng.tube((0, N0 + .02, -1.38), (0, N0 + .03, w0 + .36), .046, .046, STEEL, 9)
    for e in (1, -1):
        ng.box(min(e * .115, e * .155), max(e * .115, e * .155), N0 - .02, N0 + .14, w0 - .05, w0 + .36, WHITE, .9, .02)       # fork
        ng.spin((e * .13, N0 - .13, -1.24), (e * .13, N0 - .03, -1.24), [(0, .062), (1, .042)], LIGHT, 10)
        ng.tube((e * .13, N0 + .62, -.96), (e * .05, N0 + .05, -1.30), .022, .022, WHITE, 7)
        ng.tube((e * .05, N0 + .08, -.95), (e * .06, N0 + .08, -1.62), .010, .010, DARK, 3)
    ng.box(-.155, .155, N0 - .03, N0 + .12, w0 + .34, w0 + .42, WHITE, .8, .02); ng.tube((-.16, N0 + .08, w0), (.16, N0 + .08, w0), .030, .030, STEEL, 7)
    ng.tube((-.14, N0 - .05, -1.24), (.14, N0 - .05, -1.24), .014, .014, WHITE, 5)
    for q in (-1.08, -1.36, -1.43): ng.spin((0, N0 + .01, q), (0, N0 + .01, q - .045), [(0, .084), (1, .084)], STEEL, 10)
    for a, c_ in (((0, N0 + .07, -1.40), (0, N0 + .22, -1.47)), ((0, N0 + .22, -1.47), (0, N0 + .08, w0 + .42))): ng.tube(a, c_, .022, .018, STEEL, 5)
    P['GearNose'] = ng
    M, X = 11.75, 1.70; mg = Part('GearMainR', (1.45, M, -.72)); w1 = G + .47
    wheel(mg, (X, M + .10, w1), .47, .30)
    mg.tube((1.40, M, -.62), (1.44, M + .02, -1.24), .096, .086, WHITE, 12); mg.tube((1.44, M + .02, -1.20), (1.46, M + .10, w1 - .02), .060, .060, STEEL, 10)
    mg.tube((1.42, M + .10, w1), (X + .14, M + .10, w1), .064, .050, STEEL, 9)
    mg.tube((1.36, M - .85, -.92), (1.43, M - .02, -1.18), .040, .036, WHITE, 8); mg.tube((1.08, M + .30, -.94), (1.41, M + .04, -1.14), .034, .034, WHITE, 7)
    mg.spin((X - .18, M + .10, w1), (X - .09, M + .10, w1), [(0, .22), (.5, .26), (1, .26)], DARK, 12)
    for q in range(8):
        a = pi * q / 4; c_ = (M + .10 + .165 * cos(a), w1 + .165 * sin(a)); mg.tube((X + .08, *c_), (X + .102, *c_), .016, .016, STEEL, 3)
    for q in (-.98, -1.16, -1.23): mg.spin((1.435, M + .015, q), (1.435, M + .015, q - .05), [(0, .112), (1, .112)], STEEL, 10)
    for a, c_ in (((1.44, M + .12, -1.24), (1.45, M + .32, -1.40)), ((1.45, M + .32, -1.40), (1.46, M + .17, w1 + .08))): mg.tube(a, c_, .030, .024, STEEL, 5)
    mg.tube((1.53, M + .05, -.72), (1.53, M + .08, -1.60), .012, .012, DARK, 3); mg.tube((1.36, M - .05, -.8), (1.37, M + .02, -1.52), .012, .012, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.20, 5.4, -.985))
    plate(dn, [(.20, 4.72, -.965), (.20, 6.10, -.985), (.30, 6.02, -1.30), (.30, 4.80, -1.28)], (.022, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    a, q = side_at(11.15 + .1, .30), side_at(12.55, .30); dm = Part('DoorMainR', side_at(11.9, .30))
    plate(dm, [a, q, (q[0] + .52, 12.42, q[2] - .72), (a[0] + .52, 11.42, a[2] - .72)], (.022, 0, .014), SKIN)          # big door, opens outwards
    di = Part('x'); plate(di, [(1.04, 11.30, -.99), (1.04, 12.50, -.915), (.98, 12.40, -1.30), (.98, 11.40, -1.32)], (-.022, 0, 0), SKIN); dm.join(di)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # dark openings of the gear
    w = Part('GearWells')
    q = [[(-.18 + .36 * i / 4, 4.72 + 1.38 * j / 7, half(4.72 + 1.38 * j / 7, False, abs(-.18 + .36 * i / 4)) - .006) for i in range(5)] for j in range(8)]
    w.loft(q[::-1], DARK, closed=False)
    for e in (1, -1):
        rows = []
        for j in range(9):
            s = 11.28 + 1.24 * j / 8; L = low(s); a = side_at(s, .30, -.007); k = len(SIDE_T)
            pts = [(a[0], a[2])] + [(x + .004, z - .006) for x, z in (L[4], L[5], L[6])] + [(x + .003, z - .006) for x, z in L[k:k + 6]] + [(1.06, L[k + 6][1] - .007)]
            rows.append([(e * x, s, z) for x, z in pts])
        w.loft(rows if e > 0 else rows[::-1], DARK, closed=False)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); print(len(P), {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}, sum(sum(len(f) - 2 for f in p.f) for p in P.values()))
