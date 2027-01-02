"""Vegetation, rocks, clouds and small nature dressing for StarSprout."""
import math
import random

from mathutils import Vector, Matrix

import terrain as T
from assets_village import tiny_flower, M


def nature_mats(b):
    n = {}
    # pines
    n["pine_deep"] = M(b, "pine_deep", "#2E6B5B", rough=0.72, sheen=0.12, clay="leaf")
    n["pine_mid"] = M(b, "pine_mid", "#3C8268", rough=0.72, sheen=0.12, clay="leaf")
    n["pine_light"] = M(b, "pine_light", "#559673", rough=0.7, sheen=0.12, clay="leaf")
    n["pine_tip"] = M(b, "pine_tip", "#70AD7C", rough=0.68, sheen=0.12, clay="leaf")
    n["spruce_deep"] = M(b, "spruce_deep", "#2B656C", rough=0.72, sheen=0.12, clay="leaf")
    n["spruce_mid"] = M(b, "spruce_mid", "#3C7C82", rough=0.7, sheen=0.12, clay="leaf")
    n["spruce_light"] = M(b, "spruce_light", "#55979A", rough=0.68, sheen=0.12, clay="leaf")
    n["spruce_tip"] = M(b, "spruce_tip", "#72B3AF", rough=0.66, sheen=0.12, clay="leaf")
    n["larch_deep"] = M(b, "larch_deep", "#A96B2E", rough=0.72, sheen=0.1, clay="leaf")
    n["larch_mid"] = M(b, "larch_mid", "#C78638", rough=0.7, sheen=0.1, clay="leaf")
    n["larch_light"] = M(b, "larch_light", "#DFA348", rough=0.68, sheen=0.1, clay="leaf")
    n["larch_tip"] = M(b, "larch_tip", "#EDBB62", rough=0.66, sheen=0.1, clay="leaf")
    n["trunk"] = M(b, "trunk_brown", "#6B4B35", rough=0.82, clay="dark")
    n["trunk_light"] = M(b, "trunk_light", "#8F6A4B", rough=0.8, clay="dark")
    # rounded canopies
    n["leaf_deep"] = M(b, "leaf_deep", "#357D5D", rough=0.7, sheen=0.18, clay="leaf")
    n["leaf_green"] = M(b, "leaf_green", "#4F9F62", rough=0.68, sheen=0.18, clay="leaf")
    n["leaf_mint"] = M(b, "leaf_mint", "#72BD76", rough=0.66, sheen=0.18, clay="leaf")
    n["leaf_lime"] = M(b, "leaf_lime", "#99CB69", rough=0.66, sheen=0.18, clay="leaf")
    n["autumn_gold"] = M(b, "autumn_gold", "#E7A43E", rough=0.68, sheen=0.15, clay="leaf")
    n["autumn_amber"] = M(b, "autumn_amber", "#D5793C", rough=0.68, sheen=0.15, clay="leaf")
    n["autumn_red"] = M(b, "autumn_red", "#C65D4A", rough=0.68, sheen=0.15, clay="leaf")
    n["blossom"] = M(b, "blossom_pink", "#EF9DB2", rough=0.68, sheen=0.2, clay="leaf")
    n["blossom_deep"] = M(b, "blossom_pink_deep", "#DA7E9A", rough=0.7, sheen=0.2, clay="leaf")
    n["blossom_light"] = M(b, "blossom_pink_light", "#F8BDCC", rough=0.66, sheen=0.2, clay="leaf")
    # rocks
    n["rock_slate"] = M(b, "rock_slate", "#6D7687", rough=0.8, clay="dark")
    n["rock_warm"] = M(b, "rock_warm", "#8A807B", rough=0.82, clay="dark")
    n["rock_dark"] = M(b, "rock_dark", "#565C6D", rough=0.82, clay="dark")
    n["rock_light"] = M(b, "rock_light", "#9A9695", rough=0.78, clay="dark")
    n["rock_moss"] = M(b, "rock_moss", "#6F8D58", rough=0.86, clay="leaf")
    # plants & flowers
    n["stem"] = M(b, "stem_green", "#4F9658", rough=0.76, clay="leaf")
    n["grass_a"] = M(b, "grass_blade_a", "#5F9F58", rough=0.78, clay="leaf")
    n["grass_b"] = M(b, "grass_blade_b", "#7CB064", rough=0.78, clay="leaf")
    n["grass_c"] = M(b, "grass_blade_c", "#4D8C5C", rough=0.78, clay="leaf")
    n["flower_white"] = M(b, "flower_white", "#FFF8EC", rough=0.68, clay="paper")
    n["flower_yolk"] = M(b, "flower_yolk", "#FFD24F", rough=0.55, clay="glass")
    n["flower_pink"] = M(b, "flower_pink", "#F59DB2", rough=0.68, clay="main")
    n["flower_blue"] = M(b, "flower_blue", "#7CBAF0", rough=0.66, clay="glass")
    n["flower_poppy"] = M(b, "flower_poppy", "#F06A58", rough=0.66, clay="main")
    n["flower_lilac"] = M(b, "flower_lilac", "#B490E0", rough=0.68, clay="glass")
    n["reed"] = M(b, "reed_green", "#7FA85D", rough=0.72, clay="leaf")
    n["reed_dark"] = M(b, "reed_dark", "#5D8E58", rough=0.74, clay="leaf")
    n["cattail"] = M(b, "cattail_brown", "#7A4B35", rough=0.8, clay="dark")
    n["lily"] = M(b, "lily_green", "#4BA67C", rough=0.45, coat=0.25, coat_rough=0.25, clay="leaf")
    n["lily_light"] = M(b, "lily_light", "#76BD86", rough=0.45, coat=0.25, coat_rough=0.25, clay="leaf")
    n["lotus"] = M(b, "lotus_pink", "#F7A2B8", rough=0.55, clay="main")
    n["lotus_core"] = M(b, "lotus_core", "#FFD15B", rough=0.5, clay="glass")
    n["cloud"] = M(b, "cloud_cream", "#F3EAE0", rough=0.92, sheen=0.35, clay="paper")
    n["cloud2"] = M(b, "cloud_peach", "#F1DDD0", rough=0.92, sheen=0.35, clay="paper")
    return n


