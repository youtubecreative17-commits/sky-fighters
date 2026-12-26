"""Paints the MiG-21.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the MiG-21, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]
EX, EZ = geo.EX, geo.EZ
NOSE = p18.NOSE = 1.16
FR = (1.16, 1.60, 2.30, 3.16, 4.14, 5.13, 5.95, 6.90, 7.84, 8.80, 9.77, 10.50, 11.28, 11.50, 12.45)
HOT0 = 12.80                                                     # bare hot metal from here to the nozzle


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.stab, self.flap, self.rud, self.tank, self.door = self.of('Stab'), self.of('Flaperon', 'Aileron'), self.of('Rudder'), self.of('Tank'), self.of('Door')
        self.h = z                                                   # height along the upright fin
        tops = np.interp(s, [q[0] for q in geo.BACK], [q[3] for q in geo.BACK])
        chute = body & (s > 12.0) & (np.hypot(x, z - .53) < .135)
        self.fin = self.rud | (body & (ax < .075) & (z > tops + .010) & (s > 9.9) & ~chute)
        wz = geo.WZ(ax)
        self.pyl = body & (ax > .80) & ((np.abs(z - wz) > geo.WT * (10.39 - geo.LE(ax)) + .014) | ((np.abs(self.nx) > .75) & (np.abs(z - wz) > .02) & (ax < 3.5)))
        side = np.interp(s, [q[0] for q in geo.BODY], [q[1] for q in geo.BODY])
        self.wing = self.flap | (body & (ax > side + .010) & (s > 5.3) & (s < 10.7) & (np.abs(z - wz) < .16) & ~self.pyl)
        self.keel = body & (s > 9.84) & (s < 12.84) & (ax < .036) & (z < np.interp(s, [q[0] for q in geo.BODY], [q[4] for q in geo.BODY]) - .006)
        self.cone = self.pm == geo.CONE
        self.fus = body & ~self.wing & ~self.fin & ~self.pyl & ~self.keel & ~self.cone
        self.back = self.fus & (s > geo.S0 - .002) & ((ax < np.interp(s, [q[0] for q in geo.BACK], [q[1] for q in geo.BACK]) * 1.03 + .012) & (z > np.interp(s, [q[0] for q in geo.BODY], [q[2] for q in geo.BODY]) * .80) | chute)
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.bare = self.fus * step(HOT0 - .004, HOT0 + .004, s) * ~self.back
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
        X = F & self.side & ~self.back; K = self.back; U = F & self.up & ~K; B = F & self.down
        girth = np.where(self.side, z, x)
        glass = (s > 2.9) & (s < 4.72) & (z > .50) & (ax < .50)
        for q in FR: add(s - q, F & along & ~glass & ~K, 1, girth)
        # long joints of the fuselage
        add(z - .235 + .012 * (s - 2), X & (s > 2.1) & (s < 12.45), 1, s); add(z + .245 + .012 * (s - 1), X & (s > NOSE) & (s < 12.45), 1, s)
        add(z - .02, X & (s > 1.6) & (s < 4.3), .8, s)
        add(ax - .15, U & (s > NOSE) & (s < 2.88), 1, s); add(ax - .20, B & (s > NOSE) & (s < 12.45), .9, s)
        # hump: joints across, a long joint on the side, the part of the canopy that opens
        for q in (4.93, 5.62, 6.92, 7.84, 8.80, 9.77, 10.7, 11.5): add(s - q, K, 1, np.where(ax < .2, x, z))
        add(z - .72 + .035 * (s - 5), K & (s > 5.62) & (s < 9.77), .9, s); add(ax - .13, K & self.up & (s > 5.62) & (s < 9.77), .9, s)
        add(s - 12.98, K & (s > 12.5), 1, z); add(s - 13.45, K, .9, z)
        add(s - HOT0, F & ~K, 1, girth)
        # wing
        W = self.wing & (np.abs(self.nz) > .5); le = geo.LE(ax); te = geo.TE(ax)
        hinge = np.where(ax < 1.808, 9.64, 9.77 + .168 * (ax - geo.F2))
        add((s - le - .20) * .55, W & (ax < 3.5), 1, ax)                                   # front edge
        add(s - 7.02 - 1.06 * (ax - .56), W & (ax < 3.25) & ~self.flap, 1, ax)           # main beam, slanted
        add(s - 8.29, W & (ax < 1.77), 1, ax); add(ax - 1.808, W & ~self.flap & (s > 8.36) & (s < 9.64), 1, s)
        add(s - hinge + .10, W & ~self.flap & (ax < 3.2), .8, ax)
        add((ax - 1.96) * .85 + (s - 8.50) * .52, W & (s > le + .37) & (s < 7.02 + 1.06 * (ax - .56)), .9, s)
        for q in (1.18, 2.45): add(ax - q, W & ~self.flap & (s > 7.02 + 1.06 * (q - .56)) & (s < hinge - .1), .9, s)
        add(ax - 3.30, W & (s > le + .36), .9, s); add(ax - 1.20, self.flap & W & (ax < 1.8), .7, s); add(ax - 2.5, self.flap & W, .7, s)
        T = self.stab; sl = geo.SL(ax); st = geo.ST(ax)
        add((s - sl - .16) * .56, T & (ax < 1.8), .9, ax); add(s - 12.62 - 1.06 * (ax - .55), T & (ax < 1.8), .9, ax); add(ax - .95, T & (s > sl + .30), .8, s); add(ax - 1.42, T & (s > sl + .30), .8, s)
        # fin
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin
        add((s - fl - .26) * .43, V & (h < 2.05), 1, h)
        for q in (1.05, 1.62, 2.05): add(h - q, V & (s > fl + .28) & ~self.rud, .9, s)
        add((s - 11.45 - .62 * (h - .7)) * .85, V & ~self.rud & (h < 2.05), .9, h)
        add((s - geo.RH(h) + .10) * .8, V & ~self.rud & (h < 2.05), .9, h); add(h - 1.36, self.rud, .8, s)
        rect(s, h, 10.98, 11.30, 1.12, 1.30, V)
        add(s - 10.78, self.keel, .9, z); add(s - 12.1, self.keel, .9, z)
        # tank: rings and a seam
        tx, ts, tz = geo.TANK_AT
        for q in (.55, 1.35, 2.65, 3.35): add(s - ts - q, self.tank, .9, np.arctan2(z - tz, x) * .23)
        add(z - tz, self.tank & (s > ts + .55) & (s < ts + 3.35), .7, s)
        # hatches
        for a0, a1, b0, b1 in ((2.02, 2.24, -.20, .17), (3.34, 3.88, -.17, -.03), (4.24, 4.44, -.20, -.02), (5.35, 5.80, -.38, -.25), (5.45, 5.86, .28, .38), (6.15, 6.62, .10, .19), (7.10, 7.60, .27, .38), (8.95, 9.55, .15, .30), (8.62, 8.90, -.42, -.28),
                               (9.95, 10.30, -.02, .16), (10.55, 10.95, -.42, -.29), (11.34, 11.44, -.18, .14), (11.62, 11.95, .20, .32), (11.58, 11.90, -.42, -.28), (12.10, 12.38, -.40, -.25)): rect(s, z, a0, a1, b0, b1, X)
        for a0, a1, b0, b1 in ((1.62, 2.02, -.10, .10), (2.38, 2.76, .20, .36)): rect(s, ax if b0 > 0 else x, a0, a1, b0, b1, U)
        for a0, a1, b0, b1 in ((5.90, 6.45, .20, .36), (7.10, 7.55, .19, .33), (8.05, 8.55, .18, .31), (9.05, 9.5, .15, .27)): rect(s, ax, a0, a1, b0, b1, K & self.up)
        for a0, a1, b0, b1 in ((1.75, 2.15, .05, .16), (2.35, 2.72, .24, .37), (4.05, 4.42, .05, .16), (8.86, 9.25, .06, .16), (9.3, 9.72, .24, .38), (10.0, 10.6, .24, .38), (11.0, 11.4, .24, .37)): rect(s, ax, a0, a1, b0, b1, B)
        for q, u in ((1.02, .62), (1.55, .62), (2.12, .58), (2.72, .52)): a = geo.LE(q + .11) + u; rect(s, ax, a, a + .20, q, q + .23, W & ~self.flap)
        rect(s, ax, 8.75, 9.25, 1.30, 1.62, W & self.up); rect(s, ax, 9.12, 9.45, 2.02, 2.26, W & ~self.flap)
        # air brakes below, wheels
        rect(s, ax, 4.72, 5.55, .22, .47, B, 1); rect(s, ax, 8.72, 9.62, .03, .20, B, 1)
        rect(s, x, 2.86, 3.92, -.165, .165, B, 1); add(x, B & (s > 2.86) & (s < 3.92), 1)
        rect(s, ax, 7.66, 8.62, .225, .50, B, 1); rect(s, ax, 7.88, 8.42, .66, 1.62, W & self.down)
        # doors for more air on the ground: on the nose and in front of the wing
        grille(z, s, -.24, -.09, 4.84, 5.04, X, 4)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(ax, (.15, .20)) * 31 * ~X + np.digitize(z, (-.27, .02, .19)) * 101 * X) * F * ~K + (np.digitize(h, (1.05, 1.62, 2.05)) * 101 + np.digitize(s - .62 * h, (11.02,)) * 53) * self.fin + (np.digitize(s, (4.93, 5.62, 6.92, 7.84, 8.8, 9.77, 10.7, 11.5)) * 13 + 991) * K \
            + (np.digitize(ax, (1.18, 1.808, 2.45, 3.3)) * 13 + np.digitize(s - 7.02 - 1.06 * (ax - .56), (0,)) * 57 + np.digitize(s - le, (.36,)) * 211) * self.wing + self.ob * 977 + (x > 0) * 5
        self.tone = H[(q * 7919) & 65535]
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.6, 4, 11), self.fbm(.72, 3, 3)
        self.streak = self.fbm(10, 3, 5, ks=.6)
        self.warp = self.fbm(1.1, 4, 23)
        self.grain = self.fbm(38, 2, 31)
        self.long = self.fbm(3.6, 4, 41, ks=.38, kz=3.6)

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
        # soot of the gun under the belly
        gun = self.fus & (z < -.35) & (s > 4.6) & (s < 7.6)
        c = mix(c, col('24262a'), .60 * np.exp(-(ax / .13)**2) * step(4.6, 4.8, s) * (1 - step(5.6, 7.4, s)) * gun * (.6 + .7 * self.streak))
        c = mix(c, col('3a3835'), .42 * step(11.9, 12.8, s + .6 * (self.streak - .5)) * self.fus * ~self.back)
        heat = mix(np.tile(col('6f6a64'), (len(x), 1)), col('4e4741'), step(.35, .65, self.long)); heat = mix(heat, col('7d6650'), .5 * np.exp(-((s - 12.92) / .05)**2)); heat = mix(heat, col('5c5468'), .4 * np.exp(-((s - 13.07) / .05)**2))
        c = mix(c, heat * (1 + .25 * (self.streak - .5))[:, None], .93 * self.bare)
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(6.5, 9, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        c = mix(c, col('2c2a28'), .35 * wear * step(.45, .7, self.streak) * self.fus * self.side * (np.abs(z) < .2) * step(5.16, 5.2, s) * (1 - step(5.3, 6.1, s)))      # behind the slots
        hs = s - np.where(ax < 1.808, 9.64, 9.77 + .168 * (ax - geo.F2))
        c = mix(c, col('2c2a28'), .34 * wear * step(-.16, .03, hs) * (1 - step(.02, .55, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .6) * (ax < 1.6) * (s > 5.8) * (s < 9.6))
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
        t = step(1.05, 1.9, s)
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c)
        w = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        sill = np.interp(s, (2.9, 3.1, 3.3, 3.74, 4.66), (.63, .64, .63, .62, .60))
        deck = self.fus & (s > 2.99) & (s < geo.S0 - .003) & (self.ax < w - .028) & (self.nz > .1) & (self.z > .40) & (self.z < sill)
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='121', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - (z - zc) / hh, k)
        # the cone is dark green, as on the real jet
        g = mix(np.tile(col('2f5a3c'), (len(x), 1)), col('23462f'), step(.4, .7, self.mid)); g = mix(g, col('8d9298'), (s < .035) * .9)
        c = mix(c, g, self.cone * 1.)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(12.12, 1.335, .76, n, ink, F, big)
        c = on_side(12.02, .955, .44, marks.text('SF ' + number, 70), ink, F, big)
        lo, hi = 2.075, 2.265; q = marks.checks(9, 2, 24); fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        c = on_wing(-2.22, 9.12, .92, self.wing & self.up & ~self.flap, 1)
        c = on_wing(2.22, 9.12, .92, self.wing & self.down & ~self.flap, -1)
        N = X = self.fus & self.side & ~self.back
        c = on_side(10.98, -.02, .62, r, ink, X, big)
        c = on_side(2.68, -.02, .66, n, ink, N, big)
        for sc, zc, a, b, m in ((1.42, -.02, .28, .042, N), (3.62, .13, .46, .050, N), (10.42, .30, .42, .050, X)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 12.95) < .17) & (np.abs(h - 1.88) < .022); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        c = on_side(3.98, .33, .10, t, red, N, .85)
        c = on_side(1.80, .20, .24, marks.text('DANGER', 60), red, X, .85); c = on_side(1.80, .13, .22, marks.text('AIR INTAKE', 50), red, X, .85)
        c = on_side(1.36, .17, .10, t, red, X, .85)
        c = on_side(4.35, .36, .24, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        c = on_side(12.62, .16, .20, marks.text('HOT', 50), red, X, .7)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((2.13, .205), (3.60, -.21), (4.34, .02), (6.38, .225), (7.35, .235), (9.25, .12), (10.12, .19), (11.78, .165), (10.75, -.255)): c = on_side(q, zz, .11, sv, ink, X, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (1.20, 2.75):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .30, .5 + (s - geo.HINGE(xc) + .16) / .050, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 1.15 * e) / .28, .5 + (s - 13.70) / .048, .6)
        # lamps on the tips of the wings
        tip = self.of('Body') & (ax > 3.561) & (s > 9.97) & (s < 10.21)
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
    noz = D.of('Nozzle'); a = np.arctan2(D.z - EZ, D.x); D.s = np.where(noz, 13.0 + (D.s - geo.ES) * 2.70, D.s)      # stretched to the length of the F-16 nozzle
    m = noz & (D.pm == 12); t = np.clip((D.s - 13.1) / 1.2, 0, 1)
    heat = mix(mix(np.tile(col('77736e'), (n, 1)), col('5a5048'), step(.25, .6, t)), col('453d3a'), step(.6, 1, t))
    heat = mix(heat, col('6a5a68'), .35 * np.exp(-((t - .52) / .10)**2)); heat = mix(heat, col('8a6a48'), .35 * np.exp(-((t - .34) / .07)**2))
    c[m] = heat[m]
    pet = .5 - np.abs(.5 - np.abs(((a / (2 * math.pi) * geo.Q) - .035) % 1))      # 0 = middle of the gap between two petals
    c = c * (1 - .60 * (1 - step(.025, .055, pet)) * (m & (D.s > 13.53)))[:, None]
    for q in (13.52,): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(D.s - q))) * m)[:, None]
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
