"""Paints the F-4E.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the F-4E, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]
EX, EZ = geo.EX, geo.EZ
NOSE = p18.NOSE = 1.41
FR = (1.41, 2.10, 2.75, 3.30, 3.90, 4.70, 5.45, 6.30, 7.20, 8.05, 8.95, 9.85, 10.75, 11.60, 12.45, 13.25, 14.05, 14.90, 15.70, 16.55, 17.40)
RIBS = (1.75, 2.35, 2.95, 3.55, 4.12, 4.75, 5.30)
BAYS = ((5.60, 9.20, .42), (9.90, 13.50, .50))        # where the Sparrows lie half inside the belly


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.stab, self.flap, self.rud, self.tank, self.door = self.of('Stab'), self.of('Flaperon', 'Aileron'), self.of('Rudder'), self.of('Tank'), self.of('Door')
        self.h = z.copy()                    # height along the fin
        self.fin = self.rud | (body & (ax < .105) & (s > 13.7) & (z > np.interp(s, (13.7, 16, 17, 18.6), (1.755, 1.715, 1.685, 1.60))) & ((np.abs(self.nx) > .4) | (z > 1.86)))
        wz = geo.WZ(ax); edge = np.interp(s, (7, 8.5, 10.5, 12.5), (1.385, 1.300, 1.262, 1.245))
        self.pyl = body & (ax > 1.70) & (s < 12.2) & (z < wz - .105) & (z > -.80)
        self.wing = self.flap | (body & (ax > edge) & (s > 7.0) & (s < 14.3) & (z > wz - .16) & (z < wz + .17) & ~self.pyl)
        self.fus = body & ~self.wing & ~self.fin & ~self.pyl
        self.trunk = self.fus & (ax > .60) & (s > 4.7) & (s < 14.35) & (z < 1.22) & ((ax > .665) | (s > 6.4))             # intakes and engines
        self.boom = self.fus & (s > 14.1) & ~self.trunk
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        # bare metal: the tail behind the nozzles and the inner half of the tail planes, as on the real jet
        self.hot = (self.boom & (s > 14.2) & (z < 1.03 + .035 * (s - 14.2))) | (self.stab & (ax < 1.22))
        self.bay = sum(np.exp(-(np.maximum(np.abs(ax - m) - .12, 0) / .025)**2) * step(a - .1, a + .4, s) * (1 - step(b - .15, b, s)) for a, b, m in BAYS) * (self.fus & self.down & (z < -.12))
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
        cw = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY]); top = np.interp(s, [q[0] for q in geo.BODY], [q[2] for q in geo.BODY])
        hood = (s > 3.2) & (s < 6.80) & (ax < cw + .05) & (z > np.interp(s, (3.2, 4.0, 5.0, 6.0, 6.8), (.88, .98, 1.06, 1.14, 1.20)))
        for q in FR: add(s - q, F & along & ~hood, 1, girth)
        add(s - 5.455, hood, .8, girth)                                                       # joint of the two canopies
        # front fuselage
        add(z - .42 - .05 * (s - 1.4), N & (s > NOSE) & (s < 6.6), 1, s); add(z + .02, N & (s > NOSE) & (s < 6.3), 1, s)
        add(ax - .27, B & (s > 3.75) & (s < 13.2) & (ax < .5), 1, s)
        gun = F & (s > 1.1) & (s < 3.75) & (z < -.335); add(z + .345, F & (s > 1.2) & (s < 3.6) & (ax < .3), .9, s); self.gun = gun
        for q in (1.62, 2.42): add(s - q, gun, .9, x)
        # back and boxes of the engines
        add(z - 1.40, S & (s > 6.9) & (s < 17.8) & ~hood, 1, s); add(ax - .20, U & (s > 6.9) & (s < 18.0) & (z > 1.5), .9, s)
        add(ax - .98, U & (s > 5.9) & (s < 13.9) & (z < 1.25), 1, s)
        add(z - .92, X & (s > 5.9) & (s < 13.2), 1, s); add(z - .40, X & (s > 5.6) & (s < 14.2), 1, s); add(z + .10, X & (s > 5.6) & (s < 7.4), 1, s); add(z + .10, X & (s > 12.8), .8, s)
        add(ax - .70, B & (s > 6.0) & (s < 14.0), 1, s); add(ax - 1.05, B & (s > 6.0) & (s < 14.0), 1, s)
        # tail behind the engines: edge of the bare metal and its plates
        O = self.boom
        add(z - 1.03 - .035 * (s - 14.2), O, 1, s); add(z - .72 - .16 * (s - 14.2), O & self.hot & (s < 17), .9, s); add(z - .36 - .20 * (s - 14.2), O & self.hot & (s < 16.2), .9, s)
        for q in (14.48, 15.28, 16.1, 16.95): add(s - q, O & self.hot, .7, z)
        # wing: front edge that folds down, spars, ribs, fold
        W = self.wing & (np.abs(self.nz) > .5); le = geo.LE(ax); te = geo.TE(ax); ch = (s - le) / (te - le)
        add((s - le - .40) * .68, W & (ax < 5.7) & (ax > 1.4), 1, ax)
        add((ch - .32) * 3, W & ~self.flap & (ax < 5.75), .9, ax); add((ch - .52) * 3, W & ~self.flap & (ax < 5.75), .9, ax)
        add(s - geo.HINGE(ax) + .10, W & ~self.flap & (ax < 4.08), .8, ax)
        add(s - (te - .34), W & (ax > 4.2) & (ax < 5.6), .8, ax)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + .38), 1, s)
        add(ax - 4.165, W, .9, s)
        for q in (1.95, 3.35): add(ax - q, self.flap & W, .8, s)
        for q in (2.35, 3.55): add(ax - q, W & (s < le + .40), .8, s)
        T = self.stab; k = (ax - geo.SX) / math.cos(geo.DROP) + geo.SX; sl = 16.08 + .86 * (k - .46)
        add((s - sl - .30) * .75, T & (ax > .5), .9, ax); add(ax - 1.22, T, 1, s)
        for q in (.80, 1.70, 2.15): add(ax - q, T & (s > sl + .30), .8, s)
        add(s - 17.72 - .15 * ax, T & (ax < 2.2), .7, ax)
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin; rh = geo.RHINGE(h)
        add((s - fl - .42) * .45, V & (h < 3.36), .9, h); add(h - 3.40, V, .8, s)
        for q in (2.04, 2.41, 2.95): add(h - q, V & (s > fl + .9) & ~self.rud, .9, s)
        add((s - fl - (rh - fl) * .55) * .7, V & ~self.rud & (h < 3.05), .7, h); add(s - rh + .10, V & ~self.rud & (h < 3.04) & (h > 1.76), .7, h)
        add(h - 2.41, self.rud, .8, s)
        # hatches: nose, intakes, engines, back, belly, wing
        for a0, a1, b0, b1 in ((2.85, 3.20, .10, .40), (4.02, 4.58, .06, .40), (3.44, 3.72, .64, .80), (1.55, 1.90, .10, .30), (4.05, 4.5, -.22, -.08), (3.42, 3.62, .10, .26)):
            rect(s, z, a0, a1, b0, b1, N)
        for a0, a1, b0, b1 in ((7.40, 7.72, 1.48, 1.62), (10.05, 10.62, 1.46, 1.66), (13.45, 13.72, 1.47, 1.60)): rect(s, z, a0, a1, b0, b1, N & ~hood)
        for a0, a1, b0, b1 in ((6.50, 6.92, .50, .74), (6.55, 7.05, -.02, .24), (7.42, 7.66, .14, .30), (9.15, 9.72, .16, .33), (9.98, 10.62, .50, .84), (11.80, 12.12, .16, .32), (11.80, 12.32, .56, .82), (12.65, 12.95, .50, .68), (13.40, 13.9, .02, .32)): rect(s, z, a0, a1, b0, b1, X)
        for a0, a1, b0, b1 in ((7.35, 7.9, .80, .95), (8.2, 8.8, 1.02, 1.16), (9.1, 9.7, .78, .95), (10.95, 11.45, .78, .95), (11.75, 12.3, 1.01, 1.14)): rect(s, ax, a0, a1, b0, b1, U & (z < 1.25))
        for a0, a1, b0, b1 in ((9.98, 11.25, .74, 1.02), (12.60, 13.10, .74, 1.02), (6.45, 7.05, .74, 1.0), (7.4, 7.9, 1.08, 1.24)): rect(s, ax, a0, a1, b0, b1, B)
        for q in RIBS[:-1]:
            a = q + .10; rect(s, ax, geo.LE(a + .36) + .50, geo.LE(a + .36) + .80, a, a + .36, W & ~self.flap & (ax < 5.2))
        for q in (7.7, 9.3, 10.9, 12.0): rect(s, x, q, q + .30, -.15, .15, U & (z > 1.6))              # filler caps on the back
        grille(ax, s, .84, 1.24, 6.02, 6.30, U & (z < 1.25), 9)                                  # the air of the intake wall leaves here
        grille(s, z, 12.72, 13.0, 1.00, 1.10, X | U & self.trunk, 5); grille(s, z, 8.35, 8.6, 1.50, 1.62, N, 4)
        # small holes that suck the slow air off the intake wall
        plate_ = self.trunk & self.side & (ax < .95) & (s > 5.15) & (s < 5.95) & (z > -.08) & (z < .95) & ~self.intake
        q = np.hypot((s / .036) % 1 - .5, (z / .036) % 1 - .5); self.grille = np.maximum(self.grille, plate_ * (1 - step(.20, .32, q)) * .75); rect(s, z, 5.12, 5.98, -.12, .98, plate_)
        rect(s, x, 3.66, 5.05, -.25, .25, B, 1); add(x, B & (s > 3.66) & (s < 5.05), 1)
        rect(s, ax, 10.42, 11.30, 1.45, 2.90, W & self.down, 1); add(ax - 2.32, W & self.down & (s > 10.42) & (s < 11.30), 1)
        for a, b, m_ in BAYS: rect(s, ax, a, b, m_ - .15, m_ + .15, B, .8)
        tx, ts, tz = geo.TANK_AT                                                           # tanks
        for q in (.62, 1.75, 2.62, 3.75): add(s - ts - q, self.tank & (z < tz + .5), 1, z)
        add(z - tz, self.tank & self.side, .8, s)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(ax, (.27, .70, 1.05)) * 31 + np.digitize(z, (-.10, .40, .92, 1.40)) * 101) * ~self.wing * ~self.fin + np.digitize(h, (2.04, 2.41, 2.95, 3.40)) * 101 * self.fin \
            + (np.digitize(ax, RIBS) * 13 + np.digitize(ch, (.12, .32, .52)) * 57) * self.wing + self.ob * 977 + (x > 0) * 5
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
        c = mix(c, m, self.hot * .96)
        c = mix(c, col('2a2826'), .62 * (1 - step(14.4, 16.9, s + 1.3 * (self.long - .5))) * step(.25, .6, self.streak * .6 + self.mid * .4) * (self.hot & self.boom) * (z < .95))
        c = mix(c, col('24262a'), .55 * step(1.05, 1.2, s) * (1 - step(1.3, 3.0, s)) * self.gun * (.7 + .6 * self.streak))
        core = self.trunk & (s > 12)
        c = mix(c, col('3a3835'), .55 * step(13.3, 14.3, s + .7 * (self.streak - .5)) * core)
        c = mix(c, col('6d6660'), .30 * step(12.4, 13.8, s + 1.2 * (self.long - .5)) * core)
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(8, 11, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        c = mix(c, col('23252a'), .74 * self.bay)                          # places of the big rockets in the belly
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .65) * (ax < 2.4) * (s > 6) * (s < 13) * (self.fus | self.wing))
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
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .16 * step(13.3, 14.3, self.s) * self.trunk
        q = np.where(self.hot, .44 + .30 * (self.streak - .5) + .20 * (self.fine - .5), q); q = np.where(self.steel, .38, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, np.maximum(ch * .9, .62 * self.hot * (1 - .5 * step(.5, .72, self.streak)))), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1); s = self.s
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(6.0, 8.2, s - geo.RAKE * np.clip((geo.ZT - self.z) / 1.25, 0, 1))
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c)
        w = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        top = np.interp(s, [q[0] for q in geo.BODY], [q[2] for q in geo.BODY])
        deck = self.fus & (s > 3.32) & (s < 6.66) & (self.ax < w - .035) & (self.nz > .1) & (self.z > .85) & (self.z < top + .004)
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='104', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - (z - zc) / hh, k)
        def on_fin(sc, hc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]; u = (s - sc) / w
            return self.decal(c, img, color, where, np.where(right, .5 - u, .5 + u), .5 - (h - hc) / hh, k)
        c = mix(c, col('33373d'), (self.fus & (s < NOSE)) * .88)                      # the cover of the radar is dark
        F = self.fin; n = marks.text(number, 120)
        c = on_fin(16.86, 2.68, .92, n, ink, F, big)
        c = on_fin(16.25, 2.225, .66, marks.text('SF ' + number, 70), ink, F, big)
        lo, hi = 3.08, 3.37; q = marks.checks(9, 3, 24); fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        c = on_wing(-3.15, 10.75, 1.45, self.wing & self.up & ~self.flap, 1)
        c = on_wing(4.85, 12.35, 1.05, self.wing & self.down & ~self.flap, -1)
        N = self.fus & self.side & ~self.trunk & (s < 7); X = self.trunk & self.side
        c = on_side(8.55, .60, 1.05, r, ink, X, big)
        c = on_side(2.42, .235, .56, n, ink, N, big)
        for sc, zc, a, b, m in ((3.10, -.02, .55, .07, N), (11.1, .66, .62, .075, X), (4.28, .70, .40, .055, N)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 17.25) < .20) & (np.abs(h - 3.01) < .028); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        for sc, zc, w in ((4.62, .93, .11), (5.62, .99, .10)): c = on_side(sc, zc, w, t, red, N, .85)
        # warning in front of the intake: red edge, triangle, words
        m = X & (np.abs(s - 6.12 - geo.RAKE * np.clip((geo.ZT - z) / 1.25, 0, 1)) < .022) & (z > -.12) & (z < 1.0) & (ax > 1.2); c = np.where(m[:, None], c * .25 + col(red)[None] * .75, c)
        c = on_side(6.72, .945, .38, marks.text('DANGER', 60), red, X, .85); c = on_side(6.72, .86, .36, marks.text('AIR INTAKE', 50), red, X, .85)
        c = on_side(7.12, .90, .15, t, red, X, .85)
        c = on_side(3.62, .52, .27, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((3.02, .05), (4.27, .43)): c = on_side(q, zz, .13, sv, ink, N, .55)
        for q, zz in ((6.70, .45), (9.4, .11), (10.3, .45), (12.05, .51)): c = on_side(q, zz, .14, sv, ink, X, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (1.95, 3.35):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .38, .5 + (s - geo.HINGE(xc) + .19) / .062, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 1.62 * e) / .32, .5 + (s - 18.08) / .055, .6)
        # lamps on the wing tips
        tip = self.wing & (ax > 5.70) & (s < geo.LE(ax) + .40)
        c = np.where((tip & (x < 0))[:, None], col('c81e1e')[None], c)
        return np.where((tip & (x > 0))[:, None], col('17a34a')[None], c)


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
    pet = .5 - np.abs(.5 - np.abs(((turn / (2 * math.pi) * 24) - .04) % 1))      # 0 = middle of the gap between two petals
    c = c * (1 - .60 * (1 - step(.025, .055, pet)) * (m & (D.s > 13.13)))[:, None]
    for q in (13.12, 13.388, 13.455): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(D.s - q))) * m)[:, None]
    c = c * (1 + .5 * (st - .5) * m)[:, None]
    # inside: soot with a warm glow deep in the engine
    ins = noz & (D.pm == 11); c = mix(c, col('3a332e'), ins * step(13.6, 14.3, D.s) * .8); c = c * (1 - .4 * (1 - step(.01, .04, pet)) * ins)[:, None]
    c = mix(c, col('ff8a2a'), ins * (1 - step(13.06, 13.24, D.s)) * .75)
    # rockets: coloured bands
    for i in range(1, 9):
        _, s0, _, L, _, kind = geo.ROCKETS[(i - 1) // 2]; q = D.ob == D.names.index(f'Rocket{i}')
        u = (D.s - s0) / L; w = q & (D.pm == 2)
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in {'aim9': (.08, .20, .32, .52, .78), 'aim7': (.145, .33, .50, .66, .84)}[kind]: c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind == 'aim7': c = mix(c, col('cfd3d4'), (q & (D.pm == 13)) * .75)
    bm = D.of('Bomb') & (D.pm == 17); c = mix(c, col('6d7466'), bm * step(.45, .65, st) * .5); c = mix(c, col('8b8f8a'), bm * D.edge * .5)
    # screens
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    level = .45 + np.where(D.s > 4.6, geo.CREW[1][1], geo.CREW[0][1])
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
    metal = (np.isin(D.pm, (3, 12, 14)) | (D.pm == 13) & D.of('Rocket1', 'Rocket2', 'Rocket3', 'Rocket4')).astype(np.float32)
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
