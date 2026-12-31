"""Paints the Typhoon.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the Typhoon, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]
EX, EZ = geo.EX, geo.EZ
NOSE = p18.NOSE = 2.0
FR = (2.0, 2.62, 3.25, 3.90, 4.55, 5.20, 5.95, 6.75, 7.55, 8.35, 9.15, 9.95, 10.75, 11.55, 12.35, 13.05, 13.65)
RIBS = (1.75, 2.30, 2.85, 3.40, 3.95, 4.50)
BAYS = tuple((s, s + L, x) for x, s, _, L, _, _ in geo.ROCKETS[2:])        # where the big rockets lie at the belly


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.stab, self.flap, self.rud, self.tank, self.door = self.of('Stab'), self.of('Flaperon', 'Aileron'), self.of('Rudder'), self.of('Tank'), self.of('Door')
        self.h = z.copy()                    # height along the fin
        foot = np.interp(s, [11.1, 12.0, 12.6, 13.3, 13.9, 14.4, 14.72], [1.26, 1.245, 1.21, 1.155, 1.085, 1.005, .905])
        self.fin = self.rud | (body & (ax < .13) & (s > 11.7) & (z > foot + .004))
        wz = geo.WZ(ax); X = np.interp(s, [q[0] for q in geo.ROOT], [q[1] for q in geo.ROOT]); X = np.where((s < 5.25) | (s > 13.62), 1.0, X)
        self.pyl = body & (ax > 2.2) & (ax < 4.4) & (s > 7.8) & (s < 12.0) & (z < wz - .17)
        self.pod = body & (ax > 5.08) & (s > 10.7)
        self.wing = self.flap | (body & (ax > X + .012) & (s > 5.6) & (s < 13.3) & (z > wz - .20) & (z < wz + .22) & ~self.pyl & ~self.pod)
        self.fus = body & ~self.wing & ~self.fin & ~self.pyl & ~self.pod
        self.trunk = self.fus & (s > 4.3) & (z < .27)                                    # intake, belly, engines, roots of the wings
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.hot = self.fus & (s > 13.72) & (np.hypot(ax - EX, z - EZ) < .465)            # bare metal in front of the nozzles
        self.bay = sum(np.exp(-(np.maximum(np.abs(ax - m) - .10, 0) / .025)**2) * step(a - .1, a + .4, s) * (1 - step(b - .15, b, s)) for a, b, m in BAYS) * (self.fus & self.down & (z < -.2))
        self.lines()

    def lines(self):
        x, s, z, ax, h = self.x, self.s, self.z, self.ax, self.h
        L = np.zeros(len(x), np.float32); E = L.copy(); R = L.copy()
        w = .0070; self.D = L.copy(); self.C = L.copy(); self.grille = L.copy()
        def add(d, m, k=1.0, rivets=None):
            nonlocal L, E, R
            a = np.abs(d)
            L = np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k)
            E = np.maximum(E, (1 - step(w * .6, w * 1.8, np.abs(d - w * 2.2))) * m * k)
            self.D = np.maximum(self.D, np.exp(-a / .038) * m * k)
            if rivets is not None:
                q = np.minimum(np.hypot(a - .034, ((rivets / .052) % 1 - .5) * .052), 9)
                R = np.maximum(R, (1 - step(.0045, .009, q)) * m)
        def rect(a, b, a0, a1, b0, b1, m, k=.95):
            r = .03; qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
            near = m & (np.abs(d) < .08)
            add(np.where(near, d, 9), near, k)
            along = np.where(qx > qy, b, a)
            q = np.hypot(d + .024, ((along / .06) % 1 - .5) * .06)
            self.C = np.maximum(self.C, (1 - step(.0055, .010, q)) * near)
        def grille(a, b, a0, a1, b0, b1, m, n):
            """slots for the air"""
            t = (a - a0) / (a1 - a0); q = m & (t > 0) & (t < 1) & (b > b0) & (b < b1)
            self.grille = np.maximum(self.grille, q * step(.12, .30, np.abs((t * n) % 1 - .5)) * 1.)
            rect(a, b, a0 - .05, a1 + .05, b0 - .05, b1 + .05, m)
        F = self.fus; along = np.abs(self.ny) < .85
        girth = np.where(self.side, z, x)
        S, U, B = F & self.side, F & self.up, F & self.down
        N, X = S & ~self.trunk, S & self.trunk
        cw = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        hood = (s > 2.15) & (s < 6.06) & (ax < cw + .06) & (z > 1.15); self.hood = hood
        for q in FR: add(s - q, F & along & ~hood, 1, girth)
        add(s - geo.BOW + .012, hood, .8, girth)
        # front fuselage: joint along the side, doors of the electronics, step at the canopy
        add(z - .70, N & (s > NOSE) & (s < 6.2), 1, s); add(z - 1.13 + .02 * (s - 2), N & (s > NOSE) & (s < 6.0) & ~hood, .9, s)
        add(ax - .24, B & (s > NOSE) & (s < 4.6), 1, s)
        add(z - .86, N & (s > 6.0) & (s < 13.0), 1, s); add(z - .52, N & (s > 5.4) & (s < 13.4), 1, s)
        add(ax - .47, U & (s > 6.1) & (s < 13.4) & (z > .7), 1, s); add(ax - .80, U & (s > 6.4) & (s < 13.0) & (z > .5), .9, s)
        # air brake on the back
        brake = U & (z > 1.1) & ~hood; rect(s, x, 6.22, 8.12, -.36, .36, brake, 1); add(x, brake & (s > 6.22) & (s < 8.12), .5)
        # belly
        for q in (.27, .82): add(ax - q, B & (s > 5.2) & (s < 13.6) & self.trunk, 1, s)
        add(ax, B & (s > 6.7) & (s < 13.0) & self.trunk, .8, s)
        add(z + .20, X & (s > 5.0) & (s < 13.4) & (ax < 1.0), 1, s)
        for q in (13.72,): add(s - q, self.trunk, 1, girth)
        # wing: slat in two pieces, spars, ribs
        W = self.wing & (np.abs(self.nz) > .5); le = geo.LE(ax); te = geo.TE(ax); ch = (s - le) / (te - le)
        slat = .60 - .062 * ax
        add((s - le - slat) * .60, W & (ax > 1.75) & (ax < 5.05), 1.15, ax); add(ax - 1.75, W & (s < le + slat), 1.1, s); add(ax - 3.40, W & (s < le + slat), 1.1, s)
        for k in (.30, .52, .72): add((ch - k) * (te - le), W & ~self.flap & (s > le + slat + .12) & (s < geo.HINGE(ax) - .25), .85, ax)
        add(s - geo.HINGE(ax) + .10, W & ~self.flap & (ax < 5.03), .8, ax)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + slat), 1, s)
        for q in (2.20, 4.1): add(ax - q, self.flap & W, .8, s)
        # foreplanes
        T = self.stab; k = (ax - geo.SX) / math.cos(geo.DROP) + geo.SX; sl = geo.SL(k)
        add((s - sl - .16) * .75, T & (ax > .62) & (ax < 1.72), .9, ax); add(k - 1.70, T, .8, s); add(k - .98, T & (s > sl + .16), .8, s); add(s - geo.ST(k) + .20, T & (ax < 1.7), .8, ax)
        # fin
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin; rh = geo.RHINGE(h)
        add((s - fl - .30) * .55, V & (h < 3.0), .9, h); add(h - 3.02, V, .9, s)
        for q in (1.52, 1.95, 2.42): add(h - q, V & (s > fl + .55) & ~self.rud, .9, s)
        add((s - fl - (rh - fl) * .55) * .7, V & ~self.rud & (h < 3.0), .7, h); add(s - rh + .10, V & ~self.rud & (h < 2.95) & (h > 1.2), .7, h)
        add(h - 2.0, self.rud, .8, s)
        # hatches: nose, sides, back, belly, wing
        for a0, a1, b0, b1 in ((2.20, 2.52, .80, 1.02), (2.85, 3.18, .38, .60), (3.42, 3.80, .38, .60), (4.06, 4.44, .84, 1.06), (4.72, 5.10, .88, 1.08), (5.36, 5.78, .80, 1.02), (4.70, 5.10, .56, .66)): rect(s, z, a0, a1, b0, b1, N & ~hood)
        rect(s, z, 2.72, 4.02, .80, 1.06, N & (x > 0) & ~hood)                             # door of the refuelling probe, right side
        for a0, a1, b0, b1 in ((6.95, 7.42, .56, .76), (8.50, 9.02, .56, .80), (9.35, 9.72, .60, .78), (10.9, 11.4, .55, .76), (11.75, 12.2, .56, .74), (12.5, 12.9, .54, .70)): rect(s, z, a0, a1, b0, b1, N)
        for a0, a1, b0, b1 in ((5.02, 5.42, -.14, .06), (5.65, 5.92, -.16, .02)): rect(s, z, a0, a1, b0, b1, X)
        for a0, a1, b0, b1 in ((7.0, 7.45, .54, .72), (8.6, 9.1, .54, .72), (10.0, 10.6, .52, .72), (11.75, 12.25, .52, .70), (12.6, 12.95, .50, .68)): rect(s, ax, a0, a1, b0, b1, U & (z > .6))
        for a0, a1, b0, b1 in ((7.0, 7.6, .08, .24), (8.5, 9.0, .32, .54), (10.1, 10.6, .07, .24), (11.7, 12.3, .32, .52), (12.45, 12.95, .34, .60)): rect(s, ax, a0, a1, b0, b1, B & self.trunk)
        for q in (8.5, 9.5, 10.6): rect(s, x, q, q + .28, -.13, .13, U & (z > .95) & (ax < .3))
        for q in RIBS[:-1]:
            a = q + .10; rect(s, ax, geo.LE(a + .36) + .72, geo.LE(a + .36) + 1.02, a, a + .36, W & ~self.flap)
        for q, a in ((10.2, 1.36), (11.1, 1.36), (11.2, 2.4), (11.35, 3.5)): rect(s, ax, q, q + .34, a, a + .26, W & ~self.flap)
        grille(s, z, 5.62, 6.02, .54, .66, N, 7); grille(ax, s, .52, .76, 9.28, 9.5, U & (z > .6), 6)       # air leaves here
        # holes that suck the slow air off, at the lip of the intake
        P = self.trunk & (np.abs(self.nx) > .6) & (s > 4.95) & (s < 5.02) & (z > -.1) & (z < .1); self.grille = np.maximum(self.grille, P * .0)
        rect(s, x, 5.42, 6.62, -.195, .195, B & self.trunk, 1); add(x, B & self.trunk & (s > 5.42) & (s < 6.62), 1)
        D_ = self.down & (F | self.wing) & (ax > .95); rect(s, ax, 9.50, 10.42, 1.00, 2.04, D_, 1); add(ax - 1.52, D_ & (s > 9.50) & (s < 10.42), 1)
        for a, b, m_ in BAYS: rect(s, ax, a + .1, b, m_ - .13, m_ + .13, B & self.trunk, .8)
        for q in (11.02, 11.28, 12.62, 12.92): add(s - q, self.pod, 1, z)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(ax, (.27, .47, .82)) * 31 + np.digitize(z, (-.20, .27, .52, .86, 1.12)) * 101) * ~self.wing * ~self.fin + np.digitize(h, (1.52, 1.95, 2.42, 3.02)) * 101 * self.fin \
            + (np.digitize(ax, RIBS) * 13 + np.digitize(ch, (.10, .30, .52, .72)) * 57) * self.wing + self.ob * 977 + (x > 0) * 5
        self.tone = H[(q * 7919) & 65535]
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.2, 4, 11), self.fbm(.55, 3, 3)
        self.streak = self.fbm(9, 3, 5, ks=.55)
        self.warp = self.fbm(1.1, 4, 23)
        self.grain = self.fbm(38, 2, 31)
        self.long = self.fbm(3.2, 4, 41, ks=.35, kz=3.2)

    def finish(self, c, wear=1.0, metal='8d9298', lines=.62, tone=.10):
        """the same weather as on the F-16, soot at the places of this jet"""
        x, s, z, ax = self.x, self.s, self.z, self.ax
        lum = c @ np.array([.3, .59, .11], np.float32)
        c = c * (1 + tone * (self.tone - .5))[:, None]
        c = c * (1 + wear * (.20 * (self.mid - .5) + .16 * (self.streak - .5) + .16 * (self.long - .5) + .10 * (self.fine - .5) + .07 * (self.grain - .5)))[:, None]
        fade = step(.52, .72, self.big) * (self.nz > .2)
        c = mix(c, c * .75 + (lum * 1.12)[:, None] * .25 + .03, wear * .55 * fade)
        fresh = (H[((self.tone * 65535).astype(int) * 31 + 77) & 65535] > .93) & self.fus
        c = c * np.where(fresh, .90, 1.0).astype(np.float32)[:, None]
        c = c * (1 - wear * self.D * (.10 + .30 * step(.40, .70, self.mid)))[:, None]
        # bare hot metal of the tail, soot of the gun and of the engines, oil below
        a, b = self.fbm(1.4, 4, 51, ks=.5), self.fbm(5, 3, 52)
        m = mix(mix(np.tile(col('858380'), (len(s), 1)), col('6a645e'), step(.42, .66, a)), col('7a7480'), .5 * step(.55, .75, b))
        m = m * (1 + .22 * (self.tone - .5) + .16 * (self.streak - .5))[:, None]
        c = mix(c, m, self.hot * .90)
        c = mix(c, col('24262a'), .55 * step(5.95, 6.1, s) * (1 - step(6.2, 7.6, s)) * np.exp(-((z - .17) / .10)**2) * (x > .8) * (ax < 1.25) * self.fus * (.7 + .6 * self.streak))
        core = self.trunk & (s > 12)
        c = mix(c, col('3a3835'), .50 * step(13.0, 14.1, s + .7 * (self.streak - .5)) * core)
        c = mix(c, col('6d6660'), .25 * step(12.2, 13.6, s + 1.2 * (self.long - .5)) * core)
        c = mix(c, col('3a3835'), .30 * step(13.9, 14.9, s) * (self.fus & ~core))
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(8, 11, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        c = mix(c, col('23252a'), .74 * self.bay)                          # places of the big rockets in the belly
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .55) * (ax < 2.4) * (s > 6) * (s < 13) * (self.fus | self.wing))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col('1a1c1f'), self.grille * .88)
        c = mix(c, col(metal), wear * .75 * self.chips())
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        out = ~self.intake; ch = self.chips()
        h = -.005 * self.bay - .0034 * self.L - .0008 * self.R - .0012 * self.C - .004 * self.grille
        h = h + out * (.0050 * (self.fbm(1.9, 2, 61) - .5) * self.fus + .0030 * (self.fbm(2.6, 2, 71) - .5))
        h = h + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L) - .0009 * ch
        self.relief(h, f'{OUT}/paint_normal.png')
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L + .2 * self.grille
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .16 * step(13.2, 14.1, self.s) * self.trunk
        q = np.where(self.hot, .44 + .30 * (self.streak - .5) + .20 * (self.fine - .5), q); q = np.where(self.steel, .38, q); q = np.where(self.pm == 9, .08, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, np.maximum(ch * .9, .62 * self.hot * (1 - .5 * step(.5, .72, self.streak)))), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1); s = self.s
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(4.9, 6.6, s - geo.RAKE * np.clip(.20 - self.z, 0, 1))
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c)
        c = np.where((self.pm == 9)[:, None], col('1a2430')[None], c)                    # glass of the heat eye
        lamp = self.pm == 15; tipl = lamp & (self.ax > 5)
        c = np.where(lamp[:, None], col('d5dadd')[None], c); c = np.where((tipl & (self.x < 0))[:, None], col('c81e1e')[None], c); c = np.where((tipl & (self.x > 0))[:, None], col('17a34a')[None], c)
        w = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        top = np.interp(s, [q[0] for q in geo.BODY], [q[2] for q in geo.BODY])
        deck = self.fus & (s > 2.27) & (s < 5.98) & (self.ax < w - .035) & (self.nz > .1) & (self.z > 1.1) & (self.z < top + .004)
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='120', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - (z - zc) / hh, k)
        def on_fin(sc, hc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]; u = (s - sc) / w
            return self.decal(c, img, color, where, np.where(right, .5 - u, .5 + u), .5 - (h - hc) / hh, k)
        c = mix(c, col('656b73'), (self.fus & (s < NOSE)) * .45)                      # the cover of the radar is a little darker, as on the real jet
        c = mix(c, col('5a6068'), (self.pod & ((s < 11.02) | (s > 12.92))) * .8)
        F = self.fin; n = marks.text(number, 120)
        c = on_fin(14.42, 2.19, .92, n, ink, F, big)
        c = on_fin(13.62, 1.72, .70, marks.text('SF ' + number, 70), ink, F, big)
        lo, hi = 3.05, 3.30; q = marks.checks(9, 3, 24); fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        c = on_wing(-3.15, 10.75, 1.35, self.wing & self.up & ~self.flap, 1)
        c = on_wing(4.05, 11.35, .95, self.wing & self.down & ~self.flap, -1)
        N = self.fus & self.side & ~self.hood & (z > .27)
        c = on_side(7.98, .72, .95, r, ink, N, big)
        c = on_side(2.32, .60, .46, n, ink, N, big)
        for sc, zc, a, b, m in ((3.35, .69, .55, .060, N), (10.25, .69, .62, .070, N), (5.55, 1.16, .34, .050, N)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 15.0) < .20) & (np.abs(h - 2.97) < .028); c = np.where(m[:, None], col('b9bd94')[None], c)
        m = self.pod & (np.abs(s - 12.1) < .28) & (np.abs(z - geo.WZ(geo.TIPX)) < .028); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        for sc, zc, w in ((4.62, 1.17, .11), (5.02, 1.17, .10)): c = on_side(sc, zc, w, t, red, N, .85)
        # warning at the intake: red edge, triangle, words
        X = self.trunk & (np.abs(self.nx) > .45) & (ax < 1.02)
        m = X & (np.abs(s - geo.T0 - .16 - geo.RAKE * np.clip(.20 - z, 0, 1)) < .020) & (z > -.30); c = np.where(m[:, None], c * .25 + col(red)[None] * .75, c)
        c = on_side(5.24, .00, .30, marks.text('DANGER', 60), red, X, .85); c = on_side(5.24, -.07, .30, marks.text('AIR INTAKE', 50), red, X, .85)
        c = on_side(5.80, -.07, .14, t, red, X, .85)
        c = on_side(4.22, 1.14, .27, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((3.02, .34), (3.62, .34), (4.90, .84), (7.18, .53), (8.75, .53), (11.15, .52), (11.95, .53)): c = on_side(q, zz, .13, sv, ink, N, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (1.75, 3.65):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .38, .5 + (s - geo.HINGE(xc) + .19) / .062, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 1.05 * e) / .30, .5 + (s - 3.62) / .052, .6)
        return c


def detail():
    D = Sheet('Detail'); n = len(D.x)
    base = {1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '565d64', 7: '76835f', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16110e', 12: '5c5650', 13: '6a6e72', 14: 'b9bdc0', 15: 'fff4d8', 16: '8a7f5e', 17: '596052', 18: 'c9a227'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2)
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    # nozzle: petals, heat colours along the length
    noz = D.of('Nozzle'); a = np.arctan2(D.z - EZ, (np.abs(D.x) - EX) * np.sign(D.x)); D.s = np.where(noz, 13.0 + (D.s - geo.ES) / geo.NL, D.s)      # as on the F-16
    m = noz & (D.pm == 12); t = np.clip((D.s - 13.1) / 1.2, 0, 1)
    heat = mix(mix(np.tile(col('77736e'), (n, 1)), col('5a5048'), step(.25, .6, t)), col('453d3a'), step(.6, 1, t))
    heat = mix(heat, col('6a5a68'), .35 * np.exp(-((t - .52) / .10)**2)); heat = mix(heat, col('8a6a48'), .35 * np.exp(-((t - .34) / .07)**2))
    c[m] = heat[m]
    turn = np.where(D.x > 0, a, math.pi - a)                        # the left nozzle is a mirror picture of the right one
    pet = .5 - np.abs(.5 - np.abs(((turn / (2 * math.pi) * 15) - .022) % 1))      # 0 = middle of the gap between two petals
    c = c * (1 - .60 * (1 - step(.03, .06, pet)) * (m & (D.s > 13.13)))[:, None]
    for q in (13.10, 13.405, 13.455, 13.845, 13.885): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(D.s - q))) * m)[:, None]
    c = c * (1 + .5 * (st - .5) * m)[:, None]
    # inside: soot with a warm glow deep in the engine
    ins = noz & (D.pm == 11); c = mix(c, col('3a332e'), ins * step(13.6, 14.3, D.s) * .8); c = c * (1 - .4 * (1 - step(.01, .04, pet)) * ins)[:, None]
    c = mix(c, col('ff8a2a'), ins * (1 - step(13.06, 13.24, D.s)) * .75)
    # rockets: coloured bands
    for i in range(1, 9):
        _, s0, _, L, _, kind = geo.ROCKETS[(i - 1) // 2]; q = D.ob == D.names.index(f'Rocket{i}')
        u = (D.s - s0) / L; w = q & (D.pm == 2)
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in {'irist': (.08, .20, .31, .82), 'meteor': (.154, .30, .43, .90)}[kind]: c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind == 'meteor': c = mix(c, col('cfd3d4'), (q & (D.pm == 13)) * .75)
    bm = D.of('Bomb') & (D.pm == 17); c = mix(c, col('6d7466'), bm * step(.45, .65, st) * .5); c = mix(c, col('8b8f8a'), bm * D.edge * .5)
    # screens
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    level = .45 + geo.DZ
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(np.abs(D.x) - .17, D.z - level) - .045) < .005) * 1.)
    # buttons on the consoles
    ck = D.pm == 6; bx = (np.abs((D.s * 22) % 1 - .5) < .2) & (np.abs((D.x * 30) % 1 - .5) < .22) & (D.nz > .7) & (np.abs(D.x) > .2)
    c = mix(c, col('a9afb4'), ck * bx * (H[(np.floor(D.s * 22).astype(int) * 31 + np.floor(D.x * 30).astype(int) * 17) & 65535] > .45) * .75)
    # tyres: a groove, dirt on the metal
    ty = D.pm == 4; c = mix(c, col('4a4640'), ty * step(.5, .7, f) * .3)
    c = mix(c, col('3a3632'), np.isin(D.pm, (2, 3, 14)) * D.of('Gear') * step(.5, .72, st) * .45)
    c = c * (1 + .25 * D.edge * np.isin(D.pm, (2, 3, 6, 5, 14)))[:, None]
    lamp = D.pm == 15
    c2 = c * (.38 + .62 * np.clip(D.ao, 0, 1)**.85)[:, None]
    c2[lamp] = c[lamp]
    D.save(c2, f'{OUT}/detail.png')
    metal = (np.isin(D.pm, (3, 12, 14)) | (D.pm == 13) & D.of('Rocket1', 'Rocket2')).astype(np.float32)
    rough = {1: .6, 2: .42, 3: .32, 4: .88, 5: .62, 6: .6, 7: .9, 8: .28, 9: .08, 10: .15, 11: .85, 12: .40, 13: .38, 14: .35, 15: .12, 16: .85, 17: .62, 18: .55}
    q = np.full(n, .5, np.float32)
    for k, v in rough.items(): q[D.pm == k] = v
    q = q + .28 * (st - .5) + .22 * (f - .5) + .25 * m * step(.55, 1, t)
    D.save(np.clip(q, .05, .95).astype(np.float32), f'{OUT}/detail_rough.png')
    dirty = np.isin(D.pm, (3, 14)) * step(.5, .72, st) * .5
    D.save(np.clip(metal * (1 - dirty) - .35 * m * step(.7, 1, t), 0, 1).astype(np.float32), f'{OUT}/detail_metal.png')
    g = D.fbm(30, 2, 9)
    h = .0010 * (f - .5) + .0004 * (g - .5) - .0012 * (1 - step(.02, .05, pet)) * m
    tread = (np.abs((np.abs(D.x) * 34) % 1 - .5) < .10) & ty & (np.abs(D.nx) < .5)
    h = h - .004 * tread + (D.pm == 7) * .010 * (D.fbm(9, 3, 77) - .5)
    D.relief(h, f'{OUT}/detail_normal.png')


if __name__ == '__main__':
    names = sys.argv[2:]
    if 'detail' in names: detail(); names.remove('detail')
    if names:
        J = Jet()
        if 'surface' in names: J.surface(); names.remove('surface')
        for k in names: J.save(p18.skin(J, k), f'{OUT}/skin_{k}.png'); print(k, flush=True)
