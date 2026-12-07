import os
import json
import math
import hashlib
import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.getcwd())
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", "massing_marriot_hall_7cd3eb5.blend")
OUT_DIR = os.path.abspath(os.path.join(REPO_ROOT, "audit", "massing_marriot_hall_7cd3eb5", "second_pass", "review_r04"))
REND_DIR = os.path.abspath(os.path.join(OUT_DIR, "renders"))
os.makedirs(REND_DIR, exist_ok=True)

ASSET_COL = "Asset_massing_marriot_hall_7cd3eb5"
OX, OY, ANG = -280.50, -311.00, 0.0040579
CA, SA = math.cos(ANG), math.sin(ANG)


def uvz(u, v, z):
    return Vector((OX + u * CA - v * SA, OY + u * SA + v * CA, z))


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

    # Independent coplanar Z-fighting check (different-material AND same-material!)
    buckets = {}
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

    report = {
        "asset_path": "modular/buildings/massing_marriot_hall_7cd3eb5.blend",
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
        "diff_mat_coplanar_overlaps": diff_overlaps,
        "same_mat_coplanar_overlaps": same_overlaps,
        "diff_overlap_samples": diff_samples,
        "same_overlap_samples": same_samples,
    }
    with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("MRRT_R04_AUDIT_DONE:", json.dumps(report, indent=2))
    return report


def render_suite():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 14
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x = 800
    sc.render.resolution_y = 532
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("_MRRT_R04_VSKY")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.18
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(40.0)
    sky.sun_rotation = math.radians(135.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=360.0, location=(OX, OY, -0.02))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("_MRRT_R04_VG")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

    cam_d = bpy.data.cameras.new("_MRRT_R04_VCAM")
    cam = bpy.data.objects.new("_MRRT_R04_VCAM", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shoot(fname, loc_uvz, tgt_uvz, lens=28.0):
        p = uvz(*loc_uvz)
        t = uvz(*tgt_uvz)
        cam.location = p
        cam.rotation_euler = (t - p).normalized().to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        cam.data.clip_start = 0.08
        cam.data.clip_end = 500.0
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)

    # Neutral physical daylight exterior views
    ext_views = [
        ("ext_se_oblique.png", (36.0, -52.0, 2.8), (1.0, -14.0, 5.2), 28.0),
        ("ext_se_entry_closeup.png", (27.5, -33.0, 2.1), (14.5, -19.5, 4.3), 24.0),
        ("ext_west_jpr.png", (-40.0, -34.0, 6.0), (-12.0, -4.0, 4.5), 26.0),
        ("ext_ne_north_dock.png", (34.0, 50.0, 10.5), (-1.0, 12.0, 4.8), 28.0),
        ("ext_roof_aerial.png", (0.0, -18.0, 82.0), (0.0, 0.0, 5.0), 42.0),
    ]
    for fname, loc, tgt, lens in ext_views:
        shoot(fname, loc, tgt, lens)

    # 100%-native interior probe views (ZERO added interior lights!)
    sc.view_settings.exposure = 0.15
    int_views = [
        ("probe_01_atrium_i10.png", (-4.8, -29.2, 1.65), (5.5, -17.5, 2.90), 21.0),
        ("probe_02_bistro_i4.png", (-1.0, -20.2, 1.60), (-4.2, -12.6, 1.85), 21.0),
        ("probe_03_lavazza_i9.png", (10.2, -25.2, 1.65), (15.6, -19.8, 1.95), 22.0),
        ("probe_04_jpr_i7.png", (-11.6, -18.1, 1.60), (-18.4, -18.1, 1.65), 21.0),
        ("probe_05_demo_aud_i5.png", (5.8, 14.8, 3.10), (-5.5, 6.8, 2.35), 20.0),
        ("probe_06_f2_conf_i6.png", (7.8, -12.4, 6.35), (14.8, -19.2, 6.30), 20.0),
        ("probe_07_kitchen.png", (-17.5, -8.5, 1.70), (-12.5, 2.5, 1.45), 22.0),
        ("probe_08_f2_commons.png", (-4.8, -20.0, 6.35), (-1.8, -4.5, 6.15), 21.0),
    ]
    for fname, loc, tgt, lens in int_views:
        shoot(fname, loc, tgt, lens)
    print("MRRT_R04_ALL_DONE")


if __name__ == "__main__":
    run_geometry_audit()
    render_suite()
