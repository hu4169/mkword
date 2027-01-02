"""Procedural miniature-planet terrain for the StarSprout / 星芽村 scene.

Shared by the preview tooling and the Blender scene builder. All feature
coordinates (u, v) are surface-distance coordinates (in scene units) around
the feature centre N0: u = screen-right, v = screen-up on the terrain board.
"""
import math
import numpy as np

R = 10.0
N0 = np.array([0.0, -1.0, 0.50], dtype=np.float64)
N0 = N0 / np.linalg.norm(N0)
RIGHT = np.array([1.0, 0.0, 0.0], dtype=np.float64)
_world_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
UP_T = _world_up - N0 * np.dot(_world_up, N0)
UP_T = UP_T / np.linalg.norm(UP_T)

# Layout constants -----------------------------------------------------------
CONT_C = (-0.15, -0.35)
CONT_RX, CONT_RY = 6.85, 6.35
LAKE_C = (2.55, -1.12)
LAKE_RX, LAKE_RY = 3.0, 2.55
LAKE_ANG = math.radians(-8.0)
VILLAGE_C = (-2.35, -1.85)
VILLAGE_R = 4.25
ISLET_C = (3.35, -0.35)

# Broad mountain forms plus narrow spires for a craggy Roblox silhouette.
PEAKS = [
    # cx,  cy,   H,   wx,  wy
    (-4.35, 2.15, 1.55, 2.00, 1.70),
    (-3.00, 3.00, 2.05, 2.10, 1.90),
    (-1.60, 3.45, 2.45, 2.00, 1.90),
    (-0.20, 2.90, 1.85, 1.80, 1.60),
    (1.15, 3.45, 2.55, 2.20, 1.95),
    (2.80, 2.95, 2.05, 2.00, 1.70),
    (4.25, 2.25, 1.65, 2.00, 1.60),
    (5.00, 1.10, 1.05, 1.50, 1.20),
    # secondary spires
    (-3.20, 3.30, 1.10, 0.85, 0.80),
    (-1.40, 3.75, 1.25, 0.80, 0.75),
    (0.55, 3.90, 1.40, 0.85, 0.80),
    (1.90, 3.45, 1.00, 0.75, 0.70),
    (3.60, 2.80, 0.80, 0.70, 0.64),
    (-4.50, 2.40, 0.75, 0.75, 0.68),
]

# Smaller hillocks that keep the plain from feeling like a flat disc.
HILLS = [
    (-4.55, -4.15, 0.34, 1.25, 1.00),
    (4.50, -3.55, 0.38, 1.35, 1.15),
    (0.55, -5.10, 0.28, 1.20, 1.00),
    (-0.40, 0.88, 0.38, 1.55, 1.15),
]


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _hash2(ix, iy, seed):
    a = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + int(seed) * 1442695041) & 0xFFFFFFFF
    a = ((a ^ (a >> 13)) * 1274126177) & 0xFFFFFFFF
    return (a ^ (a >> 16)) & 0xFFFFFFFF


def value_noise(x, y, seed=0):
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    ix = np.floor(x).astype(np.int64)
    iy = np.floor(y).astype(np.int64)
    fx = x - ix
    fy = y - iy
    ux = fx * fx * fx * (fx * (fx * 6.0 - 15.0) + 10.0)
    uy = fy * fy * fy * (fy * (fy * 6.0 - 15.0) + 10.0)
    n00 = _hash2(ix, iy, seed) / 4294967295.0
    n10 = _hash2(ix + 1, iy, seed) / 4294967295.0
    n01 = _hash2(ix, iy + 1, seed) / 4294967295.0
    n11 = _hash2(ix + 1, iy + 1, seed) / 4294967295.0
    a = n00 * (1.0 - ux) + n10 * ux
    b = n01 * (1.0 - ux) + n11 * ux
    return a * (1.0 - uy) + b * uy


def fbm(x, y, seed=0, octaves=4, lacunarity=2.03, gain=0.5):
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    amp = 0.5
    total = 0.0
    norm = 0.0
    px, py = x, y
    for i in range(octaves):
        total = total + amp * value_noise(px, py, seed + i * 131)
        norm += amp
        # rotate + scale to hide the lattice
        px, py = ((px * 0.8 - py * 0.6) * lacunarity + 17.3,
                  (px * 0.6 + py * 0.8) * lacunarity + 9.1)
        amp *= gain
    return total / norm


def ridged(x, y, seed=0, octaves=3, lacunarity=2.07, gain=0.5):
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    amp = 0.5
    total = 0.0
    norm = 0.0
    px, py = x, y
    for i in range(octaves):
        n = 1.0 - np.abs(2.0 * value_noise(px, py, seed + i * 157) - 1.0)
        total = total + amp * n * n
        norm += amp
        px, py = ((px * 0.8 - py * 0.6) * lacunarity + 5.1,
                  (px * 0.6 + py * 0.8) * lacunarity + 12.7)
        amp *= gain
    return total / norm


