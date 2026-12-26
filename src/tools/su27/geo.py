"""Shape of the Su-27 (one seat) in metres: x = right wing, s = distance back from the nose tip, z = up (0 = wing root).
The reference sheet looks like a MiG-29, so lengths and outlines are measured on the three-view drawing and photos of the real jet
(aerospaceweb.org): 21.94 x 14.70 x 5.93 m, wing leading edge 42 degrees.
Tools (Part, surface, wheel...) come from the F-16, the pilot from the F/A-18; build.py turns the pieces into meshes."""
import math, os, importlib.util


def _load(name, *path):
    s = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', *path))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


g18 = _load('geo18', 'fa18', 'geo.py'); g16 = g18.g16
Part, table, surface, pylon, wheel, plate, round_off = g16.Part, g16.table, g16.surface, g16.pylon, g16.wheel, g16.plate, g16.round_off
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
G = -2.10            # the ground under the wheels
LENGTH, SPAN = 21.94, 14.70
EX, EZ, ER = 1.20, -.38, .60      # middle and radius of an engine at the back
NS = 18.90           # here the nozzle begins
END = 17.60          # here the wide body ends; behind it only the tail between the engines and the two side booms go on
sin, cos, pi, tan = math.sin, math.cos, math.pi, math.tan

# s, half width, top, middle, bottom, half width with the strake, half thickness at its edge
BODY = [
    (0.00, .012, -.098, -.11, -.122, .012, 0),
    (0.12, .098, .000, -.108, -.214, .098, 0),
    (0.45, .230, .150, -.09, -.325, .230, 0),
    (1.00, .390, .360, -.045, -.430, .390, 0),
    (1.60, .500, .545, .01, -.485, .500, 0),
    (2.20, .560, .690, .06, -.510, .560, 0),
    (2.90, .625, .860, .11, -.530, .625, 0),
    (3.60, .660, 1.00, .14, -.535, .660, 0),
    (4.30, .680, 1.12, .16, -.535, .685, .01),
    (5.00, .690, 1.23, .17, -.530, .725, .025),
    (5.80, .690, 1.33, .17, -.520, .785, .04),
    (6.60, .685, 1.43, .16, -.505, .860, .055),
    (7.30, .680, 1.55, .14, -.470, .960, .07),
    (7.70, .675, 1.60, .13, -.440, 1.03, .08),
    (8.70, .660, 1.53, .09, -.320, 1.29, .11),
    (9.70, .650, 1.38, .05, -.255, 1.68, .125),
    (10.40, .640, 1.245, .025, -.235, 2.09, .145),
    (10.70, .638, 1.19, .02, -.232, 2.15, .160),
    (11.2, .630, 1.09, .01, -.23, 2.165, .185),
    (12.2, .610, .90, .0, -.23, 2.17, .215),
    (13.5, .580, .69, .0, -.23, 2.17, .220),
    (15.0, .550, .49, .0, -.23, 2.17, .210),
    (16.4, .530, .37, .0, -.25, 2.17, .185),
    (17.60, .620, .310, -.01, -.300, 2.16, .150),
    (17.62, .620, .310, -.01, -.300, .620, 0),
    (18.9, .580, .240, -.03, -.330, .580, 0),
    (19.7, .470, .190, -.05, -.320, .470, 0),
    (20.4, .370, .130, -.06, -.290, .370, 0),
    (21.0, .290, .075, -.08, -.250, .290, 0),
    (21.6, .195, .015, -.10, -.215, .195, 0),
    (21.94, .070, -.055, -.115, -.175, .070, 0),
]
COLS = (0, .156, .309, .42, .52, .64, .76, .865, .945, .985)
OUTER = (.07, .15, .25, .36, .47, .58, .68, .78, .87, .94, .98)
SIDEC = 4            # columns 0..SIDEC are cut out above the cockpit


