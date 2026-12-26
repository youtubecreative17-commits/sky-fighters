"""Shape of the F-35A in metres: x = right wing, s = distance back from the nose tip, z = up (0 = wing plane).
Measured on the three-view drawing and photos of aerospaceweb.org (15.7 x 10.7 x 4.4 m); the reference sheet gives the general look.
Tools (Part, surface, missile...) come from the F-16, pilot and bomb from the F/A-18; build.py turns the pieces into meshes."""
import math, os, importlib.util


def _load(name, *path):
    s = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', *path))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


g18 = _load('geo18', 'fa18', 'geo.py'); g16 = g18.g16
Part, table, surface, missile, wheel, plate = g16.Part, g16.table, g16.surface, g16.missile, g16.wheel, g16.plate
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
BAY = 19             # light paint inside the weapon bays (17, 18 = bomb and its bands)
G = -2.05            # the ground under the wheels
LENGTH, SPAN = 15.7, 10.7
EX, EZ, ER = 0, -.12, .655        # middle and radius of the engine at the back
NS = 13.30           # here the nozzle begins
sin, cos, pi, tan = math.sin, math.cos, math.pi, math.tan
clip = lambda v, a=0., b=1.: max(a, min(b, v))

# ---- middle body with the nose ----
# s, half width above and below the edge, top, edge, bottom, roundness above and below
BODY = [
    (0.00, .012, .012, -.262, -.270, -.282, 2.0, 2.0),
    (0.12, .075, .075, -.205, -.270, -.335, 2.0, 2.0),
    (0.45, .230, .230, -.060, -.265, -.450, 1.80, 1.90),
    (0.93, .400, .400, .115, -.255, -.605, 1.68, 1.82),
    (1.40, .515, .515, .240, -.240, -.715, 1.62, 1.80),
    (1.85, .595, .595, .365, -.220, -.785, 1.60, 1.80),
    (2.40, .670, .670, .560, -.190, -.825, 1.60, 1.80),
    (3.00, .735, .735, .740, -.150, -.865, 1.60, 1.80),
    (3.50, .785, .785, .800, -.120, -.890, 1.60, 1.85),
    (4.00, .855, .850, .870, -.090, -.915, 1.65, 1.95),
    (4.50, 1.00, .880, .955, -.050, -.940, 1.65, 2.1),
    (4.80, 1.12, .910, .985, -.030, -.960, 1.70, 2.2),
    (5.40, 1.35, .930, .965, .000, -.990, 1.55, 2.3),
    (6.00, 1.48, .930, .930, .000, -1.00, 1.45, 2.3),
    (6.45, 1.50, .930, .910, .000, -.96, 1.42, 2.3),
    (8.00, 1.50, .930, .840, .000, -1.03, 1.40, 2.3),
    (9.50, 1.42, .900, .770, .000, -1.02, 1.45, 2.3),
    (10.5, 1.30, .860, .730, .000, -1.02, 1.60, 2.2),
    (11.5, 1.12, .810, .695, -.040, -1.02, 1.80, 2.1),
    (12.4, .900, .745, .640, -.080, -.930, 1.95, 2.0),
    (13.0, .715, .690, .570, -.110, -.825, 2.0, 2.0),
    (NS, .655, .655, .535, -.120, -.775, 2.0, 2.0),
]
COLS = (0, .14, .28, .42, .55, .67, .78, .87, .94, .985)


def half(s, up, x):
    bu, bl, zt, ze, zb, nu, nl = table(BODY, s)
    b, h, n = (bu, zt - ze, nu) if up else (bl, ze - zb, nl)
    r = h * max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + r if up else ze - r


def body_ring(s):
    bu, bl, zt, ze, zb, _, _ = table(BODY, s)
    r = [(bu * c, s, half(s, True, bu * c)) for c in COLS] + [(bu, s, ze)]
    for c in reversed(COLS):
        z = half(s, False, bl * c)
        q = .15 * math.exp(-((s - 5.0) / .72)**2 - ((z + .36) / .27)**2) if c > .5 else 0      # swelling in front of the intake
        r.append((bl * c + q, s, z))
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- side body: intake, weapon bay, boom of the tail ----
BAYS = ((6.50, 10.40),)
BX0, BX1, BM = .22, 1.22, .55      # inner and outer edge of a bay, joint of its two doors
TOP = -.36                         # ceiling of the bay
# s, inner upper x,z, ridge x,z, outer edge x,z, lower corner x,z, its radius, inner lower x,z
SIDE = [
    (4.30, .90, .06, 1.25, .13, 1.62, -.02, 1.26, -.93, .12, .60, -.775),
    (4.90, .80, .20, 1.25, .24, 1.69, .00, 1.33, -1.00, .14, .42, -.925),
    (5.60, .70, .30, 1.22, .32, 1.72, .02, 1.37, -1.05, .15, .20, -1.01),
    (6.45, .60, .35, 1.20, .36, 1.74, .03, 1.385, -1.075, .15, 0, -1.075),
    (8.00, .60, .35, 1.20, .36, 1.78, .02, 1.385, -1.10, .15, 0, -1.10),
    (10.45, .60, .28, 1.20, .28, 1.75, .00, 1.385, -1.10, .15, 0, -1.10),
    (11.3, .60, .22, 1.20, .22, 1.74, .00, 1.33, -.98, .20, 0, -1.03),
    (12.3, .60, .16, 1.20, .17, 1.74, .00, 1.30, -.72, .20, .35, -.80),
    (13.2, .62, .13, 1.20, .14, 1.74, .00, 1.32, -.42, .15, .66, -.45),
    (13.9, .72, .10, 1.20, .11, 1.72, .00, 1.35, -.22, .08, .78, -.22),
    (14.27, .90, .014, 1.25, .016, 1.66, .00, 1.40, -.03, .03, .95, -.03),
]
FLOOR = (1, .84, BM / BX1 + (1 - BM / BX1) * .5, BM / BX1, .32, BX0 / BX1, 0)
NU = 9               # points of the upper side
CUT = 6.42           # behind this place the lip no longer slants