# ---------------------------------------------------------------------------
# trees
# ---------------------------------------------------------------------------
def build_pine(b, name, frame, scale, n, variant=0, coll="vegetation"):
    if variant == 0:
        cols = [n["pine_deep"], n["pine_mid"], n["pine_light"], n["pine_tip"]]
    elif variant == 1:
        cols = [n["spruce_deep"], n["spruce_mid"], n["spruce_light"], n["spruce_tip"]]
    elif variant == 2:
        cols = [n["larch_deep"], n["larch_mid"], n["larch_light"], n["larch_tip"]]
    else:
        cols = [n["pine_deep"], n["pine_mid"], n["pine_light"], n["pine_tip"]]
    rng = random.Random(hash(name) & 0xFFFFFF)
    f = frame @ Matrix.Scale(scale, 4)
    # trunk
    b.cyl(name + "_trunk", 0.075, 0.66, n["trunk"], frame=f, loc=(0, 0, 0.31), r2=0.052,
          segments=10, bevel=0.028, segs=2, smooth=True, coll=coll)
    # roots flare
    for k in range(3):
        a = k * 2 * math.pi / 3 + rng.uniform(-0.2, 0.2)
        b.cone(f"{name}_root{k}", 0.075, 0.022, 0.20, n["trunk"], frame=f,
               loc=(math.cos(a) * 0.11, math.sin(a) * 0.11, 0.075),
               rot=(0.55 * math.sin(a), 0.55 * math.cos(a), a), segments=7, bevel=0.018, segs=1,
               smooth=True, coll=coll)
    # stacked chunky pine tiers
    tiers = [
        (0.62, 0.43, 0.52, 0.0),
        (0.93, 0.35, 0.47, 0.26),
        (1.22, 0.275, 0.42, -0.22),
        (1.47, 0.19, 0.34, 0.18),
    ]
    for i, (z, r, h, rz) in enumerate(tiers):
        b.cone(f"{name}_tier{i}", r, 0.016, h, cols[i], frame=f,
               loc=(rng.uniform(-0.025, 0.025), rng.uniform(-0.025, 0.025), z),
               rot=(rng.uniform(-0.035, 0.035), rng.uniform(-0.035, 0.035), rz + rng.uniform(-0.35, 0.35)),
               segments=9, bevel=0.028, segs=2, smooth=False, coll=coll)
    # little tip star
    b.cone(name + "_tip", 0.085, 0.008, 0.20, cols[3], frame=f, loc=(0, 0, 1.67),
           rot=(rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), rng.uniform(0, 1.0)),
           segments=7, bevel=0.016, segs=1, smooth=False, coll=coll)


