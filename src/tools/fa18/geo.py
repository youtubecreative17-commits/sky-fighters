"""Shape of the two-seat F/A-18 in metres, after the reference sheet of 25 Dec: x = right wing, s = distance back from the
nose tip, z = up (0 = wing root). Tools (Part, surface, missile...) come from the F-16; build.py turns the pieces into meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'f16', 'geo.py')
_s = importlib.util.spec_from_file_location('geo16', _p); g16 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g16)
Part, table, surface, missile, pylon, wheel, plate, round_off = g16.Part, g16.table, g16.surface, g16.missile, g16.pylon, g16.wheel, g16.plate, g16.round_off
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
BOMB, BAND = 17, 18
G = -2.25            # the ground under the wheels
EX, EZ, ER = .665, -.36, .625      # middle and radius of an engine at the back
sin, cos, pi = math.sin, math.cos, math.pi

# s, half width, top, middle, bottom, half width with the strake, half thickness of the strake
BODY = [
    (0.00, .012, -.408, -.42, -.432, .012, 0),
    (0.12, .072, -.345, -.418, -.492, .072, 0),
    (0.45, .175, -.235, -.40, -.568, .175, 0),
    (1.00, .305, -.095, -.365, -.640, .305, 0),
    (1.60, .410, .045, -.32, -.688, .410, 0),
    (2.20, .490, .180, -.25, -.715, .490, 0),
    (2.90, .550, .330, -.14, -.735, .550, 0),
    (3.60, .590, .465, -.01, -.745, .592, .005),
    (4.10, .610, .545, .09, -.75, .640, .02),
    (4.60, .622, .590, .145, -.75, .84, .035),
    (5.20, .630, .605, .155, -.75, 1.10, .045),
    (5.90, .632, .620, .14, -.75, 1.41, .055),
    (6.60, .632, .645, .115, -.75, 1.70, .065),
    (7.30, .632, .750, .085, -.76, 1.92, .08),
    (7.90, .628, .930, .055, -.78, 2.03, .095),
    (8.50, .620, .975, .035, -.81, 2.03, .115),
    (9.50, .590, .960, .015, -.90, 1.97, .145),
    (10.7, .530, .890, .005, -1.03, 1.86, .18),
    (11.9, .450, .785, .0, -1.12, 1.76, .205),
    (12.9, .370, .670, .0, -1.12, 1.66, .215),
    (13.9, .290, .540, -.01, -1.03, 1.53, .22),
    (14.9, .215, .415, -.03, -.88, 1.42, .215),
    (15.7, .150, .300, -.07, -.72, 1.28, .20),
    (16.45, .085, .130, -.14, -.52, .98, .15),
]
ANG = [math.radians(a) for a in range(0, 82, 9)]
OUTER = (.10, .22, .36, .50, .64, .77, .87, .94, .98)


def half(s, up, x):
    b, zt, ze, zb, xs, th = table(BODY, s)
    x = abs(x)
    h = (zt - ze) if up else (ze - zb)
    n = table([(0, 2.0), (8, 2.0), (10, 1.75), (14, 1.7), (16.5, 1.8)], s)[0] if up else table([(0, 2.0), (4, 2.15), (8, 2.4), (16.5, 2.4)], s)[0]
    a = h * max(0, 1 - min(1, x / b)**n)**(1 / n)
    m = table([(0, 2.0), (7, 2.0), (9, 2.6), (16.5, 3.0)], s)[0]
    c = th * max(0, 1 - min(1, x / xs)**m)**(1 / m)
    k = table([(0, 3), (7.5, 3), (10, 2.2), (16.5, 2.2)], s)[0] if up else 3      # smaller = a softer foot of the spine
    r = (a**k + c**k)**(1 / k)
    return ze + r if up else ze - r


def body_ring(s):
    b, zt, ze, zb, xs, th = table(BODY, s)
    xx = [b * sin(a) for a in ANG]
    xx += [xx[-1] + (xs - xx[-1]) * t for t in OUTER]
    r = [(x, s, half(s, True, x)) for x in xx] + [(xs, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- engine tube: a slanted box at the intake, round at the nozzle ----
# s, top inner x,z, top outer x,z, bottom outer x,z, bottom inner x,z, corner radius, share of the circle, its radius
TUBE = [
    (8.30, .74, -.055, 1.46, -.060, 1.10, -1.06, .40, -1.05, .085, 0, .62),
    (9.20, .66, -.03, 1.52, -.030, 1.16, -1.10, .32, -1.09, .10, 0, .62),
    (10.2, .45, -.0, 1.56, -.0, 1.26, -1.15, .22, -1.15, .16, 0, .64),
    (11.4, .30, .03, 1.56, .03, 1.34, -1.19, .15, -1.19, .22, .10, .67),
    (12.6, .18, .10, 1.52, .10, 1.38, -1.19, .08, -1.19, .28, .30, .69),
    (13.8, .06, .20, 1.44, .20, 1.40, -1.14, .04, -1.14, .34, .62, .695),
    (15.0, .02, .28, 1.34, .28, 1.34, -1.05, .02, -1.05, .40, .92, .685),
    (15.8, .02, .28, 1.32, .28, 1.32, -1.01, .02, -1.01, .40, 1, .662),
    (16.5, .02, .28, 1.32, .28, 1.32, -1.0, .02, -1.0, .40, 1, ER),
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


RAKE = .95          # the upper lip stands this much in front of the lower one


def raked(ring, k=1.0):
    return [(x, s + RAKE * k * min(1, max(0, (-.055 - z) / 1.0)), z) for x, s, z in ring]


# ---- wing ----
LE0 = lambda x: 8.10 + .556 * (x - 2.03)
TOOTH = 4.84
LE = lambda x: LE0(x) - (.13 if x > TOOTH else 0)
TE = lambda x: 12.95 - .10 * (x - 1.70)
HINGE = lambda x: 11.50 + .11 * (x - 1.79)
WZ = lambda x: -.050 * (x - 1.7)      # the wings hang a little
F0, F1, F2, F3 = 1.84, 4.30, 4.36, 6.02      # flap, aileron
TIP = 6.17


def wing(part, flap, ail):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x, tooth=False: (x, LE0(x) - (.13 if tooth else 0), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(1.4), full(F0 - .012)], [0, 0], [1, 1], put)
    a = [full(F0 - .012), full(2.6), full(3.4), full(F1 + .03)]
    surface(part, a, [0] * 4, [cut(q) for q in a], put)
    a = [full(F1 + .03), full(TOOTH)]
    surface(part, a, [0] * 2, [cut(q) for q in a], put)
    a = [full(TOOTH, True), full(5.5, True), full(F3 + .012, True)]
    surface(part, a, [0] * 3, [cut(q) for q in a], put)
    surface(part, [full(F3 + .012, True), full(TIP, True)], [0, 0], [1, 1], put)
    for p, x0, x1 in ((flap, F0, F1), (ail, F2, F3)):
        a = [full(x0), full((x0 + x1) / 2), full(x1)]
        surface(p, a, [cut(q) + .008 for q in a], [1] * 3, put)


# ---- fins ----
CANT = math.radians(22)
FX, FZ, FH = 1.10, .16, 2.95
up_fin = lambda h, s, t: (FX + h * sin(CANT) + t * cos(CANT), s, FZ + h * cos(CANT) - t * sin(CANT))
FLE = lambda h: 12.62 + .955 * h
FTE = lambda h: 15.88 + .215 * h
RUD0, RUD1 = .42, 1.95

CANOPY = [(3.30, .06, .47), (3.42, .17, .545), (3.65, .27, .675), (4.0, .36, .87), (4.5, .435, 1.10), (5.0, .475, 1.27), (5.5, .495, 1.38), (6.1, .505, 1.45), (6.6, .50, 1.445),
          (7.0, .48, 1.37), (7.4, .44, 1.23), (7.75, .36, 1.09), (8.05, .26, 1.0)]
CS = [3.30, 3.34, 3.42, 3.52] + [3.65 + .1257 * i for i in range(36)]
BOWS = (4.42, 6.12)


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s)
    w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .10 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


def bomb(part, x, s, z):
    """slim 500 lb bomb: body, two yellow rings, four tail fins, fuze"""
    r, L = .145, 2.25
    part.spin((x, s, z), (x, s + L, z), [(0, .02), (.015, .045), (.03, .05), (.031, .062), (.10, .108), (.19, .138), (.30, r), (.50, r), (.62, .132), (.74, .098), (.80, .078), (.985, .066), (1, .05)], BOMB, 12)
    for q in (.215, .235):
        part.spin((x, s + L * q, z), (x, s + L * (q + .010), z), [(0, .1455), (1, .1475)], BAND, 12, False)
    part.spin((x, s - .05, z), (x, s + .01, z), [(0, .012), (.4, .022), (1, .03)], STEEL, 6)
    for q in range(4):
        w = pi / 4 + q * pi / 2
        d = (cos(w), sin(w)); t = .007; n = (-d[1] * t, d[0] * t); v = []
        for e in (1, -1):
            for rr, f in ((.07, .76), (.06, .985), (.205, .985), (.205, .87)):
                v.append((x + d[0] * rr + n[0] * e, s + L * f, z + d[1] * rr + n[1] * e))
        part.add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6)], BOMB)
    for q in (.36, .52):      # lugs
        part.box(x - .015, x + .015, s + L * q - .03, s + L * q + .03, z + r - .01, z + r + .05, STEEL)


def crew(c, ds, dz, stick=True):
    """seat with a pilot and the panel in front of them, moved from their place in the F-16"""
    o = len(c.v)
    c.add([(-.27, 3.42, .2), (.27, 3.42, .2), (.27, 3.42, .62), (.135, 3.42, .68), (-.135, 3.42, .68), (-.27, 3.42, .62)], [(5, 4, 3, 2, 1, 0)], COCKPIT)
    c.add([(-.27, 3.38, .2), (.27, 3.38, .2), (.27, 3.38, .62), (.135, 3.38, .68), (-.135, 3.38, .68), (-.27, 3.38, .62)], [(0, 1, 2, 3, 4, 5)], DARK)
    c.box(-.27, .27, 3.38, 3.42, .60, .62, DARK)
    for x in (-.17, .17):
        c.add([(x - .075, 3.428, .37), (x + .075, 3.428, .37), (x + .075, 3.428, .53), (x - .075, 3.428, .53)], [(3, 2, 1, 0)], SCREEN)
        for q in range(4):
            c.box(x - .062 + q * .034, x - .042 + q * .034, 3.424, 3.434, .545, .555, METAL)
    c.add([(-.07, 3.428, .24), (.07, 3.428, .24), (.07, 3.428, .355), (-.07, 3.428, .355)], [(3, 2, 1, 0)], SCREEN)
    c.add([(-.065, 3.427, .40), (.065, 3.427, .40), (.065, 3.427, .60), (-.065, 3.427, .60)], [(3, 2, 1, 0)], DARK)
    for e in (1, -1):
        c.box(min(e * .21, e * .32), max(e * .21, e * .32), 3.5, 4.6, .2, .42, COCKPIT)
        for q in range(5):
            c.box(e * .265 - .03, e * .265 + .03, 3.62 + q * .17, 3.72 + q * .17, .42, .428 + .008 * (q % 2), DARK if q % 2 else METAL)
    c.add([(x, s, z) for x in (-.2, .2) for s, z in ((4.02, .10), (4.38, .06), (4.72, .86), (4.72, 1.02), (4.88, 1.02), (4.88, .0), (4.02, .0))],
          [tuple(range(7)), tuple(range(13, 6, -1))] + [(i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7) for i in range(7)], DARK)
    c.box(-.11, .11, 4.64, 4.82, .86, 1.10, STRAP, .85)
    c.loft([[tuple(p) for p in r] for r in (
        [(-.13, 4.14, .14), (.13, 4.14, .14), (.14, 4.36, .10), (-.14, 4.36, .10)],
        [(-.17, 4.20, .36), (.17, 4.20, .36), (.17, 4.46, .32), (-.17, 4.46, .32)],
        [(-.20, 4.30, .62), (.20, 4.30, .62), (.20, 4.58, .60), (-.20, 4.58, .60)],
        [(-.09, 4.42, .76), (.09, 4.42, .76), (.09, 4.60, .74), (-.09, 4.60, .74)])], SUIT, True, True)
    c.box(-.105, .105, 4.265, 4.40, .36, .58, STRAP, .9)
    for e in (1, -1):
        c.tube((e * .19, 4.44, .60), (e * .25, 4.18, .40), .065, .05, SUIT, 7)
        hand = (e * .22, 3.88, .46) if e < 0 else (.05, 3.95, .42)      # the stick stands between the knees
        c.tube((e * .25, 4.18, .40), hand, .05, .038, SUIT, 7)
        c.ball((hand[0], hand[1] - .04, hand[2] + .01), (.045, .055, .045), DARK, 6, 3)
        c.tube((e * .09, 4.25, .20), (e * .13, 3.78, .32), .085, .065, SUIT, 7)
        c.tube((e * .13, 3.78, .32), (e * .10, 3.5, .10), .06, .05, SUIT, 7)
        c.box(e * .173 - .014, e * .173 + .014, 4.80, 4.92, .10, 1.06, METAL)
        c.add([(e * .075 - .022, 4.245, .30), (e * .075 + .022, 4.245, .30), (e * .06 + .022, 4.40, .74), (e * .06 - .022, 4.40, .74)], [(0, 1, 2, 3)], STRAP)
    c.ball((0, 4.50, .965), (.13, .155, .15), HELMET, 12, 7)
    c.ball((0, 4.458, .985), (.123, .14, .09), VISOR, 12, 5)
    c.spin((0, 4.40, .87), (0, 4.31, .80), [(0, .062), (.6, .05), (1, .03)], DARK, 8)
    c.tube((.0, 4.33, .80), (.10, 4.27, .56), .016, .016, DARK, 5, False)
    c.box(-.15, .15, 4.70, 4.78, 1.02, 1.09, METAL, .8)
    c.tube((-.035, 4.10, .16), (.035, 4.10, .16), .013, .013, SEEKER, 4)
    c.tube((0, 3.92, .06), (.045, 3.93, .47), .016, .022, DARK, 5)
    c.tube((-.262, 3.86, .42), (-.262, 3.90, .52), .02, .028, DARK, 5)
    for i in range(o, len(c.v)):
        x, s, z = c.v[i]
        c.v[i] = (x, s + ds, z + dz)


CREW = ((.72, .02), (2.32, .13))


def build():
    P = {}
    b = Part('Body')
    ss = [0, .05, .12, .25, .45, .7, 1.0, 1.3, 1.6, 1.9, 2.2, 2.55, 2.9, 3.3, 3.6, 3.85, 4.02, 4.35, 4.7, 5.1, 5.5, 5.9, 6.3, 6.7, 7.05, 7.3, 7.6, 7.9, 8.2, 8.6, 9.1, 9.7, 10.4, 11.1, 11.8, 12.5, 13.2, 13.9, 14.6, 15.2, 15.7, 16.1, 16.45]
    ss = sorted(ss + [(p + q) / 2 for p, q in zip(ss, ss[1:]) if q < 9.8 and q - p > .16])
    rings = [body_ring(s) for s in ss]
    n = len(rings[0])
    c0, c1 = ss.index(4.02), ss.index(7.3)
    b.loft(rings, SKIN, True, True, skip=lambda i, k: c0 <= i < c1 and (k < 5 or k >= n - 5))

    r = Part('r')
    # ---- engine tube with the raked intake ----
    st = [8.30, 8.55, 8.85, 9.2, 9.7, 10.2, 10.8, 11.4, 12.0, 12.6, 13.2, 13.8, 14.4, 15.0, 15.4, 15.8, 16.15, 16.5]
    blend = lambda s: max(0, 1 - (s - 8.30) / 2.6)      # the slope of the lip fades out along the tube
    lip = [raked(tube(8.30, 1, i, at=a)) for i, a in ((.052, 8.345), (.040, 8.285), (.026, 8.262), (.012, 8.262), (.002, 8.285))]
    outer = [raked(tube(s), blend(s)) for s in st]
    r.loft(lip + outer, SKIN)
    r.loft([raked(tube(8.30, 1, .052, at=8.345)), raked(tube(8.5, 1, .075)), raked(tube(9.2, .92, .05), .7), raked(tube(10.2, .82, .05), .3), tube(11.4, .55)][::-1], INTAKE, True)
    ring = lambda s, q: [(EX + q * cos(math.radians(135) - 2 * pi * i / NT), s, EZ + q * sin(math.radians(135) - 2 * pi * i / NT)) for i in range(NT)]
    r.loft([ring(16.5, ER), ring(16.53, ER - .02), ring(16.53, .50)], SKIN)
    # wall that keeps the slow air of the fuselage out of the intake
    # wing with flap and aileron
    fl, al = Part('FlaperonR', (F0, HINGE(F0), WZ(F0))), Part('AileronR', (F2, HINGE(F2), WZ(F2)))
    wing(r, fl, al)
    # hinge fairings below the wing
    for x in (2.55, 3.95, 5.3):
        z = WZ(x)
        r.loft([[(x + w * u, s, z + d * v - .03) for u, v in ((-1, 0), (-.8, -.8), (0, -1), (.8, -.8), (1, 0))] for s, w, d in ((10.6, .01, .02), (10.95, .045, .10), (11.45, .05, .15), (11.9, .035, .12), (12.35, .008, .04))], SKIN, True, True)
    # rail on the wing tip
    tz = WZ(TIP)
    r.loft([[(x0, s, tz - z), (x1, s, tz - z), (x1, s, tz + z), (x0, s, tz + z)] for s, x0, x1, z in ((9.75, 6.20, 6.24, .015), (10.0, 6.15, 6.30, .05), (12.45, 6.15, 6.30, .05), (12.7, 6.18, 6.26, .02))], SKIN, True, True)
    # pylons: tank, bomb, rocket
    for x, s0, s1, z1, w in ((2.45, 9.0, 11.6, -.50, .075), (3.40, 9.65, 11.75, -.50, .065), (4.35, 10.0, 11.85, -.50, .055)):
        pylon(r, x, s0, s1, z1, WZ(x) - .03, w)
        r.box(x - w * 1.15, x + w * 1.15, s0 + .32, s1 - .15, z1 - .055, z1 + .01, SKIN, .85)
    # ---- fins ----
    full = lambda h: (h, FLE(h), FTE(h))
    HK = .70
    surface(r, [full(-.22), full(RUD0 - .012)], [0, 0], [1, 1], up_fin, .024)
    surface(r, [full(RUD0 - .012), full(1.2), full(RUD1 + .012)], [0] * 3, [HK] * 3, up_fin, .024)
    surface(r, [full(RUD1 + .012), full(2.45), full(FH - .05), (FH, FLE(FH) + .07, FTE(FH) - .02)], [0] * 4, [1] * 4, up_fin, .024)
    hinge = lambda h: FLE(h) + (FTE(h) - FLE(h)) * (HK + .004)
    rud = Part('RudderR', up_fin(RUD0, hinge(RUD0), 0))
    surface(rud, [full(RUD0), full(1.2), full(RUD1)], [HK + .008] * 3, [1] * 3, up_fin, .024)
    # aerials and lamps on the back edge of the fin (the bars of the reference)
    for h, L, w in ((2.80, .34, .022), (2.56, .46, .034), (2.32, .40, .026)):
        s1 = FTE(h)
        r.spin(up_fin(h, s1 - L, 0), up_fin(h, s1 + .13, 0), [(0, .012), (.18, w), (.85, w), (1, w * .45)], SKIN, 6)
    # low fairing at the foot of the fin
    r.loft([[(FX + .02 + w * cos(a), s, half(s, True, FX) - .03 + d * max(0, sin(a))) for a in (pi * k / 8 for k in range(9))] for s, w, d in ((12.2, .01, .01), (12.8, .07, .08), (13.8, .10, .12), (15.0, .09, .10), (15.9, .02, .03))], SKIN, closed=False)
    # fairings below the engines (reference: side view and front view)
    r.loft([[(x0, s, zt), (x1, s, zt), (x1 - .03, s, zb + .05), (x1 - .09, s, zb), (x0 + .09, s, zb), (x0 + .03, s, zb + .05)] for s, x0, x1, zt, zb in
            ((12.55, .42, 1.02, -1.0, -1.17), (12.75, .40, 1.04, -1.0, -1.34), (13.0, .39, 1.05, -1.0, -1.46), (14.15, .40, 1.04, -.95, -1.46), (14.32, .42, 1.02, -.9, -1.40), (14.4, .44, 1.0, -.9, -1.0))], SKIN, True, True)
    # shelf of the tail plane
    r.loft([[(1.10, s, EZ - h), (w, s, EZ - h * .55), (w, s, EZ + h * .55), (1.10, s, EZ + h)] for s, w, h in ((13.9, 1.22, .02), (14.4, 1.39, .10), (15.6, 1.39, .12), (16.2, 1.34, .08), (16.45, 1.25, .02))], SKIN, True, True)
    # vents and scoops on the strake
    zq = half(8.75, True, 1.5)
    r.loft([[(1.32, s, z0), (1.62, s, z0), (1.60, s, z1), (1.34, s, z1)] for s, z0, z1 in ((8.55, zq - .04, zq + .005), (8.62, zq - .04, zq + .045), (9.1, zq - .04, zq + .02))], SKIN, True, True)
    zq = half(11.0, True, .95)
    r.loft([[(.88, s, z0), (1.04, s, z0), (1.02, s, z1), (.90, s, z1)] for s, z0, z1 in ((10.9, zq - .05, zq + .055), (11.25, zq - .05, zq + .01))], SKIN, True, True)
    # wicks
    wick = lambda a, t: r.tube(a, t, .006, .003, DARK, 3)
    for x in (4.8, 5.25, 5.7):
        wick((x, TE(x) - .01, WZ(x)), (x, TE(x) + .15, WZ(x) - .01))
    # probes on the nose, bright strips' frames are painted
    r.spin((.43, 1.86, -.27), (.55, 1.72, -.30), [(0, .022), (.6, .014), (1, .006)], STEEL, 6)
    r.spin((.40, 2.05, -.50), (.47, 2.05, -.56), [(0, .03), (.5, .026), (1, .012)], STEEL, 6)
    b.join(r); b.join(r.mirror('l'))

    # ---- frame of the canopy ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, top = table(CANOPY, s)
            z, z2 = half(s, True, w), half(s, True, w + .05)
            q = [(e * (w + .055), s, z2 - .012), (e * (w + .03), s, z + .012), (e * (w + .006), s, z + .045), (e * (w - .03), s, z + .045)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    zf = half(3.3, True, .03)
    b.loft([[(.115, 3.30, zf - .02), (.09, 3.30, zf + .012), (.066, 3.30, zf + .045), (-.066, 3.30, zf + .045), (-.09, 3.30, zf + .012), (-.115, 3.30, zf - .02)],
            [(.05, 3.22, zf - .04), (.04, 3.22, zf - .03), (.03, 3.22, zf - .024), (-.03, 3.22, zf - .024), (-.04, 3.22, zf - .03), (-.05, 3.22, zf - .04)]], SKIN, closed=False)
    for s, w in ((BOWS[0], .075), (BOWS[1], .085), (7.36, .05)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.025)], canopy_ring(s, .014), canopy_ring(s + w, .014), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.025)]], SKIN, closed=False)
    # aerials
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    top = lambda s: half(s, True, 0) - .02
    blade(0, 10.35, top(10.35), .24, .20); blade(0, 9.0, top(9.0), .10, .12); blade(0, 11.6, top(11.6), .08, .14)
    low = lambda s: half(s, False, 0) + .02
    blade(0, 3.0, low(3.0), -.26, .16); blade(0, 6.25, low(6.25), -.20, .15)
    b.box(-.07, .07, 3.42, 3.86, low(3.6) - .11, low(3.6), SKIN, 1, .0)
    for x in (-.17, -.085, 0, .085, .17):       # row of small aerials before the windscreen
        z = half(2.75, True, x)
        plate(b, [(x - .005, 2.70, z - .03), (x - .005, 2.82, z - .01), (x - .005, 2.82, z + .05), (x - .005, 2.77, z + .05)], (.01, 0, 0), SKIN)
    # gun in the nose
    zg = half(1.75, True, .0)
    b.spin((0, 1.66, zg - .035), (0, 2.02, zg + .035), [(0, .036), (.03, .05), (.7, .045), (1, .01)], STEEL, 8, False)
    b.spin((0, 1.665, zg - .034), (0, 1.9, zg + .01), [(0, .034), (1, .02)], DARK, 8, True)
    # hook between the engines, end of the spine
    b.tube((0, 13.3, -1.09), (0, 16.3, -.86), .036, .032, STEEL, 7)
    b.box(-.055, .055, 16.25, 16.46, -.94, -.82, STEEL, .7, .05)
    b.spin((0, 16.1, .05), (0, 17.05, -.05), [(0, .10), (.4, .085), (.9, .05), (1, .02)], SKIN, 8)
    P['Body'] = b
    P['FlaperonR'], P['FlaperonL'] = fl, fl.mirror('FlaperonL')
    P['AileronR'], P['AileronL'] = al, al.mirror('AileronL')
    P['RudderR'], P['RudderL'] = rud, rud.mirror('RudderL')
    # ---- tail planes ----
    sr = Part('StabR', (1.40, 15.25, EZ)); d = math.radians(6)
    put = lambda x, s, h: (1.40 + (x - 1.40) * cos(d) + h * sin(d), s, EZ - (x - 1.40) * sin(d) + h * cos(d))
    surface(sr, [(1.42, 13.62, 16.20), (2.0, 14.12, 16.52), (3.0, 14.98, 17.07), (4.08, 15.91, 17.66), (4.48, 16.26, 17.44)], [0] * 5, [1] * 5, put, .018)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')
    # ---- tanks ----
    tk = Part('TankR', (2.45, 9.9, -.90))
    a0, a1 = (2.45, 7.15, -.92), (2.45, 12.45, -.92)
    tk.spin(a0, a1, [(0, .012), (.015, .05), (.05, .13), (.11, .22), (.19, .30), (.28, .35), (.38, .365), (.62, .365), (.74, .33), (.85, .235), (.94, .115), (1, .015)], SKIN, 14)
    for q in range(4):
        w = pi / 4 + q * pi / 2
        plate(tk, [(2.45 + rr * cos(w), s, -.92 + rr * sin(w)) for rr, s in ((.10, 11.75), (.05, 12.32), (.34, 12.38), (.34, 12.10))], (-.012 * sin(w), 0, .012 * cos(w)), SKIN)
    P['TankR'], P['TankL'] = tk, tk.mirror('TankL')

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(-.085, 3.96, .70), (.085, 3.96, .70), (.075, 4.06, .93), (-.075, 4.06, .93)]
    g.add(hud, [(0, 1, 2, 3)], 0)
    g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    c.loft([tub(3.9, .27, .1, .56), tub(4.4, .33, -.03, .585), tub(5.2, .345, -.03, .61), tub(6.2, .35, 0, .625), tub(7.28, .35, .05, .69)], COCKPIT, closed=False)
    c.add(tub(7.28, .35, .05, .69), [(3, 2, 1, 0)], COCKPIT)
    c.add(tub(3.9, .27, .1, .56), [(0, 1, 2, 3)], COCKPIT)
    hood = lambda rows: c.loft([[(x, s, z) for x, z in ((-w, h - .10), (-w, h * .97), (-w * .55, h + .05), (w * .55, h + .05), (w, h * .97), (w, h - .10))] for s, w, h in rows], DARK, True, True)
    hood(((3.62, .16, .53), (3.85, .27, .63), (4.15, .29, .67)))          # front panel cover
    hood(((5.62, .25, .72), (5.75, .29, .76), (5.76, .29, .76)))
    c.box(-.36, .36, 5.58, 5.64, .10, .70, DARK)
    c.box(-.10, .10, 3.84, 4.10, .66, .715, DARK, .8, .05)
    for x in (-.092, .082):
        c.box(x, x + .010, 3.94, 4.08, .69, .94, DARK, 1, .06)
    for ds, dz in CREW:
        crew(c, ds, dz)
    # shelf behind the second seat, struts that lift the canopy
    c.box(-.34, .34, 7.22, 7.30, .05, .74, DARK)
    for e in (1, -1):
        c.tube((e * .30, 7.05, .66), (e * .20, 7.40, 1.0), .022, .016, METAL, 6)
        c.tube((e * .40, 5.62, .62), (e * .455, 6.10, .86), .014, .014, DARK, 5)
    P['Cockpit'] = c

    # ---- nozzles: 15 petals each ----
    z = Part('NozzleR', (EX, 16.5, EZ)); Q, k = 15, .93
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g, e in ((.0, 1, 0), (.045, 1, 0), (.06, 0, .2), (.35, -.14, .95), (.65, -.14, .95), (.94, 0, .2)):
                a = 2 * pi * (i + t) / Q; w = (q - gap * g) * k
                out.append((EX + w * cos(a), 16.5 + (s + saw * e - 13.0) * .92, EZ + w * sin(a)))
        return out
    z.loft([noz(12.97, .628), noz(13.09, .645), noz(13.105, .640), noz(13.11, .618), noz(13.14, .618, .010), noz(13.40, .620, .012), noz(13.415, .634, .012), noz(13.45, .632, .014), noz(13.46, .612, .016),
            noz(13.62, .602, .018), noz(13.84, .578, .018), noz(13.85, .586, .018), noz(13.88, .583, .018), noz(13.89, .572, .018), noz(14.08, .540, .018), noz(14.24, .505, .018, .03), noz(14.27, .497, .016, .045)], METAL)
    z.loft([noz(14.27, .497, .016, .045), noz(14.27, .483, .010, .045), noz(14.0, .520, .010), noz(13.75, .545, .010), noz(13.45, .53, .008), noz(13.25, .50)], HOT)
    z.loft([noz(13.25, .50), noz(13.22, .30), noz(13.05, .10)], HOT, False, True)
    at = lambda q, a, s: (EX + q * k * cos(a), 16.5 + (s - 13.0) * .92, EZ + q * k * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12
        z.tube(at(.12, a, 13.24), at(.47, a, 13.30), .012, .012, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.27, .40):
        z.loft([circ(13.40, q), circ(13.36, q - .025), circ(13.36, q + .025), circ(13.40, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- rockets and bombs ----
    for i, (x, s, zz, L, q, kind) in enumerate(((6.385, 9.05, tz, 2.95, .078, 'heat'), (-6.385, 9.05, tz, 2.95, .078, 'heat'), (4.35, 9.05, -.67, 3.4, .098, 'radar'), (-4.35, 9.05, -.67, 3.4, .098, 'radar')), 1):
        p = Part(f'Rocket{i}', (x, s + L / 2, zz)); missile(p, x, s, zz, L, q, kind); P[p.name] = p
    for i, x in enumerate((3.40, -3.40), 1):
        p = Part(f'Bomb{i}', (x, 10.7, -.72)); bomb(p, x, 9.6, -.72); P[p.name] = p

    # ---- landing gear ----
    ng = Part('GearNose', (0, 5.0, -.74)); w0 = G + .27
    for e in (1, -1):
        wheel(ng, (e * .17, 5.05, w0), .27, .15)
        ng.tube((e * .27, 5.05, w0), (e * .24, 5.05, w0), .03, .035, STEEL, 6)
        ng.tube((e * .17, 5.70, -.78), (e * .05, 5.08, -1.30), .024, .024, WHITE, 7)
        ng.spin((e * .12, 4.90, -1.32), (e * .12, 4.99, -1.32), [(0, .055), (1, .038)], LIGHT, 10)
        ng.tube((e * .045, 5.12, -.8), (e * .06, 5.10, -1.75), .010, .010, DARK, 3)
    ng.tube((0, 5.0, -.72), (0, 5.03, -1.45), .068, .062, WHITE, 11)
    ng.tube((0, 5.03, -1.42), (0, 5.05, w0 + .02), .044, .044, STEEL, 9)
    ng.tube((-.12, 5.05, w0), (.12, 5.05, w0), .042, .042, STEEL, 8)
    ng.tube((-.13, 4.96, -1.32), (.13, 4.96, -1.32), .013, .013, WHITE, 5)
    for q in (-.98, -1.38, -1.45):
        ng.spin((0, 5.02, q), (0, 5.02, q - .05), [(0, .080), (1, .080)], STEEL, 10)
    ng.tube((0, 4.98, -1.62), (0, 4.36, -1.78), .026, .022, WHITE, 7)       # bar for the catapult of the carrier
    ng.box(-.075, .075, 4.30, 4.38, -1.81, -1.75, STEEL)
    for a, c_ in (((0, 5.12, -1.42), (0, 5.27, -1.58)), ((0, 5.27, -1.58), (0, 5.11, -1.78))):
        ng.tube(a, c_, .024, .018, STEEL, 5)
    P['GearNose'] = ng
    mg = Part('GearMainR', (.95, 11.10, -1.10)); w1 = G + .37; X = 1.62
    wheel(mg, (X, 11.75, w1), .37, .25)
    mg.tube((.95, 11.05, -1.05), (1.18, 11.10, -1.55), .078, .070, WHITE, 11)      # leg, then the arm that trails back to the wheel
    mg.tube((1.18, 11.05, -1.53), (1.40, 11.75, w1), .066, .055, WHITE, 10)
    mg.tube((1.02, 11.85, -1.12), (1.36, 11.62, w1 + .10), .046, .046, WHITE, 9)
    mg.tube((1.02, 11.85, -1.12), (1.38, 11.60, w1 + .06), .032, .032, STEEL, 8)
    mg.tube((1.38, 11.75, w1), (X + .15, 11.75, w1), .05, .04, STEEL, 8)
    mg.tube((.60, 11.10, -1.13), (1.14, 11.10, -1.48), .034, .034, WHITE, 7)
    mg.tube((1.0, 10.45, -1.12), (1.17, 11.03, -1.48), .034, .030, WHITE, 7)
    mg.spin((X - .15, 11.75, w1), (X - .08, 11.75, w1), [(0, .18), (.5, .215), (1, .215)], DARK, 12)
    for q in range(8):
        a = pi * q / 4; c_ = (11.75 + .13 * cos(a), w1 + .13 * sin(a))
        mg.tube((X + .065, *c_), (X + .085, *c_), .014, .014, STEEL, 3)
    for t in (.1, .55, .92):
        u, v = (1.18, 11.05, -1.53), (1.40, 11.75, w1); p0 = [i + (j - i) * t for i, j in zip(u, v)]; p1 = [i + (j - i) * (t + .05) for i, j in zip(u, v)]
        mg.spin(p0, p1, [(0, .080), (1, .080)], STEEL, 9)
    mg.tube((.99, 11.1, -1.1), (1.24, 11.12, -1.56), .011, .011, DARK, 3); mg.tube((1.24, 11.12, -1.56), (1.44, 11.72, w1 + .07), .011, .011, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.20, 5.5, -.74))
    plate(dn, [(.21, 5.10, -.735), (.21, 6.10, -.735), (.30, 6.10, -1.10), (.30, 5.16, -1.10)], (.022, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (1.24, 11.3, -1.13))
    plate(dm, [(1.27, 10.45, -1.09), (1.27, 12.30, -1.09), (1.42, 12.24, -1.52), (1.42, 10.52, -1.52)], (.022, 0, .008), SKIN)
    di = Part('x'); plate(di, [(.28, 10.45, -1.16), (.28, 12.10, -1.16), (.20, 12.04, -1.50), (.20, 10.52, -1.50)], (-.022, 0, 0), SKIN); dm.join(di)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    w = Part('GearWells')
    def low_tube(s, x):
        q = raked(tube(s), blend(s)); lowest = 0.
        for i in range(NT):
            a, c_ = q[i], q[(i + 1) % NT]
            if min(a[0], c_[0]) <= x <= max(a[0], c_[0]) and a[0] != c_[0]: lowest = min(lowest, a[2] + (c_[2] - a[2]) * (x - a[0]) / (c_[0] - a[0]))
        return lowest
    def well(x0, x1, s0, s1, f, e=1, m=6):
        q = [[(e * (x0 + (x1 - x0) * i / 4), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 4) - .007) for i in range(5)] for j in range(m + 1)]
        w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.19, .19, 4.75, 6.1, lambda s, x: half(s, False, abs(x)))
    for e in (1, -1): well(.33, 1.18, 10.45, 12.2, low_tube, e)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); print(len(P), {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}, sum(sum(len(f) - 2 for f in p.f) for p in P.values()))
