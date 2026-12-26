"""Shape of the F-15E in metres, after the reference sheet of 25 Dec and, where the sheet is wrong, the real jet: x = right wing,
s = distance back from the nose tip, z = up (0 = wing root). Places were measured on the drawing of aerospaceweb.org
(19.43 m long, span 13.05 m, 5.6 m high). Tools come from the F-16, crew and bombs from the F/A-18; build.py turns the pieces into meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, missile, pylon, wheel, plate, round_off = g18.Part, g18.table, g18.surface, g18.missile, g18.pylon, g18.wheel, g18.plate, g18.round_off
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
G = -2.50                             # the ground under the wheels
EX, EZ, ER, ES = .68, -.42, .625, 16.70      # middle and radius of an engine at the back, where the nozzle starts
sin, cos, pi = math.sin, math.cos, math.pi


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage: s, half width, top, middle, bottom ----
BODY = [
    (0.00, .012, -.633, -.645, -.657), (0.09, .062, -.585, -.645, -.708), (0.35, .165, -.475, -.635, -.800), (0.80, .290, -.320, -.600, -.885),
    (1.30, .400, -.160, -.555, -.940), (1.90, .500, .020, -.490, -.985), (2.55, .578, .205, -.420, -1.02), (3.10, .625, .355, -.340, -1.045),
    (3.80, .650, .530, -.270, -1.06), (4.60, .665, .680, -.220, -1.07), (5.50, .670, .780, -.200, -1.08), (6.50, .670, .845, -.180, -1.09),
    (7.30, .665, .880, -.160, -1.10), (7.80, .655, .860, -.150, -1.11), (8.40, .640, .755, -.150, -1.13), (9.50, .620, .530, -.150, -1.14),
    (11.1, .580, .390, -.170, -1.14), (12.3, .500, .290, -.200, -1.08), (13.5, .380, .170, -.250, -.950), (15.0, .260, .030, -.300, -.800),
    (16.3, .150, -.130, -.360, -.620), (16.95, .080, -.300, -.390, -.490)]
ANG = [math.radians(a) for a in range(0, 82, 9)]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s)
    h = (zt - ze) if up else (ze - zb)
    n = 2.1 if up else table([(0, 2.0), (3, 2.1), (5.5, 2.6), (8, 3.2), (12, 3), (17, 2.2)], s)[0]
    a = h * max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + a if up else ze - a


def ring(s):
    b, _, ze, _ = table(BODY, s)
    xx = [b * sin(a) for a in ANG] + [b * sin(math.radians(86))]
    r = [(x, s, half(s, True, x)) for x in xx] + [(b, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- engine tube: a raked box at the intake, round at the nozzle ----
# s, top inner x,z, top outer x,z, bottom outer x,z, bottom inner x,z, corner radius, share of the circle, its radius
T0 = 5.60
TUBE = [
    (T0, .75, .165, 1.50, .165, 1.49, -1.00, .75, -1.00, .06, 0, .62),
    (7.60, .72, .185, 1.53, .185, 1.51, -1.12, .72, -1.12, .09, 0, .62),
    (9.20, .62, .195, 1.54, .195, 1.50, -1.19, .60, -1.19, .14, 0, .66),
    (10.8, .45, .205, 1.52, .205, 1.47, -1.21, .40, -1.21, .21, .06, .70),
    (12.2, .20, .240, 1.48, .240, 1.43, -1.20, .20, -1.20, .29, .28, .735),
    (13.4, .05, .285, 1.42, .285, 1.40, -1.17, .05, -1.17, .36, .62, .740),
    (14.6, .00, .300, 1.40, .300, 1.40, -1.14, .00, -1.14, .42, .92, .725),
    (15.6, .00, .280, 1.38, .280, 1.38, -1.12, .00, -1.12, .42, 1, .695),
    (ES, .00, .280, 1.38, .280, 1.38, -1.12, .00, -1.12, .42, 1, ER)]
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


RAKE = 2.0          # the upper lip stands this much in front of the lower one
def raked(ring, k=1.0): return [(x, s + RAKE * k * min(1, max(0, (.165 - z) / 1.165)), z) for x, s, z in ring]
def blend(s): return max(0, 1 - (s - T0) / 4.0)      # the slope of the lip fades out along the tube


# ---- shoulder: carries the wing, runs from the intake to the tail booms.  s, outer edge, top, bottom ----
SHOULDER = [(7.00, 1.500, .178, -.02), (7.50, 1.600, .190, -.09), (8.30, 1.780, .200, -.15), (9.00, 1.900, .205, -.18), (9.55, 1.970, .205, -.19), (10.3, 2.000, .205, -.19),
            (12.0, 2.000, .195, -.19), (13.5, 2.000, .165, -.19), (15.0, 1.990, .090, -.19), (15.8, 1.960, .030, -.19), (16.2, 1.930, .000, -.19)]


def shoulder(s, up, x):
    xs, zt, zb = table(SHOULDER, s)
    u = max(0, min(1, (x - 1.28) / (xs - 1.28)))
    c = (1 - u**2.6)**(1 / 2.2)
    return -.01 + ((zt + .01) * c if up else (zb + .01) * c)


# ---- conformal tank on the side of the intake.  s, outer edge, top, bottom ----
CFT = [(7.45, 1.52, -.52, -.72), (8.00, 1.66, -.28, -1.00), (8.70, 1.86, -.12, -1.18), (9.50, 2.05, -.06, -1.27), (11.0, 2.10, -.06, -1.29), (12.6, 2.07, -.06, -1.27), (13.8, 1.96, -.10, -1.18), (14.8, 1.78, -.18, -1.00), (15.5, 1.58, -.34, -.76)]
# ---- tail boom outside the engine.  s, middle x, half width, middle z, half height ----
BOOM = [(13.0, 1.60, .04, -.24, .04), (13.7, 1.63, .20, -.25, .20), (14.8, 1.66, .29, -.27, .29), (16.0, 1.665, .285, -.30, .305), (17.2, 1.665, .255, -.34, .285), (18.2, 1.68, .19, -.385, .215), (18.75, 1.69, .11, -.41, .125), (18.97, 1.69, .04, -.42, .045)]


def boom(s, n=20):
    cx, w, cz, h = table(BOOM, s); out = []
    for i in range(n):
        a = pi / 2 - 2 * pi * i / n; c, d = cos(a), sin(a)
        out.append((cx + w * math.copysign(abs(c)**(2 / 2.8), c), s, cz + h * math.copysign(abs(d)**(2 / 2.8), d)))
    return out


# ---- wing ----
XR = 1.97                                # root
past = lambda d: (d + abs(d)) / 2       # 0 before the kink; also for whole arrays (paint.py)
LE = lambda x: 9.55 + .983 * (x - XR)
TE = lambda x: 15.20 + .216 * past(x - 3.91)
HINGE = lambda x: 14.18 + .354 * past(x - 3.91)
WZ = lambda x: -.022 * (x - XR)
F0, F1, F2, F3 = 2.05, 3.905, 3.93, 5.70      # flap, aileron
SPAN = 6.525
CHORD = lambda x: min(1, max(.62, 1 - .085 * (x - XR)))      # the wing gets thinner to the tip


def wing(part, flap, ail):
    put = lambda x, s, h: (x, s, WZ(x) + h * CHORD(x))
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(1.55), full(XR), full(F0 - .012)], [0] * 3, [1] * 3, put, .030)
    for x0, x1, mid in ((F0 - .012, F1 + .012, (2.7, 3.3)), (F1 + .012, F3 + .012, (4.5, 5.1))):
        a = [full(x) for x in (x0, *mid, x1)]
        surface(part, a, [0] * 4, [cut(q) for q in a], put, .030)
    tip = [full(F3 + .012), (5.80, LE(5.80), 15.54), (6.10, LE(6.10), 15.03), (6.34, LE(6.34), 14.62), (6.46, LE(6.46) + .08, 14.42), (SPAN, LE(SPAN) + .22, 14.33)]      # cut off tip
    surface(part, tip, [0] * 6, [1] * 6, put, .030)
    for p, xs in ((flap, (F0, 2.7, 3.3, F1)), (ail, (F2, 4.5, 5.1, F3))):
        a = [full(x) for x in xs]
        surface(p, a, [cut(q) + .007 for q in a], [1] * 4, put, .030)


# ---- fins: upright ----
CANT = 0.0
FX, FZ, FH = 1.70, .0, 3.0
up_fin = lambda h, s, t: (FX + t, s, FZ + h)
FLE = lambda h: 15.40 + .688 * h
FTE = lambda h: 18.37
RUD0, RUD1, HK = .22, 1.75, .69

# ---- tail plane, with the step in its front edge ----
SX, SS, STEP = 1.97, 17.90, 2.62
SL = lambda x: (16.24 + 1.02 * (x - SX)) if x < STEP else (16.60 + 1.145 * (x - STEP))
ST = lambda x: 18.94 + .235 * (x - SX)

CANOPY = [(3.36, .07, .445), (3.48, .19, .52), (3.71, .30, .645), (4.06, .40, .83), (4.50, .465, 1.03), (5.00, .505, 1.18), (5.50, .520, 1.262), (6.05, .520, 1.280), (6.60, .505, 1.235),
          (7.05, .478, 1.195), (7.40, .420, 1.100), (7.68, .310, .975), (7.88, .200, .895)]
CS = [3.36, 3.40, 3.48, 3.58] + [3.71 + .1268 * i for i in range(33)] + [7.88]
BOWS = (4.52, 6.02, 7.32)
CK = -.10          # the cockpit is written down .10 m further back than it lies
DZ = .015          # and this much lower


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .13 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


CREW = ((.78, -.01), (2.40, .02))       # before CK
PX, OX = 3.05, 4.95        # pylons: tank with two rockets, one rocket
CX, CZ = 2.27, -.93        # rockets on the conformal tank
#        x, nose, z, length, radius, kind; fired in this order from both sides
ROCKETS = [(OX, 11.55, -.60, 2.95, .078, 'heat'), (PX + .43, 10.35, -.50, 2.95, .078, 'heat'), (PX - .43, 9.90, -.50, 3.66, .092, 'radar'), (CX, 11.95, CZ, 3.66, .092, 'radar'), (CX, 8.10, CZ, 3.66, .092, 'radar')]
BOMB_AT = (1.93, 9.20, -1.545)
TANK_AT = (PX, 8.15, -1.345)


def build():
    P = {}
    b = Part('Body')
    ss = [0, .04, .09, .19, .35, .55, .80, 1.05, 1.3, 1.6, 1.9, 2.2, 2.5, 2.6, 2.85, 3.1, 3.36, 3.58, 3.80, 4.0, 4.12, 4.35, 4.6, 5.0, 5.4, 5.8, 6.2, 6.6, 7.0, 7.45, 7.65, 7.9, 8.2, 8.6, 9.1, 9.8, 10.6, 11.4, 12.2, 13.0, 13.8, 14.6, 15.4, 16.1, 16.6, 16.95]
    rings = [ring(s) for s in ss]; n = len(rings[0])
    b.loft(rings, SKIN, True, True, skip=lambda i, k: 4.12 <= ss[i] < 7.45 and (k < 5 or k >= n - 5))

    r = Part('r')
    # ---- intake and engine tube ----
    st = [5.60, 5.9, 6.3, 6.8, 7.3, 7.9, 8.5, 9.2, 10.0, 10.8, 11.6, 12.2, 12.8, 13.4, 14.0, 14.6, 15.2, 15.7, 16.2, ES]
    lip = [raked(tube(T0, 1, i, at=T0 + a)) for i, a in ((.050, .045), (.036, -.015), (.022, -.038), (.010, -.038), (.002, -.015))]
    r.loft(lip + [raked(tube(s), blend(s)) for s in st], SKIN)
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    r.loft([raked(tube(T0, 1, .053, at=T0 + .042)), *(raked(tube(s, k, .06), blend(s)) for s, k in ((5.9, 1), (6.8, .985), (7.9, .96), (9.2, .90), (10.4, .78))), tube(11.6, .55)][::-1], INTAKE, True)
    circle = lambda s, q: [(EX + q * cos(math.radians(135) - 2 * pi * i / NT), s, EZ + q * sin(math.radians(135) - 2 * pi * i / NT)) for i in range(NT)]
    r.loft([circle(ES, ER), circle(ES + .03, ER - .02), circle(ES + .03, .50)], SKIN)
    # wall between the fuselage and the intake: it keeps the slow air out
    r.loft([[(.58, s, z0), (x1, s, z0), (x1, s, z1), (.58, s, z1)] for s, x1, z0, z1 in ((6.25, .67, -.10, .10), (6.9, .77, -.55, .14), (7.9, .78, -1.0, .15), (9.4, .74, -1.0, .15), (10.6, .60, -.8, .10))], SKIN, True, True)
    # ---- shoulder ----
    rows = []
    for s in (7.0, 7.12, 7.3, 7.6, 8.0, 8.5, 9.0, 9.55, 10.2, 11.0, 12.0, 13.0, 13.8, 14.5, 15.1, 15.7, 16.2):
        xs = table(SHOULDER, s)[0]; xx = [1.28 + (xs - 1.28) * t for t in (0, .3, .5, .68, .82, .92, .98)]
        rows.append([(x, s, shoulder(s, True, x)) for x in xx] + [(xs, s, -.01)] + [(x, s, shoulder(s, False, x)) for x in reversed(xx)])
    r.loft(rows, SKIN, True, True)
    # ---- conformal tank ----
    rows = []
    for s in (7.45, 7.55, 7.75, 8.0, 8.3, 8.6, 9.0, 9.5, 10.2, 11.0, 11.8, 12.6, 13.2, 13.8, 14.3, 14.8, 15.2, 15.5):
        x1, zt, zb = table(CFT, s); w, zm, h = x1 - 1.40, (zt + zb) / 2, (zt - zb) / 2
        rows.append([(1.40 + w * abs(cos(a))**.72, s, zm + h * math.copysign(abs(sin(a))**.80, sin(a))) for a in (pi / 2 - pi * k / 14 for k in range(15))])
    r.loft(rows, SKIN, True, True)
    # ---- tail boom ----
    r.loft([boom(s) for s in (13.0, 13.2, 13.7, 14.3, 15.0, 16.0, 16.8, 17.5, 18.1, 18.5, 18.8, 18.97)], SKIN, True, True)
    # ---- wing with flap and aileron, pylons ----
    fl, al = Part('FlaperonR', (F0, HINGE(F0), WZ(F0))), Part('AileronR', (F2, HINGE(F2), WZ(F2)))
    wing(r, fl, al)
    zb = lambda x: WZ(x) - .06
    pylon(r, PX, 10.15, 13.9, -.99, zb(PX), .085)
    for e in (1, -1):      # shoulders of the pylon with a rail each
        x = PX + e * .43; r0 = -.50 + (.078 if e > 0 else .092) + .010
        r.loft([[(PX + e * .05, s, z - .05), (x, s, r0 + .06), (x, s, r0 + .11), (PX + e * .05, s, z + .07)] for s, z in ((10.95, -.30), (11.1, -.28), (12.6, -.28), (12.85, -.32))][::e], SKIN, True, True)
        r.loft([[(x - w, s, r0), (x + w, s, r0), (x + w, s, r0 + h), (x - w, s, r0 + h)] for s, w, h in ((10.75, .012, .03), (10.95, .036, .080), (12.95, .036, .080), (13.10, .015, .04))], SKIN, True, True)
    pylon(r, OX, 12.35, 14.35, -.44, zb(OX), .055)
    r.loft([[(OX - w, s, -.512), (OX + w, s, -.512), (OX + w, s, -.512 + h), (OX - w, s, -.512 + h)] for s, w, h in ((12.0, .012, .03), (12.2, .036, .085), (14.15, .036, .085), (14.3, .015, .04))], SKIN, True, True)
    # carriers on the conformal tank: rockets, bomb
    for s0 in (8.95, 12.80):
        r.loft([[(1.92, s, CZ - .05), (CX - w, s, CZ - .035), (CX - w, s, CZ + .035), (1.92, s, CZ + .05)] for s, w in ((s0, .16), (s0 + .15, .085), (s0 + 1.45, .085), (s0 + 1.6, .16))], SKIN, True, True)
    bx, bs, bz = BOMB_AT
    r.loft([[(bx - w, s, bz + .150), (bx + w, s, bz + .150), (bx + w * 1.3, s, -1.10), (bx - w * 1.3, s, -1.10)] for s, w in ((bs + .55, .012), (bs + .75, .055), (bs + 1.45, .055), (bs + 1.65, .015))], SKIN, True, True)
    # ---- fin ----
    full = lambda h: (h, FLE(h), FTE(h))
    surface(r, [full(-.34), full(RUD0 - .012)], [0, 0], [1, 1], up_fin, .024)
    surface(r, [full(RUD0 - .012), full(1.0), full(RUD1 + .012)], [0] * 3, [HK] * 3, up_fin, .024)
    surface(r, [full(RUD1 + .012), full(2.4), full(FH - .05), (FH, FLE(FH) + .03, FTE(FH) - .02)], [0] * 4, [1] * 4, up_fin, .024)
    hinge = lambda h: FLE(h) + (FTE(h) - FLE(h)) * (HK + .004)
    rud = Part('RudderR', up_fin(RUD0, hinge(RUD0), 0))
    surface(rud, [full(RUD0), full(1.0), full(RUD1)], [HK + .008] * 3, [1] * 3, up_fin, .024)
    # pod on the tip, lamps and aerials on the back edge
    r.spin(up_fin(FH + .02, 17.12, 0), up_fin(FH + .02, 18.56, 0), [(0, .010), (.03, .035), (.09, .058), (.22, .070), (.80, .066), (.94, .048), (1, .015)], SKIN, 7)
    for h, L in ((2.82, .34), (2.66, .30)): r.spin(up_fin(h, FTE(h) - L, 0), up_fin(h, FTE(h) + .12, 0), [(0, .010), (.2, .028), (.85, .028), (1, .012)], SKIN, 5)
    # ---- small things ----
    # scoop and vents on the intake, gun fairing is the shoulder itself
    r.loft([[(.92, s, z0), (1.22, s, z0), (1.19, s, z1), (.95, s, z1)] for s, z0, z1 in ((9.62, .15, .205), (9.98, .15, .262), (10.03, .15, .205))], SKIN, True, True)
    r.spin((.585, 2.84, -.44), (.715, 2.70, -.46), [(0, .022), (.6, .014), (1, .006)], STEEL, 6)
    for x in (4.3, 5.0, 5.6): al.tube((x, TE(x) - .01, WZ(x)), (x, TE(x) + .13, WZ(x) - .01), .006, .003, DARK, 3)
    b.join(r); b.join(r.mirror('l'))

    # ---- frame of the canopy ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, top = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, w + .05)
            q = [(e * (w + .058), s, z2 - .034), (e * (w + .03), s, z + .012), (e * (w + .006), s, z + .045), (e * (w - .03), s, z + .045)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
    s0 = CANOPY[0][0]; zf = half(s0, True, .03)
    b.loft([[(.125, s0, zf - .02), (.10, s0, zf + .012), (.076, s0, zf + .045), (-.076, s0, zf + .045), (-.10, s0, zf + .012), (-.125, s0, zf - .02)],
            [(.06, s0 - .08, zf - .04), (.05, s0 - .08, zf - .03), (.04, s0 - .08, zf - .024), (-.04, s0 - .08, zf - .024), (-.05, s0 - .08, zf - .03), (-.06, s0 - .08, zf - .04)]], SKIN, closed=False)
    for s, w in ((BOWS[0], .090), (BOWS[1], .070), (BOWS[2], .075)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.025)], canopy_ring(s, .014), canopy_ring(s + w, .014), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.025)]], SKIN, closed=False)
    # ---- pods below the intakes: aiming pod on the left, night flying pod on the right ----
    for x, s, L, q, k in ((-1.10, 7.95, 2.35, .185, 1), (1.10, 8.05, 1.95, .150, 0)):
        z = -1.12 - .13 - q
        b.spin((x, s, z), (x, s + L, z), [(0, q * .72), (.02, q * .93), (.08, q), (.72, q), (.90, q * .80), (1, q * .35)], SKIN, 10)
        b.ball((x, s + .01, z), (q * .72, q * .55, q * .72), DARK, 9, 4)
        if not k: b.loft([[(x - w, s + d, z + q * .6), (x + w, s + d, z + q * .6), (x + w, s + d, z + h), (x - w, s + d, z + h)] for d, w, h in ((-.05, .13, .24), (.10, .15, .30), (.85, .15, .30), (1.0, .10, .22))], SKIN, True, True)
        b.loft([[(x - w, a, z + q * .8), (x + w, a, z + q * .8), (x + w * 1.4, a, -1.08), (x - w * 1.4, a, -1.08)] for a, w in ((s + .55, .015), (s + .8, .06), (s + 1.5, .06), (s + 1.75, .015))], SKIN, True, True)
    # ---- aerials, hook, tail ----
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    top = lambda s: half(s, True, 0) - .02
    low = lambda s: half(s, False, 0) + .02
    blade(0, 8.62, top(8.75), .23, .20); blade(0, 12.6, top(12.75), .09, .14); blade(0, 2.95, low(2.95), -.19, .17); blade(0, 4.55, low(4.55), -.17, .15); blade(0, 8.6, low(8.6), -.16, .15)
    b.tube((0, 13.1, -1.02), (0, 16.75, -.93), .040, .034, STEEL, 7); b.box(-.06, .06, 16.70, 16.93, -1.03, -.89, STEEL, .7, .05)
    P['Body'] = b
    P['FlaperonR'], P['FlaperonL'] = fl, fl.mirror('FlaperonL')
    P['AileronR'], P['AileronL'] = al, al.mirror('AileronL')
    P['RudderR'], P['RudderL'] = rud, rud.mirror('RudderL')

    # ---- tail planes ----
    sr = Part('StabR', (SX, SS, EZ)); put = lambda x, s, h: (x, s, EZ + h)
    surface(sr, [(x, SL(x), ST(x)) for x in (SX, 2.3, STEP - .001)], [0] * 3, [1] * 3, put, .021)
    surface(sr, [(x, SL(x + .0011), ST(x)) for x in (STEP - .001, 3.2, 3.69)] + [(3.90, SL(3.90), 19.10), (4.10, SL(4.10) + .02, 18.80), (4.22, SL(4.22) + .12, 18.62)], [0] * 6, [1] * 6, put, .019)
    sr.tube((1.85, SS, EZ), (SX + .02, SS, EZ), .11, .11, STEEL, 8)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')

    # ---- tanks ----
    x, s, z = TANK_AT; tk = Part('TankR', (x, s + 3.3, z))
    tk.spin((x, s, z), (x, s + 6.45, z), [(0, .012), (.012, .05), (.045, .14), (.10, .235), (.18, .325), (.27, .385), (.37, .405), (.60, .405), (.72, .365), (.84, .262), (.94, .125), (1, .015)], SKIN, 14)
    for q in range(3):
        w = -pi / 2 + (q - 1) * 2 * pi / 3
        plate(tk, [(x + rr * cos(w), s + d, z + rr * sin(w)) for rr, d in ((.12, 5.55), (.05, 6.28), (.42, 6.38), (.42, 6.08))], (-.012 * sin(w), 0, .012 * cos(w)), SKIN)
    P['TankR'], P['TankL'] = tk, tk.mirror('TankL')

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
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

    # ---- nozzles: 15 long narrow petals each, without outer covers, as on the real jet ----
    z = Part('NozzleR', (EX, ES, EZ)); Q, k = 15, .955
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.07, 1, 0), (.085, 0, .2), (.35, -.10, .8), (.65, -.10, .8), (.985, 0, .2)):
                a = 2 * pi * (i + t) / Q; w = (q - gap * g_) * k
                out.append((EX + w * cos(a), ES + s + saw * e - 13.0, EZ + w * sin(a)))
        return out
    z.loft([noz(12.97, .632), noz(13.09, .650), noz(13.105, .646), noz(13.11, .624), noz(13.14, .624, .016), noz(13.36, .628, .022), noz(13.375, .646, .022), noz(13.42, .645, .026), noz(13.43, .622, .030),
            noz(13.60, .612, .034), noz(13.78, .592, .034), noz(13.79, .604, .034), noz(13.83, .600, .034), noz(13.84, .584, .034), noz(14.05, .548, .032), noz(14.22, .512, .028, .02), noz(14.25, .504, .024, .03)], METAL)
    z.loft([noz(14.25, .504, .024, .03), noz(14.25, .488, .010, .03), noz(14.0, .528, .010), noz(13.75, .553, .010), noz(13.45, .54, .008), noz(13.25, .51)], HOT)
    z.loft([noz(13.25, .51), noz(13.22, .30), noz(13.05, .10)], HOT, False, True)
    at = lambda q, a, s: (EX + q * k * cos(a), ES + s - 13.0, EZ + q * k * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.12, a, 13.24), at(.48, a, 13.30), .012, .012, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 24, s) for i in range(24)]
    for q in (.27, .40): z.loft([circ(13.40, q), circ(13.36, q - .025), circ(13.36, q + .025), circ(13.40, q)], STEEL)
    P['NozzleR'], P['NozzleL'] = z, z.mirror('NozzleL')

    # ---- 10 rockets, 2 bombs ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); missile(p, x * e, s, zz, L, q, kind); P[p.name] = p
    for i, e in enumerate((1, -1), 1):
        p = Part(f'Bomb{i}', (bx * e, bs + 1.1, bz)); g18.bomb(p, bx * e, bs, bz); P[p.name] = p

    # ---- landing gear: one wheel on every leg, as on the real jet ----
    NS, w0 = 6.52, G + .29
    ng = Part('GearNose', (0, 6.36, -1.05))
    wheel(ng, (0, NS, w0), .29, .19)
    for e in (1, -1):
        ng.tube((e * .11, NS, w0), (e * .085, NS, w0), .035, .040, STEEL, 6)
        ng.loft([[(e * .145 - .022, NS - w, z), (e * .145 + .022, NS - w, z), (e * .145 + .022, NS + w, z), (e * .145 - .022, NS + w, z)] for z, w in ((w0 - .06, .035), (w0 + .10, .050), (w0 + .37, .055))], WHITE, True, True)      # fork
        ng.tube((e * .20, 7.15, -1.08), (e * .05, 6.45, -1.52), .027, .027, WHITE, 7)
        ng.spin((e * .125, 6.28, -1.42), (e * .125, 6.37, -1.42), [(0, .062), (1, .040)], LIGHT, 11)
        ng.tube((e * .045, 6.47, -1.06), (e * .06, 6.50, -1.80), .010, .010, DARK, 3)
    ng.box(-.17, .17, NS - .055, NS + .055, w0 + .33, w0 + .41, WHITE)
    ng.tube((0, 6.36, -1.02), (0, 6.43, -1.62), .080, .072, WHITE, 11); ng.tube((0, 6.43, -1.58), (0, NS, w0 + .36), .052, .052, STEEL, 9)
    ng.tube((-.17, NS, w0), (.17, NS, w0), .030, .030, STEEL, 8); ng.tube((-.13, 6.38, -1.42), (.13, 6.38, -1.42), .015, .015, WHITE, 5)
    for q in (-1.26, -1.50, -1.58): ng.spin((0, 6.39 + (-1.26 - q) * .12, q), (0, 6.395 + (-1.26 - q) * .12, q - .05), [(0, .092), (1, .092)], STEEL, 10)
    for a, c_ in (((0, 6.52, -1.56), (0, 6.70, -1.68)), ((0, 6.70, -1.68), (0, 6.57, -1.83))): ng.tube(a, c_, .026, .020, STEEL, 5)
    P['GearNose'] = ng
    MS, X, w1 = 11.77, 1.40, G + .44
    mg = Part('GearMainR', (1.18, 11.45, -1.10)); u, v = (1.16, 11.45, -1.05), (1.17, 11.62, -1.72); hub = (1.18, MS, w1)
    wheel(mg, (X, MS, w1), .44, .26)
    mg.tube(u, v, .100, .090, WHITE, 12); mg.tube((1.17, 11.605, -1.66), hub, .062, .062, STEEL, 10)
    mg.tube(hub, (X + .15, MS, w1), .060, .05, STEEL, 8)
    mg.tube((1.10, 12.45, -1.08), (1.17, 11.62, -1.62), .046, .042, WHITE, 9); mg.tube((1.16, 10.75, -1.10), (1.17, 11.53, -1.50), .040, .034, WHITE, 8)
    mg.tube((.72, 11.45, -1.12), (1.13, 11.56, -1.55), .036, .036, WHITE, 7)
    for q in (.25, .62, .92): p0 = [i_ + (j - i_) * q for i_, j in zip(u, v)]; p1 = [i_ + (j - i_) * (q + .06) for i_, j in zip(u, v)]; mg.spin(p0, p1, [(0, .112), (1, .112)], STEEL, 10)
    for a, c_ in (((1.17, 11.70, -1.66), (1.17, 11.96, -1.80)), ((1.17, 11.96, -1.80), (1.18, 11.83, w1 + .05))): mg.tube(a, c_, .032, .025, STEEL, 6)
    mg.spin((X - .16, MS, w1), (X - .09, MS, w1), [(0, .19), (.5, .24), (1, .24)], DARK, 12)
    for q in range(8):
        a = pi * q / 4; c_ = (MS + .15 * cos(a), w1 + .15 * sin(a)); mg.tube((X + .068, *c_), (X + .088, *c_), .015, .015, STEEL, 3)
    mg.tube((1.10, 11.35, -1.1), (1.09, 11.52, -1.66), .012, .012, DARK, 3); mg.tube((1.09, 11.52, -1.66), (1.13, 11.70, w1 + .06), .012, .012, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.25, 6.9, -1.08))
    plate(dn, [(.26, 6.35, -1.075), (.26, 7.65, -1.085), (.35, 7.58, -1.46), (.35, 6.42, -1.46)], (.022, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (.78, 11.4, -1.20))
    plate(dm, [(.76, 10.55, -1.19), (.76, 12.35, -1.18), (.70, 12.25, -1.62), (.70, 10.68, -1.64)], (.022, 0, 0), SKIN)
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
    well(-.24, .24, 6.10, 7.70, lambda s, x: half(s, False, abs(x)))
    for e in (1, -1): well(.78, 1.40, 10.55, 12.35, low_tube, e)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}
    print(len(P), t, sum(t.values()))
