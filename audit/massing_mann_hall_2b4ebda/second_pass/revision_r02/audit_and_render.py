#!/usr/bin/env python3
"""Fresh-open forensic audit and 23-shot Cycles CPU render suite for
R156 Gerald D. and Edna E. Mann Hall (MANN, massing_mann_hall_2b4ebda) revision_r02.

Supports `AUDIT_ONLY=1` environment flag for rapid zero-gate verification before rendering.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path(__file__).resolve().parents[4]
ASSET_ID = "massing_mann_hall_2b4ebda"
BLEND_PATH = REPO / "modular/buildings" / f"{ASSET_ID}.blend"
REV_DIR = Path(__file__).resolve().parent
RENDER_DIR = REV_DIR / "renders"
REPORT_OUT = REV_DIR / "audit_report.json"
DEFAULT_META = REV_DIR / "metadata.json"

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
AUDIT_ONLY = "--audit-only" in ARGS or os.environ.get("AUDIT_ONLY", "0") == "1"
RENDER_ONLY = "--render-only" in ARGS
GROUP = ARGS[ARGS.index("--group") + 1] if "--group" in ARGS else "all"
if GROUP not in ("all", "exterior", "interior", "plans"):
    raise SystemExit("Unknown render group")
META_OUT = DEFAULT_META if GROUP == "all" else REV_DIR / f"metadata_{GROUP}.json"


def _tri_clip_area_2d(p1, p2):
    def clip(poly, a, b):
        out = []
        ex, ey = b[0] - a[0], b[1] - a[1]
        for i in range(len(poly)):
            c, d = poly[i], poly[(i + 1) % len(poly)]
            vc = ex * (c[1] - a[1]) - ey * (c[0] - a[0])
            vd = ex * (d[1] - a[1]) - ey * (d[0] - a[0])
            if vc >= -1e-9:
                out.append(c)
            if (vc >= -1e-9) != (vd >= -1e-9):
                t = vc / (vc - vd)
                out.append((c[0] + t * (d[0] - c[0]), c[1] + t * (d[1] - c[1])))
        return out
    def orient(t):
        a = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])
        return t if a >= 0 else [t[0], t[2], t[1]]
    poly = orient(p1)
    c2 = orient(p2)
    for k in range(3):
        poly = clip(poly, c2[k], c2[(k + 1) % 3])
        if len(poly) < 3:
            return 0.0
    area = 0.0
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        area += poly[i][0] * poly[j][1] - poly[j][0] * poly[i][1]
    return abs(area) * 0.5


def run_forensic_audit() -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]

    # 1. Exact Contract & Bounds
    top_colls = [c.name for c in scene.collection.children]
    roots = [o for o in bpy.data.objects if o.parent is None]
    root = roots[0] if roots else None
    gmin = [1e9, 1e9, 1e9]
    gmax = [-1e9, -1e9, -1e9]

    total_verts = total_polys = total_tris = 0
    non_manifold_edges = 0
    inverted_shells = 0
    smooth_gt65 = 0
    mirrored_img_uvs = 0
    total_shells = 0

    # Collect per-shell world verts & polys for TRUE surface-to-surface BVH BFS & SAT!
    shells = []  # list of dicts: {obj, sid, bmin, bmax, verts, tris, bvh}
    sat_tris = []  # (shell_gid, n, d, p0, p1, p2, ax, umin, umax, vmin, vmax, obj_name, mat_name)
    all_world_verts = []
    all_world_tris = []
    glass_tri_centers = []

    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.active

        total_verts += len(bm.verts)
        total_polys += len(bm.faces)
        for v in bm.verts:
            co = mw @ v.co
            for k in range(3):
                gmin[k] = min(gmin[k], co[k])
                gmax[k] = max(gmax[k], co[k])

        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
            elif len(e.link_faces) == 2 and e.link_faces[0].smooth and e.link_faces[1].smooth:
                ang = math.degrees(e.calc_face_angle(0.0))
                if ang > 65.0:
                    smooth_gt65 += 1

        # Connected shell extraction
        sid_map = [-1] * len(bm.faces)
        sc = 0
        for f0 in bm.faces:
            if sid_map[f0.index] != -1:
                continue
            comp = []
            q = deque([f0])
            sid_map[f0.index] = sc
            while q:
                fc = q.popleft()
                comp.append(fc)
                for e in fc.edges:
                    for nf in e.link_faces:
                        if sid_map[nf.index] == -1:
                            sid_map[nf.index] = sc
                            q.append(nf)
            gid = len(shells)
            s_verts = {}
            s_vlist = []
            s_tlist = []
            smin = [1e9, 1e9, 1e9]
            smax = [-1e9, -1e9, -1e9]
            is_closed = len(comp) >= 4 and all(len(e.link_faces) == 2 for fc in comp for e in fc.edges)
            for fc in comp:
                m_name = me.materials[fc.material_index].name if fc.material_index < len(me.materials) and me.materials[fc.material_index] else ""
                is_tex_img = m_name.startswith("Tex_") and "Carpet" not in m_name
                if is_tex_img and uv_layer is not None:
                    uvs = [lp[uv_layer].uv for lp in fc.loops]
                    uarea = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                    if uarea < -1e-6:
                        mirrored_img_uvs += 1
                f_world = []
                f_local_idx = []
                for v in fc.verts:
                    wco = mw @ v.co
                    f_world.append(wco)
                    if v.index not in s_verts:
                        s_verts[v.index] = len(s_vlist)
                        s_vlist.append(wco)
                        for k in range(3):
                            smin[k] = min(smin[k], wco[k])
                            smax[k] = max(smax[k], wco[k])
                    f_local_idx.append(s_verts[v.index])
                n = (f_world[1] - f_world[0]).cross(f_world[2] - f_world[0])
                if n.length > 1e-8:
                    n.normalize()
                    d = n.dot(f_world[0])
                    ax = 0 if (abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z)) else (1 if abs(n.y) >= abs(n.z) else 2)
                    c1, c2 = (1, 2) if ax == 0 else ((0, 2) if ax == 1 else (0, 1))
                else:
                    n = None
                for k in range(1, len(f_world) - 1):
                    total_tris += 1
                    s_tlist.append((f_local_idx[0], f_local_idx[k], f_local_idx[k + 1]))
                    base_vi = len(all_world_verts)
                    all_world_verts.extend([f_world[0], f_world[k], f_world[k + 1]])
                    all_world_tris.append((base_vi, base_vi + 1, base_vi + 2))
                    if n is not None:
                        p0, p1, p2 = f_world[0], f_world[k], f_world[k + 1]
                        a3 = (p1 - p0).cross(p2 - p0).length * 0.5
                        if a3 >= 9e-6:
                            us = (p0[c1], p1[c1], p2[c1])
                            vs2 = (p0[c2], p1[c2], p2[c2])
                            sat_tris.append((gid, n, d, p0, p1, p2, ax, min(us), max(us), min(vs2), max(vs2), obj.name, m_name))
                        if "Glass_Vision" in m_name and a3 > 0.12:
                            glass_tri_centers.append(((p0 + p1 + p2) / 3.0, n))
            if is_closed and s_vlist:
                ref = sum(s_vlist, Vector((0, 0, 0))) / len(s_vlist)
                vol6 = sum((s_vlist[a] - ref).dot((s_vlist[b] - ref).cross(s_vlist[c] - ref)) for a, b, c in s_tlist)
                if vol6 < -1e-7:
                    inverted_shells += 1
            bvh = BVHTree.FromPolygons(s_vlist, s_tlist) if s_tlist else None
            shells.append({"obj": obj.name, "gid": gid, "bmin": smin, "bmax": smax, "verts": s_vlist, "bvh": bvh})
            sc += 1
            total_shells += 1
        bm.free()

    # 2. TRUE PLANE-BUCKETED AABB-SWEEP 2D-CLIPPED SAT AT 4 mm & 6 mm (dot >= 0.994, area >= 0.09 cm^2)
    def run_sat(tol: float):
        buckets = defaultdict(list)
        for idx, t in enumerate(sat_tris):
            n = t[1]
            sign = 1.0 if (n.x > 1e-4 or (abs(n.x) <= 1e-4 and n.y > 1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z >= 0)) else -1.0
            cn = n * sign
            key = (int(round(cn.x * 16)), int(round(cn.y * 16)), int(round(cn.z * 16)))
            buckets[key].append((t[2] * sign, idx))
        same = opp = 0
        samples = []
        for items in buckets.values():
            if len(items) < 2:
                continue
            items.sort(key=lambda x: x[0])
            ds = [x[0] for x in items]
            for i, (di, ia) in enumerate(items):
                ta = sat_tris[ia]
                j = i + 1
                while j < len(items) and (ds[j] - di) <= tol:
                    tb = sat_tris[items[j][1]]
                    j += 1
                    if ta[0] == tb[0]:
                        continue
                    dn = ta[1].dot(tb[1])
                    if abs(dn) < 0.994:
                        continue
                    if ta[8] <= tb[7] + 1e-5 or tb[8] <= ta[7] + 1e-5:
                        continue
                    if ta[10] <= tb[9] + 1e-5 or tb[10] <= ta[9] + 1e-5:
                        continue
                    ax = ta[6]
                    c1, c2 = (1, 2) if ax == 0 else ((0, 2) if ax == 1 else (0, 1))
                    q1 = [(ta[3][c1], ta[3][c2]), (ta[4][c1], ta[4][c2]), (ta[5][c1], ta[5][c2])]
                    q2 = [(tb[3][c1], tb[3][c2]), (tb[4][c1], tb[4][c2]), (tb[5][c1], tb[5][c2])]
                    a2 = _tri_clip_area_2d(q1, q2) / max(0.2, abs(ta[1][ax]))
                    if a2 >= 9e-6:
                        if dn > 0:
                            same += 1
                        else:
                            opp += 1
                        if len(samples) < 10:
                            center = (ta[3] + ta[4] + ta[5]) / 3
                            samples.append(f"{ta[11]}({ta[12]}) vs {tb[11]}({tb[12]}) "
                                           f"a={a2*1e4:.2f}cm2 d={abs(ds[j-1]-di)*1e3:.2f}mm "
                                           f"xy=({center.x:.3f},{center.y:.3f}) z={center.z:.3f}")
        return {"total": same + opp, "same": same, "opp": opp, "samples": samples}

    sat_4mm = run_sat(0.004)
    sat_6mm = run_sat(0.006)

    # 3. TRUE SYMMETRIC SURFACE-TO-SURFACE BVH BFS FLOATING AT 18 mm & 25 mm FROM Z <= 0.12 m!
    def run_bvh_bfs(tol: float):
        # Spatial grid by AABB for fast candidate shell pairs
        cell = 1.5
        grid = defaultdict(list)
        for s in shells:
            ix0, ix1 = int(math.floor((s["bmin"][0] - tol) / cell)), int(math.floor((s["bmax"][0] + tol) / cell))
            iy0, iy1 = int(math.floor((s["bmin"][1] - tol) / cell)), int(math.floor((s["bmax"][1] + tol) / cell))
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    grid[(ix, iy)].append(s["gid"])

        def shells_touch(sa, sb) -> bool:
            for k in range(3):
                if sa["bmax"][k] + tol < sb["bmin"][k] or sb["bmax"][k] + tol < sa["bmin"][k]:
                    return False
            if sa["bvh"] is None or sb["bvh"] is None:
                return False
            if sa["bvh"].overlap(sb["bvh"]):
                return True
            for p in sa["verts"]:
                if sb["bvh"].find_nearest(p, tol)[0] is not None:
                    return True
            for p in sb["verts"]:
                if sa["bvh"].find_nearest(p, tol)[0] is not None:
                    return True
            return False

        grounded = [s["bmin"][2] <= 0.12 for s in shells]
        q = deque([s["gid"] for s in shells if grounded[s["gid"]]])
        while q:
            u = q.popleft()
            su = shells[u]
            ix0, ix1 = int(math.floor((su["bmin"][0] - tol) / cell)), int(math.floor((su["bmax"][0] + tol) / cell))
            iy0, iy1 = int(math.floor((su["bmin"][1] - tol) / cell)), int(math.floor((su["bmax"][1] + tol) / cell))
            seen = set()
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    for v in grid[(ix, iy)]:
                        if grounded[v] or v in seen:
                            continue
                        seen.add(v)
                        if shells_touch(su, shells[v]):
                            grounded[v] = True
                            q.append(v)
        floats = [s for s in shells if not grounded[s["gid"]]]
        return {
            "floating_count": len(floats),
            "total_shells": len(shells),
            "samples": [f"{s['obj']} z=[{s['bmin'][2]:.2f},{s['bmax'][2]:.2f}] xy=({0.5*(s['bmin'][0]+s['bmax'][0]):.2f},{0.5*(s['bmin'][1]+s['bmax'][1]):.2f})" for s in floats[:12]]
        }

    bfs_18mm = run_bvh_bfs(0.018)
    bfs_25mm = run_bvh_bfs(0.025)

    # 4. RAYCAST GATES: INDOOR SKY LEAKS & STAIR HEADROOM (>= 2.40 m)
    scene_bvh = BVHTree.FromPolygons(all_world_verts, all_world_tris)
    sky_probes = [
        ("Rotunda_Center", (-764.48, -473.48, 2.0)),
        ("NW_Atrium", (-773.5, -464.0, 2.0)),
        ("F2_Bridge", (-769.8, -474.0, 5.8)),
        ("MANN_160", (-765.8, -479.0, 2.0)),
        ("Lab_153", (-752.5, -465.0, 2.0)),
        ("Lab_154", (-752.5, -479.8, 2.0)),
        ("Lab_166", (-752.5, -495.0, 2.0)),
        ("South_Commons", (-758.5, -512.0, 2.0)),
        ("F1_Mens", (-763.8, -490.6, 2.0)),
        ("F2_PARI_225", (-755.4, -480.5, 5.8)),
        ("F2_SW_Studio", (-767.5, -500.0, 5.8)),
        ("SW_Stairwell", (-771.6, -504.2, 5.8)),
    ]
    sky_leaks = []
    for nm, pt in sky_probes:
        loc, _, _, _ = scene_bvh.ray_cast(Vector(pt), Vector((0.0, 0.0, 1.0)), 30.0)
        if loc is None:
            sky_leaks.append(nm)

    # Stair headroom rays straight up (+Z) from treads on BOTH NW Atrium Stair AND SW W6 Stairwell!
    stair_headroom_min = 99.0
    stair_probes = [
        ("NW_Fl1_low", (-777.38, -471.0, 0.55)),
        ("NW_Fl1_mid", (-777.38, -469.6, 1.66)),
        ("NW_Landing", (-777.38, -466.5, 2.42)),
        ("NW_Fl2_mid", (-774.90, -466.1, 3.55)),
        ("SW_Fl1_mid", (-771.30, -505.05, 1.35)),
        ("SW_Landing", (-772.90, -504.20, 2.42)),
        ("SW_Fl2_mid", (-771.00, -503.35, 3.55)),
    ]
    stair_headrooms = {}
    for nm, pt in stair_probes:
        loc, _, _, dist = scene_bvh.ray_cast(Vector(pt), Vector((0.0, 0.0, 1.0)), 20.0)
        hr = round(dist, 3) if loc is not None else 20.0
        stair_headrooms[nm] = hr
        stair_headroom_min = min(stair_headroom_min, hr)

    # 5. MATERIAL, IMAGE & LIGHT AUDITS
    flat_2node = []
    wave_wood = []
    obj_brick = []
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            flat_2node.append(mat.name)
            continue
        nodes = list(mat.node_tree.nodes)
        if len(nodes) <= 2:
            flat_2node.append(mat.name)
        for nd in nodes:
            if nd.type == "TEX_WAVE" and any(w in mat.name.lower() for w in ("wood", "cherry", "walnut", "maple", "oak")):
                wave_wood.append(mat.name)
            if nd.type == "TEX_BRICK":
                vec_in = nd.inputs.get("Vector")
                if vec_in and vec_in.links and vec_in.links[0].from_socket.name == "Object":
                    obj_brick.append(mat.name)

    non_portable_imgs = []
    unpacked_imgs = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if not img.packed_file:
            unpacked_imgs.append(img.name)
        source_paths = [img.filepath, *(pf.filepath for pf in img.packed_files)]
        if any(not path.replace("\\", "/").startswith("//textures/") for path in source_paths):
            non_portable_imgs.append(f"{img.name}:{img.filepath}")

    visible_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy]
    sha256 = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()

    report = {
        "asset_id": ASSET_ID,
        "blend_bytes": BLEND_PATH.stat().st_size,
        "sha256": sha256,
        "scene_name": scene.name,
        "top_collections": top_colls,
        "root_name": root.name if root else None,
        "unparented_count": len(roots) - 1,
        "bounds_min": [round(x, 4) for x in gmin],
        "bounds_max": [round(x, 4) for x in gmax],
        "mesh_count": len(mesh_objs),
        "light_count": len(light_objs),
        "total_verts": total_verts,
        "total_polys": total_polys,
        "total_tris": total_tris,
        "total_shells": total_shells,
        "materials_count": len(bpy.data.materials),
        "images_count": len([i for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node")]),
        "sat_4mm": sat_4mm,
        "sat_6mm": sat_6mm,
        "bfs_18mm": bfs_18mm,
        "bfs_25mm": bfs_25mm,
        "non_manifold_edges": non_manifold_edges,
        "inverted_shells": inverted_shells,
        "smooth_gt65": smooth_gt65,
        "mirrored_img_uvs": mirrored_img_uvs,
        "sky_leaks": sky_leaks,
        "stair_headrooms": stair_headrooms,
        "stair_headroom_min": stair_headroom_min,
        "flat_2node_materials": flat_2node,
        "wave_wood_shaders": wave_wood,
        "obj_coord_tex_brick": obj_brick,
        "unpacked_images": unpacked_imgs,
        "non_portable_images": non_portable_imgs,
        "camera_visible_lights": visible_lights,
    }
    report["ALL_GATES_PASS"] = (
        scene.name == f"Building_{ASSET_ID}"
        and top_colls == [f"Asset_{ASSET_ID}"]
        and root is not None and root.name == f"AssetRoot_{ASSET_ID}"
        and report["unparented_count"] == 0
        and gmin[2] >= -1e-4
        and sat_4mm["total"] == 0 and sat_6mm["total"] == 0
        and bfs_18mm["floating_count"] == 0 and bfs_25mm["floating_count"] == 0
        and non_manifold_edges == 0 and inverted_shells == 0
        and mirrored_img_uvs == 0 and len(sky_leaks) == 0
        and stair_headroom_min >= 2.40
        and len(flat_2node) == 0 and len(wave_wood) == 0 and len(obj_brick) == 0
        and len(unpacked_imgs) == 0 and len(non_portable_imgs) == 0
        and len(visible_lights) == 0
    )
    REV_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report


def setup_cycles_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 10
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0
    scene.render.resolution_x = 850
    scene.render.resolution_y = 525
    scene.render.image_settings.file_format = "PNG"

    # Bright clear Indiana sun + sky (Nishita MULTIPLE_SCATTERING!)
    w = bpy.data.worlds.new("Mann_Render_World")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(142.0)  # sunlit SE/E/S hero sun!
    sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 0.8
    bg.inputs["Strength"].default_value = 0.14
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    # Subtle neutral campus ground plane for exterior reflections & shadow grounding
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=140.0)
    me = bpy.data.meshes.new("_RenderGround")
    bm.to_mesh(me); bm.free()
    gm = bpy.data.materials.new("_RenderGroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.30, 0.25, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    go = bpy.data.objects.new("_RenderGround", me)
    go.location = (-763.0, -488.0, -0.015)
    scene.collection.objects.link(go)
    return sky


def render_suite(report: dict):
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    sky = setup_cycles_render(scene)

    cam_data = bpy.data.cameras.new("RenderCam")
    cam_obj = bpy.data.objects.new("RenderCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def look_at(loc, target, lens=28.0, sun_rot=142.0, exposure=0.0, ortho_scale=None):
        cam_obj.location = Vector(loc)
        d = Vector(target) - Vector(loc)
        cam_obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        if ortho_scale is not None:
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = ortho_scale
        else:
            cam_data.type = "PERSP"
            cam_data.lens = lens
        cam_data.clip_start = 0.08
        cam_data.clip_end = 500.0
        sky.sun_rotation = math.radians(sun_rot)
        scene.view_settings.exposure = exposure

    # 8 Exterior shots (matching P01..P04, A01, South, SW, Nadir!) + 12 Interior shots (matching P05..P08 & all rooms!)
    shots = [
        # --- EXTERIORS ---
        ("ext_01_ne_hero_p01",        (-714.0, -432.0, 9.0),   (-761.0, -480.0, 6.2), 34.0, 125.0, -0.35, None),
        ("ext_02_west_nw_p02",        (-814.0, -468.0, 6.5),   (-769.0, -486.0, 7.2), 30.0, 225.0, -0.35, None),
        ("ext_03_sw_step_p03",        (-808.0, -536.0, 5.5),   (-768.0, -498.0, 6.2), 32.0, 210.0, -0.35, None),
        ("ext_04_north_canopy_p04",   (-784.0, -435.0, 4.8),   (-767.0, -461.0, 5.6), 30.0, 130.0, 0.20, None),
        ("ext_05_se_aerial_a01",      (-706.0, -545.0, 34.0),  (-762.0, -486.0, 5.5), 35.0, 145.0, -0.35, None),
        ("ext_06_south_pavilion",     (-758.0, -546.0, 4.2),   (-760.0, -514.0, 3.6), 28.0, 165.0, -0.25, None),
        ("ext_07_east_courtyards",    (-718.0, -494.0, 7.5),   (-752.0, -488.0, 5.8), 30.0, 135.0, -0.30, None),
        ("ext_08_nadir_roof_ortho",   (-763.0, -488.0, 85.0),  (-763.0, -488.0, 0.0), 35.0, 145.0, -0.30, 112.0),
        # --- INTERIORS (P05..P08 + ALL WALKABLE ZONES!) ---
        ("int_01_rotunda_drum_p05",   (-766.4, -475.8, 1.75),  (-761.2, -472.6, 8.8), 18.0, 140.0, 1.25, None),
        ("int_02_nw_stair_p06",       (-771.2, -469.5, 1.80),  (-776.6, -466.5, 3.3), 22.0, 210.0, 1.05, None),
        ("int_03_f2_bridge_p07",      (-770.2, -480.8, 6.20),  (-767.6, -468.5, 6.6), 20.0, 180.0, 1.05, None),
        ("int_04_elev_cherry_pod_p08",(-762.2, -469.2, 1.72),  (-765.8, -476.8, 1.9), 22.0, 140.0, 1.25, None),
        ("int_05_nw_reception_plaque",(-773.8, -460.8, 1.72),  (-766.5, -463.2, 1.4), 24.0, 140.0, 1.15, None),
        ("int_06_mann160_conference", (-762.9, -478.9, 1.75),  (-766.8, -480.6, 1.25),22.0, 140.0, 1.25, None),
        ("int_07_lab154_hypersonics", (-756.8, -483.8, 1.75),  (-750.5, -478.8, 1.3), 22.0, 130.0, 1.15, None),
        ("int_08_south_seminar_break",(-764.8, -514.8, 1.75),  (-755.2, -506.0, 1.4), 22.0, 155.0, 1.05, None),
        ("int_09_f1_mens_restroom",   (-766.9, -490.2, 1.65),  (-761.8, -491.4, 1.2), 20.0, 140.0, 1.20, None),
        ("int_10_f2_pari_boardroom",  (-752.4, -476.2, 6.25),  (-756.0, -482.5, 5.8), 22.0, 140.0, 1.15, None),
        ("int_11_f2_sw_clerestory",   (-761.5, -509.8, 6.25),  (-769.2, -499.5, 6.4), 20.0, 195.0, 1.05, None),
        ("int_12_f2_rotunda_lookdown",(-768.2, -471.5, 6.35),  (-762.5, -474.8, 2.2), 20.0, 140.0, 1.15, None),
    ]

    shots.insert(8, ("int_00_f2_elevator_landing", (-760.83, -476.78, 6.12),
                       (-759.82, -473.25, 5.82), 17.0, 142.0, 0.35, None))
    meta_shots = []
    t0 = time.time()
    for nm, loc, tgt, lens, srot, exp, osc in shots:
        if GROUP == "plans" or GROUP == "exterior" and not nm.startswith("ext_") or GROUP == "interior" and not nm.startswith("int_"):
            continue
        scene.render.resolution_y = 850 if nm == "ext_08_nadir_roof_ortho" else 525
        look_at(loc, tgt, lens=lens, sun_rot=srot, exposure=exp, ortho_scale=osc)
        out_p = RENDER_DIR / f"{nm}.png"
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        meta_shots.append({"name": nm, "file": f"renders/{nm}.png", "location": list(loc), "target": list(tgt)})

    # 2 Architectural Floorplan Cutaways (Floor 1 @ Z=2.95 m, Floor 2 @ Z=7.35 m) using temporary clip planes!
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("_")]
    cuts = (("cut_01_floor1", 2.95), ("cut_02_floor2", 7.35)) if GROUP in ("all", "plans") else ()
    for cname, z_cut in cuts:
        # Hide faces above z_cut cleanly on copies or via boolean-free face visibility on a fresh open!
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
        sc2 = bpy.context.scene
        setup_cycles_render(sc2)
        sc2.render.resolution_y = 850
        for obj in list(bpy.data.objects):
            if obj.type == "MESH" and not obj.name.startswith("_"):
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                del_f = [f for f in bm.faces if (obj.matrix_world @ f.calc_center_median()).z > z_cut]
                if del_f:
                    bmesh.ops.delete(bm, geom=del_f, context="FACES")
                    bm.to_mesh(obj.data)
                    obj.data.update()
                bm.free()
        cd = bpy.data.cameras.new("CutCam")
        co = bpy.data.objects.new("CutCam", cd)
        sc2.collection.objects.link(co)
        sc2.camera = co
        co.location = Vector((-763.0, -488.0, 72.0))
        co.rotation_euler = (0.0, 0.0, 0.0)
        cd.type = "ORTHO"
        cd.ortho_scale = 112.0
        sc2.view_settings.exposure = 0.45
        out_p = RENDER_DIR / f"{cname}.png"
        sc2.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        meta_shots.append({"name": cname, "file": f"renders/{cname}.png", "z_cut": z_cut})

    meta = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "blend_sha256": report["sha256"],
        "render_group": GROUP,
        "render_count": len(meta_shots),
        "elapsed_sec": round(time.time() - t0, 1),
        "shots": meta_shots,
    }
    META_OUT.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"[RENDERS-DONE] {len(meta_shots)} fresh Cycles CPU PNGs rendered in {meta['elapsed_sec']}s!")


if __name__ == "__main__":
    if RENDER_ONLY:
        rep = json.loads(REPORT_OUT.read_text(encoding="utf-8"))
        digest = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
        if digest != rep["sha256"]:
            raise SystemExit("The saved asset differs from the audit report")
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    else:
        rep = run_forensic_audit()
    if not AUDIT_ONLY:
        if not rep["ALL_GATES_PASS"]:
            raise SystemExit("Forensics gate failed")
        render_suite(rep)
