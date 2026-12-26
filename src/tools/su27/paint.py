"""Paints the Su-27.   python3 paint.py <out dir> <surface|detail|grey>   needs maps_*.npz from bake.py
The brushes are those of the F-16, weather and signs those of the F/A-18; here is only what lies in another place on this jet."""
import sys, os, math, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import geo
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks
Sheet, col, mix, step, H = p18.Sheet, p18.col, p18.mix, p18.step, p18.H
OUT = sys.argv[1]
NUMBER = '127'
NOSE = 2.95
FR = (2.95, 3.65, 4.40, 5.5, 6.55, 7.5, 8.6, 9.7, 10.7, 11.8, 12.9, 14.0, 15.0, 16.0, 16.75, 17.6, 18.9, 19.9)
RIBS = (3.05, 3.85, 4.75, 5.5, 6.3)


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body', 'Wings'); w = self.of('Wings')
        self.stab, self.flap, self.door, self.rud = self.of('Stab'), self.of('Flaperon'), self.of('Door'), self.of('Rudder')
        self.tank = np.zeros(len(x), bool)
        self.h = z - geo.FZ                                         # height along the upright fin
        self.fin = self.rud | (w & (np.abs(ax - geo.FX) < .075) & (self.h > .10) & (s > 14.9) & (np.abs(self.nx) > .4) & (s > geo.FLE(self.h) - .03))
        self.ventral = w & (z < -.36) & (np.abs(ax - 2.12) < .06) & (s > 15.7) & (np.abs(self.nx) > .8)
        self.pod = w & (ax > 1.85) & (ax < 2.6) & (z < -.10) & (s > 10.6) & (s < 15.25) & (z > -.60)
        self.rail = w & (ax > 7.155)
        self.pyl = w & ((((np.abs(ax - 4.3) < .10) | (np.abs(ax - 6.1) < .09)) & ((z < geo.WZ(ax) - .16) | (np.abs(self.nx) > .75))) | ((z < -1.215) & (s > 11.6) & (s < 14.5)))
        boom = w & (ax < 2.27) & (s > 14.4)
        self.wing = self.flap | (w & (ax > 2.14) & (s > 10.3) & (s < 17.45) & ~self.pod & ~self.pyl & ~self.rail & ~self.fin & ~self.ventral & ~boom & (np.abs(z - geo.WZ(ax)) < .16))
        self.fus = body & ~(self.wing | self.fin | self.ventral | self.pyl | self.rail)
        r = np.hypot(ax - geo.EX, z - geo.EZ)
        self.box = self.fus & (ax > .50) & (ax < 1.95) & (z < -.12) & (s > 8.6) & (s < 19) & (r < 1.25)      # engine boxes
        self.hot = self.fus & (s > 16.75) & (s < 19) & (r < .712) & (ax > .50)      # bare titanium around the engines
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.lines()

    def lines(self):
        x, s, z, ax, h = self.x, self.s, self.z, self.ax, self.h
        L = np.zeros(len(x), np.float32); E = L.copy(); R = L.copy()
        w = .0062; self.D = L.copy(); self.C = L.copy(); self.grille = L.copy()
        def add(d, m, k=1.0, rivets=None):
            nonlocal L, E, R
            a = np.abs(d)
            L = np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k)
            E = np.maximum(E, (1 - step(w * .6, w * 1.8, np.abs(d - w * 2.2))) * m * k)
            self.D = np.maximum(self.D, np.exp(-a / .038) * m * k)
            if rivets is not None:
                q = np.minimum(np.hypot(a - .034, ((rivets / .048) % 1 - .5) * .048), 9)
                R = np.maximum(R, (1 - step(.004, .0085, q)) * m)
        def rect(a, b, a0, a1, b0, b1, m, k=.95, teeth=0.):
            """hatch; teeth = its front and back edge are pointed by this much"""
            r = .03; a = a + (teeth * np.clip(np.abs(b - (b0 + b1) / 2) / ((b1 - b0) / 2), 0, 1.2) * np.where(a > (a0 + a1) / 2, 1, -1) if teeth else 0)
            qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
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
        glass = (s > 4.0) & (s < 7.6) & (z > 1.02)
        for q in FR: add(s - q, F & along & ~glass, 1, girth)
        S, U, B = F & self.side, F & self.up, F & self.down
        front = S & (ax < .95) & (s < 8.6)
        add(z - .62, front & (s > NOSE) & (s < 4.6), 1, s); add(z - .90, front & (s >= 4.6), .9, s)
        add(z + .16, front & (s > NOSE), 1, s)
        N = S & self.box
        add(z + .50, N & (s < 16.75), 1, s); add(z + .88, N & (s > 9.6) & (s < 16.75), 1, s)
        add(ax - .50, U & (s > 7.6) & (s < 19.6), 1, s)
        add(ax - 1.02, U & (s > 8.2) & (s < 17.6), 1, s)
        add(ax - 1.62, U & (s > 9.4) & (s < 17.6), 1, s)
        xs = np.interp(s, [q[0] for q in geo.BODY], [q[5] for q in geo.BODY])
        for m in (U, B): add(xs - ax - .16, m & (s > 6.6) & (s < 10.6) & (ax > .74), .9, s)      # leading edge of the strake
        add(ax - .34, B & (s > NOSE) & (s < 9.6) & (ax < .7), 1, s)
        add(ax - .33, B & (s > 9.6) & (s < 19.6) & (ax < .55), .9, s)
        add(ax - .86, B & self.box & (s > 10.4) & (s < 16.75), 1, s); add(ax - 1.50, B & self.box & (s > 10.4) & (s < 16.75), 1, s)
        for q in (17.15, 17.95, 18.45): add(s - q, self.hot, .9, girth)
        turn = np.arctan2(z - geo.EZ, ax - geo.EX) / (2 * math.pi) * 8
        add((np.abs((turn % 1) - .5)) * .5, self.hot, .8, s)
        for q in (20.6, 21.35): add(s - q, F & (ax < .5), .9, girth)
        for q in (15.6, 16.6, 17.9, 19.0): add(s - q, F & (ax > 1.95) & (s > 15), .9, girth)
        add(s - 11.35, self.pod, 1, x); add(s - 13.5, self.pod, 1, x); add(ax - 2.08, self.pod & (s > 11.35) & (s < 13.5), 1, s)
        # wing: movable leading edge, spars, ribs
        W = self.wing & (np.abs(self.nz) > .5); le = self.LE(ax); sl = .50 - .035 * (ax - 2.1)
        add(s - le - sl, W & (ax < 6.95), 1, ax)
        for q in (3.4, 4.7, 5.9): add(ax - q, W & (s < le + sl), .8, s)
        add(s - geo.HINGE(ax) + .30, W & ~self.flap & (ax < 6.95), .9, ax)
        add(s - le - 1.75 + .20 * (ax - 2.1), W & ~self.flap & (s < geo.HINGE(ax) - .3), .8, ax)
        add(s - le - 2.95 + .42 * (ax - 2.1), W & ~self.flap & (s < geo.HINGE(ax) - .3), .8, ax)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + sl), 1, s)
        for q in (3.35, 4.4): add(ax - q, self.flap & W, .8, s)
        add(ax - 6.97, W, .9, s)
        for q in (14.3, 15.4, 16.6): add(s - q, self.rail, .9, x)
        T = self.stab
        t0 = 16.78 + (ax - 2.265) * 1.10
        add(s - t0 - .36, T, .9, ax); add(ax - 2.95, T & (s > t0 + .36), .8, s); add(ax - 3.75, T & (s > t0 + .36), .8, s); add(s - 19.45 - .22 * (ax - 2.26), T & (ax < 4.4) & (s > t0 + .36), .8, ax)
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin
        add(s - fl - .34, V & (h < 2.9), .9, h)
        for q in (.46, 1.10, 1.76, 2.44, 2.90): add(h - q, V & ((s > fl + .34) | (q == 2.90)) & ~self.rud, .9, s)
        add(s - fl - (ft - fl) * .42, V & (h < 2.44) & (h > .1), .7, h); add(h - 1.45, self.rud, .8, s)
        add(s - 16.0 + z * .4, self.ventral, .8, z)
        # hatches
        for a0, a1, b0, b1 in ((3.1, 3.6, .02, .40), (3.80, 4.25, .10, .44), (4.75, 5.35, -.10, .10), (5.65, 6.35, -.36, -.18), (6.7, 7.3, -.12, .08), (3.80, 4.25, -.42, -.22), (7.65, 8.3, .55, .88)): rect(s, z, a0, a1, b0, b1, front)
        for a0, a1, b0, b1 in ((11.0, 11.5, -.84, -.56), (12.1, 12.7, -.84, -.56), (14.2, 14.8, -.84, -.56), (15.2, 15.8, -.84, -.56), (16.1, 16.6, -.84, -.56)): rect(s, z, a0, a1, b0, b1, N)
        rect(s, x, 8.05, 10.35, -.46, .46, U, 1)                          # air brake on the back
        for a0, a1, b0, b1 in ((10.95, 11.5, .60, .92), (12.1, 12.7, 1.12, 1.52), (13.1, 13.8, .60, .92), (14.2, 14.8, 1.12, 1.5), (15.2, 15.8, .62, .94), (16.1, 16.6, 1.12, 1.5), (11.0, 11.6, 1.72, 2.02), (13.1, 13.8, 1.72, 2.02)): rect(s, ax, a0, a1, b0, b1, U)
        rect(s, x, 12.1, 12.7, -.22, .22, U); rect(s, x, 14.1, 14.8, -.24, .24, U); rect(s, x, 16.0, 16.6, -.22, .22, U); rect(s, x, 18.0, 18.7, -.24, .24, U)
        for a0, a1, b0, b1 in ((12.4, 12.9, 2.4, 2.8), (13.4, 13.9, 3.25, 3.65), (14.2, 14.7, 4.1, 4.5), (15.0, 15.4, 4.95, 5.3), (15.6, 16.0, 5.7, 6.1)): rect(s, ax, a0, a1, b0, b1, W & ~self.flap)
        for a0, a1, b0, b1 in ((3.05, 3.65, .05, .27), (4.7, 5.3, .05, .27), (12.2, 12.8, .06, .27), (14.4, 15.0, .06, .27), (14.6, 15.2, .95, 1.42), (15.4, 16.0, .95, 1.42)): rect(s, ax, a0, a1, b0, b1, B)
        grille(s, ax, 9.35, 10.05, 1.12, 1.48, U, 10)                     # air slots above and below the intakes
        grille(s, ax, 10.72, 11.62, .84, 1.54, B & self.box, 12)
        grille(s, z, 7.75, 8.05, .28, .44, S & (x > 0) & (s < 9), 4)
        rect(s, x, 5.45, 7.40, -.22, .22, B, 1); add(x, B & (s > 5.45) & (s < 7.40), 1)
        self.L, self.E, self.R = L, E, R
        q = np.digitize(s, FR) * 7 + np.digitize(ax, (.34, .50, 1.02, 1.62, 2.14) + RIBS) * 31 + np.digitize(z, (-.88, -.50, -.16, .62, .90)) * 101 * ~(self.fin | self.wing | self.stab) + np.digitize(h, (.46, 1.10, 1.76, 2.44, 2.90)) * 101 * self.fin + self.ob * 977 + (x > 0) * 5
        self.tone = H[(q * 7919) & 65535]
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.2, 4, 11), self.fbm(.55, 3, 3)
        self.streak = self.fbm(9, 3, 5, ks=.55); self.warp = self.fbm(1.1, 4, 23); self.grain = self.fbm(38, 2, 31); self.long = self.fbm(3.2, 4, 41, ks=.35, kz=3.2)

    def finish(self, c, wear=1.0, metal='8d9298', lines=.62, tone=.10):
        """the same weather as on the other jets, soot at the places of this one"""
        x, s, z, ax = self.x, self.s, self.z, self.ax
        lum = c @ np.array([.3, .59, .11], np.float32)
        c = c * (1 + tone * (self.tone - .5))[:, None]
        c = c * (1 + wear * (.20 * (self.mid - .5) + .16 * (self.streak - .5) + .16 * (self.long - .5) + .10 * (self.fine - .5) + .07 * (self.grain - .5)))[:, None]
        fade = step(.52, .72, self.big) * (self.nz > .2)
        c = mix(c, c * .75 + (lum * 1.12)[:, None] * .25 + .03, wear * .55 * fade)
        fresh = (H[((self.tone * 65535).astype(int) * 31 + 77) & 65535] > .93) & self.fus
        c = c * np.where(fresh, .90, 1.0).astype(np.float32)[:, None]
        c = c * (1 - wear * self.D * (.10 + .30 * step(.40, .70, self.mid)))[:, None]
        # bare titanium around the engines, coloured by heat
        t = np.clip((s - 16.75) / 2.15, 0, 1); ti = mix(np.tile(col('5b5a58'), (len(x), 1)), col('46413c'), step(.3, 1, t))
        ti = mix(ti, col('5a4e5e'), .35 * np.exp(-((t - .62) / .12)**2)); ti = mix(ti, col('75603f'), .30 * np.exp(-((t - .86) / .07)**2))
        ti = ti * (1 + .5 * (self.streak - .5) + .25 * (self.mid - .5) + .16 * (self.tone - .5))[:, None]; c = np.where(self.hot[:, None], ti, c)
        # soot: gun on the right, engines, belly
        c = mix(c, col('24262a'), .55 * np.exp(-(((x - .78) / .10)**2)) * step(5.95, 6.3, s) * (1 - step(6.6, 8.0, s)) * (z > .1) * self.fus * (.7 + .6 * self.streak))
        c = mix(c, col('3a3835'), .50 * step(17.4, 18.7, s + .7 * (self.streak - .5)) * (self.fus & ~self.hot & ((ax > 1.75) | (s < 20.6))))
        c = mix(c, col('3a3835'), .28 * step(18.6, 19.8, s + .7 * (self.streak - .5)) * self.stab * (ax < 3.2))
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus & ~self.hot) * step(9.5, 12.5, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .7) * (ax < 3.0) * (s > 8) * (s < 14.5))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col('1a1c1f'), self.grille * .88)
        c = mix(c, col(metal), wear * .75 * self.chips() * ~self.hot)
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        out = ~self.intake; ch = self.chips() * ~self.hot
        h = -.0034 * self.L - .0008 * self.R - .0012 * self.C - .004 * self.grille
        h = h + out * (.0050 * (self.fbm(1.9, 2, 61) - .5) * self.fus + .0030 * (self.fbm(2.6, 2, 71) - .5))
        h = h + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L) - .0009 * ch
        self.relief(h, f'{OUT}/paint_normal.png')
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L + .2 * self.grille
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .12 * step(17.4, 18.6, self.s) * (self.fus & ~self.hot); q = np.where(self.hot, .40 + .30 * (self.streak - .5) + .2 * (self.fine - .5), q)
        q = np.where(self.steel, .38, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, np.where(self.hot, .72, ch * .9)), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1)
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(9.6, 11.8, self.s - 1.6 * np.clip(-self.z, 0, 1))
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where((self.intake & (self.s > 13.1))[:, None], col('0b0c0d')[None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('141518')[None], c)
        c = np.where((self.pm == 9)[:, None], col('2a1c12')[None] * (.6 + .4 * a)[:, None], c)          # amber glass of the sights
        w = np.interp(self.s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        deck = self.fus & (self.s > 4.14) & (self.s < 7.36) & (self.ax < w - .035) & (self.nz > .1) & (self.z > .95) & (self.z < np.interp(self.s, (4.14, 4.4, 5.0, 6.0, 6.8, 7.36), (1.18, 1.20, 1.26, 1.36, 1.46, 1.66))) & ~((self.nz < .8) & (self.ax > .3) & (self.s < 6.9))
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number=NUMBER, band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0, up=None):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - ((z if up is None else up) - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(16.86, 1.43, .90, n, ink, F, big, h)
        c = on_side(16.35, .72, .56, marks.text('SF ' + number, 70), ink, F, big, h)
        lo, hi = 2.92, 3.20; fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, marks.checks(10, 2, 24), band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        for xc in (-5.12, 5.12): c = on_wing(xc, 14.75, 1.30, self.wing & self.up & ~self.flap, 1)
        for xc in (-5.12, 5.12): c = on_wing(xc, 14.75, 1.10, self.wing & self.down & ~self.flap, -1)
        T = self.fus & self.side & (ax < .95) & (s < 9)
        c = on_side(4.95, .56, .82, n, ink, T, big)
        c = on_side(6.02, .56, .62, r, ink, T, big)
        N = self.box & self.side
        for sc, zc, a, b, m in ((3.30, .72, .36, .055, T), (15.0, -.42, .40, .055, N)):       # formation lights
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2); c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 17.25) < .22) & (np.abs(h - 1.02) < .03); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        c = on_side(5.50, .84, .12, t, red, T, .85); c = on_side(5.68, .84, .12, t, red, T, .85); c = on_side(16.35, -.30, .14, t, red, N, .85)
        c = on_side(12.0, -.64, .32, marks.text('DANGER', 60), red, N, .85); c = on_side(12.0, -.76, .28, marks.text('AIR INTAKE', 50), red, N, .85)
        c = on_side(7.65, -.02, .32, marks.text('DANGER', 60), red, T, .85); c = on_side(7.65, -.12, .28, marks.text('AIR INTAKE', 50), red, T, .85)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((3.35, -.03), (4.03, .055), (7.0, -.16)): c = on_side(q, zz, .13, sv, ink, T, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            up = self.up & (x * e > 0)
            for xc, sc in ((3.4, geo.HINGE(3.4) - .10), (4.9, geo.HINGE(4.9) - .10), (3.6, geo.TE(3.6) - .16)): c = self.decal(c, nz, ink, self.wing & up, .5 + (x - xc * e) / .34, .5 + (s - sc) / .058, .6)
            c = self.decal(c, nz, ink, self.stab & up, .5 + (x - 3.3 * e) / .34, .5 + (s - 19.5) / .058, .6)
        lamp = lambda e: self.rail & (x * e > 0) & (s > 14.02) & (s < 14.22)
        c = np.where(lamp(-1)[:, None], col('c81e1e')[None], c)
        return np.where(lamp(1)[:, None], col('17a34a')[None], c)


def skin(J, name):
    n = len(J.x); solid = lambda h: np.tile(col(h), (n, 1))
    belly = step(.15, .5, -J.nz) * ~J.fin
    nose = J.fus & (J.s < NOSE)
    if name != 'grey': raise SystemExit('the skins of the shop are not made for this jet yet')
    a, b = J.blobs((.50, .60), sh=3, k=.62); d = J.blobs((.40,), sh=17)[0]
    c = mix(solid('858e97'), col('5f6974'), a); c = mix(c, col('4d5763'), b * .9); c = mix(c, col('929aa2'), (1 - d) * .8)
    c = mix(c, col('858d95'), belly * .85); c = mix(c, col('656c74'), nose * .9)
    return J.shade(J.finish(J.signs(c.astype(np.float32), '2b323b', 'c9d0d6')))


def detail():
    D = Sheet('Detail'); n = len(D.x)
    base = {1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '4f6a70', 7: '5f7358', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16110e', 12: '5c5650', 13: '6a6e72', 14: '3f7a52', 15: 'fff4d8', 16: '8a7f5e', 17: '596052', 18: 'c9a227', 19: 'c4cbc3'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2)
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    # nozzle: ring, petals, heat colours along the length
    noz = D.of('Nozzle'); a = np.arctan2(D.z - geo.EZ, (np.abs(D.x) - geo.EX) * np.sign(D.x)); q = (D.s - geo.NS) / .72
    m = noz & (D.pm == 12); t = np.clip((q - .55) / 1.1, 0, 1)
    heat = mix(mix(np.tile(col('77736e'), (n, 1)), col('5a5048'), step(.25, .6, t)), col('453d3a'), step(.6, 1, t))
    heat = mix(heat, col('6a5a68'), .35 * np.exp(-((t - .52) / .10)**2)); heat = mix(heat, col('8a6a48'), .35 * np.exp(-((t - .30) / .08)**2))
    c[m] = heat[m]
    pet = np.abs(((np.where(D.x > 0, a, math.pi - a) / (2 * math.pi) * 16) + .47) % 1 - .5)
    c = c * (1 - .55 * (1 - step(.012, .035, pet)) * (m & (q > .56)))[:, None]
    for v in (.265, .545, .625, .87, 1.11): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(q - v))) * m)[:, None]
    c = c * (1 + .5 * (st - .5) * m)[:, None]
    ins = noz & (D.pm == 11); c = mix(c, col('3a332e'), ins * step(.8, 1.6, q) * .8); c = c * (1 - .4 * (1 - step(.01, .04, pet)) * ins)[:, None]
    c = mix(c, col('ff8a2a'), ins * (1 - step(.12, .34, q)) * .75)
    # rockets: coloured bands
    for i, (_, s0, _, L, _, kind) in enumerate(geo.ROCKETS, 1):
        r = D.of(f'Rocket{i}'); u = (D.s - s0) / L; w = r & (D.pm == 2)
        for u0, u1, h in (((.24, .25, 'b08a1e'), (.70, .71, '6b4a2a')) if kind == 'heat' else ((.24, .25, '2f3338'), (.30, .31, '2f3338'), (.80, .81, '6b4a2a'))): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in ((.11, .235, .30, .52, .72) if kind == 'heat' else (.135, .22, .36, .52, .66, .82)): c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind != 'heat': c = mix(c, col('cfd3d4'), (r & (D.pm == 13)) * .75)
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(np.abs(D.x) - .17, D.z - .45 - geo.CREW[1]) - .045) < .005) * 1.)
    ck = D.pm == 6; bx = (np.abs((D.s * 22) % 1 - .5) < .2) & (np.abs((D.x * 30) % 1 - .5) < .22) & (D.nz > .7) & (np.abs(D.x) > .2)
    c = mix(c, col('a9afb4'), ck * bx * (H[(np.floor(D.s * 22).astype(int) * 31 + np.floor(D.x * 30).astype(int) * 17) & 65535] > .45) * .75)
    ty = D.pm == 4; c = mix(c, col('4a4640'), ty * step(.5, .7, f) * .3)
    c = mix(c, col('3a3632'), np.isin(D.pm, (2, 3, 14)) * D.of('Gear') * step(.5, .72, st) * .45)
    c = c * (1 + .25 * D.edge * np.isin(D.pm, (2, 3, 6, 5, 14, 19)))[:, None]
    lamp = D.pm == 15
    c2 = c * (.38 + .62 * np.clip(D.ao, 0, 1)**.85)[:, None]; c2[lamp] = c[lamp]
    D.save(c2, f'{OUT}/detail.png')
    metal = np.isin(D.pm, (3, 12, 13)).astype(np.float32)
    rough = {1: .6, 2: .42, 3: .32, 4: .88, 5: .62, 6: .6, 7: .9, 8: .28, 9: .08, 10: .15, 11: .85, 12: .40, 13: .38, 14: .5, 15: .12, 16: .85, 17: .62, 18: .55, 19: .55}
    v = np.full(n, .5, np.float32)
    for k, r in rough.items(): v[D.pm == k] = r
    v = v + .28 * (st - .5) + .22 * (f - .5) + .25 * m * step(.55, 1, t)
    D.save(np.clip(v, .05, .95).astype(np.float32), f'{OUT}/detail_rough.png')
    dirty = (D.pm == 3) * step(.5, .72, st) * .5
    D.save(np.clip(metal * (1 - dirty) - .35 * m * step(.7, 1, t), 0, 1).astype(np.float32), f'{OUT}/detail_metal.png')
    h = .0010 * (f - .5) + .0004 * (D.fbm(30, 2, 9) - .5) - .0012 * (1 - step(.01, .03, pet)) * m
    tread = (np.abs((np.abs(D.x) * 34) % 1 - .5) < .10) & ty & (np.abs(D.nx) < .5)
    h = h - .004 * tread + (D.pm == 7) * .010 * (D.fbm(9, 3, 77) - .5)
    D.relief(h, f'{OUT}/detail_normal.png')


if __name__ == '__main__':
    names = sys.argv[2:]
    if 'detail' in names: detail(); names.remove('detail')
    if names:
        J = Jet()
        if 'surface' in names: J.surface(); names.remove('surface')
        for k in names: J.save(skin(J, k), f'{OUT}/skin_{k}.png'); print(k, flush=True)
