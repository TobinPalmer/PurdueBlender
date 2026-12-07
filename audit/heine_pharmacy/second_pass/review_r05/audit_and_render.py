import os
import json
import math
import hashlib
import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.getcwd())
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", "heine_pharmacy.blend")
OUT_DIR = os.path.abspath(os.path.join(REPO_ROOT, "audit", "heine_pharmacy", "second_pass", "review_r05"))
REND_DIR = os.path.abspath(os.path.join(OUT_DIR, "renders"))
os.makedirs(REND_DIR, exist_ok=True)

ASSET_COL = "Asset_heine_pharmacy"
V4 = Vector((15.511, 33.991, 0.0))
V5 = Vector((36.169, 8.369, 0.0))
V6 = Vector((6.529, -15.552, 0.0))
U_SE = (V5 - V4).normalized()
U_SW = (V6 - V5).normalized()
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
    packed_imgs = sorted([img.name for img in bpy.data.images if img.packed_file])
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    mesh_objs = [o for o in col_objs if o.type == 'MESH']
    light_objs = [o for o in col_objs if o.type == 'LIGHT']
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy]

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

    # Coplanar overlap audit (diff-mat & same-mat) + vision glazing check
    buckets = {}
    vision_glass = []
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
            if mname == "RHPH_Exterior_Glazing" and abs(n.z) < 0.35 and p.area > 0.15:
                vision_glass.append((c, n, p.area, o.name, mname))
            key = (round(n.x, 1), round(n.y, 1), round(n.z, 1), round(d * 50.0))
            buckets.setdefault(key, []).append((o.name, mname, c, n, p.area))

    diff_overlaps = 0
    same_overlaps = 0
    diff_samples = []
    same_samples = []
    for items in buckets.values():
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
                r_min = math.sqrt(min(aa, ab) / math.pi)
                r_max = math.sqrt(max(aa, ab) / math.pi)
                dist_xy = ((cb - ca) - na * ((cb - ca).dot(na))).length
                if dist_xy < max(0.08, r_min * 0.75) and dist_xy < r_max + r_min * 0.5:
                    if ma != mb:
                        diff_overlaps += 1
                        if len(diff_samples) < 12:
                            diff_samples.append(f"{oa}[{ma}] vs {ob}[{mb}] @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f})")
                    else:
                        same_overlaps += 1
                        if len(same_samples) < 12:
                            same_samples.append(f"{oa}[{ma}] vs {ob}[{mb}] @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f})")

    deps = bpy.context.evaluated_depsgraph_get()
    blocked_vision = 0
    blocked_samples = []
    for c, n, area, oname, mname in vision_glass:
        hit, loc, _, _, hit_obj, _ = bpy.context.scene.ray_cast(deps, c - n * 0.03, -n, distance=0.14)
        if hit and hit_obj and hit_obj.name != oname:
            blocked_vision += 1
            if len(blocked_samples) < 10:
                blocked_samples.append(f"{oname} @ ({c.x:.2f},{c.y:.2f},{c.z:.2f}) -> {hit_obj.name} d={(loc-c).length:.3f}")

    report = {
        "asset_path": "modular/buildings/heine_pharmacy.blend",
        "asset_sha256": sha,
        "scene_name": bpy.context.scene.name,
        "collection_found": col is not None,
        "collection_name": ASSET_COL,
        "collection_objects": len(col_objs),
        "scene_objects": len(scene_objs),
        "stray_objects": stray,
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "bad_lights": bad_lights,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "packed_images": packed_imgs,
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "bbox_min": [round(mn.x, 3), round(mn.y, 3), round(mn.z, 3)],
        "bbox_max": [round(mx.x, 3), round(mx.y, 3), round(mx.z, 3)],
        "bbox_size": [round(size.x, 3), round(size.y, 3), round(size.z, 3)],
        "vision_glass_faces_tested": len(vision_glass),
        "blocked_vision_glass_hits": blocked_vision,
        "blocked_vision_samples": blocked_samples,
        "diff_mat_coplanar_overlaps": diff_overlaps,
        "same_mat_coplanar_overlaps": same_overlaps,
        "diff_overlap_samples": diff_samples,
        "same_overlap_samples": same_samples,
    }
    with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("RHPH_R05_AUDIT_DONE:", json.dumps(report, indent=2))
    return report


def render_suite():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 12
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x = 768
    sc.render.resolution_y = 552
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("_RHPH_R05_VSKY")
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

    bpy.ops.mesh.primitive_plane_add(size=260.0, location=(0.0, 0.0, -0.02))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("_RHPH_R05_VG")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

    cam_d = bpy.data.cameras.new("_RHPH_R05_VCAM")
    cam = bpy.data.objects.new("_RHPH_R05_VCAM", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shoot(fname, loc, tgt, lens=28.0):
        cam.location = Vector(loc)
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).normalized().to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        cam.data.clip_start = 0.08
        cam.data.clip_end = 500.0
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)

    # Neutral daylight exterior views
    for fname, loc, tgt, lens in [
        ("ext_ne_facade.png", diag_pt(-32.0, 15.0, 2.3), diag_pt(0.0, 16.5, 9.2), 26.0),
        ("ext_se_mall.png", (38.0, -44.0, 14.0), (10.0, -8.0, 8.5), 28.0),
        ("ext_sw_auditorium.png", (-40.0, -56.0, 16.0), (-14.0, -16.0, 6.8), 28.0),
        ("ext_west_wing.png", (-66.0, -14.0, 13.0), (-26.0, -4.0, 7.2), 30.0),
        ("ext_roof_full.png", (0.0, -22.0, 108.0), (0.0, 0.0, 10.0), 42.0),
    ]:
        shoot(fname, loc, tgt, lens)

    # 100%-native interior probe views (ZERO added interior lights!)
    sc.view_settings.exposure = 0.70
    for fname, loc, tgt, lens in [
        ("probe_01_commons_atrium.png", (-20.4, -7.8, 5.45), (-3.5, -10.5, 6.4), 20.0),
        ("probe_02_commons_branding.png", (-5.4, -2.6, 5.35), (-4.2, 1.4, 5.25), 20.0),
        ("probe_03_f2_classroom.png", diag_pt(22.2, 4.8, 5.35), diag_pt(10.0, 2.8, 5.05), 22.0),
        ("probe_04_f1_lobby.png", diag_pt(1.6, 16.4, 1.65), diag_pt(11.0, 16.4, 1.55), 22.0),
        ("probe_05_f1_pharmacy_118.png", diag_pt(6.6, 23.6, 1.65), diag_pt(1.6, 28.5, 1.55), 22.0),
        ("probe_06_f1_auditorium_172.png", (-3.5, -20.0, 2.65), (-10.2, -29.5, 1.55), 20.0),
        ("probe_07_f1_lecture_164.png", (-22.8, -23.1, 2.45), (-22.8, -31.8, 1.55), 22.0),
        ("probe_08_f4_chem_lab.png", diag_pt(10.0, 1.7, 12.85), diag_pt(18.5, 4.4, 12.35), 21.0),
        ("probe_09_stairwell_1s03.png", diag_pt(12.2, 22.8, 1.65), diag_pt(14.8, 20.5, 2.45), 20.0),
    ]:
        shoot(fname, loc, tgt, lens)

    print("RHPH_R05_ALL_DONE")


if __name__ == "__main__":
    run_geometry_audit()
    render_suite()
