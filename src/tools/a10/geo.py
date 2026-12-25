"""Shape of the A-10 Thunderbolt II in metres, after the reference sheet of 25 Dec and the real jet (16.26 long, 17.53 span):
x = right wing, s = distance back from the muzzle of the gun, z = up (0 = middle of the fuselage; the ground is G).
Tools come from the F-16 and the F/A-18; build.py turns the pieces into meshes."""
import math, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fa18', 'geo.py')
_s = importlib.util.spec_from_file_location('geo18', _p); g18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(g18)
Part, table, surface, missile, pylon, wheel, plate, bomb, crew, shape = g18.Part, g18.table, g18.surface, g18.missile, g18.pylon, g18.wheel, g18.plate, g18.bomb, g18.crew, g18.g16.shape
SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP, BOMB, BAND = range(19)
G = -1.95
sin, cos, pi = math.sin, math.cos, math.pi

# s, half width, top, widest, bottom
BODY = [
    (.26, .02, .03, .0, -.03), (.29, .10, .10, .0, -.10), (.36, .19, .17, -.01, -.19), (.50, .28, .25, -.02, -.29), (.75, .375, .345, -.03, -.40),
    (1.1, .455, .44, -.03, -.485), (1.6, .53, .555, -.02, -.555), (2.15, .585, .68, .0, -.595), (2.8, .62, .80, .04, -.61), (3.6, .635, .90, .08, -.615),
    (4.4, .64, 1.0, .10, -.615), (5.2, .64, 1.09, .12, -.61), (6.2, .64, 1.10, .12, -.61), (7.6, .635, 1.06, .12, -.61), (9.0, .62, 1.0, .14, -.585),
    (10.2, .59, .94, .17, -.50), (11.4, .54, .88, .20, -.36), (12.6, .465, .80, .23, -.19), (13.6, .385, .71, .26, -.04), (14.6, .29, .60, .29, .07),
    (15.2, .22, .52, .31, .15), (15.55, .15, .45, .32, .20), (15.72, .06, .38, .32, .27)]
NR = 52


def expo(s, up):
    return table([(0, 2.0), (1.2, 2.1), (3, 2.3), (9, 2.35), (13, 2.1), (16, 2)], s)[0] if up else table([(0, 2.0), (1.2, 2.5), (3, 3.0), (9, 3.0), (12, 2.4), (16, 2)], s)[0]


def half(s, up, x):
    b, zt, ze, zb = table(BODY, s)
    n = expo(s, up); q = max(0, 1 - min(1, abs(x) / b)**n)**(1 / n)
    return ze + (zt - ze) * q if up else ze - (ze - zb) * q


def body_ring(s):
    b, zt, ze, zb = table(BODY, s); out = []
    for i in range(NR):
        a = pi / 2 - 2 * pi * i / NR; up = sin(a) >= 0; n = expo(s, up)
        c, d = abs(cos(a))**(2 / n), abs(sin(a))**(2 / n)
        out.append((math.copysign(b * c, cos(a)), s, ze + (zt - ze) * d if up else ze - (ze - zb) * d))
    return out


# ---- wing: straight middle part, outer panels rise by 7 degrees, tips bent down ----
X1, TIP = 2.98, 8.765
LE = lambda x: 6.30 + max(0, x - X1) * .062
TE = lambda x: 9.34 - max(0, x - X1) * .119
HINGE = lambda x: LE(x) + (TE(x) - LE(x)) * .755
WZ = lambda x: -.20 + .1228 * max(0, x - X1)
CAMB = lambda c: (.052 / .49 * (1.4 * c - c * c) if c < .7 else .052 / .09 * (1.4 * c - c * c - .4)) - .012      # NACA 67xx, a little flatter
THICK = lambda x: .080 - .015 * min(1, max(0, (x - X1) / (TIP - X1)))
F0, F1, F2, F3, F4, F5 = .70, 2.24, 3.02, 5.42, 5.48, 8.22        # inner flap, outer flap, aileron
CH = [0, .004, .012, .028, .055, .10, .17, .26, .36, .47, .58, .68, .755, .84, .92, 1]


def foil(part, xs, c0, c1, m=SKIN, tip=None):
    """wing between the shares c0..c1 of the chord; tip = {x: (cut at the front, cut at the back, bent down, thickness)}"""
    rings = []
    cc = [c0] + [c for c in CH if c0 + .012 < c < c1 - .012] + [c1]
    for x in xs:
        f, b, dn, k = (tip or {}).get(x, (0, 0, 0, 1))
        a, e = LE(x) + f, TE(x) - b; ch = e - a; t = THICK(x) * k * ch
        z = lambda c, u: WZ(x) + CAMB(c) * ch * k + u * shape(c) * t + dn
        rings.append([(x, a + ch * c, z(c, 1)) for c in cc] + [(x, a + ch * c, z(c, -1)) for c in reversed(cc)])
    part.loft(rings, m, True, True)


