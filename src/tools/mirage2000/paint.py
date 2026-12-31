"""Paints the Mirage 2000.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the Mirage 2000, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]
EX, EZ = geo.EX, geo.EZ
NOSE = p18.NOSE = 2.40
FR = (2.40, 3.12, 3.44, 4.10, 4.90, 5.56, 6.30, 7.05, 7.85, 8.65, 9.45, 10.25, 11.05, 11.85, 12.55)
HOT0 = 13.06                                                     # bare hot metal from here to the nozzle


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.stab, self.flap, self.rud, self.tank, self.door = self.of('Stab'), self.of('Flaperon', 'Aileron'), self.of('Rudder'), self.of('Tank'), self.of('Door')
        self.h = z                                                   # height along the upright fin
        tops = np.interp(s, [q[0] for q in geo.BACK], [q[3] for q in geo.BACK])
        chute = body & (s > 10.9) & (np.hypot(x, z - 1.225) < .128)
        self.fin = self.rud | (body & (ax < .070) & (z > tops + .010) & (s > 9.5) & ~chute)
        wz = geo.WZ(ax)
        self.pyl = body & (ax > .93) & (s > 6.35) & ((z < wz - geo.WT * (geo.TE(ax) - geo.LE(ax)) - .016) | ((np.abs(self.nx) > .75) & (z < wz - .02) & (ax < 4.45)))
        at = lambda rows, k: np.interp(s, [q[0] for q in rows], [q[k] for q in rows])
        ze = at(geo.BODY, 3); hh = np.where(z > ze, at(geo.BODY, 2) - ze, ze - at(geo.BODY, 4))
        side = at(geo.BODY, 1) * np.sqrt(np.maximum(0, 1 - ((z - ze) / hh)**2))
        tr = (s >= geo.T0) & (s <= 12.9); q = 1 - ((z - at(geo.TUBE, 3)) / at(geo.TUBE, 4))**2
        side = np.maximum(side, np.where(tr & (q > 0), at(geo.TUBE, 1) + (at(geo.TUBE, 2) - at(geo.TUBE, 1)) * np.sqrt(np.maximum(q, 0)), 0))
        self.wing = self.flap | (body & (ax > side + .015) & (s > geo.LE(ax) - .03) & (ax > .60) & (s < 12.95) & (np.abs(z - wz) < .165) & ~self.pyl)
        self.keel = np.zeros(len(x), bool); self.cone = self.keel
        self.fus = body & ~self.wing & ~self.fin & ~self.pyl
        self.back = self.fus & (s > geo.S0 - .002) & ((ax < at(geo.BACK, 1) * 1.03 + .012) & (z > at(geo.BODY, 2) * .80) | chute)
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
        trunk = F & ~K & (s > 5.60) & (ax > np.interp(s, [q[0] for q in geo.BODY], [q[1] for q in geo.BODY]) * .97)
        glass = (s > 3.2) & (s < 5.56) & (z > .68) & (ax < .50)
        for q in FR: add(s - q, F & along & ~glass & ~K, 1, girth)
        # long joints of the fuselage
        add(z - .50 + .010 * (s - 3), X & (s > NOSE) & (s < 5.5), 1, s); add(z - .10, X & (s > NOSE) & (s < 5.5), .9, s)
        add(z - .56 + .012 * (s - 6), X & (s > 5.7) & (s < 13.0), 1, s); add(z - .22, X & (s > 5.7) & (s < 13.0), 1, s)
        add(ax - .17, U & (s > NOSE) & (s < 3.18), 1, s); add(ax - .22, B & (s > NOSE) & (s < 12.9), .9, s); add(ax - .50, B & (s > 5.7) & (s < 12.0), .8, s)
        # back: joints across, a long joint on the side
        for q in (5.80, 6.50, 7.30, 8.10, 8.90, 9.70, 10.5, 11.3, 12.1): add(s - q, K, 1, np.where(ax < .2, x, z))
        add(z - 1.02 + .012 * (s - 6), K & (s > 5.80) & (s < 12.6), .9, s); add(ax - .13, K & self.up & (s > 5.80) & (s < 9.7), .9, s)
        add(s - 11.45, K & (s > 10.9) & (z > 1.13), 1, z); add(s - 13.30, K, 1, z)
        add(s - HOT0, F & ~K, 1, girth)
        # wing: slats in front, beams, ribs, elevons
        W = self.wing & (np.abs(self.nz) > .5); le = geo.LE(ax); te = geo.TE(ax); hinge = geo.HINGE(ax)
        add((s - le - .40) * .53, W & (ax > 1.15) & (ax < 4.30), 1.2, ax)
        for q in (1.15, 2.62, 4.30): add(ax - q, W & (s < le + .40), 1.1, s)
        add(s - 8.85 - .30 * (ax - 1), W & (ax < 2.40) & (s > le + .42), 1, ax); add(s - 10.05 - .16 * (ax - 1), W & (ax < 3.15) & (s > le + .42), 1, ax); add(s - 11.15 - .08 * (ax - 1), W & (ax < 3.95) & (s > le + .42), 1, ax)
        add(s - hinge + .13, W & ~self.flap & (ax < 4.3), .9, ax)
        for q, a in ((1.45, 7.60), (2.05, 8.20), (2.565, 9.0), (3.30, 10.0), (3.85, 11.0)): add(ax - q, W & ~self.flap & (s > le + .42) & (s > a) & (s < hinge - .13), .9, s)
        add(ax - 4.30, W & (s > le + .40), .9, s)
        for q in (1.35, 2.20, 3.05, 3.90): add(ax - q, self.flap & W, .6, s)
        # fin
        V = self.fin; fl = np.where(h > geo.FK, geo.FLT(h), geo.FLE(h)); ft = geo.FTE(h); rh = geo.RH(h)
        add((s - fl - .20) * .62, V & (h < 3.2), 1, h)
        for q in (1.72, 2.20, 2.70): add(h - q, V & (s > fl + .22) & ~self.rud, .9, s)
        add((s - 11.95 - .62 * (h - 1.4)) * .85, V & ~self.rud & (h < 2.68), .9, h)
        add((s - rh + .11) * .9, V & ~self.rud & (h < 2.68), .9, h); add(h - 2.05, self.rud, .8, s)
        rect(s, h, 11.42, 11.76, 1.48, 1.66, V); rect(s, h, 12.62, 12.98, 2.80, 3.06, V)
        # tank: rings and a seam
        tx, ts, tz = geo.TANK_AT
        for q in (.80, 1.70, 3.20, 4.20): add(s - ts - q, self.tank, .9, np.arctan2(z - tz, x) * .30)
        add(z - tz, self.tank & (s > ts + .80) & (s < ts + 4.20), .7, s)
        # hatches
        for a0, a1, b0, b1 in ((2.52, 2.94, .16, .44), (3.20, 3.40, .24, .40), (3.52, 3.98, -.14, .05), (4.62, 4.80, .20, .40), (5.76, 5.94, .27, .40), (6.42, 6.98, .27, .50), (7.96, 8.28, .27, .41), (8.78, 9.34, .60, .80),
                               (9.52, 10.16, .28, .46), (10.42, 10.62, .30, .46), (11.18, 11.76, .60, .84), (11.94, 12.10, .30, .42)): rect(s, z, a0, a1, b0, b1, X)
        for a0, a1, b0, b1 in ((2.55, 3.00, .20, .38),): rect(s, ax, a0, a1, b0, b1, U)
        for a0, a1, b0, b1 in ((5.92, 6.16, .19, .34), (6.72, 7.16, .19, .36), (8.25, 8.80, .17, .32), (9.12, 9.32, .16, .28)): rect(s, ax, a0, a1, b0, b1, K & self.up)
        for a0, a1, b0, b1 in ((2.55, 2.95, .05, .17), (3.55, 3.78, .06, .18), (5.85, 6.35, .27, .45), (7.90, 8.55, .27, .45), (10.35, 10.95, .05, .18), (11.2, 11.45, .28, .43), (11.95, 12.45, .06, .18)): rect(s, ax, a0, a1, b0, b1, B)
        for q, u in ((1.55, .90), (2.25, .90), (2.95, .85), (3.55, .75)): a = geo.LE(q) + u; rect(s, ax, a, a + .26, q, q + .28, W & ~self.flap)
        rect(s, ax, 10.45, 10.90, 1.60, 1.92, W & self.up); rect(s, ax, 11.38, 11.76, 2.72, 3.02, W & ~self.flap)
        # air brakes above and below the wing, wheels
        rect(s, ax, 8.05, 8.60, 1.55, 1.95, W & (s > le + .44), 1)
        rect(s, x, 4.62, 5.60, -.180, .180, B, 1); add(x, B & (s > 4.62) & (s < 5.60), 1)
        rect(s, ax, 9.14, 9.96, .110, .430, B, 1); rect(s, ax, 9.28, 9.76, 1.08, 1.98, W & self.down)
        # slots for the air on the trunk of the intake, openings of the cooling on the back
        grille(z, s, .30, .52, 6.98, 7.03, X, 4); grille(s, z, 12.68, 12.98, .62, .76, X, 6)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(ax, (.17, .22, .50)) * 31 * ~X + np.digitize(z, (.10, .22, .50)) * 101 * X) * F * ~K + (np.digitize(h, (1.72, 2.20, 2.70)) * 101 + np.digitize(s - .62 * h, (11.08,)) * 53) * self.fin + (np.digitize(s, (5.8, 6.5, 7.3, 8.1, 8.9, 9.7, 10.5, 11.3, 12.1)) * 13 + 991) * K \
            + (np.digitize(ax, (1.45, 2.05, 2.565, 3.3, 3.85, 4.3)) * 13 + np.digitize(s - .16 * (ax - 1), (8.85, 10.05, 11.15)) * 57 + np.digitize(s - le, (.40,)) * 211) * self.wing + self.ob * 977 + (x > 0) * 5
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
        # soot of the two guns below the intakes
        gun = self.fus & (z < .12) & (s > 5.6) & (s < 9)
        c = mix(c, col('24262a'), .55 * np.exp(-((ax - .70) / .12)**2) * step(5.75, 5.95, s) * (1 - step(6.6, 8.6, s)) * gun * (.6 + .7 * self.streak))
        c = mix(c, col('3a3835'), .42 * step(11.9, 13.0, s + .6 * (self.streak - .5)) * self.fus * ~self.back)
        heat = mix(np.tile(col('6f6a64'), (len(x), 1)), col('4e4741'), step(.35, .65, self.long)); heat = mix(heat, col('7d6650'), .5 * np.exp(-((s - 13.14) / .04)**2)); heat = mix(heat, col('5c5468'), .4 * np.exp(-((s - 13.24) / .04)**2))
        c = mix(c, heat * (1 + .25 * (self.streak - .5))[:, None], .93 * self.bare)
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(7, 10, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        c = mix(c, col('2c2a28'), .35 * wear * step(.45, .7, self.streak) * self.fus * self.side * (np.abs(z - .41) < .13) * step(7.02, 7.06, s) * (1 - step(7.2, 8.2, s)))      # behind the slots
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.16, .03, hs) * (1 - step(.02, .55, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .8) * (ax < 2.0) * (s > 6.8) * (s < 11.8))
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
        t = step(5.65, 6.9, s)
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c)
        w = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        cs = (3.2, 3.3, 3.45, 3.7, 4.0, 4.42, 4.9, geo.S0); sill = np.interp(s, cs, [geo.half(q, True, geo.table(geo.CANOPY, q)[0]) + .012 for q in cs])
        deck = self.fus & (s > 3.28) & (s < geo.S0 - .003) & (self.ax < w - .028) & (self.nz > .1) & (self.z > .52) & (self.z < sill + .02)
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='120', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - (z - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(12.36, 2.02, .82, n, ink, F, big)
        c = on_side(12.10, 1.545, .50, marks.text('SF ' + number, 70), ink, F, big)
        lo, hi = 2.79, 3.05; q = marks.checks(6, 2, 24); fl, ft = geo.FLT(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        c = on_wing(-2.95, 11.02, 1.12, self.wing & self.up & ~self.flap, 1)
        c = on_wing(2.95, 11.02, 1.12, self.wing & self.down & ~self.flap, -1)
        N = X = self.fus & self.side & ~self.back
        c = on_side(12.20, .47, .66, r, ink, X, big)
        c = on_side(4.10, .27, .72, n, ink, N, big)
        for sc, zc, a, b, m in ((2.76, .10, .34, .046, N), (5.10, .60, .40, .050, N), (10.70, .67, .50, .055, X)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 11.95) < .19) & (np.abs(h - 2.46) < .024); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        c = on_side(4.70, .54, .13, t, red, N, .85)
        c = on_side(5.92, .60, .26, marks.text('DANGER', 60), red, X, .85); c = on_side(5.92, .52, .24, marks.text('AIR INTAKE', 50), red, X, .85)
        c = on_side(5.92, .41, .11, t, red, X, .85)
        c = on_side(4.25, .58, .26, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        c = on_side(12.82, .20, .20, marks.text('HOT', 50), red, X, .7)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((2.73, .47), (3.75, .08), (4.71, .43), (6.70, .53), (9.06, .83), (9.84, .49), (11.47, .87)): c = on_side(q, zz, .12, sv, ink, X, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (1.75, 3.45):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .30, .5 + (s - geo.HINGE(xc) + .16) / .050, .6)
        # lamps on the tips of the wings
        tip = self.of('Body') & (ax > geo.SPAN - .012) & (s > 12.24) & (s < 12.51)
        c = np.where((tip & (x < 0))[:, None], col('c81e1e')[None], c)
        return np.where((tip & (x > 0))[:, None], col('17a34a')[None], c)


def detail():
    D = Sheet('Detail'); n = len(D.x)
    base = {0: '858e97', 1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '565d64', 7: '76835f', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16110e', 12: '5c5650', 13: '6a6e72', 14: 'b9bdc0', 15: 'fff4d8', 16: '8a7f5e', 17: '596052', 18: 'c9a227'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2)
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    # nozzle: petals, heat colours along the length
    noz = D.of('Nozzle'); a = np.arctan2(D.z - EZ, D.x); D.s = np.where(noz, 13.0 + (D.s - geo.ES) * 1.77, D.s)      # stretched to the length of the F-16 nozzle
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
    for i in range(1, 7):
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
    rough = {0: .5, 1: .6, 2: .42, 3: .32, 4: .88, 5: .62, 6: .6, 7: .9, 8: .28, 9: .08, 10: .15, 11: .85, 12: .40, 13: .38, 14: .35, 15: .12, 16: .85, 17: .62, 18: .55}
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
