"""Independent Second-Pass Architectural Visual & Technical Review
for Rank 172: Bindley Bioscience Center (bindley_bioscience_center), revision_r01.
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

REPO_ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
ASSET_REL = "modular/buildings/bindley_bioscience_center.blend"
ASSET_ABS = os.path.join(REPO_ROOT, ASSET_REL)
BASELINE_ABS = os.path.join(
    REPO_ROOT, "audit", "bindley_bioscience_center", "second_pass", "baseline", "baseline.blend"
)
MANIFEST_ABS = os.path.join(REPO_ROOT, "modular", "manifest.json")
REV_DIR = os.path.join(
    REPO_ROOT, "audit", "bindley_bioscience_center", "second_pass", "review_r01"
)
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

EXPECTED_SHA256 = "2ee44268e3f14afcdfd4c00813147b5ddafc33ba6c0d61d0adf616361c68ddc7"
BUILDING_ID = "bindley_bioscience_center"
SCENE_NAME = "Scene"
COL_NAME = "Asset_bindley_bioscience_center"
ROOT_NAME = "AssetRoot_bindley_bioscience_center"
EXPECTED_ORIGIN_XY = [-825.9724870358015, -512.0082823935928]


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


def inspect_baseline_bounds():
    if not os.path.isfile(BASELINE_ABS):
        return None
    bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    excluded_cols = {
        c.name for c in bpy.data.collections if "preview_rig" in c.name.lower()
    }
    included_objs = 0
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        if "preview_rig" in ob.name.lower():
            continue
        if any(c.name in excluded_cols for c in ob.users_collection):
            continue
        included_objs += 1
        mw = ob.matrix_world
        for v in ob.data.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
    return {
        "file": "audit/bindley_bioscience_center/second_pass/baseline/baseline.blend",
        "included_mesh_count": included_objs,
        "x": [round(mn.x, 4), round(mx.x, 4)],
        "y": [round(mn.y, 4), round(mx.y, 4)],
        "z": [round(mn.z, 4), round(mx.z, 4)],
        "dx": round(mx.x - mn.x, 4),
        "dy": round(mx.y - mn.y, 4),
        "dz": round(mx.z - mn.z, 4),
    }


def inspect_manifest():
    with open(MANIFEST_ABS, "r") as f:
        data = json.load(f)
    for a in data.get("assets", []):
        if a.get("id") == BUILDING_ID:
            return {
                "kind": a.get("kind"),
                "file": a.get("file"),
                "scene": a.get("scene"),
                "collection": a.get("collection"),
                "local_coordinates": a.get("local_coordinates"),
                "placement_origin_xy_m": a.get("placement_origin_xy_m"),
                "local_bounds_m": a.get("local_bounds_m"),
            }
    return None


def run_audit():
    actual_sha = sha256_file(ASSET_ABS)
    baseline_bounds = inspect_baseline_bounds()
    manifest_entry = inspect_manifest()

    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    all_cols = [c.name for c in bpy.data.collections]
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == 'MESH']
    lights = [o for o in col_objs if o.type == 'LIGHT']
    cameras = [o for o in col_objs if o.type == 'CAMERA']
    fonts = [o for o in col_objs if o.type == 'FONT']
    empties = [o for o in col_objs if o.type == 'EMPTY']

    root = bpy.data.objects.get(ROOT_NAME)
    root_loc = [round(c, 6) for c in root.location] if root else None
    root_rot = [round(c, 6) for c in root.rotation_euler] if root else None
    root_scale = [round(c, 6) for c in root.scale] if root else None
    unparented_non_root = [
        o.name for o in col_objs if o != root and o.parent != root
    ]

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

    external_fonts = [
        ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"
    ]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    mesh_info = []

    tris_data = []
    opaque_verts = []
    opaque_polys = []
    opaque_meta = []
    glazing_polys = []

    # Envelope BVH (exterior shell + roof/penthouse + glazing) for interior containment
    env_verts = []
    env_polys = []
    env_mesh_names = {"BIND_ExteriorShell", "BIND_RoofAndPenthouse", "BIND_Glazing"}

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
            "bounds_x": [round(om.x, 3), round(ox.x, 3)],
            "bounds_y": [round(om.y, 3), round(ox.y, 3)],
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

            if ob.name in env_mesh_names:
                ei = len(env_verts)
                env_verts.extend(pts3)
                env_polys.append((ei, ei + 1, ei + 2))

            is_glass = (
                "glass" in mat_name.lower()
                or "glaz" in mat_name.lower()
                or "window" in mat_name.lower()
            )
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    glazing_polys.append((ob.name, mat_name, c, n, area))
            else:
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))

            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            d = n.dot(c)
            tris_data.append((nkey, d, n, mat_name, ob.name, pts3, c))
        bm.free()

    # Independent SAT same-facing coplanar overlap check (diff-mat AND cross-object same-mat at 4mm & 6mm)
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    diff_4mm, diff_6mm = [], []
    same_xobj_4mm, same_xobj_6mm = [], []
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
                if mi == mj and obi == obj:
                    continue
                if ni.dot(nj) < 0.995:
                    continue
                dist = abs(ni.dot(cj - ci))
                if dist > 0.006:
                    continue
                p2j, bj = proj[j]
                if bi[1] <= bj[0] + 1e-5 or bj[1] <= bi[0] + 1e-5 or bi[3] <= bj[2] + 1e-5 or bj[3] <= bi[2] + 1e-5:
                    continue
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
                if mi != mj:
                    diff_6mm.append(rec)
                    if dist <= 0.004:
                        diff_4mm.append(rec)
                else:
                    same_xobj_6mm.append(rec)
                    if dist <= 0.004:
                        same_xobj_4mm.append(rec)

    # Independent Interior Protrusion Check (0 interior vertices outside exterior footprint / roof envelope)
    env_bvh = BVHTree.FromPolygons(env_verts, env_polys)
    interior_protrusions = []
    interior_verts_checked = 0
    for ob in meshes:
        if "interior" not in ob.name.lower():
            continue
        mw = ob.matrix_world
        for v in ob.data.vertices:
            interior_verts_checked += 1
            wp = mw @ v.co
            # Cast straight UP from slightly below wp to verify there is an exterior roof/envelope overhead
            h_up = env_bvh.ray_cast(wp - Vector((0, 0, 0.015)), Vector((0, 0, 1)), 25.0)
            h_dn = env_bvh.ray_cast(wp + Vector((0, 0, 0.015)), Vector((0, 0, -1)), 25.0)
            if h_up[0] is None or h_dn[0] is None or wp.z < -0.005:
                interior_protrusions.append({
                    "obj": ob.name,
                    "xyz": [round(wp.x, 3), round(wp.y, 3), round(wp.z, 3)],
                    "up_hit": h_up[0] is not None,
                    "down_hit": h_dn[0] is not None,
                })

    # Independent Blocked-Exterior-Glazing Raycast Check
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glazing_count = 0
    blocked_glazing = []
    near_opaque_diagnostics = []
    for obn, matn, c, n, area in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 25.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 25.0)
        in_hit = None
        if h_pos[0] is None and h_neg[0] is not None:
            in_hit = h_neg
        elif h_neg[0] is None and h_pos[0] is not None:
            in_hit = h_pos
        elif h_pos[0] is None and h_neg[0] is None:
            ext_glazing_count += 1
            continue
        else:
            continue
        ext_glazing_count += 1
        hit_loc, hit_norm, hit_idx, hit_dist = in_hit
        hob, hmat = opaque_meta[hit_idx]
        hm_l = hmat.lower()
        is_frame = any(
            k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "alum", "metal", "steel", "louver")
        )
        if 0.015 < hit_dist < 0.25 and not is_frame:
            blocked_glazing.append({
                "glass_obj": obn, "glass_mat": matn,
                "hit_obj": hob, "hit_mat": hmat,
                "dist_m": round(hit_dist, 4),
                "xyz": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
            })
        elif 0.25 <= hit_dist < 0.75 and not is_frame:
            near_opaque_diagnostics.append({
                "glass_obj": obn, "glass_mat": matn,
                "hit_obj": hob, "hit_mat": hmat,
                "dist_m": round(hit_dist, 4),
                "xyz": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
            })

    report = {
        "building_id": BUILDING_ID,
        "revision": "revision_r01",
        "asset_path": ASSET_REL,
        "asset_sha256": actual_sha,
        "expected_sha256": EXPECTED_SHA256,
        "sha256_match": actual_sha == EXPECTED_SHA256,
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME,
        "collections": all_cols,
        "collection_exact": all_cols == [COL_NAME],
        "root_name": root.name if root else None,
        "root_location": root_loc,
        "root_rotation": root_rot,
        "root_scale": root_scale,
        "unparented_non_root": unparented_non_root,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "font_object_count": len(fonts),
        "stray_objects": stray,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "lights": light_summary,
        "packed_images": packed_images,
        "unpacked_images": unpacked_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "local_bounds_m": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
            "dx": round(mx.x - mn.x, 4),
            "dy": round(mx.y - mn.y, 4),
            "dz": round(mx.z - mn.z, 4),
        },
        "baseline_bounds_m": baseline_bounds,
        "manifest_entry": manifest_entry,
        "sat_diff_mat_4mm": len(diff_4mm),
        "sat_diff_mat_6mm": len(diff_6mm),
        "sat_same_mat_xobj_4mm": len(same_xobj_4mm),
        "sat_same_mat_xobj_6mm": len(same_xobj_6mm),
        "coplanar_diff_samples": diff_6mm[:25],
        "coplanar_same_xobj_samples": same_xobj_6mm[:25],
        "interior_verts_checked": interior_verts_checked,
        "interior_protrusions_count": len(interior_protrusions),
        "interior_protrusion_samples": interior_protrusions[:30],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "near_opaque_behind_glazing_count": len(near_opaque_diagnostics),
        "near_opaque_behind_glazing_samples": near_opaque_diagnostics[:15],
        "meshes": mesh_info,
    }
    with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    print(
        f"[REVIEW_R01 BIND] SHA_MATCH={report['sha256_match']} objs={report['object_count']} "
        f"stray={len(stray)} cams={len(cameras)} fonts={len(fonts)} bad_lights={len(bad_lights)} "
        f"SAT_DIFF(4/6)={len(diff_4mm)}/{len(diff_6mm)} SAT_SAME_XOBJ(4/6)={len(same_xobj_4mm)}/{len(same_xobj_6mm)} "
        f"INT_PROTRUDE={len(interior_protrusions)}/{interior_verts_checked} "
        f"BLOCKED_GLAZ={len(blocked_glazing)}/{ext_glazing_count}",
        flush=True,
    )
    return sc


def configure_metal_cycles(sc):
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    device_used = 'CPU'
    try:
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        enabled_any = False
        for d in prefs.devices:
            if d.type == 'METAL':
                d.use = True
                enabled_any = True
            else:
                d.use = False
        if enabled_any:
            sc.cycles.device = 'GPU'
            device_used = 'METAL_GPU'
        else:
            sc.cycles.device = 'CPU'
    except Exception as ex:
        print(f"[REVIEW_R01] Metal setup fallback to CPU: {ex}", flush=True)
        sc.cycles.device = 'CPU'

    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.025
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    print(f"[REVIEW_R01] Cycles configured: device={device_used} 1280x800 48spp OIDN", flush=True)


def setup_world(sc, sun_elev=36.0, sun_rot=140.0, strength=0.18, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("Rev_Sky")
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
    configure_metal_cycles(sc)

    cam_d = bpy.data.cameras.new("_rev_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 350.0
    cam = bpy.data.objects.new("_rev_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # Neutral matte ground plane for exterior probes only
    me = bpy.data.meshes.new("_rev_gnd")
    bm = bmesh.new()
    s = 160.0
    bm.faces.new([
        bm.verts.new((-s, -s, -0.02)),
        bm.verts.new((s, -s, -0.02)),
        bm.verts.new((s, s, -0.02)),
        bm.verts.new((-s, s, -0.02)),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_rev_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.28, 0.27, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_rev_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(fname, pos, tgt, lens=28.0):
        cam.location = Vector(pos)
        cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        sc.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"[REVIEW_R01] Rendered {fname}", flush=True)

    # 6 Fresh Independent Exterior Probes
    ext_probes = [
        # 1. NE slate corner tower, projecting window bay, 3D signage, entrance vestibule
        ("ext_01_ne_tower_signage_closeup.png", (38.0, 50.0, 4.2), (16.5, 35.0, 5.2), 34.0, 34.0, 125.0),
        # 2. Curved silver East drum, limestone shear tower, MCRF louvers, 7-bay MCRF glass stair curtain wall
        ("ext_02_east_drum_and_mcrf_curtainwall.png", (42.0, -34.0, 4.8), (11.0, -21.0, 5.4), 30.0, 34.0, 115.0),
        # 3. West F2 Birck skybridge collar, recessed brick loading dock bay, & central-west 2F window
        ("ext_03_west_skybridge_and_loading_dock.png", (-42.0, -6.0, 5.5), (-12.0, -2.0, 5.0), 30.0, 36.0, 235.0),
        # 4. South MCRF facade sun-fins, recessed glazed slot, SE limestone fin wall, SE stair canopy/steps
        ("ext_04_south_mcrf_and_se_corner.png", (18.0, -74.0, 4.2), (-2.0, -48.0, 5.2), 34.0, 35.0, 200.0),
        # 5. Rooftop louvered mechanical penthouses, sleeper-supported ducts, exhaust stacks, roof hatch
        ("ext_05_rooftop_penthouses_ducts_stacks.png", (-34.0, 4.0, 28.0), (2.0, -4.0, 11.2), 30.0, 40.0, 145.0),
        # 6. North Mitch Daniels Blvd facade & NW/NE corner wrap
        ("ext_06_north_facade_and_nw_corner.png", (-24.0, 72.0, 5.0), (2.0, 44.0, 5.5), 34.0, 35.0, 160.0),
    ]
    for fn, p, t, l, el, rot in ext_probes:
        setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.18, exposure=0.0)
        shoot(fn, p, t, l)

    # Remove ground plane for interior probes
    bpy.data.objects.remove(gnd, do_unlink=True)

    # 11 Fresh Independent Interior Probes
    setup_world(sc, sun_elev=34.0, sun_rot=125.0, strength=0.18, exposure=0.0)
    int_probes = [
        # 1. 2-story NE Main Atrium & staircase guardrails/stringers + mezzanine
        ("int_01_ne_atrium_stair_mezz.png", (9.2, 13.5, 2.0), (13.8, 29.5, 4.1), 22.0),
        # 2. 2-story MCRF East Glass Stair Atrium (from north looking south-east at stair & upper landing)
        ("int_02_mcrf_glass_stair_atrium.png", (5.5, -26.5, 2.2), (7.6, -39.5, 4.3), 22.0),
        # 3. 1F open modular wet labs & fume hoods / microscopes / stools
        ("int_03_1f_wet_lab_fume_hoods.png", (-12.5, 11.5, 1.9), (-2.5, 24.5, 1.6), 22.0),
        # 4. 2F MCRF open wet lab
        ("int_04_2f_mcrf_wet_lab.png", (-12.2, -39.2, 6.4), (-2.2, -27.0, 6.0), 22.0),
        # 5. 2F curved-drum glazed conference room
        ("int_05_drum_conference_2f.png", (11.4, -10.5, 6.4), (16.8, -7.2, 6.0), 22.0),
        # 6. 1F NE tower glazed conference room
        ("int_06_ne_tower_conference_1f.png", (11.7, 39.6, 1.95), (14.6, 43.8, 1.65), 21.0),
        # 7. 1F breakroom kitchenette (recessed sink, cabinets, fridge, microwave, café seating)
        ("int_07_breakroom_kitchenette.png", (12.0, 4.2, 1.95), (7.5, -0.5, 1.35), 22.0),
        # 8. 2F West skybridge lounge & Birck portal
        ("int_08_2f_west_skybridge_lounge.png", (-10.0, 12.2, 6.4), (-14.8, 15.6, 6.2), 21.0),
        # 9. 2F North Faculty/PI Office
        ("int_09_2f_faculty_pi_office.png", (-8.8, 39.6, 6.4), (-9.2, 43.8, 5.9), 21.0),
        # 10. 1F ADA Restroom close-up (vanity/sinks/doorway & stalls)
        ("int_10_ada_restroom_closeup.png", (1.8, -5.8, 1.9), (4.6, -2.2, 1.3), 21.0),
        # 11. 3F Mechanical Plant inside North Penthouse (open east service aisle)
        ("int_11_3f_mechanical_plant.png", (7.2, 3.8, 11.3), (1.0, 22.0, 10.7), 22.0),
    ]
    for fn, p, t, l in int_probes:
        shoot(fn, p, t, l)


if __name__ == "__main__":
    sc = run_audit()
    if "--audit-only" not in sys.argv:
        render_probes(sc)
        print("[REVIEW_R01 BIND] All independent audit checks and probes complete!", flush=True)
