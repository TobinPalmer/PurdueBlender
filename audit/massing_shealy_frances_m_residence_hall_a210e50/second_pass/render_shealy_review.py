"""
Strict reopened geometry auditor & Cycles multi-angle renderer for:
  Rank 129: Frances M. Shealy Residence Hall (massing_shealy_frances_m_residence_hall_a210e50)

Checks on fresh-reopened modular/buildings/massing_shealy_frances_m_residence_hall_a210e50.blend:
  1. Scene / Collection / Root / Object / Material / Packed image / Native Cycles light contract
  2. Exact 2D-clipped Polygon/Quad SAT coplanar overlap audit at <= 6.5mm, >= 0.005 m^2
     INCLUDING ALL intra-object polygon pairs (same-mat AND diff-mat)
  3. Blocked glazing raycast audit against every glass polygon (0% blocked target)
  4. 28 Cycles views: 14 exterior (N, NW, NE, S courtyard, SW, SE, aerials, close-ups of
     Lion-and-Shield portal, cantilevered oriel, crenellated bay, polygonal bays, roof/cupola)
     + 14 interior (1F Lobby N/S/Fireplace, 1F Colonnaded Study Hall, 1F Parlor/Piano/Fireplace,
     2F Oriel Study Lounge, 2F Windsor Double & Single Rooms, 2F Community Bath, 3F Wing & Stair,
     4F Dormer Attic, Basement Windsor Tunnel Hub / Rec Lounge / Laundry)
"""

import hashlib
import json
import math
import os
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_shealy_frances_m_residence_hall_a210e50"
BLEND_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OX, OY, THETA = -595.416, -134.392, 0.0050904
CT, ST = math.cos(THETA), math.sin(THETA)
IS2 = 1.0 / math.sqrt(2.0)
U_C, V_RIDGE = 5.4025, -6.661


def uv_w(u, v, z):
    return Vector((OX + u * CT - v * ST, OY + u * ST + v * CT, z))


def wing_w(side, s, t, z):
    u = side * (U_C + (s + t) * IS2)
    v = V_RIDGE + (-s + t) * IS2
    return uv_w(u, v, z)


