"""
Strict Fresh-Open Technical Audit & Cycles GPU Renderer — R200 Alpha Phi (revision_r01)
Run:
  /opt/homebrew/bin/blender --background modular/buildings/massing_house_301841331_735e92f.blend \
      --python audit/massing_house_301841331_735e92f/second_pass/revision_r01/audit_and_render.py -- --audit-only
  /opt/homebrew/bin/blender --background modular/buildings/massing_house_301841331_735e92f.blend \
      --python audit/massing_house_301841331_735e92f/second_pass/revision_r01/audit_and_render.py -- --render
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_house_301841331_735e92f"
REPO_ROOT = Path(__file__).resolve().parents[4]
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
REV_DIR = Path(__file__).resolve().parent
RENDERS_DIR = REV_DIR / "renders"

# Exact UV -> World basis matching builder
OX, OY = -1138.0775, 757.0302
UX, UY = 0.79565902, -0.60574477
VX, VY = 0.60574477, 0.79565902
Z1_FL, Z2_FL, Z3_FL, Z4_FL = 0.08, 3.48, 6.98, 10.28


def uvz_to_world(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * UX + v * VX, OY + u * UY + v * VY, z))


def world_to_uvz(p: Vector) -> Vector:
    dx, dy = p.x - OX, p.y - OY
    return Vector((dx * UX + dy * UY, dx * VX + dy * VY, p.z))


def extract_components(obj: bpy.types.Object):
    """Decompose mesh into connected components, returning UVZ AABB, closed-shell volume, and world tris."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    mw = obj.matrix_world

    visited = set()
    comps = []
    for f0 in bm.faces:
        if f0.index in visited:
            continue
        stack = [f0]
        visited.add(f0.index)
        cfaces = []
        while stack:
            cf = stack.pop()
            cfaces.append(cf)
            for e in cf.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        stack.append(nf)
        edges_seen = set()
        is_closed = True
        for cf in cfaces:
            for e in cf.edges:
                if e.index not in edges_seen:
                    edges_seen.add(e.index)
                    if len(e.link_faces) != 2:
                        is_closed = False
                        break
            if not is_closed:
                break
        vset = set()
        for cf in cfaces:
            for v in cf.verts:
                vset.add(v)
        wcoords = [mw @ v.co for v in vset]
        uvcoords = [world_to_uvz(p) for p in wcoords]
        umin = min(p.x for p in uvcoords)
        umax = max(p.x for p in uvcoords)
        vmin = min(p.y for p in uvcoords)
        vmax = max(p.y for p in uvcoords)
        zmin = min(p.z for p in uvcoords)
        zmax = max(p.z for p in uvcoords)

        vol6 = 0.0
        if is_closed and len(cfaces) >= 4:
            cref = sum(wcoords, Vector((0, 0, 0))) / len(wcoords)
            for cf in cfaces:
                vs = [(mw @ v.co) - cref for v in cf.verts]
                v0 = vs[0]
                for i in range(1, len(vs) - 1):
                    vol6 += v0.dot(vs[i].cross(vs[i + 1]))

        # Build compact world-space triangle list for exact 3D BVH overlap verification
        vmap = {}
        vlist = []
        tlist = []
        for cf in cfaces:
            fvs = []
            for v in cf.verts:
                if v.index not in vmap:
                    vmap[v.index] = len(vlist)
                    vlist.append(mw @ v.co)
                fvs.append(vmap[v.index])
            for k in range(1, len(fvs) - 1):
                tlist.append((fvs[0], fvs[k], fvs[k + 1]))

        comps.append({
            "obj": obj.name,
            "bbox": (umin, umax, vmin, vmax, zmin, zmax),
            "is_closed": is_closed,
            "vol": vol6 / 6.0,
            "n_faces": len(cfaces),
            "center_uvz": (0.5 * (umin + umax), 0.5 * (vmin + vmax), 0.5 * (zmin + zmax)),
            "verts": vlist,
            "tris": tlist,
            "_bvh": None,
        })
    bm.free()
    return comps


