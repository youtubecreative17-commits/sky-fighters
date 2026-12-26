"""Rasteriser of the UV map: place, normal and number of the piece for every texel."""
import numpy as np
from numba import njit


@njit(cache=True)
def fill(uv, P, N, val, pos, nor, idm, S):
    for t in range(len(uv)):
        a, b, c = uv[t]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9:
            continue
        x0, x1 = int(max(0, np.floor(min(a[0], b[0], c[0]) - 1.5))), int(min(S - 1, np.ceil(max(a[0], b[0], c[0]) + 1.5)))
        y0, y1 = int(max(0, np.floor(min(a[1], b[1], c[1]) - 1.5))), int(min(S - 1, np.ceil(max(a[1], b[1], c[1]) + 1.5)))
        e = 1.2 * max(np.hypot(b[0] - a[0], b[1] - a[1]), np.hypot(c[0] - a[0], c[1] - a[1]), np.hypot(c[0] - b[0], c[1] - b[1])) / abs(d)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5
                v = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d
                w = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d
                u = 1 - v - w
                m = min(u, v, w)
                inside = m >= -1e-6
                if inside or (m > -e and idm[y, x] < 0):
                    for k in range(3):
                        pos[y, x, k] = u * P[t, 0, k] + v * P[t, 1, k] + w * P[t, 2, k]
                        nor[y, x, k] = u * N[t, 0, k] + v * N[t, 1, k] + w * N[t, 2, k]
                    idm[y, x] = val[t] if inside else (val[t] if idm[y, x] < 0 else idm[y, x])
