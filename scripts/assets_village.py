"""Village assets: chunky Roblox-style cottages, characters, campfire, dock, boat."""
import math
import random

import bpy
from mathutils import Vector, Matrix

import terrain as T
from bl_common import lin_rgba

# Shared material keys (passed to Builder.mat)
EX = {}


def M(b, key, base, **kw):
    return b.mat(key, base=base, **kw)


# ---------------------------------------------------------------------------
# material palette shortcuts
# ---------------------------------------------------------------------------
def mats(b):
    m = {}
    m["wall_cream"] = M(b, "wall_cream", "#F2D9A6", rough=0.66, clay="main")
    m["wall_butter"] = M(b, "wall_butter", "#F5E4BA", rough=0.66, clay="main")
    m["wall_peach"] = M(b, "wall_peach", "#F1C39F", rough=0.66, clay="main")
    m["trim_cream"] = M(b, "trim_cream", "#F8ECD4", rough=0.52, clay="main")
    m["trim_teal"] = M(b, "trim_teal", "#2E7474", rough=0.50, clay="dark")
    m["trim_blue"] = M(b, "trim_blue", "#355B8F", rough=0.50, clay="dark")
    m["trim_green"] = M(b, "trim_green", "#4B7F68", rough=0.50, clay="dark")
    m["trim_coral"] = M(b, "trim_coral", "#D75E4D", rough=0.48, clay="dark")
    m["roof_coral"] = M(b, "roof_coral", "#D8624C", rough=0.42, coat=0.14, coat_rough=0.18, clay="main")
    m["roof_coral_dark"] = M(b, "roof_coral_dark", "#B84B3C", rough=0.46, clay="dark")
    m["roof_blue"] = M(b, "roof_blue", "#3D6DB2", rough=0.42, coat=0.14, coat_rough=0.18, clay="main")
    m["roof_blue_dark"] = M(b, "roof_blue_dark", "#2D548F", rough=0.46, clay="dark")
    m["roof_green"] = M(b, "roof_green", "#5C9A76", rough=0.48, coat=0.12, coat_rough=0.2, clay="main")
    m["roof_green_dark"] = M(b, "roof_green_dark", "#417B60", rough=0.5, clay="dark")
    m["door_teal"] = M(b, "door_teal", "#1E7B78", rough=0.42, coat=0.15, clay="dark")
    m["door_mustard"] = M(b, "door_mustard", "#E4A037", rough=0.48, clay="main")
    m["door_coral"] = M(b, "door_coral", "#D45A4B", rough=0.44, clay="main")
    m["stone_warm"] = M(b, "stone_warm", "#9B8A7B", rough=0.82, clay="dark")
    m["stone_light"] = M(b, "stone_light", "#B6A696", rough=0.78, clay="main")
    m["stone_cool"] = M(b, "stone_cool", "#8E96A1", rough=0.8, clay="dark")
    m["stone_dark"] = M(b, "stone_dark", "#6B635D", rough=0.84, clay="dark")
    m["stone_path"] = M(b, "stone_path", "#C2B094", rough=0.82, clay="main")
    m["stone_path_alt"] = M(b, "stone_path_alt", "#A9A49C", rough=0.8, clay="dark")
    m["wood_dark"] = M(b, "wood_dark", "#5D3D2B", rough=0.58, clay="dark")
    m["wood_oak"] = M(b, "wood_oak", "#A36F44", rough=0.62, clay="dark")
    m["wood_light"] = M(b, "wood_light", "#C99561", rough=0.58, clay="main")
    m["wood_deck"] = M(b, "wood_deck", "#B48054", rough=0.68, clay="dark")
    m["wood_deck_alt"] = M(b, "wood_deck_alt", "#9B6D48", rough=0.7, clay="dark")
    m["glass_window"] = M(b, "glass_window", "#23495E", rough=0.06, spec=0.85, coat=0.55,
                          coat_rough=0.04, lit=("#FFAD55", 2.5), clay="glass")
    m["glass_cool"] = M(b, "glass_cool", "#214A5C", rough=0.07, spec=0.8, coat=0.5,
                         clay="glass")
    m["lantern_glass"] = M(b, "lantern_glass", "#F6D59C", rough=0.13, spec=0.6,
                           lit=("#FFB45C", 5.2), clay="glass")
    m["lantern_glass_cool"] = M(b, "lantern_glass_cool", "#9DE9F7", rough=0.13, spec=0.6,
                                lit=("#75E2FF", 5.5), clay="glass")
    m["flame_outer"] = M(b, "flame_outer", "#FF8B3E", rough=0.5, lit=("#FF7220", 6.2), clay="glass")
    m["flame_inner"] = M(b, "flame_inner", "#FFD15C", rough=0.5, lit=("#FFC347", 11.0), clay="glass")
    m["ember"] = M(b, "ember", "#FF7A42", rough=0.5, lit=("#FF6A2E", 5.5), clay="glass")
    m["crystal"] = M(b, "crystal", "#83DDF3", rough=0.10, coat=0.45, coat_rough=0.03,
                     lit=("#6FE0FF", 7.0), clay="glass")
    m["crystal_dim"] = M(b, "crystal_dim", "#5AAFC9", rough=0.18, coat=0.3,
                         lit=("#59C7E8", 4.5), clay="glass")
    m["metal_dark"] = M(b, "metal_dark", "#3C3D44", rough=0.32, metal=0.82, clay="dark")
    m["metal_brass"] = M(b, "metal_brass", "#E0B25A", rough=0.22, metal=0.9, clay="dark")
    m["metal_copper"] = M(b, "metal_copper", "#C47A50", rough=0.27, metal=0.82, clay="dark")
    m["rope"] = M(b, "rope", "#D6BE95", rough=0.86, clay="main")
    m["smoke"] = M(b, "smoke", "#CFCAC2", rough=0.95, sheen=0.3, clay="paper")
    m["bubble"] = M(b, "bubble", "#FFF8EC", rough=0.68, spec=0.25, lit=("#FFF3DD", 0.22), clay="paper")
    m["ink"] = M(b, "ink", "#3A2B28", rough=0.55, clay="dark")
    m["heart"] = M(b, "heart", "#EC625C", rough=0.42, clay="main", lit=("#FF776B", 0.35))
    m["blush"] = M(b, "blush", "#EBA091", rough=0.72, clay="main")
    m["awning_coral"] = M(b, "awning_coral", "#E26A55", rough=0.72, sheen=0.15, clay="main")
    m["awning_cream"] = M(b, "awning_cream", "#F8E7C8", rough=0.74, sheen=0.15, clay="main")
    m["cafe_board"] = M(b, "cafe_board", "#F7E7C8", rough=0.62, clay="main")
    m["sign_text"] = M(b, "sign_text", "#5A3826", rough=0.58, clay="dark")
    m["chalkboard"] = M(b, "chalkboard", "#344E46", rough=0.78, clay="dark")
    m["chalk_white"] = M(b, "chalk_white", "#F2EEE4", rough=0.7, clay="paper")
    m["terracotta"] = M(b, "terracotta", "#B95F45", rough=0.78, clay="dark")
    m["soil"] = M(b, "soil", "#664836", rough=0.92, clay="dark")
    m["boat_hull"] = M(b, "boat_hull", "#D9674F", rough=0.42, coat=0.2, coat_rough=0.15, clay="main")
    m["boat_well"] = M(b, "boat_well", "#354B55", rough=0.5, clay="dark")
    m["boat_cream"] = M(b, "boat_cream", "#F4E7CF", rough=0.5, clay="main")
    m["planter_teal"] = M(b, "planter_teal", "#2D7D7D", rough=0.4, coat=0.2, clay="dark")
    m["planter_cream"] = M(b, "planter_cream", "#F1E0C3", rough=0.55, clay="main")
    m["ivy_a"] = M(b, "ivy_a", "#4A8A55", rough=0.72, clay="leaf")
    m["ivy_b"] = M(b, "ivy_b", "#71A85A", rough=0.72, clay="leaf")
    m["ivy_c"] = M(b, "ivy_c", "#3D7960", rough=0.72, clay="leaf")
    return m


# ---------------------------------------------------------------------------
# windows, doors, flower boxes
# ---------------------------------------------------------------------------
def tiny_flower(b, frame, name, loc, petal_mat, center_mat, stem_mat, scale=1.0, coll="village"):
    x, y, z = loc
    # stem
    b.cyl(name + "_stem", 0.012 * scale, 0.15 * scale, stem_mat, frame=frame,
          loc=(x, y, z + 0.075 * scale), segments=6, bevel=0.0, smooth=False, coll=coll)
    # leaves
    for sgn in (-1, 1):
        b.sphere(name + "_leaf", (0.042 * scale, 0.02 * scale, 0.022 * scale), stem_mat,
                 frame=frame, loc=(x + sgn * 0.035 * scale, y, z + 0.07 * scale),
                 rot=(0, sgn * 0.55, 0), subdiv=1, smooth=True, coll=coll)
    cz = z + 0.18 * scale
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        b.sphere(f"{name}_petal{k}", (0.034 * scale, 0.022 * scale, 0.048 * scale), petal_mat,
                 frame=frame, loc=(x + math.cos(a) * 0.042 * scale, y - 0.006, cz + math.sin(a) * 0.042 * scale),
                 rot=(0, -a + math.pi / 2, 0), subdiv=1, smooth=True, coll=coll)
    b.sphere(name + "_center", (0.030 * scale, 0.024 * scale, 0.030 * scale), center_mat,
             frame=frame, loc=(x, y - 0.022, cz), subdiv=1, smooth=True, coll=coll)


def add_flowerbox(b, m, frame, name, x, z, width, y_front, coll="village", palette=None):
    yb = y_front - 0.17
    b.box(name + "_planter", (width, 0.20, 0.16), m["wood_dark"], frame=frame,
          loc=(x, yb, z), bevel=0.04, segs=2, coll=coll)
    b.box(name + "_soil", (width - 0.06, 0.15, 0.035), m["soil"], frame=frame,
          loc=(x, yb, z + 0.085), bevel=0.015, segs=1, coll=coll)
    n = 4 if width > 0.5 else 3
    palette = palette or [
        (M(b, "flower_white", "#FFF8EC", rough=0.68, clay="paper"),
         M(b, "flower_yolk", "#FFD24F", rough=0.55, clay="glass")),
        (M(b, "flower_pink", "#F59DB2", rough=0.68, clay="main"),
         M(b, "flower_yolk", "#FFD24F", rough=0.55, clay="glass")),
        (M(b, "flower_blue", "#7CBAF0", rough=0.66, clay="glass"),
         M(b, "flower_yolk", "#FFD24F", rough=0.55, clay="glass")),
    ]
    stem = M(b, "stem_green", "#4F9658", rough=0.76, clay="leaf")
    for i in range(n):
        fx = x - width * 0.36 + (width * 0.72) * i / max(1, n - 1)
        petal, center = palette[i % len(palette)]
        tiny_flower(b, frame, f"{name}_fl{i}", (fx, yb - 0.01, z + 0.10), petal, center, stem,
                    scale=0.72, coll=coll)


