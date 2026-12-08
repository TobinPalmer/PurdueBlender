"""Independent verifier-3 audit & probe renderer for Rank 125: Hi Vine (massing_hi_vine_dbdf0c5) review_r01.
NEVER modifies the saved .blend; only reopens, audits geometry/materials/lights/SAT/glazing, and renders independent Cycles probes.
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_hi_vine_dbdf0c5"
BLEND_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/review_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    if not subject or not clip:
        return []

    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dcx, dcy = a[0] - b[0], a[1] - b[1]
        dpx, dpy = p1[0] - p2[0], p1[1] - p2[1]
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dcx * dpy - dcy * dpx
        if abs(denom) < 1e-12:
            return p2
        return ((n1 * dpx - n2 * dcx) / denom, (n1 * dpy - n2 * dcy) / denom)

    # Ensure clip polygon is CCW
    area2 = 0.0
    for i in range(len(clip)):
        x1, y1 = clip[i]
        x2, y2 = clip[(i + 1) % len(clip)]
        area2 += x1 * y2 - x2 * y1
    if area2 < 0.0:
        clip = list(reversed(clip))

    out = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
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


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def run_sat_coplanar_audit(mesh_objs, max_gap=0.006, min_area=0.004):
    """Exact polygon-level shared-basis center-relative SAT across all non-ground same-facing faces (diff + same, incl. intra-object, NO cap)."""
    faces = []
    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        verts_w = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "<NONE>" for m in me.materials]
        for poly in me.polygons:
            if poly.area < min_area:
                continue
            n = (nm @ poly.normal).normalized()
            pts = [verts_w[vi] for vi in poly.vertices]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            # Skip strictly ground underside or z=0 exterior contact faces only if facing down at z<=0.005
            if abs(c.z) <= 0.005 and n.z < -0.99:
                continue
            mat_name = mats[poly.material_index] if poly.material_index < len(mats) else "<NONE>"
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            zs = [p.z for p in pts]
            faces.append({
                "obj": obj.name,
                "mat": mat_name,
                "n": n,
                "pts": pts,
                "c": c,
                "d": n.dot(c),
                "bb": (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)),
            })

    # Bucket by quantized normal direction (same-facing) + plane distance bin (0.012m bins, check neighbor bins too)
    buckets = defaultdict(list)
    for idx, f in enumerate(faces):
        nx = int(round(f["n"].x * 20))
        ny = int(round(f["n"].y * 20))
        nz = int(round(f["n"].z * 20))
        db = int(math.floor(f["d"] / 0.012))
        buckets[(nx, ny, nz, db)].append(idx)

    diff_hits = []
    same_hits = []
    checked = set()

    def check_pair(i, j):
        if i > j:
            i, j = j, i
        key = (i, j)
        if key in checked:
            return
        checked.add(key)
        fa, fb = faces[i], faces[j]
        if fa["n"].dot(fb["n"]) < 0.995:
            return
        gap = abs(fa["n"].dot(fb["c"] - fa["c"]))
        if gap > max_gap:
            return
        # Fast 3D AABB reject
        ba, bb = fa["bb"], fb["bb"]
        if (ba[1] + max_gap < bb[0] or bb[1] + max_gap < ba[0] or
            ba[3] + max_gap < bb[2] or bb[3] + max_gap < ba[2] or
            ba[5] + max_gap < bb[4] or bb[5] + max_gap < ba[4]):
            return
        # Shared-basis center-relative 2D projection
        n = fa["n"]
        ref = Vector((1, 0, 0)) if abs(n.x) < 0.8 else Vector((0, 1, 0))
        u = n.cross(ref).normalized()
        v = n.cross(u).normalized()
        orig = fa["c"]
        pa2 = [((p - orig).dot(u), (p - orig).dot(v)) for p in fa["pts"]]
        pb2 = [((p - orig).dot(u), (p - orig).dot(v)) for p in fb["pts"]]
        # Fast 2D AABB reject
        ax0, ax1 = min(p[0] for p in pa2), max(p[0] for p in pa2)
        ay0, ay1 = min(p[1] for p in pa2), max(p[1] for p in pa2)
        bx0, bx1 = min(p[0] for p in pb2), max(p[0] for p in pb2)
        by0, by1 = min(p[1] for p in pb2), max(p[1] for p in pb2)
        if ax1 <= bx0 or bx1 <= ax0 or ay1 <= by0 or by1 <= ay0:
            return
        inter = clip_poly_2d(pa2, pb2)
        area = poly_area_2d(inter)
        if area >= min_area:
            rec = {
                "obj_a": fa["obj"], "mat_a": fa["mat"],
                "obj_b": fb["obj"], "mat_b": fb["mat"],
                "gap_mm": round(gap * 1000.0, 2),
                "area_m2": round(area, 4),
                "center": [round(orig.x, 3), round(orig.y, 3), round(orig.z, 3)],
                "normal": [round(n.x, 3), round(n.y, 3), round(n.z, 3)],
            }
            if fa["mat"] != fb["mat"]:
                diff_hits.append(rec)
            else:
                same_hits.append(rec)

    for (nx, ny, nz, db), idxs in buckets.items():
        # Within same bin
        ln = len(idxs)
        for a in range(ln):
            for b in range(a + 1, ln):
                check_pair(idxs[a], idxs[b])
        # Adjacent d-bin (+1)
        nb = buckets.get((nx, ny, nz, db + 1))
        if nb:
            for ia in idxs:
                for ib in nb:
                    check_pair(ia, ib)

    return len(faces), diff_hits, same_hits


def run_glazing_audit(mesh_objs, ray_dist=0.45):
    """4-quadrant + center outward/inward BVH raycast check on exterior glass panes."""
    # Build combined opaque BVH (excluding glass/water/transparent/signage)
    verts = []
    polys = []
    v_off = 0
    glass_panes = []

    def is_glass_mat(name):
        nl = name.lower()
        return ("glass" in nl) and ("shower" not in nl) and ("mirror" not in nl)

    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "" for m in me.materials]
        w_verts = [mw @ v.co for v in me.vertices]
        for poly in me.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else ""
            if is_glass_mat(mname):
                n = (nm @ poly.normal).normalized()
                if abs(n.z) < 0.35 and poly.area >= 0.08:
                    pts = [w_verts[vi] for vi in poly.vertices]
                    glass_panes.append((obj.name, mname, pts, n, poly.area))
            else:
                # Add to opaque BVH (skip interior curtains/thin decals? No, keep all opaque architectural walls!)
                p_idx = []
                for vi in poly.vertices:
                    verts.append(w_verts[vi])
                    p_idx.append(v_off)
                    v_off += 1
                if len(p_idx) >= 3:
                    for k in range(1, len(p_idx) - 1):
                        polys.append((p_idx[0], p_idx[k], p_idx[k + 1]))

    bvh = BVHTree.FromPolygons(verts, polys)
    # Deduplicate double-sided glass box faces by picking outward-most pane per center cluster
    blocked = []
    for obj_name, mname, pts, n, area in glass_panes:
        c = sum(pts, Vector((0, 0, 0))) / len(pts)
        # 5 sample points: center + 4 points halfway toward corners
        samples = [c]
        for k in range(min(4, len(pts))):
            samples.append(c.lerp(pts[k], 0.45))
        hits_fwd = 0
        hits_bwd = 0
        for sp in samples:
            loc, hn, idx, dist = bvh.ray_cast(sp + n * 0.015, n, ray_dist)
            if loc is not None and dist < ray_dist:
                hits_fwd += 1
            loc2, hn2, idx2, dist2 = bvh.ray_cast(sp - n * 0.015, -n, ray_dist)
            if loc2 is not None and dist2 < ray_dist:
                hits_bwd += 1
        # A truly exterior window pane is blocked if BOTH sides hit opaque wall within 0.45m (solid wall behind glass!)
        if hits_fwd >= 4 and hits_bwd >= 4:
            blocked.append({
                "obj": obj_name, "mat": mname,
                "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                "normal": [round(n.x, 3), round(n.y, 3), round(n.z, 3)],
                "area_m2": round(area, 3),
            })
    return len(glass_panes), blocked


def audit_materials():
    glass_shaders = []
    unpacked_images = []
    packed_images = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_images.append(img.name)
        else:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            continue
        nl = m.name.lower()
        if "glass" in nl:
            node_types = [nd.type for nd in m.node_tree.nodes]
            glass_shaders.append({
                "name": m.name,
                "node_types": sorted(set(node_types)),
                "has_raw_bsdf_glass": "BSDF_GLASS" in node_types,
                "has_bsdf_transparent": "BSDF_TRANSPARENT" in node_types,
                "has_layer_weight": "LAYER_WEIGHT" in node_types,
            })
    return {
        "material_count": len(bpy.data.materials),
        "packed_images": sorted(packed_images),
        "unpacked_images": unpacked_images,
        "external_libraries": [lib.filepath for lib in bpy.data.libraries],
        "fonts_external": [f.filepath for f in bpy.data.fonts if f.filepath not in ("<builtin>", "")],
        "glass_shaders": glass_shaders,
    }


def setup_cycles(scene, samples=16, res_x=864, res_y=576, exterior=False):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    if hasattr(scene.cycles, "use_light_tree"):
        scene.cycles.use_light_tree = True
    scene.cycles.max_bounces = 4 if exterior else 6
    scene.cycles.diffuse_bounces = 2 if exterior else 3
    scene.cycles.glossy_bounces = 2 if exterior else 3
    scene.cycles.transmission_bounces = 3 if exterior else 4
    scene.cycles.transparent_max_bounces = 4 if exterior else 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def set_sky(scene, elev_deg=34.0, rot_deg=145.0, strength=0.16):
    w = scene.world
    if w is None:
        w = bpy.data.worlds.new("_AuditWorld")
        scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "MULTIPLE_SCATTERING"
    except Exception:
        sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev_deg)
    sky.sun_rotation = math.radians(rot_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_neutral_ground(scene):
    me = bpy.data.meshes.new("_AuditGround")
    bm = bmesh.new()
    cx, cy, s = 503.5, -130.5, 220.0
    bm.faces.new([
        bm.verts.new((cx - s, cy - s, -0.02)),
        bm.verts.new((cx + s, cy - s, -0.02)),
        bm.verts.new((cx + s, cy + s, -0.02)),
        bm.verts.new((cx - s, cy + s, -0.02)),
    ])
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("_AuditGroundMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.28, 0.28, 0.27, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    me.materials.append(m)
    obj = bpy.data.objects.new("_AuditGround", me)
    scene.collection.objects.link(obj)


def render_probe(scene, fname, loc, tgt, lens=24.0, sky=None):
    if sky is not None:
        set_sky(scene, *sky)
    cd = bpy.data.cameras.new("_ProbeCam")
    cd.type = "PERSP"
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 1000.0
    cam = bpy.data.objects.new("_ProbeCam", cd)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.filepath = os.path.join(RENDERS_DIR, fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    print(f"[PROBE] {fname}")


def main():
    os.makedirs(RENDERS_DIR, exist_ok=True)
    asset_sha = sha256_file(BLEND_PATH)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene

    col_name = f"Asset_{ASSET_ID}"
    root_name = f"AssetRoot_{ASSET_ID}"
    col = bpy.data.collections.get(col_name)
    col_objs = set(col.all_objects) if col else set()
    scene_objs = list(scene.objects)
    stray = [o.name for o in scene_objs if o not in col_objs]
    cameras = [o.name for o in scene_objs if o.type == "CAMERA"]
    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    root_obj = bpy.data.objects.get(root_name)

    bad_lights = []
    for lo in light_objs:
        if lo.visible_camera or lo.visible_glossy or lo.visible_transmission:
            bad_lights.append(lo.name)

    # World bounds across all meshes
    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        for corner in o.bound_box:
            wc = mw @ Vector(corner)
            bmin.x = min(bmin.x, wc.x); bmin.y = min(bmin.y, wc.y); bmin.z = min(bmin.z, wc.z)
            bmax.x = max(bmax.x, wc.x); bmax.y = max(bmax.y, wc.y); bmax.z = max(bmax.z, wc.z)

    mat_audit = audit_materials()
    faces_audited, diff_sat, same_sat = run_sat_coplanar_audit(mesh_objs, max_gap=0.006, min_area=0.004)
    glass_count, blocked_glass = run_glazing_audit(mesh_objs, ray_dist=0.45)

    report = {
        "asset_id": ASSET_ID,
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": asset_sha,
        "scene_name": scene.name,
        "collection_exists": col is not None,
        "root_exists": root_obj is not None,
        "root_location": [round(c, 5) for c in root_obj.location] if root_obj else None,
        "total_objects": len(scene_objs),
        "mesh_count": len(mesh_objs),
        "vertex_count": total_verts,
        "face_count": total_faces,
        "light_count": len(light_objs),
        "bad_visible_lights": bad_lights,
        "stray_objects": stray,
        "camera_objects": cameras,
        "world_bounds_min": [round(bmin.x, 4), round(bmin.y, 4), round(bmin.z, 4)],
        "world_bounds_max": [round(bmax.x, 4), round(bmax.y, 4), round(bmax.z, 4)],
        "world_size_m": [round(bmax.x - bmin.x, 4), round(bmax.y - bmin.y, 4), round(bmax.z - bmin.z, 4)],
        "materials": mat_audit,
        "sat_audit": {
            "max_gap_mm": 6.0,
            "min_area_m2": 0.004,
            "faces_audited": faces_audited,
            "diff_material_count": len(diff_sat),
            "same_material_count": len(same_sat),
            "diff_samples": diff_sat[:15],
            "same_samples": same_sat[:15],
        },
        "glazing_audit": {
            "ray_dist_m": 0.45,
            "panes_audited": glass_count,
            "blocked_count": len(blocked_glass),
            "blocked_samples": blocked_glass[:15],
        },
    }
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(
        f"[AUDIT] SHA={asset_sha[:12]} objs={len(scene_objs)} faces={total_faces} "
        f"diff6={len(diff_sat)} same6={len(same_sat)} blk={len(blocked_glass)}/{glass_count}"
    )

    # Render independent Cycles probes (neutral physical daylight, ZERO added lamps!)
    add_neutral_ground(scene)

    # 3 Exterior close-up probes (neutral sky bg=0.16, native lights off for daylight clarity)
    for lo in light_objs:
        lo.hide_render = True
    setup_cycles(scene, samples=14, res_x=864, res_y=576, exterior=True)
    ext_probes = [
        ("ext_p01_sw_java_signage_close.png", (476.0, -180.0, 3.2), (489.5, -166.5, 6.0), 28.0, (34, 210, 0.16)),
        ("ext_p02_west_vine_retail_signs.png", (468.0, -112.0, 2.8), (483.5, -110.0, 3.6), 24.0, (34, 250, 0.16)),
        ("ext_p03_se_portal_and_2f_deck.png", (536.0, -158.0, 9.5), (512.0, -142.0, 4.5), 26.0, (34, 115, 0.16)),
    ]
    for fn, loc, tgt, lens, sky in ext_probes:
        render_probe(scene, fn, loc, tgt, lens=lens, sky=sky)

    # 7 Interior independent probes (100% native lights enabled, ZERO added lamps!)
    for lo in light_objs:
        lo.hide_render = False
    setup_cycles(scene, samples=16, res_x=864, res_y=576, exterior=False)
    set_sky(scene, 32.0, 155.0, 0.16)
    int_probes = [
        ("int_p01_f1_bottle_shoppe.png",       (484.8, -109.5, 1.70), (492.5, -102.0, 1.40), 22.0),
        ("int_p02_f1_everbowl.png",            (484.8, -125.6, 1.70), (492.0, -118.5, 1.35), 22.0),
        ("int_p03_f1_hotbox_pizza.png",        (484.8, -159.0, 1.70), (495.0, -154.5, 1.35), 22.0),
        ("int_p04_f2_showcase_apt_bath.png",   (489.1, -126.6, 5.65), (490.2, -123.0, 5.20), 20.0),
        ("int_p05_f2_showcase_apt_bedroom.png",(488.3, -126.6, 5.65), (485.8, -123.4, 5.15), 22.0),
        ("int_p06_f2_study_lounge.png",        (503.0, -159.0, 5.65), (506.8, -155.2, 5.25), 22.0),
        ("int_p07_f4_nonshowcase_apt.png",     (485.0, -132.2, 11.85),(487.8, -126.2, 11.35), 22.0),
    ]
    for fn, loc, tgt, lens in int_probes:
        render_probe(scene, fn, loc, tgt, lens=lens)


if __name__ == "__main__":
    main()
