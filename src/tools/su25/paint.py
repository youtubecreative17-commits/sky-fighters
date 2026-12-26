"""Paints the Su-25.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the Su-25, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]

NOSE = p18.NOSE = .95
FR = (.95, 1.55, 2.20, 2.95, 3.72, 4.40, 5.10, 5.75, 6.40, 7.10, 7.80, 8.50, 9.10, 9.62, 10.05, 10.70, 11.30, 11.90, 12.55, 13.15, 13.80)
RIBS = (1.36, 2.02, 2.78, 3.56, 4.32, 5.06, 5.75, 6.45)
CC = np.linspace(0, 1, 200); SHAPE = np.array([geo.g18.g16.shape(c) for c in CC])
LE = lambda x: 5.78 + .312 * (x - 1.20) - .115 * (x > geo.TOOTH)
WZ = lambda x: .010 - .052 * np.maximum(0, x - geo.XR)
prof = lambda rows, k, s: np.interp(s, [q[0] for q in rows], [q[k] for q in rows])


class Jet(p18.Jet):
    LE = staticmethod(LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.flap, self.rud, self.tank, self.door = self.of('Flaperon', 'Aileron'), self.of('Rudder'), self.of('Tank'), self.of('Door')
        self.h = z
        le, te = LE(ax), geo.TE(ax); ch = te - le; c = self.c = np.clip((s - le) / ch, 0, 1); hz = z - WZ(ax)
        self.wing = self.flap | (body & (ax > .42) & (ax < 6.745) & (s > le - .02) & (s < te + .02) & (np.abs(np.abs(hz) - np.interp(c, CC, SHAPE) * geo.WT * ch) < .013))
        self.tip = body & (ax > 6.72) & ~self.wing
        self.pyl = body & (ax > 1.42) & ~self.wing & ~self.tip & (s < 9.0)
        rise = geo.SZ + (ax - geo.SX) * math.tan(geo.RISE)
        self.stab = self.of('Stab') | (body & (s > 11.55) & (s < 13.30) & (ax > prof(geo.BODY, 1, s) * .97) & (np.abs(z - rise) < .085))
        self.fin = self.rud | (body & (ax < .075) & (z > prof(geo.BODY, 2, s) + .012) & (s > 10.15) & (s < geo.FTE(z) + .02))
        self.fus = body & ~self.wing & ~self.fin & ~self.pyl & ~self.tip & ~self.stab
        self.pod = self.fus & (s > 4.45) & (s < 10.50) & (ax > np.interp(s, (4.5, 5.2, 8.0, 9.6, 10.4), (.655, .60, .56, .49, .37))) & (z < np.interp(s, (8.0, 9.0, 9.6, 10.4), (.3, -.02, -.18, -.48)))
        self.back = self.fus & ~self.pod & (s > geo.S0 - .002) & (s < 11.0) & (z > np.interp(s, (3.7, 4.6, 6, 9, 11), (-.13, -.12, .02, .16, .33)))
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.laser = self.fus & (s < .305) & (s > .03) & (self.nz < -.35) & (self.ny > .2) & (ax < .155 + .36 * s)          # window of the laser in the nose
        self.bare = self.pod * step(10.20, 10.21, s)
        self.lines()

    def lines(self):
        x, s, z, ax, h = self.x, self.s, self.z, self.ax, self.h
        L = np.zeros(len(x), np.float32); E = L.copy(); R = L.copy()
        w = .0060; self.D = L.copy(); self.C = L.copy(); self.grille = L.copy(); own = (self.pm == 0) & ~self.laser
        def add(d, m, k=1.0, rivets=None):
            nonlocal L, E, R
            m = m & own; a = np.abs(d)
            L = np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k)
            E = np.maximum(E, (1 - step(w * .6, w * 1.8, np.abs(d - w * 2.2))) * m * k)
            self.D = np.maximum(self.D, np.exp(-a / .036) * m * k)
            if rivets is not None:
                q = np.minimum(np.hypot(a - .032, ((rivets / .046) % 1 - .5) * .046), 9)
                R = np.maximum(R, (1 - step(.0038, .0082, q)) * m)
        def rect(a, b, a0, a1, b0, b1, m, k=.95):
            r = .026; qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
            near = m & own & (np.abs(d) < .07)
            add(np.where(near, d, 9), near, k)
            along = np.where(qx > qy, b, a)
            q = np.hypot(d + .023, ((along / .056) % 1 - .5) * .056)
            self.C = np.maximum(self.C, (1 - step(.0050, .0095, q)) * near)
        def grille(a, b, a0, a1, b0, b1, m, n):
            """slots for the air"""
            t = (a - a0) / (a1 - a0); q = m & own & (t > 0) & (t < 1) & (b > b0) & (b < b1)
            self.grille = np.maximum(self.grille, q * step(.12, .30, np.abs((t * n) % 1 - .5)) * 1.)
            rect(a, b, a0 - .035, a1 + .035, b0 - .035, b1 + .035, m)
        F = self.fus; along = np.abs(self.ny) < .85; girth = np.where(self.side, z, x)
        X = self.pod & self.side & (ax > .7); N = F & ~self.pod & ~self.back & self.side; K = self.back; U = F & self.up & ~K; B = F & self.down
        glass = (s > 1.80) & (s < 3.78) & (z > np.interp(s, (1.9, 2.3, 3.7), (-.29, -.20, -.10))) & (ax < .50)
        for q in FR: add(s - q, F & along & ~glass, 1, girth)
        # front: beside the cockpit heavy welded plates (titanium), below them the gun and boxes
        add(z + .30 + .020 * (s - 1), N & (s > NOSE) & (s < 4.6), 1, s); add(z + 1.08 - .05 * (2 - np.minimum(s, 2)), N & (s > NOSE) & (s < 9.0), 1, s)
        add(z + .72, N & (s > .95) & (s < 2.2), .9, s); add(z + .74, N & (s > 3.72) & (s < 4.6), .9, s)
        rect(s, z, 2.24, 3.66, -.98, -.37, N, 1)
        add(ax - .20, U & (s > .5) & (s < 1.80), 1, s); add(ax - .34, B & (s > .5) & (s < 9.2), 1, s); add(x, B & (s > 4.3) & (s < 9.5), .8, s)
        add(s - .37, F, 1, girth)
        # back
        add(ax - .20, K & self.up & (s > 4.4) & (s < 10.6), 1, s); add(z - np.interp(s, (3.72, 5, 7, 10.8), (.20, .20, .24, .30)), K & self.side & (s < 10.6), .9, s)
        # tail
        T_ = F & ~self.pod & (s > 10.4); add(z - .02, T_ & self.side & (s < 11.6), 1, s); add(z - .30, T_ & self.side & (s < 13.9), .9, s); add(z + .28 - .22 * (s - 11), T_ & self.side & (s < 12.9), .9, s); add(ax - .13, T_ & self.down & (s < 13.8), .9, s)
        # engine pods: big covers held by quick locks
        add(z + .30, X & (s > 5.1) & (s < 9.62), 1, s); add(z + .98 - .10 * np.maximum(0, s - 8), X & (s > 5.1) & (s < 9.62), 1, s)
        add(ax - .92, self.pod & self.down & (s > 5.1) & (s < 9.6), 1, s); add(ax - .78, self.pod & self.up & (s > 4.8) & (s < 9.6), .9, s)
        add(s - 4.66 - .16 * (-.02 - z) / 1.02, self.pod & (s < 5), 1, z)
        # wing
        W = self.wing & (np.abs(self.nz) > .45); fixed = W & ~self.flap; c = self.c; ch = geo.TE(ax) - LE(ax); O = fixed & (ax > 1.36)
        add((c - .135) * ch, O & (ax < 6.55), 1, ax); add((c - .40) * ch, O & (ax < 6.5), .9, ax); add((c - .62) * ch, O & (ax < 6.5), .9, ax); add(s - geo.HINGE(ax) + .10, O & (ax < 6.5), .8, ax)
        for q in RIBS: add(ax - q, fixed & (c > (.135 if q not in (1.36, 6.45) else 0)), 1, s)
        for q in (2.6,): add(ax - q, self.flap & W, .8, s)
        for q in (4.9, 5.5): rect(s, ax, 8.42, 8.60, q - .26, q + .26, self.flap)
        extra = np.minimum(np.abs((c - .27) * ch), np.abs((c - .51) * ch)); q = np.hypot(extra, ((ax / .055) % 1 - .5) * .055); R = np.maximum(R, (1 - step(.004, .0082, q)) * O * .9)
        for b0 in (1.69, 2.40, 3.17, 3.94, 4.69, 5.40, 6.1): R = np.maximum(R, (1 - step(.004, .0082, np.hypot(ax - b0, ((s / .055) % 1 - .5) * .055))) * O * (c > .135) * .9)
        for a0, a1, b0, b1 in ((6.75, 7.10, 1.50, 1.86), (7.35, 7.65, 2.2, 2.58), (6.95, 7.25, 2.95, 3.35), (7.45, 7.72, 3.72, 4.10), (7.10, 7.36, 4.5, 4.86), (7.55, 7.78, 5.25, 5.58), (7.55, 7.75, 5.95, 6.25)): rect(s, ax, a0, a1, b0, b1, fixed)
        # pods at the tips: nose light, split air brake
        T = self.tip; add(s - 7.40, T, .9, girth); add(s - 8.42, T, 1, girth); add(z - geo.TZ, T & (s > 8.42) & self.side, 1, s); add(s - 7.95, T, .8, girth)
        for q in (.55, 1.35): add(s - LE(ax) - q, self.pyl & self.side & (z > WZ(ax) - .5), .7, z)
        T = self.stab; add((s - 11.62 - .372 * (ax - .42) - .17) * .93, T, .9, ax); add(s - 12.52, T & (ax < 2.2), .8, ax)
        for q in (.95, 1.5, 2.05): add(ax - q, T & (s > 11.80 + .372 * (ax - .42)), .9, s)
        # fin
        V = self.fin; fl, ft = geo.FLE(h), geo.FTE(h); self.fl, self.ft = fl, ft
        add((s - fl - .22) * .81, V & (h < 2.36), .9, h)
        for q in (.60, 1.05, 1.52, 1.985, 2.36): add(h - q, V & (s > fl + .20) & ~self.rud, .9, s)
        add((s - fl - (ft - fl) * .42) * .95, V & ~self.rud & (h < 2.36), .8, h); add(s - 12.28, V & ~self.rud & (h > .6) & (h < 1.98), .8, h); add(h - 1.52, self.rud, 1, s); add(s - 12.90, self.rud & (h < 1.3), .8, h)
        tx, ts, tz = geo.TANK_AT
        for q in (.60, 1.45, 2.75, 3.55): add(s - ts - q, self.tank, .9, np.arctan2(z - tz, ax - tx) * .26)
        add(z - tz, self.tank & (s > ts + .6) & (s < ts + 3.55), .7, s)
        # hatches
        for a0, a1, b0, b1 in ((1.08, 1.44, -1.00, -.80), (1.66, 2.08, -1.02, -.80), (1.70, 2.05, -.64, -.42), (3.84, 4.24, -1.02, -.80), (3.86, 4.20, -.66, -.36), (1.05, 1.42, -.62, -.50)): rect(s, z, a0, a1, b0, b1, N)
        for a0, a1, b0, b1 in ((5.25, 5.62, -.62, -.40), (5.90, 6.28, -.92, -.60), (6.55, 7.00, -.90, -.45), (7.25, 7.68, -.70, -.42), (7.95, 8.38, -.92, -.50), (4.92, 5.08, -.80, -.66)): rect(s, z, a0, a1, b0, b1, X)
        for a0, a1, b0, b1 in ((10.85, 11.18, .07, .25), (11.42, 11.80, -.16, .04), (12.02, 12.42, .0, .10), (12.75, 13.05, .33, .43), (13.28, 13.70, .02, .22)): rect(s, z, a0, a1, b0, b1, T_ & self.side)
        for a0, a1, b0, b1 in ((4.55, 4.95, .03, .16), (6.55, 7.05, .03, .16), (8.05, 8.45, .03, .16), (9.35, 9.8, .03, .16)): rect(s, ax, a0, a1, b0, b1, K & self.up)
        for a0, a1, b0, b1 in ((1.45, 1.95, .05, .27), (2.35, 2.75, .05, .28), (4.6, 5.1, .06, .28), (5.75, 6.0, .06, .28), (6.35, 6.85, .06, .28), (7.35, 7.85, .06, .28), (8.2, 8.7, .06, .28)): rect(s, ax, a0, a1, b0, b1, B)
        for a0, a1 in ((5.25, 5.85), (7.95, 8.42), (8.65, 9.0)): rect(s, ax, a0, a1, .66, .86, self.pod & self.down); rect(s, ax, a0, a1, .98, 1.14, self.pod & self.down)
        rect(s, x, 2.95, 4.15, -.225, .225, B, 1); add(x, B & (s > 2.95) & (s < 4.15), 1)
        rect(s, ax, 6.10, 7.72, .53, 1.10, F & self.down, 1)
        grille(s, z, 7.74, 7.90, -.36, -.16, X, 4) ; grille(s, z, 9.72, 9.94, -.92, -.62, X, 5)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(z, (-1.08, -.74, -.30, .02, .24)) * 101) * (F | self.tip) + np.digitize(ax, (.20, .34, .92)) * 31 * F * ~self.side + np.digitize(h, (.60, 1.05, 1.52, 1.985, 2.36)) * 101 * self.fin + (s > fl + (ft - fl) * .42) * 53 * self.fin + self.pod * 991 + self.back * 577 \
            + (np.digitize(ax, RIBS) * 13 + np.digitize(c, (.135, .40, .62)) * 57) * self.wing + np.digitize(ax, (.95, 1.5, 2.05)) * 71 * self.stab + self.ob * 977 + (x > 0) * 5 + self.up * 13 * (self.wing | self.stab)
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
        # smoke of the gun along the lower left side of the nose
        d = np.hypot((x + .26) / 1.0, (z + 1.27) / .8)
        c = mix(c, col('1f2023'), .85 * np.exp(-(d / (.15 + .055 * s))**2) * step(.45, .80, s) * (1 - step(1.2, 4.2, s)) * self.fus * np.clip(.40 + .95 * self.streak, 0, 1))
        # exhaust: end of the pods, sides of the tail behind them
        c = mix(c, col('3a3835'), .50 * step(9.55, 10.25, s + .5 * (self.streak - .5)) * self.pod)
        c = mix(c, col('6a655e') * (1 + .3 * (self.streak - .5))[:, None], .85 * self.bare)
        tail = self.fus & ~self.pod & (s > 10.2)
        c = mix(c, col('33312e'), .58 * step(.36, .64, self.long) * tail * (1 - step(-.12, .12, z - .10 * (s - 10.4))) * (1 - step(11.8, 13.6, s)))
        c = mix(c, col('2c2a28'), .34 * wear * step(.55, .76, self.streak) * (self.down & self.fus) * step(4.5, 6.5, s))
        c = mix(c, col('2c2a28'), .40 * wear * step(.45, .7, self.streak) * (self.pod & self.side) * (z > -.94) * (z < -.60) * step(9.9, 9.95, s))
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.18, .03, hs) * (1 - step(.02, .60, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, col('6a6152'), .30 * wear * step(.45, .7, self.mid) * self.fus * (z < -1.1) * (s > 4.2) * (s < 9))          # dust from rough runways
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .5) * (ax < 1.9) * (s > 5.3) * (s < 8.6))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .27 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col('1a1c1f'), self.grille * .88)
        lip = self.pod & (self.ny > .55) & (s < 4.75)
        c = mix(c, col(metal), wear * .75 * np.maximum(self.chips(), lip * step(.42, .6, self.fine) * .7))
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        out = self.pm == 0; ch = self.chips() * ~self.laser
        h = -.0032 * self.L - .0009 * self.R - .0011 * self.C - .004 * self.grille
        h = h + out * ~self.laser * (.0043 * (self.fbm(2.0, 2, 61) - .5) * self.fus + .0027 * (self.fbm(2.7, 2, 71) - .5) + .00035 * (self.fine - .5) + .0005 * (self.tone - .5) * (1 - self.L) - .0009 * ch) - .004 * self.laser
        self.relief(h.astype(np.float32), f'{OUT}/paint_normal.png')
        q = .51 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L + .2 * self.grille - .08 * self.bare
        q = q * (1 - ch) + .34 * ch
        for m, v in ((self.steel, .38), (self.laser, .07), (self.pm == 15, .12), (self.pm == 5, .7)): q = np.where(m, v, q)
        self.save(np.clip(q, .06, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, np.where(self.laser, 0, np.maximum(ch * .9 * out, .70 * self.bare))), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1); s, ax = self.s, self.ax
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(4.75, 6.3, s)
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c); c = np.where((self.pm == 15)[:, None], col('e6e2d2')[None], c)
        c = np.where(self.laser[:, None], col('0b1a20')[None], c)
        c = mix(c, col('525a62'), self.laser * ((np.abs(s - .165) < .006) | (ax > .128 + .36 * s) | (s < .045)) * 1.)
        w = prof(geo.CANOPY, 1, s); sill = np.interp(s, [q[0] for q in geo.CANOPY], [geo.half(q[0], True, q[1]) for q in geo.CANOPY])
        deck = self.fus & (s > 1.98) & (s < geo.S0 - .003) & (((ax < w - .030) & (self.nz > .1) & (self.z < sill + .05)) | ((self.nz < -.2) & (self.z > .15)))
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='125', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]; u = (s - sc) / w
            return self.decal(c, img, color, where, np.where(right, .5 - u, .5 + u), .5 - (z - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(11.71, 1.74, .64, n, ink, F, big); c = on_side(11.56, 1.28, .50, marks.text('SF ' + number, 70), ink, F, big)
        lo, hi = 2.40, 2.62; m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, marks.checks(9, 2, 24), band or ink, F, np.clip((s - self.fl) / (self.ft - self.fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / (w * r.shape[0] / r.shape[1]), big)
        c = on_wing(-4.75, 7.42, 1.12, self.wing & self.up & ~self.flap, 1); c = on_wing(5.95, 7.62, .80, self.wing & self.down & ~self.flap, -1)
        N = self.fus & self.side & ~self.pod & (s < 4.5); X = self.pod & self.side & (ax > .7); T = self.fus & self.side & ~self.pod & (s > 10.4)
        c = on_side(9.12, -.68, .66, r, ink, X, big)
        c = on_side(3.02, -.66, .74, n, ink, N, big)
        for sc, zc, a, b, m in ((4.05, -.24, .40, .055, N), (1.98, -.36, .30, .05, N), (11.55, .13, .46, .055, T)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2); c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 12.05) < .20) & (np.abs(h - 2.18) < .028); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'; dg = marks.text('DANGER', 60)
        c = on_side(2.55, -.26, .12, t, red, N, .85); c = on_side(3.52, -.24, .30, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        c = on_side(1.22, -1.14, .26, dg, red, N, .85)
        c = on_side(4.98, -.44, .30, dg, red, X, .85); c = on_side(4.98, -.53, .28, marks.text('JET INTAKE', 50), red, X, .85); c = on_side(4.98, -.33, .12, t, red, X, .85)
        c = on_side(10.02, -.52, .24, marks.text('HOT', 50), red, X, .7)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((1.26, -.76), (1.87, -.76), (4.04, -.77), (4.03, -.33)): c = on_side(q, zz, .13, sv, ink, N, .55)
        for q, zz in ((6.09, -.56), (6.77, -.41), (8.16, -.46)): c = on_side(q, zz, .13, sv, ink, X, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (1.75, 3.0, 4.6, 5.6): c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .34, .5 + (s - geo.HINGE(xc) - .16) / .058, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 1.4 * e) / .30, .5 + (s - 12.92) / .052, .6)
        walk = self.wing & self.up & ~self.flap & (np.abs(ax - 1.95) < .012) & (self.c > .14) & ((s / .12) % 1 < .6); c = np.where(walk[:, None], c * .55, c)
        tip = self.tip & (s > 7.14) & (s < 7.38) & (ax > 7.02)
        c = np.where((tip & (x < 0))[:, None], col('c81e1e')[None], c)
        return np.where((tip & (x > 0))[:, None], col('17a34a')[None], c)


def detail():
    D = Sheet('Detail'); n = len(D.x)
    base = {1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '565d64', 7: '76835f', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16110e', 12: '5c5650', 13: '6a6e72', 14: 'b9bdc0', 15: 'fff4d8', 16: '8a7f5e', 17: '596052', 18: 'c9a227'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2)
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    # exhaust: burnt metal, soot inside
    m = D.of('Exhaust') & (D.pm == 12); t = np.clip((D.s - geo.ES) / .28, 0, 1)
    heat = mix(np.tile(col('77716a'), (n, 1)), col('4f4740'), step(.2, 1, t + .5 * (st - .5))); heat = mix(heat, col('6a5a68'), .40 * np.exp(-((t - .62) / .14)**2)); heat = mix(heat, col('8a6a48'), .35 * np.exp(-((t - .30) / .10)**2))
    c[m] = heat[m]; c = c * (1 + .5 * (st - .5) * m)[:, None]
    c = mix(c, col('2c2622'), D.of('Exhaust') * (D.pm == 11) * step(10.2, 10.7, D.s) * .8)
    # rockets: coloured bands
    for i in range(1, 7):
        _, s0, _, L, _, kind = geo.ROCKETS[(i - 1) // 2]; r = D.of(f'Rocket{i}'); u = (D.s - s0) / L; w = r & (D.pm == 2)
        if kind == 'ground': c = np.where(w[:, None], col('c3c8c8')[None] * (1 + .2 * (f - .5) + .18 * (st - .5))[:, None], c)
        for u0, u1, h in (((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')) if kind == 'heat' else ((.255, .272, 'b08a1e'), (.50, .515, '6b4a2a'))): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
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
    q = q + .28 * (st - .5) + .22 * (f - .5) + .25 * m * step(.55, 1, t)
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
