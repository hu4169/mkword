"""Shared Blender helpers for the StarSprout miniature planet scene."""
import math
import random
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

import terrain as T
import palette

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
RENDERS = ROOT / "renders"
SPACE_BG = ASSETS / "space_equirect.png"


def lin_rgba(hex_value, alpha=1.0):
    c = palette.hex_lin(hex_value)
    return (float(c[0]), float(c[1]), float(c[2]), alpha)


def smoothstep(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def torus_mesh_verts_faces(major_r, minor_r, major_seg=32, minor_seg=10):
    verts = []
    faces = []
    for i in range(major_seg):
        a = 2.0 * math.pi * i / major_seg
        ca, sa = math.cos(a), math.sin(a)
        for j in range(minor_seg):
            b = 2.0 * math.pi * j / minor_seg
            rr = major_r + minor_r * math.cos(b)
            verts.append((rr * ca, rr * sa, minor_r * math.sin(b)))
    for i in range(major_seg):
        ni = (i + 1) % major_seg
        for j in range(minor_seg):
            nj = (j + 1) % minor_seg
            a = i * minor_seg + j
            b = ni * minor_seg + j
            c = ni * minor_seg + nj
            d = i * minor_seg + nj
            faces.append((a, b, c, d))
    return verts, faces


class Builder:
    def __init__(self, stage):
        self.stage = stage
        self.stage = int(stage)
        self.scene = bpy.context.scene
        self.colls = {}
        self.mats = {}
        self.objects = []
        self.rng = random.Random(20270101)
        self.main_camera = None
        self.close_camera = None
        self.cam_pos = Vector((0.0, -32.0, 18.0))
        self.cam_target = Vector((0.0, 0.0, 0.0))
        self._clay_mats = {}

    # ------------------------------------------------------------------ scene
    def setup_engine(self, samples=64, res=1200, preview=False):
        s = self.scene
        s.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.refresh_devices()
        gpu_kind = None
        for kind in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind
                prefs.refresh_devices()
                if any(d.type == kind for d in prefs.devices):
                    gpu_kind = kind
                    break
            except Exception:
                continue
        if gpu_kind:
            for d in prefs.devices:
                d.use = d.type == gpu_kind
            s.cycles.device = "GPU"
            print(f"[render] GPU {gpu_kind} selected")
        else:
            s.cycles.device = "CPU"
            print("[render] CPU fallback")
        s.cycles.samples = samples
        s.cycles.use_adaptive_sampling = True
        s.cycles.adaptive_threshold = 0.02
        s.cycles.adaptive_min_samples = max(8, samples // 4)
        s.cycles.use_denoising = True
        try:
            s.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
        s.cycles.max_bounces = 6
        s.cycles.diffuse_bounces = 3
        s.cycles.glossy_bounces = 4
        s.cycles.transmission_bounces = 4
        s.cycles.transparent_max_bounces = 8
        s.cycles.volume_bounces = 0
        s.cycles.caustics_reflective = False
        s.cycles.caustics_refractive = False
        s.cycles.sample_clamp_indirect = 8.0
        s.render.resolution_x = res
        s.render.resolution_y = res
        s.render.resolution_percentage = 100
        s.render.film_transparent = False
        s.render.image_settings.file_format = "PNG"
        s.render.image_settings.color_mode = "RGB"
        s.render.image_settings.color_depth = "8"
        s.render.image_settings.compression = 25
        s.render.use_file_extension = True
        s.render.use_persistent_data = False
        # Colour management
        s.view_settings.view_transform = "AgX"
        try:
            s.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            pass
        s.view_settings.exposure = 0.0
        s.view_settings.gamma = 1.0

    def setup_collections(self):
        names = [
            ("terrain", "01_Terrain"),
            ("water", "02_Water"),
            ("village", "03_Village"),
            ("characters", "04_Characters"),
            ("vegetation", "05_Vegetation"),
            ("details", "06_Details"),
            ("space", "07_Space"),
            ("lights", "08_Lights"),
            ("cameras", "09_Cameras"),
            ("helpers", "00_Helpers"),
        ]
        for key, nm in names:
            c = bpy.data.collections.new(nm)
            self.scene.collection.children.link(c)
            self.colls[key] = c

    def coll(self, key):
        if key not in self.colls:
            c = bpy.data.collections.new(key)
            self.scene.collection.children.link(c)
            self.colls[key] = c
        return self.colls[key]

    def setup_cameras(self, cam_dir=(0.035, -1.0, 0.54), distance=38.0, lens=55.0,
                      target_uv=(0.10, 0.05), target_extra=0.4):
        cd = Vector(cam_dir).normalized()
        self.cam_pos = cd * distance
        self.cam_target = Vector(T.surface_point(target_uv[0], target_uv[1], 0.45, extra=target_extra))
        cam_data = bpy.data.cameras.new("Camera_Hero")
        cam_data.lens = lens
        cam_data.sensor_width = 36.0
        cam_data.clip_start = 0.1
        cam_data.clip_end = 300.0
        cam = bpy.data.objects.new("Camera_Hero", cam_data)
        self.coll("cameras").objects.link(cam)
        cam.location = self.cam_pos
        cam.rotation_euler = (self.cam_target - self.cam_pos).to_track_quat("-Z", "Y").to_euler()
        self.main_camera = cam
        self.scene.camera = cam
        return cam

    def setup_world(self, strength=0.55, bg_color=None, env_rotation_z=0.0):
        world = bpy.data.worlds.new("World_Starfield")
        world.use_nodes = True
        self.scene.world = world
        nt = world.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputWorld")
        bg = nt.nodes.new("ShaderNodeBackground")
        bg.inputs["Strength"].default_value = strength
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
        if bg_color is not None:
            bg.inputs["Color"].default_value = (bg_color[0], bg_color[1], bg_color[2], 1.0)
        else:
            env = nt.nodes.new("ShaderNodeTexEnvironment")
            img = bpy.data.images.load(str(SPACE_BG), check_existing=True)
            env.image = img
            if abs(env_rotation_z) > 1e-6:
                tc = nt.nodes.new("ShaderNodeTexCoord")
                mp = nt.nodes.new("ShaderNodeMapping")
                mp.inputs["Rotation"].default_value = (0.0, 0.0, env_rotation_z)
                nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
                nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
            nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        self.world = world
        self.world_bg = bg
        return world

    # -------------------------------------------------------------- materials
    CLAY_TINTS = {
        "main": "#DFD0BC",
        "water": "#9DBCC5",
        "glass": "#BFAE97",
        "dark": "#AA9D8C",
        "paper": "#E7DECD",
        "leaf": "#C5C7AA",
    }

    def _clay_material(self, tint_key):
        key = f"Clay_{tint_key}"
        if key in self.mats:
            return self.mats[key]
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        color = lin_rgba(self.CLAY_TINTS.get(tint_key, self.CLAY_TINTS["main"]))
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = 0.74
        bsdf.inputs["Specular IOR Level"].default_value = 0.32
        bsdf.inputs["Metallic"].default_value = 0.0
        if self.stage >= 3:
            ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao.samples = 8
            ao.inputs["Distance"].default_value = 1.05
            ao.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
            mix = nt.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MULTIPLY"
            mix.inputs["Fac"].default_value = 0.96 if self.stage == 3 else 0.88
            mix.inputs["Color1"].default_value = color
            nt.links.new(ao.outputs["Color"], mix.inputs["Color2"])
            nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
        self.mats[key] = mat
        return mat

    def mat(self, key, base="#FFFFFF", rough=0.6, metal=0.0, spec=0.5, coat=0.0,
            coat_rough=0.05, clay="main", lit=None, alpha=1.0, transmission=0.0,
            sheen=0.0, anisotropy=0.0):
        """Get or create a material. Stages 0-3 use unified clay materials."""
        if key in self.mats:
            return self.mats[key]
        if self.stage < 4:
            mat = self._clay_material(clay)
            self.mats[key] = mat
            return mat
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        color = lin_rgba(base, alpha)
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Specular IOR Level"].default_value = spec
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
        bsdf.inputs["Transmission Weight"].default_value = transmission
        bsdf.inputs["Sheen Weight"].default_value = sheen
        bsdf.inputs["Anisotropic"].default_value = anisotropy
        if alpha < 1.0:
            bsdf.inputs["Alpha"].default_value = alpha
        is_lit = lit is not None and self.stage >= 8
        if lit is not None and is_lit:
            em_color, em_strength = lit
            bsdf.inputs["Emission Color"].default_value = lin_rgba(em_color)
            bsdf.inputs["Emission Strength"].default_value = em_strength
        # Ambient-occlusion colour layering (contact hierarchy).
        if self.stage >= 3 and not (lit is not None and is_lit):
            ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao.samples = 8
            ao.inputs["Distance"].default_value = 0.65
            ao.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
            mix = nt.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MULTIPLY"
            mix.inputs["Fac"].default_value = 0.82
            mix.inputs["Color1"].default_value = color
            nt.links.new(ao.outputs["Color"], mix.inputs["Color2"])
            nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
        self.mats[key] = mat
        return mat

    def simple_mat(self, key, color, rough=0.5, metal=0.0, emission=0.0):
        if key in self.mats:
            return self.mats[key]
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = lin_rgba(color)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if emission > 0:
            bsdf.inputs["Emission Color"].default_value = lin_rgba(color)
            bsdf.inputs["Emission Strength"].default_value = emission
        self.mats[key] = mat
        return mat

    # ------------------------------------------------------------- mesh utils
    def _finish(self, name, mesh, matrix, material, coll, bevel, segs, smooth, bevel_angle=40.0):
        obj = bpy.data.objects.new(name, mesh)
        self.coll(coll).objects.link(obj)
        obj.matrix_world = matrix
        if material is not None:
            mesh.materials.append(material)
        if bevel and bevel > 0 and self.stage >= 1:
            mod = obj.modifiers.new("Bevel", "BEVEL")
            mod.width = float(bevel)
            mod.segments = int(segs)
            mod.limit_method = "ANGLE"
            mod.angle_limit = math.radians(bevel_angle)
            mod.use_clamp_overlap = True
            mod.harden_normals = bool(smooth)
            mod.miter_outer = "MITER_ARC"
            if smooth:
                wn = obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
                wn.keep_sharp = True
                wn.weight = 50
        if smooth:
            for p in mesh.polygons:
                p.use_smooth = True
        self.objects.append(obj)
        return obj

    def _matrix(self, frame, loc=(0, 0, 0), rot=(0, 0, 0)):
        base = frame if frame is not None else Matrix.Identity(4)
        return base @ Matrix.Translation(Vector(loc)) @ Euler(rot, "XYZ").to_matrix().to_4x4()

    def box(self, name, dims, material, frame=None, loc=(0, 0, 0), rot=(0, 0, 0),
            bevel=0.05, segs=2, smooth=False, coll="details"):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        sx, sy, sz = dims
        for v in bm.verts:
            v.co.x *= sx
            v.co.y *= sy
            v.co.z *= sz
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        return self._finish(name, mesh, self._matrix(frame, loc, rot), material, coll, bevel, segs, smooth)

    def cyl(self, name, radius, depth, material, frame=None, loc=(0, 0, 0), rot=(0, 0, 0),
            r2=None, segments=16, bevel=0.03, segs=2, smooth=True, coll="details",
            cap_ends=True):
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm, cap_ends=cap_ends, cap_tris=False, segments=segments,
            radius1=radius, radius2=(radius if r2 is None else r2), depth=depth,
        )
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        return self._finish(name, mesh, self._matrix(frame, loc, rot), material, coll, bevel, segs, smooth)

    def sphere(self, name, dims, material, frame=None, loc=(0, 0, 0), rot=(0, 0, 0),
               subdiv=2, smooth=True, coll="details", jitter=0.0, bevel=0.0):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
        sx, sy, sz = dims if hasattr(dims, "__len__") else (dims, dims, dims)
        for v in bm.verts:
            j = 1.0
            if jitter > 0:
                j = 1.0 + self.rng.uniform(-jitter, jitter)
            v.co.x *= sx * j
            v.co.y *= sy * j
            v.co.z *= sz * j
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        return self._finish(name, mesh, self._matrix(frame, loc, rot), material, coll, bevel, 2, smooth)

    def uv_sphere(self, name, dims, material, frame=None, loc=(0, 0, 0), rot=(0, 0, 0),
                  u_segments=16, v_segments=8, smooth=True, coll="details"):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=u_segments, v_segments=v_segments, radius=1.0)
        sx, sy, sz = dims if hasattr(dims, "__len__") else (dims, dims, dims)
        for v in bm.verts:
            v.co.x *= sx
            v.co.y *= sy
            v.co.z *= sz
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        return self._finish(name, mesh, self._matrix(frame, loc, rot), material, coll, 0.0, 0, smooth)

    def cone(self, name, r1, r2, depth, material, frame=None, loc=(0, 0, 0), rot=(0, 0, 0),
             segments=12, bevel=0.02, segs=2, smooth=False, coll="details"):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                              radius1=r1, radius2=r2, depth=depth)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        return self._finish(name, mesh, self._matrix(frame, loc, rot), material, coll, bevel, segs, smooth)

    def prism(self, name, verts, faces, material, frame=None, loc=(0, 0, 0), rot=(0, 0, 0),
              bevel=0.05, segs=2, smooth=False, coll="details", face_materials=None, materials=None):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        # make face winding consistent
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        self.coll(coll).objects.link(obj)
        obj.matrix_world = self._matrix(frame, loc, rot)
        if materials:
            for m in materials:
                mesh.materials.append(m)
            if face_materials:
                for p, idx in zip(mesh.polygons, face_materials):
                    p.material_index = idx
        elif material is not None:
            mesh.materials.append(material)
        if bevel and bevel > 0 and self.stage >= 1:
            mod = obj.modifiers.new("Bevel", "BEVEL")
            mod.width = float(bevel)
            mod.segments = int(segs)
            mod.limit_method = "ANGLE"
            mod.angle_limit = math.radians(35)
            mod.use_clamp_overlap = True
        if smooth:
            for p in mesh.polygons:
                p.use_smooth = True
        self.objects.append(obj)
        return obj

    def torus(self, name, major_r, minor_r, material, frame=None, loc=(0, 0, 0), rot=(0, 0, 0),
              major_seg=32, minor_seg=10, scale=(1, 1, 1), smooth=True, coll="details"):
        verts, faces = torus_mesh_verts_faces(major_r, minor_r, major_seg, minor_seg)
        verts = [(x * scale[0], y * scale[1], z * scale[2]) for x, y, z in verts]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        return self._finish(name, mesh, self._matrix(frame, loc, rot), material, coll, 0.0, 0, smooth)

    def tube_between(self, name, p0, p1, radius, material, frame=None, segments=10,
                     bevel=0.02, segs=2, smooth=True, coll="details", r2=None):
        a = Vector(p0)
        b = Vector(p1)
        d = b - a
        length = d.length
        if length < 1e-6:
            return None
        mid = (a + b) * 0.5
        quat = d.normalized().to_track_quat("Z", "Y")
        m = self._matrix(frame, mid, (0, 0, 0)) @ quat.to_matrix().to_4x4()
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                              radius1=radius, radius2=(radius if r2 is None else r2), depth=length)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        return self._finish(name, mesh, m, material, coll, bevel, segs, smooth)

    def beam_between(self, name, p0, p1, width, depth, material, frame=None,
                     bevel=0.04, segs=2, smooth=False, coll="details", extend=0.0):
        a = Vector(p0)
        b = Vector(p1)
        d = b - a
        length = d.length + extend
        if length < 1e-6:
            return None
        mid = (a + b) * 0.5
        quat = d.normalized().to_track_quat("Z", "Y")
        m = self._matrix(frame, mid, (0, 0, 0)) @ quat.to_matrix().to_4x4()
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= width
            v.co.y *= depth
            v.co.z *= length
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        return self._finish(name, mesh, m, material, coll, bevel, segs, smooth)

    def text(self, name, body, material, frame=None, loc=(0, 0, 0), rot=(0, 0, 0),
             size=0.2, extrude=0.02, bevel_depth=0.004, coll="details", align="CENTER"):
        cu = bpy.data.curves.new(name, type="FONT")
        cu.body = body
        cu.size = size
        cu.extrude = extrude
        cu.bevel_depth = bevel_depth
        cu.bevel_resolution = 2
        cu.align_x = align
        cu.align_y = "CENTER"
        obj = bpy.data.objects.new(name, cu)
        self.coll(coll).objects.link(obj)
        obj.matrix_world = self._matrix(frame, loc, rot)
        cu.materials.append(material)
        self.objects.append(obj)
        return obj

    # --------------------------------------------------------------- positions
    def frame(self, u, v, h=None, extra=0.0, yaw=0.0, face_target=None, face_cam=True,
              if_ground=True):
        if h is None:
            h = float(T.terrain_height(u, v)) if if_ground else 0.0
        p = Vector(T.surface_point(u, v, h, extra=extra))
        up = p.normalized()
        target = Vector(face_target) if face_target is not None else self.cam_pos
        raw = target - p
        front = raw - up * raw.dot(up)
        if front.length < 1e-5:
            front = Vector((0.0, -1.0, 0.0))
        front.normalize()
        if yaw:
            front = Quaternion(up, math.radians(yaw)) @ front
        x = up.cross(front).normalized()
        y = -front
        m = Matrix((
            (x.x, y.x, up.x, p.x),
            (x.y, y.y, up.y, p.y),
            (x.z, y.z, up.z, p.z),
            (0.0, 0.0, 0.0, 1.0),
        ))
        return m

    def point(self, u, v, h=None, extra=0.0):
        if h is None:
            h = float(T.terrain_height(u, v))
        return Vector(T.surface_point(u, v, h, extra=extra))

    def billboard(self, pos, up_hint=(0.0, 0.0, 1.0), cam_pos=None):
        """World-upright, camera-facing frame with local -Y pointing at camera."""
        p = Vector(pos)
        view = ((Vector(cam_pos) - p) if cam_pos is not None else (self.cam_pos - p)).normalized()
        y = -view
        up = Vector(up_hint)
        z = up - view * up.dot(view)
        if z.length < 1e-5:
            z = Vector((0.0, 0.0, 1.0))
        z.normalize()
        x = y.cross(z).normalized()
        z = x.cross(y).normalized()
        return Matrix((
            (x.x, y.x, z.x, p.x),
            (x.y, y.y, z.y, p.y),
            (x.z, y.z, z.z, p.z),
            (0.0, 0.0, 0.0, 1.0),
        ))

    # ----------------------------------------------------------------- lights
    def add_light(self, name, kind, location, target=None, energy=100.0, color=(1, 1, 1),
                  size=1.0, radius=0.25, angle_deg=4.0, coll="lights", shape="DISK"):
        ld = bpy.data.lights.new(name, type=kind)
        ld.energy = energy
        ld.color = color
        if kind == "AREA":
            ld.shape = shape
            ld.size = size
        elif kind == "POINT":
            ld.shadow_soft_size = radius
        elif kind == "SUN":
            ld.angle = math.radians(angle_deg)
            ld.energy = energy
        elif kind == "SPOT":
            ld.spot_size = math.radians(angle_deg)
            ld.shadow_soft_size = radius
        ob = bpy.data.objects.new(name, ld)
        self.coll(coll).objects.link(ob)
        ob.location = Vector(location)
        if target is not None and kind in ("AREA", "SPOT"):
            ob.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
        elif kind == "SUN":
            d = Vector(target) - Vector(location) if target is not None else Vector((0, 0, -1))
            ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        return ob

    def add_empty(self, name, loc=(0, 0, 0), coll="helpers", size=0.3):
        ob = bpy.data.objects.new(name, None)
        ob.empty_display_size = size
        ob.location = Vector(loc)
        self.coll(coll).objects.link(ob)
        return ob

    def render(self, filepath, res=None, samples=None, camera=None):
        s = self.scene
        if res is not None:
            s.render.resolution_x = res
            s.render.resolution_y = res
        if samples is not None:
            s.cycles.samples = samples
            s.cycles.adaptive_min_samples = max(8, samples // 4)
        if camera is not None:
            s.camera = camera
        s.render.filepath = str(filepath)
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.render.render(write_still=True)
        print(f"[render] saved {filepath}")
