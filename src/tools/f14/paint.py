"""Paints the F-14.   python3 paint.py <out dir> <surface|detail|grey ...>   needs maps_*.npz from bake.py
Brushes come from the F-16, colours of the skins from the F/A-18; here is what lies in another place on this jet."""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
sys.path.insert(1, os.path.join(HERE, '..', 'f16'))
_q = importlib.util.spec_from_file_location('paint18', os.path.join(HERE, '..', 'fa18', 'paint.py')); p18 = importlib.util.module_from_spec(_q); sys.modules['paint18'] = p18; _q.loader.exec_module(p18)
import marks, geo          # geo is the one of the F-14, also inside paint18
p16 = p18.p16
Sheet, col, mix, step, H = p16.Sheet, p16.col, p16.mix, p16.step, p16.H
OUT = sys.argv[1]
EX, EZ = geo.EX, geo.EZ
NOSE = p18.NOSE = 1.69
FR = (1.69, 2.32, 2.95, 3.55, 4.70, 5.75, 6.70, 7.55, 8.45, 9.35, 10.3, 11.3, 12.3, 13.3, 14.3, 15.3, 16.0)
RIBS = (4.30, 5.50, 6.75, 7.95)
# Joints, hatches and signs of the fuselage are written in the length of the first draft of the jet; these pairs (real, first draft)
# move them to the right place. self.s0 is always the real length.
FRONT = ((0, 0), (2.48, 3.35), (8.2, 9.07))
BACK = ((5.7, 7.0), (8.2, 8.99), (10.23, 10.6), (16.3, 16.55), (18.0, 17.75))