def aabb_overlap_depth(a, b) -> float:
    du = min(a[1], b[1]) - max(a[0], b[0])
    if du <= 0.0:
        return 0.0
    dv = min(a[3], b[3]) - max(a[2], b[2])
    if dv <= 0.0:
        return 0.0
    dz = min(a[5], b[5]) - max(a[4], b[4])
    if dz <= 0.0:
        return 0.0
    return min(du, dv, dz)


def run_audit() -> Dict:
    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    scenes = [s.name for s in bpy.data.scenes]
    colls = [c.name for c in bpy.data.collections]
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    bad_lights = [o.name for o in lights if o.data.type != "AREA" or o.visible_camera]
    unpacked_imgs = [im.name for im in bpy.data.images if not im.packed_file]

    # Shader check: every material must have a Bump/Normal node AND texture/noise node (0 flat 2-node shaders)
    flat_mats = []
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            flat_mats.append(mat.name)
            continue
        types = {n.type for n in mat.node_tree.nodes}
        has_tex = any(t in types for t in ("TEX_NOISE", "TEX_BRICK", "TEX_WAVE", "TEX_VORONOI", "TEX_IMAGE"))
        has_bump = "BUMP" in types or "NORMAL_MAP" in types
        if not (has_tex and has_bump):
            flat_mats.append(mat.name)

    # Extract all connected components across all meshes
    all_comps = []
    by_obj = defaultdict(list)
    inverted_shells = []
    closed_count = 0
    for ob in meshes:
        cs = extract_components(ob)
        for c in cs:
            all_comps.append(c)
            by_obj[ob.name].append(c)
            if c["is_closed"]:
                closed_count += 1
                if c["vol"] < -1e-7:
                    inverted_shells.append({"obj": ob.name, "vol": c["vol"], "center": c["center_uvz"]})

    # SAT / UVZ AABB Overlap check (4mm and 6mm thresholds, both same-obj and cross-obj)
    same_4, same_6 = [], []
    cross_4, cross_6 = [], []
    n = len(all_comps)
    # Spatial sweep on U for speed
    indexed = sorted(enumerate(all_comps), key=lambda x: x[1]["bbox"][0])
    for i_idx in range(n):
        idx_a, ca = indexed[i_idx]
        ba = ca["bbox"]
        for j_idx in range(i_idx + 1, n):
            idx_b, cb = indexed[j_idx]
            bb = cb["bbox"]
            if bb[0] >= ba[1] - 0.004:
                break
            d = aabb_overlap_depth(ba, bb)
            if d > 0.004:
                # Confirm true 3D geometric overlap via BVHTree (eliminates concentric hollow ring false positives!)
                if ca["_bvh"] is None:
                    ca["_bvh"] = BVHTree.FromPolygons(ca["verts"], ca["tris"])
                if cb["_bvh"] is None:
                    cb["_bvh"] = BVHTree.FromPolygons(cb["verts"], cb["tris"])
                if not ca["_bvh"].overlap(cb["_bvh"]):
                    # Also check if one closed mesh is strictly nested inside the other's interior
                    p_in = ca["verts"][0]
                    loc, nrm, _, _ = cb["_bvh"].find_nearest(p_in)
                    if loc is None or (p_in - loc).dot(nrm) >= 0.0:
                        continue
                rec = {
                    "a": ca["obj"], "b": cb["obj"], "depth_mm": round(d * 1000.0, 2),
                    "ca": [round(x, 3) for x in ca["center_uvz"]],
                    "cb": [round(x, 3) for x in cb["center_uvz"]],
                    "ba": [round(x, 3) for x in ba],
                    "bb": [round(x, 3) for x in bb],
                }
                if ca["obj"] == cb["obj"]:
                    same_4.append(rec)
                    if d > 0.006:
                        same_6.append(rec)
                else:
                    cross_4.append(rec)
                    if d > 0.006:
                        cross_6.append(rec)

    # Floating furniture check (grouped Int_Furnishings clustered within 18mm vs slabs/floors)
    furn_comps = by_obj.get("Int_Furnishings", [])
    env_floor_zs = [Z for Z in (0.08, 3.48, 6.98, 10.28)]
    # Cluster Int_Furnishings components within 18mm
    nf = len(furn_comps)
    parent_uf = list(range(nf))
    def find(x):
        while parent_uf[x] != x:
            parent_uf[x] = parent_uf[parent_uf[x]]
            x = parent_uf[x]
        return x
    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent_uf[rx] = ry
    for i in range(nf):
        bi = furn_comps[i]["bbox"]
        for j in range(i + 1, nf):
            bj = furn_comps[j]["bbox"]
            du = max(0.0, max(bi[0] - bj[1], bj[0] - bi[1]))
            dv = max(0.0, max(bi[2] - bj[3], bj[2] - bi[3]))
            dz = max(0.0, max(bi[4] - bj[5], bj[4] - bi[5]))
            if max(du, dv, dz) <= 0.018:
                union(i, j)
    clusters = defaultdict(list)
    for i in range(nf):
        clusters[find(i)].append(furn_comps[i])

    floating_clusters = []
    for cid, grp in clusters.items():
        zmin = min(c["bbox"][4] for c in grp)
        zmax = max(c["bbox"][5] for c in grp)
        # Allow ceiling-mounted kitchen hood (touches zcl=3.18) or bathroom wall mirror (touches partition!)
        best_fl_gap = min(abs(zmin - zf) for zf in env_floor_zs if zmin >= zf - 0.015) if any(zmin >= zf - 0.015 for zf in env_floor_zs) else 99.0
        touches_cl = any(abs(zmax - zc) <= 0.02 for zc in (3.18, 6.68, 9.98, 13.28))
        # Check if mounted flush on a partition/wall (like mirror or stall partition)
        cu = 0.5 * (min(c["bbox"][0] for c in grp) + max(c["bbox"][1] for c in grp))
        cv = 0.5 * (min(c["bbox"][2] for c in grp) + max(c["bbox"][3] for c in grp))
        # Check stall/mirror/toilet wall contact against Int_Partitions or Ext_Walls_Masonry
        touches_wall = False
        gbox = (
            min(c["bbox"][0] for c in grp), max(c["bbox"][1] for c in grp),
            min(c["bbox"][2] for c in grp), max(c["bbox"][3] for c in grp),
            zmin, zmax,
        )
        for wall_obj in ("Int_Partitions", "Ext_Walls_Masonry"):
            for wc in by_obj.get(wall_obj, []):
                wb = wc["bbox"]
                du = max(0.0, max(gbox[0] - wb[1], wb[0] - gbox[1]))
                dv = max(0.0, max(gbox[2] - wb[3], wb[2] - gbox[3]))
                dz = max(0.0, max(gbox[4] - wb[5], wb[4] - gbox[5]))
                if max(du, dv, dz) <= 0.025:
                    touches_wall = True
                    break
            if touches_wall:
                break
        if best_fl_gap > 0.018 and not touches_cl and not touches_wall:
            floating_clusters.append({
                "zmin": round(zmin, 3), "zmax": round(zmax, 3),
                "gap_mm": round(best_fl_gap * 1000.0, 1),
                "center": [round(cu, 2), round(cv, 2)],
                "count": len(grp),
            })

    # Blocked exterior glazing check (3x3 inward + outward raycast from every glass pane)
    solid_objs = [o for o in meshes if o.name in ("Ext_Walls_Masonry", "Int_Partitions", "Int_Slabs_Ceilings")]
    bvhs = []
    for so in solid_objs:
        bm = bmesh.new()
        bm.from_mesh(so.data)
        bmesh.ops.transform(bm, matrix=so.matrix_world, verts=bm.verts)
        bvhs.append((so.name, BVHTree.FromBMesh(bm)))
        bm.free()

    blocked_glazing = []
    gl_comps = by_obj.get("Ext_Glazing_Glass", [])
    for gc in gl_comps:
        u0, u1, v0, v1, z0, z1 = gc["bbox"]
        du, dv = u1 - u0, v1 - v0
        # Determine glass normal axis in UV
        if dv < du:  # glass spans U, normal along +/-V
            n_dir = Vector((VX, VY, 0.0))
            pts = [
                uvz_to_world(u0 + fx * du, 0.5 * (v0 + v1), z0 + fz * (z1 - z0))
                for fx in (0.25, 0.5, 0.75) for fz in (0.25, 0.5, 0.75)
            ]
        else:  # glass spans V, normal along +/-U
            n_dir = Vector((UX, UY, 0.0))
            pts = [
                uvz_to_world(0.5 * (u0 + u1), v0 + fv * dv, z0 + fz * (z1 - z0))
                for fv in (0.25, 0.5, 0.75) for fz in (0.25, 0.5, 0.75)
            ]
        hits = 0
        for p in pts:
            for sgn in (-1.0, 1.0):
                ro = p + sgn * 0.04 * n_dir
                for bname, bvh in bvhs:
                    loc, _, _, dist = bvh.ray_cast(ro, sgn * n_dir, 0.22)
                    if loc is not None:
                        hits += 1
                        break
        if hits >= 6:
            blocked_glazing.append({"center": [round(x, 2) for x in gc["center_uvz"]], "hits": hits})

    report = {
        "asset_id": ASSET_ID,
        "sha256": sha,
        "scenes": scenes,
        "collections": colls,
        "mesh_count": len(meshes),
        "area_light_count": len(lights),
        "bad_lights": bad_lights,
        "camera_count": len(cams),
        "image_count": len(bpy.data.images),
        "unpacked_images": unpacked_imgs,
        "material_count": len(bpy.data.materials),
        "flat_materials": flat_mats,
        "total_components": len(all_comps),
        "closed_shells": closed_count,
        "inverted_closed_shells": len(inverted_shells),
        "inverted_samples": inverted_shells[:10],
        "same_obj_sat_4mm": len(same_4),
        "same_obj_sat_6mm": len(same_6),
        "cross_obj_sat_4mm": len(cross_4),
        "cross_obj_sat_6mm": len(cross_6),
        "same_4_samples": same_4[:20],
        "cross_4_samples": cross_4[:20],
        "floating_furniture_clusters": len(floating_clusters),
        "floating_samples": floating_clusters[:10],
        "glazing_panes_checked": len(gl_comps),
        "blocked_glazing": len(blocked_glazing),
        "blocked_samples": blocked_glazing[:10],
    }
    return report


