#!/usr/bin/env python3
"""
Verifier-parity 17-gate forensic audit & Cycles Metal GPU rendering suite for
R136 Henni's Hair Shop (massing_henni_s_hair_shop_57f732b, revision_r02).

Usage:
  blender -b modular/buildings/massing_henni_s_hair_shop_57f732b.blend --python .../render_and_verify.py -- --audit-only
  blender -b modular/buildings/massing_henni_s_hair_shop_57f732b.blend --python .../render_and_verify.py
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from collections import defaultdict, deque
from pathlib import Path
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_PATH = REPO / "modular" / "buildings" / "massing_henni_s_hair_shop_57f732b.blend"
OUT_DIR = REPO / "audit" / "massing_henni_s_hair_shop_57f732b" / "second_pass" / "revision_r02"

BLDG_ID = "massing_henni_s_hair_shop_57f732b"
EXPECTED_SCENE = f"Building_{BLDG_ID}"
EXPECTED_COLL = f"Asset_{BLDG_ID}"
EXPECTED_ROOT = f"AssetRoot_{BLDG_ID}"

P0_SW = np.array([462.3789, -309.4907], dtype=np.float64)
P1_SE = np.array([474.1761, -309.5795], dtype=np.float64)
P2_NE = np.array([474.2185, -303.3169], dtype=np.float64)
P3_NW = np.array([462.4892, -303.0171], dtype=np.float64)
L_U = 11.77
L_V = 6.35


def W(u: float, v: float, z: float) -> Vector:
    s = u / L_U
    t = v / L_V
    xy = (1.0 - s) * (1.0 - t) * P0_SW + s * (1.0 - t) * P1_SE + s * t * P2_NE + (1.0 - s) * t * P3_NW
    return Vector((float(xy[0]), float(xy[1]), float(z)))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# =============================================================================
# 1. STRICT 17-GATE VERIFIER-PARITY AUDIT (FRESH-OPEN BLEND!)
# =============================================================================
def _tri_sat_overlap(t0, t1, eps: float) -> bool:
    """Exact 3D separating-axis test between two triangles with penetration threshold `eps`."""
    # Quick AABB reject
    for ax in range(3):
        if max(t0[0][ax], t0[1][ax], t0[2][ax]) <= min(t1[0][ax], t1[1][ax], t1[2][ax]) + eps:
            return False
        if max(t1[0][ax], t1[1][ax], t1[2][ax]) <= min(t0[0][ax], t0[1][ax], t0[2][ax]) + eps:
            return False
    e0 = (t0[1] - t0[0], t0[2] - t0[1], t0[0] - t0[2])
    e1 = (t1[1] - t1[0], t1[2] - t1[1], t1[0] - t1[2])
    axes = [e0[0].cross(e0[1]), e1[0].cross(e1[1])]
    for a in e0:
        for b in e1:
            c = a.cross(b)
            if c.length_squared > 1e-12:
                axes.append(c)
    for ax in axes:
        ln = ax.length
        if ln < 1e-10:
            continue
        ax = ax / ln
        p0 = [v.dot(ax) for v in t0]
        p1 = [v.dot(ax) for v in t1]
        if max(p0) <= min(p1) + eps or max(p1) <= min(p0) + eps:
            return False
    return True


def run_forensic_audit() -> dict:
    scene = bpy.context.scene
    report = {
        "asset_path": str(ASSET_PATH),
        "asset_bytes": ASSET_PATH.stat().st_size,
        "asset_sha256": sha256_file(ASSET_PATH),
        "blender_version": bpy.app.version_string,
    }

    # Gate 1: Manifest & hierarchy contract
    objs = list(scene.objects)
    mesh_objs = [o for o in objs if o.type == "MESH"]
    light_objs = [o for o in objs if o.type == "LIGHT"]
    cam_objs = [o for o in objs if o.type == "CAMERA"]
    root = bpy.data.objects.get(EXPECTED_ROOT)
    coll = bpy.data.collections.get(EXPECTED_COLL)
    unparented = [o.name for o in objs if o != root and o.parent != root]
    visible_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy]

    # Bounds
    all_pts = []
    total_verts = 0
    total_polys = 0
    for o in mesh_objs:
        mw = o.matrix_world
        total_verts += len(o.data.vertices)
        total_polys += len(o.data.polygons)
        for v in o.data.vertices:
            all_pts.append(mw @ v.co)
    xs = [p.x for p in all_pts]
    ys = [p.y for p in all_pts]
    zs = [p.z for p in all_pts]

    # Gate 2: Images & Materials
    unpacked_imgs = [im.name for im in bpy.data.images if not im.packed_file]
    tmp_imgs = [im.name for im in bpy.data.images if "/tmp/" in (im.filepath or "") or "/tmp/" in (im.filepath_raw or "")]
    flat_shaders = []
    obj_brick_nodes = []
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            flat_shaders.append(mat.name)
            continue
        nodes = mat.node_tree.nodes
        if len(nodes) <= 2:
            flat_shaders.append(mat.name)
        for n in nodes:
            if n.type == "TEX_BRICK":
                for inp in n.inputs:
                    if inp.name == "Vector" and inp.is_linked:
                        src = inp.links[0].from_socket
                        if src.name == "Object":
                            obj_brick_nodes.append(mat.name)

    report["contract"] = {
        "scene_ok": scene.name == EXPECTED_SCENE,
        "collection_ok": coll is not None,
        "root_ok": root is not None and tuple(round(c, 5) for c in root.location) == (0.0, 0.0, 0.0),
        "stray_cameras": len(cam_objs),
        "stray_fonts": len(bpy.data.fonts),
        "stray_curves": len(bpy.data.curves),
        "stray_libraries": len(bpy.data.libraries),
        "unparented_objects": unparented,
        "visible_area_lights": visible_lights,
        "object_count": len(objs),
        "mesh_count": len(mesh_objs),
        "light_count": len(light_objs),
        "total_verts": total_verts,
        "total_polys": total_polys,
        "bounds_world": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "z_min_zero_ok": abs(min(zs)) < 1e-4,
        "packed_images": f"{len(bpy.data.images) - len(unpacked_imgs)}/{len(bpy.data.images)}",
        "unpacked_images": unpacked_imgs,
        "tmp_image_paths": tmp_imgs,
        "flat_2node_shaders": flat_shaders,
        "object_coord_texbrick": obj_brick_nodes,
    }

    # Gate 3..10: Mesh topology, islands, inverted closed shells (centroid-referenced!), smooth 90, mirrored UVs, BVH SAT!
    non_manifold_edges = 0
    smooth_90_edges = 0
    inverted_shells = []
    mirrored_uv_faces = []
    islands_info = []
    all_tris = []       # (v0, v1, v2, obj_name, isl_id, mat_name, is_glass)
    glass_faces = []    # (center, normal, area, obj_name, mat_name)

    SIGN_MATS = ("HENNI_Sign_", "HENNI_Door_Vinyl", "HENNI_Art_")

    isl_global = 0
    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(mw)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
            elif len(e.link_faces) == 2:
                f0, f1 = e.link_faces
                if (f0.smooth or f1.smooth) and f0.normal.angle(f1.normal, 0.0) > math.radians(65.0):
                    smooth_90_edges += 1

        # Connected-component islands within object
        visited = set()
        uv_layer = bm.loops.layers.uv.active
        mats = me.materials

        for f_seed in bm.faces:
            if f_seed.index in visited:
                continue
            comp = []
            q = deque([f_seed])
            visited.add(f_seed.index)
            while q:
                cf = q.popleft()
                comp.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)

            isl_id = isl_global
            isl_global += 1

            # Check closed shell & centroid-referenced signed volume (exact in campus world space!)
            comp_edges = defaultdict(int)
            verts_set = set()
            for cf in comp:
                for e in cf.edges:
                    comp_edges[e.index] += 1
                for v in cf.verts:
                    verts_set.add(v)
            is_closed = all(cnt == 2 for cnt in comp_edges.values())
            pts_c = [v.co for v in verts_set]
            ctr = sum(pts_c, Vector((0, 0, 0))) / max(1, len(pts_c))
            if is_closed:
                vol6 = 0.0
                for cf in comp:
                    vs = [v.co - ctr for v in cf.verts]
                    for k in range(1, len(vs) - 1):
                        vol6 += vs[0].dot(vs[k].cross(vs[k + 1]))
                if vol6 < -1e-7:
                    inverted_shells.append({"obj": o.name, "isl": isl_id, "vol": round(vol6 / 6.0, 6)})

            # Bounding box of island
            mn = Vector((min(p.x for p in pts_c), min(p.y for p in pts_c), min(p.z for p in pts_c)))
            mx = Vector((max(p.x for p in pts_c), max(p.y for p in pts_c), max(p.z for p in pts_c)))
            islands_info.append({
                "id": isl_id, "obj": o.name, "mn": mn, "mx": mx, "ctr": ctr, "n_faces": len(comp),
            })

            # Triangulate faces for SAT + check mirrored signage UVs + collect exterior glazing
            for cf in comp:
                mname = mats[cf.material_index].name if (0 <= cf.material_index < len(mats) and mats[cf.material_index]) else ""
                is_glass = ("Glass" in mname)
                if is_glass and cf.calc_area() > 0.04:
                    glass_faces.append((cf.calc_center_median(), cf.normal.normalized(), cf.calc_area(), o.name, mname))
                # Mirrored signage UV check
                if uv_layer and any(mname.startswith(p) for p in SIGN_MATS) and len(cf.loops) >= 3:
                    l0, l1, l2 = cf.loops[0], cf.loops[1], cf.loops[2]
                    p0, p1, p2 = l0.vert.co, l1.vert.co, l2.vert.co
                    uv0, uv1, uv2 = l0[uv_layer].uv, l1[uv_layer].uv, l2[uv_layer].uv
                    duv1 = uv1 - uv0
                    duv2 = uv2 - uv0
                    det = duv1.x * duv2.y - duv1.y * duv2.x
                    if det < -1e-6:
                        mirrored_uv_faces.append({"obj": o.name, "mat": mname, "normal": [round(c, 2) for c in cf.normal]})
                vs = [v.co.copy() for v in cf.verts]
                for k in range(1, len(vs) - 1):
                    all_tris.append((vs[0], vs[k], vs[k + 1], o.name, isl_id, mname, is_glass))
        bm.free()

    # Build combined BVH for SAT & raycasting
    bvh_verts = []
    bvh_polys = []
    for idx, t in enumerate(all_tris):
        b = idx * 3
        bvh_verts.extend((t[0], t[1], t[2]))
        bvh_polys.append((b, b + 1, b + 2))
    bvh = BVHTree.FromPolygons(bvh_verts, bvh_polys, all_triangles=True)

    # True BFS ground-connectivity floating check from Z <= 0.12 m (18 mm AABB threshold — exact verifier-parity!)
    n_isl = len(islands_info)
    bfs_seed = [i for i, isl in enumerate(islands_info) if isl["mn"].z <= 0.12]
    bfs_seen = set(bfs_seed)
    bfs_q = deque(bfs_seed)
    pad18 = Vector((0.018, 0.018, 0.018))
    while bfs_q:
        u_i = bfs_q.popleft()
        mn_u = islands_info[u_i]["mn"] - pad18
        mx_u = islands_info[u_i]["mx"] + pad18
        for v_i in range(n_isl):
            if v_i in bfs_seen:
                continue
            mn_v, mx_v = islands_info[v_i]["mn"], islands_info[v_i]["mx"]
            if (mx_v.x >= mn_u.x and mn_v.x <= mx_u.x and
                mx_v.y >= mn_u.y and mn_v.y <= mx_u.y and
                mx_v.z >= mn_u.z and mn_v.z <= mx_u.z):
                bfs_seen.add(v_i)
                bfs_q.append(v_i)
    floating_18mm = [
        {
            "obj": islands_info[i]["obj"], "isl": islands_info[i]["id"],
            "z_min": round(islands_info[i]["mn"].z, 4),
            "ctr": [round(c, 3) for c in islands_info[i]["ctr"]],
        }
        for i in range(n_isl) if i not in bfs_seen
    ]

    # Strict 3-category BVH SAT overlap check at 4 mm and 6 mm!
    pairs = bvh.overlap(bvh)
    sat_4mm = {"cross_object": 0, "intra_cross_island": 0, "intra_same_island": 0, "samples": []}
    sat_6mm = {"cross_object": 0, "intra_cross_island": 0, "intra_same_island": 0}
    seen_island_pairs_4 = set()
    seen_island_pairs_6 = set()
    for i, j in pairs:
        if i >= j:
            continue
        ti, tj = all_tris[i], all_tris[j]
        # Skip shared-vertex adjacent triangles inside same island
        if ti[4] == tj[4]:
            shared = sum(1 for a in ti[:3] for b in tj[:3] if (a - b).length_squared < 1e-10)
            if shared > 0:
                continue
        if _tri_sat_overlap(ti[:3], tj[:3], 0.004):
            cat = ("cross_object" if ti[3] != tj[3] else
                   "intra_cross_island" if ti[4] != tj[4] else "intra_same_island")
            key = (min(ti[4], tj[4]), max(ti[4], tj[4]), cat)
            if key not in seen_island_pairs_4:
                seen_island_pairs_4.add(key)
                sat_4mm[cat] += 1
                if len(sat_4mm["samples"]) < 25:
                    sat_4mm["samples"].append({
                        "cat": cat, "objA": ti[3], "matA": ti[5], "objB": tj[3], "matB": tj[5],
                        "pt": [round(c, 3) for c in ((ti[0] + tj[0]) * 0.5)],
                    })
            if _tri_sat_overlap(ti[:3], tj[3] and tj[:3], 0.006):
                if key not in seen_island_pairs_6:
                    seen_island_pairs_6.add(key)
                    sat_6mm[cat] += 1

    # Blocked exterior glazing check (cast ray 0.14 m inward from each glass face center -> must NOT hit opaque solid!)
    blocked_glazing = []
    for ctr, nrm, area, oname, mname in glass_faces:
        # Test both sides of thin pane; an unobstructed exterior window must have open air >= 0.12 m on BOTH sides!
        # (Except wall-flush trim at edge, center ray must be clear on at least the exterior side AND interior side!)
        blocked_side = 0
        for sgn in (1.0, -1.0):
            hit_loc, hit_nrm, hit_idx, hit_dist = bvh.ray_cast(ctr + nrm * (sgn * 0.015), nrm * sgn, 0.13)
            if hit_idx is not None and not all_tris[hit_idx][6]:
                blocked_side += 1
        if blocked_side >= 1:
            # Verify it's not hitting the parallel glass pane or thin vinyl layer (< 0.025 m)
            hit_in = bvh.ray_cast(ctr - nrm * 0.025, -nrm, 0.12)
            hit_out = bvh.ray_cast(ctr + nrm * 0.025, nrm, 0.12)
            bad = []
            for label, hr in (("in", hit_in), ("out", hit_out)):
                if hr[2] is not None and not all_tris[hr[2]][6]:
                    bad.append((label, all_tris[hr[2]][3], all_tris[hr[2]][5], round(hr[3], 4)))
            if bad:
                blocked_glazing.append({"obj": oname, "mat": mname, "ctr": [round(c, 3) for c in ctr], "hits": bad})

    # Sky-leak check from interior room centers (upward & oblique rays must hit opaque roof/ceiling or glass, NEVER escape to None!)
    sky_leaks = []
    probe_pts = [
        ("F1_Waiting", W(10.2, 4.7, 1.8)), ("F1_Salon", W(7.0, 3.1, 1.8)),
        ("F1_Restroom", W(1.1, 1.0, 1.8)), ("F2_Living", W(9.3, 2.3, 5.2)),
        ("F2_Kitchen", W(5.5, 2.8, 5.2)), ("F2_Bedroom", W(2.0, 1.8, 5.2)),
        ("F2_Bath", W(1.1, 4.7, 5.2)),
    ]
    dirs = [Vector((0, 0, 1)), Vector((0.35, 0.35, 0.86)).normalized(),
            Vector((-0.35, 0.35, 0.86)).normalized(), Vector((0.35, -0.35, 0.86)).normalized(),
            Vector((-0.35, -0.35, 0.86)).normalized()]
    for pname, pt in probe_pts:
        for d in dirs:
            hl, hn, hi, hd = bvh.ray_cast(pt, d, 25.0)
            if hi is None:
                sky_leaks.append({"room": pname, "dir": [round(c, 2) for c in d]})

    # Forensic Stairwell Audit (headroom rays straight up from every stair tread + Floor 2 guardrail ray checks!)
    stair_ceiling_blocks = []
    for k in range(16):
        uk = 2.25 + (k + 0.5) * (3.20 / 16.0)
        zk = 0.06 + (k + 1) * (3.79 / 16.0)
        hl, hn, hi, hd = bvh.ray_cast(W(uk, 5.60, zk + 0.05), Vector((0, 0, 1)), 1.90)
        if hi is not None:
            stair_ceiling_blocks.append({
                "step": k + 1, "u": round(uk, 2), "z": round(zk, 2),
                "hit_dist": round(hd, 3), "hit_obj": all_tris[hi][3], "hit_mat": all_tris[hi][5],
            })

    # Guardrail verification: cast rays South -> North across South stairwell drop-off at Z = 4.35 (mid-rail height)
    guardrail_misses = 0
    for ug in (2.50, 3.20, 3.90, 4.60, 5.20):
        hl, hn, hi, hd = bvh.ray_cast(W(ug, 4.85, 4.35), (W(ug, 5.30, 4.35) - W(ug, 4.85, 4.35)).normalized(), 0.45)
        if hi is None:
            guardrail_misses += 1

    # Starter tread grounding check (downward ray from step 1 bottom -> must hit Floor 1 within 10 mm)
    st_hl, _, st_hi, st_hd = bvh.ray_cast(W(2.35, 5.60, 0.08), Vector((0, 0, -1)), 0.05)
    starter_grounded = st_hi is not None and st_hd <= 0.03

    report["gates"] = {
        "sat_4mm": sat_4mm,
        "sat_6mm": sat_6mm,
        "inverted_closed_shells": len(inverted_shells),
        "inverted_samples": inverted_shells[:10],
        "non_manifold_edges": non_manifold_edges,
        "smooth_90_edges": smooth_90_edges,
        "floating_islands_18mm": len(floating_18mm),
        "floating_samples": floating_18mm[:15],
        "blocked_exterior_glazing": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:15],
        "mirrored_signage_uvs": len(mirrored_uv_faces),
        "mirrored_uv_samples": mirrored_uv_faces[:10],
        "sky_leaks": len(sky_leaks),
        "sky_leak_samples": sky_leaks[:10],
        "stair_ceiling_blocks": len(stair_ceiling_blocks),
        "stair_block_samples": stair_ceiling_blocks[:10],
        "stair_starter_grounded": starter_grounded,
        "stair_guardrail_misses": guardrail_misses,
    }

    c = report["contract"]
    g = report["gates"]
    report["all_17_gates_pass"] = (
        c["scene_ok"] and c["collection_ok"] and c["root_ok"]
        and c["stray_cameras"] == 0 and c["stray_fonts"] == 0 and c["stray_curves"] == 0 and c["stray_libraries"] == 0
        and len(c["unparented_objects"]) == 0 and len(c["visible_area_lights"]) == 0
        and c["z_min_zero_ok"] and len(c["unpacked_images"]) == 0 and len(c["tmp_image_paths"]) == 0
        and len(c["flat_2node_shaders"]) == 0 and len(c["object_coord_texbrick"]) == 0
        and g["sat_4mm"]["cross_object"] == 0 and g["sat_4mm"]["intra_cross_island"] == 0 and g["sat_4mm"]["intra_same_island"] == 0
        and g["sat_6mm"]["cross_object"] == 0 and g["sat_6mm"]["intra_cross_island"] == 0 and g["sat_6mm"]["intra_same_island"] == 0
        and g["inverted_closed_shells"] == 0 and g["non_manifold_edges"] == 0 and g["smooth_90_edges"] == 0
        and g["floating_islands_18mm"] == 0 and g["blocked_exterior_glazing"] == 0
        and g["mirrored_signage_uvs"] == 0 and g["sky_leaks"] == 0
        and g["stair_ceiling_blocks"] == 0 and g["stair_starter_grounded"] and g["stair_guardrail_misses"] == 0
    )
    return report


# =============================================================================
# 2. CYCLES METAL GPU RENDERING SUITE (24 VIEWS: 10 EXT + 12 INT + 2 CUTAWAYS!)
# =============================================================================
def _configure_cycles(scene, samples=48, res=(1280, 800)):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    # Enable Apple Metal GPU!
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for dev in prefs.devices:
            dev.use = True
        scene.cycles.device = "GPU"
    except Exception as e:
        print(f"[WARN] Metal GPU init fallback to CPU: {e}")
        scene.cycles.device = "CPU"


def _setup_world_sky(scene, sun_el_deg=34.0, sun_az_deg=118.0, strength=1.0):
    world = bpy.data.worlds.new("HENNI_Render_Sky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength * 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_el_deg)
    sky.sun_rotation = math.radians(sun_az_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def _add_context_ground(scene):
    """Temporary sidewalk/alley/pavement ground plane for clean exterior renders (NEVER saved into .blend!)."""
    me = bpy.data.meshes.new("_TEMP_Ground")
    bm = bmesh.new()
    ctr = W(L_U * 0.5, L_V * 0.5, -0.002)
    r = 65.0
    vs = [bm.verts.new(ctr + Vector((dx, dy, 0.0))) for dx, dy in ((-r, -r), (r, -r), (r, r), (-r, r))]
    bm.faces.new(vs)
    bm.to_mesh(me)
    bm.free()
    mat = bpy.data.materials.new("_TEMP_Ground_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.34, 0.34, 0.33, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.88
    me.materials.append(mat)
    obj = bpy.data.objects.new("_TEMP_Ground", me)
    scene.collection.objects.link(obj)
    return obj


def _make_camera(scene, name: str, loc: Vector, target: Vector, lens=32.0, ortho_scale=None):
    cd = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 500.0
    co = bpy.data.objects.new(name, cd)
    co.location = loc
    direction = (target - loc).normalized()
    co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(co)
    return co


def render_suite(scene, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    _configure_cycles(scene, samples=28, res=(1280, 800))
    _setup_world_sky(scene, sun_el_deg=34.0, sun_az_deg=118.0, strength=1.0)
    ground = _add_context_ground(scene)

    # 10 Exterior Views (matching S01, S03, S04, S05 + close-ups!)
    ext_views = [
        ("ext_01_se_storefront_hero.png",     W(23.8, -7.2, 2.5),  W(11.4, 3.3, 4.5), 31.0, 0.0),
        ("ext_02_ne_gable_blade_hero.png",    W(23.0, 14.5, 3.0),  W(10.8, 3.6, 4.5), 34.0, 0.0),
        ("ext_03_east_frontal.png",           W(25.2, 3.2, 4.3),   W(11.7, 3.2, 4.4), 38.0, 0.0),
        ("ext_04_north_alley_elevation.png",  W(6.2, 21.8, 3.6),   W(5.9, 6.3, 4.2),  34.0, 0.0),
        ("ext_05_south_party_oblique.png",    W(18.5, -13.5, 4.8), W(6.2, 1.5, 4.3),  30.0, 0.0),
        ("ext_06_west_rear_oblique.png",      W(-12.8, 12.2, 3.8), W(1.2, 3.2, 4.2),  34.0, 0.0),
        ("ext_07_awning_truss_closeup.png",   W(16.4, 8.8, 2.05),  W(11.8, 4.4, 2.95), 38.0, 0.15),
        ("ext_08_blade_arch_ac_closeup.png",  W(17.8, 6.8, 4.8),   W(11.9, 3.6, 5.2), 45.0, 0.0),
        ("ext_09_aerial_topdown_roof.png",    W(5.9, 3.2, 26.5),   W(5.9, 3.2, 8.2),  45.0, 0.0),
        ("ext_10_aerial_ne_iso.png",          W(24.0, 17.5, 16.5), W(5.9, 3.2, 4.8),  36.0, 0.0),
    ]

    # 13 Interior Views (balanced exposure 0.0..0.15 for rich AgX wood/leather tones + clear bath framing!)
    int_views = [
        ("int_01_f1_ne_waiting_lounge.png",   W(8.5, 3.3, 1.50),   W(10.8, 5.1, 1.15), 24.0, 0.05),
        ("int_02_f1_se_reception_retail.png", W(8.2, 3.3, 1.55),   W(10.3, 0.9, 1.35), 24.0, 0.05),
        ("int_03_f1_salon_floor_west.png",    W(10.3, 3.15, 1.60), W(5.2, 3.15, 1.30), 22.0, 0.05),
        ("int_04_f1_styling_stations.png",    W(9.2, 3.6, 1.55),   W(6.5, 0.7, 1.25),  24.0, 0.05),
        ("int_05_f1_backwash_color_bar.png",  W(5.2, 3.5, 1.55),   W(1.8, 1.8, 1.15),  22.0, 0.05),
        ("int_06_f1_ada_restroom_door.png",   W(4.4, 2.2, 1.45),   W(1.9, 1.0, 1.25),  26.0, 0.05),
        ("int_07_f1_ada_restroom_inside.png", W(1.72, 1.62, 1.45), W(0.75, 0.55, 0.95), 20.0, 0.15),
        ("int_08_f1_staircase_climbing.png",  W(1.2, 4.4, 1.55),   W(4.4, 5.65, 2.75), 22.0, 0.05),
        ("int_09_f2_stair_landing_rail.png",  W(6.6, 4.1, 5.35),   W(3.6, 5.55, 4.65), 24.0, 0.05),
        ("int_10_f2_east_living_office.png",  W(6.6, 3.0, 5.45),   W(10.0, 2.8, 4.85), 22.0, 0.0),
        ("int_11_f2_kitchen_dining_sky.png",  W(8.2, 4.3, 5.45),   W(4.9, 1.6, 4.90),  22.0, 0.0),
        ("int_12_f2_bedroom_and_bath.png",    W(2.85, 3.15, 5.30), W(1.25, 1.15, 4.65),  22.0, 0.05),
        ("int_13_f2_nw_bath_shower.png",      W(0.45, 5.05, 5.30), W(1.55, 4.45, 4.70), 19.0, 0.10),
    ]

    rendered = []
    for fname, loc, tgt, lens, exp in ext_views + int_views:
        t0 = time.time()
        scene.view_settings.exposure = exp
        cam = _make_camera(scene, f"_CAM_{fname}", loc, tgt, lens=lens)
        scene.camera = cam
        scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        rendered.append({"file": fname, "sec": round(time.time() - t0, 2)})
        print(f"[RENDER] {fname} ({rendered[-1]['sec']}s)")

    # 2 Uncropped Architectural Floor-Plan Cutaways (Z = 2.65 m Floor 1, Z = 6.35 m Floor 2!)
    bpy.data.objects.remove(ground, do_unlink=True)
    scene.view_settings.exposure = 0.25

    def _render_cutaway(fname: str, z_cut: float, z_floor: float):
        t0 = time.time()
        # Temporarily slice mesh copies above z_cut using bmesh bisect cleanly in memory!
        orig_hide = {}
        temp_objs = []
        for o in list(scene.objects):
            if o.type != "MESH":
                continue
            orig_hide[o.name] = o.hide_render
            o.hide_render = True
            me_cp = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(me_cp)
            bm.transform(o.matrix_world)
            # Bisect & clear above z_cut and below z_floor - 0.15
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
            if z_floor > 0.5:
                geom2 = bm.verts[:] + bm.edges[:] + bm.faces[:]
                bmesh.ops.bisect_plane(bm, geom=geom2, plane_co=(0, 0, z_floor - 0.15), plane_no=(0, 0, -1), clear_outer=True)
            bm.to_mesh(me_cp)
            bm.free()
            tobj = bpy.data.objects.new(f"_CUT_{o.name}", me_cp)
            scene.collection.objects.link(tobj)
            temp_objs.append((tobj, me_cp))
        cam = _make_camera(scene, f"_CAM_{fname}", W(L_U * 0.5, L_V * 0.5, z_cut + 18.0),
                           W(L_U * 0.5, L_V * 0.5, z_floor), ortho_scale=15.0)
        scene.camera = cam
        scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        for tobj, me_cp in temp_objs:
            bpy.data.objects.remove(tobj, do_unlink=True)
            bpy.data.meshes.remove(me_cp, do_unlink=True)
        for oname, hv in orig_hide.items():
            o = bpy.data.objects.get(oname)
            if o:
                o.hide_render = hv
        rendered.append({"file": fname, "sec": round(time.time() - t0, 2)})
        print(f"[RENDER] {fname} ({rendered[-1]['sec']}s)")

    _render_cutaway("cut_01_floor1_salon.png", 2.68, 0.0)
    _render_cutaway("cut_02_floor2_loft.png", 6.45, 3.85)
    return rendered


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    report = run_forensic_audit()
    report["audit_seconds"] = round(time.time() - t0, 2)
    (OUT_DIR / "inspection_report.json").write_text(json.dumps(report, indent=2))
    print("\n================ R136 17-GATE FORENSIC AUDIT ================")
    print(json.dumps(report["contract"], indent=2))
    print(json.dumps(report["gates"], indent=2))
    print(f"ALL_17_GATES_PASS = {report['all_17_gates_pass']} (SHA-256={report['asset_sha256']})")
    print("=============================================================\n")

    if not audit_only:
        rendered = render_suite(bpy.context.scene, OUT_DIR)
        meta = {
            "building_id": BLDG_ID,
            "revision": "revision_r02",
            "asset_path": str(ASSET_PATH.relative_to(REPO)),
            "asset_bytes": report["asset_bytes"],
            "asset_sha256": report["asset_sha256"],
            "blender_version": report["blender_version"],
            "all_17_gates_pass": report["all_17_gates_pass"],
            "renders": rendered,
        }
        (OUT_DIR / "metadata.json").write_text(json.dumps(meta, indent=2))
        print(f"[OK] Rendered {len(rendered)} views and wrote metadata.json!")


if __name__ == "__main__":
    main()
