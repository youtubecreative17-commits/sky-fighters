"""Paints the A-10.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes (noise, relief, saving, signs) are those of the F-16 and the F/A-18; here is only what lies in another place on this jet.
The six skins of the shop come later: they need a branch in skin(), as in ../fa18/paint.py."""
import sys, os, math, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); import geo
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
mine = sys.modules['geo']; sys.modules['geo'] = geo.g18
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); _q.loader.exec_module(p18)
sys.modules['geo'] = mine
import marks
Sheet, col, mix, step, H = p18.Sheet, p18.col, p18.mix, p18.step, p18.H
OUT = sys.argv[1]
NOSE = .85
FR = (.85, 1.65, 2.55, 3.6, 4.55, 5.35, 6.15, 6.91, 7.9, 8.9, 9.95, 10.9, 11.9, 12.9, 13.9, 14.8, 15.6)
RIBS = (1.5, 2.24, 2.98, 3.62, 4.30, 5.00, 5.8, 6.6, 7.4, 8.13)
CC = np.linspace(0, 1, 200); CA = np.array([geo.CAMB(c) for c in CC]); SH = np.array([geo.shape(c) for c in CC])
LE = lambda x: 6.91 + np.maximum(0, x - geo.X1) * .105
TE = lambda x: 9.95 - np.maximum(0, x - geo.X1) * .074