class Jet(p18.Jet):
    LE = staticmethod(geo.LE)

    def __init__(self):
        Sheet.__init__(self, 'Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x); self.s0 = s
        body = self.of('Body')
        self.stab, self.flap, self.rud, self.tank, self.door = self.of('Stab'), self.of('Flaperon'), self.of('Rudder'), np.zeros(len(x), bool), self.of('Door')
        sn, cs = math.sin(geo.CANT), math.cos(geo.CANT)
        self.h = (ax - geo.FX) * sn + (z - geo.FZ) * cs             # height along the slanted fin
        t = (ax - geo.FX) * cs - (z - geo.FZ) * sn
        self.fin = self.rud | (body & (np.abs(t) < .085) & (self.h > .16) & (s > 14.2) & (np.abs(self.nx) > .4))
        self.pyl = body & (s > 7.9) & (s < 10.65) & (ax > 2.5) & (((np.abs(self.nx) > .75) & (z < -.12)) | (z < -.30))
        self.wing = self.flap | self.of('Wing')
        self.ventral = body & (z < -1.18) & (s > 12.95) & (s < 16.0) & (ax > 1.55) & (np.abs(self.nx) > .8)
        self.fus = body & ~self.fin & ~self.pyl & ~self.ventral
        self.eng = self.fus & (s > 5.7) & (z < -.10) & (ax > .72) & (ax < 2.2)          # the boxes of the engines
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        old = np.where((s < 8.2) & (ax < .715), np.interp(s, *zip(*FRONT)), np.interp(s, *zip(*BACK)))
        self.s = np.where(self.fus | self.pyl | self.ventral, old, s).astype(np.float32)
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
        F = self.fus; along = np.abs(self.ny) < .85
        girth = np.where(self.side, z, x)
        S, U, B = F & self.side, F & self.up, F & self.down
        nose = s < 7.0; N, X = S & ~self.eng, S & self.eng
        glass = (s > 3.3) & (s < 7.75) & (z > .40) & (ax < .62)
        for q in FR: add(s - q, F & along & ~glass & ((q > 6.9) | (ax < .75)), 1, girth)
        # front fuselage
        add(z + .22 - .05 * (s - 2.3), N & (s > NOSE) & (s < 8.0) & (ax < .72), 1, s)
        add(z + .62, N & (s > NOSE) & (s < 9.0) & (ax < .72), 1, s)
        add(ax - .30, B & (s > NOSE) & (s < 10.5) & (z < -.4) & (ax < .6), 1, s)
        # back: middle, glove, engines
        add(ax - .36 + .010 * (s - 8), U & (s > 8.1) & (s < 17.6), 1, s)
        add(ax - .76, U & (s > 7.05) & (s < 16.5) & (z > -.1), 1, s)
        add(ax - 1.42, U & (s > 7.05) & (s < 13.4), 1, s)
        add(ax - 1.98, U & (s > 7.4) & (s < 13.0), 1, s)
        s0 = self.s0; gl = (ax - (1.8 + (s0 - 6.14) / 2.475)) * .927
        for up in (U, B): add(gl + .17, up & (s0 > 6.25) & (s0 < 9.6) & (ax > 1.4), .95, s)
        add(s - 10.95 - .55 * (ax - 2.0), U & (ax > 1.98) & (ax < 3.3), .9, ax)
        add(np.hypot(ax - geo.PX, s0 - geo.PS) - .30, (U | B) & (ax > 2.2), .8)       # cover of the pivot
        # engine boxes
        add(z + .34, X & (s < 16.5), 1, s); add(z + .86, X & (s > 7.9) & (s < 16.5), 1, s)
        add(ax - 1.12, B & self.eng & (s > 8.3), 1, s); add(ax - 1.68, B & self.eng & (s > 8.3), 1, s)
        # wing
        W = self.wing & (np.abs(self.nz) > .5); le = self.LE(ax); ch = (s - le) / (geo.TE(ax) - le)
        add(s - le - .30 + .018 * (ax - 3), W & (ax > 3.1) & (ax < 9.45), 1, ax)       # slat
        add(ch - .46, W & ~self.flap & (ax > 3.2) & (ax < 9.3), .8 / 1, None)
        sp = W & self.up & ~self.flap
        add((ch - .60) * 2.4, sp & (ax > 3.6) & (ax < 8.95), .9, ax)                    # plates that stand up in a turn
        for q in (3.6, 4.95, 6.28, 7.62, 8.95): add(ax - q, sp & (ch > .60), .9)
        for q in RIBS: add(ax - q, W & ~self.flap & (ch < .60) & (s > le + .28), 1, s)
        for q in (5.35, 7.2): add(ax - q, self.flap & W, .8, s)
        add(ax - 9.35, W, .9, s)
        T = self.stab
        sl = 13.75 + 1.235 * (ax - 2.05)
        add((s - sl - .42) * .63, T, .9, ax); add(ax - 2.75, T & (s > sl + .42), .8, s); add(ax - 3.6, T & (s > sl + .42), .8, s); add((s - 16.45 - .60 * (ax - 2.05)), T, .7, ax)
        fl, ft = geo.FLE(h), geo.FTE(h); V = self.fin
        add((s - fl - .36) * .7, V & (h < 2.05), .9, h)
        for q in (.26, .80, 1.34, 1.88): add(h - q, V & (s > fl + .36) & ~self.rud, .9, s)
        add((s - fl - (ft - fl) * .47) * .8, V & ~self.rud & (h < 1.88), .7, h); add(h - 1.06, self.rud, .8, s)
        add(s0 - 14.1, self.ventral, .8, z)
        # hatches: nose, engines, back, belly, wing
        for a0, a1, b0, b1 in ((2.45, 2.85, -.18, .06), (3.05, 3.45, -.55, -.26), (3.7, 4.4, -.52, -.28), (4.9, 5.55, -.02, .22), (4.9, 5.5, -.56, -.30), (5.95, 6.5, -.50, -.22), (5.9, 6.55, .02, .24), (4.4, 5.0, -.80, -.66)):
            rect(s, z, a0, a1, b0, b1, N & (ax < .72))
        for a0, a1, b0, b1 in ((8.9, 9.25, -.78, -.42), (9.55, 10.15, -.78, -.44), (10.5, 10.95, -1.12, -.94), (13.0, 13.25, -.8, -.42), (13.45, 14.1, -.80, -.40), (14.5, 15.1, -.80, -.66), (15.5, 15.9, -.80, -.66)):
            rect(s, z, a0, a1, b0, b1, X)
        for a0, a1, b0, b1 in ((8.6, 8.95, 1.52, 1.88), (9.75, 10.2, 1.10, 1.34), (10.45, 11.1, 1.50, 1.88), (11.5, 12.1, .84, 1.30), (11.5, 12.1, 1.5, 1.9), (13.5, 14.1, .84, 1.26), (14.5, 15.1, .84, 1.2), (12.5, 13.1, .42, .70), (9.6, 10.1, .42, .70), (14.5, 15.1, .10, .30)):
            rect(s, ax, a0, a1, b0, b1, U)
        rect(s, ax, 15.75, 17.35, -.30, .52, U)                                        # air brake above and below
        rect(s, ax, 15.75, 17.35, .10, .52, B & (ax < .7))
        rect(s, x, 2.6, 3.9, .28, .54, F & (z < -.02) & (z > -.52) & (x > 0) & ~self.down)
        for a0, a1, b0, b1 in ((8.6, 9.2, 1.2, 1.6), (9.7, 10.2, 1.2, 1.6), (13.4, 14.1, 1.15, 1.65), (14.5, 15.15, 1.15, 1.65), (15.5, 15.95, 1.15, 1.65), (11.5, 12.1, .1, .28)):
            rect(s, ax, a0, a1, b0, b1, B)
        for a0, a1, b0, b1 in ((2.45, 2.8, -.2, .2), (3.95, 4.5, .05, .26)): rect(s, x, a0, a1, b0, b1, B)
        for q in RIBS + (3.45,): rect(s, ax, geo.LE(q + .5) + .55, geo.LE(q + .5) + .85, q + .3, q + .72, W & ~self.flap)
        grille(s, ax, 7.45, 8.30, 1.06, 1.36, U, 11)                                    # slots above the intake
        grille(s, z, 3.40, 3.72, -.76, -.66, S & (x < 0) & (s < 4), 5); grille(s, z, 3.82, 4.14, -.76, -.66, S & (x < 0) & (s < 4), 5)      # gas of the gun
        rect(s, x, 5.52, 7.12, -.23, .23, B, 1); add(x, B & (s > 5.52) & (s < 7.12) & (ax < .6), 1)
        rect(s0, z, 10.8, 12.45, -1.16, -.20, X, 1)
        self.L, self.E, self.R = L, E, R
        q = (np.digitize(s, FR) * 7 + np.digitize(ax, (.34, .76, 1.42, 1.98)) * 31 + np.digitize(z, (-.86, -.62, -.34, -.1)) * 101 * (self.fus | self.pyl)) * ~self.wing + np.digitize(h, (.26, .80, 1.34, 1.88)) * 101 * self.fin \
            + (np.digitize(ax, RIBS) * 13 + np.digitize(ch, (.12, .46, .60)) * 57) * self.wing + self.ob * 977 + (x > 0) * 5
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
        # soot of the gun (left side of the nose), of the engines, oil below
        gun = self.fus & (x < -.3) & (s < 6)
        c = mix(c, col('24262a'), .55 * np.exp(-((z + .56) / .085)**2) * step(2.80, 2.92, s) * (1 - step(3.5, 5.6, s)) * gun * (.7 + .6 * self.streak))
        c = mix(c, col('3a3835'), .50 * step(15.5, 16.5, s + .7 * (self.streak - .5)) * self.fus)
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus) * step(8.5, 11, s))
        c = mix(c, col('2c2a28'), .22 * wear * step(.56, .76, self.streak) * (self.down & self.fus))
        hs = s - geo.HINGE(ax)
        c = mix(c, col('2c2a28'), .34 * wear * step(-.22, .03, hs) * (1 - step(.02, .75, hs)) * step(.48, .7, self.streak) * self.wing)
        # the wing rubs under the glove: a dark polished field at its root
        rub = self.wing * (1 - step(.55, 1.55, np.hypot(ax - geo.PX, (s - geo.PS) * .42)))
        c = mix(c, col('4b4f54'), .55 * wear * rub * (.5 + self.streak))
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (ax > .65) * (ax < 2.7) * (s > 7.0) * (s < 13) * self.fus)
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col('1a1c1f'), self.grille * .88)
        c = mix(c, col(metal), wear * .75 * self.chips())
        return c * (1 + .10 * self.edge)[:, None]

    def surface(self):
        out = ~self.intake; ch = self.chips()
        h = -.0034 * self.L - .0008 * self.R - .0012 * self.C - .004 * self.grille
        h = h + out * (.0050 * (self.fbm(1.9, 2, 61) - .5) * self.fus + .0030 * (self.fbm(2.6, 2, 71) - .5))
        h = h + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L) - .0009 * ch
        self.relief(h, f'{OUT}/paint_normal.png')
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L + .2 * self.grille
        q = np.where(self.fus & (self.s < NOSE), q - .06, q) + .16 * step(15.5, 16.5, self.s) * self.fus
        q = np.where(self.steel, .38, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, ch * .9), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1)
        c = c * (.50 + .50 * a**.85)[:, None]
        t = step(6.5, 8.4, self.s0 - 1.8 * np.clip(-self.z, 0, 1.2))
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where(self.steel[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        c = np.where((self.pm == 5)[:, None], col('101215')[None], c)
        s = self.s0; w = np.interp(s, [q[0] for q in geo.CANOPY], [q[1] for q in geo.CANOPY])
        deck = self.fus & (s > 2.54) & (s < 7.43) & (self.ax < w - .035) & (self.nz > .1) & (self.z > .22) & (self.z < np.interp(s, (2.53, 3.63, 6.13, 6.63, 7.43), (.42, .47, .53, .80, .88)))
        return np.clip(mix(c, col('17191c'), deck * .92), 0, 1)

    def signs(self, c, ink, light, number='114', band=None, big=.9, **_):
        x, s, z, h, ax = self.x, self.s, self.z, self.h, self.ax
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0, up=None):
            hh = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)
            return self.decal(c, img, color, where, u, .5 - ((z if up is None else up) - zc) / hh, k)
        F = self.fin; n = marks.text(number, 120)
        c = on_side(16.72, 1.30, .74, n, ink, F, big, h)
        c = on_side(15.85, .55, .48, marks.text('SF ' + number, 70), ink, F, big, h)
        lo, hi = 1.74, 2.00; q = marks.checks(12, 3, 24); fl, ft = geo.FLE(h), geo.FTE(h)
        m = F & (h > lo) & (h < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - h) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            hh = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / hh, big)
        c = on_wing(-6.1, 11.58, 1.45, self.wing & self.up & ~self.flap, 1)
        c = on_wing(6.1, 11.63, 1.25, self.wing & self.down & ~self.flap, -1)
        T = self.fus & self.side; N = T & (ax < .74) & (s < 8); X = T & self.eng
        c = on_side(5.72, -.40, .72, r, ink, N, big)
        c = on_side(3.42, -.02, .52, n, ink, N & (s < 3.9), big)
        for sc, zc, a, b, m in ((2.65, .02, .38, .055, N), (6.80, -.30, .055, .42, N), (13.6, -.18, .36, .055, X), (15.3, -.42, .36, .055, X)):      # strips that glow at night
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        m = F & (np.abs(s - 17.12) < .19) & (np.abs(h - 1.64) < .03); c = np.where(m[:, None], col('b9bd94')[None], c)
        t = marks.triangle(); red = 'b5382e'
        for sc, zc, w in ((4.30, -.12, .13), (4.62, .24, .10)): c = on_side(sc, zc, w, t, red, N, .85)
        c = on_side(15.75, -.26, .14, t, red, X, .85)
        c = on_side(6.30, -.70, .34, marks.text('DANGER', 60), red, N, .85); c = on_side(6.30, -.82, .30, marks.text('AIR INTAKE', 50), red, N, .85)
        c = on_side(8.75, -.22, .34, marks.text('DANGER', 60), red, X, .85); c = on_side(8.75, -.34 + .02, .30, marks.text('AIR INTAKE', 50), red, X, .85)
        c = on_side(4.05, .10, .30, marks.text('RESCUE', 50), 'b9a53a', N, .8)
        sv = marks.text('SERVICE', 40)
        for q, zz in ((2.65, -.24), (4.05, -.57), (5.2, -.61), (6.22, -.56 + .02)): c = on_side(q, zz, .14, sv, ink, N, .55)
        for q, zz in ((9.85, -.83), (13.78, -.60), (14.8, -.73)): c = on_side(q, zz, .14, sv, ink, X, .55)
        nz = marks.text('NO STEP', 50)
        for e in (1, -1):
            for xc in (4.3, 6.9, 8.3):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0), .5 + (x - xc * e) / .38, .5 + (s - geo.HINGE(xc) + .12) / .062, .6)
            c = self.decal(c, nz, ink, self.stab & self.up & (x * e > 0), .5 + (x - 3.2 * e) / .36, .5 + (s - 16.90) / .06, .6)
        # lamps on the wing tips
        tip = self.wing & (ax > 9.70) & (s > 12.25) & (s < 12.43)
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
    pet = np.abs(((a / (2 * math.pi) * 12) + .25) % 1 - .5)
    c = c * (1 - .55 * (1 - step(.012, .035, pet)) * (m & (D.s > 13.13)))[:, None]
    for q in (13.12, 13.43, 13.86): c = c * (1 - .5 * (1 - step(.006, .02, np.abs(D.s - q))) * m)[:, None]
    c = c * (1 + .5 * (st - .5) * m)[:, None]
    # inside: soot with a warm glow deep in the engine
    ins = noz & (D.pm == 11); c = mix(c, col('3a332e'), ins * step(13.6, 14.3, D.s) * .8); c = c * (1 - .4 * (1 - step(.01, .04, pet)) * ins)[:, None]
    c = mix(c, col('ff8a2a'), ins * (1 - step(13.06, 13.24, D.s)) * .75)
    # rockets: coloured bands
    for i in range(1, 9):
        _, s0, _, L, _, kind = geo.ROCKETS[(i - 1) // 2]; q = D.of(f'Rocket{i}')
        u = (D.s - s0) / L; w = q & (D.pm == 2)
        for u0, u1, h in {'heat': ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')), 'radar': ((.30, .311, 'b08a1e'), (.62, .632, '6b4a2a')), 'phoenix': ((.375, .387, 'b08a1e'), (.70, .712, '6b4a2a'), (.165, .19, '8d9296'))}[kind]: c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in {'heat': (.055, .17, .30, .52, .84), 'radar': (.13, .30, .42, .66, .86), 'phoenix': (.158, .25, .365, .40, .60, .69, .84, .93)}[kind]: c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if kind != 'heat': c = mix(c, col('cfd3d4' if kind == 'radar' else 'b9b5a6'), (q & (D.pm == 13)) * .75)
    # screens
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(np.abs(D.x) - .17, D.z - np.where(D.s > 4.33, .42, .335)) - .045) < .005) * 1.)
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
