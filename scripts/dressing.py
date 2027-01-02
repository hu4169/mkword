"""Step-6/7 dressing: clustered forests, rocks, flowers, clouds and village props."""
import math
import random

from mathutils import Vector, Matrix

import terrain as T
import assets_nature as AN
import assets_village as AV
from bl_common import lin_rgba

G = (-1.50, -1.15)
A_POS = (-2.45, -0.95)
B_POS = (-0.95, -1.05)
C_POS = (-0.88, -0.28)


def _dist_point_seg(p, a, b):
    p = Vector(p)
    a = Vector(a)
    b = Vector(b)
    ab = b - a
    t = 0.0 if ab.length_squared < 1e-9 else max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def _path_dist(b, u, v, paths=None):
    if paths is None:
        paths = getattr(b, "path_specs", [])
    p = Vector((u, v))
    d = 1e9
    for _, pts in paths:
        for i in range(len(pts) - 1):
            d = min(d, _dist_point_seg(p, pts[i], pts[i + 1]))
    return d


def is_clear(b, u, v, margin=0.35, path_margin=0.45, camp_radius=1.2, house_front=1.0,
             dock_margin=1.0, hmin=0.25, hmax=2.2, slope_max=1.2, char_radius=0.0,
             path_ok=False, corridor_radius=0.0):
    h = float(T.terrain_height(u, v))
    if h < hmin or h > hmax:
        return False
    sl = float(T.slope_at(u, v))
    if sl > slope_max:
        return False
    p = Vector(T.surface_point(u, v, h, extra=0.0))
    for meta in getattr(b, "houses", {}).values():
        loc = meta["frame"].inverted() @ p
        if (abs(loc.x) < meta["w"] / 2 + margin and
                (-meta["d"] / 2 - house_front - margin) < loc.y < meta["d"] / 2 + margin):
            return False
    if math.hypot(u - G[0], v - G[1]) < camp_radius:
        return False
    if dock_margin > 0 and getattr(b, "dock_meta", None) is not None:
        su, sv = b.dock_meta["shore_uv"]
        if math.hypot(u - su, v - sv) < dock_margin:
            return False
    if char_radius > 0:
        for (cu, cv) in (A_POS, B_POS, C_POS):
            if math.hypot(u - cu, v - cv) < char_radius:
                return False
    if corridor_radius > 0:
        # keep the sightline from the low-angle close-up camera to the campfire open
        cam = (1.90, 2.20)
        if _dist_point_seg(Vector((u, v)), Vector(cam), Vector(G)) < corridor_radius:
            return False
    if not path_ok and _path_dist(b, u, v) < path_margin:
        return False
    return True


# ---------------------------------------------------------------------------
# trees
# ---------------------------------------------------------------------------
BASE_TREES = [
    ("pine", 0, "green", -5.15, 0.30, 1.06),
    ("pine", 1, "teal", -2.55, 0.95, 1.00),
    ("pine", 1, "teal", -5.20, 1.50, 0.95),
    ("pine", 0, "green", 4.75, 1.20, 0.94),
    ("round", 0, "green", 4.85, -2.15, 0.95),
    ("pine", 0, "green", 2.88, -4.86, 0.88),
    ("round", 0, "autumn", -5.35, -2.80, 0.92),
    ("pine", 1, "teal", 1.90, -4.90, 0.86),
    ("pine", 2, "larch", -3.55, 0.78, 0.92),
]


def _make_tree(b, nm, name, u, v, kind, style, scale, rng):
    h = float(T.terrain_height(u, v))
    frame = b.frame(u, v, h=h, extra=-0.035, yaw=rng.uniform(0, 360))
    if kind == "pine":
        AN.build_pine(b, name, frame, scale, nm, variant=style, coll="vegetation")
    else:
        AN.build_round_tree(b, name, frame, scale, nm, palette=style, coll="vegetation")