def wing_low(x, s):
    c = (s - LE(x)) / (TE(x) - LE(x)); ch = TE(x) - LE(x)
    return WZ(x) + CAMB(c) * ch - shape(c) * THICK(x) * ch


def wing_top(x, s):
    c = (s - LE(x)) / (TE(x) - LE(x)); ch = TE(x) - LE(x)
    return WZ(x) + CAMB(c) * ch + shape(c) * THICK(x) * ch


# ---- pods of the main gear under the wing ----
PX = 2.62
POD = [(4.98, .02, -.40, -.44), (5.02, .09, -.33, -.51), (5.15, .17, -.25, -.60), (5.45, .255, -.17, -.70), (5.9, .315, -.12, -.79), (6.5, .335, -.10, -.85), (7.2, .335, -.12, -.85),
       (7.9, .32, -.16, -.79), (8.5, .27, -.18, -.66), (9.0, .20, -.16, -.48), (9.4, .12, -.14, -.32), (9.62, .04, -.15, -.22)]


def pod_ring(s, n=28):
    w, zt, zb = table(POD, s); zc, h = (zt + zb) / 2, (zt - zb) / 2
    return [(PX + math.copysign(w * abs(cos(a))**.8, cos(a)), s, zc + math.copysign(h * abs(sin(a))**.8, sin(a))) for a in (pi / 2 - 2 * pi * i / n for i in range(n))]


def pod_low(s, x):
    w, zt, zb = table(POD, s); zc, h = (zt + zb) / 2, (zt - zb) / 2
    return zc - h * max(0, 1 - min(1, abs(x - PX) / w)**2.5)**.4


# ---- engines ----
EX = 1.43
EZ = lambda s: 1.0 + (s - 10.6) * .045
FANS = 9.72
NAC = [(9.20, .600), (9.10, .604), (9.045, .625), (9.03, .650), (9.045, .678), (9.10, .706), (9.25, .742), (9.55, .778), (10.0, .800), (10.5, .805), (11.0, .792), (11.45, .755), (11.85, .700), (12.15, .650), (12.16, .636)]
CORE = [(11.55, .545), (11.9, .520), (12.2, .475), (12.21, .490), (12.24, .490), (12.25, .468), (12.5, .425), (12.51, .438), (12.54, .438), (12.55, .418), (12.86, .365)]
NE = 44

# ---- tail ----
FX = 2.80
SZ = .36
SLE, SH, STE = 13.62, 14.98, 15.56
FIN = [(-.42, 14.62, 15.58), (-.36, 14.42, 15.74), (-.15, 14.18, 15.92), (.15, 13.98, 16.06), (.55, 13.92, 16.17), (1.2, 14.12, 16.22), (1.9, 14.36, 16.25), (2.34, 14.52, 16.26), (2.47, 14.62, 16.22), (2.52, 14.80, 16.08)]
FLE, FTE = lambda h: table(FIN, h)[0], lambda h: table(FIN, h)[1]
up_fin = lambda h, s, t: (FX + t, s, h)
HK, RUD0, RUD1 = .68, -.02, 2.20

CANOPY = [(2.14, .10, .70), (2.24, .20, .78), (2.42, .29, .90), (2.65, .36, 1.08), (2.92, .42, 1.27), (3.2, .46, 1.43), (3.55, .48, 1.55), (3.95, .485, 1.60), (4.35, .47, 1.565), (4.75, .43, 1.45), (5.1, .355, 1.30), (5.42, .23, 1.16), (5.55, .12, 1.115)]
CS = [2.14, 2.18, 2.24, 2.32, 2.42] + [2.53 + .1258 * i for i in range(25)]
BOWS = (2.98, 4.92)


def canopy_ring(s, grow=0.0, n=28):
    w, top = table(CANOPY, s); w, top = w + grow, top + grow
    zb = half(s, True, w) - .012
    return [((lambda a: (w * cos(a) * (1 + .10 * sin(a)**3), s, zb + (top - zb) * sin(a)**.86))(pi * k / n)) for k in range(n + 1)]


GUN = (-.075, -.325)       # the gun stands a little to the left, so that the firing barrel is in the middle
FOLD = 98                  # degrees the main legs turn forward
NGX = .30                  # and the nose leg stands to the right of it