def half(s, up, x):
    b, zt, ze, zb, xs, th = table(BODY, s)
    x = abs(x)
    h = (zt - ze) if up else (ze - zb)
    if up: n = table([(0, 2.0), (3, 2.05), (5, 2.25), (7, 2.2), (9.5, 1.8), (15, 1.7), (17.5, 2.0), (22, 2.2)], s)[0]
    else: n = table([(0, 2.0), (3, 2.1), (6, 2.3), (9, 3), (12, 4), (17.5, 4), (19, 2.4), (22, 2.2)], s)[0]
    a = h * max(0, 1 - min(1, x / b)**n)**(1 / n)
    m = table([(0, 2.0), (7, 2.0), (10.4, 2.0), (12.5, 2.6), (17.4, 3.4)], s)[0]
    c = th * max(0, 1 - min(1, x / xs)**m)**(1 / m)
    k = table([(0, 3), (6.0, 2.6), (9.0, 1.7), (17.4, 1.7)], s)[0] if up else 3      # smaller = a softer foot of the spine
    r = (a**k + c**k)**(1 / k)
    if up and 10.5 < s < END + .01:       # the upper side rises softly over the engines
        R = table(TUBE, s)[10] + .025 * (1 - max(0, s - 15) / 2.6); f = min(1, (s - 10.5) / 5.5); f = f * f * (3 - 2 * f)
        q = max(0, 1 - ((x - EX) / (R + .15 * (1 - f)))**2)**.5 * (R + EZ - ze) * f
        r = (r**5 + max(0, q)**5)**.2
    return ze + r if up else ze - r


def body_ring(s):
    b, zt, ze, zb, xs, th = table(BODY, s)
    xx = [b * c for c in COLS]
    xx += [xx[-1] + (xs - xx[-1]) * t for t in OUTER]
    r = [(x, s, half(s, True, x)) for x in xx] + [(xs, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- engine tube: a raked box at the intake, round at the nozzle ----
# s, top inner x,z, top outer x,z, bottom outer x,z, bottom inner x,z, corner radius, share of the circle, its radius
TUBE = [
    (8.75, .66, -.13, 1.40, -.10, 1.62, -.98, .68, -1.06, .070, 0, .64),
    (10.4, .64, -.08, 1.76, -.05, 1.75, -1.08, .66, -1.17, .10, 0, .64),
    (12.0, .62, -.02, 1.80, .00, 1.78, -1.12, .63, -1.21, .17, 0, .66),
    (13.5, .59, .06, 1.82, .06, 1.80, -1.13, .60, -1.20, .26, .10, .69),
    (15.0, .56, .17, 1.84, .17, 1.83, -1.10, .57, -1.13, .34, .42, .69),
    (16.4, .54, .27, 1.86, .27, 1.86, -1.04, .54, -1.04, .40, .85, .68),
    (17.6, .54, .28, 1.86, .28, 1.86, -1.04, .54, -1.04, .40, 1, .665),
    (NS, .54, .28, 1.86, .28, 1.86, -1.04, .54, -1.04, .40, 1, ER),
]
NT = 44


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


RAKE = 1.60          # the lower lip stands this much behind the upper one


def raked(ring, k=1.0):
    return [(x, s + k * RAKE * min(1, max(0, (-.10 - z) / .94)), z) for x, s, z in ring]


# ---- wing ----
WX = 2.12                                    # the wing begins here
LE = lambda x: 10.44 + .913 * (x - WX)
TE = lambda x: 15.76 + .310 * (x - WX)
HINGE = lambda x: 14.58 + .450 * (x - WX)
WZ = lambda x: -.044 * (x - 2.1)             # the wings hang a little
F0, F1 = 2.27, 5.46                          # flaperon
TIP, RAILX = 7.14, 7.24


def wing(part, flap):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (q[2] - q[1])
    T = .022
    surface(part, [(1.70, 10.9, TE(1.9)), (2.02, 10.55, TE(2.02)), full(WX), full(F0 - .012)], [0] * 4, [1] * 4, put, T)     # its root lies inside the body
    a = [full(F0 - .012), full(3.0), full(3.8), full(4.6), full(F1 + .012)]
    surface(part, a, [0] * 5, [cut(q) for q in a], put, T)
    surface(part, [full(F1 + .012), full(6.3), full(TIP)], [0] * 3, [1] * 3, put, T)
    a = [full(F0), full(3.3), full(4.4), full(F1)]
    surface(flap, a, [cut(q) + .008 for q in a], [1] * 4, put, T)


# ---- fins: upright, on the side booms ----
CANT = 0.0
FX, FZ, FH = 2.10, .12, 3.71
up_fin = lambda h, s, t: (FX + h * sin(CANT) + t * cos(CANT), s, FZ + h * cos(CANT) - t * sin(CANT))
FLE = lambda h: 14.90 + .775 * h
FTE = lambda h: 18.50 + .05 * h
RUD0, RUD1, HK = .46, 2.44, .70
FCUT = 3.24          # from here the tip is cut slanting

CANOPY = [(4.08, .06, 1.115), (4.20, .19, 1.20), (4.42, .31, 1.345), (4.75, .405, 1.54), (5.10, .465, 1.70), (5.50, .50, 1.825), (5.90, .51, 1.885), (6.30, .505, 1.89), (6.70, .475, 1.85),
          (7.05, .415, 1.78), (7.35, .32, 1.705), (7.60, .20, 1.655)]
CS = [4.08, 4.12, 4.20, 4.30] + [4.42 + .1226 * i for i in range(26)] + [7.60]
BOWS = ((5.02, .085), (6.50, .07))
CREW = (1.25, .57)


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s)
    w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .10 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


def fins(p, x, s, z, r, sets, m=WHITE):
    """crosses of fins on a rocket: every set is an outline (distance from the axis, place along the jet)"""
    for q in range(4):
        w = pi / 4 + q * pi / 2; d = (cos(w), sin(w)); t = .009; n = (-d[1] * t, d[0] * t)
        for a in sets:
            k = len(a); v = [(x + d[0] * rr + n[0] * e, s + f, z + d[1] * rr + n[1] * e) for e in (1, -1) for rr, f in a]
            p.add(v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], m)


