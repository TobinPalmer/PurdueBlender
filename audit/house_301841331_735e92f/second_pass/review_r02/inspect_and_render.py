#!/usr/bin/env python3
"""Independent Blender 5.3.1 fresh-open technical audit (C++ BVH SAT 4mm/6mm,
inverted shells, floating islands, glazing, UV winding, sky leaks, PBR) and
Cycles verification probe renderer for R200 Alpha Phi
(house_301841331_735e92f), review_r02.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "house_301841331_735e92f"
ASSET_PATH = REPO / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_DIR = REPO / "audit" / ASSET_ID / "second_pass" / "review_r02"
RENDERS_DIR = OUT_DIR / "renders"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)

EXPECTED_SHA = "33b4ffed8c471f0f958c1a552bcb1bfd75172007c3c3e0a0f1774c9c53966a55"
OX, OY = -1138.0775, 757.0302
UX, UY = 0.79565902, -0.60574477
VX, VY = 0.60574477, 0.79565902


def uvz_to_world(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * UX + v * VX, OY + u * UY + v * VY, z))


def to_uvz(p: Vector) -> tuple[float, float, float]:
    dx, dy = p.x - OX, p.y - OY
    return (round(dx * UX + dy * UY, 3), round(dx * VX + dy * VY, 3), round(p.z, 3))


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
    font_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
    font_dbs = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    ext_libs = [lb.filepath for lb in bpy.data.libraries]

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    imgs = [i for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node")]
    packed_imgs = [{"name": i.name, "size": list(i.size)} for i in imgs if i.packed_file is not None]
    unpacked_imgs = [{"name": i.name, "filepath": i.filepath} for i in imgs if i.packed_file is None]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mesh_inv = []
    tris = []
    opaque_v, opaque_p, opaque_meta = [], [], []
    all_v, all_p = [], []
    ext_glazing = []
    comps = []
    total_closed = 0
    total_inverted = 0
    inv_samples = []
    mirrored_art = []
    art_checked = 0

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

        # Check UV orientation on image-textured faces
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
            elif p.area > 0.05 and "glass" in ob.name.lower() or ("glaz" in mname.lower() and p.area > 0.05):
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

    # C++ BVHTree.overlap strict same-facing SAT at 4mm & 6mm (area >= 20 cm^2)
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
        if len(sat_samples) < 15:
            ctr = (va[0] + va[1] + va[2] + vb[0] + vb[1] + vb[2]) / 6.0
            sat_samples.append({
                "gap_mm": round(gap * 1000, 2), "area_m2": round(ov, 5),
                "oa": oa, "ma": ma, "ob": ob_, "mb": mb, "uvz": to_uvz(ctr)
            })
    sat_sec = round(time.time() - t_sat, 2)

    # Disconnected floating island check via C++ BVHTree.overlap (tol=18mm)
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
        for f4 in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(0,3,7,4)):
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

    # Glazing obstruction & direct sky leaks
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

    report = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "blend_sha256": sha,
        "sha256_match": sha == EXPECTED_SHA,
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
        "inverted_samples": inv_samples,
        "mesh_inventory": mesh_inv,
        "sat_overlaps_sameN_ge20cm2": sat,
        "sat_top_pairs": dict(sat_by_pair.most_common(12)),
        "sat_samples": sat_samples,
        "sat_seconds": sat_sec,
        "truly_floating_18mm_count": len(floating),
        "truly_floating_18mm_samples": floating[:20],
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
    (OUT_DIR / "inspection_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"R200 AUDIT DONE in {report['audit_seconds']}s | sha_ok={report['sha256_match']} | "
        f"SAT={sat} | inv={total_inverted} | float={len(floating)} | blocked_glaz={len(blocked_glaz)} | "
        f"mirrored_art={len(mirrored_art)} | sky_leaks={len(sky_leaks)} | flat={len(flat_mats)}"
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

    world = bpy.data.worlds.new("VWorld")
    sc.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(150.0)
    bg.inputs["Strength"].default_value = 0.45
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    me = bpy.data.meshes.new("VGround")
    me.from_pydata([uvz_to_world(u, v, -0.04) for u, v in [(-40, -40), (70, -40), (70, 70), (-40, 70)]], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("VGroundMat")
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.15, 0.23, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gob = bpy.data.objects.new("VGround", me)
    sc.collection.objects.link(gob)

    cd = bpy.data.cameras.new("VCam")
    cam = bpy.data.objects.new("VCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam, bg


def render_probe(sc, cam, fname: str, pos, tgt, lens=26.0, samples=32):
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.cycles.samples = samples
    wp, wt = uvz_to_world(*pos), uvz_to_world(*tgt)
    cam.location = wp
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.rotation_euler = (wt - wp).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(RENDERS_DIR / fname)
    bpy.ops.render.render(write_still=True)


def main():
    run_audit()
    sc, cam, bg = setup_render_rig()

    # Exterior verification probes
    bg.inputs["Strength"].default_value = 0.45
    render_probe(sc, cam, "r02_v_ext_01_se_sign_shrubs.png", (38.5, 22.0, 5.8), (28.0, 22.8, 6.2), lens=36.0, samples=36)
    render_probe(sc, cam, "r02_v_ext_02_courtyard_stair_window.png", (19.5, 9.5, 2.2), (12.4, 12.8, 2.0), lens=28.0, samples=36)

    # Interior verification probes
    bg.inputs["Strength"].default_value = 0.25
    int_probes = [
        # Floating mid-landing cutting across courtyard window glass + spear handrails + missing landing guardrail
        ("r02_v_int_01_floating_stair_landing.png", (11.2, 22.5, 5.10), (15.5, 19.2, 5.15), 22.0),
        # Commercial kitchen blocky range, flat black sink slabs, wire faucet & featureless cylinder stockpot
        ("r02_v_int_02_kitchen_blocks.png", (5.0, 22.2, 1.70), (1.2, 19.2, 1.25), 24.0),
        # L3 Landing Study Lounge looking directly into unpartitioned open SW bedroom (zero wall/door!)
        ("r02_v_int_03_l3_open_bedroom_lounge.png", (9.5, 22.2, 8.55), (9.5, 18.0, 8.15), 24.0),
        # L3 Communal Bathroom un-hollowed flat disc sinks + grey stall boxes partially blocking clear windows
        ("r02_v_int_04_l3_bath_stalls_sinks.png", (4.5, 21.6, 8.50), (1.2, 18.2, 8.20), 22.0),
        ("r02_v_int_05_l2_sunroom_piano_fireplace.png", (16.0, 26.8, 5.10), (10.8, 28.0, 4.65), 24.0),
    ]
    for fn, pos, tgt, lens in int_probes:
        render_probe(sc, cam, fn, pos, tgt, lens=lens, samples=32)

    print("ALL 7 R200 REVIEW_R02 INDEPENDENT PROBES RENDERED.")


if __name__ == "__main__":
    main()
