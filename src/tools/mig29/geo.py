"""Shape of the MiG-29 in metres, after the reference sheet of 25 Dec and, where the sheet is wrong, the real jet: x = right wing,
s = distance back from the tip of the radome, z = up (0 = axis of the nose; the wing root lies at -.10). Measured on the drawing of
aerospaceweb.org (across 39.0, along 36.2 px in a metre of the doubled picture). Tools come from the F-16, the pilot from the F/A-18."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, pylon, wheel, plate, round_off = g18.Part, g18.table, g18.surface, g18.pylon, g18.wheel, g18.plate, g18.round_off
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
G = -2.08                             # the ground under the wheels: 4.73 m below the tips of the fins
EX, EZ, ER, ES = .84, -.34, .53, 13.65       # middle and radius of an engine at the back, where the petals start
sin, cos, pi = math.sin, math.cos, math.pi


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage and the wide body around it: s, half width, top, middle, bottom, half width with the root extension, its half thickness ----
BODY = [
    (0.00, .012, .012, 0, -.012, .012, 0), (0.10, .055, .075, .008, -.040, .055, 0), (0.30, .125, .165, .035, -.075, .125, 0), (0.60, .205, .290, .075, -.120, .205, 0),
    (1.00, .290, .440, .125, -.180, .290, 0), (1.40, .355, .575, .160, -.235, .355, 0), (1.75, .400, .685, .170, -.270, .400, 0), (2.20, .440, .800, .140, -.300, .440, 0),
    (2.60, .462, .885, .085, -.315, .464, .006), (2.85, .475, .930, .045, -.320, .490, .016), (3.20, .500, .985, .000, -.327, .605, .034), (3.45, .518, 1.025, -.030, -.330, .700, .042),
    (4.30, .560, 1.105, -.070, -.330, .980, .056), (5.10, .585, 1.140, -.080, -.330, 1.225, .070), (5.40, .590, 1.180, -.083, -.330, 1.305, .075), (5.70, .590, 1.290, -.087, -.330, 1.380, .080),
    (6.00, .585, 1.365, -.090, -.330, 1.450, .088), (6.75, .540, 1.245, -.097, -.330, 1.590, .102), (7.40, .500, 1.130, -.10, -.335, 1.62, .115), (8.20, .450, .980, -.10, -.340, 1.62, .128),
    (9.30, .395, .790, -.10, -.340, 1.62, .135), (10.0, .365, .660, -.10, -.340, 1.62, .132), (11.1, .335, .455, -.10, -.340, 1.62, .118), (12.2, .305, .345, -.10, -.335, 1.59, .100),
    (13.0, .290, .290, -.10, -.320, 1.55, .085), (13.62, .280, .250, -.10, -.300, 1.50, .070)]
ANG = [math.radians(a) for a in range(0, 82, 9)]
OUTER = (.10, .22, .36, .50, .64, .77, .87, .94, .98)


def half(s, up, x):
    b, zt, ze, zb, xs, th = table(BODY, s)
    x = abs(x)
    h = (zt - ze) if up else (ze - zb)
    n = table([(0, 2.0), (2.5, 2.05), (3.6, 2.35), (5.3, 2.4), (6.2, 2.05), (9, 1.8), (13.6, 1.9)], s)[0] if up else table([(0, 2.0), (3, 2.2), (6, 2.6), (13.6, 2.6)], s)[0]
    a = h * max(0, 1 - min(1, x / b)**n)**(1 / n)
    m = table([(0, 2.0), (5, 1.9), (7.4, 2.4), (9, 3.0), (13.6, 3.0)], s)[0]
    c = th * max(0, 1 - min(1, x / xs)**m)**(1 / m)
    k = table([(0, 3), (3, 2.6), (5, 1.9), (9, 1.8), (13.6, 2.0)], s)[0] if up else 3      # smaller = a softer foot of the fuselage
    r = (a**k + c**k)**(1 / k)
    return ze + r if up else ze - r


def ring(s):
    b, zt, ze, zb, xs, th = table(BODY, s); xs = max(xs, b * 1.0005)
    xx = [b * sin(a) for a in ANG]
    xx += [xx[-1] + (xs - xx[-1]) * t for t in OUTER]
    r = [(x, s, half(s, True, x)) for x in xx] + [(xs, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- engine tube: a raked box at the intake that leans outwards, round at the back ----
# s, top inner x,z, top outer x,z, bottom outer x,z, bottom inner x,z, corner radius, share of the circle, its radius
TUBE = [
    (5.55, .40, -.235, 1.22, -.235, 1.33, -1.00, .55, -1.00, .055, 0, .52),
    (6.60, .38, -.17, 1.26, -.17, 1.35, -1.07, .50, -1.07, .09, 0, .52),
    (8.00, .36, -.07, 1.30, -.07, 1.35, -1.035, .43, -1.035, .20, .10, .53),
    (9.20, .33, -.02, 1.33, -.02, 1.35, -.98, .37, -.98, .28, .38, .53),
    (10.4, .31, .07, 1.36, .07, 1.36, -.92, .33, -.92, .34, .72, .53),
    (12.0, .31, .18, 1.37, .18, 1.37, -.87, .31, -.87, .36, 1, .53),
    (13.0, .31, .18, 1.37, .18, 1.37, -.87, .31, -.87, .36, 1, .53),
    (ES, .31, .18, 1.37, .18, 1.37, -.87, .31, -.87, .36, 1, .515)]
NT = 44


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


RAKE = 1.05          # the upper lip stands this much in front of the lower one
def raked(ring, k=1.0): return [(x, s + RAKE * k * min(1, max(0, (-.235 - z) / .765)), z) for x, s, z in ring]
def blend(s): return max(0, 1 - (s - 5.55) / 3.2)      # the slope of the lip fades out along the tube


# ---- wing ----
LE = lambda x: 7.42 + .90 * (x - 1.6)
TE = lambda x: 11.79 + .193 * (x - 1.6)
HINGE = lambda x: 10.85 + .302 * (x - 1.34)
WZ = lambda x: -.10 - .052 * (x - 1.6)
F0, F1, F2, F3, SPAN = 1.66, 3.50, 3.54, 4.87, 5.64       # flap, aileron, tip: true span 11.3 m


def wing(part, flap, ail):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x: (x, LE(x), TE(x)); T = .024
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(1.25), full(F0 - .012)], [0, 0], [1, 1], put, T)
    a = [full(x) for x in (F0 - .012, 2.3, 2.9, 3.5, 4.2, 4.6, F3 + .012)]
    surface(part, a, [0] * len(a), [cut(q) for q in a], put, T)
    tip = [full(F3 + .012)] + [(x, s, TE(x)) for x, s in ((5.10, 10.60), (5.32, 10.85), (5.48, 11.07), (5.58, 11.26), (SPAN - .015, 11.42), (SPAN, 11.55))]
    surface(part, tip, [0] * len(tip), [1] * len(tip), put, T)
    for p, x0, x1 in ((flap, F0, F1), (ail, F2, F3)):
        a = [full(x0), full((x0 + x1) / 2), full(x1)]
        surface(p, a, [cut(q) + .007 for q in a], [1] * 3, put, T)


# ---- fins ----
CANT = math.radians(7)
FX, FZ, FH = 1.44, -.05, 2.73
up_fin = lambda h, s, t: (FX + h * sin(CANT) + t * cos(CANT), s, FZ + h * cos(CANT) - t * sin(CANT))
FLE = lambda h: 11.22 + .97 * h
FTE = lambda h: 14.36 + .055 * h
RH = lambda h: 13.72 + .19 * h          # hinge of the rudder
RUD0, RUD1, TIP = .44, 1.68, 2.30       # above TIP: the dark cap of an aerial
TOPS = lambda h: min(FTE(h), 13.86 + (FH - h) / .36 * .66)      # the slanted top edge

CANOPY = [(3.17, .05, .985), (3.25, .145, 1.020), (3.40, .225, 1.090), (3.60, .295, 1.190), (3.85, .355, 1.312), (4.10, .395, 1.420), (4.35, .415, 1.480), (4.60, .425, 1.520), (5.00, .425, 1.550),
          (5.40, .395, 1.510), (5.65, .335, 1.450), (5.90, .235, 1.392), (6.00, .16, 1.372)]
C1 = 5.46                               # here the glass ends, behind it is sheet metal
CS = [3.17, 3.205, 3.25, 3.32, 3.40] + [3.50 + .098 * i for i in range(21)]
BOWS = (4.06, C1 - .075)
CUT0, CUT1 = 3.45, 5.40                 # opening of the cockpit


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .10 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


def fins(p, x, s, z, sets, t=.008, m=WHITE):
    """four flat fins in a cross; sets = outlines (distance from the axis, place along the rocket)"""
    for q in range(4):
        w = pi / 4 + q * pi / 2; d = (cos(w), sin(w)); n = (-d[1] * t, d[0] * t)
        for a in sets:
            k = len(a); v = [(x + d[0] * r + n[0] * e, s + f, z + d[1] * r + n[1] * e) for e in (1, -1) for r, f in a]
            p.add(v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], m)


def r27(p, x, s, z):
    """the long rocket of the MiG-29: rudders in the middle that grow wider outwards"""
    r, L = .115, 4.08
    p.spin((x, s, z), (x, s + .62, z), [(0, .004), (.08, .022), (.25, .055), (.5, .088), (.75, .107), (1, r)], SEEKER, 11)
    p.spin((x, s + .62, z), (x, s + L, z), [(0, r), (.98, r), (1, r * .85)], WHITE, 11)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), r * .62, r * .56, DARK, 8)
    fins(p, x, s, z, [[(.10, .80), (.10, 1.02), (.19, 1.00), (.19, .92)], [(.105, 1.62), (.105, 1.80), (.42, 2.12), (.485, 2.02), (.485, 1.68), (.40, 1.60)], [(.105, 3.40), (.105, 3.98), (.385, 3.98), (.385, 3.78)]])


def r73(p, x, s, z):
    """the short agile rocket: small vanes, rudders behind them, wings at the tail"""
    r, L = .085, 2.92
    p.spin((x, s, z), (x, s + .20, z), [(0, .020), (.10, .044), (.35, .066), (.7, .080), (1, r)], SEEKER, 10)
    p.spin((x, s + .20, z), (x, s + L, z), [(0, r), (.97, r), (1, r * .86)], WHITE, 10)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), r * .62, r * .56, DARK, 8)
    fins(p, x, s, z, [[(.075, .30), (.075, .42), (.155, .41), (.155, .37)], [(.075, .50), (.075, .74), (.19, .74), (.19, .68)], [(.075, 2.28), (.075, 2.80), (.255, 2.80), (.255, 2.55)]])
    for q in range(4):          # pieces at the ends of the wings
        w = pi / 4 + q * pi / 2; a = (x + .215 * cos(w), z + .215 * sin(w)); p.tube((a[0], s + 2.70, a[1]), (a[0], s + 2.86, a[1]), .016, .016, STEEL, 3)


CREW = (.40, .285)
#        x, nose, z, length, radius, kind; fired in this order from both sides: outer ones first
ROCKETS = [(4.12, 8.95, -.665, 2.92, .085, 'heat'), (3.24, 8.15, -.620, 2.92, .085, 'heat'), (2.36, 6.95, -.600, 4.08, .115, 'radar')]


def build():
    P = {}
    b = Part('Body')
    ss = [0, .03, .06, .10, .18, .30, .45, .60, .80, 1.0, 1.2, 1.4, 1.58, 1.75, 1.97, 2.2, 2.4, 2.6, 2.72, 2.85, 3.0, 3.2, CUT0, 3.7, 4.0, 4.3, 4.6, 4.9, 5.1, CUT1, 5.55, 5.7, 5.85, 6.0, 6.2, 6.45, 6.75, 7.1, 7.4, 7.8, 8.2, 8.75, 9.3, 10.0, 10.55, 11.1, 11.65, 12.2, 12.6, 13.0, 13.35, 13.62]
    rings = [ring(s) for s in ss]; n = len(rings[0])
    b.loft(rings, SKIN, True, True, skip=lambda i, k: CUT0 <= ss[i] < CUT1 and min(k, n - 1 - k) < (3 if ss[i] < 3.6 else 4 if ss[i] < 3.9 else 5))
    # tail between the engines: flat with the two halves of the air brake, box of the parachute at its end
    rr = []
    for s, w, zt, zb in ((13.45, .270, .235, -.29), (13.75, .275, .235, -.28), (14.05, .270, .205, -.25), (14.25, .255, .175, -.22), (14.36, .225, .140, -.19)):
        rr.append([(w * abs(cos(a))**.6 * (1 if cos(a) > 0 else -1), s, (zt + zb) / 2 + (zt - zb) / 2 * abs(sin(a))**.75 * (1 if sin(a) > 0 else -1)) for a in (2 * pi * k / 28 for k in range(28))])
    b.loft(rr, SKIN, True, True)
    b.spin((0, 14.30, -.02), (0, 14.62, -.03), [(0, .130), (.55, .128), (.85, .110), (.97, .07), (1, .02)], SKIN, 11)
    for e in (1, -1): b.spin((e * .185, 14.30, .04), (e * .185, 14.43, .04), [(0, .035), (.7, .032), (1, .015)], DARK, 6)

    r = Part('r')
    st = [5.55, 5.75, 6.0, 6.3, 6.6, 7.0, 7.5, 8.0, 8.6, 9.2, 9.8, 10.4, 11.0, 11.5, 12.2, 12.9, 13.06, 13.35, ES - .06, ES]
    lip = [raked(tube(5.55, 1, i, at=a)) for i, a in ((.044, 5.590), (.032, 5.538), (.019, 5.518), (.008, 5.518), (.001, 5.538))]
    r.loft(lip + [raked(tube(s), blend(s)) for s in st], SKIN)
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    r.loft([raked(tube(5.55, 1, .047, at=5.587)), *(raked(tube(s, k, .054), blend(s)) for s, k in ((5.8, 1), (6.4, .985), (7.2, .95), (8.0, .90), (8.8, .80))), tube(9.6, .55)][::-1], INTAKE, True)
    circle = lambda s, q: [(EX + q * cos(math.radians(135) - 2 * pi * i / NT), s, EZ + q * sin(math.radians(135) - 2 * pi * i / NT)) for i in range(NT)]
    r.loft([circle(ES, .515), circle(ES + .02, .50), circle(ES + .02, .40)], SKIN)
    # wedge between the intake and the body: the slow air goes out sideways
    r.loft([[(x0, s, z0), (x1, s, z0), (x1, s, -.09), (x0, s, -.09)] for s, x0, x1, z0 in ((5.80, .80, .82, -.26), (6.15, .62, 1.02, -.26), (6.7, .45, 1.18, -.26), (7.6, .42, 1.22, -.20))], SKIN, True, True)
    r.loft([[(.40, s, z0), (x1, s, z0), (x1, s, -.12), (.40, s, -.12)] for s, x1, z0 in ((5.95, .44, -.30), (6.5, .52, -.32), (8.0, .50, -.32), (9.5, .44, -.30))], SKIN, True, True)
    # beam beside the engine: it carries the tail plane and the fin
    rr = []
    for s, x0, x1, zt, zb in ((11.0, 1.42, 1.55, -.06, -.14), (11.5, 1.32, 1.60, .00, -.22), (12.3, 1.28, 1.615, .025, -.27), (13.4, 1.28, 1.615, .02, -.27), (14.1, 1.30, 1.61, -.01, -.24), (14.5, 1.34, 1.60, -.05, -.20), (14.70, 1.42, 1.57, -.09, -.16)):
        c, w, m, h = (x0 + x1) / 2, (x1 - x0) / 2, (zt + zb) / 2, (zt - zb) / 2
        rr.append([(c + w * abs(cos(a))**.45 * (1 if cos(a) > 0 else -1), s, m + h * abs(sin(a))**.45 * (1 if sin(a) > 0 else -1)) for a in (2 * pi * (k + .5) / 20 for k in range(20))])
    r.loft(rr, SKIN, True, True)
    # low fence in front of the fin (flares are thrown out of it) and the ramp up to the fin
    fence = lambda h, s, w: [up_fin(hh, s, t) for hh, t in ((-.06, w), (h * .55, w * .92), (h * .88, w * .62), (h, w * .22), (h, -w * .22), (h * .88, -w * .62), (h * .55, -w * .92), (-.06, -w))]
    r.loft([fence(h, s, w) for s, h, w in ((8.35, .10, .012), (8.50, .165, .030), (8.80, .205, .048), (9.6, .225, .055), (10.4, .240, .055), (10.68, .262, .055), (11.1, .405, .052), (11.6, .575, .050), (12.0, .715, .048), (12.4, .80, .040), (12.9, .80, .02))], SKIN, True, True)
    # fin
    full = lambda h: (h, FLE(h), FTE(h)); FT = .021
    surface(r, [full(-.12), full(RUD0 - .012)], [0, 0], [1, 1], up_fin, FT)
    hk = lambda q: (RH(q[0]) - q[1]) / (q[2] - q[1])
    a = [full(RUD0 - .012), full(.85), full(1.25), full(RUD1 + .012)]; surface(r, a, [0] * 4, [hk(q) for q in a], up_fin, FT)
    a = [full(RUD1 + .012), full(2.0), full(TIP), full(2.37)] + [(h, FLE(h), TOPS(h)) for h in (2.45, 2.55, 2.64)] + [(2.70, FLE(2.70) + .02, TOPS(2.70)), (2.725, FLE(2.70) + .06, TOPS(2.72))]
    surface(r, a, [0] * len(a), [1] * len(a), up_fin, FT)
    rud = Part('RudderR', up_fin(RUD0, RH(RUD0), 0))
    a = [full(RUD0), full(1.06), full(RUD1)]; surface(rud, a, [hk(q) + .008 for q in a], [1] * 3, up_fin, FT)
    for h, L in ((2.33, .20), (1.86, .16), (1.98, .10)): r.tube(up_fin(h, FTE(h) - .06, 0), up_fin(h, FTE(h) + L, 0), .013, .005, DARK, 4)
    r.spin(up_fin(1.62, 13.86, .052), up_fin(1.62, 14.10, .052), [(0, .004), (.3, .022), (.7, .022), (1, .006)], SKIN, 5)
    # cooling scoops on the back of the engine and on its side
    zq = half(10.3, True, .84)
    for s, x in ((11.6, .84),): r.loft([[(x - .11, s + d, .10), (x + .11, s + d, .10), (x + .09, s + d, z1), (x - .09, s + d, z1)] for d, z1 in ((0, .275), (.34, .235), (.46, .15))], SKIN, True, True)
    r.loft([[(1.30, s, z0), (1.34 + w, s, z0 + .03), (1.34 + w, s, z0 + .15), (1.30, s, z0 + .18)] for s, w, z0 in ((10.55, .10, -.72), (10.85, .08, -.72), (11.0, .0, -.70))], SKIN, True, True)
    b.join(r); b.join(r.mirror('l'))

    # canopy: frame, bow of the windscreen, sheet metal behind the glass
    for e in (1, -1):
        rows = []
        for s in CS:
            w, top = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, w + .045)
            q = [(e * (w + .050), s, z2 - .030), (e * (w + .026), s, z + .010), (e * (w + .006), s, z + .042), (e * (w - .028), s, z + .042)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    zf = half(3.17, True, .03)
    b.loft([[(.100, 3.17, zf - .02), (.078, 3.17, zf + .010), (.056, 3.17, zf + .042), (-.056, 3.17, zf + .042), (-.078, 3.17, zf + .010), (-.100, 3.17, zf - .02)],
            [(.05, 3.10, zf - .05), (.04, 3.10, zf - .04), (.03, 3.10, zf - .034), (-.03, 3.10, zf - .034), (-.04, 3.10, zf - .04), (-.05, 3.10, zf - .05)]], SKIN, closed=False)
    b.box(-.066, .066, 3.160, 3.215, zf - .04, zf + .044, SKIN)          # closes the tip of the frame
    for s, w in ((BOWS[0], .080), (BOWS[1], .075)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.022)], canopy_ring(s, .012), canopy_ring(s + w, .012), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.022)]], SKIN, closed=False)
    b.loft([canopy_ring(s, .004) for s in (C1 - .01, 5.56, 5.65, 5.74, 5.82, 5.90, 5.96, 6.0)], SKIN, False, True, closed=False)
    # nose: long probe with vanes, the ball of the heat finder in front of the windscreen, gun in the left root
    b.spin((0, .03, 0), (0, -.87, 0), [(0, .030), (.12, .024), (.45, .020), (.50, .014), (.97, .010), (1, .004)], STEEL, 7)
    for a in range(4):
        d = (cos(pi / 4 + a * pi / 2), sin(pi / 4 + a * pi / 2)); n_ = (-d[1] * .003, d[0] * .003)
        plate(b, [(d[0] * .012 + n_[0], -.60, d[1] * .012 + n_[1]), (d[0] * .012 + n_[0], -.50, d[1] * .012 + n_[1]), (d[0] * .062 + n_[0], -.50, d[1] * .062 + n_[1]), (d[0] * .062 + n_[0], -.545, d[1] * .062 + n_[1])], (-2 * n_[0], 0, -2 * n_[1]), STEEL)
    zi = half(2.92, True, .13)
    b.spin((.13, 2.92, zi - .05), (.13, 2.95, zi + .055), [(0, .135), (.6, .118), (1, .100)], SKIN, 10)
    b.ball((.13, 2.94, zi + .075), (.092, .092, .092), DARK, 10, 5)
    gx, gz = -.57, .245
    b.loft([[(gx + .10 - w * cos(a), s, gz + w * 1.05 * sin(a)) for a in (2 * pi * k / 12 for k in range(12))][::-1] for s, w in ((3.70, .03), (3.80, .075), (4.60, .095), (5.6, .08), (6.3, .02))], SKIN, True, True)
    b.spin((gx + .07, 3.66, gz), (gx + .07, 3.80, gz), [(0, .030), (1, .030)], DARK, 7)
    for e in (1, -1):      # small probes
        b.tube((e * .40, 2.32, .33), (e * .53, 2.27, .35), .012, .010, STEEL, 4); b.tube((e * .53, 2.30, .35), (e * .53, 2.10, .35), .011, .005, STEEL, 4)
        b.tube((e * .43, 2.50, .02), (e * .52, 2.50, .0), .016, .010, STEEL, 4)
    # aerials
    blade = lambda x, s, z, h, L, back: plate(b, [(x - .010, s, z), (x - .010, s + L, z), (x - .010, s + L * .75 + back, z + h), (x - .010, s + L * .3 + back, z + h)], (.020, 0, 0), SKIN)
    top = lambda s: half(s, True, 0) - .02
    low = lambda s: half(s, False, 0) + .02
    blade(0, 6.40, top(6.55), .40, .16, .24); blade(0, 9.0, top(9.0), .08, .14, .06)
    for s in (2.05, 2.28): blade(0, s, low(s), -.12, .14, .05)
    for s, x in ((11.2, 0), (12.7, 0)): blade(x, s, low(s), -.10, .16, .04)
    P['Body'] = b

    # ---- wings ----
    w_ = Part('Wings'); fl, al = Part('FlaperonR', (F0, HINGE(F0), WZ(F0))), Part('AileronR', (F2, HINGE(F2), WZ(F2)))
    wing(w_, fl, al)
    for x, s, z, L, rad, kind in ROCKETS:
        w0 = WZ(x)
        if kind == 'heat':
            pylon(w_, x, s + .65, s + 2.55, z + .15, w0 - .02, .052); w_.box(x - .042, x + .042, s + .55, s + 2.65, z + rad - .012, z + .165, SKIN, .85, .10)
        else:
            pylon(w_, x, s + 1.15, s + 3.45, z + .20, w0 - .02, .070); w_.box(x - .062, x + .062, s + 1.10, s + 3.30, z + rad - .012, z + .215, SKIN, .85, .14)
    for x in (2.6, 4.2, 5.2): w_.tube((x, TE(x) - .01, WZ(x)), (x, TE(x) + .13, WZ(x) - .01), .006, .003, DARK, 3)
    w_.loft([[(SPAN - .03 + h, s, WZ(SPAN) - .022), (SPAN + .012 + h, s, WZ(SPAN) - .015), (SPAN + .012 + h, s, WZ(SPAN) + .015), (SPAN - .03 + h, s, WZ(SPAN) + .022)] for s, h in ((11.62, 0), (11.68, .030), (11.88, .034), (12.0, 0))], SKIN, True, True)     # lamp
    w_.join(w_.mirror('l')); P['Wings'] = w_
    P['FlaperonR'], P['FlaperonL'] = fl, fl.mirror('FlaperonL')
    P['AileronR'], P['AileronL'] = al, al.mirror('AileronL')
    P['RudderR'], P['RudderL'] = rud, rud.mirror('RudderL')
    # ---- tail planes ----
    TZ = -.125; sr = Part('StabR', (1.62, 13.95, TZ)); d = math.radians(3.5)
    put = lambda x, s, h: (1.62 + (x - 1.62) * cos(d) + h * sin(d), s, TZ - (x - 1.62) * sin(d) + h * cos(d))
    sl, sb = STAB
    a = [(x, sl(x), sb(x)) for x in (1.63, 2.1, 2.6, 3.1, 3.5)] + [(x, s, sb(x)) for x, s in ((3.66, 15.17), (3.78, 15.38), (3.86, 15.62), (3.885, 15.80))]
    surface(sr, a, [0] * len(a), [1] * len(a), put, .022)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(-.080, 3.70, 1.035), (.080, 3.70, 1.035), (.068, 3.78, 1.165), (-.068, 3.78, 1.165)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    TW, T0, T1 = [(3.46, .22), (3.8, .30), (4.6, .37), (5.40, .37)], [(3.46, .50), (3.8, .34), (4.6, .27), (5.40, .30)], [(3.46, .83), (3.8, .84), (4.6, .85), (5.40, .87)]
    tub = lambda s: [(line(TW, s), s, line(T1, s)), (line(TW, s) * .9, s, line(T0, s)), (-line(TW, s) * .9, s, line(T0, s)), (-line(TW, s), s, line(T1, s))]
    c.loft([tub(s) for s in (3.46, 3.8, 4.2, 4.6, 5.0, 5.40)], COCKPIT, closed=False)
    c.add(tub(5.40), [(3, 2, 1, 0)], COCKPIT); c.add(tub(3.46), [(0, 1, 2, 3)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = [[(e * line(TW, s), s, line(T1, s)), (e * (table(CANOPY, s)[0] - .010), s, half(s, True, table(CANOPY, s)[0]) + .035)] for s in (3.46, 3.6, 3.8, 4.0, 4.3, 4.6, 4.9, 5.2, 5.40)]
        c.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    c.loft([[(x, s, z) for x, z in ((-w, h - .12), (-w, h * .985), (-w * .55, h + .035), (w * .55, h + .035), (w, h * .985), (w, h - .12))] for s, w, h in ((3.34, .13, .955), (3.52, .23, 1.0), (3.84, .275, 1.02))], DARK, True, True)
    c.box(-.095, .095, 3.55, 3.78, 1.015, 1.058, DARK, .8, .05)
    for x in (-.087, .077): c.box(x, x + .010, 3.68, 3.79, 1.04, 1.175, DARK, 1, .05)
    g18.crew(c, *CREW)
    c.box(-.36, .36, 5.33, 5.43, .32, 1.02, DARK); c.box(-.20, .20, 5.28, 5.42, 1.0, 1.16, DARK, .8, .04)
    for e in (1, -1): c.tube((e * .27, 5.12, .92), (e * .22, 5.40, 1.26), .018, .014, METAL, 6)
    for s, x, z in ((4.20, .22, 1.285), (4.20, -.22, 1.285), (4.20, 0, 1.385)): c.box(x - .055, x + .055, s, s + .02, z - .022, z + .022, METAL)      # mirrors
    P['Cockpit'] = c

    # ---- nozzles: 16 petals ----
    z = Part('NozzleR', (EX, ES, EZ)); Q = 16
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.06, 1, 0), (.08, 0, .2), (.36, -.12, .9), (.64, -.12, .9), (.92, 0, .2)):
                a = 2 * pi * (i + t) / Q; w = q - gap * g_
                out.append((EX + w * cos(a), ES + s + saw * e, EZ + w * sin(a)))
        return out
    z.loft([noz(-.03, .488), noz(.05, .500), noz(.075, .497), noz(.08, .478), noz(.12, .480, .008), noz(.33, .478, .010), noz(.345, .490, .010), noz(.385, .487, .010), noz(.395, .470, .012),
            noz(.58, .456, .014), noz(.75, .438, .014), noz(.76, .446, .014), noz(.79, .443, .014), noz(.80, .432, .014), noz(.93, .414, .014), noz(1.03, .398, .014, .015), noz(1.055, .392, .012, .025)], METAL)
    z.loft([noz(1.055, .392, .012, .025), noz(1.055, .381, .008, .025), noz(.85, .408, .008), noz(.62, .430, .008), noz(.36, .425, .006), noz(.18, .405)], HOT)
    z.loft([noz(.18, .405), noz(.16, .24), noz(.03, .08)], HOT, False, True)
    at = lambda q, a, s: (EX + q * cos(a), ES + s, EZ + q * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.10, a, .17), at(.385, a, .22), .010, .010, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.21, .32): z.loft([circ(.31, q), circ(.28, q - .02), circ(.28, q + .02), circ(.31, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- rockets ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); P[p.name] = p
            (r73 if kind == 'heat' else r27)(p, x * e, s, zz)

    # ---- landing gear: the nose leg folds backwards, two small wheels with a mudguard ----
    NS, w0 = 5.90, G + .285; ng = Part('GearNose', (0, 5.32, -.30))
    for e in (1, -1):
        wheel(ng, (e * .165, NS, w0), .285, .14)
        ng.tube((e * .255, NS, w0), (e * .225, NS, w0), .026, .030, STEEL, 6)
        ng.tube((e * .17, 4.70, -.34), (e * .045, 5.58, -1.02), .026, .026, WHITE, 7)
        ng.tube((e * .05, 5.40, -.40), (e * .06, 5.72, -1.45), .010, .010, DARK, 3)
        ng.loft([[(e * x, NS + .325 * cos(a), w0 + .325 * sin(a)) for x in (.085, .245)] + [(e * x, NS + .312 * cos(a), w0 + .312 * sin(a)) for x in (.245, .085)] for a in (math.radians(q) for q in range(-35, 86, 15))], WHITE, True, True)
        ng.tube((e * .165, NS + .05, w0 + .30), (e * .03, 5.80, -1.42), .010, .010, STEEL, 3)
    A, B_ = (0, 5.32, -.28), (0, 5.72, -1.32); mix = lambda t: tuple(p + (q - p) * t for p, q in zip(A, B_))
    ng.tube(A, B_, .074, .066, WHITE, 11); ng.tube(mix(.97), (0, NS - .02, w0 + .04), .046, .046, STEEL, 9)
    ng.tube((-.12, NS, w0), (.12, NS, w0), .042, .042, STEEL, 8)
    for q in (.30, .66, .93): ng.spin(mix(q), mix(q + .04), [(0, .086), (1, .086)], STEEL, 10)
    ng.tube((-.18, 4.72, -.35), (.18, 4.72, -.35), .024, .024, STEEL, 6)
    for e in (1, -1): ng.spin((e * .13, 5.50, -.98), (e * .13, 5.58, -.98), [(0, .070), (1, .045)], LIGHT, 12); ng.tube((e * .13, 5.58, -.98), (0, 5.62, -1.02), .014, .014, STEEL, 4)
    for a, c_ in (((0, 5.80, -1.30), (0, 6.00, -1.42)), ((0, 6.00, -1.42), (0, NS + .03, w0 + .10))): ng.tube(a, c_, .024, .019, STEEL, 5)
    P['GearNose'] = ng
    MS, X, w1 = 9.62, 1.64, G + .42
    mg = Part('GearMainR', (1.50, 9.20, -.20)); u, v, hub = (1.50, 9.20, -.16), (1.485, 9.47, -1.12), (1.49, MS, w1)
    wheel(mg, (X, MS, w1), .42, .27)
    mg.tube(u, v, .088, .080, WHITE, 12); mg.tube(tuple(p + (q - p) * .96 for p, q in zip(u, v)), (1.49, MS - .01, w1 + .03), .056, .056, STEEL, 10)
    mg.tube((1.47, MS, w1), (X + .14, MS, w1), .056, .045, STEEL, 8)
    mg.tube((1.44, 10.15, -.24), (1.485, 9.50, -.98), .042, .038, WHITE, 9); mg.tube((1.60, 8.62, -.20), (1.49, 9.40, -.86), .034, .032, WHITE, 8)
    for q in (.30, .70, .93): mg.spin(tuple(p + (r_ - p) * q for p, r_ in zip(u, v)), tuple(p + (r_ - p) * (q + .045) for p, r_ in zip(u, v)), [(0, .100), (1, .100)], STEEL, 10)
    for a, c_ in (((1.485, 9.55, -1.08), (1.485, 9.80, -1.26)), ((1.485, 9.80, -1.26), (1.49, 9.66, -1.52))): mg.tube(a, c_, .030, .023, STEEL, 6)
    mg.spin((X - .16, MS, w1), (X - .08, MS, w1), [(0, .18), (.5, .23), (1, .23)], DARK, 12)
    for q in range(8):
        a = pi * q / 4; c_ = (MS + .14 * cos(a), w1 + .14 * sin(a)); mg.tube((X + .070, *c_), (X + .088, *c_), .014, .014, STEEL, 3)
    mg.tube((1.55, 9.14, -.24), (1.555, 9.42, -1.10), .011, .011, DARK, 3); mg.tube((1.555, 9.42, -1.10), (1.52, 9.54, w1 + .1), .011, .011, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.23, 5.9, -.33))
    plate(dn, [(.235, 5.15, -.325), (.235, 6.75, -.33), (.33, 6.68, -.66), (.33, 5.25, -.66)], (.020, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (1.60, 9.3, -.22))
    plate(dm, [(1.735, 8.55, -.21), (1.735, 9.95, -.21), (1.80, 9.85, -.60), (1.80, 8.70, -.60)], (.020, 0, .004), SKIN)
    di = Part('x'); plate(di, [(1.345, 8.45, -.40), (1.345, 9.05, -.40), (1.42, 9.00, -.86), (1.42, 8.55, -.86)], (.020, 0, .004), SKIN); dm.join(di)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # dark wells
    w = Part('GearWells')
    def well(x0, x1, s0, s1, f, e=1, m=8):
        q = [[(e * (x0 + (x1 - x0) * i / 4), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 4) - .007) for i in range(5)] for j in range(m + 1)]
        w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.21, .21, 4.62, 6.80, lambda s, x: half(s, False, x))
    under = lambda s, x: min(half(s, False, min(x, 1.61)), WZ(x) - .024 * (TE(x) - LE(x)) * g18.g16.shape((s - LE(x)) / (TE(x) - LE(x))))
    for e in (1, -1):
        well(1.37, 1.72, 8.50, 10.05, under, e)
        q = []
        for j in range(7):      # opening in the side of the engine box
            s = 8.45 + 1.0 * j / 6; o = raked(tube(s), blend(s)); row = []
            for i in range(5):
                zz = -.28 - .56 * i / 4; xm = max((a[0] + (c_[0] - a[0]) * (zz - a[2]) / (c_[2] - a[2]) for a, c_ in zip(o, o[1:] + o[:1]) if (a[2] - zz) * (c_[2] - zz) <= 0 and a[2] != c_[2]), default=1.3)
                row.append((e * (xm + .007), s, zz))
            q.append(row)
        w.loft(q if e > 0 else q[::-1], DARK, closed=False)
    P['GearWells'] = w
    return P


STAB = (lambda x: 12.52 + 1.295 * (x - 1.62), lambda x: 15.32 + .50 * (x - 1.62))
if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}; print(len(P), t, sum(t.values()))
    for s in (3.5, 4.0, 4.6, 5.2): print(s, 'sill', round(half(s, True, table(CANOPY, s)[0]), 3))
    print('span', 2 * max(v[0] for v in P['Wings'].v), 'fin top', max(v[2] for v in P['Body'].v), 'length', max(v[1] for v in P['StabR'].v) - min(v[1] for v in P['Body'].v))
