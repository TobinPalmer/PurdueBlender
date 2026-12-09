#!/usr/bin/env python3
"""Independent Blender 5.3.1 fresh-open technical audit and verification probe
renderer for R188 First Street Towers, West (FSTW)
(first_street_towers_west_fstw_b6c3bbe), review_r03.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from collections import defaultdict
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "first_street_towers_west_fstw_b6c3bbe"
ASSET_PATH = REPO / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_DIR = REPO / "audit" / ASSET_ID / "second_pass" / "review_r03"
RENDERS_DIR = OUT_DIR / "renders"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)

EXPECTED_SHA = "e2613054500111348a402d74bd3365739dbf0a6fb671f2d58dc73fc3a7f47eef"
CX, CY = -990.226, -279.525


def dxyz(dx: float, dy: float, z: float) -> Vector:
    return Vector((CX + dx, CY + dy, z))


def to_dxyz(w: Vector) -> tuple[float, float, float]:
    return (round(w.x - CX, 3), round(w.y - CY, 3), round(w.z, 3))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip2d(subj, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def isect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        d = dx1 * dy2 - dy1 * dx2
        if abs(d) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / d
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subj)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(isect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(isect(s, e, a, b))
            s = e
    return out


def area2d(pts) -> float:
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def run_audit() -> dict:
    t0 = time.time()
    sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    sc = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    scene_ok = [s.name for s in bpy.data.scenes] == [f"Building_{ASSET_ID}"]
    col_ok = (col is not None) and ([c.name for c in bpy.data.collections] == [f"Asset_{ASSET_ID}"])
    root_ok = (
        root is not None
        and root.type == "EMPTY"
        and root.parent is None
        and all(abs(x) < 1e-6 for x in root.location)
        and all(abs(x) < 1e-6 for x in root.rotation_euler)
        and all(abs(x - 1.0) < 1e-6 for x in root.scale)
    )

    col_objs = set(col.all_objects) if col else set()
    stray = [o.name for o in bpy.data.objects if o not in col_objs]
    unparented = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
    font_dbs = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    ext_libs = [lb.filepath for lb in bpy.data.libraries]
    fste_leaks = [o.name for o in bpy.data.objects if "fste" in o.name.lower()] + [m.name for m in bpy.data.materials if "fste" in m.name.lower()]

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    imgs = [i for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node")]
    packed_imgs = [{"name": i.name, "size": list(i.size)} for i in imgs if i.packed_file is not None]
    unpacked_imgs = [{"name": i.name, "filepath": i.filepath} for i in imgs if i.packed_file is None]

    # Bounds, closed-shell inverted normals, triangles for SAT, BVH for floor/glazing/EXIT checks
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mesh_inv = []
    tris = []
    all_verts, all_polys = [], []
    opaque_verts, opaque_polys, opaque_meta = [], [], []
    ext_glazing = []
    total_closed = 0
    total_inverted = 0

    for ob in meshes:
        me, mw = ob.data, ob.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            for k in range(3):
                mn[k] = min(mn[k], w[k])
                mx[k] = max(mx[k], w[k])

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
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
        bm.free()

        mesh_inv.append({
            "name": ob.name,
            "verts": len(me.vertices),
            "faces": len(me.polygons),
            "closed_shells": ob_closed,
            "inverted_shells": ob_inv,
        })

        me.calc_loop_triangles()
        mats = [m.name if m else "NONE" for m in me.materials]

        base_all = len(all_verts)
        for v in me.vertices:
            all_verts.append(mw @ v.co)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            all_polys.append([base_all + vi for vi in p.vertices])
            is_glass = ("glass" in mname.lower()) or ("glaz" in mname.lower())
            if not is_glass:
                bo = len(opaque_verts)
                for vi in p.vertices:
                    opaque_verts.append(mw @ me.vertices[vi].co)
                opaque_polys.append(list(range(bo, bo + len(p.vertices))))
                opaque_meta.append((ob.name, mname))
            elif ob.name == "FSTW_ExteriorGlazing" and p.area > 0.04:
                pts = [mw @ me.vertices[vi].co for vi in p.vertices]
                ctr = sum(pts, Vector()) / len(pts)
                nrm = (mw.to_3x3() @ p.normal).normalized()
                ext_glazing.append((ctr, nrm, pts))

        for lt in me.loop_triangles:
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            v0 = mw @ me.vertices[lt.vertices[0]].co
            v1 = mw @ me.vertices[lt.vertices[1]].co
            v2 = mw @ me.vertices[lt.vertices[2]].co
            n = (v1 - v0).cross(v2 - v0)
            if n.length * 0.5 < 1e-6:
                continue
            n.normalize()
            tmn = Vector((min(v0.x, v1.x, v2.x), min(v0.y, v1.y, v2.y), min(v0.z, v1.z, v2.z)))
            tmx = Vector((max(v0.x, v1.x, v2.x), max(v0.y, v1.y, v2.y), max(v0.z, v1.z, v2.z)))
            tris.append((ob.name, mname, (v0, v1, v2), n, tmn, tmx))

    # Strict same-facing SAT overlap audit at 4mm & 6mm (skipping organic foliage blobs if needed? No — test ALL 12 meshes!)
    t_sat = time.time()
    cell = 0.75
    grid = defaultdict(list)
    for idx, t in enumerate(tris):
        tmn, tmx = t[4], t[5]
        for ix in range(int(math.floor((tmn.x - 0.008) / cell)), int(math.floor((tmx.x + 0.008) / cell)) + 1):
            for iy in range(int(math.floor((tmn.y - 0.008) / cell)), int(math.floor((tmx.y + 0.008) / cell)) + 1):
                for iz in range(int(math.floor((tmn.z - 0.008) / cell)), int(math.floor((tmx.z + 0.008) / cell)) + 1):
                    grid[(ix, iy, iz)].append(idx)

    seen = set()
    sat = {"diff_4mm": 0, "diff_6mm": 0, "xobj_4mm": 0, "xobj_6mm": 0, "sobj_4mm": 0, "sobj_6mm": 0}
    sat_samples = []
    for bucket in grid.values():
        nb = len(bucket)
        for i in range(nb):
            ia = bucket[i]
            oa, ma, va, na, amn, amx = tris[ia]
            for j in range(i + 1, nb):
                ib = bucket[j]
                pr = (ia, ib) if ia < ib else (ib, ia)
                if pr in seen:
                    continue
                seen.add(pr)
                ob_, mb, vb, nb_, bmn, bmx = tris[ib]
                if (amx.x + 0.007 < bmn.x or bmx.x + 0.007 < amn.x or
                        amx.y + 0.007 < bmn.y or bmx.y + 0.007 < amn.y or
                        amx.z + 0.007 < bmn.z or bmx.z + 0.007 < amn.z):
                    continue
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
                if ov < 0.001:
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
                if len(sat_samples) < 15:
                    ctr = (va[0] + va[1] + va[2] + vb[0] + vb[1] + vb[2]) / 6.0
                    sat_samples.append({
                        "gap_mm": round(gap * 1000, 2), "area": round(ov, 5),
                        "oa": oa, "ma": ma, "ob": ob_, "mb": mb, "dxyz": to_dxyz(ctr)
                    })
    sat_sec = round(time.time() - t_sat, 2)

    # BVH checks: (1) Portal threshold vertical floor raycasts (R02-F01), (2) Exterior glazing, (3) Lobby EXIT sign stems (R02-F02a)
    bvh_all = BVHTree.FromPolygons(all_verts, all_polys)
    bvh_opaque = BVHTree.FromPolygons(opaque_verts, opaque_polys)

    # R02-F01 Portal floor raycast across BOTH East & West thresholds (dx = ±4.85..±6.85, dy = -3.0..+3.0)
    floor_tests = 0
    floor_misses = []
    for sign in (+1, -1):
        for iu in range(21):
            dx = sign * (4.85 + 0.10 * iu)
            for iv in range(13):
                dy = -3.0 + 0.5 * iv
                floor_tests += 1
                h = bvh_opaque.ray_cast(dxyz(dx, dy, 1.0), Vector((0, 0, -1)), 1.5)
                if h[0] is None or abs(h[0].z - 0.350) > 0.04:
                    floor_misses.append({
                        "dx": round(dx, 3), "dy": round(dy, 3),
                        "hit_z": round(h[0].z, 4) if h[0] else None,
                    })

    # R02-F02(a) Check EXIT sign stems at dx = ±4.96, dy = ±0.14, z = 3.12..3.64
    exit_stem_hits = {}
    for side, sdx in [("east", 4.96), ("west", -4.96)]:
        hits = []
        for sdy in (-0.14, 0.14):
            # Cast ray sideways into the vertical conduit stem at z = 3.38 (midway between sign & ceiling)
            h = bvh_opaque.ray_cast(dxyz(sdx - 0.25, sdy, 3.38), Vector((1, 0, 0)), 0.50)
            hits.append(h[0] is not None)
        exit_stem_hits[side] = all(hits)

    # Blocked exterior glazing
    blocked_glazing = 0
    for ctr, nrm, pts in ext_glazing:
        hp = bvh_opaque.ray_cast(ctr + nrm * 0.015, nrm, 0.22)
        hn = bvh_opaque.ray_cast(ctr - nrm * 0.015, -nrm, 0.22)
        if hp[0] is not None and hn[0] is not None:
            blocked_glazing += 1

    # Flat 2-node untextured shaders check
    flat_mats = []
    for mat in bpy.data.materials:
        nt = mat.node_tree
        nodes = [n.type for n in nt.nodes] if nt else []
        has_tex = any(t in nodes for t in ("TEX_IMAGE", "TEX_BRICK", "TEX_NOISE", "TEX_WAVE", "TEX_VORONOI", "TEX_CHECKER", "TEX_MUSGRAVE"))
        if not has_tex and len(nodes) <= 2:
            flat_mats.append(mat.name)

    report = {
        "asset_id": ASSET_ID,
        "revision": "revision_r03",
        "blend_sha256": sha,
        "sha256_match": sha == EXPECTED_SHA,
        "blender_version": bpy.app.version_string,
        "scene_ok": scene_ok,
        "collection_ok": col_ok,
        "root_ok": root_ok,
        "stray_objects": stray,
        "unparented_objects": unparented,
        "cameras": cameras,
        "font_objects": fonts_objs,
        "font_datablocks": font_dbs,
        "external_libraries": ext_libs,
        "fste_leaks": fste_leaks,
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "packed_images_count": len(packed_imgs),
        "unpacked_images_count": len(unpacked_imgs),
        "bounds_world_m": [[round(mn.x, 4), round(mx.x, 4)], [round(mn.y, 4), round(mx.y, 4)], [round(mn.z, 4), round(mx.z, 4)]],
        "mesh_count": len(meshes),
        "total_verts": sum(m["verts"] for m in mesh_inv),
        "total_faces": sum(m["faces"] for m in mesh_inv),
        "total_tris": len(tris),
        "total_closed_shells": total_closed,
        "inverted_closed_shells": total_inverted,
        "mesh_inventory": mesh_inv,
        "sat_overlaps_sameN": sat,
        "sat_samples": sat_samples,
        "sat_seconds": sat_sec,
        "portal_floor_raycasts_tested": floor_tests,
        "portal_floor_misses_count": len(floor_misses),
        "portal_floor_misses": floor_misses[:10],
        "exit_sign_ceiling_stems_verified": exit_stem_hits,
        "ext_glazing_panes_checked": len(ext_glazing),
        "blocked_exterior_glazing_count": blocked_glazing,
        "total_materials": len(bpy.data.materials),
        "flat_2node_materials_count": len(flat_mats),
        "flat_2node_materials": flat_mats,
        "audit_seconds": round(time.time() - t0, 2),
    }
    (OUT_DIR / "inspection_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"R188 AUDIT DONE in {report['audit_seconds']}s | sha_ok={report['sha256_match']} | "
        f"SAT={sat} | inv={total_inverted} | floor_misses={len(floor_misses)}/{floor_tests} | "
        f"exit_stems={exit_stem_hits} | blocked_glaz={blocked_glazing} | flat={len(flat_mats)}"
    )
    return report


def setup_render_rig():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    sc.cycles.device = "GPU"
    sc.cycles.use_denoising = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 5
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("VerifierWorld")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(210.0)
    bg.inputs["Strength"].default_value = 0.50
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    me = bpy.data.meshes.new("VGround")
    me.from_pydata([dxyz(x, y, -0.02) for x, y in [(-80, -80), (80, -80), (80, 80), (-80, 80)]], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("VGroundMat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gob = bpy.data.objects.new("VGround", me)
    sc.collection.objects.link(gob)

    cd = bpy.data.cameras.new("VCam")
    cam = bpy.data.objects.new("VCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam, bg


def render_probe(sc, cam, fname: str, pos, tgt, lens=24.0, samples=32):
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.cycles.samples = samples
    wp = dxyz(*pos)
    wt = dxyz(*tgt)
    cam.location = wp
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.rotation_euler = (wt - wp).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(RENDERS_DIR / fname)
    bpy.ops.render.render(write_still=True)


def main():
    run_audit()
    sc, cam, bg = setup_render_rig()

    # Exterior hero probe
    bg.inputs["Strength"].default_value = 0.50
    render_probe(sc, cam, "r03_v_ext_01_east_hero.png", (38.0, -4.0, 9.5), (4.0, 0.0, 9.0), lens=26.0, samples=36)

    # Interior probes verifying R02-F01 & R02-F02(a)(b)(c) directly from .blend
    bg.inputs["Strength"].default_value = 0.22
    probes = [
        # R02-F01 + R02-F02(a): East portal seamless terrazzo threshold + twin EXIT ceiling stems
        ("r03_v_int_01_east_portal_fix.png", (-0.8, -1.8, 1.75), (5.8, 0.0, 1.60), 22.0),
        # R02-F01 + R02-F02(a): West portal seamless terrazzo threshold + twin EXIT ceiling stems
        ("r03_v_int_02_west_portal_fix.png", (0.8, 1.8, 1.75), (-5.8, 0.0, 1.60), 22.0),
        # R02-F02(b): 2F North terminal bedroom pillow separation & exterior baseboards
        ("r03_v_int_03_terminal_bedroom_fix.png", (6.2, 33.8, 5.20), (8.2, 35.8, 4.75), 22.0),
        # R02-F02(c): North fire stairwell wall handrail & dark-bronze rosettes
        ("r03_v_int_04_stairwell_rosettes.png", (1.5, 14.4, 5.55), (4.2, 17.5, 4.80), 22.0),
    ]
    for fn, pos, tgt, lens in probes:
        render_probe(sc, cam, fn, pos, tgt, lens=lens, samples=32)

    print("ALL 5 R188 REVIEW_R03 INDEPENDENT PROBES RENDERED.")


if __name__ == "__main__":
    main()
