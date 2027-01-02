"""Colour scripts for the StarSprout planet (linear RGB for Blender)."""
import numpy as np
import terrain as T


def hex_srgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float64)


def srgb_to_linear(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def hex_lin(h):
    return srgb_to_linear(hex_srgb(h))


def lerp(a, b, t):
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    t = np.asarray(t, dtype=np.float64)[..., None]
    return a * (1.0 - t) + b * t


# sRGB palette stops (converted to linear before being written to attributes).
GRASS_COOL = hex_srgb("#3F9169")
GRASS_MID = hex_srgb("#5FAF5A")
GRASS_WARM = hex_srgb("#84BE5A")
GRASS_LIME = hex_srgb("#A5C963")
GRASS_DEEP = hex_srgb("#2F7A5A")
SAND_DRY = hex_srgb("#EACD93")
SAND_WET = hex_srgb("#B99C6D")
LAKEBED = hex_srgb("#5E9F94")
ROCK_SLATE = hex_srgb("#6D7388")
ROCK_WARM = hex_srgb("#8C807B")
ROCK_DARK = hex_srgb("#4F566D")
SNOW_MAIN = hex_srgb("#F2F6FB")
SNOW_COOL = hex_srgb("#D8E4F2")
SOIL = hex_srgb("#7C5C45")


def terrain_colors(u, v, h, slope, parts=None, final_style=True):
    """Return (linear rgb, roughness) arrays for terrain vertices."""
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    h = np.asarray(h, dtype=np.float64)
    slope = np.asarray(slope, dtype=np.float64)

    n_big = T.fbm(u * 0.30 + 11.0, v * 0.30 - 4.0, seed=61, octaves=4)
    n_med = T.fbm(u * 0.85 - 3.0, v * 0.85 + 6.0, seed=62, octaves=3)
    n_fine = T.fbm(u * 2.7 + 4.0, v * 2.7 - 8.0, seed=63, octaves=3)

    # ---- Meadow / lowland grass: layered cool->warm greens --------------------
    g_cool = GRASS_COOL[None, :]
    g_mid = GRASS_MID[None, :]
    g_warm = GRASS_WARM[None, :]
    g_lime = GRASS_LIME[None, :]
    col = lerp(g_cool, g_mid, np.clip(0.35 + 0.85 * n_big, 0, 1))
    col = lerp(col, g_warm, np.clip((n_med - 0.42) * 1.5, 0, 0.62))
    col = lerp(col, g_lime, np.clip((n_fine - 0.52) * 1.5, 0, 0.35))
    # a few deeper forest-floor patches
    forest_patch = np.clip((n_big - 0.54) * 2.4, 0, 0.75)
    col = lerp(col, GRASS_DEEP[None, :], forest_patch)
    # warmer, slightly lighter grass around the village shelf
    vw = parts["village_weight"] if parts else 0.0
    col = lerp(col, hex_srgb("#71B963")[None, :], 0.32 * np.clip(vw, 0, 1))

    rough = 0.80 + 0.08 * n_fine

    # ---- Shore sand -----------------------------------------------------------
    shore = 1.0 - T.smoothstep(0.025, 0.19, h + (n_med - 0.5) * 0.055)
    sand_col = lerp(SAND_WET[None, :], SAND_DRY[None, :], np.clip((h - 0.015) / 0.14, 0, 1))
    col = lerp(col, sand_col, np.clip(shore, 0, 1))
    rough = rough * (1 - shore) + (0.62 - 0.22 * np.clip(1.0 - h / 0.06, 0, 1)) * shore

    # ---- Exposed rock on steep / high ground ----------------------------------
    high = T.smoothstep(0.76, 1.25, h + (n_med - 0.5) * 0.30)
    steep = T.smoothstep(0.50, 1.10, slope)
    rock_mask = np.clip(high * 0.94 + steep * (0.45 + 0.55 * T.smoothstep(0.42, 1.3, h)), 0, 1)
    # rocky strata colour variation
    strata = 0.5 + 0.5 * np.sin(h * 4.4 + n_big * 5.0)
    rock_col = lerp(ROCK_SLATE[None, :], ROCK_WARM[None, :], np.clip(strata * 0.8 + n_fine * 0.25, 0, 1))
    rock_col = lerp(rock_col, ROCK_DARK[None, :], np.clip((n_med - 0.55) * 1.4, 0, 0.55))
    col = lerp(col, rock_col, rock_mask)
    rough = rough * (1 - rock_mask) + (0.64 - 0.10 * n_fine) * rock_mask

    # ---- Snow caps ------------------------------------------------------------
    snow_mask = T.smoothstep(2.78, 3.24, h + (n_med - 0.5) * 0.42 - 0.34 * np.clip(slope - 0.95, 0, 1.4))
    snow_col = lerp(SNOW_COOL[None, :], SNOW_MAIN[None, :], np.clip((h - 2.6) / 1.6 + n_fine * 0.2, 0, 1))
    col = lerp(col, snow_col, snow_mask)
    rough = rough * (1 - snow_mask) + 0.36 * snow_mask

    # ---- Underwater lakebed / seabed ------------------------------------------
    wet = h < 0.0
    bed_t = np.clip(-h / 1.1, 0, 1)
    bed_col = lerp(LAKEBED[None, :], hex_srgb("#336B78")[None, :], bed_t)
    col = np.where(wet[..., None], bed_col, col)
    rough = np.where(wet, 0.38, rough)

    if not final_style:
        # "Raw" look before the step-6 style pass: slightly cooler, more uniformly green.
        grey = col.mean(axis=-1, keepdims=True)
        col = grey * 0.18 + col * 0.82
        col = col * np.array([0.94, 1.01, 1.02])[None, :]

    return srgb_to_linear(np.clip(col, 0, 1)), np.clip(rough, 0.2, 0.95)


WATER_STOPS = [
    (0.00, hex_srgb("#8BE7D8")),
    (0.10, hex_srgb("#53D1CE")),
    (0.28, hex_srgb("#22B2C4")),
    (0.55, hex_srgb("#127FA4")),
    (0.88, hex_srgb("#0C527C")),
    (1.25, hex_srgb("#0A3359")),
]


def water_colors(u, v):
    """Depth-based water colour. Hides edge harshness, gives turquoise shallows."""
    hb = T.terrain_height(u, v)
    depth = np.clip(-np.asarray(hb, dtype=np.float64), 0.0, 1.25)
    depth = depth + 0.025 * (T.fbm(u * 1.2, v * 1.2, seed=77, octaves=2) - 0.5)
    depth = np.clip(depth, 0.0, 1.25)
    col = np.zeros(depth.shape + (3,), dtype=np.float64)
    stops = WATER_STOPS
    col[:] = stops[0][1]
    for i in range(len(stops) - 1):
        d0, c0 = stops[i]
        d1, c1 = stops[i + 1]
        t = np.clip((depth - d0) / (d1 - d0), 0, 1)
        seg = c0[None, :] * (1 - t[..., None]) + c1[None, :] * t[..., None]
        col = np.where((depth >= d0)[..., None] & (depth <= d1)[..., None], seg, col)
    col = np.where((depth >= stops[-1][0])[..., None], stops[-1][1][None, :], col)
    return srgb_to_linear(np.clip(col, 0, 1))
