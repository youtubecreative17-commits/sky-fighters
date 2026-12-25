"""Shape of the F-16 in metres: x = right wing, s = distance back from the nose tip, z = up (0 = wing plane).
Every piece is a Part: vertices, faces and a paint number for each face. build.py turns them into meshes."""
import math

SKIN, INTAKE, WHITE, STEEL, RUBBER, DARK, COCKPIT, SUIT, HELMET, VISOR, SCREEN, HOT, METAL, SEEKER, HUB, LIGHT, STRAP = range(17)


class Part:
    def __init__(self, name, pivot=(0, 0, 0)):
        self.name, self.pivot, self.v, self.f, self.m = name, pivot, [], [], []

    def add(self, v, f, m):
        o = len(self.v)
        self.v += [tuple(p) for p in v]
        self.f += [tuple(i + o for i in q) for q in f]
        self.m += [m] * len(f)

    def loft(self, rings, m, cap0=False, cap1=False, closed=True, skip=None):
        n, v, f = len(rings[0]), [p for r in rings for p in r], []
        for i in range(len(rings) - 1):
            for k in range(n if closed else n - 1):
                if skip and skip(i, k):
                    continue
                a, b = i * n + k, i * n + (k + 1) % n
                f.append((a, a + n, b + n, b))
        if cap0:
            f.append(tuple(range(n)))
        if cap1:
            f.append(tuple(reversed(range(len(v) - n, len(v)))))
        self.add(v, f, m)

    def tube(self, a, b, ra, rb, m, n=8, cap=True):
        self.spin(a, b, [(0, ra), (1, rb)], m, n, cap)

    def spin(self, a, b, prof, m, n=10, cap=True, ph=0.0):
        """a body of rotation along a -> b; prof = (share of the length, radius)"""
        d = [b[i] - a[i] for i in range(3)]
        L = math.sqrt(sum(c * c for c in d))
        d = [c / L for c in d]
        u = (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)
        e = cross(d, u)
        L2 = math.sqrt(sum(c * c for c in e))
        e = [c / L2 for c in e]
        g = cross(d, e)
        rings = []
        for t, r in prof:
            c = [a[i] + d[i] * L * t for i in range(3)]
            rings.append([tuple(c[i] + r * (math.cos(q) * e[i] + math.sin(q) * g[i]) for i in range(3))
                          for q in (ph + 2 * math.pi * k / n for k in range(n))])
        self.loft(rings, m, cap, cap)

    def box(self, x0, x1, s0, s1, z0, z1, m, top=1.0, front=0.0):
        """top = width share of the upper side, front = how far the upper front edge is moved back"""
        c, h = (x0 + x1) / 2, (x1 - x0) / 2
        v = [(x0, s0, z0), (x1, s0, z0), (x1, s1, z0), (x0, s1, z0),
             (c - h * top, s0 + front, z1), (c + h * top, s0 + front, z1), (c + h * top, s1, z1), (c - h * top, s1, z1)]
        self.add(v, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m)

    def ball(self, c, r, m, n=10, k=6):
        rings = [[(c[0] + r[0] * math.sin(p) * math.cos(q), c[1] + r[1] * math.sin(p) * math.sin(q), c[2] - r[2] * math.cos(p))
                  for q in (2 * math.pi * j / n for j in range(n))] for p in (math.pi * (i + .12) / (k + .24) for i in range(k + 1))]
        self.loft(rings, m, True, True)

    def mirror(self, name):
        p = Part(name, (-self.pivot[0], self.pivot[1], self.pivot[2]))
        p.v = [(-x, s, z) for x, s, z in self.v]
        p.f = [tuple(reversed(q)) for q in self.f]
        p.m = list(self.m)
        return p

    def join(self, o):
        for q, m in zip(o.f, o.m):
            pass
        k = len(self.v)
        self.v += o.v
        self.f += [tuple(i + k for i in q) for q in o.f]
        self.m += o.m


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def table(rows, s):
    """smooth values between the rows (Catmull-Rom that does not overshoot)"""
    if s <= rows[0][0]:
        return rows[0][1:]
    if s >= rows[-1][0]:
        return rows[-1][1:]
    i = max(k for k in range(len(rows) - 1) if rows[k][0] <= s)
    a, b = rows[i], rows[i + 1]
    h = b[0] - a[0]
    t = (s - a[0]) / h
    out = []
    for c in range(1, len(a)):
        d = (b[c] - a[c]) / h

        def tan(k):
            if k in (0, len(rows) - 1):
                return d
            p = (rows[k][c] - rows[k - 1][c]) / (rows[k][0] - rows[k - 1][0])
            q = (rows[k + 1][c] - rows[k][c]) / (rows[k + 1][0] - rows[k][0])
            return 0 if p * q <= 0 else 2 * p * q / (p + q)
        m0, m1 = tan(i) * h, tan(i + 1) * h
        out.append((2 * t**3 - 3 * t * t + 1) * a[c] + (t**3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t**3) * b[c] + (t**3 - t * t) * m1)
    return tuple(out)


