"""Build and render the StarSprout / 星芽村 miniature planet, stage by stage.

Usage:
    blender -b --factory-startup --python scripts/build_scene.py -- --stage 8 --res 1200
"""
import argparse
import math
import random
import sys
import time
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import terrain as T
import palette
from bl_common import Builder, ROOT, RENDERS, SPACE_BG, lin_rgba
import assets_village as AV
import assets_nature as AN

# ---------------------------------------------------------------------------
# Shared layout
# ---------------------------------------------------------------------------
G = (-1.50, -1.15)           # village green / campfire
H1_POS = (-4.20, -0.50)      # Maple cottage (left, warm coral roof)
H2_POS = (-4.35, -3.50)      # Bluebird cottage (back-left, blue roof)
H3_POS = (-0.85, -3.95)      # Café (front-right, green roof)
A_POS = (-2.45, -0.95)       # Milo (mustard sweater, teal beanie)
B_POS = (-0.95, -1.05)       # Luma (coral jacket, plum bun)
C_POS = (-0.88, -0.28)       # Pip (mint rain hood, small)
A_CHAR_SCALE = 0.90
B_CHAR_SCALE = 0.86
C_CHAR_SCALE = 0.74

STAGES = {
    0: dict(code="00", slug="blockout", title="初始白模", sub="只搭体块，先读轮廓与比例"),
    1: dict(code="01", slug="bevel", title="倒角 · 增加受光面", sub="圆角积木语言，边缘产生高光带"),
    2: dict(code="02", slug="key_light", title="明确主光 · 保留暗部", sub="暖色主光定方向，暗部留给宇宙冷光"),
    3: dict(code="03", slug="contact", title="加强接触层次", sub="环境遮蔽压住墙脚、树根与人物落地"),
    4: dict(code="04", slug="materials", title="区分粗糙度与反射", sub="草地、雪、陶瓦、玻璃、金属建立触感差异"),
    5: dict(code="05", slug="water", title="水面波纹 · 反射 · 边缘", sub="深浅水色、浅滩泡沫、波纹法线与清漆反射"),
    6: dict(code="06", slug="style_density", title="统一风格 · 拉开疏密", sub="聚簇森林、留白草甸、花卉与云朵补足节奏"),
    7: dict(code="07", slug="color_grade", title="统一冷暖与饱和度", sub="暖高光、冷暗部，整体色彩收敛为一个故事"),
    8: dict(code="08", slug="local_lights", title="远近补足局部光", sub="暖窗、篝火、路灯与远岸冷晶，点亮夜色层次"),
}


def ground_target(b, uv, extra=0.75):
    return b.point(uv[0], uv[1], extra=extra)


# ---------------------------------------------------------------------------
# World and lighting
# ---------------------------------------------------------------------------
def setup_world_and_lighting(b):
    st = b.stage
    if st <= 1:
        b.setup_world(strength=0.55, bg_color=(0.008, 0.011, 0.020))
        # soft clay studio: broad, low-contrast sources so bevels remain readable
        b.add_light("Clay_SoftKey", "AREA", (-11, -13, 25), target=(-1, -1, 3), energy=1950,
                    color=(1.0, 0.94, 0.86), size=14.0, coll="lights")
        b.add_light("Clay_Fill", "AREA", (15, -10, 9), target=(-2, -3, 3), energy=520,
                    color=(0.76, 0.85, 1.0), size=18.0, coll="lights")
        b.add_light("Clay_Rim", "AREA", (3, 13, 20), target=(0, 0, 4), energy=1050,
                    color=(1.0, 0.87, 0.74), size=12.0, coll="lights")
        b.scene.view_settings.look = "AgX - Medium High Contrast"
        b.scene.view_settings.exposure = 0.18
        return

    b.setup_world(strength=0.52 if st < 8 else 0.58, env_rotation_z=math.radians(-6.0))
    if st == 2 or st == 3:
        b.world_bg.inputs["Strength"].default_value = 0.40
    b.scene.view_settings.look = "AgX - Medium High Contrast"
    b.scene.view_settings.exposure = 0.24 if st == 7 else (0.28 if st >= 8 else 0.20)
    b.add_light("Key_Sun", "SUN", (-16, -24, 25), target=(0, 0, 0), energy=3.45 if st < 4 else 3.2,
                color=(1.0, 0.88, 0.75), angle_deg=2.8, coll="lights")
    if st >= 8:
        target_v = b.point(G[0], G[1], extra=0.8)
        # near warm bounce from the camera side: lifts faces and facades without flattening the key
        bounce_pos = b.cam_pos * 0.74 + Vector((-2.0, -1.0, 2.0))
        b.add_light("Near_Warm_Bounce", "AREA", bounce_pos, target=target_v,
                    energy=1200, color=(1.0, 0.79, 0.60), size=8.0, coll="lights")
        # far cool rim light: separates the night side of the globe from space
        b.add_light("Far_Cool_Rim", "AREA", (17, 13, 18), target=(0, 0, 2.5),
                    energy=3800, color=(0.42, 0.66, 1.0), size=15.0, coll="lights")
        # broad far cool side fill: lifts the lake / ocean night side but keeps the key direction clear
        b.add_light("Far_Cool_SideFill", "AREA", (17, -15, 10), target=(2, -4, 2.5),
                    energy=1900, color=(0.58, 0.75, 1.0), size=14.0, coll="lights")


