"""Shape of the MiG-31 in metres, after the reference sheet of 26 Dec and, where the sheet is wrong, the real jet: x = right wing,
s = distance back from the nose tip (the air probe stands in front of it), z = up (0 = wing root). Places were measured on the drawing of
aerospaceweb.org (21.4 m from nose tip to nozzle, span 13.46 m). Tools come from the F-16, crew from the F/A-18; build.py makes the meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, pylon, wheel, plate, round_off = g18.Part, g18.table, g18.surface, g18.pylon, g18.wheel, g18.plate, g18.round_off
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
G = -3.10                             # the ground under the wheels
EX, EZ, ER, ES = .72, -.74, .715, 20.15      # middle and radius of an engine at the back, where the nozzle starts
sin, cos, pi = math.sin, math.cos, math.pi


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage: s, half width, top, middle, bottom ----
BODY = [
    (0.00, .014, -.606, -.62, -.634), (0.12, .072, -.545, -.62, -.692), (0.50, .200, -.415, -.61, -.805), (1.00, .325, -.290, -.60, -.910),
    (1.60, .435, -.165, -.58, -1.00), (2.40, .550, -.035, -.56, -1.10), (3.20, .625, .080, -.54, -1.18), (4.00, .655, .165, -.50, -1.23),
    (4.60, .665, .220, -.47, -1.26), (5.40, .670, .300, -.44, -1.29), (6.40, .670, .400, -.42, -1.32), (7.40, .665, .520, -.40, -1.36),
    (8.20, .655, .660, -.38, -1.39), (8.80, .635, .765, -.36, -1.43), (10.0, .560, .740, -.30, -1.53), (12.0, .500, .690, -.30, -1.63),
    (14.5, .460, .630, -.30, -1.60), (16.5, .400, .550, -.35, -1.40), (18.5, .310, .400, -.40, -1.15), (20.0, .190, .160, -.42, -.92), (20.95, .070, -.22, -.42, -.62)]
ANG = [math.radians(a) for a in range(0, 82, 9)]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s)
    h = (zt - ze) if up else (ze - zb)
    n = table([(0, 2.0), (8.5, 2.1), (10.5, 2.8), (18, 2.8), (21, 2.0)], s)[0] if up else table([(0, 2.0), (4, 2.1), (7, 2.5), (10, 3.2), (14, 3), (20, 2.2)], s)[0]
    a = h * max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + a if up else ze - a


def ring(s):
    b, _, ze, _ = table(BODY, s)
    xx = [b * sin(a) for a in ANG] + [b * sin(math.radians(86))]
    r = [(x, s, half(s, True, x)) for x in xx] + [(b, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- engine tube: a raked box at the intake, round at the nozzle ----
# s, top inner x,z, top outer x,z, bottom outer x,z, bottom inner x,z, corner radius, share of the circle, its radius
T0, ZT = 5.55, .10
TUBE = [
    (T0, .76, ZT, 1.64, ZT, 1.66, -1.30, .76, -1.30, .04, 0, .70),
    (8.00, .73, .12, 1.66, .12, 1.67, -1.42, .72, -1.42, .06, 0, .70),
    (10.0, .50, .13, 1.65, .13, 1.65, -1.56, .45, -1.56, .08, 0, .72),
    (12.0, .20, .13, 1.63, .13, 1.62, -1.64, .10, -1.64, .11, 0, .75),
    (14.5, .00, .13, 1.60, .13, 1.58, -1.65, .00, -1.65, .16, 0, .76),
    (16.5, .00, .12, 1.52, .12, 1.50, -1.60, .00, -1.60, .32, .35, .76),
    (18.3, .00, .08, 1.46, .08, 1.46, -1.52, .00, -1.52, .42, .85, .75),
    (19.5, .00, .04, 1.45, .04, 1.45, -1.49, .00, -1.49, .42, 1, .735),
    (ES, .00, .04, 1.45, .04, 1.45, -1.48, .00, -1.48, .42, 1, ER)]
NT = 48


def tube(s, k=1.0, inset=0.0, at=None):
    """ring of the tube at s; k, inset make it smaller (inner side); right engine, clockwise from the top inner corner"""
    r = table(TUBE, s)
    q = [(r[0], r[1]), (r[2], r[3]), (r[4], r[5]), (r[6], r[7])]
    c = (sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
    dense = []
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        dense += [(a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8) for t in range(8)]
    box = round_off(dense, r[8] * .8, NT)
    out = []
    for i, p in enumerate(box):
        a = math.radians(135) - 2 * pi * i / NT; w = r[9]
        x, z = p[0] * (1 - w) + (EX + r[10] * cos(a)) * w, p[1] * (1 - w) + (EZ + r[10] * sin(a)) * w
        d = math.hypot(x - c[0], z - c[1]); kk = k * (1 - inset / d)
        out.append((c[0] + (x - c[0]) * kk, s if at is None else at, c[1] + (z - c[1]) * kk))
    return out


RAKE = 2.5          # the upper lip stands this much in front of the lower one
def raked(ring, k=1.0): return [(x, s + RAKE * k * min(1, max(0, (ZT - z) / 1.40)), z) for x, s, z in ring]
def blend(s): return max(0, 1 - (s - T0) / 6.0)      # the slope of the lip fades out along the tube


# ---- beam beside the engine that carries fin and tail plane.  s, middle x, half width, middle z, half height ----
BOOM = [(14.8, 1.45, .05, -.40, .08), (16.0, 1.42, .15, -.42, .40), (17.5, 1.42, .175, -.44, .50), (19.2, 1.41, .165, -.45, .50), (20.2, 1.40, .11, -.46, .42), (20.60, 1.39, .035, -.47, .28)]


def boom(s, n=20):
    cx, w, cz, h = table(BOOM, s); out = []
    for i in range(n):
        a = pi / 2 - 2 * pi * i / n; c, d = cos(a), sin(a)
        out.append((cx + w * math.copysign(abs(c)**(2 / 2.8), c), s, cz + h * math.copysign(abs(d)**(2 / 2.8), d)))
    return out


# ---- wing: long root extension, then the swept front edge; hangs down 5 degrees ----
XR, XK = 1.66, 2.29                       # root, end of the extension
past = lambda d: (d + abs(d)) / 2       # 0 before the kink; also for whole arrays (paint.py)
LE = lambda x: 9.80 + 2.67 * (x - XR) - 1.857 * past(x - XK)
TE = lambda x: 16.53 + .156 * (x - XR)
HINGE = lambda x: 15.20 + .325 * (x - XR)
WZ = lambda x: -.085 * (x - XR)
F0, F1, F2, F3 = 1.76, 3.985, 4.01, 6.07      # flap, aileron
SPAN = 6.735
FENCE = 3.62


def wing(part, flap, ail):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(1.40), full(XR), full(F0 - .012)], [0] * 3, [1] * 3, put, .0215)
    for x0, x1, mid in ((F0 - .012, F1 + .012, (2.0, XK, 3.1)), (F1 + .012, F3 + .012, (4.7, 5.4))):
        a = [full(x) for x in (x0, *mid, x1)]
        surface(part, a, [0] * len(a), [cut(q) for q in a], put, .0215)
    tip = [full(F3 + .012), full(6.45), (6.62, LE(6.62) + .02, TE(6.62)), (6.70, LE(6.70) + .09, TE(6.70) - .01), (SPAN, LE(SPAN) + .22, TE(SPAN) - .06)]
    surface(part, tip, [0] * 5, [1] * 5, put, .0215)
    for p, xs in ((flap, (F0, 2.6, 3.3, F1)), (ail, (F2, 4.7, 5.4, F3))):
        a = [full(x) for x in xs]
        surface(p, a, [cut(q) + .006 for q in a], [1] * 4, put, .0215)


# ---- fins: lean out 8 degrees; the ones below 12 degrees ----
CANT = math.radians(8)
FX, FZ, FH = 1.41, .03, 2.62
up_fin = lambda h, s, t: (FX + h * sin(CANT) + t * cos(CANT), s, FZ + h * cos(CANT) - t * sin(CANT))
FLE = lambda h: 16.30 + 1.40 * h
FTE = lambda h: 20.50 + .09 * h - 1.10 * past(h - 2.05)
RUD0, RUD1, HK = .14, 1.28, .78
VX, VZ, VC = 1.42, -1.30, math.radians(12)
low_fin = lambda h, s, t: (VX + h * sin(VC) + t * cos(VC), s, VZ - h * cos(VC) + t * sin(VC))

# ---- tail plane ----
SX, SS, SZ = 1.62, 19.25, -.86
SL = lambda x: 17.47 + 1.19 * (x - SX)
ST = lambda x: 20.31 + .544 * (x - SX) - 1.72 * past(x - 3.75)
SH = lambda x: SZ - .05 * (x - SX)

CANOPY = [(4.29, .07, .235), (4.41, .19, .305), (4.64, .30, .425), (4.99, .40, .585), (5.43, .46, .765), (5.93, .495, .890), (6.43, .505, .945), (6.98, .50, .950),
          (7.53, .485, .935), (7.98, .465, .910), (8.33, .42, .878), (8.61, .34, .842), (8.81, .25, .805)]
CS = [4.29, 4.33, 4.41, 4.51] + [4.64 + .1268 * i for i in range(33)] + [8.81]
BOWS = (5.45, 6.95, 8.30)
CK = .83           # the cockpit is written down where it lies in the F-15: this much further to the front
DZ = -.36          # and this much higher
HATCH = [7.02, 7.14, 7.55, 7.60, 7.98, 8.14, 8.35, 8.61, 8.81]        # the rear canopy is metal with two windows on each side
WINDOWS = (1, 3)


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .13 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


def fins(p, x, s, z, sets, t=.008, m=WHITE):
    """four flat fins in a cross; sets = outlines (distance from the axis, place along the rocket)"""
    for q in range(4):
        w = pi / 4 + q * pi / 2; d = (cos(w), sin(w)); n = (-d[1] * t, d[0] * t)
        for a in sets:
            k = len(a); v = [(x + d[0] * r + n[0] * e, s + f, z + d[1] * r + n[1] * e) for e in (1, -1) for r, f in a]
            p.add(v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], m)


def hull(p, x, s, z, r, L, nose, n=11):
    p.spin((x, s, z), (x, s + nose, z), [(0, .02 * r), (.08, .20 * r), (.25, .49 * r), (.5, .77 * r), (.75, .94 * r), (1, r)], SEEKER, n)
    p.spin((x, s + nose, z), (x, s + L, z), [(0, r), (.98, r), (1, r * .85)], WHITE, n)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), r * .62, r * .56, DARK, 8)


def r33(p, x, s, z):
    """the big long range rocket under the belly: low long wings, rudders behind them"""
    hull(p, x, s, z, .19, 4.15, .95, 13)
    fins(p, x, s, z, [[(.18, 1.95), (.18, 3.30), (.33, 3.30), (.33, 2.55)], [(.18, 3.52), (.18, 4.02), (.47, 4.04), (.47, 3.80)]], .011)


def r77(p, x, s, z):
    """the middle rocket: long narrow strips in the middle, rudders of lattice at the tail"""
    r, L = .10, 3.60; hull(p, x, s, z, r, L, .58)
    fins(p, x, s, z, [[(.095, 1.25), (.095, 2.55), (.20, 2.50), (.20, 1.55)]])
    for q in range(4):
        w = pi / 4 + q * pi / 2; d = (cos(w), sin(w)); n = (-d[1], d[0])
        at = lambda a, b, c: (x + d[0] * a + n[0] * b, s + c, z + d[1] * a + n[1] * b)
        def bar(a0, b0, a1, b1, t=.006):      # one strip of the lattice
            u = (b1 - b0, a0 - a1); k = t / math.hypot(*u); u = (u[0] * k, u[1] * k)
            v = [at(a + e * u[0], b + e * u[1], c) for c in (3.30, 3.40) for a, b, e in ((a0, b0, 1), (a1, b1, 1), (a1, b1, -1), (a0, b0, -1))]
            p.add(v, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], STEEL)
        for b in (-.075, .075): bar(.12, b, .33, b)
        for a in (.12, .19, .26, .33): bar(a, -.075, a, .075)
        bar(.12, 0, .33, 0); bar(.09, 0, .12, 0, .015)


def r73(p, x, s, z):
    """the short agile rocket: small vanes, rudders behind them, wings at the tail"""
    r, L = .085, 2.92
    p.spin((x, s, z), (x, s + .20, z), [(0, .020), (.10, .044), (.35, .066), (.7, .080), (1, r)], SEEKER, 10)
    p.spin((x, s + .20, z), (x, s + L, z), [(0, r), (.97, r), (1, r * .86)], WHITE, 10)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), r * .62, r * .56, DARK, 8)
    fins(p, x, s, z, [[(.075, .30), (.075, .42), (.155, .41), (.155, .37)], [(.075, .50), (.075, .74), (.19, .74), (.19, .68)], [(.075, 2.28), (.075, 2.80), (.255, 2.80), (.255, 2.55)]])


CREW = ((.78, -.01), (2.40, .02))       # before CK
#        x, nose, z, length, radius, kind; fired in this order from both sides: outer ones first, the big ones last
ROCKETS = [(4.55, 13.00, -.775, 2.92, .085, 'r73'), (3.10, 11.85, -.780, 3.60, .10, 'r77'), (.60, 13.40, -1.755, 4.15, .19, 'r33'), (.60, 9.00, -1.690, 4.15, .19, 'r33')]
KIND = {'r73': r73, 'r77': r77, 'r33': r33}


def build():
    P = {}
    b = Part('Body')
    ss = [0, .05, .12, .25, .50, .75, 1.0, 1.3, 1.6, 2.0, 2.4, 2.8, 3.12, 3.2, 3.6, 4.0, 4.29, 4.51, 4.80, 5.05, 5.3, 5.7, 6.1, 6.6, 7.1, 7.6, 8.08, 8.38, 8.6, 8.8, 9.2, 9.8, 10.6, 11.5, 12.5, 13.5, 14.5, 15.5, 16.5, 17.5, 18.5, 19.3, 20.0, 20.5, 20.95]
    rings = [ring(s) for s in ss]; n = len(rings[0])
    b.loft(rings, SKIN, True, True, skip=lambda i, k: 5.05 <= ss[i] < 8.08 and (k < 5 or k >= n - 5))

    r = Part('r')
    # ---- intake and engine tube ----
    st = [T0, 5.9, 6.4, 7.0, 7.6, 8.3, 9.0, 10.0, 11.0, 12.0, 13.2, 14.5, 15.4, 16.2, 17.0, 17.7, 18.4, 19.0, 19.6, ES]
    lip = [raked(tube(T0, 1, i, at=T0 + a)) for i, a in ((.050, .045), (.036, -.015), (.022, -.038), (.010, -.038), (.002, -.015))]
    r.loft(lip + [raked(tube(s), blend(s)) for s in st], SKIN)
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    r.loft([raked(tube(T0, 1, .053, at=T0 + .042)), *(raked(tube(s, k, .06), blend(s)) for s, k in ((5.9, 1), (6.8, .985), (7.9, .96), (9.2, .90), (10.4, .78))), tube(11.6, .55)][::-1], INTAKE, True)
    circle = lambda s, q: [(EX + q * cos(math.radians(135) - 2 * pi * i / NT), s, EZ + q * sin(math.radians(135) - 2 * pi * i / NT)) for i in range(NT)]
    r.loft([circle(ES, ER), circle(ES + .03, ER - .02), circle(ES + .03, .56)], SKIN)
    # wall between the fuselage and the intake: it keeps the slow air out
    r.loft([[(.56, s, z0), (x1, s, z0), (x1, s, z1), (.56, s, z1)] for s, x1, z0, z1 in ((6.25, .70, -.10, .05), (6.9, .77, -.45, .09), (8.4, .78, -1.24, .11), (9.4, .66, -1.34, .11), (10.6, .52, -1.0, .10))], SKIN, True, True)
    # ---- tail boom ----
    r.loft([boom(s) for s in (14.8, 15.1, 15.6, 16.2, 17.0, 18.0, 19.0, 19.7, 20.2, 20.45, 20.60)], SKIN, True, True)
    # ---- wing with flap and aileron, pylons ----
    fl, al = Part('FlaperonR', (F0, HINGE(F0), WZ(F0))), Part('AileronR', (F2, HINGE(F2), WZ(F2)))
    wing(r, fl, al)
    zb = lambda x: WZ(x) - .06
    for (x, s0, z0, L, q, _), a, e in zip(ROCKETS[:2], (13.75, 12.75), (15.95, 15.45)):      # pylons with a rail
        zr = z0 + q + .012
        pylon(r, x, a, e, zr + .06, zb(x), .055)
        r.loft([[(x - w, s, zr), (x + w, s, zr), (x + w, s, zr + h), (x - w, s, zr + h)] for s, w, h in ((s0 + .55, .012, .03), (s0 + .75, .036, .085), (s0 + L - .45, .036, .085), (s0 + L - .3, .015, .04))], SKIN, True, True)
    # fence on the wing
    x = FENCE; fe = ((LE(x) - .10, .015, -.01), (LE(x) + .14, .13, -.02), (LE(x) + .7, .23, -.05), (15.0, .23, -.05), (15.62, .10, -.03))
    r.loft([[(x - w, s, WZ(x) + lo), (x + w, s, WZ(x) + lo), (x + w * .6, s, WZ(x) + h), (x - w * .6, s, WZ(x) + h)] for (s, h, lo), w in zip(fe, (.004, .012, .014, .014, .006))], SKIN, True, True)
    # ---- fin ----
    full = lambda h: (h, FLE(h), FTE(h))
    surface(r, [full(-.10), full(RUD0 - .012)], [0, 0], [1, 1], up_fin, .019)
    surface(r, [full(RUD0 - .012), full(.7), full(RUD1 + .012)], [0] * 3, [HK] * 3, up_fin, .019)
    surface(r, [full(h) for h in (RUD1 + .012, 1.7, 2.05, 2.3, 2.5)] + [(2.59, FLE(2.59) + .01, FTE(2.59)), (FH, FLE(FH) + .04, FTE(FH) - .02)], [0] * 7, [1] * 7, up_fin, .019)
    hinge = lambda h: FLE(h) + (FTE(h) - FLE(h)) * (HK + .004)
    rud = Part('RudderR', up_fin(RUD0, hinge(RUD0), 0))
    surface(rud, [full(RUD0), full(.7), full(RUD1)], [HK + .007] * 3, [1] * 3, up_fin, .019)
    for h, L in ((1.93, .30), (1.72, .26)): r.spin(up_fin(h, FTE(h) - L, 0), up_fin(h, FTE(h) + .10, 0), [(0, .010), (.2, .028), (.85, .028), (1, .012)], SKIN, 5)
    # fin below
    lf = lambda h, a, e: (h, a, e)
    surface(r, [lf(0, 15.95, 19.85), lf(.45, 16.63, 19.82), lf(.68, 16.98, 19.45), lf(.74, 17.12, 19.30)], [0] * 4, [1] * 4, low_fin, .013)
    # ---- small things ----
    # flaps that let air out on top of the intake, scoop behind them
    r.loft([[(.86, s, z0), (1.46, s, z0), (1.42, s, z1), (.90, s, z1)] for s, z0, z1 in ((7.30, .08, .125), (7.78, .08, .20), (7.84, .08, .125))], SKIN, True, True)
    r.spin((1.16, 7.95, .15), (1.16, 9.15, .13), [(0, .012), (.15, .045), (.7, .040), (1, .010)], SKIN, 5)
    r.spin((.555, 3.55, -.82), (.700, 3.40, -.86), [(0, .022), (.6, .014), (1, .006)], STEEL, 6)
    # shoes that throw the big rockets off
    for s0 in (9.95, 14.45):
        for d in (0, 1.05): r.box(.52, .68, s0 + d, s0 + d + .28, -1.66, -1.40, STEEL, 1, .04)
    for x in (4.4, 5.0, 5.6): al.tube((x, TE(x) - .01, WZ(x)), (x, TE(x) + .13, WZ(x) - .01), .006, .003, DARK, 3)
    b.join(r); b.join(r.mirror('l'))

    # ---- frame of the canopy ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, top = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, w + .05)
            k = 1 - .85 * min(1, max(0, (s - 7.6) / .7))      # the frame sinks into the spine behind the hatch
            q = [(e * (w + .058 * k), s, z2 - .034), (e * (w + .03 * k), s, z + .012 * k), (e * (w + .006 * k), s, z + .045 * k), (e * (w - .03), s, z + .045 * k)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    s0 = CANOPY[0][0]; zf = half(s0, True, .03)
    b.loft([[(.125, s0, zf - .02), (.10, s0, zf + .012), (.076, s0, zf + .045), (-.076, s0, zf + .045), (-.10, s0, zf + .012), (-.125, s0, zf - .02)],
            [(.06, s0 - .08, zf - .04), (.05, s0 - .08, zf - .03), (.04, s0 - .08, zf - .024), (-.04, s0 - .08, zf - .024), (-.05, s0 - .08, zf - .03), (-.06, s0 - .08, zf - .04)]], SKIN, closed=False)
    for s, w in ((BOWS[0], .090), (BOWS[1], .070), (BOWS[2], .075)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.025)], canopy_ring(s, .014), canopy_ring(s + w, .014), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.025)]], SKIN, closed=False)
    # ---- metal shell of the rear canopy; the windows are holes in it ----
    hole = lambda i, k: i in WINDOWS and (3 <= k < 10 or 18 <= k < 25)
    b.loft([canopy_ring(s, .013) for s in HATCH][::-1], SKIN, closed=False, skip=lambda i, k: hole(len(HATCH) - 2 - i, k))
    b.loft([canopy_ring(s, -.022) for s in HATCH], DARK, closed=False, skip=hole)
    b.loft([[(x * .8, s, z - .03) for x, _, z in canopy_ring(8.81, .013)[4:25]] for s in (8.80, 9.05)], SKIN, closed=False)
    # periscope of the second pilot, lying in its fairing
    b.loft([[(x, s, z) for x, z in ((-w, .92), (w, .92), (w * .7, .945 + h), (-w * .7, .945 + h))] for s, w, h in ((7.05, .05, .01), (7.16, .075, .045), (7.42, .075, .045), (7.60, .03, .005))], SKIN, True, True)
    # ---- air probe on the nose, heat finder below it ----
    b.spin((0, .10, -.62), (0, -1.12, -.62), [(0, .050), (.10, .036), (.45, .026), (.47, .020), (.97, .015), (1, .006)], STEEL, 6)
    for e in (1, -1): plate(b, [(e * .03, -.16, -.62), (e * .03, -.36, -.62), (e * .13, -.24, -.62), (e * .13, -.14, -.62)], (0, 0, .008), STEEL)
    b.loft([[(w * cos(a), s, half(s, False, 0) + .06 - h * sin(a)) for a in (pi * k / 10 for k in range(11))] for s, w, h in ((3.62, .11, .13), (3.70, .15, .20), (3.95, .165, .215), (4.45, .13, .16), (5.0, .02, .05))], SKIN, True, True)
    b.ball((0, 3.63, half(3.6, False, 0) - .025), (.085, .085, .085), DARK, 7, 4)
    # ---- fairing of the gun: right side, behind the wheel well ----
    b.loft([[(1.35 + w * cos(a) , s, -1.32 + h * sin(a)) for a in (-pi / 2 + pi * k / 10 for k in range(11))] for s, w, h in ((14.98, .30, .19), (15.06, .40, .25), (15.6, .45, .29), (16.4, .43, .28), (17.1, .30, .20), (17.6, .08, .06))], SKIN, True, True)
    b.tube((1.60, 14.90, -1.32), (1.60, 15.10, -1.32), .085, .085, STEEL, 7); b.tube((1.60, 14.89, -1.32), (1.60, 14.905, -1.32), .062, .062, DARK, 6)
    # ---- aerials, hook, tail ----
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    top = lambda s: half(s, True, 0) - .02
    low = lambda s: half(s, False, 0) + .02
    blade(0, 9.55, top(9.7), .26, .22); blade(0, 14.6, top(14.8), .15, .16); blade(0, 2.95, low(2.95), -.17, .17); blade(0, 5.55, low(5.55), -.17, .15); blade(0, 8.75, low(8.75), -.16, .15)
    P['Body'] = b
    P['FlaperonR'], P['FlaperonL'] = fl, fl.mirror('FlaperonL')
    P['AileronR'], P['AileronL'] = al, al.mirror('AileronL')
    P['RudderR'], P['RudderL'] = rud, rud.mirror('RudderL')

    # ---- tail planes ----
    sr = Part('StabR', (SX, SS, SZ)); put = lambda x, s, h: (x, s, SH(x) + h)
    surface(sr, [(x, SL(x), ST(x)) for x in (SX, 2.3, 3.0, 3.75, 4.1)] + [(4.30, SL(4.30) + .02, ST(4.30)), (4.37, SL(4.37) + .07, ST(4.37) - .02)], [0] * 7, [1] * 7, put, .018)
    sr.tube((1.50, SS, SZ), (SX + .02, SS, SZ), .13, .13, STEEL, 8)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in [q for q in CS if q < 7.0] + HATCH][::-1], 0, closed=False)
    hud = [(-.105, 4.32 + CK, .67 + DZ), (.105, 4.32 + CK, .67 + DZ), (.092, 4.43 + CK, .85 + DZ), (-.092, 4.43 + CK, .85 + DZ)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    T = ((3.98, .29, .08, .47), (4.4, .35, -.05, .51), (5.2, .40, -.05, .56), (6.2, .41, .0, .60), (7.60, .38, .05, .66))
    c.loft([tub(*q) for q in T], COCKPIT, closed=False)
    c.add(tub(*T[-1]), [(3, 2, 1, 0)], COCKPIT); c.add(tub(*T[0]), [(0, 1, 2, 3)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = []
        for s in (4.0, 4.3, 4.7, 5.2, 5.8, 6.4, 7.0, 7.60):
            wc = table(CANOPY, s + CK)[0]
            q.append([(e * line([(a[0], a[1]) for a in T], s), s, line([(a[0], a[3]) for a in T], s)), (e * (wc - .012), s, half(s + CK, True, wc) + .035 - DZ)])
        c.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    hood = lambda rows: c.loft([[(x, s, z) for x, z in ((-w, h - .10), (-w, h * .97), (-w * .55, h + .05), (w * .55, h + .05), (w, h * .97), (w, h - .10))] for s, w, h in rows], DARK, True, True)
    hood(((3.86, .17, .50), (4.02, .28, .59), (4.23, .31, .65)))
    hood(((5.62, .27, .72), (5.80, .32, .79), (5.85, .32, .79)))
    c.box(-.38, .38, 5.64, 5.74, .10, .74, DARK)
    c.box(-.12, .12, 4.20, 4.48, .60, .68, DARK, .8, .05)
    for x in (-.112, .100): c.box(x, x + .012, 4.33, 4.45, .67, .83, DARK, 1, .06)
    for ds, dz in CREW: g18.crew(c, ds, dz)
    c.box(-.30, .30, 7.46, 7.58, .05, .76, DARK)
    for e in (1, -1):
        c.tube((e * .28, 7.20, .66), (e * .17, 7.52, .92), .022, .016, METAL, 6)
        c.tube((e * .42, 5.74, .62), (e * .445, 6.20, .86), .014, .014, DARK, 5)
    for s, x, z in ((4.74, .24, .93), (4.74, -.24, .93), (4.74, 0, 1.02)): c.box(x - .06, x + .06, s, s + .02, z - .025, z + .025, METAL)      # mirrors
    c.v = [(x, s + CK, z + DZ) for x, s, z in c.v]
    P['Cockpit'] = c

    # ---- nozzles: 18 narrow petals each, almost no taper, as on the real jet ----
    z = Part('NozzleR', (EX, ES, EZ)); Q, k = 18, 1.10
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.07, 1, 0), (.085, 0, .2), (.35, -.10, .8), (.65, -.10, .8), (.985, 0, .2)):
                a = 2 * pi * (i + t) / Q; w = (q - gap * g_) * k
                out.append((EX + w * cos(a), ES + s + saw * e - 13.0, EZ + w * sin(a)))
        return out
    z.loft([noz(12.97, .632), noz(13.09, .650), noz(13.105, .646), noz(13.11, .624), noz(13.14, .624, .016), noz(13.36, .628, .022), noz(13.375, .646, .022), noz(13.42, .645, .026), noz(13.43, .622, .030),
            noz(13.60, .624, .030), noz(13.78, .620, .030), noz(13.79, .634, .030), noz(13.83, .632, .030), noz(13.84, .616, .030), noz(14.05, .604, .028), noz(14.22, .590, .026, .02), noz(14.25, .584, .024, .03)], METAL)
    z.loft([noz(14.25, .584, .024, .03), noz(14.25, .568, .010, .03), noz(14.0, .570, .010), noz(13.75, .553, .010), noz(13.45, .54, .008), noz(13.25, .51)], HOT)
    z.loft([noz(13.25, .51), noz(13.22, .30), noz(13.05, .10)], HOT, False, True)
    at = lambda q, a, s: (EX + q * k * cos(a), ES + s - 13.0, EZ + q * k * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.12, a, 13.24), at(.48, a, 13.30), .012, .012, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.27, .40): z.loft([circ(13.40, q), circ(13.36, q - .025), circ(13.36, q + .025), circ(13.40, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- 8 rockets ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); KIND[kind](p, x * e, s, zz); P[p.name] = p

    # ---- landing gear: two wheels side by side in front, two wheels one behind the other on the main legs, the rear one further out ----
    NS, w0 = 6.88, G + .33
    ng = Part('GearNose', (0, 6.66, -1.25))
    for e in (1, -1):
        wheel(ng, (e * .185, NS, w0), .33, .20)
        ng.tube((e * .23, 7.55, -1.32), (e * .06, 6.78, -1.85), .030, .030, WHITE, 7)
        ng.spin((e * .15, 6.56, -1.68), (e * .15, 6.65, -1.68), [(0, .068), (1, .044)], LIGHT, 11)
        ng.tube((e * .05, 6.77, -1.30), (e * .06, 6.80, -2.25), .010, .010, DARK, 3)
    ng.tube((0, 6.66, -1.22), (0, 6.75, -2.05), .092, .084, WHITE, 11); ng.tube((0, 6.745, -2.0), (0, NS - .01, w0 + .02), .062, .062, STEEL, 9)
    ng.tube((-.30, NS, w0), (.30, NS, w0), .036, .036, STEEL, 8); ng.tube((-.16, 6.67, -1.68), (.16, 6.67, -1.68), .016, .016, WHITE, 5)
    ng.ball((0, NS, w0), (.075, .085, .085), WHITE, 7, 4)
    for q in (-1.50, -1.82, -1.93): ng.spin((0, 6.69 + (-1.5 - q) * .108, q), (0, 6.695 + (-1.5 - q) * .108, q - .055), [(0, .105), (1, .105)], STEEL, 10)
    for a, c_ in (((0, 6.82, -1.98), (0, 7.05, -2.16)), ((0, 7.05, -2.16), (0, 6.93, -2.50))): ng.tube(a, c_, .030, .023, STEEL, 5)
    ng.loft([[(x, NS + r_ * cos(a), w0 + r_ * sin(a)) for x, r_ in ((-.30, .37), (.30, .37), (.30, .385), (-.30, .385))] for a in (math.radians(q) for q in (12, 32, 52, 72, 92))], WHITE, True, True)      # mudguard
    for e in (1, -1): ng.tube((e * .29, NS, w0), (e * .29, NS + .27, w0 + .27), .014, .014, STEEL, 4)
    P['GearNose'] = ng
    MS, wr = 13.99, .475; w1 = G + wr; XF, XB = 1.60, 1.94
    mg = Part('GearMainR', (1.34, 13.80, -1.50)); u, v, hub = (1.32, 13.78, -1.45), (1.62, 13.92, -2.22), (1.77, MS, w1 + .06)
    wheel(mg, (XF, MS - .50, w1), wr, .29); wheel(mg, (XB, MS + .50, w1), wr, .29)
    mg.tube(u, v, .125, .112, WHITE, 12); mg.tube((1.60, 13.91, -2.16), hub, .078, .078, STEEL, 10)
    mg.loft([[(1.77 - w, s, w1 - h), (1.77 + w, s, w1 - h), (1.77 + w, s, w1 + h), (1.77 - w, s, w1 + h)] for s, w, h in ((MS - .60, .018, .05), (MS - .5, .026, .085), (MS, .045, .12), (MS + .5, .026, .085), (MS + .60, .018, .05))], WHITE, True, True)
    mg.tube((XF - .13, MS - .5, w1), (1.80, MS - .5, w1), .055, .055, STEEL, 8); mg.tube((1.74, MS + .5, w1), (XB + .13, MS + .5, w1), .055, .055, STEEL, 8)
    mg.tube((1.28, 12.75, -1.55), (1.60, 13.84, -2.12), .056, .050, WHITE, 9); mg.tube((1.02, 13.85, -1.55), (1.56, 13.90, -2.08), .044, .044, WHITE, 8)
    mg.tube((1.30, 14.45, -1.55), (1.58, 13.98, -2.08), .036, .036, WHITE, 7)
    for q in (.30, .66, .93): p0 = [i_ + (j - i_) * q for i_, j in zip(u, v)]; p1 = [i_ + (j - i_) * (q + .06) for i_, j in zip(u, v)]; mg.spin(p0, p1, [(0, .138), (1, .138)], STEEL, 10)
    for a, c_ in (((1.62, 13.84, -2.16), (1.64, 13.60, -2.30)), ((1.64, 13.60, -2.30), (1.76, 13.84, w1 + .10))): mg.tube(a, c_, .036, .028, STEEL, 6)
    for x, s, e in ((XF, MS - .5, 1), (XB, MS + .5, -1)): mg.spin((x + e * .05, s, w1), (x + e * .13, s, w1), [(0, .24), (.5, .27), (1, .27)], DARK, 12)
    for x, s, e in ((XF, MS - .5, -1), (XB, MS + .5, 1)):
        for q in range(8): a = pi * q / 4; c_ = (s + .15 * cos(a), w1 + .15 * sin(a)); mg.tube((x + e * .075, *c_), (x + e * .100, *c_), .016, .016, STEEL, 3)
    mg.tube((1.24, 13.70, -1.5), (1.52, 13.78, -2.2), .012, .012, DARK, 3); mg.tube((1.52, 13.78, -2.2), (1.72, 13.9, w1 + .1), .012, .012, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.32, 7.3, -1.33))
    plate(dn, [(.33, 6.50, -1.32), (.33, 8.30, -1.36), (.45, 8.20, -1.78), (.45, 6.60, -1.76)], (.022, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    # the front door of the main leg is the air brake: it hangs down below the intake; the other door stands out at the side
    dm = Part('DoorMainR', (1.25, 11.3, -1.60))
    plate(dm, [(1.02, 10.75, -1.585), (1.50, 10.75, -1.575), (1.50, 11.42, -2.56), (1.02, 11.42, -2.57)], (0, .040, .026), SKIN)
    dm.tube((1.26, 11.45, -1.60), (1.26, 11.14, -2.05), .030, .026, STEEL, 7)
    dm.loft([[(1.60 + d, s, -1.28 - h) for d, h in ((0, 0), (.13, .02), (.27, .10), (.36, .24), (.375, .24), (.285, .085), (.14, -.002), (0, -.02))] for s in (12.75, 13.0, 14.3, 14.55)], SKIN, True, True)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # ---- dark wells ----
    w = Part('GearWells')
    def low_tube(s, x):
        q = raked(tube(s), blend(s)); lowest = 0.
        for a, c_ in zip(q, q[1:] + q[:1]):
            if min(a[0], c_[0]) <= x <= max(a[0], c_[0]) and a[0] != c_[0]: lowest = min(lowest, a[2] + (c_[2] - a[2]) * (x - a[0]) / (c_[0] - a[0]))
        return lowest
    def well(x0, x1, s0, s1, f, e=1, m=6):
        q = [[(e * (x0 + (x1 - x0) * i / 4), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 4) - .007) for i in range(5)] for j in range(m + 1)]
        w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.31, .31, 6.50, 8.30, lambda s, x: half(s, False, abs(x)))
    for e in (1, -1): well(1.00, 1.50, 11.60, 14.60, low_tube, e)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}
    print(len(P), t, sum(t.values()))