def build_trees(b):
    nmat = AN.nature_mats(b)
    rng = random.Random(606)
    placed = []
    # --- curated hero trees (present at every stage) -------------------------
    for i, (kind, style, pal, u, v, sc) in enumerate(BASE_TREES):
        if not is_clear(b, u, v, margin=0.38, path_margin=0.52, camp_radius=1.70, dock_margin=1.05,
                        hmin=0.26, hmax=1.85, slope_max=1.10, corridor_radius=1.55, house_front=0.28):
            # nudge outwards a touch if a curated tree lands on a path or house
            found = False
            for du, dv in ((0.0, 0.0), (0.35, 0.2), (-0.3, 0.3), (0.3, -0.3), (-0.35, -0.2), (0.0, 0.45)):
                uu, vv = u + du, v + dv
                if is_clear(b, uu, vv, margin=0.38, path_margin=0.52, camp_radius=1.70, dock_margin=1.05,
                            hmin=0.26, hmax=1.85, slope_max=1.10, corridor_radius=1.55, house_front=0.28):
                    u, v = uu, vv
                    found = True
                    break
            if not found:
                continue
        _make_tree(b, nmat, f"Tree_Base{i}", u, v, kind, style, sc, rng)
        placed.append((u, v, 0.65))
    # --- step 6: clustered forest belts --------------------------------------
    extra = 0
    if b.stage >= 6:
        clusters = [
            (-4.90, 0.82, 4, 0.66), (-3.68, 0.62, 4, 0.55), (-2.68, 0.58, 4, 0.55),
            (-1.85, 0.95, 4, 0.55), (-5.22, 1.12, 4, 0.42), (-4.55, 1.48, 4, 0.42),
            (-1.45, 1.48, 4, 0.38), (4.70, 1.32, 5, 0.40), (4.92, -2.32, 5, 0.50),
            (5.02, -3.28, 4, 0.45), (-5.26, -2.05, 4, 0.45), (-5.28, -3.68, 4, 0.45),
            (2.50, -4.52, 5, 0.55), (3.78, -4.22, 4, 0.50), (-1.45, -4.72, 3, 0.40),
            (0.05, -4.95, 3, 0.40), (-0.20, 1.28, 2, 0.30), (-3.02, 1.22, 2, 0.30),
        ]
        for ci, (cu, cv, count, rad) in enumerate(clusters):
            made = 0
            tried = 0
            for _ in range(count * 22):
                if made >= count:
                    break
                tried += 1
                a = rng.uniform(0, 2 * math.pi)
                rr = rad * math.sqrt(rng.random())
                u = cu + rr * math.cos(a)
                v = cv + rr * math.sin(a)
                if not is_clear(b, u, v, margin=0.32, path_margin=0.48, camp_radius=1.62, dock_margin=1.0,
                                hmin=0.27, hmax=1.82, slope_max=1.12, corridor_radius=1.55, house_front=0.25):
                    continue
                if any(math.hypot(u - pu, v - pv) < 0.48 for pu, pv, sp in placed):
                    continue
                pick = rng.random()
                if pick < 0.54:
                    kind, style = "pine", 0
                elif pick < 0.72:
                    kind, style = "pine", rng.choice((1, 1, 2))
                elif pick < 0.91:
                    kind, style = "round", "green"
                else:
                    kind, style = "round", "autumn"
                sc = rng.uniform(0.76, 1.08) if kind == "pine" else rng.uniform(0.72, 0.98)
                _make_tree(b, nmat, f"Tree_Forest_{extra}", u, v, kind, style, sc, rng)
                placed.append((u, v, 0.62))
                made += 1
                extra += 1
    b.tree_positions = placed
    b.nature_mats = nmat
    print(f"[dressing] trees: base={len(BASE_TREES)} extra={extra} placed={len(placed)}")