# ---------------------------------------------------------------------------
# Terrain + water
# ---------------------------------------------------------------------------
def build_terrain(b):
    t0 = time.time()
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=8, radius=1.0)
    mesh = bpy.data.meshes.new("Planet_Terrain")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Planet_Terrain", mesh)
    b.coll("terrain").objects.link(obj)
    nv = len(mesh.vertices)
    co = np.empty(nv * 3, dtype=np.float64)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    u, v = T.dir_to_uv(co)
    h, parts = T.terrain_height(u, v, return_parts=True)
    co2 = co * (T.R + h)[:, None]
    mesh.vertices.foreach_set("co", co2.astype(np.float32).ravel())
    mesh.update()
    nrm = np.empty(nv * 3, dtype=np.float32)
    mesh.vertices.foreach_get("normal", nrm)
    nrm = nrm.reshape(-1, 3).astype(np.float64)
    dirs = co2 / np.linalg.norm(co2, axis=1, keepdims=True)
    nz = np.clip(np.einsum("ij,ij->i", nrm, dirs), 0.15, 1.0)
    slope = np.sqrt(np.maximum(0, 1 - nz * nz)) / nz
    final_style = b.stage >= 6
    col, rough = palette.terrain_colors(u, v, h, slope, parts, final_style=final_style)
    col_attr = mesh.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    col_attr.data.foreach_set("color", np.concatenate([col, np.ones((nv, 1))], axis=1).astype(np.float32).ravel())
    surf = np.zeros((nv, 4), dtype=np.float32)
    surf[:, 0] = rough
    surf[:, 3] = 1.0
    surf_attr = mesh.color_attributes.new("Surf", "FLOAT_COLOR", "POINT")
    surf_attr.data.foreach_set("color", surf.ravel())
    # Smooth meadow vs. faceted crags on the mountain range.
    for p in mesh.polygons:
        c = np.array(p.center, dtype=np.float64)
        ch = float(np.linalg.norm(c) - T.R)
        cdir = c / (ch + T.R)
        nz_f = max(0.15, float(np.dot(np.array(p.normal, dtype=np.float64), cdir)))
        sl_f = math.sqrt(max(0.0, 1.0 - nz_f * nz_f)) / nz_f
        p.use_smooth = not (ch > 1.05 or (ch > 0.55 and sl_f > 0.85))
    b.terrain_obj = obj

    if b.stage < 4:
        mat = b._clay_material("main")
        mesh.materials.append(mat)
        b.terrain_mat = mat
    else:
        mat = bpy.data.materials.new("Terrain_PBR")
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Specular IOR Level"].default_value = 0.34
        ac = nt.nodes.new("ShaderNodeAttribute")
        ac.attribute_name = "Col"
        asurf = nt.nodes.new("ShaderNodeAttribute")
        asurf.attribute_name = "Surf"
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(asurf.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Red"], bsdf.inputs["Roughness"])
        # subtle coat on snow / wet rock driven by roughness (lower roughness = more sheen)
        inv = nt.nodes.new("ShaderNodeMapRange")
        inv.inputs["From Min"].default_value = 0.28
        inv.inputs["From Max"].default_value = 0.5
        inv.inputs["To Min"].default_value = 0.22
        inv.inputs["To Max"].default_value = 0.0
        inv.clamp = True
        nt.links.new(sep.outputs["Red"], inv.inputs["Value"])
        nt.links.new(inv.outputs["Result"], bsdf.inputs["Coat Weight"])
        bsdf.inputs["Coat Roughness"].default_value = 0.12
        asurf2 = asurf
        if b.stage >= 3:
            ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao.samples = 6
            ao.inputs["Distance"].default_value = 0.75
            ao.inputs["Color"].default_value = (1, 1, 1, 1)
            mix = nt.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MULTIPLY"
            mix.inputs["Fac"].default_value = 0.78
            nt.links.new(ac.outputs["Color"], mix.inputs["Color1"])
            nt.links.new(ao.outputs["Color"], mix.inputs["Color2"])
            nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            nt.links.new(ac.outputs["Color"], bsdf.inputs["Base Color"])
        mesh.materials.append(mat)
        b.terrain_mat = mat
    print(f"[terrain] verts={nv} built in {time.time()-t0:.2f}s, h=[{h.min():.2f},{h.max():.2f}]")


def build_water(b):
    t0 = time.time()
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1.0)
    mesh = bpy.data.meshes.new("Planet_Water")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Planet_Water", mesh)
    b.coll("water").objects.link(obj)
    nv = len(mesh.vertices)
    co = np.empty(nv * 3, dtype=np.float64)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    u, v = T.dir_to_uv(co)
    wcol = palette.water_colors(u, v)
    co2 = co * (T.R + 0.015)
    mesh.vertices.foreach_set("co", co2.astype(np.float32).ravel())
    mesh.update()
    wattr = mesh.color_attributes.new("WaterCol", "FLOAT_COLOR", "POINT")
    wattr.data.foreach_set("color", np.concatenate([wcol, np.ones((nv, 1))], axis=1).astype(np.float32).ravel())
    for p in mesh.polygons:
        p.use_smooth = True
    b.water_obj = obj

    if b.stage < 4:
        mat = b._clay_material("water")
        mesh.materials.append(mat)
        b.water_mat = mat
        print(f"[water] clay, verts={nv}")
        return

    mat = bpy.data.materials.new("Water_Matte" if b.stage == 4 else "Water_Ripples")
    mat.use_nodes = True
    nt = mat.node_tree
    wb = nt.nodes.get("Principled BSDF")
    if b.stage == 4:
        wb.inputs["Base Color"].default_value = lin_rgba("#3A9EB2")
        wb.inputs["Roughness"].default_value = 0.40
        wb.inputs["Specular IOR Level"].default_value = 0.32
        wb.inputs["Metallic"].default_value = 0.0
        wb.inputs["Coat Weight"].default_value = 0.0
    else:
        wa = nt.nodes.new("ShaderNodeAttribute")
        wa.attribute_name = "WaterCol"
        # depth-driven shallow/deep gradient is the base colour; gentle desaturation for reflections
        nt.links.new(wa.outputs["Color"], wb.inputs["Base Color"])
        wb.inputs["Roughness"].default_value = 0.042
        wb.inputs["Metallic"].default_value = 0.26
        wb.inputs["Specular IOR Level"].default_value = 0.82
        wb.inputs["IOR"].default_value = 1.333
        wb.inputs["Coat Weight"].default_value = 0.55
        wb.inputs["Coat Roughness"].default_value = 0.028
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(28.0))
        mp.inputs["Scale"].default_value = (0.78, 1.72, 1.0)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = "X"
        wave.wave_profile = "SIN"
        wave.inputs["Scale"].default_value = 2.15
        wave.inputs["Distortion"].default_value = 6.2
        wave.inputs["Detail"].default_value = 2.0
        wave.inputs["Detail Scale"].default_value = 1.35
        wave.inputs["Detail Roughness"].default_value = 0.62
        nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 2.6
        noise.inputs["Detail"].default_value = 3.2
        noise.inputs["Roughness"].default_value = 0.58
        noise.inputs["Distortion"].default_value = 0.32
        nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
        m1 = nt.nodes.new("ShaderNodeMath")
        m1.operation = "MULTIPLY"
        m1.inputs[1].default_value = 0.36
        nt.links.new(wave.outputs["Fac"], m1.inputs[0])
        m2 = nt.nodes.new("ShaderNodeMath")
        m2.operation = "MULTIPLY"
        m2.inputs[1].default_value = 0.64
        nt.links.new(noise.outputs["Fac"], m2.inputs[0])
        madd = nt.nodes.new("ShaderNodeMath")
        madd.operation = "ADD"
        nt.links.new(m1.outputs[0], madd.inputs[0])
        nt.links.new(m2.outputs[0], madd.inputs[1])
        bump1 = nt.nodes.new("ShaderNodeBump")
        bump1.inputs["Strength"].default_value = 0.22
        bump1.inputs["Distance"].default_value = 0.10
        nt.links.new(madd.outputs[0], bump1.inputs["Height"])
        noise2 = nt.nodes.new("ShaderNodeTexNoise")
        noise2.inputs["Scale"].default_value = 6.8
        noise2.inputs["Detail"].default_value = 2.0
        noise2.inputs["Roughness"].default_value = 0.5
        nt.links.new(mp.outputs["Vector"], noise2.inputs["Vector"])
        bump2 = nt.nodes.new("ShaderNodeBump")
        bump2.inputs["Strength"].default_value = 0.10
        bump2.inputs["Distance"].default_value = 0.035
        nt.links.new(noise2.outputs["Fac"], bump2.inputs["Height"])
        nt.links.new(bump1.outputs["Normal"], bump2.inputs["Normal"])
        nt.links.new(bump2.outputs["Normal"], wb.inputs["Normal"])
        # slight roughness variation for lively specular breakup
        rr = nt.nodes.new("ShaderNodeMapRange")
        rr.inputs["From Min"].default_value = 0.0
        rr.inputs["From Max"].default_value = 1.0
        rr.inputs["To Min"].default_value = 0.034
        rr.inputs["To Max"].default_value = 0.070
        nt.links.new(noise2.outputs["Fac"], rr.inputs["Value"])
        nt.links.new(rr.outputs["Result"], wb.inputs["Roughness"])
    mesh.materials.append(mat)
    b.water_mat = mat
    print(f"[water] {'matte' if b.stage == 4 else 'ripples'} verts={nv} in {time.time()-t0:.2f}s")


