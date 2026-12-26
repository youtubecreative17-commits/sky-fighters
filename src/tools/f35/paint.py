"""Paints the F-35A.   python3 paint.py <out dir> <surface|detail|grey>   needs maps_*.npz from bake.py
The brushes are those of the F-16, weather and signs those of the F/A-18; here is only what lies in another place on this jet."""
import sys, os, math, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import geo
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks
Sheet, col, mix, step, H = p18.Sheet, p18.col, p18.mix, p18.step, p18.H
OUT = sys.argv[1]
NUMBER = '135'
NOSE = 1.30
FR = (1.30, 2.25, 3.2, 4.1, 5.0, 5.9, 6.5, 7.4, 8.3, 9.2, 10.4, 11.3, 12.1, 12.8)
RIBS = (2.75, 3.55, 4.30)
saw = lambda v, p, h: h * (np.abs((v / p) % 1 - .5) * 2 - .5)       # teeth of the joints, so the radar does not see them


class Jet(p18.Jet):
    LE = staticmethod(lambda x: np.interp(x, (1.5, 1.78, 2.03, 2.20, 2.34, 2.56, 5.36), (6.75, 7.08, 7.57, 7.83, 7.955, geo.LE(2.56), geo.LE(5.36))))

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        self.bay = self.pm == geo.BAY
        body = self.of('Body', 'Wings') & ~self.bay
        self.stab, self.flap, self.door, self.rud = self.of('Stab'), self.of('Flaperon'), self.of('Door'), self.of('Rudder')
        self.bdoor = self.of('Bay') & ~self.bay
        self.tank = self.pyl = np.zeros(len(x), bool)
        sn, cs = math.sin(geo.CANT), math.cos(geo.CANT)
        self.h = (ax - geo.FX) * sn + (z - geo.FZ) * cs             # height along the slanted fin
        t = (ax - geo.FX) * cs - (z - geo.FZ) * sn
        self.fin = self.rud | (self.of('Wings') & (np.abs(t) < .06) & (self.h > .10) & (s > 11.5) & (np.abs(self.nx) > .4))
        self.wing = self.flap | (self.of('Wings') & ~self.bay & ~self.fin & (np.abs(z - geo.WZ(ax)) < .13) & (s < 12.55) & ((ax > 1.80) & (s > 7.0)) & ~((z < -.055) & (ax < 2.47)))
        self.pod = self.of('Wings') & ~self.wing & ~self.fin & (ax > 1.42) & (s > 7.5) & (s < 12.4) & (z < -.05) & (z > -.56) & (self.nz < .3)
        self.fus = (body | self.bdoor) & ~self.wing & ~self.fin
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        # how deep a place lies in the intake, measured from its slanted lip (the nose body is its inner wall)
        lip = 4.34 + 1.4 * np.clip(-z / .93, 0, 1)
        self.deep = s - lip
        self.throat = self.of('Body') & (z < -.02) & (z > -.86) & (ax > .45) & (s > 4.4) & (self.pm == 0) & (np.abs(self.nx) > .2)
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.glass = self.pm == 9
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
        F = self.fus & ~self.throat | (self.throat & (self.deep < 0)); along = np.abs(self.ny) < .85
        girth = np.where(self.side, z, x)
        glass = (s > 1.7) & (s < 4.75) & (z > .50) & (ax < .60)
        tooth = lambda q: saw(girth, .40, .10) if q in (1.30, 4.1, 8.3, 11.3) else 0
        for q in FR: add(s - q - tooth(q), F & along & ~glass & ~self.bdoor & ~(self.pod & (q not in (8.3, 9.2, 10.4))), 1, girth)
        S, U, B = F & self.side, F & self.up, F & self.down & ~self.bdoor
        nose = self.of('Body'); trunk = self.of('Wings') & ~self.pod
        front = S & nose & (s < 6.2)
        ze = np.interp(s, [q[0] for q in geo.BODY], [q[4] for q in geo.BODY])
        add(z - ze, F & nose & (s > .25) & (s < 4.5), .9, s)                                   # the edge along the nose
        add(z + .55, front & (s > NOSE) & (s < 5.0), 1, s)
        add(z - .18 - .06 * (s - 2), front & (s > NOSE) & (s < 4.3), .9, s)
        N = S & trunk & (ax > 1.2)
        add(z + .34, N & (s > 5.0) & (s < 12.6), 1, s); add(z + .74, N & (s > 5.6) & (s < 11.8), .9, s)
        add(ax - .36, U & nose & (s > 5.0) & (s < 13.1), 1, s)
        add(ax - .80, U & nose & (s > 5.0) & (s < 12.6), 1, s)
        add(ax - 1.52, U & trunk & (s > 5.0) & (s < 13.9), .9, s)
        add(ax - .24, B & nose & (s > NOSE) & (s < 3.6), 1, s); add(ax - .33, B & nose & (s > 5.0) & (s < 6.0), .9, s)
        add(ax - .42, B & (s > 10.9) & (s < 13.2), .9, s); add(ax - 1.0, B & (s > 10.5) & (s < 13.9), .9, s)
        for q in (7.28, 8.06, 8.84, 9.62): add(s - q, self.bdoor, .55, x)      # plates of the bay doors
        for q in (8.7, 9.75): add(s - q, self.pod, .7, x)
        add(ax - 2.0, self.pod & (s > 8.0) & (s < 11.6), .9, s)
        # wing: movable leading edge, spars, ribs
        W = self.wing & (np.abs(self.nz) > .5); le = self.LE(ax)
        add(s - le - .42, W & (ax > 2.36) & (ax < 5.18), 1, ax); add(ax - 2.36, W & (s < le + .42), 1, s)
        add(s - geo.HINGE(ax) + .28, W & ~self.flap & (ax < 5.18), .9, ax)
        add(s - le - 1.45 + .20 * (ax - 2.4), W & ~self.flap & (ax < 4.35), .8, ax)
        add(s - le - 2.35 + .45 * (ax - 2.4), W & ~self.flap & (ax < 3.6), .8, ax)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + .42), 1, s)
        for q in (3.4, 4.5): add(ax - q, W & (s < le + .42), .8, s)
        for q in (2.9, 3.9): add(ax - q, self.flap & W, .8, s)
        add(ax - 5.18, W, .9, s)
        T = self.stab; t0 = 12.86 + .667 * (ax - geo.SX)
        add(s - t0 - .30, T & (ax > geo.SX), .9, ax)
        for q in (2.25, 2.8): add(ax - q, T & (s > t0 + .30), .8, s)
        add(s - 15.02 + .25 * (ax - 1.75), T & (ax < 3.2), .8, ax)
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin
        add(s - fl - .30, V & (h < 2.16), .9, h); add(s - geo.FHI(h) + .22, V & ~self.rud & (h < 2.16) & (h > .2), .9, h)
        for q in (.62, 1.18, 1.70): add(h - q, V & (s > fl + .30), .9, s)
        add(h - 2.16, V, .9, s)
        # hatches, all with pointed front and back edges
        for a0, a1, b0, b1 in ((1.55, 1.95, -.46, -.22), (2.45, 3.05, -.48, -.12), (3.4, 3.9, -.47, -.20), (3.3, 3.95, .02, .20), (4.25, 4.6, -.86, -.62), (2.4, 2.9, -.78, -.60)): rect(s, z, a0, a1, b0, b1, front, teeth=.06)
        for a0, a1, b0, b1 in ((7.05, 7.7, -.68, -.40), (7.0, 7.4, -.28, -.08), (10.7, 11.2, -.62, -.40), (12.75, 13.2, -.28, -.08), (6.2, 6.7, -.94, -.80), (8.6, 9.2, -.94, -.80)): rect(s, z, a0, a1, b0, b1, N, teeth=.07)
        for a0, a1, b0, b1 in ((5.35, 5.95, .44, .74), (6.4, 7.0, .46, .74), (8.45, 9.05, .42, .74), (9.4, 10.1, .44, .74), (10.6, 11.2, .42, .74), (11.5, 12.0, .42, .72)): rect(s, ax, a0, a1, b0, b1, U & nose, teeth=.07)
        rect(s, x, 5.55, 6.15, -.22, .22, U & nose, teeth=.07); rect(s, x, 7.55, 8.2, -.22, .22, U & nose, teeth=.08); rect(s, x, 10.7, 11.3, -.22, .22, U & nose, teeth=.06)
        rect(s, x, 6.62, 7.32, -.17, .17, U & nose, 1, teeth=.05); add(x, U & nose & (s > 6.62) & (s < 7.32), 1)                     # refuelling boom
        for a0, a1, b0, b1 in ((10.55, 11.05, 1.27, 1.47), (8.0, 8.5, 1.56, 1.72), (12.5, 13.0, 1.56, 1.70)): rect(s, ax, a0, a1, b0, b1, U & trunk, teeth=.05)
        for a0, a1, b0, b1 in ((9.3, 9.75, 2.95, 3.3), (10.2, 10.6, 3.75, 4.1), (10.4, 10.75, 4.5, 4.85), (10.7, 11.1, 2.25, 2.6)): rect(s, ax, a0, a1, b0, b1, W & ~self.flap, teeth=.06)
        for a0, a1, b0, b1 in ((2.35, 2.9, .30, .46), (5.2, 5.75, .10, .26), (10.75, 11.3, .55, .90), (11.6, 12.1, .50, .85)): rect(s, ax, a0, a1, b0, b1, B, teeth=.06)
        rect(s, x, 3.62, 4.98, -.215, .215, B & nose, 1, teeth=.05); add(x, B & nose & (s > 3.62) & (s < 4.98), 1)
        for s0, s1 in geo.BAYS:                  # toothed frame around the bays
            rect(s, ax, s0 - .07, s1 + .07, geo.BX0 - .04, geo.BX1 + .04, B & trunk, 1, teeth=.08)
        # slots of the exhaust on the right shoulder, muzzle door of the gun on the left one
        slot = U & trunk & (x > 1.40) & (x < 1.60) & (s > 5.75) & (s < 6.85) & (((s - .25 * (x - 1.5)) / .11) % 1 < .5)
        self.slot = slot & ((s < 6.05) | (s > 6.25))
        rect(s, -x, 5.25, 5.75, 1.24, 1.42, self.of('Body') & self.up, 1, teeth=.05)
        L, E, R = [q * ~self.bay for q in (L, E, R)]; self.D = self.D * ~self.bay; self.C = self.C * ~self.bay
        self.L, self.E, self.R = L, E, R
        q = np.digitize(s, FR) * 7 + np.digitize(ax, (.36, .80, 1.2, 1.52, 2.36) + RIBS) * 31 * ~(self.fin | (self.fus & self.side)) + (np.digitize(z, (-.74, -.55, -.34)) + 5 * (z > ze)) * 101 * ~(self.fin | self.wing | self.stab) + np.digitize(h, (.62, 1.18, 1.70, 2.16)) * 101 * self.fin + self.ob * 977 + (x > 0) * 5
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
        # soot: gun on the left shoulder, engine, exhaust slots, belly behind the bays
        c = mix(c, col('24262a'), .50 * np.exp(-(((x + 1.33) / .10)**2)) * step(5.0, 5.2, s) * (1 - step(5.5, 7.4, s)) * (self.nz > 0) * self.fus * (.7 + .6 * self.streak))
        c = mix(c, col('2c2b2a'), .45 * np.exp(-(((x - 1.5) / .13)**2)) * step(5.8, 6.2, s) * (1 - step(6.9, 9.0, s)) * (self.nz > 0) * self.fus * (.6 + .8 * self.streak))
        c = np.where(self.slot[:, None], col('17181a')[None], c)
        c = mix(c, col('3a3835'), .55 * step(12.5, 13.3, s + .7 * (self.streak - .5)) * (self.fus & (ax < 1.3)))
        c = mix(c, col('3a3835'), .30 * step(13.3, 14.4, s + .7 * (self.streak - .5)) * (self.fus | self.stab) * (ax < 1.9))
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(6, 9, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .8) * (ax < 2.6) * (s > 5.5) * (s < 11))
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
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .16 * step(12.5, 13.3, self.s) * self.fus
        q = np.where(self.glass, .10, q); q = np.where(self.steel, .38, q); q = np.where(self.bay, .55, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, ch * .9), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1)
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(.30, 1.25, self.deep)
        c = mix(c, col('08090a'), self.throat * step(.45, 1.35, self.deep))
        c = np.where(self.intake[:, None], (col('8f969d')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('141518')[None], c)
        c = np.where((self.pm == 9)[:, None], col('3a2410')[None] * (.6 + .4 * a)[:, None], c)          # amber glass of the sights
        c = np.where(self.bay[:, None], col('c4cbc3')[None] * (1 + .16 * (self.streak - .5) + .14 * (self.fine - .5) - .25 * step(.56, .72, self.mid))[:, None] * (.75 + .25 * a)[:, None], c)
        w = np.interp(self.s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        top = np.interp(self.s, [q[0] for q in geo.CANOPY], [q[2] for q in geo.CANOPY])
        deck = self.of('Body') & (self.s > 1.84) & (self.s < 4.70) & (self.ax < w * 1.07 - .025) & (self.z > .28) & (self.z < top + .002)
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number=NUMBER, band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0, up=None):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - ((z if up is None else up) - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(13.55, 1.18, .86, n, ink, F, big, h)
        c = on_side(12.75, .42, .50, marks.text('SF ' + number, 70), ink, F, big, h)
        lo, hi = 1.84, 2.10; fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, marks.checks(11, 2, 24), band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        for xc in (-3.95, 3.95): c = on_wing(xc, 10.05, 1.15, self.wing & self.up & ~self.flap, 1)
        for xc in (-3.95, 3.95): c = on_wing(xc, 10.05, 1.00, self.wing & self.down & ~self.flap, -1)
        T = self.of('Body') & self.fus & self.side & (s < 4.9) & (z < .7); N = self.of('Wings') & self.fus & self.side & (ax > 1.2) & ~self.pod
        c = on_side(3.05, -.02, .56, n, ink, T, big)
        c = on_side(6.45, -.55, .74, r, ink, N, big)
        for sc, zc, a, b, m in ((1.75, -.12, .36, .05, T), (5.95, -.14, .36, .05, N), (12.3, -.22, .36, .05, N)):       # formation lights
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2); c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(h - .95 - .85 * (s - 12.85)) < .035) & (np.abs(s - 12.85) < .22); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        c = on_side(2.28, .16, .11, t, red, T, .85); c = on_side(2.52, .20, .11, t, red, T, .85); c = on_side(12.6, -.12, .12, t, red, N, .85)
        c = on_side(5.55, -.46, .28, marks.text('DANGER', 60), red, N, .85); c = on_side(5.57, -.57, .25, marks.text('AIR INTAKE', 50), red, N, .85)
        c = on_side(4.12, -.33, .28, marks.text('DANGER', 60), red, T, .85); c = on_side(4.12, -.44, .25, marks.text('AIR INTAKE', 50), red, T, .85)
        sv = marks.text('SERVICE', 40)
        for q, zz, m in ((1.75, -.42, T), (2.75, -.43, T), (3.65, -.42, T), (7.37, -.64, N)): c = on_side(q, zz, .12, sv, ink, m, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            up = self.up & (x * e > 0)
            for xc, sc in ((2.9, geo.HINGE(2.9) - .10), (4.3, geo.HINGE(4.3) - .10), (3.3, geo.TE(3.3) - .14)): c = self.decal(c, nz, ink, self.wing & up, .5 + (x - xc * e) / .32, .5 + (s - sc) / .055, .6)
            c = self.decal(c, nz, ink, self.stab & up, .5 + (x - 2.3 * e) / .32, .5 + (s - 14.75) / .055, .6)
        # thin red frame of the weapon bays
        for s0, s1 in geo.BAYS:
            d = np.maximum(np.abs(s - (s0 + s1) / 2) - (s1 - s0) / 2, np.abs(ax - (geo.BX0 + geo.BX1) / 2) - (geo.BX1 - geo.BX0) / 2)
            c = mix(c, col(red), .55 * (np.abs(d + .06) < .009) * self.bdoor * (self.fine > .40))
            c = on_wing_text(self, c, 'WEAPON BAY', 0.90, s0 + .35, red); c = on_wing_text(self, c, 'WEAPON BAY', -.90, s0 + .35, red); c = on_wing_text(self, c, 'KEEP CLEAR', .90, s1 - .35, red); c = on_wing_text(self, c, 'KEEP CLEAR', -.90, s1 - .35, red)
        tip = self.of('Wings') & (ax > 5.27)
        lamp = lambda e: tip & (x * e > 0) & (s > geo.LE(5.3) + .18) & (s < geo.LE(5.3) + .44)
        c = np.where(lamp(-1)[:, None], col('c81e1e')[None], c)
        return np.where(lamp(1)[:, None], col('17a34a')[None], c)


def on_wing_text(J, c, text, xc, sc, color):
    img = marks.text(text, 50); w = .34
    return J.decal(c, img, color, J.of('Bay') & ~J.bay & J.down, .5 - (J.x - xc) / w, .5 + (J.s - sc) / (w * img.shape[0] / img.shape[1]), .75)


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
    base = {1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '4f6a70', 7: '5f7358', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16110e', 12: '5c5650', 13: '6a6e72', 14: 'b9bdc0', 15: 'fff4d8', 16: '8a7f5e', 17: '596052', 18: 'c9a227', 19: 'c4cbc3'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2)
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    # nozzle: ring, petals, heat colours along the length
    noz = D.of('Nozzle'); a = np.arctan2(D.z - geo.EZ, D.x); q = D.s - geo.NS
    m = noz & (D.pm == 12); t = np.clip((q - .1) / .9, 0, 1)
    heat = mix(mix(np.tile(col('77736e'), (n, 1)), col('5a5048'), step(.25, .6, t)), col('453d3a'), step(.6, 1, t))
    heat = mix(heat, col('6a5a68'), .35 * np.exp(-((t - .52) / .10)**2)); heat = mix(heat, col('8a6a48'), .35 * np.exp(-((t - .30) / .08)**2))
    c[m] = heat[m]
    pet = np.abs(((a / (2 * math.pi) * 15) + .47) % 1 - .5)
    c = c * (1 - .55 * (1 - step(.012, .035, pet)) * (m & (q > .11)))[:, None]
    for v in (.108, .305, .365, .55, .715): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(q - v))) * m)[:, None]
    c = c * (1 + .5 * (st - .5) * m)[:, None]
    ins = noz & (D.pm == 11); c = mix(c, col('3a332e'), ins * step(.35, .95, q) * .8); c = c * (1 - .4 * (1 - step(.01, .04, pet)) * ins)[:, None]
    c = mix(c, col('ff8a2a'), ins * (1 - step(-.02, .10, q)) * .75)
    # rockets: coloured bands
    for i, (_, s0, _, L, _, kind) in enumerate(geo.ROCKETS, 1):
        r = D.of(f'Rocket{i}'); u = (D.s - s0) / L; w = r & (D.pm == 2)
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in ((.055, .17, .30, .52, .84) if kind == 'heat' else (.13, .30, .42, .66, .86)): c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind != 'heat': c = mix(c, col('cfd3d4'), (r & (D.pm == 13)) * .75)
    bm = D.of('Bomb') & (D.pm == 17); c = mix(c, col('6d7466'), bm * step(.45, .65, st) * .5); c = mix(c, col('8b8f8a'), bm * D.edge * .5)
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(np.abs(D.x) - .13, D.z - .35) - .065) < .005) * 1.)
    ck = D.pm == 6; bx = (np.abs((D.s * 22) % 1 - .5) < .2) & (np.abs((D.x * 30) % 1 - .5) < .22) & (D.nz > .7) & (np.abs(D.x) > .2)
    c = mix(c, col('a9afb4'), ck * bx * (H[(np.floor(D.s * 22).astype(int) * 31 + np.floor(D.x * 30).astype(int) * 17) & 65535] > .45) * .75)
    ty = D.pm == 4; c = mix(c, col('4a4640'), ty * step(.5, .7, f) * .3)
    c = mix(c, col('3a3632'), np.isin(D.pm, (2, 3, 14)) * D.of('Gear') * step(.5, .72, st) * .45)
    by = D.pm == geo.BAY; c = mix(c, col('5a5a52'), by * step(.52, .75, st) * .45); c = mix(c, col('b5382e'), by * (np.abs(D.z + .93) < .012) * .6)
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
