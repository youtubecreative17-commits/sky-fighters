"""Shape of the MiG-21bis in metres, after the reference sheet of 25 Dec and, where the sheet is wrong, the real jet: x = right wing,
s = distance back from the tip of the cone (without the probe), z = up (0 = wing root). Places were measured on the drawing of
aerospaceweb.org (span 7.15 m, 14.6 m from the cone to the end of the fin). Tools come from the F-16, the pilot from the F/A-18."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, missile, pylon, wheel, plate = g18.Part, g18.table, g18.surface, g18.missile, g18.pylon, g18.wheel, g18.plate
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)
CONE = 19                             # the green cover of the radar
G = -1.72                             # the ground under the wheels
MID = 7.4                             # metres from the tip of the cone to the middle of the jet
LIFT = -.23                           # the middle is this much above the wing, so the wheels stand as deep as on the F-16
EX, EZ, ER, ES, Q = 0.0, -.09, .400, 12.95, 24      # nozzle: middle, radius, where it starts, petals
END = 13.13                           # end of the fuselage
sin, cos, pi = math.sin, math.cos, math.pi


def line(rows, s):
    for a, b in zip(rows, rows[1:]):
        if s <= b[0]: return a[1] + (b[1] - a[1]) * max(0, (s - a[0]) / (b[0] - a[0]))
    return rows[-1][1]


# ---- fuselage without the back: s, half width, top, middle, bottom ----
LIP = .985
BODY = [
    (LIP, .410, .418, .005, -.408), (1.20, .438, .452, .005, -.430), (1.60, .480, .505, .0, -.470), (2.10, .522, .555, .0, -.508), (2.60, .558, .590, .0, -.528), (3.16, .585, .612, .0, -.540),
    (4.00, .606, .605, -.010, -.560), (4.66, .610, .585, -.020, -.583), (5.50, .600, .550, -.035, -.615), (6.90, .575, .500, -.050, -.655), (7.80, .560, .470, -.060, -.680),
    (9.00, .547, .445, -.070, -.700), (10.4, .537, .435, -.090, -.700), (11.5, .520, .425, -.095, -.670), (12.4, .488, .395, -.092, -.595), (END, .432, .342, EZ, -.522)]
ANG = [math.radians(a) for a in range(0, 82, 9)]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s)
    h = (zt - ze) if up else (ze - zb)
    n = table([(0, 2.0), (2.2, 2.0), (3.3, 2.35), (4.8, 2.35), (7, 2.1), (12, 2.0)], s)[0] if up else table([(0, 2.0), (2.2, 2.05), (4, 2.25), (9, 2.25), (12, 2.0)], s)[0]
    a = h * max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + a if up else ze - a


def ring(s, at=None, inset=0.0):
    b, zt, ze, zb = table(BODY, s); k = 1 - inset / b; at = s if at is None else at
    xx = [b * sin(a) for a in ANG] + [b * sin(math.radians(86))]
    r = [(x, half(s, True, x)) for x in xx] + [(b, ze)] + [(x, half(s, False, x)) for x in reversed(xx)]
    r = [(x * k, at, ze + (z - ze) * k) for x, z in r]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


# ---- back: the thick hump from the canopy to the fin.  s, half width, foot, top ----
S0 = 4.66
BACK = [(S0, .405, .520, 1.092), (5.20, .424, .440, 1.102), (6.00, .430, .400, 1.102), (7.00, .424, .360, 1.085), (8.00, .400, .340, 1.050), (9.00, .350, .325, .990), (9.80, .294, .320, .925),
        (10.6, .225, .315, .840), (11.5, .160, .305, .735), (12.4, .125, .290, .665), (13.0, .105, .270, .630), (13.10, .060, .290, .600)]


def back_ring(s, n=24):
    w, zb, zt = table(BACK, s)
    f = max(0, 1 - (s - S0) / 1.2)
    zb = zb + (CAN0 - zb) * f**2          # starts exactly where the glass ends
    e = .9 - .10 * (1 - f)
    return [(w * cos(a) * (1 + .13 * f * sin(a)**3), s, zb + (zt - zb) * sin(a)**e) for a in (pi * k / n for k in range(n + 1))]


# ---- wing: a triangle, straight at the back ----
XR = .55
LE = lambda x: 5.30 + 1.530 * (x - .56)
TE = lambda x: 10.39
F0, F1, F2, F3 = .600, 1.785, 1.830, 3.180      # flap, aileron
HINGE = lambda x: 9.64 if x < 1.808 else 9.77 + .168 * (x - F2)
WZ = lambda x: -.035 * (x - XR)
SPAN = 3.577
WT = .025


def wing(part, flap, ail):
    put = lambda x, s, h: (x, s, WZ(x) + h)
    full = lambda x: (x, LE(x), TE(x))
    cut = lambda q: (HINGE(q[0]) - q[1]) / (TE(q[0]) - q[1])
    surface(part, [full(.40), full(F0 - .008)], [0] * 2, [1] * 2, put, WT)
    for x0, x1, mid in ((F0 - .008, F1 + .010, (1.0, 1.4)), (F2 - .010, F3 + .010, (2.3, 2.75))):
        a = [full(x) for x in (x0, *mid, x1)]
        surface(part, a, [0] * 4, [cut(q) for q in a], put, WT)
    surface(part, [full(F1 + .010), full(F2 - .010)], [0] * 2, [1] * 2, put, WT)
    a = [full(F3 + .010), full(3.38), full(SPAN - .02), (SPAN, LE(SPAN) + .03, TE(0) - .02)]
    surface(part, a, [0] * 4, [1] * 4, put, WT)
    for p, xs in ((flap, (F0, 1.0, 1.4, F1)), (ail, (F2, 2.3, 2.75, F3))):
        a = [full(x) for x in xs]
        surface(p, a, [cut(q) + .006 for q in a], [1] * 4, put, WT)


# ---- fin: one, upright; h = z ----
FH = 2.36
up_fin = lambda h, s, t: (t, s, h)
FLE = lambda h: 10.02 + 2.09 * (h - .94)
FTE = lambda h: 13.34 + .755 * (h - .67)
RH = lambda h: 12.72 + .780 * (h - .70)          # hinge of the rudder, slanted
RUD0, RUD1 = .715, 2.040
FT = .0165

# ---- tail plane, turns as a whole ----
SX, SS, SZ = .515, 12.95, -.050
SL = lambda x: 11.68 + 1.500 * (x - .55)
ST = lambda x: 13.50 + .680 * (x - .46)
STIP = 1.840
stab_at = lambda x, s, h: (x, s, SZ + h)

CANOPY = [(2.93, .05, .612), (3.02, .150, .668), (3.15, .238, .745), (3.35, .322, .855), (3.55, .368, .955), (3.74, .391, 1.030), (4.00, .402, 1.080), (4.30, .405, 1.095), (S0, .405, 1.092)]
CS = [2.93, 2.96, 3.02, 3.09] + [3.17 + .095 * i for i in range(16)] + [S0]
CAN0 = half(S0, True, .405) - .012
BOW = 3.74
DS, DZ = -.35, -.125          # the pilot of the F-16 moved to here


def canopy_ring(s, grow=0.0, n=24):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .13 * sin(a)**3), s, zb + (top - zb) * sin(a)**.9))(pi * k / n)) for k in range(n + 1)]


def on_glass(s, a, grow=0.0):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow; zb = half(s, True, w) - .012
    return (w * cos(a) * (1 + .13 * sin(a)**3), s, zb + (top - zb) * max(0, sin(a))**.9)


IX, OX = 1.96, 2.61        # pylons under the wing
#        x, nose, z, length, radius, kind; fired in this order from both sides
ROCKETS = [(OX, 7.92, WZ(OX) - .385, 2.10, .062, 'heat'), (IX, 6.62, WZ(IX) - .425, 2.83, .0650, 'heat')]
TANK_AT = (0, 5.30, -1.035)


def build():
    P = {}
    b = Part('Body')
    ss = [1.03, 1.12, 1.25, 1.45, 1.7, 2.0, 2.3, 2.6, 2.9, 3.16, 3.4, 3.74, 4.1, S0, 5.1, 5.6, 6.2, 6.9, 7.6, 8.4, 9.2, 10.0, 10.8, 11.5, 12.1, 12.6, 12.9, END]
    rings = [ring(LIP, LIP + .030, .036), ring(LIP, LIP + .008, .026), ring(LIP, LIP - .004, .014), ring(LIP, LIP + .004, .003)] + [ring(s) for s in ss]
    n = len(rings[0]); at_ = [0] * 4 + ss
    b.loft(rings, SKIN, skip=lambda i, k: 3.16 <= at_[i] < S0 and (k < 5 or k >= n - 5))
    # the duct starts 3 mm off the lip: with shared points both would get the same place in the picture
    b.loft([ring(LIP, LIP + .034, .040), ring(1.2, 1.2, .062), ring(1.5, 1.5, .095), ring(1.9, 1.9, .14), ring(2.4, 2.4, .20), ring(2.7, 2.7, .34)][::-1], INTAKE, True)
    b.loft([ring(END), ring(END, END + .010, .010), ring(END, END + .004, .022)], SKIN)
    b.loft([ring(END, END + .001, .0225), ring(12.8, 12.8, .040), ring(12.7, 12.7, .20)], DARK)
    # cone of the radar, stands in the intake
    b.spin((0, 0, .005), (0, 1.90, .005), [(0, .006), (.012, .016), (.10, .064), (.30, .162), (.50, .258), (.60, .296), (.68, .308), (.78, .300), (1, .20)], CONE, 16)
    # ---- back ----
    bs = [S0, 4.8, 4.95, 5.1, 5.35, 5.7, 6.2, 6.8, 7.4, 8.0, 8.6, 9.2, 9.8, 10.4, 11.0, 11.6, 12.2, 12.7, 13.0, 13.10]
    b.loft([back_ring(s)[::-1] for s in bs], SKIN, False, True)
    b.spin((0, 12.05, .555), (0, 13.88, .515), [(0, .04), (.12, .100), (.30, .122), (.62, .124), (.80, .100), (.92, .055), (1, .012)], SKIN, 9)      # housing of the brake parachute

    r = Part('r')
    # ---- wing ----
    fl, al = Part('FlaperonR', (F0, HINGE(F0), WZ(F0))), Part('AileronR', (F2, HINGE(F2), WZ(F2)))
    wing(r, fl, al)
    r.loft([[(x0, s, z0), (x1, s, z0), (x1, s, z1), (x0, s, z1)] for s, x0, x1, z0, z1 in ((4.30, .56, .610, -.010, .010), (4.55, .54, .632, -.034, .034), (4.95, .52, .652, -.050, .052), (5.35, .50, .668, -.052, .054), (5.75, .50, .662, -.046, .046), (6.30, .48, .58, -.02, .02))], SKIN, True, True)   # front of the root
    # low fence on the outer wing, rods with the hinges of the flap, wire brushes
    x = 2.985; fz = lambda s: WZ(x) + .010
    r.loft([[(x - .006, s, fz(s)), (x + .006, s, fz(s)), (x + .006, s, fz(s) + h), (x - .006, s, fz(s) + h)] for s, h in ((9.02, .010), (9.14, .100), (9.30, .125), (9.80, .125), (9.93, .10))], SKIN, True, True)
    r.spin((1.808, 9.25, WZ(1.808) - .050), (1.808, 10.62, WZ(1.808) - .035), [(0, .006), (.14, .036), (.40, .046), (.72, .036), (1, .006)], SKIN, 6)      # drive of the flap
    for xh in (2.35, 2.95): r.spin((xh, HINGE(xh) - .16, WZ(xh) - .026), (xh, HINGE(xh) + .22, WZ(xh) - .028), [(0, .006), (.3, .022), (.75, .020), (1, .006)], SKIN, 5)
    for xh in (3.30, 3.45): r.tube((xh, 10.37, WZ(xh)), (xh, 10.50, WZ(xh) - .01), .005, .003, DARK, 3)
    r.spin((3.572, 9.98, WZ(SPAN)), (3.572, 10.20, WZ(SPAN)), [(0, .006), (.35, .020), (.75, .020), (1, .006)], SKIN, 5)      # lamp on the tip
    # pylons with rails
    for (px, s0, L, z0), (p0, p1) in (((IX, 7.05, 2.10, WZ(IX) - .425 + .065), (7.72, 9.20)), ((OX, 8.22, 1.62, WZ(OX) - .385 + .062), (8.74, 9.86))):
        pylon(r, px, p0, p1, z0 + .055, WZ(px) - .025, .046)
        r.loft([[(px - w, s0 + L * t, z0 + .001 + d), (px + w, s0 + L * t, z0 + .001 + d), (px + w, s0 + L * t, z0 + .001 + h), (px - w, s0 + L * t, z0 + .001 + h)] for t, w, d, h in ((0, .010, .02, .035), (.10, .032, 0, .068), (.90, .032, 0, .068), (1, .014, .012, .04))], SKIN, True, True)
    # ---- bulge over the wheel, slots and scoops at the tail ----
    r.spin((.520, 6.62, .175), (.505, 8.15, .150), [(0, .010), (.12, .058), (.30, .088), (.60, .090), (.85, .055), (1, .010)], SKIN, 8)
    r.spin((.500, 10.15, .110), (.490, 10.75, .100), [(0, .010), (.3, .045), (.65, .045), (1, .010)], SKIN, 7)
    r.loft([[(x0, s, z - h), (x0 + w, s, z - h * .8), (x0 + w, s, z + h * .8), (x0, s, z + h)] for s, x0, w, z, h in ((11.90, .455, .092, .060, .040), (12.02, .450, .096, .058, .042), (12.35, .430, .070, .052, .040), (12.62, .420, .035, .045, .02))], SKIN, False, True)   # scoop
    r.loft([[(x0, s, z - h), (x0 + w, s, z - h * .8), (x0 + w, s, z + h * .8), (x0, s, z + h)] for s, x0, w, z, h in ((11.905, .458, .080, .060, .032), (12.2, .45, .070, .055, .030))][::-1], DARK, True)
    r.loft([[(x_ - w, s, zz - h), (x_ + w, s, zz - h), (x_ + w, s, zz + h), (x_ - w, s, zz + h)] for s, x_, w, zz, h in ((12.45, .490, .02, -.05, .03), (12.70, .470, .050, -.05, .070), (13.05, .445, .050, -.05, .070), (13.22, .43, .02, -.05, .03))], SKIN, True, True)      # root of the tail plane
    b.join(r); b.join(r.mirror('l'))

    # ---- fin ----
    full = lambda h: (h, FLE(h), FTE(h)); cut = lambda h: (RH(h) - FLE(h)) / (FTE(h) - FLE(h))
    hs = (RUD0 - .010, 1.10, 1.55, RUD1 + .010)
    surface(b, [full(.56), full(RUD0 - .010)], [0] * 2, [1] * 2, up_fin, FT)
    surface(b, [full(h) for h in hs], [0] * 4, [cut(h) for h in hs], up_fin, FT)
    surface(b, [full(RUD1 + .010), full(2.20), (2.31, FLE(2.31) + .03, FTE(2.31)), (FH, FLE(FH) + .16, FTE(FH) - .05)], [0] * 4, [1] * 4, up_fin, FT)
    rud = Part('Rudder', (0, RH(RUD0), RUD0)); hs = (RUD0, 1.10, 1.55, RUD1)
    surface(rud, [full(h) for h in hs], [cut(h) + .003 for h in hs], [1] * 4, up_fin, FT)
    P['Rudder'] = rud
    b.spin((0, 13.95, 2.165), (0, 14.74, 2.165), [(0, .008), (.18, .036), (.72, .036), (.88, .024), (1, .005)], SKIN, 7)      # pod on the end of the fin
    b.spin((0, 14.30, 2.355), (0, 14.44, 2.375), [(0, .014), (.6, .020), (1, .008)], LIGHT, 5)
    for e in (1, -1): b.spin((e * .030, 12.45, 1.88), (e * .034, 12.72, 1.88), [(0, .004), (.4, .022), (1, .004)], SKIN, 5)
    # ---- big keel below the tail ----
    keel = []
    for s, z0, z1, w in ((9.86, -.62, -.72, .010), (9.98, -.62, -.90, .020), (10.15, -.62, -1.05, .026), (10.40, -.62, -1.125, .030), (10.75, -.62, -1.130, .032), (11.4, -.60, -1.045, .032), (12.1, -.55, -.935, .028), (12.62, -.48, -.850, .022), (12.80, -.45, -.68, .010)):
        keel.append([(-w, s, z0), (-w, s, z1 + .06), (-w * .5, s, z1), (w * .5, s, z1), (w, s, z1 + .06), (w, s, z0)])
    b.loft(keel, SKIN, True, True)

    # ---- frame of the canopy: rail, bow, flat front pane between two slanted bars ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, _ = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, min(w + .050, table(BODY, s)[0] * .985))
            h = min(.075, .02 + .30 * max(0, s - 2.95))
            xo = max(w + .055, .447 * min(1, max(0, (s - 3.00) / .12)))      # the opening in the body is wider than the front of the glass
            q = [(e * xo, s, half(s, True, xo) - .006 if xo > w + .056 else z2 - .030), (e * (w + .030), s, z + .015), (e * (w + .012), s, z + h), (e * (w - .026), s, z + h)]
            rows.append(q if e < 0 else q[::-1])
        b.loft([q[::-1] for q in rows], SKIN, closed=False)
        bar = []
        for i in range(9):
            s = 3.02 + (BOW + .02 - 3.02) * i / 8; a = math.radians(40 + 24 * (i / 8)**.8); d = math.radians(4.5 if i else 6)
            q = [on_glass(s, a - d, -.015), on_glass(s, a - d, .010), on_glass(s, a + d, .010), on_glass(s, a + d, -.015)]
            q = [(e * x_, s_, z_) for x_, s_, z_ in q]; bar.append(q if e > 0 else q[::-1])
        b.loft(bar, SKIN, True, True)
    s0 = CANOPY[0][0]; zf = half(s0, True, .03)
    b.loft([[(.115, s0 + .02, zf - .02), (.085, s0 + .02, zf + .018), (.060, s0 + .02, zf + .045), (-.060, s0 + .02, zf + .045), (-.085, s0 + .02, zf + .018), (-.115, s0 + .02, zf - .02)],
            [(.03, s0 - .16, zf - .05), (.025, s0 - .16, zf - .045), (.02, s0 - .16, zf - .038), (-.02, s0 - .16, zf - .038), (-.025, s0 - .16, zf - .045), (-.03, s0 - .16, zf - .05)]], SKIN, closed=False)
    for s, w in ((BOW, .070), (S0 - .075, .075)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.022)], canopy_ring(s, .011), canopy_ring(min(s + w, S0), .011), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.022)]], SKIN, closed=False)

    # ---- probe with small vanes, right of the middle ----
    px = .215; pz = .560
    b.spin((px, 2.35, .500), (px, -.62, pz), [(0, .012), (.10, .040), (.30, .040), (.36, .028), (.80, .022), (.82, .013), (1, .005)], SKIN, 8)
    b.loft([[(px - w, s, z0), (px + w, s, z0), (px + w * .7, s, .545), (px - w * .7, s, .545)] for s, w, z0 in ((1.42, .008, .40), (1.55, .026, .40), (2.10, .026, .44), (2.30, .008, .46))], SKIN, True, True)
    for a in (pi / 2, pi): plate(b, [(px + .016 * cos(a), -.18, pz + .016 * sin(a)), (px + .016 * cos(a), -.05, pz + .016 * sin(a)), (px + .085 * cos(a), -.04, pz + .085 * sin(a)), (px + .085 * cos(a), -.09, pz + .085 * sin(a))], (.004 * sin(a), 0, .004 * cos(a)), STEEL)
    b.spin((-.40, 2.25, .345), (-.52, 2.16, .42), [(0, .018), (.6, .011), (1, .005)], STEEL, 6)
    # ---- aerials, periscope on the canopy, lamps ----
    blade = lambda x, s, z, h, L: plate(b, [(x - .009, s, z), (x - .009, s + L, z), (x - .009, s + L * 1.05, z + h), (x - .009, s + L * .6, z + h)], (.018, 0, 0), SKIN)
    top = lambda s: table(BACK, s)[2] - .02
    low = lambda s: half(s, False, 0) + .02
    for dx in (-.045, 0, .045): b.tube((dx, 1.52, low(1.52)), (dx, 1.60, low(1.52) - .15), .007, .005, STEEL, 4)      # three short rods under the nose
    blade(0, 2.30, low(2.30), -.10, .13); blade(0, 9.30, low(9.3), -.14, .16)
    b.loft([[(-w, s, 1.07), (w, s, 1.07), (w * .7, s, 1.07 + h), (-w * .7, s, 1.07 + h)] for s, w, h in ((4.02, .022, .03), (4.05, .036, .085), (4.17, .036, .085), (4.26, .015, .03))], SKIN, True, True)
    b.spin((0, 7.05, top(7.05) + .010), (0, 7.05, top(7.05) + .060), [(0, .060), (.6, .052), (1, .022)], SKIN, 8)
    blade(0, 5.55, top(5.55), .09, .12)
    # ---- gun with two barrels under the belly ----
    gun = []
    for s, w, z1 in ((5.28, .090, -.655), (5.40, .150, -.715), (5.70, .175, -.745), (6.35, .175, -.755), (6.80, .120, -.735), (7.05, .05, -.68)):
        gun.append([(-w, s, -.50), (-w, s, z1 + .05), (-w * .62, s, z1), (w * .62, s, z1), (w, s, z1 + .05), (w, s, -.50)])
    b.loft(gun, SKIN, True, True)
    for e in (1, -1):
        b.tube((e * .038, 5.45, -.672), (e * .038, 4.72, -.668), .024, .022, STEEL, 7); b.tube((e * .038, 4.73, -.668), (e * .038, 4.716, -.668), .014, .014, DARK, 6)
    b.box(-.075, .075, 5.02, 5.08, -.70, -.60, STEEL, .8)
    b.loft([[(-w, s, z0), (w, s, z0), (w, s, -.62), (-w, s, -.62)] for s, w, z0 in ((6.55, .012, -.80), (6.75, .050, -.83), (8.05, .050, -.83), (8.35, .012, -.80))], SKIN, True, True)      # pylon of the tank
    P['Body'] = b
    P['FlaperonR'], P['FlaperonL'] = fl, fl.mirror('FlaperonL')
    P['AileronR'], P['AileronL'] = al, al.mirror('AileronL')

    # ---- tail planes with the weights on the tips ----
    sr = Part('StabR', stab_at(SX, SS, 0))
    surface(sr, [(x, SL(x), ST(x)) for x in (.560, .95, 1.40, 1.78)] + [(STIP, SL(STIP) + .02, ST(STIP) - .01)], [0] * 5, [1] * 5, stab_at, .021)
    sr.tube(stab_at(.38, SS, 0), stab_at(.62, SS, 0), .045, .045, STEEL, 7)
    sr.spin((STIP + .006, 13.13, SZ), (STIP + .006, 14.47, SZ), [(0, .008), (.10, .026), (.80, .026), (1, .010)], SKIN, 6)
    P['StabR'], P['StabL'] = sr, sr.mirror('StabL')

    # ---- one tank under the belly ----
    x, s, z = TANK_AT; tk = Part('Tank', (x, s + 2.0, z)); L = 4.05
    tk.spin((x, s, z), (x, s + L, z), [(0, .010), (.012, .035), (.05, .095), (.11, .153), (.19, .200), (.28, .222), (.38, .228), (.60, .228), (.72, .206), (.84, .150), (.94, .075), (1, .012)], SKIN, 14)
    for w in (math.radians(20), math.radians(160), math.radians(-90)):
        plate(tk, [(x + rr * cos(w), s + d, z + rr * sin(w)) for rr, d in ((.08, 3.42), (.04, 3.92), (.25, 4.00), (.25, 3.78))], (-.010 * sin(w), 0, .010 * cos(w)), SKIN)
    P['Tank'] = tk

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s) for s in CS][::-1], 0, closed=False)
    hud = [(-.070, 3.24, .62), (.070, 3.24, .62), (.060, 3.32, .755), (-.060, 3.32, .755)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    T = ((3.00, .24, -.10, .44), (3.30, .30, -.18, .46), (3.90, .33, -.18, .47), (S0 - .02, .34, -.15, .48))
    c.loft([tub(*q) for q in T], COCKPIT, closed=False)
    c.add(tub(*T[-1]), [(3, 2, 1, 0)], COCKPIT); c.add(tub(*T[0]), [(0, 1, 2, 3)], COCKPIT)
    for e in (1, -1):      # ledges between the tub and the frame
        q = []
        for s in (3.10, 3.25, 3.45, 3.74, 4.1, 4.4, S0 - .02):
            wc = table(CANOPY, s)[0]
            q.append([(e * min(wc - .02, line([(a[0], a[1]) for a in T], s)), s, line([(a[0], a[3]) for a in T], s)), (e * (wc - .010), s, half(s, True, wc) + .060)])
        c.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    c.loft([[(x, s, z) for x, z in ((-w, h - .10), (-w, h * .97), (-w * .55, h + .03), (w * .55, h + .03), (w, h * .97), (w, h - .10))] for s, w, h in ((2.95, .13, .53), (3.08, .21, .57), (3.23, .26, .575))], DARK, True, True)
    c.box(-.080, .080, 3.14, 3.37, .59, .645, DARK, .8, .05)
    for x in (-.078, .068): c.box(x, x + .010, 3.24, 3.33, .62, .76, DARK, 1, .06)
    g18.crew(c, DS, DZ)
    wall = [(x * .97, S0 - .03, z - .012) for x, _, z in canopy_ring(S0)]      # wall behind the seat
    c.add(wall, [tuple(range(len(wall)))], DARK); c.add(wall, [tuple(reversed(range(len(wall))))], DARK)
    c.box(-.22, .22, S0 - .12, S0 - .035, .45, .90, DARK, .7)
    for x, z in ((.185, .875), (-.185, .875)): c.box(x - .045, x + .045, 3.815, 3.83, z - .020, z + .020, METAL)      # mirrors
    P['Cockpit'] = c

    # ---- nozzle: a ring of narrow petals ----
    z = Part('Nozzle', (EX, ES, EZ))
    def noz(s, q, gap=0.0, saw=0.0):
        out = []
        for i in range(Q):
            for t, g_, e in ((.0, 1, 0), (.07, 1, 0), (.085, 0, .2), (.50, -.05, .8), (.985, 0, .2)):
                a = 2 * pi * (i + t) / Q; w = q - gap * g_
                out.append((EX + w * cos(a), ES + s + saw * e, EZ + w * sin(a)))
        return out
    z.loft([noz(-.02, .392), noz(.10, .396), noz(.19, .397, .004), noz(.215, .397, .010), noz(.30, .391, .012), noz(.38, .380, .012), noz(.445, .366, .010, .008), noz(.460, .360, .008, .012)], METAL)
    z.loft([noz(.460, .360, .008, .012), noz(.460, .350, .005, .012), noz(.34, .358, .005), noz(.20, .352, .004), noz(.02, .345), noz(-.25, .325)], HOT)
    z.loft([noz(-.25, .325), noz(-.30, .19), noz(-.40, .06)], HOT, False, True)
    at = lambda q, a, s: (EX + q * cos(a), ES + s, EZ + q * sin(a))
    for i in range(12):
        a = 2 * pi * i / 12; z.tube(at(.07, a, -.15), at(.315, a, -.12), .009, .009, STEEL, 3, False)
    circ = lambda s, q: [at(q, 2 * pi * i / 32, s) for i in range(32)]
    for q in (.13, .20, .27): z.loft([circ(-.09, q), circ(-.11, q - .013), circ(-.11, q + .013), circ(-.09, q)], STEEL)
    P['Nozzle'] = z

    # ---- 4 rockets ----
    i = 0
    for x, s, zz, L, q, kind in ROCKETS:
        for e in (1, -1):
            i += 1; p = Part(f'Rocket{i}', (x * e, s + L / 2, zz)); missile(p, x * e, s, zz, L, q, kind); P[p.name] = p

    # ---- landing gear: one wheel on every leg; the big wheels stand inside of the legs ----
    NS, NP, w0 = 3.27, 3.62, G + .26
    ng = Part('GearNose', (0, NP, -.50))
    wheel(ng, (0, NS, w0), .26, .165)
    ng.tube((0, NP, -.46), (0, 3.46, -.90), .052, .047, WHITE, 11); ng.tube((0, 3.47, -.87), (0, 3.385, w0 + .325), .034, .034, STEEL, 9)
    ng.box(-.122, .122, 3.33, 3.42, w0 + .29, w0 + .350, WHITE)
    for e in (1, -1):
        ng.loft([[(e * .109 - .013, a - w, z_), (e * .109 + .013, a - w, z_), (e * .109 + .013, a + w, z_), (e * .109 - .013, a + w, z_)] for z_, a, w in ((w0 - .038, NS, .026), (w0 + .09, NS + .012, .032), (w0 + .33, NS + .090, .038))], WHITE, True, True)      # fork
        ng.tube((e * .085, NS, w0), (e * .136, NS, w0), .027, .023, STEEL, 6)
        ng.tube((e * .105, 3.98, -.53), (e * .035, 3.505, -.78), .017, .017, WHITE, 6)
        ng.tube((e * .032, 3.64, -.50), (e * .044, 3.42, -1.06), .007, .007, DARK, 3)
        for q in range(6):
            a = pi * q / 3; ng.tube((e * .055, NS + .08 * cos(a), w0 + .08 * sin(a)), (e * .070, NS + .08 * cos(a), w0 + .08 * sin(a)), .009, .009, STEEL, 3)
    ng.spin((-.10, 3.40, -.72), (-.10, 3.47, -.72), [(0, .060), (1, .040)], LIGHT, 10)
    ng.tube((-.10, 3.47, -.72), (-.02, 3.53, -.72), .012, .012, STEEL, 4)
    for q in (.10, .55, .93): ng.spin((0, NP - .16 * q, -.46 - .44 * q), (0, NP - .16 * q - .012, -.46 - .44 * q - .035), [(0, .062), (1, .062)], STEEL, 10)
    for a, c_ in (((0, 3.52, -.86), (0, 3.62, -.94)), ((0, 3.62, -.94), (0, 3.42, w0 + .34))): ng.tube(a, c_, .017, .014, STEEL, 5)
    P['GearNose'] = ng
    MS, X, LX, w1 = 8.17, 1.335, 1.500, G + .395
    mg = Part('GearMainR', (LX, 8.10, WZ(LX))); u, v = (LX, 8.10, WZ(LX) + .01), (LX + .010, 8.14, -.80); hub = (LX + .005, MS, w1)
    wheel(mg, (X, MS, w1), .395, .20)
    mg.tube(u, v, .070, .062, WHITE, 12); mg.tube((LX + .010, 8.138, -.76), hub, .044, .044, STEEL, 10)
    mg.tube((LX + .055, MS, w1), (X - .115, MS, w1), .042, .034, STEEL, 8)
    mg.tube((.62, 8.12, -.10), (LX - .02, 8.125, -.62), .030, .027, WHITE, 8)      # side brace to the root of the wing
    mg.tube((LX - .02, 8.55, -.06), (LX, 8.17, -.60), .026, .022, WHITE, 7)
    for q in (.20, .60, .94): p0 = [i_ + (j - i_) * q for i_, j in zip(u, v)]; p1 = [i_ + (j - i_) * (q + .05) for i_, j in zip(u, v)]; mg.spin(p0, p1, [(0, .079), (1, .079)], STEEL, 10)
    for a, c_ in (((LX, 8.20, -.78), (LX, 8.40, -.92)), ((LX, 8.40, -.92), (LX, 8.22, w1 + .06))): mg.tube(a, c_, .022, .018, STEEL, 6)
    mg.spin((X + .070, MS, w1), (X + .125, MS, w1), [(0, .20), (.5, .20), (1, .16)], DARK, 12)      # brake
    for q in range(8):
        a = pi * q / 4; c_ = (MS + .135 * cos(a), w1 + .135 * sin(a)); mg.tube((X - .070, *c_), (X - .052, *c_), .013, .013, STEEL, 3)
    mg.tube((LX - .06, 8.04, -.08), (LX - .06, 8.06, -.80), .009, .009, DARK, 3); mg.tube((LX - .06, 8.06, -.80), (LX - .02, 8.12, w1 + .08), .009, .009, DARK, 3)
    plate(mg, [(LX + .085, 7.86, -.075), (LX + .085, 8.40, -.075), (LX + .100, 8.36, -.98), (LX + .100, 7.98, -.98)], (.014, 0, 0), WHITE)      # cover on the leg
    for q in (-.30, -.65): mg.tube((LX + .02, 8.12, q), (LX + .092, 8.12, q), .014, .014, STEEL, 4)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    zl = lambda s, x: half(s, False, x)
    dn = Part('DoorNoseR', (.17, 3.4, zl(3.4, .17)))
    plate(dn, [(.165, 2.85, zl(2.85, .165)), (.165, 3.92, zl(3.92, .165)), (.235, 3.88, -.80), (.235, 2.90, -.78)], (.014, 0, 0), SKIN)
    P['DoorNoseR'], P['DoorNoseL'] = dn, dn.mirror('DoorNoseL')
    dm = Part('DoorMainR', (.23, 8.1, zl(8.1, .23)))
    plate(dm, [(.225, 7.66, zl(7.66, .225)), (.225, 8.62, zl(8.62, .225)), (.290, 8.50, -1.16), (.290, 7.80, -1.16)], (.014, 0, 0), SKIN)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # ---- dark wells ----
    w = Part('GearWells')
    def well(x0, x1, s0, s1, f, e=1, m=6):
        q = [[(e * (x0 + (x1 - x0) * i / 6), s0 + (s1 - s0) * j / m, f(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 6) - .006) for i in range(7)] for j in range(m + 1)]
        w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(-.155, .155, 2.87, 3.92, zl)
    def wing_low(s, x):
        ch = TE(x) - LE(x); return WZ(x) - g18.g16.shape((s - LE(x)) / ch) * WT * ch
    for e in (1, -1):
        well(.235, .50, 7.66, 8.62, zl, e)
        well(.62, 1.58, 7.90, 8.32, wing_low, e, 4)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); t = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}
    print(len(P), t, sum(t.values()))