# s, half width, top, middle, bottom, half width with the strake, half thickness of the strake
BODY = [
    (0.00, .014, -.036, -.05, -.064, .014, .00),
    (0.12, .075, .028, -.045, -.12, .075, .00),
    (0.45, .175, .125, -.03, -.205, .175, .00),
    (1.00, .295, .245, -.01, -.315, .295, .00),
    (1.60, .385, .345, .0, -.40, .385, .00),
    (2.20, .450, .435, .0, -.455, .452, .01),
    (2.70, .490, .510, .0, -.475, .495, .02),
    (3.30, .525, .560, .0, -.48, .545, .03),
    (3.90, .555, .585, .0, -.48, .625, .045),
    (4.50, .585, .605, .0, -.48, .745, .06),
    (5.05, .610, .640, .0, -.49, .880, .07),
    (5.60, .640, .840, .0, -.52, 1.01, .085),
    (6.10, .675, .960, .0, -.58, 1.12, .10),
    (6.70, .715, 1.00, .0, -.74, 1.235, .115),
    (7.20, .745, 1.015, .0, -.90, 1.31, .13),
    (8.00, .780, 1.01, .0, -1.00, 1.32, .14),
    (9.00, .800, .985, .0, -1.02, 1.32, .14),
    (10.0, .800, .940, .0, -.985, 1.31, .135),
    (11.0, .770, .880, .0, -.91, 1.28, .13),
    (12.0, .715, .800, .0, -.80, 1.22, .125),
    (12.95, .650, .690, .0, -.675, 1.16, .11),
]
ANG = [math.radians(a) for a in (0, 15, 30, 45, 60, 75)]


def half(s, up, x):
    b, zt, ze, zb, xs, th = table(BODY, s)
    h = (zt - ze) if up else (ze - zb)
    n = 2.0 if up else table([(0, 2.0), (4, 2.0), (7.5, 2.7), (10.5, 2.5), (12.9, 2.0)], s)[0]
    a = h * max(0, 1 - min(1, x / b)**n)**(1 / n)
    c = th * math.sqrt(max(0, 1 - min(1, x / xs)**2))
    r = (a**3 + c**3)**(1 / 3)
    return ze + r if up else ze - r


def body_ring(s):
    b, zt, ze, zb, xs, th = table(BODY, s)
    xx = [b * math.sin(a) for a in ANG]
    xx += [xx[-1] + (xs - xx[-1]) * t for t in (.36, .7, .92)]
    r = [(x, s, half(s, True, x)) for x in xx] + [(xs, s, ze)] + [(x, s, half(s, False, x)) for x in reversed(xx)]
    return r + [(-x, y, z) for x, y, z in reversed(r[1:-1])]


def shape(c):
    return table([(0, .02), (.03, .33), (.12, .66), (.38, 1), (.65, .80), (.85, .38), (1, .07)], c)[0]


def surface(part, stations, c0, c1, put, t=.021, m=SKIN):
    """wing-like solid; stations = (span, front, back, ...); c0..c1 = part of the chord (numbers or per station)"""
    base = [0, .03, .12, .25, .45, .68, .85, 1]
    rings = []
    for q, (span, le, te) in enumerate(stations):
        a, b = c0[q], c1[q]
        cc = [a] + [c for c in base if min(c0) + .02 < c < max(c1) - .02 and max(c0) < c < min(c1)] + [b]
        up = [(c, shape(c)) for c in cc]
        ch = te - le
        rings.append([put(span, le + ch * c, h * t * ch) for c, h in up] + [put(span, le + ch * c, -h * t * ch) for c, h in reversed(up)])
    part.loft(rings, m, True, True)


LE = lambda x: 5.98 + .839 * x
TE = 10.9
HINGE = 10.12
F0, F1 = 1.36, 3.34  # flaperon, along the span


