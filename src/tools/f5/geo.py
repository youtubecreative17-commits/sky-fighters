"""Shape of the F-5E in metres, after the reference sheet of 25 Dec and, where the sheet is wrong, the real jet: x = right wing,
s = distance back from the nose tip (without the probe), z = up (0 = wing root). Places were measured on the drawing of aerospaceweb.org
(14.45 m long with the probe, span 8.13 m, 4.1 m high). Tools come from the F-16, the pilot from the F/A-18; build.py makes the meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, missile, pylon, wheel, plate, round_off = g18.Part, g18.table, g18.surface, g18.missile, g18.pylon, g18.wheel, g18.plate, g18.round_off
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
G = -1.40                             # the ground under the wheels
EX, EZ, ER, ES = .285, .395, .282, 13.30      # middle and radius of an engine at the back, where the nozzle starts
sin, cos, pi = math.sin, math.cos, math.pi


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage without the back: s, half width, top, middle, bottom ----
BODY = [
    (0.00, .012, -.108, -.120, -.132), (0.10, .048, -.078, -.118, -.158), (0.50, .168, .015, -.095, -.225), (1.07, .298, .165, -.060, -.280),
    (1.60, .368, .300, -.020, -.310), (2.26, .428, .455, .050, -.335), (3.00, .465, .600, .140, -.335), (3.40, .476, .675, .200, -.330),
    (3.90, .482, .750, .250, -.325), (4.30, .486, .800, .280, -.310), (4.90, .490, .845, .300, -.300), (5.36, .494, .870, .300, -.290),
    (6.20, .496, .780, .250, -.285), (7.30, .470, .640, .200, -.272), (9.00, .420, .550, .150, -.238), (10.2, .360, .500, .150, -.175),
    (11.3, .280, .500, .200, -.085), (12.3, .200, .450, .250, -.010), (13.0, .100, .420, .300, .060)]
ANG = [math.radians(a) for a in range(0, 82, 9)]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s)
    h = (zt - ze) if up else (ze - zb)
    n = table([(0, 2.0), (1.6, 2.1), (3.4, 2.8), (4.3, 3.0), (13, 2.8)], s)[0] if up else table([(0, 2.0), (1.6, 2.2), (3.4, 2.6), (6, 3.2), (13, 2.6)], s)[0]
    a = h * max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + a if up else ze - a


def ring(s):
    b, _, ze, _ = table(BODY, s)
    xx = [b * sin(a) for a in ANG] + [b * sin(math.radians(86))]
    r = [(x, s, half(s, True, x)) for x in xx] + [(b, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- intake and engine on each side: a D at the intake, round at the nozzle; narrower over the wing ("Coke bottle") ----
# s, top inner x,z, top outer x,z, bottom outer x,z, bottom inner x,z, corner radius, share of the circle, its radius
T0 = 5.27
TUBE = [
    (T0, .515, .455, .955, .430, .935, -.215, .515, -.250, .205, 0, .30),
    (5.75, .500, .490, .985, .455, .960, -.260, .500, -.270, .205, 0, .30),
    (6.40, .440, .520, .985, .485, .955, -.270, .400, -.270, .205, 0, .30),
    (7.30, .300, .565, .900, .530, .885, -.252, .250, -.255, .190, 0, .32),
    (8.40, .200, .625, .815, .590, .805, -.225, .120, -.225, .205, 0, .34),
    (9.30, .120, .680, .845, .640, .840, -.195, .060, -.195, .225, 0, .36),
    (10.1, .080, .715, .845, .675, .840, -.150, .040, -.150, .240, .04, .37),
    (11.0, .050, .745, .800, .710, .790, -.085, .020, -.085, .260, .15, .365),
    (11.9, .020, .755, .725, .730, .715, -.025, .010, -.025, .290, .40, .352),
    (12.6, .005, .740, .650, .725, .645, .030, .005, .030, .300, .80, .328),
    (13.0, .003, .690, .590, .690, .590, .080, .003, .080, .300, 1, .305),
    (ES, .003, .677, .567, .677, .567, .113, .003, .113, .300, 1, ER)]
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


RAKE = .42          # seen from above the outer lip stands this much behind the inner one
def raked(ring, k=1.0): return [(x, s + RAKE * k * min(1, max(0, (x - .53) / .42)), z) for x, s, z in ring]
def blend(s): return max(0, 1 - (s - T0) / 2.4)      # the slope of the lip fades out along the tube


def outside(s, z, up=None):
    """how wide the engine side is at the height z"""
    best = 0.
    q = raked(tube(s), blend(s))
    for a, b in zip(q, q[1:] + q[:1]):
        if min(a[2], b[2]) <= z <= max(a[2], b[2]) and a[2] != b[2]: best = max(best, a[0] + (b[0] - a[0]) * (z - a[2]) / (b[2] - a[2]))
    return best


def low_tube(s, x):
    q = raked(tube(s), blend(s)); lowest = 9.
    for a, c in zip(q, q[1:] + q[:1]):
        if min(a[0], c[0]) <= x <= max(a[0], c[0]) and a[0] != c[0]: lowest = min(lowest, a[2] + (c[2] - a[2]) * (x - a[0]) / (c[0] - a[0]))
    return lowest


# ---- back: goes on from the canopy to the end of the fin.  s, half width, foot, top ----
S0 = 5.38
BACK = [(S0, .412, .640, 1.215), (5.80, .440, .560, 1.212), (6.30, .468, .480, 1.172), (7.00, .465, .470, 1.125), (8.00, .425, .530, 1.065), (9.00, .378, .590, 1.010), (10.0, .328, .640, .955),
        (11.0, .278, .680, .890), (12.0, .225, .690, .832), (13.0, .180, .650, .812), (13.40, .165, .640, .800)]


def back_ring(s, n=24):
    w, zb, zt = table(BACK, s)
    f = max(0, 1 - (s - S0) / 1.2)
    zb = zb + (CAN0 - zb) * f**2          # starts exactly where the glass ends
    e = .9 - .12 * (1 - f)
    return [(w * cos(a) * (1 + .13 * f * sin(a)**3), s, zb + (zt - zb) * sin(a)**e) for a in (pi * k / n for k in range(n + 1))]


# ---- plate in front of the wing root.  s, edge, top, bottom ----
LEX = [(5.86, .930, .012, -.012), (6.05, 1.040, .030, -.030), (6.30, 1.160, .045, -.045), (6.52, 1.245, .055, -.055), (7.00, 1.355, .062, -.062), (7.43, 1.440, .062, -.062), (7.75, 1.470, .058, -.058), (8.10, 1.440, .045, -.045), (8.60, 1.20, .02, -.02)]

# ---- wing ----
XR = .84                                 # root
LE = lambda x: 7.43 + .600 * (x - 1.45)
TE = lambda x: 9.97 - .100 * (x - .84)
HINGE = lambda x: 9.20 + .055 * (x - .85)
WZ = lambda x: -.014 * (x - XR)
F0, F1, F2, F3 = .875, 2.140, 2.165, 2.940      # flap, aileron
SPAN = 3.850
WT = .026          # half thickness, share of the chord


def wing(part, flap, ail):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(.55), full(F0 - .010)], [0] * 2, [1] * 2, put, WT)
    for x0, x1, mid in ((F0 - .010, F1 + .012, (1.3, 1.7)), (F1 + .012, F3 + .010, (2.4, 2.7))):
        a = [full(x) for x in (x0, *mid, x1)]
        surface(part, a, [0] * 4, [cut(q) for q in a], put, WT)
    surface(part, [full(F3 + .010), full(3.4), full(SPAN)], [0] * 3, [1] * 3, put, WT)
    for p, xs in ((flap, (F0, 1.3, 1.7, F1)), (ail, (F2, 2.4, 2.7, F3))):
        a = [full(x) for x in xs]
        surface(p, a, [cut(q) + .009 for q in a], [1] * 4, put, WT)


# ---- fin: one, upright; h = z ----
FX, FZ, FH = 0.0, 0.0, 2.86
up_fin = lambda h, s, t: (t, s, h)
FLE = lambda h: 11.13 + .660 * (h - 1.90)
FTE = lambda h: 13.09 - .289 * (h - .82)
RHINGE = 12.36
RUD0, RUD1 = .850, 1.735
FT = .020

# ---- tail plane: hangs a little ----
SX, SS, SZ, DROP = .665, 12.36, .055, math.radians(4.5)
SL = lambda x: 11.43 + .640 * (x - .70)
ST = lambda x: 12.97 - .070 * (x - .62)
STIP = 2.15
SU = lambda s: table([(11.3, .74), (12.0, .69), (12.6, .635), (13.0, .59)], s)[0]
stab_at = lambda x, s, h: (SX + (x - SX) * cos(DROP) + h * sin(DROP), s, SZ - (x - SX) * sin(DROP) + h * cos(DROP))

CANOPY = [(3.36, .05, .690), (3.46, .150, .735), (3.62, .235, .805), (3.90, .322, .925), (4.25, .385, 1.062), (4.60, .404, 1.150), (5.00, .411, 1.200), (S0, .412, 1.215)]
CS = [3.36, 3.39, 3.46, 3.54] + [3.62 + .11 * i for i in range(16)] + [S0]
CAN0 = half(S0, True, .412) - .012
BOWS = (4.28,)
DS, DZ = .45, -.03          # the pilot of the F-16 moved to here


def canopy_ring(s, grow=0.0, n=24):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .13 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


PX, OX = 2.38, 3.13        # pylons: tank, rocket
RX = 4.045                 # rocket on the wing tip
#        x, nose, z, length, radius, kind; fired in this order from both sides
ROCKETS = [(RX, 7.05, WZ(SPAN), 2.95, .0725, 'heat'), (OX, 7.02, -.500, 2.95, .0725, 'heat')]
TANK_AT = (PX, 6.55, -.660)
GUNS = [(e * .235, 1.83) for e in (1, -1)]


def build():
    P = {}
    b = Part('Body')
    ss = [0, .04, .10, .22, .36, .55, .80, 1.07, 1.35, 1.6, 1.9, 2.26, 2.6, 3.0, 3.36, 3.62, 3.80, 3.98, 4.28, 4.6, 5.0, S0, 5.7, 6.2, 6.8, 7.4, 8.2, 9.0, 9.7, 10.4, 11.1, 11.8, 12.4, 13.0]
    rings = [ring(s) for s in ss]; n = len(rings[0])
    b.loft(rings, SKIN, True, True, skip=lambda i, k: 3.98 <= ss[i] < S0 and (k < 5 or k >= n - 5))
    # ---- the back ----
    bs = [S0, 5.5, 5.65, 5.8, 6.0, 6.3, 6.65, 7.0, 7.5, 8.0, 8.6, 9.2, 9.8, 10.4, 11.0, 11.6, 12.2, 12.7, 13.1, 13.40]
    b.loft([back_ring(s)[::-1] for s in bs], SKIN, False, True)

    r = Part('r')
    # ---- intake and engine ----
    st = [5.29, 5.45, 5.75, 6.1, 6.5, 6.9, 7.3, 7.8, 8.4, 8.9, 9.4, 10.0, 10.6, 11.2, 11.8, 12.3, 12.7, 13.0, ES]
    lip = [raked(tube(T0, 1, i, at=T0 + a)) for i, a in ((.026, .030), (.018, -.008), (.010, -.018), (.003, -.012))]
    r.loft(lip + [raked(tube(s), blend(s)) for s in st], SKIN)
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    r.loft([raked(tube(T0, 1, .029, at=T0 + .028)), *(raked(tube(s, k, .032), blend(s)) for s, k in ((5.5, 1), (5.9, .98), (6.5, .94), (7.2, .88))), tube(7.8, .70)][::-1], INTAKE, True)
    circle = lambda s, q: [(EX + q * cos(math.radians(135) - 2 * pi * i / NT), s, EZ + q * sin(math.radians(135) - 2 * pi * i / NT)) for i in range(NT)]
    r.loft([circle(ES, ER), circle(ES + .015, ER - .012), circle(ES + .015, .20)], SKIN)
    # ---- plate in front of the wing ----
    rows = []
    for s in (5.86, 5.95, 6.05, 6.17, 6.30, 6.42, 6.52, 6.75, 7.0, 7.25, 7.43, 7.6, 7.75, 7.95, 8.1, 8.35, 8.6):
        xe, zt, zb = table(LEX, s); x0 = min(xe - .03, line([(7.2, .885), (8.0, .72)], s)); xx = [x0 + (xe - x0) * t for t in (0, .45, .75, .93)]
        f = lambda x: (1 - ((x - x0) / (xe - x0))**3)**.7
        rows.append([(x, s, zt * f(x)) for x in xx] + [(xe, s, 0)] + [(x, s, zb * f(x)) for x in reversed(xx)])
    r.loft(rows, SKIN, True, True)
    # ---- wing with flap and aileron, rail on the tip, pylons ----
    fl, al = Part('FlaperonR', (F0, HINGE(F0), WZ(F0))), Part('AileronR', (F2, HINGE(F2), WZ(F2)))
    wing(r, fl, al)
    zt = WZ(SPAN)
    r.loft([[(x0, s, zt - h), (x1, s, zt - h), (x1, s, zt + h), (x0, s, zt + h)] for s, x0, x1, h in ((7.28, 3.905, 3.920, .012), (7.50, 3.850, 3.965, .040), (8.4, 3.843, 3.972, .046), (9.72, 3.843, 3.972, .046), (9.85, 3.88, 3.94, .02))], SKIN, True, True)
    for x, s0, s1, z0, w in ((PX, 7.45, 9.25, -.425, .055), (OX, 7.75, 9.35, -.370, .045)): pylon(r, x, s0, s1, z0, WZ(x) - .035, w)
    r.loft([[(OX - w, s, -.427), (OX + w, s, -.427), (OX + w, s, -.427 + h), (OX - w, s, -.427 + h)] for s, w, h in ((7.38, .010, .03), (7.60, .034, .075), (9.62, .034, .075), (9.78, .015, .04))], SKIN, True, True)
    for x in (1.35, 1.95): r.spin((x, 9.02, WZ(x) - .045), (x, 9.42, WZ(x) - .050), [(0, .008), (.25, .028), (.75, .028), (1, .008)], SKIN, 5)      # hinges of the flap
    for x in (3.2, 3.55): r.tube((x, TE(x) - .01, WZ(x)), (x, TE(x) + .11, WZ(x) - .01), .005, .003, DARK, 3)
    # root of the tail plane, air inlets of the engine bay
    r.loft([[(x - w, s, z - h), (x + w, s, z - h), (x + w, s, z + h), (x - w, s, z + h)] for s, x, w, z, h in ((11.15, .68, .02, .02, .02), (11.55, .655, .055, .045, .055), (12.3, .610, .055, .055, .060), (12.75, .555, .05, .08, .045), (12.98, .515, .02, .11, .02))], SKIN, True, True)
    # gun in the upper nose: barrel in its trough
    x, s = GUNS[0]; zg = half(1.55, True, x)
    r.tube((x, 1.50, zg - .022), (x, 1.95, half(1.95, True, x) - .045), .024, .024, STEEL, 7)
    r.tube((x, 1.499, zg - .022), (x, 1.52, zg - .022), .015, .015, DARK, 6)
    b.join(r); b.join(r.mirror('l'))

    # ---- fin with the root in front ----
    full = lambda h: (h, FLE(h), FTE(h)); cut = lambda h: (RHINGE - FLE(h)) / (FTE(h) - FLE(h))
    hs = (RUD0 - .010, 1.15, 1.45, RUD1 + .010)
    surface(b, [full(.60), full(RUD0 - .010)], [0] * 2, [1] * 2, up_fin, FT)
    surface(b, [full(h) for h in hs], [0] * 4, [cut(h) for h in hs], up_fin, FT)
    surface(b, [full(RUD1 + .010), full(2.2), full(2.55), full(FH - .04), (FH, FLE(FH) + .03, FTE(FH) - .02)], [0] * 5, [1] * 5, up_fin, FT)
    rud = Part('Rudder', (0, RHINGE, RUD0)); hs = (RUD0, 1.15, 1.45, RUD1)
    surface(rud, [full(h) for h in hs], [cut(h) + .009 for h in hs], [1] * 4, up_fin, FT)
    P['Rudder'] = rud
    ridge = []
    for s, w, z in ((9.95, .012, .975), (10.2, .022, .985), (10.42, .028, 1.045), (10.6, .032, 1.130), (10.76, .036, 1.26), (10.9, .034, 1.36), (11.15, .012, 1.36)):
        zb = table(BACK, s)[2] - .05
        ridge.append([(w * 1.9, s, zb), (w, s, zb + (z - zb) * .5), (w * .3, s, z), (-w * .3, s, z), (-w, s, zb + (z - zb) * .5), (-w * 1.9, s, zb)])
    b.loft(ridge, SKIN, True, True)
    # box of the rudder drive, lamp and aerials
    b.loft([[(-w, s, 1.755), (w, s, 1.755), (w, s, 1.875), (-w, s, 1.875)] for s, w in ((12.18, .030), (12.30, .042), (12.60, .034), (12.80, .010))], SKIN, True, True)
    b.spin((0, 12.50, 2.80), (0, 12.62, 2.80), [(0, .016), (.6, .016), (1, .006)], LIGHT, 5)

    # ---- frame of the canopy ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, top = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, min(w + .045, table(BODY, s)[0] * .985))
            q = [(e * (w + .050), s, z2 - .030), (e * (w + .026), s, z + .010), (e * (w + .006), s, z + .040), (e * (w - .026), s, z + .040)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    s0 = CANOPY[0][0]; zf = half(s0, True, .03)
    b.loft([[(.100, s0, zf - .02), (.076, s0, zf + .010), (.056, s0, zf + .040), (-.056, s0, zf + .040), (-.076, s0, zf + .010), (-.100, s0, zf - .02)],
            [(.03, s0 - .15, zf - .05), (.025, s0 - .15, zf - .045), (.02, s0 - .15, zf - .038), (-.02, s0 - .15, zf - .038), (-.025, s0 - .15, zf - .045), (-.03, s0 - .15, zf - .05)]], SKIN, closed=False)
    for s, w in ((BOWS[0], .085), (S0 - .055, .055)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.022)], canopy_ring(s, .011), canopy_ring(min(s + w, S0), .011), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.022)]], SKIN, closed=False)

    # ---- small things ----
    b.spin((0, .06, -.119), (0, -.64, -.119), [(0, .030), (.10, .020), (.80, .014), (.82, .009), (1, .005)], STEEL, 8)      # probe
    blade = lambda x, s, z, h, L: plate(b, [(x - .010, s, z), (x - .010, s + L, z), (x - .010, s + L * 1.05, z + h), (x - .010, s + L * .6, z + h)], (.020, 0, 0), SKIN)
    top = lambda s: table(BACK, s)[2] - .02
    low = lambda s: half(s, False, 0) + .02
    blade(0, 5.72, top(5.72), .13, .10); blade(0, 7.30, top(7.4), .16, .17); blade(0, 1.42, low(1.42), -.11, .12); blade(0, 2.02, low(2.02), -.17, .14); blade(0, 5.05, low(5.05), -.13, .13)
    for s in (6.85, 7.62): b.spin((0, s, top(s) + .010), (0, s, top(s) + .045), [(0, .062), (.6, .055), (1, .025)], SKIN, 8)
    for e in (1, -1):
        b.spin((e * .395, 2.12, .12), (e * .48, 2.05, .11), [(0, .020), (.6, .012), (1, .005)], STEEL, 6)
        b.spin((e * (outside(6.35, .16) - .02), 6.28, .16), (e * (outside(6.55, .16) + .005), 6.62, .16), [(0, .006), (.3, .030), (.7, .030), (1, .006)], SKIN, 6)      # lamp on the side
    b.tube((0, 10.35, -.150), (0, 11.72, -.115), .024, .021, STEEL, 7); b.box(-.040, .040, 11.68, 11.83, -.175, -.095, STEEL, .7, .04)      # hook
    # fins under the engines' front end
    for e in (1, -1): plate(b, [(e * .30 - .006, 9.95, -.13), (e * .30 - .006, 10.75, -.09), (e * .30 - .006, 10.70, -.19), (e * .30 - .006, 10.25, -.21)], (.012, 0, 0), SKIN)
    # air brakes below the belly
    P['Body'] = b
    P['FlaperonR'], P['FlaperonL'] = fl, fl.mirror('FlaperonL')
    P['AileronR'], P['AileronL'] = al, al.mirror('AileronL')

    # ---- tail planes ----
    sr = Part('StabR', stab_at(SX, SS, 0))
    surface(sr, [(x, SL(x), ST(x)) for x in (.690, 1.0, 1.55, 2.08)] + [(STIP, SL(STIP) + .02, ST(STIP) - .01)], [0] * 5, [1] * 5, stab_at, .021)
    sr.tube(stab_at(.50, SS, 0), stab_at(.72, SS, 0), .050, .050, STEEL, 7)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')

    # ---- tanks ----
    x, s, z = TANK_AT; tk = Part('TankR', (x, s + 1.95, z))
    tk.spin((x, s, z), (x, s + 3.95, z), [(0, .010), (.012, .035), (.05, .095), (.11, .155), (.19, .207), (.28, .232), (.38, .240), (.60, .240), (.72, .215), (.84, .155), (.94, .075), (1, .012)], SKIN, 14)
    for q in range(3):
        w = -pi / 2 + (q - 1) * 2 * pi / 3
        plate(tk, [(x + rr * cos(w), s + d, z + rr * sin(w)) for rr, d in ((.08, 3.42), (.04, 3.84), (.27, 3.92), (.27, 3.72))], (-.010 * sin(w), 0, .010 * cos(w)), SKIN)
    P['TankR'], P['TankL'] = tk, tk.mirror('TankL')

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(-.075, 3.70, .74), (.075, 3.70, .74), (.065, 3.79, .865), (-.065, 3.79, .865)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    T = ((3.60, .22, .10, .58), (4.0, .30, -.08, .62), (4.6, .33, -.08, .65), (S0 - .02, .34, -.05, .68))
    c.loft([tub(*q) for q in T], COCKPIT, closed=False)
    c.add(tub(*T[-1]), [(3, 2, 1, 0)], COCKPIT); c.add(tub(*T[0]), [(0, 1, 2, 3)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = []
        for s in (3.72, 4.0, 4.3, 4.6, 5.0, S0 - .02):
            wc = table(CANOPY, s)[0]
            q.append([(e * line([(a[0], a[1]) for a in T], s), s, line([(a[0], a[3]) for a in T], s)), (e * (wc - .010), s, half(s, True, wc) + .032)])
        c.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    c.loft([[(x, s, z) for x, z in ((-w, h - .10), (-w, h * .97), (-w * .55, h + .04), (w * .55, h + .04), (w, h * .97), (w, h - .10))] for s, w, h in ((3.52, .13, .64), (3.66, .21, .69), (3.88, .27, .70))], DARK, True, True)
    c.box(-.085, .085, 3.60, 3.84, .72, .765, DARK, .8, .05)
    for x in (-.083, .073): c.box(x, x + .010, 3.70, 3.80, .74, .87, DARK, 1, .06)
    g18.crew(c, DS, DZ)
    wall = [(x * .97, S0 - .03, z - .012) for x, _, z in canopy_ring(S0)]      # wall behind the seat
    c.add([(x, s, z) for x, s, z in wall], [tuple(range(len(wall)))], DARK); c.add([(x, s, z) for x, s, z in wall], [tuple(reversed(range(len(wall))))], DARK)
    c.box(-.24, .24, S0 - .16, S0 - .035, .60, .98, DARK, .7)
    for e in (1, -1):
        c.tube((e * .20, 5.02, .66), (e * .13, S0 - .06, .98), .016, .013, METAL, 6)
    for x, z in ((.19, .935), (-.19, .935), (0, 1.02)): c.box(x - .05, x + .05, 4.335, 4.35, z - .022, z + .022, METAL)      # mirrors
    P['Cockpit'] = c

    # ---- nozzles: two small ones; long smooth sleeve, short petals ----
    z = Part('NozzleR', (EX, ES, EZ)); Q = 12
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.07, 1, 0), (.085, 0, .2), (.35, -.06, .8), (.65, -.06, .8), (.985, 0, .2)):
                a = 2 * pi * (i + t) / Q; w = q - gap * g_
                out.append((EX + w * cos(a), ES + s + saw * e, EZ + w * sin(a)))
        return out
    z.loft([noz(-.01, .272), noz(.012, .277), noz(.10, .277), noz(.105, .270), noz(.118, .270), noz(.123, .277), noz(.20, .276), noz(.205, .266, .006), noz(.215, .266, .010),
            noz(.30, .262, .012), noz(.40, .252, .012), noz(.47, .240, .010, .010), noz(.485, .235, .008, .014)], METAL)
    z.loft([noz(.485, .235, .008, .014), noz(.485, .226, .005, .014), noz(.36, .238, .005), noz(.20, .240, .004), noz(.02, .235), noz(-.25, .225)], HOT)
    z.loft([noz(-.25, .225), noz(-.28, .13), noz(-.36, .045)], HOT, False, True)
    at = lambda q, a, s: (EX + q * cos(a), ES + s, EZ + q * sin(a))
    for i in range(10):
        a = 2 * pi * i / 10; z.tube(at(.05, a, -.15), at(.215, a, -.12), .007, .007, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.115, .175): z.loft([circ(-.09, q), circ(-.11, q - .011), circ(-.11, q + .011), circ(-.09, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- 4 rockets ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); missile(p, x * e, s, zz, L, q, kind); P[p.name] = p

    # ---- landing gear: one wheel on every leg, as on the real jet ----
    NS, w0 = 3.52, G + .235
    ng = Part('GearNose', (0, 3.72, -.30))
    wheel(ng, (0, NS, w0), .235, .15)
    ng.tube((0, 3.72, -.26), (0, 3.60, -.72), .052, .047, WHITE, 11); ng.tube((0, 3.61, -.69), (0, 3.565, w0 + .30), .033, .033, STEEL, 9)
    ng.box(-.115, .115, 3.52, 3.60, w0 + .265, w0 + .325, WHITE)
    for e in (1, -1):
        ng.loft([[(e * .102 - .013, a - w, z_), (e * .102 + .013, a - w, z_), (e * .102 + .013, a + w, z_), (e * .102 - .013, a + w, z_)] for z_, a, w in ((w0 - .035, NS, .024), (w0 + .08, NS + .008, .030), (w0 + .30, NS + .040, .036))], WHITE, True, True)      # fork
        ng.tube((e * .080, NS, w0), (e * .128, NS, w0), .026, .022, STEEL, 6)
        ng.tube((e * .115, 4.22, -.31), (e * .035, 3.645, -.60), .017, .017, WHITE, 6)
        ng.tube((e * .030, 3.75, -.30), (e * .042, 3.585, -.90), .007, .007, DARK, 3)
        for q in range(6):
            a = pi * q / 3; ng.tube((e * .05, NS + .07 * cos(a), w0 + .07 * sin(a)), (e * .064, NS + .07 * cos(a), w0 + .07 * sin(a)), .009, .009, STEEL, 3)
    ng.spin((0, 3.53, -.56), (0, 3.60, -.56), [(0, .060), (1, .040)], LIGHT, 11)
    for q in (.10, .55, .93): ng.spin((0, 3.72 - .12 * q, -.26 - .46 * q), (0, 3.72 - .12 * q - .008, -.26 - .46 * q - .035), [(0, .062), (1, .062)], STEEL, 10)
    for a, c_ in (((0, 3.655, -.68), (0, 3.775, -.76)), ((0, 3.775, -.76), (0, 3.60, w0 + .30))): ng.tube(a, c_, .017, .014, STEEL, 5)
    P['GearNose'] = ng
    MS, X, w1 = 8.62, 1.90, G + .325
    mg = Part('GearMainR', (1.72, 8.55, -.05)); u, v = (1.72, 8.55, -.03), (1.755, 8.58, -.60); hub = (1.765, MS, w1)
    wheel(mg, (X, MS, w1), .325, .20)
    mg.tube(u, v, .068, .060, WHITE, 12); mg.tube((1.753, 8.578, -.56), hub, .042, .042, STEEL, 10)
    mg.tube(hub, (X + .115, MS, w1), .042, .034, STEEL, 8)
    mg.tube((1.02, 8.58, -.16), (1.74, 8.57, -.52), .030, .027, WHITE, 8)      # side brace to the fuselage
    mg.tube((1.70, 8.98, -.06), (1.75, 8.60, -.47), .026, .022, WHITE, 7)
    for q in (.22, .60, .92): p0 = [i_ + (j - i_) * q for i_, j in zip(u, v)]; p1 = [i_ + (j - i_) * (q + .06) for i_, j in zip(u, v)]; mg.spin(p0, p1, [(0, .077), (1, .077)], STEEL, 10)
    for a, c_ in (((1.755, 8.64, -.57), (1.76, 8.83, -.70)), ((1.76, 8.83, -.70), (1.765, 8.67, w1 + .05))): mg.tube(a, c_, .022, .018, STEEL, 6)
    mg.spin((X - .125, MS, w1), (X - .070, MS, w1), [(0, .14), (.5, .18), (1, .18)], DARK, 12)
    for q in range(8):
        a = pi * q / 4; c_ = (MS + .11 * cos(a), w1 + .11 * sin(a)); mg.tube((X + .052, *c_), (X + .068, *c_), .012, .012, STEEL, 3)
    mg.tube((1.69, 8.48, -.06), (1.70, 8.50, -.60), .009, .009, DARK, 3); mg.tube((1.70, 8.50, -.60), (1.74, 8.56, w1 + .06), .009, .009, DARK, 3)
    plate(mg, [(1.835, 8.33, -.09), (1.835, 8.86, -.09), (1.850, 8.80, -.66), (1.850, 8.42, -.66)], (.014, 0, 0), WHITE)      # cover on the leg
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.17, 3.8, -.31))
    plate(dn, [(.165, 3.10, -.318), (.165, 4.15, -.312), (.225, 4.10, -.55), (.225, 3.16, -.55)], (.014, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (.22, 8.6, -.23))
    plate(dm, [(.215, 8.18, -.222), (.215, 9.02, -.200), (.160, 8.96, -.62), (.160, 8.24, -.64)], (.014, 0, 0), SKIN)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # ---- dark wells ----
    w = Part('GearWells')
    def well(x0, x1, s0, s1, f, e=1, m=6):
        q = [[(e * (x0 + (x1 - x0) * i / 4), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 4) - .006) for i in range(5)] for j in range(m + 1)]
        w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.155, .155, 3.10, 4.15, lambda s, x: half(s, False, abs(x)))
    def wing_low(s, x):
        ch = TE(x) - LE(x); return WZ(x) - g18.g16.shape((s - LE(x)) / ch) * WT * ch
    for e in (1, -1):
        well(.225, .62, 8.18, 9.02, lambda s, x: min(low_tube(s, x), half(s, False, x)), e)
        well(.86, 1.80, 8.40, 8.80, wing_low, e, 4)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}
    print(len(P), t, sum(t.values()))
