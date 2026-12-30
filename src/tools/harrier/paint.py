"""Paints the Harrier.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the Harrier, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]

NOSE = p18.NOSE = 1.02
FR = (.42, 1.02, 1.62, 2.20, 2.80, 3.34, 4.24, 4.92, 5.28, 5.98, 6.60, 7.15, 7.72, 8.34, 8.98, 9.60, 10.25, 10.90, 11.50, 12.10, 12.72, 13.36, 13.98)
RIBS = (.93, 1.45, 1.92, 2.52, 2.78, 3.33, 4.02, 4.32)
CC = np.linspace(0, 1, 200); SHAPE = np.array([geo.g18.g16.shape(c) for c in CC])
LE = lambda x: 5.85 + .706 * (x - 1.20)
TE = lambda x: 8.94 + .21 * np.maximum(0, x - 2.70)
WZ = lambda x: .010 - .190 * np.where(x > geo.XR + .25, x - geo.XR, np.maximum(0, x - geo.XR + .25)**2)
SS = np.linspace(0, 14.12, 600); TB = np.array([geo.table(geo.BODY, q) for q in SS]); PS = np.linspace(geo.T0, 9, 300); TP = np.array([geo.table(geo.POD, q) for q in PS])
body = lambda k, s: np.interp(s, SS, TB[:, k])          # half width, top, widest, bottom
prof = lambda rows, k, s: np.interp(s, [q[0] for q in rows], [q[k] for q in rows])


class Jet(p18.Jet):
    LE = staticmethod(LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        jet = self.of('Body'); self.b = body(0, s)
        self.flap, self.rud, self.tank, self.door = self.of('Flaperon', 'Aileron'), self.of('Rudder'), self.of('Tank'), self.of('Door')
        self.h = z
        le, te = LE(ax), TE(ax); ch = te - le; c = self.c = np.clip((s - le) / ch, 0, 1); hz = z - WZ(ax)
        self.wing = self.flap | (jet & (ax > .30) & (ax < 4.64) & (s > le - .02) & (s < te + .02) & (np.abs(np.abs(hz) - np.interp(c, CC, SHAPE) * geo.WT * ch) < .012)) | (jet & (ax > 4.525) & (np.abs(hz) < .07))
        self.lerx = jet & ~self.wing & (ax > .86) & (ax < 1.36) & (s > 4.70) & (s < 7.02) & (np.abs(hz - .012) < .030) & (np.abs(self.nz) > .7)
        self.pyl = jet & (ax > 1.42) & ~self.wing
        self.stab = self.of('Stab')
        self.fin = self.rud | (jet & (ax < .10) & (z > .192) & (s > 10.40) & (s < geo.FTE(z) + .02)) | (jet & (ax < .08) & (z > 1.6))
        self.keel = jet & (ax < .055) & (s > 10.60) & (s < 13.12) & (z < body(3, s) - .012)
        self.fus = jet & ~self.wing & ~self.fin & ~self.pyl & ~self.keel & ~self.lerx
        self.gun = self.fus & (s > 4.40) & (s < 7.48) & (z < -1.518)
        self.pod = self.fus & ~self.gun & (s > 3.30) & (s < 9.0) & ((ax > self.b + .003) | (s < 3.48) & (ax > .30) & (z < -1.0) & (self.ny > .1))
        self.inner = self.fus & ~self.pod & (s > 3.50) & (s < 4.85) & (ax > .40) & (z < -.05) & (z > -1.27)          # wall between the two ducts
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.back = self.fus & ~self.pod & (s > 3.9) & self.up
        self.laser = self.pm == 9          # glass of the sights in the nose
        self.bare = (self.pm == 12) * 1.
        k = np.clip(1 - (s - geo.T0) / 1.6, 0, 1); self.sr = s - np.where(self.pod, k * geo.RAKE * (-.04 - z) / 1.31, 0)          # follows the slope of the lip
        self.lines()

    def lines(self):
        x, s, z, ax, h, sr = self.x, self.s, self.z, self.ax, self.h, self.sr
        L = np.zeros(len(x), np.float32); E = L.copy(); R = L.copy()
        w = .0055; self.D = L.copy(); self.C = L.copy(); self.grille = L.copy(); own = (self.pm == 0) & ~self.inner
        def add(d, m, k=1.0, rivets=None):
            nonlocal L, E, R
            m = m & own; a = np.abs(d)
            L = np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k)
            E = np.maximum(E, (1 - step(w * .6, w * 1.8, np.abs(d - w * 2.2))) * m * k)
            self.D = np.maximum(self.D, np.exp(-a / .033) * m * k)
            if rivets is not None:
                q = np.minimum(np.hypot(a - .029, ((rivets / .042) % 1 - .5) * .042), 9)
                R = np.maximum(R, (1 - step(.0035, .0075, q)) * m)
        def rect(a, b, a0, a1, b0, b1, m, k=.95):
            r = .024; qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
            near = m & own & (np.abs(d) < .07)
            add(np.where(near, d, 9), near, k)
            along = np.where(qx > qy, b, a)
            q = np.hypot(d + .021, ((along / .050) % 1 - .5) * .050)
            self.C = np.maximum(self.C, (1 - step(.0045, .0088, q)) * near)
        def grille(a, b, a0, a1, b0, b1, m, n):
            """slots for the air"""
            t = (a - a0) / (a1 - a0); q = m & own & (t > 0) & (t < 1) & (b > b0) & (b < b1)
            self.grille = np.maximum(self.grille, q * step(.12, .30, np.abs((t * n) % 1 - .5)) * 1.)
            rect(a, b, a0 - .03, a1 + .03, b0 - .03, b1 + .03, m)
        F = self.fus & ~self.gun; along = np.abs(self.ny) < .85; girth = np.where(self.side, z, x)
        X = self.pod & self.side & (ax > .65); N = F & ~self.pod & self.side & (s < 3.42); T_ = F & ~self.pod & self.side & (s > 8.6); U = F & self.up & ~self.pod; B = F & self.down
        glass = (s > 1.32) & (s < 3.98) & (z > np.interp(s, (1.4, 2.5, 3.2, 3.95), (-.60, -.62, -.38, .0))) & (ax < .50)
        for q in FR: add(np.where(self.pod, sr, s) - q, F & along & ~glass & ~((s > 4.2) & (s < 5.35) & (ax > 1.17)), 1, girth)
        # the small doors that let in more air in the hover, right behind the lip
        th = np.degrees(np.arctan2(z + .69, ax - .55)); P_ = self.pod & (ax > .55) & (sr < 4.3)
        slot = P_ & own & (np.abs(th) < 80) & (np.abs(((th + 80) / 20) % 1 - .5) < .37); self.grille = np.maximum(self.grille, slot * (sr > 3.70) * (sr < 3.885) * 1.)
        q = np.abs(((th + 80) / 20) % 1 - .5); add(np.where(P_ & (np.abs(th) < 82), np.maximum(np.abs(sr - 3.7925) - .112, (q - .43) * .22), 9), P_, .9)
        add(sr - 3.56, self.pod & (sr < 3.7), 1, th * .012); add(sr - 4.02, self.pod, .9, th * .012)
        # front
        add(z + .74 - .05 * np.maximum(0, s - 1), N & (s > 1.02), 1, s); add(z + 1.16, N & (s > .42), .9, s); add(ax - .20, B & (s > .42) & (s < 2.8), .9, s); add(ax - .33, B & (s > 1.02) & (s < 10.2), 1, s); add(x, B & (s > 9.35) & (s < 10.6), .8, s); add(ax - .22, U & (s > .42) & (s < 1.36), .9, s)
        # top and tail
        add(ax - .27, U & (s > 4.0) & (s < 10.4), 1, s); add(z + .02, T_ & (s < 13.3), 1, s); add(z + .42 - .10 * np.maximum(0, s - 9.5), T_ & (s < 12.72), .9, s); add(z + .86 - .20 * np.maximum(0, s - 9.5), T_ & (s < 11.5), .9, s); add(ax - .15, B & (s > 9.6) & (s < 13.3), .8, s)
        # cheeks: covers of the engine
        add(z + .30, X & (sr > 4.02) & (s < 8.98), 1, s); add(z + 1.12, X & (sr > 4.02) & (s < 8.98), 1, s); add(ax - .74, self.pod & self.up & (s > 4.02) & (s < 7), .9, s); add(ax - .72, self.pod & self.down & (s > 4.0) & (s < 7.7), 1, s)
        # pods of the gun
        Q = self.gun
        for q in (5.10, 5.82, 6.60, 7.10): add(s - q, Q & along, 1, girth)
        add(z + 1.66, Q & (s > 4.9) & (s < 7.1) & self.side, .9, s)
        for a0, a1, b0, b1 in ((5.22, 5.70, -1.82, -1.69), (5.95, 6.45, -1.82, -1.69), (6.70, 7.0, -1.80, -1.69)): rect(s, z, a0, a1, b0, b1, Q & self.side)
        # wing
        W = self.wing & (np.abs(self.nz) > .45); fixed = W & ~self.flap; c = self.c; ch = TE(ax) - LE(ax); O = fixed & (ax > .93)
        add((c - .10) * ch, O & (ax < 4.45), 1, ax); add((c - .34) * ch, O & (ax < 4.4), .9, ax); add((c - .56) * ch, O & (ax < 4.4), .9, ax); add(s - geo.HINGE(ax) + .10, O & (ax < 4.35), .8, ax)
        for q in RIBS: add(ax - q, fixed & (c > (.10 if q not in (.93, 4.32) else 0)), 1, s)
        for q in (1.72,): add(ax - q, self.flap & W, .8, s)
        for q, a in ((1.32, 8.42), (2.12, 8.55), (3.2, 8.75), (3.85, 8.95)): rect(s, ax, a, a + .20, q - .2, q + .2, self.flap)
        extra = np.minimum(np.abs((c - .22) * ch), np.abs((c - .45) * ch)); q = np.hypot(extra, ((ax / .050) % 1 - .5) * .050); R = np.maximum(R, (1 - step(.0037, .0076, q)) * O * .9)
        for b0 in (1.18, 1.68, 2.22, 3.05, 3.68, 4.17): R = np.maximum(R, (1 - step(.0037, .0076, np.hypot(ax - b0, ((s / .050) % 1 - .5) * .050))) * O * (c > .10) * .9)
        for a0, a1, b0, b1 in ((6.45, 6.80, 1.05, 1.36), (7.15, 7.42, 1.52, 1.82), (6.95, 7.22, 2.02, 2.40), (7.72, 7.95, 2.05, 2.40), (7.52, 7.76, 2.90, 3.22), (8.10, 8.30, 3.42, 3.80), (8.38, 8.56, 4.08, 4.27)): rect(s, ax, a0, a1, b0, b1, fixed)
        for q in (5.45, 6.2): add(s - q, self.lerx, .8, ax)
        for q in (.45, 1.05): add(s - LE(ax) - q, self.pyl & self.side & (z > WZ(ax) - .42), .7, z)
        O2 = self.pyl & (np.abs(ax - geo.OX) < .125)          # fairing of the wheel at the wing
        for q in (7.40, 8.10, 8.75, 9.40): add(s - q, O2, .9, z)
        T = self.stab; add((s - geo.SL(ax) - .15) * .83, T & (ax < 2.05), .9, ax); add(s - 12.86 - .16 * (ax - .4), T & (ax < 2.05), .8, ax); add(s - 12.46 - .36 * (ax - .4), T & (ax < 2.0), .8, ax)
        for q in (.62, 1.10, 1.62): add(ax - q, T & (s > geo.SL(ax) + .15), .9, s)
        # fin
        V = self.fin; fl, ft = geo.FLE(h), geo.FTE(h); self.fl, self.ft = fl, ft
        add((s - fl - .16) * .68, V & (h < 1.60) & (h > .5), .9, h)
        for q in (.62, .98, 1.32, 1.585): add(h - q, V & (s > fl + .14) & ~self.rud, .9, s)
        add((s - fl - (ft - fl) * .36) * .9, V & ~self.rud & (h < 1.58) & (h > .5), .8, h); add(s - geo.RH(h) + .08, V & ~self.rud & (h > .24) & (h < 1.55), .8, h); add(h - .72, self.rud, 1, s); add(h - 1.18, self.rud, .9, s); add(s - 11.95, V & (h < .62) & ~self.rud, .8, h)
        add(s - 11.62, self.keel, .9, z); add(s - 12.45, self.keel, .9, z); add(z + 1.02, self.keel & (s > 11.0) & (s < 12.95), .8, s)
        # hatches
        for a0, a1, b0, b1 in ((1.16, 1.50, -1.08, -.88), (2.32, 2.70, -1.10, -.90), (2.90, 3.24, -1.02, -.76), (.56, .86, -1.04, -.90), (2.30, 2.66, -1.38, -1.22)): rect(s, z, a0, a1, b0, b1, N)
        for a0, a1, b0, b1 in ((4.34, 4.80, -.22, -.03), (4.98, 5.24, -.24, -.08), (4.36, 4.84, -1.34, -1.18), (6.10, 6.52, -.62, -.38), (6.10, 6.50, -1.02, -.74), (6.68, 7.06, -1.34, -1.18), (6.70, 7.04, -.26, -.06), (5.36, 5.86, -1.36, -1.20)): rect(s, z, a0, a1, b0, b1, X)
        for a0, a1, b0, b1 in ((9.08, 9.50, -.34, -.10), (9.70, 10.12, -.80, -.56), (10.36, 10.74, -.30, -.08), (11.02, 11.40, -.62, -.42), (11.62, 12.0, -.28, -.10), (12.22, 12.60, -.10, .05), (10.36, 10.70, -.74, -.56)): rect(s, z, a0, a1, b0, b1, T_)
        for a0, a1, b0, b1 in ((4.45, 4.9, .05, .22), (7.7, 8.2, .05, .22), (8.45, 8.85, .05, .22), (9.1, 9.5, .05, .22)): rect(s, ax, a0, a1, b0, b1, U)
        for a0, a1, b0, b1 in ((1.25, 1.55, .04, .17), (1.75, 2.1, .04, .17), (2.3, 2.65, .04, .17)): rect(s, ax, a0, a1, b0, b1, B)
        rect(s, x, 2.80, 4.30, -.20, .20, B & (ax < .3), 1); add(x, B & (s > 2.80) & (s < 4.30), 1); rect(s, x, 7.66, 9.35, -.33, .33, B & (ax < .36), 1)
        rect(s, x, 9.55, 10.45, -.24, .24, B, 1)          # air brake
        grille(s, z, 9.80, 10.06, -.30, -.12, T_, 5); grille(s, z, 5.40, 5.58, -.25, -.10, X, 4); grille(s, ax, 4.40, 4.66, .80, .98, self.pod & self.up, 5)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(z, (-1.12, -.72, -.30, -.02)) * 101) * F + self.gun * (np.digitize(s, (5.10, 5.82, 6.60, 7.10)) * 19 + 300) + np.digitize(ax, (.20, .33, .72)) * 31 * F * ~self.side + np.digitize(h, (.62, .98, 1.32, 1.585)) * 101 * self.fin + (s > fl + (ft - fl) * .36) * 53 * self.fin + self.pod * 991 + self.lerx * 577 \
            + (np.digitize(ax, RIBS) * 13 + np.digitize(c, (.10, .34, .56)) * 57) * self.wing + np.digitize(ax, (.62, 1.10, 1.62)) * 71 * self.stab + self.ob * 977 + (x > 0) * 5 + self.up * 13 * (self.wing | self.stab)
        self.tone = H[(q.astype(int) * 7919) & 65535]
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.3, 4, 11), self.fbm(.60, 3, 3)
        self.streak = self.fbm(9.5, 3, 5, ks=.58); self.warp = self.fbm(1.1, 4, 23); self.grain = self.fbm(38, 2, 31); self.long = self.fbm(3.4, 4, 41, ks=.36, kz=3.4)

    def finish(self, c, wear=1.0, metal='8d9298', lines=.62, tone=.12):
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
        # smoke of the gun on the pod below left
        d = np.hypot(x + geo.GX, z + 1.55)
        c = mix(c, col('1f2023'), .80 * np.exp(-(d / (.13 + .04 * (s - 4.4)))**2) * step(4.40, 4.62, s) * (1 - step(5.0, 6.4, s)) * (x < -.1) * self.fus * np.clip(.40 + .95 * self.streak, 0, 1))
        # hot gas: soot behind the rear nozzles, a little behind the front ones, brown metal on the shield
        c = mix(c, col('6a655e') * (1 + .5 * (self.streak - .5) - .30 * step(8.1, 8.9, s))[:, None], .92 * self.bare)
        band = np.exp(-((z + .80 + .02 * (s - 8)) / .30)**2)
        c = mix(c, col('2e2c2a'), .62 * step(.34, .64, self.long) * band * step(7.9, 8.5, s) * (1 - step(9.6, 12.2, s)) * (self.fus & self.side) * (self.pm == 0))
        c = mix(c, col('33312e'), .34 * step(.40, .66, self.long) * np.exp(-((z + .75) / .24)**2) * step(6.0, 6.2, s) * (1 - step(6.7, 7.6, s)) * self.pod)
        c = mix(c, col('3a3835'), .34 * step(.45, .7, self.long) * self.down * (self.wing | self.flap) * (ax < 2.1) * step(7.2, 8.0, s))
        c = mix(c, col('2c2a28'), .34 * wear * step(.55, .76, self.streak) * (self.down & self.fus) * step(3.5, 5.5, s))
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.18, .03, hs) * (1 - step(.02, .60, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, col('6a6152'), .26 * wear * step(.45, .7, self.mid) * self.fus * (z < -1.2) * (s > 4.2) * (s < 9))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .3) * (ax < 1.7) * (s > 4.6) * (s < 8.2))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .27 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col('1a1c1f'), self.grille * .88)
        lip = self.pod & (self.ny > .55) & (self.sr < 3.46)
        c = mix(c, col(metal), wear * .75 * np.maximum(self.chips(), lip * step(.42, .6, self.fine) * .7))
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        out = self.pm == 0; ch = self.chips() * ~self.laser
        h = -.0032 * self.L - .0009 * self.R - .0011 * self.C - .004 * self.grille
        h = h + out * ~self.laser * (.0043 * (self.fbm(2.0, 2, 61) - .5) * self.fus + .0027 * (self.fbm(2.7, 2, 71) - .5) + .00035 * (self.fine - .5) + .0005 * (self.tone - .5) * (1 - self.L) - .0009 * ch) 
        self.relief(h.astype(np.float32), f'{OUT}/paint_normal.png')
        q = .51 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L + .2 * self.grille - .08 * self.bare
        q = q * (1 - ch) + .34 * ch
        for m, v in ((self.steel, .38), (self.laser, .07), (self.pm == 15, .12), (self.pm == 5, .7), (self.pm == 12, .48)): q = np.where(m, v, q)
        self.save(np.clip(q, .06, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, np.where(self.laser, 0, np.maximum(ch * .9 * out, .62 * self.bare))), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1); s, ax = self.s, self.ax
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(3.6, 4.55, s) * .75
        q = self.intake | self.inner
        c = np.where(q[:, None], (col('b4babf')[None] * (1 - t)[:, None] + col('17191c')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c); c = np.where((self.pm == 15)[:, None], col('e6e2d2')[None], c)
        c = np.where(self.laser[:, None], col('0b1a20')[None], c)
        w = prof(geo.CANOPY, 1, s); sill = np.interp(s, [q[0] for q in geo.CANOPY], [geo.half(q[0], True, q[1]) for q in geo.CANOPY])
        deck = self.fus & ~self.pod & (s > 1.42) & (s < 3.90) & (((ax < w - .030) & (self.nz > .1) & (self.z < sill + .05)) | ((self.nz < -.2) & (self.z > sill + .06)))
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='108', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]; u = (s - sc) / w
            return self.decal(c, img, color, where, np.where(right, .5 - u, .5 + u), .5 - (z - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(12.50, 1.10, .50, n, ink, F, big); c = on_side(12.30, .78, .44, marks.text('SF ' + number, 70), ink, F, big)
        lo, hi = 1.605, 1.745; m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, marks.checks(7, 2, 24), band or ink, F, np.clip((s - self.fl) / (self.ft - self.fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / (w * r.shape[0] / r.shape[1]), big)
        c = on_wing(-3.22, 7.88, .86, self.wing & self.up & ~self.flap, 1); c = on_wing(3.22, 7.88, .80, self.wing & self.down & ~self.flap, -1)
        N = self.fus & self.side & ~self.pod & (s < 3.42); X = self.pod & self.side & (ax > .65); T = self.fus & self.side & ~self.pod & (s > 8.9)
        c = on_side(10.06, -.44, .84, r, ink, T, big)
        c = on_side(1.91, -.97, .47, n, ink, N, big)
        for sc, zc, a, b, m in ((2.95, -.66, .34, .05, N), (1.26, -.78, .26, .045, N), (11.55, -.04, .40, .05, T)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2); c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 12.62) < .18) & (np.abs(h - 1.45) < .025); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'; dg = marks.text('DANGER', 60)
        c = on_side(2.62, -.74, .11, t, red, N, .85); c = on_side(2.98, -.56, .26, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        c = on_side(4.10, -.42, .13, t, red, X, .85); c = on_side(4.14, -.56, .24, marks.text('INTAKE', 50), red, X, .85); c = on_side(4.14, -.92, .24, dg, red, X, .85)
        c = on_side(6.32, -1.10, .26, dg, red, X, .8); c = on_side(6.32, -1.18, .22, marks.text('HOT GAS', 50), red, X, .8); c = on_side(6.32, -.68, .10, t, red, X, .8)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((1.33, -.84), (2.51, -.87), (3.07, -.73)): c = on_side(q, zz, .12, sv, ink, N, .55)
        for q, zz in ((4.57, -1.14), (6.31, -.35), (6.87, -1.14)): c = on_side(q, zz, .12, sv, ink, X, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (1.35, 2.15, 3.3, 3.9): c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .28, .5 + (s - geo.HINGE(xc) - .15) / .048, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 1.2 * e) / .26, .5 + (s - 13.18) / .045, .6)
        walk = self.wing & self.up & ~self.flap & (np.abs(ax - 1.62) < .010) & (self.c > .12) & ((s / .11) % 1 < .6); c = np.where(walk[:, None], c * .55, c)
        tip = self.pm == 15
        c = np.where((tip & (x < -4))[:, None], col('c81e1e')[None], c)
        return np.where((tip & (x > 4))[:, None], col('17a34a')[None], c)


def detail():
    D = Sheet('Detail'); n = len(D.x)
    base = {1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '565d64', 7: '76835f', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16110e', 12: '5c5650', 13: '6a6e72', 14: 'b9bdc0', 15: 'fff4d8', 16: '8a7f5e', 17: '596052', 18: 'c9a227'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2)
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    # the nozzles that turn: the front ones blow cold air (grey paint), the rear ones hot gas (burnt metal)
    v = D.of('Vector'); m = D.of('VectorB') & (D.pm == 12); front = D.of('VectorF') & (D.pm == 2)
    x0, s0, z0, _, _, _, L = geo.VEC['VectorB']; t = np.clip((D.s - s0) / (geo.BEND + L), 0, 1)
    heat = mix(np.tile(col('958d82'), (n, 1)), col('5d544b'), step(.35, 1, t + .5 * (st - .5))); heat = mix(heat, col('6a5a68'), .38 * np.exp(-((t - .72) / .12)**2)); heat = mix(heat, col('8a6a48'), .38 * np.exp(-((t - .45) / .12)**2))
    c[m] = heat[m]; c = c * (1 + .5 * (st - .5) * m)[:, None]
    t1 = np.clip((D.s - geo.VEC['VectorF'][1]) / (geo.BEND + geo.VEC['VectorF'][6]), 0, 1); q = np.tile(col('7f8890'), (n, 1)) * (1 + .30 * (f - .5) + .30 * (st - .5))[:, None]; q = mix(q, col('4a4b4c'), .65 * step(.72, 1.02, t1 + .35 * (st - .5)))
    c[front] = q[front]
    for u0 in (.42, .47): c = c * (1 - .40 * (1 - step(.003, .010, np.abs(np.where(front, t1, t) - u0 - .1))) * (m | front))[:, None]
    c = mix(c, col('9a9ea3'), front * step(.35, .8, D.edge) * step(.5, .6, f) * .6)
    # rockets: coloured bands
    for i in range(1, 5):
        _, s0, _, L, _, kind = geo.ROCKETS[(i - 1) // 2]; r = D.of(f'Rocket{i}'); u = (D.s - s0) / L; w = r & (D.pm == 2)
        if kind == 'ground': c = np.where(w[:, None], col('c3c8c8')[None] * (1 + .2 * (f - .5) + .18 * (st - .5))[:, None], c)
        for u0, u1, h in (((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')) if kind == 'heat' else ((.300, .322, 'b08a1e'), (.60, .618, '6b4a2a'))): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in ((.055, .17, .30, .52, .84) if kind == 'heat' else (.115, .15, .24, .42, .56, .72, .90)): c = c * (1 - .45 * (1 - step(.0010, .0026, np.abs(u - u0))) * w)[:, None]
    bm = D.of('Bomb') & (D.pm == 17); c = mix(c, col('6d7466'), bm * step(.45, .65, st) * .5); c = mix(c, col('8b8f8a'), bm * D.edge * .5)
    # screens
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    level = .47 + geo.DZ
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
    metal = (np.isin(D.pm, (3, 12, 14)) | (D.pm == 13) & D.of('Rocket')).astype(np.float32)
    rough = {1: .6, 2: .42, 3: .32, 4: .88, 5: .62, 6: .6, 7: .9, 8: .28, 9: .08, 10: .15, 11: .85, 12: .40, 13: .38, 14: .35, 15: .12, 16: .85, 17: .62, 18: .55}
    q = np.full(n, .5, np.float32)
    for k, v in rough.items(): q[D.pm == k] = v
    q = q + .28 * (st - .5) + .22 * (f - .5) + .20 * m * step(.55, 1, t)
    D.save(np.clip(q, .05, .95).astype(np.float32), f'{OUT}/detail_rough.png')
    dirty = np.isin(D.pm, (3, 14)) * step(.5, .72, st) * .5
    D.save(np.clip(metal * (1 - dirty) - .35 * m * step(.7, 1, t), 0, 1).astype(np.float32), f'{OUT}/detail_metal.png')
    g = D.fbm(30, 2, 9)
    h = .0010 * (f - .5) + .0004 * (g - .5)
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