def low(s, x):
    r = table(SIDE, s); return r[7] + (r[10] - r[7]) * clip((r[6] - x) / (r[6] - r[9]))


def side_ring(s, inset=0.0, at=None):
    """open line: inner upper corner, over the ridge to the outer edge, down, along the floor to the middle"""
    xa, za, xh, zh, xe, ze, xk, zk, r, xi, zi = table(SIDE, s)
    top = [(xa + (xh - xa) * t, za + (zh - za) * t) for t in (0, .5)]
    top += [(xh + (xe - xh) * t, ze + (zh - ze) * (1 - t * t)) for t in (0, .25, .48, .68, .84, .95, 1)]
    dx, dz = xe - xk, ze - zk; L = math.hypot(dx, dz); a0 = (xk + dx / L * r * 1.3, zk + dz / L * r * 1.3)
    side = [(xe + (a0[0] - xe) * t, ze + (a0[1] - ze) * t) for t in (.2, .45, .72, 1)]
    c1 = min(BX1, xk - r * .9) if xk - r < BX1 else BX1
    b0 = (c1, zk + (zi - zk) * clip((xk - c1) / (xk - xi)))
    arc = [tuple((1 - t)**2 * p + 2 * t * (1 - t) * q + t * t * w for p, q, w in zip(a0, (xk, zk), b0)) for t in (.25, .5, .75)]
    floor = [(xi + (c1 - xi) * f, zk + (zi - zk) * clip((xk - xi - (c1 - xi) * f) / (xk - xi))) for f in FLOOR]
    q = top + side + arc + floor + [(max(0, xi - .06), zi + min(.14, .3 * (za - zi)))]
    if inset:            # towards the inner side
        n = len(q); out = []
        for i, p in enumerate(q):
            a, b = q[max(0, i - 1)], q[min(n - 1, i + 1)]; tx, tz = b[0] - a[0], b[1] - a[1]; l = math.hypot(tx, tz)
            out.append((p[0] + tz / l * inset, p[1] - tx / l * inset))
        q = out
    return [(x, s if at is None else at, z) for x, z in q]


def raked(ring, k=1.0):
    """the lower lip stands 1.4 m behind the upper outer corner, the inner end of the upper lip .5 m"""
    out = []
    for x, s, z in ring:
        d = clip((.0 - z) / .93); out.append((x, s + k * (1.4 * d + .72 * clip((1.62 - x) / .66) * (1 - clip(d * 4))), z))
    return out


blend = lambda s: clip(1 - (s - 4.30) / (CUT - 4.30))

# ---- wing ----
SW = .668
LE = lambda x: 8.07 + SW * (x - 2.53)
TE = lambda x: 12.90 - .245 * x
HINGE = lambda x: TE(x) - .74
WZ = lambda x: -.014 * (x - 1.7)
F0, F1 = 1.86, 4.72               # flaperon
TIP = 5.36
SH = 11.10           # smaller = thicker: only a mark for the paint


def wing(part, flap):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (q[2] - q[1])
    T = .023
    surface(part, [(1.50, 6.75, TE(1.5)), (1.78, 7.08, TE(1.78)), (F0 - .012, 7.24, TE(F0))], [0] * 3, [1] * 3, put, T)
    a = [(F0 - .012, 7.24, TE(F0)), (2.03, 7.57, TE(2.03)), (2.20, 7.83, TE(2.2)), (2.34, 7.955, TE(2.34)), full(2.56), full(3.2), full(4.0), full(F1 + .012)]
    surface(part, a, [0] * len(a), [cut(q) for q in a], put, T)
    surface(part, [full(F1 + .012), full(5.05), (5.30, LE(5.30) + .03, TE(5.30)), (TIP, LE(TIP) + .16, TE(TIP) - .05)], [0] * 4, [1] * 4, put, T)
    a = [(x, LE(x) if x > 2.4 else 7.24 + (x - F0) * 1.34, TE(x)) for x in (F0, 2.8, 3.8, F1)]
    surface(flap, a, [cut(q) + .008 for q in a], [1] * 4, put, T)