# ---------------------------------------------------------------------------
# Water dressing: foam ribbons, ripples, lilies, reeds
# ---------------------------------------------------------------------------
def contour_radii(center, n_angles, radius_spec, mode):
    """Vectorised radial contour finder.

    radius_spec: (start, stop, n_steps); mode:
      lake / islet: scanning radially, land -> water transition
      coast: scanning inward from ocean, water -> land transition
    """
    cx, cy = center
    theta = np.linspace(0, 2 * math.pi, n_angles, endpoint=False)
    r0, r1, nr = radius_spec
    radii = np.linspace(r0, r1, nr)
    U = cx + np.cos(theta)[:, None] * radii[None, :]
    V = cy + np.sin(theta)[:, None] * radii[None, :]
    H = T.terrain_height(U, V)
    if mode in ("lake", "islet"):
        cond = (H[:, :-1] >= 0.0) & (H[:, 1:] < 0.0)
    else:
        cond = (H[:, :-1] < 0.0) & (H[:, 1:] >= 0.0)
    valid = cond.any(axis=1)
    idx = np.argmax(cond, axis=1)
    ar = np.arange(n_angles)
    h0 = H[ar, idx]
    h1 = H[ar, idx + 1]
    frac = np.clip(h0 / (h0 - h1 + 1e-12), 0.0, 1.0)
    r_cross = radii[idx] + (radii[idx + 1] - radii[idx]) * frac
    if not valid.all():
        good = np.where(valid)[0]
        r_cross = np.interp(np.arange(n_angles), good, r_cross[good], period=n_angles)
    return theta, r_cross