class Jet(p18.Jet):
    LE = staticmethod(LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.flap, self.rud, self.door, self.nac = self.of('Flap', 'Aileron'), self.of('Rudder'), self.of('Door'), self.of('Nacelle')
        self.tank = np.zeros(len(x), bool); self.h = z
        ch = TE(ax) - LE(ax); c = np.clip((s - LE(ax)) / ch, 0, 1); self.c = c
        low = -.27 + .1228 * np.maximum(0, ax - geo.X1) + (np.interp(c, CC, CA) - np.interp(c, CC, SH) * (.080 - .015 * np.clip((ax - geo.X1) / 5.79, 0, 1))) * ch
        self.fin = self.rud | (body & (np.abs(ax - geo.FX) < .10) & (s > 13.8) & (np.abs(self.nx) > .3))
        self.stab = self.of('Stab') | (body & ~self.fin & (s > 14.2) & (s < 16.1) & (np.abs(z - geo.SZ) < .12) & (ax > np.interp(s, [q[0] for q in geo.BODY], [q[1] for q in geo.BODY]) + .01))
        self.wing = self.flap | (body & (ax > .69) & (s > LE(ax) - .03) & (s < TE(ax) + .02) & ((z > low - .025) | (ax > 8.36)))
        self.pod = body & (np.abs(ax - geo.PX) < .37) & ~self.wing & (s > 5.8) & (s < 10.3)
        self.pyl = body & (ax > .92) & ~self.wing & ~self.pod & (s < 9.8) & (s > 6)
        self.fus = body & ~self.wing & ~self.fin & ~self.stab & ~self.pod & ~self.pyl
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.other = self.pm > 0
        self.lines()

    def lines(self):
        x, s, z, ax = self.x, self.s, self.z, self.ax
        L = np.zeros(len(x), np.float32); E = L.copy(); R = L.copy()
        w = .0060; self.D = L.copy(); self.C = L.copy()
        def add(d, m, k=1.0, rivets=None, both=False):
            nonlocal L, E, R
            m = m & ~self.other; a = np.abs(d)
            L = np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k)
            E = np.maximum(E, (1 - step(w * .6, w * 1.8, np.abs(d - w * 2.2))) * m * k)
            self.D = np.maximum(self.D, np.exp(-a / .038) * m * k)
            if rivets is not None:
                q = np.hypot(a - .034, ((rivets / .046) % 1 - .5) * .046)
                R = np.maximum(R, (1 - step(.004, .0088, q)) * m)
        def rect(a, b, a0, a1, b0, b1, m, k=.95):
            m = m & ~self.other
            r = .03; qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
            near = m & (np.abs(d) < .08)
            add(np.where(near, d, 9), near, k)
            along = np.where(qx > qy, b, a)
            q = np.hypot(d + .024, ((along / .06) % 1 - .5) * .06)
            self.C = np.maximum(self.C, (1 - step(.0055, .010, q)) * near)
        F = self.fus; along = np.abs(self.ny) < .85
        girth = np.where(self.side, z, x)
        S, U, B = F & self.side, F & self.up, F & self.down
        glass = (s > 1.62) & (s < 4.9) & (z > np.interp(s, [1.62, 2.5, 3.5, 4.9], [.58, .72, .88, 1.1]))
        for q in FR: add(s - q, F & along & ~glass, 1, girth)
        add(z - .30, S & (s > NOSE) & (s < 14), 1, s)
        add(z + .22, S & (s > NOSE) & (s < 6.8), 1, s); add(z + .05, S & (s > 10.0) & (s < 13.2), .9, s)
        add(z - .72, S & (s > 5.35) & (s < 13), .9, s)
        add(ax - .30, U & (s > 5.35) & (s < 13.2), 1, s); add(ax - .22, U & (s > NOSE) & (s < 1.65), .9, s)
        add(ax - .36, B & (s > 1.0) & (s < 11.9), 1, s); add(x, B & (s > 3.0) & (s < 12.3), .7, s)
        # titanium bath of the pilot: heavy plates below the cockpit
        rect(s, z, 1.72, 4.45, -.16, .24, S, 1)
        W = self.wing & (np.abs(self.nz) > .4); c = self.c; fixed = W & ~self.flap
        ch = TE(ax) - LE(ax)
        add((c - .115) * ch, fixed & (ax < 8.35), 1, ax); add((c - .40) * ch, fixed & (ax < 8.3), .9, ax); add((c - .685) * ch, fixed & (ax < 8.3), .9, ax)
        for q in RIBS: add(ax - q, fixed & (c > (.115 if q not in (2.98, 8.13) else 0)), 1, s)
        for q in (1.45, 3.7, 4.35, 6.1, 7.1): add(ax - q, self.flap & W, .8, s)
        extra = np.minimum(np.abs((c - .20) * ch), np.abs((c - .55) * ch))          # rows of rivets between the spars
        q = np.hypot(extra, ((ax / .055) % 1 - .5) * .055); R = np.maximum(R, (1 - step(.004, .0085, q)) * fixed * .9)
        for b0 in (1.1, 1.87, 3.3, 3.96, 4.65, 5.4, 6.2, 7.0, 7.76): R = np.maximum(R, (1 - step(.004, .0085, np.hypot(ax - b0, ((s / .055) % 1 - .5) * .055))) * fixed * (c > .115) * .9)
        for a0, a1, b0, b1 in ((7.55, 7.95, 1.65, 2.0), (8.4, 8.8, 3.1, 3.45), (7.65, 8.0, 3.75, 4.15), (8.4, 8.85, 4.42, 4.85), (7.75, 8.1, 5.2, 5.6), (8.45, 8.8, 6.0, 6.4), (8.0, 8.35, 6.8, 7.2)): rect(s, ax, a0, a1, b0, b1, fixed)
        P = self.pod
        for q in (6.25, 6.9, 7.95, 8.85, 9.5): add(s - q, P & along, .9, girth)
        add(z + .45, P & self.side & (s > 6.25) & (s < 9.5), .9, s)
        add(s - LE(ax) - .5, self.pyl & self.side, .6, z); add(s - LE(ax) - 1.35, self.pyl & self.side, .6, z)
        T = self.stab
        add(s - geo.SLE - .24, T, .9, ax); add(s - 14.92, T, .8, ax)
        for q in (.95, 1.55, 2.15): add(ax - q, T & (s > geo.SLE + .24), .9, s)
        V = self.fin; fl = np.interp(z, [q[0] for q in geo.FIN], [q[1] for q in geo.FIN]); ft = np.interp(z, [q[0] for q in geo.FIN], [q[2] for q in geo.FIN]); self.fl, self.ft = fl, ft
        add(s - fl - .28, V & (z < 2.31) & (z > .0), .9, z)
        for q in (.02, .62, 1.18, 1.72, 2.16): add(z - q, V & (s > fl + .28) & ~self.rud, .9, s)
        add(s - fl - (ft - fl) * .45, V & ~self.rud & (z < 2.15) & (z > .02), .7, z)
        for q in (.75, 1.5): add(z - q, self.rud, .8, s)
        N = self.nac; ez = 1.0 - .03 * np.maximum(0, s - 10.5); a = np.arctan2(z - ez, ax - geo.EX); arc = a * .77; self.na = a
        for q in (9.97, 10.62, 11.52, 12.32): add(s - q, N, 1, arc)
        for q in (-2.4, -.75, .75, 2.4): add((a - q) * .78, N & (s > 9.97) & (s < 12.32), .95, s)
        for a0, a1, b0, b1 in ((10.77, 11.32, -.35, .05), (11.72, 12.12, .2, .45), (10.82, 11.27, -1.5, -1.05), (11.67, 12.17, -1.35, -.95), (10.87, 11.22, .95, 1.25)): rect(s, arc, a0, a1, b0, b1, N)
        # hatches of the fuselage
        for a0, a1, b0, b1 in ((.95, 1.5, -.14, .2), (1.72, 2.2, -.50, -.28), (2.72, 2.92, -.44, -.30), (3.72, 4.45, -.50, -.28), (4.68, 5.2, -.17, .12), (4.72, 5.0, .46, .64), (5.55, 6.0, .80, .99), (5.5, 5.75, .38, .60), (7.05, 7.8, .35, .68), (8.05, 8.35, .46, .66), (11.0, 11.75, .0, .25), (13.0, 13.4, .38, .55)): rect(s, z, a0, a1, b0, b1, S)
        rect(s, x, .98, 1.5, -.15, .15, U)               # refuelling door before the windscreen
        for a0, a1, b0, b1 in ((5.55, 5.95, .06, .25), (8.1, 8.75, .36, .55), (10.1, 10.7, .06, .25), (11.1, 11.7, .06, .25), (13.0, 13.7, .06, .25)): rect(s, ax, a0, a1, b0, b1, U)
        for a0, a1, b0, b1 in ((3.2, 3.8, .06, .30), (4.1, 4.8, .06, .30), (5.0, 5.5, .06, .30), (5.7, 6.2, .06, .30), (8.6, 9.2, .06, .30), (9.5, 10.1, .06, .30), (10.5, 11.1, .06, .30)): rect(s, ax, a0, a1, b0, b1, B)
        rect(s, x, 1.75, 3.0, .17, .49, B, 1)
        rect(s, ax, 6.15, 8.32, geo.PX - .19, geo.PX + .19, P & self.down, 1)
        self.L, self.E, self.R = L, E, R
        q = np.digitize(s, FR) * 7 * ~(self.wing | self.fin | self.stab | N) + np.digitize(ax, RIBS) * 31 * self.wing + np.digitize(c, (.115, .40, .685)) * 57 * self.wing + np.digitize(z, (-.22, .05, .30, .72)) * 101 * self.fus \
            + np.digitize(z, (.05, .62, 1.18, 1.72, 2.215)) * 101 * self.fin + (s > fl + (ft - fl) * .45) * 53 * self.fin + np.digitize(ax, (.95, 1.55, 2.15)) * 71 * self.stab + (np.digitize(s, (9.97, 10.62, 11.52, 12.32)) * 7 + np.digitize(a, (-2.4, -.75, .75, 2.4)) * 101) * N + self.ob * 977 + (x > 0) * 5 + self.up * 13 * (self.wing | self.stab)
        self.tone = H[(q * 7919) & 65535]
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.2, 4, 11), self.fbm(.55, 3, 3)
        self.streak = self.fbm(9, 3, 5, ks=.55); self.warp = self.fbm(1.1, 4, 23); self.grain = self.fbm(38, 2, 31); self.long = self.fbm(3.2, 4, 41, ks=.35, kz=3.2)

    def finish(self, c, wear=1.0, metal='8d9298', lines=.62, tone=.12):
        """the same weather as on the F-16; soot of the big gun, of the engines and dust on the wheels' pods"""
        x, s, z, ax = self.x, self.s, self.z, self.ax
        lum = c @ np.array([.3, .59, .11], np.float32)
        c = c * (1 + tone * (self.tone - .5))[:, None]
        c = c * (1 + wear * (.20 * (self.mid - .5) + .16 * (self.streak - .5) + .16 * (self.long - .5) + .10 * (self.fine - .5) + .07 * (self.grain - .5)))[:, None]
        fade = step(.52, .72, self.big) * (self.nz > .2)
        c = mix(c, c * .75 + (lum * 1.12)[:, None] * .25 + .03, wear * .55 * fade)
        fresh = (H[((self.tone * 65535).astype(int) * 31 + 77) & 65535] > .93) & (self.fus | self.nac)
        c = c * np.where(fresh, .90, 1.0).astype(np.float32)[:, None]
        c = c * (1 - wear * self.D * (.10 + .30 * step(.40, .70, self.mid)))[:, None]
        # smoke of the gun: strongest behind the muzzle, then along the lower side of the nose
        gx, gz = geo.GUN; d = np.hypot(x - gx, np.maximum(0, z - gz - .02 * s))
        c = mix(c, col('1f2023'), .92 * np.exp(-(d / (.36 + .10 * s))**2) * (1 - step(.7, 6.0, s)) * self.fus * np.clip(.45 + .9 * self.streak, 0, 1))
        # exhaust: end of the nacelle, inner side of the fins, top of the tail
        c = mix(c, col('3a3835'), .55 * step(12.2, 12.82, s + .35 * (self.streak - .5)) * self.nac)
        c = mix(c, col('3a3835'), .30 * step(.45, .65, self.long) * step(13.0, 14.0, s) * (self.fus | self.stab) * (self.nz > 0))
        c = mix(c, col('3a3835'), .28 * step(.42, .66, self.long) * self.fin * (self.nx * np.sign(x) < 0) * step(.5, .8, z) * (1 - step(1.5, 2.0, z)))
        c = mix(c, col('2c2a28'), .30 * wear * step(.56, .76, self.streak) * (self.down & (self.fus | self.nac)) * step(4, 6, s))
        c = mix(c, col('2c2a28'), .34 * wear * step(.67, .76, self.c) * (1 - step(.76, 1.0, self.c)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, col('6a6152'), .35 * wear * step(.45, .7, self.mid) * self.pod * (self.nz < .1))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .65) * (ax < 2.4) * self.wing)
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .28 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        chip = np.maximum(self.chips(), (self.nac & (s < 9.77)) * step(.42, .6, self.fine) * .8)
        c = mix(c, col(metal), wear * .75 * chip)
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        ch = self.chips(); own = ~self.other
        h = (-.0034 * self.L - .0010 * self.R - .0012 * self.C) + .0045 * (self.fbm(1.9, 2, 61) - .5) * (self.fus | self.nac) + .0030 * (self.fbm(2.6, 2, 71) - .5) * own + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L) - .0009 * ch
        self.relief(h.astype(np.float32), f'{OUT}/paint_normal.png')
        q = .52 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L + .12 * step(12.27, 12.77, self.s) * self.nac
        q = q * (1 - ch) + .34 * ch; me = ch * .9 * own
        for k, r_, m_ in ((1, .45, 0), (3, .38, .9), (5, .7, 0), (11, .8, .3), (12, .42, .85), (9, .08, .0), (15, .12, .0)): on = self.pm == k; q = np.where(on, r_ + .2 * (self.streak - .5), q); me = np.where(on, m_, me)
        self.save(np.clip(q, .06, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(me, 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1); s = self.s; n = self.fine
        t = step(12.17, 13.53, s); hot = mix(mix(np.tile(col('77736e'), (len(s), 1)), col('595350'), step(.3, .7, t)), col('45403d'), step(.75, 1, t)); hot = mix(hot, col('6a5a68'), .4 * np.exp(-((t - .72) / .08)**2)) * (1 + .5 * (self.streak - .5))[:, None]
        for k, v in ((1, col('c4c8cb')[None] * (1 + .2 * (n - .5))[:, None]), (3, col('6e7175')[None]), (5, col('1d1e20')[None]), (11, col('1c1815')[None] * (1 + .6 * (n - .5))[:, None]), (12, hot), (9, col('0d2a30')[None]), (15, col('fff4d8')[None])): c = np.where((self.pm == k)[:, None], v, c)
        c = c * (.50 + .50 * a**.85)[:, None]
        w = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        sill = np.interp(s, [q[0] for q in geo.CANOPY], [geo.half(q[0], True, q[1]) for q in geo.CANOPY])
        zt = np.interp(s, [q[0] for q in geo.BODY], [q[2] for q in geo.BODY]); lid = np.where((s > 2.39) & (s < 4.46), sill + .05, zt + .01)
        deck = self.fus & (s > 1.82) & (s < 4.74) & (self.ax < w - .032) & (self.nz > .1) & (self.z > .6) & (self.z < lid) & (self.pm == 0)
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='110', band=None, big=.9, **_):
        x, s, z, ax = self.x, self.s, self.z, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            hh = w * img.shape[0] / img.shape[1]; u = (s - sc) / w
            return self.decal(c, img, color, where, np.where(right, .5 - u, .5 + u), .5 - (z - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(14.98, 1.42, .74, n, ink, F, big); c = on_side(14.88, .72, .50, marks.text('SF 110', 70), ink, F, big)
        lo, hi = 2.17, 2.37; m = F & (z > lo) & (z < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, marks.checks(14, 2, 24), band or ink, F, np.clip((s - self.fl) / (self.ft - self.fl), .001, .999), (hi - z) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / (w * r.shape[0] / r.shape[1]), big)
        c = on_wing(-5.4, 8.2, 1.25, self.wing & self.up & ~self.flap, 1); c = on_wing(6.9, 8.25, .9, self.wing & self.down & ~self.flap, -1)
        T = self.fus & self.side
        c = on_side(5.72, .06, .62, r, ink, T, big); c = on_side(2.05, .37, .46, n, ink, T & (s < 2.6), big)
        # strips that glow at night, wing lamps
        for sc, zc, a, b, m in ((4.86, .37, .34, .05, T), (13.4, .27, .42, .055, T), (14.58, 1.98, .30, .055, F)):
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        c = on_side(2.75, .52, .13, t, red, T, .85); c = on_side(4.15, .60, .13, t, red, T, .85)
        c = on_side(3.35, .55, .34, marks.text('RESCUE', 60), red, T & (x < 0), .85)
        dg = marks.text('DANGER', 60); N = self.nac & self.side
        c = on_side(10.29, 1.10, .34, dg, red, N, .85); c = on_side(10.29, .98, .30, marks.text('JET INTAKE', 50), red, N, .85)
        c = on_side(1.22, -.24, .26, dg, red, T, .85); c = on_side(1.22, -.33, .20, marks.text('GUN', 50), red, T, .85)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((1.22, -.18), (1.95, -.54), (4.1, -.54), (4.95, -.21), (5.78, .76), (7.4, .31), (11.4, -.04)): c = on_side(q, zz, .13, sv, ink, T, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc, sc in ((1.4, 9.05), (4.0, 9.0), (6.8, 8.85), (4.0, 9.6), (6.7, 9.4)): c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .34, .5 + (s - sc) / .058, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 1.5 * e) / .34, .5 + (s - 15.75) / .058, .6)
        walk = self.wing & self.up & ~self.flap & (np.abs(ax - 2.10) < .012) & (self.c > .12) & ((s / .12) % 1 < .6); c = np.where(walk[:, None], c * .55, c)
        tip = self.wing & (ax > 8.42) & (self.c > .12) & (self.c < .24)
        c = np.where((tip & (x < 0))[:, None], col('c81e1e')[None], c)
        return np.where((tip & (x > 0))[:, None], col('17a34a')[None], c)


def skin(J, name):
    n = len(J.x); solid = lambda h: np.tile(col(h), (n, 1))
    if name != 'grey': raise SystemExit('only the usual grey so far')
    belly = step(.15, .5, -J.nz) * ~J.fin
    a, b = J.blobs((.50, .60), sh=3, k=.62); d = J.blobs((.40,), sh=17)[0]
    c = mix(solid('858e97'), col('5f6974'), a); c = mix(c, col('4d5763'), b * .9); c = mix(c, col('929aa2'), (1 - d) * .8)
    c = mix(c, col('858d95'), belly * .85); c = mix(c, col('656c74'), (J.fus & (J.s < NOSE)) * .9)
    return J.shade(J.finish(J.signs(c.astype(np.float32), '2b323b', 'c9d0d6')))


def detail():
    D = Sheet('Detail'); n = len(D.x)
    base = {1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '565d64', 7: '76835f', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16110e', 12: '5c5650', 13: '6a6e72', 14: 'b9bdc0', 15: 'fff4d8', 16: '8a7f5e', 17: '596052', 18: 'c9a227'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2)
    gun, fan = D.of('Gun'), D.of('Fan')
    c[gun & (D.pm == 3)] = col('4a4c50'); c[gun & (D.pm == 12)] = col('5a5c5f'); c[fan & (D.pm == 3)] = col('70757b')
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    c = mix(c, col('121213'), gun * (1 - step(.03, .30, D.s + .1 * (f - .5))) * .75); c = mix(c, col('6b5848'), gun * np.exp(-((D.s - .26) / .07)**2) * .35)
    # hub of the fan: metal with a white spiral, so that the turning can be seen
    ax = np.abs(D.x) - geo.EX; q = np.hypot(ax, D.z - geo.EZ(geo.FANS)); hub = fan & (D.pm == 12); a = np.arctan2(D.z - geo.EZ(geo.FANS), ax)
    c = np.where(hub[:, None], col('5a6067')[None] * (1 + .2 * (f - .5))[:, None], c)
    d = np.abs((a / (2 * math.pi) - q / .19) % 1 - .5); c = mix(c, col('e4e6e6'), hub * (1 - step(.05, .075, d)) * (q > .02) * (q < .165))
    c = c * (1 - .35 * step(.45, .60, q) * fan)[:, None]
    # rockets: coloured bands
    for i in range(1, 7):
        r = D.of(f'Rocket{i}'); L, s0 = (2.95, 6.62) if i < 5 else (2.49, 6.80); u = (D.s - s0) / L; w = r & (D.pm == 2)
        if i > 4: c = np.where(w[:, None], col('c3c8c8')[None] * (1 + .2 * (f - .5) + .18 * (st - .5))[:, None], c)
        for u0, u1, h in (((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')) if i < 5 else ((.24, .265, 'b08a1e'), (.70, .725, '6b4a2a'))): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in ((.055, .17, .30, .52, .84) if i < 5 else (.11, .17, .36, .60, .82, .93)): c = c * (1 - .45 * (1 - step(.0010, .0026, np.abs(u - u0))) * w)[:, None]
    bm = D.of('Bomb') & (D.pm == 17); c = mix(c, col('6d7466'), bm * step(.45, .65, st) * .5); c = mix(c, col('8b8f8a'), bm * D.edge * .5)
    sc = D.pm == 10; g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(np.abs(D.x) - .17, D.z - .72) - .045) < .005) * 1.)
    ck = D.pm == 6; bx = (np.abs((D.s * 22) % 1 - .5) < .2) & (np.abs((D.x * 30) % 1 - .5) < .22) & (D.nz > .7) & (np.abs(D.x) > .2)
    c = mix(c, col('a9afb4'), ck * bx * (H[(np.floor(D.s * 22).astype(int) * 31 + np.floor(D.x * 30).astype(int) * 17) & 65535] > .45) * .75)
    ty = D.pm == 4; c = mix(c, col('4a4640'), ty * step(.5, .7, f) * .3)
    c = mix(c, col('3a3632'), np.isin(D.pm, (2, 3, 14)) * D.of('Gear') * step(.5, .72, st) * .45)
    c = c * (1 + .25 * D.edge * np.isin(D.pm, (2, 3, 6, 5, 14)))[:, None]
    lamp = D.pm == 15; ao = np.where(fan | gun, np.maximum(D.ao, .55), D.ao)
    c2 = c * (.38 + .62 * np.clip(ao, 0, 1)**.85)[:, None]; c2[lamp] = c[lamp]
    D.save(c2, f'{OUT}/detail.png')
    rough = {1: .6, 2: .42, 3: .32, 4: .88, 5: .62, 6: .6, 7: .9, 8: .28, 9: .08, 10: .15, 11: .85, 12: .40, 13: .38, 14: .35, 15: .12, 16: .85, 17: .62, 18: .55}
    q = np.full(n, .5, np.float32)
    for k, v in rough.items(): q[D.pm == k] = v
    D.save(np.clip(q + .28 * (st - .5) + .22 * (f - .5), .05, .95).astype(np.float32), f'{OUT}/detail_rough.png')
    dirty = np.isin(D.pm, (3, 14)) * step(.5, .72, st) * .5
    D.save(np.clip(np.isin(D.pm, (3, 12, 13, 14)) * (1 - dirty), 0, 1).astype(np.float32), f'{OUT}/detail_metal.png')
    tread = (np.abs((np.abs(D.x) * 34) % 1 - .5) < .10) & ty & (np.abs(D.nx) < .5)
    h = .0010 * (f - .5) + .0004 * (D.fbm(30, 2, 9) - .5) - .004 * tread + (D.pm == 7) * .010 * (D.fbm(9, 3, 77) - .5)
    D.relief(h, f'{OUT}/detail_normal.png')


if __name__ == '__main__':
    names = sys.argv[2:]
    if 'detail' in names: detail(); names.remove('detail')
    if names:
        J = Jet()
        if 'surface' in names: J.surface(); names.remove('surface')
        for k in names: J.save(skin(J, k), f'{OUT}/skin_{k}.png'); print(k, flush=True)
