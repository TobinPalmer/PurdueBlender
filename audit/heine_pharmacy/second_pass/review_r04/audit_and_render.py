import os
import sys
import json
import math
import hashlib
import bpy
import bmesh
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.getcwd())
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", "heine_pharmacy.blend")
MANIFEST_PATH = os.path.join(REPO_ROOT, "modular", "manifest.json")
OUT_DIR = os.path.abspath(os.path.join(REPO_ROOT, "audit", "heine_pharmacy", "second_pass", "review_r04"))
REND_DIR = os.path.abspath(os.path.join(OUT_DIR, "renders"))
os.makedirs(REND_DIR, exist_ok=True)

ASSET_COL = "Asset_heine_pharmacy"

# Diagonal main-wing local frame from RHPH building geometry
V4 = Vector((15.511, 33.991, 0.0))
V5 = Vector((36.169, 8.369, 0.0))
V6 = Vector((6.529, -15.552, 0.0))
U_SE = (V5 - V4).normalized()   # along NE facade (NW -> SE)
U_SW = (V6 - V5).normalized()   # into building (NE -> SW)
ORIGIN = V4


def diag_pt(s_sw, s_nw, z):
    return ORIGIN + U_SW * s_sw + U_SE * s_nw + Vector((0.0, 0.0, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_geometry_audit():
    sha = sha256_file(BLEND_PATH)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)

    col = bpy.data.collections.get(ASSET_COL)
    col_objs = list(col.all_objects) if col else []
    scene_objs = list(bpy.context.scene.objects)
    col_set = set(col_objs)
    stray = [o.name for o in scene_objs if o not in col_set]

    ext_imgs = [img.name for img in bpy.data.images if not img.packed_file and img.filepath]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    mesh_objs = [o for o in col_objs if o.type == 'MESH']
    light_objs = [o for o in col_objs if o.type == 'LIGHT']
    empty_objs = [o for o in col_objs if o.type == 'EMPTY']

    # World bounding box of all mesh objects in Asset_heine_pharmacy
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        for corner in o.bound_box:
            wc = o.matrix_world @ Vector(corner)
            mn.x = min(mn.x, wc.x); mn.y = min(mn.y, wc.y); mn.z = min(mn.z, wc.z)
            mx.x = max(mx.x, wc.x); mx.y = max(mx.y, wc.y); mx.z = max(mx.z, wc.z)
    size = mx - mn

    # Manifest lookup
    manifest_info = None
    if os.path.exists(MANIFEST_PATH):
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            m = json.load(f)
        entries = m.get("buildings", m.get("assets", []))
        if isinstance(entries, dict):
            entries = list(entries.values())
        for e in entries:
            if isinstance(e, dict) and ("heine" in str(e.get("id", "")).lower() or "heine" in str(e.get("asset_file", "")).lower()):
                manifest_info = e
                break

    # Spatial bucket coplanar Z-fighting check (both different-material AND same-material!)
    buckets = {}
    glass_faces = []
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        for p in me.polygons:
            if p.area < 0.005:
                continue
            n = (nm @ p.normal).normalized()
            c = mw @ p.center
            d = n.dot(c)
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if "glass" in mname.lower() and ("ext" in o.name.lower() or "window" in o.name.lower() or "facade" in o.name.lower() or "wall" in o.name.lower() or "glass" in o.name.lower()):
                if abs(n.z) < 0.35 and p.area > 0.15:
                    glass_faces.append((c, n, p.area, o.name, mname))
            # Quantize plane (normal + d)
            key = (round(n.x, 1), round(n.y, 1), round(n.z, 1), round(d * 50.0))
            buckets.setdefault(key, []).append((o.name, mname, c, n, p.area))

    diff_mat_overlaps = 0
    same_mat_overlaps = 0
    diff_samples = []
    same_samples = []
    for key, items in buckets.items():
        if len(items) < 2 or len(items) > 400:
            continue
        for i in range(len(items)):
            oa, ma, ca, na, aa = items[i]
            for j in range(i + 1, len(items)):
                ob, mb, cb, nb, ab = items[j]
                if oa == ob:
                    continue
                if na.dot(nb) < 0.995:
                    continue
                dist_plane = abs((cb - ca).dot(na))
                if dist_plane > 0.006:
                    continue
                # Check center proximity relative to smaller face radius
                r_min = math.sqrt(min(aa, ab) / math.pi)
                r_max = math.sqrt(max(aa, ab) / math.pi)
                dist_xy = ((cb - ca) - na * ((cb - ca).dot(na))).length
                if dist_xy < max(0.08, r_min * 0.75) and dist_xy < r_max + r_min * 0.5:
                    if ma != mb:
                        diff_mat_overlaps += 1
                        if len(diff_samples) < 15:
                            diff_samples.append(f"{oa}[{ma}] vs {ob}[{mb}] @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) dist={dist_plane:.4f}")
                    else:
                        same_mat_overlaps += 1
                        if len(same_samples) < 15:
                            same_samples.append(f"{oa}[{ma}] vs {ob}[{mb}] @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) dist={dist_plane:.4f}")

    # Check blocked exterior glass (opaque wall right behind exterior glazing)
    deps = bpy.context.evaluated_depsgraph_get()
    blocked_glass = 0
    blocked_samples = []
    for c, n, area, oname, mname in glass_faces:
        hit, loc, _, _, hit_obj, _ = bpy.context.scene.ray_cast(deps, c - n * 0.03, -n, distance=0.14)
        if hit and hit_obj and hit_obj.name != oname:
            # Check material of hit_obj (skip glass/mullions)
            blocked_glass += 1
            if len(blocked_samples) < 12:
                blocked_samples.append(f"{oname}[{mname}] @ ({c.x:.2f},{c.y:.2f},{c.z:.2f}) -> {hit_obj.name} d={(loc-c).length:.3f}")

    # Collect object names and material names for inspection
    mat_names = sorted([m.name for m in bpy.data.materials])
    obj_summary = sorted([(o.name, o.type, len(o.data.polygons) if o.type == 'MESH' else 0) for o in col_objs])

    report = {
        "asset_path": "modular/buildings/heine_pharmacy.blend",
        "asset_sha256": sha,
        "collection_found": col is not None,
        "collection_name": ASSET_COL,
        "collection_objects": len(col_objs),
        "scene_objects": len(scene_objs),
        "stray_objects": stray,
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "empty_objects": len(empty_objs),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "bbox_min": [round(mn.x, 3), round(mn.y, 3), round(mn.z, 3)],
        "bbox_max": [round(mx.x, 3), round(mx.y, 3), round(mx.z, 3)],
        "bbox_size": [round(size.x, 3), round(size.y, 3), round(size.z, 3)],
        "manifest_entry": manifest_info,
        "exterior_glass_faces_tested": len(glass_faces),
        "diff_mat_coplanar_overlaps": diff_mat_overlaps,
        "same_mat_coplanar_overlaps": same_mat_overlaps,
        "diff_overlap_samples": diff_samples,
        "same_overlap_samples": same_samples,
        "blocked_glass_hits": blocked_glass,
        "blocked_glass_samples": blocked_samples,
        "materials": mat_names,
        "objects": obj_summary,
    }
    with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("GEOM_AUDIT_DONE:", json.dumps({k: v for k, v in report.items() if k not in ("objects", "materials")}, indent=2))
    return report


def setup_cycles(res=960, samples=20):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res
    sc.render.resolution_y = int(res * 0.72)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("_VERIF_SKY")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(130.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Ground plane for exterior views
    bpy.ops.mesh.primitive_plane_add(size=260.0, location=(0.0, 0.0, -0.02))
    gp = bpy.context.active_object
    gp.name = "_VERIF_GROUND"
    gm = bpy.data.materials.new("_VERIF_GroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

    cam_d = bpy.data.cameras.new("_VERIF_CAM")
    cam = bpy.data.objects.new("_VERIF_CAM", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam, gp, bg


def point_cam(cam, loc, tgt, lens=28.0):
    cam.location = Vector(loc)
    direction = Vector(tgt) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.08
    cam.data.clip_end = 500.0


def render_views(sc, cam, gp, bg):
    # --- 1. Neutral-exposure exterior verification views ---
    sc.view_settings.exposure = 0.0
    bg.inputs["Strength"].default_value = 0.16
    gp.hide_render = False

    ext_views = [
        # NE Stadium Mall Drive eye-level matched to purdue_events_heine.jpg & heine_exterior_2023.jpg
        ("ext_ne_facade.png", diag_pt(-32.0, 15.0, 2.3), diag_pt(0.0, 16.5, 9.2), 26.0),
        # Close-up of NE 5-bay arcade & precast entablature + window stacks
        ("ext_ne_arcade_closeup.png", diag_pt(-17.0, 16.5, 3.8), diag_pt(0.0, 16.5, 5.5), 32.0),
        # SE Pharmacy Mall oblique (10 stacks + SE 5-bay arcade + curved auditorium)
        ("ext_se_mall.png", (38.0, -44.0, 14.0), (10.0, -8.0, 8.5), 28.0),
        # SW Curved Auditorium + RHPH 164 South Wall Opening + 5-story Commons curve
        ("ext_sw_auditorium.png", (-40.0, -56.0, 16.0), (-14.0, -16.0, 6.8), 28.0),
        # West University St 3-story white TPO wing + vestibule
        ("ext_west_wing.png", (-66.0, -14.0, 13.0), (-26.0, -4.0, 7.2), 30.0),
        # NW oblique (NW brick wall + parapet corners + courtyard)
        ("ext_nw_oblique.png", (-34.0, 48.0, 18.0), (0.0, 8.0, 9.5), 28.0),
        # North-up roof aerial (check charcoal EPDM albedo, parapet corners, mechanicals)
        ("ext_roof_full.png", (0.0, -22.0, 108.0), (0.0, 0.0, 10.0), 42.0),
    ]
    for fname, loc, tgt, lens in ext_views:
        point_cam(cam, loc, tgt, lens=lens)
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)

    # --- 2. 100%-native interior probe views (ZERO added interior lights!) ---
    sc.view_settings.exposure = 0.70
    int_probes = [
        ("probe_01_commons_atrium.png", (-19.8, -8.2, 5.45), (-3.8, -10.0, 6.2), 21.0),
        ("probe_02_commons_stair_detail.png", (-4.4, -10.8, 5.45), (-14.5, -3.4, 6.8), 22.0),
        ("probe_03_commons_branding.png", (-5.5, -2.8, 5.30), (-4.2, 1.4, 5.20), 21.0),
        ("probe_04_f2_classroom.png", diag_pt(21.8, 4.6, 5.35), diag_pt(10.0, 2.8, 5.00), 22.0),
        ("probe_05_f1_lobby.png", diag_pt(1.8, 16.4, 1.65), diag_pt(11.0, 16.4, 1.55), 22.0),
        ("probe_06_f1_pharmacy_118.png", diag_pt(6.4, 23.6, 1.65), diag_pt(1.6, 28.5, 1.50), 22.0),
        ("probe_07_f1_auditorium_172.png", (-3.8, -20.2, 2.60), (-10.2, -29.5, 1.50), 21.0),
        ("probe_08_f1_lecture_164.png", (-22.8, -23.1, 2.45), (-22.8, -31.8, 1.55), 22.0),
        ("probe_09_f4_chem_lab.png", diag_pt(10.2, 1.8, 12.85), diag_pt(18.5, 4.4, 12.35), 22.0),
        ("probe_10_stairwell_1s03.png", diag_pt(12.2, 22.8, 1.65), diag_pt(14.8, 20.5, 2.45), 21.0),
    ]
    for fname, loc, tgt, lens in int_probes:
        point_cam(cam, loc, tgt, lens=lens)
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)

    # --- 3. Independent cutaway plans for F1 and F2 ---
    gp.hide_render = True
    sc.view_settings.exposure = -0.15
    col = bpy.data.collections[ASSET_COL]
    mesh_objs = [o for o in col.all_objects if o.type == 'MESH']
    for fname, z_cut, loc, tgt in [
        ("probe_cut_f1.png", 3.05, (0.0, -5.0, 82.0), (0.0, -5.0, 0.0)),
        ("probe_cut_f2.png", 6.75, (0.0, -2.0, 80.0), (0.0, -2.0, 3.72)),
    ]:
        tmp_objs = []
        for o in mesh_objs:
            o.hide_render = True
            me_copy = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(me_copy)
            bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
            bm.to_mesh(me_copy)
            bm.free()
            co = bpy.data.objects.new(f"_VCUT_{o.name}", me_copy)
            sc.collection.objects.link(co)
            tmp_objs.append(co)
        point_cam(cam, loc, tgt, lens=36.0)
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)
        for co in tmp_objs:
            me = co.data
            bpy.data.objects.remove(co, do_unlink=True)
            bpy.data.meshes.remove(me)
        for o in mesh_objs:
            o.hide_render = False


def main():
    run_geometry_audit()
    sc, cam, gp, bg = setup_cycles(res=960, samples=20)
    render_views(sc, cam, gp, bg)
    print("ALL_RENDERS_DONE")


if __name__ == "__main__":
    main()
