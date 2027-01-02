"""Generate a painterly equirectangular starfield / nebula for the planet scene."""
from pathlib import Path
import numpy as np
from PIL import Image
import terrain as T

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)
W, H = 4096, 2048
rng = np.random.default_rng(20270101)

# equirect grid
u = np.linspace(0.0, 1.0, W, endpoint=False)
v = np.linspace(0.0, 1.0, H)
U, V = np.meshgrid(u, v)
# make periodic-ish noise by sampling polar coordinates
ang = U * 2 * np.pi
nx = np.cos(ang) * 1.6 + 2.2
ny = np.sin(ang) * 1.6 + 2.2
nz = V * 3.2

# base space gradient (sRGB composition domain, roughly)
img = np.zeros((H, W, 3), dtype=np.float64)
top = np.array([5, 10, 25]) / 255.0
mid = np.array([3, 6, 16]) / 255.0
bot = np.array([1, 3, 8]) / 255.0
t = V
img = np.where((t < 0.55)[..., None], mid + (top - mid) * (1 - t / 0.55)[..., None], bot + (mid - bot) * (1 - (t - 0.55) / 0.45)[..., None])

# nebula field with low-frequency building blocks
def n2(x, y, seed, octaves=4):
    return T.fbm(x, y, seed=seed, octaves=octaves)

n1 = n2(nx * 1.1 + 3.0, ny * 1.1 + nz, 801, 4)
n2a = n2(nx * 2.3 - 5.0, ny * 2.3 + nz * 1.6 + 2.0, 802, 4)
n3 = n2(nx * 4.6 + 1.0, ny * 4.6 - nz * 2.0, 803, 3)

# Put a rich, soft nebula around the camera-facing region (equirect u~0.25, v~0.65)
focus = np.exp(-(((U - 0.25) / 0.13) ** 2 + ((V - 0.64) / 0.15) ** 2))
# diagonal dust lane
lane = np.exp(-(((V - 0.66) - (U - 0.25) * 0.85) / 0.055) ** 2)
lane *= np.exp(-((U - 0.25) / 0.26) ** 2)

teal = np.array([0.07, 0.34, 0.42])
violet = np.array([0.23, 0.12, 0.42])
rose = np.array([0.42, 0.13, 0.22])
amber = np.array([0.40, 0.23, 0.10])

def cloud_mask(n, lo, hi):
    return np.clip((n - lo) / (hi - lo), 0, 1) ** 1.4

m_teal = cloud_mask(n1, 0.42, 0.78)
m_violet = cloud_mask(n2a, 0.45, 0.80)
m_rose = cloud_mask(n3, 0.52, 0.82)
m_amber = cloud_mask(n1 * 0.6 + n2a * 0.4, 0.48, 0.78)

# focus glow (soft teal behind the planet's upper-left), plus secondary far glow
focus2 = np.exp(-(((U - 0.10) / 0.11) ** 2 + ((V - 0.56) / 0.11) ** 2))
focus3 = np.exp(-(((U - 0.40) / 0.09) ** 2 + ((V - 0.72) / 0.09) ** 2))
img += (teal[None, None, :] * (0.55 * m_teal + 0.45 * lane)[..., None] * (0.55 + 0.60 * focus + 0.40 * focus2)[..., None]) * 0.55
img += violet[None, None, :] * (0.48 * m_violet)[..., None] * (0.55 + 0.65 * focus + 0.35 * focus2)[..., None] * 0.60
img += rose[None, None, :] * (0.34 * m_rose)[..., None] * (0.50 + 0.55 * focus3 + 0.25 * lane)[..., None] * 0.55
img += amber[None, None, :] * (0.24 * m_amber)[..., None] * (0.45 + 0.55 * focus3)[..., None] * 0.45
img += np.array([0.030, 0.038, 0.075])[None, None, :] * (0.35 + 0.65 * n2a[..., None] * m_violet[..., None] * 0.6)
# fine dust glints
img += np.array([0.05, 0.08, 0.12])[None, None, :] * (n3[..., None] * lane[..., None] * 0.9)

img = np.clip(img, 0, 1)

# ---- Stars ----------------------------------------------------------------
def splat_star(canvas, cx, cy, radius, color, amp, cross=False):
    # wrap x, clamp y
    r = int(np.ceil(radius * 3.5)) + 1
    ys = np.arange(max(0, cy - r), min(H, cy + r + 1))
    xs = np.arange(cx - r, cx + r + 1) % W
    if len(ys) == 0:
        return
    X, Y = np.meshgrid(xs, ys)
    dx = X - cx
    dy = Y - cy
    d2 = dx * dx + dy * dy
    g = np.exp(-d2 / (2.0 * radius * radius)) * amp
    if cross:
        g += np.exp(-np.abs(dx) / (radius * 2.4)) * np.exp(-d2 / (2 * (radius * 4.5) ** 2)) * amp * 0.35
        g += np.exp(-np.abs(dy) / (radius * 2.4)) * np.exp(-d2 / (2 * (radius * 4.5) ** 2)) * amp * 0.35
    for c in range(3):
        np.add.at(canvas[..., c], (ys[:, None], xs[None, :]), g * color[c])

star_cols = [
    (0.78, 0.86, 1.00), (1.00, 0.94, 0.82), (1.00, 0.82, 0.68),
    (0.70, 0.88, 1.00), (1.00, 0.98, 0.94), (0.92, 0.78, 1.00),
]
# dense faint stars, concentrated in a diagonal galactic band
n_stars = 5200
for i in range(n_stars):
    # weighted distribution: galaxies band + uniform
    if rng.random() < 0.42:
        band_u = rng.normal(0.25, 0.26)
        band_v = 0.66 + (band_u - 0.25) * 0.85 + rng.normal(0, 0.075)
        cx = int((band_u % 1.0) * W) % W
        cy = int(np.clip(band_v, 0, 1) * H)
    else:
        cx = int(rng.random() * W) % W
        cy = int(rng.random() * H)
    mag = rng.random()
    if mag < 0.80:
        rad = rng.uniform(0.48, 0.86)
        amp = rng.uniform(0.22, 0.62)
    elif mag < 0.97:
        rad = rng.uniform(0.86, 1.28)
        amp = rng.uniform(0.62, 1.12)
    else:
        rad = rng.uniform(1.28, 1.75)
        amp = rng.uniform(1.05, 1.65)
    col = np.array(star_cols[int(rng.integers(0, len(star_cols)))])
    col = col * rng.uniform(0.7, 1.0)
    splat_star(img, cx, cy, rad, col, amp, cross=(mag >= 0.985))

# a few hero stars in/near the camera's corner areas
for (bu, bv, rad, amp, ci) in [
    (0.205, 0.716, 1.55, 1.35, 0), (0.31, 0.60, 1.4, 1.15, 1),
    (0.17, 0.63, 1.35, 1.1, 4), (0.282, 0.555, 1.4, 1.15, 3),
    (0.105, 0.66, 1.65, 1.25, 2), (0.385, 0.575, 1.4, 1.1, 0),
]:
    splat_star(img, int(bu * W), int(bv * H), rad, np.array(star_cols[ci]), amp, cross=True)

# subtle dithering to prevent banding in dark gradients
img += rng.normal(0, 1.0 / 255.0, size=img.shape) * 0.6
img = np.clip(img, 0, 1)
out = (img * 255.0).astype(np.uint8)  # display-referred sRGB values
Image.fromarray(out).save(OUT / "space_equirect.png")
print("saved", OUT / "space_equirect.png")
