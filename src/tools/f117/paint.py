"""Paints the F-117.   python3 paint.py <out dir> <surface|detail|black>   needs maps_*.npz from bake.py
The only jet of the game that is not grey: matt black radar coating. The brushes are those of the F-16; signs are the game's own (marks.py)."""
import sys, os, math, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import geo
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks
Sheet, col, mix, step, H = p18.Sheet, p18.col, p18.mix, p18.step, p18.H
OUT = sys.argv[1]
NUMBER = '117'
HINGE = lambda x: 12.60 + 1.444 * (x - 3.0)
TE = lambda x: np.where(x < geo.KNEE, 13.67 + 1.124 * (x - 2.65), 17.30 - 1.04 * (x - geo.KNEE))
saw = lambda v, p, h: h * (np.abs((v / p) % 1 - .5) * 2 - .5)       # teeth of the joints, so the radar does not see them
TX = lambda s: np.interp(s, [4.58, 8.70, 11.35, 14.20], [0, 1.12, 1.80, 2.42])      # edge of the flat back


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        self.bay = self.pm == geo.BAY; self.grid = self.pm == 1; self.steel = self.pm == 3; self.dark = np.isin(self.pm, (5, 9))
        self.skin = self.pm == 0
        sn, cs = math.sin(geo.CANT), math.cos(geo.CANT)
        self.h = (ax - geo.FX) * sn + (z - geo.FZ) * cs; t = (ax - geo.FX) * cs - (z - geo.FZ) * sn
        self.rud = self.of('Rudder')
        self.fin = self.rud | (self.of('Wings') & (np.abs(t) < .10) & (self.h > -.6) & (s > 12.9) & (np.abs(self.nx) > .4))
        self.flap = self.of('Flaperon', 'Aileron'); self.wing = self.flap | (self.of('Wings') & (ax > 2.6) & (s > 6) & ~self.fin)
        self.bdoor = self.of('Bay') & ~self.bay; self.door = self.of('Door')
        self.fus = self.of('Body') & self.skin; self.up = self.nz > .2; self.down = self.nz < -.2
        self.back = self.fus & self.up & (ax < TX(s) + .01) & (s > 4.58); self.flank = self.fus & self.up & ~self.back & (s > 2.3); self.belly = (self.fus | self.bdoor) & self.down
        self.stab = np.zeros(len(x), bool)
        self.lines()

    def lines(self):
        x, s, z, ax, h = self.x, self.s, self.z, self.ax, self.h; n = len(x)
        L = np.zeros(n, np.float32); E = L.copy(); w = .0060; self.D = L.copy(); self.C = L.copy()
        def add(d, m, k=1.0):
            nonlocal L, E
            a = np.abs(d)
            L = np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k); E = np.maximum(E, (1 - step(w * .6, w * 2.6, np.abs(a - w * 2.6))) * m * k)
            self.D = np.maximum(self.D, np.exp(-a / .05) * m * k)
        def rect(a, b, a0, a1, b0, b1, m, k=.95, teeth=0., skew=0.):
            """hatch with cut corners; teeth = its front and back edge are pointed"""
            c = (b - (b0 + b1) / 2) / ((b1 - b0) / 2); a = a - skew * c; r = .02
            a = a + teeth * np.clip(np.abs(c), 0, 1.2) * np.where(a > (a0 + a1) / 2, 1, -1)
            qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r; near = m & (np.abs(d) < .08)
            add(np.where(near, d, 9), near, k)
            q = np.hypot(d + .026, ((np.where(qx > qy, b, a) / .075) % 1 - .5) * .075); self.C = np.maximum(self.C, (1 - step(.005, .009, q)) * near)
        B, F, U = self.back, self.flank, self.belly
        # flat back: toothed joints across, two along
        for q, p in ((7.35, .56), (9.35, .60), (11.35, .60), (13.05, .60)): add(s - q - saw(ax, p, .20), B, 1)
        for q in (.55, 1.25): add(ax - q - saw(s, 1.0, .0), B & (s > (7.4 if q < 1 else 9.4)) & (s < 13.0), .8)
        add(ax - TX(s) + .10, B & (s > 7.4), .7)
        rect(s, x, 7.75, 8.45, -.24, .24, B, 1, .10)                                  # refuelling mouth
        for a0, a1, b0, b1 in ((9.95, 10.45, .75, 1.08), (11.85, 12.35, .72, 1.08), (12.2, 12.65, 1.45, 1.78), (13.45, 13.85, 1.45, 1.85)): rect(s, ax, a0, a1, b0, b1, B, .95, .08)
        # cabin: toothed joint of the hood, it opens as a whole
        hood = (self.fus & self.up & (s > 3.0) & (s < 5.9)); add(s - 5.62 - saw(np.where(ax < TX(s), ax, z), .28, .11), hood & (z > .98 + .2 * (s - 3.5)), 1)
        ln = lambda a, b, u, v: ((u - a[0]) * (b[1] - a[1]) - (v - a[1]) * (b[0] - a[0])) / math.hypot(b[0] - a[0], b[1] - a[1])      # distance to a line
        low = ln((3.47, .88), (6.95, 1.649), s, z); add(low + .035 + saw(s, .20, .045), hood & (s > 3.42) & (s < 5.66), 1)
        # sides
        for q in (2.98, 6.55, 7.72, 9.25, 10.75, 12.25): add(s - q - .30 * (z - .5) - saw(z, .30, .12), F & (z < (.76 if q == 6.55 else .82 if q < 6 else 9)), .9)
        add(z - .42 - .02 * (s - 7) - saw(s, .6, .04), F & (s > 6.55) & (s < 13.2), .8)
        for a0, a1, b0, b1 in ((4.30, 4.72, .70, .88), (6.90, 7.35, .50, .70), (11.15, 11.65, .47, .68), (12.55, 12.9, .30, .44), (8.05, 8.45, .55, .78)): rect(s, z, a0, a1, b0, b1, F, .95, .05)
        for a0, a1 in ((5.98, 6.40), (6.50, 6.92)): rect(s, z, a0, a1, .80, 1.03, F & (z > .76), 1, .0, .12)           # doors that give more air on the ground
        q = np.array([[p[1], p[2]] for p in geo.INT]); e = np.full(n, -9., np.float32)
        for a, b in zip(q, np.roll(q, -1, 0)): e = np.maximum(e, -ln(a, b, s, z))
        e2 = np.maximum.reduce([ln(a, b, s, z) for a, b in zip(q, np.roll(q, -1, 0))]); ins = np.minimum(np.abs(e - .07), np.abs(e2 - .07)); self.around = np.minimum(np.where(e > -.001, e, 9), np.where(e2 > -.001, e2, 9)); add(np.where((e < .2) & (e2 > -9), ins, 9), F & (s > 4.0) & (s < 6.6) & (z < .95), .9)
        # nose
        for q in (1.15, 1.95): add(s - q - saw(ax, .22, .10), self.fus & (s < 2.6), .8)
        # belly: chevrons, the toothed frame of the bays, wells
        for q in (2.2, 5.35): add(s - q - .8 * ax * (q > 5), U & ~self.bdoor, .9)
        for q in (11.5, 12.35, 13.2): add(s - q + .95 * (ax - .87), U & (ax > .87) & ~self.bdoor, .9)
        for q in (6.0, 7.0): add(s - q - 1.05 * (ax - .0), U & (ax > .95) & (s < 9.4) & ~self.bdoor, .9)
        add(s - 11.95 - saw(ax, .5, .16), U & (ax < 1.95), 1); add(x, U & (s > 11.4) & (s < 16.8), .8); add(ax - .87, U & (s > 11.3) & (s < 14.9), .8); add(ax - 1.93 , U & (s > 10.7) & (s < 14.4), .8)
        rect(s, x, geo.MAIN[0] - .10, geo.MAIN[1] + .10, -.98, .98, U & ~self.bdoor, 1, .10)
        for q in np.linspace(geo.MAIN[0], geo.MAIN[1], 5)[1:-1]: add(s - q, self.bdoor, .45)
        rect(s, x, 2.90, 4.90, -.30, .30, U, 1, .12); add(x, U & (s > 2.9) & (s < 4.9), 1)
        rect(s, ax, 8.42, 10.62, 1.95, 2.43, U, 1, .12)
        for a0, a1, b0, b1 in ((12.4, 12.8, 1.15, 1.7), (13.1, 13.6, .35, .75), (13.6, 14.1, 1.15, 1.75), (14.5, 14.9, .3, .7), (5.6, 5.95, .1, .45), (7.4, 7.9, 1.15, 1.5), (8.9, 9.5, 1.15, 1.6), (10.1, 10.6, 1.15, 1.6), (1.6, 2.0, .1, .35)): rect(s, ax, a0, a1, b0, b1, U & ~self.bdoor, .9, .07)
        # edge of the body and wings: own strip of coating, cut across
        le = geo.LE(ax); c, sl = math.cos(math.atan(geo.SW)), math.sin(math.atan(geo.SW)); d = (s - le) * c; t = ax * c + s * sl       # d = square to the edge, t = along it
        self.rim = d; W = self.wing & (np.abs(self.nz) > .5)
        band = (W | U) & (s > 1.2); add(d - .20 - saw(t, .55, .035), band, .9); add(((t / 1.45) % 1 - .5) * 1.45, band & (d < .20), .9)
        hg = HINGE(ax); wf = W & ~self.flap
        for k in (.36, .62): add(s - le - (hg - le) * k, wf & (ax < 5.7) & (d > .2), .8)
        for q in (3.55, 4.25, 5.0): add(s - hg + .72 * (ax - q) * 0 + 1.0 * (ax - q), wf & (d > .2), .85)
        add(s - hg + .16 + saw(ax, .5, .05), wf & (ax < 5.75), .8); add(ax - 5.71, wf & (d > .2), .9); add(TE(ax) - s - .13 - saw(ax, .45, .05), self.flap & W, .7)
        for a0, a1, b0, b1 in ((10.6, 11.1, 3.15, 3.5), (12.4, 12.85, 3.7, 4.05), (13.9, 14.3, 4.45, 4.8), (15.2, 15.5, 5.1, 5.45)): rect(s, ax, a0, a1, b0, b1, wf, .9, .06, .15)
        # fins
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin; cf = math.cos(math.atan(2.23)); self.frim = np.minimum((s - fl) * cf, (ft - s) * .68)
        add((s - fl) * cf - .13 - saw(h, .30, .03), V, .8); add((ft - s) * .68 - .12 - saw(h, .30, .03), V, .8)
        for q in (.36, .80, 1.24, 1.66): add(h - q - saw(s, .55, .05 if q == .36 else 0), V & (self.frim > .12), 1 if q == .36 else .75)
        add(s - fl - (ft - fl) * .45, V & (h > .36) & (h < 1.66), .7); rect(s, h, 16.35, 16.85, .46, .70, V, .9, .05)
        self.L, self.E = L * self.skin, E * self.skin; self.C = self.C * self.skin; self.D = self.D * self.skin; self.R = self.C * 0
        q = np.digitize(s - saw(ax, .60, .20) * B, (7.35, 9.35, 11.35, 13.05)) * 7 * B + (np.round(self.nx * 14).astype(int) * 31 + np.round(self.ny * 14).astype(int) * 57) * ~self.wing + self.wing * np.digitize(s - HINGE(ax) + ax, (3.55, 4.25, 5.0)) * 31 + (d < .20) * 211 + self.ob * 977 + (x > 0) * 5
        self.tone = H[(q * 7919) & 65535]
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.2, 4, 11), self.fbm(.55, 3, 3)
        self.streak = self.fbm(9, 3, 5, ks=.55); self.warp = self.fbm(1.1, 4, 23); self.grain = self.fbm(38, 2, 31); self.long = self.fbm(3.2, 4, 41, ks=.35, kz=3.2)
        # small dark openings: vents behind the cabin
        o = np.zeros(n, bool)
        for sc, xc, r in ((12.85, .33, .13), (9.0, .85, .11)): o |= B & (np.abs(s - sc) + np.abs(ax - xc) < r)
        self.hole = o

    def finish(self, c, wear=1.0):
        s, ax = self.s, self.ax
        c = c * (1 + .20 * (self.tone - .5))[:, None]
        c = c * (1 + wear * (.16 * (self.mid - .5) + .14 * (self.streak - .5) + .14 * (self.long - .5) + .12 * (self.fine - .5) + .10 * (self.grain - .5)))[:, None]
        c = mix(c, col('3a3c3e'), wear * .22 * step(.54, .74, self.big) * self.up)                    # the black fades in the sun
        c = mix(c, col('2e2d2a'), wear * .22 * step(.55, .75, self.streak) * (self.nz > .2))             # dust
        c = mix(c, col('14100d'), .55 * step(13.0, 14.6, s + .6 * (self.streak - .5)) * self.back)            # heat in front of the slot
        c = mix(c, col('4d463d'), .30 * step(13.6, 14.6, s) * self.back * step(.5, .7, self.streak))
        c = mix(c, col('101112'), .40 * step(.52, .74, self.streak) * self.belly * step(10.5, 13, s))
        c = c * (1 - .28 * self.D * (.4 + .6 * step(.4, .7, self.mid)))[:, None]
        c = mix(c, col('43474a'), .38 * self.E)                                                       # filler beside the joints is lighter
        c = c * (1 - .72 * self.L - .5 * self.C * (1 - self.L))[:, None]
        c = mix(c, col('4d5154'), wear * .50 * self.edge * self.skin * (.45 + .55 * step(.38, .62, self.fine)))         # rubbed edges of the facets
        return mix(c, col('6a6f73'), wear * .25 * self.chips() * self.skin)

    def surface(self):
        ch = self.chips() * self.skin; g = self.cells()
        h = -.0030 * self.L + .0006 * self.E - .0010 * self.C + self.skin * .0007 * (self.fbm(2.6, 2, 71) - .5) + .0004 * (self.fine - .5) + .0005 * (self.tone - .5) - .0005 * ch - .010 * g * self.grid
        self.relief(h, f'{OUT}/paint_normal.png')
        q = .62 + .06 * (self.mid - .5) + .08 * (self.streak - .5) + .10 * (self.fine - .5) + .10 * (self.tone - .5) + .10 * self.D + .10 * self.L
        q = np.where(self.steel, .38, q); q = np.where(self.bay, .55, q); q = np.where(self.grid, .8, q); q = np.where(self.pm == 9, .08, q); q = q * (1 - ch) + .42 * ch
        self.save(np.clip(q, .08, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .8, ch * .35), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def cells(self):
        """1 inside a cell of the intake grid, 0 on its bars"""
        a, b, _, d = (np.array(p) for p in geo.INT); u = (b - a) / np.linalg.norm(b - a); v = d - a; v = v / np.linalg.norm(v)
        P = np.stack([self.ax, self.s, self.z], 1) - a; k = u @ v; pu, pv = P @ u, P @ v; q = 1 - k * k; U, V = (pu - k * pv) / q, (pv - k * pu) / q
        c = lambda t, p: step(.14, .24, .5 - np.abs((t / p) % 1 - .5))
        return c(U, .052) * c(V, .036)

    def shade(self, c):
        a = np.clip(self.ao, 0, 1); f = (.55 + .45 * a**.85)[:, None]; st = self.streak
        put = lambda c, m, v: np.where(m[:, None], v, c)
        c = c * f; c = put(c, self.hole, col('08090a')[None])
        g = self.cells(); c = put(c, self.grid, (col('2b2d2f')[None] * (1 + .5 * (self.fine - .5))[:, None] * (1 - g)[:, None] + col('050606')[None] * g[:, None]))
        c = put(c, self.steel, col('55585c')[None] * f); c = put(c, self.pm == 5, col('0c0d0e')[None]); c = put(c, self.pm == 9, col('2a160a')[None])
        c = put(c, self.bay, col('c4cbc3')[None] * (1 + .16 * (st - .5) + .14 * (self.fine - .5) - .25 * step(.56, .72, self.mid))[:, None] * (.75 + .25 * a)[:, None])
        return np.clip(c, 0, 1)

    def signs(self, c, ink, number=NUMBER):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax; right = x > 0
        def on_side(sc, zc, w, img, color, where, k=1.0, up=None, tilt=0.):
            hh = w * img.shape[0] / img.shape[1]; u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - ((z if up is None else up) - zc - tilt * (s - sc)) / hh, k)
        F = self.fin & (self.nx * np.sign(x) > 0); n = marks.text(number, 120); red = 'a83a30'; K = self.flank
        # outer sides of the fins: number and the chequered tip
        c = on_side(17.42, 1.06, .92, n, ink, F, .92, h); c = on_side(17.05, .60, .56, marks.text('SF ' + number, 70), ink, F, .85, h)
        lo, hi = 1.74, 1.98; fl, ft = geo.FLE(h), geo.FTE(h); m = self.fin & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col('9ba0a4'), np.full(len(x), .85)), c)
        c = self.decal(c, marks.checks(9, 2, 24), '1b1d1f', self.fin, np.clip((s - fl) / np.maximum(ft - fl, .2), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        c = on_side(10.0, .56, .72, r, ink, K, .85); c = on_side(3.58, .46, .42, n, ink, K, .9)
        wn = marks.text(number, 120)
        for where, f, w in ((self.wing & self.up & ~self.flap, 1, 1.05), (self.wing & self.down & ~self.flap, -1, 1.0)):
            for xc in (-4.95, 4.95): c = self.decal(c, r, ink, where, .5 + (x - xc) / w * f, .5 + (s - 14.05) / (w * r.shape[0] / r.shape[1]), .85)
        t = marks.triangle(); T = lambda q, k=50: marks.text(q, k)
        c = on_side(4.02, .66, .13, t, red, K, .95); c = on_side(4.02, .56, .24, T('DANGER'), red, K, .9)
        c = on_side(4.02, .49, .26, T('AIR INTAKE'), red, K, .9); c = on_side(6.95, .38, .30, T('DANGER'), red, K, .9)
        for q, zz in ((4.5, .655), (8.25, .50), (11.4, .43)): c = on_side(q, zz, .15, T('SERVICE', 40), ink, K, .5)
        # white-grey marks around the refuelling mouth
        for e in (1, -1):
            m = self.back & (np.abs(np.abs(x) - .32) < .016) & (np.abs(s - 8.1) < .42) & (x * e > 0); c = np.where(m[:, None], col('a3a8ac')[None], c)
        c = self.decal(c, T('REFUEL'), ink, self.back, .5 + x / .34, .5 + (s - 8.68) / .075, .7)
        for e in (1, -1):
            for xc in (3.4, 4.7): c = self.decal(c, T('NO STEP'), ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .34, .5 + (s - HINGE(xc) - .16) / .062, .55)
            c = self.decal(c, T('NO STEP'), ink, self.back, .5 + (x - .95 * e) / .34, .5 + (s - 13.0) / .062, .55)
            c = self.decal(c, T('WEAPON BAY'), red, self.bdoor, .5 - (x - .47 * e) / .42, .5 + (s - geo.MAIN[0] - .45) / .062, .9); c = self.decal(c, T('KEEP CLEAR'), red, self.bdoor, .5 - (x - .47 * e) / .42, .5 + (s - geo.MAIN[1] + .45) / .062, .9)
        # formation lights and lamps
        glow = col('a9ad86')[None]
        for m in (K & (np.abs(s - 11.75) < .22) & (np.abs(z - .33) < .028), self.wing & self.up & (np.abs(ax - 5.45) < .03) & (np.abs(s - 14.6) < .2), F & (np.abs(h - 1.52) < .028) & (np.abs(s - fl - .75) < .2)): c = np.where(m[:, None], glow, c)
        tip = self.of('Wings') & (ax > 6.42) & (self.rim < .10)
        c = np.where((tip & (x < 0))[:, None], col('c81e1e')[None], c); return np.where((tip & (x > 0))[:, None], col('17a34a')[None], c)


def skin(J, name):
    if name != 'black': raise SystemExit('the skins of the shop are not made for this jet yet')
    n = len(J.x); solid = lambda h: np.tile(col(h), (n, 1))
    a, b = J.blobs((.50, .60), sh=3, k=.62)
    c = mix(solid('202225'), col('191b1d'), a); c = mix(c, col('141517'), b * .8)
    c = mix(c, col('292c2f'), .8 * ((J.wing | J.belly) & (J.rim < .20))); c = mix(c, col('292c2f'), .7 * (J.fin & (J.frim < .125)))      # own coating of the edges
    e = J.flank & (J.around < .07); c = mix(c, col('2f3235'), .8 * e)
    return J.shade(J.finish(J.signs(c.astype(np.float32), '9ca2a7')))


def detail():
    D = Sheet('Detail'); n = len(D.x)
    base = {1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '3d4448', 7: '5f7358', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16120f', 12: '6a635b', 13: '7a7e82', 14: 'd6d9da', 15: 'fff4d8', 16: '8a7f5e', 17: '4f5a48', 18: 'c9a227', 19: 'c4cbc3', 20: '6e6459'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2); ax = np.abs(D.x)
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    # slot of the exhaust: tiles on the lower lip, soot inside
    duct = D.of('Duct'); u, v = (D.s - ax) / math.sqrt(2), (D.s + ax) / math.sqrt(2); tl = duct & (D.pm == 20)
    ln = np.maximum(1 - step(.004, .011, np.abs((u / .165) % 1 - .5) * .165), 1 - step(.004, .010, np.abs(v - 11.93))) * tl
    k = np.floor(u / .165 + .5).astype(int) * 37 + (v > 11.93) * 101; c = c * (1 + .30 * (H[k & 65535] - .5) * tl)[:, None]
    c = mix(c, col('4b3a4f'), .35 * tl * step(.45, .7, st)); c = mix(c, col('8a6a45'), .35 * tl * step(.5, .72, f)); c = mix(c, col('1d1916'), tl * .55 * (1 - step(11.72, 12.0, v))); c = c * (1 - .7 * ln)[:, None]
    c = mix(c, col('3b2c22'), duct * (D.pm == 11) * step(13.3, 15.8, D.s + .8 * (1 - ax / 2.4)) * .5)
    for i, (_, s0, _, L, _, kind) in enumerate(geo.ROCKETS, 1):
        r = D.of(f'Rocket{i}'); q = (D.s - s0) / L; w = r & (D.pm == 2)
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (q > u0) * (q < u1) * 1.)
        for u0 in (.055, .17, .30, .52, .84): c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(q - u0))) * w)[:, None]
    bm = D.of('Bomb'); q = D.s - geo.BOMBS[0][1]
    for u0 in (.86, 1.3, 2.3, 2.95): c = c * (1 - .45 * (1 - step(.004, .009, np.abs(q - u0))) * bm)[:, None]
    c = mix(c, col('6d7466'), bm * (D.pm == 17) * step(.45, .65, st) * .45); c = mix(c, col('8b8f8a'), bm * D.edge * .4)
    sc = D.pm == 10; g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(ax - .17, D.z - .45 - geo.CREW[1]) - .045) < .005) * 1.)
    ck = D.pm == 6; bx = (np.abs((D.s * 22) % 1 - .5) < .2) & (np.abs((D.x * 30) % 1 - .5) < .22) & (D.nz > .7) & (ax > .2)
    c = mix(c, col('a9afb4'), ck * bx * (H[(np.floor(D.s * 22).astype(int) * 31 + np.floor(D.x * 30).astype(int) * 17) & 65535] > .45) * .75)
    ty = D.pm == 4; c = mix(c, col('4a4640'), ty * step(.5, .7, f) * .3); c = mix(c, col('3a3632'), np.isin(D.pm, (2, 3, 14)) * D.of('Gear') * step(.5, .72, st) * .45)
    by = D.pm == geo.BAY; c = mix(c, col('5a5a52'), by * step(.52, .75, st) * .45); c = mix(c, col('b5382e'), by * (np.abs(D.z + .37) < .012) * (np.abs(D.nx) > .8) * .6)
    c = c * (1 + .25 * D.edge * np.isin(D.pm, (2, 3, 6, 5, 14, 19)))[:, None]; lamp = D.pm == 15
    c2 = c * (.38 + .62 * np.clip(D.ao, 0, 1)**.85)[:, None]; c2[lamp] = c[lamp]; D.save(c2, f'{OUT}/detail.png')
    rough = {1: .6, 2: .42, 3: .32, 4: .88, 5: .62, 6: .6, 7: .9, 8: .28, 9: .08, 10: .15, 11: .85, 12: .45, 13: .38, 14: .5, 15: .12, 16: .85, 17: .62, 18: .55, 19: .55, 20: .62}
    v = np.full(n, .5, np.float32)
    for k, r in rough.items(): v[D.pm == k] = r
    D.save(np.clip(v + .28 * (st - .5) + .22 * (f - .5), .05, .95).astype(np.float32), f'{OUT}/detail_rough.png')
    metal = np.isin(D.pm, (3, 12, 13)).astype(np.float32); D.save((metal * (1 - (D.pm == 3) * step(.5, .72, st) * .5)).astype(np.float32), f'{OUT}/detail_metal.png')
    tread = (np.abs((ax * 34) % 1 - .5) < .10) & ty & (np.abs(D.nx) < .5)
    D.relief(.0010 * (f - .5) + .0004 * (D.fbm(30, 2, 9) - .5) - .0030 * ln - .004 * tread + (D.pm == 7) * .010 * (D.fbm(9, 3, 77) - .5), f'{OUT}/detail_normal.png')


if __name__ == '__main__':
    names = sys.argv[2:]
    if 'detail' in names: detail(); names.remove('detail')
    if names:
        J = Jet()
        if 'surface' in names: J.surface(); names.remove('surface')
        for k in names: J.save(skin(J, k), f'{OUT}/skin_{k}.png'); print(k, flush=True)
