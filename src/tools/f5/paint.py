"""Paints the F-5E.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the F-5, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]
EX, EZ = geo.EX, geo.EZ
NOSE = p18.NOSE = 1.07
FR = (1.07, 1.62, 2.26, 2.95, 3.66, 4.40, 5.10, 5.78, 6.45, 7.20, 7.90, 8.62, 9.30, 9.84, 10.32, 11.00, 11.70)
RIBS = (1.25, 1.72, 2.62, 3.36)
HOT0 = 12.62                                                     # bare hot metal from here to the nozzles
seam = lambda z: 11.50 + 1.36 * (np.clip(z, .02, .80) - .05)      # the tail comes off along this slanted joint


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.stab, self.flap, self.rud, self.tank, self.door = self.of('Stab'), self.of('Flaperon', 'Aileron'), self.of('Rudder'), self.of('Tank'), self.of('Door')
        self.h = z                                                   # height along the upright fin
        tops = np.interp(s, [q[0] for q in geo.BACK], [q[3] for q in geo.BACK])
        self.fin = self.rud | (body & (ax < .06) & (z > tops + .012) & (s > 10.4) & (s < 13.2))
        wz = geo.WZ(ax)
        rail = body & (ax > 3.838)
        self.pyl = body & (ax > 2.25) & ((z < wz - .075) | ((np.abs(self.nx) > .75) & (z < wz - .025) & (ax < 3.8)) | rail)
        side = np.interp(s, (5.8, 6.5, 7.3, 8.4, 9.3, 10.1), (.99, 1.0, .905, .82, .85, .85))
        self.wing = self.flap | (body & (ax > side) & (s > 5.84) & (s < 10.1) & (np.abs(z - wz) < .10) & ~self.pyl)
        self.fus = body & ~self.wing & ~self.fin & ~self.pyl
        shelf = np.interp(s, [q[0] for q in geo.TUBE], [q[1 + 1] for q in geo.TUBE])          # top of the engine side, the back stands on it
        self.back = self.fus & (s > geo.S0 - .002) & (ax < np.interp(s, [q[0] for q in geo.BACK], [q[1] for q in geo.BACK]) * 1.03 + .012) & (z > np.where(s > 12.4, .60, shelf + .012))
        self.trunk = self.fus & (s > 5.24) & (ax > .30) & ~self.back            # intakes and engines
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.bare = self.fus * step(HOT0 - .004, HOT0 + .004, s) * (ax > .02) * ~self.back
        self.lines()

    def lines(self):
        x, s, z, ax, h = self.x, self.s, self.z, self.ax, self.h
        L = np.zeros(len(x), np.float32); E = L.copy(); R = L.copy()
        w = .0055; self.D = L.copy(); self.C = L.copy(); self.grille = L.copy()
        def add(d, m, k=1.0, rivets=None):
            nonlocal L, E, R
            a = np.abs(d)
            L = np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k)
            E = np.maximum(E, (1 - step(w * .6, w * 1.8, np.abs(d - w * 2.2))) * m * k)
            self.D = np.maximum(self.D, np.exp(-a / .030) * m * k)
            if rivets is not None:
                q = np.minimum(np.hypot(a - .026, ((rivets / .040) % 1 - .5) * .040), 9)
                R = np.maximum(R, (1 - step(.0035, .007, q)) * m)
        def rect(a, b, a0, a1, b0, b1, m, k=.95):
            r = .022; qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
            near = m & (np.abs(d) < .06)
            add(np.where(near, d, 9), near, k)
            along = np.where(qx > qy, b, a)
            q = np.hypot(d + .019, ((along / .046) % 1 - .5) * .046)
            self.C = np.maximum(self.C, (1 - step(.0042, .008, q)) * near)
        def grille(a, b, a0, a1, b0, b1, m, n):
            """slots for the air"""
            t = (a - a0) / (a1 - a0); q = m & (t > 0) & (t < 1) & (b > b0) & (b < b1)
            self.grille = np.maximum(self.grille, q * step(.12, .30, np.abs((t * n) % 1 - .5)) * 1.)
            rect(a, b, a0 - .035, a1 + .035, b0 - .035, b1 + .035, m)
        F = self.fus; along = np.abs(self.ny) < .85
        girth = np.where(self.side, z, x)
        X = self.trunk & self.side & (s > 5.24); N = F & self.side & (s < 5.6) & ~self.trunk; K = self.back; U = F & self.up; B = F & self.down
        glass = (s > 3.33) & (s < 5.44) & (z > .60) & (ax < .50)
        for q in FR: add(s - q, F & along & ~glass & ~K, 1, girth)
        # front fuselage
        add(z - .19, N & (s > 2.26), 1, s); add(z + .175 - .012 * (s - 1.1), N & (s > NOSE), 1, s)
        add(ax - .13, U & (s > NOSE) & (s < 3.30) & (z < .70), 1, s)
        add(ax - .17, B & (s > NOSE) & (s < 11.2), .9, s)
        add(z - .54, N & (s > 3.66), .9, s)
        # back: long covers over the spine, joints of the canopy
        add(ax - .20, K & self.up & (s > 6.18) & (s < 10.3), 1, s)
        for q in (7.03, 7.84, 8.70, 9.58): add(s - q, K & (ax < .20) & self.up, 1, ax)
        for q in (7.20, 8.62, 9.84, 11.0, 12.0): add(s - q, K & (ax >= .20), 1, z)
        add(s - 5.42 - .98 * (z - .74), K & (s < 6.1), 1, z); add(s - 6.00 - .34 * (z - .72), K & (s < 6.4), 1, z)
        # engine sides
        add(z - .32, X & (s > 5.78) & (s < 9.84) & (np.abs(s - 7.55) > .35), .9, s); add(z - .04 - .06 * (s - 6), X & (s > 5.78) & (s < 9.0), .9, s)
        add(s - seam(z), F & (s > 11.0) & ~K & self.side, 1, z); add(s - 11.46, B & (s > 11), 1, x); add(s - 12.52, U & ~K & (s > 11.8), 1, ax)
        add(z - .39, X & (s > 10.32) & (s < 11.9), .8, s)
        add(s - HOT0, F & ~K, 1, girth); add(s - 12.98, F & ~K, .9, girth)
        add(ax - .56, B & (s > 5.8) & (s < 11.4), 1, s); add(ax - .62, U & ~K & (s > 5.6) & (s < 12.4), 1, s)
        # wing
        W = self.wing & (np.abs(self.nz) > .5); le = geo.LE(ax); te = geo.TE(ax)
        O = W & (ax > 1.44)
        add((s - le - .27 + .012 * (ax - 1.45)) * .86, O & (ax < 3.70), 1, ax)          # slat in front
        add((s - geo.LE(ax) - .27) * .8, W & (ax <= 1.44) & (s > 7.4), .8, ax)
        ch = (s - le) / (te - le)
        add((ch - .46) * 2.0, W & ~self.flap & (ax < 3.75) & (s > 7.8), .9, ax)
        add(s - geo.HINGE(ax) + .07, W & ~self.flap & (ax < 3.75), .8, ax)
        add(s - geo.HINGE(ax), W & (ax > 2.96), .8, ax)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + .27) & (s > 7.5), 1, s)
        add(ax - 1.45, W & ~self.flap & (s > 7.4) & (s < 9.13), .9, s)
        add(ax - 1.52, self.flap & W, .7, s)
        T = self.stab; sl = geo.SL(ax)
        add((s - sl - .22) * .84, T, .9, ax); add(ax - 1.12, T & (s > sl + .22), .8, s); add(ax - 1.62, T & (s > sl + .22), .8, s); add(s - 12.72, T & (ax < 2.05), .7, ax)
        # fin
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin
        add((s - fl - .24) * .83, V & (h < 2.54), .9, h)
        for q in (.84, 1.30, 1.745, 2.15, 2.545): add(h - q, V & (s > fl + .22) & ~self.rud, .9, s)
        add((s - fl - (ft - fl) * .46) * .95, V & ~self.rud & (h < 2.54), .7, h); add(s - 12.30, V & ~self.rud & (h > 1.88) & (h < 2.54), .9, h); add(h - 1.28, self.rud, .8, s)
        # tanks: rings and a seam
        tx, ts, tz = geo.TANK_AT
        for q in (.55, 1.35, 2.55, 3.30): add(s - ts - q, self.tank, .9, np.arctan2(z - tz, ax - tx) * .24)
        add(z - tz, self.tank & (s > ts + .55) & (s < ts + 3.3), .7, s)
        # hatches
        for a0, a1, b0, b1 in ((1.18, 1.52, -.12, .06), (1.72, 2.10, -.12, .10), (3.05, 3.55, -.10, .12), (3.76, 3.92, .30, .42), (4.05, 4.32, .02, .24), (4.55, 4.95, -.10, .14), (4.98, 5.16, .56, .68)):
            rect(s, z, a0, a1, b0, b1, N)
        for a0, a1, b0, b1 in ((5.92, 6.22, .06, .26), (6.70, 7.08, .38, .50), (8.02, 8.42, .12, .27), (8.80, 9.18, .38, .56), (9.42, 9.74, .14, .30), (10.36, 10.50, .10, .56), (10.78, 10.94, .10, .33), (11.10, 11.45, .45, .62), (8.02, 8.42, .38, .54)): rect(s, z, a0, a1, b0, b1, X)
        for a0, a1, b0, b1 in ((6.05, 6.36, .64, .84), (7.40, 7.75, .52, .60), (9.0, 9.24, .50, .68), (10.45, 10.90, .42, .58), (11.15, 11.55, .36, .54)): rect(s, ax, a0, a1, b0, b1, U & ~K)
        for a0, a1, b0, b1 in ((1.75, 2.1, .02, .14), (2.4, 2.85, .20, .36), (4.4, 4.8, .20, .38), (5.95, 6.35, .62, .84), (7.45, 7.85, .22, .46), (9.10, 9.50, .22, .48), (9.95, 10.25, .50, .70), (10.45, 10.95, .22, .48), (11.55, 12.1, .22, .48)): rect(s, ax, a0, a1, b0, b1, B)
        for q, u in ((1.02, .58), (1.86, .42), (2.40, .30), (2.75, .30), (3.05, .24)):
            a = geo.LE(q + .13) + (.36 if q > 1.4 else .75); rect(s, ax, a, a + .22, q, q + .27, W & ~self.flap)
        rect(s, ax, 8.50, 9.00, 1.50, 1.70, W & self.up)
        # covers of the guns on the nose
        rect(s, ax, 2.30, 2.92, .15, .33, U & (z > .3))
        # ejected cases below, air brakes, nose gear, main gear
        rect(s, ax, 6.05, 7.10, .20, .52, B, 1)
        grille(s, ax, 5.92, 5.99, .22, .48, B, 1)
        rect(s, x, 3.10, 4.15, -.165, .165, B, 1); add(x, B & (s > 3.10) & (s < 4.15), 1)
        rect(s, ax, 8.18, 9.02, .215, .66, B, 1)
        # doors with slots on both sides that feed the engines on the ground
        grille(z, s, .20, .62, 9.94, 10.24, X, 7)
        grille(s, ax, 2.92, 3.02, .20, .30, B, 3)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(ax, (.17, .56, .62)) * 31 + np.digitize(z, (-.17, .04, .19, .32, .54)) * 101) * ~self.wing * ~self.fin + np.digitize(h, (.84, 1.30, 1.745, 2.15, 2.545)) * 101 * self.fin + self.back * 991 \
            + (np.digitize(ax, RIBS) * 13 + np.digitize(ch, (.12, .46)) * 57) * self.wing + self.ob * 977 + (x > 0) * 5
        self.tone = H[(q * 7919) & 65535]
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.6, 4, 11), self.fbm(.72, 3, 3)
        self.streak = self.fbm(10, 3, 5, ks=.6)
        self.warp = self.fbm(1.1, 4, 23)
        self.grain = self.fbm(38, 2, 31)
        self.long = self.fbm(3.6, 4, 41, ks=.38, kz=3.6)

    def chips(self):
        return super().chips() * np.where(self.wing & (self.s < 7.9) & (self.ax < 1.47), .15, 1.)      # the thin plate in front of the wing is nearly all edge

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
        # soot of the two guns on the nose, of the engines, oil below
        gun = self.fus & (z > .10) & (s > 1.0) & (s < 3.3)
        c = mix(c, col('24262a'), .50 * np.exp(-((ax - .24) / .060)**2) * (1 - step(1.50, 1.9, np.abs(s - 1.50) * np.where(s < 1.5, 3.4, 1.) + 1.2)) * gun * (.6 + .7 * self.streak))
        c = mix(c, col('0e0f11'), .92 * ((np.hypot((s - 1.60) / .17, (ax - .235) / .034) < 1) & gun))      # the trough
        c = mix(c, col('3a3835'), .42 * step(11.7, 12.7, s + .6 * (self.streak - .5)) * self.fus * ~self.back)
        heat = mix(np.tile(col('6f6a64'), (len(x), 1)), col('4e4741'), step(.35, .65, self.long)); heat = mix(heat, col('7d6650'), .5 * np.exp(-((s - 12.80) / .09)**2)); heat = mix(heat, col('5c5468'), .4 * np.exp(-((s - 13.05) / .08)**2))
        c = mix(c, heat * (1 + .25 * (self.streak - .5))[:, None], .93 * self.bare)
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(6.5, 9, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        c = mix(c, col('2c2a28'), .35 * wear * step(.45, .7, self.streak) * self.fus * self.side * (z > .12) * (z < .66) * step(10.2, 10.3, s) * (1 - step(10.4, 11.3, s)))      # behind the slots
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.16, .03, hs) * (1 - step(.02, .55, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .5) * (ax < 1.5) * (s > 5.8) * (s < 9.6))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col('1a1c1f'), self.grille * .88)
        c = mix(c, col(metal), wear * .75 * self.chips())
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        out = ~self.intake; ch = self.chips()
        h = -.0028 * self.L - .0007 * self.R - .0010 * self.C - .004 * self.grille
        h = h + out * (.0040 * (self.fbm(2.3, 2, 61) - .5) * self.fus + .0024 * (self.fbm(3.0, 2, 71) - .5))
        h = h + .00035 * (self.fine - .5) + .0005 * (self.tone - .5) * (1 - self.L) - .0009 * ch
        self.relief(h, f'{OUT}/paint_normal.png')
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L + .2 * self.grille
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) - .10 * self.bare
        q = np.where(self.steel, .38, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, np.maximum(ch * .9, .70 * self.bare)), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1); s = self.s
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(5.6, 6.9, s - .42 * np.clip((self.ax - .53) / .42, 0, 1))
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c)
        w = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        sill = np.interp(s, (3.4, 3.7, 4.0, 5.0, 5.4), (.71, .75, .78, .86, .88))
        deck = self.fus & (s > 3.42) & (s < geo.S0 - .003) & (self.ax < w - .030) & (self.nz > .1) & (self.z > .45) & (self.z < sill)
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='105', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - (z - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(11.86, 1.93, .66, n, ink, F, big)
        c = on_side(11.47, 1.47, .42, marks.text('SF ' + number, 70), ink, F, big)
        lo, hi = 2.575, 2.795; q = marks.checks(9, 3, 24); fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        c = on_wing(-2.62, 8.76, 1.00, self.wing & self.up & ~self.flap, 1)
        c = on_wing(2.62, 8.76, 1.00, self.wing & self.down & ~self.flap, -1)
        N = self.fus & self.side & ~self.trunk & (s < 5.5); X = self.trunk & self.side
        c = on_side(7.55, .315, .74, r, ink, X, big)
        c = on_side(2.60, .025, .46, n, ink, N, big)
        for sc, zc, a, b, m in ((1.78, -.14, .30, .045, N), (4.62, .42, .46, .055, N), (11.20, .25, .42, .055, X)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 12.02) < .17) & (np.abs(h - 2.36) < .025); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        c = on_side(4.02, .56, .10, t, red, N, .85)
        c = on_side(6.05, .37, .24, marks.text('DANGER', 60), red, X, .85); c = on_side(6.05, .30, .22, marks.text('AIR INTAKE', 50), red, X, .85)
        c = on_side(5.78, .335, .10, t, red, X, .85)
        c = on_side(4.72, .60, .24, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        c = on_side(12.40, .56, .22, marks.text('HOT', 50), red, X, .7)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((1.90, .13), (3.30, -.13), (4.75, .17)): c = on_side(q, zz, .11, sv, ink, N, .55)
        for q, zz in ((6.9, .35), (8.22, .30), (9.0, .35), (9.58, .11), (11.28, .42)): c = on_side(q, zz, .11, sv, ink, X, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (1.55, 2.60):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .30, .5 + (s - geo.HINGE(xc) + .16) / .050, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 1.4 * e) / .28, .5 + (s - 12.62) / .048, .6)
        # lamps on the sides of the intakes, as on the real jet
        tip = self.fus & (ax > .90) & (np.abs(s - 6.45) < .13) & (np.abs(z - .16) < .024)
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
    noz = D.of('Nozzle'); a = np.arctan2(D.z - EZ, (np.abs(D.x) - EX) * np.sign(D.x)); D.s = np.where(noz, 13.0 + (D.s - geo.ES) * 2.55, D.s)      # stretched to the length of the F-16 nozzle
    m = noz & (D.pm == 12); t = np.clip((D.s - 13.1) / 1.2, 0, 1)
    heat = mix(mix(np.tile(col('77736e'), (n, 1)), col('5a5048'), step(.25, .6, t)), col('453d3a'), step(.6, 1, t))
    heat = mix(heat, col('6a5a68'), .35 * np.exp(-((t - .52) / .10)**2)); heat = mix(heat, col('8a6a48'), .35 * np.exp(-((t - .34) / .07)**2))
    c[m] = heat[m]
    turn = np.where(D.x > 0, a, math.pi - a)                        # the left nozzle is a mirror picture of the right one
    pet = .5 - np.abs(.5 - np.abs(((turn / (2 * math.pi) * 12) - .035) % 1))      # 0 = middle of the gap between two petals
    c = c * (1 - .60 * (1 - step(.025, .055, pet)) * (m & (D.s > 13.53)))[:, None]
    for q in (13.28, 13.525): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(D.s - q))) * m)[:, None]
    c = c * (1 + .5 * (st - .5) * m)[:, None]
    # inside: soot with a warm glow deep in the engine
    ins = noz & (D.pm == 11); c = mix(c, col('3a332e'), ins * step(13.6, 14.3, D.s) * .8); c = c * (1 - .4 * (1 - step(.01, .04, pet)) * ins)[:, None]
    c = mix(c, col('ff8a2a'), ins * (1 - step(12.35, 12.70, D.s)) * .75)
    # rockets: coloured bands
    for i in range(1, 5):
        _, s0, _, L, _, kind = geo.ROCKETS[(i - 1) // 2]; q = D.ob == D.names.index(f'Rocket{i}')
        u = (D.s - s0) / L; w = q & (D.pm == 2)
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in {'heat': (.055, .17, .30, .52, .84), 'radar': (.13, .30, .42, .66, .86)}[kind]: c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind == 'radar': c = mix(c, col('cfd3d4'), (q & (D.pm == 13)) * .75)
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
