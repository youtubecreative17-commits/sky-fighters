"""Shape of the Harrier II in metres, after the reference sheet of 26 Dec and, where the sheet is wrong, the real jet: x = right wing,
s = distance back from the nose tip, z = up (0 = wing root). Places were measured on the drawing av8b_schem_01.jpg and the photos of
aerospaceweb.org (14.12 m long, span 9.25 m). Tools come from the F-16, pilot and bomb from the F/A-18; build.py makes the meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, missile, wheel, plate, bomb = g18.Part, g18.table, g18.surface, g18.missile, g18.wheel, g18.plate, g18.bomb
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP, BOMB, BAND = range(19)
EX = EZ = 0                           # (the paint tools of the F/A-18 ask for them)
G = -2.30                             # the ground under the wheels
cos, pi = math.cos, math.pi
sin = lambda a: 0.0 if abs(a - pi) < 1e-9 else math.sin(a)
pw = lambda v, n: math.copysign(abs(v)**n, v)


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage: s, half width, top, widest, bottom ----
BODY = [
    (.00, .040, -1.050, -1.09, -1.130), (.03, .098, -.990, -1.088, -1.185), (.10, .168, -.925, -1.08, -1.245), (.28, .262, -.830, -1.06, -1.318), (.60, .352, -.715, -1.02, -1.385), (1.00, .415, -.605, -.96, -1.432),
    (1.40, .447, -.505, -.87, -1.462), (2.00, .460, -.450, -.74, -1.490), (2.50, .463, -.400, -.65, -1.505), (3.00, .465, -.235, -.58, -1.510), (3.50, .468, .020, -.50, -1.510), (3.95, .472, .172, -.42, -1.510),
    (4.60, .500, .190, -.40, -1.505), (5.60, .560, .196, -.40, -1.500), (6.90, .620, .196, -.42, -1.490), (7.90, .655, .194, -.44, -1.455), (8.90, .640, .190, -.42, -1.345), (10.0, .565, .185, -.36, -1.190),
    (10.8, .480, .180, -.31, -1.050), (11.8, .365, .176, -.23, -.840), (12.6, .268, .172, -.13, -.570), (13.2, .198, .170, -.03, -.290), (13.6, .165, .168, .02, -.150), (13.98, .152, .158, .02, -.125), (14.08, .115, .115, .02, -.085), (14.12, .050, .060, .02, -.030)]
NR = 50


def expo(s, up):
    return table([(0, 2.0), (1.0, 2.1), (2.0, 2.6), (3.7, 2.6), (5.0, 2.7), (9.0, 2.5), (11, 2.2), (13, 2.0)], s)[0] if up else table([(0, 2.0), (1.0, 2.2), (3.0, 2.6), (8.5, 2.7), (10.5, 2.3), (12.5, 2.0)], s)[0]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s); n = expo(s, up); q = max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + (zt - ze) * q if up else ze - (ze - zb) * q


def ring(s):
    b, zt, ze, zb = table(BODY, s); out = []
    for i in range(NR):
        a = pi / 2 - 2 * pi * i / NR; up = sin(a) >= -1e-9; n = expo(s, up)
        out.append((b * pw(cos(a), 2 / n), s, ze + ((zt - ze) if up else (ze - zb)) * pw(sin(a), 2 / n)))
    return out


# ---- cheeks: half round intake, widest at the fan, narrow behind the front nozzles.  s, inner x, outer x, top, bottom, roundness ----
T0 = 3.42
POD = [
    (T0, .300, 1.060, -.040, -1.285, 2.15), (3.70, .270, 1.140, .025, -1.385, 2.18), (4.10, .235, 1.195, .078, -1.470, 2.22), (4.60, .210, 1.212, .110, -1.495, 2.30), (5.00, .180, 1.190, .125, -1.500, 2.40), (5.40, .150, 1.090, .128, -1.500, 2.50),
    (6.00, .120, .985, .120, -1.485, 2.60), (6.80, .100, .925, .100, -1.460, 2.60), (7.50, .100, .840, .070, -1.420, 2.55), (8.20, .100, .735, .030, -1.350, 2.45), (9.00, .100, .600, -.030, -1.240, 2.35)]
NT = 40


def pod(s, inset=0.0, at=None, k=1.0):
    x0, x1, zt, zb, n = table(POD, s); cx, cz, w, h = (x0 + x1) / 2, (zt + zb) / 2, ((x1 - x0) / 2 - inset) * k, ((zt - zb) / 2 - inset) * k
    return [(cx + w * pw(cos(a), 2 / n), s if at is None else at, cz + h * pw(sin(a), 2 / n)) for a in (pi / 2 - 2 * pi * i / NT for i in range(NT))]


RAKE = .13
def raked(r, k=1.0): return [(x, s + k * RAKE * (-.04 - z) / 1.31, z) for x, s, z in r]      # the lower lip stands a little behind
def blend(s): return max(0, 1 - (s - T0) / 1.6)


def pod_side(s, z):
    x0, x1, zt, zb, n = table(POD, s); return (x0 + x1) / 2 + (x1 - x0) / 2 * max(0, 1 - min(1, abs(z - (zt + zb) / 2) / ((zt - zb) / 2))**n)**(1 / n)


def pod_edge(s, x, up):
    x0, x1, zt, zb, n = table(POD, s); return (zt + zb) / 2 + (1 if up else -1) * (zt - zb) / 2 * max(0, 1 - min(1, abs(x - (x0 + x1) / 2) / ((x1 - x0) / 2))**n)**(1 / n)


# ---- the four nozzles that turn: name, start of the elbow (x, s, z), radius of the bearing, half width and half height of the mouth, how far it reaches back ----
VEC = {'VectorF': (.950, 5.62, -.730, .290, .172, .272, .42), 'VectorB': (.775, 7.48, -.790, .285, .188, .250, .36)}
BEND = .215


def vector(name):
    """an elbow: out of the side of the jet, then straight back; turns about the bearing (axis = x)"""
    x0, s0, z0, r, a1, b1, L = VEC[name]; hot = name == 'VectorB'; M = METAL if hot else WHITE; p = Part(name + 'R', (x0, s0, z0)); n = 36
    def sec(t, ext=0.0, k=0.0, at=0.0):
        """ring at angle t of the elbow; k = thinner by this, ext = further back"""
        q = t / (pi / 2); a, b, e = r + (a1 - r) * q, r + (b1 - r) * q, 2.0 + (1.6 if not hot else .5) * q
        cx, cs = x0 + BEND * math.sin(t) + at, s0 + BEND * (1 - math.cos(t)) + ext; out = []
        for i in range(n):
            w = 2 * pi * i / n; u, v = (a - k) * pw(cos(w), 2 / e), (b - k) * pw(math.sin(w), 2 / e)
            out.append((cx - math.sin(t) * u, cs + math.cos(t) * u, z0 + v))
        return out
    bow = [sec(pi / 2 * q / 7) for q in range(8)]
    p.loft([sec(0, 0, .02, -.16), sec(0, 0, 0, -.16)] + bow + [sec(pi / 2, L * .45), sec(pi / 2, L * .46, -.008), sec(pi / 2, L * .56, -.008), sec(pi / 2, L * .57), sec(pi / 2, L)], M, True)
    p.loft([sec(pi / 2, L), sec(pi / 2, L + .004, .016), sec(pi / 2, L * .5, .022), sec(pi / 2, .0, .030)], HOT if hot else METAL); p.loft([sec(pi / 2, .0, .030), sec(pi / 2, -.02, .10)], DARK, False, True)
    for i in range(8):          # bolts of the bearing
        w = 2 * pi * i / 8 + .3; c = (x0 + .015, s0 + (r + .004) * cos(w), z0 + (r + .004) * math.sin(w)); p.tube((c[0] - .05, c[1], c[2]), (c[0] + .02, c[1], c[2]), .017, .017, STEEL, 3)
    cx = x0 + BEND; e = s0 + BEND + L          # guide vanes in the mouth
    for q in (-.33, .33):
        z = z0 + b1 * q; p.loft([[(cx - a1 + .012, s, z - t), (cx + a1 - .012, s, z - t), (cx + a1 - .012, s, z + t), (cx - a1 + .012, s, z + t)] for s, t in ((e - L * .85, .004), (e - L * .5, .012), (e - .03, .004))], STEEL, True, True)
    p.loft([[(cx - t, s, z0 - b1 + .012), (cx + t, s, z0 - b1 + .012), (cx + t, s, z0 + b1 - .012), (cx - t, s, z0 + b1 - .012)] for s, t in ((e - L * .85, .004), (e - L * .5, .010), (e - .05, .004))], STEEL, True, True)
    return p


# ---- wing: on top of the fuselage, hangs by 11 degrees ----
XR, SPAN = .60, 4.63
def LE(x): return 5.85 + .706 * (x - 1.20)
def TE(x): return 8.94 + .21 * max(0, x - 2.70)
HINGE = lambda x: 7.72 + .305 * (x - .90)
def WZ(x): return .010 - .190 * max(0, x - XR) if x > XR + .25 else .010 - .190 * max(0, x - XR + .25)**2 / 1.0
WT = .0475
F0, F1, F2, F3 = .93, 2.515, 2.785, 4.30      # flap, aileron
put_w = lambda x, s, h: (x, s, WZ(x) + h)


def wing(part, flap, ail):
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(0), full(.30), full(.60), full(F0 - .012)], [0] * 4, [1] * 4, put_w, WT)
    a = [full(x) for x in (F0 - .012, 1.2, 1.7, 2.1, F1 + .010)]; surface(part, a, [0] * 5, [cut(q) for q in a], put_w, WT)
    a = [full(x) for x in (F1 + .010, 2.70, F2 - .010)]; surface(part, a, [0] * 3, [1] * 3, put_w, WT)
    a = [full(x) for x in (F2 - .010, 3.3, 3.8, F3 + .012)]; surface(part, a, [0] * 4, [cut(q) for q in a], put_w, WT)
    surface(part, [full(F3 + .012), full(4.42), (4.53, LE(4.53) + .035, TE(4.53) - .005), (4.60, LE(4.60) + .14, TE(4.60) - .03), (SPAN, LE(SPAN) + .32, TE(SPAN) - .10)], [0] * 5, [1] * 5, put_w, WT)
    for p, xs in ((flap, (F0, 1.2, 1.7, 2.1, F1)), (ail, (F2, 3.3, 3.8, F3))):
        a = [full(x) for x in xs]; surface(p, a, [cut(q) + .007 for q in a], [1] * len(a), put_w, WT)


def wing_low(x, s):
    ch = TE(x) - LE(x); return WZ(x) - g18.g16.shape(min(1, max(0, (s - LE(x)) / ch))) * WT * ch


# ---- fin: one; h = z ----
up_fin = lambda h, s, t: (t, s, h)
FH = 1.90
FLE = lambda h: 11.53 + 1.09 * (h - .50)
FTE = lambda h: 13.40 + .095 * (h - .17)
RH = lambda h: 12.90 + .20 * (h - .25)
RUD0, RUD1 = .235, 1.56
FT = .034

# ---- tail plane: turns as a whole, hangs by 15 degrees ----
SX, SZ, RISE = .24, .000, math.radians(-15)
SL = lambda x: 11.80 + .66 * (x - .37)
ST = lambda x: 13.16 + .18 * (x - .30)
SPIV = 12.72
STIP = 2.16
stab_at = lambda x, s, h: (SX + (x - SX) * cos(RISE) - h * math.sin(RISE), s, SZ + (x - SX) * math.sin(RISE) + h * cos(RISE))

# ---- canopy: a big bubble ----
CANOPY = [(1.36, .05, -.495), (1.43, .150, -.435), (1.56, .245, -.330), (1.78, .335, -.140), (2.05, .395, .080), (2.35, .432, .285), (2.65, .450, .425), (2.95, .456, .500), (3.20, .455, .510), (3.45, .443, .465), (3.65, .418, .385), (3.82, .378, .290), (3.95, .325, .205)]
CS = [1.36, 1.39, 1.43, 1.49, 1.56, 1.65] + [1.78 + .1085 * i for i in range(21)]; CS[-1] = 3.95
S0 = 3.95
CAN0 = half(S0, True, .325) - .012
BOW = 2.40


def canopy_ring(s, grow=0.0, n=26):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow; zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .10 * sin(a)**3), s, zb + (top - zb) * sin(a)**.86))(pi * k / n)) for k in range(n + 1)]


DS, DZ = -1.42, -.80          # the pilot of the F-16 moved to here

# ---- pods with the gun below the fuselage ----
GX = .385
GUN = [(4.58, .020, -1.47, -1.50), (4.64, .085, -1.44, -1.60), (4.80, .125, -1.42, -1.70), (5.10, .152, -1.40, -1.82), (5.50, .162, -1.40, -1.90), (7.10, .160, -1.38, -1.885), (7.34, .145, -1.36, -1.80), (7.46, .110, -1.36, -1.62)]


def gun_ring(s, x=GX, inset=0.0):
    w, zt, zb = table(GUN, s); return [(x + (w - inset) * pw(cos(a), .62), s, (zt + zb) / 2 + ((zt - zb) / 2 - inset) * pw(sin(a), .62)) for a in (pi / 2 - 2 * pi * i / 18 for i in range(18))]


# ---- wheels at the wings: fairing at x OX ----
OX, OS = 2.65, 9.30
OZ = lambda s: WZ(OX) - .055 - .035 * max(0, s - 8.6)
SIDE = [(7.02, .010, .010), (7.10, .045, .050), (7.35, .085, .105), (7.90, .105, .150), (8.70, .110, .160), (9.30, .105, .135), (9.66, .085, .095), (9.80, .062, .062)]

# ---- load.  pylons: x, front, depth below the wing ----
PY = {1: (1.92, 6.02, .36), 2: (3.33, 7.06, .30), 3: (4.02, 7.62, .22)}
def under(k): x, s, d = PY[k]; return wing_low(x, HINGE(x) - .75) - d + .04
BOMB_AT = (PY[1][0], 6.10, under(1) - .195)
#        x, nose, z, length, radius, kind; fired in this order from both sides
ROCKETS = [(PY[3][0], 6.42, under(3) - .125, 2.75, .066, 'heat'), (PY[2][0], 6.15, under(2) - .215, 2.45, .150, 'ground')]


def ground_rocket(p, x, s, z, L, r):
    """thick and short: glass seeker, long low wings, fins at the back"""
    p.ball((x, s + .10, z), (.098, .10, .098), VISOR, 10, 5)
    p.spin((x, s + .075, z), (x, s + L, z), [(0, .100), (.012, .112), (.050, .128), (.10, .145), (.145, r), (.96, r), (1, .128)], WHITE, 14)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), .085, .080, DARK, 8)
    for q in range(4):
        w = pi / 4 + q * pi / 2; d = (cos(w), sin(w)); t = .009; n = (-d[1] * t, d[0] * t)
        for f in (((.14, .98), (.14, 2.06), (.335, 2.06), (.335, 1.88)), ((.14, 2.12), (.14, 2.38), (.325, 2.38), (.325, 2.17))):
            v = [(x + d[0] * rr + n[0] * e, s + ss, z + d[1] * rr + n[1] * e) for e in (1, -1) for rr, ss in f]
            p.add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6)], WHITE)


def build():
    P = {}
    b = Part('Body')
    ss = [0, .03, .06, .10, .18, .28, .42, .60, .80, 1.0, 1.2, 1.40, 1.56, 1.72, 1.95, 2.2, 2.5, 2.75, 3.0, 3.25, 3.5, 3.7, 3.84, S0, 4.2, 4.6, 5.1, 5.6, 6.2, 6.9, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.4, 10.8, 11.3, 11.8, 12.2, 12.6, 12.9, 13.2, 13.4, 13.6, 13.8, 13.98, 14.04, 14.08, 14.12]
    c0, c1 = ss.index(1.72), ss.index(3.84)
    b.loft([ring(s) for s in ss], SKIN, True, True, skip=lambda i, k: c0 <= i < c1 and (k < 6 or k >= NR - 6))

    r = Part('r')
    # ---- cheek with the round lip of the intake ----
    st = [3.50, 3.60, 3.75, 3.95, 4.2, 4.5, 4.8, 5.1, 5.35, 5.6, 5.9, 6.3, 6.8, 7.2, 7.6, 8.0, 8.4, 8.7, 9.0]
    lip = [raked(pod(T0, i, T0 + a)) for i, a in ((.120, .110), (.106, .040), (.082, -.012), (.052, -.036), (.024, -.026), (.006, .012))]
    r.loft(lip + [raked(pod(s), blend(s)) for s in st], SKIN)
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    r.loft([raked(pod(T0, .123, T0 + .108)), *(raked(pod(s, q), blend(s)) for s, q in ((3.75, .150), (4.05, .175), (4.35, .205), (4.62, .245)))][::-1], INTAKE, True)
    for i in range(13):         # blades of the big fan, turned round the middle of the jet
        w = math.radians(-66 + 11 * i); d = (cos(w), math.sin(w)); q = .98
        x0, x1, zt, zb, n = table(POD, 4.55); X, Z, A, B = (x0 + x1) / 2, (zt + zb) / 2, (x1 - x0) / 2 - .19, (zt - zb) / 2 - .19
        while (abs((q * d[0] - X) / A))**n + (abs((-.69 + q * d[1] - Z) / B))**n > 1 and q > .3: q -= .01
        t = (-d[1] * .070, d[0] * .070)
        f, h = ([(d[0] * rr + e * t[0] * k, 4.54 + e * .035 + y, -.69 + d[1] * rr + e * t[1] * k) for rr, k in ((.40, .7), (q, 1.15)) for e in (-1, 1)] for y in (0, .010))
        r.add(f + h, [(0, 1, 3, 2), (6, 7, 5, 4), (0, 2, 6, 4), (3, 1, 5, 7), (2, 3, 7, 6), (1, 0, 4, 5)], STEEL)
    # ---- fairing before the front nozzle, rings of the bearings ----
    x0, s0, z0, q = VEC['VectorF'][:4]
    def cheek(s, X, h): return [(x, s, z0 + z) for x, z in ((.80 + (X - .80) * pw(cos(a), .55), h * pw(sin(a), .72)) for a in (pi / 2 - pi * i / 14 for i in range(15)))]
    r.loft([[(.70, s, z0 + h)] + cheek(s, X, h) + [(.70, s, z0 - h)] for s, X, h in ((4.32, 1.17, .10), (4.40, 1.225, .185), (4.55, 1.275, .245), (4.80, 1.315, .283), (5.10, 1.33, .300), (5.30, 1.33, .302), (5.302, 1.30, .285), (5.22, 1.20, .27))], SKIN, True, True)
    for nm, w, dx in (('VectorF', .045, .025), ('VectorB', .040, .02)):
        x0, s0, z0, q = VEC[nm][:4]; r.tube((x0 - .30, s0, z0), (x0 - dx, s0, z0), q + w, q + w * .6, SKIN if nm == 'VectorF' else STEEL, 16)
    # shield that keeps the hot gas off the skin behind the rear nozzle
    q = [[(pod_side(s, z) + .012, s, z) for z in [-1.13 + .075 * i for i in range(10)]] for s in (7.76, 8.0, 8.25, 8.5, 8.75, 8.98)]
    q = [[(max(x, table(BODY, s)[0] * (1 - abs((z - table(BODY, s)[2]) / (table(BODY, s)[2] - table(BODY, s)[3]))**expo(s, False))**(1 / expo(s, False)) + .012 if z < table(BODY, s)[2] else x), s, z) for x, s, z in k] for k in q]
    r.loft([k + [(x - .03, s, z) for x, s, z in reversed(k)] for k in q], METAL, True, True)

    # ---- wing, strake at its root, wheel fairing, pylons ----
    hinge = lambda x0, x1: ((x0 + x1) / 2, HINGE((x0 + x1) / 2), WZ((x0 + x1) / 2))
    fl, al = Part('FlaperonR', hinge(F0, F1)), Part('AileronR', hinge(F2, F3)); wing(r, fl, al)
    surface(r, [(.70, 4.72, 6.9), (.95, 4.92, 6.9), (1.12, 5.20, 6.95), (1.25, 5.55, 7.0), (1.335, 5.92, 7.0)], [0] * 5, [1] * 5, lambda x, s, h: (x, s, WZ(x) + .012 + h), .013)
    fence = lambda x, s0, s1, h: plate(r, [(x - .008, s0, WZ(x) + .02), (x - .008, s1, WZ(x) + .10), (x - .008, s1 - .02, WZ(x) + .115 + h), (x - .008, s0 + .22, WZ(x) + .09 + h)], (.016, 0, 0), SKIN)
    fence(3.02, LE(3.02) - .03, LE(3.02) + .62, .055)
    r.loft([[(OX + w * pw(cos(a), .8), s, OZ(s) - .02 + h * pw(sin(a), .8)) for a in (pi / 2 - 2 * pi * i / 16 for i in range(16))] for s, w, h in SIDE], SKIN, True, True)
    for k, (x, s, d) in PY.items():
        sm = HINGE(x) - .75; zl = wing_low(x, sm); z1 = zl - d + .06; zu = WZ(x) - .012; w0 = (.062, .055, .042)[k - 1]
        rows = [(s, .010, z1 + .03, z1 + .19), (s + .05, w0 * .6, z1 + .005, z1 + .215), (s + .24, w0 * .95, z1, min(zu, z1 + .27)), (LE(x) + .12, w0, z1, zu), (sm, w0, z1, zu), (HINGE(x) - .20, w0 * .7, z1 + .03, zu), (HINGE(x) - .03, .010, z1 + .13, zu)]
        r.loft([[(x - w, q, a), (x + w, q, a), (x + w, q, c), (x - w, q, c)] for q, w, a, c in rows], SKIN, True, True)
        r.box(x - w0 * 1.15, x + w0 * 1.15, s + .32, HINGE(x) - .28, z1 - .055, z1 + .005, SKIN, .9, .05)
    x, s, z = ROCKETS[0][0], ROCKETS[0][1], under(3); r.box(x - .032, x + .032, s + .75, s + 2.35, z - .085, z - .02, SKIN, 1, .10)
    r.box(PY[2][0] - .050, PY[2][0] + .050, 6.95, 8.15, under(2) - .085, under(2) - .02, SKIN, 1, .10)
    for x in (1.35, 2.15): r.spin((x, HINGE(x) - .28, wing_low(x, HINGE(x) - .15) + .015), (x, HINGE(x) + .62, WZ(x) - .045), [(0, .008), (.3, .050), (.7, .045), (1, .008)], SKIN, 6)      # hinges of the big flap
    for x in (3.1, 3.95): r.spin((x, HINGE(x) - .14, wing_low(x, HINGE(x)) + .008), (x, HINGE(x) + .30, WZ(x) - .035), [(0, .006), (.35, .028), (.7, .028), (1, .006)], SKIN, 5)
    # air jet at the wing tip that keeps the jet level in the hover, lamp, wicks
    x = 4.44; r.loft([[(x + w * pw(cos(a), .7), s, WZ(x) - .02 + h * pw(sin(a), .7)) for a in (pi / 2 - 2 * pi * i / 12 for i in range(12))] for s, w, h in ((LE(x) + .30, .01, .01), (LE(x) + .50, .06, .055), (TE(x) - .22, .07, .062), (TE(x) + .05, .055, .045), (TE(x) + .10, .03, .025))], SKIN, True, True)
    r.box(x - .045, x + .045, TE(x) - .30, TE(x) - .08, WZ(x) - .096, WZ(x) - .070, DARK)
    r.spin((4.555, LE(4.555) + .06, WZ(4.555)), (4.56, LE(4.555) + .24, WZ(4.555)), [(0, .010), (.35, .032), (.75, .032), (1, .01)], LIGHT, 6)
    for x in (3.2, 3.7, 4.2): r.tube((x, TE(x) - .01, WZ(x)), (x, TE(x) + .13, WZ(x) - .01), .006, .003, DARK, 3)
    # ---- pods below the fuselage; the left one holds the gun (below) ----
    r.loft([gun_ring(s) for s in (4.58, 4.64, 4.72, 4.80, 4.95, 5.10, 5.30, 5.50, 6.3, 7.10, 7.24, 7.34, 7.42, 7.46)], SKIN, True, True)
    b.join(r); b.join(r.mirror('l'))

    # ---- fin with rudder ----
    full = lambda h: (h, FLE(h), FTE(h)); cut = lambda h: (RH(h) - FLE(h)) / (FTE(h) - FLE(h)); hs = (RUD0 - .010, .6, 1.0, 1.3, RUD1 + .012)
    surface(b, [full(.08), full(RUD0 - .010)], [0] * 2, [1] * 2, up_fin, FT)
    surface(b, [full(h) for h in hs], [0] * 5, [cut(h) for h in hs], up_fin, FT)
    surface(b, [full(RUD1 + .012), full(1.68), (1.78, FLE(1.78) + .015, FTE(1.78)), (1.86, FLE(1.86) + .07, FTE(1.86)), (FH, FLE(FH) + .20, FTE(FH) - .02)], [0] * 5, [1] * 5, up_fin, FT)
    rud = Part('Rudder', (0, RH(RUD0), RUD0)); hs = (RUD0, .6, 1.0, 1.3, RUD1); surface(rud, [full(h) for h in hs], [cut(h) + .009 for h in hs], [1] * 5, up_fin, FT); P['Rudder'] = rud
    # foot of the fin: starts as a small intake for cooling air and swings up into the front edge
    ridge = []
    for s, w, z in ((10.42, .085, .330), (10.62, .088, .338), (10.90, .078, .350), (11.15, .066, .385), (11.38, .056, .455), (11.58, .050, .580), (11.75, .045, .745), (11.90, .02, .84)): ridge.append([(w * 1.5, s, .10), (w, s, .10 + (z - .10) * .75), (w * .55, s, z), (-w * .55, s, z), (-w, s, .10 + (z - .10) * .75), (-w * 1.5, s, .10)])
    b.loft(ridge, SKIN, False, True)
    q = [(x * .82, 10.43, .14 + (z - .10) * .82) for x, s, z in ridge[0]]; b.loft([[(x, 10.421, z) for x, s, z in ridge[0]], q], SKIN); b.loft([[(x, 10.424, z) for x, s, z in q], [(x, 10.44, z) for x, s, z in q]], DARK, True, True)
    b.spin((0, 13.15, 1.70), (0, 13.66, 1.70), [(0, .02), (.3, .042), (.75, .042), (1, .02)], SKIN, 7); b.spin((0, 13.62, 1.70), (0, 13.70, 1.70), [(0, .034), (.6, .03), (1, .01)], LIGHT, 6)
    b.spin((0, 11.92, .86), (0, 11.30, .98), [(0, .026), (.55, .022), (.6, .012), (1, .005)], STEEL, 6)          # air probe at the fin
    # fin below the tail
    b.loft([[(-w, s, a), (w, s, a), (w * .6, s, c), (-w * .6, s, c)] for s, w, a, c in ((10.62, .008, -1.02, -1.09), (10.85, .030, -.95, -1.135), (11.6, .045, -.80, -1.165), (12.5, .040, -.55, -1.175), (12.98, .022, -.36, -1.165), (13.10, .008, -.30, -1.06))], SKIN, True, True)
    # air jets of the tail: side windows and the lower mouth; lamp at the very end
    for e in (1, -1):
        b.box(min(e * .138, e * .172), max(e * .138, e * .172), 13.62, 13.90, -.035, .085, DARK, 1, 0)
        for s in (13.62, 13.755, 13.89): b.box(min(e * .135, e * .180), max(e * .135, e * .180), s - .012, s + .012, -.05, .10, SKIN)
        b.loft([[(e * (w + .05 * k), s, z) for w, z, k in ((x, .06, 0), (x, .06, 1), (x, -.02, 1), (x, -.02, 0))][::e] for s, x in ((11.35, .37), (11.5, .36), (11.85, .32))], SKIN, True, True)
    b.box(-.06, .06, 13.66, 13.90, -.158, -.12, DARK); b.box(-.075, .075, .98, 1.16, -1.46, -1.40, DARK)
    b.spin((0, 14.08, .02), (0, 14.17, .02), [(0, .045), (.5, .040), (1, .015)], LIGHT, 7)

    # ---- frame of the canopy ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, _ = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, min(w + .040, table(BODY, s)[0] * .990))
            q = [(e * min(w + .042, table(BODY, s)[0] + .006), s, z2 - .025), (e * (w + .026), s, z + .012), (e * (w + .006), s, z + .044), (e * (w - .028), s, z + .044)]; rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, True, True)
    s0 = CANOPY[0][0]; zf = half(s0, True, .03)
    b.loft([[(.100, s0, zf - .02), (.078, s0, zf + .012), (.055, s0, zf + .044), (-.055, s0, zf + .044), (-.078, s0, zf + .012), (-.100, s0, zf - .02)],
            [(.04, s0 - .10, zf - .06), (.035, s0 - .10, zf - .055), (.03, s0 - .10, zf - .048), (-.03, s0 - .10, zf - .048), (-.035, s0 - .10, zf - .055), (-.04, s0 - .10, zf - .06)]], SKIN, True, True)
    for s, w in ((BOW, .062), (S0 - .085, .085)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.022)], canopy_ring(s, .012), canopy_ring(min(s + w, S0), .012), [(x, s + w, z) for x, _, z in canopy_ring(min(s + w, S0), -.022)], [(x, s, z) for x, _, z in canopy_ring(s, -.022)]], SKIN, closed=False)
    b.loft([[(x, s, z) for x, z in ((.30 * k, .06), (.24 * k, h * .8 + .03), (.10 * k, h), (-.10 * k, h), (-.24 * k, h * .8 + .03), (-.30 * k, .06))] for s, k, h in ((3.90, 1.0, .235), (4.05, .98, .238), (4.4, .85, .228), (4.9, .6, .200), (5.2, .3, .17))], SKIN, True, True)      # low hump behind the canopy

    # ---- small things ----
    # eye of the night sight on the nose: a hump with a round window; glass in the very tip
    b.loft([[(w * cos(a), s, z - .06 + (h + .06) * sin(a)) for a in (pi * i / 16 for i in range(17))] for s, w, h, z in ((lambda s, w, h: (s, w, h, half(s, True, 0) - .02))(*q) for q in ((.50, .070, .085), (.53, .096, .118), (.62, .108, .130), (.90, .112, .120), (1.12, .105, .075), (1.32, .08, .02)))], SKIN, True, True)
    z = half(.50, True, 0) + .015; b.spin((0, .492, z), (0, .52, z), [(0, .050), (.4, .058), (1, .058)], VISOR, 9)
    b.ball((0, .035, -1.09), (.062, .055, .062), VISOR, 9, 5)
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.15, z + h), (x - .012, s + L * .75, z + h)], (.024, 0, 0), SKIN)
    blade(0, 7.3, .17, .26, .22); blade(0, 9.45, .17, .09, .14); blade(0, 5.55, .17, .07, .16)
    low = lambda s: half(s, False, 0) + .02
    blade(0, 2.35, low(2.35), -.14, .16); blade(0, 9.75, low(9.75), -.13, .16)
    b.spin((-.40, 1.28, -.80), (-.52, 1.18, -.82), [(0, .022), (.6, .013), (1, .005)], STEEL, 6); b.spin((.40, 1.28, -.80), (.52, 1.18, -.82), [(0, .022), (.6, .013), (1, .005)], STEEL, 6)
    b.tube((0, .98, half(.98, True, 0) + .08), (0, .98, half(.98, True, 0) + .30), .007, .005, STEEL, 4); b.box(-.004, .004, .93, 1.10, half(.98, True, 0) + .28, half(.98, True, 0) + .305, STEEL)          # vane that shows the side wind
    for e in (1, -1):          # the back
        for s in (9.95, 10.35): b.box(min(e * .16, e * .32), max(e * .16, e * .32), s, s + .30, .13, half(s, True, .24) + .022, SKIN, .95, .03)          # flares against rockets
        b.spin((e * .30, 5.85, .15), (e * .30, 6.35, .16), [(0, .03), (.15, .055), (.7, .05), (1, .01)], SKIN, 6)
    # gun: five barrels in the left pod
    b.tube((-GX, 4.60, -1.545), (-GX, 4.95, -1.60), .060, .062, DARK, 8)
    for i in range(5):
        a = 2 * pi * i / 5; d = (.030 * cos(a), .030 * math.sin(a)); b.tube((-GX + d[0], 4.42, -1.525 + d[1]), (-GX + d[0], 4.80, -1.56 + d[1]), .013, .013, STEEL, 4)
    b.tube((-GX, 4.50, -1.532), (-GX, 4.53, -1.536), .048, .048, STEEL, 7)
    P['Body'] = b

    # ---- tail planes ----
    st_ = Part('StabR', stab_at(SX, SPIV, 0))
    surface(st_, [(.215, 12.05, 13.10), (.30, 11.86, 13.15), (.42, SL(.42), ST(.42)), (.9, SL(.9), ST(.9)), (1.5, SL(1.5), ST(1.5)), (1.95, SL(1.95), ST(1.95)), (2.08, SL(2.08) + .05, ST(2.08)), (2.14, SL(2.14) + .14, ST(2.14) - .02), (STIP, SL(STIP) + .27, ST(STIP) - .08)], [0] * 9, [1] * 9, stab_at, .036)
    for p in (fl, al, st_): n = p.name[:-1]; P[n + 'R'], P[n + 'L'] = p, p.mirror(n + 'L')
    # ---- the four nozzles that turn ----
    for n in VEC: p = vector(n); P[n + 'R'], P[n + 'L'] = p, p.mirror(n + 'L')

    # ---- bombs, rockets ----
    x, s, z = BOMB_AT
    for i, e in enumerate((1, -1), 1): p = Part(f'Bomb{i}', (x * e, s + 1.1, z)); bomb(p, x * e, s, z); P[p.name] = p
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); (missile(p, x * e, s, zz, L, q, kind) if kind == 'heat' else ground_rocket(p, x * e, s, zz, L, q)); P[p.name] = p

    # ---- glass ----
    g = Part('Glass'); g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(-.075, 2.13, -.12), (.075, 2.13, -.12), (.065, 2.22, .055), (-.065, 2.22, .055)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0); P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit'); tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    T = ((1.72, .24, -.84, -.55), (2.1, .33, -.86, -.50), (2.7, .37, -.86, -.42), (3.2, .38, -.84, -.26), (3.58, .37, -.78, -.10))
    c.loft([tub(*q)[::-1] for q in T], COCKPIT, closed=False); c.add(tub(*T[-1]), [(0, 1, 2, 3)], COCKPIT); c.add(tub(*T[0]), [(3, 2, 1, 0)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = []
        for s in (1.74, 1.95, 2.2, 2.5, 2.8, 3.1, 3.35, 3.58): wc = table(CANOPY, s)[0]; q.append([(e * line([(a[0], a[1]) for a in T], s), s, line([(a[0], a[3]) for a in T], s)), (e * (wc - .010), s, half(s, True, wc) + .034)])
        c.loft(q if e > 0 else q[::-1], DARK, closed=False)
    c.loft([[(x, s, z) for x, z in ((-w, h - .22), (-w, h * 1.0), (-w * .55, h + .035), (w * .55, h + .035), (w, h * 1.0), (w, h - .22))] for s, w, h in ((1.70, .15, -.36), (1.85, .235, -.195), (2.09, .305, -.085))], DARK, True, True)
    c.box(-.085, .085, 2.02, 2.24, -.09, -.045, DARK, .8, .05)
    for x in (-.083, .073): c.box(x, x + .010, 2.12, 2.22, -.12, .06, DARK, 1, .06)
    g18.crew(c, DS, DZ)
    c.loft([[(x, s, z) for x, z in ((-w, a), (w, a), (w * .9, h), (-w * .9, h))] for s, w, a, h in ((3.56, .36, -.14, .05), (3.60, .36, -.14, .10), (3.80, .33, .0, .15), (3.90, .28, .04, .165))], DARK, True, True)      # shelf behind the seat
    for e in (1, -1): c.tube((e * .22, 3.50, -.20), (e * .15, 3.52, .20), .018, .014, METAL, 6); c.tube((e * .30, 3.60, .06), (e * .24, 3.88, .20), .016, .012, METAL, 5)
    P['Cockpit'] = c

    # ---- landing gear: one wheel at the nose, a pair in the middle, small ones at the wings ----
    NS, w0 = 4.12, G + .33; ng = Part('GearNose', (0, 3.95, -1.42)); wheel(ng, (0, NS, w0), .330, .19)
    ng.tube((0, 3.93, -1.38), (0, 3.97, -1.64), .070, .064, WHITE, 11); ng.tube((0, 3.965, -1.62), (0, 3.985, w0 + .36), .046, .046, STEEL, 9)
    for e in (1, -1):
        ng.tube((e * .02, 3.985, w0 + .37), (e * .140, 4.02, w0 + .27), .036, .032, WHITE, 7); ng.tube((e * .140, 4.015, w0 + .28), (e * .140, NS, w0), .036, .036, WHITE, 7); ng.tube((e * .095, NS, w0), (e * .180, NS, w0), .045, .038, STEEL, 8)
        ng.tube((e * .13, 3.42, -1.44), (e * .045, 3.95, -1.60), .024, .024, WHITE, 7); ng.tube((e * .045, 3.92, -1.40), (e * .062, 3.99, w0 + .34), .009, .009, DARK, 3)
    ng.spin((0, 3.80, -1.66), (0, 3.89, -1.66), [(0, .070), (1, .048)], LIGHT, 10); ng.tube((0, 3.88, -1.66), (0, 3.96, -1.62), .018, .018, WHITE, 5)
    for a, c_ in (((0, 4.03, -1.60), (0, 4.16, -1.72)), ((0, 4.16, -1.72), (0, 4.02, w0 + .40))): ng.tube(a, c_, .022, .018, STEEL, 5)
    for q in (.2, .9): ng.spin((0, 3.93 + .04 * q, -1.38 - .26 * q), (0, 3.935 + .04 * q, -1.38 - .26 * q - .035), [(0, .082), (1, .082)], STEEL, 10)
    P['GearNose'] = ng
    MS, X, w1 = 8.02, .215, G + .345; mg = Part('GearMain', (0, 7.88, -1.34))
    for e in (1, -1):
        wheel(mg, (e * X, MS, w1), .345, .22); mg.spin((e * .10, MS, w1), (e * .045, MS, w1), [(0, .15), (.5, .185), (1, .185)], DARK, 11)
        mg.tube((e * .20, 8.42, -1.32), (e * .06, 7.98, -1.62), .030, .028, WHITE, 7)
    mg.tube((0, 7.86, -1.28), (0, 7.92, -1.68), .092, .084, WHITE, 12); mg.tube((0, 7.915, -1.66), (0, MS, w1), .062, .060, STEEL, 10); mg.tube((-.33, MS, w1), (.33, MS, w1), .046, .046, STEEL, 9)
    for q in (.15, .55, .93): mg.spin((0, 7.86 + .06 * q, -1.28 - .40 * q), (0, 7.865 + .06 * q, -1.28 - .40 * q - .035), [(0, .104), (1, .104)], STEEL, 10)
    for a, c_ in (((0, 7.86, -1.64), (0, 7.70, -1.76)), ((0, 7.70, -1.76), (0, 7.93, w1 + .08))): mg.tube(a, c_, .028, .022, STEEL, 6)
    mg.tube((.07, 7.84, -1.36), (.085, 7.96, w1 + .06), .011, .011, DARK, 3); mg.tube((-.07, 7.84, -1.36), (-.085, 7.96, w1 + .06), .011, .011, DARK, 3)
    P['GearMain'] = mg
    zo = OZ(OS) - .02; w2 = G + .215; so = Part('GearSideR', (OX, OS, zo)); wheel(so, (OX, OS + .08, w2), .215, .125)
    so.tube((OX, OS, zo + .06), (OX, OS + .02, zo - .72), .050, .044, WHITE, 11); so.tube((OX, OS + .02, zo - .70), (OX, OS + .05, w2 + .24), .030, .030, STEEL, 9)
    for q in (.10, .60, .97): so.spin((OX, OS + .02 * q, zo - .72 * q), (OX, OS + .02 * q, zo - .72 * q - .03), [(0, .060), (1, .060)], STEEL, 9)
    for e in (1, -1): so.tube((OX + e * .01, OS + .045, w2 + .25), (OX + e * .092, OS + .07, w2 + .17), .024, .022, WHITE, 6); so.tube((OX + e * .092, OS + .068, w2 + .18), (OX + e * .092, OS + .08, w2), .022, .024, WHITE, 6); so.tube((OX + e * .06, OS + .08, w2), (OX + e * .118, OS + .08, w2), .028, .024, STEEL, 6)
    for a, c_ in (((OX, OS + .06, zo - .70), (OX, OS + .16, zo - .84)), ((OX, OS + .16, zo - .84), (OX, OS + .07, w2 + .28))): so.tube(a, c_, .016, .013, STEEL, 5)
    P['GearSideR'], P['GearSideL'] = so, so.mirror('GearSideL')
    dn = Part('DoorNoseR', (.205, 3.4, half(3.4, False, .205))); q = [(.200, s, half(s, False, .200) + .006) for s in (2.80, 4.30)]; plate(dn, [q[0], q[1], (.285, 4.24, -1.80), (.285, 2.88, -1.80)], (.018, 0, 0), SKIN); P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (.335, 8.7, half(8.7, False, .335))); q = [(.330, s, half(s, False, .330) + .006) for s in (8.06, 9.35)]; plate(dm, [q[0], q[1], (.42, 9.30, -1.66), (.42, 8.12, -1.80)], (.018, 0, 0), SKIN); P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # ---- dark wells ----
    w = Part('GearWells')
    def well(x0, x1, s0, s1, m=10):
        q = [[(x0 + (x1 - x0) * i / 8, s0 + (s1 - s0) * j / m, half(s0 + (s1 - s0) * j / m, False, x0 + (x1 - x0) * i / 8) - .007) for i in range(9)] for j in range(m + 1)]; w.loft(q[::-1], DARK, closed=False)
    well(-.195, .195, 2.80, 4.30); well(-.325, .325, 7.66, 9.35)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}; print(len(P), t, sum(t.values()))
