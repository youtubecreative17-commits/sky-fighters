"""Paints the MiG-31.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the MiG-31, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]
EX, EZ = geo.EX, geo.EZ
NOSE = p18.NOSE = 3.2
FR = (3.20, 3.95, 4.80, 5.60, 6.45, 7.30, 8.15, 9.05, 9.95, 10.85, 11.75, 12.70, 13.65, 14.60, 15.55, 16.50, 17.45, 18.40, 19.30)
RIBS = (2.45, 3.25, 4.10, 4.95, 5.70)
BAYS = ((9.75, 13.00), (14.15, 17.45))        # where the big rockets lie half inside the belly


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.stab, self.flap, self.rud, self.tank, self.door = self.of('Stab'), self.of('Flaperon', 'Aileron'), self.of('Rudder'), self.of('Tank'), self.of('Door')
        a, b = ax - geo.FX, z - geo.FZ; cs, sn = math.cos(geo.CANT), math.sin(geo.CANT)
        self.h, t = a * sn + b * cs, a * cs - b * sn              # height along the leaning fin, distance from its middle
        a, b = ax - geo.VX, z - geo.VZ; cs, sn = math.cos(geo.VC), math.sin(geo.VC)
        self.low = body & (np.abs(a * cs + b * sn) < .07) & (a * sn - b * cs > .20) & (s > 15.9)
        self.fin = self.rud | (body & (np.abs(t) < .10) & (self.h > .045) & (s > 16.2) & ((np.abs(self.nx) > .4) | (self.h > .3)))
        wz = geo.WZ(ax)
        self.pyl = body & (ax > 2.7) & (s < 17.4) & (z < wz - .115) & (z > -.80)
        self.wing = self.flap | (body & (ax > 1.685) & (s > 9.7) & (s < 17.45) & (z > wz - .20) & (z < wz + .35) & ~self.pyl & ~self.fin)
        self.fus = body & ~self.wing & ~self.fin & ~self.pyl & ~self.low
        self.boom = self.fus & (ax > 1.47) & (s > 16.6) & (z > -1.0)
        side = np.abs(self.nx) > .45
        self.trunk = self.fus & (ax > .70) & (s > 5.5) & ~self.boom             # intakes and engines
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = side
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.bay = sum((np.exp(-(np.maximum(ax * 0 + np.abs(ax - .60) - .15, 0) / .025)**2) * step(a - .1, a + .5, s) * (1 - step(b - .15, b, s)) for a, b in BAYS)) * (self.fus & self.down & (z < -1.3))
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
        body = F & ~self.boom
        S, U, B = body & self.side, body & self.up, body & self.down
        N, X = S & ~self.trunk, S & self.trunk
        hood = (s > 4.29) & (s < 8.9) & (ax < .58) & (z > np.interp(s, (4.3, 5.4, 6.4, 7.4, 8.2, 8.9), (.16, .15, .16, .24, .40, .62)))
        for q in FR: add(s - q, body & along & ~hood, 1, girth)
        # metal of the rear canopy: rivets around the windows
        add(s - 7.585, hood & self.side, .5, z); add(s - 8.33, hood, .9, x); add(ax - .17, hood & self.up & (s > 7.1) & (s < 8.8), .7, s)
        # front fuselage
        add(z + .10 - .035 * (s - 3.2), N & (s > NOSE) & (s < 9.0), 1, s)
        add(z + .72, N & (s > NOSE) & (s < 9.5), 1, s)
        add(ax - .30, B & (s > NOSE) & (s < 9.5) & (ax < .6), 1, s)
        # back: spine, boxes of the engines
        add(z - .32, S & (s > 9.0) & (s < 18.6) & (z > .13), 1, s); add(ax - .17, U & (s > 9.0) & (s < 19.8) & (z > .2), .9, s)
        add(ax - .74, U & (s > 9.0) & (s < 19.4) & (z < .2), 1, s); add(ax - 1.14, U & (s > 5.6) & (s < 16.3), 1, s)
        add(ax - 1.52, U & (s > 5.6) & (s < 16.0) & (z > .0), 1, s)
        add(z + .16, X & (s < 9.8), 1, s); add(z + .55, X & (s > 6.4) & (s < 19.4), 1, s); add(z + 1.02, X & (s > 7.4) & (s < 19.0), 1, s)
        add(ax - .24, B & (s > 9.5) & (s < 19.0), 1, s); add(ax - .95, B & (s > 8.4) & (s < 18.0), 1, s); add(ax - 1.36, B & (s > 8.4) & (s < 19.0), 1, s)
        O = self.boom
        for q in (17.45, 18.40, 19.30, 20.05): add(s - q, O, .9, girth)
        add(z + .30, O & self.side, .8, s)
        # wing
        W = self.wing & (np.abs(self.nz) > .5); le = geo.LE(ax); te = geo.TE(ax); ch = (s - le) / (te - le)
        add((s - le - .36) * .75, W & (ax < 6.2) & (ax > 2.2), 1, ax)                  # front edge
        add((ch - .36) * 3, W & ~self.flap & (ax < 6.09) & (ax > 1.7), .9, ax)
        add((ch - .56) * 3, W & ~self.flap & (ax < 6.09) & (ax > 1.7), .9, ax)
        add(s - geo.HINGE(ax) + .10, W & ~self.flap & (ax < 6.09), .8, ax)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + .34), 1, s)
        for q in (2.9, 5.0): add(ax - q, self.flap & W, .8, s)
        add(ax - 6.10, W, .9, s)
        T = self.stab; sl = geo.SL(ax)
        add((s - sl - .42) * .64, T, .9, ax)
        for q in (2.35, 3.1, 3.72): add(ax - q, T & (s > sl + .42), .8, s)
        add(s - 20.0 - .544 * (ax - geo.SX), T & (ax < 3.72), .7, ax)
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin
        add((s - fl - .42) * .58, V & (h < 2.2), .9, h)
        for q in (.42, .86, 1.29, 1.72, 2.14): add(h - q, V & (s > fl + .42) & ~self.rud, .9, s)
        add(s - fl - (ft - fl) * .50, V & ~self.rud & (h < 2.14), .7, h); add(h - .7, self.rud, .8, s)
        add(s - fl - (ft - fl) * (geo.HK - .035), V & ~self.rud & (h < 1.29), .7, h)
        for q in (17.6, 18.8): add(s - q, self.low, .9, z)
        add(z + 1.78, self.low, .8, s)
        # hatches: nose, intakes, engines, back, belly, wing
        for a0, a1, b0, b1 in ((4.05, 4.60, -.64, -.20), (3.40, 3.85, -.98, -.80), (4.10, 4.65, -1.02, -.82), (5.0, 5.5, -1.05, -.84), (5.72, 6.3, -1.08, -.84), (9.2, 9.75, .36, .60), (11.0, 11.6, .36, .58), (13.8, 14.4, .33, .53)):
            rect(s, z, a0, a1, b0, b1, N)
        for a0, a1, b0, b1 in ((7.0, 7.6, -.48, -.22), (8.35, 8.9, -.48, -.22), (8.4, 8.9, -.96, -.64), (9.3, 9.8, -1.30, -1.10), (10.1, 10.7, -.96, -.62), (11.0, 11.6, -1.42, -1.10), (12.0, 12.55, -.96, -.62), (13.0, 13.5, -.96, -.62), (14.8, 15.4, -.94, -.62), (15.75, 16.3, -.94, -.62), (17.6, 18.2, -1.36, -1.10)): rect(s, z, a0, a1, b0, b1, X)
        for a0, a1, b0, b1 in ((5.75, 6.3, .84, 1.07), (6.6, 7.15, 1.20, 1.46), (8.25, 8.9, .84, 1.07), (10.0, 10.6, .82, 1.06), (11.0, 11.6, 1.20, 1.46), (12.0, 12.55, .82, 1.06), (12.0, 12.55, 1.20, 1.46), (13.9, 14.45, .82, 1.06), (14.8, 15.4, 1.20, 1.46), (15.75, 16.3, .82, 1.06), (17.6, 18.2, .82, 1.10), (18.55, 19.1, .82, 1.10)):
            rect(s, ax, a0, a1, b0, b1, U & (z < .2))
        for a0, a1, b0, b1 in ((3.40, 3.85, .02, .24), (5.75, 6.3, .05, .26), (13.1, 13.5, .02, .20), (17.6, 18.2, .45, .85), (18.55, 19.1, .45, .85), (17.6, 18.2, 1.0, 1.3)): rect(s, ax, a0, a1, b0, b1, B)
        for q in (1.78,) + RIBS[:-1]:
            a = q + .20; rect(s, ax, geo.LE(a + .4) + .46, geo.LE(a + .4) + .78, a, a + .40, W & ~self.flap)
        rect(s, x, 3.42, 4.18, -.42, -.24, U & (x < 0))                                  # lid of the fuelling probe, left of the middle
        for a0, a1 in ((9.15, 10.35), (12.75, 14.0)): grille(ax, s, .57, .70, a0, a1, U & (z < .2), 3)      # long slots beside the spine
        grille(s, ax, 7.95, 8.17, .84, 1.06, U & (z < .2), 4)
        grille(s, z, 18.62, 18.98, -.96, -.66, X | O, 5)
        rect(s, x, 6.50, 8.30, -.31, .31, B, 1); add(x, B & (s > 6.50) & (s < 8.30), 1)
        rect(s, ax, 10.72, 11.55, 1.0, 1.50, B, 1); rect(s, ax, 11.60, 14.60, 1.0, 1.50, B, 1)
        for a, b in BAYS: rect(s, ax, a, b, .40, .80, B, .8)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(ax, (.24, .74, 1.14, 1.52)) * 31 + np.digitize(z, (-1.02, -.72, -.55, -.16, .32)) * 101) * ~self.wing * ~self.fin + np.digitize(h, (.42, .86, 1.29, 1.72, 2.14)) * 101 * self.fin \
            + (np.digitize(ax, RIBS) * 13 + np.digitize(ch, (.10, .36, .56)) * 57) * self.wing + self.ob * 977 + (x > 0) * 5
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
        # soot of the gun (right wing root), of the engines, oil below
        gun = self.fus & (x > 1.3) & (z < -.85)
        c = mix(c, col('24262a'), .60 * np.exp(-((z + 1.32) / .17)**2) * step(14.5, 14.8, s) * (1 - step(15.1, 17.6, s)) * gun * (.7 + .6 * self.streak))
        core = self.fus & ((z < .15) | (s > 19.4))
        c = mix(c, col('3a3835'), .55 * step(18.9, 20.2, s + .7 * (self.streak - .5)) * core)
        c = mix(c, col('6d6660'), .35 * step(17.0, 19.0, s + 1.2 * (self.long - .5)) * core * ~self.boom)      # hot bare plates around the engines
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(11, 14, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        c = mix(c, col('23252a'), .74 * self.bay)                          # places of the big rockets in the belly
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .65) * (ax < 2.2) * (s > 6) * (s < 16) * self.fus)
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col('1a1c1f'), self.grille * .88)
        c = mix(c, col(metal), wear * .75 * self.chips())
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        out = ~self.intake; ch = self.chips()
        h = -.006 * self.bay - .0034 * self.L - .0008 * self.R - .0012 * self.C - .004 * self.grille
        h = h + out * (.0050 * (self.fbm(1.9, 2, 61) - .5) * self.fus + .0030 * (self.fbm(2.6, 2, 71) - .5))
        h = h + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L) - .0009 * ch
        self.relief(h, f'{OUT}/paint_normal.png')
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L + .2 * self.grille
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .16 * step(18.9, 20.2, self.s) * self.fus
        q = np.where(self.steel, .38, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, ch * .9), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1); s = self.s
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(6.7, 9.4, s - 2.5 * np.clip((geo.ZT - self.z) / 1.40, 0, 1))
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c)
        w = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        sill = np.interp(s, (4.33, 4.63, 5.03, 5.93, 7.43), (.15, .20, .24, .27, .34))
        deck = self.fus & (s > 4.35) & (s < 7.4) & (self.ax < w - .035) & (self.nz > .1) & (self.z > -.06) & (self.z < sill)
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='131', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - (z - zc) / hh, k)
        def on_fin(sc, hc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]; u = (s - sc) / w
            return self.decal(c, img, color, where, np.where(right, .5 - u, .5 + u), .5 - (h - hc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_fin(19.10, 1.20, .80, n, ink, F, big)
        c = on_fin(19.12, .66, .54, marks.text('SF ' + number, 70), ink, F, big)
        lo, hi = 1.79, 2.07; q = marks.checks(10, 3, 24); fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        c = on_wing(-4.95, 14.98, 1.45, self.wing & self.up & ~self.flap, 1)
        c = on_wing(4.95, 14.98, 1.45, self.wing & self.down & ~self.flap, -1)
        N = self.fus & self.side & ~self.trunk & (s < 9); X = self.trunk & self.side
        c = on_side(5.20, -.40, .74, r, ink, N, big)
        c = on_side(3.58, -.44, .56, n, ink, N, big)
        for sc, zc, a, b, m in ((3.90, -.44, .045, .30, N), (4.45, .02, .62, .075, N), (10.4, -.36, .50, .07, X), (19.68, -.18, .40, .055, self.boom)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 18.95) < .24) & (np.abs(h - 1.66) < .035); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        for sc, zc, w in ((5.04, .10, .12), (6.75, .13, .11)): c = on_side(sc, zc, w, t, red, N, .85)
        c = on_side(7.05, -.02, .40, marks.text('DANGER', 60), red, X, .85); c = on_side(7.05, -.115, .36, marks.text('AIR INTAKE', 50), red, X, .85)
        c = on_side(6.62, -.05, .16, t, red, X, .85)
        c = on_side(5.75, .12, .28, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((4.32, -.25), (5.2, -.60), (4.37, -.87)): c = on_side(q, zz, .14, sv, ink, N, .55)
        for q, zz in ((7.3, -.28), (8.62, -.28), (10.4, -.68), (12.27, -.68), (15.1, -.68)): c = on_side(q, zz, .14, sv, ink, X, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (2.95, 5.0):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .38, .5 + (s - geo.HINGE(xc) + .20) / .062, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 2.7 * e) / .36, .5 + (s - 20.45) / .06, .6)
        # lamps on the wing tips
        tip = self.wing & (ax > 6.56) & (s < 15.30)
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
    noz = D.of('Nozzle'); a = np.arctan2(D.z - EZ, (np.abs(D.x) - EX) * np.sign(D.x)); D.s = np.where(noz, 13.0 + D.s - geo.ES, D.s)      # as on the F-16
    m = noz & (D.pm == 12); t = np.clip((D.s - 13.1) / 1.2, 0, 1)
    heat = mix(mix(np.tile(col('77736e'), (n, 1)), col('5a5048'), step(.25, .6, t)), col('453d3a'), step(.6, 1, t))
    heat = mix(heat, col('6a5a68'), .35 * np.exp(-((t - .52) / .10)**2)); heat = mix(heat, col('8a6a48'), .35 * np.exp(-((t - .34) / .07)**2))
    c[m] = heat[m]
    turn = np.where(D.x > 0, a, math.pi - a)                        # the left nozzle is a mirror picture of the right one
    pet = .5 - np.abs(.5 - np.abs(((turn / (2 * math.pi) * 18) - .035) % 1))      # 0 = middle of the gap between two petals
    c = c * (1 - .60 * (1 - step(.025, .055, pet)) * (m & (D.s > 13.13)))[:, None]
    for q in (13.12, 13.40, 13.81): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(D.s - q))) * m)[:, None]
    c = c * (1 + .5 * (st - .5) * m)[:, None]
    # inside: soot with a warm glow deep in the engine
    ins = noz & (D.pm == 11); c = mix(c, col('3a332e'), ins * step(13.6, 14.3, D.s) * .8); c = c * (1 - .4 * (1 - step(.01, .04, pet)) * ins)[:, None]
    c = mix(c, col('ff8a2a'), ins * (1 - step(13.06, 13.24, D.s)) * .75)
    # rockets: coloured bands
    for i in range(1, 9):
        _, s0, _, L, _, kind = geo.ROCKETS[(i - 1) // 2]; q = D.ob == D.names.index(f'Rocket{i}')
        u = (D.s - s0) / L; w = q & (D.pm == 2)
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in {'r73': (.07, .17, .30, .52, .84), 'r77': (.16, .33, .42, .66, .86), 'r33': (.23, .34, .45, .62, .82, .90)}[kind]: c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind != 'r73': c = mix(c, col('cfd3d4'), (q & (D.pm == 13)) * .75)
    bm = D.of('Bomb') & (D.pm == 17); c = mix(c, col('6d7466'), bm * step(.45, .65, st) * .5); c = mix(c, col('8b8f8a'), bm * D.edge * .5)
    # screens
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    level = .47 + geo.DZ + np.where(D.s > 5.2, geo.CREW[1][1], geo.CREW[0][1])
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