# ---- fins ----
CANT = math.radians(20)
FX, FZ, FH = 1.47, .12, 2.38
up_fin = lambda h, s, t: (FX + h * sin(CANT) + t * cos(CANT), s, FZ + h * cos(CANT) - t * sin(CANT))
FLE = lambda h: 11.60 + .824 * h
FTE = lambda h: 13.95 + .45 * h
FHI = lambda h: FTE(h) - .56 + .04 * h
R0, R1 = .20, 2.16

# tail plane: span, front, back
SX = 1.735
STAB = [(1.02, 14.33, 15.62), (1.35, 14.31, 15.60), (SX - .006, 14.31, 15.50), (SX, 12.86, 15.495), (2.4, 12.86 + .667 * (2.4 - SX), 15.33), (3.1, 12.86 + .667 * (3.1 - SX), 15.155), (3.36, 12.86 + .667 * (3.36 - SX) + .03, 15.09), (3.44, 14.16, 15.02)]

CANOPY = [(1.80, .05, .355), (1.92, .17, .415), (2.10, .27, .515), (2.40, .395, .690), (2.75, .490, .920), (3.10, .530, 1.065), (3.50, .530, 1.120), (3.80, .500, 1.120), (4.10, .435, 1.090),
          (4.40, .325, 1.045), (4.60, .200, 1.010), (4.72, .070, .985)]
CS = [1.80, 1.84, 1.92, 2.01] + [2.10 + .12 * i for i in range(21)] + [4.60, 4.67, 4.72]
CS = sorted(set(round(c, 3) for c in CS))
BOW = 2.98
CREW = (-.95, -.10)


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s)
    w, top = max(.02, w + grow), top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .06 * sin(a)**3), s, zb + (top - zb) * sin(a)**.92))(pi * k / n)) for k in range(n + 1)]


def curved(part, pts, inner, m, back):
    """thin shell: pts = rows of points, inner = the same points moved inwards; m outside, back inside and on the edges"""
    r, c = len(pts), len(pts[0]); v = [p for q in pts for p in q] + [p for q in inner for p in q]; o = r * c
    f = [(i * c + k, i * c + k + 1, (i + 1) * c + k + 1, (i + 1) * c + k) for i in range(r - 1) for k in range(c - 1)]
    part.add(v, f, m)
    g = [tuple(o + i for i in reversed(q)) for q in f]
    rim = [k for k in range(c)] + [i * c + c - 1 for i in range(1, r)] + [(r - 1) * c + k for k in range(c - 2, -1, -1)] + [i * c for i in range(r - 2, 0, -1)]
    g += [(b, a, a + o, b + o) for a, b in zip(rim, rim[1:] + rim[:1])]
    part.add(v, g, back)


def bay(w):
    """inside of the right bay: walls, frames, pipes, launchers"""
    s0, s1 = BAYS[0]; n = 11; ss = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    for x, e in ((BX0, -1), (BX1, 1)):       # side walls, seen from the bay
        q = [[(x, s, low(s, x)), (x, s, TOP)] for s in ss]
        w.loft(q if e < 0 else q[::-1], BAY, closed=False)
        for i in range(1, n):
            x0, x1 = sorted((x, x - e * .045)); w.box(x0, x1, ss[i] - .02, ss[i] + .02, low(ss[i], x) + .035, TOP, BAY)
        w.tube((x - e * .055, s0 + .05, -.52), (x - e * .055, s1 - .05, -.52), .014, .014, STEEL, 4)
        w.tube((x - e * .060, s0 + .05, -.61), (x - e * .060, s1 - .05, -.61), .021, .021, SEEKER, 4)
        w.tube((x - e * .050, s0 + .05, -.98), (x - e * .050, s1 - .05, -.98), .020, .020, STEEL, 5)          # shaft that turns the door
    w.add([(BX0, s0, TOP), (BX1, s0, TOP), (BX1, s1, TOP), (BX0, s1, TOP)], [(3, 2, 1, 0), (0, 1, 2, 3)], BAY)
    for s, f in ((s0, (0, 1, 2, 3)), (s1, (3, 2, 1, 0))):
        w.add([(BX0, s, low(s, BX0)), (BX1, s, low(s, BX1)), (BX1, s, TOP), (BX0, s, TOP)], [f, f[::-1]], BAY)
        d = .05 if s == s0 else -.05
        for x in (.45, .72, .99): w.box(x - .018, x + .018, min(s, s + d), max(s, s + d), -.98, TOP, BAY)
    for i in range(1, n): w.box(BX0 + .05, BX1 - .05, ss[i] - .018, ss[i] + .018, TOP - .045, TOP, BAY)
    for x in (.76, .80): w.tube((x, s0 + .06, TOP - .06), (x, s1 - .06, TOP - .06), .012, .012, DARK, 3)
    c = (s0 + s1) / 2
    x, _, z = BOMBS[0]                                     # bomb rack
    w.box(x - .06, x + .06, c - .95, c + .95, z + .19, TOP - .01, STEEL, .8, .08)
    for d in (-.42, .42):
        for e in (1, -1): w.tube((x + e * .03, c + d, z + .20), (x + e * .125, c + d, z + .115), .014, .014, STEEL, 4)
    x, _, z = ROCKETS[2][:3]                               # rail of the upper rocket
    w.box(x - .045, x + .045, c - 1.1, c + 1.1, z + .085, TOP - .01, DARK, .8, .05)