def build_round_tree(b, name, frame, scale, n, palette="green", coll="vegetation"):
    rng = random.Random(hash(name) & 0xFFFFFF)
    f = frame @ Matrix.Scale(scale, 4)
    if palette == "green":
        cols = [n["leaf_deep"], n["leaf_green"], n["leaf_mint"], n["leaf_lime"]]
    elif palette == "autumn":
        cols = [n["autumn_amber"], n["autumn_gold"], n["autumn_red"], n["autumn_gold"]]
    elif palette == "blossom":
        cols = [n["blossom_deep"], n["blossom"], n["blossom_light"], n["blossom"]]
    else:
        cols = [n["leaf_deep"], n["leaf_green"], n["leaf_mint"], n["leaf_lime"]]
    # slightly crooked trunk in two segments
    b.tube_between(name + "_trunk0", (0, 0, 0.0), (0.035, 0.02, 0.36), 0.078, n["trunk"],
                   frame=f, segments=10, bevel=0.025, segs=2, smooth=True, coll=coll, r2=0.065)
    b.tube_between(name + "_trunk1", (0.035, 0.02, 0.36), (-0.025, 0.03, 0.68), 0.063, n["trunk"],
                   frame=f, segments=10, bevel=0.022, segs=2, smooth=True, coll=coll, r2=0.045)
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.5
        b.cone(f"{name}_root{k}", 0.07, 0.025, 0.18, n["trunk"], frame=f,
               loc=(math.cos(a) * 0.10, math.sin(a) * 0.10, 0.065),
               rot=(0.55 * math.sin(a), 0.55 * math.cos(a), a), segments=7, bevel=0.018, segs=1,
               smooth=True, coll=coll)
    # puffy canopy clusters
    blobs = [
        (-0.02, 0.00, 0.92, 0.38, 0, 0.0),
        (0.24, 0.04, 0.83, 0.29, 1, 0.3),
        (-0.28, 0.02, 0.82, 0.28, 1, -0.3),
        (0.04, 0.18, 1.11, 0.25, 2, 0.2),
        (0.01, -0.18, 0.98, 0.26, 2, 0.5),
        (-0.10, 0.12, 0.71, 0.20, 3, 0.6),
        (0.22, -0.14, 1.03, 0.19, 3, 0.1),
    ]
    for i, (x, y, z, r, ci, rz) in enumerate(blobs):
        b.sphere(f"{name}_blob{i}", (r, r * 0.94, r * 0.88), cols[ci], frame=f,
                 loc=(x + rng.uniform(-0.03, 0.03), y + rng.uniform(-0.03, 0.03), z + rng.uniform(-0.03, 0.03)),
                 rot=(rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rz),
                 subdiv=2 if r < 0.3 else 3, smooth=True, coll=coll)
    # a couple of little hanging highlight leaves
    for k in range(2):
        b.sphere(f"{name}_lobe{k}", (0.105, 0.09, 0.08), cols[3], frame=f,
                 loc=((0.36 if k else -0.37), -0.02, 0.80 - 0.08 * k), subdiv=2, smooth=True, coll=coll)