def terrain_height(u, v, return_parts=False):
    """Height above sea level (sea level = 0) for local coordinates u, v."""
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    zero = np.zeros_like(u)

    # --- Continent / ocean mask ------------------------------------------------
    dx = u - CONT_C[0]
    dy = v - CONT_C[1]
    dc = np.sqrt((dx / CONT_RX) ** 2 + (dy / CONT_RY) ** 2)
    dc = dc * (1.0 + 0.16 * (fbm(u * 0.27 + 3.1, v * 0.27 - 1.7, seed=4, octaves=3) - 0.5) * 2.0)
    mask = 1.0 - smoothstep(0.86, 1.08, dc)
    h = -0.82 + 1.27 * mask

    # Gently rolling lowland plain.
    roll = ((fbm(u * 0.30 + 7.7, v * 0.30 - 2.3, seed=8, octaves=4) - 0.5) * 2.0 * 0.105
            + (fbm(u * 0.88 + 1.2, v * 0.88 + 4.4, seed=9, octaves=3) - 0.5) * 2.0 * 0.035)
    h = h + mask * roll

    # --- Small hills -----------------------------------------------------------
    for cx, cy, hh, rx, ry in HILLS:
        d = np.sqrt(((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2)
        h = h + mask * hh * np.exp(-(d * 1.55) ** 2)

    # --- Lake basin ------------------------------------------------------------
    ca, sa = math.cos(LAKE_ANG), math.sin(LAKE_ANG)
    du = u - LAKE_C[0]
    dv = v - LAKE_C[1]
    lu = ca * du - sa * dv
    lv = sa * du + ca * dv
    q = np.sqrt((lu / LAKE_RX) ** 2 + (lv / LAKE_RY) ** 2)
    q = q * (1.0 + 0.10 * (fbm(u * 0.52 + 2.2, v * 0.52 + 8.1, seed=21, octaves=3) - 0.5) * 2.0)
    basin = 1.0 - smoothstep(0.36, 1.07, q)
    h = h - 1.32 * basin

    # Tiny islet near the far shore (for a solitary tree + lantern).
    di = np.sqrt((u - ISLET_C[0]) ** 2 + (v - ISLET_C[1]) ** 2)
    h = h + 1.50 * np.exp(-(di / 0.58) ** 2)

    # --- Mountain range --------------------------------------------------------
    msum = zero.copy()
    for k, (cx, cy, hh, rx, ry) in enumerate(PEAKS):
        px = (u - cx) / rx
        py = (v - cy) / ry
        d = np.sqrt(px * px + py * py)
        warp = (fbm(u * 0.46 + 5.0 + k, v * 0.46 - 3.0, seed=51 + k, octaves=2) - 0.5) * 2.0
        d = d * (1.0 + 0.17 * warp) + 0.055 * (fbm(u * 1.25, v * 1.25, seed=91 + k, octaves=2) - 0.5) * 2.0
        f = np.clip(1.0 - d, 0.0, None) ** 1.12
        msum = msum + hh * f
    ridge_factor = 0.80 + 0.38 * ridged(u * 0.85 + 3.0, v * 0.85 - 4.0, seed=33, octaves=3)
    crag = 1.0 + 0.075 * (fbm(u * 2.4 + 1.0, v * 2.4 + 6.0, seed=34, octaves=3) - 0.5) * 2.0
    msum = msum * ridge_factor * crag
    h = h + msum

    # --- Village shelf (flat, buildable meadow) --------------------------------
    dvd = np.sqrt((u - VILLAGE_C[0]) ** 2 + (v - VILLAGE_C[1]) ** 2)
    wv = 1.0 - smoothstep(2.95, VILLAGE_R, dvd)
    target = 0.45 + (fbm(u * 1.35 + 3.0, v * 1.35 + 9.0, seed=44, octaves=3) - 0.5) * 2.0 * 0.018
    h = h * (1.0 - wv) + target * wv

    # Micro-relief for grazing highlights on the plain.
    h = h + mask * 0.014 * (fbm(u * 2.7 + 1.7, v * 2.7 - 2.1, seed=47, octaves=2) - 0.5) * 2.0

    if return_parts:
        return h, {"mask": mask, "mountain": msum, "village_weight": wv, "basin": basin}
    return h


def uv_to_dir(u, v):
    """Forward feature mapping. u, v may be arrays; returns unit vectors (..., 3)."""
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    scalar = (u.ndim == 0 and v.ndim == 0)
    a = np.tan(u / R)
    b = np.tan(v / R)
    d = N0[None, :] + a[..., None] * RIGHT[None, :] + b[..., None] * UP_T[None, :]
    n = np.linalg.norm(d, axis=-1, keepdims=True)
    out = d / n
    return out[0] if scalar else out


def dir_to_uv(d):
    d = np.asarray(d, dtype=np.float64)
    z = np.maximum(d @ N0, 1e-7)
    u = R * np.arctan2(d @ RIGHT, z)
    v = R * np.arctan2(d @ UP_T, z)
    return u, v


def surface_point(u, v, h=0.0, extra=0.0):
    d = uv_to_dir(u, v)
    return d * (R + h + extra)


def slope_at(u, v, eps=0.05):
    """Return slope magnitude (dh/ds) at coordinates."""
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    hu = (terrain_height(u + eps, v) - terrain_height(u - eps, v)) / (2 * eps)
    hv = (terrain_height(u, v + eps) - terrain_height(u, v - eps)) / (2 * eps)
    return np.sqrt(hu * hu + hv * hv)


if __name__ == "__main__":
    for name, (u, v) in {
        "village": (-2.55, -2.25),
        "lake center": LAKE_C,
        "islet": ISLET_C,
        "house1": (-3.55, -1.0),
        "house2": (-2.55, -3.10),
        "house3": (-0.65, -2.75),
        "campfire": (-1.75, -2.20),
    }.items():
        print(f"{name:12s} u,v={u,v} h={float(terrain_height(u,v)):.3f} slope={float(slope_at(u,v)):.3f}")
    uu, vv = np.meshgrid(np.linspace(-7.5, 7.5, 501), np.linspace(-7.5, 7.5, 501))
    hh = terrain_height(uu, vv)
    print("height range", float(hh.min()), float(hh.max()))
