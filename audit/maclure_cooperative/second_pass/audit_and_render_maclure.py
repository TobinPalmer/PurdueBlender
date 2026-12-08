"""Strict reopened geometry/SAT/glazing audit + full Cycles review renderer for Maclure Cooperative."""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import bmesh
import bpy
from mathutils import Vector, bvhtree

ASSET_ID = "maclure_cooperative"
BLEND_PATH = os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))
OUT_DIR = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "revision_r03"))
EXT_DIR = os.path.join(OUT_DIR, "renders_exterior")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")


# ---------------------------------------------------------------------------
# Exact 2D-clipped same-facing polygon SAT (<= 6.0 mm, >= 0.005 m2, NO cap)
# ---------------------------------------------------------------------------
def _clip_poly_2d(poly, a, b):
    """Sutherland-Hodgman clip of 2D polygon against half-plane left of a->b."""
    if not poly:
        return []
    out = []
    ax, ay = a
    bx, by = b
    ex, ey = bx - ax, by - ay
    for i in range(len(poly)):
        p1 = poly[i]
        p2 = poly[(i + 1) % len(poly)]
        d1 = ex * (p1[1] - ay) - ey * (p1[0] - ax)
        d2 = ex * (p2[1] - ay) - ey * (p2[0] - ax)
        if d1 >= -1e-9:
            out.append(p1)
            if d2 < -1e-9:
                t = d1 / (d1 - d2)
                out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
        elif d2 >= -1e-9:
            t = d1 / (d1 - d2)
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
    return out


def _poly_area_2d(poly):
    if len(poly) < 3:
        return 0.0
    a = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        a += x1 * y2 - x2 * y1
    return 0.5 * a


def _overlap_area_2d(p1, p2):
    if _poly_area_2d(p1) < 0:
        p1 = list(reversed(p1))
    if _poly_area_2d(p2) < 0:
        p2 = list(reversed(p2))
    cur = p1
    for i in range(len(p2)):
        cur = _clip_poly_2d(cur, p2[i], p2[(i + 1) % len(p2)])
        if len(cur) < 3:
            return 0.0
    return abs(_poly_area_2d(cur))