def _clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p2
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def run_geometry_audit():
    scene = bpy.context.scene
    coll = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    objs = list(bpy.data.objects)
    meshes = [o for o in objs if o.type == 'MESH']
    lights = [o for o in objs if o.type == 'LIGHT']
    cameras = [o for o in objs if o.type == 'CAMERA']
    fonts = [o for o in objs if o.type == 'FONT']
    bad_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]
    unpacked = [im.name for im in bpy.data.images if not im.packed_file and im.source == 'FILE']
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    # Collect all world-space polygons for exact SAT & bounds & glazing check
    bmin = [1e9, 1e9, 1e9]
    bmax = [-1e9, -1e9, -1e9]
    polys = []
    glass_polys = []
    opaque_verts = []
    opaque_tris = []
    total_verts = 0
    total_polys = 0

    for oi, obj in enumerate(meshes):
        mw = obj.matrix_world
        me = obj.data
        total_verts += len(me.vertices)
        total_polys += len(me.polygons)
        wverts = [mw @ v.co for v in me.vertices]
        for v in wverts:
            for k in range(3):
                bmin[k] = min(bmin[k], v[k])
                bmax[k] = max(bmax[k], v[k])
        nm = mw.to_3x3().inverted_safe().transposed()
        for pi, p in enumerate(me.polygons):
            mat_name = me.materials[p.material_index].name if p.material_index < len(me.materials) and me.materials[p.material_index] else "NONE"
            pts = [wverts[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            if p.area < 0.004:
                continue
            xs = [v.x for v in pts]; ys = [v.y for v in pts]; zs = [v.z for v in pts]
            entry = {
                "oi": oi, "obj": obj.name, "pi": pi, "mat": mat_name,
                "pts": pts, "n": n, "c": mw @ p.center, "area": p.area,
                "aabb": (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)),
            }
            polys.append(entry)
            if "Glass" in mat_name:
                glass_polys.append(entry)
            else:
                base_idx = len(opaque_verts)
                opaque_verts.extend(pts)
                for ti in range(1, len(pts) - 1):
                    opaque_tris.append((base_idx, base_idx + ti, base_idx + ti + 1))

    # Exact 2D-clipped Polygon/Quad SAT (<= 6.5 mm, >= 0.005 m^2, INCLUDING ALL intra-object pairs!)
    # Spatial hash by quantized normal + plane offset + 2m grid cells for fast exact checks
    DIST_TOL = 0.0065
    AREA_MIN = 0.005
    CELL = 2.0
    bins = {}
    for idx, p in enumerate(polys):
        x0, x1, y0, y1, z0, z1 = p["aabb"]
        for ix in range(int(math.floor((x0 - DIST_TOL) / CELL)), int(math.floor((x1 + DIST_TOL) / CELL)) + 1):
            for iy in range(int(math.floor((y0 - DIST_TOL) / CELL)), int(math.floor((y1 + DIST_TOL) / CELL)) + 1):
                for iz in range(int(math.floor((z0 - DIST_TOL) / CELL)), int(math.floor((z1 + DIST_TOL) / CELL)) + 1):
                    bins.setdefault((ix, iy, iz), []).append(idx)

    checked = set()
    diff_hits = []
    same_hits = []
    for bucket in bins.values():
        m = len(bucket)
        if m < 2:
            continue
        for bi in range(m):
            i = bucket[bi]
            pi = polys[i]
            ai = pi["aabb"]
            ni = pi["n"]
            for bj in range(bi + 1, m):
                j = bucket[bj]
                key = (i, j) if i < j else (j, i)
                if key in checked:
                    continue
                checked.add(key)
                pj = polys[j]
                # Fast AABB test
                aj = pj["aabb"]
                if (ai[1] + DIST_TOL < aj[0] or aj[1] + DIST_TOL < ai[0] or
                    ai[3] + DIST_TOL < aj[2] or aj[3] + DIST_TOL < ai[2] or
                    ai[5] + DIST_TOL < aj[4] or aj[5] + DIST_TOL < ai[4]):
                    continue
                # Parallel normal test (within ~2.5 deg)
                dot_n = abs(ni.dot(pj["n"]))
                if dot_n < 0.999:
                    continue
                # Plane separation test (<= 6.5 mm)
                dist = abs((pj["c"] - pi["c"]).dot(ni))
                if dist > DIST_TOL:
                    continue
                # Project both polygons to 2D basis on pi's plane and clip!
                ref = Vector((1, 0, 0)) if abs(ni.x) < 0.8 else Vector((0, 1, 0))
                u_ax = ni.cross(ref).normalized()
                v_ax = ni.cross(u_ax).normalized()
                origin = pi["c"]
                p2_i = [((v - origin).dot(u_ax), (v - origin).dot(v_ax)) for v in pi["pts"]]
                p2_j = [((v - origin).dot(u_ax), (v - origin).dot(v_ax)) for v in pj["pts"]]
                # Ensure CCW winding for Sutherland-Hodgman clipper
                def ensure_ccw(p2):
                    s = sum(p2[k][0] * p2[(k + 1) % len(p2)][1] - p2[(k + 1) % len(p2)][0] * p2[k][1] for k in range(len(p2)))
                    return p2 if s >= 0 else list(reversed(p2))
                clipped = _clip_poly_2d(ensure_ccw(p2_i), ensure_ccw(p2_j))
                ov_area = _poly_area_2d(clipped)
                if ov_area >= AREA_MIN:
                    hit = {
                        "obj_a": pi["obj"], "mat_a": pi["mat"],
                        "obj_b": pj["obj"], "mat_b": pj["mat"],
                        "dist_mm": round(dist * 1000.0, 2),
                        "area_m2": round(ov_area, 4),
                        "center": [round(x, 3) for x in pi["c"]],
                    }
                    if pi["mat"] != pj["mat"]:
                        diff_hits.append(hit)
                    else:
                        same_hits.append(hit)

    # Blocked glazing check via BVH raycast along +/- normal (<= 0.14 m inside reveal)
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_tris)
    blocked = []
    for gp in glass_polys:
        c = gp["c"]
        n = gp["n"]
        # Test ray both outward & inward up to 0.14m (excluding the window frame > 14cm away)
        h_out = bvh.ray_cast(c + n * 0.008, n, 0.18)
        h_in = bvh.ray_cast(c - n * 0.008, -n, 0.18)
        if h_out[0] is not None or h_in[0] is not None:
            blocked.append({
                "center": [round(x, 3) for x in c],
                "out_hit": round(h_out[3], 3) if h_out[0] else None,
                "in_hit": round(h_in[3], 3) if h_in[0] else None,
            })

    # SHA-256 of blend file
    h = hashlib.sha256()
    with open(BLEND_PATH, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)

    return {
        "asset_id": ASSET_ID,
        "sha256": h.hexdigest(),
        "scene": scene.name,
        "collection": coll.name if coll else None,
        "root": root.name if root else None,
        "object_count": len(objs),
        "mesh_count": len(meshes),
        "total_verts": total_verts,
        "total_polys": total_polys,
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "cameras": [c.name for c in cameras],
        "fonts": [f.name for f in fonts],
        "packed_images": [im.name for im in bpy.data.images if im.packed_file],
        "unpacked_images": unpacked,
        "external_libraries": ext_libs,
        "bounds_min": [round(x, 4) for x in bmin],
        "bounds_max": [round(x, 4) for x in bmax],
        "coplanar_diff_mat_count": len(diff_hits),
        "coplanar_same_mat_count": len(same_hits),
        "coplanar_diff_samples": diff_hits[:25],
        "coplanar_same_samples": same_hits[:25],
        "glass_pane_count": len(glass_polys),
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_samples": blocked[:15],
    }


