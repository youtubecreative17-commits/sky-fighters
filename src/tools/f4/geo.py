"""Shape of the F-4E Phantom II (two seats) in metres, after the reference sheet of 26 Dec and, where the sheet is wrong, the real jet:
x = right wing, s = distance back from the nose tip (the air probe stands in front of it), z = up (0 = inner wing). Places were measured on
the drawing of aerospaceweb.org (span 11.7 m). Tools come from the F-16, crew and bombs from the F/A-18; build.py makes the meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, pylon, wheel, plate, round_off, shape = g18.Part, g18.table, g18.surface, g18.pylon, g18.wheel, g18.plate, g18.round_off, g18.g16.shape
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
MID, LIFT = 9.5, -.39                # middle of the jet: from the nose, below the inner wing
G = -1.56                             # the ground under the wheels
EX, EZ, ER, ES = .585, .06, .490, 14.22      # middle and radius of an engine at the back, where the nozzle starts
NK, NL = .755, .60                    # nozzle: width and length against the one of the F-16
sin, cos, pi = math.sin, math.cos, math.pi


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage without its back: s, half width, top, middle, bottom.  Behind the engines it is the tail boom ----
BODY = [
    (0.00, .014, -.016, -.03, -.044), (0.10, .066, .042, -.025, -.092), (0.40, .182, .175, .0, -.178), (0.90, .345, .370, .06, -.250), (1.41, .455, .525, .12, -.285),
    (2.10, .535, .690, .19, -.305), (2.80, .580, .830, .25, -.315), (3.40, .605, .950, .31, -.315), (4.10, .620, 1.060, .37, -.310), (5.00, .630, 1.160, .42, -.300),
    (6.00, .635, 1.270, .47, -.290), (6.78, .640, 1.360, .50, -.290), (8.00, .650, 1.40, .55, -.300), (10.0, .650, 1.38, .60, -.320), (12.0, .640, 1.36, .70, -.340),
    (13.3, .650, 1.36, .86, -.320), (14.2, .655, 1.36, .98, -.250), (15.0, .580, 1.36, 1.04, -.060), (16.0, .455, 1.36, 1.10, .255), (17.0, .315, 1.39, 1.18, .610),
    (18.0, .160, 1.45, 1.30, 1.040), (18.62, .062, 1.49, 1.40, 1.310)]
ANG = [math.radians(a) for a in range(0, 82, 9)]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s)
    h = (zt - ze) if up else (ze - zb)
    n = 2.1 if up else table([(0, 2.0), (3, 2.2), (5, 2.7), (12.5, 2.7), (14.0, 1.6), (15.0, 1.25), (17, 1.45), (18.6, 2.0)], s)[0]
    a = h * max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + a if up else ze - a


def ring(s):
    b, _, ze, _ = table(BODY, s)
    xx = [b * sin(a) for a in ANG] + [b * sin(math.radians(86))]
    r = [(x, s, half(s, True, x)) for x in xx] + [(b, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- back: goes on from the canopy to the end of the tail.  s, half width, foot, top ----
S0 = 6.78
BACK = [(S0, .425, 1.0, 1.805), (7.3, .520, 1.10, 1.805), (8.0, .590, 1.00, 1.795), (9.0, .620, .95, 1.785), (11.0, .620, .95, 1.770), (13.0, .600, .95, 1.750), (14.2, .560, .97, 1.735),
        (15.0, .500, 1.00, 1.725), (16.0, .400, 1.05, 1.705), (17.0, .280, 1.13, 1.675), (18.0, .145, 1.26, 1.620), (18.62, .055, 1.38, 1.555)]


def back_ring(s, n=28):
    w, zb, zt = table(BACK, s)
    f = max(0, 1 - (s - S0) / 1.3)
    zb = zb + (CAN0 - zb) * f**2          # starts exactly where the glass ends
    e = .9 - .10 * (1 - f)
    return [(w * cos(a) * (1 + .11 * f * sin(a)**3), s, zb + (zt - zb) * sin(a)**e) for a in (pi * k / n for k in range(n + 1))]


# ---- engine tube: a raked box with round corners at the intake, round at the nozzle ----
# s, top inner x,z, top outer x,z, bottom outer x,z, bottom inner x,z, corner radius, share of the circle, its radius
T0, ZT = 5.50, 1.06
TUBE = [
    (T0, .775, 1.075, 1.335, 1.01, 1.350, -.135, .775, -.195, .10, 0, .52),
    (6.30, .765, 1.120, 1.365, 1.06, 1.375, -.170, .765, -.225, .12, 0, .52),
    (7.20, .650, 1.165, 1.335, 1.10, 1.345, -.200, .600, -.260, .16, 0, .52),
    (8.50, .400, 1.190, 1.280, 1.11, 1.280, -.235, .300, -.290, .20, 0, .52),
    (10.5, .150, 1.190, 1.245, 1.08, 1.250, -.290, .060, -.330, .22, 0, .52),
    (12.2, .040, 1.175, 1.230, 1.06, 1.235, -.350, .020, -.390, .26, .10, .53),
    (13.2, .010, 1.130, 1.200, .980, 1.200, -.420, .010, -.440, .32, .45, .53),
    (13.8, .010, .900, 1.150, .720, 1.150, -.450, .010, -.460, .36, .85, .515),
    (ES, .010, .660, 1.120, .660, 1.120, -.460, .010, -.460, .36, 1, ER)]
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


RAKE = .42          # the upper lip stands this much in front of the lower one
def raked(ring, k=1.0): return [(x, s + RAKE * k * min(1, max(0, (ZT - z) / 1.25)), z) for x, s, z in ring]
def blend(s): return max(0, 1 - (s - T0) / 2.5)      # the slope of the lip fades out along the tube


# ---- wing: flat inside, the outer part bends up 12 degrees and has a tooth in front ----
XR, XF = 1.22, 4.12                       # root, fold
past = lambda d: (d + abs(d)) / 2       # 0 before the fold; also for whole arrays (paint.py)
LE = lambda x: 7.18 + 1.09 * (x - XR) + (x > XF) * (-.16 + .235 * (x - XF))
TE = lambda x: 12.76 + .215 * (x - XR)
HINGE = lambda x: 11.70 + .325 * (x - 1.25)
WZ = lambda x: .2126 * past(x - XF)
F0, F1, F2, F3 = 1.30, 2.60, 2.62, 4.07      # flap, aileron
SPAN = 5.855
WT = .0215


def wing(part, flap, ail):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(.95), full(XR), full(F0 - .012)], [0] * 3, [1] * 3, put, WT)
    for x0, x1, mid in ((F0 - .012, F1 + .010, (1.7, 2.15)), (F1 + .010, F3 + .012, (3.1, 3.6))):
        a = [full(x) for x in (x0, *mid, x1)]
        surface(part, a, [0] * 4, [cut(q) for q in a], put, WT)
    surface(part, [full(F3 + .012), full(XF)], [0] * 2, [1] * 2, put, WT)
    o = XF + 1e-4
    tip = [full(o), full(4.7), full(5.3), full(5.70), (5.80, LE(5.80) + .05, TE(5.80)), (SPAN, LE(SPAN) + .22, TE(SPAN) - .05)]
    surface(part, tip, [0] * 6, [1] * 6, put, .0205)
    for p, xs in ((flap, (F0, 1.7, 2.15, F1)), (ail, (F2, 3.1, 3.6, F3))):
        a = [full(x) for x in xs]
        surface(p, a, [cut(q) + .006 for q in a], [1] * 4, put, WT)


wing_low = lambda s, x: WZ(x) - shape(min(1, max(0, (s - LE(x)) / (TE(x) - LE(x))))) * WT * (TE(x) - LE(x))

# ---- fin: one, upright; h = z ----
FX, FZ, FH = 0.0, 0.0, 3.46
up_fin = lambda h, s, t: (t, s, h)
FLE = lambda h: 13.65 + 2.02 * (h - 1.77)
FTE = lambda h: 18.52 + 0 * h
RHINGE = lambda h: 17.00 + .577 * (h - 1.70)
RUD0, RUD1 = 1.78, 3.04
FT = .0185

# ---- tail plane: hangs down 23 degrees ----
SX, SS, SZ, DROP = .30, 17.25, 1.06, math.radians(23.25)
SL = lambda x: 16.08 + .86 * (x - .46) if x > .46 else 16.08 + 2.95 * (.46 - x)
ST = lambda x: 18.06 + .15 * (x - .15)
STIP = 2.72          # along the plane
stab_at = lambda x, s, h: (SX + (x - SX) * cos(DROP) + h * sin(DROP), s, SZ - (x - SX) * sin(DROP) + h * cos(DROP))

CANOPY = [(3.26, .05, .930), (3.38, .160, .990), (3.60, .260, 1.120), (3.90, .335, 1.310), (4.30, .390, 1.520), (4.80, .418, 1.670), (5.38, .428, 1.765), (5.90, .430, 1.805), (6.40, .428, 1.815), (S0, .425, 1.805)]
CS = [3.26, 3.30, 3.38, 3.48] + [3.60 + .1325 * i for i in range(24)] + [S0]
CAN0 = half(S0, True, .425) - .012
BOWS = ((4.24, .095), (5.34, .235), (6.67, .115))


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .11 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


def fins(p, x, s, z, sets, t=.008, m=WHITE):
    """four flat fins in a cross; sets = outlines (distance from the axis, place along the rocket)"""
    for q in range(4):
        w = pi / 4 + q * pi / 2; d = (cos(w), sin(w)); n = (-d[1] * t, d[0] * t)
        for a in sets:
            k = len(a); v = [(x + d[0] * r + n[0] * e, s + f, z + d[1] * r + n[1] * e) for e in (1, -1) for r, f in a]
            p.add(v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], m)


def aim7(p, x, s, z):
    """Sparrow: the big one, half inside the belly; large wings in the middle, fins at the tail"""
    r, L = .102, 3.66
    p.spin((x, s, z), (x, s + .52, z), [(0, .02 * r), (.08, .22 * r), (.25, .52 * r), (.5, .79 * r), (.75, .95 * r), (1, r)], SEEKER, 11)
    p.spin((x, s + .52, z), (x, s + L, z), [(0, r), (.98, r), (1, r * .85)], WHITE, 11)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), r * .62, r * .56, DARK, 8)
    fins(p, x, s, z, [[(.09, 1.32), (.09, 1.78), (.20, 1.76), (.46, 1.70), (.46, 1.62)], [(.09, 3.12), (.09, 3.56), (.40, 3.56), (.40, 3.44)]], .010)


def aim9(p, x, s, z):
    """Sidewinder: glass eye, pointed rudders in front, wings with rollers at the tail"""
    r, L = .068, 2.87
    p.ball((x, s + .035, z), (.040, .040, .040), DARK, 6, 4)
    p.spin((x, s + .03, z), (x, s + .22, z), [(0, .038), (.3, .050), (.7, .062), (1, r)], SEEKER, 9)
    p.spin((x, s + .22, z), (x, s + L, z), [(0, r), (.97, r), (1, r * .86)], WHITE, 9)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), r * .62, r * .56, DARK, 8)
    fins(p, x, s, z, [[(.06, .34), (.06, .62), (.19, .62), (.20, .55)], [(.06, 2.26), (.06, 2.78), (.26, 2.80), (.26, 2.55)]])


PX, OX = 2.07, 3.44                        # inner pylon (two rockets and a bomb), outer pylon (tank)
RD, RZ = .225, -.255                       # the Sidewinders hang on both sides of the inner pylon
#        x, nose, z, length, radius, kind; fired in this order from both sides: Sidewinders first
ROCKETS = [(PX + RD, 7.72, RZ, 2.87, .068, 'aim9'), (PX - RD, 7.72, RZ, 2.87, .068, 'aim9'), (.50, 9.85, -.392, 3.66, .102, 'aim7'), (.42, 5.55, -.345, 3.66, .102, 'aim7')]
KIND = {'aim9': aim9, 'aim7': aim7}
BOMB_AT = (PX, 8.05, -.765)
TANK_AT = (OX, 7.75, -.700)
CREW = ((.36, .455), (1.83, .515))


def build():
    P = {}
    b = Part('Body')
    ss = [0, .04, .10, .22, .40, .65, .90, 1.15, 1.41, 1.75, 2.1, 2.45, 2.8, 3.1, 3.26, 3.48, 3.75, 4.05, 4.3, 4.6, 5.0, 5.4, 5.8, 6.2, 6.6, S0, 7.3, 8.0, 9.0, 10.0, 11.0, 12.0, 12.7, 13.3, 13.8, 14.2, 14.6, 15.0, 15.5, 16.0, 16.5, 17.0, 17.5, 18.0, 18.35, 18.62]
    rings = [ring(s) for s in ss]; n = len(rings[0])
    b.loft(rings, SKIN, True, True, skip=lambda i, k: 4.05 <= ss[i] < 6.6 and (k < 5 or k >= n - 5))
    bs = [S0, 6.9, 7.05, 7.25, 7.5, 7.8, 8.2, 8.8, 9.5, 10.3, 11.2, 12.1, 13.0, 13.7, 14.4, 15.0, 15.6, 16.2, 16.8, 17.4, 18.0, 18.35, 18.62]
    b.loft([back_ring(s)[::-1] for s in bs], SKIN, False, True)

    r = Part('r')
    # ---- intake and engine tube ----
    st = [T0, 5.7, 6.0, 6.3, 6.7, 7.2, 7.8, 8.5, 9.4, 10.4, 11.4, 12.2, 12.7, 13.1, 13.45, 13.8, 14.05, ES]
    lip = [raked(tube(T0, 1, i, at=T0 + a)) for i, a in ((.036, .040), (.027, -.010), (.017, -.028), (.008, -.028), (.002, -.012))]
    r.loft(lip + [raked(tube(s), blend(s)) for s in st], SKIN)
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    r.loft([raked(tube(T0, 1, .039, at=T0 + .037)), *(raked(tube(s, k, .045), blend(s)) for s, k in ((5.8, 1), (6.4, .97), (7.2, .92), (8.2, .86))), tube(9.2, .70)][::-1], INTAKE, True)
    circle = lambda s, q: [(EX + q * cos(math.radians(135) - 2 * pi * i / NT), s, EZ + q * sin(math.radians(135) - 2 * pi * i / NT)) for i in range(NT)]
    r.loft([circle(ES, ER), circle(ES + .02, ER - .015), circle(ES + .02, .38)], SKIN)
    # ---- plate in front of the intake: it keeps the slow air of the fuselage out; behind it the ramp that turns inwards ----
    r.loft([[(x0, s + .36 * (1.03 - z) / 1.2, z) for x0, z in ((xi, -.17), (xo, -.17), (xo, 1.03), (xi, 1.03))] for s, xi, xo in ((4.72, .708, .714), (4.80, .698, .726), (5.30, .698, .738), (5.55, .690, .790), (6.10, .690, .900), (6.60, .70, .92))], SKIN, True, True)
    for z in (.12, .72): r.box(.55, .71, 5.25, 5.9, z - .02, z + .02, SKIN)      # the stays that hold it
    # the gap between the fuselage and the intake closes behind the cockpit
    r.loft([[(.45, s, z0), (x1, s, z0), (x1, s, z1), (.45, s, z2)] for s, x1, z0, z1, z2 in ((6.05, .68, .25, .60, .62), (6.35, .80, -.10, 1.04, half(6.35, True, .45) - .02), (6.8, .80, -.18, 1.13, half(6.8, True, .45) + .01), (7.4, .80, -.2, 1.15, half(7.4, True, .45) + .02), (8.4, .60, -.2, 1.16, 1.17))], SKIN, True, True)
    # ---- wing with flap and aileron ----
    fl, al = Part('FlaperonR', (F0, HINGE(F0), 0)), Part('AileronR', (F2, HINGE(F2), 0))
    wing(r, fl, al)
    # inner pylon with the rails of the Sidewinders and the bomb carrier, outer pylon
    pylon(r, PX, 8.15, 10.65, -.52, -.035, .062)
    r.box(PX - .055, PX + .055, 8.55, 10.25, -.612, -.50, SKIN, 1.25, .05)
    for e in (1, -1):
        x = PX + e * (RD - .068 - .030)
        r.loft([[(x - .030, s, RZ - h), (x + .030, s, RZ - h), (x + .030, s, RZ + h), (x - .030, s, RZ + h)] for s, h in ((7.98, .012), (8.12, .038), (10.35, .038), (10.48, .015))], SKIN, True, True)
        for s in (8.75, 9.95): r.box(*sorted((PX + e * .02, x)), s, s + .22, RZ - .045, RZ + .045, SKIN)
    pylon(r, OX, 9.15, 11.55, -.385, -.03, .055)
    # hinges of the wing below, fold with its fairing
    for x in (1.95, 3.0, 3.75):
        h = HINGE(x); r.spin((x, h - .32, wing_low(h - .3, x) + .005), (x, h + .30, wing_low(h + .2, x) - .005), [(0, .008), (.25, .030), (.7, .030), (1, .008)], SKIN, 5)
    for x in (4.6, 5.0, 5.4): r.tube((x, TE(x) - .01, WZ(x)), (x, TE(x) + .11, WZ(x) - .01), .005, .003, DARK, 3)
    # ---- small things: air scoops on the nose, outlets, light on the intake ----
    r.loft([[(half_x(s, .02) - .02, s, .02 - h), (half_x(s, .02) + w, s, .02 - h * .8), (half_x(s, .02) + w, s, .02 + h * .8), (half_x(s, .02) - .02, s, .02 + h)] for s, w, h in ((1.80, .055, .055), (2.0, .052, .055), (2.42, .002, .03))], SKIN, True, True)
    x = half_x(1.80, .02); r.add([(x - .005, 1.797, -.022), (x + .042, 1.797, -.016), (x + .042, 1.797, .056), (x - .005, 1.797, .062)], [(0, 1, 2, 3)], DARK)
    r.spin((half_x(3.0, .42) - .01, 3.0, .42), (half_x(3.0, .42) + .10, 2.93, .42), [(0, .020), (.6, .013), (1, .005)], STEEL, 6)
    # the fairing over the root of the tail plane
    r.loft([[(x - w, s, z - h), (x + w, s, z - h), (x + w, s, z + h), (x - w, s, z + h)] for s, x, w, z, h in ((15.4, .47, .01, 1.12, .02), (15.75, .445, .045, 1.10, .07), (16.05, .415, .045, 1.09, .08), (16.3, .36, .02, 1.08, .03))], SKIN, True, True)
    b.join(r); b.join(r.mirror('l'))

    # ---- fin ----
    full = lambda h: (h, FLE(h), FTE(h)); cut = lambda h: (RHINGE(h) - FLE(h)) / (FTE(h) - FLE(h))
    hs = (RUD0 - .012, 2.2, 2.65, RUD1 + .012)
    surface(b, [full(1.42), full(RUD0 - .012)], [0] * 2, [1] * 2, up_fin, FT)
    surface(b, [full(h) for h in hs], [0] * 4, [cut(h) for h in hs], up_fin, FT)
    surface(b, [full(RUD1 + .012), full(3.25), full(3.40), (FH, FLE(FH) + .09, FTE(FH) - .02)], [0] * 4, [1] * 4, up_fin, FT)
    rud = Part('Rudder', (0, RHINGE(RUD0), RUD0)); hs = (RUD0, 2.2, 2.65, RUD1)
    surface(rud, [full(h) for h in hs], [cut(h) + .009 for h in hs], [1] * 4, up_fin, FT)
    P['Rudder'] = rud
    h = 2.72; b.spin((0, FLE(h) + .10, h), (0, FLE(h) - .42, h), [(0, .032), (.35, .026), (.40, .016), (1, .011)], STEEL, 6)      # air probe on the fin
    b.spin((0, 18.35, 3.20), (0, 18.66, 3.20), [(0, .014), (.3, .034), (.8, .034), (1, .015)], SKIN, 6)
    b.spin((0, 18.50, 1.44), (0, 18.86, 1.47), [(0, .055), (.6, .045), (1, .018)], SKIN, 7)

    # ---- frame of the canopies ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, top = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, w + .05)
            k = 1 - min(1, max(0, (s - 6.3) / .48))      # the frame sinks into the back
            q = [(e * (w + .058 * k + .002), s, z2 - .034), (e * (w + .03 * k + .004), s, z + .012 * k), (e * (w + .006), s, z + .045 * k), (e * (w - .03), s, z + .045 * k)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    s0 = CANOPY[0][0]; zf = half(s0, True, .03)
    b.loft([[(.115, s0, zf - .02), (.09, s0, zf + .012), (.060, s0, zf + .045), (-.060, s0, zf + .045), (-.09, s0, zf + .012), (-.115, s0, zf - .02)],
            [(.06, s0 - .08, zf - .04), (.05, s0 - .08, zf - .03), (.04, s0 - .08, zf - .024), (-.04, s0 - .08, zf - .024), (-.05, s0 - .08, zf - .03), (-.06, s0 - .08, zf - .04)]], SKIN, closed=False)
    for s, w in BOWS:
        i0, i1 = canopy_ring(s, -.025), canopy_ring(s + w, -.025)
        b.loft([i0, canopy_ring(s, .014), canopy_ring(s + w, .014), i1, i0], SKIN, closed=False)      # also closed on the inside
    q = canopy_ring(6.72, -.022); b.add(q, [tuple(range(len(q)))], DARK)      # wall behind the second pilot
    # the flat front pane stands between two posts
    for e in (1, -1):
        rows = []
        for s in (3.40, 3.55, 3.75, 3.95, 4.12, 4.26):
            q = canopy_ring(s, .010); i = canopy_ring(s, -.018); k = (9, 10) if e > 0 else (18, 19)
            rows.append([q[k[0]], q[k[1]], i[k[1]], i[k[0]]][::-1])
        b.loft(rows, SKIN, True, True)
    # ---- nose: air probe, gun with its fairing below, angle vane ----
    b.spin((0, .06, -.028), (0, -.82, -.028), [(0, .042), (.10, .030), (.45, .021), (.47, .016), (.97, .012), (1, .005)], STEEL, 6)
    gun = [(1.12, .150, .20), (1.20, .180, .255), (1.45, .205, .310), (1.90, .215, .340), (2.50, .210, .330), (3.00, .180, .270), (3.40, .125, .160), (3.72, .03, .03)]
    b.loft([[(w * cos(a), s, half(s, False, 0) + .07 - (h + .07) * sin(a)**.85) for a in (pi * k / 14 for k in range(15))] for s, w, h in gun], SKIN, True, True)
    zg = half(1.12, False, 0) - .105
    b.spin((0, 1.105, zg), (0, 1.30, zg), [(0, .083), (1, .083)], DARK, 9)
    for q in range(6): a = pi * q / 3; b.tube((.045 * cos(a), 1.085, zg + .045 * sin(a)), (.045 * cos(a), 1.20, zg + .045 * sin(a)), .013, .013, STEEL, 3)
    # ---- aerials, hook ----
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    top = lambda s: table(BACK, s)[2] - .02
    low = lambda s: half(s, False, 0) + .02
    blade(0, 8.65, top(8.7), .16, .17); blade(0, 10.55, top(10.6), .09, .14); blade(0, 7.55, low(7.6), -.16, .17); blade(0, 9.55, low(9.55), -.12, .13)
    b.spin((0, 12.0, top(12.0) + .015), (0, 12.32, top(12.3) + .015), [(0, .012), (.3, .045), (.7, .045), (1, .012)], LIGHT, 6)
    b.tube((0, 13.35, -.40), (0, 16.15, .16), .036, .030, STEEL, 7)
    b.box(-.055, .055, 16.05, 16.26, .09, .20, STEEL, .7, .05)
    P['Body'] = b
    P['FlaperonR'], P['FlaperonL'] = fl, fl.mirror('FlaperonL')
    P['AileronR'], P['AileronL'] = al, al.mirror('AileronL')

    # ---- tail planes ----
    sr = Part('StabR', (SX, SS, SZ))
    surface(sr, [(x, SL(x), ST(x)) for x in (.17, .30, .46, 1.0, 1.6, 2.2, 2.52)] + [(2.65, SL(2.65) + .02, ST(2.65)), (STIP, SL(STIP) + .08, ST(STIP) - .03)], [0] * 9, [1] * 9, stab_at, .0175)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')

    # ---- tanks ----
    x, s, z = TANK_AT; tk = Part('TankR', (x, s + 2.6, z))
    tk.spin((x, s, z), (x, s + 5.25, z), [(0, .012), (.012, .045), (.05, .115), (.12, .205), (.21, .275), (.31, .312), (.42, .325), (.62, .325), (.73, .295), (.84, .220), (.94, .110), (1, .015)], SKIN, 13)
    for e in (1, -1):
        w = math.radians(-20); plate(tk, [(x + e * q * cos(w), s + f, z + q * sin(w)) for q, f in ((.12, 4.45), (.04, 5.10), (.42, 5.16), (.42, 4.90))][::e], (0, 0, .014), SKIN)
    P['TankR'], P['TankL'] = tk, tk.mirror('TankL')

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(-.090, 4.02, 1.13), (.090, 4.02, 1.13), (.078, 4.11, 1.30), (-.078, 4.11, 1.30)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    sill = lambda s: half(s, True, table(CANOPY, s)[0] - .02)
    T = [(s, w, z, sill(s) - .02) for s, w, z in ((3.70, .24, .55), (4.05, .31, .44), (4.6, .355, .42), (5.3, .365, .45), (6.0, .37, .48), (6.62, .365, .52))]
    c.loft([tub(*q) for q in T], COCKPIT, closed=False)
    c.add(tub(*T[-1]), [(3, 2, 1, 0)], COCKPIT); c.add(tub(*T[0]), [(0, 1, 2, 3)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = [[(e * line([(a[0], a[1]) for a in T], s), s, line([(a[0], a[3]) for a in T], s)), (e * (table(CANOPY, s)[0] - .012), s, half(s, True, table(CANOPY, s)[0]) + .035)] for s in (3.72, 4.05, 4.35, 4.7, 5.0, 5.3, 5.65, 6.0, 6.3, 6.62)]
        c.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    hood = lambda rows: c.loft([[(x, s, z) for x, z in ((-w, h - .10), (-w, h * .985), (-w * .55, h + .04), (w * .55, h + .04), (w, h * .985), (w, h - .10))] for s, w, h in rows], DARK, True, True)
    hood(((3.56, .15, .97), (3.70, .235, 1.05), (3.90, .275, 1.10)))
    hood(((5.12, .24, 1.19), (5.25, .285, 1.25), (5.32, .285, 1.25)))
    c.box(-.10, .10, 3.86, 4.08, 1.08, 1.145, DARK, .8, .05)
    for x in (-.098, .086): c.box(x, x + .012, 4.02, 4.12, 1.13, 1.285, DARK, 1, .06)
    for ds, dz in CREW: g18.crew(c, ds, dz)
    c.box(-.30, .30, 6.55, 6.63, .60, 1.40, DARK)
    for s, x, z in ((4.36, .22, 1.50), (4.36, -.22, 1.50), (4.36, 0, 1.53), (5.62, .20, 1.66), (5.62, -.20, 1.66)): c.box(x - .055, x + .055, s, s + .02, z - .022, z + .022, METAL)      # mirrors
    P['Cockpit'] = c

    # ---- nozzles: 24 narrow petals that open a little to the back, as on the J79 ----
    z = Part('NozzleR', (EX, ES, EZ)); Q, k = 24, NK
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.08, 1, 0), (.10, 0, .2), (.54, -.10, .8), (.98, 0, .2)):
                a = 2 * pi * (i + t) / Q; w = (q - gap * g_) * k
                out.append((EX + w * cos(a), ES + (s + saw * e - 13.0) * NL, EZ + w * sin(a)))
        return out
    z.loft([noz(12.97, .610), noz(13.09, .628), noz(13.105, .622), noz(13.11, .600), noz(13.14, .590, .014), noz(13.38, .585, .020), noz(13.395, .604, .020), noz(13.45, .604, .022), noz(13.46, .582, .026),
            noz(13.62, .588, .026), noz(13.85, .604, .026), noz(14.08, .616, .024), noz(14.22, .620, .022, .02), noz(14.26, .616, .020, .03)], METAL)
    z.loft([noz(14.26, .616, .020, .03), noz(14.26, .598, .008, .03), noz(14.0, .580, .008), noz(13.75, .556, .008), noz(13.45, .54, .006), noz(13.25, .51)], HOT)
    z.loft([noz(13.25, .51), noz(13.22, .30), noz(13.05, .10)], HOT, False, True)
    at = lambda q, a, s: (EX + q * k * cos(a), ES + (s - 13.0) * NL, EZ + q * k * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.12, a, 13.24), at(.48, a, 13.30), .010, .010, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.27, .40): z.loft([circ(13.40, q), circ(13.36, q - .025), circ(13.36, q + .025), circ(13.40, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- 8 rockets, 2 bombs ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); KIND[kind](p, x * e, s, zz); P[p.name] = p
    x, s, zz = BOMB_AT
    for i, e in ((1, 1), (2, -1)): p = Part(f'Bomb{i}', (x * e, s + 1.1, zz)); g18.bomb(p, x * e, s, zz); P[p.name] = p

    # ---- landing gear: two small wheels in front, one big wheel on each wide main leg ----
    NS, w0 = 3.82, G + .235
    ng = Part('GearNose', (0, 3.70, -.26))
    for e in (1, -1):
        wheel(ng, (e * .150, NS, w0), .235, .145)
        ng.tube((e * .20, 4.42, -.28), (e * .05, 3.78, -.78), .024, .024, WHITE, 7)
        ng.tube((e * .05, 3.66, -.30), (e * .055, 3.72, -1.08), .008, .008, DARK, 3)
    ng.tube((0, 3.70, -.22), (0, 3.755, -.90), .070, .064, WHITE, 11); ng.tube((0, 3.752, -.86), (0, NS - .02, w0 + .02), .046, .046, STEEL, 9)
    ng.tube((-.24, NS, w0), (.24, NS, w0), .030, .030, STEEL, 8); ng.ball((0, NS - .01, w0), (.060, .070, .070), WHITE, 7, 4)
    for q in (-.42, -.70, -.82): ng.spin((0, 3.70 + (-.22 - q) * .081, q), (0, 3.704 + (-.22 - q) * .081, q - .045), [(0, .080), (1, .080)], STEEL, 10)
    for a, c_ in (((0, 3.79, -.88), (0, 4.00, -1.00)), ((0, 4.00, -1.00), (0, 3.86, -1.20))): ng.tube(a, c_, .024, .018, STEEL, 5)
    ng.spin((0, 3.62, -.60), (0, 3.70, -.60), [(0, .066), (1, .042)], LIGHT, 11)
    ng.box(-.075, .075, 3.60, 3.66, -.52, -.40, DARK)
    P['GearNose'] = ng
    MS, wr, MX = 10.90, .385, 2.755; w1 = G + wr
    mg = Part('GearMainR', (2.42, 10.80, -.08)); u, v, hub = (2.42, 10.80, -.06), (2.49, 10.83, -.74), (2.52, MS, w1)
    wheel(mg, (MX, MS, w1), wr, .255)
    mg.tube(u, v, .090, .082, WHITE, 12); mg.tube((2.488, 10.83, -.70), hub, .060, .060, STEEL, 10); mg.ball(hub, (.085, .095, .095), WHITE, 7, 4)
    mg.tube((2.50, MS, w1), (MX + .02, MS, w1), .048, .048, STEEL, 8)
    mg.tube((1.72, 10.80, -.10), (2.45, 10.82, -.58), .042, .042, WHITE, 8); mg.tube((2.40, 11.45, -.10), (2.47, 10.88, -.62), .034, .034, WHITE, 7)
    mg.tube((1.98, 10.80, -.12), (2.10, 10.81, -.34), .022, .022, STEEL, 5)
    for q in (.30, .70, .94): p0 = [i_ + (j - i_) * q for i_, j in zip(u, v)]; p1 = [i_ + (j - i_) * (q + .06) for i_, j in zip(u, v)]; mg.spin(p0, p1, [(0, .101), (1, .101)], STEEL, 10)
    for a, c_ in (((2.49, 10.77, -.72), (2.50, 10.55, -.92)), ((2.50, 10.55, -.92), (2.52, 10.82, w1 + .06))): mg.tube(a, c_, .028, .022, STEEL, 6)
    mg.spin((MX - .09, MS, w1), (MX - .16, MS, w1), [(0, .20), (.5, .215), (1, .19)], DARK, 12)
    for q in range(8): a = pi * q / 4; c_ = (MS + .115 * cos(a), w1 + .115 * sin(a)); mg.tube((MX + .060, *c_), (MX + .085, *c_), .013, .013, STEEL, 3)
    mg.tube((2.36, 10.72, -.10), (2.42, 10.74, -.80), .010, .010, DARK, 3); mg.tube((2.42, 10.74, -.80), (2.60, 10.86, w1 + .08), .010, .010, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    # doors: two at the front leg; at the main leg one hangs outside the wheel, one at the fuselage
    dn = Part('DoorNoseR', (.26, 4.3, -.30)); plate(dn, [(.27, 3.92, -.27), (.27, 5.02, -.27), (.35, 4.96, -.62), (.35, 3.98, -.62)], (.018, 0, 0), SKIN)
    dn.loft([[(x, s, z) for x, z in ((0, -.50), (.13, -.50), (.13, -.95), (0, -.95))] for s in (3.575, 3.595)], SKIN, True, True)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (2.93, 10.8, -.06))
    plate(dm, [(2.93, 10.42, -.07), (2.93, 11.30, -.07), (2.985, 11.22, -.80), (2.985, 10.55, -.80)], (.020, 0, 0), SKIN)
    plate(dm, [(1.36, 10.42, -.12), (1.36, 11.42, -.12), (1.44, 11.36, -.62), (1.44, 10.48, -.62)], (.020, 0, 0), SKIN)
    dm.tube((2.94, 10.80, -.55), (2.52, 10.83, -.55), .016, .016, STEEL, 5)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # ---- dark wells ----
    w = Part('GearWells')
    def well(x0, x1, s0, s1, f, e=1, m=8):
        q = [[(e * (x0 + (x1 - x0) * i / 4), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 4) - .007) for i in range(5)] for j in range(m + 1)]
        w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.25, .25, 3.66, 5.05, lambda s, x: min(half(s, False, abs(x)), half(s, False, 0) - .01 if s < 3.72 else 9))
    for e in (1, -1): well(1.45, 2.90, 10.42, 11.30, wing_low, e)
    P['GearWells'] = w
    return P


def half_x(s, z):
    """half width of the fuselage at a height"""
    a, b = 0., table(BODY, s)[0]; up = z > table(BODY, s)[2]
    for _ in range(30):
        m = (a + b) / 2
        if (half(s, up, m) > z) == up: a = m
        else: b = m
    return a


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}
    print(len(P), t, sum(t.values()))