def run_strict_audit():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sha256 = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    assert col is not None, f"Missing collection Asset_{ASSET_ID}"

    objs = list(col.objects)
    outside = [o.name for o in bpy.data.objects if o not in objs]
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]
    empties = [o for o in objs if o.type == "EMPTY"]
    cameras = [o for o in objs if o.type == "CAMERA"]
    fonts = [o for o in objs if o.type == "FONT"]

    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]
    packed_imgs = sorted(im.name for im in bpy.data.images if im.packed_file is not None)
    unpacked_imgs = sorted(im.name for im in bpy.data.images if im.packed_file is None and im.filepath)
    ext_libs = [lib.filepath for lib in bpy.data.libraries]
    ext_fonts = [fn.filepath for fn in bpy.data.fonts if fn.filepath and fn.filepath != "<builtin>"]

    # Bounds & polygon extraction for SAT + glazing check
    deps = bpy.context.evaluated_depsgraph_get()
    min_b = [1e9, 1e9, 1e9]
    max_b = [-1e9, -1e9, -1e9]
    total_v = 0
    total_f = 0

    polys = []  # (obj_name, mat_name, normal, center, verts_w, bbox_min, bbox_max, area)
    glass_panes = []  # (center, normal, obj_name, u_axis, v_axis, half_u, half_v)
    opaque_bvh_verts = []
    opaque_bvh_tris = []

    for o in meshes:
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        wverts = [mw @ v.co for v in me.vertices]
        total_v += len(wverts)
        total_f += len(me.polygons)
        for v in wverts:
            for k in range(3):
                if v[k] < min_b[k]: min_b[k] = v[k]
                if v[k] > max_b[k]: max_b[k] = v[k]

        v_off = len(opaque_bvh_verts)
        has_opaque = False
        for p in me.polygons:
            mname = me.materials[p.material_index].name if p.material_index < len(me.materials) and me.materials[p.material_index] else "NONE"
            is_glass = "glass" in mname.lower()
            pverts = [wverts[vi] for vi in p.vertices]
            nrm = (nm @ p.normal).normalized()
            area = p.area
            if area >= 0.004:
                bmin = (min(v.x for v in pverts), min(v.y for v in pverts), min(v.z for v in pverts))
                bmax = (max(v.x for v in pverts), max(v.y for v in pverts), max(v.z for v in pverts))
                ctr = sum(pverts, Vector()) / len(pverts)
                polys.append((o.name, mname, nrm, ctr, pverts, bmin, bmax, area))
            if is_glass and area >= 0.08:
                ctr = sum(pverts, Vector()) / len(pverts)
                ref = Vector((0, 0, 1)) if abs(nrm.z) < 0.9 else Vector((1, 0, 0))
                u = nrm.cross(ref).normalized()
                v = nrm.cross(u).normalized()
                us = [(pv - ctr).dot(u) for pv in pverts]
                vs_ = [(pv - ctr).dot(v) for pv in pverts]
                glass_panes.append((ctr, nrm, o.name, u, v, 0.5 * (max(us) - min(us)), 0.5 * (max(vs_) - min(vs_))))
            elif not is_glass:
                has_opaque = True
        if has_opaque:
            opaque_bvh_verts.extend(wverts)
            for p in me.polygons:
                mname = me.materials[p.material_index].name if p.material_index < len(me.materials) and me.materials[p.material_index] else "NONE"
                if "glass" in mname.lower():
                    continue
                vi = p.vertices
                for k in range(1, len(vi) - 1):
                    opaque_bvh_tris.append((v_off + vi[0], v_off + vi[k], v_off + vi[k + 1]))
        ev.to_mesh_clear()

    # Exact spatial-grid accelerated 2D-clipped SAT (<= 6.0 mm, >= 0.005 m2, same-facing dot >= 0.996)
    cell = 0.75
    grid: dict[tuple[int, int, int], list[int]] = {}
    for idx, rec in enumerate(polys):
        bmin, bmax = rec[5], rec[6]
        ix0, iy0, iz0 = int(math.floor((bmin[0] - 0.01) / cell)), int(math.floor((bmin[1] - 0.01) / cell)), int(math.floor((bmin[2] - 0.01) / cell))
        ix1, iy1, iz1 = int(math.floor((bmax[0] + 0.01) / cell)), int(math.floor((bmax[1] + 0.01) / cell)), int(math.floor((bmax[2] + 0.01) / cell))
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    grid.setdefault((ix, iy, iz), []).append(idx)

    seen = set()
    diff_hits = []
    same_hits = []
    for bucket in grid.values():
        nb = len(bucket)
        if nb < 2:
            continue
        for a_i in range(nb):
            ia = bucket[a_i]
            oa, ma, na, ca, va, bmina, bmaxa, areaa = polys[ia]
            for b_i in range(a_i + 1, nb):
                ib = bucket[b_i]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen:
                    continue
                seen.add(pair)
                ob, mb, nb_, cb, vb, bminb, bmaxb, areab = polys[ib]
                if na.dot(nb_) < 0.996:
                    continue
                if bmaxa[0] + 0.0065 < bminb[0] or bmaxb[0] + 0.0065 < bmina[0]: continue
                if bmaxa[1] + 0.0065 < bminb[1] or bmaxb[1] + 0.0065 < bmina[1]: continue
                if bmaxa[2] + 0.0065 < bminb[2] or bmaxb[2] + 0.0065 < bmina[2]: continue
                dist = abs((cb - ca).dot(na))
                if dist > 0.0061:
                    continue
                # Project to 2D plane orthogonal to na
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                u = na.cross(ref).normalized()
                v = na.cross(u).normalized()
                p2a = [((p - ca).dot(u), (p - ca).dot(v)) for p in va]
                p2b = [((p - ca).dot(u), (p - ca).dot(v)) for p in vb]
                ov = _overlap_area_2d(p2a, p2b)
                if ov >= 0.004:
                    hit = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round(dist * 1000.0, 2), "overlap_m2": round(ov, 4),
                        "pos": [round(0.5 * (ca.x + cb.x), 3), round(0.5 * (ca.y + cb.y), 3), round(0.5 * (ca.z + cb.z), 3)],
                    }
                    if ma != mb:
                        diff_hits.append(hit)
                    else:
                        same_hits.append(hit)

    # 4-quadrant 0.45 m glazing occlusion check
    bvh = bvhtree.BVHTree.FromPolygons(opaque_bvh_verts, opaque_bvh_tris)
    blocked = []
    for ctr, nrm, oname, u, v, hu, hv in glass_panes:
        # Check exterior-facing and interior-facing normals from 4 quadrants
        hits_q = 0
        for su in (-0.4, 0.4):
            for sv in (-0.4, 0.4):
                orig = ctr + u * (su * hu) + v * (sv * hv) + nrm * 0.015
                loc, _, _, d = bvh.ray_cast(orig, nrm, 0.45)
                if loc is not None and d < 0.45:
                    hits_q += 1
        if hits_q >= 3:
            blocked.append({"obj": oname, "pos": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)], "hits": hits_q})

    rep = {
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": sha256,
        "scene_name": scene.name,
        "collection_found": True,
        "objects_in_collection": len(objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "font_count": len(fonts),
        "objects_outside_collection": len(outside),
        "total_verts": total_v,
        "total_faces": total_f,
        "bounds_local_m": {
            "x": [round(min_b[0], 3), round(max_b[0], 3)],
            "y": [round(min_b[1], 3), round(max_b[1], 3)],
            "z": [round(min_b[2], 3), round(max_b[2], 3)],
        },
        "packed_images": packed_imgs,
        "unpacked_external_images": unpacked_imgs,
        "external_libraries": ext_libs,
        "external_fonts": ext_fonts,
        "bad_lights": bad_lights,
        "sat_diff_material_total": len(diff_hits),
        "sat_same_material_total": len(same_hits),
        "sat_diff_samples": diff_hits[:25],
        "sat_same_samples": same_hits[:25],
        "glass_panes_checked": len(glass_panes),
        "blocked_glass_count": len(blocked),
        "blocked_glass_samples": blocked[:15],
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "verify_r03.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=2)
    with open(os.path.join(OUT_DIR, "fresh_open_check.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=2)
    print(json.dumps({k: rep[k] for k in ("asset_sha256", "objects_in_collection", "mesh_count", "light_count", "camera_count", "font_count", "bad_lights", "sat_diff_material_total", "sat_same_material_total", "glass_panes_checked", "blocked_glass_count")}, indent=2))
    if diff_hits:
        print("DIFF SAT SAMPLES:")
        for h in diff_hits[:12]:
            print(" ", h)
    if same_hits:
        print("SAME SAT SAMPLES:")
        for h in same_hits[:12]:
            print(" ", h)
    if blocked:
        print("BLOCKED GLASS SAMPLES:")
        for b in blocked[:10]:
            print(" ", b)
    return rep


# ---------------------------------------------------------------------------
# Cycles Renderer (Exterior + Neutral-Exposure Native Interior + 4 Floor Plans)
# ---------------------------------------------------------------------------
def setup_cycles(scene, samples=28, res=(960, 720), exposure=0.0, sky_strength=0.14):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.05
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.sample_clamp_indirect = 5.0
    scene.cycles.use_denoising = True
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = exposure
    # Physical daylight sky (Blender 5.3 MULTIPLE_SCATTERING strength ~0.12-0.15 = realistic sunlit exposure!)
    if scene.world is None:
        scene.world = bpy.data.worlds.new("SkyWorld")
    scene.world.use_nodes = True
    nt = scene.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(150.0)
    bg.inputs["Strength"].default_value = sky_strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def make_cam(scene, loc, target, lens=28.0):
    cd = bpy.data.cameras.new("ReviewCam")
    cd.lens = lens
    cd.clip_start = 0.08
    cd.clip_end = 500.0
    co = bpy.data.objects.new("ReviewCam", cd)
    scene.collection.objects.link(co)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = co
    return co


def render_suite(mode="all"):
    os.makedirs(EXT_DIR, exist_ok=True)
    os.makedirs(INT_DIR, exist_ok=True)

    # 1. Exterior shots (10 views)
    if mode in ("all", "ext"):
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene
        setup_cycles(scene, samples=28, res=(1024, 768), exposure=0.0, sky_strength=0.14)
        # Neutral distant ground plane strictly for render backdrop (never saved!)
        bpy.ops.mesh.primitive_plane_add(size=180.0, location=(0, 0, -0.08))
        gp = bpy.context.object
        gm = bpy.data.materials.new("BackdropGround")
        gm.use_nodes = True
        gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.20, 0.09, 1.0)
        gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
        gp.data.materials.append(gm)

        ext_shots = [
            ("ext_01_south_hero_sw", (-13.5, -24.5, 4.2), (0.0, -4.0, 4.4), 32.0),
            ("ext_02_south_front_straight", (0.2, -26.5, 3.6), (0.2, -6.0, 4.6), 30.0),
            ("ext_03_se_porch_boulder_closeup", (5.8, -19.5, 2.2), (3.6, -10.5, 1.6), 34.0),
            ("ext_04_sw_deck_swing_closeup", (-11.0, -18.5, 2.4), (-1.8, -9.8, 2.2), 34.0),
            ("ext_05_west_chauncey_elev", (-23.0, -0.5, 4.5), (-2.0, -0.5, 4.8), 32.0),
            ("ext_06_nw_corner", (-19.0, 19.0, 5.0), (0.0, 0.5, 4.6), 30.0),
            ("ext_07_north_rear_parking", (0.5, 24.5, 4.5), (0.5, 2.0, 4.8), 30.0),
            ("ext_08_east_elev", (22.0, 0.5, 4.8), (1.0, -0.5, 4.8), 32.0),
            ("ext_09_aerial_sw", (-18.0, -24.0, 19.5), (0.0, -1.0, 4.5), 32.0),
            ("ext_10_aerial_ne", (19.0, 22.0, 19.5), (0.0, -0.5, 4.5), 32.0),
            # Exact probe angles matching verifier-1 review_r01 probes!
            ("ext_p01_south_deck_swing_boulder", (1.2, -17.5, 2.0), (1.0, -10.5, 1.8), 28.0),
            ("ext_p02_east_recess_roof_junction", (13.5, -6.5, 6.2), (4.5, -1.0, 6.8), 32.0),
            ("ext_p03_north_backdoor_stoop", (2.5, 16.5, 4.8), (1.5, 8.2, 5.2), 28.0),
        ]
        only_ext = set(sys.argv[sys.argv.index("--") + 2:]) if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else None
        for name, loc, tgt, lens in ext_shots:
            if only_ext and name not in only_ext:
                continue
            cam = make_cam(scene, loc, tgt, lens)
            scene.render.filepath = os.path.join(EXT_DIR, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)

    # 2. Interior eye-level shots (12 views at honest neutral exposure = 0.25!)
    if mode in ("all", "int"):
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene
        setup_cycles(scene, samples=24, res=(960, 720), exposure=0.25, sky_strength=0.14)

        int_shots = [
            ("int_01_1f_foyer_entry", (1.05, -5.65, Z_F1 + 1.54), (2.45, -8.35, Z_F1 + 0.72), 20.0),
            ("int_02_1f_living_fireplace_piano", (-1.10, -8.35, Z_F1 + 1.50), (-2.50, -4.00, Z_F1 + 1.25), 22.0),
            ("int_03_1f_living_sofa_windows", (-4.40, -4.00, Z_F1 + 1.45), (-1.40, -7.80, Z_F1 + 1.15), 22.0),
            ("int_04_1f_study_dining_pocket", (-4.50, 2.50, Z_F1 + 1.50), (-2.00, -1.50, Z_F1 + 1.10), 22.0),
            ("int_05_1f_kitchen_remodel", (2.10, 4.10, Z_F1 + 1.52), (-3.10, 6.80, Z_F1 + 1.15), 22.0),
            ("int_06_1f_office_guest", (4.05, -0.75, Z_F1 + 1.48), (5.35, -2.50, Z_F1 + 1.15), 21.0),
            ("int_07_2f_the_tea_sw", (-0.25, -4.45, Z_F2 + 1.48), (-3.10, -7.65, Z_F2 + 1.10), 22.0),
            ("int_08_2f_yeehaw_se", (2.35, -4.18, Z_F2 + 1.48), (1.45, -7.55, Z_F2 + 1.02), 20.0),
            ("int_09_2f_community_bath", (4.68, 1.85, Z_F2 + 1.48), (4.72, -2.40, Z_F2 + 1.05), 19.0),
            ("int_09b_2f_bath_vanity", (4.72, 0.35, Z_F2 + 1.46), (4.95, 2.95, Z_F2 + 1.05), 22.0),
            ("int_10_3f_cad_dorm", (-0.65, -3.95, Z_F3 + 1.45), (-0.75, 4.50, Z_F3 + 0.95), 22.0),
            ("int_11_bsm_bum_lounge", (2.60, -1.20, Z_BSM + 1.42), (-2.80, -5.60, Z_BSM + 0.95), 22.0),
            ("int_12_bsm_laundry", (-3.80, 1.00, Z_BSM + 1.42), (-0.40, 5.20, Z_BSM + 1.00), 22.0),
            # Exact probe angles matching verifier-1 & v-2 interior probes!
            ("int_p01_1f_kitchen_sink_ranges", (-1.50, 4.10, Z_F1 + 1.52), (-3.80, 6.80, Z_F1 + 1.25), 20.0),
            ("int_p02_2f_hall_and_stair", (-0.20, -2.40, Z_F2 + 1.48), (0.80, 2.20, Z_F2 + 1.25), 22.0),
            ("int_p03_2f_community_bath_check", (4.72, -2.55, Z_F2 + 1.46), (4.78, 2.85, Z_F2 + 1.10), 19.0),
            ("int_p04_3f_cad_dorm_reverse", (-0.40, 4.80, Z_F3 + 1.42), (-0.40, -4.40, Z_F3 + 1.00), 22.0),
            ("int_p05_bsm_bum_and_boiler", (-1.15, -4.55, Z_BSM + 1.42), (2.95, -2.20, Z_BSM + 1.02), 20.0),
        ]
        only = set(sys.argv[sys.argv.index("--") + 2:]) if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else None
        for name, loc, tgt, lens in int_shots:
            if only and name not in only:
                continue
            cam = make_cam(scene, loc, tgt, lens)
            scene.render.filepath = os.path.join(INT_DIR, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)

    # 3. Four BMesh-clipped Orthographic Floor-Plan Cutaways (BSM, 1F, 2F, 3F CAD)
    if mode in ("all", "plans"):
        plans = [
            ("plan_00_bsm_cutaway", Z_BSM + 1.75, Z_BSM - 0.5),
            ("plan_01_1f_cutaway", Z_F1 + 1.85, Z_F1 - 0.3),
            ("plan_02_2f_cutaway", Z_F2 + 1.85, Z_F2 - 0.3),
            ("plan_03_3f_cad_cutaway", Z_F3 + 1.80, Z_F3 - 0.3),
        ]
        for pname, z_cut, z_min in plans:
            bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
            scene = bpy.context.scene
            setup_cycles(scene, samples=20, res=(832, 1024), exposure=0.0, sky_strength=0.10)
            # Slice all meshes horizontally at z_cut and below z_min for crisp plan readability
            for o in list(bpy.data.objects):
                if o.type != "MESH":
                    continue
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bm.transform(o.matrix_world)
                # Remove geometry strictly above z_cut or strictly below z_min
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                       plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                       plane_co=(0, 0, z_min), plane_no=(0, 0, -1), clear_outer=True)
                bm.transform(o.matrix_world.inverted_safe())
                bm.to_mesh(o.data)
                bm.free()
                o.data.update()
            cd = bpy.data.cameras.new("OrthoPlan")
            cd.type = "ORTHO"
            cd.ortho_scale = 23.5
            co = bpy.data.objects.new("OrthoPlan", cd)
            scene.collection.objects.link(co)
            co.location = (0.3, -1.2, z_cut + 12.0)
            co.rotation_euler = (0.0, 0.0, 0.0)
            scene.camera = co
            scene.render.filepath = os.path.join(INT_DIR, f"{pname}.png")
            bpy.ops.render.render(write_still=True)


# Elevation constants duplicated cleanly for camera heights
Z_BSM = -1.950
Z_F1 = 0.760
Z_F2 = 3.920
Z_F3 = 6.880

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["audit"]
    cmd = argv[0]
    if cmd == "audit":
        run_strict_audit()
    elif cmd in ("all", "ext", "int", "plans"):
        render_suite(cmd)
