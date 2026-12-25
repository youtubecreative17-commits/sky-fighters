"""Shape of the Su-57 in metres: x = right wing, s = distance back from the nose tip, z = up (0 = wing root).
Proportions of the real jet (20.1 x 14.1 x 4.6 m, wing leading edge 48 degrees); the reference sheet gives only the general look.
Tools (Part, surface, missile...) come from the F-16, pilot and bomb from the F/A-18; build.py turns the pieces into meshes."""
import math, os, importlib.util


def _load(name, *path):
    s = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', *path))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


g18 = _load('geo18', 'fa18', 'geo.py'); g16 = g18.g16
Part, table, surface, missile, wheel, plate, round_off = g16.Part, g16.table, g16.surface, g16.missile, g16.wheel, g16.plate, g16.round_off
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
BAY = 19             # light paint inside the weapon bays (17, 18 = bomb and its bands)
G = -2.25            # the ground under the wheels
LENGTH, SPAN = 20.1, 14.1
EX, EZ, ER = 1.50, -.16, .68      # middle and radius of an engine at the back
NS = 17.55           # here the nozzle begins
sin, cos, pi, tan = math.sin, math.cos, math.pi, math.tan

# s, half width, top, middle, bottom, half width with the lifting body, half thickness at its edge
BODY = [
    (0.00, .012, -.148, -.16, -.172, .012, 0),
    (0.12, .070, -.090, -.16, -.230, .070, 0),
    (0.45, .170, .000, -.145, -.315, .170, 0),
    (1.00, .295, .115, -.12, -.420, .295, 0),
    (1.60, .405, .225, -.09, -.510, .405, 0),
    (2.20, .500, .325, -.06, -.580, .500, 0),
    (2.90, .585, .430, -.02, -.640, .585, 0),
    (3.60, .640, .530, .02, -.685, .645, .01),
    (4.30, .675, .600, .05, -.710, .720, .03),
    (5.00, .700, .650, .06, -.730, .840, .05),
    (5.80, .720, .720, .05, -.745, 1.04, .07),
    (6.60, .780, .930, .04, -.755, 1.30, .09),
    (7.05, .870, 1.00, .03, -.760, 1.35, .10),
    (7.40, .950, 1.01, .03, -.765, 1.36, .11),
    (7.70, .950, 1.00, .03, -.765, 1.37, .12),
    (8.70, .950, .975, .02, -.775, 1.99, .16),
    (9.70, .950, .935, .02, -.780, 2.62, .20),
    (10.1, .950, .915, .02, -.780, 2.69, .21),
    (11.0, .950, .870, .01, -.780, 2.72, .23),
    (12.5, .950, .780, .0, -.780, 2.72, .24),
    (14.0, .950, .680, .0, -.780, 2.70, .23),
    (15.2, .950, .590, -.01, -.765, 2.64, .21),
    (16.2, .950, .520, -.02, -.720, 2.56, .18),
    (17.0, .860, .460, -.03, -.600, 2.52, .15),
    (17.45, .74, .430, -.04, -.500, 2.50, .12),
    (17.47, .74, .430, -.04, -.500, .74, 0),
    (18.2, .620, .370, -.05, -.420, .62, 0),
    (19.1, .420, .240, -.06, -.300, .42, 0),
    (19.8, .200, .090, -.06, -.180, .20, 0),
    (20.1, .030, -.03, -.06, -.090, .03, 0),
]
BX = .50             # half width of the weapon bays; one of the columns of the body must run there
COLS = (0, .156, .309, .42, BX / .95, .65, .77, .87, .945, .985)
OUTER = (.07, .14, .22, .31, .40, .49, .58, .66, .74, .82, .90, .96)
BAYS = ((7.40, 11.70), (12.0, 16.2))


def half(s, up, x):
    b, zt, ze, zb, xs, th = table(BODY, s)
    x = abs(x)
    h = (zt - ze) if up else (ze - zb)
    if up: n = table([(0, 2.0), (6, 2.0), (8.5, 1.7), (17.4, 1.7), (17.5, 2.2), (20, 2.2)], s)[0]
    else: n = table([(0, 2.0), (3, 2.2), (5, 2.8), (7.4, 6), (16.2, 6), (17.4, 3), (20, 2.4)], s)[0]
    a = h * max(0, 1 - min(1, x / b)**n)**(1 / n)
    m = table([(0, 2.0), (7, 2.0), (10, 2.6), (17.4, 3.0)], s)[0]
    c = th * max(0, 1 - min(1, x / xs)**m)**(1 / m)
    k = table([(0, 3), (6.5, 3), (9.5, 1.9), (17.4, 1.9)], s)[0] if up else 3      # smaller = a softer foot of the spine
    r = (a**k + c**k)**(1 / k)
    if up and 10 < s < 17.46:       # the upper side rises softly over the engines
        R = table(TUBE, s)[10] + .03 * (1 - max(0, s - 16) / 1.5); f = min(1, (s - 10) / 5); f = f * f * (3 - 2 * f)
        q = max(0, 1 - ((x - EX) / (R + .12 * (1 - f)))**2)**.5 * (R + EZ - ze) * f
        r = (r**5 + q**5)**.2
    return ze + r if up else ze - r