def build_bush(b, name, frame, scale, n, palette="green", coll="vegetation"):
    rng = random.Random(hash(name) & 0xFFFFFF)
    f = frame @ Matrix.Scale(scale, 4)
    if palette == "gold":
        cols = [n["autumn_amber"], n["autumn_gold"], n["leaf_green"]]
    elif palette == "teal":
        cols = [n["leaf_deep"], n["pine_mid"], n["leaf_mint"]]
    else:
        cols = [n["leaf_deep"], n["leaf_green"], n["leaf_mint"]]
    blobs = [(-0.20, 0.02, 0.22, 0.24, 0), (0.20, -0.02, 0.20, 0.22, 1),
             (0.0, 0.02, 0.31, 0.27, 2), (0.05, -0.16, 0.18, 0.18, 1)]
    for i, (x, y, z, r, ci) in enumerate(blobs):
        b.sphere(f"{name}_b{i}", (r, r * 0.95, r * 0.82), cols[ci], frame=f,
                 loc=(x + rng.uniform(-0.03, 0.03), y, z), subdiv=2, smooth=True, coll=coll)
    # tiny blossoms / berries on some bushes
    if palette == "teal":
        for k in range(3):
            b.sphere(f"{name}_berry{k}", (0.035, 0.035, 0.035), n["flower_yolk"], frame=f,
                     loc=(rng.uniform(-0.22, 0.22), -0.20, 0.22 + rng.uniform(0, 0.12)), subdiv=1, smooth=True, coll=coll)


def build_rock(b, name, frame, scale, n, style="slate", moss=False, coll="details"):
    rng = random.Random(hash(name) & 0xFFFFFF)
    f = frame @ Matrix.Scale(scale, 4)
    colmap = {"slate": [n["rock_slate"], n["rock_dark"], n["rock_light"]],
              "warm": [n["rock_warm"], n["rock_dark"], n["rock_light"]]}
    cols = colmap.get(style, colmap["slate"])
    # main boulder + small companions
    for i, (x, y, z, sx, sy, sz) in enumerate([
        (0.0, 0.0, 0.17, 0.30, 0.26, 0.22),
        (0.28, 0.08, 0.10, 0.18, 0.16, 0.13),
        (-0.22, -0.10, 0.08, 0.15, 0.14, 0.11),
    ]):
        b.sphere(f"{name}_rock{i}", (sx, sy, sz), cols[i % len(cols)], frame=f,
                 loc=(x, y, z * 1.0), rot=(rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25),
                                           rng.uniform(0, 6.28)),
                 subdiv=2, smooth=False, jitter=0.18, coll=coll)
    if moss:
        b.sphere(name + "_moss", (0.22, 0.19, 0.075), n["rock_moss"], frame=f,
                 loc=(-0.02, 0.02, 0.34), rot=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(0, 3)),
                 subdiv=2, smooth=True, jitter=0.08, coll=coll)


# ---------------------------------------------------------------------------
# small plants, reeds, lilies, ripples
# ---------------------------------------------------------------------------
def build_grass_tuft(b, name, frame, scale, n, coll="details"):
    rng = random.Random(hash(name) & 0xFFFFFF)
    f = frame @ Matrix.Scale(scale, 4)
    cols = [n["grass_a"], n["grass_b"], n["grass_c"]]
    for k in range(6):
        a = k * 2 * math.pi / 6 + rng.uniform(-0.3, 0.3)
        rr = rng.uniform(0.03, 0.12)
        h = rng.uniform(0.16, 0.29)
        b.cone(f"{name}_blade{k}", 0.032, 0.006, h, cols[k % 3], frame=f,
               loc=(math.cos(a) * rr, math.sin(a) * rr, h * 0.45),
               rot=(math.sin(a) * rng.uniform(0.25, 0.6), -math.cos(a) * rng.uniform(0.25, 0.6), a),
               segments=5, bevel=0.0, smooth=False, coll=coll)