def add_square_window(b, m, frame, name, x, z, w, h, y_front, trim_mat, shutter_mat=None,
                      flowerbox=False, glass_key="glass_window", coll="village"):
    fy = y_front - 0.035
    b.box(name + "_frame", (w + 0.17, 0.085, h + 0.17), trim_mat, frame=frame,
          loc=(x, fy, z), bevel=0.045, segs=2, coll=coll)
    b.box(name + "_glass", (w, 0.075, h), m[glass_key], frame=frame,
          loc=(x, fy - 0.048, z), bevel=0.035, segs=2, coll=coll)
    # chunky mullions
    b.box(name + "_mv", (0.05, 0.08, h), trim_mat, frame=frame,
          loc=(x, fy - 0.088, z), bevel=0.022, segs=1, coll=coll)
    b.box(name + "_mh", (w, 0.08, 0.05), trim_mat, frame=frame,
          loc=(x, fy - 0.088, z + 0.02), bevel=0.022, segs=1, coll=coll)
    # sill
    b.box(name + "_sill", (w + 0.26, 0.21, 0.08), trim_mat, frame=frame,
          loc=(x, fy - 0.055, z - h / 2 - 0.08), bevel=0.04, segs=2, coll=coll)
    if shutter_mat is not None:
        sw = w * 0.34
        for sgn in (-1, 1):
            sx = x + sgn * (w / 2 + 0.10 + sw / 2)
            b.box(f"{name}_shutter{sgn}", (sw, 0.075, h + 0.05), shutter_mat, frame=frame,
                  loc=(sx, fy - 0.01, z), bevel=0.035, segs=2, coll=coll)
            for slat in (-0.30, 0.0, 0.30):
                b.box(f"{name}_slat{sgn}_{slat}", (sw * 0.72, 0.035, 0.035),
                      shutter_mat, frame=frame, loc=(sx, fy - 0.062, z + slat * h),
                      bevel=0.012, segs=1, coll=coll)
    if flowerbox:
        add_flowerbox(b, m, frame, name + "_fbox", x, z - h / 2 - 0.19, w + 0.12,
                      y_front, coll=coll)


def add_round_window(b, m, frame, name, x, z, r, y_front, trim_mat, glass_key="glass_window", coll="village"):
    fy = y_front - 0.045
    b.cyl(name + "_glass", r, 0.075, m[glass_key], frame=frame,
          loc=(x, fy, z), rot=(math.pi / 2, 0, 0), segments=24, bevel=0.02, segs=2, smooth=True, coll=coll)
    b.torus(name + "_ring", r + 0.025, 0.055, trim_mat, frame=frame,
            loc=(x, fy - 0.02, z), rot=(math.pi / 2, 0, 0), major_seg=28, minor_seg=10, coll=coll)
    b.box(name + "_mv", (0.042, 0.07, 2 * r), trim_mat, frame=frame,
          loc=(x, fy - 0.075, z), bevel=0.018, segs=1, coll=coll)
    b.box(name + "_mh", (2 * r, 0.07, 0.042), trim_mat, frame=frame,
          loc=(x, fy - 0.075, z), bevel=0.018, segs=1, coll=coll)


def add_door(b, m, frame, name, x, y_front, door_w, door_h, door_mat, trim_mat, knob_mat,
             step_mat=None, mat_mat=None, coll="village"):
    zc = 0.145 + door_h / 2
    b.box(name + "_frame", (door_w + 0.19, 0.09, door_h + 0.20), trim_mat, frame=frame,
          loc=(x, y_front - 0.03, zc + 0.02), bevel=0.055, segs=2, coll=coll)
    b.box(name + "_leaf", (door_w, 0.085, door_h), door_mat, frame=frame,
          loc=(x, y_front - 0.085, zc), bevel=0.075, segs=2, coll=coll)
    # door window
    b.box(name + "_win", (door_w * 0.56, 0.05, door_h * 0.30), m["glass_window"], frame=frame,
          loc=(x, y_front - 0.13, 0.145 + door_h * 0.685), bevel=0.035, segs=2, coll=coll)
    b.box(name + "_winv", (0.038, 0.055, door_h * 0.30), trim_mat, frame=frame,
          loc=(x, y_front - 0.158, 0.145 + door_h * 0.685), bevel=0.014, segs=1, coll=coll)
    b.box(name + "_winh", (door_w * 0.56, 0.055, 0.038), trim_mat, frame=frame,
          loc=(x, y_front - 0.158, 0.145 + door_h * 0.685), bevel=0.014, segs=1, coll=coll)
    # lower inset panel
    b.box(name + "_panel", (door_w * 0.62, 0.04, door_h * 0.25), trim_mat, frame=frame,
          loc=(x, y_front - 0.124, 0.145 + door_h * 0.27), bevel=0.04, segs=2, coll=coll)
    # knob
    b.sphere(name + "_knob", (0.047, 0.042, 0.047), knob_mat, frame=frame,
             loc=(x + door_w * 0.31, y_front - 0.152, 0.145 + door_h * 0.46), subdiv=1, smooth=True, coll=coll)
    # chunky two-level stone stoop reaching into the ground
    b.box(name + "_step_hi", (door_w + 0.14, 0.30, 0.30), step_mat or m["stone_light"], frame=frame,
          loc=(x, y_front - 0.16, 0.02), bevel=0.045, segs=2, coll=coll)
    b.box(name + "_step_lo", (door_w + 0.40, 0.52, 0.42), step_mat or m["stone_path"], frame=frame,
          loc=(x, y_front - 0.36, -0.10), bevel=0.06, segs=2, coll=coll)
    if mat_mat is not None:
        b.box(name + "_doormat", (door_w * 0.72, 0.27, 0.025), mat_mat, frame=frame,
              loc=(x, y_front - 0.36, 0.115), bevel=0.025, segs=1, coll=coll)


