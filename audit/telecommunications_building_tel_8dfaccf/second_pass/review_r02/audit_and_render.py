import os
import json
import math
import hashlib
import bpy
from pathlib import Path
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.getcwd())
BID = "massing_telecommunications_building_tel_8dfaccf"
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", f"{BID}.blend")
GIS_PATH = os.path.join(REPO_ROOT, "audit", BID, "sources", "purdue_gis_fid199_tel.json")
OUT_DIR = os.path.abspath(os.path.join(REPO_ROOT, "audit", BID, "second_pass", "review_r02"))
REND_DIR = os.path.abspath(os.path.join(OUT_DIR, "renders"))
os.makedirs(REND_DIR, exist_ok=True)
ASSET_COL = f"Asset_{BID}"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_gis_transform():
    gis = json.loads(Path(GIS_PATH).read_text(encoding="utf-8-sig"))["features"][0]
    def lonlat_to_campus(lon, lat):
        return (
            (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)),
            (lat - 40.4274) * 111040.0,
        )
    ring = [lonlat_to_campus(*p) for p in gis["geometry"]["rings"][0]]
    if math.dist(ring[0], ring[-1]) < 1e-8:
        ring.pop()
    ox, oy = ring[27]
    dx = ring[28][0] - ring[27][0]
    dy = ring[28][1] - ring[27][1]
    theta = math.atan2(dy, dx) - math.pi / 2.0
    ct, st = math.cos(theta), math.sin(theta)
    def W(lx, ly, z):
        return Vector((ox + lx * ct - ly * st, oy + lx * st + ly * ct, z))
    return W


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
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]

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
                    elif oa != ob:
                        same_pairs.append(entry)

    report = {
        "asset_path": f"modular/buildings/{BID}.blend",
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
        "materials_count": len(bpy.data.materials),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "packed_images": packed_imgs,
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "bbox_min": [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        "bbox_max": [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        "bbox_size": [round(size.x, 4), round(size.y, 4), round(size.z, 4)],
        "visible_true_2d_sat_diff_overlaps": len(diff_pairs),
        "visible_true_2d_sat_same_overlaps": len(same_pairs),
        "diff_overlap_samples": diff_pairs[:30],
        "same_overlap_samples": same_pairs[:15],
    }
    with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("TEL_R02_AUDIT_DONE:", json.dumps(report, indent=2))
    return report


def render_suite():
    W = load_gis_transform()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = 840
    sc.render.resolution_y = 560
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("_TEL_R02_VSKY")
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
    sky.sun_rotation = math.radians(135.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    gm = bpy.data.meshes.new("_TEL_GroundMesh")
    gverts = [W(-25, -25, -0.02), W(65, -25, -0.02), W(65, 50, -0.02), W(-25, 50, -0.02)]
    gm.from_pydata([tuple(v) for v in gverts], [], [(0, 1, 2, 3)])
    gmat = bpy.data.materials.new("_TEL_GroundMat")
    gmat.use_nodes = True
    gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
    gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gm.materials.append(gmat)
    gp = bpy.data.objects.new("_TEL_GroundPlane", gm)
    sc.collection.objects.link(gp)

    cam_d = bpy.data.cameras.new("_TEL_R02_VCAM")
    cam = bpy.data.objects.new("_TEL_R02_VCAM", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shoot(fname, loc_l, tgt_l, lens=30.0, sun_azim=135.0, ortho_scale=None, exposure=0.0):
        sky.sun_rotation = math.radians(sun_azim)
        sc.view_settings.exposure = exposure
        p = W(*loc_l)
        t = W(*tgt_l)
        cam.location = p
        cam.rotation_euler = (t - p).normalized().to_track_quat('-Z', 'Y').to_euler()
        if ortho_scale is not None:
            cam.data.type = 'ORTHO'
            cam.data.ortho_scale = ortho_scale
        else:
            cam.data.type = 'PERSP'
            cam.data.lens = lens
        cam.data.clip_start = 0.08
        cam.data.clip_end = 500.0
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)

    # Independent neutral-daylight exterior views
    shoot("ext_01_east_ne_hero.png", (48.0, 32.0, 2.8), (24.0, 12.0, 4.5), 32.0, sun_azim=135.0)
    shoot("ext_02_east_entry_closeup.png", (42.0, 13.0, 2.2), (30.5, 13.0, 4.0), 34.0, sun_azim=115.0)
    shoot("ext_03_north_ribbon.png", (15.0, 38.0, 2.2), (15.0, 18.0, 4.4), 30.0, sun_azim=165.0)
    shoot("ext_04_nw_west.png", (-22.0, 30.0, 2.5), (5.0, 10.5, 4.5), 30.0, sun_azim=225.0)
    shoot("ext_05_se_south.png", (46.0, -22.0, 2.5), (19.0, 3.0, 4.4), 32.0, sun_azim=65.0)
    shoot("ext_06_roof_ortho.png", (16.7, 9.1, 65.0), (16.7, 9.1, 8.7), 35.0, sun_azim=145.0, ortho_scale=42.0)

    # Independent 100%-native interior probe spot-checks (ZERO added lights!)
    shoot("probe_01_lobby.png", (29.7, 11.4, 1.65), (26.6, 7.6, 1.35), 24.0, exposure=0.10)
    shoot("probe_02_ne_stair.png", (30.5, 13.1, 1.60), (29.4, 16.5, 2.70), 22.0, exposure=0.05)
    shoot("probe_03_noc.png", (8.5, 17.2, 1.75), (16.2, 11.5, 1.45), 24.0, exposure=0.10)
    shoot("probe_04_vault.png", (23.6, 6.2, 1.80), (13.5, 4.2, 1.45), 24.0, exposure=0.10)
    shoot("probe_05_restroom.png", (3.35, 12.2, 1.55), (1.90, 16.4, 1.15), 22.0, exposure=0.10)
    shoot("probe_06_l2_conf.png", (24.4, 7.6, 5.95), (18.8, 3.8, 5.45), 24.0, exposure=0.10)
    shoot("probe_07_l2_kitchenette.png", (30.8, 11.2, 5.95), (26.5, 7.2, 5.55), 24.0, exposure=0.10)
    shoot("probe_08_l2_office202.png", (16.9, 11.5, 5.95), (14.4, 16.4, 5.65), 24.0, exposure=0.10)
    shoot("probe_09_sw_stair.png", (2.6, 4.2, 5.85), (3.3, 1.4, 3.80), 22.0, exposure=0.10)
    print("TEL_R02_VERIF_DONE")


if __name__ == "__main__":
    run_geometry_audit()
    render_suite()