def rocket(p, x, s, z, L, r, kind):
    """R-73 (short, sees heat) and R-27 (long, radar, fins that grow wider outwards)"""
    if kind == 'heat':
        nose = [(0, r * .30), (.008, r * .56), (.020, r * .74), (.045, r * .90), (.075, r)]; k = .075
        sets = (((.07, .27), (.07, .37), (.125, .37), (.125, .33)), ((.07, .46), (.07, .66), (.185, .66), (.185, .60)), ((.07, 2.18), (.07, 2.82), (.255, 2.82), (.255, 2.52)))
    else:
        nose = [(0, r * .06), (.02, r * .30), (.05, r * .60), (.09, r * .86), (.13, r)]; k = .13
        sets = (((.10, .60), (.10, .74), (.17, .74), (.17, .68)), ((.10, 1.66), (.10, 1.86), (.40, 2.10), (.42, 1.96), (.40, 1.62)), ((.10, 3.42), (.10, 3.96), (.37, 3.96), (.37, 3.74)))
    p.spin((x, s, z), (x, s + L * k, z), [(t / k, q) for t, q in nose], SEEKER, 11)
    p.spin((x, s + L * k, z), (x, s + L, z), [(0, r), (.97, r), (1, r * .82)], WHITE, 11)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), r * .6, r * .55, DARK, 8)
    fins(p, x, s, z, r, sets)


#        x, nose, z, length, radius, kind; fired in this order from both sides
ROCKETS = [(RAILX, 13.42, -.475, 2.93, .085, 'heat'), (6.10, 13.55, -.600, 2.93, .085, 'heat'), (4.30, 11.75, -.690, 4.08, .115, 'radar'), (EX, 10.95, -1.500, 4.08, .115, 'radar')]

# bulge for the main wheels between the engine and the wing: s, middle, half width, depth
POD = [(10.60, 1.98, .06, .02), (11.0, 2.02, .26, .20), (11.6, 2.06, .37, .38), (12.6, 2.08, .40, .47), (13.5, 2.07, .36, .42), (14.4, 2.02, .24, .25), (15.2, 1.95, .06, .03)]


