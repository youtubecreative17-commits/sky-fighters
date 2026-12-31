"""Shape of the Tornado IDS (two seats, swing wings) in metres, after the reference sheet of 26 Dec and, where the sheet is wrong, the real jet:
x = right wing, s = distance back from the nose tip (the air probe stands in front of it), z = up (0 = wing). Places were measured on the
drawing of aerospaceweb.org (16.7 m with the probe) and on its photos. The wings are drawn spread (25 degrees): WingR/L turn around PX, PS, and the
pylons turn back on the wing, so that they always look forward. Tools come from the F-16, F/A-18 and F-4; build.py makes the meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'f4', 'geo.py')
_s = importlib.util.spec_from_file_location('geo4', _p); g4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g4)
g18 = g4.g18
Part, table, surface, pylon, wheel, plate, round_off, shape, line = g18.Part, g18.table, g18.surface, g18.pylon, g18.wheel, g18.plate, g18.round_off, g18.g16.shape, g4.line
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
G = -2.46                             # the ground under the wheels
MID, LIFT = 8.3, .51                  # middle of the jet: metres from the nose, and below the wing (the wheels stand as deep as on the other planes)
EX, EZ, ER, ES = .50, -.08, .455, 13.25      # middle and radius of an engine at the back, where the nozzle starts
NK, NL = .72, .64                     # nozzle: width and length against the one of the F-16
PX, PS = 2.05, 8.55                   # the wing turns around this point
SWEEP0, SWEEP1 = 25, 67
sin, cos, pi = math.sin, math.cos, math.pi

# ---- fuselage without its back: s, half width, top, middle, bottom ----
BODY = [
    (0.00, .014, -1.016, -1.03, -1.044), (0.10, .070, -.955, -1.025, -1.100), (0.40, .205, -.790, -.985, -1.200), (0.90, .370, -.565, -.910, -1.285), (1.55, .525, -.320, -.810, -1.335),
    (2.34, .640, -.120, -.70, -1.365), (3.30, .725, .000, -.61, -1.375), (4.30, .775, .070, -.55, -1.370), (5.30, .795, .110, -.50, -1.355), (6.20, .800, .165, -.48, -1.340),
    (8.00, .800, .245, -.45, -1.290), (9.60, .790, .270, -.42, -1.190), (10.9, .720, .285, -.36, -1.010), (12.0, .560, .295, -.25, -.760), (12.8, .380, .300, -.05, -.460),
    (13.20, .200, .320, .20, .080), (13.45, .130, .350, .29, .225), (14.0, .080, .400, .34, .280), (14.25, .030, .400, .36, .320)]
ANG = [math.radians(a) for a in range(0, 82, 9)]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s)
    h = (zt - ze) if up else (ze - zb)
    n = table([(0, 2.0), (3, 2.2), (6, 2.5), (14, 2.1)], s)[0] if up else table([(0, 2.0), (1.5, 2.1), (3.5, 2.7), (6, 3.6), (10, 3.4), (12.5, 2.4), (14, 2.0)], s)[0]
    a = h * max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + a if up else ze - a


def ring(s):
    b, _, ze, _ = table(BODY, s)
    xx = [b * sin(a) for a in ANG] + [b * sin(math.radians(86))]
    r = [(x, s, half(s, True, x)) for x in xx] + [(b, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


def half_x(s, z):
    """half width of the fuselage at a height"""
    a, b = 0., table(BODY, s)[0]; up = z > table(BODY, s)[2]
    for _ in range(30):
        m = (a + b) / 2
        if (half(s, up, m) > z) == up: a = m
        else: b = m
    return a


# ---- back: goes on from the canopy to the foot of the fin.  s, half width, foot, top ----
S0 = 6.0
BACK = [(S0, .425, -.05, .590), (6.5, .445, .02, .592), (7.5, .430, .06, .588), (9.0, .385, .08, .575), (11.0, .335, .10, .555), (12.5, .275, .12, .530), (13.3, .200, .16, .505), (14.0, .100, .24, .470), (14.25, .040, .30, .440)]


def back_ring(s, n=28):
    w, zb, zt = table(BACK, s)
    f = max(0, 1 - (s - S0) / 1.3)
    zb = zb + (CAN0 - zb) * f**2          # starts exactly where the glass ends
    e = .9 - .10 * (1 - f)
    return [(w * cos(a) * (1 + .11 * f * sin(a)**3), s, zb + (zt - zb) * sin(a)**e) for a in (pi * k / n for k in range(n + 1))]


# ---- engine tube: a raked box at the intake, round at the nozzle ----
# s, top inner x,z, top outer x,z, bottom outer x,z, bottom inner x,z, corner radius, share of the circle, its radius
T0, ZT, RH = 4.80, -.04, .77
TUBE = [
    (T0, .845, -.015, 1.490, -.060, 1.500, -.790, .845, -.830, .060, 0, .50),
    (5.60, .835, .030, 1.515, -.020, 1.520, -.860, .835, -.900, .080, 0, .50),
    (6.60, .820, .165, 1.520, .065, 1.500, -.930, .815, -.980, .11, 0, .50),
    (7.60, .700, .245, 1.480, .120, 1.440, -.980, .650, -1.060, .16, 0, .50),
    (9.00, .330, .285, 1.400, .155, 1.330, -1.00, .220, -1.080, .20, 0, .50),
    (10.2, .100, .300, 1.290, .180, 1.230, -.960, .060, -1.010, .24, 0, .50),
    (11.2, .040, .310, 1.170, .215, 1.120, -.860, .030, -.900, .28, .08, .50),
    (12.0, .020, .320, 1.080, .260, 1.050, -.720, .015, -.750, .32, .35, .495),
    (12.6, .015, .350, 1.000, .330, 1.000, -.600, .015, -.600, .34, .85, .480),
    (13.0, .015, .380, .980, .380, .980, -.540, .015, -.540, .34, 1, .468),
    (ES, .015, .380, .980, .380, .980, -.540, .015, -.540, .34, 1, ER)]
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


RAKE = 1.10          # the upper lip stands this much in front of the lower one
def raked(ring, k=1.0): return [(x, s + RAKE * k * min(1, max(0, (ZT - z) / RH)), z) for x, s, z in ring]
def blend(s): return max(0, 1 - (s - T0) / 2.5)      # the slope of the lip fades out along the tube


# ---- belly beside the fuselage, below the engines: here the main wheels go in.  s, half width, top (hidden), bottom ----
BELLY = [(6.15, .84, -.89, -.96), (6.45, .97, -.89, -1.13), (6.9, 1.10, -.90, -1.225), (7.6, 1.180, -.90, -1.255), (8.8, 1.195, -.85, -1.225), (9.8, 1.150, -.80, -1.140), (10.7, 1.03, -.70, -.985), (11.4, .90, -.60, -.83), (12.0, .78, -.50, -.70)]


def belly_ring(s):
    w, zt, zb = table(BELLY, s); r = min(.13, (zt - zb) * .6)
    return [(.45, s, zt), (w - .03, s, zt), (w, s, zb + r)] + [(w - r + r * cos(a), s, zb + r - r * sin(a)) for a in (pi * k / 10 for k in range(1, 5))] + [(w - r, s, zb), (.45, s, zb - .02)]


def low(s, x):
    """the lowest skin at this place"""
    x = abs(x); z = half(s, False, x) if x < table(BODY, s)[0] else 9
    if BELLY[0][0] <= s <= BELLY[-1][0]:
        w, _, zb = table(BELLY, s)
        if .45 <= x <= w: z = min(z, zb + .13 * max(0, (x - w + .13) / .13)**2)
    t = tube(s)
    q = [a[2] + (c[2] - a[2]) * (x - a[0]) / (c[0] - a[0]) for a, c in zip(t, t[1:] + t[:1]) if (a[0] - x) * (c[0] - x) <= 0 and a[0] != c[0]]
    return min([z] + q)


# ---- wing, spread ----
D0 = .43                                 # the pivot lies this much behind the front edge
SPAN = 6.955
T25 = math.tan(math.radians(SWEEP0))
LE = lambda x: PS - D0 + T25 * (x - PX)
TE = lambda x: 10.35 + .20 * (x - PX)
HINGE = lambda x: LE(x) + .755 * (TE(x) - LE(x))
WZ = lambda x: -.022 * (x - PX)
F0, F1 = 2.42, 6.42                      # flap; no ailerons on this jet
WT = .034
# the glove: the fixed root in front of the pivot; x, front, back
GLOVE = [(1.25, 6.10, 9.95), (1.46, 6.66, 9.90), (1.80, 7.27, 9.62), (2.02, 7.67, 9.32), (2.12, 7.88, 9.14), (2.17, 8.10, 8.96)]


def wing(part, flap):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    R = D0 * cos(math.radians(SWEEP0))
    full = lambda x: (x, LE(x), TE(x))
    root = lambda x: (x, PS - math.sqrt(max(0, R * R - (x - PX)**2)), TE(x))      # round front of the root: it stays inside the glove at every angle
    a = [(1.52, PS + .30, TE(1.52)), (1.66, PS + .02, TE(1.66)), root(1.75), root(1.85), root(PX), full(2.27), full(F0 - .012)]
    surface(part, a, [0] * len(a), [1] * len(a), put, WT)
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    a = [full(x) for x in (F0 - .012, 3.2, 4.0, 4.8, 5.6, F1 + .012)]
    surface(part, a, [0] * len(a), [cut(q) for q in a], put, WT)
    tip = [full(F1 + .012), full(6.62)] + [(x, LE(x) + d, TE(x) - e) for x, d, e in ((6.76, .05, 0), (6.87, .16, .0), (SPAN, .34, .02))]
    surface(part, tip, [0] * len(tip), [1] * len(tip), put, .031)
    a = [full(x) for x in (F0, 3.2, 4.0, 4.8, 5.6, F1)]
    surface(flap, a, [cut(q) + .007 for q in a], [1] * len(a), put, WT)


wing_low = lambda s, x: WZ(x) - shape(min(1, max(0, (s - LE(x)) / (TE(x) - LE(x))))) * WT * (TE(x) - LE(x))


def swept(p, deg):
    """where a point of the right wing lies at this sweep"""
    a = math.radians(deg - SWEEP0); x, y = p[0] - PX, p[1] - PS
    return (PX + x * cos(a) - y * sin(a), PS + x * sin(a) + y * cos(a), p[2])


# ---- fin: one, tall; h = z ----
up_fin = lambda h, s, t: (t, s, h)
FLE = lambda h: 11.60 + 1.394 * (h - 1.43)
FTE = lambda h: 14.02 + .645 * (h - .37)
RHINGE = lambda h: 13.27 + .703 * (h - .67)
RUD0, RUD1, FH = .80, 2.40, 3.60
FT = .0190
TIP = [(3.10, 0), (3.26, .14), (3.40, .42), (3.51, .83), (3.57, 1.22), (FH, 1.62)]      # the front corner of the tip is round: height, how far it lies back

# ---- tail planes: they steer and roll the jet ----
SX, SS, SZ, DROP = 1.02, 12.75, -.36, math.radians(4)
SL = lambda x: 10.72 + 1.43 * (x - 1.12)
ST = lambda x: 13.82 + .37 * (x - 1.12)
STIP = 3.40
stab_at = lambda x, s, h: (SX + (x - SX) * cos(DROP) + h * sin(DROP), s, SZ - (x - SX) * sin(DROP) + h * cos(DROP))

CANOPY = [(2.34, .05, -.135), (2.46, .155, -.075), (2.68, .255, .030), (2.98, .330, .190), (3.30, .380, .360), (3.70, .415, .500), (4.20, .435, .590), (4.73, .440, .625), (5.30, .435, .625), (S0, .425, .590)]
CS = [2.34, 2.38, 2.46, 2.56] + [2.68 + .1328 * i for i in range(25)] + [S0]
CAN0 = half(S0, True, .425) - .012
BOWS = ((3.28, .090), (4.68, .085), (5.89, .110))


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .11 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


# ---- what hangs below: inner pylon (tank and two Sidewinders) and outer pod on the wing, four bombs under the belly ----
IX, IS = 3.05, 9.30                      # inner pylon: its pivot on the wing
OX, OS = 4.85, 10.0                      # outer pylon
RD, RZ = .225, -.285
ROCKETS = [(IX + RD, 7.75, RZ, 2.87, .068, 'aim9'), (IX - RD, 7.75, RZ, 2.87, .068, 'aim9')]
TANK_AT, POD_AT = (IX, 6.95, -.83), (OX, 8.35, -.50)
BOMBS = [(.52, 5.55), (.52, 8.35)]       # x, nose; the height comes from the belly
BZ = -1.625
C0S, C0Z = -.86, -1.075                  # the cockpit is the one of the F-4, moved by this much
HS = -.96                                 # the hood over the front panel lies a little further forward
CREW = ((-.58, .455 + C0Z), (1.83 + C0S, .515 + C0Z))


def build():
    P = {}
    b = Part('Body')
    ss = [0, .04, .10, .22, .40, .65, .90, 1.2, 1.55, 1.9, 2.2, 2.34, 2.56, 2.8, 3.1, 3.3, 3.55, 3.85, 4.15, 4.5, 4.9, 5.3, 5.7, S0, 6.5, 7.2, 8.0, 8.8, 9.6, 10.3, 10.9, 11.5, 12.0, 12.4, 12.8, 13.0, 13.2, 13.45, 13.7, 14.0, 14.25]
    rings = [ring(s) for s in ss]; n = len(rings[0])
    b.loft(rings, SKIN, True, True, skip=lambda i, k: 3.1 <= ss[i] < 5.7 and (k < 4 or k >= n - 4))
    bs = [S0, 6.1, 6.25, 6.45, 6.7, 7.0, 7.4, 8.0, 8.8, 9.6, 10.4, 11.2, 12.0, 12.6, 13.1, 13.5, 13.8, 14.05, 14.25]
    b.loft([back_ring(s)[::-1] for s in bs], SKIN, False, True)

    r = Part('r')
    # ---- intake and engine tube ----
    st = [T0, 5.0, 5.3, 5.6, 6.0, 6.5, 7.0, 7.6, 8.3, 9.0, 9.6, 10.2, 10.8, 11.3, 11.7, 12.0, 12.3, 12.6, 12.8, 13.0, ES]
    lip = [raked(tube(T0, 1, i, at=T0 + a)) for i, a in ((.034, .040), (.026, -.010), (.017, -.026), (.008, -.026), (.002, -.012))]
    r.loft(lip + [raked(tube(s), blend(s)) for s in st], SKIN)
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    r.loft([raked(tube(T0, 1, .037, at=T0 + .037)), *(raked(tube(s, k, .043), blend(s)) for s, k in ((5.1, 1), (5.6, .985), (6.2, .96), (6.8, .93))), tube(7.5, .80)][::-1], INTAKE, True)
    circle = lambda s, q: [(EX + q * cos(math.radians(135) - 2 * pi * i / NT), s, EZ + q * sin(math.radians(135) - 2 * pi * i / NT)) for i in range(NT)]
    r.loft([circle(ES, ER), circle(ES + .02, ER - .015), circle(ES + .02, .36)], SKIN)
    # the gap that lets the slow air of the fuselage pass closes behind the lip
    r.loft([[(.60, s, z0), (x1, s, z0), (x1, s, z1), (.60, s, z1 + .02)] for s, x1, z0, z1 in ((5.25, .782, -.60, -.20), (5.6, .855, -.80, -.02), (6.2, .850, -.86, .045), (7.0, .84, -.90, .145), (7.6, .80, -.95, .195), (8.6, .60, -.95, .20), (9.2, .55, -.9, .10))], SKIN, True, True)
    r.loft([belly_ring(s) for s in (6.15, 6.28, 6.45, 6.65, 6.9, 7.2, 7.6, 8.2, 8.8, 9.3, 9.8, 10.25, 10.7, 11.05, 11.4, 11.7, 12.0)], SKIN, True, True)
    # ---- glove, box that carries the tail plane ----
    surface(r, GLOVE, [0] * 6, [1] * 6, lambda x, s, h: (x, s, .012 + h), .0415)
    r.loft([[(.60, s, SZ - h), (w, s, SZ - h * .75), (w, s, SZ + h * .75), (.60, s, SZ + h)] for s, w, h in ((10.2, 1.18, .03), (10.6, 1.135, .13), (11.5, 1.10, .17), (12.6, 1.085, .165), (13.3, 1.075, .13), (13.75, 1.02, .05))], SKIN, True, True)
    # ---- small things: scoops on the intakes, light, probe, gun below the cockpit on both sides ----
    zq = .055
    r.loft([[(1.16, s, zq - .05), (1.34, s, zq - .05), (1.33, s, z1), (1.17, s, z1)] for s, z1 in ((5.95, zq + .055), (6.25, zq + .062), (6.62, zq + .02))], SKIN, True, True)
    r.add([(1.18, 5.946, zq + .003), (1.32, 5.946, zq + .003), (1.315, 5.946, zq + .046), (1.185, 5.946, zq + .046)], [(0, 1, 2, 3)], DARK)
    x = half_x(2.30, -1.17)
    r.loft([[(x - .02 + w * cos(a), s, -1.165 + w * sin(a)) for a in (2 * pi * k / 12 for k in range(12))][::-1] for s, w in ((2.18, .045), (2.26, .070), (2.75, .072), (3.25, .055), (3.75, .015))], SKIN, True, True)
    r.spin((x - .02, 2.165, -1.165), (x - .02, 2.30, -1.165), [(0, .034), (1, .034)], DARK, 8); r.tube((x - .02, 2.10, -1.165), (x - .02, 2.28, -1.165), .017, .017, STEEL, 6)
    r.spin((half_x(1.95, -.62) - .01, 1.95, -.62), (half_x(1.95, -.62) + .09, 1.88, -.62), [(0, .018), (.6, .012), (1, .005)], STEEL, 6)
    # carriers of the bombs
    for x, s in BOMBS:
        z1 = min(low(s + q, x) for q in (.75, 1.45)) + .06
        r.loft([[(x - w, q, BZ + .150), (x + w, q, BZ + .150), (x + w * 1.1, q - .03, z1 + .06), (x - w * 1.1, q - .03, z1 + .06)] for q, w in ((s + .50, .012), (s + .62, .052), (s + 1.45, .058), (s + 1.72, .012))], SKIN, True, True)
    b.join(r); b.join(r.mirror('l'))

    # ---- fin ----
    full = lambda h: (h, FLE(h), FTE(h)); cut = lambda h: (RHINGE(h) - FLE(h)) / (FTE(h) - FLE(h))
    surface(b, [full(.42), full(RUD0 - .012)], [0] * 2, [1] * 2, up_fin, FT * .8)
    hs = (RUD0 - .012, 1.2, 1.6, 2.0, RUD1 + .012)
    surface(b, [full(h) for h in hs], [0] * 5, [cut(h) for h in hs], up_fin, FT)
    surface(b, [full(RUD1 + .012), full(2.8)] + [(h, FLE(h) + d, FTE(h) - (.03 if h == FH else 0)) for h, d in TIP], [0] * 8, [1] * 8, up_fin, FT)
    rud = Part('Rudder', (0, RHINGE(RUD0), RUD0)); hs = (RUD0, 1.2, 1.6, 2.0, RUD1)
    surface(rud, [full(h) for h in hs], [cut(h) + .009 for h in hs], [1] * 5, up_fin, FT)
    P['Rudder'] = rud
    # foot of the fin: a ridge that rises to the square mouth of the cooler, then sinks into the fin
    foot = lambda s, w, z1, e=.8: [(w * (1.35 - .35 * t) * (1 - max(0, t - e) / (1 - e) * .30), s, .45 + (z1 - .45) * t) for t in (0, .35, .7, e, 1)]
    sym = lambda q: q + [(-x, s, z) for x, s, z in reversed(q)]
    b.loft([sym(foot(s, w, z)) for s, w, z in ((9.35, .010, .560), (9.7, .055, .705), (10.05, .095, .870), (10.30, .120, .985), (10.42, .120, .985))], SKIN, True, True)
    b.loft([sym(foot(s, w, z)) for s, w, z in ((10.33, .128, 1.235), (10.37, .138, 1.250), (10.9, .140, 1.275), (11.4, .130, 1.360), (11.9, .110, 1.30), (12.5, .080, 1.05), (13.1, .040, .80))], SKIN, True, True)
    b.add([(-.105, 10.326, 1.03), (.105, 10.326, 1.03), (.098, 10.326, 1.205), (-.098, 10.326, 1.205)], [(0, 1, 2, 3)], DARK)
    # aerials at the top of the fin, looking forward and back; fuel outlet
    h = 3.045
    b.loft([[(w * cos(a), s, h + d * sin(a)) for a in (2 * pi * k / 14 for k in range(14))][::-1] for s, w, d in ((13.50, .030, .035), (13.53, .058, .070), (13.75, .066, .080), (14.3, .070, .080), (15.0, .070, .080), (15.72, .070, .080), (15.90, .062, .072), (15.93, .035, .04))], SKIN, True, True)
    b.spin((0, FTE(2.55) - .30, 2.55), (0, FTE(2.55) + .10, 2.55), [(0, .012), (.3, .034), (.85, .034), (1, .015)], SKIN, 6)

    # ---- frame of the canopies ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, top = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, w + .05)
            k = 1 - min(1, max(0, (s - 5.55) / .45))      # the frame sinks into the back
            q = [(e * (w + .058 * k + .002), s, z2 - .034), (e * (w + .03 * k + .004), s, z + .012 * k), (e * (w + .006), s, z + .045 * k), (e * (w - .03), s, z + .045 * k)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    s0 = CANOPY[0][0]; zf = half(s0, True, .03)
    b.loft([[(.115, s0, zf - .02), (.09, s0, zf + .012), (.060, s0, zf + .045), (-.060, s0, zf + .045), (-.09, s0, zf + .012), (-.115, s0, zf - .02)],
            [(.06, s0 - .08, zf - .05), (.05, s0 - .08, zf - .04), (.04, s0 - .08, zf - .034), (-.04, s0 - .08, zf - .034), (-.05, s0 - .08, zf - .04), (-.06, s0 - .08, zf - .05)]], SKIN, closed=False)
    for s, w in BOWS:
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.025)], canopy_ring(s, .014), canopy_ring(s + w, .014), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.025)]], SKIN, closed=False)
    for e in (1, -1):      # the flat front pane stands between two posts
        rows = []
        for s in (2.47, 2.60, 2.80, 3.00, 3.16, 3.30):
            q = canopy_ring(s, .010); i = canopy_ring(s, -.018); k = (9, 10) if e > 0 else (18, 19)
            rows.append([q[k[0]], q[k[1]], i[k[1]], i[k[0]]][::-1])
        b.loft(rows, SKIN, True, True)
    # ---- nose: air probe, window of the night camera on the left below, angle vane, aerials ----
    b.spin((0, .06, -1.028), (0, -.66, -1.028), [(0, .040), (.10, .030), (.45, .021), (.47, .015), (.97, .011), (1, .005)], STEEL, 6)
    cam = [(1.95, .02, .02), (2.02, .105, .10), (2.25, .135, .150), (2.75, .140, .155), (3.15, .10, .10), (3.45, .02, .02)]
    b.loft([[(-.20 + w * cos(a), s, half(s, False, .20) + .05 - (h + .05) * sin(a)**.8) for a in (pi * k / 12 for k in range(13))] for s, w, h in cam], SKIN, True, True)
    b.box(-.275, -.125, 1.985, 2.07, half(2.0, False, .2) - .085, half(2.0, False, .2) + .015, DARK, .9, .02)
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    top = lambda s: table(BACK, s)[2] - .02
    blade(0, 7.25, top(7.3), .17, .17); blade(0, 8.55, top(8.6), .09, .13); blade(0, 1.62, half(1.7, False, 0) + .02, -.16, .10); blade(0, 5.20, half(5.2, False, 0) + .02, -.13, .15)
    b.spin((0, 7.75, top(7.8) + .015), (0, 8.05, top(8.0) + .015), [(0, .012), (.3, .045), (.7, .045), (1, .012)], LIGHT, 6)
    zh = lambda s: half(s, False, 0)       # hook
    b.tube((0, 11.0, zh(11.0) - .02), (0, 12.75, -.56), .036, .030, STEEL, 7); b.box(-.055, .055, 12.68, 12.88, -.63, -.52, STEEL, .7, .05)
    P['Body'] = b

    # ---- wings; the pylons stand on them and turn back when the wing turns ----
    wr, fl = Part('WingR', (PX, PS, 0)), Part('FlaperonR', (F0, HINGE(F0), WZ(F0)))
    wing(wr, fl)
    for x in (2.9, 4.0, 5.1, 6.1):         # rails of the flaps
        h = HINGE(x); wr.spin((x, h - .42, wing_low(h - .4, x) + .008), (x, h + .22, wing_low(h + .15, x) - .008), [(0, .008), (.25, .032), (.7, .032), (1, .008)], SKIN, 5)
    for x in (5.4, 5.9, 6.3): wr.tube((x, TE(x) - .10, WZ(x)), (x, TE(x) + .11, WZ(x) - .01), .005, .003, DARK, 3)
    P['WingR'], P['WingL'], P['FlaperonR'], P['FlaperonL'] = wr, wr.mirror('WingL'), fl, fl.mirror('FlaperonL')
    x, s, z = TANK_AT; pr = Part('PylonR', (IX, IS, WZ(IX)))
    pylon(pr, IX, 8.35, 10.05, -.53, -.040, .064)
    for e in (1, -1):
        xx = IX + e * (RD - .068 - .030)
        pr.loft([[(xx - .030, q, RZ - h), (xx + .030, q, RZ - h), (xx + .030, q, RZ + h), (xx - .030, q, RZ + h)] for q, h in ((8.00, .012), (8.14, .038), (10.35, .038), (10.48, .015))], SKIN, True, True)
        for q in (8.85, 9.60): pr.box(*sorted((IX + e * .02, xx)), q, q + .22, RZ - .045, RZ + .045, SKIN)
    pr.spin((x, s, z), (x, s + 5.10, z), [(0, .012), (.012, .045), (.05, .115), (.12, .205), (.21, .275), (.31, .318), (.42, .335), (.60, .335), (.72, .300), (.84, .220), (.94, .110), (1, .015)], SKIN, 13)
    for w in (180, 0, -90):
        w = math.radians(w); plate(pr, [(x + q * cos(w), s + f, z + q * sin(w)) for q, f in ((.14, 4.20), (.04, 5.00), (.44, 5.06), (.44, 4.74))], (.014 * abs(sin(w)), 0, .014 * abs(cos(w))), SKIN)
    P['PylonR'], P['PylonL'] = pr, pr.mirror('PylonL')
    x, s, z = POD_AT; po = Part('PodR', (OX, OS, WZ(OX)))
    pylon(po, OX, 9.42, 10.62, -.335, -.095, .050)
    po.spin((x, s, z), (x, s + 3.35, z), [(0, .030), (.006, .070), (.03, .115), (.08, .160), (.16, .180), (.70, .180), (.84, .165), (.95, .125), (.99, .085), (1, .050)], SKIN, 12)
    for w in (45, 135, 225, 315):
        w = math.radians(w); po.add([(x + q * cos(w) + e * .006 * sin(w), s + f, z + q * sin(w) - e * .006 * cos(w)) for e in (1, -1) for q, f in ((.15, 2.82), (.12, 3.20), (.29, 3.24), (.29, 3.04))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6)], SKIN)
    P['PodR'], P['PodL'] = po, po.mirror('PodL')

    # ---- tail planes ----
    sr = Part('StabR', (SX, SS, SZ))
    surface(sr, [(x, SL(x), ST(x)) for x in (1.12, 1.5, 2.0, 2.5, 3.0, 3.22)] + [(3.33, SL(3.33) + .06, ST(3.33)), (STIP, SL(STIP) + .22, ST(STIP) - .02)], [0] * 8, [1] * 8, stab_at, .0175)
    sr.tube((.9, SS, SZ), (1.2, SS, SZ - .01), .055, .055, STEEL, 8)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(x, s + HS, z + C0Z) for x, s, z in ((-.090, 4.02, 1.13), (.090, 4.02, 1.13), (.078, 4.11, 1.30), (-.078, 4.11, 1.30))]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    tub_ = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    sill = lambda s: half(s, True, table(CANOPY, s)[0] - .02)
    T = [(s, w, z + C0Z, sill(s) - .02) for s, w, z in ((2.82, .22, .55), (3.19, .30, .44), (3.74, .355, .42), (4.44, .365, .45), (5.14, .37, .48), (5.84, .365, .52))]
    c.loft([tub_(*q) for q in T], COCKPIT, closed=False)
    c.add(tub_(*T[-1]), [(3, 2, 1, 0)], COCKPIT); c.add(tub_(*T[0]), [(0, 1, 2, 3)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = [[(e * line([(a[0], a[1]) for a in T], s), s, line([(a[0], a[3]) for a in T], s)), (e * (table(CANOPY, s)[0] - .012), s, half(s, True, table(CANOPY, s)[0]) + .035)] for s in (2.84, 3.1, 3.4, 3.74, 4.1, 4.44, 4.8, 5.14, 5.5, 5.84)]
        c.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    hood = lambda rows, d=C0S: c.loft([[(x, s + d, z + C0Z) for x, z in ((-w, h - .10), (-w, h * .985), (-w * .55, h + .04), (w * .55, h + .04), (w, h * .985), (w, h - .10))] for s, w, h in rows], DARK, True, True)
    hood(((3.56, .13, .93), (3.70, .215, 1.03), (3.88, .265, 1.10)), HS)
    hood(((5.12, .24, 1.19), (5.25, .285, 1.25), (5.32, .285, 1.25)))
    c.box(-.10, .10, 3.86 + HS, 4.08 + HS, 1.08 + C0Z, 1.145 + C0Z, DARK, .8, .05)
    for x in (-.098, .086): c.box(x, x + .012, 4.02 + HS, 4.12 + HS, 1.13 + C0Z, 1.285 + C0Z, DARK, 1, .06)
    for ds, dz in CREW: g18.crew(c, ds, dz)
    c.box(-.30, .30, 5.80, 5.87, -.45, .30, DARK)
    for s, x, z in ((3.40, .22, .27), (3.40, -.22, .27), (3.40, 0, .32), (4.80, .20, .52), (4.80, -.20, .52)): c.box(x - .055, x + .055, s, s + .02, z - .022, z + .022, METAL)      # mirrors
    P['Cockpit'] = c

    # ---- nozzles: 14 wide petals in front, narrow behind, as on the RB199 ----
    z = Part('NozzleR', (EX, ES, EZ)); Q, k = 14, NK
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.05, 1, 0), (.07, 0, .2), (.30, -.10, .8), (.52, -.14, 1), (.75, -.10, .8), (.98, 0, .2)):
                a = 2 * pi * (i + t) / Q; w = (q - gap * g_) * k
                out.append((EX + w * cos(a), ES + (s + saw * e - 13.0) * NL, EZ + w * sin(a)))
        return out
    z.loft([noz(12.97, .610), noz(13.09, .628), noz(13.105, .622), noz(13.11, .600), noz(13.14, .596, .012), noz(13.38, .598, .016), noz(13.395, .612, .016), noz(13.45, .610, .018), noz(13.46, .590, .020),
            noz(13.62, .584, .022), noz(13.85, .568, .022), noz(13.86, .576, .022), noz(13.90, .573, .022), noz(13.91, .560, .022), noz(14.08, .540, .022), noz(14.22, .520, .020, .02), noz(14.26, .512, .016, .03)], METAL)
    z.loft([noz(14.26, .512, .016, .03), noz(14.26, .496, .010, .03), noz(14.0, .520, .010), noz(13.75, .536, .010), noz(13.45, .53, .006), noz(13.25, .51)], HOT)
    z.loft([noz(13.25, .51), noz(13.22, .30), noz(13.05, .10)], HOT, False, True)
    at = lambda q, a, s: (EX + q * k * cos(a), ES + (s - 13.0) * NL, EZ + q * k * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.12, a, 13.24), at(.48, a, 13.30), .010, .010, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.27, .40): z.loft([circ(13.40, q), circ(13.36, q - .025), circ(13.36, q + .025), circ(13.40, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- 4 rockets, 4 bombs ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); g4.KIND[kind](p, x * e, s, zz); P[p.name] = p
    i = 0
    for x, s in BOMBS:
        for e in (1, -1): i += 1; p = Part(f'Bomb{i}', (x * e, s + 1.1, BZ)); g18.bomb(p, x * e, s, BZ); P[p.name] = p

    # ---- landing gear: two small wheels in front, one big wheel on each main leg ----
    NS, w0, ztop = 3.98, G + .255, -1.22
    ng = Part('GearNose', (0, 3.90, ztop))
    for e in (1, -1):
        wheel(ng, (e * .175, NS, w0), .255, .150)
        ng.tube((e * .20, 4.62, -1.25), (e * .05, 3.95, -1.72), .024, .024, WHITE, 7); ng.tube((e * .05, 3.86, -1.25), (e * .055, 3.92, -2.0), .008, .008, DARK, 3)
        ng.box(*sorted((e * .055, e * .135)), 3.80, 3.86, -1.60, -1.50, STEEL); ng.spin((e * .095, 3.79, -1.55), (e * .095, 3.83, -1.55), [(0, .046), (1, .030)], LIGHT, 9)
    ng.tube((0, 3.90, ztop + .06), (0, 3.93, -1.82), .072, .066, WHITE, 11); ng.tube((0, 3.93, -1.78), (0, NS - .02, w0 + .02), .046, .046, STEEL, 9)
    ng.tube((-.265, NS, w0), (.265, NS, w0), .030, .030, STEEL, 8); ng.ball((0, NS - .01, w0), (.060, .070, .070), WHITE, 7, 4)
    for q in (-1.36, -1.66, -1.76): ng.spin((0, 3.905, q), (0, 3.907, q - .045), [(0, .083), (1, .083)], STEEL, 10)
    for a, c_ in (((0, 3.97, -1.80), (0, 4.17, -1.93)), ((0, 4.17, -1.93), (0, 4.02, -2.11))): ng.tube(a, c_, .024, .018, STEEL, 5)
    P['GearNose'] = ng
    MS, wr_, MX = 9.19, .390, 1.550; w1 = G + wr_
    mg = Part('GearMainR', (1.00, 9.12, -1.02)); u, v, hub = (1.00, 9.12, -.98), (1.215, 9.16, -1.70), (1.285, MS, w1)
    wheel(mg, (MX, MS, w1), wr_, .27)
    mg.tube(u, v, .092, .084, WHITE, 12); mg.tube((1.205, 9.158, -1.66), hub, .060, .060, STEEL, 10); mg.ball(hub, (.085, .095, .095), WHITE, 7, 4)
    mg.tube((1.265, MS, w1), (MX + .02, MS, w1), .050, .050, STEEL, 8)
    mg.tube((.96, 10.0, -1.05), (1.19, 9.22, -1.58), .042, .040, WHITE, 8); mg.tube((.80, 9.10, -1.15), (1.14, 9.14, -1.50), .036, .036, WHITE, 7); mg.tube((.98, 8.45, -1.18), (1.16, 9.06, -1.50), .026, .026, STEEL, 6)
    for q in (.45, .72, .95): p0 = [i_ + (j - i_) * q for i_, j in zip(u, v)]; p1 = [i_ + (j - i_) * (q + .06) for i_, j in zip(u, v)]; mg.spin(p0, p1, [(0, .103), (1, .103)], STEEL, 10)
    for a, c_ in (((1.215, 9.25, -1.66), (1.25, 9.47, -1.83)), ((1.25, 9.47, -1.83), (1.285, 9.26, w1 + .04))): mg.tube(a, c_, .028, .022, STEEL, 6)
    mg.spin((MX - .09, MS, w1), (MX - .16, MS, w1), [(0, .20), (.5, .215), (1, .19)], DARK, 12)
    for q in range(8): a = pi * q / 4; c_ = (MS + .115 * cos(a), w1 + .115 * sin(a)); mg.tube((MX + .062, *c_), (MX + .087, *c_), .013, .013, STEEL, 3)
    mg.tube((1.02, 9.02, -1.05), (1.20, 9.06, -1.72), .010, .010, DARK, 3); mg.tube((1.20, 9.06, -1.72), (1.36, 9.14, w1 + .08), .010, .010, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.25, 4.4, -1.34)); plate(dn, [(.255, 3.72, -1.335), (.255, 5.05, -1.33), (.335, 4.98, -1.70), (.335, 3.80, -1.70)], (.018, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (1.17, 9.0, -1.10))
    plate(dm, [(1.165, 8.15, -1.12), (1.150, 9.95, -1.06), (1.50, 9.86, -1.33), (1.50, 8.25, -1.38)], (.012, 0, .016), SKIN)      # opens outwards above the wheel
    plate(dm, [(.76, 8.15, -1.25), (.76, 8.98, -1.23), (.70, 8.92, -1.62), (.70, 8.22, -1.64)], (.018, 0, 0), SKIN)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # ---- dark wells ----
    w = Part('GearWells')
    def well(x0, x1, s0, s1, f, e=1, m=8):
        q = [[(e * (x0 + (x1 - x0) * i / 4), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 4) - .007) for i in range(5)] for j in range(m + 1)]
        w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.25, .25, 3.68, 5.05, lambda s, x: half(s, False, abs(x)))
    for e in (1, -1): well(.77, 1.12, 8.15, 9.95, low, e, 12)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}
    print(len(P), t, sum(t.values()))
    for d in (25, 45, 67): print(d, 'span', round(2 * max(swept(v, d)[0] for v in P['WingR'].v), 2), 'tank', swept((IX, IS, 0), d)[:2], 'pod', swept((OX, OS, 0), d)[:2])
