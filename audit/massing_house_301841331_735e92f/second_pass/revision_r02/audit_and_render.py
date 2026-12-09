"""
Verifier-Parity Fresh-Open Audit & Cycles Render Suite — R200 Alpha Phi (revision_r02)
Asset: modular/buildings/massing_house_301841331_735e92f.blend

Run:
  /opt/homebrew/bin/blender --background --factory-startup \
    modular/buildings/massing_house_301841331_735e92f.blend \
    --python audit/massing_house_301841331_735e92f/second_pass/revision_r02/audit_and_render.py \
    -- --audit-only | --render
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import bmesh
import bpy
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_house_301841331_735e92f"
REPO_ROOT = Path(__file__).resolve().parents[4]
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
REV_DIR = Path(__file__).resolve().parent
RENDERS_DIR = REV_DIR / "renders"

# Exact UV -> World basis (matching builder)
OX, OY = -1138.0775, 757.0302
UX, UY = 0.79565902, -0.60574477
VX, VY = 0.60574477, 0.79565902

Z1_FL, Z1_CL = 0.08, 3.18
Z2_FL, Z2_CL = 3.48, 6.68
Z3_FL, Z3_CL = 6.98, 9.98
Z4_FL, Z4_CL = 10.28, 13.28


def uvz_to_world(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * UX + v * VX, OY + u * UY + v * VY, z))


def to_uvz(p: Vector) -> List[float]:
    dx, dy = p.x - OX, p.y - OY
    return [round(dx * UX + dy * UY, 3), round(dx * VX + dy * VY, 3), round(p.z, 3)]


def clip2d(subject: List[Tuple[float, float]], clipper: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    out = list(subject)
    for i in range(len(clipper)):
        inp = out
        out = []
        if not inp:
            break
        a, b = clipper[i], clipper[(i + 1) % len(clipper)]
        abx, aby = b[0] - a[0], b[1] - a[1]
        s = inp[-1]
        s_in = abx * (s[1] - a[1]) - aby * (s[0] - a[0]) >= -1e-9
        for e in inp:
            e_in = abx * (e[1] - a[1]) - aby * (e[0] - a[0]) >= -1e-9
            if e_in:
                if not s_in:
                    denom = (s[0] - e[0]) * aby - (s[1] - e[1]) * abx
                    if abs(denom) > 1e-12:
                        t = ((s[0] - a[0]) * aby - (s[1] - a[1]) * abx) / denom
                        out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                out.append(e)
            elif s_in:
                denom = (s[0] - e[0]) * aby - (s[1] - e[1]) * abx
                if abs(denom) > 1e-12:
                    t = ((s[0] - a[0]) * aby - (s[1] - a[1]) * abx) / denom
                    out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
            s, s_in = e, e_in
    return out


def area2d(poly: List[Tuple[float, float]]) -> float:
    if len(poly) < 3:
        return 0.0
    a = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def run_audit() -> Dict:
    t0 = time.time()
    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    sc = bpy.context.scene
    scene_ok = sc.name == f"Building_{ASSET_ID}"
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    col_ok = col is not None
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    root_ok = root is not None and root.type == "EMPTY"

    col_objs = set(col.all_objects) if col else set()
    stray = [o.name for o in bpy.data.objects if o not in col_objs]
    unparented = [o.name for o in col_objs if o != root and o.parent != root]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
    font_dbs = [f.name for f in bpy.data.fonts]
    ext_libs = [l.filepath for l in bpy.data.libraries]

    lights = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    packed_imgs = [im.name for im in bpy.data.images if im.packed_file]
    unpacked_imgs = [im.name for im in bpy.data.images if not im.packed_file]

    meshes = sorted([o for o in col_objs if o.type == "MESH"], key=lambda o: o.name)
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mesh_inv = []
    comps = []
    tris = []
    opaque_v, opaque_p, opaque_meta = [], [], []
    all_v, all_p = [], []
    ext_glazing = []
    art_checked = 0
    mirrored_art = []
    total_closed = 0
    total_inverted = 0
    inv_samples = []

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        for v in me.vertices:
            p = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, p.x), min(mn.y, p.y), min(mn.z, p.z)
            mx.x, mx.y, mx.z = max(mx.x, p.x), max(mx.y, p.y), max(mx.z, p.z)

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        nm_edges = sum(1 for e in bm.edges if not e.is_manifold)

        vis = set()
        ob_closed = ob_inv = 0
        for f in bm.faces:
            if f.index in vis:
                continue
            st, comp = [f], []
            vis.add(f.index)
            while st:
                cur = st.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in vis:
                            vis.add(nf.index)
                            st.append(nf)
            pts = [mw @ v.co for cf in comp for v in cf.verts]
            bmn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            bmx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            cmats = list({me.materials[cf.material_index].name for cf in comp if cf.material_index < len(me.materials) and me.materials[cf.material_index]})
            comps.append({"obj": ob.name, "bmn": bmn, "bmx": bmx, "mats": cmats[:2]})

            edges = {e for cf in comp for e in cf.edges}
            if all(len(e.link_faces) == 2 for e in edges):
                ob_closed += 1
                total_closed += 1
                c0 = mw @ comp[0].verts[0].co
                vol = 0.0
                for cf in comp:
                    vs = [mw @ v.co - c0 for v in cf.verts]
                    for i in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-7:
                    ob_inv += 1
                    total_inverted += 1
                    if len(inv_samples) < 15:
                        inv_samples.append({"obj": ob.name, "mats": cmats[:2], "vol": round(vol, 5), "uvz": to_uvz((bmn + bmx) * 0.5)})
        bm.free()

        mesh_inv.append({
            "name": ob.name,
            "verts": len(me.vertices),
            "faces": len(me.polygons),
            "closed_shells": ob_closed,
            "inverted_shells": ob_inv,
            "non_manifold_edges": nm_edges,
        })

        uv_layer = me.uv_layers.active
        mats = [m.name if m else "NONE" for m in me.materials]
        ba = len(all_v)
        for v in me.vertices:
            all_v.append(mw @ v.co)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            all_p.append([ba + vi for vi in p.vertices])
            is_glass = ("glass" in mname.lower()) or ("glaz" in mname.lower())
            if not is_glass:
                bo = len(opaque_v)
                for vi in p.vertices:
                    opaque_v.append(mw @ me.vertices[vi].co)
                opaque_p.append(list(range(bo, bo + len(p.vertices))))
                opaque_meta.append((ob.name, mname))
            elif (p.area > 0.05 and "glass" in ob.name.lower()) or ("glaz" in mname.lower() and p.area > 0.05):
                pts = [mw @ me.vertices[vi].co for vi in p.vertices]
                ext_glazing.append((ob.name, mname, sum(pts, Vector()) / len(pts), (mw.to_3x3() @ p.normal).normalized()))

            if uv_layer and p.material_index < len(me.materials) and me.materials[p.material_index]:
                mat = me.materials[p.material_index]
                if mat.node_tree and any(n.type == "TEX_IMAGE" and n.image for n in mat.node_tree.nodes):
                    art_checked += 1
                    uvs = [uv_layer.data[li].uv for li in p.loop_indices]
                    if len(uvs) >= 3:
                        ua = sum((uvs[i] - uvs[0]).x * (uvs[i + 1] - uvs[0]).y - (uvs[i] - uvs[0]).y * (uvs[i + 1] - uvs[0]).x for i in range(1, len(uvs) - 1))
                        if ua < -1e-6 and len(mirrored_art) < 15:
                            ctr = sum((mw @ me.vertices[vi].co for vi in p.vertices), Vector()) / len(p.vertices)
                            mirrored_art.append({"obj": ob.name, "mat": mat.name, "uv_area": round(ua, 5), "uvz": to_uvz(ctr)})

        me.calc_loop_triangles()
        for lt in me.loop_triangles:
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            if any(k in mname.lower() for k in ("foliage", "shrub", "hedge", "hydrangea", "leaf")):
                continue
            v0 = mw @ me.vertices[lt.vertices[0]].co
            v1 = mw @ me.vertices[lt.vertices[1]].co
            v2 = mw @ me.vertices[lt.vertices[2]].co
            n = (v1 - v0).cross(v2 - v0)
            if n.length * 0.5 < 1e-6:
                continue
            n.normalize()
            tris.append((ob.name, mname, (v0, v1, v2), n))

    # Exact Verifier-Parity C++ BVHTree.overlap strict same-facing SAT at 4mm & 6mm (area >= 20 cm^2)
    t_sat = time.time()
    bv, bp = [], []
    for t in tris:
        v0, v1, v2 = t[2]
        b = len(bv)
        bv.extend((v0, v1, v2))
        bp.append((b, b + 1, b + 2))
    tri_bvh = BVHTree.FromPolygons(bv, bp, epsilon=0.0065)
    sat = {"diff_4mm": 0, "diff_6mm": 0, "xobj_4mm": 0, "xobj_6mm": 0, "sobj_4mm": 0, "sobj_6mm": 0}
    sat_by_pair = Counter()
    sat_samples = []
    for ia, ib in tri_bvh.overlap(tri_bvh):
        if ia >= ib:
            continue
        oa, ma, va, na = tris[ia]
        ob_, mb, vb, nb_ = tris[ib]
        if na.dot(nb_) < 0.996:
            continue
        gap = max(abs((vb[k] - va[0]).dot(na)) for k in range(3))
        if gap > 0.006:
            continue
        ref = Vector((1, 0, 0)) if abs(na.x) < 0.8 else Vector((0, 1, 0))
        u = na.cross(ref).normalized()
        v = na.cross(u).normalized()
        pa = [((q - va[0]).dot(u), (q - va[0]).dot(v)) for q in va]
        pb = [((q - va[0]).dot(u), (q - va[0]).dot(v)) for q in vb]
        if (pa[1][0] - pa[0][0]) * (pa[2][1] - pa[0][1]) - (pa[1][1] - pa[0][1]) * (pa[2][0] - pa[0][0]) < 0:
            pa.reverse()
        if (pb[1][0] - pb[0][0]) * (pb[2][1] - pb[0][1]) - (pb[1][1] - pb[0][1]) * (pb[2][0] - pb[0][0]) < 0:
            pb.reverse()
        ov = area2d(clip2d(pa, pb))
        if ov < 0.002:
            continue
        if ma != mb:
            sat["diff_6mm"] += 1
            if gap <= 0.004:
                sat["diff_4mm"] += 1
        elif oa != ob_:
            sat["xobj_6mm"] += 1
            if gap <= 0.004:
                sat["xobj_4mm"] += 1
        else:
            sat["sobj_6mm"] += 1
            if gap <= 0.004:
                sat["sobj_4mm"] += 1
        sat_by_pair[str(tuple(sorted([(oa, ma), (ob_, mb)])))] += 1
        if len(sat_samples) < 25:
            ctr = (va[0] + va[1] + va[2] + vb[0] + vb[1] + vb[2]) / 6.0
            sat_samples.append({
                "gap_mm": round(gap * 1000, 2), "area_m2": round(ov, 5),
                "oa": oa, "ma": ma, "ob": ob_, "mb": mb, "uvz": to_uvz(ctr),
            })
    sat_sec = round(time.time() - t_sat, 2)

    # Exact Verifier-Parity Disconnected Floating Island Check via C++ BVHTree.overlap (tol=18mm across ALL meshes!)
    tol = 0.018
    cb_v, cb_p, cb_id = [], [], []
    for idx, cp in enumerate(comps):
        bmn, bmx = cp["bmn"], cp["bmx"]
        x0, y0, z0 = bmn.x - tol, bmn.y - tol, bmn.z - tol
        x1, y1, z1 = bmx.x + tol, bmx.y + tol, bmx.z + tol
        b = len(cb_v)
        cb_v.extend([
            Vector((x0, y0, z0)), Vector((x1, y0, z0)), Vector((x1, y1, z0)), Vector((x0, y1, z0)),
            Vector((x0, y0, z1)), Vector((x1, y0, z1)), Vector((x1, y1, z1)), Vector((x0, y1, z1)),
        ])
        for f4 in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 3, 7, 4)):
            cb_p.append(tuple(b + k for k in f4))
            cb_id.append(idx)
    comp_bvh = BVHTree.FromPolygons(cb_v, cb_p)
    adj = defaultdict(set)
    for fa, fb in comp_bvh.overlap(comp_bvh):
        ia, ib = cb_id[fa], cb_id[fb]
        if ia != ib:
            adj[ia].add(ib)
            adj[ib].add(ia)
    grounded = {i for i, cp in enumerate(comps) if cp["bmn"].z <= 0.12}
    q = list(grounded)
    while q:
        cur = q.pop()
        for nxt in adj[cur]:
            if nxt not in grounded:
                grounded.add(nxt)
                q.append(nxt)
    floating = []
    for i, cp in enumerate(comps):
        if i not in grounded:
            floating.append({"obj": cp["obj"], "mats": cp["mats"], "zmin": round(cp["bmn"].z, 3), "uvz": to_uvz((cp["bmn"] + cp["bmx"]) * 0.5)})

    # Blocked exterior glazing & 64-ray sky leaks
    bvh_op = BVHTree.FromPolygons(opaque_v, opaque_p)
    bvh_all = BVHTree.FromPolygons(all_v, all_p)
    blocked_glaz = []
    for obn, mname, ctr, nrm in ext_glazing:
        hp = bvh_op.ray_cast(ctr + nrm * 0.015, nrm, 0.25)
        hn = bvh_op.ray_cast(ctr - nrm * 0.015, -nrm, 0.25)
        if hp[0] is not None and hn[0] is not None:
            blocked_glaz.append({"obj": obn, "mat": mname, "uvz": to_uvz(ctr), "pos": opaque_meta[hp[2]], "neg": opaque_meta[hn[2]]})

    sky_leaks = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for lobj in lights:
        lp = lobj.matrix_world.translation
        hits = 0
        for k in range(64):
            y = 0.08 + 0.91 * (k + 0.5) / 64.0
            r = math.sqrt(max(0.0, 1.0 - y * y))
            th = golden * k
            d = Vector((math.cos(th) * r, math.sin(th) * r, y)).normalized()
            if bvh_all.ray_cast(lp, d, 80.0)[0] is None:
                hits += 1
        if hits > 0:
            sky_leaks.append({"light": lobj.name, "uvz": to_uvz(lp), "upward_leak_rays": hits})

    flat_mats = []
    for mat in bpy.data.materials:
        nt = mat.node_tree
        nodes = [n.type for n in nt.nodes] if nt else []
        has_tex = any(t in nodes for t in ("TEX_IMAGE", "TEX_BRICK", "TEX_NOISE", "TEX_WAVE", "TEX_VORONOI", "TEX_CHECKER", "TEX_MUSGRAVE"))
        if not has_tex and len(nodes) <= 2:
            flat_mats.append(mat.name)

    return {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "sha256": sha,
        "blender_version": bpy.app.version_string,
        "scene_ok": scene_ok,
        "collection_ok": col_ok,
        "root_ok": root_ok,
        "stray_objects": stray,
        "unparented_objects": unparented,
        "cameras": cameras,
        "font_objects": font_objs,
        "font_datablocks": font_dbs,
        "external_libraries": ext_libs,
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "packed_images_count": len(packed_imgs),
        "unpacked_images_count": len(unpacked_imgs),
        "bounds_world_m": [[round(mn.x, 4), round(mx.x, 4)], [round(mn.y, 4), round(mx.y, 4)], [round(mn.z, 4), round(mx.z, 4)]],
        "mesh_count": len(meshes),
        "total_verts": sum(m["verts"] for m in mesh_inv),
        "total_faces": sum(m["faces"] for m in mesh_inv),
        "total_closed_shells": total_closed,
        "inverted_closed_shells": total_inverted,
        "non_manifold_edges": sum(m["non_manifold_edges"] for m in mesh_inv),
        "inverted_samples": inv_samples,
        "mesh_inventory": mesh_inv,
        "sat_overlaps_sameN_ge20cm2": sat,
        "sat_top_pairs": dict(sat_by_pair.most_common(12)),
        "sat_samples": sat_samples,
        "sat_seconds": sat_sec,
        "truly_floating_18mm_count": len(floating),
        "truly_floating_18mm_samples": floating[:25],
        "ext_glazing_panes_checked": len(ext_glazing),
        "blocked_exterior_glazing_count": len(blocked_glaz),
        "blocked_glazing_samples": blocked_glaz[:15],
        "art_faces_checked": art_checked,
        "mirrored_art_count": len(mirrored_art),
        "mirrored_art_samples": mirrored_art,
        "direct_sky_leaks_count": len(sky_leaks),
        "direct_sky_leaks": sky_leaks[:15],
        "total_materials": len(bpy.data.materials),
        "flat_2node_materials_count": len(flat_mats),
        "flat_2node_materials": flat_mats,
        "audit_seconds": round(time.time() - t0, 2),
    }


def setup_cycles_render(scene: bpy.types.Scene, samples: int = 36, res_x: int = 1152, res_y: int = 720) -> None:
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = (dev.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = 0.035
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

    bm = bmesh.new()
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


def render_views(only_files: set | None = None) -> List[Dict]:
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    setup_cycles_render(scene, samples=36, res_x=1152, res_y=720)
    cam_o, gobj = setup_exterior_world(scene)
    rendered = []

    # 1. EXTERIOR VIEWS (11 comprehensive views incl. dedicated SE signage/shrubs & courtyard stair/window proof close-ups!)
    ext_views = [
        ("r02_ext_01_se_hero_oblique.png",         (44.0, 44.0, 14.0),  (16.0, 22.0, 6.2), 28.0, 120.0),
        ("r02_ext_02_ne_terrace_closeup.png",      (30.5, 44.5, 4.2),   (15.0, 30.5, 6.0), 26.0, 115.0),
        ("r02_ext_03_se_entry_portecochere.png",   (44.0, 19.5, 4.5),   (27.5, 23.0, 4.8), 28.0, 145.0),
        ("r02_ext_04_courtyard_oblique.png",       (32.0, 0.5, 11.0),   (14.5, 16.5, 6.0), 26.0, 165.0),
        ("r02_ext_05_courtyard_stairs_closeup.png",(21.5, 6.5, 3.2),    (12.8, 12.2, 3.4), 26.0, 160.0),
        ("r02_ext_06_nw_golf_facade.png",          (-24.0, 18.0, 10.5), (4.0, 16.0, 6.5),  26.0, 250.0),
        ("r02_ext_07_sw_tower_oblique.png",        (-14.0, -14.0, 11.0),(8.0, 10.0, 6.5),  26.0, 215.0),
        ("r02_ext_08_firepit_patio_detail.png",    (33.5, 37.5, 3.8),   (23.5, 32.2, 1.4), 26.0, 115.0),
        ("r02_ext_09_aerial_birdseye_s2n.png",     (32.0, -12.0, 34.0), (14.0, 18.0, 7.0), 32.0, 150.0),
        ("r02_ext_10_topdown_roof_plan.png",       (15.5, 17.5, 52.0),  (15.5, 17.5, 13.6),34.0, 135.0),
        ("r02_ext_11_se_signage_shrubs_proof.png", (35.5, 21.8, 7.8),   (28.2, 21.0, 8.2), 40.0, 145.0),
    ]
    for fn, pos, tgt, lens, az in ext_views:
        rendered.append({"file": fn, "category": "exterior", "pos_uvz": pos, "tgt_uvz": tgt})
        if only_files is not None and fn not in only_files:
            continue
        scene.world.node_tree.nodes["Sky Texture"].sun_rotation = math.radians(az)
        if "topdown" in fn:
            cam_o.data.type = "ORTHO"
            cam_o.data.ortho_scale = 62.0
            cam_o.location = uvz_to_world(15.5, 17.5, 52.0)
            cam_o.rotation_euler = Euler((0.0, 0.0, math.atan2(UY, UX)), "XYZ")
        else:
            aim_cam(cam_o, pos, tgt, lens)
        scene.render.filepath = str(RENDERS_DIR / fn)
        bpy.ops.render.render(write_still=True)

    # 2. INTERIOR ROOM & PROOF VIEWS (15 views covering every major room + direct proof close-ups of R01-F01..F09!)
    scene.view_settings.exposure = 0.45
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.055
    int_views = [
        ("r02_int_01_l1_dining_hall.png",            (8.2, 25.4, 1.75),  (19.5, 28.4, 1.45), 22.0),
        ("r02_int_02_l1_chapter_brick_lounge.png",   (9.2, 11.4, 1.65),  (3.8, 5.0, 1.45),   22.0),
        ("r02_int_03_l1_commercial_kitchen.png",     (5.2, 22.0, 1.65),  (1.8, 19.2, 1.15),  21.0),
        ("r02_int_04_l1_se_entry_vestibule.png",     (27.2, 19.8, 1.70), (25.6, 23.6, 1.45), 22.0),
        ("r02_int_05_l2_formal_sunroom_piano.png",   (13.2, 25.2, 5.10), (8.6, 28.6, 4.65),  23.0),
        ("r02_int_06_l2_sunroom_coffered_lounge.png",(11.2, 25.2, 5.15), (20.5, 28.6, 4.95), 22.0),
        ("r02_int_07_l2_grand_floating_stair.png",   (10.6, 22.6, 5.05), (14.8, 20.0, 5.00), 21.0),
        ("r02_int_08_l2_executive_library.png",      (18.4, 23.6, 5.10), (22.2, 20.2, 4.70), 22.0),
        ("r02_int_09_l2_boardroom_golf.png",         (4.4, 15.0, 5.10),  (1.8, 20.4, 4.65),  22.0),
        ("r02_int_10_l3_corridor_doors_plaques.png", (6.05, 6.2, 8.55),  (6.05, 20.5, 8.40), 22.0),
        ("r02_int_11_l3_sorority_bedroom_ne.png",    (12.0, 25.2, 8.50), (16.8, 29.4, 8.10), 21.0),
        ("r02_int_12_l3_communal_bathroom.png",      (4.5, 21.3, 8.50),  (1.5, 18.2, 8.10),  20.0),
        ("r02_int_13_stair_landing_guardrail_proof.png",(14.4, 22.4, 5.55),(14.4, 19.0, 5.15),20.0),
        ("r02_int_14_l3_lounge_partition_proof.png", (9.6, 22.4, 8.55),  (9.6, 18.2, 8.20),  21.0),
        ("r02_int_15_l3_east_corridor_plaques.png",  (10.0, 23.6, 8.55), (22.0, 23.6, 8.45), 22.0),
    ]
    for fn, pos, tgt, lens in int_views:
        rendered.append({"file": fn, "category": "interior", "pos_uvz": pos, "tgt_uvz": tgt})
        if only_files is not None and fn not in only_files:
            continue
        aim_cam(cam_o, pos, tgt, lens)
        scene.render.filepath = str(RENDERS_DIR / fn)
        bpy.ops.render.render(write_still=True)

    # 3. FOUR UNCROPPED FULL-BUILDING FLOORPLAN CUTAWAYS (L1, L2, L3, L4)
    cutaway_specs = [
        ("r02_cut_01_level1_full_plan.png", Z1_FL, Z1_FL + 2.45),
        ("r02_cut_02_level2_full_plan.png", Z2_FL, Z2_FL + 2.50),
        ("r02_cut_03_level3_full_plan.png", Z3_FL, Z3_FL + 2.35),
        ("r02_cut_04_level4_full_plan.png", Z4_FL, Z4_FL + 2.35),
    ]
    if only_files is not None and not any(fn in only_files for fn, _, _ in cutaway_specs):
        for fn, z_bot, z_cut in cutaway_specs:
            rendered.append({"file": fn, "category": "cutaway", "z_bot": z_bot, "z_cut": z_cut})
        return rendered

    scene.view_settings.exposure = 0.20
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.085
    orig_objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("_Temp")]
    orig_meshes = {o.name: o.data for o in orig_objs}
    gobj.hide_render = True
    for fn, z_bot, z_cut in cutaway_specs:
        temp_meshes = []
        for ob in orig_objs:
            bm = bmesh.new()
            bm.from_mesh(orig_meshes[ob.name])
            del_f = []
            for f in bm.faces:
                zs = [v.co.z for v in f.verts]
                if min(zs) >= z_cut - 0.01 or max(zs) <= z_bot - 0.12:
                    del_f.append(f)
            if del_f:
                bmesh.ops.delete(bm, geom=del_f, context="FACES")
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

        cam_o.data.type = "ORTHO"
        cam_o.data.ortho_scale = 54.0
        cam_o.data.clip_start = 0.1
        cam_o.data.clip_end = 200.0
        cam_o.location = uvz_to_world(14.5, 16.0, z_cut + 28.0)
        cam_o.rotation_euler = Euler((0.0, 0.0, math.atan2(UY, UX)), "XYZ")

        scene.render.filepath = str(RENDERS_DIR / fn)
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
    (REV_DIR / "audit_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("=== VERIFIER-PARITY FRESH-OPEN TECHNICAL AUDIT (R200 r02) ===")
    for k in (
        "sha256", "scene_ok", "collection_ok", "root_ok", "stray_objects", "unparented_objects",
        "cameras", "font_objects", "font_datablocks", "external_libraries", "light_count",
        "bad_visible_lights", "packed_images_count", "unpacked_images_count", "bounds_world_m",
        "mesh_count", "total_verts", "total_faces", "total_closed_shells",
        "inverted_closed_shells", "non_manifold_edges", "sat_overlaps_sameN_ge20cm2",
        "truly_floating_18mm_count", "ext_glazing_panes_checked", "blocked_exterior_glazing_count",
        "art_faces_checked", "mirrored_art_count", "direct_sky_leaks_count",
        "total_materials", "flat_2node_materials_count", "audit_seconds",
    ):
        print(f"  {k:32s}: {report[k]}")
    if any(report["sat_overlaps_sameN_ge20cm2"].values()):
        print("  SAT TOP PAIRS:", json.dumps(report["sat_top_pairs"], indent=2))
        print("  SAT SAMPLES:", json.dumps(report["sat_samples"][:12], indent=2))
    if report["truly_floating_18mm_count"] > 0:
        print("  FLOATING 18mm SAMPLES:", json.dumps(report["truly_floating_18mm_samples"][:15], indent=2))
    if report["blocked_exterior_glazing_count"] > 0:
        print("  BLOCKED GLAZING SAMPLES:", json.dumps(report["blocked_glazing_samples"][:10], indent=2))
    if report["mirrored_art_count"] > 0:
        print("  MIRRORED ART SAMPLES:", json.dumps(report["mirrored_art_samples"][:10], indent=2))
    if report["inverted_closed_shells"] > 0:
        print("  INVERTED SAMPLES:", json.dumps(report["inverted_samples"][:10], indent=2))

    if "--render" in args or "--render-subset" in args:
        only_files = None
        if "--render-subset" in args:
            only_files = {
                "r02_int_01_l1_dining_hall.png",
                "r02_int_06_l2_sunroom_coffered_lounge.png",
            }
        rendered = render_views(only_files=only_files)
        meta = {
            "asset_id": ASSET_ID,
            "revision": "revision_r02",
            "blend_sha256": report["sha256"],
            "audit_summary": {k: v for k, v in report.items() if not k.endswith("_samples")},
            "renders": rendered,
        }
        (REV_DIR / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        print(f"Rendered {len(only_files) if only_files else len(rendered)} views to {RENDERS_DIR}")


if __name__ == "__main__":
    main()