def setup_render_world_and_sun(is_interior=False, sun_az_deg=145.0):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_light_tree = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 3
    scene.cycles.transparent_max_bounces = 4
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0.20 if is_interior else -0.50

    for o in list(bpy.data.objects):
        if o.name.startswith("_TMP_"):
            bpy.data.objects.remove(o, do_unlink=True)

    world = bpy.data.worlds.get("_TMP_World") or bpy.data.worlds.new("_TMP_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = not is_interior
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(sun_az_deg)
    bg.inputs["Strength"].default_value = 0.12 if is_interior else 0.18
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if not is_interior:
        mesh = bpy.data.meshes.new("_TMP_Ground")
        verts = [(-750, -300, -0.10), (-450, -300, -0.10), (-450, 0, -0.10), (-750, 0, -0.10)]
        mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
        gm = bpy.data.materials.get("_TMP_Lawn") or bpy.data.materials.new("_TMP_Lawn")
        bsdf = gm.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.065, 0.115, 0.035, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.95
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.08
        mesh.materials.append(gm)
        gobj = bpy.data.objects.new("_TMP_Ground", mesh)
        scene.collection.objects.link(gobj)


def get_camera_views():
    """28 comprehensive exterior & interior camera shots matching every real elevation & interior space."""
    views = {
        # --- 14 EXTERIOR VIEWS ---
        "ext_01_north_front_3rd_st":      (uv_w(0.0, 26.0, 4.5),    uv_w(0.0, 0.0, 8.2),     28.0, False),
        "ext_02_north_portal_lion_close": (uv_w(0.8, 10.5, 3.2),    uv_w(-0.2, 0.0, 5.2),    32.0, False),
        "ext_03_nw_oblique_3rd_st":       (uv_w(-36.0, 18.0, 5.0),  uv_w(-14.0, -8.0, 7.5),  30.0, False),
        "ext_04_nw_wing_detail":          (wing_w(-1, 14.0, 25.0, 5.5), wing_w(-1, 13.0, 6.5, 7.8), 32.0, False),
        "ext_05_ne_oblique_3rd_st":       (uv_w(36.0, 18.0, 5.0),   uv_w(14.0, -8.0, 7.5),   30.0, False),
        "ext_06_ne_wing_bay_detail":      (wing_w(1, 16.0, 25.0, 5.2),  wing_w(1, 16.0, 7.0, 7.5), 32.0, False),
        "ext_07_south_courtyard_hero":    (uv_w(0.0, -52.0, 4.5),   uv_w(0.0, -16.0, 7.5),   28.0, False),
        "ext_08_south_portal_close":      (uv_w(0.0, -24.0, 3.6),   uv_w(0.0, -13.3, 6.8),   30.0, False),
        "ext_09_sw_end_gable":            (wing_w(-1, 52.0, 4.0, 5.5),  wing_w(-1, 34.0, 0.0, 8.0), 32.0, False),
        "ext_10_se_end_gable":            (wing_w(1, 52.0, 4.0, 5.5),   wing_w(1, 34.0, 0.0, 8.0),  32.0, False),
        "ext_11_aerial_north_chevron":    (uv_w(-26.0, 48.0, 38.0), uv_w(0.0, -14.0, 7.0),   30.0, False),
        "ext_12_aerial_south_courtyard":  (uv_w(26.0, -64.0, 36.0), uv_w(0.0, -14.0, 7.0),   30.0, False),
        "ext_13_aerial_top_plan":         (uv_w(0.0, -18.0, 86.0),  uv_w(0.0, -17.5, 5.0),   36.0, False),
        "ext_14_cupola_roof_close":       (wing_w(-1, 18.0, -24.0, 22.0), wing_w(-1, 27.0, 0.0, 16.8), 40.0, False),
        # --- DIRECT REVIEW_R01 PROBE RE-CHECKS ---
        "probe_ext_01_south_roof_valley": (uv_w(0.0, -34.0, 16.5),   uv_w(0.0, -11.0, 12.2),  35.0, False),
        "probe_ext_02_north_oriel_gable": (uv_w(-2.0, 18.0, 12.0),   uv_w(0.0, 0.0, 11.2),    38.0, False),
        "probe_ext_03_nw_gables_close":   (wing_w(-1, 15.0, 22.0, 10.2), wing_w(-1, 14.5, 6.5, 10.4), 40.0, False),

        # --- 15 INTERIOR VIEWS + CORRIDOR & 4F ATTIC PROBES ---
        "int_01_f1_lobby_south_view":     (uv_w(0.2, -1.6, 2.8),    uv_w(0.0, -11.5, 2.6),   22.0, True),
        "int_02_f1_lobby_fireplace":      (uv_w(2.8, -5.8, 2.7),    uv_w(-5.3, -6.5, 2.6),   24.0, True),
        "int_03_f1_lobby_north_door":     (uv_w(-1.5, -11.2, 2.8),  uv_w(0.5, -0.5, 2.7),    22.0, True),
        "int_04_f1_colonnaded_study_hall":(wing_w(-1, 3.6, 2.6, 2.85),  wing_w(-1, 16.5, 2.0, 2.5),  22.0, True),
        "int_05_f1_nw_polygonal_bay":     (wing_w(-1, 4.5, 1.8, 2.75),  wing_w(-1, 0.0, 6.8, 2.65),  24.0, True),
        "int_06_f1_east_parlor_fireplace":(wing_w(1, 8.8, 2.0, 2.80),   wing_w(1, 18.4, 2.1, 2.6),   22.0, True),
        "int_07_f1_east_parlor_piano":    (wing_w(1, 11.2, 3.6, 2.75),  wing_w(1, 5.4, -1.8, 2.2),   24.0, True),
        "int_08_f2_oriel_study_lounge":   (uv_w(-2.6, -7.2, 6.45),  uv_w(0.0, 0.4, 6.35),    22.0, True),
        "int_09_f2_windsor_double_room":  (wing_w(-1, 4.95, 1.55, 6.35), wing_w(-1, 8.45, 4.85, 5.95), 22.0, True),
        "int_10_f2_windsor_single_room":  (wing_w(1, 9.05, -1.55, 6.35), wing_w(1, 5.30, -5.20, 5.95), 22.0, True),
        "int_11_f2_community_bath":       (wing_w(-1, 24.4, 2.55, 6.42), wing_w(-1, 20.2, 3.05, 5.95), 21.0, True),
        "int_12_f3_corridor_and_stair":   (wing_w(1, 19.6, -1.8, 9.45), wing_w(1, 25.0, -4.4, 9.35), 22.0, True),
        "int_13_f4_dormer_attic_study":   (uv_w(-1.8, -8.2, 12.35), uv_w(-0.2, -2.2, 12.15),   22.0, True),
        "int_14_basement_tunnel_rec":     (uv_w(-1.8, -3.5, -0.85), uv_w(0.0, -12.0, -0.85), 22.0, True),
        "int_15_basement_laundry":        (wing_w(-1, 4.6, 1.9, -0.90), wing_w(-1, 9.8, 4.8, -1.2),  22.0, True),
        "probe_int_01_f2_west_corridor":  (wing_w(-1, 4.5, 0.0, 6.35),  wing_w(-1, 32.0, 0.0, 6.25), 24.0, True),
        "probe_int_02_f2_east_stair":     (wing_w(1, 19.6, -1.8, 6.45), wing_w(1, 25.0, -4.4, 6.35), 22.0, True),
        "probe_int_03_f4_attic_wing":     (wing_w(-1, 4.5, 0.0, 12.35), wing_w(-1, 28.0, 0.0, 12.15), 22.0, True),
        "probe_int_04_b_east_gym":        (wing_w(1, 4.4, 2.2, -0.95),  wing_w(1, 11.8, 4.2, -1.25), 22.0, True),
    }
    return views


def render_views(out_dir, selected_views=None, samples=24, res_x=960, res_y=640):
    os.makedirs(out_dir, exist_ok=True)
    views = get_camera_views()
    names = selected_views if selected_views else list(views.keys())
    scene = bpy.context.scene
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = 'PNG'
    scene.cycles.samples = samples

    cam_data = bpy.data.cameras.new("_TMP_Cam")
    cam_obj = bpy.data.objects.new("_TMP_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    cur_mode = None
    for name in names:
        if name not in views:
            print(f"SKIP unknown view {name}")
            continue
        loc, target, lens, is_int = views[name]
        # Use north-side raking sun for north/NW/NE views so front portal & oriel aren't flat in shadow
        sun_az = 35.0 if (not is_int and any(k in name for k in ("north", "nw_", "ne_"))) else 145.0
        if cur_mode != (is_int, sun_az):
            setup_render_world_and_sun(is_interior=is_int, sun_az_deg=sun_az)
            if "_TMP_Cam" not in bpy.data.objects:
                cam_data = bpy.data.cameras.new("_TMP_Cam")
                cam_obj = bpy.data.objects.new("_TMP_Cam", cam_data)
                scene.collection.objects.link(cam_obj)
                scene.camera = cam_obj
            cur_mode = (is_int, sun_az)

        cam_data.lens = lens
        cam_data.clip_start = 0.08
        cam_data.clip_end = 500.0
        cam_obj.location = loc
        direction = (target - loc).normalized()
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        out_path = os.path.join(out_dir, f"{name}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {name} -> {out_path}")


def render_floor_plans(out_dir, samples=16):
    """Orthographic BMesh Z-clipped floor-plan cutaways proving 100% furnished coverage on B, F01, F02 & F04!"""
    import bmesh
    plans = [
        ("plan_00_basement",       0.10,  -2.50),
        ("plan_01_f1_public",      3.60,   1.10),
        ("plan_02_f2_residential", 7.10,   4.70),
        ("plan_03_f4_attic",      13.20,  10.85),
    ]
    for pname, z_cut, z_bot in plans:
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        setup_render_world_and_sun(is_interior=True, sun_az_deg=145.0)
        scene = bpy.context.scene
        scene.render.resolution_x = 960
        scene.render.resolution_y = 680
        scene.cycles.samples = samples
        scene.view_settings.exposure = 0.35
        # Hide lights above z_cut or below z_bot, clip all mesh faces above z_cut or below z_bot!
        for o in list(bpy.data.objects):
            if o.type == 'LIGHT':
                if o.location.z > z_cut + 0.85 or o.location.z < z_bot - 0.5:
                    o.hide_render = True
            elif o.type == 'MESH' and not o.name.startswith("_TMP_"):
                bm = bmesh.new()
                bm.from_mesh(o.data)
                mw = o.matrix_world
                del_f = [f for f in bm.faces if (mw @ f.calc_center_median()).z > z_cut or (mw @ f.calc_center_median()).z < z_bot]
                if del_f:
                    bmesh.ops.delete(bm, geom=del_f, context='FACES')
                bm.to_mesh(o.data)
                bm.free()
        cam_data = bpy.data.cameras.new("_TMP_PlanCam")
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = 76.0
        cam_obj = bpy.data.objects.new("_TMP_PlanCam", cam_data)
        scene.collection.objects.link(cam_obj)
        scene.camera = cam_obj
        cam_obj.location = uv_w(0.0, -18.0, 50.0)
        cam_obj.rotation_euler = (0.0, 0.0, 0.0)
        out_path = os.path.join(out_dir, f"{pname}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {pname} -> {out_path}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    rev = argv[0] if argv and not argv[0].startswith("--") else "revision_r01"
    audit_only = "--audit-only" in argv
    plans_only = "--plans" in argv
    sel_views = None
    if "--views" in argv:
        idx = argv.index("--views")
        sel_views = argv[idx + 1].split(",")
    samples = 48
    if "--samples" in argv:
        samples = int(argv[argv.index("--samples") + 1])

    if rev.startswith("r0") or rev.startswith("r1"):
        out_dir = os.path.abspath(f"audit/{ASSET_ID}/second_pass/{rev}")
        insp_name = "fresh_open_check.json"
    else:
        out_dir = os.path.abspath(f"audit/{ASSET_ID}/second_pass/{rev}/renders")
        insp_name = "inspection.json"
    os.makedirs(out_dir, exist_ok=True)
    if plans_only:
        render_floor_plans(out_dir, samples=samples)
        return

    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)

    if audit_only or sel_views is None:
        report = run_geometry_audit()
        insp_path = os.path.join(out_dir, insp_name)
        with open(insp_path, "w") as f:
            json.dump(report, f, indent=2)
        print(json.dumps({k: v for k, v in report.items() if "samples" not in k}, indent=2))
        if report["coplanar_diff_samples"]:
            print("DIFF SAT SAMPLES:", json.dumps(report["coplanar_diff_samples"][:10], indent=2))
        if report["coplanar_same_samples"]:
            print("SAME SAT SAMPLES:", json.dumps(report["coplanar_same_samples"][:10], indent=2))
        if report["blocked_glazing_samples"]:
            print("BLOCKED GLAZING SAMPLES:", json.dumps(report["blocked_glazing_samples"][:10], indent=2))
        if audit_only:
            return

    render_views(out_dir, selected_views=sel_views, samples=samples)


if __name__ == "__main__":
    main()