def build_wildflower(b, name, frame, scale, n, kind="daisy", coll="details"):
    palettes = {
        "daisy": (n["flower_white"], n["flower_yolk"]),
        "pink": (n["flower_pink"], n["flower_yolk"]),
        "blue": (n["flower_blue"], n["flower_yolk"]),
        "poppy": (n["flower_poppy"], n["flower_yolk"]),
        "lilac": (n["flower_lilac"], n["flower_yolk"]),
    }
    petal, center = palettes[kind]
    rng = random.Random(hash(name) & 0xFFFFFF)
    f = frame @ Matrix.Scale(scale, 4)
    tiny_flower(b, f, name, (0.0, 0.0, 0.0), petal, center, n["stem"], scale=1.0, coll=coll)
    # a companion leaf tuft
    for k in range(2):
        a = rng.uniform(0, 2 * math.pi)
        b.sphere(f"{name}_leaf{k}", (0.075, 0.035, 0.025), n["stem"], frame=f,
                 loc=(math.cos(a) * 0.09, 0.03 * k, 0.06), rot=(0, 0.3, a), subdiv=1, smooth=True, coll=coll)


def build_reeds(b, name, frame, scale, n, coll="details"):
    rng = random.Random(hash(name) & 0xFFFFFF)
    f = frame @ Matrix.Scale(scale, 4)
    for k in range(6):
        x = rng.uniform(-0.24, 0.24)
        y = rng.uniform(-0.12, 0.12)
        h = rng.uniform(0.44, 0.72)
        lean = rng.uniform(-0.12, 0.12)
        col = n["reed"] if k % 2 else n["reed_dark"]
        b.tube_between(f"{name}_stalk{k}", (x, y, 0.0), (x + lean, y + 0.02, h), 0.022, col,
                       frame=f, segments=6, bevel=0.0, smooth=True, coll=coll, r2=0.012)
        if k < 4:
            b.tube_between(f"{name}_cat{k}", (x + lean * 0.86, y + 0.017, h * 0.86),
                           (x + lean, y + 0.02, h + 0.08), 0.046, n["cattail"],
                           frame=f, segments=10, bevel=0.015, segs=2, smooth=True, coll=coll)
        # a couple of blade leaves
        for j in range(2):
            a = rng.uniform(0, 2 * math.pi)
            b.cone(f"{name}_leaf{k}_{j}", 0.036, 0.004, rng.uniform(0.24, 0.38),
                   col, frame=f, loc=(x + math.cos(a) * 0.06, y + math.sin(a) * 0.05, 0.22),
                   rot=(math.sin(a) * 0.55, -math.cos(a) * 0.55, a), segments=5,
                   bevel=0.0, smooth=False, coll=coll)


def build_lilypad(b, name, frame, radius, n, lotus=False, coll="water"):
    rng = random.Random(hash(name) & 0xFFFFFF)
    mat = n["lily"] if rng.random() < 0.6 else n["lily_light"]
    # flattened low-poly lily pad + a thin rim makes it catch light nicely
    b.cyl(name + "_pad", radius, 0.030, mat, frame=frame, loc=(0, 0, 0.018),
          segments=20, bevel=0.014, segs=2, smooth=True, coll=coll)
    b.torus(name + "_rim", radius * 0.88, 0.020, mat, frame=frame, loc=(0, 0, 0.030),
            major_seg=28, minor_seg=8, coll=coll)
    # cut-out notch suggested by a tiny dark wedge
    b.box(name + "_notch", (radius * 0.44, 0.035, 0.032), n["lily_light"], frame=frame,
          loc=(radius * 0.60, 0.0, 0.034), rot=(0, 0, 0.0), bevel=0.014, segs=1, coll=coll)
    if lotus:
        for k in range(6):
            a = k * math.pi / 3
            b.sphere(f"{name}_petal{k}", (0.090, 0.035, 0.047), n["lotus"], frame=frame,
                     loc=(math.cos(a) * 0.075, math.sin(a) * 0.075, 0.085 + 0.015 * (k % 2)),
                     rot=(0.18 * math.sin(a), -0.18 * math.cos(a), a), subdiv=2, smooth=True, coll=coll)
        b.sphere(name + "_core", (0.045, 0.045, 0.038), n["lotus_core"], frame=frame,
                 loc=(0, 0, 0.105), subdiv=2, smooth=True, coll=coll)