def wing(side_part, flap):
    flat = lambda x, s, h: (x, s, h)
    full = lambda x: (x, LE(x), TE)
    cut = lambda x: (HINGE - LE(x)) / (TE - LE(x))
    a = [full(1.0), full(F0 - .015)]
    surface(side_part, a, [0, 0], [1, 1], flat)
    a = [full(F0 - .015), full(2.3), full(F1 + .015)]
    surface(side_part, a, [0] * 3, [cut(p[0]) for p in a], flat)
    a = [full(F1 + .015), full(4.0), full(4.55)]
    surface(side_part, a, [0] * 3, [1] * 3, flat)
    a = [full(F0), full(F1)]
    surface(flap, a, [cut(p[0]) + .008 for p in a], [1, 1], flat)


def missile(part, x, s, z, L, r, kind):
    a, b = (x, s, z), (x, s + L, z)
    nose = [(0, r * .25), (.012, r * .62), (.03, r * .9), (.05, r)] if kind == 'heat' else [(0, r * .06), (.035, r * .45), (.08, r * .82), (.13, r)]
    k = nose[-1][0]
    part.spin(a, (x, s + L * k, z), [(t / k, q) for t, q in nose], SEEKER, 10)
    part.spin((x, s + L * k, z), b, [(0, r), (.97, r), (1, r * .8)], WHITE, 10)
    part.tube((x, s + L - .005, z), (x, s + L + .012, z), r * .6, r * .55, DARK, 8)
    for q in range(4):
        w = math.pi / 4 + q * math.pi / 2
        d = (math.cos(w), math.sin(w))
        sets = [(.17, .26, .9, .045), (.86, .985, 1.75, .07)] if kind == 'heat' else [(.42, .56, 1.45, .13), (.87, .97, 1.5, .06)]
        for f0, f1, h, sw in sets:
            s0, s1 = s + L * f0, s + L * f1
            t = .009
            n = (-d[1] * t, d[0] * t)
            q0 = r * .9
            q1 = r + r * h
            v = []
            for e in (1, -1):
                for (rr, ss) in ((q0, s0), (q0, s1), (q1, s1 - (.02 if f0 > .8 else sw * .3)), (q1, s0 + (s1 - s0) * .62 + sw * .2)):
                    v.append((x + d[0] * rr + n[0] * e, ss, z + d[1] * rr + n[1] * e))
            part.add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6)], WHITE)


def pylon(part, x, s0, s1, z0, z1, w):
    def ring(z, a, b):
        L = b - a
        return [(x, a, z), (x + w * .8, a + L * .1, z), (x + w, a + L * .35, z), (x + w * .8, a + L * .8, z), (x, b, z),
                (x - w * .8, a + L * .8, z), (x - w, a + L * .35, z), (x - w * .8, a + L * .1, z)]
    part.loft([ring(z0, s0 + (z1 - z0) * .8, s1), ring(z1, s0, s1 + .12)], SKIN, True, True)


def wheel(part, c, r, w, ax=(1, 0, 0)):
    """tyre with a rounded shoulder and a hub on both sides"""
    def at(t):
        return tuple(c[i] + ax[i] * t for i in range(3))
    part.spin(at(-w / 2), at(w / 2), [(0, r * .60), (.02, r * .80), (.2, r * .97), (.5, r), (.8, r * .97), (.98, r * .80), (1, r * .60)], RUBBER, 14, False)
    for e in (-1, 1):
        a, b = at(e * w * .5), at(e * w * .30)
        part.spin(a, b, [(0, r * .62), (.5, r * .54), (1, r * .44)], HUB, 14, False)
        part.spin(b, at(e * w * .42), [(0, r * .45), (.35, r * .2), (1, r * .16)], HUB, 10)


def plate(part, pts, th, m):
    """thin plate from 4 points; th = shift of the other side"""
    v = list(pts) + [tuple(p[i] + th[i] for i in range(3)) for p in pts]
    part.add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m)


CANOPY = [(2.50, .06, .485), (2.58, .165, .555), (2.75, .26, .675), (3.05, .355, .885), (3.45, .42, 1.115), (3.95, .462, 1.31), (4.45, .48, 1.40),
          (4.95, .475, 1.375), (5.40, .45, 1.265), (5.85, .395, 1.12), (6.25, .29, 1.02)]


def canopy_ring(s, grow=0.0, n=12, lift=0.0):
    w, top = table(CANOPY, s)
    w, top = w + grow, top + grow
    zb = half(s, True, w) - .012 + lift
    out = []
    for k in range(n + 1):
        a = math.pi * k / n
        x = w * math.cos(a) * (1 + .10 * math.sin(a)**2 * math.sin(a))   # bubble: widest a little above the sill
        out.append((x, s, zb + (top - zb) * math.sin(a)**.9))
    return out


