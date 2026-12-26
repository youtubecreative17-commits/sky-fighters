"""Paints the F-22.   python3 paint.py <out dir> <surface|detail|grey>   needs maps_*.npz from bake.py
The brushes are those of the F-16, weather and signs those of the F/A-18; here is only what lies in another place on this jet."""
import sys, os, math, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import geo
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks
Sheet, col, mix, step, H = p18.Sheet, p18.col, p18.mix, p18.step, p18.H
OUT = sys.argv[1]
NUMBER = '122'
NOSE = 1.95
FR = (1.95, 2.7, 3.55, 4.45, 5.95, 6.9, 7.55, 8.55, 9.5, 10.4, 11.22, 12.0, 12.75, 13.6, 14.4, 15.3, 16.3)
RIBS = (2.95, 3.70, 4.51, 5.35, 6.0)
HINGE = lambda x: np.where(x < 4.51, 14.30 - .25 * (x - 2.90), 14.32 - .28 * (x - 4.55))
TE = lambda x: np.where(x > 2.93, 15.57 - .328 * (x - 2.93), 15.57 - .75 * (2.93 - x))
VENTS = ((6.72, 7.32, .30, .68), )          # openings in the back
saw = lambda v, p, h: h * (np.abs((v / p) % 1 - .5) * 2 - .5)       # teeth of the joints, so the radar does not see them


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        self.bay = self.pm == geo.BAY
        body = self.of('Body', 'Wings') & ~self.bay
        self.stab, self.flap, self.door = self.of('Stab'), self.of('Flaperon', 'Aileron'), self.of('Door')
        self.rud = self.of('Rudder'); self.tank = self.pyl = np.zeros(len(x), bool)
        self.bdoor = self.of('Bay1', 'Bay2') & ~self.bay; self.sdoor = self.of('BaySide') & ~self.bay
        sn, cs = math.sin(geo.CANT), math.cos(geo.CANT)
        self.h = (ax - geo.FX) * sn + (z - geo.FZ) * cs             # height along the slanted fin
        t = (ax - geo.FX) * cs - (z - geo.FZ) * sn
        self.fin = self.rud | (self.of('Wings') & (np.abs(t) < .09) & (self.h > -.3) & (s > 12.9) & (np.abs(self.nx) > .4))
        self.wing = self.flap | (self.of('Wings') & (ax > 1.9) & (s > 8.4) & (np.abs(z - geo.WZ(ax)) < .24) & ~self.fin)
        self.fus = (body | self.bdoor | self.sdoor) & ~self.wing & ~self.fin
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.wall = self.fus & (z < -.02) & (np.abs(self.nx) > .3)          # the slanted sides below the edge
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
        girth = np.where(self.wall, z, x)
        glass = (s > 2.45) & (s < 5.8) & (z > .60)
        tooth = lambda q: saw(girth, .52, .12) if q in (1.95, 4.45, 5.95, 8.55, 12.75, 14.4) else 0
        for q in FR: add(s - q - tooth(q), F & along & ~glass & ~self.bdoor & ~self.sdoor, 1, girth)
        S, U, B = self.wall & ~self.sdoor, F & self.up & (z > -.02), F & self.down & ~self.wall & ~self.bdoor
        W0 = S & (s < 4.86)                                   # sides of the nose
        add(z + .34 + .03 * (s - 2), W0 & (s > NOSE), 1, s); add(z + .66, W0 & (s > 2.7), .9, s)
        N = S & (s > 6.2)
        add(z + .13, N & (s < 7.6), .9, s); add(z + .82, N & (s < 12.6), .9, s); add(z + .30, N & (s > 11.0) & (s < 17.4), 1, s)
        side_up = F & (z > -.02) & ~glass
        add(z - .30 - .05 * (s - 2), side_up & (s > NOSE) & (s < 4.9), 1, s)
        add(ax - .36, U & (s > 6.0) & (s < 14.7), 1, s); add(ax - .88, U & (s > 5.9) & (s < 14.6), 1, s)
        add(ax - 1.42, U & (s > 6.2) & (s < 13.0), 1, s); add(ax - 1.86, U & (s > 6.9) & (s < 15.0), 1, s); add(ax - 1.23, U & (s > 14.4) & (s < 17.7), .9, s)
        add(s - 4.93 - geo.SW * (ax - .87) - .36, U & (ax > .87) & (ax < 1.95) & (s < 6.4), 1, ax)          # band along the lip of the intake
        add(ax - 1.18, B & (s > 6.7) & (s < 13.8), 1, s); add(x, B & (s > 6.9) & (s < 14.6), .9, s); add(ax - .62, B & (s > 11.3) & (s < 14.7), .9, s); add(ax - .33, B & (s > 6.2) & (s < 7.2), .8, s)
        for q in (8.3, 9.25, 10.2): add(s - q, self.bdoor, .5, x)                    # plates of the bay doors
        for q in (8.7, 9.75): add(s - q, self.sdoor, .5, z)
        # wing: movable leading edge, spars, ribs
        W = self.wing & (np.abs(self.nz) > .5); le = self.LE(ax); hg = HINGE(ax)
        add(s - le - .62 + .045 * (ax - 2.2), W & (ax < 6.55), 1, ax)
        add(s - hg + .30, W & ~self.flap & (ax < 6.0), .9, ax)
        add(s - le - 1.9 + .20 * (ax - 2.2), W & ~self.flap & (ax < 5.35), .8, ax)
        add(s - le - 3.3 + .42 * (ax - 2.2), W & ~self.flap & (ax < 4.51), .8, ax)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + .62 - .045 * (ax - 2.2)), 1, s)
        for q in (3.4, 5.0): add(ax - q, W & (s < le + .62 - .045 * (ax - 2.2)), .8, s)
        for q in (3.6, 5.3): add(ax - q, self.flap & W, .8, s)
        add(s - le - .30 - saw(ax, .62, .10) * .5, W, .55, None); add(TE(ax) - s - .24 - saw(ax, .62, .10) * .5, self.flap & W, .55, None)       # toothed edge coating
        add(ax - 6.5, W, .9, s)
        T = self.stab; t0 = 15.16 + (ax - 2.07) * .9
        t1 = np.where(ax < 2.87, 18.24 + (ax - 2.07) * .85, 18.92 - (ax - 2.87) * .285)
        add(s - t0 - .34, T, .9, ax); add(t1 - s - .30, T, .8, ax); add(ax - 2.87, T & (s > t0 + .34) & (s < t1 - .3), .8, s); add(ax - 3.65, T & (s > t0 + .34) & (s < t1 - .3), .8, s)
        q = np.hypot(np.maximum(0, np.abs(s - geo.SP) - .0), ax - 2.07); add(q - .42, T, .8)
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin
        add(s - fl - .34, V & (h < 2.72), .9, h); add(s - ft + .22, self.rud, .7, h)
        for q in (.32, .95, 1.55, 2.15, 2.72): add(h - q, V & ~self.rud & ((s > fl + .34) | (q == 2.72)), .9, s)
        add(s - fl - (ft - fl) * .42, V & ~self.rud & (h < 2.72) & (h > .32), .7, h); add(h - 1.5, self.rud, .8, s)
        # hatches
        for a0, a1, b0, b1 in ((2.1, 2.55, -.26, -.10), (2.85, 3.4, -.60, -.42), (3.7, 4.3, -.36, -.14), (3.75, 4.3, -.88, -.70)): rect(s, z, a0, a1, b0, b1, W0, teeth=.05)
        for a0, a1, b0, b1 in ((2.2, 2.6, .02, .22), (2.95, 3.4, .10, .32), (3.75, 4.3, .12, .40)): rect(s, z, a0, a1, b0, b1, side_up, teeth=.05)
        for a0, a1, b0, b1 in ((6.95, 7.4, -.72, -.32), (12.85, 13.4, -.62, -.36), (13.75, 14.25, -.56, -.32), (14.6, 15.1, -.46, -.26)): rect(s, z, a0, a1, b0, b1, N, teeth=.05)
        for a0, a1, b0, b1 in ((6.2, 6.6, .46, .80), (7.75, 8.35, .98, 1.32), (8.75, 9.3, .44, .80), (9.7, 10.25, 1.50, 1.80), (9.7, 10.25, .97, 1.33), (10.6, 11.05, .44, .80), (11.45, 11.85, 1.0, 1.32), (12.2, 12.6, .46, .80), (12.95, 13.4, .97, 1.30), (13.75, 14.2, .46, .80), (7.8, 8.35, 1.94, 2.12), (15.6, 16.1, 1.62, 1.92)): rect(s, ax, a0, a1, b0, b1, U, teeth=.07)
        rect(s, x, 7.75, 8.55, -.22, .22, U, 1, teeth=.12)                    # door of the refuelling mouth
        rect(s, x, 9.8, 10.2, -.18, .18, U, teeth=.06); rect(s, x, 11.5, 11.9, -.16, .16, U, teeth=.06); rect(s, x, 13.0, 13.5, -.2, .2, U, teeth=.06)
        rect(s, x, 8.75, 9.35, 1.50, 1.80, U, 1, teeth=.10)                   # door over the gun, right side
        for a0, a1, b0, b1 in ((10.1, 10.6, 2.45, 2.8), (11.6, 12.1, 3.15, 3.5), (12.4, 12.85, 3.95, 4.3), (12.9, 13.3, 4.75, 5.1), (13.2, 13.55, 5.5, 5.85)): rect(s, ax, a0, a1, b0, b1, W & ~self.flap, teeth=.06)
        for a0, a1, b0, b1 in ((2.3, 2.9, .04, .17), (3.4, 4.1, .05, .22), (12.95, 13.5, .72, 1.08), (13.8, 14.3, .72, 1.05), (12.0, 12.5, .14, .5), (13.0, 13.5, .14, .5)): rect(s, ax, a0, a1, b0, b1, B, teeth=.06)
        rect(s, x, 4.72, 6.10, -.18, .18, B | S, 1, teeth=.07); add(x, B & (s > 4.72) & (s < 6.1), 1)
        rect(s, ax, 11.28, 12.52, 1.04, 1.95, (B | S) & (s > 11), 1, teeth=.10)
        rect(s, x, geo.MAIN[0] - .07, geo.MAIN[1] + .07, -1.13, 1.13, B, 1, teeth=.12)               # toothed frames around the bays
        q = np.array([geo.side_at(v, geo.T0)[2] for v in geo.SIDE] + [geo.side_at(v, geo.T1)[2] for v in geo.SIDE])
        rect(s, z, geo.SIDE[0] - .07, geo.SIDE[1] + .07, q[2:].min() - .05, q[:2].max() + .03, N, 1, teeth=.08)
        L, E, R = [q * ~self.bay for q in (L, E, R)]; self.D = self.D * ~self.bay; self.C = self.C * ~self.bay
        self.L, self.E, self.R = L, E, R
        q = np.digitize(s, FR) * 7 + np.digitize(ax, (.36, .88, 1.42, 1.86, 2.2) + RIBS) * 31 + np.digitize(z, (-.82, -.45, -.02)) * 101 * ~(self.fin | self.wing | self.stab) + np.digitize(h, (.32, .95, 1.55, 2.15, 2.72)) * 101 * self.fin + self.ob * 977 + (x > 0) * 5
        self.tone = H[(q * 7919) & 65535]
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.2, 4, 11), self.fbm(.55, 3, 3)
        self.streak = self.fbm(9, 3, 5, ks=.55); self.warp = self.fbm(1.1, 4, 23); self.grain = self.fbm(38, 2, 31); self.long = self.fbm(3.2, 4, 41, ks=.35, kz=3.2)
        # openings: slots of the intakes, coolers, exhaust grids below
        o = np.zeros(len(x), bool); hole = lambda a, b, a0, a1, b0, b1, m, k=0.: m & (np.abs(a - (a0 + a1) / 2 - k * (b - (b0 + b1) / 2)) < (a1 - a0) / 2) & (np.abs(b - (b0 + b1) / 2) < (b1 - b0) / 2)
        o |= hole(s, ax, 6.72, 7.30, .42, .74, U); o |= hole(s, ax, 5.62, 5.76, .98, 1.24, U, .9); o |= hole(s, ax, 6.16, 6.30, 1.36, 1.64, U, .9)
        o |= hole(s, ax, 10.75, 11.10, 1.52, 1.76, U, 0) & (x > 0)
        for sc, xc, r in ((12.95, .60, .15), (13.42, .60, .19), (13.86, .60, .12)): o |= B & (np.abs(s - sc) + np.abs(ax - xc) < r)
        self.hole = o & ~self.bay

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
        c = mix(c, col('24262a'), .35 * np.exp(-(((x - 1.65) / .12)**2)) * step(8.5, 8.75, s) * (1 - step(8.9, 10.2, s)) * (z > 0) * self.fus * (.7 + .6 * self.streak))
        c = mix(c, col('3a3835'), .50 * step(14.0, 15.1, s + .7 * (self.streak - .5)) * (self.fus & (ax < 1.25)))
        c = mix(c, col('3a3835'), .30 * step(15.4, 17.4, s + .7 * (self.streak - .5)) * (self.fus | self.stab) * (1 - step(2.0, 2.8, ax)))
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(11, 13, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        hs = s - HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * self.wall)
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .6) * (ax < 3.2) * (s > 7.5) * (s < 13.5))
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
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .16 * step(14.2, 15.2, self.s) * self.fus
        q = np.where(self.steel, .38, q); q = np.where(self.bay, .55, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, ch * .9), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1)
        c = c * (.50 + .50 * a**.85)[:, None]
        g = (np.abs((self.x * 22) % 1 - .5) < .22) | (np.abs((self.s * 22) % 1 - .5) < .22)
        c = np.where(self.hole[:, None], np.where(g, .16, .045)[:, None] * np.array([1, 1.03, 1.07]), c)
        t = step(6.0, 7.9, self.s)
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where((self.intake & (self.s > 9.1))[:, None], col('0b0c0d')[None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('141518')[None], c)
        c = np.where((self.pm == 9)[:, None], col('2a1c12')[None] * (.6 + .4 * a)[:, None], c)          # amber glass of the sights
        c = np.where(self.bay[:, None], col('c4cbc3')[None] * (1 + .16 * (self.streak - .5) + .14 * (self.fine - .5) - .25 * step(.56, .72, self.mid))[:, None] * (.75 + .25 * a)[:, None], c)
        w = np.interp(self.s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        deck = self.of('Body') & (self.s > 2.56) & (self.s < 5.2) & (self.ax < w - .03) & (self.nz > .1) & (self.z > .4)
        deck |= self.of('Wings') & (self.s > 2.56) & (self.s < 5.17) & (self.ax < w - .02) & (self.z > .4) & (self.z < 1.12)
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number=NUMBER, band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0, up=None):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - ((z if up is None else up) - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(15.02, 1.86, .98, n, ink, F & ~self.rud, big, h)
        c = on_side(14.92, .62, .62, marks.text('SF ' + number, 70), ink, F & ~self.rud, big, h)
        lo, hi = 2.80, 3.04; fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, marks.checks(11, 2, 24), band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        for xc in (-4.85, 4.85): c = on_wing(xc, 12.75, 1.25, self.wing & self.up & ~self.flap, 1)
        for xc in (-4.85, 4.85): c = on_wing(xc, 12.75, 1.10, self.wing & self.down & ~self.flap, -1)
        T = self.wall & (s < 4.86); N = self.wall & (s > 6.2) & ~self.sdoor
        up_side = self.fus & (z > -.02) & (s < 5)
        c = on_side(4.02, -.50, .66, n, ink, T, big)
        c = on_side(13.05, -.50, .58, r, ink, N, big)
        for sc, zc, a, b, m in ((2.40, -.33, .40, .055, T), (14.55, -.30, .40, .055, N)):       # formation lights
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2); c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - fl - .52) < .035) & (np.abs(h - 2.42) < .22); c = np.where(m[:, None], col('b9bd94')[None], c)
        m = self.wing & (np.abs(ax - 5.75) < .035) & (np.abs(s - 13.35) < .22); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        c = on_side(3.62, .47, .12, t, red, up_side, .85); c = on_side(3.86, .47, .12, t, red, up_side, .85); c = on_side(14.35, -.45, .14, t, red, N, .85)
        c = on_side(6.55, -.35, .30, marks.text('DANGER', 60), red, N, .85); c = on_side(6.55, -.47, .26, marks.text('AIR INTAKE', 50), red, N, .85)
        c = on_side(4.62, -.18, .26, marks.text('DANGER', 60), red, T, .85); c = on_side(4.62, -.29, .24, marks.text('AIR INTAKE', 50), red, T, .85)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((2.32, -.30), (3.12, -.64), (4.0, -.79)): c = on_side(q, zz, .13, sv, ink, T, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            up = self.up & (x * e > 0)
            for xc in (3.2, 5.0): c = self.decal(c, nz, ink, self.wing & up, .5 + (x - xc * e) / .34, .5 + (s - float(HINGE(xc)) + .12) / .058, .6)
            c = self.decal(c, nz, ink, self.wing & up, .5 + (x - 3.4 * e) / .34, .5 + (s - float(TE(3.4)) + .16) / .058, .6)
            c = self.decal(c, nz, ink, self.stab & up, .5 + (x - 3.2 * e) / .34, .5 + (s - 18.35) / .058, .6)
        # thin red frame of the weapon bays
        for e in (1, -1):
            d = np.maximum(np.abs(s - sum(geo.MAIN) / 2) - (geo.MAIN[1] - geo.MAIN[0]) / 2, np.abs(x * e - .58) - .48)
            c = mix(c, col(red), .55 * (np.abs(d + .06) < .009) * self.bdoor * (self.fine > .40))
            c = on_wing_text(self, c, 'WEAPON BAY', .82 * e, geo.MAIN[0] + .40, red); c = on_wing_text(self, c, 'KEEP CLEAR', .34 * e, geo.MAIN[1] - .40, red)
        c = on_side(9.2, -.42, .42, marks.text('WEAPON BAY', 50), red, self.sdoor, .8)
        tip = self.of('Wings') & (ax > 6.64)
        lamp = lambda e: tip & (x * e > 0) & (s > geo.LE(6.7) + .22) & (s < geo.LE(6.7) + .50)
        c = np.where(lamp(-1)[:, None], col('c81e1e')[None], c)
        return np.where(lamp(1)[:, None], col('17a34a')[None], c)


def on_wing_text(J, c, text, xc, sc, color):
    img = marks.text(text, 50); w = .34
    return J.decal(c, img, color, J.of('Bay1', 'Bay2') & ~J.bay & J.down, .5 - (J.x - xc) / w, .5 + (J.s - sc) / (w * img.shape[0] / img.shape[1]), .75)


def skin(J, name):
    n = len(J.x); solid = lambda h: np.tile(col(h), (n, 1))
    belly = step(.15, .5, -J.nz) * ~J.fin
    nose = J.fus & (J.s < NOSE + saw(np.where(J.wall, J.z, J.x), .52, .12))
    if name != 'grey': raise SystemExit('the skins of the shop are not made for this jet yet')
    a, b = J.blobs((.50, .60), sh=3, k=.62); d = J.blobs((.40,), sh=17)[0]
    c = mix(solid('858e97'), col('5f6974'), a); c = mix(c, col('4d5763'), b * .9); c = mix(c, col('929aa2'), (1 - d) * .8)
    # the edges of a stealth plane wear their own coating, a little lighter, with teeth
    ax, s = J.ax, J.s; q = np.full(n, 9., np.float32); w = J.wing
    q = np.where(w, np.minimum(s - geo.LE(ax), np.where(ax < 6.0, TE(ax) - s, 13.80 + (6.78 - ax) * .97 - s)), q); q = np.where(J.stab, s - 15.16 - (ax - 2.07) * .9, q); q = np.where(J.fin & (J.h > .1), np.minimum(s - geo.FLE(J.h), geo.FTE(J.h) - s), q)
    c = mix(c, col('9aa2a9'), .55 * (q < .27 + saw(np.where(J.fin, J.h, ax), .62, .10) * .5))
    c = mix(c, col('858d95'), belly * .85); c = mix(c, col('656c74'), nose * .9)
    return J.shade(J.finish(J.signs(c.astype(np.float32), '2b323b', 'c9d0d6')))


def detail():
    D = Sheet('Detail'); n = len(D.x)
    base = {1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '4f6a70', 7: '5f7358', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16110e', 12: '5c5650', 13: '6a6e72', 14: '3f7a52', 15: 'fff4d8', 16: '8a7f5e', 17: '596052', 18: 'c9a227', 19: 'c4cbc3'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2)
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    # nozzle: flat flaps, heat colours along the length
    flap = D.of('NozUp', 'NozLow'); noz = D.of('Nozzle'); ax = np.abs(D.x); k0 = geo.NS - .28 * np.maximum(0, 1 - np.abs(ax - geo.NX) / .55); k1 = 16.26 + .52 * np.maximum(0, 1 - np.abs(ax - geo.NX) / .55)
    t = np.clip((D.s - k0) / (k1 - k0), 0, 1); m = flap & (D.pm == 12)
    heat = mix(mix(np.tile(col('7d7b77'), (n, 1)), col('66594d'), step(.15, .5, t)), col('4a423e'), step(.55, .98, t))
    heat = mix(heat, col('6a5a68'), .35 * np.exp(-((t - .62) / .10)**2)); heat = mix(heat, col('8f7350'), .40 * np.exp(-((t - .36) / .10)**2))
    c[m] = (heat * (1 + .5 * (st - .5) + .3 * (f - .5))[:, None])[m]
    pet = np.minimum(np.abs((ax - .65) / .16 % 1 - .5) * .16, 9); row = np.abs((t * 7) % 1 - .5) / 7 * 1.4       # tiles
    ln = np.maximum((1 - step(.003, .009, row)), (1 - step(.003, .008, pet)) * (t > .1)) * m
    c = c * (1 - .50 * ln)[:, None]
    c = c * (1 + .16 * (H[(np.floor(t * 7 + .5).astype(int) * 37 + np.floor((ax - .65) / .16 + .5).astype(int) * 101 + D.ob * 977) & 65535] - .5) * m)[:, None]
    ins = (flap | noz) & (D.pm == 11); c = mix(c, col('57493d'), ins * flap * step(.45, 1, t) * .85); c = c * (1 - .45 * ln * 0 - .35 * (1 - step(.004, .012, row)) * (ins & flap))[:, None]
    c = mix(c, col('6b5e50'), (noz & (D.pm == 12)) * .5)
    rr = np.hypot(ax - geo.NX, D.z - geo.EZ); c = mix(c, col('ff8a2a'), ins * noz * (1 - step(13.6, 14.0, D.s)) * (rr < .43) * .75)
    # rockets: coloured bands
    for i, (_, s0, _, L, _, kind) in enumerate(geo.ROCKETS, 1):
        r = D.of(f'Rocket{i}'); u = (D.s - s0) / L; w = r & (D.pm == 2)
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in ((.055, .17, .30, .52, .84) if kind == 'heat' else (.13, .30, .42, .66, .86)): c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind != 'heat': c = mix(c, col('cfd3d4'), (r & (D.pm == 13)) * .75)
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(np.abs(D.x) - .17, D.z - .45 - geo.CREW[1]) - .045) < .005) * 1.)
    ck = D.pm == 6; bx = (np.abs((D.s * 22) % 1 - .5) < .2) & (np.abs((D.x * 30) % 1 - .5) < .22) & (D.nz > .7) & (np.abs(D.x) > .2)
    c = mix(c, col('a9afb4'), ck * bx * (H[(np.floor(D.s * 22).astype(int) * 31 + np.floor(D.x * 30).astype(int) * 17) & 65535] > .45) * .75)
    ty = D.pm == 4; c = mix(c, col('4a4640'), ty * step(.5, .7, f) * .3)
    c = mix(c, col('3a3632'), np.isin(D.pm, (2, 3, 14)) * D.of('Gear') * step(.5, .72, st) * .45)
    by = D.pm == geo.BAY; c = mix(c, col('5a5a52'), by * step(.52, .75, st) * .45); c = mix(c, col('b5382e'), by * (np.abs(D.z + .93) < .012) * (np.abs(D.nx) > .8) * .6)
    c = c * (1 + .25 * D.edge * np.isin(D.pm, (2, 3, 6, 5, 14, 19)))[:, None]
    lamp = D.pm == 15
    c2 = c * (.38 + .62 * np.clip(D.ao, 0, 1)**.85)[:, None]; c2[lamp] = c[lamp]
    D.save(c2, f'{OUT}/detail.png')
    metal = np.isin(D.pm, (3, 12, 13)).astype(np.float32)
    rough = {1: .6, 2: .42, 3: .32, 4: .88, 5: .62, 6: .6, 7: .9, 8: .28, 9: .08, 10: .15, 11: .85, 12: .40, 13: .38, 14: .5, 15: .12, 16: .85, 17: .62, 18: .55, 19: .55}
    v = np.full(n, .5, np.float32)
    for k, r in rough.items(): v[D.pm == k] = r
    v = v + .28 * (st - .5) + .22 * (f - .5) + .20 * m * step(.55, 1, t)
    D.save(np.clip(v, .05, .95).astype(np.float32), f'{OUT}/detail_rough.png')
    dirty = (D.pm == 3) * step(.5, .72, st) * .5
    D.save(np.clip(metal * (1 - dirty) - .35 * m * step(.7, 1, t), 0, 1).astype(np.float32), f'{OUT}/detail_metal.png')
    h = .0010 * (f - .5) + .0004 * (D.fbm(30, 2, 9) - .5) - .0014 * ln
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
