"""Paints the Tornado.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the Tornado, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]
EX, EZ = geo.EX, geo.EZ
NOSE = p18.NOSE = 1.55
FR = (1.55, 2.02, 2.60, 3.28, 3.95, 4.70, 5.35, 6.05, 6.90, 7.60, 8.40, 9.20, 9.95, 10.70, 11.40, 12.05, 12.62)
RIBS = (2.75, 3.35, 4.00, 4.70, 5.35, 6.00)
SPOIL = (2.60, 3.45, 4.35)            # the plates on the wing that stand up in a turn


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.stab, self.flap, self.rud, self.tank, self.door = self.of('Stab'), self.of('Flaperon'), self.of('Rudder'), self.of('Pylon', 'Pod'), self.of('Door')
        self.h = z.copy()                    # height along the fin
        back = np.interp(s, [q[0] for q in geo.BACK], [q[3] for q in geo.BACK])
        self.fin = self.rud | (body & (ax < .20) & (s > 9.33) & (z > back + .012))
        self.wing = self.flap | self.of('Wing')
        self.glove = body & (s > 6.0) & (s < 10.0) & (ax > 1.525) & (np.abs(z) < .16)
        self.pyl = body & (s > 5.9) & (s < 10.3) & (np.abs(self.nx) > .8) & (ax > .44) & (ax < .60) & (z < -1.0)
        self.fus = body & ~self.fin & ~self.pyl
        self.trunk = self.fus & (s > 4.7) & (s < 13.35) & (ax > np.interp(s, (4.7, 6.6, 7.6, 9, 11, 12.5), (.81, .81, .66, .48, .36, .29)))             # intakes and engines
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.hot = self.trunk & (s > 12.62)          # the shells that turn the thrust forward after landing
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
        hood = (s > 2.3) & (s < 6.0) & (ax < cw + .05) & (z > np.interp(s, (2.3, 3.3, 4.3, 5.3, 6.0), (-.17, -.10, -.03, .01, .03)))
        for q in FR: add(s - q, F & along & ~hood, 1, girth)
        add(s - 4.76, hood, .8, girth)
        # front fuselage
        add(z + .44 - .05 * (s - 1.6), N & (s > NOSE) & (s < 6.2), 1, s); add(z + .86, N & (s > NOSE) & (s < 6.2), 1, s)
        add(ax - .30, B & (s > NOSE) & (s < 12.0) & (ax < .5), 1, s)
        # back and boxes of the engines
        add(z - .34, S & (s > 6.0) & (s < 13.4) & ~hood, 1, s); add(ax - .17, U & (s > 6.0) & (s < 13.6) & (z > .42), .9, s)
        add(ax - .62, U & (s > 7.7) & (s < 12.6) & (z < .42), 1, s); add(ax - 1.02, U & (s > 5.0) & (s < 12.6) & (z < .42), 1, s); add(ax - 1.30, U & (s > 4.95) & (s < 10.0), .9, s)
        add(z + .20, X & (s > 5.1) & (s < 12.6), 1, s); add(z + .56, X & (s > 5.6) & (s < 12.6), 1, s)
        add(ax - .78, B & (s > 6.3) & (s < 12.6), 1, s); add(ax - 1.06, B & (s > 6.6) & (s < 11.4), .9, s)
        # shells of the thrust turner: a slanted joint, hinge line
        add(s - 12.86, self.hot, .8, girth); add(z - geo.EZ, self.hot & self.side, 1, s); add(np.hypot(s - 12.98, z - geo.EZ) - .085, self.hot & self.side, .9)
        # glove and cover of the pivot
        gl = self.glove; add(np.hypot(ax - geo.PX, s - geo.PS) - .52, F & (ax > 1.45) & (np.abs(z) < .17), .9); add(np.hypot(ax - geo.PX, s - geo.PS) - .13, gl, .9)
        add((s - 6.66 - 1.76 * (ax - 1.46) - .30) * .5, gl & (s < 8.3), .9, s)
        # wing: slat, spars, ribs, plates, flap in four parts
        W = self.wing & (np.abs(self.nz) > .5); le = geo.LE(ax); te = geo.TE(ax); ch = (s - le) / (te - le)
        add(s - le - .20, W & (ax > 2.45) & (ax < 6.62), 1, ax)
        add((ch - .42) * 1.7, W & ~self.flap & (ax > 2.45) & (ax < 6.5), .85, ax)
        sp = W & self.up & ~self.flap & (ax > SPOIL[0]) & (ax < SPOIL[-1]); add((ch - .585) * 1.7, sp, .95, ax)
        for q in SPOIL: add(ax - q, W & self.up & ~self.flap & (ch > .585), .95)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + .20) & ((ch < .585) | (ax > SPOIL[-1]) | self.down), 1, s)
        for q in (3.40, 4.40, 5.42): add(ax - q, self.flap & W, .9, s)
        for q in (3.35, 4.70, 5.85): add(ax - q, W & (s < le + .20), .8, s)
        add(ax - 6.62, W, .9, s)
        T = self.stab
        add((s - geo.SL(ax) - .34) * .57, T, .9, ax)
        for q in (1.60, 2.15, 2.70): add(ax - q, T & (s > geo.SL(ax) + .34), .8, s)
        add(s - geo.ST(ax) + .30, T & (ax < 3.2), .7, ax)
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin; rh = geo.RHINGE(h); Q = V & ~self.rud
        add((s - fl - .36) * .58, Q & (h > 1.42) & (h < 2.95), .9, h); add(h - 3.10, V, .5, s)
        for q in (1.42, 1.90, 2.41): add(h - q, Q & (s > np.maximum(fl + .36, 11.5)), .9, s)
        add((s - fl - (rh - fl) * .58) * .6, Q & (h < 2.95) & (h > .8), .7, h); add(s - rh + .10, Q & (h < 2.41) & (h > .8), .7, h)
        add(s - 10.33, Q & (h < 1.3), 1, h); add(s - 11.45, Q & (h < 1.42), .9, h); add(h - .80, Q & (s > 9.8) & (s < 14.3), .9, s)
        add(h - 1.60, self.rud, .8, s)
        grille(s, z, 11.62, 12.22, .90, 1.08, Q & self.side, 9)                        # the air of the cooler leaves here
        # hatches
        for a0, a1, b0, b1 in ((2.10, 2.48, -.74, -.52), (2.75, 3.10, -.76, -.52), (1.68, 1.92, -.62, -.48), (3.45, 3.72, -.30, -.16), (5.42, 5.80, -1.14, -.94)): rect(s, z, a0, a1, b0, b1, N)
        for a0, a1, b0, b1 in ((6.20, 6.56, .37, .47), (8.55, 9.05, .37, .47), (11.55, 11.95, .37, .46)): rect(s, z, a0, a1, b0, b1, N & ~hood)
        for a0, a1, b0, b1 in ((6.25, 6.75, -.50, -.27), (7.02, 7.42, -.14, .0), (7.78, 8.25, -.50, -.28), (8.55, 9.05, -.80, -.62), (9.32, 9.80, -.48, -.27), (10.10, 10.55, -.15, .02), (10.85, 11.25, -.50, -.28), (11.55, 11.92, -.46, -.28)): rect(s, z, a0, a1, b0, b1, X)
        for a0, a1, b0, b1 in ((5.50, 5.90, 1.06, 1.26), (7.75, 8.20, .70, .95), (8.60, 9.05, 1.08, 1.25), (9.35, 9.80, .68, .96), (10.12, 10.55, .70, .96), (10.85, 11.28, .40, .57), (11.55, 11.95, .68, .94)): rect(s, ax, a0, a1, b0, b1, U & (z < .42))
        for a0, a1, b0, b1 in ((10.12, 10.60, .36, .70), (10.85, 11.30, .36, .70), (11.55, 11.95, .36, .70), (7.0, 7.45, .84, 1.0), (5.42, 5.85, 1.0, 1.3)): rect(s, ax, a0, a1, b0, b1, B)
        for q in RIBS[:-1]:
            a = q + .12; rect(s, ax, geo.LE(a + .36) + .26, geo.LE(a + .36) + .46, a, a + .36, W & ~self.flap)
        for q in (6.55, 9.05, 10.1, 11.0): rect(s, x, q, q + .26, -.12, .12, U & (z > .46))              # filler caps on the back
        grille(ax, s, .70, 1.0, 7.0, 7.32, U & (z < .42), 7); grille(s, z, 12.22, 12.48, -.36, -.20, X, 5)
        # doors in front of the lip that let more air in: two on each intake
        rect(s, z, 6.92, 7.40, -.50, -.22, X, 1)
        rect(s, x, 3.68, 5.05, -.25, .25, B, 1); add(x, B & (s > 3.68) & (s < 5.05), 1)
        rect(s, ax, 8.15, 9.95, .77, 1.12, B, 1)
        tx, ts, tz = geo.TANK_AT                                                           # tanks and pods
        k = self.of('Pylon')
        for q in (.62, 1.70, 2.55, 3.65): add(s - ts - q, k & (z < tz + .34), 1, z)
        add(z - tz, k & self.side & (z < tz + .1), .8, s)
        k = self.of('Pod')
        for q in (.30, .95, 2.20, 2.75): add(s - geo.POD_AT[1] - q, k, 1, z)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(ax, (.30, .62, 1.02, 1.30)) * 31 + np.digitize(z, (-.86, -.56, -.20, .34)) * 101) * ~self.wing * ~self.fin + np.digitize(h, (.80, 1.42, 1.90, 2.41, 3.10)) * 101 * self.fin \
            + (np.digitize(ax, RIBS) * 13 + np.digitize(ch, (.14, .42, .585)) * 57) * self.wing + self.ob * 977 + (x > 0) * 5
        self.tone = H[(q * 7919) & 65535]
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.2, 4, 11), self.fbm(.55, 3, 3)
        self.streak = self.fbm(9, 3, 5, ks=.55)
        self.warp = self.fbm(1.1, 4, 23)
        self.grain = self.fbm(38, 2, 31)
        self.long = self.fbm(3.2, 4, 41, ks=.35, kz=3.2)

    def finish(self, c, wear=1.0, metal='8d9298', lines=.62, tone=.10):
        """the same weather as on the F-16, soot at the places of this jet"""
        x, s, z, ax, h = self.x, self.s, self.z, self.ax, self.h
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
        c = mix(c, m * .74, self.hot * .80)
        # the gases of the thrust turner blacken the foot of the fin and the back in front of it; soot of the two guns
        c = mix(c, col('26241f'), .72 * step(11.9, 13.7, s + 1.4 * (self.long - .5)) * (1 - step(.9, 2.1, h + .8 * (self.streak - .5))) * (self.fin | self.fus & (z > .34)) * step(.22, .55, self.streak * .5 + self.mid * .5))
        gun = self.fus & (z < -.98) & (z > -1.34) & (ax > .30) & (s > 2.1)
        c = mix(c, col('24262a'), .60 * (1 - step(2.6, 4.6, s)) * gun * (.7 + .6 * self.streak))
        core = self.trunk & (s > 10.8)
        c = mix(c, col('3a3835'), .45 * step(12.0, 12.9, s + .7 * (self.streak - .5)) * core)
        c = mix(c, col('6d6660'), .28 * step(11.0, 12.4, s + 1.2 * (self.long - .5)) * core)
        # rings where the wing slides out of its slot
        r_ = np.hypot(ax - geo.PX, s - geo.PS); q = H[(np.floor(r_ / .022).astype(int) * 7919) & 65535]
        c = mix(c, col('3a3f45'), wear * (.10 + .50 * step(.55, .95, q)) * (1 - step(.75, 1.35, r_)) * step(.30, .50, r_) * self.wing * (ax < 2.9))
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(8, 11, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .60) * (ax < 2.4) * (s > 5) * (s < 12) * (self.fus | self.wing))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col('1a1c1f'), self.grille * .88)
        c = mix(c, col(metal), wear * .75 * self.chips())
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        out = ~self.intake; ch = self.chips()
        h = -.0034 * self.L - .0008 * self.R - .0012 * self.C - .004 * self.grille
        h = h + out * (.0050 * (self.fbm(1.9, 2, 61) - .5) * self.fus + .0030 * (self.fbm(2.6, 2, 71) - .5))
        h = h + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L) - .0009 * ch
        self.relief(h, f'{OUT}/paint_normal.png')
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L + .2 * self.grille
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .16 * step(12.0, 13.0, self.s) * self.trunk
        q = np.where(self.hot, .44 + .30 * (self.streak - .5) + .20 * (self.fine - .5), q); q = np.where(self.steel, .38, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, np.maximum(ch * .9, .38 * self.hot * (1 - .5 * step(.5, .72, self.streak)))), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1); s = self.s
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(5.2, 7.1, s - geo.RAKE * np.clip((geo.ZT - self.z) / geo.RH, 0, 1) * np.clip(1 - (s - 5.9) / 1.6, 0, 1))
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c)
        w = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        top = np.interp(s, [q[0] for q in geo.BODY], [q[2] for q in geo.BODY])
        deck = self.fus & (s > 2.40) & (s < 5.88) & (self.ax < w - .035) & (self.nz > .1) & (self.z > -.20) & (self.z < top + .004)
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='140', band=None, big=.9, **_):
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
        c = mix(c, col('3a3f45'), (F & (h > 3.13)) * .85); c = mix(c, col('3a3f45'), (F & (np.abs(h - 3.045) < .09) & (ax > .045) & ((s < 13.78) | (s > 15.7))) * .8)      # covers of the aerials
        c = on_fin(13.62, 2.12, .92, n, ink, F, big)
        c = on_fin(12.95, 1.62, .62, marks.text('SF ' + number, 70), ink, F, big)
        lo, hi = 2.58, 2.90; q = marks.checks(12, 2, 24); fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi) & (ax < .05)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, m, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        c = on_wing(-5.05, 10.02, .86, self.wing & self.up & ~self.flap, 1)
        c = on_wing(5.75, 10.32, .80, self.wing & self.down & ~self.flap, -1)
        N = self.fus & self.side & ~self.trunk & (s < 6); X = self.trunk & self.side
        c = on_side(8.95, -.27, .66, r, ink, X, big)
        c = on_side(4.52, -.66, .64, n, ink, N & (s < 4.95), big)
        for sc, zc, a, b, m in ((2.55, -.96, .50, .07, N), (10.35, -.38, .56, .07, X), (3.55, -.44, .40, .055, N)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 14.85) < .20) & (np.abs(h - 2.49) < .026); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        for sc, zc, w in ((3.08, -.24, .11),): c = on_side(sc, zc, w, t, red, N, .85)
        # warning at the intake: red edge, triangle, words
        m = X & (np.abs(s - 5.12 - geo.RAKE * .87 * np.clip((geo.ZT - z) / geo.RH, 0, 1)) < .022) & (z > -.80) & (z < -.05) & (ax > 1.3); c = np.where(m[:, None], c * .25 + col(red)[None] * .75, c)
        c = on_side(5.72, -.105, .38, marks.text('DANGER', 60), red, X, .85); c = on_side(6.18, -.20, .15, t, red, X, .85)
        c = on_side(2.92, -.44, .27, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((2.29, -.79), (3.61, -.85), (4.30, -.90)): c = on_side(q, zz, .13, sv, ink, N, .55)
        for q, zz in ((6.50, -.54), (8.02, -.54), (9.56, -.53), (11.05, -.54)): c = on_side(q, zz, .14, sv, ink, X, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (3.05, 3.90, 4.85):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .38, .5 + (s - geo.HINGE(xc) - .16) / .062, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 1.95 * e) / .32, .5 + (s - 13.62) / .055, .6)
        # lamps on the wing tips
        tip = self.wing & (ax > 6.80) & (s < geo.LE(ax) + .52)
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
    pet = .5 - np.abs(.5 - np.abs(((turn / (2 * math.pi) * 14) - .025) % 1))      # 0 = middle of the gap between two petals
    c = c * (1 - .60 * (1 - step(.025, .055, pet)) * (m & (D.s > 13.13)))[:, None]
    for q in (13.12, 13.388, 13.455): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(D.s - q))) * m)[:, None]
    c = c * (1 + .5 * (st - .5) * m)[:, None]
    # inside: soot with a warm glow deep in the engine
    ins = noz & (D.pm == 11); c = mix(c, col('3a332e'), ins * step(13.6, 14.3, D.s) * .8); c = c * (1 - .4 * (1 - step(.01, .04, pet)) * ins)[:, None]
    c = mix(c, col('ff8a2a'), ins * (1 - step(13.06, 13.24, D.s)) * .75)
    # rockets: coloured bands
    for i in range(1, 5):
        _, s0, _, L, _, kind = geo.ROCKETS[(i - 1) // 2]; q = D.ob == D.names.index(f'Rocket{i}')
        u = (D.s - s0) / L; w = q & (D.pm == 2)
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in {'aim9': (.08, .20, .32, .52, .78), 'aim7': (.145, .33, .50, .66, .84)}[kind]: c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind == 'aim7': c = mix(c, col('cfd3d4'), (q & (D.pm == 13)) * .75)
    bm = D.of('Bomb') & (D.pm == 17); c = mix(c, col('6d7466'), bm * step(.45, .65, st) * .5); c = mix(c, col('8b8f8a'), bm * D.edge * .5)
    # screens
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    level = .45 + np.where(D.s > 4.0, geo.CREW[1][1], geo.CREW[0][1])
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
