"""Shape of the F-14 in metres, after the reference sheet of 25 Dec and, where the sheet is wrong, the real jet: x = right wing,
s = distance back from the nose tip, z = up (0 = wing). Lengthwise places were measured on the drawing and side photos of aerospaceweb.org. The wings are drawn spread (20 degrees); WingR/L turn around PX, PS.
Tools come from the F-16, crew and canopy ideas from the F/A-18; build.py turns the pieces into meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, missile, pylon, wheel, plate, round_off = g18.Part, g18.table, g18.surface, g18.missile, g18.pylon, g18.wheel, g18.plate, g18.round_off
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
G = -2.45                             # the ground under the wheels
EX, EZ, ER, ES = 1.37, -.54, .655, 16.30     # middle and radius of an engine at the back, where the nozzle starts
PX, PS = 2.72, 10.23                  # the wing turns around this point; true spans: 19.54 m spread, 11.65 m at 68 degrees
SWEEP0, SWEEP1 = 20, 68
sin, cos, pi = math.sin, math.cos, math.pi


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage: s, half width, top, middle, bottom ----
BODY = [
    (0.00, .012, -.508, -.52, -.532), (0.09, .068, -.453, -.52, -.590), (0.33, .175, -.350, -.51, -.680), (0.74, .310, -.205, -.48, -.785),
    (1.18, .425, -.070, -.44, -.865), (1.70, .525, .070, -.38, -.925), (2.22, .600, .205, -.32, -.955), (2.83, .650, .355, -.26, -.970),
    (3.63, .685, .490, -.20, -.980), (4.63, .700, .570, -.16, -.985), (5.63, .700, .610, -.13, -.985), (6.13, .700, .640, -.11, -.980),
    (6.73, .695, .730, -.09, -.965), (7.33, .685, .815, -.07, -.930), (8.20, .660, .775, -.05, -.835), (9.40, .610, .655, -.04, -.680),
    (10.6, .560, .535, -.03, -.530), (12.2, .490, .400, -.03, -.390), (13.9, .430, .300, -.04, -.320), (15.5, .390, .215, -.06, -.290),
    (16.8, .350, .110, -.10, -.255), (18.0, .300, -.060, -.14, -.215)]
S0 = 5.7              # here the flat middle (glove, "pancake", tail between the engines) starts with a straight front edge
DECK = [(S0, 1.80), (6.14, 1.80), (9.70, 3.24), (9.98, 3.33), (10.18, 3.33), (10.63, 3.12), (12.4, 2.22), (13.0, 1.98), (14.3, 1.74), (15.4, 1.25), (16.1, .82), (16.8, .66), (18.0, .50)]
THICK = [(S0, .022), (6.0, .055), (6.8, .10), (8.0, .150), (9.5, .185), (10.6, .205), (12.2, .215), (13.8, .21), (15.5, .19), (16.8, .13), (18.0, .055)]
ANG = [math.radians(a) for a in range(0, 82, 9)]
OUTER = (.08, .18, .30, .43, .56, .69, .80, .885, .945, .98)


def half(s, up, x, deck=None):
    b, zt, ze, zb = table(BODY, s)
    deck = s >= S0 if deck is None else deck
    x = abs(x)
    h = (zt - ze) if up else (ze - zb)
    n = 2.1 if up else table([(0, 2.0), (3, 2.2), (6, 2.6), (9, 2.4), (18, 2.2)], s)[0]
    a = h * max(0, 1 - min(1, x / b)**n)**(1 / n)
    if not deck: return ze + a if up else ze - a
    xs, th = line(DECK, s), table(THICK, s)[0]
    m = table([(5.7, 3.5), (8.2, 2.3), (13, 2.5), (18, 4)], s)[0]
    c = th * max(0, 1 - min(1, x / xs)**m)**(1 / m)
    zd = ze + (-.02 - ze) * min(1, x / .9)           # the deck lies level, the middle of the fuselage a little lower
    k = table([(5.7, 6), (7.5, 3), (9.6, 2.3), (18, 2.2)], s)[0]
    a = max(0, ze + a - zd if up else zd - ze + a)      # both measured from the level of the deck
    r = (a**k + c**k)**(1 / k)
    return zd + r if up else zd - r


def ring(s, deck):
    b = table(BODY, s)[0]
    xs = line(DECK, s) if deck else b
    xx = [b * sin(a) for a in ANG]
    if deck: xx += [xx[-1] + (xs - xx[-1]) * t for t in OUTER]
    else: xx += [b * sin(math.radians(86))]
    ze = -.02 if deck else table(BODY, s)[2]
    r = [(x, s, half(s, True, x, deck)) for x in xx] + [(xs, s, ze)] + [(x, s, half(s, False, x, deck)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- engine tube: a raked box at the intake, round at the nozzle ----
# s, top inner x,z, top outer x,z, bottom outer x,z, bottom inner x,z, corner radius, share of the circle, its radius
TUBE = [
    (5.75, .90, -.015, 1.775, -.015, 1.70, -1.10, .84, -1.10, .06, 0, .62),
    (7.50, .88, .00, 1.86, .00, 1.80, -1.20, .82, -1.20, .09, 0, .62),
    (9.20, .86, .03, 1.98, .03, 1.93, -1.32, .80, -1.32, .14, 0, .64),
    (10.7, .82, .05, 2.06, .05, 2.02, -1.38, .76, -1.38, .21, .06, .70),
    (12.2, .78, .08, 2.08, .08, 2.05, -1.37, .74, -1.37, .29, .25, .74),
    (13.7, .72, .12, 2.06, .12, 2.06, -1.28, .72, -1.28, .36, .60, .73),
    (15.0, .69, .15, 2.05, .15, 2.05, -1.24, .69, -1.24, .42, .92, .71),
    (15.7, .69, .15, 2.05, .15, 2.05, -1.24, .69, -1.24, .42, 1, .69),
    (ES, .69, .15, 2.05, .15, 2.05, -1.24, .69, -1.24, .42, 1, ER)]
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


RAKE = 2.30          # the upper lip stands this much in front of the lower one
def raked(ring, k=1.0): return [(x, s + RAKE * k * min(1, max(0, (-.015 - z) / 1.085)), z) for x, s, z in ring]
def blend(s): return max(0, 1 - (s - 5.75) / 4.0)      # the slope of the lip fades out along the tube


# ---- wing, spread ----
SPAN = 9.77
D0 = .72                                 # the pivot lies this much behind the front edge
LE = lambda x: PS - D0 + .364 * (x - PX)
TE = lambda x: 12.93 + .05 * (x - PX)
HINGE = lambda x: LE(x) + .74 * (TE(x) - LE(x))
WZ = lambda x: -.030 * (x - PX)
F0, F1 = 3.55, 9.0                       # flap


def wing(part, flap):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    R = D0 * cos(math.radians(20))
    full = lambda x: (x, LE(x), TE(x))
    root = lambda x: (x, PS - math.sqrt(max(0, R * R - (x - PX)**2)), TE(x))      # round front of the root: it stays inside the glove at every angle
    a = [(1.70, PS + .25, TE(1.70)), (2.05, PS + .02, TE(2.05)), root(2.20), root(2.40), full(2.60), full(PX), full(3.1), full(F0 - .012)]
    surface(part, a, [0] * len(a), [1] * len(a), put, .034)
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    a = [full(x) for x in (F0 - .012, 4.6, 5.7, 6.8, 7.9, F1 + .012)]
    surface(part, a, [0] * len(a), [cut(q) for q in a], put, .032)
    tip = [full(F1 + .012), full(9.35)] + [(x, LE(x) + d, TE(x) - e) for x, d, e in ((9.52, .03, 0), (9.64, .10, .0), (9.72, .21, .01), (SPAN, .40, .03))]
    surface(part, tip, [0] * len(tip), [1] * len(tip), put, .030)
    a = [full(x) for x in (F0, 4.6, 5.7, 6.8, 7.9, F1)]
    surface(flap, a, [cut(q) + .007 for q in a], [1] * len(a), put, .032)


def swept(p, deg):
    """where a point of the right wing lies at this sweep"""
    a = math.radians(deg - SWEEP0); x, y = p[0] - PX, p[1] - PS
    return (PX + x * cos(a) - y * sin(a), PS + x * sin(a) + y * cos(a), p[2])


# ---- fins ----
CANT = math.radians(5)
FX, FZ, FH = 1.43, .13, 2.32
up_fin = lambda h, s, t: (FX + h * sin(CANT) + t * cos(CANT), s, FZ + h * cos(CANT) - t * sin(CANT))
FLE = lambda h: 14.45 + 1.22 * h
FTE = lambda h: 17.30 + .50 * h
RUD0, RUD1, HK = .26, 1.88, .70

CANOPY = [(2.48, .07, .345), (2.60, .19, .415), (2.83, .30, .535), (3.18, .40, .725), (3.68, .475, .965), (4.23, .515, 1.15), (4.83, .530, 1.265), (5.33, .530, 1.305), (5.93, .518, 1.285),
          (6.43, .480, 1.195), (6.88, .410, 1.065), (7.23, .310, .945), (7.48, .210, .865)]
CS = [2.48, 2.52, 2.60, 2.70] + [2.83 + .1257 * i for i in range(38)]
BOWS = (3.65, 5.35, 6.68)
CK = -.87          # the cockpit is written down .87 m further back than it lies


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .13 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


def phoenix(p, x, s, z):
    """the long rocket of the F-14: blunt nose, four long fins, four rudders behind"""
    r, L = .19, 3.98
    p.spin((x, s, z), (x, s + L * .155, z), [(0, .012), (.06, .055), (.2, .100), (.45, .148), (.75, .179), (1, r)], SEEKER, 13)
    p.spin((x, s + L * .155, z), (x, s + L, z), [(0, r), (.975, r), (1, r * .86)], WHITE, 13)
    p.tube((x, s + L - .005, z), (x, s + L + .015, z), r * .6, r * .55, DARK, 9)
    for q in range(4):
        w = pi / 4 + q * pi / 2; d = (cos(w), sin(w)); t = .010; n = (-d[1] * t, d[0] * t)
        for a in (((.17, 1.72), (.17, 3.10), (.44, 3.06), (.46, 2.86), (.21, 1.86)), ((.17, 3.44), (.17, 3.86), (.43, 3.90), (.43, 3.70))):
            m = len(a); v = [(x + d[0] * rr + n[0] * e, s + f, z + d[1] * rr + n[1] * e) for e in (1, -1) for rr, f in a]
            p.add(v, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)], WHITE)


CREW = ((.78, -.115), (2.36, -.03))       # before CK
RAIL = 2.62        # pylon under the glove
#        x, nose, z, length, radius, kind; fired in this order from both sides
ROCKETS = [(3.03, 7.60, -.55, 2.95, .078, 'heat'), (RAIL, 7.25, -1.02, 3.66, .102, 'radar'), (.40, 6.60, -1.255, 3.98, .19, 'phoenix'), (.40, 10.95, -.80, 3.98, .19, 'phoenix')]


def build():
    P = {}
    b = Part('Body')
    ss = [0, .04, .09, .18, .33, .5, .74, .96, 1.18, 1.44, 1.7, 1.96, 2.22, 2.36, 2.48, 2.65, 2.83, 3.0, 3.18, 3.35, 3.53, 3.71, 3.88, 4.05, 4.23, 4.43, 4.63, 5.03, 5.43, S0, 5.76]
    rings = [ring(s, False) for s in ss]; n = len(rings[0])
    cut = lambda q: lambda i, k: 3.35 <= q[i] < 6.73 and (k < 5 or k >= m - 5)
    m = n; b.loft(rings, SKIN, True, True, skip=cut(ss))
    ss = [S0, 5.73, 5.8, 5.95, 6.14, 6.35, 6.55, 6.73, 6.93, 7.15, 7.4, 7.7, 8.1, 8.6, 9.1, 9.5, 9.7, 9.83, 9.98, 10.18, 10.4, 10.7, 11.1, 11.6, 12.1, 12.5, 13.0, 13.6, 14.2, 14.8, 15.4, 15.8, 16.1, 16.5, 17.0, 17.5, 17.95, 18.0]
    rings = [ring(s, True) for s in ss]; m = len(rings[0])
    # the front face is a band around the fuselage: the cap must not close the cockpit
    f0 = [(x, s, z) for x, s, z in rings[0]]
    b.loft(rings, SKIN, False, True, skip=cut(ss))
    na = len(ANG)
    for e in (1, -1):
        q = f0[na - 1:m // 2 - na + 2]
        q = [(e * x, s, z) for x, s, z in q]; b.add(q, [tuple(range(len(q))) if e < 0 else tuple(reversed(range(len(q))))], SKIN)

    r = Part('r')
    st = [5.75, 6.0, 6.4, 6.8, 7.3, 7.9, 8.5, 9.2, 10.0, 10.8, 11.6, 12.3, 13.0, 13.7, 14.4, 15.0, 15.4, 15.8, 16.05, ES]
    lip = [raked(tube(5.75, 1, i, at=a)) for i, a in ((.050, 5.795), (.036, 5.735), (.022, 5.712), (.010, 5.712), (.002, 5.735))]
    r.loft(lip + [raked(tube(s), blend(s)) for s in st], SKIN)
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    r.loft([raked(tube(5.75, 1, .053, at=5.792)), *(raked(tube(s, k, .06), blend(s)) for s, k in ((6.0, 1), (6.8, .985), (7.9, .96), (9.2, .90), (10.4, .78))), tube(11.6, .55)][::-1], INTAKE, True)
    circle = lambda s, q: [(EX + q * cos(math.radians(135) - 2 * pi * i / NT), s, EZ + q * sin(math.radians(135) - 2 * pi * i / NT)) for i in range(NT)]
    r.loft([circle(ES, ER), circle(ES + .03, ER - .02), circle(ES + .03, .50)], SKIN)
    # wall between the fuselage and the intake: it keeps the slow air out
    r.loft([[(.62, s, z0), (x1, s, z0), (x1, s, -.03), (.62, s, -.03)] for s, x1, z0 in ((6.75, .70, -.35), (7.5, .87, -.70), (8.6, .88, -.85), (10.0, .86, -.60), (11.2, .82, -.30))], SKIN, True, True)
    # ridges on the back beside the wings (the reference shows them)
    for x, s0, s1, w, h in ((.98, 9.2, 12.0, .040, .050), (2.02, 8.8, 11.1, .036, .042)):
        r.loft([[(x + w * k * cos(a), s0 + (s1 - s0) * t, half(s0 + (s1 - s0) * t, True, x) - .015 + (h * k + .015) * sin(a)) for a in (pi * j / 8 for j in range(9))] for t, k in ((0, .15), (.05, .8), (.12, 1), (.86, 1), (.95, .75), (1, .15))], SKIN, closed=False)
    # pylon under the glove with a shoulder for the small rocket
    pylon(r, RAIL, 8.10, 10.60, -.86, -.06, .075)
    r.box(RAIL - .075, RAIL + .075, 8.35, 10.45, -.925, -.85, SKIN, .9)
    r.loft([[(RAIL + .02, s, z - .05), (3.0, s, z - .05 - .22), (3.0, s, z + .02 - .22), (RAIL + .02, s, z + .06)] for s, z in ((8.55, -.20), (8.7, -.18), (9.85, -.18), (10.05, -.22))], SKIN, True, True)
    r.loft([[(3.03 - w, s, -.462), (3.03 + w, s, -.462), (3.03 + w, s, -.462 + h), (3.03 - w, s, -.462 + h)] for s, w, h in ((7.95, .012, .03), (8.15, .035, .075), (10.3, .035, .075), (10.45, .015, .04))], SKIN, True, True)
    # fins
    full = lambda h: (h, FLE(h), FTE(h))
    surface(r, [full(-.25), full(RUD0 - .012)], [0, 0], [1, 1], up_fin, .024)
    surface(r, [full(RUD0 - .012), full(1.0), full(RUD1 + .012)], [0] * 3, [HK] * 3, up_fin, .024)
    surface(r, [full(RUD1 + .012), full(FH - .16), (FH - .05, FLE(FH) - .02, FTE(FH) + .02), (FH, FLE(FH) + .10, FTE(FH) + .02)], [0] * 4, [1] * 4, up_fin, .024)
    hinge = lambda h: FLE(h) + (FTE(h) - FLE(h)) * (HK + .004)
    rud = Part('RudderR', up_fin(RUD0, hinge(RUD0), 0))
    surface(rud, [full(RUD0), full(1.0), full(RUD1)], [HK + .008] * 3, [1] * 3, up_fin, .024)
    # lamp and aerial pods on the fin
    r.spin(up_fin(2.02, FTE(2.02) - .40, 0), up_fin(2.02, FTE(2.02) + .12, 0), [(0, .012), (.18, .030), (.85, .030), (1, .014)], SKIN, 6)
    # fairing at the foot of the fin
    r.loft([[(FX + w * cos(a), s, .06 + d * max(0, sin(a))) for a in (pi * k / 8 for k in range(9))] for s, w, d in ((13.7, .015, .02), (14.3, .07, .12), (15.4, .11, .17), (16.5, .10, .16), (17.35, .04, .06))], SKIN, closed=False)
    # ventral fin below the engine, leaning out
    vt = lambda p, s, h: (1.60 + .18 * p + h, s, -1.12 - .60 * p)
    surface(r, [(0, 13.0, 15.95), (.5, 13.18, 15.02), (.94, 13.34, 14.20), (1, 13.42, 14.05)], [0] * 4, [1] * 4, vt, .016)
    # shelf of the tail plane
    r.loft([[(1.55, s, EZ - h), (w, s, EZ - h * .6), (w, s, EZ + h * .6), (1.55, s, EZ + h)] for s, w, h in ((13.3, 1.98, .04), (13.9, 2.12, .16), (15.9, 2.14, .20), (16.6, 2.09, .15), (17.0, 1.98, .03))], SKIN, True, True)
    # vents on the engines, scoop
    zq = half(8.4, True, 1.55)
    r.loft([[(1.30, s, z0), (1.80, s, z0), (1.77, s, z1), (1.33, s, z1)] for s, z0, z1 in ((8.25, zq - .05, zq + .005), (8.75, zq - .05, zq + .055), (8.80, zq - .05, zq + .0))], SKIN, True, True)
    r.loft([[(2.04, s, z0), (2.06 + w, s, z0 + .03), (2.06 + w, s, z0 + .15), (2.04, s, z0 + .18)] for s, w, z0 in ((12.75, .09, -.62), (13.1, .07, -.62), (13.25, .0, -.60))], SKIN, True, True)
    # probes
    r.spin((.53, 1.92, -.28), (.66, 1.80, -.30), [(0, .022), (.6, .014), (1, .006)], STEEL, 6)
    b.join(r); b.join(r.mirror('l'))

    # frame of the canopy
    for e in (1, -1):
        rows = []
        for s in CS:
            w, top = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, w + .05)
            q = [(e * (w + .058), s, z2 - .034), (e * (w + .03), s, z + .012), (e * (w + .006), s, z + .045), (e * (w - .03), s, z + .045)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    zf = half(2.48, True, .03)
    b.loft([[(.125, 2.48, zf - .02), (.10, 2.48, zf + .012), (.076, 2.48, zf + .045), (-.076, 2.48, zf + .045), (-.10, 2.48, zf + .012), (-.125, 2.48, zf - .02)],
            [(.06, 2.40, zf - .04), (.05, 2.40, zf - .03), (.04, 2.40, zf - .024), (-.04, 2.40, zf - .024), (-.05, 2.40, zf - .03), (-.06, 2.40, zf - .04)]], SKIN, closed=False)
    for s, w in ((BOWS[0], .085), (BOWS[1], .065), (BOWS[2], .075)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.025)], canopy_ring(s, .014), canopy_ring(s + w, .014), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.025)]], SKIN, closed=False)
    for q in (56, 124):      # the front glass is flat: two bars between it and the side panes
        rows = []
        for s in [2.62 + (BOWS[0] + .03 - 2.62) * t / 10 for t in range(11)]:
            w, top = table(CANOPY, s); zb = half(s, True, w) - .012; row = []
            for a, gr in ((q - 3.2, -.012), (q - 3.2, .012), (q + 3.2, .012), (q + 3.2, -.012)):
                a = math.radians(a); row.append(((w + gr) * cos(a) * (1 + .13 * sin(a)**3), s, zb + (top + gr - zb) * sin(a)**.9))
            rows.append(row)
        b.loft(rows, SKIN, True, True)
    # nose: probe, camera pod under the chin, gun on the left side, door of the refuelling probe on the right one
    b.spin((0, .02, -.52), (0, -.48, -.52), [(0, .020), (.35, .014), (.4, .009), (1, .004)], STEEL, 6)
    zc = -1.115
    b.loft([[(-w, s, -.88), (w, s, -.88), (w * .8, s, zc + .04), (-w * .8, s, zc + .04)] for s, w in ((1.72, .02), (1.92, .055), (2.62, .07), (3.10, .02))], SKIN, True, True)
    b.spin((0, 1.58, zc), (0, 3.05, zc), [(0, .085), (.03, .112), (.10, .128), (.55, .135), (.80, .105), (1, .03)], SKIN, 10)
    b.ball((0, 1.605, zc), (.088, .055, .088), DARK, 9, 4)
    b.loft([[(-table(BODY, s)[0] + .055 - w * cos(a), s, -.56 + w * 1.15 * sin(a)) for a in (2 * pi * k / 12 for k in range(12))][::-1] for s, w in ((2.12, .035), (2.20, .062), (2.70, .066), (3.20, .03))], SKIN, True, True)
    b.spin((-.535, 2.10, -.56), (-.545, 2.22, -.56), [(0, .034), (1, .034)], DARK, 8)
    # aerials
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    top = lambda s: half(s, True, 0) - .02
    low = lambda s: half(s, False, 0) + .02
    blade(0, 7.95, top(7.95), .22, .20); blade(0, 12.6, top(12.6), .09, .14); blade(0, 3.30, low(3.30), -.20, .17); blade(0, 6.38, low(6.38), -.18, .15)
    b.spin((0, 9.3, top(9.3) + .01), (0, 9.9, top(9.9) + .01), [(0, .01), (.2, .05), (.7, .05), (1, .01)], SKIN, 8)
    # tail between the engines: fuel pipe, hook
    b.spin((0, 17.80, -.13), (0, 18.45, -.15), [(0, .07), (.5, .055), (1, .045)], STEEL, 8)
    b.spin((0, 18.445, -.15), (0, 18.455, -.15), [(0, .036), (1, .036)], DARK, 8)
    b.tube((0, 15.6, -.36), (0, 18.05, -.40), .042, .036, STEEL, 7); b.box(-.06, .06, 18.0, 18.23, -.50, -.36, STEEL, .7, .05)
    P['Body'] = b

    # ---- wings: the piece turns around the pivot; the flap sits on it ----
    wr, fl = Part('WingR', (PX, PS, 0)), Part('FlaperonR', (F0, HINGE(F0), WZ(F0)))
    wing(wr, fl)
    for x in (4.9, 6.6, 8.2): wr.tube((x, TE(x) - .01, WZ(x)), (x, TE(x) + .13, WZ(x) - .01), .006, .003, DARK, 3)
    P['WingR'], P['WingL'], P['FlaperonR'], P['FlaperonL'] = wr, wr.mirror('WingL'), fl, fl.mirror('FlaperonL')
    P['RudderR'], P['RudderL'] = rud, rud.mirror('RudderL')
    # ---- tail planes ----
    sr = Part('StabR', (2.10, 15.70, EZ)); d = math.radians(3)
    put = lambda x, s, h: (2.10 + (x - 2.10) * cos(d) + h * sin(d), s, EZ - (x - 2.10) * sin(d) + h * cos(d))
    sl, sb = lambda x: 13.75 + 1.235 * (x - 2.05), lambda x: 17.00 + .42 * (x - 2.05)
    surface(sr, [(x, sl(x), sb(x)) for x in (2.12, 2.8, 3.6, 4.3, 4.62)] + [(4.70, sl(4.70), sb(4.70) - .04), (4.985, sl(4.985) + .05, sl(4.985) + .30)], [0] * 7, [1] * 7, put, .020)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(-.085, 4.17, .565), (.085, 4.17, .565), (.072, 4.25, .70), (-.072, 4.25, .70)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    for i in (-1, -2, -3, -4, -5, -6, -7, -8): x, s, z = g.v[i]; g.v[i] = (x, s + CK, z)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit'); D = -.14
    tub = lambda s, w, z0, z1: [(w, s, z1 + D), (w * .9, s, z0 + D), (-w * .9, s, z0 + D), (-w, s, z1 + D)]
    c.loft([tub(3.96, .27, .08, .48), tub(4.4, .35, -.05, .53), tub(5.2, .39, -.05, .58), tub(6.2, .40, .0, .60), tub(7.58, .38, .05, .66)], COCKPIT, closed=False)
    c.add(tub(7.58, .38, .05, .66), [(3, 2, 1, 0)], COCKPIT); c.add(tub(3.96, .27, .08, .48), [(0, 1, 2, 3)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = []
        for s in (4.0, 4.3, 4.7, 5.2, 5.8, 6.4, 7.0, 7.58):
            t = line([(3.96, .27), (4.4, .35), (5.2, .39), (6.2, .40), (7.58, .38)], s); z1 = line([(3.96, .48), (4.4, .53), (5.2, .58), (6.2, .60), (7.58, .66)], s); wc = table(CANOPY, s + CK)[0]
            q.append([(e * t, s, z1 + D), (e * (wc - .012), s, half(s + CK, True, wc) + .035)])
        c.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    hood = lambda rows: c.loft([[(x, s, z + D) for x, z in ((-w, h - .10), (-w, h * .97), (-w * .55, h + .05), (w * .55, h + .05), (w, h * .97), (w, h - .10))] for s, w, h in rows], DARK, True, True)
    hood(((3.72, .17, .52), (3.92, .28, .62), (4.21, .30, .67)))
    hood(((5.58, .27, .72), (5.76, .32, .79), (5.80, .32, .79)))
    c.box(-.38, .38, 5.60, 5.70, .10 + D, .74 + D, DARK)
    c.box(-.10, .10, 3.98, 4.24, .66 + D, .705 + D, DARK, .8, .05)
    for x in (-.092, .082): c.box(x, x + .010, 4.14, 4.26, .69 + D, .84 + D, DARK, 1, .05)
    for ds, dz in CREW: g18.crew(c, ds, dz)
    c.box(-.36, .36, 7.46, 7.58, .05 + D, .80 + D, DARK)
    for e in (1, -1):
        c.tube((e * .30, 7.25, .56), (e * .20, 7.60, .92), .022, .016, METAL, 6)
        c.tube((e * .42, 5.70, .48), (e * .475, 6.22, .74), .014, .014, DARK, 5)
    for s, x, z in ((4.61, .27, .80), (4.61, -.27, .80), (4.61, 0, .905)): c.box(x - .06, x + .06, s, s + .02, z - .025, z + .025, METAL)      # mirrors
    c.v = [(x, s + CK, z) for x, s, z in c.v]
    P['Cockpit'] = c

    # ---- nozzles: 12 petals each, the engine of the later F-14 ----
    z = Part('NozzleR', (EX, ES, EZ)); Q, k = 12, 1.0
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.045, 1, 0), (.06, 0, .2), (.28, -.10, .8), (.50, -.14, 1), (.72, -.10, .8), (.94, 0, .2)):
                a = 2 * pi * (i + t) / Q; w = (q - gap * g_) * k
                out.append((EX + w * cos(a), ES + s + saw * e - 13.0, EZ + w * sin(a)))
        return out
    z.loft([noz(12.97, .632), noz(13.09, .650), noz(13.105, .646), noz(13.11, .624), noz(13.14, .624, .010), noz(13.40, .626, .012), noz(13.415, .640, .012), noz(13.45, .638, .014), noz(13.46, .620, .016),
            noz(13.62, .610, .018), noz(13.84, .586, .018), noz(13.85, .594, .018), noz(13.88, .591, .018), noz(13.89, .580, .018), noz(14.08, .548, .018), noz(14.24, .512, .018, .02), noz(14.27, .504, .016, .03)], METAL)
    z.loft([noz(14.27, .504, .016, .03), noz(14.27, .490, .010, .03), noz(14.0, .528, .010), noz(13.75, .553, .010), noz(13.45, .54, .008), noz(13.25, .51)], HOT)
    z.loft([noz(13.25, .51), noz(13.22, .30), noz(13.05, .10)], HOT, False, True)
    at = lambda q, a, s: (EX + q * k * cos(a), ES + s - 13.0, EZ + q * k * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.12, a, 13.24), at(.48, a, 13.30), .012, .012, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.27, .40): z.loft([circ(13.40, q), circ(13.36, q - .025), circ(13.36, q + .025), circ(13.40, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- rockets: 2 small, 2 middle ones, 4 Phoenix between the engines ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); P[p.name] = p
            if kind == 'phoenix': phoenix(p, x * e, s, zz)
            else: missile(p, x * e, s, zz, L, q, kind)
    # carriers of the Phoenix
    for x, s0, s1, z1 in ((.40, 7.45, 9.85, -1.07), (.40, 11.7, 14.2, -.615)):
        for e in (1, -1):
            b.loft([[(e * x - w, s, z1 - .01), (e * x + w, s, z1 - .01), (e * x + w * 1.4, s, t), (e * x - w * 1.4, s, t)] for s, w, t in ((s0, .02, min(-.2, half(s0, False, x) + .12)), (s0 + .3, .08, min(-.2, half(s0 + .3, False, x) + .12)), (s1 - .3, .08, half(s1 - .3, False, x) + .12), (s1, .02, half(s1, False, x) + .12))], SKIN, True, True)

    # ---- landing gear ----
    ng = Part('GearNose', (0, 5.10, -.95)); w0 = G + .28; NS = 5.15; NO = -.20
    for e in (1, -1):
        wheel(ng, (e * .19, NS, w0), .28, .17)
        ng.tube((e * .30, NS, w0), (e * .27, NS, w0), .03, .035, STEEL, 6)
        ng.tube((e * .20, 5.95, -.98), (e * .05, NS + .03, -1.50), .027, .027, WHITE, 7)
        ng.tube((e * .045, NS + .07, -.98), (e * .06, NS + .05, -1.95), .010, .010, DARK, 3)
    ng.tube((0, 5.10, -.92), (0, 5.13, -1.66), .080, .072, WHITE, 11); ng.tube((0, 5.13, -1.62), (0, NS, w0 + .02), .050, .050, STEEL, 9)
    ng.tube((-.13, NS, w0), (.13, NS, w0), .046, .046, STEEL, 8)
    for q in (-1.18, -1.56, -1.64): ng.spin((0, 5.12, q), (0, 5.12, q - .05), [(0, .092), (1, .092)], STEEL, 10)
    ng.spin((0, 5.00, -1.42), (0, 5.09, -1.42), [(0, .080), (1, .050)], LIGHT, 12)
    for q, c_ in enumerate((-1.24, -1.31)): ng.box(-.05, .05, 5.0, 5.05, c_, c_ + .05, SCREEN)
    ng.tube((0, 5.08, -1.80), (0, 4.42, -1.98), .028, .024, WHITE, 7); ng.box(-.085, .085, 4.34, 4.44, -2.01, -1.95, STEEL)       # bar for the catapult
    for a, c_ in (((0, 5.24, -1.62), (0, 5.42, -1.80)), ((0, 5.42, -1.80), (0, 5.24, -2.02))): ng.tube(a, c_, .026, .020, STEEL, 5)
    ng.v = [(x, s + NO, z) for x, s, z in ng.v]; ng.pivot = (0, 5.10 + NO, -.95)
    P['GearNose'] = ng
    MS, X, w1 = 12.17, 2.50, G + .47
    mg = Part('GearMainR', (2.12, 12.0, -.25)); u, v = (2.12, 12.0, -.20), (2.27, 12.10, -1.45); hub = (2.31, MS, w1)
    wheel(mg, (X, MS, w1), .47, .29)
    mg.tube(u, v, .105, .095, WHITE, 12); mg.tube((2.265, 12.095, -1.40), hub, .064, .064, STEEL, 10)
    mg.tube(hub, (X + .16, MS, w1), .062, .05, STEEL, 8)
    mg.tube((2.05, 13.1, -.45), (2.25, 12.14, -1.30), .050, .046, WHITE, 9); mg.tube((2.03, 11.2, -.35), (2.22, 12.02, -1.12), .040, .036, WHITE, 8)
    mg.tube((1.93, 12.05, -1.0), (2.22, 12.08, -1.32), .040, .040, WHITE, 7)
    for q in (.30, .72, .95): p0 = [i_ + (j - i_) * q for i_, j in zip(u, v)]; p1 = [i_ + (j - i_) * (q + .04) for i_, j in zip(u, v)]; mg.spin(p0, p1, [(0, .118), (1, .118)], STEEL, 10)
    for a, c_ in (((2.27, 12.20, -1.42), (2.30, 12.47, -1.62)), ((2.30, 12.47, -1.62), (2.31, 12.23, -1.90))): mg.tube(a, c_, .034, .026, STEEL, 6)
    mg.spin((X - .17, MS, w1), (X - .09, MS, w1), [(0, .20), (.5, .255), (1, .255)], DARK, 12)
    for q in range(8):
        a = pi * q / 4; c_ = (MS + .16 * cos(a), w1 + .16 * sin(a)); mg.tube((X + .075, *c_), (X + .095, *c_), .016, .016, STEEL, 3)
    mg.tube((2.16, 11.88, -.3), (2.31, 11.97, -1.45), .012, .012, DARK, 3); mg.tube((2.31, 11.97, -1.45), (2.36, 12.08, w1 + .1), .012, .012, DARK, 3)
    mg.v = [(x, s + NO, z) for x, s, z in mg.v]; mg.pivot = (2.12, 12.0 + NO, -.25)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.24, 5.6, -.96))
    plate(dn, [(.25, 5.25, -.955), (.25, 6.45, -.955), (.36, 6.40, -1.36), (.36, 5.32, -1.36)], (.022, 0, 0), SKIN)
    dn.v = [(x, s + NO, z) for x, s, z in dn.v]; dn.pivot = (.24, 5.6 + NO, -.96)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (2.02, 11.6, -.9))
    plate(dm, [(2.08, 10.95, -.62), (2.08, 12.75, -.62), (2.15, 12.65, -1.34), (2.15, 11.10, -1.38)], (.022, 0, 0), SKIN)
    di = Part('x'); plate(di, [(2.62, 11.55, -.16), (2.62, 12.55, -.14), (2.70, 12.50, -.66), (2.70, 11.62, -.66)], (.022, 0, .006), SKIN); dm.join(di)
    dm.v = [(x, s + NO, z) for x, s, z in dm.v]; dm.pivot = (2.02, 11.6 + NO, -.9)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # dark wells
    w = Part('GearWells')
    def well(x0, x1, s0, s1, f, e=1, m=6):
        q = [[(e * (x0 + (x1 - x0) * i / 4), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 4) - .007) for i in range(5)] for j in range(m + 1)]
        w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.23, .23, 4.65, 6.25, lambda s, x: half(s, False, abs(x)))
    for e in (1, -1):
        well(2.06, 2.55, 10.8, 11.7, lambda s, x: half(s, False, min(x, line(DECK, s) - .01)), e)
        q = []
        for j in range(7):      # opening in the side of the engine
            s = 10.85 + 1.55 * j / 6; o = tube(s); row = []
            for i in range(5):
                zz = -.22 - .92 * i / 4; xm = max((a[0] + (c_[0] - a[0]) * (zz - a[2]) / (c_[2] - a[2]) for a, c_ in zip(o, o[1:] + o[:1]) if (a[2] - zz) * (c_[2] - zz) <= 0 and a[2] != c_[2]), default=2.0)
                row.append((e * (xm + .007), s, zz))
            q.append(row)
        w.loft(q if e > 0 else q[::-1], DARK, closed=False)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}; print(len(P), t, sum(t.values()))
    for d in (20, 68, 75): print(d, 'span', round(2 * max(swept(v, d)[0] for v in P['WingR'].v), 2))