def bay_doors(P):
    s0, s1 = BAYS[0]; c = (s0 + s1) / 2; ss = [s0 + .008 + (s1 - s0 - .016) * i / 8 for i in range(9)]
    for name, hinge, xx in (('BayInR', BX0, (BX0 + .004, .30, .42, BM - .004)), ('BayOutR', BX1, (BM + .004, .72, .90, 1.06, BX1 - .004))):
        d = Part(name, (hinge, c, low(c, hinge) + .012)); n = len(xx)
        out = [[(x, s, low(s, x)) for x in xx] for s in ss]
        inn = [[(clip(x, xx[0] + .012, xx[-1] - .012), s, z + .024) for x, s, z in r] for r in out]
        curved(d, out, inn, SKIN, BAY)
        a, b = xx[0] + .05, xx[-1] - .05
        for i in range(1, 8): d.box(a, b, ss[i] - .014, ss[i] + .014, out[i][1][2] + .022, out[i][1][2] + .046, BAY)
        k = hinge + (.05 if hinge == BX0 else -.05)
        for i in (1, 3, 5, 7): d.box(k - .035, k + .035, ss[i] - .035, ss[i] + .035, out[i][0][2] + .02, out[i][0][2] + .065, STEEL)
        if hinge == BX0:                                   # the rail of the rocket that hangs on this door
            x, _, z = ROCKETS[0][:3]
            for q in (-.7, .55): d.box(x - .025, x + .025, c + q - .12, c + q + .12, low(c, x) + .02, z - .075, STEEL, .7)
        P[name], P[name[:-1] + 'L'] = d, d.mirror(name[:-1] + 'L')


# rockets 1 and 2 hang on the inner doors and swing out with them, 3 and 4 stay below the ceiling
ROCKETS = [(e * x, 6.62, z, 3.64, .085, 'radar') for x, z in ((.42, -.885), (.55, -.590)) for e in (1, -1)]
BOMBS = [(.985, 7.35, -.715), (-.985, 7.35, -.715)]

# bulge below the wing root, the main wheels lie in it: s, outer x, depth
POD = [(7.50, 1.78, .04), (8.0, 2.02, .16), (8.6, 2.28, .33), (9.2, 2.42, .43), (10.2, 2.45, .45), (11.0, 2.33, .37), (11.8, 2.06, .20), (12.35, 1.84, .05)]


def pod_ring(s):
    x, d = table(POD, s); k = clip(d / .45)
    return [(1.40, s, .01), (x, s, .01), (x, s, -.10 * k), (x - .10 * k, s, -.27 * k), (x - .26 * k, s, -.40 * k), (x - .44 * k, s, -d), (1.40, s, -d - .06 * k)]