def build():
    P = {}
    # ---- airframe ----
    b = Part('Body')
    ss = [0, .05, .12, .25, .45, .7, 1.0, 1.3, 1.6, 1.9, 2.2, 2.5, 2.8, 3.02, 3.3, 3.7, 4.1, 4.5, 4.85, 5.1, 5.35, 5.6, 5.85, 6.1, 6.4, 6.7, 7.0, 7.3, 7.7, 8.2, 8.8, 9.5, 10.2, 10.9, 11.5, 12.1, 12.6, 12.95]
    rings = [body_ring(s) for s in ss]
    n = len(rings[0])
    c0, c1 = ss.index(3.02), ss.index(5.1)
    b.loft(rings, SKIN, True, False, skip=lambda i, k: c0 <= i < c1 and (k < 3 or k >= n - 3))
    # end: from the shelf in to the engine
    last = rings[-1]
    inn = [(p[0] * min(1, .635 / max(1e-6, math.hypot(p[0], p[2]))), 13.0, p[2] * min(1, .635 / max(1e-6, math.hypot(p[0], p[2])))) for p in last]
    b.loft([last, inn, [(x * .9, 13.02, z * .9) for x, s, z in inn]], SKIN)
    # air intake: the upper edge follows the belly, the lower one is a smile
    def duct(s, w, zt, zb, k=1.0, rise=.24):
        out = []
        zc = (zt + rise + zb) / 2
        for q in range(9):
            x = w * (1 - q / 4)
            x = w * math.sin(x / w * math.pi / 2)
            out.append((x, s, zt + rise * (x / w)**2))
        side = zt + rise
        for q in range(1, 12):
            a = math.pi * q / 12
            x = -w * math.copysign(abs(math.cos(a))**.72, math.cos(a))
            out.append((x, s, side - (side - zb) * math.sin(a)**.72))
        return [(x * k, y, zc + (z - zc) * k) for x, y, z in out]
    lip = lambda s, k, r=.24: duct(s, .80, -.575, -1.09, k, r)
    rake = lambda ring, d: [(x, s + d * (-.9 - z) , z) for x, s, z in ring]   # the lower lip stands a little further back
    b.loft([rake(lip(4.24, .955), .25), rake(lip(4.20, .985), .25), rake(lip(4.24, 1.0), .25), duct(4.9, .82, -.57, -1.10), duct(5.8, .84, -.52, -1.105),
            duct(6.8, .85, -.40, -1.095), duct(7.8, .84, -.3, -1.07), duct(8.8, .80, -.3, -1.035), duct(9.6, .70, -.3, -.96)], SKIN)
    b.loft([rake(lip(4.24, .955), .25), rake(lip(4.6, .93), .15), duct(5.4, .72, -.50, -1.02), duct(6.6, .55, -.35, -.95)][::-1], INTAKE, True)
    # splitter between the belly and the intake
    b.loft([[(-.10, 4.45, -.40), (.10, 4.45, -.40), (.10, 4.45, -.60), (-.10, 4.45, -.60)],
            [(-.42, 5.3, -.36), (.42, 5.3, -.36), (.42, 5.3, -.60), (-.42, 5.3, -.60)],
            [(-.62, 6.6, -.30), (.62, 6.6, -.30), (.62, 6.6, -.60), (-.62, 6.6, -.60)]], SKIN, True, True)
    # wings
    r, fr = Part('r'), Part('FlaperonR', (1.36, HINGE, 0))
    wing(r, fr)
    # wing-tip rail
    r.loft([[(x0, s, -z), (x1, s, -z), (x1, s, z), (x0, s, z)] for s, x0, x1, z in ((8.75, 4.57, 4.60, .015), (9.05, 4.53, 4.635, .045), (11.1, 4.53, 4.635, .045), (11.3, 4.55, 4.61, .02))], SKIN, True, True)
    # fins under the tail
    cant = math.radians(15)
    vf = lambda h, s, t: (.60 + h * math.sin(cant) + t * math.cos(cant), s, -.66 - h * math.cos(cant) + t * math.sin(cant))
    surface(r, [(0, 10.75, 12.35), (.78, 11.30, 12.25)], [0, 0], [1, 1], vf, .012)
    # speed brakes: two doors each side of the nozzle
    for e in (1, -1):
        r.add([(.74, 12.9, .02 * e), (1.13, 12.9, .02 * e), (1.10, 13.72, .012 * e), (.80, 13.72, .012 * e), (.74, 12.9, .115 * e), (1.13, 12.9, .10 * e), (1.10, 13.72, .035 * e), (.80, 13.72, .035 * e)],
              [q if e < 0 else tuple(reversed(q)) for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))], SKIN)
    # pylons
    pylon(r, 3.30, 8.95, 10.45, -.36, -.03, .05)
    pylon(r, 1.95, 7.95, 10.35, -.47, -.04, .07)
    # small things: strake fence, gun fairing
    b.join(r)
    b.join(r.mirror('l'))
    pylon(b, 0, 7.6, 9.9, -1.21, -.98, .06)
    # fin with the fairing below it and the long ridge in front
    up = lambda h, s, t: (t, s, h)
    fle = lambda z: 10.55 + (z - .9) * 1.09
    fte = lambda z: 13.40 + (z - .9) * .40
    fh = lambda z: .73
    R0, R1 = 1.30, 2.80
    full = lambda z: (z, fle(z), fte(z))
    surface(b, [full(.70), full(R0 - .012)], [0, 0], [1, 1], up, .026)
    surface(b, [full(R0 - .012), full(2.0), full(R1 + .012)], [0] * 3, [.73] * 3, up, .026)
    surface(b, [full(R1 + .012), full(3.12), (3.2, fle(3.2) + .08, fte(3.2) - .02)], [0] * 3, [1] * 3, up, .026)
    rud = Part('Rudder', (0, (lambda z: fle(z) + (fte(z) - fle(z)) * .735)(R0), R0))
    surface(rud, [full(R0), full(2.0), full(R1)], [.738] * 3, [1] * 3, up, .026)
    P['Rudder'] = rud
    ridge = []
    for s, w, z in ((8.3, .02, 1.0), (9.0, .07, 1.07), (9.8, .10, 1.17), (10.6, .11, 1.28), (11.2, .09, 1.36), (11.8, .05, 1.32)):
        zb = half(s, True, w * 2.2) - .04
        ridge.append([(w * 2.2, s, zb), (w * 1.1, s, zb + (z - zb) * .55), (w * .35, s, z), (-w * .35, s, z), (-w * 1.1, s, zb + (z - zb) * .55), (-w * 2.2, s, zb)])
    b.loft(ridge, SKIN, True, True)
    tail = []
    for s, w, z0, z1 in ((10.6, .10, .70, 1.05), (11.3, .165, .72, 1.17), (12.3, .18, .74, 1.19), (13.2, .175, .77, 1.17), (13.85, .15, .83, 1.12), (13.95, .11, .88, 1.07)):
        zc, h = (z0 + z1) / 2, (z1 - z0) / 2
        tail.append([(w * math.copysign(abs(math.cos(a))**.7, math.cos(a)), s, zc + h * math.copysign(abs(math.sin(a))**.7, math.sin(a))) for a in (2 * math.pi * k / 10 + .314 for k in range(10))])
    b.loft(tail, SKIN, True, True)
    # canopy frame: a sill along the glass and the bow behind the pilot
    def strip(rows):
        b.loft(rows, SKIN, closed=False)
    cs = [2.50, 2.58, 2.66, 2.75, 2.9, 3.05, 3.25, 3.45, 3.95, 4.45, 4.95, 5.40, 5.85, 6.25]
    for e in (1, -1):
        rows = []
        for s in cs:
            w, top = table(CANOPY, s)
            z = half(s, True, w)
            z2 = half(s, True, w + .05)
            q = [(e * (w + .055), s, z2 - .012), (e * (w + .03), s, z + .012), (e * (w + .006), s, z + .045), (e * (w - .03), s, z + .045)]
            rows.append(q if e < 0 else q[::-1])
        strip([r[::-1] for r in rows])
    zf = half(2.5, True, .03)
    b.loft([[(.115, 2.50, zf - .02), (.09, 2.50, zf + .012), (.066, 2.50, zf + .045), (-.066, 2.50, zf + .045), (-.09, 2.50, zf + .012), (-.115, 2.50, zf - .02)],
            [(.05, 2.42, zf - .03), (.04, 2.42, zf - .02), (.03, 2.42, zf - .014), (-.03, 2.42, zf - .014), (-.04, 2.42, zf - .02), (-.05, 2.42, zf - .03)]], SKIN)
    strip([[(x, 5.08 + .0, z) for x, _, z in canopy_ring(5.08, -.02)], canopy_ring(5.08, .014), canopy_ring(5.17, .014), [(x, 5.17, z) for x, _, z in canopy_ring(5.17, -.02)]])
    # aerials, probes, scoops
    b.spin((0, 0.04, -.05), (0, -.72, -.05), [(0, .030), (.25, .021), (.8, .015), (.82, .009), (1, .006)], STEEL, 8)
    for e in (1, -1):
        b.spin((e * .27, .98, -.02), (e * .40, .94, -.03), [(0, .02), (.6, .014), (1, .006)], STEEL, 6)
    for x in (-.135, -.045, .045, .135):
        plate(b, [(x - .005, 2.16, half(2.16, True, .1) - .02), (x - .005, 2.27, half(2.27, True, .1) - .02), (x - .005, 2.27, half(2.27, True, .1) + .045), (x - .005, 2.22, half(2.22, True, .1) + .045)], (.01, 0, 0), SKIN)
    blade = lambda x, s, z, h, L: plate(b, [(x - .012, s, z), (x - .012, s + L, z), (x - .012, s + L * .95, z + h), (x - .012, s + L * .5, z + h)], (.024, 0, 0), SKIN)
    blade(0, 7.4, .99, .20, .30)
    blade(0, 5.6, -1.08, -.17, .24)
    for e in (1, -1):   # cooling scoops at the root of the fin, fairing of the gun
        b.loft([[(e * .22, 10.0, .88), (e * .36, 10.0, .82), (e * .36, 10.0, .91), (e * .22, 10.0, .98)][::e], [(e * .22, 10.5, .82), (e * .38, 10.5, .74), (e * .37, 10.5, .80), (e * .22, 10.5, .90)][::e]], SKIN, True, True)
    P['Body'] = b

    P['FlaperonR'], P['FlaperonL'] = fr, fr.mirror('FlaperonL')
    st = Part('StabR', (1.20, 12.75, 0))
    d = math.radians(10)
    put = lambda x, s, h: (1.2 + (x - 1.2) * math.cos(d) + h * math.sin(d), s, -(x - 1.2) * math.sin(d) + h * math.cos(d))
    surface(st, [(1.21, 11.68, 13.72), (1.5, 11.93, 13.98), (2.55, 12.82, 13.98), (2.86, 13.10, 13.80)], [0] * 4, [1] * 4, put, .019)
    P['StabR'], P['StabL'] = st, st.mirror('StabL')
    tk = Part('TankR')
    tk.spin((1.95, 6.15, -.78), (1.95, 11.75, -.78), [(0, .012), (.02, .055), (.08, .155), (.17, .25), (.28, .315), (.40, .335), (.60, .335), (.73, .29), (.85, .19), (.95, .08), (1, .012)], SKIN, 14)
    P['TankR'], P['TankL'] = tk, tk.mirror('TankL')

    # ---- glass ----
    g = Part('Glass')
    g.loft([canopy_ring(s, n=14) for s in (2.50, 2.58, 2.75, 3.05, 3.45, 3.95, 4.45, 4.95, 5.40, 5.85, 6.25)][::-1], 0, closed=False)
    hud = [(-.075, 3.22, .69), (.075, 3.22, .69), (.065, 3.31, .90), (-.065, 3.31, .90)]     # sight glass in front of the pilot
    g.add(hud, [(0, 1, 2, 3)], 0)
    g.add([(x, s + .012, z) for x, s, z in hud], [(3, 2, 1, 0)], 0)
    P['Glass'] = g

    # ---- cockpit ----
    c = Part('Cockpit')
    tub = lambda s, w, z0, z1: [(w, s, z1), (w * .9, s, z0), (-w * .9, s, z0), (-w, s, z1)]
    c.loft([tub(3.0, .26, .1, .57), tub(3.6, .30, -.05, .60), tub(4.4, .33, -.05, .62), tub(5.1, .34, 0, .66)], COCKPIT, closed=False)
    c.add(tub(5.1, .34, 0, .66), [(3, 2, 1, 0)], COCKPIT)
    c.add(tub(3.0, .26, .1, .57), [(0, 1, 2, 3)], COCKPIT)
    c.loft([[(x, s, z) for x, z in ((-w, .50), (-w, h * .9 + .05), (-w * .5, h + .05), (w * .5, h + .05), (w, h * .9 + .05), (w, .50))] for s, w, h in ((2.85, .13, .50), (3.10, .26, .61), (3.42, .27, .63))], DARK, True, False)
    c.add([(-.27, 3.42, .2), (.27, 3.42, .2), (.27, 3.42, .62), (.135, 3.42, .68), (-.135, 3.42, .68), (-.27, 3.42, .62)], [(5, 4, 3, 2, 1, 0)], COCKPIT)
    for x in (-.15, .15):
        c.add([(x - .075, 3.428, .36), (x + .075, 3.428, .36), (x + .075, 3.428, .52), (x - .075, 3.428, .52)], [(3, 2, 1, 0)], SCREEN)
    c.add([(-.055, 3.428, .25), (.055, 3.428, .25), (.055, 3.428, .60), (-.055, 3.428, .60)], [(3, 2, 1, 0)], DARK)
    c.box(-.32, -.21, 3.5, 4.6, .2, .42, COCKPIT)
    c.box(.21, .32, 3.5, 4.6, .2, .42, COCKPIT)
    c.box(-.085, .085, 3.12, 3.38, .62, .705, DARK, .8, .05)
    # seat (30 degrees back) and the pilot
    c.add([(x, s, z) for x in (-.2, .2) for s, z in ((4.02, .10), (4.38, .06), (4.72, .86), (4.72, 1.02), (4.88, 1.02), (4.88, .0), (4.02, .0))],
          [tuple(range(7)), tuple(range(13, 6, -1))] + [(i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7) for i in range(7)], DARK)
    c.box(-.11, .11, 4.64, 4.82, .86, 1.10, STRAP, .85)
    c.loft([[(x, s, z) for x, s, z in r] for r in (
        [(-.13, 4.14, .14), (.13, 4.14, .14), (.14, 4.36, .10), (-.14, 4.36, .10)],
        [(-.17, 4.20, .36), (.17, 4.20, .36), (.17, 4.46, .32), (-.17, 4.46, .32)],
        [(-.20, 4.30, .62), (.20, 4.30, .62), (.20, 4.58, .60), (-.20, 4.58, .60)],
        [(-.09, 4.42, .76), (.09, 4.42, .76), (.09, 4.60, .74), (-.09, 4.60, .74)])], SUIT, True, True)
    c.box(-.105, .105, 4.265, 4.40, .36, .58, STRAP, .9)
    for e in (1, -1):
        c.tube((e * .19, 4.44, .60), (e * .25, 4.18, .40), .065, .05, SUIT, 7)
        c.tube((e * .25, 4.18, .40), (e * .22, 3.88, .46), .05, .038, SUIT, 7)
        c.ball((e * .22, 3.84, .47), (.045, .055, .045), DARK, 6, 3)
        c.tube((e * .09, 4.25, .20), (e * .10, 3.78, .34), .085, .065, SUIT, 7)
        c.tube((e * .10, 3.78, .34), (e * .09, 3.5, .10), .06, .05, SUIT, 7)
    c.ball((0, 4.50, .965), (.13, .155, .15), HELMET, 12, 7)
    c.ball((0, 4.458, .985), (.123, .14, .09), VISOR, 12, 5)
    c.spin((0, 4.40, .87), (0, 4.31, .80), [(0, .062), (.6, .05), (1, .03)], DARK, 8)
    c.tube((.0, 4.33, .80), (.10, 4.27, .56), .016, .016, DARK, 5, False)
    P['Cockpit'] = c

    # ---- engine nozzle: 14 petals, the piece is made narrower or wider as a whole ----
    z = Part('Nozzle', (0, 13.0, 0))
    N = 24
    def noz(s, r, saw=0.0, ph=0.0, k=0.0):
        return [((r + (k if i % 2 else 0)) * math.cos(a), s + (saw if i % 2 else 0), (r + (k if i % 2 else 0)) * math.sin(a)) for i, a in ((i, 2 * math.pi * i / N) for i in range(N))]
    z.loft([noz(12.97, .628), noz(13.10, .645), noz(13.12, .625), noz(13.42, .625), noz(13.44, .610, k=.012), noz(13.85, .575, k=.014), noz(14.28, .500, .035, k=.012)], METAL)
    z.loft([noz(14.28, .500, .035, k=.012), noz(14.27, .478, .03), noz(13.75, .545), noz(13.25, .50)], HOT)
    z.loft([noz(13.25, .50), noz(13.22, .30), noz(13.05, .10)], HOT, False, True)
    z.loft([noz(13.42, .40), noz(13.38, .37), noz(13.38, .43), noz(13.42, .40)], STEEL)
    P['Nozzle'] = z

    # ---- rockets ----
    for i, (x, s, zz, L, r, kind) in enumerate(((4.735, 8.45, 0, 2.95, .078, 'heat'), (-4.735, 8.45, 0, 2.95, .078, 'heat'),
                                                (3.30, 7.95, -.475, 3.4, .098, 'radar'), (-3.30, 7.95, -.475, 3.4, .098, 'radar'), (0, 7.1, -1.325, 3.4, .098, 'radar')), 1):
        p = Part(f'Rocket{i}', (x, s + L / 2, zz))
        missile(p, x, s, zz, L, r, kind)
        P[p.name] = p

    # ---- landing gear ----
    G = -1.95
    ng = Part('GearNose', (0, 5.15, -1.0))
    wheel(ng, (0, 5.05, G + .235), .235, .15)
    ng.tube((0, 5.15, -.98), (0, 5.10, -1.38), .052, .048, WHITE, 10)
    ng.tube((0, 5.10, -1.36), (0, 5.08, -1.52), .034, .034, STEEL, 8)
    ng.box(-.115, .115, 5.02, 5.13, -1.54, -1.48, WHITE)
    for e in (1, -1):
        ng.box(e * .1 - .014, e * .1 + .014, 5.02, 5.10, -1.76, -1.48, WHITE)
        ng.tube((e * .13, 5.72, -1.05), (e * .04, 5.13, -1.32), .02, .02, WHITE, 6)
        ng.spin((e * .11, 5.02, -1.30), (e * .11, 5.09, -1.30), [(0, .052), (1, .035)], LIGHT, 10)
    ng.tube((-.11, 5.07, -1.30), (.11, 5.07, -1.30), .012, .012, WHITE, 5)
    ng.add([(-.02, 5.14, -1.30), (.02, 5.14, -1.30), (.02, 5.27, -1.40), (-.02, 5.27, -1.40), (-.02, 5.11, -1.50), (.02, 5.11, -1.50)], [(0, 1, 2, 3), (3, 2, 5, 4), (3, 2, 1, 0), (4, 5, 2, 3)], STEEL)
    P['GearNose'] = ng
    mg = Part('GearMainR', (.62, 9.05, -.88))
    wheel(mg, (1.17, 9.25, G + .335), .335, .22)
    mg.tube((.60, 9.02, -.88), (1.02, 9.20, -1.55), .062, .052, WHITE, 10)
    mg.tube((.98, 9.22, -1.52), (1.12, 9.25, G + .335), .05, .05, STEEL, 8)
    mg.tube((.30, 9.10, -1.0), (.98, 9.19, -1.49), .03, .03, WHITE, 7)
    mg.tube((.55, 8.30, -.98), (.96, 9.14, -1.47), .034, .028, WHITE, 7)
    mg.tube((.72, 9.02, -1.02), (1.0, 9.26, -1.48), .016, .016, STEEL, 5)
    mg.spin((.99, 9.25, G + .335), (1.06, 9.25, G + .335), [(0, .12), (1, .16)], STEEL, 12)
    P['GearMainR'], P['GearMainL'] = mg, mg.mirror('GearMainL')
    # doors, painted like the airframe; open position
    dn = Part('DoorNose', (.17, 5.5, -1.09))
    plate(dn, [(.17, 5.12, -1.085), (.17, 6.0, -1.09), (.235, 6.0, -1.42), (.235, 5.18, -1.42)], (.022, 0, 0), SKIN)
    P['DoorNose'] = dn
    dm = Part('DoorMainR', (.80, 9.0, -.72))
    # two halves: bent like the belly
    for a0, a1 in ((0, 1),):
        plate(dm, [(.84, 8.25, -.72), (.84, 9.85, -.70), (1.10, 9.85, -1.02), (1.10, 8.25, -1.06)], (.02, 0, .018), SKIN)
        plate(dm, [(1.10, 8.25, -1.06), (1.10, 9.85, -1.02), (1.22, 9.78, -1.30), (1.22, 8.35, -1.34)], (.02, 0, .012), SKIN)
    P['DoorMainR'], P['DoorMainL'] = dm, dm.mirror('DoorMainL')
    # dark wells: seen only while the gear is out
    w = Part('GearWells')
    def well(x0, x1, s0, s1, e=1):
        q = []
        for s in (s0, (s0 + s1) / 2, s1):
            q.append([(x, s, min(half(s, False, abs(x)), duct_z(s, abs(x))) - .006) for x in (x0, (x0 + x1) / 2, x1)])
        w.loft(q[::-1], DARK, closed=False)
    def duct_z(s, x):
        rows = [(4.2, .80, -.335, -1.09), (4.9, .82, -.33, -1.10), (5.8, .84, -.28, -1.105), (6.8, .85, -.16, -1.095), (7.8, .84, -.06, -1.07), (8.8, .80, -.06, -1.035), (9.6, .70, -.06, -.96), (9.61, .01, 0, 0)]
        ww, sd, zb = table(rows, s)
        if x >= ww:
            return 0
        a = math.acos(min(1, (x / ww)**(1 / .72)))
        return sd - (sd - zb) * math.sin(a)**.72
    well(-.16, .16, 5.12, 6.0)
    well(.28, .78, 8.25, 9.55)
    well(-.78, -.28, 8.25, 9.55)
    P['GearWells'] = w
    return P