def make_foam_band(b, name, center, theta, radii_vals, levels, alpha_profile, water_sign=1.0,
                   extra=0.032, patch_seed=1):
    """Create a foam ribbon following a precomputed contour (r at each theta)."""
    foam_srgb = np.array([0.92, 0.99, 0.97])
    foam_lin = palette.srgb_to_linear(foam_srgb)
    verts = []
    cols = []
    rows = len(levels)
    n = len(theta)
    qx_all = center[0] + np.cos(theta) * radii_vals
    qy_all = center[1] + np.sin(theta) * radii_vals
    n1_all = T.fbm(qx_all * 1.3 + 3.0, qy_all * 1.3 - 2.0, seed=71 + patch_seed, octaves=2)
    n2_all = T.fbm(qx_all * 4.2 - 1.0, qy_all * 4.2 + 5.0, seed=92 + patch_seed, octaves=2)
    for i in range(n + 1):
        ii = i % n
        th = theta[ii]
        r = float(radii_vals[ii])
        cx, cy = center
        dx, dy = math.cos(th), math.sin(th)
        # patchy foam: slow noise along shoreline + fine variation
        n1 = float(n1_all[ii])
        n2 = float(n2_all[ii])
        band = 0.65 + 0.7 * n1
        patch = 0.35 + 0.65 * T.smoothstep(0.32, 0.62, n2)
        for j, (off, alpha) in enumerate(zip(levels, alpha_profile)):
            rr = r + water_sign * off * band
            uu = cx + dx * rr
            vv = cy + dy * rr
            p = T.surface_point(uu, vv, 0.0, extra=extra)
            verts.append((float(p[0]), float(p[1]), float(p[2])))
            cols.append((float(foam_lin[0]), float(foam_lin[1]), float(foam_lin[2]),
                         float(alpha * patch * (0.9 + 0.1 * n1))))
    faces = []
    for i in range(n):
        for j in range(rows - 1):
            a = i * rows + j
            c = (i + 1) * rows + j
            faces.append((a, a + 1, c + 1, c))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for p in mesh.polygons:
        p.use_smooth = True
    attr = mesh.color_attributes.new("Foam", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", np.array(cols, dtype=np.float32).ravel())
    obj = bpy.data.objects.new(name, mesh)
    b.coll("water").objects.link(obj)
    b.objects.append(obj)
    return obj


def make_foam_material(b):
    if "Foam_Surface" in b.mats:
        return b.mats["Foam_Surface"]
    mat = bpy.data.materials.new("Foam_Surface")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Foam"
    nt.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(attr.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.28
    bsdf.inputs["Specular IOR Level"].default_value = 0.5
    bsdf.inputs["Coat Weight"].default_value = 0.25
    bsdf.inputs["Coat Roughness"].default_value = 0.08
    bsdf.inputs["Emission Color"].default_value = lin_rgba("#D6FFFA")
    bsdf.inputs["Emission Strength"].default_value = 0.22
    b.mats["Foam_Surface"] = mat
    return mat


def build_foam(b):
    if b.stage < 5:
        return
    mat = make_foam_material(b)
    t0 = time.time()
    lake_th, lake_r = contour_radii(T.LAKE_C, 300, (4.8, 0.0, 160), "lake")
    coast_th, coast_r = contour_radii(T.CONT_C, 360, (10.0, 0.0, 260), "coast")
    islet_th, islet_r = contour_radii(T.ISLET_C, 120, (0.0, 1.8, 80), "islet")
    objs = []
    objs.append(make_foam_band(b, "Foam_Lake", T.LAKE_C, lake_th, lake_r, (0.0, 0.035, 0.085, 0.16),
                               (0.74, 0.46, 0.18, 0.0), water_sign=-1.0, patch_seed=1))
    objs.append(make_foam_band(b, "Foam_Coast", T.CONT_C, coast_th, coast_r, (0.0, 0.045, 0.11, 0.21),
                               (0.68, 0.42, 0.16, 0.0), water_sign=1.0, patch_seed=2))
    objs.append(make_foam_band(b, "Foam_Islet", T.ISLET_C, islet_th, islet_r, (0.0, 0.028, 0.065, 0.115),
                               (0.70, 0.40, 0.14, 0.0), water_sign=1.0, patch_seed=3))
    for o in objs:
        o.data.materials.append(mat)
    b.foam_mat = mat
    print(f"[foam] contours built in {time.time()-t0:.2f}s")


def ripple_material(b):
    if "Ripple_Cyan" in b.mats:
        return b.mats["Ripple_Cyan"]
    mat = b.mat("Ripple_Cyan", base="#E9FFFB", rough=0.22, alpha=0.34, spec=0.5, coat=0.2, clay="glass")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        bsdf.inputs["Emission Color"].default_value = lin_rgba("#D7FFF9")
        bsdf.inputs["Emission Strength"].default_value = 0.22
    b.mats["Ripple_Cyan"] = mat
    return mat


def add_ring(b, name, u0, v0, r, width=0.025, alpha=1.0, mat=None, extra=0.027, segments=72):
    if mat is None:
        mat = ripple_material(b)
    return AN.build_ripple_ring(b, name, u0, v0, r, width=width, material=mat, coll="water",
                                segments=segments, extra=extra)


def build_water_dressing(b, dock_meta=None):
    """Ripple rings, lily pads, lotus and shoreline reeds (stage 5+)."""
    if b.stage < 5:
        return
    mat = ripple_material(b)
    nmat = AN.nature_mats(b)
    rng = random.Random(909)
    # ripples around the rowboat and dock posts
    if dock_meta is not None:
        for i, info in enumerate(dock_meta["ripples"]):
            use = info["radius"][:2] if info["kind"] == "boat" else info["radius"][:1]
            for k, rr in enumerate(use):
                add_ring(b, f"Ripple_{info['kind']}_{i}_{k}", info["uv"][0], info["uv"][1], rr,
                         width=0.020 if k == 0 else 0.015, mat=mat, segments=64 if info["kind"] == "boat" else 40)
    # lily pads + small ripples, kept away from boat and dock lane
    boat_uv = dock_meta["boat_uv"] if dock_meta else None
    pads = [
        (1.45, -2.38, 0.205, True), (1.82, -2.56, 0.145, False), (3.48, -2.28, 0.19, True),
        (3.88, -0.82, 0.165, False), (2.82, -2.42, 0.22, False), (2.10, -0.28, 0.18, False),
        (3.28, -2.02, 0.15, True), (4.15, -1.24, 0.17, False),
    ]
    count = 0
    for i, (u, v, r, lotus) in enumerate(pads):
        if b.stage == 5 and i >= 5:
            continue
        if float(T.terrain_height(u, v)) > -0.08:
            continue
        if boat_uv is not None and math.hypot(u - boat_uv[0], v - boat_uv[1]) < 0.95:
            continue
        frame = b.frame(u, v, h=0.0, extra=0.022, yaw=rng.uniform(0, 360))
        AN.build_lilypad(b, f"Lily_{i}", frame, r, nmat, lotus=lotus, coll="water")
        if lotus:
            add_ring(b, f"LilyRipple_{i}", u, v, r + 0.19, width=0.014, mat=mat, segments=48)
        elif i % 4 == 0:
            add_ring(b, f"LilyRipple_{i}", u, v, r + 0.14, width=0.012, mat=mat, segments=48)
        count += 1
        # a small floating blossom / petal nearby
        if i % 3 == 1:
            pframe = b.frame(u + 0.28, v + 0.10, h=0.0, extra=0.030, yaw=20)
            b.sphere(f"Petal_{i}", (0.045, 0.065, 0.018), nmat["lotus"], frame=pframe, loc=(0, 0, 0),
                     rot=(0.1, 0.2, 0.5), subdiv=2, smooth=True, coll="water")
    # reeds clusters at the shoreline (avoid the dock approach at ~214 deg)
    reed_angles = [183.0, 318.0] if b.stage == 5 else [183.0, 318.0, 252.0, 30.0, 140.0]
    for i, ang in enumerate(reed_angles):
        try:
            su, sv = AV.lake_shore_uv(ang, h_target=0.10)
        except Exception:
            continue
        hh = float(T.terrain_height(su, sv))
        frame = b.frame(su, sv, h=hh, extra=-0.015, yaw=rng.uniform(-20, 20))
        AN.build_reeds(b, f"Reeds_{i}", frame, scale=0.95 if i % 2 == 0 else 1.1, n=nmat, coll="details")
        # tiny waterline ripples beside reeds
        if i == 0:
            add_ring(b, f"ReedRipple_{i}", su - 0.25, sv + 0.10, 0.27, width=0.018, mat=mat, segments=40)


# ---------------------------------------------------------------------------
# Village, characters, lanterns, paths
# ---------------------------------------------------------------------------
def build_village(b):
    m = AV.mats(b)
    green = ground_target(b, G, extra=0.7)
    detail = b.stage >= 6
    houses = {}
    houses["H1"] = AV.build_house_h1(b, m, u=H1_POS[0], v=H1_POS[1], yaw=-4.0, detail=detail, face_target=green)
    houses["H2"] = AV.build_house_h2(b, m, u=H2_POS[0], v=H2_POS[1], yaw=4.0, detail=detail, face_target=green)
    houses["H3"] = AV.build_house_h3_cafe(b, m, u=H3_POS[0], v=H3_POS[1], yaw=-3.0, detail=detail, face_target=green)
    b.houses = houses
    b.village_mats = m

    # practical lamps attached to the buildings
    h1_lamp = AV.build_lantern(b, m, "H1_Door_Lantern", houses["H1"]["door_lamp_world"],
                               scale=0.72, glass_key="lantern_glass", hang_from=houses["H1"]["door_lamp_hang"])
    b.house_lamps = {"H1": h1_lamp}

    # two lantern posts flanking the green, one near the café path, one by H1/H2 path
    lamp_posts = {}
    for key, (lu, lv), yaw, sc in [
        ("Lamp_PathWest", (-2.32, -1.72), 18.0, 1.0),
        ("Lamp_PathEast", (-0.78, -1.56), -16.0, 0.96),
        ("Lamp_CafeDock", (0.32, -2.16), -24.0, 0.92),
    ]:
        info = AV.build_lantern_post(b, m, key, lu, lv, yaw=yaw, coll="village")
        lamp_posts[key] = info
    b.lamp_posts = lamp_posts
    return houses


def build_characters(b):
    c = AV._char_mats(b)
    target_c = b.point(C_POS[0], C_POS[1], extra=0.82)
    target_c2 = b.point(-0.05, -0.30, extra=0.85)
    meta_a = AV.build_character(b, c, "Milo", A_POS[0], A_POS[1], target_c, scale=A_CHAR_SCALE, look="a")
    meta_b = AV.build_character(b, c, "Luma", B_POS[0], B_POS[1], target_c2, scale=B_CHAR_SCALE, look="b")
    meta_c = AV.build_character(b, c, "Pip", C_POS[0], C_POS[1], None, scale=C_CHAR_SCALE, look="c")
    b.char_metas = {"Milo": meta_a, "Luma": meta_b, "Pip": meta_c}
    b.coll("bubble_hero")
    b.coll("bubble_closeup")
    AV.build_speech_bubble(b, "Bubble_Milo", meta_a, icon="dots", offset=(-0.20, 0.0, 0.34), tail_x=0.12,
                           coll="bubble_hero", cam_pos=b.cam_pos, up_hint=(0.0, 0.0, 1.0))
    AV.build_speech_bubble(b, "Bubble_Luma", meta_b, icon="heart", offset=(0.20, 0.0, 0.36), tail_x=-0.12,
                           coll="bubble_hero", cam_pos=b.cam_pos, up_hint=(0.0, 0.0, 1.0))
    if b.close_camera is not None:
        up_local = Vector(T.surface_point(G[0], G[1], float(T.terrain_height(G[0], G[1])), extra=0.0)).normalized()
        cpos = b.close_camera.matrix_world.translation.copy()
        AV.build_speech_bubble(b, "Bubble_Milo_Close", meta_a, icon="dots", offset=(-0.22, 0.0, 0.28),
                               tail_x=0.12, coll="bubble_closeup", cam_pos=cpos, up_hint=tuple(up_local))
        AV.build_speech_bubble(b, "Bubble_Luma_Close", meta_b, icon="heart", offset=(0.22, 0.0, 0.28),
                               tail_x=-0.12, coll="bubble_closeup", cam_pos=cpos, up_hint=tuple(up_local))
    return b.char_metas


def _stone_path(b, name, points, spacing=0.34, start_trim=0.0, end_trim=0.45):
    m = b.village_mats
    rng = random.Random(hash(name) & 0xFFFF)
    # build arc-length parameterisation from uv polyline
    pts = [Vector((p[0], p[1])) for p in points]
    seglen = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    total = sum(seglen)
    if total <= start_trim + end_trim + 0.05:
        return

    def pos_at(t):
        d = min(max(t, 0.0), total)
        for i, sl in enumerate(seglen):
            if d <= sl or i == len(seglen) - 1:
                f = 0.0 if sl < 1e-6 else min(d / sl, 1.0)
                p = pts[i].lerp(pts[i + 1], f)
                tdir = (pts[i + 1] - pts[i])
                if tdir.length > 1e-6:
                    tdir.normalize()
                return p, Vector((-tdir.y, tdir.x))
            d -= sl

    s = start_trim + spacing * 0.4
    idx = 0
    while s <= total - end_trim:
        p, perp = pos_at(s)
        jitter = rng.uniform(-0.075, 0.075)
        p = p + perp * jitter
        hh = float(T.terrain_height(p.x, p.y))
        if hh < 0.12:
            s += spacing
            continue
        frame = b.frame(p.x, p.y, h=hh, extra=0.02, yaw=rng.uniform(-25, 25))
        w = rng.uniform(0.30, 0.46)
        d = rng.uniform(0.23, 0.33)
        thick = rng.uniform(0.055, 0.075)
        mat = m["stone_path"] if idx % 3 else m["stone_path_alt"]
        b.box(f"{name}_stone{idx}", (w, d, thick), mat, frame=frame, loc=(0, 0, thick * 0.35),
              rot=(0, 0, 0), bevel=0.04, segs=2, coll="village")
        idx += 1
        s += spacing * rng.uniform(0.9, 1.12)


def build_paths(b):
    paths = [
        ("Path_H1", [(-2.72, -1.50), (-2.45, -1.42), (-2.05, -1.32), (-1.76, -1.27)]),
        ("Path_H2", [(-3.12, -1.90), (-2.72, -1.73), (-2.25, -1.52), (-1.77, -1.31)]),
        ("Path_H3", [(-1.72, -2.42), (-1.62, -2.05), (-1.50, -1.66), (-1.48, -1.38)]),
        ("Path_Dock", [(-1.38, -2.48), (-0.90, -2.62), (-0.18, -2.38), (0.54, -2.15), (1.02, -2.02)]),
    ]
    b.path_specs = paths
    for nm, pts in paths:
        _stone_path(b, nm, pts, spacing=0.33, start_trim=0.05, end_trim=0.48)


def build_islet(b):
    m = AV.mats(b)
    info = AV.build_islet_tree_and_crystal(b, m)
    b.islet_info = info
    return info


def build_dock(b):
    m = AV.mats(b)
    meta = AV.build_dock_and_boat(b, m, angle_deg=214.0)
    b.dock_meta = meta
    return meta


def build_campfire(b):
    m = AV.mats(b)
    info = AV.build_campfire(b, m, u=G[0], v=G[1] - 0.02)
    b.campfire = info
    return info


# ---------------------------------------------------------------------------
# Practical lights (stage 8 only)
# ---------------------------------------------------------------------------
def add_practical_lights(b):
    if b.stage < 8:
        return
    # warm spill from windows and doors
    for hname, meta in b.houses.items():
        for i, wpos in enumerate(meta["window_worlds"]):
            p = Vector(wpos)
            # push slightly forward / down so light spills onto sill and ground
            b.add_light(f"Window_{hname}_{i}", "POINT", p, energy=4.5, color=(1.0, 0.62, 0.30), radius=0.26, coll="lights")
    # lanterns on houses/posts/dock
    for lam in b.house_lamps.values():
        p = lam["light_world"]
        b.add_light("Lamp_H1_Door", "POINT", p, energy=9.0, color=(1.0, 0.66, 0.35), radius=0.20, coll="lights")
    for key, info in b.lamp_posts.items():
        p = info["lamp"]["light_world"]
        b.add_light(key + "_light", "POINT", p, energy=10.0, color=(1.0, 0.67, 0.37), radius=0.20, coll="lights")
    if getattr(b, "dock_meta", None) is not None:
        p = b.dock_meta["lamp_info"]["light_world"]
        b.add_light("Dock_Lantern_Light", "POINT", p, energy=7.0, color=(1.0, 0.66, 0.36), radius=0.18, coll="lights")
    # campfire
    p = b.campfire["flame_world"]
    b.add_light("Campfire_Light", "POINT", p, energy=24.0, color=(1.0, 0.44, 0.18), radius=0.26, coll="lights")
    # far cool crystal light on the islet
    p = b.islet_info["crystal_world"]
    b.add_light("Islet_Crystal_Light", "POINT", p, energy=14.0, color=(0.44, 0.84, 1.0), radius=0.32, coll="lights")


def build_halo(b):
    """Camera-facing soft cyan atmosphere glow for the hero planet shot (stage 6+)."""
    if b.stage < 6:
        return
    coll = b.coll("atmosphere")
    H = 15.0
    frame = b.billboard(Vector((0.0, 0.0, 0.0)), up_hint=(0.0, 0.0, 1.0), cam_pos=b.cam_pos)
    mesh = bpy.data.meshes.new("Planet_Atmosphere_Halo")
    # local -Y points at the camera in a billboard frame, so the quad lives in the XZ plane
    verts = [(-H, 0.0, -H), (H, 0.0, -H), (H, 0.0, H), (-H, 0.0, H)]
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    mesh.update()
    # Generated coordinates should span 0..1 over the plane.
    uv = mesh.uv_layers.new(name="HaloUV")
    for loop, co in zip(mesh.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[loop.index].uv = co
    obj = bpy.data.objects.new("Planet_Atmosphere_Halo", mesh)
    coll.objects.link(obj)
    obj.matrix_world = frame
    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False
    mat = bpy.data.materials.new("Atmosphere_Halo_Mat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin_rgba("#B8E3FF")
    em.inputs["Strength"].default_value = 0.70
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    stops = [(0.300, 0.0), (0.316, 0.52), (0.333, 0.46), (0.352, 0.22), (0.375, 0.07), (0.410, 0.016), (0.462, 0.0)]
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = (stops[0][1], stops[0][1], stops[0][1], 1.0)
    cr.elements[1].position = stops[1][0]
    cr.elements[1].color = (stops[1][1], stops[1][1], stops[1][1], 1.0)
    for pos, val in stops[2:]:
        el = cr.elements.new(pos)
        el.color = (val, val, val, 1.0)
    nt.links.new(tc.outputs["UV"], sub.inputs[0])
    nt.links.new(sub.outputs["Vector"], ln.inputs[0])
    nt.links.new(ln.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mesh.materials.append(mat)
    b.halo_obj = obj
    print("[halo] atmosphere glow added")


# ---------------------------------------------------------------------------
# Compositor grade / bloom
# ---------------------------------------------------------------------------
def setup_compositor(b):
    st = b.stage
    s = b.scene
    if st < 7:
        s.use_nodes = False
        return
    ng = bpy.data.node_groups.new("StarSprout_Compositor", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    out = ng.nodes.new("NodeGroupOutput")
    rl = ng.nodes.new("CompositorNodeRLayers")
    cb = ng.nodes.new("CompositorNodeColorBalance")
    cb.inputs[4].default_value = (0.945, 0.985, 1.055, 1.0)   # cool shadows / lift
    cb.inputs[8].default_value = (1.050, 1.012, 0.945, 1.0)   # warm highlights / gain
    hs = ng.nodes.new("CompositorNodeHueSat")
    hs.inputs["Hue"].default_value = 0.502
    hs.inputs["Saturation"].default_value = 1.065 if st == 7 else 1.075
    hs.inputs["Value"].default_value = 1.01
    bc = ng.nodes.new("CompositorNodeBrightContrast")
    bc.inputs["Brightness"].default_value = 0.0
    bc.inputs["Contrast"].default_value = 2.0
    ng.links.new(rl.outputs["Image"], cb.inputs["Image"])
    ng.links.new(cb.outputs["Image"], hs.inputs["Image"])
    ng.links.new(hs.outputs["Image"], bc.inputs["Image"])
    last = bc
    if st >= 8:
        gl = ng.nodes.new("CompositorNodeGlare")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Quality"].default_value = "High"
        gl.inputs["Threshold"].default_value = 1.12
        gl.inputs["Smoothness"].default_value = 0.35
        gl.inputs["Strength"].default_value = 0.24
        gl.inputs["Size"].default_value = 0.50
        gl.inputs["Saturation"].default_value = 0.95
        ng.links.new(last.outputs["Image"], gl.inputs["Image"])
        last = gl
    ng.links.new(last.outputs["Image"], out.inputs[0])
    s.compositing_node_group = ng
    s.use_nodes = True
    s.render.use_compositing = True
    b.comp_group = ng


# ---------------------------------------------------------------------------
# Build & render
# ---------------------------------------------------------------------------
def build_all(stage, samples=64, res=1000, cam_cfg=None, closeup_cfg=None):
    t_start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b = Builder(stage)
    b.setup_collections()
    cc = dict(cam_uv=(0.35, 0.39), target_uv=(-0.05, -0.12), distance=37.5, lens=55.0,
              target_extra=0.35)
    if cam_cfg:
        cc.update({k: v for k, v in cam_cfg.items() if v is not None})
    cam_dir = T.uv_to_dir(cc["cam_uv"][0], cc["cam_uv"][1])
    b.setup_cameras(cam_dir=tuple(float(x) for x in cam_dir), distance=cc["distance"], lens=cc["lens"],
                    target_uv=cc["target_uv"], target_extra=cc["target_extra"])
    b.cam_cfg = cc
    closeup_camera(b, closeup_cfg)
    b.setup_engine(samples=samples, res=res)
    setup_world_and_lighting(b)
    build_terrain(b)
    print(f"[build] terrain {time.time()-t_start:.1f}s")
    build_water(b)
    print(f"[build] water {time.time()-t_start:.1f}s")
    build_dock(b)
    build_islet(b)
    build_village(b)
    print(f"[build] village {time.time()-t_start:.1f}s")
    build_campfire(b)
    build_characters(b)
    build_paths(b)
    build_foam(b)
    build_water_dressing(b, dock_meta=b.dock_meta)
    print(f"[build] fx/characters {time.time()-t_start:.1f}s")
    # Extra dressing & vegetation are attached in a separate module to keep this file readable.
    try:
        import dressing
        dressing.build_all_dressing(b)
    except ImportError:
        pass
    build_halo(b)
    add_practical_lights(b)
    setup_compositor(b)
    print(f"[build] all built in {time.time()-t_start:.1f}s, objects={len(b.objects)}")
    return b


def closeup_camera(b, cfg=None):
    """Create a low-angle second camera focused on the campfire conversation and café."""
    cfg = cfg or {}
    cu, cv = cfg.get("uv", (1.90, 2.20))
    alt = cfg.get("alt", 3.10)
    tu, tv = cfg.get("target_uv", (G[0] + 0.22, G[1] - 0.20))
    te = cfg.get("target_extra", 0.85)
    lens = cfg.get("lens", 43.0)
    cpos2 = Vector(T.surface_point(cu, cv, 0.0, extra=alt))
    target = b.point(tu, tv, extra=te)
    forward = (target - cpos2).normalized()
    # Roll the camera so the local "up" at the village is upright in the close-up,
    # rather than the global Z axis (which makes a tiny-planet view look tilted).
    up_hint = Vector(T.surface_point(G[0], G[1], float(T.terrain_height(G[0], G[1])), extra=0.0)).normalized()
    up_screen = up_hint - forward * up_hint.dot(forward)
    if up_screen.length < 1e-5:
        up_screen = Vector((0.0, 0.0, 1.0))
    up_screen.normalize()
    right = forward.cross(up_screen).normalized()
    zloc = -forward
    rot = Matrix((
        (right.x, up_screen.x, zloc.x),
        (right.y, up_screen.y, zloc.y),
        (right.z, up_screen.z, zloc.z),
    )).to_4x4()
    cd = bpy.data.cameras.new("Camera_VillageCloseup")
    cd.lens = lens
    cd.sensor_width = 36.0
    cam = bpy.data.objects.new("Camera_VillageCloseup", cd)
    b.coll("cameras").objects.link(cam)
    cam.matrix_world = Matrix.Translation(cpos2) @ rot
    b.close_camera = cam
    return cam


def lake_camera(b, cfg=None):
    """A low-angle second camera across the lake toward the islet and mountains."""
    cfg = cfg or {}
    cu, cv = cfg.get("uv", (0.40, -4.00))
    alt = cfg.get("alt", 3.25)
    tu, tv = cfg.get("target_uv", (2.75, -0.50))
    te = cfg.get("target_extra", 0.45)
    lens = cfg.get("lens", 48.0)
    cpos = Vector(T.surface_point(cu, cv, 0.0, extra=alt))
    target = b.point(tu, tv, extra=te)
    forward = (target - cpos).normalized()
    up_uv = cfg.get("up_uv", (T.LAKE_C[0], T.LAKE_C[1]))
    up_hint = Vector(T.surface_point(up_uv[0], up_uv[1], 0.0, extra=0.0)).normalized()
    up_screen = up_hint - forward * up_hint.dot(forward)
    if up_screen.length < 1e-5:
        up_screen = Vector((0.0, 0.0, 1.0))
    up_screen.normalize()
    right = forward.cross(up_screen).normalized()
    zloc = -forward
    rot = Matrix((
        (right.x, up_screen.x, zloc.x),
        (right.y, up_screen.y, zloc.y),
        (right.z, up_screen.z, zloc.z),
    )).to_4x4()
    cd = bpy.data.cameras.new("Camera_LakeCloseup")
    cd.lens = lens
    cd.sensor_width = 36.0
    cam = bpy.data.objects.new("Camera_LakeCloseup", cd)
    b.coll("cameras").objects.link(cam)
    cam.matrix_world = Matrix.Translation(cpos) @ rot
    b.lake_camera = cam
    return cam


def main():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", type=int, default=8)
    ap.add_argument("--res", type=int, default=1000)
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--out", type=str, default="")
    ap.add_argument("--save-blend", action="store_true")
    ap.add_argument("--closeup", action="store_true")
    ap.add_argument("--only-closeup", action="store_true")
    ap.add_argument("--only-lake", action="store_true")
    ap.add_argument("--skip-render", action="store_true")
    ap.add_argument("--closeup-uv", type=float, nargs=2, default=None)
    ap.add_argument("--closeup-alt", type=float, default=None)
    ap.add_argument("--closeup-target-uv", type=float, nargs=2, default=None)
    ap.add_argument("--closeup-target-extra", type=float, default=None)
    ap.add_argument("--closeup-lens", type=float, default=None)
    ap.add_argument("--closeup-res", type=int, default=1600)
    ap.add_argument("--closeup-samples", type=int, default=48)
    ap.add_argument("--lake-closeup", action="store_true")
    ap.add_argument("--lake-uv", type=float, nargs=2, default=None)
    ap.add_argument("--lake-alt", type=float, default=None)
    ap.add_argument("--lake-target-uv", type=float, nargs=2, default=None)
    ap.add_argument("--lake-target-extra", type=float, default=None)
    ap.add_argument("--lake-lens", type=float, default=None)
    ap.add_argument("--lake-res", type=int, default=1600)
    ap.add_argument("--lake-samples", type=int, default=48)
    ap.add_argument("--cam-uv", type=float, nargs=2, default=None)
    ap.add_argument("--target-uv", type=float, nargs=2, default=None)
    ap.add_argument("--distance", type=float, default=None)
    ap.add_argument("--lens", type=float, default=None)
    ap.add_argument("--target-extra", type=float, default=None)
    args = ap.parse_args(argv)
    stage = args.stage
    t0 = time.time()
    cam_cfg = None
    if any(v is not None for v in (args.cam_uv, args.target_uv, args.distance, args.lens, args.target_extra)):
        cam_cfg = {}
        if args.cam_uv is not None:
            cam_cfg["cam_uv"] = tuple(args.cam_uv)
        if args.target_uv is not None:
            cam_cfg["target_uv"] = tuple(args.target_uv)
        if args.distance is not None:
            cam_cfg["distance"] = args.distance
        if args.lens is not None:
            cam_cfg["lens"] = args.lens
        if args.target_extra is not None:
            cam_cfg["target_extra"] = args.target_extra
    closeup_cfg = {}
    if args.closeup_uv is not None:
        closeup_cfg["uv"] = tuple(args.closeup_uv)
    if args.closeup_alt is not None:
        closeup_cfg["alt"] = args.closeup_alt
    if args.closeup_target_uv is not None:
        closeup_cfg["target_uv"] = tuple(args.closeup_target_uv)
    if args.closeup_target_extra is not None:
        closeup_cfg["target_extra"] = args.closeup_target_extra
    if args.closeup_lens is not None:
        closeup_cfg["lens"] = args.closeup_lens
    b = build_all(stage, samples=args.samples, res=args.res, cam_cfg=cam_cfg, closeup_cfg=closeup_cfg)
    # Hero bubbles and close-up bubbles are separate billboards; only one set renders at a time.
    bpy.data.collections["bubble_closeup"].hide_render = True
    bpy.data.collections["bubble_hero"].hide_render = False
    info = STAGES[stage]
    out = Path(args.out) if args.out else RENDERS / "stages" / f"{info['code']}_{info['slug']}.png"
    if not args.only_closeup and not args.only_lake and not args.skip_render:
        b.render(out, res=args.res, samples=args.samples)
    if args.closeup and not args.skip_render and not args.only_lake:
        bpy.data.collections["bubble_hero"].hide_render = True
        bpy.data.collections["bubble_closeup"].hide_render = False
        if "atmosphere" in bpy.data.collections:
            bpy.data.collections["atmosphere"].hide_render = True
        b.render(RENDERS / "closeup_village.png", res=args.closeup_res, samples=args.closeup_samples, camera=b.close_camera)
        bpy.data.collections["bubble_hero"].hide_render = False
        bpy.data.collections["bubble_closeup"].hide_render = True
        if "atmosphere" in bpy.data.collections:
            bpy.data.collections["atmosphere"].hide_render = False
    if args.lake_closeup and not args.skip_render:
        lake_cfg = {}
        if args.lake_uv is not None:
            lake_cfg["uv"] = tuple(args.lake_uv)
        if args.lake_alt is not None:
            lake_cfg["alt"] = args.lake_alt
        if args.lake_target_uv is not None:
            lake_cfg["target_uv"] = tuple(args.lake_target_uv)
        if args.lake_target_extra is not None:
            lake_cfg["target_extra"] = args.lake_target_extra
        if args.lake_lens is not None:
            lake_cfg["lens"] = args.lake_lens
        cam = lake_camera(b, lake_cfg)
        bpy.data.collections["bubble_hero"].hide_render = True
        bpy.data.collections["bubble_closeup"].hide_render = True
        if "atmosphere" in bpy.data.collections:
            bpy.data.collections["atmosphere"].hide_render = True
        b.render(RENDERS / "closeup_lake.png", res=args.lake_res, samples=args.lake_samples, camera=cam)
        bpy.data.collections["bubble_hero"].hide_render = False
        bpy.data.collections["bubble_closeup"].hide_render = True
        if "atmosphere" in bpy.data.collections:
            bpy.data.collections["atmosphere"].hide_render = False
    b.scene.camera = b.main_camera
    if args.save_blend:
        b.scene.camera = b.main_camera
        b.scene.render.resolution_x = 2000
        b.scene.render.resolution_y = 2000
        b.scene.cycles.samples = 96
        b.scene.render.filepath = str(RENDERS / "final_hero.png")
        bpy.data.collections["bubble_hero"].hide_render = False
        bpy.data.collections["bubble_closeup"].hide_render = True
        if "atmosphere" in bpy.data.collections:
            bpy.data.collections["atmosphere"].hide_render = False
        note = bpy.data.texts.new("READ_ME_星芽村")
        note.write(
            "星芽村 · StarSprout / Roblox 风格微型星球\n"
            "==============================================\n"
            "最终镜头：Camera_Hero（活动相机）。Camera_VillageCloseup 与 Camera_LakeCloseup 为两个低机位细节相机。\n"
            "场景按 00–08 九步构建，完整重建命令见 星芽村_制作说明.md。\n"
            "渲染：Cycles / AgX / 2000×2000；星图已打包。\n"
            "材质与灯光均可在集合 01_Terrain … 08_Lights 中继续编辑。\n"
        )
        try:
            bpy.ops.file.pack_all()
        except Exception as exc:
            print("[blend] pack warning:", exc)
        blend_path = ROOT / "星芽村_StarSprout_Planet.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
        print(f"[blend] saved {blend_path}")
    print(f"[done] stage {stage} total {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