def maverick(p, x, s, z):
    """big rocket with a glass nose: 2.49 m long, 0.30 m thick, four long wings"""
    L, r = 2.49, .152
    p.ball((x, s + .10, z), (.098, .10, .098), VISOR, 9, 4)
    p.spin((x, s + .08, z), (x, s + L, z), [(0, .100), (.012, .112), (.05, .128), (.11, .145), (.17, r), (.93, r), (.985, .135), (1, .12)], WHITE, 12)
    p.tube((x, s + L - .01, z), (x, s + L + .012, z), .085, .08, DARK, 9)
    for q in range(4):
        w = pi / 4 + q * pi / 2; d = (cos(w), sin(w)); t = .009; n = (-d[1] * t, d[0] * t)
        for shape_ in (((.14, .98), (.14, 2.10), (.36, 2.10), (.36, 1.98)), ((.14, 2.16), (.14, 2.40), (.33, 2.40), (.33, 2.24))):
            v = [(x + d[0] * rr + n[0] * e, s + ss, z + d[1] * rr + n[1] * e) for e in (1, -1) for rr, ss in shape_]
            p.add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6)], WHITE)


def build():
    P = {}
    b = Part('Body')
    ss = [.26, .27, .29, .32, .36, .42, .50, .6, .75, .92, 1.1, 1.35, 1.6, 1.87, 2.15, 2.4, 2.62, 2.85, 3.1, 3.4, 3.7, 4.0, 4.3, 4.6, 4.9, 5.2, 5.6, 6.0, 6.4, 6.9, 7.4, 7.9, 8.4, 8.9, 9.4, 9.9, 10.4, 10.9, 11.4, 11.9, 12.4, 12.9, 13.4, 13.9, 14.4, 14.8, 15.1, 15.35, 15.55, 15.66, 15.72]
    c0, c1 = ss.index(2.85), ss.index(4.9)
    b.loft([body_ring(s) for s in ss], SKIN, True, True, skip=lambda i, k: c0 <= i < c1 and (k < 5 or k >= NR - 5))

    r = Part('r')
    # ---- wing ----
    c = .755
    fi, fo, al = Part('FlapInR', (F0, HINGE(F0), WZ(F0))), Part('FlapOutR', ((F2 + F3) / 2, HINGE((F2 + F3) / 2), WZ((F2 + F3) / 2))), Part('AileronR', ((F4 + F5) / 2, HINGE((F4 + F5) / 2), WZ((F4 + F5) / 2)))
    foil(r, [.30, F0 - .012], 0, 1)
    foil(r, [F0 - .012, F1 + .012], 0, c)
    foil(r, [F1 + .012, X1, F2 - .012], 0, 1)
    foil(r, [F2 - .012, 3.8, 4.6, F3, F4, 6.4, 7.3, F5 + .012], 0, c)
    foil(r, [F5 + .012, 8.36, 8.50, 8.60, 8.68, 8.735, 8.765], 0, 1, tip={8.36: (.01, .0, -.004, 1), 8.50: (.05, .02, -.03, .96), 8.60: (.11, .05, -.085, .86), 8.68: (.19, .09, -.16, .72), 8.735: (.29, .15, -.24, .55), 8.765: (.40, .22, -.31, .34)})
    foil(fi, [F0, F1], c + .008, 1); foil(fo, [F2, (F2 + F3) / 2, F3], c + .008, 1); foil(al, [F4, 6.8, F5], c + .008, 1)
    for x in (1.45, 3.75, 4.9, 6.1, 7.5):          # hinge fairings
        z = wing_low(x, HINGE(x))
        r.loft([[(x + w * u, HINGE(x) + ds, z + .03 + d * v) for u, v in ((-1, 0), (-.8, -.8), (0, -1), (.8, -.8), (1, 0))] for ds, w, d in ((-.55, .008, .02), (-.3, .034, .09), (.0, .040, .13), (.18, .030, .11), (.3, .008, .05))], SKIN, True, True)
    # root: fillet above and below, strake in front of it
    r.loft([[(.50, s, zt + h), (.6 + w * .3, s, zt + h * .75), (.6 + w, s, zt), (.6 + w * .3, s, zt - .06 - w * .15), (.50, s, zt - .12)] for s, zt, h, w in ((5.2, -.17, .01, .01), (5.55, -.165, .02, .07), (5.95, -.155, .04, .16), (6.3, -.14, .09, .22), (7.0, .07, .10, .20), (8.0, .06, .10, .20), (9.0, -.10, .09, .20), (9.7, -.16, .03, .12), (10.3, -.18, .01, .0))], SKIN, True, True)
    # pod of the main gear
    ps = [4.98, 5.0, 5.02, 5.08, 5.15, 5.28, 5.45, 5.65, 5.9, 6.2, 6.5, 6.85, 7.2, 7.55, 7.9, 8.2, 8.5, 8.75, 9.0, 9.2, 9.4, 9.52, 9.62]
    r.loft([pod_ring(s) for s in ps], SKIN, True, True)
    # pylons: 1 two small rockets, 2 pod, 3 big rocket, 4 bomb (between the gear and the fuselage), 5 empty under the belly
    PY = {1: (6.75, -.36, .045), 2: (5.35, -.40, .055), 3: (4.02, -.45, .06), 4: (1.62, -.40, .06)}
    for k, (x, d, w) in PY.items():
        zl = wing_low(x, 7.6); z1 = zl + d + .13; s0, s1 = LE(x) + (.28 if k < 4 else .34), LE(x) + (1.95 if k > 1 else 1.75)
        pylon(r, x, s0, s1, z1, zl + .10, w)
        r.box(x - w * 1.2, x + w * 1.2, s0 + .25, s1 - .15, z1 - .05, z1 + .01, SKIN, .85)
    pylon(r, .46, 6.75, 8.45, -.80, -.55, .055)
    # ---- nacelle ----
    ring = lambda s, q: [(EX + q * cos(pi / 2 - 2 * pi * i / NE), s, EZ(s) + q * sin(pi / 2 - 2 * pi * i / NE)) for i in range(NE)]
    na = Part('NacelleR', (EX, 10.6, EZ(10.6)))
    na.loft([ring(*q) for q in NAC], SKIN)
    na.loft([ring(FANS + .10, .612), ring(9.5, .610), ring(9.20, .600)], INTAKE)
    na.loft([ring(12.16, .636), ring(11.9, .640), ring(11.55, .640), ring(11.55, .545)], DARK)
    na.loft([ring(*q) for q in CORE], METAL)
    na.loft([ring(12.86, .365), ring(12.86, .345), ring(12.6, .37), ring(12.3, .38), ring(12.3, .20)], HOT)
    na.loft([ring(12.28, .22), ring(12.5, .205), ring(12.75, .13), ring(12.95, .035), ring(12.97, .01)], HOT, False, True)
    for i in range(10):
        a = 2 * pi * i / 10; p_ = lambda q, s: (EX + q * cos(a), s, EZ(s) + q * sin(a)); na.tube(p_(.18, 12.42), p_(.37, 12.45), .010, .010, STEEL, 3, False)
    na.loft([ring(FANS + .10, .612), ring(FANS + .10, .02)], DARK)
    for i in range(18):          # vanes behind the fan
        a = 2 * pi * i / 18; ca, sa = cos(a), sin(a); ze = EZ(FANS)
        na.add([(EX + q * ca, s, ze + q * sa) for q, s in ((.2, FANS + .06), (.61, FANS + .06), (.61, FANS + .1), (.2, FANS + .1))], [(0, 1, 2, 3), (3, 2, 1, 0)], STEEL)
    # strut between the fuselage and the nacelle
    r.loft([[(x, a + (e - a) * t, .86 + (x - .4) * .05 + h * v) for t, v in ((0, 0), (.06, .55), (.2, .95), (.45, 1), (.75, .6), (1, .06), (1, -.06), (.75, -.6), (.45, -1), (.2, -.95), (.06, -.55))] for x, a, e, h in ((.32, 9.45, 12.35, .20), (.56, 9.55, 12.25, .17), (.74, 9.66, 12.05, .15), (.95, 9.8, 11.7, .13))], SKIN, True, True)
    # small scoop on the nacelle and drains
    na.loft([[(EX + w * u, s, EZ(s) - .80 - d * v) for u, v in ((-1, -.6), (-.7, .8), (.7, .8), (1, -.6))] for s, w, d in ((9.9, .10, .05), (10.3, .11, .055), (10.9, .05, .01))], SKIN, True, True)
    na.loft([[(EX + sin(a) * q, s, EZ(s) + cos(a) * q) for a, q in ((.55, .78), (.60, .78 + h), (.78, .78 + h), (.83, .78))] for s, h in ((9.75, .06), (9.85, .075), (10.35, .035))], SKIN, True, True)

    f = Part('FanR', (EX, FANS, EZ(FANS))); cz = EZ(FANS)
    f.spin((EX, 9.42, cz), (EX, 9.74, cz), [(0, .008), (.06, .035), (.25, .085), (.55, .14), (.85, .172), (1, .178)], METAL, 12)
    for i in range(26):
        a0 = 2 * pi * i / 26; rows = []
        for q, tw, w, s_ in ((.15, .5, .060, 9.72), (.30, .75, .068, 9.715), (.46, .98, .073, 9.71), (.604, 1.16, .076, 9.70)):       # angle to the axis grows to the tip
            row = []
            for e in (-1, 1):
                a = a0 + e * w * sin(tw) / q; row.append((EX + q * cos(a), s_ + e * w * cos(tw), cz + q * sin(a)))
            rows.append(row)
        v = [p for q in rows for p in q]; fc = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(3)]
        f.add(v, fc, STEEL); f.add(v, [q[::-1] for q in fc], STEEL)
    P['NacelleR'], P['FanR'] = na, f

    # ---- tail ----
    putS = lambda x, s, h: (x, s, SZ + h)
    ck = (SH - SLE) / (STE - SLE); q0, q1 = (.05, SLE, STE), (2.80, SLE, STE)
    surface(r, [q0, (.375, SLE, STE)], [0, 0], [ck] * 2, putS, .050)
    surface(r, [(.375, SLE, STE), (1.6, SLE, STE), q1], [0] * 3, [ck] * 3, putS, .050)
    st = Part('StabR', (1.5, SH, SZ)); surface(st, [(.39, SLE, STE), (1.6, SLE, STE), (2.70, SLE, STE)], [ck + .008] * 3, [1] * 3, putS, .050)
    full = lambda h: (h, FLE(h), FTE(h)); T = .040
    hs = [q[0] for q in FIN]
    surface(r, [full(h) for h in hs if h < RUD0] + [full(RUD0 - .012)], [0] * 4, [1] * 4, up_fin, T)
    mid = [RUD0 - .012, .15, .35, .55, .9, 1.2, 1.55, 1.9, RUD1 + .012]
    surface(r, [full(h) for h in mid], [0] * 9, [HK] * 9, up_fin, T)
    surface(r, [full(RUD1 + .012)] + [full(h) for h in (2.34, 2.41, 2.47, 2.50, 2.52)], [0] * 6, [1] * 6, up_fin, T)
    hinge = lambda h: FLE(h) + (FTE(h) - FLE(h)) * (HK + .004)
    mid[0], mid[-1] = RUD0, RUD1
    rd = Part('RudderR', up_fin(1.1, hinge(1.1), 0)); surface(rd, [full(h) for h in mid], [HK + .008] * 9, [1] * 9, up_fin, T)
    r.spin((FX, 14.9, SZ), (FX, 16.0, SZ), [(0, .01), (.1, .06), (.5, .085), (.85, .06), (1, .015)], SKIN, 7)           # joint of fin and tail plane
    for x in (.8, 1.55, 2.3): r.box(x - .02, x + .02, SH - .22, SH + .05, SZ - .10, SZ - .02, SKIN, 1)
    # static wicks
    wick = lambda a, t: r.tube(a, t, .006, .003, DARK, 3)
    for x in (6.2, 6.9, 7.6, 8.1): wick((x, TE(x) - .01, WZ(x)), (x, TE(x) + .14, WZ(x) - .01))
    for h in (.7, 1.3, 1.9): wick((FX, FTE(h) - .01, h), (FX, FTE(h) + .13, h))
    b.join(r); b.join(r.mirror('l'))

    # ---- canopy frame ----
    for e in (1, -1):
        rows = []
        for s in CS:
            w, _ = table(CANOPY, s); z, z2 = half(s, True, w), half(s, True, w + .05)
            q = [(e * (w + .055), s, z2 - .012), (e * (w + .03), s, z + .012), (e * (w + .006), s, z + .045), (e * (w - .03), s, z + .045)]
            rows.append(q[::-1] if e < 0 else q)
        b.loft(rows, SKIN, closed=False)
        # rails of the flat windscreen
        rail = []
        for s in [q for q in CS if q < 3.04]:
            w, top = table(CANOPY, s); zb = half(s, True, w) - .012; pt = lambda a, g_: (e * (w + g_) * cos(a) * (1 + .10 * sin(a)**3), s, zb + (top + g_ - zb) * sin(a)**.86)
            rail.append([pt(.92, -.01), pt(.92, .013), pt(1.02, .013), pt(1.02, -.01)])
        b.loft(rail, SKIN, True, True)
    for s, w in ((BOWS[0], .07), (BOWS[1], .07), (5.40, .10)):
        b.loft([[(x, s, z) for x, _, z in canopy_ring(s, -.025)], canopy_ring(s, .014), canopy_ring(s + w, .014), [(x, s + w, z) for x, _, z in canopy_ring(s + w, -.025)]], SKIN, closed=False)
    # ---- small things ----
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * 1.1, z + h), (x - .012, s + L * .6, z + h)], (.024, 0, 0), SKIN)
    top = lambda s: half(s, True, 0) - .02
    low = lambda s: half(s, False, 0) + .02
    blade(0, 6.1, top(6.1), .20, .18); blade(0, 8.2, top(8.2), .10, .14); blade(0, 11.7, top(11.7), .22, .2)
    blade(0, 4.6, low(4.6), -.20, .18); blade(.2, 9.7, low(9.7), -.16, .16); blade(-.2, 10.6, low(10.6), -.14, .14)
    b.loft([[(-w, s, z0), (w, s, z0), (w * .7, s, z0 + h), (-w * .7, s, z0 + h)] for s, w, z0, h in ((6.75, .10, top(6.75), .03), (6.95, .13, top(6.95), .10), (7.45, .12, top(7.45), .09), (7.8, .06, top(7.8), .03))], SKIN, True, True)      # dome of the satellite aerial
    b.ball((0, 5.72, top(5.72) + .02), (.06, .10, .05), LIGHT, 6, 3)
    b.tube((8.28, LE(8.28) + .05, WZ(8.28) - .02), (8.28, LE(8.28) - .75, WZ(8.28) - .05), .020, .011, STEEL, 6)       # air pressure probe, right wing only
    b.spin((.45, 1.62, .32), (.59, 1.48, .32), [(0, .024), (.6, .014), (1, .006)], STEEL, 6); b.spin((-.45, 1.62, .32), (-.59, 1.48, .32), [(0, .024), (.6, .014), (1, .006)], STEEL, 6)
    # sensor on a small pylon at the right side of the nose
    b.box(.60, .67, 3.30, 3.75, -.62, -.30, SKIN, .8, .05); b.spin((.70, 2.98, -.70), (.70, 3.92, -.70), [(0, .05), (.02, .085), (.10, .10), (.9, .10), (1, .06)], SKIN, 9); b.ball((.70, 3.0, -.70), (.075, .06, .075), VISOR, 7, 3)
    # collar around the gun
    gx, gz = GUN
    b.spin((gx, .50, gz), (gx, 1.0, gz), [(0, .150), (.04, .178), (.5, .185), (1, .16)], SKIN, 13, False); b.spin((gx, .50, gz), (gx, .80, gz), [(0, .150), (.3, .146), (1, .146)], DARK, 13, True)
    # steps and warnings: pods for chaff behind the gear pod and at the wing tip are painted
    P['Body'] = b
    for n, p in (('FlapInR', fi), ('FlapOutR', fo), ('AileronR', al), ('StabR', st), ('RudderR', rd)): P[n], P[n[:-1] + 'L'] = p, p.mirror(n[:-1] + 'L')
    P['NacelleL'], P['FanL'] = na.mirror('NacelleL'), f.mirror('FanL')

    # ---- seven barrel gun ----
    g = Part('Gun', (gx, .4, gz))
    for i in range(7):
        a = 2 * pi * i / 7 + pi / 2; c_ = (gx + .088 * cos(a), gz + .088 * sin(a))
        g.spin((c_[0], 0, c_[1]), (c_[0], .84, c_[1]), [(0, .017), (.0, .031), (.10, .031), (.11, .026), (1, .030)], STEEL, 5, False)
        g.spin((c_[0], .003, c_[1]), (c_[0], .10, c_[1]), [(0, .0185), (1, .016)], DARK, 5, True)
    for s in (.075, .40, .70): g.spin((gx, s, gz), (gx, s + .045, gz), [(0, .10), (.12, .126), (.88, .126), (1, .10)], METAL, 11)
    g.tube((gx, .06, gz), (gx, .8, gz), .046, .046, DARK, 7)
    P['Gun'] = g

    # ---- glass ----
    g = Part('Glass'); g.loft([canopy_ring(s) for s in CS], 0, closed=False)
    hud = [(-.085, 2.86, .92), (.085, 2.86, .92), (.075, 2.95, 1.13), (-.075, 2.95, 1.13)]
    g.add(hud, [(0, 1, 2, 3)], 0); g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g
    # ---- cockpit ----
    c = Part('Cockpit'); tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    sill = lambda s: half(s, True, table(CANOPY, s)[0]) - .03
    rows = [tub(2.60, .33, .15, sill(2.60)), tub(3.0, .41, .10, sill(3.0)), tub(3.6, .45, .10, sill(3.6)), tub(4.3, .45, .12, sill(4.3)), tub(4.92, .38, .2, sill(4.92))]
    c.loft(rows, COCKPIT, closed=False); c.add(rows[-1], [(3, 2, 1, 0)], COCKPIT); c.add(rows[0], [(0, 1, 2, 3)], COCKPIT)
    c.loft([[(x, s, z) for x, z in ((-w, h - .10), (-w, h * .97), (-w * .55, h + .05), (w * .55, h + .05), (w, h * .97), (w, h - .10))] for s, w, h in ((2.36, .16, .74), (2.62, .28, .83), (2.95, .34, .88))], DARK, True, True)
    c.box(-.10, .10, 2.74, 2.98, .88, .93, DARK, .8, .05)
    for x in (-.092, .082): c.box(x, x + .010, 2.84, 2.96, .91, 1.14, DARK, 1, .06)
    crew(c, -.62, .27)
    c.box(-.36, .36, 4.84, 4.92, .2, sill(4.9) + .12, DARK); c.box(-.20, .20, 4.92, 5.3, .9, 1.10, DARK, .8, .02)
    for e in (1, -1): c.tube((e * .28, 4.6, .98), (e * .18, 4.95, 1.36), .022, .016, METAL, 6)
    P['Cockpit'] = c

    # ---- load: 1..4 small heat rockets in pairs, 5, 6 big ones; bombs between gear and fuselage; two pods for looks ----
    def bottom(k): x, d, w = PY[k]; return wing_low(x, 7.6) + d + .13 - .05
    z1 = bottom(1)
    b.join((lambda t: (t.box(6.75 - .20, 6.75 + .20, 7.05, 8.0, z1 - .055, z1 + .01, SKIN, .9), [t.box(6.75 + e * .23 - .028, 6.75 + e * .23 + .028, 6.55, 8.35, z1 - .10, z1 - .005, SKIN, .8, .06) for e in (1, -1)], t)[-1])(Part('t')))
    b.join((lambda t: (t.box(-6.75 - .20, -6.75 + .20, 7.05, 8.0, z1 - .055, z1 + .01, SKIN, .9), [t.box(-6.75 + e * .23 - .028, -6.75 + e * .23 + .028, 6.55, 8.35, z1 - .10, z1 - .005, SKIN, .8, .06) for e in (1, -1)], t)[-1])(Part('t')))
    for i, x in enumerate((6.98, -6.98, 6.52, -6.52), 1):
        p = Part(f'Rocket{i}', (x, 7.4, z1 - .175)); missile(p, x, 5.92, z1 - .175, 2.95, .070, 'heat'); P[p.name] = p
    z3 = bottom(3)
    for i, x in ((5, 4.02), (6, -4.02)):
        for w in (-1, 1): b.box(x + w * .05 - .02, x + w * .05 + .02, 6.75, 8.3, z3 - .06, z3 + .01, SKIN)
        p = Part(f'Rocket{i}', (x, 7.4, z3 - .21)); maverick(p, x, 6.15, z3 - .21); P[p.name] = p
    z4 = bottom(4)
    for i, x in enumerate((1.62, -1.62), 1):
        p = Part(f'Bomb{i}', (x, 7.6, z4 - .19)); bomb(p, x, 6.45, z4 - .19); P[p.name] = p
    z2 = bottom(2)
    b.spin((5.35, 6.0, z2 - .20), (5.35, 8.3, z2 - .20), [(0, .09), (.03, .15), (.10, .185), (.18, .19), (.80, .19), (.95, .15), (1, .10)], SKIN, 12); b.ball((5.35, 6.05, z2 - .20), (.12, .14, .12), VISOR, 9, 4)       # aiming pod
    b.loft([[(-5.35 + x * w, s, z2 - .22 + z * h) for x, z in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))][::-1] for s, w, h in ((5.85, .05, .07), (6.0, .11, .15), (6.3, .13, .19), (8.2, .13, .19), (8.5, .10, .14), (8.6, .04, .06))], SKIN, True, True)      # radio jammer

    # ---- landing gear ----
    ng = Part('GearNose', (NGX, 2.78, -.52)); w0 = G + .305; X = NGX
    wheel(ng, (X, 2.92, w0), .305, .20)
    ng.tube((X, 2.78, -.45), (X, 2.82, -1.22), .066, .060, WHITE, 11); ng.tube((X, 2.82, -1.2), (X, 2.86, -1.30), .042, .042, STEEL, 9)
    for e in (1, -1):
        ng.tube((X + e * .05, 2.85, -1.28), (X + e * .15, 2.86, -1.34), .036, .034, WHITE, 7); ng.tube((X + e * .145, 2.86, -1.33), (X + e * .145, 2.92, w0), .036, .036, WHITE, 7)
        ng.tube((X + e * .105, 2.92, w0), (X + e * .175, 2.92, w0), .045, .040, STEEL, 8)
        ng.tube((X + e * .11, 2.15, -.52), (X + e * .045, 2.78, -1.02), .022, .022, WHITE, 7)
    for q in (-.72, -1.05, -1.19): ng.spin((X, 2.80, q), (X, 2.80, q - .045), [(0, .078), (1, .078)], STEEL, 10)
    ng.tube((X - .11, 2.74, -.98), (X + .11, 2.74, -.98), .014, .014, WHITE, 5)
    ng.spin((X + .09, 2.66, -.90), (X + .09, 2.76, -.90), [(0, .065), (1, .045)], LIGHT, 10); ng.spin((X - .09, 2.66, -1.02), (X - .09, 2.76, -1.02), [(0, .065), (1, .045)], LIGHT, 10)
    for a, c_ in (((X, 2.90, -1.0), (X, 3.05, -1.14)), ((X, 3.05, -1.14), (X, 2.90, -1.28))): ng.tube(a, c_, .024, .018, STEEL, 5)
    ng.tube((X + .05, 2.83, -.55), (X + .07, 2.88, -1.25), .010, .010, DARK, 3)
    P['GearNose'] = ng
    w1 = G + .46; S = 8.02
    mg = Part('GearMainR', (PX, 7.50, -.42))        # folds forward; half of the wheel stays outside, as on the real jet
    wheel(mg, (PX - .01, S, w1), .46, .29)
    ox = PX + .235
    mg.tube((PX + .02, 7.50, -.40), (ox - .05, 7.62, -.86), .080, .075, WHITE, 11); mg.tube((ox - .05, 7.60, -.82), (ox, 7.88, w1 + .22), .070, .062, WHITE, 11)
    mg.tube((ox, 7.84, w1 + .30), (ox, S, w1), .050, .058, STEEL, 9); mg.tube((ox + .03, S, w1), (PX + .08, S, w1), .055, .05, STEEL, 8)
    mg.tube((PX - .12, 7.50, -.45), (ox - .03, 7.68, -.98), .032, .032, WHITE, 7); mg.tube((PX + .02, 6.95, -.62), (ox - .05, 7.66, -.98), .036, .032, WHITE, 7)
    mg.spin((PX + .06, S, w1), (PX + .15, S, w1), [(0, .24), (.5, .27), (1, .26)], DARK, 12)
    for a, c_ in (((ox, 7.78, -1.02), (ox + .02, 8.02, -1.10)), ((ox + .02, 8.02, -1.10), (ox, 7.98, w1 + .06))): mg.tube(a, c_, .026, .020, STEEL, 5)
    for q in (.15, .5, .9):
        u, v = (ox - .05, 7.60, -.82), (ox, 7.88, w1 + .22); p0 = [i + (j - i) * q for i, j in zip(u, v)]; p1 = [i + (j - i) * (q + .08) for i, j in zip(u, v)]; mg.spin(p0, p1, [(0, .086), (1, .086)], STEEL, 9)
    mg.tube((ox + .05, 7.6, -.7), (ox + .07, 7.95, w1 + .1), .011, .011, DARK, 3)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    d = Part('DoorNoseR', (.49, 2.2, -.55)); plate(d, [(.47, 1.75, -.555), (.47, 2.95, -.575), (.56, 2.95, -.90), (.56, 1.85, -.90)], (.022, 0, 0), SKIN); P['DoorNoseR'] = d
    d = Part('DoorNoseL', (.12, 2.2, -.55)); plate(d, [(.13, 1.75, -.575), (.13, 2.95, -.60), (.07, 2.95, -.86), (.07, 1.85, -.86)], (-.022, 0, 0), SKIN); P['DoorNoseL'] = d
    dm = Part('DoorMainR', (PX + .3, 7.6, -.72)); plate(dm, [(PX + .31, 7.30, -.62), (PX + .31, 8.0, -.60), (PX + .40, 7.95, -1.02), (PX + .40, 7.38, -1.02)], (.022, 0, .006), SKIN)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    w = Part('GearWells')
    def well(x0, x1, s0, s1, fn, e=1, m=8):
        q = [[(e * (x0 + (x1 - x0) * i / 6), s0 + (s1 - s0) * j / m, fn(s0 + (s1 - s0) * j / m, x0 + (x1 - x0) * i / 6) - .007) for i in range(7)] for j in range(m + 1)]
        w.loft(q[::-1] if e > 0 else q, DARK, closed=False)
    well(.14, .46, 1.75, 3.0, lambda s, x: half(s, False, x))
    for e in (1, -1): well(PX - .19, PX + .19, 5.78, 7.95, pod_low, e, 12)
    P['GearWells'] = w
    return P


if __name__ == '__main__':
    P = build(); n = {k: sum(len(f) - 2 for f in p.f) for k, p in P.items()}; print(len(P), n, sum(n.values()))