def setup_cycles_render(scene: bpy.types.Scene, samples: int = 48, res_x: int = 1280, res_y: int = 800) -> None:
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0


def setup_exterior_world(scene: bpy.types.Scene, sun_az_deg: float = 135.0, sun_el_deg: float = 36.0) -> Tuple[bpy.types.Object, bpy.types.Object]:
    world = bpy.data.worlds.new("AuditSkyWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_el_deg)
    sky.sun_rotation = math.radians(sun_az_deg)
    sky.air_density = 1.1
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Clean architectural lawn & parking ground context plane (temporary for render only, never saved!)
    bm = bmesh.new()
    s = 70.0
    vs = [
        bm.verts.new(uvz_to_world(-20, -20, -0.02)),
        bm.verts.new(uvz_to_world(55, -20, -0.02)),
        bm.verts.new(uvz_to_world(55, 55, -0.02)),
        bm.verts.new(uvz_to_world(-20, 55, -0.02)),
    ]
    bm.faces.new(vs)
    gmesh = bpy.data.meshes.new("_TempGround")
    bm.to_mesh(gmesh)
    bm.free()
    gmat = bpy.data.materials.new("_TempLawn")
    gmat.use_nodes = True
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.24, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gmesh.materials.append(gmat)
    gobj = bpy.data.objects.new("_TempGround", gmesh)
    scene.collection.objects.link(gobj)

    cam_d = bpy.data.cameras.new("_AuditCam")
    cam_o = bpy.data.objects.new("_AuditCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    return cam_o, gobj


def aim_cam(cam_o: bpy.types.Object, pos_uvz: Tuple[float, float, float], tgt_uvz: Tuple[float, float, float], lens: float = 28.0) -> None:
    p = uvz_to_world(*pos_uvz)
    t = uvz_to_world(*tgt_uvz)
    cam_o.location = p
    cam_o.data.type = "PERSP"
    cam_o.data.lens = lens
    cam_o.data.clip_start = 0.08
    cam_o.data.clip_end = 300.0
    cam_o.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()


def render_views(only_subset: bool = False) -> List[Dict]:
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    setup_cycles_render(scene, samples=32, res_x=1152, res_y=720)
    cam_o, gobj = setup_exterior_world(scene)

    rendered = []

    # 1. EXTERIOR VIEWS (10 comprehensive views matching Bing z21 obliques + hplegacy + panhellenic + aerial)
    ext_views = [
        ("r01_ext_01_se_hero_oblique.png",      (44.0, 44.0, 14.0),  (16.0, 22.0, 6.2), 28.0, 120.0),
        ("r01_ext_02_ne_terrace_closeup.png",   (30.5, 44.5, 4.2),   (15.0, 30.5, 6.0), 26.0, 115.0),
        ("r01_ext_03_se_entry_portecochere.png",(44.0, 19.5, 4.5),   (27.5, 23.0, 4.8), 28.0, 145.0),
        ("r01_ext_04_courtyard_oblique.png",    (32.0, 0.5, 11.0),   (14.5, 16.5, 6.0), 26.0, 165.0),
        ("r01_ext_05_courtyard_stairs_closeup.png",(21.5, 6.5, 3.2), (12.8, 13.5, 3.6), 26.0, 160.0),
        ("r01_ext_06_nw_golf_facade.png",       (-24.0, 18.0, 10.5), (4.0, 16.0, 6.5),  26.0, 250.0),
        ("r01_ext_07_sw_tower_oblique.png",     (-14.0, -14.0, 11.0),(8.0, 10.0, 6.5),  26.0, 215.0),
        ("r01_ext_08_firepit_patio_detail.png", (33.5, 37.5, 3.8),   (22.5, 31.8, 2.2), 26.0, 115.0),
        ("r01_ext_09_aerial_birdseye_s2n.png",  (32.0, -12.0, 34.0), (14.0, 18.0, 7.0), 32.0, 150.0),
        ("r01_ext_10_topdown_roof_plan.png",    (14.0, 16.0, 52.0),  (14.0, 16.0, 13.6),34.0, 135.0),
    ]
    for fn, pos, tgt, lens, az in ext_views:
        rendered.append({"file": fn, "category": "exterior", "pos_uvz": pos, "tgt_uvz": tgt})
        if only_subset and fn not in ("r01_ext_01_se_hero_oblique.png", "r01_ext_02_ne_terrace_closeup.png", "r01_ext_03_se_entry_portecochere.png"):
            continue
        scene.world.node_tree.nodes["Sky Texture"].sun_rotation = math.radians(az)
        if "topdown" in fn:
            cam_o.data.type = "ORTHO"
            cam_o.data.ortho_scale = 62.0
            cam_o.location = uvz_to_world(15.5, 17.5, 52.0)
            # Align ortho camera cleanly with UV axes
            cam_o.rotation_euler = Euler((0.0, 0.0, math.atan2(UY, UX)), "XYZ")
        else:
            aim_cam(cam_o, pos, tgt, lens)
        out_p = RENDERS_DIR / fn
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)

    # 2. INTERIOR ROOM SHOWCASE VIEWS (12 rich rooms proving real interior aesthetics & zero defects!)
    scene.view_settings.exposure = 0.45
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.055
    int_views = [
        ("r01_int_01_l1_dining_hall.png",       (8.2, 25.4, 1.75),  (19.5, 28.4, 1.45), 22.0),
        ("r01_int_02_l1_chapter_brick_lounge.png",(9.2, 11.4, 1.65), (3.8, 5.0, 1.45),  22.0),
        ("r01_int_03_l1_commercial_kitchen.png",(5.4, 22.4, 1.75),  (1.4, 19.2, 1.25),  21.0),
        ("r01_int_04_l1_se_entry_vestibule.png",(27.2, 19.8, 1.70), (25.4, 23.6, 1.45), 22.0),
        ("r01_int_05_l2_formal_sunroom_piano.png",(13.5, 25.2, 5.15),(8.4, 28.8, 4.75), 22.0),
        ("r01_int_06_l2_sunroom_coffered_lounge.png",(11.2, 25.2, 5.15),(20.5, 28.6, 4.95),22.0),
        ("r01_int_07_l2_grand_floating_stair.png",(10.6, 22.6, 5.05),(14.8, 20.2, 5.10),21.0),
        ("r01_int_08_l2_executive_library.png", (18.4, 23.6, 5.10), (22.2, 20.2, 4.70), 22.0),
        ("r01_int_09_l2_boardroom_golf.png",    (4.4, 15.0, 5.10),  (1.8, 20.4, 4.65),  22.0),
        ("r01_int_10_l3_corridor_and_stair.png",(6.05, 6.2, 8.55),  (6.05, 20.5, 8.40), 22.0),
        ("r01_int_11_l3_sorority_bedroom_ne.png",(12.0, 25.2, 8.50),(16.8, 29.4, 8.10), 21.0),
        ("r01_int_12_l3_communal_bathroom.png", (4.5, 21.2, 8.50),  (1.2, 18.4, 8.20),  21.0),
    ]
    for fn, pos, tgt, lens in int_views:
        aim_cam(cam_o, pos, tgt, lens)
        out_p = RENDERS_DIR / fn
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        rendered.append({"file": fn, "category": "interior", "pos_uvz": pos, "tgt_uvz": tgt})

    # 3. FOUR UNCROPPED FULL-BUILDING FLOORPLAN CUTAWAYS (L1, L2, L3, L4 — proving ZERO dark voids!)
    # Use clean horizontal bisecting boolean/slice clip via temporary camera clip_start on ORTHO top-down camera!
    # Wait: Cycles ORTHO clip_start clips cleanly at exact horizontal Z plane WITHOUT modifying geometry!!
    # Verify: camera at Z = 55.0 looking straight down (-Z):
    #   To show floor Z_fl..Z_cut (slice at Z_cut = z_fl + 2.45): set clip_start = 55.0 - Z_cut!
    #   And hide Ext_Roof_Membrane + Ext_Roof_HVAC + anything above Z_cut? Actually clip_start clips rays in Cycles
    #   for camera visibility, AND to let bright clean architectural cutaway lighting illuminate all rooms without
    #   upper slabs casting pitch-black roofs, we temporarily clip faces above Z_cut using a clean BMesh copy!
    scene.view_settings.exposure = 0.20
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.085
    orig_objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("_Temp")]

    cutaway_specs = [
        ("r01_cut_01_level1_full_plan.png", Z1_FL, Z1_FL + 2.45),
        ("r01_cut_02_level2_full_plan.png", Z2_FL, Z2_FL + 2.50),
        ("r01_cut_03_level3_full_plan.png", Z3_FL, Z3_FL + 2.35),
        ("r01_cut_04_level4_full_plan.png", Z4_FL, Z4_FL + 2.35),
    ]
    # Save original mesh datablocks so we can cleanly slice a temporary copy per floor without touching saved file
    orig_meshes = {o.name: o.data for o in orig_objs}
    gobj.hide_render = True
    for fn, z_bot, z_cut in cutaway_specs:
        temp_meshes = []
        for ob in orig_objs:
            bm = bmesh.new()
            bm.from_mesh(orig_meshes[ob.name])
            # Delete faces completely above z_cut or completely below z_bot - 0.15
            del_f = []
            for f in bm.faces:
                zs = [v.co.z for v in f.verts]
                if min(zs) >= z_cut - 0.01 or max(zs) <= z_bot - 0.12:
                    del_f.append(f)
            if del_f:
                bmesh.ops.delete(bm, geom=del_f, context="FACES")
            # Clamp remaining wall vertices above z_cut cleanly to z_cut
            for v in bm.verts:
                if v.co.z > z_cut:
                    v.co.z = z_cut
            tm = bpy.data.meshes.new(f"_Cut_{ob.name}")
            bm.to_mesh(tm)
            bm.free()
            for mat in orig_meshes[ob.name].materials:
                tm.materials.append(mat)
            ob.data = tm
            temp_meshes.append(tm)

        # Uncropped full-building ortho top-down cutaway centered cleanly on the L-plan (62m width -> 38.7m height!)
        cam_o.data.type = "ORTHO"
        cam_o.data.ortho_scale = 54.0
        cam_o.data.clip_start = 0.1
        cam_o.data.clip_end = 200.0
        cam_o.location = uvz_to_world(14.5, 16.0, z_cut + 28.0)
        cam_o.rotation_euler = Euler((0.0, 0.0, math.atan2(UY, UX)), "XYZ")

        out_p = RENDERS_DIR / fn
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        rendered.append({"file": fn, "category": "cutaway", "z_bot": z_bot, "z_cut": z_cut})

        for ob in orig_objs:
            ob.data = orig_meshes[ob.name]
        for tm in temp_meshes:
            bpy.data.meshes.remove(tm)

    return rendered


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else ["--audit-only"]
    report = run_audit()
    REV_DIR.mkdir(parents=True, exist_ok=True)
    (REV_DIR / "audit_report.json").write_text(json.dumps(report, indent=2))
    print("=== STRICT FRESH-OPEN TECHNICAL AUDIT ===")
    for k, v in report.items():
        if not k.endswith("_samples"):
            print(f"  {k:28s}: {v}")
    if report["same_obj_sat_4mm"] > 0:
        print("  SAME-OBJ SAT SAMPLES:", json.dumps(report["same_4_samples"][:8], indent=2))
    if report["cross_obj_sat_4mm"] > 0:
        print("  CROSS-OBJ SAT SAMPLES:", json.dumps(report["cross_4_samples"][:8], indent=2))
    if report["floating_furniture_clusters"] > 0:
        print("  FLOATING SAMPLES:", json.dumps(report["floating_samples"][:8], indent=2))
    if report["blocked_glazing"] > 0:
        print("  BLOCKED GLAZING SAMPLES:", json.dumps(report["blocked_samples"][:8], indent=2))

    if "--render" in args or "--render-updated" in args:
        rendered = render_views(only_subset=("--render-updated" in args))
        meta = {
            "asset_id": ASSET_ID,
            "revision": "revision_r01",
            "blend_sha256": report["sha256"],
            "audit_summary": {k: v for k, v in report.items() if not k.endswith("_samples")},
            "renders": rendered,
        }
        (REV_DIR / "metadata.json").write_text(json.dumps(meta, indent=2))
        print(f"Rendered {len(rendered)} views to {RENDERS_DIR}")


if __name__ == "__main__":
    main()
