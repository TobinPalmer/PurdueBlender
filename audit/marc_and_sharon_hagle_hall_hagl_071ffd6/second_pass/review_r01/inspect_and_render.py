"""Independent verifier-3 second-pass review_r01 audit & neutral-daylight Cycles probe
for Rank 81: Marc and Sharon Hagle Hall (HAGL, massing_marc_and_sharon_hagle_hall_hagl_071ffd6).
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ABS = os.path.abspath(
    os.path.join("modular", "buildings", "massing_marc_and_sharon_hagle_hall_hagl_071ffd6.blend")
)
BASELINE_DIR = os.path.abspath(
    os.path.join("audit", "massing_marc_and_sharon_hagle_hall_hagl_071ffd6", "second_pass", "baseline")
)
REV_DIR = os.path.abspath(
    os.path.join("audit", "massing_marc_and_sharon_hagle_hall_hagl_071ffd6", "second_pass", "review_r01")
)
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

SCENE_NAME = "Building_massing_marc_and_sharon_hagle_hall_hagl_071ffd6"
COL_NAME = "Asset_massing_marc_and_sharon_hagle_hall_hagl_071ffd6"
ROOT_NAME = "AssetRoot_massing_marc_and_sharon_hagle_hall_hagl_071ffd6"

CX, CY = -433.2000, -36.2000
THETA = math.radians(-1.7336)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_clip_2d(subject, clip_poly):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    for i in range(len(clip_poly)):
        a, b = clip_poly[i], clip_poly[(i + 1) % len(clip_poly)]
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
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def run_audit():
    # First inspect baseline bounds if present
    baseline_bounds = None
    if os.path.isdir(BASELINE_DIR):
        for fn in os.listdir(BASELINE_DIR):
            if fn.endswith(".blend"):
                bpy.ops.wm.open_mainfile(filepath=os.path.join(BASELINE_DIR, fn))
                mn_b = Vector((1e9, 1e9, 1e9))
                mx_b = Vector((-1e9, -1e9, -1e9))
                for ob in bpy.context.scene.objects:
                    if ob.type == 'MESH':
                        mw = ob.matrix_world
                        for v in ob.data.vertices:
                            wp = mw @ v.co
                            mn_b.x, mn_b.y, mn_b.z = min(mn_b.x, wp.x), min(mn_b.y, wp.y), min(mn_b.z, wp.z)
                            mx_b.x, mx_b.y, mx_b.z = max(mx_b.x, wp.x), max(mx_b.y, wp.y), max(mx_b.z, wp.z)
                baseline_bounds = {
                    "file": fn,
                    "x": [round(mn_b.x, 4), round(mx_b.x, 4)],
                    "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
                    "z": [round(mn_b.z, 4), round(mx_b.z, 4)],
                }
                break

    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == 'MESH']
    lights = [o for o in col_objs if o.type == 'LIGHT']
    cameras = [o for o in col_objs if o.type == 'CAMERA']
    empties = [o for o in col_objs if o.type == 'EMPTY']

    root = bpy.data.objects.get(ROOT_NAME)
    root_loc = [round(c, 6) for c in root.location] if root else None
    root_rot = [round(c, 6) for c in root.rotation_euler] if root else None
    root_scale = [round(c, 6) for c in root.scale] if root else None

    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]
    light_summary = {
        "count": len(lights),
        "types": sorted({o.data.type for o in lights}),
        "bad_visible_lights": bad_lights,
        "min_energy": round(min((o.data.energy for o in lights), default=0.0), 2),
        "max_energy": round(max((o.data.energy for o in lights), default=0.0), 2),
    }

    packed_images = []
    unpacked_images = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_images.append({"name": img.name, "size": list(img.size)})
        elif img.filepath:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})

    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    mesh_info = []

    # Build SAT triangle list AND opaque BVH for glazing blockage check
    tris_data = []
    opaque_verts = []
    opaque_polys = []
    opaque_meta = []
    glazing_polys = []

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        nv, nf = len(me.vertices), len(me.polygons)
        total_verts += nv
        total_faces += nf
        om = Vector((1e9, 1e9, 1e9))
        ox = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
            om.x, om.y, om.z = min(om.x, wp.x), min(om.y, wp.y), min(om.z, wp.z)
            ox.x, ox.y, ox.z = max(ox.x, wp.x), max(ox.y, wp.y), max(ox.z, wp.z)
        mats = [m.name if m else "<None>" for m in me.materials]
        mesh_info.append({
            "name": ob.name,
            "verts": nv,
            "faces": nf,
            "materials": len(mats),
            "bounds_z": [round(om.z, 3), round(ox.z, 3)],
        })

        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            area = f.calc_area()
            if area < 1e-4:
                continue
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "<None>"
            n = f.normal
            if n.length < 1e-6:
                continue
            n = n.normalized()
            pts3 = [v.co.copy() for v in f.verts]
            c = (pts3[0] + pts3[1] + pts3[2]) / 3.0

            is_glass = ("glass" in mat_name.lower() or "glaz" in mat_name.lower() or "window" in mat_name.lower())
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    # Check if near exterior perimeter (distance from building center)
                    du = (c.x - CX) * UX + (c.y - CY) * UY
                    dv = (c.x - CX) * VX + (c.y - CY) * VY
                    glazing_polys.append((ob.name, mat_name, c, n, area, du, dv))
            else:
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))

            # Same-facing normal bucket (matching Z-fighting criterion: na.dot(nb) > 0.995)
            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            rel_pts = [Vector((p.x - CX, p.y - CY, p.z)) for p in pts3]
            rel_c = (rel_pts[0] + rel_pts[1] + rel_pts[2]) / 3.0
            d = n.dot(rel_c)
            tris_data.append((nkey, d, n, mat_name, ob.name, rel_pts, c))
        bm.free()

    # Strict true-2D SAT different-material SAME-FACING coplanar check (<= 4.0mm AND <= 6.0mm, area >= 0.004 m2, non-ground)
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    overlaps_4mm = []
    overlaps_6mm = []
    for nkey, items in buckets.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda x: x[1])
        n_ref = items[0][2]
        ref = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
        t1 = n_ref.cross(ref).normalized()
        t2 = n_ref.cross(t1).normalized()
        proj = []
        for it in items:
            p2 = [(p.dot(t1), p.dot(t2)) for p in it[5]]
            if (p2[1][0] - p2[0][0]) * (p2[2][1] - p2[0][1]) - (p2[1][1] - p2[0][1]) * (p2[2][0] - p2[0][0]) < 0:
                p2 = [p2[0], p2[2], p2[1]]
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            proj.append((p2, (min(xs), max(xs), min(ys), max(ys))))
        m = len(items)
        for i in range(m):
            _, di, ni, mi, obi, _, ci = items[i]
            p2i, bi = proj[i]
            for j in range(i + 1, m):
                _, dj, nj, mj, obj, _, cj = items[j]
                if abs(dj - di) > 0.020:
                    break
                if mi == mj:
                    continue
                if ni.dot(nj) < 0.995:
                    continue
                dist = abs(ni.dot(cj - ci))
                if dist > 0.006:
                    continue
                p2j, bj = proj[j]
                if bi[1] <= bj[0] + 1e-5 or bj[1] <= bi[0] + 1e-5 or bi[3] <= bj[2] + 1e-5 or bj[3] <= bi[2] + 1e-5:
                    continue
                # Skip ground-plane Z<=0.02
                if abs(ni.z) > 0.98 and ci.z <= 0.02 and cj.z <= 0.02:
                    continue
                clipped = poly_clip_2d(p2i, p2j)
                if len(clipped) < 3:
                    continue
                oa = poly_area_2d(clipped)
                if oa < 0.004:
                    continue
                rec = {
                    "obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj,
                    "dist_mm": round(dist * 1000.0, 2),
                    "area_m2": round(oa, 4),
                    "pos_xyz": [round((ci.x + cj.x) * 0.5, 3), round((ci.y + cj.y) * 0.5, 3), round((ci.z + cj.z) * 0.5, 3)],
                }
                overlaps_6mm.append(rec)
                if dist <= 0.004:
                    overlaps_4mm.append(rec)

    # Exterior glazing blockage check via BVH raycast
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    # Identify exterior glazing triangles: ray outward along either +n or -n escapes to infinity (> 5m)
    ext_glazing_count = 0
    blocked_glazing = []
    for obn, matn, c, n, area, du, dv in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 20.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 20.0)
        # Exterior pane: one side goes outside (> 10m clear or None), check if opposite side has immediate opaque wall within 0.03..0.28m
        ext_side = None
        in_hit = None
        if h_pos[0] is None and h_neg[0] is not None:
            ext_side = "+n"
            in_hit = h_neg
        elif h_neg[0] is None and h_pos[0] is not None:
            ext_side = "-n"
            in_hit = h_pos
        elif h_pos[0] is None and h_neg[0] is None:
            ext_glazing_count += 1
            continue
        else:
            continue
        ext_glazing_count += 1
        hit_loc, hit_norm, hit_idx, hit_dist = in_hit
        if 0.015 < hit_dist < 0.25:
            hob, hmat = opaque_meta[hit_idx]
            # Ignore window frames/mullions/shades
            hm_l = hmat.lower()
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn,
                    "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4),
                    "uvz": [round(du, 2), round(dv, 2), round(c.z, 2)],
                })

    report = {
        "building_id": "massing_marc_and_sharon_hagle_hall_hagl_071ffd6",
        "revision": "revision_r01",
        "asset_path": "modular/buildings/massing_marc_and_sharon_hagle_hall_hagl_071ffd6.blend",
        "asset_sha256": sha256_file(ASSET_ABS),
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME,
        "collection_name": col.name,
        "root_name": root.name if root else None,
        "root_location": root_loc,
        "root_rotation": root_rot,
        "root_scale": root_scale,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "stray_objects": stray,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "lights": light_summary,
        "packed_images": packed_images,
        "unpacked_images": unpacked_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "world_bounds": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
            "dx": round(mx.x - mn.x, 4),
            "dy": round(mx.y - mn.y, 4),
            "dz": round(mx.z - mn.z, 4),
        },
        "baseline_bounds": baseline_bounds,
        "non_ground_diff_mat_coplanar_4mm": len(overlaps_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(overlaps_6mm),
        "coplanar_samples": overlaps_6mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "meshes": mesh_info,
    }
    with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(f"[VERIFIER-3 HAGL] SHA={report['asset_sha256']} objs={report['object_count']} "
          f"stray={len(stray)} bad_lights={len(bad_lights)} SAT4={len(overlaps_4mm)} SAT6={len(overlaps_6mm)} "
          f"blocked_glazing={len(blocked_glazing)}/{ext_glazing_count}")
    return sc


def setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("V3_Sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def render_probes(sc):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 12
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.055
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 3
    sc.cycles.transparent_max_bounces = 5
    sc.render.resolution_x = 840
    sc.render.resolution_y = 540
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'

    cam_d = bpy.data.cameras.new("_v3_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 250.0
    cam = bpy.data.objects.new("_v3_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # Temporary ground plane for exterior views
    me = bpy.data.meshes.new("_v3_gnd")
    bm = bmesh.new()
    s = 80.0
    bm.faces.new([bm.verts.new(uvz(-s, -s, -0.02)), bm.verts.new(uvz(s, -s, -0.02)),
                  bm.verts.new(uvz(s, s, -0.02)), bm.verts.new(uvz(-s, s, -0.02))])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_v3_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.28, 0.27, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_v3_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(fname, pos, tgt, lens=28.0):
        cam.location = uvz(*pos)
        cam.rotation_euler = (uvz(*tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        sc.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # 4 Independent Neutral-Daylight Exterior Probes
    ext_probes = [
        ("ext_01_nw_hero.png", (-33.0, 28.0, 3.8), (-3.0, 5.5, 7.6), 31.0, 35.0, 145.0),
        ("ext_02_west_sw_oblique.png", (-38.0, -24.0, 6.2), (-6.0, -2.0, 7.6), 30.0, 35.0, 215.0),
        ("ext_03_se_east_oblique.png", (36.0, -30.0, 7.5), (4.0, -2.0, 8.0), 30.0, 36.0, 240.0),
        ("ext_04_north_entrance_closeup.png", (-5.5, 22.0, 2.2), (-3.8, 11.2, 3.6), 27.0, 36.0, 150.0),
    ]
    for fn, p, t, l, el, rot in ext_probes:
        setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.16, exposure=0.0)
        shoot(fn, p, t, l)

    bpy.data.objects.remove(gnd, do_unlink=True)

    # 6 Independent Interior Probes (100% Native Illumination, neutral daylight sky)
    setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0)
    int_probes = [
        ("int_01_atrium_from_nw.png", (-9.5, 4.5, 1.85), (1.5, -1.5, 3.4), 21.0),
        ("int_02_f1_lockers_and_corridor.png", (2.5, -1.5, 1.65), (12.0, 5.5, 1.5), 22.0),
        ("int_03_f2_lounge_balcony_overlook.png", (-1.5, -5.0, 5.95), (-6.0, 5.0, 5.5), 21.0),
        ("int_04_f3_boardroom_reverse.png", (-13.0, 9.2, 9.85), (-8.5, 5.2, 9.3), 22.0),
        ("int_05_f3_library_offices.png", (2.0, -3.5, 9.80), (11.5, 5.0, 9.4), 21.0),
        ("int_06_f4_rehearsal_diagonal.png", (-1.5, 8.5, 13.95), (13.0, -3.5, 13.5), 21.0),
    ]
    for fn, p, t, l in int_probes:
        shoot(fn, p, t, l)


if __name__ == "__main__":
    sc = run_audit()
    if "--audit-only" not in sys.argv:
        render_probes(sc)
        print("[VERIFIER-3 HAGL] All independent probes complete!")
