"""Paints the F/A-18.   python3 paint.py <out dir> <surface|detail|skin ...>   needs maps_*.npz from bake.py
The brushes (noise, relief, saving) are those of the F-16; here is only what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint16', os.path.join(HERE, '..', 'f16', 'paint.py')); p16 = importlib.util.module_from_spec(_q); sys.modules['paint16'] = p16; _q.loader.exec_module(p16)
import marks, geo
Sheet, col, mix, step, dist, _fbm, H, bolt = p16.Sheet, p16.col, p16.mix, p16.step, p16.dist, p16._fbm, p16.H, p16.bolt
OUT = sys.argv[1]
EX, EZ = geo.EX, geo.EZ
NOSE = 1.95
FR = (1.95, 2.62, 3.30, 4.60, 5.60, 6.70, 7.75, 8.60, 9.40, 10.3, 11.3, 12.3, 13.3, 14.3, 15.3, 16.1)
RIBS = (2.90, 3.85, 4.84, 5.55)


class Jet(p16.Jet):
    LE = staticmethod(lambda x: geo.LE0(x) - .13 * (x > geo.TOOTH))

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.stab, self.flap, self.rud, self.tank, self.door = self.of('Stab'), self.of('Flaperon', 'Aileron'), self.of('Rudder'), self.of('Tank'), self.of('Door')
        sn, cs = math.sin(geo.CANT), math.cos(geo.CANT)
        self.h = (ax - geo.FX) * sn + (z - geo.FZ) * cs             # height along the slanted fin
        t = (ax - geo.FX) * cs - (z - geo.FZ) * sn
        self.fin = self.rud | (body & (np.abs(t) < .085) & (self.h > .13) & (s > 12.6) & (np.abs(self.nx) > .4))
        wz = geo.WZ(ax)
        thick = body & (ax > 1.99) & (s > 8.0) & (s < 13.0)
        self.pyl = thick & ((z < wz - .125) | ((np.abs(self.nx) > .75) & (z < wz - .03) & (ax < 6.1)))
        self.wing = self.flap | (thick & ~self.pyl)
        self.ventral = body & (z < -1.17) & (s > 12.5) & (s < 14.45) & (ax > .38) & (ax < 1.06)
        self.fus = body & ~self.wing & ~self.fin & ~self.pyl
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.lines()

    def lines(self):
        x, s, z, ax, h = self.x, self.s, self.z, self.ax, self.h
        L = np.zeros(len(x), np.float32); E = L.copy(); R = L.copy()
        w = .0062; self.D = L.copy(); self.C = L.copy()
        def add(d, m, k=1.0, rivets=None):
            nonlocal L, E, R
            a = np.abs(d)
            L = np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k)
            E = np.maximum(E, (1 - step(w * .6, w * 1.8, np.abs(d - w * 2.2))) * m * k)
            self.D = np.maximum(self.D, np.exp(-a / .038) * m * k)
            if rivets is not None:
                q = np.minimum(np.hypot(a - .034, ((rivets / .048) % 1 - .5) * .048), 9)
                R = np.maximum(R, (1 - step(.004, .0085, q)) * m)
        def rect(a, b, a0, a1, b0, b1, m, k=.95):
            r = .03; qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
            near = m & (np.abs(d) < .08)
            add(np.where(near, d, 9), near, k)
            along = np.where(qx > qy, b, a)
            q = np.hypot(d + .024, ((along / .06) % 1 - .5) * .06)
            self.C = np.maximum(self.C, (1 - step(.0055, .010, q)) * near)
        F = self.fus; along = np.abs(self.ny) < .85
        girth = np.where(self.side, z, x)
        glass = (s > 3.2) & (s < 7.7) & (z > .57)
        for q in FR:
            add(s - q, F & along & ~glass & ~((q == 13.3) & self.ventral), 1, girth)
        S, U, B = F & self.side, F & self.up, F & self.down
        add(z + .30, S & (s > NOSE) & (s < 8.3) & (ax < .66), 1, s)
        add(z - .10 - .06 * (s - 2), S & (s > NOSE) & (s < 3.9), 1, s)
        add(z + .52, S & (s > 9.6) & (s < 16.4) & (ax > .9), 1, s)
        add(z + .92, S & (s > 9.6) & (s < 14.3) & (ax > .9), .9, s)
        add(ax - .34 + .018 * (s - 8), U & (s > 7.75) & (s < 15.3), 1, s)
        add(ax - .84, U & (s > 5.6) & (s < 16.1), 1, s)
        add(ax - 1.42, U & (s > 7.3) & (s < 14.3), 1, s)
        xs = np.interp(s, [q[0] for q in geo.BODY], [q[5] for q in geo.BODY])
        for up in (U, B): add(xs - ax - .20, up & (s > 5.0) & (s < 8.3) & (ax > .72), .9, s)
        add(ax - .33, B & (s > 1.95) & (s < 8.3) & (z < -.4), 1, s)
        add(ax - .24, B & (s > 9.6) & (s < 15.3) & (z < -.8), .9, s)
        add(ax - 1.24, B & (s > 9.6) & (s < 14.3), .9, s)
        W = self.wing & (np.abs(self.nz) > .5)
        le = self.LE(ax)
        add(s - le - .56 + .055 * (ax - 2), W & (ax < 6.1), 1, ax)
        add(s - geo.HINGE(ax) + .30, W & ~self.flap & (ax < 6.1), .9, ax)
        add(s - le - 1.55 + .16 * (ax - 2), W & ~self.flap & (ax < 4.84), .8, ax)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + (.0 if q == 4.84 else .56 - .055 * (ax - 2))), 1, s)
        for q in (3.10, 5.2): add(ax - q, self.flap & W, .8, s)
        T = self.stab
        add(s - (13.62 + (ax - 1.42) * .863) - .30, T, .9, ax); add(ax - 2.2, T & (s > 14.6), .8, s); add(ax - 3.2, T, .8, s); add(s - 17.2, T & (ax > 3.2), .7, ax)
        fl, ft = geo.FLE(h), geo.FTE(h)
        V = self.fin
        add(s - fl - .34, V & (h < 2.6), .9, h)
        for q in (.42, 1.02, 1.55, 2.10, 2.62): add(h - q, V & (s > fl + .34) & ~self.rud, .9, s)
        add(s - fl - (ft - fl) * .48, V & ~self.rud & (h < 2.1), .7, h); add(h - 1.2, self.rud, .8, s)
        for q in (8.0, 9.0, 10.6, 11.6): add(s - q, self.tank, .9, np.arctan2(z + .92, ax - 2.45) * .36)
        add(z + .92, self.tank & (s > 8.0) & (s < 11.6), .7, s)
        # hatches
        for a0, a1, b0, b1 in ((2.05, 2.5, -.18, .06), (3.55, 4.25, -.24, -.02), (4.75, 5.45, -.62, -.38), (5.75, 6.5, -.20, .0), (6.85, 7.6, -.62, -.38), (3.5, 4.2, -.62, -.40)):
            rect(s, z, a0, a1, b0, b1, S & (ax < .7))
        for a0, a1, b0, b1 in ((9.65, 10.15, -.44, -.2), (10.5, 11.1, -.84, -.6), (12.5, 13.1, -.42, -.18), (13.5, 14.1, -.84, -.6), (14.5, 15.1, -.44, -.1), (15.45, 15.95, -.75, -.45)):
            rect(s, z, a0, a1, b0, b1, S & (ax > .9))
        for a0, a1, b0, b1 in ((6.9, 7.5, .98, 1.3), (8.0, 8.4, 1.0, 1.3), (9.6, 10.1, .95, 1.3), (10.6, 11.1, 1.0, 1.3), (11.5, 12.1, .92, 1.32), (13.5, 14.1, .42, .75), (14.5, 15.1, .40, .75), (15.45, 15.95, .42, .8)):
            rect(s, ax, a0, a1, b0, b1, U)
        rect(s, x, 2.10, 2.55, -.16, .24, U)                       # door of the refuelling probe, right side
        rect(s, x, 9.55, 10.15, -.15, .15, U); rect(s, x, 12.45, 12.95, -.11, .11, U)
        for a0, a1, b0, b1 in ((9.95, 10.4, 2.25, 2.6), (10.7, 11.05, 3.2, 3.55), (10.9, 11.4, 4.15, 4.55), (11.15, 11.5, 5.0, 5.35)):
            rect(s, ax, a0, a1, b0, b1, W & ~self.flap)
        for a0, a1, b0, b1 in ((2.2, 2.9, .06, .26), (3.4, 4.2, .06, .27), (6.5, 7.3, .06, .27), (9.7, 10.2, .45, 1.1), (14.7, 15.2, .40, .95), (15.45, 15.95, .40, .95)):
            rect(s, ax, a0, a1, b0, b1, B)
        self.gear = [(4.75, 6.10, 0, .19), (10.45, 12.20, .33, 1.18)]
        for a0, a1, b0, b1 in self.gear: rect(s, ax if b0 else x, a0, a1, b0 if b0 else -b1, b1, B, 1)
        add(x, B & (s > 4.75) & (s < 6.1), 1)
        self.L, self.E, self.R = L, E, R
        q = np.digitize(s, FR) * 7 + np.digitize(ax, (.34, .84, 1.42, 1.99) + RIBS) * 31 + np.digitize(z, (-.92, -.52, -.3, .1)) * 101 * ~(self.fin | self.wing | self.stab) + np.digitize(h, (.42, 1.02, 1.55, 2.1, 2.62)) * 101 * self.fin + self.ob * 977 + (x > 0) * 5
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
        gun = self.fus & (z > -.1)
        c = mix(c, col('24262a'), .55 * np.exp(-(ax / .085)**2) * step(1.62, 1.78, s) * (1 - step(1.95, 3.2, s)) * gun * (.7 + .6 * self.streak))
        c = mix(c, col('3a3835'), .50 * step(15.5, 16.5, s + .7 * (self.streak - .5)) * self.fus)
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(8, 10, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .65) * (ax < 2.7) * (s > 6.6) * (s < 12))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col(metal), wear * .75 * self.chips())
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        out = ~self.intake; ch = self.chips()
        h = -.0034 * self.L - .0008 * self.R - .0012 * self.C
        h = h + out * (.0050 * (self.fbm(1.9, 2, 61) - .5) * self.fus + .0030 * (self.fbm(2.6, 2, 71) - .5))
        h = h + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L) - .0009 * ch
        self.relief(h, f'{OUT}/paint_normal.png')
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .16 * step(15.5, 16.5, self.s) * self.fus
        q = np.where(self.steel, .38, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, ch * .9), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1)
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(8.5, 9.9, self.s - .8 * np.clip(-self.z, 0, 1))
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        w = np.interp(self.s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        deck = self.fus & (self.s > 3.36) & (self.s < 8.0) & (self.ax < w - .035) & (self.nz > .1) & (self.z > .4) & (self.z < .97) & ~((self.nz < .8) & (self.ax > .3) & (self.s < 7.2))
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def decal(self, c, img, color, where, u, v, k=1.0):
        keep, self.fine = self.fine, self.fine * .82 + .06        # the signs of this jet are less worn, so the number can be read
        c = super().decal(c, img, color, where, u, v, k); self.fine = keep
        return c

    def signs(self, c, ink, light, number='123', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0, up=None):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - ((z if up is None else up) - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        sf = marks.text('SF 123', 70)
        c = on_side(15.32, 1.80, .72, n, ink, F, big, h)
        c = on_side(14.72, .72, .46, sf, ink, F, big, h)
        lo, hi = 2.44, 2.72; q = marks.checks(12, 3, 24); fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        c = on_wing(-4.0, 10.55, 1.15, self.wing & self.up & ~self.flap, 1)
        c = on_wing(4.95, 10.95, .85, self.wing & self.down & ~self.flap, -1)
        T = self.fus & self.side
        c = on_side(6.55, -.36, .62, r, ink, T & (ax < .7), big)
        c = on_side(2.93, -.075, .40, n, ink, T & (s < 3.4), big)
        for sc, zc, a, b, m in ((2.30, .15, .36, .055, T), (12.95, .02 - .62, .055, .42, T & (ax > .9)), (15.2, -.32, .36, .055, T & (ax > .9))):
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 15.45) < .19) & (np.abs(h - 2.27) < .03); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle()
        c = on_side(5.05, .0 - .12, .13, t, 'b5382e', T & (ax < .7), .85); c = on_side(15.72, -.30, .14, t, 'b5382e', T & (ax > .9), .85); c = on_side(4.55, .22, .10, t, 'b5382e', T & (s < 4.6), .85)
        N = T & (ax > .9)
        c = on_side(9.62, -.62, .30, marks.text('DANGER', 60), 'b5382e', N, .85); c = on_side(9.62, -.74, .26, marks.text('AIR INTAKE', 50), 'b5382e', N, .85)
        c = on_side(7.75, -.30, .30, marks.text('DANGER', 60), 'b5382e', T & (ax < .7), .85); c = on_side(7.75, -.42, .26, marks.text('AIR INTAKE', 50), 'b5382e', T & (ax < .7), .85)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((2.27, -.23), (3.9, -.28), (6.12, -.25), (7.2, -.67)): c = on_side(q, zz, .13, sv, ink, T & (ax < .7), .55)
        for q, zz in ((10.8, -.89), (12.8, -.47), (13.8, -.89), (14.8, -.49)): c = on_side(q, zz, .13, sv, ink, N, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc, sc in ((3.3, geo.HINGE(3.3) - .10), (5.1, geo.HINGE(5.1) - .10), (3.0, geo.TE(3.0) - .14)):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .34, .5 + (s - sc) / .058, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 2.6 * e) / .34, .5 + (s - 16.55) / .058, .6)
        tip = self.of('Body') & (ax > 6.27) & (s > 10.12) & (s < 10.34)
        c = np.where((tip & (x < 0))[:, None], col('c81e1e')[None], c)
        return np.where((tip & (x > 0))[:, None], col('17a34a')[None], c)


# glowing lines: (view, points, width); top = (|x|, s), fin = (s, height along the fin)
GLOW = {
    'crimson': {'E8202A': [('top', [(2.1, 9.0), (3.6, 10.55), (3.3, 10.9), (5.2, 11.6)], .10), ('top', [(4.2, 10.3), (5.5, 10.95), (5.85, 11.7)], .065), ('top', [(.34, 8.4), (.62, 9.6), (.40, 10.9), (.55, 12.3)], .075),
                           ('top', [(1.6, 14.3), (2.8, 15.4), (3.6, 16.9)], .075), ('fin', [(13.4, .35), (14.6, 1.05), (14.4, 1.25), (15.7, 2.0)], .075)]},
    'neon': {'22E6E0': [('top', [(2.05, 8.75), (5.95, 10.95), (5.95, 11.85)], .095), ('top', [(.42, 8.3), (.50, 10.4), (.50, 12.4)], .075), ('top', [(1.6, 14.25), (3.9, 16.25), (3.9, 17.2)], .075), ('fin', [(13.25, .35), (15.0, 2.05), (15.9, 2.05)], .085)],
             'FF3BD0': [('top', [(2.3, 9.7), (4.6, 10.95), (4.6, 11.5)], .07), ('top', [(3.1, 10.5), (3.1, 11.4)], .055)]},
    'storm': {'BFE4FF': [('top', bolt((2.05, 9.0), (5.9, 11.7), 8, .32, 1), .10), ('top', bolt((3.8, 10.2), (4.8, 12.3), 4, .22, 2), .06), ('top', bolt((2.7, 9.7), (2.4, 12.4), 5, .22, 3), .06), ('top', bolt((.36, 8.3), (.50, 12.4), 9, .12, 5), .07),
                         ('top', bolt((1.6, 14.2), (3.8, 17.1), 5, .18, 6), .065), ('fin', bolt((13.4, .35), (15.9, 2.1), 5, .17, 7), .075), ('fin', bolt((14.6, 1.2), (15.9, 1.0), 3, .11, 8), .05)]},
}


def skin(J, name):
    x, s, z, ax, n = J.x, J.s, J.z, J.ax, len(J.x)
    solid = lambda h: np.tile(col(h), (n, 1))
    belly = step(.15, .5, -J.nz) * ~J.fin
    nose = J.fus & (s < NOSE)
    ink, light, args, fin = '2b323b', 'c9d0d6', {}, {}
    if name == 'grey':
        a, b = J.blobs((.50, .60), sh=3, k=.62); d = J.blobs((.40,), sh=17)[0]
        c = mix(solid('858e97'), col('5f6974'), a); c = mix(c, col('4d5763'), b * .9); c = mix(c, col('929aa2'), (1 - d) * .8)
        c = mix(c, col('858d95'), belly * .85); c = mix(c, col('656c74'), nose * .9)
    elif name == 'crimson':
        f, g = J.fbm(.95, 4, 3), J.fbm(1.0, 4, 20)
        c = mix(solid('23262b'), col('15171b'), step(.45, .6, f)); c = mix(c, col('6e1018'), step(.585, .62, g) * .85)
        c = mix(c, col('8e141c'), (J.wing & (ax > 5.55)) * 1.); c = mix(c, col('7d1219'), (J.fin & (J.h > 2.10)) * 1.); c = mix(c, col('101114'), nose * 1.)
        ink, light, args = 'b9bcc0', '2a2c30', dict(band='c01824')
    elif name == 'arctic':
        p = .30; qx, qs, qz = [(np.floor(q / p) + .5) * p for q in (x, s, z)]
        f = _fbm((qx * .6 + 60).astype(np.float32), (qs * .5 + 50).astype(np.float32), (qz * .6 + 50).astype(np.float32), 3, H)
        f = f + .11 * (H[(np.floor(x / p).astype(int) * 73856093 ^ np.floor(s / p).astype(int) * 19349663 ^ np.floor(z / p).astype(int) * 83492791) & 65535] - .5)
        c = solid('d9e2e6')
        for h, q in (('9fb9c4', .46), ('4f8494', .53), ('2f5b6b', .61)): c = mix(c, col(h), (f > q) * 1.)
        c = mix(c, col('dfe7ea'), belly * .9); c = mix(c, col('4b5f69'), nose * .9)
        ink, light = '1d3a47', 'eef3f5'
    elif name == 'neon':
        c = mix(solid('4a1670'), col('2c0d4d'), step(8, 16.5, s) * .8); c = mix(c, col('8a1f9c'), (1 - step(.8, 2.8, s)) * J.fus * .9)
        g = np.maximum(np.abs((x / .6) % 1 - .5), np.abs((s / .6) % 1 - .5))
        c = mix(c, col('a33fd0'), step(.462, .485, g) * ((J.wing | J.stab) & (J.nz > .3)) * .7)
        c = mix(c, col('1fb9c0'), (J.fus & J.up & (ax < .16) & (s > 8.1)) * .85)
        ink, light, args, fin = 'e9c8ff', '2a0c45', dict(band='ff3bd0'), dict(wear=.55, metal='a080c0')
    elif name == 'tiger':
        w1 = J.fbm(.8, 3); t = np.sin((s + (ax + np.abs(z) * .9) * .55) * 5.0 + w1 * 9 + np.sign(x) * .6); tp = J.fbm(1.6, 3, 9)
        c = mix(solid('d9791c'), col('f0b545'), step(.35, .75, J.fbm(.7, 3, 4))); c = mix(c, col('c25a12'), (J.wing | J.stab) * step(2, 6, ax) * .6)
        c = mix(c, col('eadfc6'), belly * .85); c = mix(c, col('ecdcb6'), J.fin * step(1.9, 2.7, J.h) * .8)
        c = mix(c, col('16130f'), step(-.05, .18, t - .35 - (tp - .5) * 1.6)); c = mix(c, col('1a1613'), nose * 1.)
        ink, light, args = '16130f', 'f3e6c4', dict(big=.0)
    elif name == 'storm':
        f = J.fbm(.55, 5, 2); c = mix(solid('101a2c'), col('3f5878'), step(.42, .66, f)); c = mix(c, col('7e97b4'), step(.60, .76, f) * .7)
        ink, light, fin = 'c4d6ea', '1a2740', dict(wear=.7, metal='8a9ab0')
    elif name == 'shark':
        c = mix(solid('5d6b76'), col('4b5862'), step(.45, .6, J.fbm(.7, 3, 9)))
        b = -.22 + .08 * np.sin(s * 1.3) + .16 * (J.warp - .5)
        c = mix(c, col('c9d2d6'), ((J.fus & (z < b) & (np.abs(J.nz) < .8)) | (J.nz < -.3) & ~J.fin | J.tank & (z < -.92)) * 1.)
        for m in (J.fin & (J.h > 2.16), J.wing & (ax > 5.60)): c = mix(c, col('b3202a'), m * 1.)
        for m in (J.fin & (J.h > 2.09) & (J.h < 2.16), J.wing & (ax > 5.53) & (ax < 5.60)): c = mix(c, col('eef1f2'), m * 1.)
        c = teeth(J, c)
        ink, light, args = '262e35', 'eef1f2', dict(band='b3202a')
    c = J.signs(c.astype(np.float32), ink, light, **args)
    c = J.finish(c, **fin)
    for color, ls in GLOW.get(name, {}).items():
        for view, pts, w in ls:
            if view == 'top': d = dist(pts, ax, s); m = (J.nz > .3) & ~J.fin & ~J.tank & ~J.pyl & (z > -.45)
            else: d = dist(pts, s, J.h); m = J.fin
            c = mix(c, col(color), .5 * np.exp(-(np.maximum(d - w / 2, 0) / .16)**1.2) * m)
            c = mix(c, col(color) * 1.15, (1 - step(w * .35, w * .5, d)) * m)
    return J.shade(c)


def teeth(J, c):
    """the jaws of a shark and an eye on the nose"""
    x, s, z = J.x, J.s, J.z
    m = J.fus & (np.abs(J.nx) > .12) & (s < 4)
    S0, S1 = .62, 2.75
    t = np.clip((s - S0) / (S1 - S0), 0, 1); mid = -.44 - .10 * t**.8 + .10 * t**3
    w = .15 * np.maximum(np.sin(t * math.pi), 0)**.5 * (1 - .2 * t); d = np.abs(z - mid); q = m & (s > S0) & (s < S1)
    c = np.where((q & (d < w))[:, None], col('5a0c12')[None], c)
    saw = np.abs(((s - S0) / .155) % 1 - .5) * 2
    c = np.where((q & (d < w) & (d > w - .085 * (1 - saw)**.8))[:, None], col('f2f1ea')[None], c)
    c = np.where((q & (d >= w) & (d < w + .018))[:, None], col('1a1c1f')[None], c)
    e = np.hypot((s - 1.55) / 1.35, z + .16 + (s - 1.55) * .12); ms = J.fus & (np.abs(J.nx) > .3); lid = z < -.095
    for r0, r1, h in ((0, .082, 'f2f1ea'), (0, .046, 'b3202a'), (0, .02, '0c0c0c'), (.079, .097, '1a1c1f')):
        c = np.where((ms & (e >= r0) & (e < r1) & lid)[:, None], col(h)[None], c)
    return c


def detail():
    D = Sheet('Detail'); n = len(D.x)
    base = {1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '565d64', 7: '76835f', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16110e', 12: '5c5650', 13: '6a6e72', 14: 'b9bdc0', 15: 'fff4d8', 16: '8a7f5e', 17: '596052', 18: 'c9a227'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2)
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    # nozzle: petals, heat colours along the length
    noz = D.of('Nozzle'); a = np.arctan2(D.z - EZ, (np.abs(D.x) - EX) * np.sign(D.x)); D.s = np.where(noz, 13.0 + (D.s - 16.5) / .92, D.s)      # as on the F-16
    m = noz & (D.pm == 12); t = np.clip((D.s - 13.1) / 1.2, 0, 1)
    heat = mix(mix(np.tile(col('77736e'), (n, 1)), col('5a5048'), step(.25, .6, t)), col('453d3a'), step(.6, 1, t))
    heat = mix(heat, col('6a5a68'), .35 * np.exp(-((t - .52) / .10)**2)); heat = mix(heat, col('8a6a48'), .35 * np.exp(-((t - .34) / .07)**2))
    c[m] = heat[m]
    pet = np.abs(((a / (2 * math.pi) * 12) + .25) % 1 - .5)
    c = c * (1 - .55 * (1 - step(.012, .035, pet)) * (m & (D.s > 13.13)))[:, None]
    for q in (13.12, 13.43, 13.86): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(D.s - q))) * m)[:, None]
    c = c * (1 + .5 * (st - .5) * m)[:, None]
    # inside: soot with a warm glow deep in the engine
    ins = noz & (D.pm == 11); c = mix(c, col('3a332e'), ins * step(13.6, 14.3, D.s) * .8); c = c * (1 - .4 * (1 - step(.01, .04, pet)) * ins)[:, None]
    c = mix(c, col('ff8a2a'), ins * (1 - step(13.06, 13.24, D.s)) * .75)
    # rockets: coloured bands
    for i in range(1, 5):
        q = D.of(f'Rocket{i}'); L = 2.95 if i < 3 else 3.4; s0 = 9.05
        u = (D.s - s0) / L; w = q & (D.pm == 2)
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in ((.055, .17, .30, .52, .84) if i < 3 else (.13, .30, .42, .66, .86)): c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if i > 2: c = mix(c, col('cfd3d4'), (q & (D.pm == 13)) * .75)
    bm = D.of('Bomb') & (D.pm == 17); c = mix(c, col('6d7466'), bm * step(.45, .65, st) * .5); c = mix(c, col('8b8f8a'), bm * D.edge * .5)
    # screens
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(np.abs(D.x) - .17, D.z - np.where(D.s > 5.2, .58, .47)) - .045) < .005) * 1.)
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
    metal = np.isin(D.pm, (3, 12, 13, 14)).astype(np.float32)
    rough = {1: .6, 2: .42, 3: .32, 4: .88, 5: .62, 6: .6, 7: .9, 8: .28, 9: .08, 10: .15, 11: .85, 12: .40, 13: .38, 14: .35, 15: .12, 16: .85, 17: .62, 18: .55}
    q = np.full(n, .5, np.float32)
    for k, v in rough.items(): q[D.pm == k] = v
    q = q + .28 * (st - .5) + .22 * (f - .5) + .25 * m * step(.55, 1, t)
    D.save(np.clip(q, .05, .95).astype(np.float32), f'{OUT}/detail_rough.png')
    dirty = np.isin(D.pm, (3, 14)) * step(.5, .72, st) * .5
    D.save(np.clip(metal * (1 - dirty) - .35 * m * step(.7, 1, t), 0, 1).astype(np.float32), f'{OUT}/detail_metal.png')
    g = D.fbm(30, 2, 9)
    h = .0010 * (f - .5) + .0004 * (g - .5) - .0012 * (1 - step(.01, .03, pet)) * m
    tread = (np.abs((np.abs(D.x) * 34) % 1 - .5) < .10) & ty & (np.abs(D.nx if hasattr(D, 'nx') else D.n[:, 0]) < .5)
    h = h - .004 * tread
    cloth = D.pm == 7
    h = h + cloth * .010 * (D.fbm(9, 3, 77) - .5)
    D.relief(h, f'{OUT}/detail_normal.png')


if __name__ == '__main__':
    names = sys.argv[2:]
    if 'detail' in names: detail(); names.remove('detail')
    if names:
        J = Jet()
        if 'surface' in names: J.surface(); names.remove('surface')
        for k in names: J.save(skin(J, k), f'{OUT}/skin_{k}.png'); print(k, flush=True)