# ---------------------------------------------------------------------------
# bushes, rocks, flowers, grass
# ---------------------------------------------------------------------------
def build_bushes(b):
    if b.stage < 6:
        return
    nm = b.nature_mats
    rng = random.Random(707)
    seeds = [
        (-2.95, -2.55, "teal"), (-0.15, -1.65, "green"), (-1.95, -0.38, "gold"),
        (-3.05, -0.50, "green"), (0.55, -2.82, "teal"), (4.25, -2.95, "green"),
        (-4.85, -2.80, "green"), (4.98, -1.48, "teal"), (-5.05, -0.05, "green"),
        (-3.65, -4.32, "green"), (3.30, -4.25, "teal"), (0.78, 0.05, "green"),
        (-4.55, -4.42, "gold"), (-2.15, 0.36, "teal"), (0.65, -3.80, "green"),
        (4.45, -3.75, "teal"), (-3.25, 1.05, "green"), (0.20, -2.25, "green"),
        (-1.28, -2.38, "teal"), (1.05, -3.25, "gold"),
    ]
    count = 0
    for i, (u, v, pal) in enumerate(seeds):
        if not is_clear(b, u, v, margin=0.28, path_margin=0.36, camp_radius=0.92, dock_margin=0.85,
                        hmin=0.24, hmax=1.05, slope_max=0.8, char_radius=0.46, corridor_radius=1.18):
            continue
        frame = b.frame(u, v, extra=-0.02, yaw=rng.uniform(0, 360))
        AN.build_bush(b, f"Bush_{i}", frame, rng.uniform(0.78, 1.12), nm, palette=pal, coll="vegetation")
        count += 1
    print(f"[dressing] bushes: {count}")


def build_rocks(b):
    if b.stage < 6:
        return
    nm = b.nature_mats
    rng = random.Random(808)
    seeds = [
        (4.25, -2.75, "warm", 0.78, True), (4.95, -2.65, "slate", 0.66, False),
        (0.58, -3.15, "slate", 0.58, True), (0.38, -1.35, "warm", 0.48, False),
        (-2.95, -2.15, "slate", 0.52, True), (-4.60, -4.55, "warm", 0.82, True),
        (-0.90, -4.92, "slate", 0.60, False), (2.10, -4.68, "warm", 0.58, False),
        (5.15, -0.25, "slate", 0.72, True), (-5.10, 0.90, "slate", 0.72, False),
        (-3.20, 1.45, "warm", 0.68, True), (0.90, 1.55, "slate", 0.72, False),
        (-5.30, -3.65, "warm", 0.62, False), (3.05, 0.72, "slate", 0.55, True),
    ]
    count = 0
    for i, (u, v, style, sc, moss) in enumerate(seeds):
        if not is_clear(b, u, v, margin=0.18, path_margin=0.35, camp_radius=1.0, dock_margin=1.0,
                        hmin=0.25, hmax=2.0, slope_max=1.5, char_radius=0.35):
            continue
        frame = b.frame(u, v, extra=-0.03, yaw=rng.uniform(0, 360))
        AN.build_rock(b, f"Rock_{i}", frame, sc, nm, style=style, moss=moss, coll="details")
        count += 1
    print(f"[dressing] rocks: {count}")


