"""Shape of the Eurofighter Typhoon (one seat) in metres, after the drawing typhoon_schem_01.jpg and the photos of aerospaceweb.org:
x = right wing, s = distance back from the nose tip, z = up (0 = wing root). 15.96 m long with the fin, span 10.95 m.
Tools come from the F-16, pilot and bomb from the F/A-18; build.py makes the meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, pylon, wheel, plate, round_off, bomb = g18.Part, g18.table, g18.surface, g18.pylon, g18.wheel, g18.plate, g18.round_off, g18.bomb
shape = g18.g16.shape
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP, BOMB, BAND = range(19)
G = -1.85                                    # the ground under the wheels
EX, EZ, ER, ES = .455, .015, .440, 14.15     # middle and radius of an engine at the back, where the nozzle starts
NK, NL = .690, .47                           # nozzle: width and length against the one of the F-16
sin, cos, pi = math.sin, math.cos, math.pi
pw = lambda v, n: math.copysign(abs(v)**n, v)


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage: s, half width, top, widest, bottom.  From 13 m on it is only the tail between the engines ----
BODY = [
    (0.00, .010, .665, .655, .645), (0.10, .050, .705, .655, .605), (0.40, .138, .803, .655, .525), (1.00, .285, .975, .672, .420), (1.50, .377, 1.080, .700, .338), (2.00, .448, 1.170, .720, .280),
    (2.30, .487, 1.250, .738, .262), (2.80, .548, 1.410, .760, .252), (3.30, .598, 1.520, .770, .248), (3.80, .645, 1.555, .755, .246), (4.30, .705, 1.550, .715, .235), (4.80, .785, 1.505, .640, .190),
    (5.30, .860, 1.455, .570, .110), (6.05, .940, 1.365, .490, .000), (7.00, .985, 1.240, .430, -.08), (8.20, 1.01, 1.120, .390, -.13), (10.0, 1.02, .985, .320, -.17), (11.5, 1.01, .885, .250, -.20),
    (12.5, .970, .815, .200, -.23), (13.2, .880, .765, .180, -.24), (13.8, .690, .725, .230, -.16), (14.3, .430, .695, .330, .02), (14.8, .215, .665, .430, .20), (15.02, .150, .620, .450, .29), (15.08, .085, .550, .450, .36)]


def expo(s, up):
    return 2.1 if up else table([(0, 2.0), (3, 2.2), (5, 2.6), (12.5, 2.6), (14.0, 2.0)], s)[0]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s); h = (zt - ze) if up else (ze - zb); n = expo(s, up)
    a = h * max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + a if up else ze - a


def half_x(s, z):
    """half width of the fuselage at a height"""
    b, zt, ze, zb = table(BODY, s); up = z > ze; n = expo(s, up)
    return b * max(0, 1 - min(1, abs(z - ze) / ((zt - ze) if up else (ze - zb)))**n)**(1 / n)


# ---- canopy: windscreen and one hood ----
S0 = 6.05
CANOPY = [(2.22, .05, 1.245), (2.36, .155, 1.315), (2.65, .262, 1.455), (3.05, .350, 1.635), (3.60, .425, 1.850), (4.15, .462, 1.950), (4.65, .470, 1.930), (5.15, .463, 1.835), (5.65, .446, 1.685), (S0, .425, 1.560)]
CS = [2.22, 2.27, 2.36, 2.48] + [2.65 + .136 * i for i in range(25)] + [S0]
CAN0 = half(S0, True, .425) - .012
BOW = 3.56


def edge5(s):
    """the column of points that runs along the canopy frame, so the hole for the cockpit ends exactly there"""
    b = table(BODY, s)[0]; f = min(1, max(0, (s - 2.35) / .45)) * min(1, max(0, (6.75 - s) / .7))
    return b * .707 * (1 - f) + (table(CANOPY, s)[0] + .004) * f


def ring(s):
    b, _, ze, _ = table(BODY, s); c = edge5(s); a0 = math.asin(min(.98, c / b)); lo = [b * sin(math.radians(q)) for q in range(0, 82, 9)] + [b * sin(math.radians(86))]
    up = [c * q / 5 for q in range(5)] + [b * sin(a0 + (math.radians(86) - a0) * q / 6) for q in range(7)]
    r = [(x, s, half(s, True, x)) for x in up] + [(b, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(lo)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- back: goes on from the canopy to the fin.  s, half width, foot, top ----
BACK = [(S0, .425, 1.0, 1.560), (6.6, .450, 1.05, 1.455), (7.4, .455, .95, 1.345), (8.2, .440, .85, 1.262), (9.5, .400, .75, 1.160), (11.0, .350, .70, 1.050), (12.5, .280, .62, .945), (13.8, .200, .55, .845), (14.7, .120, .50, .735)]


def back_ring(s, n=24):
    w, zb, zt = table(BACK, s); f = max(0, 1 - (s - S0) / 1.3); zb = zb + (CAN0 - zb) * f**2; e = .9 - .10 * (1 - f)
    return [(w * cos(a) * (1 + .11 * f * sin(a)**3), s, zb + (zt - zb) * sin(a)**e) for a in (pi * k / n for k in range(n + 1))]


# ---- the "smiling" intake below the cockpit and the belly behind it.  s, half width, top and bottom in the middle, how much the edges rise ----
T0 = 4.48
BOX = [(T0, .845, .125, .140, -.435, .175), (5.2, .870, .120, .150, -.470, .150), (6.5, .925, .10, .18, -.475, .120), (8.0, .970, .05, .20, -.475, .100), (10.0, .985, .0, .20, -.475, .090),
       (11.8, .965, .0, .15, -.470, .110), (12.8, .915, .0, .10, -.450, .130), (13.5, .820, .0, .05, -.415, .130), (13.95, .700, .0, .0, -.350, .100)]
NB = 56


def box(s, inset=0.0, at=None, k=1.0):
    w, zt, rt, zb, rb = table(BOX, s); w -= inset; zt -= inset; zb += inset; zc = (zt + zb) / 2 + .06; q = []
    for i in range(17): x = w * (i / 16 * 2 - 1) * -1; q.append((-x, zt + rt * (x / w)**2))
    for i in range(1, 6): q.append((w * (1 - .035 * i / 6), zt + rt + (zb + rb - zt - rt) * i / 6))
    for i in range(17): x = w * .965 * (1 - i / 8); q.append((x, zb + rb * (x / w)**2))
    for i in range(1, 6): q.append((-w * (.965 + .035 * i / 6), zb + rb + (zt + rt - zb - rb) * i / 6))
    return [(x * k, s if at is None else at, zc + (z - zc) * k) for x, z in round_off(q, .085, NB)]


RAKE = .55          # the lower lip stands this much (for each metre of height) behind the upper one
def raked(r, k=1.0): return [(x, s + RAKE * k * (.20 - z), z) for x, s, z in r]
def blend(s): return max(0, 1 - (s - T0) / 1.8)


def belly(s, x):
    w, zt, rt, zb, rb = table(BOX, s); return zb + rb * (x / w)**2


# ---- engine barrels ----
TUBE = [(10.6, .48, -.03, .42, .36, 2.6), (11.8, .485, -.01, .465, .435, 2.5), (13.0, .475, .005, .468, .458, 2.25), (13.7, .462, .012, .454, .452, 2.05), (ES, EX, EZ, ER, ER, 2.0)]
def tube(s, n=36):
    x, z, a, b, e = table(TUBE, s); return [(x + a * pw(cos(q), 2 / e), s, z + b * pw(sin(q), 2 / e)) for q in (pi / 2 - 2 * pi * i / n for i in range(n))]


# ---- fairing where the wing meets the fuselage: s, outer x, middle z, half height ----
ROOT = [(5.25, .885, .17, .02), (5.6, .945, .17, .075), (6.3, 1.01, .15, .13), (7.5, 1.075, .11, .175), (9.0, 1.15, .07, .20), (10.6, 1.205, .03, .21), (12.4, 1.215, -.01, .21), (13.0, 1.195, -.02, .20), (13.35, 1.13, -.02, .17), (13.62, .96, -.02, .10)]
def root_ring(s, n=16):
    X, zc, h = table(ROOT, s); return [(.55, s, zc + h)] + [(.55 + (X - .55) * pw(cos(a), .62), s, zc + h * pw(sin(a), .80)) for a in (pi / 2 - pi * i / n for i in range(n + 1))] + [(.55, s, zc - h)]


# ---- wing: delta ----
LE = lambda x: 5.80 + 1.322 * (x - .90)
TE = lambda x: 12.97 - .049 * (x - 1.20)
HINGE = lambda x: 12.02 + .0566 * (x - 1.20)
WZ = lambda x: -.030 * (x - 1.0)
F0, F1, F2, F3 = 1.25, 3.12, 3.14, 5.02      # inner and outer flaperon
SPAN = 5.16
WT = .0195
put_w = lambda x, s, h: (x, s, WZ(x) + h)
wing_low = lambda s, x: WZ(x) - shape(min(1, max(0, (s - LE(x)) / (TE(x) - LE(x))))) * WT * (TE(x) - LE(x))


def wing(part, flap, ail):
    full = lambda x: (x, LE(x), TE(x)); cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(.80), full(1.0), full(F0 - .012)], [0] * 3, [1] * 3, put_w, WT)
    for x0, x1, mid in ((F0 - .012, F1 + .010, (1.7, 2.4)), (F1 + .010, F3 + .012, (3.8, 4.5))):
        a = [full(x) for x in (x0, *mid, x1)]; surface(part, a, [0] * 4, [cut(q) for q in a], put_w, WT)
    surface(part, [full(F3 + .012), full(SPAN)], [0] * 2, [1] * 2, put_w, WT)
    for p, xs in ((flap, (F0, 1.7, 2.4, F1)), (ail, (F2, 3.8, 4.5, F3))):
        a = [full(x) for x in xs]; surface(p, a, [cut(q) + .006 for q in a], [1] * 4, put_w, WT)


TIPX = 5.255                                 # pod at the wing tip
TIP = [(10.74, .012), (10.79, .055), (10.90, .100), (11.10, .138), (11.40, .160), (12.40, .160), (12.80, .140), (13.02, .100), (13.13, .055), (13.17, .012)]

# ---- fin: one; h = z ----
FH = 3.49
up_fin = lambda h, s, t: (t, s, h)
FLE = lambda h: 11.75 + 1.544 * (h - 1.27)
FTE = lambda h: 14.56 + .527 * (h - .73)
RHINGE = lambda h: 13.71 + .715 * (h - .84)
RUD0, RUD1 = 1.17, 2.95
FT = .019

# ---- foreplanes: turn as a whole, hang down 13 degrees ----
SX, SS, SZ, DROP = .50, 3.42, .640, math.radians(13)
SL = lambda x: 2.23 + 1.015 * (x - .47)
ST = lambda x: 3.75 + .279 * (x - .61)
STIP = 1.86
stab_at = lambda x, s, h: (SX + (x - SX) * cos(DROP) + h * sin(DROP), s, SZ - (x - SX) * sin(DROP) + h * cos(DROP))

DS, DZ = .06, .585                           # the pilot of the F-16 moved to here


# ---- load ----
def fins(p, x, s, z, sets, t=.008, m=WHITE, turn=pi / 4):
    """four flat fins in a cross; sets = outlines (distance from the axis, place along the rocket)"""
    for q in range(4):
        w = turn + q * pi / 2; d = (cos(w), sin(w)); n = (-d[1] * t, d[0] * t)
        for a in sets:
            k = len(a); v = [(x + d[0] * r + n[0] * e, s + f, z + d[1] * r + n[1] * e) for e in (1, -1) for r, f in a]
            p.add(v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], m)


def meteor(p, x, s, z):
    """long range: smooth body, two square air intakes along the lower side, small fins at the tail"""
    r, L = .089, 3.65
    p.spin((x, s, z), (x, s + .56, z), [(0, .02 * r), (.08, .22 * r), (.25, .52 * r), (.5, .79 * r), (.75, .95 * r), (1, r)], SEEKER, 10)
    p.spin((x, s + .56, z), (x, s + L, z), [(0, r), (.98, r), (1, r * .85)], WHITE, 10)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), r * .62, r * .56, DARK, 8)
    for e in (1, -1):
        d, n = (e * sin(math.radians(55)), -cos(math.radians(55))), (cos(math.radians(55)), e * sin(math.radians(55)))
        def sq(f, a, b, h): return [(x + d[0] * u + n[0] * v, s + f, z + d[1] * u + n[1] * v) for u, v in ((a, -h), (b, -h), (b, h), (a, h))]
        p.loft([sq(1.62, .075, .092, .036), sq(1.72, .070, .150, .040), sq(3.40, .070, .150, .040), sq(3.58, .070, .100, .030)], WHITE, False, True); p.loft([sq(1.622, .078, .090, .033), sq(1.68, .078, .118, .033)], DARK, True)
    fins(p, x, s, z, [[(.08, 3.30), (.08, 3.60), (.275, 3.62), (.275, 3.50)]], .009, turn=0.0)


def irist(p, x, s, z):
    """short range: glass eye, long low strakes, steering fins at the tail"""
    r, L = .0635, 2.94
    p.ball((x, s + .035, z), (.042, .042, .042), DARK, 6, 4)
    p.spin((x, s + .03, z), (x, s + .24, z), [(0, .040), (.3, .050), (.7, .059), (1, r)], SEEKER, 9)
    p.spin((x, s + .24, z), (x, s + L, z), [(0, r), (.97, r), (1, r * .86)], WHITE, 9)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), r * .62, r * .56, DARK, 8)
    fins(p, x, s, z, [[(.055, .95), (.055, 2.36), (.150, 2.36), (.150, 1.22)], [(.055, 2.60), (.055, 2.90), (.225, 2.92), (.225, 2.78)]])


PY = {1: (4.10, 10.02, 11.95, -.365), 2: (3.32, 9.05, 11.75, -.400), 3: (2.52, 7.98, 10.85, -.440)}      # x, front, back, lower edge
#        x, nose, z, length, radius, kind; fired in this order from both sides
ROCKETS = [(PY[1][0], 9.10, -.485, 2.94, .0635, 'irist'), (PY[2][0], 8.30, -.565, 3.65, .089, 'meteor'), (.68, 9.10, -.470, 3.65, .089, 'meteor'), (.62, 5.14, -.480, 3.65, .089, 'meteor')]
KIND = {'irist': irist, 'meteor': meteor}
BOMB_AT = (PY[3][0], 8.05, -.660)
NS, MS, MX = 5.62, 9.95, 1.86                # wheels


def build():
    P = {}
    b = Part('Body')
    ss = [0, .04, .10, .22, .40, .65, .90, 1.15, 1.4, 1.7, 2.0, 2.22, 2.4, 2.6, 2.8, 2.95, 3.2, 3.5, 3.8, 4.1, 4.4, 4.7, 5.0, 5.3, 5.6, 5.9, S0, 6.4, 6.8, 7.3, 7.9, 8.6, 9.4, 10.2, 11.0, 11.8, 12.5, 13.0, 13.4, 13.8, 14.1, 14.4, 14.7, 14.9, 15.02, 15.08]
    rings = [ring(s) for s in ss]; n = len(rings[0])
    b.loft(rings, SKIN, True, True, skip=lambda i, k: 2.95 <= ss[i] < 5.9 and (k < 5 or k >= n - 5))
    b.loft([back_ring(s)[::-1] for s in (S0, 6.15, 6.3, 6.5, 6.8, 7.2, 7.7, 8.3, 9.0, 9.8, 10.7, 11.6, 12.5, 13.3, 14.0, 14.7)], SKIN, False, True)

    # ---- intake and belly ----
    lip = [raked(box(T0, i, T0 + a)) for i, a in ((.040, .060), (.034, .010), (.024, -.022), (.012, -.026), (.003, .004))]
    st = [4.6, 4.8, 5.1, 5.5, 6.0, 6.6, 7.4, 8.4, 9.6, 10.8, 11.8, 12.5, 13.0, 13.4, 13.7, 13.95]
    b.loft(lip + [raked(box(s), blend(s)) for s in st], SKIN, False, True)
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    b.loft([raked(box(T0, .043, T0 + .057)), *(raked(box(s, i), blend(s)) for s, i in ((4.9, .055), (5.4, .075), (6.0, .10))), box(6.9, .15)][::-1], INTAKE, True)
    b.loft([[(-w, s - RAKE * z, z - .0), (w, s - RAKE * z, z), (w, s2, z2), (-w, s2, z2)][::1] for s, s2, w, z, z2 in ((4.98, 4.72, .006, -.42, .13), (5.10, 4.84, .022, -.43, .125), (6.6, 6.6, .030, -.46, .12))], SKIN, True, True)      # wall between the two halves
    # the gap between belly and intake: a wedge leads the slow air away
    b.loft([[(-w, s, .02), (w, s, .02), (w, s, zt), (-w, s, zt)] for s, w, zt in ((4.86, .02, .24), (5.15, .30, .24), (5.6, .62, .24), (6.1, .80, .20))], SKIN, True, True)

    r = Part('r')
    # ---- engine barrel ----
    r.loft([tube(s) for s in (10.6, 11.2, 11.8, 12.4, 13.0, 13.4, 13.75, ES)], SKIN, True)
    circle = lambda s, q: [(EX + q * cos(pi / 2 - 2 * pi * i / 36), s, EZ + q * sin(pi / 2 - 2 * pi * i / 36)) for i in range(36)]
    r.loft([circle(ES, ER), circle(ES + .02, ER - .015), circle(ES + .02, .34)], SKIN)
    # ---- wing, fairing at its root, pod at its tip, pylons ----
    r.loft([root_ring(s) for s in (5.25, 5.35, 5.6, 5.95, 6.3, 6.9, 7.5, 8.2, 9.0, 9.8, 10.6, 11.5, 12.4, 13.0, 13.2, 13.35, 13.5, 13.62)], SKIN, True, True)
    fl, al = Part('FlaperonR', (F0, HINGE(F0), WZ(F0))), Part('AileronR', (F2, HINGE(F2), WZ(F2))); wing(r, fl, al)
    zt = WZ(TIPX) - .005; r.loft([[(TIPX + q * 1.02 * cos(a), s, zt + q * .92 * sin(a)) for a in (2 * pi * i / 22 for i in range(22))] for s, q in TIP], SKIN, True, True)
    r.loft([[(TIPX + .150, s, zt - h), (TIPX + .150 + w, s, zt - h), (TIPX + .150 + w, s, zt + h), (TIPX + .150, s, zt + h)] for s, w, h in ((11.55, .002, .01), (11.63, .020, .028), (11.80, .020, .028), (11.92, .002, .01))], LIGHT, True, True)
    for k, (x, s0, s1, z) in PY.items(): pylon(r, x, s0, s1, z, wing_low(s1 - .5, x) + .02, (.045, .055, .062)[k - 1])
    x, s, z, L, q, _ = ROCKETS[0]; r.box(x - .032, x + .032, s + .75, s + 2.45, z + q + .008, PY[1][3] + .03, SKIN, 1, .10)
    x, s, z, L, q, _ = ROCKETS[1]; r.box(x - .045, x + .045, s + 1.0, s + 3.0, z + q + .008, PY[2][3] + .03, SKIN, 1, .10)
    x = PY[3][0]; r.box(x - .055, x + .055, 8.45, 9.85, -.505, -.42, SKIN, 1.2, .06)
    for x in (1.60, 2.20, 2.85, 3.70, 4.55): h = HINGE(x); r.spin((x, h - .34, wing_low(h - .3, x) + .006), (x, h + .24, wing_low(h + .2, x) - .004), [(0, .008), (.3, .032), (.7, .032), (1, .008)], SKIN, 5)      # hinges
    for x in (3.5, 4.1, 4.7): r.tube((x, TE(x) - .01, WZ(x)), (x, TE(x) + .12, WZ(x) - .01), .005, .003, DARK, 3)
    # ---- small things at the sides ----
    X = lambda s, z: half_x(s, z)
    surface(r, [(X(4.95, .74) - .06, 4.42, 5.52), (X(4.95, .74) + .05, 4.62, 5.50), (X(4.95, .74) + .105, 4.92, 5.46)], [0] * 3, [1] * 3, lambda x, s, h: (x + .10 * (s - 4.95), s, .77 + h), .012)      # strake below the cockpit
    r.spin((X(1.62, .66) - .01, 1.62, .60), (X(1.62, .66) + .10, 1.55, .59), [(0, .022), (.6, .014), (1, .005)], STEEL, 6)
    r.loft([[(X(s, z) - .03, s, z - h), (X(s, z) + w, s, z - h * .8), (X(s, z) + w, s, z + h * .8), (X(s, z) - .03, s, z + h)] for s, w, h, z in ((6.55, .055, .05, .78), (6.8, .055, .052, .78), (7.25, .002, .02, .78))], SKIN, True, True)      # cooling scoop
    x = X(6.55, .78); r.add([(x - .005, 6.547, .742), (x + .043, 6.547, .748), (x + .043, 6.547, .812), (x - .005, 6.547, .818)], [(0, 1, 2, 3)], DARK)
    b.join(r); b.join(r.mirror('l'))
    # gun in the root of the right wing
    b.spin((1.00, 6.02, .17), (1.03, 6.9, .16), [(0, .062), (.05, .075), (.6, .07), (1, .01)], STEEL, 9, False); b.spin((1.00, 6.03, .17), (1.01, 6.4, .17), [(0, .058), (1, .045)], DARK, 8, True); b.tube((1.00, 5.99, .17), (1.01, 6.35, .17), .024, .024, STEEL, 6)

    # ---- fin with rudder ----
    full = lambda h: (h, FLE(h), FTE(h)); cut = lambda h: (RHINGE(h) - FLE(h)) / (FTE(h) - FLE(h))
    hs = (RUD0 - .012, 1.7, 2.3, RUD1 + .012)
    surface(b, [full(.60), full(RUD0 - .012)], [0] * 2, [1] * 2, up_fin, FT)
    surface(b, [full(h) for h in hs], [0] * 4, [cut(h) for h in hs], up_fin, FT)
    surface(b, [full(RUD1 + .012), full(3.15), full(3.32), (3.41, FLE(3.41) + .03, FTE(3.41) - .02), (3.465, FLE(3.465) + .13, FTE(3.465) - .06), (FH, FLE(FH) + .30, FTE(FH) - .16)], [0] * 6, [1] * 6, up_fin, FT)
    rud = Part('Rudder', (0, RHINGE(RUD0), RUD0)); hs = (RUD0, 1.7, 2.3, RUD1)
    surface(rud, [full(h) for h in hs], [cut(h) + .009 for h in hs], [1] * 4, up_fin, FT); P['Rudder'] = rud
    # foot of the fin with the air intake of the cooler
    foot = [[(w * 1.45, s, zb), (w * 1.05, s, zb + (z - zb) * .55), (w * .92, s, zb + (z - zb) * .86), (w * .60, s, z), (-w * .60, s, z), (-w * .92, s, zb + (z - zb) * .86), (-w * 1.05, s, zb + (z - zb) * .55), (-w * 1.45, s, zb)]
            for s, w, zb, z in ((11.12, .150, .92, 1.225), (11.5, .160, .90, 1.245), (12.0, .155, .86, 1.240), (12.6, .140, .82, 1.205), (13.3, .115, .74, 1.150), (13.9, .092, .68, 1.080), (14.4, .070, .62, 1.000), (14.72, .045, .60, .90))]
    b.loft(foot, SKIN, False, True)
    q = [(x * .84, 11.13, 1.07 + (z - 1.07) * .84) for x, s, z in foot[0]]; b.loft([[(x, 11.121, z) for x, s, z in foot[0]], q], SKIN); b.loft([[(x, 11.124, z) for x, s, z in q], [(x, 11.15, z) for x, s, z in q]], DARK, True, True)
    b.spin((0, 15.35, 3.12), (0, FTE(3.12) + .10, 3.12), [(0, .014), (.4, .036), (.85, .034), (1, .012)], SKIN, 7)      # pod with a lamp at the fin
    b.spin((0, FTE(3.12) + .08, 3.12), (0, FTE(3.12) + .14, 3.12), [(0, .032), (.6, .028), (1, .008)], LIGHT, 6)
    b.spin((0, 14.85, .56), (0, 15.14, .54), [(0, .105), (.7, .100), (1, .065)], STEEL, 8)                              # box of the brake parachute
    for h in (2.6, 2.85): b.tube((0, FTE(h) - .02, h), (0, FTE(h) + .11, h), .005, .003, DARK, 3)

    # ---- frame of the canopy ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, _ = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, w + .05); k = 1 - min(1, max(0, (s - 5.6) / .45))
            q = [(e * (w + .056 * k + .002), s, z2 - .030), (e * (w + .03 * k + .004), s, z + .012 * k), (e * (w + .006), s, z + .045 * k), (e * (w - .03), s, z + .045 * k)]; rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    s0 = CANOPY[0][0]; zf = half(s0, True, .03)
    b.loft([[(.100, s0, zf - .02), (.078, s0, zf + .012), (.055, s0, zf + .042), (-.055, s0, zf + .042), (-.078, s0, zf + .012), (-.100, s0, zf - .02)],
            [(.04, s0 - .09, zf - .045), (.035, s0 - .09, zf - .038), (.03, s0 - .09, zf - .032), (-.03, s0 - .09, zf - .032), (-.035, s0 - .09, zf - .038), (-.04, s0 - .09, zf - .045)]], SKIN, True, True)
    for s, w in ((BOW, .075), (S0 - .095, .095)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.024)], canopy_ring(s, .012), canopy_ring(min(s + w, S0), .012), [(x, min(s + w, S0), z) for x, _, z in canopy_ring(min(s + w, S0), -.024)], [(x, s, z) for x, _, z in canopy_ring(s, -.024)]], SKIN, closed=False)
    # ---- small things: heat eye left of the windscreen, aerials, air probe ----
    b.spin((-.300, 2.50, 1.165), (-.385, 3.35, 1.180), [(0, .100), (.10, .118), (.35, .112), (.75, .07), (1, .01)], SKIN, 9)
    b.ball((-.299, 2.492, 1.165), (.094, .094, .094), VISOR, 9, 6)
    b.spin((0, .05, .655), (0, -.42, .655), [(0, .026), (.12, .019), (.55, .014), (.57, .010), (1, .005)], STEEL, 7)
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    top = lambda s: table(BACK, s)[2] - .02
    blade(0, 8.75, top(8.8), .17, .20); blade(0, 10.2, top(10.3), .08, .14); blade(0, 7.55, belly(7.6, 0) + .02, -.15, .18); blade(0, 11.35, belly(11.4, 0) + .02, -.11, .14); blade(0, 3.05, half(3.05, False, 0) + .02, -.10, .13)
    for q in range(4): blade(-.105 + .07 * q, 1.98, half(2.05, True, .1) - .03, .07, .07)
    b.tube((0, 12.35, -.485), (0, 14.35, -.30), .034, .030, STEEL, 7); b.box(-.055, .055, 14.28, 14.46, -.37, -.27, STEEL, .7, .05)      # hook
    P['Body'] = b

    # ---- foreplanes ----
    c_ = Part('StabR', (SX, SS, SZ)); surface(c_, [(.44, 2.62, 3.70)] + [(x, SL(x), ST(x)) for x in (.62, 1.0, 1.4, 1.70)] + [(1.80, SL(1.80) + .02, ST(1.80)), (STIP, SL(STIP) + .10, ST(STIP) - .03)], [0] * 7, [1] * 7, stab_at, .021)
    c_.spin((SX - .06, SS, SZ + .013), (SX + .055, SS, SZ - .013), [(0, .13), (.75, .125), (1, .10)], STEEL, 9)
    for p in (fl, al, c_): n = p.name[:-1]; P[n + 'R'], P[n + 'L'] = p, p.mirror(n + 'L')

    # ---- glass ----
    g = Part('Glass'); g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(x, s + DS - .02, z + DZ) for x, s, z in ((-.105, 3.27, .70), (.105, 3.27, .70), (.095, 3.36, .92), (-.095, 3.36, .92))]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0); P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit'); tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    sill = lambda s: half(s, True, table(CANOPY, s)[0] - .02)
    T = [(s, w, z, sill(s) - .02) for s, w, z in ((3.02, .24, .62), (3.4, .32, .55), (4.0, .375, .52), (4.6, .385, .52), (5.2, .385, .54), (5.86, .37, .62))]
    c.loft([tub(*q)[::-1] for q in T], COCKPIT, closed=False); c.add(tub(*T[-1]), [(0, 1, 2, 3)], COCKPIT); c.add(tub(*T[0]), [(3, 2, 1, 0)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = [[(e * line([(a[0], a[1]) for a in T], s), s, line([(a[0], a[3]) for a in T], s)), (e * (table(CANOPY, s)[0] - .010), s, half(s, True, table(CANOPY, s)[0]) + .034)] for s in (3.04, 3.3, 3.6, 3.95, 4.3, 4.7, 5.1, 5.5, 5.86)]
        c.loft(q if e > 0 else q[::-1], DARK, closed=False)
    c.loft([[(x, s, z) for x, z in ((-w, h - .22), (-w, h), (-w * .55, h + .035), (w * .55, h + .035), (w, h), (w, h - .22))] for s, w, h in ((2.94, .16, 1.29), (3.12, .25, 1.325), (3.40 + DS, .315, 1.30))], DARK, True, True)
    c.box(-.12, .12, 3.17 + DS, 3.38 + DS, .70 + DZ, .735 + DZ, DARK, .8, .05)
    for x in (-.117, .105): c.box(x, x + .012, 3.25 + DS, 3.36 + DS, .69 + DZ, .915 + DZ, DARK, 1, .06)
    g18.crew(c, DS, DZ)
    c.loft([[(x, s, z) for x, z in ((-w, a), (w, a), (w * .9, h), (-w * .9, h))] for s, w, a, h in ((4.98, .37, 1.10, 1.30), (5.05, .37, 1.10, 1.36), (5.5, .35, 1.10, 1.40), (5.90, .33, 1.10, 1.41))], DARK, True, True)      # shelf behind the seat
    for e in (1, -1): c.tube((e * .30, 5.10, 1.34), (e * .22, 5.30, 1.62), .018, .014, METAL, 6); c.box(e * .10 - .05, e * .10 + .05, 5.22, 5.62, 1.39, 1.47, METAL, .9, .04)
    for x, z in ((.24, 1.72), (-.24, 1.72), (0, 1.80)): c.box(x - .055, x + .055, BOW + .075, BOW + .095, z - .022, z + .022, METAL)      # mirrors
    P['Cockpit'] = c

    # ---- nozzles: 15 petals, narrower at the end ----
    z = Part('NozzleR', (EX, ES, EZ)); Q = 15
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.045, 1, 0), (.06, 0, .2), (.30, -.12, .85), (.5, -.16, 1), (.70, -.12, .85), (.94, 0, .2), (.955, 1, 0)):
                a = 2 * pi * (i + t) / Q; w = (q - gap * g_) * NK; out.append((EX + w * cos(a), ES + (s + saw * e - 13.0) * NL, EZ + w * sin(a)))
        return out
    z.loft([noz(12.97, .600), noz(13.09, .628), noz(13.105, .622), noz(13.11, .604), noz(13.14, .604, .010), noz(13.40, .612, .012), noz(13.415, .626, .012), noz(13.45, .624, .014), noz(13.46, .606, .016),
            noz(13.62, .600, .018), noz(13.84, .584, .018), noz(13.85, .592, .018), noz(13.88, .589, .018), noz(13.89, .578, .018), noz(14.08, .556, .018), noz(14.24, .528, .018, .025), noz(14.27, .520, .016, .038)], METAL)
    z.loft([noz(14.27, .520, .016, .038), noz(14.27, .506, .010, .038), noz(14.0, .535, .010), noz(13.75, .550, .010), noz(13.45, .54, .008), noz(13.25, .51)], HOT)
    z.loft([noz(13.25, .51), noz(13.22, .30), noz(13.05, .10)], HOT, False, True)
    at = lambda q, a, s: (EX + q * NK * cos(a), ES + (s - 13.0) * NL, EZ + q * NK * sin(a))
    for i in range(12): a = 2 * pi * i / 12; z.tube(at(.12, a, 13.24), at(.48, a, 13.30), .010, .010, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.27, .40): z.loft([circ(13.40, q), circ(13.36, q - .025), circ(13.36, q + .025), circ(13.40, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- 8 rockets, 2 bombs ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1): i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); KIND[kind](p, x * e, s, zz); P[p.name] = p
    x, s, zz = BOMB_AT
    for i, e in ((1, 1), (2, -1)): p = Part(f'Bomb{i}', (x * e, s + 1.1, zz)); bomb(p, x * e, s, zz); P[p.name] = p

    # ---- landing gear: one wheel at the nose, one big wheel at each wing ----
    w0 = G + .265; ng = Part('GearNose', (0, 5.40, -.40)); wheel(ng, (0, NS, w0), .265, .17)
    ng.tube((0, 5.40, -.36), (0, 5.45, -.95), .066, .060, WHITE, 11); ng.tube((0, 5.446, -.92), (0, 5.47, w0 + .36), .044, .044, STEEL, 9)
    for e in (1, -1):
        ng.tube((e * .02, 5.47, w0 + .37), (e * .125, 5.52, w0 + .25), .034, .030, WHITE, 7); ng.tube((e * .125, 5.515, w0 + .26), (e * .125, NS, w0), .032, .034, WHITE, 7); ng.tube((e * .085, NS, w0), (e * .165, NS, w0), .042, .034, STEEL, 8)
        ng.tube((e * .14, 6.05, -.42), (e * .045, 5.48, -.86), .023, .023, WHITE, 7); ng.tube((e * .05, 5.37, -.40), (e * .06, 5.46, w0 + .36), .009, .009, DARK, 3)
        ng.spin((e * .10, 5.33, -.80), (e * .10, 5.41, -.80), [(0, .058), (1, .038)], LIGHT, 9)
    ng.tube((-.11, 5.40, -.80), (.11, 5.40, -.80), .014, .014, WHITE, 5)
    for a, k in (((0, 5.50, -.90), (0, 5.64, -1.00)), ((0, 5.64, -1.00), (0, 5.50, w0 + .40))): ng.tube(a, k, .022, .018, STEEL, 5)
    for q in (.2, .9): ng.spin((0, 5.40 + .05 * q, -.36 - .59 * q), (0, 5.403 + .05 * q, -.395 - .59 * q), [(0, .078), (1, .078)], STEEL, 10)
    P['GearNose'] = ng
    wr = .385; w1 = G + wr; mg = Part('GearMainR', (1.66, 9.80, -.10)); u, v, hub = (1.66, 9.80, -.08), (1.655, 9.83, -.86), (1.66, MS, w1)
    wheel(mg, (MX, MS, w1), wr, .25)
    mg.tube(u, v, .088, .080, WHITE, 12); mg.tube((1.655, 9.83, -.82), hub, .058, .058, STEEL, 10); mg.ball(hub, (.080, .090, .090), WHITE, 7, 4); mg.tube((1.64, MS, w1), (MX + .02, MS, w1), .046, .046, STEEL, 8)
    mg.tube((1.15, 9.80, -.20), (1.62, 9.82, -.68), .038, .038, WHITE, 8); mg.tube((1.62, 10.45, -.12), (1.655, 9.88, -.72), .032, .032, WHITE, 7)
    for q in (.30, .70, .94): p0 = [i_ + (j - i_) * q for i_, j in zip(u, v)]; p1 = [i_ + (j - i_) * (q + .06) for i_, j in zip(u, v)]; mg.spin(p0, p1, [(0, .099), (1, .099)], STEEL, 10)
    for a, k in (((1.655, 9.77, -.84), (1.655, 9.56, -1.02)), ((1.655, 9.56, -1.02), (1.66, 9.87, w1 + .06))): mg.tube(a, k, .026, .021, STEEL, 6)
    mg.spin((MX - .09, MS, w1), (MX - .155, MS, w1), [(0, .20), (.5, .215), (1, .19)], DARK, 12)
    for q in range(8): a = pi * q / 4; k = (MS + .115 * cos(a), w1 + .115 * sin(a)); mg.tube((MX + .058, *k), (MX + .083, *k), .013, .013, STEEL, 3)
    mg.tube((1.58, 9.73, -.12), (1.59, 9.75, -.90), .010, .010, DARK, 3); mg.tube((1.59, 9.75, -.90), (1.74, 9.90, w1 + .08), .010, .010, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    q = lambda s: belly(s, .20) + .006
    dn = Part('DoorNoseR', (.205, 6.0, q(6.0))); plate(dn, [(.200, 5.42, q(5.42)), (.200, 6.62, q(6.62)), (.29, 6.54, -.80), (.29, 5.50, -.80)], (.018, 0, 0), SKIN); P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (2.06, 9.95, wing_low(9.95, 2.06)))
    plate(dm, [(2.06, 9.50, wing_low(9.5, 2.06) + .006), (2.06, 10.42, wing_low(10.42, 2.06) + .006), (2.12, 10.34, -.88), (2.12, 9.60, -.88)], (.018, 0, 0), SKIN); dm.tube((2.08, 9.90, -.60), (1.68, 9.83, -.60), .015, .015, STEEL, 5)
    plate(dm, [(.955, 9.50, -.30), (.955, 10.42, -.30), (1.00, 10.36, -.80), (1.00, 9.56, -.80)], (.018, 0, 0), SKIN)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # ---- dark wells ----
    w = Part('GearWells')
    def well(x0, x1, s0, s1, f, e=1, m=8, k=8):
        q = [[(e * (x0 + (x1 - x0) * i / k), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / k) - .008) for i in range(k + 1)] for j in range(m + 1)]; w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.195, .195, 5.42, 6.62, belly)
    def under(s, x):
        X, zc, h = table(ROOT, s); u = max(0, min(1, (x - .55) / (X - .55))); return min(wing_low(s, x), zc - h * max(0, 1 - u**(1 / .31))**.40 if x < X else 9)
    for e in (1, -1): well(1.00, 2.04, 9.50, 10.42, under, e, 8, 14)
    P['GearWells'] = w
    return P


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow; zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .10 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}; print(len(P), t, sum(t.values()))
