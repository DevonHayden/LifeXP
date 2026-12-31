"""Shapes described by distance: negative inside, positive outside. Blending two
distances gives smooth joins, which is what makes the figures look soft."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from skimage import measure


class P:
    """A point grid."""
    def __init__(s, lo, hi, step):
        s.lo, s.step = np.array(lo, float), step
        ax = [np.arange(a, b + step, step, dtype=np.float32) for a, b in zip(lo, hi)]
        s.x, s.y, s.z = np.meshgrid(*ax, indexing="ij")


def ell(p, c, r):
    x, y, z = (p.x - c[0]) / r[0], (p.y - c[1]) / r[1], (p.z - c[2]) / r[2]
    k0 = np.sqrt(x * x + y * y + z * z)
    k1 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + 1e-6
    return k0 * (k0 - 1) / k1


def cap(p, a, b, ra, rb, flat=1.0):
    """A tapered tube from a to b. flat < 1 makes it thinner front to back."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    px, py, pz = p.x - a[0], (p.y - a[1]), p.z - a[2]
    t = np.clip((px * d[0] + py * d[1] + pz * d[2]) / (d @ d), 0, 1)
    q = np.sqrt((px - t * d[0]) ** 2 + ((py - t * d[1]) / flat) ** 2 + (pz - t * d[2]) ** 2)
    return (q - (ra + (rb - ra) * t)) * min(flat, 1)


def path(p, pts, k=0.03, flat=1.0):
    """Tapered tubes through (x, y, z, radius) points."""
    out = None
    for a, b in zip(pts, pts[1:]):
        s = cap(p, a[:3], b[:3], a[3], b[3], flat)
        out = s if out is None else join(out, s, k)
    return out


def box(p, c, h, r):
    qx, qy, qz = abs(p.x - c[0]) - h[0] + r, abs(p.y - c[1]) - h[1] + r, abs(p.z - c[2]) - h[2] + r
    return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) \
        + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r


def ring(p, c, rx, ry, r, tilt=0.0, h=1.0):
    """A ring lying flat around the z axis, tilted so its back is higher."""
    x, y = (p.x - c[0]), (p.y - c[1])
    z = p.z - c[2] - tilt * y
    k = np.sqrt((x / rx) ** 2 + (y / ry) ** 2) + 1e-6
    d = (k - 1) * np.sqrt(x * x + y * y) / k
    return np.sqrt(d * d + (z / h) ** 2) - r


def torso(p, rows, k=2.3):
    """A body from rows of (z, half width, half depth, y centre)."""
    z = np.array([r[0] for r in rows])
    w, d, cy = (PchipInterpolator(z, [r[i] for r in rows])(np.clip(p.z, z[0], z[-1])).astype(np.float32) for i in (1, 2, 3))
    q = (abs(p.x / w) ** k + abs((p.y - cy) / d) ** k) ** (1 / k)
    side = (q - 1) * np.minimum(w, d)
    return np.maximum(side, np.maximum(z[0] - p.z, p.z - z[-1]))


def join(a, b, k=0.03):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def cut(a, b, k=0.01):
    """a with b removed."""
    return -join(-a, b, k)


def both(a, b, k=0.01):
    return -join(-a, -b, k)


def mesh(p, d):
    v, f, _, _ = measure.marching_cubes(d, 0, spacing=(p.step,) * 3)
    return v + p.lo, f[:, ::-1]