def pod_ring(s, grow=0.0, n=12):
    c, w, d = table(POD, s)
    return [(c + (w + grow) * cos(pi * i / n), s, -.07 - (d + grow) * sin(pi * i / n)**.8) for i in range(n + 1)]


def build():
    P = {}
    b = Part('Body')
    ss = [0, .05, .12, .25, .45, .7, 1.0, 1.3, 1.6, 1.9, 2.2, 2.55, 2.9, 3.25, 3.6, 3.95, 4.3, 4.55, 4.85, 5.15, 5.5, 5.8, 6.2, 6.6, 7.0, 7.3, 7.7, 8.2, 8.7, 9.2, 9.7, 10.1, 10.4, 10.7, 11.2, 11.7, 12.2, 12.8, 13.5, 14.2, 15.0, 15.7, 16.4,
          17.0, 17.60, 17.62, 18.2, 18.9, 19.3, 19.7, 20.05, 20.4, 20.7, 21.0, 21.3, 21.6, 21.8, 21.94]
    ss = sorted(ss + [(p + q) / 2 for p, q in zip(ss, ss[1:]) if q < 10.5 and q - p > .16])
    rings = [body_ring(s) for s in ss]
    n = len(rings[0]); c0, c1 = ss.index(4.55), ss.index(7.0)
    b.loft(rings, SKIN, True, True, skip=lambda i, k: c0 <= i < c1 and (k < SIDEC or k >= n - SIDEC))

    r = Part('r')
    # ---- engine tube with the raked intake; it hangs a little below the strake, so the slow air passes between ----
    st = [8.75, 9.0, 9.3, 9.7, 10.2, 10.8, 11.5, 12.2, 12.9, 13.6, 14.3, 15.0, 15.7, 16.4, 17.0, 17.6, 18.3, NS]
    blend = lambda s: max(0, 1 - (s - 8.75) / 4.6)      # the slope of the lip fades out along the tube
    lip = [raked(tube(8.75, 1, i, at=a)) for i, a in ((.048, 8.795), (.036, 8.735), (.022, 8.712), (.010, 8.712), (.002, 8.735))]
    r.loft(lip + [raked(tube(s), blend(s)) for s in st], SKIN)
    # the duct starts 2.5 mm off the lip: with shared points both would get the same place in the picture
    r.loft([raked(tube(8.75, 1, .0505, at=8.7975)), raked(tube(9.0, 1, .065), blend(9.0)), raked(tube(9.7, .97, .06), blend(9.7)), raked(tube(10.8, .90, .06), blend(10.8)), raked(tube(12.0, .78, .05), blend(12.0)), tube(13.2, .55)][::-1], INTAKE, True)
    ring = lambda s, q: [(EX + q * cos(math.radians(135) - 2 * pi * i / NT), s, EZ + q * sin(math.radians(135) - 2 * pi * i / NT)) for i in range(NT)]
    r.loft([ring(NS, ER), ring(NS + .03, ER - .02), ring(NS + .03, .50)], SKIN)
    # wall between the strake and the intake
    r.loft([[(x0, s, -.16), (x1, s, -.16), (x1, s, half(s, False, 1.0) + .06), (x0, s, half(s, False, 1.0) + .06)] for s, x0, x1 in ((8.95, .95, 1.0), (9.3, .80, 1.22), (10.4, .75, 1.5), (11.6, .75, 1.6))], SKIN, True, True)
    fl = Part('FlaperonR', (F0, HINGE(F0), WZ(F0)))
    wing(r, fl)
    # bulge of the main wheels
    r.loft([pod_ring(s) for s in (10.6, 10.8, 11.0, 11.3, 11.6, 12.1, 12.6, 13.1, 13.5, 14.0, 14.4, 14.8, 15.2)], SKIN, closed=False)
    # side boom: carries fin and tail plane
    r.loft([[(p[0], s, p[1]) for p in round_off([(1.72, zt), (w, zt), (w, zb), (1.72, zb)], min(.09, (zt - zb) * .42), 24)]
            for s, w, zt, zb in ((14.4, 2.12, .10, -.10), (15.0, 2.19, .17, -.22), (15.9, 2.23, .20, -.33), (17.0, 2.24, .20, -.35), (18.0, 2.24, .18, -.33), (19.0, 2.23, .13, -.26), (19.7, 2.21, .07, -.19), (20.05, 2.16, .02, -.13))], SKIN, True, True)
    # rail on the wing tip
    tz = WZ(RAILX)
    r.spin((RAILX, 13.95, tz), (RAILX, 17.27, tz), [(0, .012), (.03, .045), (.09, .075), (.86, .075), (.95, .055), (1, .02)], SKIN, 8)
    r.box(RAILX - .035, RAILX + .035, 14.35, 16.05, tz - .135, tz - .05, SKIN, 1.3, .08)
    # pylons of the wing and of the engine
    pylon(r, 6.10, 14.20, 16.30, -.50, WZ(6.10) - .02, .055); r.box(6.045, 6.155, 14.55, 16.15, -.525, -.45, SKIN, .9)
    pylon(r, 4.30, 12.75, 15.30, -.54, WZ(4.30) - .03, .065); r.box(4.235, 4.365, 13.10, 15.10, -.585, -.50, SKIN, .9)
    r.loft([[(EX - w * .7, s, z0), (EX + w * .7, s, z0), (EX + w, s, z1), (EX - w, s, z1)] for s, w, z0, z1 in ((11.75, .02, -1.32, -1.05), (12.05, .075, -1.395, -1.05), (14.0, .075, -1.395, -1.05), (14.35, .02, -1.33, -1.05))], SKIN, True, True)
    # ---- fin ----
    full = lambda h: (h, FLE(h), FTE(h))
    surface(r, [full(-.05), full(RUD0 - .012)], [0, 0], [1, 1], up_fin, .020)
    surface(r, [full(RUD0 - .012), full(1.4), full(RUD1 + .012)], [0] * 3, [HK] * 3, up_fin, .020)
    surface(r, [full(RUD1 + .012), full(FCUT), (3.42, FLE(3.42), 18.32), (3.60, FLE(3.60) + .01, 17.98), (FH, FLE(FH) + .03, 17.82)], [0] * 5, [1] * 5, up_fin, .020)
    hinge = lambda h: FLE(h) + (FTE(h) - FLE(h)) * (HK + .004)
    rud = Part('RudderR', up_fin(RUD0, hinge(RUD0), 0))
    surface(rud, [full(RUD0), full(1.4), full(RUD1)], [HK + .008] * 3, [1] * 3, up_fin, .020)
    # scoop at the foot of the fin
    r.spin((FX, 14.98, .30), (FX, 16.4, .24), [(0, .10), (.02, .115), (.35, .12), (.8, .08), (1, .02)], SKIN, 8, False); r.spin((FX, 14.985, .30), (FX, 15.25, .30), [(0, .097), (.2, .085), (1, .05)], DARK, 8)
    # aerial strip near the tip, rods of the electronics behind
    r.spin(up_fin(2.72, FLE(2.72) - .16, 0), up_fin(2.72, FTE(2.72) + .05, 0), [(0, .010), (.05, .028), (.9, .028), (1, .012)], SKIN, 6)
    for h, L in ((2.60, .30), (2.86, .26), (3.02, .22)): r.tube(up_fin(h, FTE(h) - .05, 0), up_fin(h, FTE(h) + L, 0), .020, .010, DARK, 4)
    # ventral fin
    vt = lambda p, s, h: (2.12 + h, s, -.18 - 1.17 * p)
    surface(r, [(0, 15.72, 17.78), (.5, 16.08, 17.68), (.94, 16.40, 17.58), (1, 16.50, 17.50)], [0] * 4, [1] * 4, vt, .017)
    wick = lambda a, t: r.tube(a, t, .006, .003, DARK, 3)
    for x in (5.7, 6.2, 6.7): wick((x, TE(x) - .01, WZ(x)), (x, TE(x) + .15, WZ(x) - .01))
    # air data probes and aerials beside the windscreen
    r.spin((.655, 3.55, .20), (.80, 3.40, .18), [(0, .022), (.6, .014), (1, .006)], STEEL, 6)
    r.spin((.60, 3.22, .42), (.66, 3.20, .43), [(0, .07), (.6, .062), (1, .02)], DARK, 8)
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
    s0 = CS[0]; zf = half(s0, True, .03)
    b.loft([[(.115, s0, zf - .02), (.09, s0, zf + .012), (.066, s0, zf + .045), (-.066, s0, zf + .045), (-.09, s0, zf + .012), (-.115, s0, zf - .02)],
            [(.05, s0 - .08, zf - .04), (.04, s0 - .08, zf - .03), (.03, s0 - .08, zf - .024), (-.03, s0 - .08, zf - .024), (-.04, s0 - .08, zf - .03), (-.05, s0 - .08, zf - .04)]], SKIN, closed=False)
    for s, w in BOWS:
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.025)], canopy_ring(s, .014), canopy_ring(s + w, .014), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.025)]], SKIN, closed=False)
    b.loft([canopy_ring(s, .012) for s in (7.36, 7.45, 7.54, 7.60, 7.66)], SKIN, closed=False)      # metal end of the canopy
    # ball of the infrared sight in the middle before the windscreen
    zi = half(3.78, True, 0); b.spin((0, 3.80, zi - .06), (0, 3.80, zi + .06), [(0, .125), (.6, .12), (1, .10)], SKIN, 9); b.ball((0, 3.79, zi + .085), (.092, .092, .092), VISOR, 9, 5)
    b.spin((0, .02, -.11), (0, -.62, -.125), [(0, .022), (.30, .016), (.34, .010), (1, .004)], STEEL, 6)          # probe
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    blade(0, 7.80, half(7.8, True, 0) - .02, .24, .16); blade(0, 11.9, half(11.9, True, 0) - .02, .17, .20); blade(0, 4.5, half(4.5, False, 0) + .02, -.17, .16); blade(0, 9.4, half(9.4, False, 0) + .02, -.15, .16)
    # muzzle of the gun in the right strake
    gx = .76; zg = half(6.9, True, gx)
    b.spin((gx, 6.35, zg - .05), (gx + .02, 7.6, zg - .01), [(0, .055), (.05, .080), (.5, .085), (1, .02)], SKIN, 8, False); b.spin((gx, 6.355, zg - .05), (gx, 6.6, zg - .03), [(0, .052), (.1, .034), (1, .03)], DARK, 8, True)
    # end of the tail: lid of the brake parachute
    b.spin((0, 21.93, -.12), (0, 21.97, -.12), [(0, .045), (1, .030)], DARK, 8)
    P['Body'] = b
    P['FlaperonR'], P['FlaperonL'] = fl, fl.mirror('FlaperonL')
    P['RudderR'], P['RudderL'] = rud, rud.mirror('RudderL')
    # ---- tail planes ----
    sr = Part('StabR', (2.26, 18.62, -.09))
    surface(sr, STAB, [0] * len(STAB), [1] * len(STAB), lambda x, s, h: (x, s, -.09 + h), .020)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS if s < 7.4][::-1], 0, closed=False)
    hud = [(-.085, 4.72, 1.26), (.085, 4.72, 1.26), (.075, 4.81, 1.45), (-.075, 4.81, 1.45)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    T0, T1 = tub(4.52, .30, .62, 1.05), tub(7.02, .36, .60, 1.34)
    c.loft([T0, tub(5.05, .352, .50, 1.11), tub(5.85, .368, .50, 1.19), tub(6.60, .372, .53, 1.27), T1], COCKPIT, closed=False)
    c.add(T1, [(3, 2, 1, 0)], COCKPIT); c.add(T0, [(0, 1, 2, 3)], COCKPIT)
    hood = [[(x, s, z) for x, z in ((-w, h - .10), (-w, h * .985), (-w * .55, h + .05), (w * .55, h + .05), (w, h * .985), (w, h - .10))] for s, w, h in ((4.36, .15, 1.12), (4.50, .24, 1.17), (4.71, .29, 1.22))]
    c.loft(hood, DARK, True, True)
    c.box(-.10, .10, 4.50, 4.68, 1.22, 1.275, DARK, .8, .05)
    g18.crew(c, *CREW)
    c.box(-.33, .33, 6.50, 7.0, .60, 1.36, DARK, .9, .10)             # equipment behind the seat
    for q in range(3): c.box(-.22 + q * .16, -.10 + q * .16, 6.62, 6.95, 1.36, 1.42, COCKPIT, .85)
    P['Cockpit'] = c

    # ---- nozzles: 16 petals each, behind a dark metal ring ----
    z = Part('NozzleR', (EX, NS, EZ)); Q = 16; petal = 2 * pi / Q
    KS, KR = .72, .865
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.045, 1, 0), (.06, 0, .2), (.35, -.14, .95), (.65, -.14, .95), (.94, 0, .2)):
                a = petal * (i + t); u = (q - gap * g_) * KR
                out.append((EX + u * cos(a), NS + (s + saw * e) * KS, EZ + u * sin(a)))
        return out
    z.loft([noz(-.03, .655), noz(.02, .69), noz(.24, .70), noz(.25, .685), noz(.28, .685), noz(.29, .705), noz(.52, .705), noz(.535, .69), noz(.55, .69, .012), noz(.565, .708, .014), noz(.62, .706, .016), noz(.63, .685, .018),
            noz(.86, .665, .020), noz(1.08, .630, .020), noz(1.09, .642, .020), noz(1.13, .638, .020), noz(1.14, .620, .020), noz(1.36, .575, .020), noz(1.58, .520, .020, .05), noz(1.61, .512, .018, .07)], METAL)
    z.loft([noz(1.61, .512, .018, .07), noz(1.61, .497, .012, .07), noz(1.30, .545, .012), noz(1.0, .585, .012), noz(.62, .585, .010), noz(.30, .55)], HOT)
    z.loft([noz(.30, .55), noz(.26, .32), noz(.10, .11)], HOT, False, True)
    at = lambda q, a, s: (EX + q * KR * cos(a), NS + s * KS, EZ + q * KR * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.13, a, .28), at(.52, a, .34), .013, .013, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.29, .43): z.loft([circ(.46, q), circ(.42, q - .025), circ(.42, q + .025), circ(.46, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- rockets ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); rocket(p, x * e, s, zz, L, q, kind); P[p.name] = p

    # ---- landing gear ----
    N0 = 7.32; ng = Part('GearNose', (0, N0, -.45)); w0 = G + .34; A = N0 + .16
    wheel(ng, (0, A, w0), .34, .23)
    for e in (1, -1):
        ng.tube((e * .165, N0 + .06, -1.36), (e * .155, A, w0), .036, .040, WHITE, 8)          # fork
        ng.tube((e * .115, A, w0), (e * .20, A, w0), .05, .042, STEEL, 8)
        ng.tube((e * .24, N0 - .95, -.50), (e * .05, N0 - .02, -1.02), .032, .028, WHITE, 7)
        ng.spin((e * .15, N0 - .17, -1.00), (e * .15, N0 - .05, -1.00), [(0, .078), (1, .050)], LIGHT, 11)
        ng.tube((e * .05, N0 + .08, -.5), (e * .055, N0 + .08, -1.30), .010, .010, DARK, 3)
        ng.tube((e * .15, A + .02, w0 + .05), (e * .15, A + .37, w0 + .10), .012, .012, STEEL, 4)
    # mud guard behind the wheel
    ng.loft([[(-.17, A + q * cos(a), w0 + q * sin(a)) for q in (.385, .40)] + [(.17, A + q * cos(a), w0 + q * sin(a)) for q in (.40, .385)] for a in (math.radians(d) for d in range(-28, 78, 15))], DARK, True, True)
    ng.tube((0, N0, -.42), (0, N0 + .04, -1.12), .085, .076, WHITE, 11)
    ng.tube((0, N0 + .04, -1.08), (0, N0 + .06, -1.34), .054, .054, STEEL, 9)
    ng.tube((-.19, N0 + .06, -1.36), (.19, N0 + .06, -1.36), .050, .050, WHITE, 8)
    ng.tube((-.16, N0 - .08, -1.00), (.16, N0 - .08, -1.00), .015, .015, WHITE, 5)
    for q in (-.72, -.98, -1.06): ng.spin((0, N0 + .03, q), (0, N0 + .03, q - .05), [(0, .100), (1, .100)], STEEL, 10)
    P['GearNose'] = ng
    M = 13.20; mg = Part('GearMainR', (2.10, M, -.35)); w1 = G + .515; X = 2.36; HX = 2.10
    wheel(mg, (X, M + .16, w1), .515, .35)
    mg.tube((HX, M, -.30), (HX, M + .05, -1.12), .110, .100, WHITE, 12)
    mg.tube((HX, M + .05, -1.08), (HX, M + .16, w1 - .03), .070, .070, STEEL, 10)
    mg.tube((HX - .05, M + .16, w1), (X + .16, M + .16, w1), .074, .058, STEEL, 9)
    mg.tube((HX + .02, M - .95, -.42), (HX, M - .01, -1.02), .046, .040, WHITE, 8)
    mg.tube((1.84, M + .45, -.60), (HX - .02, M + .06, -.98), .036, .036, WHITE, 7)
    mg.spin((X - .21, M + .16, w1), (X - .10, M + .16, w1), [(0, .24), (.5, .30), (1, .30)], DARK, 12)
    for q in range(8):
        a = pi * q / 4; c_ = (M + .16 + .18 * cos(a), w1 + .18 * sin(a)); mg.tube((X + .09, *c_), (X + .118, *c_), .018, .018, STEEL, 3)
    for q in (-.60, -1.00, -1.08): mg.spin((HX, M + .03, q), (HX, M + .03, q - .06), [(0, .126), (1, .126)], STEEL, 10)
    for a, c_ in (((HX, M + .15, -1.10), (HX, M + .38, -1.28)), ((HX, M + .38, -1.28), (HX, M + .24, w1 + .06))): mg.tube(a, c_, .032, .025, STEEL, 5)
    mg.tube((HX + .10, M + .06, -.45), (HX + .09, M + .12, -1.50), .012, .012, DARK, 3); mg.tube((HX - .08, M - .06, -.45), (HX - .08, M + .04, -1.45), .012, .012, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.24, 6.3, -.49))
    plate(dn, [(.25, 5.45, -.485), (.25, 7.15, -.455), (.36, 7.08, -.88), (.36, 5.55, -.92)], (.022, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (2.44, 12.2, -.25))
    plate(dm, [(2.46, 11.35, -.22), (2.46, 13.05, -.22), (2.66, 12.95, -.92), (2.66, 11.50, -.96)], (.022, 0, .008), SKIN)
    di = Part('x'); plate(di, [(2.00, 13.55, -.40), (2.30, 13.55, -.36), (2.27, 13.62, -.95), (2.01, 13.62, -.95)], (0, .022, 0), SKIN); dm.join(di)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # dark openings of the gear
    w = Part('GearWells')
    q = [[(-.22 + .44 * i / 4, 5.45 + 1.95 * j / 7, half(5.45 + 1.95 * j / 7, False, abs(-.22 + .44 * i / 4)) - .007) for i in range(5)] for j in range(8)]
    w.loft(q[::-1], DARK, closed=False)
    for e in (1, -1):
        rows = [[(e * x, s, z) for x, s, z in pod_ring(11.35 + 2.15 * j / 9, .008)[1:9]] for j in range(10)]
        w.loft(rows if e > 0 else rows[::-1], DARK, closed=False)
    P['GearWells'] = w
    return P


# tail plane: span, front, back
STAB = [(2.265, 16.78, 20.05), (3.0, 17.59, 20.17), (3.8, 18.47, 20.31), (4.45, 19.19, 20.42), (4.90, 19.70, 19.92)]

if __name__ == '__main__':
    P = build(); print(len(P), {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}, sum(sum(len(f) - 2 for f in p.f) for p in P.values()))
    v = [q for k, p in P.items() for q in p.v]
    for i, n in enumerate(('span', 'length', 'height')): print(n, round(min(q[i] for q in v), 2), round(max(q[i] for q in v), 2))
