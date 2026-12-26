"""Shape of the Su-25 in metres, after the reference sheet of 26 Dec and, where the sheet is wrong, the real jet: x = right wing,
s = distance back from the nose tip (without the probes), z = up (0 = wing root). Places were measured on the drawing and the photos of
aerospaceweb.org (span 14.36 m, 15.5 m long with the probes). Tools come from the F-16, pilot and bomb from the F/A-18; build.py makes the meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, missile, pylon, wheel, plate, bomb = g18.Part, g18.table, g18.surface, g18.missile, g18.pylon, g18.wheel, g18.plate, g18.bomb
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP, BOMB, BAND = range(19)
G = -2.20                             # the ground under the wheels
cos, pi = math.cos, math.pi
sin = lambda a: 0.0 if abs(a - pi) < 1e-9 else math.sin(a)


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage without the back: s, half width, top, widest, bottom ----
BODY = [
    (.02, .185, -.745, -.80, -.865), (.05, .215, -.730, -.81, -.900), (.12, .255, -.710, -.83, -.982), (.22, .290, -.685, -.85, -1.099), (.30, .312, -.665, -.86, -1.192), (.36, .325, -.650, -.86, -1.208), (.44, .342, -.630, -.86, -1.222),
    (.90, .425, -.510, -.84, -1.290), (1.60, .515, -.350, -.76, -1.370), (2.20, .568, -.235, -.68, -1.405), (2.80, .600, -.150, -.60, -1.420), (3.70, .618, -.075, -.52, -1.425), (4.55, .615, -.030, -.46, -1.425),
    (5.40, .575, .030, -.42, -1.425), (6.50, .540, .080, -.38, -1.425), (7.80, .520, .110, -.34, -1.410), (8.80, .500, .150, -.27, -1.300), (9.60, .475, .230, -.18, -1.110), (10.3, .455, .310, -.09, -.920),
    (11.0, .450, .365, .00, -.725), (11.8, .425, .390, .08, -.500), (12.6, .380, .430, .16, -.290), (13.2, .335, .480, .22, -.170), (13.8, .270, .500, .25, -.070), (14.15, .185, .475, .27, .060), (14.28, .115, .420, .29, .160)]
NR = 56


def expo(s, up):
    return table([(0, 3.2), (.44, 2.8), (1.6, 2.5), (3.7, 2.9), (5.4, 2.4), (9.0, 1.9), (11, 2.0), (14.3, 2.0)], s)[0] if up else table([(0, 4.6), (.30, 4.6), (.60, 3.5), (1.6, 3.0), (3.7, 3.6), (8, 3.4), (10.3, 2.3), (12, 2.0), (14.3, 2.0)], s)[0]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s); n = expo(s, up); q = max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + (zt - ze) * q if up else ze - (ze - zb) * q


def ring(s):
    b, zt, ze, zb = table(BODY, s); out = []
    for i in range(NR):
        a = pi / 2 - 2 * pi * i / NR; up = sin(a) >= -1e-9; n = expo(s, up); c, d = abs(cos(a))**(2 / n), abs(sin(a))**(2 / n)
        out.append((math.copysign(b * c, cos(a)), s, ze + (zt - ze) * d if up else ze - (ze - zb) * d))
    return out


# ---- engine pods at the sides: s, inner x, outer x, top, bottom, roundness of the corners (2 = ellipse) ----
T0 = 4.52
EX, EZ, ER, ES = .690, -.810, .300, 10.42          # nozzle: middle, radius, place
POD = [
    (T0, .660, 1.290, -.020, -1.040, 2.35), (4.80, .620, 1.318, .035, -1.150, 2.40), (5.20, .560, 1.330, .075, -1.270, 2.50), (5.80, .440, 1.332, .098, -1.360, 2.60), (6.60, .330, 1.325, .105, -1.415, 2.70),
    (7.50, .270, 1.300, .100, -1.430, 2.70), (8.30, .250, 1.250, .055, -1.395, 2.60), (9.00, .265, 1.180, -.050, -1.325, 2.45), (9.60, .300, 1.100, -.210, -1.240, 2.25), (10.10, .355, 1.030, -.400, -1.155, 2.08), (ES, .390, .990, -.510, -1.110, 2.0)]
NT = 44


def pod(s, inset=0.0, at=None, k=1.0):
    x0, x1, zt, zb, n = table(POD, s); cx, cz, w, h = (x0 + x1) / 2, (zt + zb) / 2, ((x1 - x0) / 2 - inset) * k, ((zt - zb) / 2 - inset) * k
    f = lambda v: math.copysign(abs(v)**(2 / n), v)
    return [(cx + w * f(cos(a)), s if at is None else at, cz + h * f(sin(a))) for a in (pi / 2 - 2 * pi * i / NT for i in range(NT))]


def raked(r, k=1.0): return [(x, s + k * .16 * (-.02 - z) / 1.02, z) for x, s, z in r]      # the lower lip stands a little behind
def blend(s): return max(0, 1 - (s - T0) / 1.4)


def pod_side(s, z):
    x0, x1, zt, zb, n = table(POD, s); return (x0 + x1) / 2 + (x1 - x0) / 2 * max(0, 1 - min(1, abs(z - (zt + zb) / 2) / ((zt - zb) / 2))**n)**(1 / n)


def pod_edge(s, x, up):
    x0, x1, zt, zb, n = table(POD, s); return (zt + zb) / 2 + (1 if up else -1) * (zt - zb) / 2 * max(0, 1 - min(1, abs(x - (x0 + x1) / 2) / ((x1 - x0) / 2))**n)**(1 / n)


# ---- back: from the head rest over the spine.  s, half width, top ----
S0 = 3.72
BACK = [(S0, .452, .610), (4.10, .450, .585), (4.60, .436, .540), (5.20, .405, .485), (6.00, .365, .435), (7.00, .335, .405), (8.00, .320, .392), (9.00, .310, .385), (9.80, .290, .378), (10.6, .250, .366), (11.2, .200, .355)]


def foot(s, w): return half(s, True, w) - .035


def back_ring(s, n=26):
    w, zt = table(BACK, s); f = max(0, 1 - (s - S0) / 1.6); zb = foot(s, w) + (CAN0 - foot(s, w)) * f**2; e = .86 + .10 * (1 - f)
    return [(w * cos(a) * (1 + .08 * f * sin(a)**3), s, zb + (zt - zb) * sin(a)**e) for a in (pi * k / n for k in range(n + 1))]


# ---- wing: shoulder wing, hangs by 3 degrees, step ("tooth") in the front edge ----
XR, TOOTH, SPAN = 1.20, 3.93, 6.74
def LE(x): return 5.78 + .312 * (x - 1.20) - (.115 if x > TOOTH else 0)
TE = lambda x: 8.66 + .004 * (x - XR)
HINGE = lambda x: 7.99 + .037 * (x - XR)
WZ = lambda x: .010 - .052 * max(0, x - XR)
WT = .054
F0, F1, F2, F3 = 1.36, 3.86, 3.90, 6.50      # flap, aileron
put_w = lambda x, s, h: (x, s, WZ(x) + h)


def wing(part, flap, ail):
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(.42), full(1.20), full(F0 - .012)], [0] * 3, [1] * 3, put_w, WT)
    for xs in ((F0 - .012, 2.2, 3.0, F1 + .010), (F1 + .010, TOOTH), (TOOTH + 1e-6, 4.6, 5.6, F3 + .012)):
        a = [full(x) for x in xs]; surface(part, a, [0] * len(a), [cut(q) for q in a], put_w, WT)
    surface(part, [full(F3 + .012), full(SPAN)], [0] * 2, [1] * 2, put_w, WT)
    for p, xs in ((flap, (F0, 2.2, 3.0, F1)), (ail, (F2, TOOTH + .002, 4.6, 5.6, F3))):
        a = [full(x) for x in xs]; surface(p, a, [cut(q) + .007 for q in a], [1] * len(a), put_w, WT)


def wing_low(x, s):
    ch = TE(x) - LE(x); return WZ(x) - g18.g16.shape(min(1, max(0, (s - LE(x)) / ch))) * WT * ch


# ---- pods at the wing tips with split air brakes ----
TX, TZ = 6.94, WZ(6.94)
TIP = [(7.10, .010, .008), (7.12, .055, .042), (7.18, .110, .085), (7.30, .165, .118), (7.48, .200, .138), (7.80, .212, .148), (8.60, .212, .148), (9.05, .200, .122), (9.24, .186, .092)]

# ---- fin: one; h = z ----
up_fin = lambda h, s, t: (t, s, h)
FH = 2.92
FLE = lambda h: 10.28 + .715 * (h - .40)
FTE = lambda h: 13.10 - .130 * (h - .50)
RHINGE = 12.36
RUD0, RUD1 = .605, 1.98
FT = .021

# ---- tail plane: fixed front, elevators; rises by 5 degrees ----
SX, SZ, RISE = .42, .165, math.radians(5)
SL = lambda x: 11.62 + .372 * (x - .42)
ST = lambda x: 13.22 - .080 * (x - .42)
SH = lambda x: 12.70 + .055 * (x - .42)
STIP = 2.42
stab_at = lambda x, s, h: (SX + (x - SX) * cos(RISE) - h * sin(RISE), s, SZ + (x - SX) * sin(RISE) + h * cos(RISE))

# ---- canopy: flat front glass, metal above and behind the pilot ----
CANOPY = [(1.92, .06, -.265), (1.99, .165, -.215), (2.12, .265, -.115), (2.30, .335, .035), (2.55, .388, .245), (2.80, .420, .440), (2.96, .432, .535), (3.12, .440, .590), (3.35, .447, .618), (S0, .452, .610)]
CS = [1.92, 1.95, 1.99, 2.05, 2.12] + [2.21 + .0943 * i for i in range(17)]; CS[-1] = S0
CAN0 = half(S0, True, .452) - .012
BOW = 2.86


def canopy_ring(s, grow=0.0, n=26):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow; zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .08 * sin(a)**3), s, zb + (top - zb) * sin(a)**.86))(pi * k / n)) for k in range(n + 1)]


DS, DZ = -1.12, -.76          # the pilot of the F-16 moved to here

# ---- load.  pylons: x, front, depth below the wing ----
PY = {1: (2.02, 5.62, .36), 2: (2.78, 5.86, .37), 3: (3.56, 6.08, .36), 4: (4.32, 6.22, .35), 5: (5.06, 6.62, .27)}
def under(k): x, s, d = PY[k]; return wing_low(x, 7.2) - d + .04
TANK_AT = (PY[1][0], 4.75, under(1) - .285)
BOMB_AT = (PY[2][0], 5.80, under(2) - .195)
#        x, nose, z, length, radius, kind; fired in this order from both sides
ROCKETS = [(PY[5][0], 6.02, under(5) - .150, 2.15, .060, 'heat'), (PY[4][0], 5.05, under(4) - .225, 3.55, .1375, 'ground'), (PY[3][0], 4.92, under(3) - .225, 3.55, .1375, 'ground')]


def ground_rocket(p, x, s, z, L, r):
    """Kh-25: glass seeker, small front fins, big wings at the back, two exhausts at the sides"""
    p.ball((x, s + .075, z), (.070, .075, .070), VISOR, 9, 4)
    p.spin((x, s + .06, z), (x, s + L, z), [(0, .072), (.010, .080), (.055, .108), (.056, .112), (.115, .131), (.150, r), (.965, r), (1, .118)], WHITE, 13)
    p.tube((x, s + L - .005, z), (x, s + L + .012, z), .075, .070, DARK, 8)
    for q in range(4):
        w = pi / 4 + q * pi / 2; d = (cos(w), sin(w)); t = .008; n = (-d[1] * t, d[0] * t)
        for f in (((.115, .43), (.120, .66), (.235, .66), (.235, .59)), ((.13, 2.02), (.13, 3.18), (.375, 3.18), (.375, 2.98)), ((.13, 3.205), (.13, 3.40), (.360, 3.36), (.375, 3.205))):
            v = [(x + d[0] * rr + n[0] * e, s + ss, z + d[1] * rr + n[1] * e) for e in (1, -1) for rr, ss in f]
            p.add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6)], WHITE)
    for e in (1, -1): p.spin((x + e * .115, s + 2.55, z), (x + e * .165, s + 2.68, z), [(0, .045), (.7, .045), (1, .036)], DARK, 6)


def build():
    P = {}
    b = Part('Body')
    ss = [.02, .05, .12, .22, .30, .36, .44, .60, .80, 1.05, 1.35, 1.65, 1.92, 2.08, 2.20, 2.40, 2.65, 2.9, 3.2, 3.5, S0, 4.0, 4.35, 4.7, 5.1, 5.6, 6.2, 6.9, 7.6, 8.2, 8.7, 9.1, 9.5, 9.9, 10.3, 10.7, 11.1, 11.5, 11.9, 12.3, 12.7, 13.1, 13.5, 13.8, 14.0, 14.15, 14.23, 14.28]
    c0, c1 = ss.index(2.20), ss.index(S0)
    b.loft([ring(s) for s in ss], SKIN, True, True, skip=lambda i, k: c0 <= i < c1 and (k < 6 or k >= NR - 6))
    bs = [S0, 3.8, 3.95, 4.15, 4.4, 4.7, 5.0, 5.4, 5.9, 6.5, 7.2, 8.0, 8.8, 9.5, 10.1, 10.7, 11.2]
    b.loft([back_ring(s)[::-1] for s in bs], SKIN, False, True)

    r = Part('r')
    # ---- pod: intake, engine, plain nozzle ----
    st = [4.62, 4.80, 5.05, 5.35, 5.7, 6.1, 6.6, 7.1, 7.6, 8.05, 8.5, 8.9, 9.3, 9.65, 9.95, 10.2, ES]
    lip = [raked(pod(T0, i, T0 + a)) for i, a in ((.062, .055), (.046, .012), (.030, -.012), (.015, -.010), (.004, .018))]
    r.loft(lip + [raked(pod(s), blend(s)) for s in st], SKIN)
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    r.loft([raked(pod(T0, .065, T0 + .053)), *(raked(pod(s, q), blend(s)) for s, q in ((4.80, .085), (5.2, .120), (5.8, .17), (6.5, .23))), pod(7.0, .28, k=.8)][::-1], INTAKE, True)
    r.loft([pod(ES), pod(ES, .014, ES + .012), pod(ES, .10, ES + .012)], SKIN)
    # plate that keeps the slow air of the fuselage out of the intake
    r.loft([[(x0, s, zt), (x1, s, zt), (x1, s, zb), (x0, s, zb)][::-1] for s, x0, x1, zt, zb in ((4.22, .56, .612, -.25, -.95), (4.50, .55, .650, -.12, -1.04), (4.80, .50, .690, -.08, -1.12), (5.3, .45, .70, -.06, -1.15))], SKIN, True, True)
    # ---- wing, tip pod, pylons ----
    hinge = lambda x0, x1: ((x0 + x1) / 2, HINGE((x0 + x1) / 2), WZ((x0 + x1) / 2))
    fl, al = Part('FlaperonR', hinge(F0, F1)), Part('AileronR', hinge(F2, F3)); wing(r, fl, al)
    r.loft([[(TX + w * math.copysign(abs(cos(a))**.8, cos(a)), s, TZ + h * math.copysign(abs(sin(a))**.8, sin(a))) for a in (pi / 2 - 2 * pi * i / 24 for i in range(24))] for s, w, h in TIP], SKIN, True, True)
    r.spin((TX, 8.10, TZ - .135), (TX, 8.36, TZ - .135), [(0, .02), (.3, .055), (.7, .055), (1, .02)], LIGHT, 7)
    for k, (x, s, d) in PY.items():
        zl = wing_low(x, 7.2); z1 = zl - d + .06; zu = WZ(x) - .012
        rows = [(s, .012, z1 + .10, z1 + .15), (s + .10, .040, z1 + .035, z1 + .19), (s + .32, .058, z1, min(zu, z1 + .27)), (LE(x) + .16, .062, z1, zu), (7.2, .062, z1, zu), (HINGE(x) - .22, .045, z1 + .03, zu), (HINGE(x) - .03, .012, z1 + .14, zu)]
        r.loft([[(x - w, q, a), (x + w, q, a), (x + w, q, c), (x - w, q, c)] for q, w, a, c in rows], SKIN, True, True)
        if k > 1: r.box(x - .072, x + .072, s + .35, 7.55, z1 - .055, z1 + .005, SKIN, .9, .05)
    x, s, z = ROCKETS[0][0], ROCKETS[0][1], under(5)
    r.box(x - .034, x + .034, s + .45, s + 2.05, z - .105, z - .025, SKIN, 1, .10)
    for q in (3, 4): r.box(PY[q][0] - .050, PY[q][0] + .050, 5.95, 7.75, under(q) - .095, under(q) - .02, SKIN, 1, .10)
    for x in (1.75, 2.45, 3.2): r.spin((x, 7.80, wing_low(x, 7.95) + .01), (x, 8.70, WZ(x) - .055), [(0, .008), (.3, .045), (.7, .045), (1, .008)], SKIN, 6)      # rails of the flap
    for x in (4.4, 5.9): r.spin((x, 7.90, wing_low(x, 8.05) + .008), (x, 8.40, WZ(x) - .05), [(0, .006), (.35, .030), (.7, .030), (1, .006)], SKIN, 5)
    for x in (4.6, 5.2, 5.8, 6.3): r.tube((x, TE(x) - .01, WZ(x)), (x, TE(x) + .13, WZ(x) - .01), .006, .003, DARK, 3)
    # ---- fixed part of the tail plane ----
    full = lambda x: (x, SL(x), ST(x)); cut = lambda q: (SH(q[0]) - q[1]) / (q[2] - q[1])
    xs = (.50, 1.1, 1.75, STIP - .10); q = [(.10, SL(.10), ST(.10)), full(.488)]; surface(r, q, [0] * 2, [cut(a) for a in q], stab_at, .040)
    q = [full(.488)] + [full(x) for x in xs[1:]] ; surface(r, q, [0] * 4, [cut(a) for a in q], stab_at, .040)
    q = [full(STIP - .10), full(STIP - .05), (STIP - .012, SL(STIP) + .06, ST(STIP) - .02), (STIP, SL(STIP) + .22, ST(STIP) - .08)]; surface(r, q, [0] * 4, [1] * 4, stab_at, .040)
    el = Part('StabR', stab_at(1.4, SH(1.4), 0)); q = [full(x) for x in (.51, 1.1, 1.75, STIP - .112)]; surface(el, q, [cut(a) + .010 for a in q], [1] * 4, stab_at, .040)
    # ---- scoops on the pods and at the tail ----
    for x0, x1, s, L in ((.62, .80, 8.80, .50), (.90, 1.02, 8.95, .36)):
        r.loft([[(x0, a, pod_edge(a, x0, True) - .04), (x1, a, pod_edge(a, x1, True) - .04), (x1 - .02, a, pod_edge(a, x1, True) + h), (x0 + .02, a, pod_edge(a, x0, True) + h)][::-1] for a, h in ((s, .055), (s + .08, .070), (s + L * .5, .055), (s + L, -.01))], SKIN, True, True)
    r.loft([[(x, a, z) for x, z in ((.375 + w, .245 + h), (.375 + w, .245 - h), (.30, .245 - h), (.30, .245 + h))] for a, w, h in ((10.55, .055, .035), (10.75, .085, .055), (11.15, .055, .04), (11.45, .00, .02))], SKIN, True, True)
    b.join(r); b.join(r.mirror('l'))

    # ---- fin with rudder ----
    full = lambda h: (h, FLE(h), FTE(h)); cut = lambda h: (RHINGE - FLE(h)) / (FTE(h) - FLE(h)); hs = (RUD0 - .012, 1.0, 1.5, RUD1 + .012)
    surface(b, [full(.25), full(RUD0 - .012)], [0] * 2, [1] * 2, up_fin, FT)
    surface(b, [full(h) for h in hs], [0] * 4, [cut(h) for h in hs], up_fin, FT)
    surface(b, [full(RUD1 + .012), full(2.4), full(2.66), (2.80, FLE(2.80) + .04, FTE(2.80)), (2.875, FLE(2.875) + .13, FTE(2.875) - .01), (FH, FLE(FH) + .30, FTE(FH) - .05)], [0] * 6, [1] * 6, up_fin, FT)
    rud = Part('Rudder', (0, RHINGE, RUD0)); hs = (RUD0, 1.0, 1.5, RUD1); surface(rud, [full(h) for h in hs], [cut(h) + .009 for h in hs], [1] * 4, up_fin, FT); P['Rudder'] = rud
    ridge = []
    for s, w, z in ((9.55, .012, .392), (9.75, .035, .47), (10.1, .040, .50), (10.45, .044, .60), (10.75, .046, .76), (11.1, .02, .82)): ridge.append([(w * 1.9, s, .31), (w, s, .31 + (z - .31) * .6), (w * .3, s, z), (-w * .3, s, z), (-w, s, .31 + (z - .31) * .6), (-w * 1.9, s, .31)])
    b.loft(ridge, SKIN, True, True)
    # drives of the rudder, lamps on the fin, tail cone with the brake parachute
    for z in (1.02, 1.62): b.loft([[(-w, s, z - .030), (w, s, z - .030), (w, s, z + .030), (-w, s, z + .030)] for s, w in ((12.05, .025), (12.16, .050), (12.42, .042), (12.58, .012))], SKIN, True, True)
    b.spin((0, 12.72, 2.12), (0, 13.02, 2.12), [(0, .030), (.7, .036), (1, .012)], LIGHT, 6)
    b.tube((0, 12.80, 2.45), (0, 13.10, 2.45), .010, .006, DARK, 4)
    b.spin((0, 13.10, .495), (0, 14.52, .435), [(0, .03), (.12, .085), (.55, .115), (.80, .108), (.93, .080), (.99, .045), (1, .02)], SKIN, 10)
    b.spin((0, 14.20, .25), (0, 14.36, .25), [(0, .085), (.6, .080), (1, .055)], DARK, 9)

    # ---- frame of the canopy: sill, edges of the flat glass, bow, metal roof ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, _ = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, min(w + .045, table(BODY, s)[0] * .985))
            q = [(e * (w + .050), s, z2 - .025), (e * (w + .028), s, z + .012), (e * (w + .006), s, z + .044), (e * (w - .028), s, z + .044)]; rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, True, True)
        rail = []
        for s in [q for q in CS if 1.98 < q < BOW + .05]:
            w, top = table(CANOPY, s); zb = half(s, True, w) - .012; pt = lambda a, g_: (e * (w + g_) * cos(a) * (1 + .08 * sin(a)**3), s, zb + (top + g_ - zb) * sin(a)**.86); rail.append([pt(.98, -.012), pt(.98, .013), pt(1.09, .013), pt(1.09, -.012)])
        b.loft(rail, SKIN, True, True)
        b.loft([[(x, s, z) for x, _, z in (canopy_ring(s, .010)[i] for i in ((0, 1, 2) if e > 0 else (26, 25, 24)))] for s in (S0 - .10, S0)], SKIN, closed=False)
    s0 = CANOPY[0][0]; zf = half(s0, True, .03)
    b.loft([[(.110, s0, zf - .02), (.085, s0, zf + .012), (.060, s0, zf + .044), (-.060, s0, zf + .044), (-.085, s0, zf + .012), (-.110, s0, zf - .02)],
            [(.04, s0 - .12, zf - .05), (.035, s0 - .12, zf - .045), (.03, s0 - .12, zf - .038), (-.03, s0 - .12, zf - .038), (-.035, s0 - .12, zf - .045), (-.04, s0 - .12, zf - .05)]], SKIN, True, True)
    for s, w in ((BOW, .075), (S0 - .075, .075)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.024)], canopy_ring(s, .013), canopy_ring(min(s + w, S0), .013), [(x, s + w, z) for x, _, z in canopy_ring(min(s + w, S0), -.024)], [(x, s, z) for x, _, z in canopy_ring(s, -.024)]], SKIN, closed=False)
    roof = [q for q in CS if q > BOW]; roof = [BOW + .02] + roof
    b.loft([canopy_ring(s, .008)[9:18] + canopy_ring(s, -.016)[9:18][::-1] for s in roof], SKIN, True, True)      # armour above the pilot
    b.loft([[(x, s, z) for x, z in ((-.085, a), (.085, a), (.070, c), (-.070, c))] for s, a, c in ((2.90, .50, .60), (2.95, .50, .70), (3.12, .55, .72), (3.40, .59, .645))], SKIN, True, True)      # box of the mirror

    # ---- small things ----
    for e, L in ((1, 1.42), (-1, 1.18)):          # two long probes on the nose
        x = e * .235; b.spin((x, .42, -.665), (x, .42 - L, -.690), [(0, .040), (.18, .032), (.20, .024), (.80, .020), (.82, .012), (1, .006)], STEEL, 7); b.box(x - .022, x + .022, .20, .62, -.72, -.66, SKIN, .8, .08)
    for a in (0, pi / 2): d = (.095 * cos(a), .095 * sin(a)); plate(b, [(.235 - d[0], -.36, -.679 - d[1]), (.235 + d[0], -.36, -.679 + d[1]), (.235 + d[0], -.27, -.679 + d[1]), (.235 - d[0], -.27, -.679 - d[1])], (.004, 0, .004), STEEL)
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.15, z + h), (x - .012, s + L * .75, z + h)], (.024, 0, 0), SKIN)
    top = lambda s: table(BACK, s)[1] - .02
    low = lambda s: half(s, False, 0) + .02
    blade(0, 6.05, top(6.05), .30, .24); blade(0, 7.75, top(7.75), .09, .14); blade(0, 5.55, low(5.55), -.17, .16)
    plate(b, [(-.012, 11.72, -.52), (-.012, 12.32, -.36), (-.012, 12.34, -.56), (-.012, 11.86, -.70)], (.024, 0, 0), SKIN)          # aerial below the tail
    for e in (1, -1):
        b.spin((e * .33, .98, -.66), (e * .47, .90, -.66), [(0, .022), (.6, .013), (1, .005)], STEEL, 6)
        for q in (0, 1): b.box(min(e * .10, e * .27), max(e * .10, e * .27), 11.05 + q * .42, 11.40 + q * .42, .36, .405, SKIN, .95, .03)          # flares against rockets
        blade(e * .30, 1.12, half(1.12, True, .30) - .02, .10, .07)
    # gun: two barrels in the lower left side of the nose
    gx = -.235
    b.loft([[(gx + w * cos(a), s, -1.235 + dz + h * sin(a)) for a in (pi / 2 - 2 * pi * i / 18 for i in range(18))] for s, w, h, dz in ((.80, .092, .066, -.035), (.84, .105, .078, -.035), (1.30, .110, .085, -.050), (1.9, .06, .05, -.06), (2.15, .01, .01, -.05))], SKIN, False, True)
    b.loft([[(gx + w * cos(a), s, -1.270 + h * sin(a)) for a in (pi / 2 - 2 * pi * i / 18 for i in range(18))] for s, w, h in ((.805, .088, .062), (1.0, .080, .056))], DARK, False, True)
    for e in (1, -1): b.tube((gx + e * .040, .70, -1.270), (gx + e * .040, 1.05, -1.270), .031, .031, STEEL, 7); b.tube((gx + e * .040, .698, -1.270), (gx + e * .040, .72, -1.270), .020, .020, DARK, 6)
    P['Body'] = b
    for p in (fl, al, el): n = p.name[:-1]; P[n + 'R'], P[n + 'L'] = p, p.mirror(n + 'L')

    # ---- nozzle: plain tube with a cone inside, no afterburner ----
    z = Part('ExhaustR', (EX, ES, EZ)); circ = lambda s, q: [(EX + q * cos(2 * pi * i / 40), ES + s, EZ + q * sin(2 * pi * i / 40)) for i in range(40)]
    z.loft([circ(-.78, .285), circ(-.03, .285), circ(.02, .272), circ(.10, .268), circ(.105, .262), circ(.115, .262), circ(.12, .268), circ(.26, .258), circ(.275, .250)], METAL, True)
    z.loft([circ(.275, .250), circ(.272, .240), circ(.10, .248), circ(-.25, .262), circ(-.60, .268)], HOT)
    z.loft([circ(-.60, .268), circ(-.62, .13)], HOT); z.loft([circ(-.62, .13), circ(-.45, .120), circ(-.20, .070), circ(-.06, .015)], METAL, False, True)
    for i in range(8):
        a = 2 * pi * i / 8 + .2; z.tube((EX + .10 * cos(a), ES - .45, EZ + .10 * sin(a)), (EX + .258 * cos(a), ES - .42, EZ + .258 * sin(a)), .013, .013, STEEL, 3, False)
    P['ExhaustR'], P['ExhaustL'] = z, z.mirror('ExhaustL')

    # ---- tanks, bombs, rockets ----
    x, s, z = TANK_AT; tk = Part('TankR', (x, s + 2.1, z))
    tk.spin((x, s, z), (x, s + 4.25, z), [(0, .010), (.012, .040), (.05, .108), (.11, .175), (.19, .230), (.28, .255), (.38, .262), (.60, .262), (.72, .235), (.84, .170), (.94, .085), (1, .012)], SKIN, 14)
    for q in range(4):
        w = pi / 4 + q * pi / 2; plate(tk, [(x + rr * cos(w), s + d, z + rr * sin(w)) for rr, d in ((.10, 3.62), (.04, 4.12), (.31, 4.20), (.31, 3.95))], (-.010 * sin(w), 0, .010 * cos(w)), SKIN)
    P['TankR'], P['TankL'] = tk, tk.mirror('TankL')
    x, s, z = BOMB_AT
    for i, e in enumerate((1, -1), 1): p = Part(f'Bomb{i}', (x * e, s + 1.1, z)); bomb(p, x * e, s, z); P[p.name] = p
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); (missile(p, x * e, s, zz, L, q, kind) if kind == 'heat' else ground_rocket(p, x * e, s, zz, L, q)); P[p.name] = p

    # ---- glass ----
    g = Part('Glass'); g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(-.075, 2.42, -.02), (.075, 2.42, -.02), (.065, 2.52, .14), (-.065, 2.52, .14)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0); P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit'); tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    T = ((2.12, .26, -.62, -.24), (2.5, .33, -.78, -.17), (3.1, .37, -.78, -.12), (S0 - .02, .38, -.75, -.09))
    c.loft([tub(*q) for q in T], COCKPIT, closed=False); c.add(tub(*T[-1]), [(3, 2, 1, 0)], COCKPIT); c.add(tub(*T[0]), [(0, 1, 2, 3)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = []
        for s in (2.22, 2.45, 2.7, 3.0, 3.35, S0 - .02): wc = table(CANOPY, s)[0]; q.append([(e * line([(a[0], a[1]) for a in T], s), s, line([(a[0], a[3]) for a in T], s)), (e * (wc - .010), s, half(s, True, wc) + .034)])
        c.loft(q if e > 0 else q[::-1], DARK, closed=False)
    c.loft([[(x, s, z) for x, z in ((-w, h - .10), (-w, h * 1.0), (-w * .55, h + .035), (w * .55, h + .035), (w, h * 1.0), (w, h - .10))] for s, w, h in ((2.10, .17, -.175), (2.20, .25, -.110), (2.45, .29, -.060))], DARK, True, True)
    c.box(-.085, .085, 2.32, 2.54, -.04, -.010, DARK, .8, .05)
    for x in (-.083, .073): c.box(x, x + .010, 2.42, 2.52, -.02, .145, DARK, 1, .06)
    g18.crew(c, DS, DZ)
    wall = [(x * .97, S0 - .03, z - .014) for x, _, z in canopy_ring(S0)]      # armour behind the seat
    c.add(wall, [tuple(reversed(range(len(wall))))], DARK); c.add([(x, s + .004, z) for x, s, z in wall], [tuple(range(len(wall)))], DARK)
    c.box(-.22, .22, S0 - .16, S0 - .035, -.10, .42, DARK, .75)
    for e in (1, -1): c.tube((e * .24, 3.42, .0), (e * .16, S0 - .05, .40), .018, .014, METAL, 6)
    P['Cockpit'] = c

    # ---- landing gear: one wheel on every leg, as on the real jet ----
    NS, w0 = 3.98, G + .33; ng = Part('GearNose', (0, 3.72, -1.30)); wheel(ng, (0, NS, w0), .330, .20)
    ng.tube((0, 3.66, -1.28), (0, 3.76, -1.56), .068, .062, WHITE, 11); ng.tube((0, 3.75, -1.54), (0, 3.80, w0 + .02), .045, .045, STEEL, 9)
    for e in (1, -1):
        ng.tube((e * .02, 3.80, w0 + .06), (e * .150, 3.83, w0 + .03), .036, .032, WHITE, 7); ng.tube((e * .150, 3.82, w0 + .03), (e * .150, NS, w0), .036, .036, WHITE, 7); ng.tube((e * .100, NS, w0), (e * .185, NS, w0), .045, .038, STEEL, 8)
        ng.tube((e * .14, 3.20, -1.38), (e * .045, 3.74, -1.52), .024, .024, WHITE, 7); ng.tube((e * .045, 3.70, -1.30), (e * .062, 3.79, w0 + .05), .009, .009, DARK, 3)
        ng.spin((e * .125, 3.60, -1.50), (e * .125, 3.68, -1.50), [(0, .062), (1, .042)], LIGHT, 10)
    ng.tube((-.12, 3.68, -1.50), (.12, 3.68, -1.50), .014, .014, WHITE, 5)
    guard = lambda q: [[(x, NS + q * cos(a), w0 + q * sin(a)) for x in (-.125, -.06, .06, .125)] for a in (math.radians(25 - 11 * i) for i in range(9))]          # mudguard behind the wheel
    A, B = guard(.362), guard(.374); ng.loft([q + p[::-1] for q, p in zip(A, B)], WHITE, True, True)
    for e in (1, -1): ng.tube((e * .135, NS, w0), (e * .118, NS + .36, w0 + .04), .012, .012, WHITE, 4)
    for q in (.15, .55, .93): ng.spin((0, 3.66 + .10 * q, -1.28 - .28 * q), (0, 3.67 + .10 * q, -1.28 - .28 * q - .035), [(0, .080), (1, .080)], STEEL, 10)
    P['GearNose'] = ng
    MS, X, w1 = 7.52, 1.37, G + .42; mg = Part('GearMainR', (.98, 7.20, -1.28)); u, v, hub = (.98, 7.18, -1.24), (1.12, 7.36, -1.62), (1.15, MS, w1)
    wheel(mg, (X, MS, w1), .420, .29); mg.tube(u, v, .090, .080, WHITE, 12); mg.tube((1.115, 7.352, -1.60), hub, .058, .060, STEEL, 10); mg.tube(hub, (X + .14, MS, w1), .062, .046, STEEL, 9)
    mg.tube((.58, 7.24, -1.38), (1.09, 7.34, -1.56), .040, .034, WHITE, 8); mg.tube((1.02, 6.62, -1.36), (1.10, 7.32, -1.55), .036, .030, WHITE, 8)
    for q in (.2, .6, .92): p0 = [i_ + (j - i_) * q for i_, j in zip(u, v)]; p1 = [i_ + (j - i_) * (q + .07) for i_, j in zip(u, v)]; mg.spin(p0, p1, [(0, .101), (1, .101)], STEEL, 10)
    for a, c_ in (((1.12, 7.42, -1.58), (1.12, 7.66, -1.62)), ((1.12, 7.66, -1.62), (1.14, 7.57, w1 + .06))): mg.tube(a, c_, .028, .022, STEEL, 6)
    mg.spin((X - .17, MS, w1), (X - .09, MS, w1), [(0, .18), (.5, .235), (1, .24)], DARK, 12)
    for q in range(8): a = pi * q / 4; c_ = (MS + .15 * cos(a), w1 + .15 * sin(a)); mg.tube((X + .078, *c_), (X + .098, *c_), .015, .015, STEEL, 3)
    mg.tube((.93, 7.14, -1.30), (1.05, 7.32, -1.62), .011, .011, DARK, 3); mg.tube((1.05, 7.32, -1.62), (1.11, 7.46, w1 + .08), .011, .011, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    dn = Part('DoorNoseR', (.235, 3.6, -1.42)); plate(dn, [(.230, 2.95, -1.412), (.230, 4.15, -1.412), (.330, 4.10, -1.70), (.330, 3.02, -1.70)], (.018, 0, 0), SKIN); P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (.52, 6.9, -1.42)); plate(dm, [(.515, 6.10, -1.405), (.515, 7.72, -1.415), (.44, 7.66, -1.80), (.44, 6.18, -1.80)], (.018, 0, 0), SKIN); P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # ---- dark wells ----
    w = Part('GearWells')
    def well(x0, x1, s0, s1, f, e=1, m=8):
        q = [[(e * (x0 + (x1 - x0) * i / 6), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 6) - .007) for i in range(7)] for j in range(m + 1)]; w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.22, .22, 2.95, 4.15, lambda s, x: half(s, False, x))
    for e in (1, -1): well(.53, 1.10, 6.10, 7.72, lambda s, x: min(pod_edge(s, x, False), half(s, False, x) if x < .53 else 9), e)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}; print(len(P), t, sum(t.values()))
