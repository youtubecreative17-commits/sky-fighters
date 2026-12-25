"""Paints the Su-57.   python3 paint.py <out dir> <surface|detail|grey>   needs maps_*.npz from bake.py
The brushes are those of the F-16, weather and signs those of the F/A-18; here is only what lies in another place on this jet."""
import sys, os, math, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import geo
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks
Sheet, col, mix, step, H = p18.Sheet, p18.col, p18.mix, p18.step, p18.H
OUT = sys.argv[1]
NUMBER = '157'
NOSE = 2.05
FR = (2.05, 2.75, 3.6, 4.5, 5.4, 6.6, 7.2, 8.3, 9.4, 10.5, 11.6, 12.6, 13.6, 14.6, 15.6, 16.5)
RIBS = (3.55, 4.35, 5.25, 6.05)
saw = lambda v, p, h: h * (np.abs((v / p) % 1 - .5) * 2 - .5)       # teeth of the joints, so the radar does not see them


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        self.bay = self.pm == geo.BAY
        body = self.of('Body', 'Wings') & ~self.bay
        self.stab, self.flap, self.door = self.of('Stab'), self.of('Flaperon', 'Aileron'), self.of('Door')
        self.levcon, self.fin, self.rud = self.of('Levcon'), self.of('Rudder'), self.of('Rudder')
        self.bdoor = self.of('Bay') & ~self.bay
        self.tank = self.pyl = np.zeros(len(x), bool)
        sn, cs = math.sin(geo.CANT), math.cos(geo.CANT)
        self.h = (ax - geo.FX) * sn + (z - geo.FZ) * cs             # height along the slanted fin
        self.pod = (body | self.of('BaySide')) & (ax > 2.19) & (s > 8.75) & (s < 15.5) & (z < -.17)
        self.wing = self.flap | (body & (ax > 2.735) & (s > 8.9) & (s < 16.1) & ~self.pod & (np.abs(z - geo.WZ(ax)) < .18))
        self.foot = body & (ax > 2.1) & (ax < 2.52) & (s > 13.75) & (s < 18) & (z > .30)
        self.fus = (body | self.bdoor) & ~self.wing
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
        F = self.fus; along = np.abs(self.ny) < .85
        girth = np.where(self.side, z, x)
        glass = (s > 3.05) & (s < 6.9) & (z > .57)
        tooth = lambda q: saw(girth, .46, .10) if q in (2.05, 5.4, 9.4, 13.6) else 0
        for q in FR: add(s - q - tooth(q), F & along & ~glass & ~self.bdoor & ~self.foot, 1, girth)
        S, U, B = F & self.side, F & self.up & ~self.foot, F & self.down & ~self.bdoor
        front = S & (ax < 1.1)
        add(z + .30, front & (s > NOSE) & (s < 7.4), 1, s)
        add(z - .12 - .05 * (s - 2), front & (s > NOSE) & (s < 4.4), 1, s)
        N = S & (ax > .75) & (s > 7.6) & ~self.pod
        add(z + .52, N & (s < 17.4), 1, s); add(z + .86, N & (s < 15), .9, s)
        add(ax - .40 + .012 * (s - 8), U & (s > 7.0) & (s < 18.6), 1, s)
        add(ax - .93, U & (s > 5.6) & (s < 17.3), 1, s)
        add(ax - 1.50, U & (s > 8.3) & (s < 17.4), .9, s)
        add(ax - 2.08, U & (s > 9.4) & (s < 17.4), 1, s)
        xs = np.interp(s, [q[0] for q in geo.BODY], [q[5] for q in geo.BODY])
        for up in (U, B): add(xs - ax - .20, up & (s > 4.9) & (s < 7.7) & (ax > .75), .9, s)
        add(ax - .36, B & (s > NOSE) & (s < 7.3), 1, s)
        add(ax - .30, B & (s > 16.3) & (s < 19), .9, s)
        add(ax - 1.20, B & (s > 9) & (s < 17.4), .9, s); add(ax - 1.85, B & (s > 9) & (s < 17.4) & ~self.pod, .9, s)
        add(s - 18.2, F & (ax < .7), .9, girth); add(s - 19.1, F & (ax < .7), .9, girth)
        for q in (10.2, 11.1, 12.0): add(s - q, self.pod & ~self.of('BaySide'), .8, z)
        add(s - 12.6, self.pod, 1, z); add(s - 14.1, self.pod, 1, z)
        for q in (8.47, 9.55, 10.62, 13.05, 14.1, 15.15): add(s - q, self.of('Bay1', 'Bay2') & ~self.bay, .55, x)      # plates of the bay doors
        # wing: movable leading edge, spars, ribs
        W = self.wing & (np.abs(self.nz) > .5); le = self.LE(ax)
        add(s - le - .74 + .05 * (ax - 2.74), W & (ax < 6.85), 1, ax)
        add(s - geo.HINGE(ax) + .34, W & ~self.flap & (ax < 6.85), .9, ax)
        add(s - le - 2.2 + .30 * (ax - 2.74), W & ~self.flap & (ax < 5.25), .8, ax)
        add(s - le - 3.6 + .55 * (ax - 2.74), W & ~self.flap & (ax < 4.35), .8, ax)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + .74 - .05 * (ax - 2.74)), 1, s)
        for q in (3.05, 4.9): add(ax - q, W & (s < le + .74 - .05 * (ax - 2.74)), .8, s)
        for q in (3.7, 5.7): add(ax - q, self.flap & W, .8, s)
        add(ax - 6.82, W, .9, s)
        V = self.levcon; add(s - geo.VLE(ax) - .30, V, .9, ax); add(ax - 2.05, V, .8, s)
        T = self.stab
        t0 = 16.30 + (ax - 2.6) * geo.SW
        add(s - t0 - .36, T, .9, ax); add(ax - 3.3, T & (s > t0 + .36), .8, s); add(ax - 4.2, T & (s > t0 + .36), .8, s); add(s - 18.75 - .33 * (ax - 2.6), T & (ax < 4.6), .8, ax)
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin
        add(s - fl - .36, V & (h < 2.0), .9, h); add(s - ft + .30, V & (h < 2.0), .9, h)
        for q in (.55, 1.12, 1.62, 2.0): add(h - q, V & ((s > fl + .36) | (q == 2.0)), .9, s)
        add(s - fl - (ft - fl) * .5, V & (h < 2.0) & (h > .55), .7, h)
        # hatches
        for a0, a1, b0, b1 in ((2.2, 2.62, -.20, .06), (3.75, 4.35, -.22, .02), (4.65, 5.25, -.60, -.38), (5.6, 6.4, -.24, -.04), (6.75, 7.1, -.60, -.38), (2.95, 3.45, -.55, -.36)): rect(s, z, a0, a1, b0, b1, front, teeth=.05)
        for a0, a1, b0, b1 in ((9.6, 10.2, -.44, -.2), (15.85, 16.35, -.42, -.10), (16.65, 17.2, -.45, -.05), (15.75, 16.4, -.78, -.58)): rect(s, z, a0, a1, b0, b1, N, teeth=.05)
        for a0, a1, b0, b1 in ((7.4, 7.9, .48, .82), (8.5, 9.2, 1.05, 1.42), (9.7, 10.3, .48, .85), (10.8, 11.4, 1.58, 2.0), (11.8, 12.4, 1.0, 1.42), (12.8, 13.4, .46, .82), (13.8, 14.4, 1.58, 1.98), (14.8, 15.4, 1.02, 1.42), (15.8, 16.3, 1.58, 1.95), (14.8, 15.4, .46, .82), (16.65, 17.25, 1.05, 1.42), (11.8, 12.3, 2.18, 2.5)): rect(s, ax, a0, a1, b0, b1, U, teeth=.07)
        rect(s, x, 8.6, 9.15, -.18, .18, U, teeth=.06); rect(s, x, 10.7, 11.4, -.24, .24, U, teeth=.06); rect(s, x, 16.75, 17.4, -.2, .2, U, teeth=.06)
        rect(s, -x, 2.25, 3.0, .10, .34, U, teeth=.04)                     # refuelling boom, left side
        for a0, a1, b0, b1 in ((11.0, 11.5, 2.95, 3.35), (12.7, 13.2, 3.7, 4.1), (13.0, 13.5, 4.55, 4.95), (13.65, 14.0, 5.4, 5.8)): rect(s, ax, a0, a1, b0, b1, W & ~self.flap, teeth=.06)
        for a0, a1, b0, b1 in ((2.3, 3.0, .06, .28), (3.3, 4.2, .06, .28), (6.5, 7.1, .06, .28), (9.5, 10.3, 1.28, 1.78), (11.2, 12.0, 1.28, 1.78), (13.7, 14.4, 1.28, 1.78), (15.7, 16.4, 1.28, 1.75)): rect(s, ax, a0, a1, b0, b1, B & ~self.pod, teeth=.06)
        self.gear = [(4.95, 6.25, 0, .22)]
        for a0, a1, b0, b1 in self.gear: rect(s, x, a0, a1, -b1, b1, B, 1, teeth=.05)
        add(x, B & (s > 4.95) & (s < 6.25), 1)
        for s0, s1 in geo.BAYS:                  # toothed frame around the bays
            rect(s, x, s0 - .10, s1 + .10, -geo.BX - .05, geo.BX + .05, B, 1, teeth=.09)
        L, E, R = [q * ~self.bay for q in (L, E, R)]; self.D = self.D * ~self.bay; self.C = self.C * ~self.bay
        self.L, self.E, self.R = L, E, R
        q = np.digitize(s, FR) * 7 + np.digitize(ax, (.40, .93, 1.5, 2.08, 2.735) + RIBS) * 31 + np.digitize(z, (-.86, -.52, -.3, .1)) * 101 * ~(self.fin | self.wing | self.stab) + np.digitize(h, (.55, 1.12, 1.62, 2.0)) * 101 * self.fin + self.ob * 977 + (x > 0) * 5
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
        # soot: gun on the right, engines, belly behind the bays
        c = mix(c, col('24262a'), .55 * np.exp(-(((x - .99) / .10)**2)) * step(5.6, 5.95, s) * (1 - step(6.1, 7.4, s)) * (z > -.1) * self.fus * (.7 + .6 * self.streak))
        c = mix(c, col('3a3835'), .55 * step(16.7, 17.6, s + .7 * (self.streak - .5)) * (self.fus & (ax > .76)))
        c = mix(c, col('3a3835'), .30 * step(17.6, 18.6, s + .7 * (self.streak - .5)) * (self.fus | self.stab) * (ax < 3.0))
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(9, 12, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .9) * (ax < 3.2) * (s > 8) * (s < 13.5))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col(metal), wear * .75 * self.chips() * ~self.bay)
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        out = ~self.intake & ~self.bay; ch = self.chips() * ~self.bay
        h = -.0034 * self.L - .0008 * self.R - .0012 * self.C
        h = h + out * (.0050 * (self.fbm(1.9, 2, 61) - .5) * self.fus + .0030 * (self.fbm(2.6, 2, 71) - .5))
        h = h + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L) - .0009 * ch
        self.relief(h, f'{OUT}/paint_normal.png')
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .16 * step(16.6, 17.5, self.s) * self.fus
        q = np.where(self.steel, .38, q); q = np.where(self.bay, .55, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, ch * .9), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1)
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(7.9, 9.9, self.s - .8 * np.clip(-self.z, 0, 1))
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where((self.intake & (self.s > 13))[:, None], col('0b0c0d')[None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('141518')[None], c)
        c = np.where((self.pm == 9)[:, None], col('2a1c12')[None] * (.6 + .4 * a)[:, None], c)          # amber glass of the sights
        c = np.where(self.bay[:, None], col('c4cbc3')[None] * (1 + .16 * (self.streak - .5) + .14 * (self.fine - .5) - .25 * step(.56, .72, self.mid))[:, None] * (.75 + .25 * a)[:, None], c)
        w = np.interp(self.s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        deck = self.fus & (self.s > 3.21) & (self.s < 6.6) & (self.ax < w - .035) & (self.nz > .1) & (self.z > .4) & (self.z < .97) & ~((self.nz < .8) & (self.ax > .3) & (self.s < 6.3))
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number=NUMBER, band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0, up=None):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - ((z if up is None else up) - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(16.75, 1.36, .82, n, ink, F, big, h)
        c = on_side(16.35, .34, .50, marks.text('SF ' + number, 70), ink, F, big, h)
        lo, hi = 1.74, 1.98; fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, marks.checks(11, 2, 24), band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        for xc in (-4.6, 4.6): c = on_wing(xc, 13.0, 1.35, self.wing & self.up & ~self.flap, 1)
        for xc in (-4.6, 4.6): c = on_wing(xc, 13.0, 1.15, self.wing & self.down & ~self.flap, -1)
        T = (self.fus | self.of('Body')) & self.side & (ax < 1.2) & (s < 7.4)
        c = on_side(4.95, -.12, .66, n, ink, T, big)
        c = on_side(6.0, -.42, .60, r, ink, T, big)
        N = self.fus & self.side & (ax > 1.2) & ~self.pod
        for sc, zc, a, b, m in ((2.40, .17, .40, .055, T), (16.5, -.52, .40, .055, N)):       # formation lights
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2); c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 16.95) < .22) & (np.abs(h - .86) < .03); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        c = on_side(3.95, .24, .12, t, red, T, .85); c = on_side(4.2, .24, .12, t, red, T, .85); c = on_side(17.2, -.30, .14, t, red, N, .85)
        c = on_side(9.0, -.62, .30, marks.text('DANGER', 60), red, N, .85); c = on_side(9.0, -.74, .26, marks.text('AIR INTAKE', 50), red, N, .85)
        c = on_side(6.95, -.18, .30, marks.text('DANGER', 60), red, T, .85); c = on_side(6.95, -.30, .26, marks.text('AIR INTAKE', 50), red, T, .85)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((2.41, -.24), (4.05, -.265), (5.9, -.075)): c = on_side(q, zz, .13, sv, ink, T, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            up = self.up & (x * e > 0)
            for xc, sc in ((3.4, geo.HINGE(3.4) - .12), (5.6, geo.HINGE(5.6) - .12), (3.6, geo.TE(3.6) - .16)): c = self.decal(c, nz, ink, self.wing & up, .5 + (x - xc * e) / .34, .5 + (s - sc) / .058, .6)
            c = self.decal(c, nz, ink, self.stab & up, .5 + (x - 3.6 * e) / .34, .5 + (s - 18.7) / .058, .6)
            c = self.decal(c, nz, ink, self.levcon & up, .5 + (x - 2.0 * e) / .30, .5 + (s - 8.45) / .052, .6)
        # thin red frame of the weapon bays
        for s0, s1 in geo.BAYS:
            d = np.maximum(np.abs(s - (s0 + s1) / 2) - (s1 - s0) / 2, np.abs(x) - geo.BX)
            c = mix(c, col(red), .55 * (np.abs(d + .06) < .009) * self.bdoor * (np.abs(z) > .5) * (self.fine > .40))
            c = on_wing_text(self, c, 'WEAPON BAY', 0.27, s0 + .35, red); c = on_wing_text(self, c, 'KEEP CLEAR', -.27, s1 - .35, red)
        tip = self.of('Wings') & (ax > 6.93)
        lamp = lambda e: tip & (x * e > 0) & (s > geo.LE(7.0) + .18) & (s < geo.LE(7.0) + .44)
        c = np.where(lamp(-1)[:, None], col('c81e1e')[None], c)
        return np.where(lamp(1)[:, None], col('17a34a')[None], c)


def on_wing_text(J, c, text, xc, sc, color):
    img = marks.text(text, 50); w = .34
    return J.decal(c, img, color, J.of('Bay1', 'Bay2') & ~J.bay & J.down, .5 - (J.x - xc) / w, .5 + (J.s - sc) / (w * img.shape[0] / img.shape[1]), .75)


def skin(J, name):
    n = len(J.x); solid = lambda h: np.tile(col(h), (n, 1))
    belly = step(.15, .5, -J.nz) * ~J.fin
    nose = J.fus & (J.s < NOSE + saw(np.where(J.side, J.z, J.x), .46, .10))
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
    noz = D.of('Nozzle'); a = np.arctan2(D.z - geo.EZ, (np.abs(D.x) - geo.EX) * np.sign(D.x)); q = D.s - geo.NS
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
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in ((.055, .17, .30, .52, .84) if kind == 'heat' else (.13, .30, .42, .66, .86)): c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind != 'heat': c = mix(c, col('cfd3d4'), (r & (D.pm == 13)) * .75)
    bm = D.of('Bomb') & (D.pm == 17); c = mix(c, col('6d7466'), bm * step(.45, .65, st) * .5); c = mix(c, col('8b8f8a'), bm * D.edge * .5)
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(np.abs(D.x) - .17, D.z - .45 - geo.CREW[1]) - .045) < .005) * 1.)
    ck = D.pm == 6; bx = (np.abs((D.s * 22) % 1 - .5) < .2) & (np.abs((D.x * 30) % 1 - .5) < .22) & (D.nz > .7) & (np.abs(D.x) > .2)
    c = mix(c, col('a9afb4'), ck * bx * (H[(np.floor(D.s * 22).astype(int) * 31 + np.floor(D.x * 30).astype(int) * 17) & 65535] > .45) * .75)
    ty = D.pm == 4; c = mix(c, col('4a4640'), ty * step(.5, .7, f) * .3)
    c = mix(c, col('3a3632'), np.isin(D.pm, (2, 3, 14)) * D.of('Gear') * step(.5, .72, st) * .45)
    by = D.pm == geo.BAY; c = mix(c, col('5a5a52'), by * step(.52, .75, st) * .45); c = mix(c, col('b5382e'), by * (np.abs(D.z + .70) < .012) * (np.abs(D.x) < .55) * .6)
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
