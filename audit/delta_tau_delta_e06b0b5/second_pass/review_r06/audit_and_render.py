import os
import json
import math
import hashlib
import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.getcwd())
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", "massing_delta_tau_delta_e06b0b5.blend")
OUT_DIR = os.path.abspath(os.path.join(REPO_ROOT, "audit", "massing_delta_tau_delta_e06b0b5", "second_pass", "review_r06"))
REND_DIR = os.path.abspath(os.path.join(OUT_DIR, "renders"))
os.makedirs(REND_DIR, exist_ok=True)

ASSET_COL = "Asset_massing_delta_tau_delta_e06b0b5"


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
    cam_objs = [o for o in col_objs if o.type == 'CAMERA']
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

    # Independent true-2D coplanar overlap check (polygon AABB + plane distance + normal alignment)
    buckets = {}
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts = me.vertices
        for p in me.polygons:
            if p.area < 0.004:
                continue
            n = (nm @ p.normal).normalized()
            c = mw @ p.center
            d = n.dot(c)
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            pts = [mw @ verts[vi].co for vi in p.vertices]
            pmin = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
            pmax = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
            key = (round(n.x, 1), round(n.y, 1), round(n.z, 1), round(d * 50.0))
            buckets.setdefault(key, []).append((o.name, mname, c, n, p.area, pmin, pmax))

    diff_overlaps = 0
    same_overlaps = 0
    diff_samples = []
    for items in buckets.values():
        if len(items) < 2 or len(items) > 500:
            continue
        for i in range(len(items)):
            oa, ma, ca, na, aa, mina, maxa = items[i]
            for j in range(i + 1, len(items)):
                ob, mb, cb, nb, ab, minb, maxb = items[j]
                if oa == ob:
                    continue
                if na.dot(nb) < 0.995:
                    continue
                dist_plane = abs((cb - ca).dot(na))
                if dist_plane > 0.005:
                    continue
                # Check 3D AABB overlap with 1 cm tolerance in tangential directions
                eps = 0.01
                ox = min(maxa.x, maxb.x) - max(mina.x, minb.x)
                oy = min(maxa.y, maxb.y) - max(mina.y, minb.y)
                oz = min(maxa.z, maxb.z) - max(mina.z, minb.z)
                # Count axes with significant overlap (for coplanar faces, 2 tangential axes overlap > eps)
                overlaps = sum(1 for val in (ox, oy, oz) if val > eps)
                if overlaps >= 2:
                    if ma != mb:
                        diff_overlaps += 1
                        if len(diff_samples) < 25:
                            diff_samples.append(f"{oa}[{ma}] vs {ob}[{mb}] @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f})")
                    else:
                        same_overlaps += 1

    report = {
        "asset_path": "modular/buildings/massing_delta_tau_delta_e06b0b5.blend",
        "asset_sha256": sha,
        "scene_name": bpy.context.scene.name,
        "collection_found": col is not None,
        "collection_name": ASSET_COL,
        "collection_objects": len(col_objs),
        "scene_objects": len(scene_objs),
        "stray_objects": stray,
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "camera_objects": len(cam_objs),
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
    }
    with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("DTD_R06_AUDIT_DONE:", json.dumps(report, indent=2))
    return report


def render_suite():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = 800
    sc.render.resolution_y = 534
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("_DTD_R06_VSKY")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(230.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=260.0, location=(324.0, 82.0, -0.02))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("_DTD_R06_VG")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

    cam_d = bpy.data.cameras.new("_DTD_R06_VCAM")
    cam = bpy.data.objects.new("_DTD_R06_VCAM", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shoot(fname, loc, tgt, lens=30.0, sun_azim=None, ortho_scale=None):
        if sun_azim is not None:
            sky.sun_rotation = math.radians(sun_azim)
        if ortho_scale is not None:
            cam.data.type = 'ORTHO'
            cam.data.ortho_scale = ortho_scale
        else:
            cam.data.type = 'PERSP'
            cam.data.lens = lens
        cam.location = Vector(loc)
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).normalized().to_track_quat('-Z', 'Y').to_euler()
        if ortho_scale is not None:
            cam.rotation_euler = (0.0, 0.0, 0.0)
        cam.data.clip_start = 0.06
        cam.data.clip_end = 500.0
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)

    # Neutral physical daylight exterior views matching real photos + all 4 sides + roof
    shoot("ext_west_1961_match.png", (288.0, 75.0, 4.8), (322.0, 78.0, 6.2), 38.0, sun_azim=235.0)
    shoot("ext_sw_1970_match.png", (286.0, 44.0, 6.5), (323.5, 79.0, 6.8), 32.0, sun_azim=210.0)
    shoot("ext_nw_snowy_match.png", (290.0, 96.0, 4.5), (321.0, 84.5, 6.5), 34.0, sun_azim=245.0)
    shoot("ext_entry_closeup.png", (306.0, 76.5, 3.0), (318.2, 77.2, 4.2), 40.0, sun_azim=235.0)
    shoot("ext_east_ne_oblique.png", (366.0, 122.0, 16.0), (325.0, 82.5, 6.5), 32.0, sun_azim=115.0)
    shoot("ext_roof_ortho.png", (324.0, 82.6, 85.0), (324.0, 82.6, 8.0), 35.0, sun_azim=220.0, ortho_scale=48.0)

    # 100%-native interior probe views (ZERO added interior lights!)
    sc.view_settings.exposure = 0.15
    sky.sun_rotation = math.radians(230.0)
    shoot("probe_01_foyer_stair.png", (318.8, 74.6, 2.15), (324.8, 78.2, 2.05), 22.0)
    shoot("probe_02_great_room.png", (316.6, 81.8, 2.15), (324.6, 84.4, 2.00), 22.0)
    shoot("probe_03_dining_hall.png", (322.5, 72.3, 2.20), (326.8, 64.2, 1.85), 22.0)
    shoot("probe_04_kitchen.png", (331.4, 74.6, 2.15), (332.6, 83.2, 1.75), 22.0)
    shoot("probe_05_2f_corridor_suite.png", (316.8, 81.4, 5.45), (323.5, 86.2, 5.10), 22.0)
    shoot("probe_06_3f_attic_dorm.png", (326.0, 69.6, 8.55), (326.0, 63.8, 8.25), 22.0)
    print("DTD_R06_VERIF_DONE")


if __name__ == "__main__":
    run_geometry_audit()
    render_suite()
