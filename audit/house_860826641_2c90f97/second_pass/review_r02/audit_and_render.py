import os
import json
import math
import hashlib
import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.getcwd())
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", "massing_house_860826641_2c90f97.blend")
OUT_DIR = os.path.abspath(os.path.join(REPO_ROOT, "audit", "massing_house_860826641_2c90f97", "second_pass", "review_r02"))
REND_DIR = os.path.abspath(os.path.join(OUT_DIR, "renders"))
os.makedirs(REND_DIR, exist_ok=True)

ASSET_COL = "Asset_massing_house_860826641_2c90f97"
THETA = math.radians(129.44405524991802)
CT, ST = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((u * CT - v * ST, u * ST + v * CT, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def project_poly_2d(pts, n):
    ref = Vector((1, 0, 0)) if abs(n.x) < 0.9 else Vector((0, 1, 0))
    u = n.cross(ref).normalized()
    v = n.cross(u).normalized()
    return [(p.dot(u), p.dot(v)) for p in pts]


def sat_overlap_2d(poly_a, poly_b, eps=0.006):
    for poly in (poly_a, poly_b):
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            ex, ey = x2 - x1, y2 - y1
            L = math.hypot(ex, ey)
            if L < 1e-6:
                continue
            ax, ay = -ey / L, ex / L
            pa = [p[0] * ax + p[1] * ay for p in poly_a]
            pb = [p[0] * ax + p[1] * ay for p in poly_b]
            if min(max(pa), max(pb)) - max(min(pa), min(pb)) <= eps:
                return False
    return True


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

    buckets = {}
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts = me.vertices
        for p in me.polygons:
            if p.area < 0.005:
                continue
            n = (nm @ p.normal).normalized()
            c = mw @ p.center
            if c.z <= 0.015 and n.z < -0.95:
                continue
            d = n.dot(c)
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            pts = [mw @ verts[vi].co for vi in p.vertices]
            key = (round(n.x, 1), round(n.y, 1), round(n.z, 1), round(d * 100.0))
            buckets.setdefault(key, []).append((o.name, mname, c, n, pts))

    diff_pairs = []
    same_pairs = []
    for items in buckets.values():
        if len(items) < 2 or len(items) > 400:
            continue
        for i in range(len(items)):
            oa, ma, ca, na, ptsa = items[i]
            for j in range(i + 1, len(items)):
                ob, mb, cb, nb, ptsb = items[j]
                if oa == ob:
                    continue
                if na.dot(nb) < 0.998:
                    continue
                if abs((cb - ca).dot(na)) > 0.004:
                    continue
                p2a = project_poly_2d(ptsa, na)
                p2b = project_poly_2d(ptsb, na)
                if sat_overlap_2d(p2a, p2b):
                    entry = f"{oa}[{ma}] vs {ob}[{mb}] @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) n=({na.x:.1f},{na.y:.1f},{na.z:.1f})"
                    if ma != mb:
                        diff_pairs.append(entry)
                    else:
                        same_pairs.append(entry)

    report = {
        "asset_path": "modular/buildings/massing_house_860826641_2c90f97.blend",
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
        "visible_true_2d_sat_diff_overlaps": len(diff_pairs),
        "visible_true_2d_sat_same_overlaps": len(same_pairs),
        "diff_overlap_samples": diff_pairs[:30],
        "same_overlap_samples": same_pairs[:15],
    }
    with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("DSP_R02_AUDIT_DONE:", json.dumps(report, indent=2))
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
    sc.render.resolution_x = 840
    sc.render.resolution_y = 560
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("_DSP_R02_VSKY")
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
    sky.sun_rotation = math.radians(145.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=280.0, location=(0.0, 0.0, -0.02))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("_DSP_R02_VG")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

    cam_d = bpy.data.cameras.new("_DSP_R02_VCAM")
    cam = bpy.data.objects.new("_DSP_R02_VCAM", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shoot(fname, loc_uvz, tgt_uvz, lens=28.0, sun_azim=None):
        if sun_azim is not None:
            sky.sun_rotation = math.radians(sun_azim)
        p = uvz(*loc_uvz)
        t = uvz(*tgt_uvz)
        cam.location = p
        cam.rotation_euler = (t - p).normalized().to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        cam.data.clip_start = 0.08
        cam.data.clip_end = 450.0
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)

    # Independent neutral-daylight exterior matched views
    shoot("ext_ne_street_v1.png", (-12.0, -29.0, 2.5), (3.5, -9.0, 4.8), 26.0, sun_azim=145.0)
    shoot("ext_ne_entrance.png", (-3.5, -20.5, 2.4), (0.8, -9.0, 3.6), 28.0, sun_azim=145.0)
    shoot("ext_nw_sw_v3.png", (22.0, 22.0, 2.8), (8.5, 9.0, 4.2), 26.0, sun_azim=260.0)
    shoot("ext_sw_courtyard_v4.png", (-15.0, 22.0, 4.5), (0.5, 4.0, 4.4), 26.0, sun_azim=315.0)
    shoot("ext_se_chimney.png", (-35.5, -14.5, 5.8), (-18.0, -4.5, 5.8), 27.0, sun_azim=85.0)
    shoot("ext_roof_aerial.png", (-3.0, 2.5, 76.0), (-3.0, 2.5, 6.0), 42.0, sun_azim=180.0)

    # 100%-native interior spot-check probes (ZERO added interior lights!)
    sc.view_settings.exposure = 0.15
    sky.sun_rotation = math.radians(145.0)
    shoot("probe_01_foyer.png", (-3.5, -7.8, 2.25), (0.4, -2.2, 2.15), 21.0)
    shoot("probe_02_parlor.png", (2.2, -5.8, 2.25), (10.5, -2.6, 2.15), 21.0)
    shoot("probe_03_war_room.png", (-4.8, -8.1, 2.25), (-10.5, -4.4, 2.05), 21.0)
    shoot("probe_04_dining.png", (-12.2, -8.2, 2.25), (-18.4, -3.5, 2.15), 21.0)
    shoot("probe_05_kitchen.png", (-4.8, -0.2, 2.25), (-10.5, -2.5, 1.95), 21.0)
    shoot("probe_06_rec_lounge.png", (2.4, 1.8, 1.75), (9.8, 7.2, 1.45), 21.0)
    shoot("probe_07_f2_bath.png", (9.35, 1.72, 5.75), (9.05, 5.35, 5.25), 20.0)
    shoot("probe_08_f2_bedroom.png", (-15.15, -8.45, 5.75), (-18.4, -6.5, 5.30), 21.0)
    shoot("probe_09_f3_dorm.png", (6.8, 2.2, 8.85), (6.9, 12.2, 8.45), 21.0)
    print("DSP_R02_VERIF_DONE")


if __name__ == "__main__":
    run_geometry_audit()
    render_suite()
