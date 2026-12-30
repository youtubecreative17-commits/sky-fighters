"""Paints the F-16.   python3 paint.py <out dir> <skin ...|detail>   needs maps_*.npz from bake.py
Everything is painted in metres on the jet itself (x, s, z), so seams of the UV map do not show."""
import sys, json, math
import numpy as np
from numba import njit, prange
from PIL import Image, ImageFilter
import marks
OUT = sys.argv[1]
H = np.random.default_rng(7).random(1 << 16).astype(np.float32)


@njit(parallel=True, fastmath=True, cache=True)
def _fbm(a, b, c, o, H):
    r = np.empty(len(a), np.float32)
    for i in prange(len(a)):
        x, y, z, am, t, n = a[i], b[i], c[i], .5, 0., 0.
        for _ in range(o):
            fx, fy, fz = np.floor(x), np.floor(y), np.floor(z)
            u, v, w = x - fx, y - fy, z - fz
            u, v, w = u * u * (3 - 2 * u), v * v * (3 - 2 * v), w * w * (3 - 2 * w)
            q = 0.
            for k in range(8):
                p, g, h = k & 1, (k >> 1) & 1, k >> 2
                j = ((int(fx) + p) * 73856093 ^ (int(fy) + g) * 19349663 ^ (int(fz) + h) * 83492791) & 65535
                q += (u if p else 1 - u) * (v if g else 1 - v) * (w if h else 1 - w) * H[j]
            t += am * q; n += am; am *= .5
            x, y, z = x * 2.03 + 7, y * 2.03 + 3, z * 2.03 + 5
        r[i] = t / n
    return r