def body_ring(s):
    b, zt, ze, zb, xs, th = table(BODY, s)
    xx = [b * c for c in COLS]
    xx += [xx[-1] + (xs - xx[-1]) * t for t in OUTER]
    r = [(x, s, half(s, True, x)) for x in xx] + [(xs, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- engine tube: a slanted box at the intake, round at the nozzle ----
# s, top inner x,z, top outer x,z, bottom outer x,z, bottom inner x,z, corner radius, share of the circle, its radius
TUBE = [
    (7.45, .99, -.14, 2.36, -.16, 1.98, -1.00, .99, -1.03, .085, 0, .74),
    (8.60, .97, -.10, 2.44, -.12, 2.08, -1.05, .97, -1.07, .10, 0, .74),
    (10.0, .92, -.02, 2.46, -.05, 2.14, -1.08, .92, -1.10, .16, 0, .75),
    (11.5, .88, .10, 2.42, .05, 2.18, -1.08, .88, -1.10, .22, .08, .76),
    (13.0, .84, .26, 2.34, .22, 2.22, -1.04, .84, -1.06, .30, .30, .76),
    (14.5, .80, .42, 2.24, .40, 2.22, -.98, .80, -.98, .36, .65, .755),
    (16.0, .78, .52, 2.22, .52, 2.22, -.88, .78, -.88, .40, .95, .735),
    (17.0, .80, .52, 2.20, .52, 2.20, -.86, .80, -.86, .40, 1, .71),
    (NS, .80, .52, 2.20, .52, 2.20, -.86, .80, -.86, .40, 1, ER),
]
NT = 40


def tube(s, k=1.0, inset=0.0, at=None):
    """ring of the tube at s; k, inset make it smaller (inner side); right engine, clockwise from the top inner corner"""
    r = table(TUBE, s)
    q = [(r[0], r[1]), (r[2], r[3]), (r[4], r[5]), (r[6], r[7])]
    c = (sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
    dense = []
    for i in range(4):          # points along the sides, so that round_off cuts only the corners
        a, b = q[i], q[(i + 1) % 4]
        dense += [(a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8) for t in range(8)]
    box = round_off(dense, r[8] * .8, NT)
    out = []
    for i, p in enumerate(box):
        a = math.radians(135) - 2 * pi * i / NT
        w = r[9]
        x, z = p[0] * (1 - w) + (EX + r[10] * cos(a)) * w, p[1] * (1 - w) + (EZ + r[10] * sin(a)) * w
        d = math.hypot(x - c[0], z - c[1])
        kk = k * (1 - inset / d)
        out.append((c[0] + (x - c[0]) * kk, s if at is None else at, c[1] + (z - c[1]) * kk))
    return out


RAKE, SWEEP = 1.0, .75          # the lower lip stands this much behind the upper one, the outer edge behind the inner one


def raked(ring, k=1.0):
    return [(x, s + k * (RAKE * min(1, max(0, (-.14 - z) / .88)) + SWEEP * min(1, max(0, (x - 1.0) / 1.36))), z) for x, s, z in ring]


# ---- wing ----
SW = tan(math.radians(48))
WX = 2.74                                    # the wing begins here
LE = lambda x: 9.0 + SW * (x - WX)
TE = lambda x: 16.05 - .25 * (x - 2.5)
HINGE = lambda x: TE(x) - 1.18 + .085 * (x - WX)
WZ = lambda x: -.022 * (x - 2.5)
F0, F1, F2, F3 = 2.76, 4.86, 4.885, 6.62      # flaperon, aileron
TIP = 7.05


def wing(part, flap, ail):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (q[2] - q[1])
    T = .023
    surface(part, [(2.30, 10.0, 16.0), (2.62, 9.72, TE(2.62)), (WX, LE(WX), TE(WX)), full(F0 - .012)], [0] * 4, [1] * 4, put, T)     # its root lies inside the body
    a = [full(F0 - .012), full(3.4), full(4.1), full(F1 + .0125)]
    surface(part, a, [0] * 4, [cut(q) for q in a], put, T)
    a = [full(F1 + .0125), full(5.7), full(F3 + .012)]
    surface(part, a, [0] * 3, [cut(q) for q in a], put, T)
    surface(part, [full(F3 + .012), full(6.80), (7.0, LE(7.0) + .10, TE(7.0) - .03), (TIP, LE(TIP) + .24, TE(TIP) - .10)], [0] * 4, [1] * 4, put, T)
    for p, x0, x1 in ((flap, F0, F1), (ail, F2, F3)):
        a = [full(x0), full((x0 + x1) / 2), full(x1)]
        surface(p, a, [cut(q) + .008 for q in a], [1] * 3, put, T)


# ---- movable front part of the lifting body, above the intake ----
VX0, VX1 = 1.385, 2.725
VLE = lambda x: 6.62 + (9.0 - 6.62) * (x - 1.36) / (2.74 - 1.36)
VTE = lambda x: 7.66 + (9.70 - 7.66) * (x - 1.36) / (2.62 - 1.36)


def levcon(part):
    a = [(x, VLE(x), VLE(x) + 2 * (VTE(x) - VLE(x))) for x in (VX0, 1.7, 2.1, 2.45, VX1)]
    a[-1] = (VX1, VLE(VX1), VLE(VX1) + 2 * (LE(WX) + .72 - VLE(VX1)))
    surface(part, a, [0] * 5, [.5] * 5, lambda x, s, h: (x, s, .025 + h), .048)


# ---- fins: the whole fin turns ----
CANT = math.radians(26)
FX, FZ, FH = 2.32, .34, 2.24
up_fin = lambda h, s, t: (FX + h * sin(CANT) + t * cos(CANT), s, FZ + h * cos(CANT) - t * sin(CANT))
FLE = lambda h: 14.55 + 1.08 * h
FTE = lambda h: 17.42 + .30 * h
FP = 16.35           # its axis

CANOPY = [(3.15, .06, .475), (3.28, .18, .55), (3.52, .29, .68), (3.9, .39, .88), (4.35, .455, 1.09), (4.8, .485, 1.25), (5.2, .495, 1.335), (5.6, .49, 1.365), (6.0, .47, 1.345),
          (6.4, .43, 1.27), (6.8, .36, 1.16), (7.15, .25, 1.06)]
CS = [3.15, 3.19, 3.28, 3.39] + [3.52 + .121 * i for i in range(31)]
BOW = 4.36
CREW = (.42, .06)


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s)
    w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .10 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


# ---- side bay with one short rocket, behind it the main gear ----
# s, inner top x, inner low x,z, keel inner x,z, keel outer x,z, outer top x
POD = [
    (8.75, 2.44, 2.47, -.10, 2.52, -.13, 2.54, -.13, 2.60),
    (9.10, 2.36, 2.40, -.24, 2.56, -.36, 2.60, -.36, 2.84),
    (9.50, 2.30, 2.34, -.42, 2.56, -.66, 2.61, -.66, 3.06),
    (10.0, 2.28, 2.32, -.50, 2.56, -.76, 2.61, -.76, 3.12),
    (12.45, 2.28, 2.32, -.50, 2.56, -.76, 2.61, -.76, 3.12),
    (12.80, 2.24, 2.28, -.58, 2.48, -.77, 2.70, -.75, 3.14),
    (13.90, 2.20, 2.22, -.60, 2.40, -.74, 2.78, -.70, 3.14),
    (14.70, 2.20, 2.22, -.45, 2.36, -.52, 2.70, -.48, 3.02),
    (15.50, 2.20, 2.24, -.22, 2.34, -.25, 2.52, -.23, 2.74),
]
SIDE = (9.50, 12.45)


def pod_ring(s):
    a, bx, bz, cx, cz, dx, dz, e = table(POD, s)
    top = -.02
    return [(a, s, top), (e, s, top), (e, s, -.10), (dx, s, dz), (cx, s, cz), (bx, s, bz)]


def curved(part, pts, inner, m, back):
    """thin shell: pts = rows of points, inner = the same points moved inwards; m outside, back inside and on the edges"""
    r, c = len(pts), len(pts[0]); v = [p for q in pts for p in q] + [p for q in inner for p in q]; o = r * c
    f = [(i * c + k, i * c + k + 1, (i + 1) * c + k + 1, (i + 1) * c + k) for i in range(r - 1) for k in range(c - 1)]
    part.add(v, f, m)
    g = [tuple(o + i for i in reversed(q)) for q in f]
    rim = [k for k in range(c)] + [i * c + c - 1 for i in range(1, r)] + [(r - 1) * c + k for k in range(c - 2, -1, -1)] + [i * c for i in range(r - 2, 0, -1)]
    g += [(b, a, a + o, b + o) for a, b in zip(rim, rim[1:] + rim[:1])]
    part.add(v, g, back)


def bays(w):
    """walls, frames, pipes and launchers of the two bays between the engines"""
    top = -.12
    for n, (s0, s1) in enumerate(BAYS):
        zz = lambda s: half(s, False, BX)
        ss = [s0 + (s1 - s0) * i / 10 for i in range(11)]
        for e in (1, -1):       # side walls look inwards
            q = [[(e * BX, s, zz(s)), (e * BX, s, top)] for s in ss]
            w.loft(q if e < 0 else q[::-1], BAY, closed=False)
            for i in range(1, 10):          # frames
                x0, x1 = sorted((e * BX, e * (BX - .045)))
                w.box(x0, x1, ss[i] - .02, ss[i] + .02, zz(ss[i]) + .03, top, BAY)
            w.tube((e * (BX - .055), s0 + .05, -.30), (e * (BX - .055), s1 - .05, -.30), .014, .014, STEEL, 4)
            w.tube((e * (BX - .06), s0 + .05, -.38), (e * (BX - .06), s1 - .05, -.38), .020, .020, SEEKER, 4)
        w.add([(-BX, s0, top), (BX, s0, top), (BX, s1, top), (-BX, s1, top)], [(3, 2, 1, 0), (0, 1, 2, 3)], BAY)
        for s, f in ((s0, (0, 1, 2, 3)), (s1, (3, 2, 1, 0))):
            w.add([(-BX, s, zz(s)), (BX, s, zz(s)), (BX, s, top), (-BX, s, top)], [f, f[::-1]], BAY)
        for i in range(1, 10): w.box(-BX + .05, BX - .05, ss[i] - .018, ss[i] + .018, top - .045, top, BAY)
        w.box(-.05, .05, s0 + .10, s1 - .10, top - .10, top, BAY, .7)            # beam in the middle with cables
        w.tube((-.03, s0 + .1, top - .115), (-.03, s1 - .1, top - .115), .012, .012, DARK, 3); w.tube((.03, s0 + .1, top - .115), (.03, s1 - .1, top - .115), .012, .012, DARK, 3)
        c = (s0 + s1) / 2
        for e in (1, -1):
            w.box(e * .25 - .06, e * .25 + .06, c - 1.05, c + 1.05, top - .15, top - .02, STEEL, .8, .08)
            for d in (-.62, .62):
                w.box(e * .25 - .075, e * .25 + .075, c + d - .10, c + d + .10, top - .185, top - .10, DARK, .8)
                w.tube((e * .25, c + d, top - .05), (e * .25, c + d - .30, top - .13), .022, .022, WHITE, 5)


def bay_doors(P):
    for n, (s0, s1) in enumerate(BAYS, 1):
        d = Part(f'Bay{n}R', (BX, (s0 + s1) / 2, half((s0 + s1) / 2, False, BX) + .012))
        ss = [s0 + .008 + (s1 - s0 - .016) * i / 8 for i in range(9)]
        xx = [.004, .13, .26, .38, BX - .006]
        out = [[(x, s, half(s, False, x)) for x in xx] for s in ss]
        inn = [[(min(max(x, .012), BX - .02), s, z + .022) for x, s, z in r] for r in out]
        curved(d, out, inn, SKIN, BAY)
        for i in range(1, 8): d.box(.04, BX - .06, ss[i] - .014, ss[i] + .014, out[i][2][2] + .020, out[i][2][2] + .045, BAY)
        for i in (1, 3, 5, 7): d.box(BX - .10, BX - .03, ss[i] - .035, ss[i] + .035, out[i][4][2] + .018, out[i][4][2] + .06, STEEL)
        d.box(.03, .055, ss[0] + .05, ss[-1] - .05, out[4][1][2] + .020, out[4][1][2] + .043, BAY)
        P[d.name], P[f'Bay{n}L'] = d, d.mirror(f'Bay{n}L')


def side_bay(r, w, P):
    ss = [8.75, 8.9, 9.1, 9.3, SIDE[0], 10.0, 10.8, 11.6, SIDE[1], 12.8, 13.3, 13.9, 14.3, 14.7, 15.1, 15.5]
    rr = [pod_ring(s) for s in ss]; a, b = ss.index(SIDE[0]), ss.index(SIDE[1])
    r.loft(rr[::-1], SKIN, True, True, skip=lambda i, k: (len(ss) - 1 - b) <= i < (len(ss) - 1 - a) and k == 2)
    for q in rr[a:b]: pass
    inn = [[(p[0] + (.02 if k in (0, 5) else -.02 if k == 2 else 0), p[1], p[2] + (.02 if k in (3, 4, 5) else 0)) for k, p in enumerate(q)] for q in rr[a:b + 1]]
    half_ring = [[q[3], q[4], q[5], (q[0][0], q[0][1], -.10), (q[1][0], q[1][1], -.10)] for q in inn]
    w.loft(half_ring, BAY, closed=False)
    for q, f in ((half_ring[0], 1), (half_ring[-1], -1)): w.add(q, [tuple(range(5))[::f], tuple(range(5))[::-f]], BAY)
    d = Part('BaySideR', (3.10, sum(SIDE) / 2, -.105))
    dd = [SIDE[0] + .008 + (SIDE[1] - SIDE[0] - .016) * i / 6 for i in range(7)]; out, inn = [], []
    for s in dd:
        q = pod_ring(s); A, B = q[2], q[3]
        row = [tuple(A[i] + (B[i] - A[i]) * t for i in range(3)) for t in (.012, .35, .68, .988)]
        n = (-(B[2] - A[2]), B[0] - A[0]); L = -math.hypot(*n); n = (n[0] / L * .022, n[1] / L * .022)
        if n[1] < 0: n = (-n[0], -n[1])
        out.append(row); inn.append([(x + n[0], y, z + n[1]) for x, y, z in row])
    curved(d, out, inn, SKIN, BAY)
    P['BaySideR'], P['BaySideL'] = d, d.mirror('BaySideL')
    w.box(2.60, 2.68, 10.1, 12.0, -.235, -.09, STEEL, .8, .05)          # rail


ROCKETS = [(.25, 7.70, -.485, 3.70, .092, 'radar'), (-.25, 7.70, -.485, 3.70, .092, 'radar'), (2.64, 9.62, -.345, 2.75, .078, 'heat'), (-2.64, 9.62, -.345, 2.75, .078, 'heat')]
BOMBS = [(.25, 12.95, -.47), (-.25, 12.95, -.47)]


def build():
    P = {}
    b = Part('Body')
    ss = [0, .05, .12, .25, .45, .7, 1.0, 1.3, 1.6, 1.9, 2.2, 2.55, 2.9, 3.25, 3.6, 3.75, 4.0, 4.3, 4.65, 5.0, 5.4, 5.8, 6.2, 6.6, 6.85, 7.05, 7.4, 7.7, 8.1, 8.7, 9.2, 9.7, 10.1, 10.5, 11.0, 11.7, 12.0, 12.5, 13.2, 14.0, 14.6, 15.2, 15.7, 16.2,
          16.6, 17.0, 17.25, 17.45, 17.47, 17.8, 18.2, 18.65, 19.1, 19.5, 19.8, 20.0, 20.1]
    ss = sorted(ss + [(p + q) / 2 for p, q in zip(ss, ss[1:]) if q < 8.8 and q - p > .16])
    rings = [body_ring(s) for s in ss]
    n = len(rings[0]); mid = 2 * (len(COLS) + len(OUTER)); C = COLS.index(BX / .95)
    c0, c1 = ss.index(3.75), ss.index(6.6); holes = [(ss.index(p), ss.index(q)) for p, q in BAYS]
    b.loft(rings, SKIN, True, True, skip=lambda i, k: (c0 <= i < c1 and (k < C or k >= n - C)) or (mid - C <= k < mid + C and any(p <= i < q for p, q in holes)))

    r = Part('r')
    # ---- engine tube with the raked intake ----
    st = [7.45, 7.7, 8.0, 8.4, 8.9, 9.5, 10.2, 11.0, 11.8, 12.6, 13.4, 14.2, 15.0, 15.7, 16.4, 17.0, NS]
    blend = lambda s: max(0, 1 - (s - 7.45) / 3.2)      # the slope of the lip fades out along the tube
    lip = [raked(tube(7.45, 1, i, at=a)) for i, a in ((.052, 7.495), (.040, 7.435), (.026, 7.412), (.012, 7.412), (.002, 7.435))]
    r.loft(lip + [raked(tube(s), blend(s)) for s in st], SKIN)
    r.loft([raked(tube(7.45, 1, .054, at=7.4975)), raked(tube(7.7, 1, .075), blend(7.7)), raked(tube(8.4, .95, .06), blend(8.4)), raked(tube(9.2, .87, .06), blend(9.2)), raked(tube(10.2, .75, .05), blend(10.2)), tube(11.4, .55)][::-1], INTAKE, True)
    ring = lambda s, q: [(EX + q * cos(math.radians(135) - 2 * pi * i / NT), s, EZ + q * sin(math.radians(135) - 2 * pi * i / NT)) for i in range(NT)]
    r.loft([ring(NS, ER), ring(NS + .03, ER - .02), ring(NS + .03, .50)], SKIN)
    fl, al = Part('FlaperonR', (F0, HINGE(F0), WZ(F0))), Part('AileronR', (F2, HINGE(F2), WZ(F2)))
    wing(r, fl, al)
    lv = Part('LevconR', (VX0, VTE(VX0), .025)); levcon(lv)
    # shelf outside the nozzle: tail plane and foot of the fin
    r.loft([[(2.02, s, EZ - h * .6), (w, s, -.02 - h * .45), (w, s, -.02 + h * .45), (2.02, s, .02 + h)] for s, w, h in ((16.0, 2.46, .10), (16.8, 2.56, .20), (17.6, 2.56, .20), (18.1, 2.50, .14), (18.35, 2.40, .04))], SKIN, True, True)
    # foot of the fin with the small air scoop in front
    foot = lambda s, w, z: [(FX + dx * w, s, zz) for dx, zz in ((-1, -.02), (-.92, z * .6), (-.55, z), (.75, z + .02), (1.05, z * .6), (1.1, -.02))]
    r.loft([foot(s, w, z) for s, w, z in ((13.80, .150, .37), (14.2, .165, .385), (15.0, .165, .375), (16.4, .15, .35), (17.4, .10, .30), (17.95, .03, .14))], SKIN, closed=False)
    q = foot(13.80, .150, .37); i_ = foot(13.80, .125, .335)
    r.loft([i_, q], SKIN, closed=False)
    r.loft([foot(14.3, .10, .28), i_], INTAKE, closed=False); r.add(foot(14.3, .10, .28), [(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)], DARK)
    w = Part('Bays'); bays(w)
    rw = Part('x'); side_bay(r, rw, P); w.join(rw); w.join(rw.mirror('l')); P['Bays'] = w
    # wicks
    wick = lambda a, t: r.tube(a, t, .006, .003, DARK, 3)
    for x in (5.3, 5.9, 6.4): wick((x, TE(x) - .01, WZ(x)), (x, TE(x) + .15, WZ(x) - .01))
    # air data probes on the nose
    r.spin((.375, 1.50, -.10), (.50, 1.36, -.13), [(0, .022), (.6, .014), (1, .006)], STEEL, 6)
    # side aerial of the radar and sensors in front of the cockpit
    r.spin((.52, 2.62, .12), (.60, 2.60, .14), [(0, .06), (.6, .052), (1, .02)], DARK, 8)
    r.name = 'Wings'; r.join(r.mirror('l')); P['Wings'] = r

    # ---- frame of the canopy ----
    for e in (1, -1):
        rows = []
        for s in CS:
            cw, top = table(CANOPY, s)
            z, z2 = half(s, True, cw), half(s, True, cw + .05)
            q = [(e * (cw + .055), s, z2 - .012), (e * (cw + .03), s, z + .012), (e * (cw + .006), s, z + .045), (e * (cw - .03), s, z + .045)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    zf = half(3.15, True, .03)
    b.loft([[(.115, 3.15, zf - .02), (.09, 3.15, zf + .012), (.066, 3.15, zf + .045), (-.066, 3.15, zf + .045), (-.09, 3.15, zf + .012), (-.115, 3.15, zf - .02)],
            [(.05, 3.07, zf - .04), (.04, 3.07, zf - .03), (.03, 3.07, zf - .024), (-.03, 3.07, zf - .024), (-.04, 3.07, zf - .03), (-.05, 3.07, zf - .04)]], SKIN, closed=False)
    b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.025)] if g_ is None else canopy_ring(s, g_) for s, g_ in ((BOW, None), (BOW, .014), (BOW + .085, .014))] + [[(x, BOW + .085, z) for x, _, z in canopy_ring(BOW + .085, -.025)]], SKIN, closed=False)
    # back of the canopy: metal hood that runs into the spine
    hs = [6.28, 6.45, 6.65, 6.85, 7.0, 7.15]
    b.loft([[(x, 6.28, z) for x, _, z in canopy_ring(6.28, -.025)]] + [canopy_ring(s, .014) for s in hs], SKIN, closed=False)
    # ball of the infrared sight, to the right before the windscreen; second one behind the cockpit
    zi = half(2.86, True, .17); b.spin((.17, 2.86, zi - .05), (.17, 2.86, zi + .055), [(0, .11), (.6, .105), (1, .085)], SKIN, 9); b.ball((.17, 2.85, zi + .075), (.080, .080, .080), VISOR, 9, 5)
    zi = half(7.75, True, 0); b.spin((0, 7.75, zi - .03), (0, 7.75, zi + .04), [(0, .11), (1, .09)], SKIN, 8); b.ball((0, 7.75, zi + .045), (.075, .075, .07), VISOR, 8, 4)
    # aerials
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    blade(0, 9.3, half(9.3, True, 0) - .02, .18, .20); blade(0, 4.6, half(4.6, False, 0) + .02, -.17, .16)
    # muzzle of the gun beside the cockpit, right side only
    zg = half(6.30, True, .98)
    b.spin((.98, 6.02, zg - .03), (.99, 7.0, zg + .02), [(0, .055), (.05, .072), (.5, .075), (1, .02)], SKIN, 8, False); b.spin((.98, 6.025, zg - .03), (.98, 6.3, zg - .01), [(0, .052), (.1, .034), (1, .03)], DARK, 8, True)
    P['Body'] = b
    for q, l in ((fl, 'FlaperonL'), (al, 'AileronL'), (lv, 'LevconL')): P[q.name], P[l] = q, q.mirror(l)
    # ---- fins ----
    rud = Part('RudderR', up_fin(.02, FP, 0))
    full = lambda h: (h, FLE(h), FTE(h))
    surface(rud, [full(.03), full(.75), full(1.5), full(FH - .10), (FH, FLE(FH) + .14, FTE(FH) - .05)], [0] * 5, [1] * 5, up_fin, .024)
    P['RudderR'], P['RudderL'] = rud, rud.mirror('RudderL')
    # ---- tail planes ----
    sr = Part('StabR', (2.58, 17.55, -.02)); d = math.radians(2)
    put = lambda x, s, h: (2.58 + (x - 2.58) * cos(d) + h * sin(d), s, -.02 - (x - 2.58) * sin(d) + h * cos(d))
    surface(sr, STAB, [0] * len(STAB), [1] * len(STAB), put, .020)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')
    bay_doors(P)

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS if s < 6.4][::-1], 0, closed=False)
    hud = [(-.085, 3.96 - .72 + CREW[0], .70 + .04), (.085, 3.96 - .72 + CREW[0], .74), (.075, 4.06 - .72 + CREW[0], .95), (-.075, 4.06 - .72 + CREW[0], .95)]
    hud = [(x, s + .02, z) for x, s, z in hud]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    c.loft([tub(3.62, .28, .10, .52), tub(4.2, .345, -.03, .58), tub(5.0, .365, -.03, .63), tub(5.8, .375, 0, .70), tub(6.58, .40, .05, .86)], COCKPIT, closed=False)
    c.add(tub(6.58, .40, .05, .86), [(3, 2, 1, 0)], COCKPIT); c.add(tub(3.62, .28, .10, .52), [(0, 1, 2, 3)], COCKPIT)
    hood = [[(x, s, z) for x, z in ((-w, h - .10), (-w, h * .97), (-w * .55, h + .05), (w * .55, h + .05), (w, h * .97), (w, h - .10))] for s, w, h in ((3.42, .15, .55), (3.62, .24, .63), (3.86, .28, .70))]
    c.loft(hood, DARK, True, True)
    c.box(-.10, .10, 3.54, 3.80, .70, .755, DARK, .8, .05)
    g18.crew(c, *CREW)
    c.box(-.33, .33, 5.72, 6.5, .05, .84, DARK, .9, .10)             # equipment behind the seat
    for q in range(3): c.box(-.22 + q * .16, -.10 + q * .16, 5.95, 6.35, .84, .90, COCKPIT, .85)
    P['Cockpit'] = c

    # ---- nozzles: 16 petals each, behind a dark metal ring ----
    z = Part('NozzleR', (EX, NS, EZ)); Q = 16; petal = 2 * pi / Q
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.045, 1, 0), (.06, 0, .2), (.35, -.14, .95), (.65, -.14, .95), (.94, 0, .2)):
                a = petal * (i + t); u = q - gap * g_
                out.append((EX + u * cos(a), NS + s + saw * e, EZ + u * sin(a)))
        return out
    z.loft([noz(-.03, .655), noz(.02, .69), noz(.24, .70), noz(.25, .685), noz(.28, .685), noz(.29, .705), noz(.52, .705), noz(.535, .69), noz(.55, .69, .012), noz(.565, .708, .014), noz(.62, .706, .016), noz(.63, .685, .018),
            noz(.86, .665, .020), noz(1.08, .630, .020), noz(1.09, .642, .020), noz(1.13, .638, .020), noz(1.14, .620, .020), noz(1.36, .575, .020), noz(1.58, .520, .020, .05), noz(1.61, .512, .018, .07)], METAL)
    z.loft([noz(1.61, .512, .018, .07), noz(1.61, .497, .012, .07), noz(1.30, .545, .012), noz(1.0, .585, .012), noz(.62, .585, .010), noz(.30, .55)], HOT)
    z.loft([noz(.30, .55), noz(.26, .32), noz(.10, .11)], HOT, False, True)
    at = lambda q, a, s: (EX + q * cos(a), NS + s, EZ + q * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.13, a, .28), at(.52, a, .34), .013, .013, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.29, .43): z.loft([circ(.46, q), circ(.42, q - .025), circ(.42, q + .025), circ(.46, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- what lies in the bays ----
    for i, q in enumerate(ROCKETS, 1):
        p = Part(f'Rocket{i}', (q[0], q[1] + q[3] / 2, q[2])); missile(p, *q); P[p.name] = p
    for i, (x, s, zz) in enumerate(BOMBS, 1):
        p = Part(f'Bomb{i}', (x, s + 1.1, zz)); g18.bomb(p, x, s, zz); P[p.name] = p

    # ---- landing gear ----
    N0 = 5.55; ng = Part('GearNose', (0, N0, -.70)); w0 = G + .31
    for e in (1, -1):
        wheel(ng, (e * .165, N0 + .10, w0), .31, .17)
        ng.tube((e * .27, N0 + .10, w0), (e * .235, N0 + .10, w0), .03, .035, STEEL, 6)
        ng.tube((e * .16, N0 + .72, -.74), (e * .05, N0 + .05, -1.22), .026, .026, WHITE, 7)
        ng.spin((e * .13, N0 - .13, -1.18), (e * .13, N0 - .03, -1.18), [(0, .062), (1, .042)], LIGHT, 10)
        ng.tube((e * .05, N0 + .09, -.75), (e * .06, N0 + .10, -1.72), .010, .010, DARK, 3)
        ng.box(e * .165 - .10, e * .165 + .10, N0 + .30, N0 + .44, w0 + .10, w0 + .20, DARK, .9, .04)     # mud guard
        ng.tube((e * .06, N0 + .1, w0 + .02), (e * .12, N0 + .34, w0 + .13), .014, .014, STEEL, 4)
    ng.tube((0, N0, -.66), (0, N0 + .03, -1.42), .078, .070, WHITE, 11)
    ng.tube((0, N0 + .03, -1.38), (0, N0 + .10, w0 + .02), .050, .050, STEEL, 9)
    ng.tube((-.12, N0 + .10, w0), (.12, N0 + .10, w0), .045, .045, STEEL, 8)
    ng.tube((-.14, N0 - .06, -1.18), (.14, N0 - .06, -1.18), .014, .014, WHITE, 5)
    for q in (-.95, -1.32, -1.40): ng.spin((0, N0 + .02, q), (0, N0 + .02, q - .05), [(0, .092), (1, .092)], STEEL, 10)
    for a, c_ in (((0, N0 + .12, -1.38), (0, N0 + .28, -1.55)), ((0, N0 + .28, -1.55), (0, N0 + .14, -1.76))): ng.tube(a, c_, .026, .020, STEEL, 5)
    P['GearNose'] = ng
    M = 13.1; mg = Part('GearMainR', (2.52, M, -.62)); w1 = G + .51; X = 2.80
    wheel(mg, (X, M + .12, w1), .51, .34)
    mg.tube((2.52, M, -.55), (2.50, M + .03, -1.22), .105, .095, WHITE, 12)
    mg.tube((2.50, M + .03, -1.18), (2.50, M + .12, w1 - .02), .066, .066, STEEL, 10)
    mg.tube((2.46, M + .12, w1), (X + .16, M + .12, w1), .070, .055, STEEL, 9)
    mg.tube((2.52, M - 1.0, -.62), (2.50, M - .02, -1.16), .046, .040, WHITE, 8)           # strut to the front
    mg.tube((2.30, M + .55, -.66), (2.48, M + .06, -1.10), .036, .036, WHITE, 7)
    mg.spin((X - .20, M + .12, w1), (X - .10, M + .12, w1), [(0, .24), (.5, .29), (1, .29)], DARK, 12)
    for q in range(8):
        a = pi * q / 4; c_ = (M + .12 + .18 * cos(a), w1 + .18 * sin(a)); mg.tube((X + .09, *c_), (X + .115, *c_), .018, .018, STEEL, 3)
    for q in (-.72, -1.12, -1.20): mg.spin((2.51, M + .02, q), (2.51, M + .02, q - .06), [(0, .122), (1, .122)], STEEL, 10)
    for a, c_ in (((2.50, M + .15, -1.22), (2.50, M + .36, -1.40)), ((2.50, M + .36, -1.40), (2.50, M + .20, w1 + .08))): mg.tube(a, c_, .032, .025, STEEL, 5)
    mg.tube((2.60, M + .06, -.6), (2.59, M + .10, -1.62), .012, .012, DARK, 3); mg.tube((2.44, M - .06, -.6), (2.43, M + .02, -1.55), .012, .012, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.24, 5.7, -.735))
    plate(dn, [(.25, 4.95, -.70), (.25, 6.25, -.715), (.34, 6.20, -1.06), (.34, 5.02, -1.05)], (.022, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (2.86, 13.3, -.62))
    plate(dm, [(2.90, 12.62, -.54), (2.90, 14.05, -.52), (3.12, 13.95, -1.12), (3.12, 12.72, -1.14)], (.022, 0, .008), SKIN)
    di = Part('x'); plate(di, [(2.26, 12.62, -.68), (2.26, 14.05, -.64), (2.16, 13.98, -1.02), (2.16, 12.70, -1.06)], (-.022, 0, 0), SKIN); dm.join(di)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # dark openings of the gear
    w = Part('GearWells')
    q = [[(-.22 + .44 * i / 4, 4.95 + 1.3 * j / 6, half(4.95 + 1.3 * j / 6, False, abs(-.22 + .44 * i / 4)) - .007) for i in range(5)] for j in range(7)]
    w.loft(q[::-1], DARK, closed=False)
    for e in (1, -1):
        rows = []
        for j in range(8):
            p = pod_ring(12.62 + 1.43 * j / 7)
            f = lambda u, v, t: (e * (u[0] + (v[0] - u[0]) * t), u[1], u[2] + (v[2] - u[2]) * t - .008)
            rows.append([f(p[5], p[4], .15), f(p[4], p[3], 0), f(p[4], p[3], .5), f(p[4], p[3], 1), f(p[3], p[2], .30)])
        w.loft(rows[::-1] if e > 0 else rows, DARK, closed=False)
    P['GearWells'] = w
    return P


# tail plane: span, front, back
STAB = [(2.60, 16.30, 18.95), (3.4, 16.30 + .8 * SW, 19.22), (4.4, 16.30 + 1.8 * SW, 19.56), (5.0, 16.30 + 2.4 * SW, 19.76), (5.32, 19.42, 19.72)]

if __name__ == '__main__':
    P = build(); print(len(P), {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}, sum(sum(len(f) - 2 for f in p.f) for p in P.values()))