# ---------------------------------------------------------------------------
# generic cottage shell
# ---------------------------------------------------------------------------
def build_cottage_shell(b, m, name, u, v, yaw, w, d, wall_h, roof_h,
                        wall_mat, roof_mat, roof_dark, trim_mat, door_mat, knob_mat,
                        door_x, door_w=0.46, door_h=0.86, windows=(), round_window=None,
                        chimney=None, doormat_mat=None, coll="village", door_inset=0.0,
                        face_target=None):
    frame = b.frame(u, v, extra=-0.02, yaw=yaw, face_target=face_target)
    e = 0.18
    th = 0.12
    zt = 0.14 + wall_h
    tan_a = roof_h / (w / 2.0)
    alpha = math.atan(tan_a)

    # deep chunky foundation + corner stones
    b.box(name + "_foundation", (w + 0.18, d + 0.16, 0.54), m["stone_warm"], frame=frame,
          loc=(0, 0, -0.10), bevel=0.09, segs=2, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(f"{name}_cornerstone_{sx}_{sy}", (0.32, 0.30, 0.30), m["stone_light"], frame=frame,
                  loc=(sx * (w / 2 + 0.015), sy * (d / 2 + 0.01), 0.02), bevel=0.075, segs=2, coll=coll)
    # a few protruding foundation stones along the front
    for i, fx in enumerate((-0.42, 0.12, 0.55)):
        b.box(f"{name}_fstone{i}", (0.34, 0.13, 0.18), m["stone_cool"] if i % 2 else m["stone_light"],
              frame=frame, loc=(fx * w, -d / 2 - 0.10, -0.07), bevel=0.055, segs=2, coll=coll)

    # plaster wall
    b.box(name + "_wall", (w, d, wall_h), wall_mat, frame=frame,
          loc=(0, 0, 0.14 + wall_h / 2), bevel=0.085, segs=3, coll=coll)
    # base trim band and corner boards on the facade
    b.box(name + "_basetrim", (w + 0.07, 0.09, 0.085), trim_mat, frame=frame,
          loc=(0, -d / 2 - 0.035, 0.19), bevel=0.03, segs=2, coll=coll)
    for sx in (-1, 1):
        b.box(f"{name}_cornerboard{sx}", (0.10, 0.085, wall_h - 0.05), trim_mat, frame=frame,
              loc=(sx * (w / 2 - 0.015), -d / 2 - 0.032, 0.18 + wall_h / 2), bevel=0.032, segs=2, coll=coll)
    b.box(name + "_eaveband", (w + 0.06, 0.09, 0.085), trim_mat, frame=frame,
          loc=(0, -d / 2 - 0.032, zt - 0.015), bevel=0.032, segs=2, coll=coll)

    # gable prism
    apex_z = zt + roof_h - 0.045
    verts = [
        (-w / 2, -d / 2, zt), (w / 2, -d / 2, zt), (0, -d / 2, apex_z),
        (-w / 2, d / 2, zt), (w / 2, d / 2, zt), (0, d / 2, apex_z),
    ]
    faces = [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]
    b.prism(name + "_gable", verts, faces, wall_mat, frame=frame, bevel=0.035, segs=2,
            smooth=False, coll=coll)

    # roof slabs, tile battens, fascia, ridge cap
    for sign in (-1, 1):
        R = Vector((0.0, 0.0, zt + roof_h))
        E = Vector((sign * (w / 2 + e), 0.0, zt - tan_a * e))
        seg = E - R
        L = seg.length
        dv = seg / L
        n = Vector((-sign * dv.z, 0.0, sign * dv.x))
        pc = (R + E) * 0.5 - n * (th * 0.5)
        b.box(f"{name}_roof_{sign}", (L + 0.08, d + 2 * e + 0.08, th), roof_mat, frame=frame,
              loc=pc, rot=(0, sign * alpha, 0), bevel=0.055, segs=2, coll=coll)
        for j, frac in enumerate((0.26, 0.48, 0.70, 0.91)):
            pt = R + dv * (L * frac) + n * (th * 0.5 + 0.008)
            b.box(f"{name}_roofbatten_{sign}_{j}", (0.07, d + 2 * e - 0.10, 0.04), roof_dark,
                  frame=frame, loc=pt, rot=(0, sign * alpha, 0), bevel=0.022, segs=1, coll=coll)
        pf = E - n * 0.04 + dv * 0.015
        b.box(f"{name}_fascia_{sign}", (0.115, d + 2 * e + 0.02, 0.11), trim_mat, frame=frame,
              loc=pf, rot=(0, sign * alpha, 0), bevel=0.035, segs=2, coll=coll)
    # a chunky copper finial where the ridge meets the front gable
    b.cyl(name + "_finial", 0.072, 0.14, m["metal_copper"], frame=frame,
          loc=(0, -d / 2 - e - 0.075, zt + roof_h + 0.06), rot=(math.pi / 2, 0, 0),
          segments=16, bevel=0.028, segs=2, smooth=True, coll=coll)

    b.box(name + "_ridgecap", (0.16, d + 2 * e + 0.10, 0.12), roof_dark, frame=frame,
          loc=(0, 0, zt + roof_h + 0.055), bevel=0.055, segs=2, coll=coll)

    # windows / round attic window / door
    window_worlds = []
    for spec in windows:
        add_square_window(b, m, frame, name + "_" + spec["name"], spec["x"], spec["z"], spec["w"], spec["h"],
                          -d / 2, m[spec.get("trim", "trim_cream")], m.get(spec.get("shutter", ""), None),
                          flowerbox=spec.get("flowerbox", False), glass_key=spec.get("glass", "glass_window"),
                          coll=coll)
        window_worlds.append(frame @ Vector((spec["x"], -d / 2 - 0.35, spec["z"])))
    if round_window is not None:
        rw = round_window
        add_round_window(b, m, frame, name + "_atticwin", rw["x"], rw["z"], rw["r"], -d / 2,
                         m[rw.get("trim", "trim_cream")], rw.get("glass", "glass_window"), coll=coll)
        window_worlds.append(frame @ Vector((rw["x"], -d / 2 - 0.35, rw["z"])))
    add_door(b, m, frame, name + "_door", door_x, -d / 2, door_w, door_h, door_mat, trim_mat, knob_mat,
             step_mat=m["stone_light"], mat_mat=doormat_mat, coll=coll)
    door_world = frame @ Vector((door_x, -d / 2 - 0.55, 0.2))

    # chimney + stylised smoke puffs
    smoke_tops = []
    if chimney is not None:
        cx, cy, ch_h = chimney
        roof_z = zt + roof_h - tan_a * abs(cx)
        cw = 0.36
        ctop = roof_z - 0.025 + ch_h
        b.box(name + "_chimney", (cw, cw, ch_h + 0.45), m["stone_warm"], frame=frame,
              loc=(cx, cy, roof_z - 0.25 + ch_h / 2), bevel=0.065, segs=2, coll=coll)
        b.box(name + "_chimney_cap", (cw + 0.14, cw + 0.14, 0.10), m["stone_light"], frame=frame,
              loc=(cx, cy, ctop + 0.05), bevel=0.045, segs=2, coll=coll)
        b.cyl(name + "_chimney_pot", 0.095, 0.17, m["terracotta"], frame=frame,
              loc=(cx, cy, ctop + 0.17), segments=14, bevel=0.03, segs=2, smooth=True, coll=coll)
        top_z = ctop + 0.27
        for i, (dx, dy, dz, rr) in enumerate([(0.025, 0.02, 0.12, 0.048), (0.075, 0.0, 0.25, 0.060),
                                              (0.145, -0.02, 0.39, 0.072)]):
            b.sphere(f"{name}_smoke{i}", (rr, rr * 0.92, rr * 0.9), m["smoke"], frame=frame,
                     loc=(cx + dx, cy + dy, top_z + dz), subdiv=2, smooth=True, coll=coll)
            smoke_tops.append(frame @ Vector((cx + dx, cy + dy, top_z + dz)))

    meta = {
        "frame": frame, "w": w, "d": d, "zt": zt, "roof_h": roof_h, "tan_a": tan_a,
        "alpha": alpha, "door_x": door_x, "window_worlds": window_worlds,
        "door_world": door_world, "smoke_tops": smoke_tops, "e": e, "th": th,
    }
    return meta


# ---------------------------------------------------------------------------
# three specific cottages
# ---------------------------------------------------------------------------
def build_house_h1(b, m, u=-4.20, v=-0.50, yaw=-4.0, detail=False, face_target=None):
    meta = build_cottage_shell(
        b, m, "House_H1_Maple", u, v, yaw, w=2.35, d=1.65, wall_h=1.18, roof_h=0.94,
        wall_mat=m["wall_cream"], roof_mat=m["roof_coral"], roof_dark=m["roof_coral_dark"],
        trim_mat=m["trim_cream"], door_mat=m["door_teal"], knob_mat=m["metal_brass"],
        door_x=-0.56, door_w=0.46, door_h=0.86,
        windows=[{"name": "frontwin", "x": 0.54, "z": 0.84, "w": 0.54, "h": 0.48,
                  "trim": "trim_cream", "shutter": "trim_teal", "flowerbox": True}],
        round_window={"x": 0.0, "z": 1.18 + 0.18 + 0.94 * 0.44, "r": 0.145, "trim": "trim_cream"},
        chimney=(-0.76, 0.30, 0.72), doormat_mat=m["trim_teal"], coll="village",
        face_target=face_target,
    )
    frame = meta["frame"]
    # copper bracket for the little hanging lantern beside the door
    b.box("H1_door_lamp_arm", (0.06, 0.32, 0.055), m["metal_dark"], frame=frame,
          loc=(-1.02, -meta["d"] / 2 - 0.17, 1.34), bevel=0.022, segs=1, coll="village")
    b.beam_between("H1_door_lamp_brace", (-1.02, -meta["d"] / 2, 1.20),
                   (-1.02, -meta["d"] / 2 - 0.20, 1.33), 0.04, 0.04, m["metal_dark"],
                   frame=frame, bevel=0.015, coll="village")
    meta["door_lamp_world"] = frame @ Vector((-1.02, -meta["d"] / 2 - 0.32, 0.86))
    meta["door_lamp_hang"] = frame @ Vector((-1.02, -meta["d"] / 2 - 0.32, 1.33))
    if detail:
        # window planter with bright blossoms (extra at step 6)
        add_flowerbox(b, m, frame, "H1_side_planter", 1.02, 0.68, 0.42, -meta["d"] / 2,
                      coll="village", palette=[
                          (M(b, "flower_poppy", "#F06A58", rough=0.66, clay="main"),
                           M(b, "flower_yolk", "#FFD24F", rough=0.55, clay="glass")),
                          (M(b, "flower_white", "#FFF8EC", rough=0.68, clay="paper"),
                           M(b, "flower_yolk", "#FFD24F", rough=0.55, clay="glass")),
                      ])
        # climbing ivy on the left corner of the facade
        rng = random.Random(42)
        ivy_mats = [m["ivy_a"], m["ivy_b"], m["ivy_c"]]
        for i in range(15):
            t = i / 14.0
            lx = -meta["w"] / 2 + 0.12 + 0.22 * math.sin(t * 5.0 + 0.4) + rng.uniform(-0.10, 0.10)
            lz = 0.28 + 0.92 * t + rng.uniform(-0.07, 0.07)
            ly = -meta["d"] / 2 - 0.075
            mat = ivy_mats[i % 3]
            b.sphere(f"H1_ivy_{i}", (0.11 + rng.uniform(0, 0.05), 0.035, 0.095 + rng.uniform(0, 0.04)), mat,
                     frame=frame, loc=(lx, ly, lz), rot=(0, random.Random(i).uniform(-0.7, 0.7),
                                                           rng.uniform(-0.5, 0.5)),
                     subdiv=1, smooth=True, coll="village")
    return meta


def build_house_h2(b, m, u=-4.35, v=-3.50, yaw=4.0, detail=False, face_target=None):
    meta = build_cottage_shell(
        b, m, "House_H2_Bluebird", u, v, yaw, w=1.95, d=1.46, wall_h=1.00, roof_h=0.80,
        wall_mat=m["wall_butter"], roof_mat=m["roof_blue"], roof_dark=m["roof_blue_dark"],
        trim_mat=m["trim_cream"], door_mat=m["door_mustard"], knob_mat=m["metal_brass"],
        door_x=0.43, door_w=0.44, door_h=0.82,
        windows=[{"name": "frontwin", "x": -0.36, "z": 0.73, "w": 0.45, "h": 0.41,
                  "trim": "trim_cream", "shutter": "trim_blue", "flowerbox": True}],
        chimney=(0.58, 0.22, 0.66), doormat_mat=m["trim_blue"], coll="village",
        face_target=face_target,
    )
    frame = meta["frame"]
    # diamond attic vent, painted blue
    b.box("H2_gable_diamond", (0.26, 0.075, 0.26), m["trim_blue"], frame=frame,
          loc=(0.0, -meta["d"] / 2 - 0.035, meta["zt"] + meta["roof_h"] * 0.44),
          rot=(0, math.pi / 4, 0), bevel=0.045, segs=2, coll="village")
    b.box("H2_gable_diamond_in", (0.15, 0.09, 0.15), m["wood_dark"], frame=frame,
          loc=(0.0, -meta["d"] / 2 - 0.045, meta["zt"] + meta["roof_h"] * 0.44),
          rot=(0, math.pi / 4, 0), bevel=0.035, segs=2, coll="village")
    if detail:
        # blue-and-cream striped awning over the door? keep it simpler: window herb box and wall lantern
        add_flowerbox(b, m, frame, "H2_door_planter", 0.45, 0.63, 0.38, -meta["d"] / 2,
                      coll="village", palette=[
                          (M(b, "flower_pink", "#F59DB2", rough=0.68, clay="main"),
                           M(b, "flower_yolk", "#FFD24F", rough=0.55, clay="glass")),
                          (M(b, "flower_blue", "#7CBAF0", rough=0.66, clay="glass"),
                           M(b, "flower_yolk", "#FFD24F", rough=0.55, clay="glass")),
                      ])
    return meta


def build_house_h3_cafe(b, m, u=-0.85, v=-3.95, yaw=-3.0, detail=False, face_target=None):
    meta = build_cottage_shell(
        b, m, "House_H3_Cafe", u, v, yaw, w=2.15, d=1.46, wall_h=1.04, roof_h=0.83,
        wall_mat=m["wall_peach"], roof_mat=m["roof_green"], roof_dark=m["roof_green_dark"],
        trim_mat=m["trim_cream"], door_mat=m["door_coral"], knob_mat=m["metal_brass"],
        door_x=0.66, door_w=0.44, door_h=0.83,
        windows=[{"name": "shopwin", "x": -0.30, "z": 0.79, "w": 0.96, "h": 0.50,
                  "trim": "trim_cream", "shutter": None, "flowerbox": False, "glass": "glass_window"}],
        round_window={"x": 0.0, "z": 1.18 + 0.83 * 0.43, "r": 0.135, "trim": "trim_cream"},
        chimney=(0.80, 0.30, 0.62), doormat_mat=m["trim_coral"], coll="village",
        face_target=face_target,
    )
    frame = meta["frame"]
    d = meta["d"]
    fy = -d / 2
    # striped awning over the shop window
    n_strips = 7
    aw_w = 1.32
    strip_w = aw_w / n_strips
    tilt = math.radians(21)
    for i in range(n_strips):
        sx = -0.30 - aw_w / 2 + strip_w * (i + 0.5)
        mat = m["awning_coral"] if i % 2 == 0 else m["awning_cream"]
        b.box(f"H3_awning_{i}", (strip_w + 0.012, 0.58, 0.04), mat, frame=frame,
              loc=(sx, fy - 0.25, 1.19), rot=(tilt, 0, 0), bevel=0.022, segs=2, coll="village")
    b.box("H3_awning_rail", (aw_w + 0.06, 0.055, 0.065), m["wood_dark"], frame=frame,
          loc=(-0.30, fy - 0.52, 1.065), bevel=0.022, segs=1, coll="village")
    for sgn in (-1, 1):
        b.beam_between(f"H3_awning_bracket{sgn}", (-0.30 + sgn * (aw_w / 2 - 0.03), fy, 1.16),
                       (-0.30 + sgn * (aw_w / 2 - 0.03), fy - 0.48, 1.065), 0.045, 0.045,
                       m["metal_dark"], frame=frame, bevel=0.018, coll="village")
        # scallop valance tabs
        for k in range(3):
            vx = -0.30 + sgn * (0.26 + k * 0.22)
            b.box(f"H3_valance_{sgn}_{k}", (0.16, 0.035, 0.12), m["awning_coral"] if k % 2 == 0 else m["awning_cream"],
                  frame=frame, loc=(vx, fy - 0.545, 1.02), bevel=0.035, segs=2, coll="village")
    # two potted shrubs beside the café door and window
    for i, (px, pz, pcol) in enumerate([(-1.02, 0.07, "planter_teal"), (1.00, 0.065, "planter_cream")]):
        b.box(f"H3_pot{i}", (0.28, 0.28, 0.28), m[pcol], frame=frame,
              loc=(px, fy - 0.17, pz), bevel=0.09, segs=2, coll="village")
        b.box(f"H3_pot_rim{i}", (0.33, 0.33, 0.075), m[pcol], frame=frame,
              loc=(px, fy - 0.17, pz + 0.15), bevel=0.035, segs=2, coll="village")
        for k in range(3):
            a = k * 2 * math.pi / 3 + 0.4
            b.sphere(f"H3_pot_leaf{i}_{k}", (0.115, 0.11, 0.135),
                     m["ivy_b"] if k % 2 else m["ivy_a"], frame=frame,
                     loc=(px + math.cos(a) * 0.09, fy - 0.17 + math.sin(a) * 0.07, pz + 0.31 + 0.025 * k),
                     subdiv=2, smooth=True, coll="village")
        tiny_flower(b, frame, f"H3_pot_flower{i}", (px, fy - 0.22, pz + 0.32),
                    M(b, "flower_pink", "#F59DB2", rough=0.68, clay="main"),
                    M(b, "flower_yolk", "#FFD24F", rough=0.55, clay="glass"),
                    M(b, "stem_green", "#4F9658", rough=0.76, clay="leaf"), scale=0.95, coll="village")
    # hanging CAFÉ sign
    if detail:
        bx, bz = 1.05, 1.13
        b.beam_between("H3_sign_arm", (0.80, fy, bz + 0.05), (1.22, fy - 0.44, bz + 0.05), 0.065, 0.055,
                       m["wood_dark"], frame=frame, bevel=0.022, coll="village")
        b.beam_between("H3_sign_brace", (0.84, fy, bz - 0.22), (1.08, fy - 0.26, bz + 0.03), 0.045, 0.04,
                       m["wood_dark"], frame=frame, bevel=0.018, coll="village")
        for k, cy in enumerate((fy - 0.16, fy - 0.38)):
            b.cyl(f"H3_sign_chain{k}", 0.014, 0.15, m["metal_dark"], frame=frame,
                  loc=(1.145, cy, bz - 0.075), segments=8, bevel=0.0, smooth=True, coll="village")
        b.box("H3_sign_board", (0.62, 0.065, 0.42), m["cafe_board"], frame=frame,
              loc=(1.145, fy - 0.27, bz - 0.30), bevel=0.075, segs=3, coll="village")
        b.box("H3_sign_border_t", (0.68, 0.05, 0.06), m["wood_dark"], frame=frame,
              loc=(1.145, fy - 0.305, bz - 0.105), bevel=0.025, segs=1, coll="village")
        b.box("H3_sign_border_b", (0.68, 0.05, 0.06), m["wood_dark"], frame=frame,
              loc=(1.145, fy - 0.305, bz - 0.495), bevel=0.025, segs=1, coll="village")
        b.text("H3_sign_text", "CAFÉ", m["sign_text"], frame=frame,
               loc=(1.145, fy - 0.34, bz - 0.30), rot=(math.pi / 2, 0, 0), size=0.17, extrude=0.014,
               bevel_depth=0.0015, coll="village")
        for sgn in (-1, 1):
            b.sphere(f"H3_sign_berry{sgn}", (0.03, 0.028, 0.03), m["heart"], frame=frame,
                     loc=(1.145 + sgn * 0.035, fy - 0.345, bz - 0.465), subdiv=2, smooth=True, coll="village")
    meta["fy"] = fy
    return meta


# ---------------------------------------------------------------------------
# characters
# ---------------------------------------------------------------------------
def _char_mats(b):
    c = {}
    c["skin_a"] = M(b, "skin_a", "#F0BE94", rough=0.52, spec=0.38, clay="main")
    c["skin_b"] = M(b, "skin_b", "#C9895F", rough=0.52, spec=0.38, clay="main")
    c["skin_c"] = M(b, "skin_c", "#E9B184", rough=0.52, spec=0.38, clay="main")
    c["skin_dark"] = M(b, "skin_nose", "#D89A70", rough=0.55, clay="main")
    c["hair_brown"] = M(b, "hair_brown", "#4A2F23", rough=0.50, clay="dark")
    c["hair_plum"] = M(b, "hair_plum", "#4B2B3A", rough=0.48, clay="dark")
    c["hair_honey"] = M(b, "hair_honey", "#B9783F", rough=0.52, clay="dark")
    c["eye"] = M(b, "eye_black", "#1D1A1B", rough=0.22, spec=0.6, clay="dark")
    c["eye_white"] = M(b, "eye_white", "#F8F5EB", rough=0.25, clay="paper")
    c["mouth"] = M(b, "mouth_dark", "#5A2A2C", rough=0.55, clay="dark")
    c["lip"] = M(b, "lip_rosy", "#B85058", rough=0.52, clay="main")
    c["tongue"] = M(b, "tongue", "#D97777", rough=0.6, clay="main")
    c["beanie"] = M(b, "beanie_teal", "#2B7A7A", rough=0.74, sheen=0.25, clay="leaf")
    c["beanie_light"] = M(b, "beanie_teal_light", "#4B9E96", rough=0.74, sheen=0.25, clay="leaf")
    c["pom"] = M(b, "pom_cream", "#F6E7CC", rough=0.82, clay="paper")
    c["sweater"] = M(b, "sweater_mustard", "#EBB347", rough=0.74, sheen=0.2, clay="main")
    c["sweater_rib"] = M(b, "sweater_mustard_rib", "#D69A31", rough=0.76, sheen=0.2, clay="main")
    c["navy"] = M(b, "pants_navy", "#2D4567", rough=0.72, clay="dark")
    c["boot_brown"] = M(b, "boots_brown", "#6B452B", rough=0.52, clay="dark")
    c["sole"] = M(b, "shoe_sole", "#3E3A38", rough=0.7, clay="dark")
    c["jacket_coral"] = M(b, "jacket_coral", "#E56552", rough=0.62, sheen=0.22, clay="main")
    c["jacket_rib"] = M(b, "jacket_coral_dark", "#C94E42", rough=0.66, sheen=0.2, clay="dark")
    c["cream"] = M(b, "cloth_cream", "#F7EBD4", rough=0.75, clay="paper")
    c["teal_dark"] = M(b, "pants_teal", "#285F68", rough=0.7, clay="dark")
    c["shoes_white"] = M(b, "boots_white", "#F3EFE5", rough=0.45, clay="paper")
    c["satchel"] = M(b, "satchel_mustard", "#D99A37", rough=0.6, clay="main")
    c["scarf_coral"] = M(b, "scarf_coral", "#E4564A", rough=0.82, sheen=0.35, clay="main")
    c["scarf_teal"] = M(b, "scarf_teal", "#2F7C7C", rough=0.82, sheen=0.35, clay="leaf")
    c["raincoat"] = M(b, "raincoat_mint", "#57C4AA", rough=0.34, coat=0.35, coat_rough=0.12, clay="leaf")
    c["raincoat_dark"] = M(b, "raincoat_mint_dark", "#3FA48D", rough=0.4, coat=0.25, clay="leaf")
    c["boots_yellow"] = M(b, "boots_yellow", "#F4C34B", rough=0.38, coat=0.15, clay="glass")
    c["leggings"] = M(b, "leggings_orange", "#E58A45", rough=0.74, clay="main")
    c["mug"] = M(b, "mug_cream", "#F0E3CD", rough=0.28, clay="paper")
    c["coffee"] = M(b, "coffee", "#4A2E22", rough=0.3, clay="dark")
    c["button"] = M(b, "button_cream", "#F7E9CF", rough=0.4, clay="paper")
    c["glasses"] = M(b, "glasses_frame", "#2B3038", rough=0.22, metal=0.6, clay="dark")
    c["blush"] = M(b, "blush", "#EBA091", rough=0.72, clay="main")
    c["metal_brass"] = M(b, "metal_brass", "#E0B25A", rough=0.22, metal=0.9, clay="dark")
    return c


def _mirror(v, sx):
    return (v[0] * sx, v[1], v[2])


def build_character(b, c, name, u, v, face_target, scale=0.9, look="a", detail=False):
    """Build a chunky Roblox-style villager. Local normalized height ~1.45*scale."""
    if face_target is None:
        base_frame = b.frame(u, v, extra=-0.012)
    else:
        base_frame = b.frame(u, v, extra=-0.012, face_target=face_target)
    frame = base_frame @ Matrix.Scale(scale, 4)
    coll = "characters"
    is_child = look == "c"

    # --- body proportions (normalised) ----------------------------------------
    leg_top = 0.48
    torso_z = 0.68
    head_c = 1.115
    head_dims = (0.43, 0.36, 0.365) if is_child else (0.405, 0.35, 0.36)

    # shoes + soles
    if look == "a":
        shoe_mat, leg_mat, sole_mat = c["boot_brown"], c["navy"], c["sole"]
    elif look == "b":
        shoe_mat, leg_mat, sole_mat = c["shoes_white"], c["cream"], c["teal_dark"]
    else:
        shoe_mat, leg_mat, sole_mat = c["boots_yellow"], c["leggings"], c["boot_brown"]
    for sx in (-1, 1):
        lx = sx * 0.12
        b.box(f"{name}_shoe_{sx}", (0.18, 0.30, 0.14), shoe_mat, frame=frame,
              loc=(lx, -0.045, 0.10), bevel=0.065, segs=3, smooth=True, coll=coll)
        b.box(f"{name}_sole_{sx}", (0.20, 0.32, 0.055), sole_mat, frame=frame,
              loc=(lx, -0.045, 0.032), bevel=0.035, segs=2, smooth=True, coll=coll)
        b.box(f"{name}_leg_{sx}", (0.175, 0.205, 0.36), leg_mat, frame=frame,
              loc=(lx, 0.0, 0.31), bevel=0.06, segs=3, smooth=True, coll=coll)
        if look == "a":
            # rolled trouser cuffs
            b.box(f"{name}_cuff_{sx}", (0.195, 0.225, 0.075), c["navy"], frame=frame,
                  loc=(lx, 0.0, 0.19), bevel=0.035, segs=2, smooth=True, coll=coll)
        if look == "c":
            # bright rain-boot cuffs
            b.box(f"{name}_bootcuff_{sx}", (0.20, 0.23, 0.085), c["boots_yellow"], frame=frame,
                  loc=(lx, -0.01, 0.20), bevel=0.04, segs=2, smooth=True, coll=coll)

    # torso
    if look == "a":
        torso_mat = c["sweater"]
    elif look == "b":
        torso_mat = c["jacket_coral"]
    else:
        torso_mat = c["raincoat"]
    b.box(name + "_torso", (0.48, 0.29, 0.45), torso_mat, frame=frame,
          loc=(0, 0, torso_z), bevel=0.095, segs=3, smooth=True, coll=coll)

    # outfit details on torso
    if look == "a":
        # sweater ribbing at hem + two buttons + cream collar
        b.box(name + "_hem", (0.49, 0.30, 0.085), c["sweater_rib"], frame=frame,
              loc=(0, 0, 0.505), bevel=0.04, segs=2, smooth=True, coll=coll)
        for k in range(2):
            b.sphere(f"{name}_btn{k}", (0.030, 0.022, 0.030), c["button"], frame=frame,
                     loc=(0.0, -0.155, 0.80 - k * 0.11), subdiv=1, smooth=True, coll=coll)
        # teal scarf wrapped around the neck and a little tail
        b.torus(name + "_scarf", 0.155, 0.062, c["scarf_teal"], frame=frame,
                loc=(0, -0.005, 0.93), rot=(0.08, 0, 0), major_seg=26, minor_seg=10,
                scale=(1.0, 1.08, 1.0), coll=coll)
        b.box(name + "_scarftail", (0.105, 0.07, 0.27), c["scarf_teal"], frame=frame,
              loc=(0.15, -0.155, 0.80), rot=(0.12, 0.1, 0.12), bevel=0.04, segs=2, smooth=True, coll=coll)
    elif look == "b":
        # puffer jacket quilting, cream collar, zipper, pockets, satchel
        for k, zz in enumerate((0.58, 0.70, 0.82)):
            b.box(f"{name}_quilt{k}", (0.50, 0.30, 0.045), c["jacket_rib"], frame=frame,
                  loc=(0, 0, zz), bevel=0.03, segs=2, smooth=True, coll=coll)
        b.box(name + "_zipper", (0.035, 0.035, 0.40), c["jacket_rib"], frame=frame,
              loc=(0, -0.155, 0.69), bevel=0.015, segs=1, smooth=True, coll=coll)
        for sx in (-1, 1):
            b.box(f"{name}_pocket{sx}", (0.13, 0.035, 0.10), c["jacket_rib"], frame=frame,
                  loc=(sx * 0.135, -0.153, 0.59), bevel=0.035, segs=2, smooth=True, coll=coll)
        b.torus(name + "_collar", 0.155, 0.060, c["cream"], frame=frame,
                loc=(0, -0.005, 0.925), rot=(0.08, 0, 0), major_seg=26, minor_seg=10,
                scale=(1.0, 1.05, 1.0), coll=coll)
        # crossbody bag: strap + little pouch on the camera side
        b.beam_between(name + "_bagstrap", (-0.21, -0.14, 0.88), (0.205, -0.17, 0.54), 0.055, 0.03,
                       c["satchel"], frame=frame, bevel=0.018, smooth=True, coll=coll)
        b.box(name + "_bag", (0.20, 0.10, 0.18), c["satchel"], frame=frame,
              loc=(0.24, -0.155, 0.51), bevel=0.065, segs=3, smooth=True, coll=coll)
        b.box(name + "_bagflap", (0.17, 0.045, 0.085), c["satchel"], frame=frame,
              loc=(0.24, -0.205, 0.55), bevel=0.04, segs=2, smooth=True, coll=coll)
        b.sphere(name + "_bagbutton", (0.026, 0.018, 0.026), c["metal_brass"], frame=frame,
                 loc=(0.24, -0.233, 0.535), subdiv=1, smooth=True, coll=coll)
    else:
        # raincoat buttons + coral scarf + hood ears
        for k in range(3):
            b.sphere(f"{name}_btn{k}", (0.033, 0.024, 0.033), c["button"], frame=frame,
                     loc=(0.0, -0.157, 0.81 - k * 0.115), subdiv=1, smooth=True, coll=coll)
        b.torus(name + "_scarf", 0.135, 0.055, c["scarf_coral"], frame=frame,
                loc=(0, -0.01, 0.925), rot=(0.08, 0, 0), major_seg=24, minor_seg=9,
                scale=(1.0, 1.05, 1.0), coll=coll)
        b.box(name + "_scarftail", (0.095, 0.06, 0.22), c["scarf_coral"], frame=frame,
              loc=(-0.13, -0.16, 0.82), rot=(0.1, -0.1, -0.12), bevel=0.035, segs=2, smooth=True, coll=coll)
        # raindrop-ish pocket patches
        for sx in (-1, 1):
            b.box(f"{name}_pocket{sx}", (0.12, 0.03, 0.095), c["raincoat_dark"], frame=frame,
                  loc=(sx * 0.145, -0.15, 0.59), bevel=0.035, segs=2, smooth=True, coll=coll)

    # arms: two-segment chunky limbs
    if look == "a":
        shoulder_mat, forearm_mat, hand_mat = c["sweater"], c["sweater"], c["skin_a"]
        # local -X arm is the camera-side arm when A turns toward B -> raised, waving
        arms = [
            (1, (0.30, 0.0, 0.835), (0.365, -0.06, 0.65), (0.39, -0.13, 0.49)),   # relaxed
            (-1, (-0.30, 0.0, 0.835), (-0.465, -0.05, 0.83), (-0.575, -0.12, 0.985)),  # gesture
        ]
    elif look == "b":
        shoulder_mat, forearm_mat, hand_mat = c["jacket_coral"], c["jacket_coral"], c["skin_b"]
        arms = [
            (1, (0.30, 0.0, 0.835), (0.37, -0.10, 0.66), (0.22, -0.27, 0.72)),   # holds mug
            (-1, (-0.30, 0.0, 0.835), (-0.365, -0.06, 0.65), (-0.39, -0.13, 0.49)),
        ]
    else:
        shoulder_mat, forearm_mat, hand_mat = c["raincoat"], c["raincoat"], c["skin_c"]
        arms = [
            (1, (0.275, 0.0, 0.83), (0.39, -0.06, 0.72), (0.44, -0.15, 0.60)),
            (-1, (-0.275, 0.0, 0.83), (-0.43, -0.05, 0.91), (-0.44, -0.13, 1.06)),  # waving
        ]
    hand_positions = {}
    for idx, (sx, S, E, H) in enumerate(arms):
        b.beam_between(f"{name}_arm_upper{idx}", S, E, 0.145, 0.20, shoulder_mat, frame=frame,
                       bevel=0.055, segs=3, smooth=True, coll=coll)
        b.sphere(f"{name}_elbow{idx}", (0.088, 0.095, 0.09), shoulder_mat, frame=frame,
                 loc=E, subdiv=2, smooth=True, coll=coll)
        b.beam_between(f"{name}_arm_fore{idx}", E, H, 0.135, 0.185, forearm_mat, frame=frame,
                       bevel=0.05, segs=3, smooth=True, coll=coll)
        b.sphere(f"{name}_hand{idx}", (0.092, 0.085, 0.105), hand_mat, frame=frame,
                 loc=(H[0], H[1] - 0.02, H[2] - 0.025), subdiv=2, smooth=True, coll=coll)
        # ribbed cuff
        cuff_mid = tuple(E[j] * 0.2 + H[j] * 0.8 for j in range(3))
        b.beam_between(f"{name}_cuff{idx}", cuff_mid, H, 0.15, 0.195,
                       c["sweater_rib"] if look == "a" else (c["jacket_rib"] if look == "b" else c["raincoat_dark"]),
                       frame=frame, bevel=0.04, segs=2, smooth=True, coll=coll)
        hand_positions[sx] = H

    # neck + head
    b.cyl(name + "_neck", 0.085, 0.10, hand_mat, frame=frame, loc=(0, 0, 0.925), segments=14,
          bevel=0.025, segs=2, smooth=True, coll=coll)
    b.box(name + "_head", head_dims, c["skin_a"] if look == "a" else (c["skin_b"] if look == "b" else c["skin_c"]),
          frame=frame, loc=(0, 0, head_c), bevel=0.115, segs=4, smooth=True, coll=coll)

    hw, hd, hh = head_dims
    face_y = -hd / 2.0
    # ears
    if look != "c":
        for sx in (-1, 1):
            b.sphere(f"{name}_ear{sx}", (0.058, 0.062, 0.078), hand_mat, frame=frame,
                     loc=(sx * (hw / 2 + 0.005), 0.005, head_c - 0.015), subdiv=2, smooth=True, coll=coll)
            b.sphere(f"{name}_earin{sx}", (0.030, 0.035, 0.042), c["skin_dark"], frame=frame,
                     loc=(sx * (hw / 2 + 0.027), -0.014, head_c - 0.015), subdiv=1, smooth=True, coll=coll)

    # cheeks
    for sx in (-1, 1):
        b.sphere(f"{name}_blush{sx}", (0.060, 0.020, 0.032), c["blush"], frame=frame,
                 loc=(sx * 0.132, face_y - 0.003, head_c - 0.065), subdiv=2, smooth=True, coll=coll)

    # eyes (glossy dark beads with highlights)
    eye_h = 0.064 if not is_child else 0.068
    eye_w = 0.046 if not is_child else 0.050
    for sx in (-1, 1):
        ex = sx * 0.082
        ez = head_c + 0.025
        b.sphere(f"{name}_eye{sx}", (eye_w, 0.026, eye_h), c["eye"], frame=frame,
                 loc=(ex, face_y - 0.012, ez), subdiv=2, smooth=True, coll=coll)
        b.sphere(f"{name}_glint{sx}", (0.014, 0.012, 0.016), c["eye_white"], frame=frame,
                 loc=(ex - 0.013, face_y - 0.032, ez + 0.022), subdiv=1, smooth=True, coll=coll)
        b.sphere(f"{name}_glint2{sx}", (0.007, 0.008, 0.008), c["eye_white"], frame=frame,
                 loc=(ex + 0.012, face_y - 0.032, ez - 0.018), subdiv=1, smooth=True, coll=coll)
    # eyebrows
    brow_col = c["hair_brown"] if look == "a" else (c["hair_plum"] if look == "b" else c["hair_honey"])
    if look == "a":
        brow_rot = (-0.12, 0.16, 0.0)
    elif look == "b":
        brow_rot = (0.0, -0.05, 0.06)
    else:
        brow_rot = (0.0, 0.05, -0.06)
    for sx in (-1, 1):
        b.box(f"{name}_brow{sx}", (0.080, 0.03, 0.022), brow_col, frame=frame,
              loc=(sx * 0.082, face_y - 0.012, head_c + 0.103),
              rot=(brow_rot[0], sx * brow_rot[1], sx * brow_rot[2]), bevel=0.012, segs=2, smooth=True, coll=coll)
    # nose
    b.sphere(name + "_nose", (0.040, 0.038, 0.032), c["skin_dark"], frame=frame,
             loc=(0, face_y - 0.025, head_c - 0.038), subdiv=2, smooth=True, coll=coll)
    # mouth
    if look == "a":
        # mid-chat open mouth
        b.sphere(name + "_mouth", (0.062, 0.03, 0.052), c["mouth"], frame=frame,
                 loc=(0, face_y - 0.018, head_c - 0.112), subdiv=2, smooth=True, coll=coll)
        b.sphere(name + "_tongue", (0.038, 0.020, 0.024), c["tongue"], frame=frame,
                 loc=(0, face_y - 0.036, head_c - 0.128), subdiv=2, smooth=True, coll=coll)
    elif look == "b":
        for k, (mx, mz, mw, mh) in enumerate([
            (-0.062, -0.100, 0.030, 0.019), (-0.034, -0.120, 0.032, 0.021),
            (0.000, -0.130, 0.034, 0.022), (0.034, -0.120, 0.032, 0.021),
            (0.062, -0.100, 0.030, 0.019),
        ]):
            b.sphere(f"{name}_smile{k}", (mw, 0.021, mh), c["lip"], frame=frame,
                     loc=(mx, face_y - 0.022, head_c + mz), subdiv=2, smooth=True, coll=coll)
    else:
        b.sphere(name + "_mouth", (0.070, 0.028, 0.058), c["mouth"], frame=frame,
                 loc=(0, face_y - 0.018, head_c - 0.112), subdiv=2, smooth=True, coll=coll)
        b.sphere(name + "_tongue", (0.042, 0.020, 0.027), c["tongue"], frame=frame,
                 loc=(0, face_y - 0.036, head_c - 0.130), subdiv=2, smooth=True, coll=coll)

    # --- hair / headwear -------------------------------------------------------
    if look == "a":
        # hair tufts under a chunky teal beanie with folded brim and pompom
        for sx in (-1, 1):
            b.sphere(f"{name}_tuft{sx}", (0.075, 0.085, 0.105), c["hair_brown"], frame=frame,
                     loc=(sx * 0.165, 0.045, head_c + 0.015), subdiv=2, smooth=True, coll=coll)
        b.box(name + "_fringe", (0.33, 0.10, 0.075), c["hair_brown"], frame=frame,
              loc=(-0.025, face_y - 0.015, head_c + 0.152), rot=(0, 0.08, 0.02), bevel=0.04, segs=3, smooth=True, coll=coll)
        b.box(name + "_beanie", (0.47, 0.41, 0.27), c["beanie"], frame=frame,
              loc=(0, 0.035, head_c + 0.245), bevel=0.135, segs=4, smooth=True, coll=coll)
        b.box(name + "_beanie_brim", (0.495, 0.43, 0.09), c["beanie_light"], frame=frame,
              loc=(0, 0.015, head_c + 0.19), bevel=0.05, segs=3, smooth=True, coll=coll)
        for k in range(8):
            a = -1.25 + k * 0.36
            b.box(f"{name}_rib{k}", (0.035, 0.035, 0.09), c["beanie"], frame=frame,
                  loc=(math.sin(a) * 0.225, -math.cos(a) * 0.195 - 0.012, head_c + 0.19),
                  rot=(0, 0, a), bevel=0.014, segs=1, smooth=True, coll=coll)
        b.sphere(name + "_pompom", (0.115, 0.115, 0.115), c["pom"], frame=frame,
                 loc=(0.0, 0.055, head_c + 0.43), subdiv=2, smooth=True, coll=coll)
    elif look == "b":
        # plum bob + high bun + fringe + golden hairpin
        b.box(name + "_hair_cap", (0.45, 0.39, 0.28), c["hair_plum"], frame=frame,
              loc=(0, 0.045, head_c + 0.165), bevel=0.135, segs=4, smooth=True, coll=coll)
        for sx in (-1, 1):
            b.box(f"{name}_bob{sx}", (0.115, 0.31, 0.34), c["hair_plum"], frame=frame,
                  loc=(sx * (hw / 2 + 0.012), 0.045, head_c + 0.005), bevel=0.07, segs=3, smooth=True, coll=coll)
        b.box(name + "_fringe1", (0.37, 0.09, 0.105), c["hair_plum"], frame=frame,
              loc=(-0.01, face_y - 0.018, head_c + 0.168), rot=(0, 0.10, 0.0), bevel=0.05, segs=3, smooth=True, coll=coll)
        b.box(name + "_fringe2", (0.14, 0.075, 0.13), c["hair_plum"], frame=frame,
              loc=(0.178, face_y - 0.022, head_c + 0.095), rot=(0, -0.28, 0.2), bevel=0.05, segs=3, smooth=True, coll=coll)
        b.sphere(name + "_bun", (0.15, 0.15, 0.14), c["hair_plum"], frame=frame,
                 loc=(0.01, 0.16, head_c + 0.36), subdiv=3, smooth=True, coll=coll)
        b.torus(name + "_hairtie", 0.085, 0.028, c["metal_brass"], frame=frame,
                loc=(0.01, 0.14, head_c + 0.30), rot=(0.2, 0, 0), major_seg=22, minor_seg=8, coll=coll)
        for k, (gx, gz) in enumerate([(0.165, head_c + 0.13), (0.195, head_c + 0.095)]):
            b.sphere(f"{name}_hairpin{k}", (0.036, 0.03, 0.036), c["metal_brass"], frame=frame,
                     loc=(gx, face_y - 0.015, gz), subdiv=2, smooth=True, coll=coll)
    else:
        # mint bear-ear rain hood with honey fringe poking out
        b.box(name + "_hood", (0.51, 0.45, 0.40), c["raincoat"], frame=frame,
              loc=(0, 0.075, head_c + 0.12), bevel=0.165, segs=4, smooth=True, coll=coll)
        b.box(name + "_hood_back", (0.40, 0.24, 0.30), c["raincoat"], frame=frame,
              loc=(0, 0.265, head_c - 0.02), bevel=0.12, segs=3, smooth=True, coll=coll)
        for sx in (-1, 1):
            b.sphere(f"{name}_hoodear{sx}", (0.115, 0.10, 0.115), c["raincoat"], frame=frame,
                     loc=(sx * 0.195, 0.055, head_c + 0.355), subdiv=2, smooth=True, coll=coll)
            b.sphere(f"{name}_hoodearin{sx}", (0.062, 0.055, 0.065), c["cream"], frame=frame,
                     loc=(sx * 0.195, -0.025, head_c + 0.355), subdiv=2, smooth=True, coll=coll)
        b.box(name + "_fringe", (0.35, 0.085, 0.085), c["hair_honey"], frame=frame,
              loc=(0.0, face_y - 0.012, head_c + 0.152), rot=(0, 0.07, 0.0), bevel=0.045, segs=3, smooth=True, coll=coll)
        for sx in (-1, 1):
            b.sphere(f"{name}_tuft{sx}", (0.065, 0.07, 0.09), c["hair_honey"], frame=frame,
                     loc=(sx * 0.175, 0.025, head_c + 0.02), subdiv=2, smooth=True, coll=coll)
        # hood drawstrings with tiny beads
        for sx in (-1, 1):
            b.cyl(f"{name}_drawstring{sx}", 0.014, 0.22, c["cream"], frame=frame,
                  loc=(sx * 0.10, face_y - 0.07, 0.86), segments=8, bevel=0.0, smooth=True, coll=coll)
            b.sphere(f"{name}_drawbead{sx}", (0.032, 0.032, 0.045), c["boots_yellow"], frame=frame,
                     loc=(sx * 0.10, face_y - 0.07, 0.745), subdiv=2, smooth=True, coll=coll)

    # --- held mug for B --------------------------------------------------------
    if look == "b":
        hp = hand_positions[1]
        mx, my, mz = hp[0] - 0.06, hp[1] - 0.08, hp[2] + 0.06
        b.cyl(name + "_mug", 0.075, 0.115, c["mug"], frame=frame, loc=(mx, my, mz),
              segments=18, bevel=0.03, segs=2, smooth=True, coll=coll)
        b.cyl(name + "_coffee", 0.066, 0.016, c["coffee"], frame=frame, loc=(mx, my, mz + 0.058),
              segments=18, bevel=0.008, segs=1, smooth=True, coll=coll)
        b.torus(name + "_mughandle", 0.052, 0.022, c["mug"], frame=frame,
                loc=(mx - 0.079, my, mz - 0.005), rot=(math.pi / 2, 0, 0.25),
                major_seg=22, minor_seg=8, coll=coll)

    # world-space metadata for bubbles and lights
    meta = {
        "frame": frame, "base_frame": base_frame, "scale": scale, "look": look,
        "head_top": frame @ Vector((0, -0.02, head_c + 0.48)),
        "head_center": frame @ Vector((0, -0.02, head_c)),
        "hand_right": frame @ Vector(hand_positions[1]) if 1 in hand_positions else None,
        "hand_left": frame @ Vector(hand_positions[-1]) if -1 in hand_positions else None,
    }
    return meta


def _heart_icon(b, name, frame, material, loc=(0.0, -0.135, -0.005), scale=0.88, coll="bubble"):
    """Extruded heart in the bubble's XZ plane, facing the camera (-Y)."""
    outline = [
        (0.00, 0.080), (-0.048, 0.150), (-0.108, 0.178), (-0.170, 0.160),
        (-0.212, 0.108), (-0.222, 0.044), (-0.200, -0.024), (-0.150, -0.090),
        (-0.078, -0.150), (0.000, -0.205), (0.078, -0.150), (0.150, -0.090),
        (0.200, -0.024), (0.222, 0.044), (0.212, 0.108), (0.170, 0.160),
        (0.108, 0.178), (0.048, 0.150),
    ]
    n = len(outline)
    t = 0.032
    verts = []
    for yy in (t, -t):
        for (x, z) in outline:
            verts.append((x * scale, yy, z * scale))
    faces = []
    faces.append(tuple(range(n)))                 # back (+Y)
    faces.append(tuple(range(2 * n - 1, n - 1, -1)))  # front (-Y)
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    return b.prism(name, verts, faces, material, frame=frame, loc=loc, bevel=0.022, segs=2,
                   smooth=False, coll=coll)


def build_speech_bubble(b, name, char_meta, icon="dots", offset=(-0.10, 0.0, 0.34), tail_x=0.10,
                        width=0.66, height=0.42, coll="bubble_hero", cam_pos=None,
                        up_hint=(0.0, 0.0, 1.0)):
    frame_char = char_meta["frame"]
    pos = char_meta["head_top"] + Vector((offset[0], offset[1], offset[2]))
    frame = b.billboard(pos, up_hint=up_hint, cam_pos=cam_pos)
    mat = M(b, "bubble", "#FFF8EC", rough=0.68, spec=0.25, lit=("#FFF3DD", 0.22), clay="paper")
    depth = 0.22
    b.box(name + "_body", (width, depth, height), mat, frame=frame, loc=(0, 0, 0),
          bevel=height * 0.44, segs=5, smooth=True, coll=coll)
    # little tail pointing back toward the speaker
    b.cone(name + "_tail", 0.025, 0.115, 0.23, mat, frame=frame,
           loc=(tail_x, 0.0, -height / 2 - 0.085), rot=(0, 0.18 * (1 if tail_x > 0 else -1), 0),
           segments=10, bevel=0.0, smooth=False, coll=coll)
    if icon == "dots":
        ink = M(b, "ink", "#3A2B28", rough=0.55, clay="dark")
        for k, dx in enumerate((-0.155, 0.0, 0.155)):
            b.sphere(f"{name}_dot{k}", (0.046, 0.035, 0.048), ink, frame=frame,
                     loc=(dx, -0.125, 0.0), subdiv=2, smooth=True, coll=coll)
    elif icon == "heart":
        hm = M(b, "heart", "#EC625C", rough=0.42, clay="main", lit=("#FF776B", 0.35))
        _heart_icon(b, name + "_heart", frame, hm, loc=(0.0, -0.145, 0.0), coll=coll)
        b.sphere(name + "_heartglint", (0.026, 0.014, 0.032),
                 M(b, "bubble", "#FFF8EC", rough=0.68, spec=0.25, lit=("#FFF3DD", 0.22), clay="paper"),
                 frame=frame, loc=(-0.095, -0.185, 0.085), rot=(0, 0.5, 0), subdiv=1, smooth=True, coll=coll)
    return {"frame": frame, "world": pos}


# ---------------------------------------------------------------------------
# campfire, lantern posts, dock, rowboat
# ---------------------------------------------------------------------------
def build_campfire(b, m, u=-1.78, v=-2.12, coll="village"):
    frame = b.frame(u, v, extra=0.015, yaw=12.0)
    rng = random.Random(5)
    stone_mats = [m["stone_cool"], m["stone_warm"], m["stone_light"], m["stone_dark"]]
    for i in range(10):
        a = 2 * math.pi * i / 10 + 0.12
        rr = 0.335 + rng.uniform(-0.025, 0.025)
        sx = 0.080 + rng.uniform(-0.012, 0.018)
        sy = 0.070 + rng.uniform(-0.012, 0.014)
        sz = 0.062 + rng.uniform(-0.010, 0.016)
        b.sphere(f"Camp_stone{i}", (sx, sy, sz), stone_mats[i % 4], frame=frame,
                 loc=(math.cos(a) * rr, math.sin(a) * rr, 0.055 + rng.uniform(-0.01, 0.02)),
                 rot=(rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), a),
                 subdiv=2, smooth=False, jitter=0.14, coll=coll)
    # crossed logs
    b.tube_between("Camp_log0", (-0.30, -0.10, 0.085), (0.27, 0.13, 0.155), 0.070, m["wood_dark"],
                   frame=frame, segments=10, bevel=0.022, segs=2, smooth=True, coll=coll)
    b.tube_between("Camp_log1", (-0.24, 0.17, 0.095), (0.24, -0.14, 0.150), 0.064, m["wood_oak"],
                   frame=frame, segments=10, bevel=0.02, segs=2, smooth=True, coll=coll)
    b.tube_between("Camp_log2", (-0.05, -0.26, 0.09), (0.06, 0.25, 0.16), 0.058, m["wood_dark"],
                   frame=frame, segments=10, bevel=0.018, segs=2, smooth=True, coll=coll)
    # faceted flame tongues
    b.cone("Camp_flame_main", 0.135, 0.018, 0.37, m["flame_outer"], frame=frame,
           loc=(0.01, 0.0, 0.33), rot=(0.08, 0.1, 0.35), segments=8, bevel=0.016, segs=1, smooth=False, coll=coll)
    b.cone("Camp_flame_l", 0.082, 0.012, 0.25, m["flame_outer"], frame=frame,
           loc=(-0.09, 0.01, 0.27), rot=(0.15, -0.30, -0.28), segments=7, bevel=0.014, segs=1, smooth=False, coll=coll)
    b.cone("Camp_flame_r", 0.075, 0.010, 0.23, m["flame_outer"], frame=frame,
           loc=(0.10, 0.02, 0.26), rot=(-0.15, 0.32, 0.25), segments=7, bevel=0.013, segs=1, smooth=False, coll=coll)
    b.cone("Camp_flame_core", 0.072, 0.010, 0.23, m["flame_inner"], frame=frame,
           loc=(0.01, -0.015, 0.28), rot=(0.05, 0.06, 0.2), segments=7, bevel=0.012, segs=1, smooth=False, coll=coll)
    for i, (dx, dy, dz, rr) in enumerate([(-0.08, -0.02, 0.58, 0.022), (0.06, 0.01, 0.67, 0.018),
                                          (0.0, -0.04, 0.76, 0.012)]):
        b.sphere(f"Camp_ember{i}", (rr, rr, rr), m["ember"], frame=frame,
                 loc=(dx + 0.02 * i, dy, dz), subdiv=1, smooth=False, coll=coll)
    center_world = frame @ Vector((0, 0, 0.10))
    flame_world = frame @ Vector((0, 0, 0.38))
    return {"frame": frame, "center_world": center_world, "flame_world": flame_world}