class Sheet:
    def __init__(self, key):
        D = np.load(f'{OUT}/maps_{key}.npz')
        idm = D['id']; self.ok = idm >= 0; self.S = len(idm)
        k = self.ok
        self.x, self.s, self.z, self.n, self.ao, self.edge = [D[q][k] for q in ('x', 's', 'z', 'n', 'ao', 'edge')]
        self.ob, self.pm = idm[k] // 100, idm[k] % 100
        self.names = [str(q) for q in D['names']]
        self.nx, self.ny, self.nz = self.n[:, 0], self.n[:, 1], self.n[:, 2]   # ny > 0 looks to the nose
        self.px = self.S

    def of(self, *names):
        return np.isin(self.ob, [i for i, n in enumerate(self.names) if n.startswith(names)])

    def fbm(self, k, o=4, sh=0., ks=None, kz=None):
        ks = k if ks is None else ks; kz = k if kz is None else kz
        return _fbm((self.x * k + sh + 50).astype(np.float32), (self.s * ks + sh + 50).astype(np.float32), (self.z * kz + sh + 50).astype(np.float32), o, H)

    def relief(self, h, path, k=1.0):
        """h = height in metres at every texel -> tangent space normal map (OpenGL, as Roblox wants it)"""
        S = self.S; ok = self.ok
        full = lambda v: (lambda a: (a.__setitem__(ok, v), a)[1])(np.zeros((S, S), np.float32))
        P = [full(v) for v in (self.x, self.s, self.z)]
        m = ok[:, 1:] & ok[:, :-1]
        step1 = np.sqrt(sum((q[:, 1:] - q[:, :-1])**2 for q in P))[m]
        self.dens = 1 / np.median(step1[::97])          # texels in a metre
        A = full(h.astype(np.float32)); g = []
        for ax in (1, 0):
            f, b = np.roll(A, -1, ax), np.roll(A, 1, ax); mf, mb = np.roll(ok, -1, ax), np.roll(ok, 1, ax)
            f = np.where(mf, f, A); b = np.where(mb, b, A)
            g.append(((f - b) / np.maximum(mf.astype(np.float32) + mb, 1))[ok] * self.dens * k)
        n = np.stack([-g[0], g[1], np.ones_like(g[0])], 1); n /= np.linalg.norm(n, axis=1)[:, None]
        self.save(n * .5 + .5, path, back=(128, 128, 255))

    def save(self, c, path, size=None, back=None):
        S = self.S
        if c.ndim == 1: c = np.repeat(c[:, None], 3, 1)
        a = np.zeros((S, S, 3), np.uint8); a[self.ok] = (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
        im, m = Image.fromarray(a), Image.fromarray(self.ok.astype(np.uint8) * 255)
        have = self.ok.copy()
        for r in (2, 4, 8, 16, 32):      # spread the colour over the gaps, small sizes do not bleed
            b, w = np.asarray(im.filter(ImageFilter.BoxBlur(r)), np.float32), np.asarray(m.filter(ImageFilter.BoxBlur(r)), np.float32) / 255
            new = ~have & (w > .004)
            cur = np.asarray(im).copy(); cur[new] = np.clip(b[new] / w[new][:, None], 0, 255); have |= new
            im, m = Image.fromarray(cur), Image.fromarray(have.astype(np.uint8) * 255)
        if back is not None:
            cur = np.asarray(im).copy(); cur[~have] = back; im = Image.fromarray(cur)
        if size: im = im.resize((size, size), Image.LANCZOS)
        im.save(path)


col = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
def mix(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1).astype(np.float32)[:, None]
def step(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def dist(pts, a, b):
    d = np.full(len(a), 99., np.float32)
    for p, q in zip(pts, pts[1:]):
        e = (q[0] - p[0], q[1] - p[1]); L = max(e[0]**2 + e[1]**2, 1e-9)
        t = np.clip(((a - p[0]) * e[0] + (b - p[1]) * e[1]) / L, 0, 1)
        d = np.minimum(d, np.hypot(a - p[0] - t * e[0], b - p[1] - t * e[1]))
    return d


class Jet(Sheet):
    LE = staticmethod(lambda x: 5.98 + .839 * x)

    def __init__(self):
        super().__init__('Paint')
        x, s, z = self.x, self.s, self.z; ax = self.ax = np.abs(x)
        body = self.of('Body')
        self.stab, self.flap, self.rud, self.tank = self.of('Stab'), self.of('Flaperon'), self.of('Rudder'), self.of('Tank')
        self.door = self.of('Door')
        self.fin = self.rud | (body & (z > .97) & (s > 9.9) & (ax < .135) & (np.abs(self.nx) > .5) & (z > 1.24))
        self.ventral = body & (z < -.70) & (s > 10.7) & (s < 12.4) & (ax > .575) & (np.abs(self.nx) > .8)
        self.pyl = body & (z < -.10) & (ax > 1.5)
        self.wing = self.flap | (body & (ax > 1.30) & ~self.pyl & (s > 6.9) & (s < 11.4))
        self.fus = body & ~self.wing & ~self.fin & ~self.ventral & ~self.pyl
        self.up = self.nz > .35; self.down = self.nz < -.35; self.side = np.abs(self.nx) > .45
        self.intake = self.pm == 1; self.steel = self.pm == 3
        self.w = 1.5 / 105     # half a line, metres: about 1.5 texels
        self.lines()

    def lines(self):
        """panel joints: depth 0..1 and the light edge behind them"""
        x, s, z, ax = self.x, self.s, self.z, self.ax
        L = np.zeros(len(x), np.float32); E = L.copy(); R = L.copy()
        w = .0055; self.D = np.zeros(len(x), np.float32); self.C = L.copy()
        def add(d, m, k=1.0, rivets=None):
            nonlocal L, E, R
            a = np.abs(d)
            L = np.maximum(L, (1 - step(w * .5, w * 1.6, a)) * m * k)
            E = np.maximum(E, (1 - step(w * .6, w * 1.8, np.abs(d - w * 2.2))) * m * k)
            self.D = np.maximum(self.D, np.exp(-a / .035) * m * k)
            if rivets is not None:
                q = np.minimum(np.hypot(a - .030, ((rivets / .042) % 1 - .5) * .042), 9)
                R = np.maximum(R, (1 - step(.0035, .0075, q)) * m)
        F = self.fus; along = np.abs(self.ny) < .85
        girth = np.where(self.side, z, x)
        for q in (2.12, 3.45, 5.55, 6.45, 7.45, 8.5, 9.6, 10.7, 11.75, 12.55):
            add(s - q, F & along & ~((q < 5.2) & (q > 2.6) & (z > .56)), 1, girth)
        add(z - .30, F & self.side & (s > 2.12) & (s < 12.9), 1, s)
        add(z + .30, F & self.side & (s > 2.12) & (s < 12.9), 1, s)
        add(z + .72, F & self.side & (s > 4.6) & (s < 11.7), .9, s)
        add(ax - .30, F & self.up & (s > 6.45) & (s < 12.5), 1, s)
        add(ax - .92, F & (np.abs(self.nz) > .6) & (s > 5.55) & (s < 12.9), 1, s)
        add(ax - .36, F & self.down & (s > 4.6) & (s < 12.6), 1, s)
        add(s - 4.62, F & (z < -.5), .9, girth)
        # wing: flap in front, spars, ribs
        W = self.wing & (np.abs(self.nz) > .5)
        le = self.LE(ax)
        add(s - le - .42 + .055 * ax, W & (ax < 4.5), 1, ax)
        add(s - 9.72, W & (ax > 1.35) & (ax < 4.5) & ~self.flap, .9, ax)
        add(s - 8.9, W & (ax < 3.3), .8, ax)
        for q in (2.05, 2.75, 3.42):
            add(ax - q, W & ~self.flap & (s > le + .42 - .055 * ax), .9, s)
        add(ax - 2.35, self.flap, .8, s)
        # tails
        T = self.stab
        add(s - (11.68 + (ax - 1.21) * .857) - .26, T, .9, ax); add(ax - 1.75, T & (s > 12.5), .8, s); add(ax - 2.4, T, .8, s)
        fl = 10.55 + (z - .9) * 1.09
        add(s - fl - .30, self.fin & (z < 3.1), .9, z)
        for q in (1.72, 2.25, 2.80): add(z - q, self.fin & (s > fl + .3), .9, s)
        add(s - fl - (13.40 + (z - .9) * .4 - fl) * .50, self.fin & ~self.rud & (z < 2.8), .7, z)
        for q in (6.95, 7.85, 9.75, 10.7): add(s - q, self.tank, .9)
        # hatches: rounded frames; (where, a0, a1, b0, b1)
        def rect(a, b, a0, a1, b0, b1, m, k=.95):
            r = .03; qx = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + r; qy = np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + r
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
            near = m & (np.abs(d) < .08)
            add(np.where(near, d, 9), near, k)
            along = np.where(qx > qy, b, a)          # screws of the hatch
            q = np.hypot(d + .022, ((along / .055) % 1 - .5) * .055)
            self.C = np.maximum(self.C, (1 - step(.005, .009, q)) * near)
        sd = F & self.side
        for a0, a1, b0, b1 in ((2.35, 2.95, -.02, .22), (3.6, 4.15, .36, .50), (5.75, 6.3, .42, .70), (8.75, 9.4, .40, .62),
                               (11.0, 11.6, .30, .52), (5.0, 5.6, -.62, -.42), (6.6, 7.2, -.60, -.40), (10.9, 11.5, -.52, -.28), (11.9, 12.4, -.45, -.2)):
            rect(s, z, a0, a1, b0, b1, sd)
        U = F & self.up & (z > .5)
        for a0, a1, b0, b1 in ((6.6, 7.2, .06, .26), (8.8, 9.4, .40, .60), (10.9, 11.4, .36, .5)):
            rect(s, ax if a0 > 2 else x, a0, a1, b0, b1, F & self.up)
        rect(s, x, 7.75, 8.15, -.14, .14, F & self.up)           # air refuelling door
        for a0, a1, b0, b1 in ((9.1, 9.5, 2.2, 2.6), (9.95, 10.5, 3.6, 3.9), (8.1, 8.6, 1.5, 1.85)):
            rect(s, ax, a0, a1, b0, b1, W & ~self.flap)
        for a0, a1, b0, b1 in ((4.7, 5.05, .45, .65), (6.2, 6.9, .08, .3), (7.0, 7.5, .45, .7), (10.1, 10.9, .08, .30), (11.1, 11.7, .08, .30)):
            rect(s, ax, a0, a1, b0, b1, F & self.down)
        self.gear = [(5.12, 6.0, 0, .17), (8.25, 9.65, .27, .80)]    # closed doors of the landing gear
        for a0, a1, b0, b1 in self.gear: rect(s, ax if b0 else x, a0, a1, b0 if b0 else -b1, b1, F & self.down, 1)
        self.L, self.E, self.R = L, E, R
        # panel number for the tone of every panel
        q = np.digitize(s, (2.12, 3.45, 5.55, 6.45, 7.45, 8.5, 9.6, 10.7, 11.75, 12.55)) * 7 + np.digitize(ax, (.3, .92, 1.35, 2.05, 2.75, 3.42, 4.05)) * 31 + np.digitize(z, (-.72, -.3, .3, 1.72, 2.25, 2.8)) * 101 + self.ob * 977 + (x > 0) * 5
        self.tone = H[(q * 7919) & 65535]
        self.fine, self.mid, self.big = self.fbm(9, 3), self.fbm(2.2, 4, 11), self.fbm(.55, 3, 3)
        self.streak = self.fbm(9, 3, 5, ks=.55)
        self.warp = self.fbm(1.1, 4, 23)
        self.grain = self.fbm(38, 2, 31)
        self.long = self.fbm(3.2, 4, 41, ks=.35, kz=3.2)

    def finish(self, c, wear=1.0, metal='8d9298', lines=.62, tone=.10):
        x, s, z = self.x, self.s, self.z
        L = c @ np.array([.3, .59, .11], np.float32)
        c = c * (1 + tone * (self.tone - .5))[:, None]
        # sun, rain and repairs: broad clouds, long streaks along the air, small spots
        c = c * (1 + wear * (.20 * (self.mid - .5) + .16 * (self.streak - .5) + .16 * (self.long - .5) + .10 * (self.fine - .5) + .07 * (self.grain - .5)))[:, None]
        fade = step(.52, .72, self.big) * (self.nz > .2)
        c = mix(c, c * .75 + (L * 1.12)[:, None] * .25 + .03, wear * .55 * fade)
        fresh = (H[((self.tone * 65535).astype(int) * 31 + 77) & 65535] > .93) & self.fus         # a panel painted anew
        c = c * np.where(fresh, .90, 1.0).astype(np.float32)[:, None]
        # dirt that sits in the joints and is blown back from them
        c = c * (1 - wear * self.D * (.10 + .30 * step(.40, .70, self.mid)))[:, None]
        # soot around the gun and the engine, oil from the joints on the belly
        gun = self.fus & (x < 0)
        c = mix(c, col('24262a'), .60 * np.exp(-((z - .315) / .075)**2) * step(4.70, 4.85, s) * (1 - step(5.2, 6.9, s)) * gun * (.7 + .6 * self.streak))
        c = mix(c, col('3a3835'), .45 * step(12.2, 13.0, s + .7 * (self.streak - .5)) * (self.fus))
        c = mix(c, col('2c2a28'), .42 * wear * step(.54, .74, self.streak) * (self.down & self.fus))
        c = mix(c, col('2c2a28'), .34 * wear * step(9.9, 10.15, s) * (1 - step(10.12, 10.8, s)) * step(.48, .7, self.streak) * self.wing)
        c = mix(c, col('2f2d2a'), .30 * wear * step(.55, .75, self.long) * (self.fus & self.side))
        # boots on the wing roots
        c = mix(c, c * .80, wear * step(.50, .66, self.fine * .5 + self.mid * .5) * (self.nz > .5) * (self.ax > .5) * (self.ax < 2.1) * (s > 6.3) * (s < 10))
        c = c * (1 + .07 * self.E)[:, None]
        c = c * (1 - lines * self.L - .26 * np.maximum(self.R, self.C) * (1 - self.L))[:, None]
        # worn edges
        chip = self.chips()
        c = mix(c, col(metal), wear * .75 * chip)
        c = c * (1 + .10 * self.edge)[:, None]
        return c

    def chips(self):
        """bare metal: corners, front edges, screws that are turned often"""
        n = self.fine * .5 + self.mid * .3 + self.grain * .2
        e = self.edge * np.clip((n - .50) * 14, 0, 1)
        front = self.wing & (self.s - self.LE(self.ax) < .035)
        e = np.maximum(e, front * step(.50, .60, n) * .8)
        return np.clip(np.maximum(e, self.C * step(.56, .62, n) * .8), 0, 1).astype(np.float32)

    def surface(self):
        """relief, gloss and bare metal: the same for every skin"""
        out = ~self.intake
        h = -.0030 * self.L - .0007 * self.R - .0011 * self.C
        h = h + out * (.0050 * (self.fbm(1.9, 2, 61) - .5) * self.fus + .0030 * (self.fbm(2.6, 2, 71) - .5))      # thin sheet between the frames is never flat
        h = h + .00035 * (self.fine - .5) + .0006 * (self.tone - .5) * (1 - self.L)
        h = h - .0009 * self.chips()
        self.relief(h, f'{OUT}/paint_normal.png')
        ch = self.chips()
        q = .50 + .20 * (self.mid - .5) + .22 * (self.streak - .5) + .16 * (self.fine - .5) + .10 * self.D + .12 * self.L
        q = np.where(self.fus & (self.s < 2.12), q - .06, q)
        q = q + .16 * step(12.2, 13.0, self.s) * self.fus
        q = np.where(self.steel, .38, q); q = q * (1 - ch) + .34 * ch
        self.save(np.clip(q, .12, .95).astype(np.float32), f'{OUT}/paint_rough.png')
        self.save(np.clip(np.where(self.steel, .9, ch * .9), 0, 1).astype(np.float32), f'{OUT}/paint_metal.png')

    def shade(self, c):
        a = np.clip(self.ao, 0, 1)
        c = c * (.50 + .50 * a**.85)[:, None]
        # inside of the intake: light in front, black in the depth
        t = step(4.35, 5.6, self.s)
        c = np.where(self.intake[:, None], (col('aeb4ba')[None] * (1 - t)[:, None] + col('08090a')[None] * t[:, None]) * (.35 + .65 * a)[:, None], c)
        c = np.where((self.steel)[:, None], col('6e7175')[None] * (.6 + .4 * a)[:, None], c)
        # the deck under the rear glass is black, the frame of the canopy dark
        deck = self.fus & (self.s > 5.05) & (self.s < 6.2) & (self.z > .6) & (self.ax < np.interp(self.s, (5.0, 5.4, 5.85, 6.25), (.47, .44, .385, .28)) - .035) & (self.nz > .1) & (self.z < np.interp(self.s, (5.0, 5.85, 6.25), (.85, 1.0, 1.0)))
        c = mix(c, col('17191c'), deck * .92)
        return np.clip(c, 0, 1)

    def decal(self, c, img, color, where, u, v, k=1.0):
        """img: mask or RGB; u, v in 0..1 (v from the top)"""
        m = where & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        h, w = img.shape[:2]
        X, Y = u[m] * (w - 1), v[m] * (h - 1); i, j = np.floor(X).astype(int), np.floor(Y).astype(int); a, b = X - i, Y - j
        i1, j1 = np.minimum(i + 1, w - 1), np.minimum(j + 1, h - 1)
        q = img[j, i] * (1 - a) * (1 - b) + img[j, i1] * a * (1 - b) + img[j1, i] * (1 - a) * b + img[j1, i1] * a * b
        wear = np.clip(1.25 - 1.1 * step(.60, .72, self.fine[m]), 0, 1)
        c[m] = mix(c[m], col(color), q * k * wear)
        return c

    def signs(self, c, ink, light, number='27', bird='no', band=None, big=.9):
        x, s, z = self.x, self.s, self.z
        right = self.nx > 0
        def on_side(sc, zc, w, img, color, where, k=1.0):
            h = w * img.shape[0] / img.shape[1]
            u = (s - sc) / w; u = np.where(right, .5 - u, .5 + u)     # readable from both sides
            return self.decal(c, img, color, where, u, .5 - (z - zc) / h, k)
        F = self.fin
        if bird != 'no': c = on_side(12.42, 2.32, .62, marks.falcon(), bird or ink, F, big)
        n = marks.text(number, 120)
        c = on_side(12.72, 1.56, .44, n, ink, F, big)
        c = on_side(12.27, 1.63, .19, marks.text('SF', 80), ink, F, big); c = on_side(12.27, 1.49, .19, marks.text('026', 80), ink, F, big)
        # checked band along the top of the fin
        q = marks.checks(12, 3, 24); lo, hi = 2.88, 3.10
        fl, ft = 10.55 + (z - .9) * 1.09, 13.40 + (z - .9) * .40
        m = F & (z > lo) & (z < hi)
        c = np.where(m[:, None], mix(c, col(light), np.full(len(x), .85)), c)
        c = self.decal(c, q, band or ink, F, np.clip((s - fl) / (ft - fl), .001, .999), (hi - z) / (hi - lo), 1.0)
        # roundel: left wing from above, right wing from below, both sides of the intake
        r = marks.roundel()
        def on_wing(xc, sc, w, where, flip):
            h = w * r.shape[0] / r.shape[1]
            u = .5 + (x - xc) / w * flip
            return self.decal(c, r, ink, where, u, .5 + (s - sc) / h, big)
        c = on_wing(-2.92, 9.28, .95, self.wing & self.up & ~self.flap, 1)
        c = on_wing(2.62, 9.28, .85, self.wing & self.down & ~self.flap, -1)
        c = on_side(5.45, -.10 - .62, .52, r, ink, self.fus & (z < -.4) & (s < 6.4) & (np.abs(self.nx) > .3), big)
        # stencils
        T = self.fus & self.side
        # pale strips that glow at night, for flying in formation
        for sc, zc, a, b, m in ((2.62, .34, .34, .055, T), (9.95, .50, .055, .42, T), (12.95, 2.55, .34, .055, F), (13.35, .96, .30, .05, T)):
            m = m & (np.abs(s - sc) < a / 2) & (np.abs(z - zc) < b / 2)
            c = np.where(m[:, None], col('b9bd94')[None], c)
        c = on_side(3.12, .10, .27, n, ink, T & (s < 5.4), big)
        t = marks.triangle()
        c = on_side(4.0, .30, .11, t, 'b5382e', T, .85); c = on_side(12.2, .05, .13, t, 'b5382e', T, .85)
        c = on_side(4.42, -.74, .26, marks.text('DANGER', 60), 'b5382e', T | (self.fus & (z < -.5)), .85)
        c = on_side(4.42, -.84, .22, marks.text('AIR INTAKE', 50), 'b5382e', T | (self.fus & (z < -.5)), .85)
        for q in (2.5, 5.9, 7.9, 9.1, 10.3, 11.3): c = on_side(q, .27, .12, marks.text('SERVICE', 40), ink, T, .55)
        for e in (1, -1):
            nz = marks.text('NO STEP', 50)
            for xc, sc in ((2.35, 10.02), (3.9, 10.72)):
                c = self.decal(c, nz, ink, self.wing & self.up & (x * e > 0) & ~self.flap, .5 + (x - xc * e) / .30, .5 + (s - sc) / .05, .6)
        c = self.decal(c, nz, ink, self.stab & self.up, .5 + (self.ax - 1.95) / .30 * np.sign(x), .5 + (s - 13.86) / .05, .6)
        # thin frames: refuelling door, rescue arrow
        d = np.abs(np.maximum(np.abs(s - 7.95) - .20, np.abs(x) - .14))
        c = mix(c, col(light), .7 * (1 - step(.008, .016, d)) * (self.fus & self.up))
        # lamps on the wing tips
        tip = (self.ax > 4.60) & (s > 9.12) & (s < 9.30) & ~self.flap & ~self.stab & (np.abs(self.z) < .06)
        c = np.where((tip & (x < 0))[:, None], col('c81e1e')[None], c); c = np.where((tip & (x > 0))[:, None], col('17a34a')[None], c)
        return c

    def blobs(self, cuts, soft=.02, k=.42, sh=0., amp=.35):
        """rounded fields of a camouflage: number of the field at every texel as weights"""
        f = _fbm((self.x * k * 1.1 + sh + 50 + amp * (self.warp - .5)).astype(np.float32), (self.s * k + sh * 2 + 50 + amp * (self.warp - .5)).astype(np.float32), (self.z * k * .9 + 50 + sh).astype(np.float32), 2, H)
        return [step(q - soft, q + soft, f) for q in cuts]


def bolt(a, b, n, amp, seed):
    r = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float); p = np.array([-(b - a)[1], (b - a)[0]]); p /= np.hypot(*p)
    q = [a + (b - a) * t + (0 if i in (0, n) else 1) * p * r.uniform(-amp, amp) for i, t in enumerate(np.linspace(0, 1, n + 1))]
    return [list(map(float, k)) for k in q]


# glowing lines: (view, points, width); top = (|x|, s), fin = (s, z)
GLOW = {
    'crimson': {'E8202A': [('top', [(1.42, 7.55), (2.6, 9.0), (2.3, 9.45), (3.9, 10.6)], .09), ('top', [(2.9, 8.95), (4.1, 9.9), (4.35, 10.8)], .06), ('top', [(.20, 6.6), (.36, 7.6), (.24, 8.7), (.38, 9.9)], .07),
                           ('top', [(1.4, 12.15), (2.1, 12.85), (2.55, 13.7)], .07), ('fin', [(11.45, 1.36), (12.45, 1.95), (12.3, 2.15), (13.5, 2.82)], .07)]},
    'neon': {'22E6E0': [('top', [(1.40, 7.62), (4.42, 10.05), (4.42, 10.75)], .085), ('top', [(.30, 6.6), (.36, 8.5), (.36, 9.9)], .07), ('top', [(1.4, 12.1), (2.62, 13.15), (2.62, 13.75)], .07), ('fin', [(11.35, 1.34), (13.1, 2.80), (13.75, 2.80)], .08)],
             'FF3BD0': [('top', [(1.6, 8.35), (3.45, 9.75), (3.45, 10.06)], .065), ('top', [(2.2, 9.1), (2.2, 10.02)], .05)]},
    'storm': {'BFE4FF': [('top', bolt((1.40, 7.7), (4.4, 10.6), 7, .30, 1), .09), ('top', bolt((2.7, 9.0), (3.5, 10.8), 4, .20, 2), .055), ('top', bolt((2.0, 8.4), (1.75, 10.8), 5, .20, 3), .055), ('top', bolt((.24, 6.5), (.34, 9.9), 8, .10, 5), .065),
                         ('top', bolt((1.35, 12.1), (2.6, 13.7), 4, .14, 6), .06), ('fin', bolt((11.45, 1.34), (13.6, 2.84), 5, .16, 7), .07), ('fin', bolt((12.5, 2.05), (13.5, 1.8), 3, .10, 8), .045)]},
}


def halo(J, c, lines, color, r, k):
    for view, pts, w in lines:
        if view == 'top': d = dist(pts, J.ax, J.s); m = (J.nz > .3) & ~J.fin & ~J.tank & ~J.pyl & (J.z > -.35)
        else: d = dist(pts, J.s, J.z); m = J.fin
        c = mix(c, col(color), k * np.exp(-(np.maximum(d - w / 2, 0) / r)**1.2) * m)
        c = mix(c, col(color) * 1.15, (1 - step(w * .35, w * .5, d)) * m)
    return c


def skin(J, name):
    x, s, z, ax, n = J.x, J.s, J.z, J.ax, len(J.x)
    solid = lambda h: np.tile(col(h), (n, 1))
    belly = step(.15, .5, -J.nz) * ~J.fin
    nose = J.fus & (s < 2.12)
    ink, light, args, fin = '2b323b', 'c9d0d6', {}, {}
    if name == 'grey':
        a, b = J.blobs((.50, .60), sh=3, k=.62); d = J.blobs((.40,), sh=17)[0]
        c = mix(solid('858e97'), col('5f6974'), a); c = mix(c, col('4d5763'), b * .9); c = mix(c, col('929aa2'), (1 - d) * .8)
        c = mix(c, col('858d95'), belly * .85); c = mix(c, col('656c74'), nose * .9)
    elif name == 'desert':
        a, b = J.blobs((.49, .60), sh=8, k=.62); d = J.blobs((.40,), sh=27)[0]
        c = mix(solid('c4a673'), col('8d6b43'), a); c = mix(c, col('6d5135'), b * .8); c = mix(c, col('dcc596'), (1 - d) * .9)
        c = mix(c, col('d9cbaa'), belly * .85); c = mix(c, col('5e564b'), nose * .9)
        ink, light, fin = '40301f', 'e6d8b6', dict(metal='b3aa98')
    elif name == 'digital':
        p = .15; qx, qs, qz = [(np.floor(q / p) + .5) * p for q in (x, s, z)]
        f = _fbm((qx * .75 + 60).astype(np.float32), (qs * .62 + 50).astype(np.float32), (qz * .75 + 50).astype(np.float32), 3, H)
        f = f + .11 * (H[(np.floor(x / p).astype(int) * 73856093 ^ np.floor(s / p).astype(int) * 19349663 ^ np.floor(z / p).astype(int) * 83492791) & 65535] - .5)
        c = solid('b4bdc6'); c = mix(c, col('8893a0'), (f > .445) * 1.); c = mix(c, col('5d6977'), (f > .52) * 1.); c = mix(c, col('39434f'), (f > .60) * 1.)
        c = mix(c, col('b9c1c9'), belly * .8); c = mix(c, col('5a6470'), nose * .9)
        ink, light = '1f262e', 'dfe4e8'
    elif name == 'blackout':
        a, = J.blobs((.52,), sh=5)
        c = mix(solid('26282c'), col('1c1e21'), a); c = mix(c, col('17181a'), nose * 1.)
        ink, light, args, fin = '6b7076', '3a3e43', dict(big=.85), dict(metal='6f7378', lines=.75, wear=.8)
    elif name == 'crimson':
        f = J.fbm(.95, 4, 3); g = J.fbm(1.0, 4, 20)
        c = mix(solid('23262b'), col('15171b'), step(.45, .6, f)); c = mix(c, col('6e1018'), step(.585, .62, g) * .85)
        c = mix(c, col('8e141c'), (J.wing & (ax > 4.15)) * 1.); c = mix(c, col('7d1219'), (J.fin & (z > 2.45)) * 1.); c = mix(c, col('101114'), nose * 1.)
        ink, light, args = 'b9bcc0', '2a2c30', dict(bird='no', band='c01824')
    elif name == 'arctic':
        p = .30; qx, qs, qz = [(np.floor(q / p) + .5) * p for q in (x, s, z)]
        f = _fbm((qx * .6 + 60).astype(np.float32), (qs * .5 + 50).astype(np.float32), (qz * .6 + 50).astype(np.float32), 3, H)
        f = f + .11 * (H[(np.floor(x / p).astype(int) * 73856093 ^ np.floor(s / p).astype(int) * 19349663 ^ np.floor(z / p).astype(int) * 83492791) & 65535] - .5)
        c = solid('d9e2e6'); c = mix(c, col('9fb9c4'), (f > .46) * 1.); c = mix(c, col('4f8494'), (f > .53) * 1.); c = mix(c, col('2f5b6b'), (f > .61) * 1.)
        c = mix(c, col('dfe7ea'), belly * .9); c = mix(c, col('4b5f69'), nose * .9)
        ink, light = '1d3a47', 'eef3f5'
    elif name == 'neon':
        c = mix(solid('4a1670'), col('2c0d4d'), step(6.5, 13, s) * .8); c = mix(c, col('8a1f9c'), (1 - step(.8, 2.6, s)) * J.fus * .9)
        g = np.maximum(np.abs((x / .55) % 1 - .5), np.abs((s / .55) % 1 - .5))
        c = mix(c, col('a33fd0'), step(.462, .485, g) * ((J.wing | J.stab) & (J.nz > .3)) * .7)
        c = mix(c, col('1fb9c0'), (J.fus & J.up & (ax < .17) & (s > 6.4)) * .85)
        ink, light, args, fin = 'e9c8ff', '2a0c45', dict(band='ff3bd0'), dict(wear=.55, metal='a080c0')
    elif name == 'tiger':
        w1 = J.fbm(.8, 3); t = np.sin((s * 1.0 + (ax + np.abs(z) * .9) * .55) * 5.2 + w1 * 9 + np.sign(x) * .6); tp = J.fbm(1.6, 3, 9)
        c = mix(solid('d9791c'), col('f0b545'), step(.35, .75, J.fbm(.7, 3, 4))); c = mix(c, col('c25a12'), (J.wing | J.stab) * step(1.5, 4.5, ax) * .6)
        c = mix(c, col('eadfc6'), belly * .85); c = mix(c, col('ecdcb6'), J.fin * step(2.3, 3.0, z) * .8)
        c = mix(c, col('16130f'), step(-.05, .18, t - .35 - (tp - .5) * 1.6)); c = mix(c, col('1a1613'), nose * 1.)
        ink, light, args = '16130f', 'f3e6c4', dict(bird='no', big=.0)
    elif name == 'storm':
        f = J.fbm(.55, 5, 2); c = mix(solid('101a2c'), col('3f5878'), step(.42, .66, f)); c = mix(c, col('7e97b4'), step(.60, .76, f) * .7)
        ink, light, args, fin = 'c4d6ea', '1a2740', dict(bird='no'), dict(wear=.7, metal='8a9ab0')
    elif name == 'shark':
        c = mix(solid('5d6b76'), col('4b5862'), step(.45, .6, J.fbm(.7, 3, 9)))
        b = -.02 + .10 * np.sin(s * 1.5) + .16 * (J.warp - .5)
        c = mix(c, col('c9d2d6'), ((J.fus & (z < b) & (np.abs(J.nz) < .8)) | (J.nz < -.3) & ~J.fin | J.tank & (z < -.78)) * 1.)
        for m in (J.fin & (z > 2.55), J.wing & (ax > 4.12)): c = mix(c, col('b3202a'), m * 1.)
        for m in (J.fin & (z > 2.49) & (z < 2.55), J.wing & (ax > 4.06) & (ax < 4.12)): c = mix(c, col('eef1f2'), m * 1.)
        c = teeth(J, c)
        ink, light, args = '262e35', 'eef1f2', dict(band='b3202a')
    c = c.astype(np.float32)
    c = J.signs(c, ink, light, **args)
    c = J.finish(c, **fin)
    for color, ls in GLOW.get(name, {}).items():
        c = halo(J, c, ls, color, .16, .5)
    c = J.shade(c)
    return c


def teeth(J, c):
    """the jaws of a shark around the intake and an eye on the nose"""
    x, s, z = J.x, J.s, J.z
    m = J.fus & (np.abs(J.nx) > .12) & (s < 4)
    lo, up = -.30, -.02                          # the mouth on the nose
    t = np.clip((s - .75) / 2.15, 0, 1); mid = -.10 - .16 * t**.8 + .02
    w = .155 * np.maximum(np.sin(t * math.pi), 0)**.5 * (1 - .25 * t)
    d = np.abs(z - mid); inside = m & (s > .75) & (s < 2.9) & (d < w)
    c = np.where(inside[:, None], col('5a0c12')[None], c)
    saw = np.abs(((s - .75) / .155) % 1 - .5) * 2
    c = np.where((inside & (d > w - .085 * (1 - saw)**.8))[:, None], col('f2f1ea')[None], c)
    c = np.where((m & (s > .72) & (s < 2.93) & (d >= w) & (d < w + .018))[:, None], col('1a1c1f')[None], c)
    e = np.hypot((s - 1.62) / 1.35, z - .17 + (s - 1.62) * .12)
    ms = J.fus & (np.abs(J.nx) > .3)
    c = np.where((ms & (e < .082) & (z < .235))[:, None], col('f2f1ea')[None], c)
    c = np.where((ms & (e < .046) & (z < .235))[:, None], col('b3202a')[None], c); c = np.where((ms & (e < .02))[:, None], col('0c0c0c')[None], c)
    c = np.where((ms & (np.abs(e - .088) < .009))[:, None], col('1a1c1f')[None], c)
    return c


def detail():
    D = Sheet('Detail'); n = len(D.x)
    base = {1: 'aeb4ba', 2: 'd6d9da', 3: '9a9ea3', 4: '1d1e20', 5: '1a1b1d', 6: '565d64', 7: '76835f', 8: 'e6e8e9', 9: '23282f', 10: '14523a', 11: '16110e', 12: '5c5650', 13: '6a6e72', 14: 'b9bdc0', 15: 'fff4d8', 16: '8a7f5e'}
    c = np.zeros((n, 3), np.float32)
    for k, h in base.items(): c[D.pm == k] = col(h)
    f, st = D.fbm(14, 3), D.fbm(16, 3, 4, ks=1.2)
    c = c * (1 + .22 * (f - .5) + .18 * (st - .5))[:, None]
    # nozzle: petals, heat colours along the length
    noz = D.of('Nozzle'); a = np.arctan2(D.z, D.x); r = np.hypot(D.x, D.z)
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
    for i in range(1, 6):
        q = D.of(f'Rocket{i}'); L = 2.95 if i < 3 else 3.4; s0 = 8.45 if i < 3 else (7.95 if i < 5 else 7.1)
        u = (D.s - s0) / L; w = q & (D.pm == 2)
        for u0, u1, h in ((.30, .312, 'b08a1e'), (.62, .632, '6b4a2a')): c = mix(c, col(h), w * (u > u0) * (u < u1) * 1.)
        for u0 in ((.055, .17, .30, .52, .84) if i < 3 else (.13, .30, .42, .66, .86)): c = c * (1 - .45 * (1 - step(.0008, .0022, np.abs(u - u0))) * w)[:, None]
        if i > 2: c = mix(c, col('cfd3d4'), (q & (D.pm == 13)) * .75)
    # screens
    sc = D.pm == 10
    g = (np.abs((D.x * 40) % 1 - .5) < .06) | (np.abs((D.z * 40) % 1 - .5) < .06)
    c = mix(c, col('35d07a'), sc * g * .7); c = mix(c, col('7dffb0'), sc * (np.abs(np.hypot(np.abs(D.x) - .15, D.z - .44) - .045) < .005) * 1.)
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
    metal = np.isin(D.pm, (3, 12, 13, 14)).astype(np.float32)
    rough = {1: .6, 2: .42, 3: .32, 4: .88, 5: .62, 6: .6, 7: .9, 8: .28, 9: .08, 10: .15, 11: .85, 12: .40, 13: .38, 14: .35, 15: .12, 16: .85}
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
        for k in names:
            J.save(skin(J, k), f'{OUT}/skin_{k}.png'); print(k, flush=True)