def build():
    P = {}
    b = Part('Body')
    ss = [0, .05, .12, .25, .45, .68, .93, 1.16, 1.4, 1.62, 1.85, 2.1, 2.4, 2.7, 3.0, 3.25, 3.5, 3.75, 4.0, 4.25, 4.5, 4.65, 4.8, 5.0, 5.2, 5.4, 5.55, 5.7, 5.85, 6.0, 6.15, 6.30, 6.42, 7.0, 7.6, 8.3, 9.0, 9.7, 10.42, 10.9, 11.4, 11.9, 12.4, 12.75, 13.05, NS]
    ss = sorted(ss + [(p + q) / 2 for p, q in zip(ss, ss[1:]) if q < 6.5 and q - p > .16])
    rings = [body_ring(s) for s in ss]; n = len(rings[0]); m = len(COLS)
    c0, c1 = ss.index(2.4), ss.index(3.75); h0, h1 = ss.index(6.42), ss.index(10.42)
    b.loft(rings, SKIN, True, False, skip=lambda i, k: (c0 <= i < c1 and (k < 4 or k >= n - 4)) or (h0 <= i < h1 and m <= k < n - m))
    ring = lambda s, q: [(q * p[0] / .655, s, EZ + (p[2] - EZ) * q / .655) for p in rings[-1]]
    b.loft([rings[-1], ring(NS + .03, .64), ring(NS + .03, .45)], SKIN)

    r = Part('r')
    # ---- side body with the raked intake ----
    st = [4.30, 4.42, 4.57, 4.72, 4.9, 5.08, 5.27, 5.46, 5.66, 5.86, 6.06, 6.26, 6.45, 6.50, 7.0, 7.6, 8.3, 9.0, 9.7, 10.40, 10.7, 11.1, 11.5, 11.9, 12.3, 12.75, 13.2, 13.6, 13.9, 14.1, 14.27]
    N = len(side_ring(5)); f0 = N - len(FLOOR) - 1; lip = [raked(side_ring(4.30, i, at=a)) for i, a in ((.050, 4.345), (.040, 4.305), (.026, 4.282), (.012, 4.282), (.002, 4.305))]
    a0, a1 = st.index(6.50) + len(lip), st.index(10.40) + len(lip); z0 = st.index(12.3) + len(lip)
    r.loft(lip + [raked(side_ring(s), blend(s)) for s in st], SKIN, False, True, skip=lambda i, k: (k == N - 1 and i < z0) or (a0 <= i < a1 and f0 <= k < f0 + 5))
    back = [(.45, .16), (.7, .20), (.9, .20), (1.02, .19), (1.14, .16), (1.24, .12), (1.32, .07), (1.36, .03), (1.38, 0)]
    low_ = [(1.36, -.06), (1.33, -.13), (1.28, -.21), (1.22, -.27), (1.17, -.31), (1.10, -.33), (1.02, -.34), (.95, -.34), (.88, -.34), (.8, -.34), (.7, -.34), (.6, -.34), (.5, -.34), (.4, -.34), (.4, -.30)]
    end = [(x, 6.40, z) for x, z in back + low_]; front = raked(side_ring(4.30, .052, at=4.3475))
    mix = lambda t, w: [(p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * w) for p, q in zip(front, end)]
    r.loft([front, mix(.18, .06), mix(.4, .25), mix(.65, .55), mix(.85, .85), end][::-1], INTAKE, closed=False)
    r.add(end, [tuple(range(N)), tuple(reversed(range(N)))], INTAKE)
    # ---- wing with the bulge of the main gear ----
    fl = Part('FlaperonR', (F0, HINGE(F0), WZ(F0))); wing(r, fl)
    r.loft([pod_ring(s) for s in (7.5, 7.75, 8.0, 8.3, 8.6, 8.9, 9.2, 9.7, 10.2, 10.6, 11.0, 11.4, 11.8, 12.1, 12.35)], SKIN, True, True)
    # ---- fin ----
    full = lambda h: (h, FLE(h), FTE(h)); hc = lambda h: (FHI(h) - FLE(h)) / (FTE(h) - FLE(h)); T = .021
    surface(r, [full(-.10), full(R0 - .012)], [0] * 2, [1] * 2, up_fin, T)
    a = [full(R0 - .012), full(.8), full(1.5), full(R1 + .012)]; surface(r, a, [0] * 4, [hc(q[0]) for q in a], up_fin, T)
    surface(r, [full(R1 + .012), full(FH - .06), (FH, FLE(FH) + .10, FTE(FH) - .04)], [0] * 3, [1] * 3, up_fin, T)
    rud = Part('RudderR', up_fin(R0, FHI(R0), 0)); a = [full(R0), full(.8), full(1.5), full(R1)]
    surface(rud, a, [hc(q[0]) + .008 for q in a], [1] * 4, up_fin, T); P['RudderR'], P['RudderL'] = rud, rud.mirror('RudderL')
    foot = lambda s, w, z: [(FX + dx * w, s, zz) for dx, zz in ((-1.3, 0), (-.95, z * .75), (-.4, z), (.4, z + .01), (.95, z * .75), (1.3, 0))]
    r.loft([foot(s, w, z) for s, w, z in ((11.35, .02, .15), (11.8, .09, .20), (12.6, .13, .22), (13.4, .11, .21), (14.0, .05, .16), (14.2, .01, .08))], SKIN, closed=False)
    # small bulges on the back
    for x, s, z, a_, b_, c_ in ((1.13, 9.35, .28, .20, .70, .10), (1.34, 6.7, .22, .25, 1.6, .10)): r.ball((x, s, z), (a_, b_, c_), SKIN, 7, 5)
    wick = lambda a, t, p=r: p.tube(a, t, .006, .003, DARK, 3)          # those of the moving pieces belong to them
    for x in (4.85, 5.05, 5.25): wick((x, TE(x) - .01, WZ(x)), (x, TE(x) + .13, WZ(x) - .01))
    for h, p in ((1.55, P['RudderR']), (1.90, P['RudderR']), (2.25, r)): wick(up_fin(h, FTE(h) - .02, 0), up_fin(h, FTE(h) + .12, 0), p)
    P['RudderL'] = P['RudderR'].mirror('RudderL')
    r.spin((.43, 1.18, -.26), (.545, 1.10, -.275), [(0, .020), (.6, .013), (1, .006)], STEEL, 6)            # air data probe
    r.spin((.40, 1.30, -.52), (.50, 1.23, -.56), [(0, .018), (.6, .012), (1, .006)], STEEL, 6)
    # windows of the cameras that look all around
    for x, s, z, n_ in ((.42, 1.62, .11, (.75, -.1, .65)), (1.50, 5.1, -.50, (.95, 0, -.3))):
        a_ = (x, s, z); r.spin(tuple(p - q * .03 for p, q in zip(a_, n_)), tuple(p + q * .022 for p, q in zip(a_, n_)), [(0, .075), (.7, .070), (1, .050)], VISOR, 4)
    r.name = 'Wings'; r.join(r.mirror('l')); P['Wings'] = r
    w = Part('x'); bay(w); q = Part('Bays'); q.join(w); q.join(w.mirror('l')); P['Bays'] = q

    # ---- frame of the canopy ----
    for e in (1, -1):
        rows = []
        for s in CS:
            cw, _ = table(CANOPY, s); z, z2 = half(s, True, cw), half(s, True, cw + .05)
            q = [(e * (cw + .055), s, z2 - .035), (e * (cw + .03), s, z + .010), (e * (cw + .006), s, z + .035), (e * max(.004, cw - .03), s, z + .035)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    zf = half(1.80, True, .03)
    b.loft([[(.105, 1.80, zf - .02), (.08, 1.80, zf + .010), (.056, 1.80, zf + .035), (-.056, 1.80, zf + .035), (-.08, 1.80, zf + .010), (-.105, 1.80, zf - .02)],
            [(.05, 1.72, zf - .06), (.04, 1.72, zf - .05), (.03, 1.72, zf - .044), (-.03, 1.72, zf - .044), (-.04, 1.72, zf - .05), (-.05, 1.72, zf - .06)]], SKIN, closed=False)
    zf = half(4.72, True, .05)
    b.loft([[(.12, 4.72, zf - .03), (.09, 4.72, zf + .020), (-.09, 4.72, zf + .020), (-.12, 4.72, zf - .03)], [(.05, 4.95, zf - .03), (.03, 4.95, zf - .01), (-.03, 4.95, zf - .01), (-.05, 4.95, zf - .03)]], SKIN, closed=False)
    b.loft([[(x, BOW, z) for x, _, z in canopy_ring(BOW, -.045)], canopy_ring(BOW, -.010), canopy_ring(BOW + .05, -.010), [(x, BOW + .05, z) for x, _, z in canopy_ring(BOW + .05, -.045)]], SKIN, closed=False)
    # sight below the nose: faceted sapphire window
    f = lambda s, w, z: [(-.21, s, half(s, False, .2) + .03), (-w, s, z), (w, s, z), (.21, s, half(s, False, .2) + .03)]
    q = [f(1.20, .06, -.66), f(1.38, .11, -.80), f(1.66, .13, -.895), f(1.84, .11, -.885), f(2.02, .05, -.82)]
    b.loft(q[:1] + [[(x * .98, s, z) for x, s, z in q[0]]] + q[1:], VISOR, True, True, closed=False)
    b.loft([[(-.245, s, half(s, False, .245) - .008), (-.205, s, half(s, False, .2) - .015), (-.19, s, half(s, False, .19) + .02)] for s in (1.15, 1.4, 1.65, 1.9, 2.08)], SKIN, closed=False)
    b.loft([[(.19, s, half(s, False, .19) + .02), (.205, s, half(s, False, .2) - .015), (.245, s, half(s, False, .245) - .008)] for s in (1.15, 1.4, 1.65, 1.9, 2.08)], SKIN, closed=False)
    # bulge with the hook inside, behind the bays
    f = lambda s, w, z: [(-w * 1.25, s, -.94), (-w * 1.15, s, z + .10), (-w * .75, s, z), (w * .75, s, z), (w * 1.15, s, z + .10), (w * 1.25, s, -.94)]
    b.loft([f(s, w, z) for s, w, z in ((10.45, .05, -1.09), (10.8, .15, -1.18), (11.2, .19, -1.265), (11.7, .19, -1.265), (12.1, .16, -1.16), (12.55, .10, -1.00), (12.8, .04, -.93))], SKIN, True, True)
    # gun, only on the left: long bulge on the shoulder with a closed muzzle door
    b.ball((-1.33, 7.05, .23), (.27, 1.95, .175), SKIN, 8, 7)
    blade = lambda s, z, h, L: plate(b, [(-.012, s, z), (-.012, s + L, z), (-.012, s + L * 1.05, z + h), (-.012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    blade(9.0, half(9.0, True, 0) - .02, .10, .18)
    zi = half(5.35, True, 0); b.spin((0, 5.35, zi - .03), (0, 5.35, zi + .022), [(0, .085), (.7, .08), (1, .055)], VISOR, 4)
    P['Body'] = b
    P['FlaperonR'], P['FlaperonL'] = fl, fl.mirror('FlaperonL')
    # ---- tail planes ----
    sr = Part('StabR', (SX, 13.95, -.03)); put = lambda x, s, h: (x, s, -.03 - .02 * (x - SX) + h)
    surface(sr, STAB[:3], [0] * 3, [1] * 3, put, .034); surface(sr, STAB[3:], [0] * 5, [1] * 5, put, .020)
    for x in (2.7, 3.1): wick((x, 15.23 - .25 * (x - 2.7), -.05), (x, 15.40 - .25 * (x - 2.7), -.06), sr)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')
    bay_doors(P)

    # ---- glass: one piece, this jet has no sight glass in front of the pilot ----
    g = Part('Glass'); g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False); P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    def tub(s, z0):
        x = .55 * table(BODY, s)[0]; z1 = half(s, True, x)
        return [(x, s, z1), (min(x, .36), s, z1 - .10), (.32, s, z0), (-.32, s, z0), (-min(x, .36), s, z1 - .10), (-x, s, z1)]
    tt = [tub(s, z) for s, z in ((2.40, -.05), (2.55, -.15), (2.7, -.15), (3.0, -.15), (3.25, -.15), (3.5, -.15), (3.75, -.10))]
    c.loft(tt, COCKPIT, closed=False); 
    for q, s, e in ((tt[-1], 3.75, -1), (tt[0], 2.40, 1)):          # ends of the tub, closed up to the curve of the body
        w_ = table(BODY, s)[0]; q = q + [(k * w_, s, half(s, True, k * w_)) for k in (-.42, -.28, -.14, 0, .14, .28, .42)]
        c.add(q, [tuple(range(len(q)))[::e]], COCKPIT)
    hood = [[(x, s, z) for x, z in ((-w, h - .14), (-w, h * .95), (-w * .55, h + .04), (w * .55, h + .04), (w, h * .95), (w, h - .14))] for s, w, h in ((2.12, .14, .42), (2.28, .23, .485), (2.49, .30, .545))]
    c.loft(hood, DARK, True, True)
    g18.crew(c, *CREW)
    c.add([(x, 2.484, z) for x, z in ((-.255, .245), (.255, .245), (.255, .455), (-.255, .455))], [(3, 2, 1, 0)], SCREEN)          # one wide screen
    c.box(-.268, .268, 2.474, 2.482, .235, .465, DARK)
    c.box(-.21, .21, 3.93, 4.34, .70, .965, DARK, .85, .08)
    for q in range(3): c.box(-.155 + q * .11, -.075 + q * .11, 4.02, 4.28, .965, .995, COCKPIT, .85)
    P['Cockpit'] = c

    # ---- nozzle: 15 long petals with pointed ends ----
    z = Part('Nozzle', (0, NS, EZ)); Q = 15; petal = 2 * pi / Q
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.045, 1, 0), (.06, 0, .10), (.28, -.10, .55), (.50, -.16, 1), (.72, -.10, .55), (.94, 0, .10)):
                a = petal * (i + t); u = q - gap * g_
                out.append((u * cos(a), NS + s + saw * e, EZ + u * sin(a)))
        return out
    z.loft([noz(-.02, .628), noz(.03, .640), noz(.10, .640), noz(.105, .625, .012), noz(.12, .640, .020), noz(.30, .626, .022), noz(.31, .634, .022), noz(.36, .630, .022), noz(.37, .616, .022),
            noz(.56, .580, .022), noz(.70, .540, .022, .10), noz(.715, .528, .018, .10), noz(.73, .528, .016, .02), noz(.86, .488, .018, .03), noz(.94, .458, .018, .10), noz(.955, .450, .016, .115)], METAL)
    z.loft([noz(.955, .450, .016, .115), noz(.955, .436, .010, .115), noz(.70, .500, .010), noz(.45, .540, .010), noz(.20, .52, .008), noz(.0, .50)], HOT)
    z.loft([noz(.0, .50), noz(-.04, .30), noz(-.20, .10)], HOT, False, True)
    at = lambda q, a, s: (q * cos(a), NS + s, EZ + q * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.12, a, .0), at(.47, a, .06), .012, .012, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.26, .39): z.loft([circ(.17, q), circ(.13, q - .025), circ(.13, q + .025), circ(.17, q)], STEEL)
    P['Nozzle'] = z

    # ---- what lies in the bays ----
    for i, q in enumerate(ROCKETS, 1):
        p = Part(f'Rocket{i}', (q[0], q[1] + q[3] / 2, q[2])); missile(p, *q); P[p.name] = p
    for i, (x, s, zz) in enumerate(BOMBS, 1):
        p = Part(f'Bomb{i}', (x, s + 1.1, zz)); g18.bomb(p, x, s, zz); P[p.name] = p

    # ---- landing gear ----
    N0 = 4.35; ng = Part('GearNose', (0, N0, -.86)); w0 = G + .29
    wheel(ng, (0, N0 + .08, w0), .29, .20)
    ng.tube((0, N0, -.82), (0, N0 + .02, -1.30), .070, .062, WHITE, 11); ng.tube((0, N0 + .02, -1.26), (0, N0 + .03, -1.46), .045, .045, STEEL, 9)
    ng.box(-.165, .165, N0 - .04, N0 + .10, -1.485, -1.43, WHITE)
    for e in (1, -1):
        ng.box(e * .15 - .016, e * .15 + .016, N0 - .02, N0 + .10, w0 - .03, -1.45, WHITE); ng.tube((e * .10, N0 + .08, w0), (e * .185, N0 + .08, w0), .034, .028, STEEL, 6)
        ng.tube((e * .15, N0 + .62, -.88), (e * .045, N0 + .04, -1.18), .024, .024, WHITE, 7)
        ng.spin((e * .12, N0 - .13, -1.12), (e * .12, N0 - .03, -1.12), [(0, .058), (1, .040)], LIGHT, 10)
        ng.tube((e * .045, N0 + .08, -.85), (e * .055, N0 + .07, -1.44), .009, .009, DARK, 3)
        for q in range(6):
            a = pi * q / 3; ng.tube((e * .07, N0 + .08 + .085 * cos(a), w0 + .085 * sin(a)), (e * .088, N0 + .08 + .085 * cos(a), w0 + .085 * sin(a)), .011, .011, STEEL, 3)
    ng.tube((-.13, N0 - .06, -1.12), (.13, N0 - .06, -1.12), .013, .013, WHITE, 5)
    for q in (-.98, -1.20, -1.27): ng.spin((0, N0 + .01, q), (0, N0 + .01, q - .045), [(0, .083), (1, .083)], STEEL, 10)
    for a, c_ in (((0, N0 + .08, -1.25), (0, N0 + .21, -1.34)), ((0, N0 + .21, -1.34), (0, N0 + .10, -1.44))): ng.tube(a, c_, .022, .018, STEEL, 5)
    P['GearNose'] = ng
    M = 9.75; X = 2.20; L = 1.93; mg = Part('GearMainR', (L, M, -.36)); w1 = G + .43
    wheel(mg, (X, M + .10, w1), .43, .28)
    mg.tube((L, M, -.30), (L, M + .03, -1.06), .088, .080, WHITE, 12); mg.tube((L, M + .03, -1.02), (L, M + .10, w1 - .02), .056, .056, STEEL, 10)
    mg.tube((L - .04, M + .10, w1), (X + .13, M + .10, w1), .060, .048, STEEL, 9)
    mg.tube((L - .05, M - .85, -.38), (L, M - .02, -1.00), .040, .035, WHITE, 8); mg.tube((L - .22, M + .45, -.42), (L - .02, M + .06, -.96), .031, .031, WHITE, 7)
    mg.spin((X - .17, M + .10, w1), (X - .08, M + .10, w1), [(0, .20), (.5, .24), (1, .24)], DARK, 12)
    for q in range(8):
        a = pi * q / 4; c_ = (M + .10 + .15 * cos(a), w1 + .15 * sin(a)); mg.tube((X + .075, *c_), (X + .10, *c_), .015, .015, STEEL, 3)
    for q in (-.55, -.94, -1.02): mg.spin((L, M + .02, q), (L, M + .02, q - .05), [(0, .103), (1, .103)], STEEL, 10)
    for a, c_ in (((L, M + .13, -1.06), (L, M + .31, -1.22)), ((L, M + .31, -1.22), (L, M + .17, w1 + .07))): mg.tube(a, c_, .028, .022, STEEL, 5)
    mg.tube((L + .07, M + .05, -.36), (L + .065, M + .09, -1.45), .011, .011, DARK, 3); mg.tube((L - .06, M - .05, -.36), (L - .06, M + .02, -1.40), .011, .011, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    zb = lambda s: half(s, False, .22)
    dn = Part('DoorNoseR', (.22, 4.3, zb(4.3)))
    plate(dn, [(.225, 3.62, zb(3.62) + .01), (.225, 4.98, zb(4.98) + .01), (.33, 4.92, zb(4.9) - .34), (.33, 3.70, zb(3.7) - .33)], (.022, 0, 0), SKIN); P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (2.44, 9.75, -.12))
    plate(dm, [(2.42, 9.0, -.12), (2.45, 10.5, -.12), (2.66, 10.40, -.66), (2.64, 9.10, -.66)], (.022, 0, .008), SKIN)
    di = Part('x'); plate(di, [(1.66, 8.95, -.49), (1.66, 10.5, -.51), (1.60, 10.42, -.84), (1.60, 9.03, -.82)], (-.022, 0, 0), SKIN); dm.join(di)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # dark openings of the gear
    w = Part('GearWells')
    q = [[(-.21 + .42 * i / 4, 3.62 + 1.36 * j / 7, half(3.62 + 1.36 * j / 7, False, abs(-.21 + .42 * i / 4)) - .007) for i in range(5)] for j in range(8)]
    w.loft(q[::-1], DARK, closed=False)
    for e in (1, -1):
        rows = []
        for j in range(9):
            p = pod_ring(9.0 + 1.5 * j / 8); f = lambda u, v, t: (e * (u[0] + (v[0] - u[0]) * t + .004), u[1], u[2] + (v[2] - u[2]) * t - .008)
            rows.append([f(p[6], p[5], .45), f(p[5], p[4], 0), f(p[4], p[3], 0), f(p[3], p[2], 0)])
        w.loft(rows[::-1] if e > 0 else rows, DARK, closed=False)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); print(len(P), {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}, sum(sum(len(f) - 2 for f in p.f) for p in P.values()))
