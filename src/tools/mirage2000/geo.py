"""Shape of the Mirage 2000 (single seat) in metres, after the reference sheet of 26 Dec and, where the sheet is wrong, the real jet: x = right wing,
s = distance back from the tip of the nose (without the probe), z = up (0 = wing root). Places were measured on side photos of aerospaceweb.org
(mirage2000_05, _08, _01) and checked against span 9.13 m, wing 41 m2, height 5.2 m. The drawing on that page (mirage2000_schem_01.gif) shows a
Mirage III, do not use it. Tools come from the F-16, the pilot from the F/A-18."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, missile, pylon, wheel, plate = g18.Part, g18.table, g18.surface, g18.missile, g18.pylon, g18.wheel, g18.plate
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
G = -1.66                             # the ground under the wheels
MID = 7.3                             # metres from the tip of the nose to the middle of the jet
LIFT = -.35                           # the middle of the jet is this much above the wing
EX, EZ, ER, ES, Q = 0.0, .445, .535, 13.28, 20      # nozzle: middle, radius, where it starts, petals
END = 13.30                           # end of the fuselage
sin, cos, pi = math.sin, math.cos, math.pi


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage without the back: s, half width, top, middle, bottom ----
BODY = [
    (0, .010, -.010, -.020, -.030), (.12, .050, .034, -.018, -.068), (.50, .165, .152, .0, -.150), (1.00, .285, .300, .038, -.226), (1.60, .392, .455, .090, -.288), (2.40, .485, .622, .150, -.330),
    (3.20, .540, .750, .200, -.348), (4.00, .568, .835, .230, -.356), (4.80, .585, .895, .250, -.362), (5.60, .600, .950, .270, -.367), (6.50, .635, .995, .285, -.376), (7.50, .675, 1.020, .295, -.385),
    (8.50, .695, 1.035, .310, -.385), (9.50, .700, 1.040, .340, -.360), (10.5, .690, 1.040, .370, -.310), (11.5, .665, 1.035, .405, -.225), (12.5, .615, 1.015, .435, -.140), (END, .556, 1.001, EZ, -.111)]
ANG = [math.radians(a) for a in range(0, 82, 9)]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s)
    h = (zt - ze) if up else (ze - zb)
    n = table([(0, 2.0), (2.4, 2.0), (3.6, 2.2), (9, 2.2), (12.5, 2.0)], s)[0] if up else table([(0, 2.0), (2.6, 2.0), (4.5, 2.3), (9.5, 2.5), (13, 2.0)], s)[0]
    a = h * max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + a if up else ze - a


def ring(s, at=None, inset=0.0):
    b, zt, ze, zb = table(BODY, s); k = 1 - inset / b; at = s if at is None else at
    xx = [b * sin(a) for a in ANG] + [b * sin(math.radians(86))]
    r = [(x, half(s, True, x)) for x in xx] + [(b, ze)] + [(x, half(s, False, x)) for x in reversed(xx)]
    r = [(x * k, at, ze + (z - ze) * k) for x, z in r]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- back: from the canopy to the end of the fin.  s, half width, foot, top ----
S0 = 5.50
BACK = [(S0, .420, .740, 1.365), (6.10, .450, .780, 1.348), (7.00, .465, .800, 1.312), (8.00, .450, .820, 1.278), (9.00, .420, .840, 1.246), (10.0, .370, .860, 1.212), (11.0, .300, .860, 1.176),
        (12.0, .220, .840, 1.132), (13.0, .150, .800, 1.078), (13.24, .120, .800, 1.055)]


def back_ring(s, n=24):
    w, zb, zt = table(BACK, s)
    f = max(0, 1 - (s - S0) / 1.2)
    zb = zb + (CAN0 - zb) * f**2          # starts exactly where the glass ends
    e = .9 - .10 * (1 - f)
    return [(w * cos(a) * (1 + .13 * f * sin(a)**3), s, zb + (zt - zb) * sin(a)**e) for a in (pi * k / n for k in range(n + 1))]


# ---- intake on each side: half a circle, flat side to the fuselage; runs back along the fuselage and sinks into it.  s, inner x, outer x, middle z, half height ----
T0 = 5.56
TUBE = [(T0, .648, 1.000, .350, .435), (5.90, .640, 1.030, .345, .458), (6.40, .590, 1.050, .335, .482), (7.00, .480, 1.052, .328, .500), (8.00, .380, 1.012, .310, .510), (9.00, .300, .955, .270, .480), (10.0, .250, .885, .215, .430),
        (11.0, .200, .800, .160, .350), (12.0, .150, .665, .120, .260), (12.9, .100, .430, .110, .170)]


def tube(s, inset=0.0, at=None):
    xi, xo, zc, h = table(TUBE, s); out = []
    n = table([(0, 2.0), (T0, 2.0), (8, 2.15), (13, 2.0)], s)[0]
    for i in range(27):
        a = pi / 2 - pi * i / 26; c_, s_ = max(0, cos(a)), sin(a)
        out.append((xi + (xo - xi) * c_**(2 / n), zc + h * math.copysign(abs(s_)**(2 / n), s_)))
    out += [(xi, zc - h + 2 * h * i / 8) for i in range(1, 8)]
    cx = xi + (xo - xi) * .42; res = []
    for x, z in out:
        d = math.hypot(x - cx, z - zc); k = 1 - inset / d
        res.append((cx + (x - cx) * k, s if at is None else at, zc + (z - zc) * k))
    return res


def side_x(s, z):
    """how wide the jet is at the height z"""
    b, zt, ze, zb = table(BODY, s); h = zt - ze if z > ze else ze - zb
    x = b * math.sqrt(max(0, 1 - ((z - ze) / h)**2))
    if T0 <= s <= 12.9:
        xi, xo, zc, h = table(TUBE, s)
        if abs(z - zc) < h: x = max(x, xi + (xo - xi) * math.sqrt(1 - ((z - zc) / h)**2))
    return x


# ---- wing: a big triangle, the tips cut off ----
XR = .95
LE = lambda x: 6.20 + 1.600 * (x - XR)          # 58 degrees
TE = lambda x: 12.90 - .055 * (x - XR)
F0, F1, F2, F3 = .800, 2.555, 2.580, 4.300      # inner and outer elevon
HINGE = lambda x: 12.03 + .062 * (x - XR)
WZ = lambda x: -.022 * (x - XR)
SPAN = 4.565
WT = .0205


def wing(part, flap, ail):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x: (x, LE(x) if x > .99 else 7.50, TE(x))      # inside the fuselage it starts behind the duct of the intake
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(.50), full(F0 - .008)], [0] * 2, [1] * 2, put, WT)
    for x0, x1, mid in ((F0 - .008, F1 + .010, (1.02, 1.5, 2.0)), (F2 - .010, F3 + .010, (3.0, 3.5, 3.9))):
        a = [full(x) for x in (x0, *mid, x1)]
        surface(part, a, [0] * 5, [cut(q) for q in a], put, WT)
    surface(part, [full(F1 + .010), full(F2 - .010)], [0] * 2, [1] * 2, put, WT)
    a = [full(F3 + .010), full(4.42), full(SPAN - .03), (SPAN, LE(SPAN) + .06, TE(SPAN) - .02)]
    surface(part, a, [0] * 4, [1] * 4, put, WT)
    for p, xs in ((flap, (F0, 1.02, 1.5, 2.0, F1)), (ail, (F2, 3.0, 3.5, 3.9, F3))):
        a = [full(x) for x in xs]
        surface(p, a, [cut(q) + .005 for q in a], [1] * 5, put, WT)


# ---- fin: one, upright; h = z ----
FH, FK = 3.42, 2.70                              # top; from FK on the front edge starts anew
up_fin = lambda h, s, t: (t, s, h)
FLE = lambda h: 10.62 + 1.180 * (h - 1.30)
FTE = lambda h: 13.16 + .165 * (h - 1.30)
FLT = lambda h: 12.18 + 1.05 * (h - FK)          # front edge of the tip
RH = lambda h: 12.50 + .330 * (h - 1.40)         # hinge of the rudder, slanted
RUD0, RUD1 = 1.400, 2.640
FT = .0170

CANOPY = [(3.20, .05, .790), (3.30, .150, .838), (3.45, .240, .910), (3.70, .322, 1.035), (4.00, .382, 1.170), (4.42, .418, 1.312), (4.80, .428, 1.368), (5.15, .428, 1.380), (S0, .420, 1.365)]
CS = [3.20, 3.23, 3.29, 3.36] + [3.45 + .114 * i for i in range(18)] + [S0]
CAN0 = half(S0, True, .420) - .012
BOW = 4.42
DS, DZ = .45, .140            # the pilot of the F-16 moved to here
EYE = 4.458 + DS, .985 + DZ                    # his eyes: s, z
PANEL = 3.40 + DS                              # middle of the instrument panel, screens stand behind it, its cover in front


def canopy_ring(s, grow=0.0, n=24):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .13 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


def on_glass(s, a, grow=0.0):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow; zb = half(s, True, w) - .012
    return (w * cos(a) * (1 + .13 * sin(a)**3), s, zb + (top - zb) * max(0, sin(a))**.9)


OX, IX = 2.95, .985        # pylons: outer wing, root of the wing (one behind the other)
#        x, nose, z, length, radius, kind; fired in this order from both sides
ROCKETS = [(OX, 8.72, WZ(OX) - .385, 2.75, .0785, 'heat'), (IX, 5.92, -.500, 3.10, .080, 'radar'), (IX, 9.98, -.440, 3.10, .080, 'radar')]
TANK_AT = (0, 5.75, -.860)
TANK_L, TANK_R = 5.20, .300


def build():
    P = {}
    b = Part('Body')
    ss = [0, .04, .12, .28, .5, .75, 1.0, 1.3, 1.6, 2.0, 2.4, 2.8, 3.1, 3.28, 3.45, 3.7, 4.0, 4.42, 4.9, S0, 5.9, 6.4, 7.0, 7.6, 8.3, 9.0, 9.8, 10.5, 11.2, 11.9, 12.5, 13.0, END]
    n = len(ring(1))
    b.loft([ring(s) for s in ss], SKIN, True, False, skip=lambda i, k: 3.45 <= ss[i] < S0 and (k < 5 or k >= n - 5))
    b.loft([ring(END), ring(END, END + .012, .010), ring(END, END + .004, .018)], SKIN)
    b.loft([ring(END, END + .001, .0185), ring(13.0, 13.0, .045), ring(12.9, 12.9, .22)], DARK)
    # ---- back ----
    bs = [S0, 5.7, 5.9, 6.1, 6.5, 7.0, 7.6, 8.2, 8.8, 9.4, 10.0, 10.6, 11.2, 11.8, 12.4, 12.9, 13.24]
    b.loft([back_ring(s)[::-1] for s in bs], SKIN, False, True)
    b.spin((0, 10.95, 1.235), (0, 13.78, 1.215), [(0, .012), (.04, .055), (.12, .095), (.30, .112), (.86, .112), (.95, .095), (1, .070)], SKIN, 9)      # housing of the brake parachute
    b.spin((0, 13.781, 1.215), (0, 13.80, 1.215), [(0, .058), (1, .040)], DARK, 8)

    r = Part('r')
    # ---- intake ----
    r.loft([tube(T0, i, T0 + a) for i, a in ((.026, .034), (.017, -.004), (.009, -.014), (.003, -.006))] + [tube(s) for s in (5.60, 5.75, 5.95, 6.2, 6.5, 6.9, 7.4, 8.0, 8.7, 9.4, 10.1, 10.8, 11.5, 12.1, 12.6, 12.9)], SKIN, False, True)
    r.loft([tube(T0, .030, T0 + .036), tube(5.8, .036), tube(6.1, .055), tube(6.5, .085), tube(7.0, .13), tube(7.4, .24)][::-1], INTAKE, True)
    r.spin((.622, 5.02, .350), (.640, 6.40, .345), [(0, .004), (.10, .040), (.25, .105), (.40, .172), (.50, .204), (.58, .212), (.72, .195), (1, .09)], SKIN, 12)      # half cone in front of the intake
    plate(r, [(.955, 6.08, .600), (.940, 6.98, .600), (1.185, 6.98, .665), (1.165, 6.74, .660)], (0, 0, .016), SKIN)      # strake on the intake
    r.loft([[(x0, s, z - h), (x0 + w, s, z - h * .7), (x0 + w, s, z + h * .7), (x0, s, z + h)] for s, x0, w, z, h in ((7.32, .82, .165, .62, .045), (7.55, .78, .200, .62, .055), (8.05, .74, .165, .62, .05), (8.35, .74, .10, .62, .03))], SKIN, False, True)      # small scoop
    r.loft([[(x0, s, z - h), (x0 + w, s, z - h * .7), (x0 + w, s, z + h * .7), (x0, s, z + h)] for s, x0, w, z, h in ((7.326, .83, .145, .62, .033), (7.6, .80, .12, .62, .03))][::-1], DARK, True)
    # gun below the intake
    r.spin((.700, 5.95, -.165), (.660, 8.20, -.215), [(0, .030), (.08, .085), (.30, .120), (.70, .110), (1, .02)], SKIN, 9)
    r.tube((.702, 5.82, -.163), (.700, 6.1, -.167), .030, .030, STEEL, 7); r.tube((.702, 5.815, -.163), (.702, 5.83, -.163), .019, .019, DARK, 6)
    # ---- wing ----
    fl, al = Part('FlaperonR', (F0, HINGE(F0), WZ(F0))), Part('AileronR', (F2, HINGE(F2), WZ(F2)))
    wing(r, fl, al)
    for xh in (1.35, 2.20, 3.05, 3.90): r.spin((xh, HINGE(xh) - .62, WZ(xh) - .040), (xh, HINGE(xh) + .30, WZ(xh) - .040), [(0, .006), (.22, .034), (.62, .040), (.85, .026), (1, .006)], SKIN, 6)      # drives of the elevons
    for xh in (3.85, 4.15, 4.42): r.tube((xh, TE(xh) - .01, WZ(xh)), (xh, TE(xh) + .13, WZ(xh) - .01), .005, .003, DARK, 3)
    r.spin((SPAN - .004, 12.25, WZ(SPAN)), (SPAN - .004, 12.50, WZ(SPAN)), [(0, .006), (.35, .020), (.75, .020), (1, .006)], SKIN, 5)      # lamp on the tip
    # wing root behind: rounded filler up to the nozzle
    r.loft([[(x0, s, z + h), (x1, s, z + h * .35), (x1, s, z - h * .35), (x0, s, z - h)] for s, x0, x1, z, h in ((11.2, .55, .72, .02, .10), (12.0, .52, .765, .03, .10), (12.8, .48, .76, .05, .085), (13.12, .46, .66, .07, .05), (13.26, .46, .58, .08, .02))], SKIN, True, True)
    # pylons with rails
    for px, s0, L, z0, p0, p1, zt in ((OX, 9.35, 1.90, ROCKETS[0][2] + .082, 9.72, 11.35, WZ(OX) - .02), (IX, 6.55, 2.05, ROCKETS[1][2] + .083, 6.72, 8.45, -.05), (IX, 10.55, 2.05, ROCKETS[2][2] + .083, 10.75, 12.45, -.02)):
        pylon(r, px, p0, p1, z0 + .055, zt, .042)
        r.loft([[(px - w, s0 + L * t, z0 + .001 + d), (px + w, s0 + L * t, z0 + .001 + d), (px + w, s0 + L * t, z0 + .001 + h), (px - w, s0 + L * t, z0 + .001 + h)] for t, w, d, h in ((0, .010, .02, .035), (.08, .034, 0, .072), (.92, .034, 0, .072), (1, .014, .012, .04))], SKIN, True, True)
    b.join(r); b.join(r.mirror('l'))

    # ---- fin ----
    full = lambda h: (h, FLE(h), FTE(h)); cut = lambda h: (RH(h) - FLE(h)) / (FTE(h) - FLE(h))
    hs = (RUD0 - .010, 1.80, 2.25, RUD1 + .010)
    surface(b, [full(1.10), full(RUD0 - .010)], [0] * 2, [1] * 2, up_fin, FT)
    surface(b, [full(h) for h in hs], [0] * 4, [cut(h) for h in hs], up_fin, FT)
    surface(b, [full(RUD1 + .010), full(FK)], [0] * 2, [1] * 2, up_fin, FT)
    surface(b, [(h, FLT(h) + d, FTE(h) - e) for h, d, e in ((FK, 0, 0), (3.00, 0, 0), (3.25, .01, 0), (3.36, .09, .02), (FH, .28, .10))], [0] * 5, [1] * 5, up_fin, FT)
    rud = Part('Rudder', (0, RH(RUD0), RUD0)); hs = (RUD0, 1.80, 2.25, RUD1)
    surface(rud, [full(h) for h in hs], [cut(h) + .004 for h in hs], [1] * 4, up_fin, FT)
    P['Rudder'] = rud
    b.loft([[(w, s, 1.10), (0, s, z), (-w, s, 1.10)] for s, z, w in ((9.55, 1.215, .012), (10.0, 1.245, .030), (10.4, 1.320, .034), (10.75, 1.450, .030), (11.05, 1.620, .022), (11.30, 1.78, .012))], SKIN, True, True)      # the fin starts low on the back
    b.spin((0, 12.02, 2.690), (0, 13.98, 2.690), [(0, .010), (.06, .036), (.16, .046), (.90, .046), (.96, .036), (1, .012)], SKIN, 7)      # aerials of the warning system
    b.spin((0, 13.20, 3.33), (0, 13.56, 3.335), [(0, .006), (.4, .026), (.8, .024), (1, .008)], LIGHT, 5)

    # ---- frame of the canopy: rail, bow, flat front pane between two slanted bars ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, _ = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, min(w + .050, table(BODY, s)[0] * .985))
            h = min(.075, .02 + .30 * max(0, s - 3.22))
            xo = max(w + .055, .428 * min(1, max(0, (s - 3.29) / .12)))      # the opening in the body is wider than the front of the glass
            q = [(e * xo, s, half(s, True, xo) - .006 if xo > w + .056 else z2 - .030), (e * (w + .030), s, z + .015), (e * (w + .012), s, z + h), (e * (w - .026), s, z + h)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
        bar = []
        for i in range(9):
            s = 3.29 + (BOW + .02 - 3.29) * i / 8; a = math.radians(40 + 24 * (i / 8)**.8); d = math.radians(4.5 if i else 6)
            q = [on_glass(s, a - d, -.015), on_glass(s, a - d, .010), on_glass(s, a + d, .010), on_glass(s, a + d, -.015)]
            q = [(e * x_, s_, z_) for x_, s_, z_ in q]; bar.append(q if e > 0 else q[::-1])
        b.loft(bar, SKIN, True, True)
    s0 = CANOPY[0][0]; zf = half(s0, True, .03)
    b.loft([[(.115, s0 + .02, zf - .02), (.085, s0 + .02, zf + .018), (.060, s0 + .02, zf + .045), (-.060, s0 + .02, zf + .045), (-.085, s0 + .02, zf + .018), (-.115, s0 + .02, zf - .02)],
            [(.03, s0 - .16, zf - .05), (.025, s0 - .16, zf - .045), (.02, s0 - .16, zf - .038), (-.02, s0 - .16, zf - .038), (-.025, s0 - .16, zf - .045), (-.03, s0 - .16, zf - .05)]], SKIN, closed=False)
    for s, w in ((BOW, .070), (S0 - .075, .075)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.022)], canopy_ring(s, .011), canopy_ring(min(s + w, S0), .011), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.022)]], SKIN, closed=False)

    # ---- probe on the nose, small plates beside it ----
    b.spin((0, .10, -.020), (0, -.46, -.020), [(0, .040), (.18, .021), (.55, .015), (.58, .010), (1, .004)], STEEL, 7)
    for e in (1, -1): plate(b, [(e * .10, .45, .045), (e * .145, .85, .070), (e * .285, .85, .085), (e * .27, .75, .080)], (0, 0, .010), SKIN)
    # ---- probe for refuelling in the air: right of the middle, in front of the glass ----
    X = .150
    path = [(X, 3.06, .66, .050), (X, 2.90, .775, .048), (X, 2.62, .955, .044), (X, 2.36, 1.105, .042), (X, 2.24, 1.150, .042), (X, 2.10, 1.172, .040), (X, 1.86, 1.185, .036)]
    rr = []
    for i, (x, s, z, q) in enumerate(path):
        a, c_ = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; ds, dz = c_[1] - a[1], c_[2] - a[2]; l = math.hypot(ds, dz)
        rr.append([(x + q * cos(2 * pi * k / 14), s - dz / l * q * sin(2 * pi * k / 14), z + ds / l * q * sin(2 * pi * k / 14)) for k in range(14)])
    b.loft(rr, SKIN, True, True)
    b.spin((X, 1.87, 1.185), (X, 1.70, 1.190), [(0, .036), (.10, .047), (.45, .047), (.60, .030), (1, .014)], STEEL, 7)
    b.spin((X, 3.20, .60), (X, 2.72, .70), [(0, .02), (.3, .085), (.7, .070), (1, .01)], SKIN, 8)
    # ---- aerials, sensors, lamps ----
    blade = lambda x, s, z, h, L: plate(b, [(x - .009, s, z), (x - .009, s + L, z), (x - .009, s + L * 1.05, z + h), (x - .009, s + L * .6, z + h)], (.018, 0, 0), SKIN)
    top = lambda s: table(BACK, s)[2] - .02
    low = lambda s: half(s, False, 0) + .02
    for s, h in ((2.62, -.12), (3.30, -.15), (12.05, -.13)): blade(0, s, low(s), h, .16)
    blade(0, 7.55, top(7.55), .13, .20); blade(0, 9.15, top(9.15), .07, .12)
    for e in (1, -1):
        b.spin((e * (side_x(2.75, .30) - .01), 2.78, .30), (e * (side_x(2.75, .30) + .085), 2.66, .31), [(0, .018), (.6, .011), (1, .006)], STEEL, 6)
        b.spin((e * (side_x(3.0, .02) - .01), 3.02, .02), (e * (side_x(3.0, .02) + .07), 2.93, .02), [(0, .016), (.6, .010), (1, .006)], STEEL, 6)
    b.spin((0, 6.62, top(6.62) + .010), (0, 6.62, top(6.62) + .055), [(0, .055), (.6, .048), (1, .020)], LIGHT, 7)
    b.loft([[(-w, s, z0), (w, s, z0), (w, s, -.30), (-w, s, -.30)] for s, w, z0 in ((6.75, .012, -.52), (6.95, .055, -.585), (9.05, .055, -.585), (9.40, .012, -.55))], SKIN, True, True)      # pylon of the tank
    for e in (1, -1):      # small keels under the tail
        b.loft([[(e * .33 - w, s, .02), (e * .33 + w, s, .02), (e * .355 + w * .5, s, z), (e * .355 - w * .5, s, z)] for s, z, w in ((12.55, -.05, .006), (12.75, -.17, .014), (13.05, -.22, .014), (13.18, -.21, .006))], SKIN, True, True)
    P['Body'] = b
    P['FlaperonR'], P['FlaperonL'] = fl, fl.mirror('FlaperonL')
    P['AileronR'], P['AileronL'] = al, al.mirror('AileronL')

    # ---- one tank under the belly ----
    x, s, z = TANK_AT; tk = Part('Tank', (x, s + 2.4, z)); L, q = TANK_L, TANK_R / .228
    tk.spin((x, s, z), (x, s + L, z), [(t, w * q) for t, w in ((0, .008), (.012, .030), (.05, .090), (.11, .150), (.19, .200), (.28, .224), (.36, .228), (.62, .228), (.74, .205), (.86, .145), (.95, .070), (1, .012))], SKIN, 14)
    for w in (math.radians(15), math.radians(165)):
        plate(tk, [(x + rr_ * cos(w), s + d, z + rr_ * sin(w)) for rr_, d in ((.12, 4.42), (.05, 5.00), (.33, 5.05), (.33, 4.80))], (-.012 * sin(w), 0, .012 * cos(w)), SKIN)
    P['Tank'] = tk

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(-.075, 4.05, .885), (.075, 4.05, .885), (.065, 4.14, 1.045), (-.065, 4.14, 1.045)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    T = ((3.72, .25, .10, .66), (4.05, .31, .02, .69), (4.65, .345, .02, .72), (S0 - .02, .350, .05, .74))
    c.loft([tub(*q) for q in T], COCKPIT, closed=False)
    c.add(tub(*T[-1]), [(3, 2, 1, 0)], COCKPIT); c.add(tub(*T[0]), [(0, 1, 2, 3)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = []
        for s in (3.74, 3.90, 4.1, 4.42, 4.8, 5.15, S0 - .02):
            wc = table(CANOPY, s)[0]
            q.append([(e * min(wc - .02, line([(a[0], a[1]) for a in T], s)), s, line([(a[0], a[3]) for a in T], s)), (e * (wc - .010), s, half(s, True, wc) + .060)])
        c.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    c.loft([[(x, s, z) for x, z in ((-w, h - .10), (-w, h * .97), (-w * .55, h + .03), (w * .55, h + .03), (w, h * .97), (w, h - .10))] for s, w, h in ((3.58, .16, .815), (3.72, .25, .840), (3.95, .29, .845))], DARK, True, True)
    c.box(-.085, .085, 3.93, 4.17, .855, .912, DARK, .8, .05)
    for x in (-.078, .068): c.box(x, x + .010, 4.05, 4.15, .885, 1.05, DARK, 1, .06)
    g18.crew(c, DS, DZ)
    wall = [(x * .97, S0 - .03, z - .012) for x, _, z in canopy_ring(S0)]      # wall behind the seat
    c.add(wall, [tuple(range(len(wall)))], DARK); c.add(wall, [tuple(reversed(range(len(wall))))], DARK)
    c.box(-.22, .22, S0 - .12, S0 - .035, .62, 1.16, DARK, .7)
    for x, z in ((.190, 1.145), (-.190, 1.145)): c.box(x - .045, x + .045, 4.505, 4.52, z - .020, z + .020, METAL)      # mirrors
    P['Cockpit'] = c

    # ---- nozzle: a ring of long petals ----
    z = Part('Nozzle', (EX, ES, EZ))
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.05, 1, 0), (.065, 0, .2), (.50, -.05, .8), (.985, 0, .2)):
                a = 2 * pi * (i + t) / Q; w = q - gap * g_
                out.append((EX + w * cos(a), ES + s + saw * e, EZ + w * sin(a)))
        return out
    z.loft([noz(-.02, .520), noz(.05, .528), noz(.13, .532), noz(.15, .532, .012), noz(.32, .526, .014), noz(.50, .506, .014), noz(.655, .478, .012, .010), noz(.680, .470, .010, .014)], METAL)
    z.loft([noz(.680, .470, .010, .014), noz(.680, .456, .006, .014), noz(.50, .470, .006), noz(.28, .468, .004), noz(.04, .455), noz(-.30, .430)], HOT)
    z.loft([noz(-.30, .430), noz(-.36, .25), noz(-.50, .08)], HOT, False, True)
    at = lambda q, a, s: (EX + q * cos(a), ES + s, EZ + q * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.09, a, -.18), at(.415, a, -.14), .011, .011, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 32, s) for i in range(32)]
    for q in (.17, .27, .36): z.loft([circ(-.10, q), circ(-.125, q - .015), circ(-.125, q + .015), circ(-.10, q)], STEEL)
    P['Nozzle'] = z

    # ---- 6 rockets ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); missile(p, x * e, s, zz, L, q, kind); P[p.name] = p

    # ---- landing gear: two small wheels in front, one big wheel on each main leg ----
    NS, NP, w0 = 4.56, 4.74, G + .185
    ng = Part('GearNose', (0, NP, -.30))
    for e in (1, -1): wheel(ng, (e * .135, NS, w0), .185, .115)
    ng.tube((-.17, NS, w0), (.17, NS, w0), .030, .030, STEEL, 7)
    ng.tube((0, NP, -.26), (0, 4.62, -1.02), .060, .054, WHITE, 11); ng.tube((0, 4.625, -.99), (0, NS, w0), .038, .038, STEEL, 9)
    ng.box(-.050, .050, NS - .055, NS + .055, w0 - .045, w0 + .070, WHITE, .8)
    ng.tube((0, 5.38, -.32), (0, 4.68, -.72), .026, .024, WHITE, 7)
    for e in (1, -1): ng.tube((e * .13, 4.78, -.28), (e * .035, 4.66, -.80), .016, .016, WHITE, 6); ng.tube((e * .045, 4.72, -.34), (e * .050, 4.60, -1.15), .007, .007, DARK, 3)
    for x_, z_ in ((-.085, -.78), (.085, -.78)):
        ng.spin((x_, 4.555, z_), (x_, 4.63, z_), [(0, .058), (1, .040)], LIGHT, 10); ng.tube((x_, 4.62, z_), (0, 4.66, z_), .012, .012, STEEL, 4)
    for q in (.10, .55, .93): ng.spin((0, NP - .12 * q, -.26 - .76 * q), (0, NP - .12 * q - .006, -.26 - .76 * q - .038), [(0, .070), (1, .070)], STEEL, 10)
    for a, c_ in (((0, 4.68, -.98), (0, 4.80, -1.13)), ((0, 4.80, -1.13), (0, 4.61, w0 + .09))): ng.tube(a, c_, .018, .015, STEEL, 5)
    P['GearNose'] = ng
    MS, X, LX, w1 = 9.58, 1.70, 1.865, G + .355
    mg = Part('GearMainR', (LX, 9.50, WZ(LX))); u, v = (LX, 9.50, WZ(LX) + .01), (LX + .005, 9.55, -.86); hub = (LX, MS, w1)
    wheel(mg, (X, MS, w1), .355, .205)
    mg.tube(u, v, .074, .066, WHITE, 12); mg.tube((LX + .005, 9.548, -.82), hub, .046, .046, STEEL, 10)
    mg.tube((LX + .055, MS, w1), (X - .115, MS, w1), .042, .034, STEEL, 8)
    mg.tube((1.12, 9.52, -.12), (LX - .02, 9.53, -.66), .032, .028, WHITE, 8)      # side brace to the root of the wing
    mg.tube((LX - .02, 9.98, -.08), (LX, 9.57, -.62), .026, .022, WHITE, 7)
    for q in (.20, .60, .94): p0 = [i_ + (j - i_) * q for i_, j in zip(u, v)]; p1 = [i_ + (j - i_) * (q + .05) for i_, j in zip(u, v)]; mg.spin(p0, p1, [(0, .083), (1, .083)], STEEL, 10)
    for a, c_ in (((LX, 9.61, -.84), (LX, 9.80, -.99)), ((LX, 9.80, -.99), (LX, 9.63, w1 + .06))): mg.tube(a, c_, .022, .018, STEEL, 6)
    mg.spin((X + .070, MS, w1), (X + .118, MS, w1), [(0, .19), (.5, .19), (1, .15)], DARK, 12)      # brake
    for q in range(8):
        a = pi * q / 4; c_ = (MS + .120 * cos(a), w1 + .120 * sin(a)); mg.tube((X - .072, *c_), (X - .054, *c_), .012, .012, STEEL, 3)
    mg.tube((LX - .06, 9.44, -.08), (LX - .06, 9.47, -.86), .009, .009, DARK, 3); mg.tube((LX - .06, 9.47, -.86), (LX - .02, 9.53, w1 + .08), .009, .009, DARK, 3)
    f0 = [(9.22, -.075), (9.86, -.075), (9.93, -.60), (9.72, -1.16), (9.42, -1.16), (9.16, -.60)]      # cover on the leg, six corners
    mg.loft([[(LX + dx, s, z) for s, z in f0] for dx in (.092, .108)], SKIN, True, True)
    for q in (-.30, -.70): mg.tube((LX + .02, 9.52, q), (LX + .100, 9.52, q), .014, .014, STEEL, 4)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    zl = lambda s, x: half(s, False, x)
    dn = Part('DoorNoseR', (.19, 5.1, zl(5.1, .19)))
    plate(dn, [(.185, 4.62, zl(4.62, .185)), (.185, 5.60, zl(5.60, .185)), (.270, 5.50, -.70), (.270, 4.70, -.70)], (.014, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (.44, 9.55, zl(9.55, .44)))
    plate(dm, [(.430, 9.14, zl(9.14, .43)), (.430, 9.96, zl(9.96, .43)), (.500, 9.88, -.84), (.500, 9.22, -.84)], (.014, 0, 0), SKIN)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # ---- dark wells ----
    w = Part('GearWells')
    def well(x0, x1, s0, s1, f, e=1, m=6):
        q = [[(e * (x0 + (x1 - x0) * i / 6), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 6) - .006) for i in range(7)] for j in range(m + 1)]
        w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.170, .170, 4.62, 5.60, zl)
    def wing_low(s, x):
        ch = TE(x) - LE(x); return WZ(x) - g18.g16.shape((s - LE(x)) / ch) * WT * ch
    for e in (1, -1):
        well(.12, .42, 9.14, 9.96, zl, e)
        well(1.10, 1.96, 9.30, 9.74, wing_low, e, 4)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}
    print(len(P), t, sum(t.values()))