def build_cloud(b, name, frame, scale, n, variant=0, coll="details"):
    rng = random.Random(hash(name) & 0xFFFFFF)
    f = frame @ Matrix.Scale(scale, 4)
    cmats = [n["cloud"], n["cloud2"]]
    puffs = [
        (-0.68, 0.02, 0.02, 0.34, 0.30, 0.27, 0),
        (-0.33, 0.00, 0.14, 0.46, 0.39, 0.36, 1),
        (0.07, 0.02, 0.22, 0.52, 0.43, 0.40, 0),
        (0.48, 0.00, 0.12, 0.43, 0.36, 0.34, 1),
        (0.82, 0.02, 0.00, 0.30, 0.26, 0.24, 0),
        (0.16, -0.14, 0.00, 0.52, 0.38, 0.24, 1),
        (-0.96, 0.02, -0.04, 0.20, 0.18, 0.16, 0),
    ]
    for i, (x, y, z, sx, sy, sz, ci) in enumerate(puffs):
        b.sphere(f"{name}_puff{i}", (sx, sy, sz), cmats[ci], frame=f,
                 loc=(x, y, z), rot=(0, rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1)),
                 subdiv=3, smooth=True, coll=coll)
    # tiny trailing wisps
    for k, (x, z, r) in enumerate([(-1.18, -0.06, 0.13), (1.12, -0.05, 0.14), (1.34, -0.06, 0.09)]):
        b.sphere(f"{name}_wisp{k}", (r, r * 0.85, r * 0.75), cmats[k % 2], frame=f,
                 loc=(x, 0.02, z), subdiv=2, smooth=True, coll=coll)


# ---------------------------------------------------------------------------
# water ripple rings (curved to follow the water sphere)
# ---------------------------------------------------------------------------
def build_ripple_ring(b, name, u0, v0, radius, width=0.022, material=None, alpha=1.0,
                      coll="water", segments=72, extra=0.026, arc=1.0, phase=0.0):
    if material is None:
        material = M(b, "ripple_water", "#E6FFFB", rough=0.18, alpha=0.62, spec=0.55, coat=0.2, clay="glass")
    verts = []
    faces = []
    nseg = max(12, int(segments * arc))
    for i in range(nseg + 1):
        a = phase + 2 * math.pi * arc * i / segments
        for rr in (radius - width * 0.5, radius + width * 0.5):
            uu = u0 + rr * math.cos(a)
            vv = v0 + rr * math.sin(a)
            p = T.surface_point(uu, vv, 0.0, extra=extra)
            verts.append((float(p[0]), float(p[1]), float(p[2])))
    for i in range(nseg):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    mesh = bpy_new_mesh(name, verts, faces)
    obj = b_import_object(b, name, mesh, material, coll)
    return obj


def bpy_new_mesh(name, verts, faces):
    import bpy
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    return mesh


def b_import_object(b, name, mesh, material, coll):
    import bpy
    obj = bpy.data.objects.new(name, mesh)
    b.coll(coll).objects.link(obj)
    if material is not None:
        mesh.materials.append(material)
    for p in mesh.polygons:
        p.use_smooth = True
    b.objects.append(obj)
    return obj
