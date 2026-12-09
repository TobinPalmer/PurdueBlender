"""
Comprehensive Technical Gate Verification & Full Render Suite for R192 SAMARA revision_r02.
Ports EVERY strict check from review_r01/inspect_and_render.py (plus strict same-facing SAT breakdown).
Usage:
  blender --background modular/buildings/massing_samara_f6b8e61.blend --python verify_and_render.py -- --audit-only
  blender --background modular/buildings/massing_samara_f6b8e61.blend --python verify_and_render.py
"""
import bpy
import bmesh
import hashlib
import json
import math
import pathlib
import sys
import time
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = pathlib.Path(__file__).resolve().parents[4]
ASSET_ID = "massing_samara_f6b8e61"
BLEND_PATH = ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_DIR = pathlib.Path(__file__).resolve().parent
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"

ANG = math.radians(-63.5)
UX, UY = math.cos(ANG), math.sin(ANG)
VX, VY = -math.sin(ANG), math.cos(ANG)
ANCHOR_X = -246.49671936035156
ANCHOR_Y = 1241.1124267578125


def to_world(lx, ly, z):
    return Vector((ANCHOR_X + UX * lx + VX * ly, ANCHOR_Y + UY * lx + VY * ly, z))


def to_local(w: Vector):
    dx, dy = w.x - ANCHOR_X, w.y - ANCHOR_Y
    return [round(dx * UX + dy * UY, 3), round(dx * VX + dy * VY, 3), round(w.z, 3)]


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        den = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(den) < 1e-15:
            return p2
        return ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)

    output = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = output
        output = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def run_audit():
    t0 = time.time()
    sc = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    blend_sha = sha256_file(BLEND_PATH)

    scene_ok = sc.name == f"Building_{ASSET_ID}"
    collection_ok = col is not None and col.name in sc.collection.children
    all_objs = list(sc.objects)
    col_objs = list(col.all_objects) if col else []
    stray_objs = [o.name for o in all_objs if o not in col_objs]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
    font_dbs = [f.name for f in bpy.data.fonts]
    ext_libs = [l.filepath for l in bpy.data.libraries]

    packed_imgs, unpacked_imgs = [], []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_imgs.append({"name": img.name, "size": list(img.size), "filepath": img.filepath})
        else:
            unpacked_imgs.append({"name": img.name, "filepath": img.filepath})

    lights = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [
        o.name for o in lights
        if (o.visible_camera or o.visible_glossy or o.visible_transmission)
    ]

    meshes = [o for o in col_objs if o.type == "MESH"]
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mesh_inv = []
    inverted_shells = []
    total_closed_shells = 0
    non_manifold_edges_total = 0

    tris = []
    opaque_verts, opaque_polys, opaque_meta = [], [], []
    all_verts, all_polys = [], []
    glazing_panes = []

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        mesh_inv.append({"name": ob.name, "verts": len(me.vertices), "faces": len(me.polygons)})
        for v in me.vertices:
            w = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, w.x), min(mn.y, w.y), min(mn.z, w.z)
            mx.x, mx.y, mx.z = max(mx.x, w.x), max(mx.y, w.y), max(mx.z, w.z)

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        non_manifold_edges_total += sum(1 for e in bm.edges if len(e.link_faces) != 2)

        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            stack, comp = [f], []
            visited.add(f.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            edges = {e for cf in comp for e in cf.edges}
            if all(len(e.link_faces) == 2 for e in edges):
                total_closed_shells += 1
                c0 = mw @ comp[0].verts[0].co
                vol = 0.0
                for cf in comp:
                    vs = [(mw @ v.co) - c0 for v in cf.verts]
                    for i in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-7:
                    pts = [mw @ v.co for cf in comp for v in cf.verts]
                    ctr = sum(pts, Vector()) / len(pts)
                    inverted_shells.append({"obj": ob.name, "faces": len(comp), "vol": round(vol, 6), "local": to_local(ctr)})
        bm.free()

        for p in me.polygons:
            mat = me.materials[p.material_index] if p.material_index < len(me.materials) else None
            mname = mat.name if mat else "NONE"
            is_glass = ("glass" in mname.lower())
            pts = [mw @ me.vertices[vi].co for vi in p.vertices]
            bi_a = len(all_verts)
            all_verts.extend(pts)
            all_polys.append(tuple(range(bi_a, bi_a + len(pts))))
            if not is_glass:
                bi_o = len(opaque_verts)
                opaque_verts.extend(pts)
                opaque_polys.append(tuple(range(bi_o, bi_o + len(pts))))
                opaque_meta.append((ob.name, mname))
            else:
                nrm = (mw.to_3x3() @ p.normal).normalized()
                ctr = sum(pts, Vector()) / len(pts)
                if p.area > 0.04:
                    glazing_panes.append((ob.name, mname, ctr, nrm, pts))
            for k in range(1, len(pts) - 1):
                a, b, c = pts[0], pts[k], pts[k + 1]
                n = (b - a).cross(c - a)
                area = n.length * 0.5
                if area < 1e-6:
                    continue
                n.normalize()
                tmn = Vector((min(a.x, b.x, c.x), min(a.y, b.y, c.y), min(a.z, b.z, c.z)))
                tmx = Vector((max(a.x, b.x, c.x), max(a.y, b.y, c.y), max(a.z, b.z, c.z)))
                tris.append((ob.name, mname, (a, b, c), n, area, tmn, tmx))

    # SAT coplanar overlap audit (BOTH strict same-facing AND abs coplanar!)
    cell = 0.50
    grid = defaultdict(list)
    for idx, (_, _, _, _, _, tmn, tmx) in enumerate(tris):
        ix0, ix1 = math.floor(tmn.x / cell), math.floor(tmx.x / cell)
        iy0, iy1 = math.floor(tmn.y / cell), math.floor(tmx.y / cell)
        iz0, iz1 = math.floor(tmn.z / cell), math.floor(tmx.z / cell)
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    grid[(ix, iy, iz)].append(idx)

    seen_pairs = set()
    sat_strict = {"diff_mat_4mm": 0, "diff_mat_6mm": 0, "cross_obj_same_mat_4mm": 0, "cross_obj_same_mat_6mm": 0, "same_obj_same_mat_4mm": 0, "same_obj_same_mat_6mm": 0}
    sat_abs = {"diff_mat_4mm": 0, "diff_mat_6mm": 0, "cross_obj_same_mat_4mm": 0, "cross_obj_same_mat_6mm": 0, "same_obj_same_mat_4mm": 0, "same_obj_same_mat_6mm": 0}
    sat_strict_samples = []

    for bucket in grid.values():
        nb = len(bucket)
        for i in range(nb):
            ia = bucket[i]
            oa, ma, va, na, _, amn, amx = tris[ia]
            for j in range(i + 1, nb):
                ib = bucket[j]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                ob_, mb, vb, nb_, _, bmn, bmx = tris[ib]
                if (amx.x + 0.007 < bmn.x or bmx.x + 0.007 < amn.x or
                        amx.y + 0.007 < bmn.y or bmx.y + 0.007 < amn.y or
                        amx.z + 0.007 < bmn.z or bmx.z + 0.007 < amn.z):
                    continue
                nd = na.dot(nb_)
                if abs(nd) < 0.996:
                    continue
                gap = max(abs((vb[k] - va[0]).dot(na)) for k in range(3))
                if gap > 0.006:
                    continue
                ref = Vector((1, 0, 0)) if abs(na.x) < 0.8 else Vector((0, 1, 0))
                u = na.cross(ref).normalized()
                v = na.cross(u).normalized()
                pa = [((p - va[0]).dot(u), (p - va[0]).dot(v)) for p in va]
                pb = [((p - va[0]).dot(u), (p - va[0]).dot(v)) for p in vb]
                if (pa[1][0] - pa[0][0]) * (pa[2][1] - pa[0][1]) - (pa[1][1] - pa[0][1]) * (pa[2][0] - pa[0][0]) < 0:
                    pa.reverse()
                if (pb[1][0] - pb[0][0]) * (pb[2][1] - pb[0][1]) - (pb[1][1] - pb[0][1]) * (pb[2][0] - pb[0][0]) < 0:
                    pb.reverse()
                ov_area = poly_area_2d(clip_poly_2d(pa, pb))
                if ov_area < 0.001:
                    continue
                cat = "diff_mat" if ma != mb else ("cross_obj_same_mat" if oa != ob_ else "same_obj_same_mat")
                sat_abs[f"{cat}_6mm"] += 1
                if gap <= 0.004:
                    sat_abs[f"{cat}_4mm"] += 1
                if nd > 0.996:
                    sat_strict[f"{cat}_6mm"] += 1
                    if gap <= 0.004:
                        sat_strict[f"{cat}_4mm"] += 1
                    if len(sat_strict_samples) < 25:
                        ctr = (va[0] + va[1] + va[2] + vb[0] + vb[1] + vb[2]) / 6.0
                        sat_strict_samples.append({
                            "cat": cat, "gap_mm": round(gap * 1000, 2), "area": round(ov_area, 5),
                            "obj_a": oa, "mat_a": ma, "obj_b": ob_, "mat_b": mb, "local": to_local(ctr),
                        })

    bvh_opaque = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    bvh_all = BVHTree.FromPolygons(all_verts, all_polys)

    # Floating furniture/fixture island audit (>18mm and >25mm)
    floating_18, floating_25 = [], []
    furn_objs = [o for o in meshes if any(k in o.name.lower() for k in ("furn", "interior", "decor", "fixture", "accessor", "kitchen", "bath"))]
    for ob in furn_objs:
        me = ob.data
        mw = ob.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            stack, comp = [f], []
            visited.add(f.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            pts = [mw @ v.co for cf in comp for v in cf.verts]
            zmin, zmax = min(p.z for p in pts), max(p.z for p in pts)
            if zmin < 0.08:
                continue
            xs, ys = [p.x for p in pts], [p.y for p in pts]
            cx, cy, cz = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys)), 0.5 * (zmin + zmax)
            min_gap = 999.0
            dx, dy = max(0.01, (max(xs) - min(xs)) * 0.35), max(0.01, (max(ys) - min(ys)) * 0.35)
            for ox, oy in [(cx, cy), (cx - dx, cy), (cx + dx, cy), (cx, cy - dy), (cx, cy + dy)]:
                hit = bvh_all.ray_cast(Vector((ox, oy, zmin - 0.002)), Vector((0, 0, -1)), 5.0)
                if hit[0] is not None:
                    min_gap = min(min_gap, hit[3] + 0.002)
            hit_u = bvh_all.ray_cast(Vector((cx, cy, zmax + 0.002)), Vector((0, 0, 1)), 2.0)
            if hit_u[0] is not None:
                min_gap = min(min_gap, hit_u[3] + 0.002)
            for dvec in (Vector((UX, UY, 0)), Vector((-UX, -UY, 0)), Vector((VX, VY, 0)), Vector((-VX, -VY, 0))):
                start = Vector((cx, cy, cz))
                proj = max((p - start).dot(dvec) for p in pts)
                h = bvh_all.ray_cast(start + dvec * (proj + 0.002), dvec, 1.5)
                if h[0] is not None:
                    min_gap = min(min_gap, h[3] + 0.002)
            if min_gap > 0.018:
                mats_used = list({me.materials[cf.material_index].name for cf in comp if cf.material_index < len(me.materials) and me.materials[cf.material_index]})
                rec = {"obj": ob.name, "mats": mats_used[:3], "gap_mm": round(min_gap * 1000.0, 1), "zmin": round(zmin, 3), "zmax": round(zmax, 3), "local": to_local(Vector((cx, cy, cz)))}
                floating_18.append(rec)
                if min_gap > 0.025:
                    floating_25.append(rec)
        bm.free()

    # Blocked glazing audit
    blocked_glazing = []
    for obn, mn_, ctr, nrm, pts in glazing_panes:
        h_pos = bvh_opaque.ray_cast(ctr + nrm * 0.015, nrm, 0.25)
        h_neg = bvh_opaque.ray_cast(ctr - nrm * 0.015, -nrm, 0.25)
        if h_pos[0] is not None and h_neg[0] is not None:
            blocked_glazing.append({"obj": obn, "local": to_local(ctr)})

    # Direct sky leaks from lights
    sky_leaks = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for lobj in lights:
        lp = lobj.matrix_world.translation
        leak_hits = 0
        for k in range(128):
            y = 0.05 + 0.94 * (k + 0.5) / 128.0
            r = math.sqrt(max(0.0, 1.0 - y * y))
            th = golden * k
            d = Vector((math.cos(th) * r, math.sin(th) * r, y)).normalized()
            if bvh_all.ray_cast(lp, d, 50.0)[0] is None:
                leak_hits += 1
        if leak_hits > 0:
            sky_leaks.append({"light": lobj.name, "local": to_local(lp), "upward_leak_rays": leak_hits})

    # Flat shader audit
    used_mats = {m for ob in meshes for m in ob.data.materials if m}
    flat_mats, pbr_mats, glass_emiss_mats = [], [], []
    for m in sorted(used_mats, key=lambda x: x.name):
        if not m.use_nodes or not m.node_tree:
            flat_mats.append(m.name)
            continue
        nodes = m.node_tree.nodes
        types = {n.type for n in nodes}
        if "EMISSION" in types or "BSDF_TRANSPARENT" in types or "BSDF_GLASS" in types or "glass" in m.name.lower():
            glass_emiss_mats.append(m.name)
            continue
        has_tex_or_proc = any(t in types for t in ("TEX_IMAGE", "TEX_NOISE", "TEX_MUSGRAVE", "TEX_VORONOI", "TEX_WAVE", "TEX_BRICK", "TEX_CHECKER", "TEX_GRADIENT", "BUMP", "NORMAL_MAP"))
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        linked = 0
        if bsdf:
            for inp_name in ("Base Color", "Roughness", "Normal", "Metallic", "Emission Color"):
                if inp_name in bsdf.inputs and bsdf.inputs[inp_name].is_linked:
                    linked += 1
            if "Emission Strength" in bsdf.inputs and bsdf.inputs["Emission Strength"].default_value > 0.05:
                glass_emiss_mats.append(m.name)
                continue
        if has_tex_or_proc and linked >= 1:
            pbr_mats.append(m.name)
        else:
            flat_mats.append(m.name)

    # Negative UV signed area audit (across ALL faces!)
    neg_uv_all = 0
    neg_uv_art = []
    for ob in meshes:
        me = ob.data
        uv_layer = me.uv_layers.active
        if not uv_layer:
            continue
        for p in me.polygons:
            uvs = [uv_layer.data[li].uv for li in p.loop_indices]
            if len(uvs) >= 3:
                area_uv = sum((uvs[i] - uvs[0]).x * (uvs[i + 1] - uvs[0]).y - (uvs[i] - uvs[0]).y * (uvs[i + 1] - uvs[0]).x for i in range(1, len(uvs) - 1))
                if area_uv < -1e-6:
                    neg_uv_all += 1
                    mat = me.materials[p.material_index] if p.material_index < len(me.materials) else None
                    if mat and any(k in mat.name.lower() for k in ("screen", "rug", "runner", "art", "japanese")):
                        neg_uv_art.append({"obj": ob.name, "mat": mat.name, "area": round(area_uv, 5)})

    report = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "blend_sha256": blend_sha,
        "blender_version": bpy.app.version_string,
        "scene_ok": scene_ok,
        "collection_ok": collection_ok,
        "stray_objects": stray_objs,
        "cameras": cameras,
        "font_objects": font_objs,
        "font_datablocks": font_dbs,
        "external_libraries": ext_libs,
        "packed_images_count": len(packed_imgs),
        "unpacked_images_count": len(unpacked_imgs),
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "bounds_world_m": [[round(mn.x, 4), round(mx.x, 4)], [round(mn.y, 4), round(mx.y, 4)], [round(mn.z, 4), round(mx.z, 4)]],
        "total_verts": sum(m["verts"] for m in mesh_inv),
        "total_faces": sum(m["faces"] for m in mesh_inv),
        "total_closed_shells": total_closed_shells,
        "inverted_closed_shells_count": len(inverted_shells),
        "non_manifold_edges_total": non_manifold_edges_total,
        "sat_strict_same_facing": sat_strict,
        "sat_strict_samples": sat_strict_samples,
        "sat_abs_coplanar": sat_abs,
        "floating_18mm_count": len(floating_18),
        "floating_25mm_count": len(floating_25),
        "floating_18mm_samples": floating_18[:30],
        "glazing_panes_checked": len(glazing_panes),
        "blocked_glazing_count": len(blocked_glazing),
        "direct_sky_leaks_count": len(sky_leaks),
        "direct_sky_leaks": sky_leaks,
        "pbr_summary": {"total": len(used_mats), "pbr_or_textured": len(pbr_mats), "glass_or_emissive": len(glass_emiss_mats), "flat": len(flat_mats), "flat_names": flat_mats},
        "neg_uv_all_faces": neg_uv_all,
        "neg_uv_art_panels": len(neg_uv_art),
        "audit_seconds": round(time.time() - t0, 2),
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("=" * 72)
    print(f"R192 SAMARA revision_r02 TECHNICAL GATE AUDIT ({report['audit_seconds']}s)")
    print(f"  SHA-256:            {blend_sha}")
    print(f"  Scene/Coll OK:      {scene_ok} / {collection_ok} | Stray={len(stray_objs)} | Cams={len(cameras)} | ExtLibs={len(ext_libs)}")
    print(f"  Bounds Z:           [{round(mn.z, 4)}, {round(mx.z, 4)}] m")
    print(f"  Packed Images:      {len(packed_imgs)} (unpacked={len(unpacked_imgs)})")
    print(f"  Inverted Shells:    {len(inverted_shells)} / {total_closed_shells}")
    print(f"  SAT Strict (4/6mm): {sat_strict}")
    print(f"  SAT Abs (4/6mm):    {sat_abs}")
    print(f"  Floating >18/>25mm: {len(floating_18)} / {len(floating_25)}")
    print(f"  Blocked Glazing:    {len(blocked_glazing)} / {len(glazing_panes)}")
    print(f"  Direct Sky Leaks:   {len(sky_leaks)}")
    print(f"  Flat 2-Node Mats:   {len(flat_mats)} (total={len(used_mats)})")
    print(f"  Neg-UV Faces (all): {neg_uv_all} (art={len(neg_uv_art)})")
    print("=" * 72)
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
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("SamaraRenderWorld")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(140.0)
    bg.inputs["Strength"].default_value = 0.50
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Exterior lush woodland lawn ground plane (for preview renders only — never saved!)
    me = bpy.data.meshes.new("PreviewGround")
    me.from_pydata([to_world(x, y, -0.004) for x, y in [(-30, -30), (30, -30), (30, 30), (-30, 30)]], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("PreviewGroundMat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gob = bpy.data.objects.new("PreviewGround", me)
    sc.collection.objects.link(gob)

    cd = bpy.data.cameras.new("PreviewCam")
    cam = bpy.data.objects.new("PreviewCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam, bg


def render_cam(sc, cam, out_path: pathlib.Path, loc_l, tgt_l, lens=28.0, samples=48, res=(1280, 800), ortho_scale=None):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.cycles.samples = samples
    wl, wt = to_world(*loc_l), to_world(*tgt_l)
    cam.location = wl
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens
    cam.rotation_euler = (wt - wl).to_track_quat("-Z", "Y").to_euler()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    report = run_audit()
    if audit_only:
        return

    sc, cam, bg = setup_render_rig()
    # 1. EXTERIOR RENDERS (including exact verifier-2 probe angles!)
    bg.inputs["Strength"].default_value = 0.50
    ext_shots = [
        ("ext_01_street_approach_hero.png", (6.2, -16.5, 2.45), (-0.8, -2.5, 1.85), 28.0),
        ("ext_02_entry_canopy_detail.png", (4.2, -8.5, 2.15), (1.3, -3.5, 2.15), 36.0),
        ("ext_03_garden_pergola_hero.png", (18.5, 13.5, 3.10), (5.0, 2.5, 1.90), 28.0),
        ("ext_04_dining_mitered_nw.png", (-6.0, 13.5, 2.80), (0.8, 6.8, 1.80), 28.0),
        ("ext_05_study_wsw_facade.png", (-8.8, -9.2, 1.85), (-6.8, -3.5, 1.65), 28.0),
        ("ext_06_se_living_terrace.png", (17.5, -7.5, 2.40), (7.5, 0.5, 1.80), 28.0),
        ("ext_07_aerial_overview.png", (18.0, -18.0, 18.0), (0.0, 0.5, 1.5), 32.0),
    ]
    for fn, loc, tgt, lens in ext_shots:
        render_cam(sc, cam, EXT_DIR / fn, loc, tgt, lens=lens, samples=48)

    # 2. INTERIOR RENDERS (ALL 11 ROOMS + exact verifier-2 close-up probes!)
    bg.inputs["Strength"].default_value = 0.35
    int_shots = [
        ("int_01_living_hero_fireplace.png", (8.4, 2.4, 1.55), (1.4, 1.2, 1.35), 22.0),
        ("int_02_living_close_hearth.png", (6.5, 1.0, 1.55), (2.2, 2.8, 1.30), 24.0),
        ("int_03_living_banquette_gallery.png", (2.0, 2.2, 1.65), (7.2, -1.6, 1.35), 22.0),
        ("int_04_dining_mitered_chairs.png", (2.8, 5.2, 1.70), (-0.5, 7.6, 1.45), 24.0),
        ("int_05_dining_japanese_screen.png", (-1.8, 5.3, 1.70), (1.8, 7.6, 1.55), 24.0),
        ("int_06_kitchen_detail.png", (-1.2, 4.4, 1.75), (-1.4, 1.6, 1.30), 20.0),
        ("int_07_utility_room.png", (-1.3, 0.5, 1.75), (-0.2, -1.1, 1.20), 18.0),
        ("int_08_hall_bath.png", (-3.9, -1.4, 1.75), (-2.8, -3.1, 1.15), 18.0),
        ("int_09_master_bath.png", (-7.1, 1.4, 1.75), (-7.9, 3.6, 1.20), 18.0),
        ("int_10_master_bedroom.png", (-6.2, 2.2, 1.75), (-3.2, 3.4, 1.65), 22.0),
        ("int_11_guest_bedroom_jamb.png", (-10.0, 0.8, 1.75), (-10.6, 3.6, 1.65), 24.0),
        ("int_12_study_interior.png", (-9.2, -0.9, 1.75), (-6.2, -2.4, 1.30), 20.0),
    ]
    for fn, loc, tgt, lens in int_shots:
        render_cam(sc, cam, INT_DIR / fn, loc, tgt, lens=lens, samples=48)

    # 3. ARCHITECTURAL PLAN CUTAWAY (hide roofs & copper fascia to expose ALL 11 rooms!)
    for name in ("Samara_Roofs_Soffits_Pergola", "Samara_Copper_Fascia_And_Chimney"):
        ob = bpy.data.objects.get(name)
        if ob:
            ob.hide_render = True
    bg.inputs["Strength"].default_value = 0.45
    render_cam(sc, cam, INT_DIR / "int_13_plan_cutaway_all_rooms.png", (0.2, 0.5, 22.0), (0.2, 0.5, 0.5), samples=48, res=(1440, 1080), ortho_scale=28.0)
    render_cam(sc, cam, INT_DIR / "int_14_iso_cutaway_interior.png", (14.5, -14.5, 14.5), (-0.5, 1.5, 1.0), lens=32.0, samples=48)
    print("ALL 21 R192 revision_r02 RENDERS COMPLETE!")


if __name__ == "__main__":
    main()