def build_flowers_and_grass(b):
    if b.stage < 6:
        return
    nm = b.nature_mats
    rng = random.Random(909)
    clusters = [
        (-2.72, -0.55, 0.34, 5, True), (-1.55, -0.22, 0.28, 4, True),
        (-0.18, -1.55, 0.33, 5, True), (-0.42, -0.72, 0.28, 4, True),
        (-2.40, -2.30, 0.33, 5, True), (-1.52, -2.36, 0.28, 4, True),
        (-3.20, -2.75, 0.34, 5, True), (-4.75, -1.65, 0.38, 5, True),
        (-4.70, -4.55, 0.36, 5, True), (0.70, -3.30, 0.28, 4, True),
        (4.65, -2.90, 0.32, 5, True), (0.32, -0.78, 0.28, 4, True),
        (-4.95, -0.05, 0.32, 4, True), (-2.95, 0.78, 0.35, 4, True),
        (1.20, 0.28, 0.26, 4, False), (4.35, 0.45, 0.30, 4, False),
        (-4.45, -2.55, 0.28, 4, False), (-1.25, 0.45, 0.24, 3, False),
    ]
    kinds = ["daisy", "pink", "blue", "poppy", "lilac"]
    flower_count = 0
    grass_count = 0
    flower_pos = []
    for ci, (cu, cv, rad, count, do_grass) in enumerate(clusters):
        made = 0
        for _ in range(count * 12):
            if made >= count:
                break
            a = rng.uniform(0, 2 * math.pi)
            rr = rad * math.sqrt(rng.random())
            u = cu + rr * math.cos(a)
            v = cv + rr * math.sin(a)
            if not is_clear(b, u, v, margin=0.22, path_margin=0.32, camp_radius=0.62, dock_margin=0.75,
                            hmin=0.27, hmax=0.95, slope_max=0.6, char_radius=0.38):
                continue
            if any(math.hypot(u - pu, v - pv) < 0.17 for pu, pv in flower_pos):
                continue
            kind = kinds[(ci * 3 + made) % len(kinds)]
            hh = float(T.terrain_height(u, v))
            frame = b.frame(u, v, h=hh, extra=-0.01, yaw=rng.uniform(0, 360))
            AN.build_wildflower(b, f"Flower_{ci}_{made}", frame, rng.uniform(0.72, 1.02), nm, kind=kind, coll="details")
            flower_pos.append((u, v))
            made += 1
            flower_count += 1
        # grass tufts around the flower patch
        if do_grass:
            gmade = 0
            for _ in range(16):
                if gmade >= 2:
                    break
                a = rng.uniform(0, 2 * math.pi)
                rr = rad * rng.uniform(0.2, 1.1)
                u = cu + rr * math.cos(a)
                v = cv + rr * math.sin(a)
                if not is_clear(b, u, v, margin=0.18, path_margin=0.28, camp_radius=0.55, dock_margin=0.7,
                                hmin=0.26, hmax=0.95, slope_max=0.65, char_radius=0.30):
                    continue
                hh = float(T.terrain_height(u, v))
                frame = b.frame(u, v, h=hh, extra=-0.015, yaw=rng.uniform(0, 360))
                AN.build_grass_tuft(b, f"Grass_{ci}_{gmade}", frame, rng.uniform(0.78, 1.22), nm, coll="details")
                gmade += 1
                grass_count += 1
    # a few loose grass tufts along the lake / meadow edges
    for _ in range(30):
        if grass_count >= 36:
            break
        u = rng.uniform(-5.2, 4.8)
        v = rng.uniform(-4.8, 1.2)
        if not is_clear(b, u, v, margin=0.2, path_margin=0.28, camp_radius=0.6, dock_margin=0.8,
                        hmin=0.27, hmax=1.05, slope_max=0.7, char_radius=0.32):
            continue
        hh = float(T.terrain_height(u, v))
        frame = b.frame(u, v, h=hh, extra=-0.015, yaw=rng.uniform(0, 360))
        AN.build_grass_tuft(b, f"Grass_Loose_{grass_count}", frame, rng.uniform(0.78, 1.18), nm, coll="details")
        grass_count += 1
    print(f"[dressing] flowers={flower_count} grass={grass_count}")


def build_clouds(b):
    if b.stage < 6:
        return
    nm = b.nature_mats
    rng = random.Random(1010)
    # Clouds are placed in the hero camera's screen plane (outside the planet silhouette)
    # and billboarded toward the camera, so they read as soft horizontal puffs, not radial stacks.
    forward = (b.cam_target - b.cam_pos).normalized()
    right = forward.cross(Vector((0.0, 0.0, 1.0))).normalized()
    up = right.cross(forward).normalized()
    toward = -forward
    specs = [
        (-10.4, 7.9, 4.5, 0.98, 0),
        (10.7, 7.6, 5.0, 1.08, 1),
        (-9.4, -9.3, 4.2, 0.74, 0),
        (8.9, -9.8, 5.5, 0.62, 1),
    ]
    for i, (sx, sy, dep, sc, var) in enumerate(specs):
        world = right * sx + up * sy + toward * dep
        frame = b.billboard(world, up_hint=(0.0, 0.0, 1.0), cam_pos=b.cam_pos)
        AN.build_cloud(b, f"Cloud_{i}", frame, sc, nm, variant=var, coll="details")


def build_all_dressing(b):
    # clustered forest belts, meadow flowers and sky puffs
    build_trees(b)
    build_bushes(b)
    build_rocks(b)
    build_flowers_and_grass(b)
    build_clouds(b)
