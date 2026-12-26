"""Paints the MiG-29.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the MiG-29, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]
EX, EZ, ES = geo.EX, geo.EZ, geo.ES
NOSE = p18.NOSE = 1.74
FR = (1.74, 2.22, 2.62, 3.36, 4.66, 5.86, 6.75, 7.42, 8.20, 9.30, 10.3, 11.2, 12.1, 13.03)
RIBS = (2.45, 3.24, 4.12)
BAND = 13.05          # from here to the petals the engine has a skirt of bare burnt metal


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body, wings = self.of('Body'), self.of('Wings')
        self.stab, self.flap, self.rud, self.tank, self.door = self.of('Stab'), self.of('Flaperon', 'Aileron'), self.of('Rudder'), np.zeros(len(x), bool), self.of('Door')
        sn, cs = math.sin(geo.CANT), math.cos(geo.CANT)
        self.h = (ax - geo.FX) * sn + (z - geo.FZ) * cs             # height along the slanted fin
        t = (ax - geo.FX) * cs - (z - geo.FZ) * sn
        self.fin = self.rud | (body & (np.abs(t) < .085) & (self.h > .13) & (s > 8.3))
        wz = geo.WZ(ax)
        self.pyl = wings & (ax > 2.2) & (ax < 4.4) & ((z < wz - .10) | ((np.abs(self.nx) > .75) & (z < wz - .03)))
        self.wing = self.flap | (wings & ~self.pyl)
        self.ventral = np.zeros(len(x), bool)
        self.fus = body & ~self.fin
        self.eng = self.fus & (s > 5.45) & (z < -.13) & (ax > .30) & (ax < 1.42)          # the boxes of the engines
        self.burn = self.fus & (s > BAND) & (np.hypot(ax - EX, z - EZ) < .555) & (np.hypot(ax - EX, z - EZ) > .47)
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.lines()

    def lines(self):
        x, s, z, ax, h = self.x, self.s, self.z, self.ax, self.h
        L = np.zeros(len(x), np.float32); E = L.copy(); R = L.copy()
        w = .0066; self.D = L.copy(); self.C = L.copy(); self.grille = L.copy()
        def add(d, m, k=1.0, rivets=None):
            nonlocal L, E, R
            a = np.abs(d)
            L = np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k)
            E = np.maximum(E, (1 - step(w * .6, w * 1.8, np.abs(d - w * 2.2))) * m * k)
            self.D = np.maximum(self.D, np.exp(-a / .038) * m * k)
            if rivets is not None:
                q = np.minimum(np.hypot(a - .034, ((rivets / .050) % 1 - .5) * .050), 9)
                R = np.maximum(R, (1 - step(.0042, .0088, q)) * m)
        def rect(a, b, a0, a1, b0, b1, m, k=.95, screws=True):
            r = .03; qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
            near = m & (np.abs(d) < .08)
            add(np.where(near, d, 9), near, k)
            if not screws: return
            along = np.where(qx > qy, b, a)
            q = np.hypot(d + .024, ((along / .06) % 1 - .5) * .06)
            self.C = np.maximum(self.C, (1 - step(.0055, .010, q)) * near)
        def grille(a, b, a0, a1, b0, b1, m, n):
            """slots for the air"""
            t = (a - a0) / (a1 - a0); q = m & (t > 0) & (t < 1) & (b > b0) & (b < b1)
            self.grille = np.maximum(self.grille, q * step(.12, .30, np.abs((t * n) % 1 - .5)) * 1.)
            rect(a, b, a0 - .05, a1 + .05, b0 - .05, b1 + .05, m)
        F = self.fus & ~self.burn; along = np.abs(self.ny) < .85
        girth = np.where(self.side, z, x)
        S, U, B = F & self.side, F & self.up, F & self.down
        X = S & self.eng; N = S & ~self.eng & (ax < .66)
        w_ = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        glass = (s > 3.1) & (s < 5.46) & (ax < w_ + .06) & (z > .75)
        for q in FR: add(s - q, F & along & ~glass, 1, girth)
        # nose and the sides of the cockpit
        add(z - .16 - .02 * (s - 2), N & (s > NOSE) & (s < 6.0), 1, s)
        add(z - .56, N & (s > 2.62) & (s < 8.2), 1, s)
        add(ax - .24, B & (s > NOSE) & (s < 13.0) & (z < -.2) & (ax < .4), 1, s)
        # spine, wide body, backs of the engines
        spine = U & (s > 6.0) & (z > .1) & (ax < .45)
        add(ax - .20, spine, 1, s)
        add(ax - np.interp(s, (5.4, 7.4, 9.3, 11.1, 13.6), (.66, .60, .47, .39, .33)), U & (s > 4.7) & (s < 13.5), 1, s)
        xe = np.interp(s, [q[0] for q in geo.BODY], [q[5] for q in geo.BODY])
        for m in (U, B): add(ax - xe + .11, m & (s > 3.4) & (s < 7.6) & (ax > .5), .95, s)
        add(ax - 1.02, U & (s > 5.4) & (s < 8.4), 1, s); add(ax - .84, U & (s > 8.4) & (s < 13.0), 1, s); add(ax - 1.28, U & (s > 7.6) & (s < 13.6), 1, s)
        # engine boxes
        add(z + .30, X & (s < 13.0) & (ax > .84), 1, s); add(z + .74, X & (s > 6.9) & (s < 13.0), 1, s)
        add(ax - .62, B & self.eng & (s > 6.7), 1, s); add(ax - 1.08, B & self.eng & (s > 6.7), 1, s)
        # wing
        W = self.wing & (np.abs(self.nz) > .5); le = self.LE(ax); ch = (s - le) / (geo.TE(ax) - le)
        add((s - le - .46 + .03 * (ax - 1.7)) * .75, W & (ax > 1.68) & (ax < 4.87), 1, ax)       # slats
        for q in (2.55, 3.7): add(ax - q, W & (s < le + .45), .8)
        add((ch - .44) * 2.6, W & ~self.flap & (ax > 1.7) & (ax < 4.85), .85, ax)
        for q in RIBS: add(ax - q, W & ~self.flap & (s > le + .44), 1, s)
        add((ch - .60) * 2.6, W & ~self.flap & (ax > 1.7) & (ax < 4.85), .6)
        add(ax - 4.88, W, .95, s); add(s - le - .20 - .30 * (ax - 4.9), W & (ax > 4.88), .7)
        for q in (2.55, 4.2): add(ax - q, self.flap & W, .8, s)
        T = self.stab; sl, sb = geo.STAB
        add((s - sl(ax) - .36) * .62, T & (ax < 3.6), .9, ax); add(ax - 2.35, T & (s > sl(ax) + .36), .8, s); add(ax - 3.05, T & (s > sl(ax) + .36), .8, s); add((s - sb(ax) + .55), T & (ax < 3.6), .7, ax); add(ax - 3.62, T, .8, s)
        # fins: dark cap of the aerial, ribs, the fence in front
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin & (s > 11.0)
        add((s - fl - .34) * .7, V & (h < geo.TIP) & (h > .55), .9, h)
        add(h - geo.TIP, V, 1, s)
        for q in (.44, .86, 1.27, 1.68): add(h - q, V & (s > fl + .34) & ~self.rud, .9, s)
        add((s - fl - (geo.RH(h) - fl) * .55) * .8, V & ~self.rud & (h < 1.68) & (h > .44), .7, h); add(h - 1.06, self.rud, .8, s)
        for q in (8.9, 9.45, 10.0, 10.55): add(s - q, self.fin & (s < 11), .8)
        # hatches: nose, sides, spine, wide body, engines, belly, wing
        for a0, a1, b0, b1 in ((1.86, 2.12, -.02, .30), (2.74, 3.22, -.16, .08), (3.55, 4.10, .62, .78), (4.8, 5.3, .22, .48), (4.8, 5.2, .62, .82), (6.1, 6.5, .62, .86), (6.95, 7.3, .30, .50), (7.6, 8.0, .24, .46)):
            rect(s, z, a0, a1, b0, b1, N)
        for a0, a1, b0, b1 in ((6.90, 7.30, -.66, -.38), (7.60, 8.02, -.94, -.78), (9.5, 9.9, -.62, -.36), (10.1, 10.24, -.6, -.4), (10.45, 11.0, -.62, -.34), (11.4, 11.9, -.66, -.44), (12.3, 12.8, -.66, -.42)):
            rect(s, z, a0, a1, b0, b1, X & (ax > .84))
        for a0, a1 in ((6.45, 6.68), (7.55, 7.95), (8.4, 8.95), (9.6, 10.1), (10.5, 11.0)): rect(s, x, a0, a1, -.13, .13, spine)
        for a0, a1, b0, b1 in ((4.75, 5.15, .74, .98), (7.65, 8.1, .70, .96), (8.5, 9.1, .56, .78), (8.5, 9.1, .92, 1.2), (9.5, 10.1, .92, 1.22), (10.45, 11.05, .54, .78), (11.35, 11.5, .5, .75), (11.35, 11.95, .98, 1.22), (12.25, 12.85, .55, .78), (12.25, 12.85, .90, 1.2)):
            rect(s, ax, a0, a1, b0, b1, U)
        rect(s, x, 13.12, 14.22, -.21, .21, F & (ax < .3), 1); add(z + .02, S & (s > 13.0) & (ax < .3), 1)      # air brake above and below
        for a0, a1, b0, b1 in ((6.95, 7.35, .68, 1.02), (7.6, 8.1, .68, 1.02), (9.5, 10.2, .66, 1.04), (10.5, 11.1, .66, 1.04), (11.4, 12.0, .66, 1.04), (12.25, 12.9, .66, 1.04), (7.6, 8.1, .04, .20), (9.5, 10.0, .04, .20), (11.4, 11.9, .04, .20)):
            rect(s, ax, a0, a1, b0, b1, B)
        for a0, a1, b0, b1 in ((2.75, 3.25, -.15, .15), (3.6, 4.2, .04, .20)): rect(s, x, a0, a1, b0, b1, B)
        for q in (1.75, 2.6, 3.4): rect(s, ax, geo.LE(q + .35) + .62, geo.LE(q + .35) + .88, q + .18, q + .56, W & ~self.flap)
        grille(s, ax, 6.02, 7.26, .80, 1.30, U, 6)                                      # shutters above the intakes: the engine breathes here on the ground
        grille(s, z, 4.10, 4.50, .10, .18, F & (x < -.4) & (s < 4.6), 5)                 # gas of the gun
        rect(s, x, 4.62, 6.80, -.21, .21, B, 1); add(x, B & (s > 4.62) & (s < 6.80) & (ax < .3), 1)
        rect(s, ax, 8.50, 10.05, 1.37, 1.72, (self.wing | self.fus) & self.down, 1)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(ax, (.22, .50, .84, 1.28)) * 31 + np.digitize(z, (-.74, -.30, .16, .56)) * 101 * self.fus) * ~self.wing + np.digitize(h, (.44, .86, 1.27, 1.68, geo.TIP)) * 101 * self.fin \
            + (np.digitize(ax, RIBS) * 13 + np.digitize(ch, (.12, .44, .60)) * 57) * self.wing + self.ob * 977 + (x > 0) * 5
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
        # soot of the gun (left root), of the engines, oil below
        gun = self.fus & (x < -.3)
        c = mix(c, col('24262a'), .55 * np.exp(-((z - .24) / .09)**2) * step(3.62, 3.76, s) * (1 - step(4.0, 6.0, s)) * gun * (.7 + .6 * self.streak))
        c = mix(c, col('3a3835'), .55 * step(11.9, 13.1, s + .8 * (self.streak - .5)) * self.fus)
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(7.5, 10, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        c = mix(c, col('2f2d2b'), .40 * wear * step(6.1, 6.4, s) * (1 - step(6.9, 8.6, s)) * np.exp(-((ax - 1.05) / .30)**4) * (.4 + self.streak) * (self.up & self.fus) * (s > 6.0))      # dirt behind the shutters
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .5) * (ax < 1.9) * (s > 5.2) * (s < 11) * (self.fus | self.wing))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col('1a1c1f'), self.grille * .88)
        c = mix(c, col(metal), wear * .75 * self.chips())
        c = c * (1 + .10 * self.edge)[:, None]
        # the skirt of the engine: bare metal, blue and brown from the heat, with rings around it
        b = self.burn; t = (s - BAND) / (ES - BAND)
        q = mix(np.tile(col('5d5a57'), (len(x), 1)), col('6b5a4c'), .8 * np.exp(-((t - .35) / .16)**2)); q = mix(q, col('4d5060'), .7 * np.exp(-((t - .66) / .10)**2)); q = mix(q, col('3a3634'), step(.75, 1, t))
        q = q * (1 + .45 * (self.streak - .5) + .25 * (self.fine - .5))[:, None] * (1 - .55 * self.rings())[:, None]
        return np.where(b[:, None], q, c)

    def rings(self):
        return np.max([1 - step(.005, .016, np.abs(self.s - q)) for q in (BAND + .012, 13.17, 13.29, 13.41, 13.53)], 0) * self.burn

    def surface(self):
        out = ~self.intake; ch = self.chips() * ~self.burn
        h = -.0034 * self.L - .0008 * self.R - .0012 * self.C - .006 * self.grille - .006 * self.rings()
        h = h + out * (.0050 * (self.fbm(1.9, 2, 61) - .5) * self.fus + .0030 * (self.fbm(2.6, 2, 71) - .5))
        h = h + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L) - .0009 * ch
        self.relief(h, f'{OUT}/paint_normal.png')
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L + .2 * self.grille
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .14 * step(12.2, 13.1, self.s) * self.fus
        q = np.where(self.steel, .38, q); q = q * (1 - ch) + .34 * ch
        q = np.where(self.burn, .40 + .25 * (self.streak - .5) + .2 * (self.fine - .5), q)
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel | self.burn, .9, ch * .9), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1); s = self.s
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(6.1, 7.7, s - 1.0 * np.clip(-self.z - .2, 0, .9))
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c)
        w = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        deck = self.fus & (s > 3.20) & (s < geo.C1 - .01) & (self.ax < w - .030) & (self.nz > .1) & (self.z > .6) & (self.z < 1.06)
        # black field against the sun in front of the windscreen
        front = self.fus & (s > 2.66) & (s < 3.30) & (self.z > .7)
        c = mix(c, col('24272b'), front * .80 * (1 - step(-.008, .008, self.ax - .16 - .10 * (s - 2.66))))
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='129', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0, up=None):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - ((z if up is None else up) - zc) / hh, k)
        F = self.fin & (s > 11.0); n = marks.text(number, 120)
        keep, self.fine = self.fine, self.fine * .75          # the numbers are fresh paint: they must be easy to read
        c = on_side(13.02, 1.30, .74, n, ink, F, big, h)
        c = on_side(2.92, .36, .56, n, ink, self.fus & (np.abs(self.nx) > .3) & (ax < .6) & (s > 2.4) & (s < 3.35), 1)
        self.fine = keep
        c = on_side(12.95, .64, .46, marks.text('SF ' + number, 70), ink, F, big, h)
        lo, hi = 2.04, 2.28; q = marks.checks(12, 3, 24); fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        c = np.where((F & (h > geo.TIP))[:, None], col('4a5057')[None], c)       # cap of the aerial
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        c = on_wing(-3.95, 10.62, 1.30, self.wing & self.up & ~self.flap, 1)
        c = on_wing(4.72, 11.10, .90, self.wing & self.down & ~self.flap, -1)
        T = self.fus & self.side; N = T & (ax < .66) & ~self.eng; X = T & self.eng & (ax > .84)
        c = on_side(8.55, -.55, .78, r, ink, X & (s < 9.2), big)
        for sc, zc, a, b, m in ((2.42, .34, .24, .05, N), (6.88, .56, .05, .30, N), (12.0, -.40, .36, .05, X)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 13.95) < .17) & (np.abs(h - 1.86) < .028); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        for sc, zc, w in ((3.72, .50, .12), (5.55, .70, .11)): c = on_side(sc, zc, w, t, red, N, .85)
        c = on_side(12.7, -.30, .13, t, red, X, .85)
        c = on_side(7.45, -.36, .32, marks.text('DANGER', 60), red, X, .85); c = on_side(7.45, -.47, .28, marks.text('AIR INTAKE', 50), red, X, .85)
        c = on_side(4.35, .52, .28, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((1.99, -.07), (2.98, -.20 + .02), (5.05, .18), (7.12, .26), (7.8, .20)): c = on_side(q, zz, .13, sv, ink, N, .55)
        for q, zz in ((7.8, -.74), (9.7, -.67), (10.7, -.67), (12.55, -.70)): c = on_side(q, zz, .13, sv, ink, X, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (2.2, 3.3, 4.4):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .34, .5 + (s - geo.HINGE(xc) + .12) / .056, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 2.5 * e) / .32, .5 + (s - 15.05) / .053, .6)
        # lamps on the wing tips
        tip = self.of('Wings') & (ax > geo.SPAN - .008) & (s > 11.62) & (s < 12.0)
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
    noz = D.of('Nozzle'); a = np.arctan2(D.z - EZ, np.abs(D.x) - EX); D.s = np.where(noz, 13.0 + (D.s - ES) / .83, D.s)      # as on the F-16
    m = noz & (D.pm == 12); t = np.clip((D.s - 13.1) / 1.2, 0, 1)
    heat = mix(mix(np.tile(col('77736e'), (n, 1)), col('5a5048'), step(.25, .6, t)), col('453d3a'), step(.6, 1, t))
    heat = mix(heat, col('6a5a68'), .35 * np.exp(-((t - .52) / .10)**2)); heat = mix(heat, col('8a6a48'), .35 * np.exp(-((t - .34) / .07)**2))
    c[m] = heat[m]
    pet = np.abs(((a / (2 * math.pi) * 16) - .03 + .5) % 1 - .5)
    c = c * (1 - .55 * (1 - step(.012, .035, pet)) * (m & (D.s > 13.13)))[:, None]
    for q in (13.12, 13.43, 13.86): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(D.s - q))) * m)[:, None]
    c = c * (1 + .5 * (st - .5) * m)[:, None]
    # inside: soot with a warm glow deep in the engine
    ins = noz & (D.pm == 11); c = mix(c, col('3a332e'), ins * step(13.6, 14.3, D.s) * .8); c = c * (1 - .4 * (1 - step(.01, .04, pet)) * ins)[:, None]
    c = mix(c, col('ff8a2a'), ins * (1 - step(13.06, 13.24, D.s)) * .75)
    # rockets: coloured bands
    for i in range(1, 7):
        _, s0, _, L, _, kind = geo.ROCKETS[(i - 1) // 2]; q = D.of(f'Rocket{i}')
        u = (D.s - s0) / L; w = q & (D.pm == 2)
        for u0, u1, h in {'heat': ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')), 'radar': ((.30, .311, 'b08a1e'), (.62, .632, '6b4a2a'))}[kind]: c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in {'heat': (.069, .16, .27, .40, .62, .76, .93), 'radar': (.153, .27, .37, .55, .70, .81, .90)}[kind]: c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind != 'heat': c = mix(c, col('c4c6bd'), (q & (D.pm == 13)) * .8)
    # screens
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(np.abs(D.x) - .17, D.z - .735) - .045) < .005) * 1.)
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
    metal = (np.isin(D.pm, (3, 12, 14)) | (D.pm == 13) & D.of('Rocket1', 'Rocket2', 'Rocket3', 'Rocket4')).astype(np.float32)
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
        for k in names: J.save(p18.skin(J, k), f'{OUT}/skin_{k}.png'); print(k, flush=True)
