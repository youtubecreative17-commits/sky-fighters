"""The usual grey of all planes on the F/A-18, painted in the same way as ../f16/paint.py.
python3 grey.py <out dir>   needs maps_Paint.npz from bake.py  ->  skin_usual.png, paint_normal.png, paint_rough.png, paint_metal.png
x, s, z in metres: s from the nose to the tail, z up."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'f16'))
import paint, marks
from paint import Sheet, col, mix, step, H, OUT


class Jet(Sheet):
    decal, blobs = paint.Jet.decal, paint.Jet.blobs

    def __init__(self):
        super().__init__('Paint')
        self.ax = np.abs(self.x); ax, s, z = self.ax, self.s, self.z
        self.fin, self.flap, self.stab, self.pyl = self.of('Fin', 'Rudder'), self.of('Flap'), self.of('Stab'), self.of('Pylon')
        self.rud = self.of('Rudder')
        self.wing = self.of('Wing', 'Flap', 'Lerx')
        self.main = self.of('Wing')
        self.engine = self.of('Engine')
        self.fus = self.of('Body', 'Spine', 'Engine')
        self.up, self.down, self.side = self.nz > .35, self.nz < -.35, np.abs(self.nx) > .45
        self.le = 6.10 + .83 * (ax - 1.38)                         # front edge of the wing
        self.fl, self.ft = 11.85 + (z - .52) * .63, 15.45           # front and back edge of the fin
        self.lines()
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.2, 4, 11), self.fbm(.55, 3, 3)
        self.streak, self.warp, self.grain = self.fbm(9, 3, 5, ks=.55), self.fbm(1.1, 4, 23), self.fbm(38, 2, 31)
        self.long = self.fbm(3.2, 4, 41, ks=.35, kz=3.2)

    def lines(self):
        x, s, z, ax = self.x, self.s, self.z, self.ax
        n = len(x); L, E, R, C, D = (np.zeros(n, np.float32) for _ in range(5))
        w = .0065
        def add(d, m, k=1.0, rivets=None):
            a = np.abs(d)
            np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k, out=L)
            np.maximum(E, (1 - step(w * .6, w * 1.8, np.abs(d - w * 2.2))) * m * k, out=E)
            np.maximum(D, np.exp(-a / .035) * m * k, out=D)
            if rivets is not None:
                q = np.minimum(np.hypot(a - .030, ((rivets / .042) % 1 - .5) * .042), 9)
                np.maximum(R, (1 - step(.0035, .0075, q)) * m, out=R)
        B = self.of('Body', 'Spine'); F = self.fus; along = np.abs(self.ny) < .85; girth = np.where(self.side, z, x)
        for q in (1.75, 3.0, 4.4, 5.6, 6.8, 8.0, 9.2, 10.4, 11.6, 12.8, 13.9): add(s - q, F & along, 1, girth)
        add(z - .12, F & self.side & (s > 1.75), 1, s); add(z + .42, F & self.side & (s > 1.75), 1, s); add(z - .55, B & self.side & (s > 5.6), .9, s)
        add(ax - .30, B & (np.abs(self.nz) > .6) & (s > 5.6), 1, s)
        add(ax - .95, F & (np.abs(self.nz) > .6) & (s > 5.6), 1, s); add(ax - 1.45, F & (np.abs(self.nz) > .6) & (s > 5.6), .9, s)
        W = self.main & (np.abs(self.nz) > .5); le = self.le
        add(s - le - .55 + .05 * ax, W & (ax < 6.5), 1, ax); add(s - 11.1, W, 1, ax); add(s - 9.9, W & (ax < 4.6), .9, ax)
        for q in (2.35, 3.2, 4.10, 4.9, 5.75): add(ax - q, W & (s > le + .55 - .05 * ax), .95 if q != 4.1 else 1, s)
        add(ax - 3.9, self.flap, .9, s); add(ax - 2.6, self.flap, .7, s)
        add(ax - 1.35, self.of('Lerx') & (s > 4.6), .8, s); add(s - 5.0, self.of('Lerx'), .8, ax)
        T = self.stab & (np.abs(self.nz) > .5); sl = 13.64 + (ax - 1.15) * .95
        add(s - sl - .30, T, .9, ax); add(ax - 2.1, T, .8, s); add(ax - 3.0, T, .8, s)
        V = self.fin & self.side
        add(s - self.fl - .36, V & (z < 3.3), .9, z); add(s - (self.fl + self.ft) * .5, V & (z < 3.1) & ~self.rud, .8, z)
        for q in (1.25, 1.95, 2.65, 3.28): add(z - q, V & (s > self.fl + .36), .9, s)
        def rect(a, b, a0, a1, b0, b1, m, k=.95):
            r = .04; qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
            near = m & (np.abs(d) < .08); add(np.where(near, d, 9), near, k)
            q = np.hypot(d + .024, (((np.where(qx > qy, b, a)) / .055) % 1 - .5) * .055)
            np.maximum(C, (1 - step(.005, .009, q)) * near, out=C)
        sd = F & self.side
        for a0, a1, b0, b1 in ((2.0, 2.7, -.22, .02), (3.3, 3.9, .22, .46), (4.6, 5.3, -.30, .0), (7.1, 7.8, -.30, .0), (9.5, 10.1, -.32, -.05), (10.7, 11.3, .2, .46), (12.0, 12.6, -.30, .0)): rect(s, z, a0, a1, b0, b1, sd)
        for a0, a1, b0, b1 in ((7.1, 7.7, .45, .80), (8.4, 9.0, 1.05, 1.35), (9.6, 10.2, .42, .78), (10.7, 11.3, 1.0, 1.35), (12.0, 12.6, .45, .8)): rect(s, ax, a0, a1, b0, b1, F & self.up)
        for a0, a1, b0, b1 in ((3.4, 4.2, .08, .30), (6.2, 6.6, .4, .75), (7.2, 7.8, 1.0, 1.35), (10.0, 10.6, .45, .8), (11.8, 12.5, 1.0, 1.35)): rect(s, ax, a0, a1, b0, b1, F & self.down)
        rect(s, ax, 7.9, 9.4, 1.0, 1.75, F & self.down, 1); rect(s, x, 3.0, 4.3, -.35, .35, F & self.down, 1)     # doors of the landing gear
        for a0, a1, b0, b1 in ((9.0, 9.5, 2.55, 2.95), (10.2, 10.8, 3.4, 3.85), (10.3, 10.8, 5.1, 5.5)): rect(s, ax, a0, a1, b0, b1, W)
        self.L, self.E, self.R, self.C, self.D = L, E, R, C, D
        q = np.digitize(s, (1.75, 3, 4.4, 5.6, 6.8, 8, 9.2, 10.4, 11.1, 11.6, 12.8, 13.9)) * 7 + np.digitize(ax, (.3, .95, 1.45, 2.35, 3.2, 4.1, 4.9, 5.75)) * 31 + np.digitize(z, (-.42, .12, .55, 1.25, 1.95, 2.65)) * 101 + self.ob * 977 + (x > 0) * 5
        self.tone = H[(q * 7919) & 65535]

    def chips(self):
        n = self.fine * .5 + self.mid * .3 + self.grain * .2
        e = self.edge * np.clip((n - .50) * 14, 0, 1)
        front = self.main & (self.s - self.le < .05) & (self.ax > 2.3)
        return np.clip(np.maximum(np.maximum(e, front * step(.52, .64, n) * .45), self.C * step(.56, .62, n) * .8), 0, 1).astype(np.float32)

    def surface(self):
        h = -.0034 * self.L - .0007 * self.R - .0011 * self.C
        h = h + .0050 * (self.fbm(1.9, 2, 61) - .5) * self.fus + .0030 * (self.fbm(2.6, 2, 71) - .5)
        h = h + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L) - .0009 * self.chips()
        self.relief(h, f'{OUT}/paint_normal.png')
        ch = self.chips()
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L
        q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(ch * .9, 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def signs(self, c, ink='2b323b', light='c9d0d6'):
        x, s, z = self.x, self.s, self.z
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            h = w * img.shape[0] / img.shape[1]; u = (s - sc) / w
            return self.decal(c, img, color, where, np.where(right, .5 + u, .5 - u), .5 - (z - zc) / h, k)
        V = self.fin & self.side
        n = marks.text('27', 120)
        c = on_side(14.05, 1.55, .62, n, ink, V & ~self.rud, .9)
        c = on_side(13.22, 1.68, .26, marks.text('SF', 80), ink, V, .9); c = on_side(13.22, 1.47, .26, marks.text('027', 80), ink, V, .9)
        lo, hi = 3.32, 3.62                                       # checked band
        m = V & (z > lo) & (z < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, marks.checks(10, 3, 24), ink, V, np.clip((s - self.fl) / (self.ft - self.fl), .001, .999), (hi - z) / (hi - lo), 1.0)
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            h = w * r.shape[0] / r.shape[1]
            return self.decal(c, r, ink, where, .5 + (x - xc) / w * flip, .5 + (s - sc) / h, .9)
        c = on_wing(4.05, 9.75, 1.3, self.main & self.up, -1); c = on_wing(-4.05, 9.75, 1.3, self.main & self.down, 1)
        T = self.fus & self.side
        c = on_side(6.05, -.16, .72, r, ink, self.engine & self.side, .9)
        for sc, zc, a, b, q in ((2.35, .16, .5, .07, T), (11.4, .30, .07, .40, T), (14.2, 2.95, .5, .07, V)):
            q = q & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2); c = np.where(q[:, None], col('b9bd94')[None], c)
        c = on_side(2.95, -.10, .36, n, ink, T & (s < 5), .9)
        t = marks.triangle()
        c = on_side(3.7, .10, .14, t, 'b5382e', T, .85); c = on_side(4.9, -.42, .34, marks.text('DANGER', 60), 'b5382e', T, .85); c = on_side(4.9, -.52, .30, marks.text('AIR INTAKE', 50), 'b5382e', T, .85)
        for q in (2.2, 7.4, 8.6, 10.9, 12.3): c = on_side(q, .07, .16, marks.text('SERVICE', 40), ink, T, .55)
        for e in (1, -1):
            for xc, sc in ((2.9, 11.0), (5.3, 11.0)):
                c = self.decal(c, marks.text('NO STEP', 50), ink, self.main & self.up & (x * e > 0), .5 - (x - xc * e) / .38, .5 + (s - sc) / .07, .6)
        tip = self.main & (self.ax > 6.56) & (s > 10.4) & (s < 10.62)
        c = np.where((tip & (x > 0))[:, None], col('c81e1e')[None], c); c = np.where((tip & (x < 0))[:, None], col('17a34a')[None], c)
        return c

    def finish(self, c, metal='8d9298'):
        x, s, z = self.x, self.s, self.z
        lum = c @ np.array([.3, .59, .11], np.float32)
        c = c * (1 + .10 * (self.tone - .5))[:, None]
        c = c * (1 + .20 * (self.mid - .5) + .16 * (self.streak - .5) + .16 * (self.long - .5) + .10 * (self.fine - .5) + .07 * (self.grain - .5))[:, None]
        c = mix(c, c * .75 + (lum * 1.12)[:, None] * .25 + .03, .55 * step(.52, .72, self.big) * (self.nz > .2))
        fresh = (H[((self.tone * 65535).astype(int) * 31 + 77) & 65535] > .93) & self.fus
        c = c * np.where(fresh, .90, 1.0).astype(np.float32)[:, None]
        c = c * (1 - self.D * (.10 + .30 * step(.40, .70, self.mid)))[:, None]
        c = mix(c, col('24262a'), .55 * np.exp(-((z - .42) / .09)**2) * step(1.0, 1.1, s) * (1 - step(1.2, 2.6, s)) * self.fus * (.7 + .6 * self.streak))      # gun in the nose
        c = mix(c, col('3a3835'), .5 * step(12.6, 14.4, s + .8 * (self.streak - .5)) * self.fus)                       # engines
        c = mix(c, col('2c2a28'), .42 * step(.54, .74, self.streak) * (self.down & self.fus))
        c = mix(c, col('2c2a28'), .34 * step(11.0, 11.3, s) * (1 - step(11.3, 12.2, s)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * step(.55, .75, self.long) * (self.fus & self.side))
        c = mix(c, c * .80, step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (self.ax > .6) * (self.ax < 2.6) * (s > 5) * (s < 11))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - .62 * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        c = mix(c, col(metal), .75 * self.chips())
        c = c * (1 + .10 * self.edge)[:, None]
        intake = self.engine & (self.ny < -.8) & (s < 5.2)          # the mouth of the intake: black in the middle
        c = mix(c, col('0b0c0e'), intake * step(.04, .14, np.minimum(np.minimum(self.ax - .13, 1.93 - self.ax), np.minimum(z + .84, .53 - z))))
        return np.clip(c * (.50 + .50 * np.clip(self.ao, 0, 1)**.85)[:, None], 0, 1)


def grey(J):
    """the fields and colours of skin 'grey' in ../f16/paint.py"""
    a, b = J.blobs((.50, .60), sh=3, k=.62); d = J.blobs((.40,), sh=17)[0]
    c = mix(np.tile(col('858e97'), (len(J.x), 1)), col('5f6974'), a); c = mix(c, col('4d5763'), b * .9); c = mix(c, col('929aa2'), (1 - d) * .8)
    c = mix(c, col('858d95'), step(.15, .5, -J.nz) * ~J.fin * .85); c = mix(c, col('656c74'), (J.fus & (J.s < 1.75)) * .9)
    return J.finish(J.signs(c.astype(np.float32)))


if __name__ == '__main__':
    J = Jet(); J.surface(); J.save(grey(J), f'{OUT}/skin_usual.png')