def build_lantern(b, m, name, world_pos, facing_point=None, scale=1.0, coll="village",
                  glass_key="lantern_glass", hang_from=None, top_cap_mat=None):
    """A standalone chunky lantern at world_pos (frame origin at lantern bottom)."""
    pos = Vector(world_pos)
    if facing_point is None:
        frame = b.billboard(pos) @ Matrix.Scale(scale, 4)
    else:
        # use a radial surface-style upright frame at this point
        frame = b.billboard(pos) @ Matrix.Scale(scale, 4)
    top_cap_mat = top_cap_mat or m["metal_copper"]
    if hang_from is not None:
        p0 = Vector(hang_from)
        p1 = pos + Vector((0, 0, 0.535 * scale))
        b.tube_between(name + "_chain", p0, p1, 0.016 * scale, m["metal_dark"], frame=None,
                       segments=8, bevel=0.0, smooth=True, coll=coll)
    # body frame
    b.box(name + "_base", (0.22, 0.22, 0.065), m["metal_dark"], frame=frame, loc=(0, 0, 0.033),
          bevel=0.025, segs=2, coll=coll)
    b.box(name + "_glass", (0.175, 0.175, 0.235), m[glass_key], frame=frame, loc=(0, 0, 0.185),
          bevel=0.045, segs=2, coll=coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(f"{name}_post{sx}_{sy}", (0.035, 0.035, 0.245), m["metal_dark"], frame=frame,
                  loc=(sx * 0.095, sy * 0.095, 0.185), bevel=0.013, segs=1, coll=coll)
    b.box(name + "_band", (0.225, 0.225, 0.035), m["metal_dark"], frame=frame, loc=(0, 0, 0.075),
          bevel=0.013, segs=1, coll=coll)
    b.box(name + "_topframe", (0.235, 0.235, 0.065), top_cap_mat, frame=frame, loc=(0, 0, 0.335),
          bevel=0.03, segs=2, coll=coll)
    b.cone(name + "_roof", 0.18, 0.03, 0.145, top_cap_mat, frame=frame, loc=(0, 0, 0.44),
           rot=(0, 0, math.pi / 4), segments=4, bevel=0.025, segs=2, smooth=False, coll=coll)
    b.sphere(name + "_finial", (0.045, 0.045, 0.05), m["metal_brass"], frame=frame,
             loc=(0, 0, 0.53), subdiv=2, smooth=True, coll=coll)
    return {"frame": frame, "light_world": pos + Vector((0, 0, 0.20 * scale))}


def build_lantern_post(b, m, name, u, v, yaw=0.0, coll="village", glass_key="lantern_glass"):
    frame = b.frame(u, v, extra=0.0, yaw=yaw)
    # stone base
    b.box(name + "_base", (0.32, 0.32, 0.20), m["stone_warm"], frame=frame, loc=(0, 0, 0.02),
          bevel=0.075, segs=2, coll=coll)
    b.box(name + "_base2", (0.24, 0.24, 0.12), m["stone_light"], frame=frame, loc=(0, 0, 0.15),
          bevel=0.055, segs=2, coll=coll)
    # post
    b.box(name + "_post", (0.105, 0.105, 1.32), m["wood_dark"], frame=frame, loc=(0, 0, 0.80),
          bevel=0.035, segs=2, coll=coll)
    b.box(name + "_postcap", (0.16, 0.16, 0.09), m["metal_dark"], frame=frame, loc=(0, 0, 1.48),
          bevel=0.032, segs=2, coll=coll)
    # bracket arm extending toward front (-Y)
    b.beam_between(name + "_arm", (0, 0, 1.38), (0, -0.38, 1.42), 0.07, 0.06, m["wood_dark"],
                   frame=frame, bevel=0.025, segs=2, coll=coll)
    b.beam_between(name + "_brace", (0, 0, 1.17), (0, -0.22, 1.38), 0.05, 0.045, m["wood_dark"],
                   frame=frame, bevel=0.02, segs=2, coll=coll)
    arm_tip_world = frame @ Vector((0, -0.36, 1.40))
    lamp_base = frame @ Vector((0, -0.36, 0.82))
    info = build_lantern(b, m, name + "_lamp", lamp_base, scale=1.0, coll=coll,
                         glass_key=glass_key, hang_from=arm_tip_world)
    return {"frame": frame, "lamp": info, "light_world": info["light_world"]}


def lake_shore_uv(theta_deg, h_target=0.08, s_max=4.2, step=0.02):
    """Find the lake shoreline along a tangent direction from the lake centre."""
    a = math.radians(theta_deg)
    dx, dy = math.cos(a), math.sin(a)
    s_vals = [i * step for i in range(int(s_max / step) + 1)]
    prev_s = 0.0
    prev_h = float(T.terrain_height(T.LAKE_C[0], T.LAKE_C[1]))
    for s in s_vals[1:]:
        uu = T.LAKE_C[0] + dx * s
        vv = T.LAKE_C[1] + dy * s
        hh = float(T.terrain_height(uu, vv))
        if prev_h < h_target <= hh:
            lo, hi = prev_s, s
            for _ in range(24):
                mid = 0.5 * (lo + hi)
                hm = float(T.terrain_height(T.LAKE_C[0] + dx * mid, T.LAKE_C[1] + dy * mid))
                if hm < h_target:
                    lo = mid
                else:
                    hi = mid
            ss = 0.5 * (lo + hi)
            return (T.LAKE_C[0] + dx * ss, T.LAKE_C[1] + dy * ss)
        prev_s, prev_h = s, hh
    raise RuntimeError("shoreline not found")


def build_dock_and_boat(b, m, angle_deg=214.0, length=1.52, width=0.66, coll="water"):
    shore_u, shore_v = lake_shore_uv(angle_deg, h_target=0.09)
    cu, cv = T.LAKE_C
    dir_u, dir_v = cu - shore_u, cv - shore_v
    dl = math.hypot(dir_u, dir_v)
    dir_u, dir_v = dir_u / dl, dir_v / dl
    perp_u, perp_v = -dir_v, dir_u
    # face target further into the lake
    face_target = b.point(shore_u + dir_u * 2.0, shore_v + dir_v * 2.0, h=-0.0, extra=0.6)
    frame = b.frame(shore_u, shore_v, h=float(T.terrain_height(shore_u, shore_v)), extra=-0.02,
                    face_target=face_target)
    # deck frame with front (-Y) pointing into the lake
    deck_z = 0.155
    planks = 6
    spacing = length / planks
    for i in range(planks):
        yy = 0.03 - spacing * (i + 0.5)
        mat = m["wood_deck"] if i % 2 == 0 else m["wood_deck_alt"]
        b.box(f"Dock_plank{i}", (width, spacing * 0.88, 0.075), mat, frame=frame,
              loc=(0, yy, deck_z), bevel=0.035, segs=2, coll=coll)
    for sx in (-1, 1):
        b.box(f"Dock_stringer{sx}", (0.10, length + 0.12, 0.11), m["wood_dark"], frame=frame,
              loc=(sx * 0.22, -length / 2 + 0.04, deck_z - 0.075), bevel=0.032, segs=2, coll=coll)
    post_ys = [0.04, -0.46, -0.98, -length + 0.04]
    post_tops = [0.56, 0.25, 0.25, 0.62]
    for sx in (-1, 1):
        for k, (py, top) in enumerate(zip(post_ys, post_tops)):
            bx = sx * (width / 2 - 0.025)
            b.box(f"Dock_post{sx}_{k}", (0.115, 0.115, 0.86), m["wood_dark"], frame=frame,
                  loc=(bx, py, top - 0.43), bevel=0.035, segs=2, coll=coll)
            b.sphere(f"Dock_postcap{sx}_{k}", (0.085, 0.085, 0.075), m["wood_oak"], frame=frame,
                     loc=(bx, py, top + 0.03), subdiv=2, smooth=True, coll=coll)
    # sagging rope rails along both sides
    for sx in (-1, 1):
        bx = sx * (width / 2 - 0.025)
        for k in range(3):
            a = Vector((bx, post_ys[k], post_tops[k] - 0.10))
            c = Vector((bx, post_ys[k + 1], post_tops[k + 1] - 0.10))
            mid = (a + c) * 0.5 + Vector((0, 0, -0.065))
            b.tube_between(f"Dock_rope{sx}_{k}a", a, mid, 0.019, m["rope"], frame=frame,
                           segments=8, bevel=0.0, smooth=True, coll=coll)
            b.tube_between(f"Dock_rope{sx}_{k}b", mid, c, 0.019, m["rope"], frame=frame,
                           segments=8, bevel=0.0, smooth=True, coll=coll)
    # little lantern on the end post
    lamp_pos = frame @ Vector((width / 2 - 0.025, -length + 0.04, 0.62))
    lamp_arm = frame @ Vector((width / 2 - 0.025, -length - 0.18, 0.78))
    b.beam_between("Dock_lamp_arm", lamp_pos + Vector((0, 0, 0.05)), lamp_arm, 0.06, 0.055,
                   m["metal_dark"], frame=None, bevel=0.02, segs=2, coll=coll)
    info = build_lantern(b, m, "Dock_lantern", lamp_arm - Vector((0, 0, 0.52)), scale=0.78,
                         coll=coll, glass_key="lantern_glass", hang_from=lamp_arm)
    # rowboat moored on the near side of the dock
    boat_u = shore_u + dir_u * (length * 0.66) + perp_u * (0.62)
    boat_v = shore_v + dir_v * (length * 0.66) + perp_v * (0.62)
    boat_face = b.point(shore_u + dir_u * (length * 0.66 + 2.0) + perp_u * 0.62,
                        shore_v + dir_v * (length * 0.66 + 2.0) + perp_v * 0.62, h=0.0, extra=0.5)
    boat_frame = b.frame(boat_u, boat_v, h=0.0, extra=0.015, face_target=boat_face, yaw=8.0)
    build_rowboat(b, m, boat_frame, coll=coll)
    # mooring rope boat to dock post
    rope_a = boat_frame @ Vector((0.10, -0.55, 0.30))
    rope_b = frame @ Vector((width / 2 - 0.025, -0.46, 0.20))
    rope_mid = (rope_a + rope_b) * 0.5 + Vector((0, 0, -0.10))
    b.tube_between("Mooring_rope_a", rope_a, rope_mid, 0.017, m["rope"], frame=None, segments=8,
                   bevel=0.0, smooth=True, coll=coll)
    b.tube_between("Mooring_rope_b", rope_mid, rope_b, 0.017, m["rope"], frame=None, segments=8,
                   bevel=0.0, smooth=True, coll=coll)
    # ripple centres for stage 5
    ripples = [
        {"uv": (boat_u, boat_v), "radius": (0.62, 0.82, 1.02), "kind": "boat"},
        {"uv": (shore_u + dir_u * 0.75, shore_v + dir_v * 0.75), "radius": (0.34, 0.52), "kind": "post"},
        {"uv": (shore_u + dir_u * 1.28, shore_v + dir_v * 1.28), "radius": (0.28, 0.43), "kind": "post"},
    ]
    meta = {"frame": frame, "shore_uv": (shore_u, shore_v), "dir_uv": (dir_u, dir_v),
            "length": length, "boat_uv": (boat_u, boat_v), "boat_frame": boat_frame,
            "lamp_info": info, "ripples": ripples,
            "dock_end_world": frame @ Vector((0, -length, deck_z + 0.06))}
    return meta


def build_rowboat(b, m, frame, coll="water"):
    # rounded capsule hull + dark open well + cream gunwale + seats + oar
    b.box("Boat_hull", (0.56, 1.20, 0.34), m["boat_hull"], frame=frame, loc=(0, 0, 0.075),
          bevel=0.165, segs=4, smooth=True, coll=coll)
    b.box("Boat_bottom", (0.40, 1.06, 0.16), m["wood_dark"], frame=frame, loc=(0, 0, 0.02),
          bevel=0.07, segs=2, smooth=True, coll=coll)
    b.torus("Boat_gunwale", 0.5, 0.050, m["wood_light"], frame=frame, loc=(0, 0, 0.245),
            scale=(0.515, 1.08, 1.0), major_seg=40, minor_seg=12, coll=coll)
    b.box("Boat_well", (0.36, 0.94, 0.06), m["boat_well"], frame=frame, loc=(0, 0, 0.248),
          bevel=0.16, segs=4, smooth=True, coll=coll)
    # transverse benches
    for i, yy in enumerate((-0.26, 0.24)):
        b.box(f"Boat_bench{i}", (0.40, 0.13, 0.05), m["wood_oak"], frame=frame, loc=(0, yy, 0.285),
              bevel=0.022, segs=2, coll=coll)
    # oar resting across the boat
    b.tube_between("Boat_oar_shaft", (-0.30, 0.32, 0.30), (0.20, -0.46, 0.33), 0.025, m["wood_light"],
                   frame=frame, segments=10, bevel=0.008, smooth=True, coll=coll)
    b.box("Boat_oar_blade", (0.15, 0.28, 0.035), m["wood_light"], frame=frame,
          loc=(0.235, -0.57, 0.335), rot=(0, 0, math.radians(35)), bevel=0.04, segs=2, coll=coll)
    # a tiny bow bollard + coiled rope
    b.cyl("Boat_bollard", 0.055, 0.09, m["metal_copper"], frame=frame, loc=(0, -0.53, 0.27),
          segments=14, bevel=0.02, segs=2, smooth=True, coll=coll)
    b.torus("Boat_rope_coil", 0.09, 0.028, m["rope"], frame=frame, loc=(0.01, -0.42, 0.275),
            major_seg=20, minor_seg=8, coll=coll)
    # cream stripe blocks on the hull sides, catching the light
    for sx in (-1, 1):
        b.box(f"Boat_stripe{sx}", (0.045, 0.56, 0.075), m["boat_cream"], frame=frame,
              loc=(sx * 0.256, 0.02, 0.135), bevel=0.03, segs=2, smooth=True, coll=coll)


def build_islet_tree_and_crystal(b, m, tree_builder=None, u=None, v=None, coll="details"):
    u = T.ISLET_C[0] if u is None else u
    v = T.ISLET_C[1] if v is None else v
    # put a small pink blossom tree on the islet and a floating star crystal beside it
    tree_u, tree_v = u - 0.10, v + 0.07
    tree_frame = b.frame(tree_u, tree_v, extra=-0.02, yaw=31.0)
    # trunk
    b.cyl("Islet_tree_trunk", 0.085, 0.56, m["wood_dark"], frame=tree_frame, loc=(0, 0, 0.26),
          r2=0.058, segments=12, bevel=0.025, segs=2, smooth=True, coll=coll)
    for i, (bx, by, bz, r, matkey) in enumerate([
        (0.0, 0.0, 0.66, 0.34, "leaf_pink"), (-0.22, 0.04, 0.57, 0.25, "leaf_pink_deep"),
        (0.24, -0.03, 0.58, 0.26, "leaf_pink"), (0.02, 0.10, 0.87, 0.24, "leaf_pink_light"),
        (-0.05, -0.12, 0.60, 0.22, "leaf_pink_deep"),
    ]):
        center_mats = _nature_pink_mats(b)
        b.sphere(f"Islet_tree_canopy{i}", (r, r * 0.92, r * 0.88), center_mats[matkey], frame=tree_frame,
                 loc=(bx, by, bz), subdiv=2, smooth=True, coll=coll)
    # glowing crystal + little stone plinth
    cx, cy = u + 0.24, v - 0.13
    crystal_frame = b.frame(cx, cy, extra=-0.01, yaw=20.0)
    for i, (ox, oy, oz, sx, sy, sz) in enumerate([(0, 0, 0.05, 0.20, 0.18, 0.075),
                                                    (0.03, 0.02, 0.13, 0.15, 0.14, 0.06),
                                                    (-0.03, 0.01, 0.19, 0.11, 0.10, 0.055)]):
        b.sphere(f"Islet_plinth{i}", (sx, sy, sz), m["stone_cool"] if i % 2 else m["stone_light"],
                 frame=crystal_frame, loc=(ox, oy, oz), subdiv=2, smooth=False, jitter=0.10, coll=coll)
    b.cone("Islet_crystal_main", 0.11, 0.015, 0.31, m["crystal"], frame=crystal_frame,
           loc=(0, 0, 0.42), rot=(0.12, 0.05, 0.3), segments=6, bevel=0.02, segs=2, smooth=False, coll=coll)
    b.cone("Islet_crystal_side", 0.075, 0.012, 0.22, m["crystal_dim"], frame=crystal_frame,
           loc=(0.11, 0.03, 0.335), rot=(0.2, 0.35, 0.2), segments=6, bevel=0.015, segs=2, smooth=False, coll=coll)
    b.cone("Islet_crystal_side2", 0.06, 0.01, 0.18, m["crystal_dim"], frame=crystal_frame,
           loc=(-0.09, -0.02, 0.32), rot=(-0.25, -0.28, -0.3), segments=6, bevel=0.015, segs=2, smooth=False, coll=coll)
    b.torus("Islet_crystal_ring", 0.18, 0.022, m["metal_brass"], frame=crystal_frame,
            loc=(0, 0, 0.33), rot=(0.30, 0.2, 0.2), major_seg=28, minor_seg=8, coll=coll)
    return {"crystal_world": crystal_frame @ Vector((0, 0, 0.44)),
            "tree_uv": (tree_u, tree_v), "crystal_uv": (cx, cy)}


def _nature_pink_mats(b):
    return {
        "leaf_pink": M(b, "leaf_pink", "#EF9FB3", rough=0.68, clay="leaf"),
        "leaf_pink_deep": M(b, "leaf_pink_deep", "#D97A95", rough=0.7, clay="leaf"),
        "leaf_pink_light": M(b, "leaf_pink_light", "#F8BDC9", rough=0.66, clay="leaf"),
    }
