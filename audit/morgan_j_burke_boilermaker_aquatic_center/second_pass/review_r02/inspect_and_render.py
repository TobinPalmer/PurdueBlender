"""Independent Second-Pass Visual & Technical Reviewer script (review_r02)
for Rank 160: Morgan J. Burke Boilermaker Aquatic Center (morgan_j_burke_boilermaker_aquatic_center).

Performs independent technical verification (including 4mm & 6mm SAT coplanar overlap checks
for BOTH different-material and cross-object same-material faces) and renders 4 fresh exterior
+ 9 fresh interior Cycles METAL GPU probes (1280x800, 48spp, OpenImageDenoise, neutral daylight).
Never modifies the saved .blend asset.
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

ASSET_ID = "morgan_j_burke_boilermaker_aquatic_center"
EXPECTED_SHA256 = "270062d02a1d982fc222d7e808085b219f5486d11481d44a0631dcf326af5cb7"
MASTER_ORIGIN_XY = (-808.683, 80.337)

ASSET_ABS = os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))
BASELINE_ABS = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "baseline", "baseline.blend"))
MANIFEST_ABS = os.path.abspath(os.path.join("modular", "manifest.json"))
REV_DIR = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "review_r02"))
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

SCENE_NAME = "Scene"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

THETA = math.radians(-1.5251)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvz(u: float, v: float, z: float) -> Vector:
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def sha256_file(path: str) -> str:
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


def inspect_baseline_and_manifest():
    baseline_info = None
    if os.path.isfile(BASELINE_ABS):
        bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
        mn_env = Vector((1e9, 1e9, 1e9))
        mx_env = Vector((-1e9, -1e9, -1e9))
        env_count = 0
        for ob in bpy.context.scene.objects:
            if ob.type != "MESH":
                continue
            nl = ob.name.lower()
            if "envelope" in nl or "r1 |" in nl:
                env_count += 1
                mw = ob.matrix_world
                for v in ob.data.vertices:
                    wp = mw @ v.co
                    mn_env.x, mn_env.y, mn_env.z = min(mn_env.x, wp.x), min(mn_env.y, wp.y), min(mn_env.z, wp.z)
                    mx_env.x, mx_env.y, mx_env.z = max(mx_env.x, wp.x), max(mx_env.y, wp.y), max(mx_env.z, wp.z)
        baseline_info = {
            "file": "baseline.blend",
            "envelope_mesh_count": env_count,
            "envelope_bounds_local_m": {
                "x": [round(mn_env.x, 4), round(mx_env.x, 4)],
                "y": [round(mn_env.y, 4), round(mx_env.y, 4)],
                "z": [round(mn_env.z, 4), round(mx_env.z, 4)],
            },
        }

    manifest_info = {}
    if os.path.isfile(MANIFEST_ABS):
        with open(MANIFEST_ABS) as f:
            mdata = json.load(f)
        entries = mdata if isinstance(mdata, list) else mdata.get("buildings", mdata.get("assets", []))
        for e in entries:
            if e.get("id") == ASSET_ID:
                manifest_info["detailed_entry"] = {
                    "id": e.get("id"),
                    "kind": e.get("kind"),
                    "scene": e.get("scene"),
                    "collection": e.get("collection"),
                    "local_coordinates": e.get("local_coordinates"),
                    "placement_origin_xy_m": e.get("placement_origin_xy_m"),
                }
            elif e.get("id") == "massing_morgan_j_burke_boilermaker_aquatic_center_2e6697f":
                wb = e.get("bounds_world_m")
                ox, oy = MASTER_ORIGIN_XY
                manifest_info["massing_gis_bounds_in_local_m"] = {
                    "x": [round(wb[0][0] - ox, 4), round(wb[0][1] - ox, 4)],
                    "y": [round(wb[1][0] - oy, 4), round(wb[1][1] - oy, 4)],
                    "z": [round(wb[2][0], 4), round(wb[2][1], 4)],
                }
    return baseline_info, manifest_info


def run_audit():
    baseline_info, manifest_info = inspect_baseline_and_manifest()

    actual_sha = sha256_file(ASSET_ABS)
    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    all_scenes = [s.name for s in bpy.data.scenes]
    all_cols = [c.name for c in bpy.data.collections]
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cameras = [o for o in bpy.data.objects if o.type == "CAMERA"]
    empties = [o for o in col_objs if o.type == "EMPTY"]
    font_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]

    root = bpy.data.objects.get(ROOT_NAME)
    root_loc = [round(c, 6) for c in root.location] if root else None
    root_rot = [round(c, 6) for c in root.rotation_euler] if root else None
    root_scale = [round(c, 6) for c in root.scale] if root else None
    unparented = [o.name for o in col_objs if o != root and o.parent != root]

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
    invalid_packed_images = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            w, h = list(img.size)
            psize = img.packed_file.size
            ok = (w > 0 and h > 0 and psize > 0)
            rec = {"name": img.name, "size": [w, h], "packed_bytes": psize, "valid": ok}
            packed_images.append(rec)
            if not ok:
                invalid_packed_images.append(rec)
        elif img.filepath:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})

    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    shell_bounds = None
    total_verts = 0
    total_faces = 0
    mesh_info = []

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
            "bounds_x": [round(om.x, 3), round(ox.x, 3)],
            "bounds_y": [round(om.y, 3), round(ox.y, 3)],
            "bounds_z": [round(om.z, 3), round(ox.z, 3)],
        })
        if ob.name == "AQUA_ExteriorShell":
            shell_bounds = {
                "x": [round(om.x, 4), round(ox.x, 4)],
                "y": [round(om.y, 4), round(ox.y, 4)],
                "z": [round(om.z, 4), round(ox.z, 4)],
                "dx": round(ox.x - om.x, 4),
                "dy": round(ox.y - om.y, 4),
                "dz": round(ox.z - om.z, 4),
            }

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

            ml = mat_name.lower()
            is_glass = (("glass" in ml or "glaz" in ml or "window" in ml) and "fiberglass" not in ml)
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    du = c.x * COS_T + c.y * SIN_T
                    dv = -c.x * SIN_T + c.y * COS_T
                    glazing_polys.append((ob.name, mat_name, c, n, area, du, dv))
            elif "water" not in ml:
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))

            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            d = n.dot(c)
            tris_data.append((nkey, d, n, mat_name, ob.name, pts3, c))
        bm.free()

    # Independent SAT same-facing coplanar overlap check (4mm & 6mm):
    # tracks diff-material, cross-object same-material, AND same-object same-material
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    diff_4mm, diff_6mm = [], []
    xobj_same_4mm, xobj_same_6mm = [], []
    sobj_same_4mm = []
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
                elif obi != obj:
                    xobj_same_6mm.append(rec)
                    if dist <= 0.004:
                        xobj_same_4mm.append(rec)
                else:
                    if dist <= 0.004:
                        sobj_same_4mm.append(rec)

    # Independent blocked-exterior-glazing raycast check
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glazing_count = 0
    blocked_glazing = []
    for obn, matn, c, n, area, du, dv in glazing_polys:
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
        if 0.005 < hit_dist < 0.30:
            hob, hmat = opaque_meta[hit_idx]
            hm_l = hmat.lower()
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn,
                    "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4),
                    "uvz": [round(du, 2), round(dv, 2), round(c.z, 2)],
                })

    report = {
        "building_id": ASSET_ID,
        "revision": "revision_r02",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": actual_sha,
        "expected_sha256": EXPECTED_SHA256,
        "sha256_match": actual_sha == EXPECTED_SHA256,
        "scene_name": sc.name,
        "all_scenes": all_scenes,
        "scene_match": (sc.name == SCENE_NAME and all_scenes == [SCENE_NAME]),
        "all_collections": all_cols,
        "single_collection_only": all_cols == [COL_NAME],
        "collection_name": col.name,
        "root_name": root.name if root else None,
        "root_location": root_loc,
        "root_rotation": root_rot,
        "root_scale": root_scale,
        "unparented_objects": unparented,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "font_object_count": len(font_objs),
        "stray_objects": stray,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "lights": light_summary,
        "packed_images": packed_images,
        "invalid_packed_images": invalid_packed_images,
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
        "exterior_shell_bounds_m": shell_bounds,
        "baseline_comparison": baseline_info,
        "manifest_comparison": manifest_info,
        "non_ground_diff_mat_coplanar_4mm": len(diff_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(diff_6mm),
        "cross_obj_same_mat_coplanar_4mm": len(xobj_same_4mm),
        "cross_obj_same_mat_coplanar_6mm": len(xobj_same_6mm),
        "same_obj_same_mat_coplanar_4mm": len(sobj_same_4mm),
        "diff_coplanar_samples": diff_6mm[:25],
        "xobj_same_coplanar_samples": xobj_same_6mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "meshes": mesh_info,
    }
    with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    print(
        f"[REVIEW r02 AQUA] SHA_MATCH={report['sha256_match']} ({actual_sha[:12]}...) "
        f"scene={sc.name} cols={all_cols} objs={len(col_objs)} stray={len(stray)} "
        f"cams={len(cameras)} fonts={len(font_objs)} bad_lights={len(bad_lights)} "
        f"diffSAT4={len(diff_4mm)} diffSAT6={len(diff_6mm)} "
        f"xobjSameSAT4={len(xobj_same_4mm)} xobjSameSAT6={len(xobj_same_6mm)} "
        f"sobjSame4={len(sobj_same_4mm)} blocked_glazing={len(blocked_glazing)}/{ext_glazing_count}",
        flush=True,
    )
    return sc


def configure_cycles_metal(sc):
    sc.render.engine = "CYCLES"
    used_gpu = False
    try:
        cprefs = bpy.context.preferences.addons["cycles"].preferences
        cprefs.compute_device_type = "METAL"
        cprefs.get_devices()
        gpu_enabled = False
        for d in cprefs.devices:
            if d.type == "METAL":
                d.use = True
                gpu_enabled = True
            else:
                d.use = False
        if gpu_enabled:
            sc.cycles.device = "GPU"
            used_gpu = True
        else:
            sc.cycles.device = "CPU"
    except Exception as exc:
        print(f"[REVIEW r02] METAL init fallback to CPU: {exc}", flush=True)
        sc.cycles.device = "CPU"

    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.use_light_tree = True
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.use_persistent_data = True
    print(f"[REVIEW r02] Cycles configured: device={'METAL GPU' if used_gpu else 'CPU'} 48spp OIDN 1280x800", flush=True)


def setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("ReviewR02_Daylight")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def render_probes(sc):
    configure_cycles_metal(sc)

    cam_d = bpy.data.cameras.new("_rev2_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 400.0
    cam = bpy.data.objects.new("_rev2_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    me = bpy.data.meshes.new("_rev2_gnd")
    bm = bmesh.new()
    s = 160.0
    bm.faces.new([
        bm.verts.new(uvz(-s, -s, -0.02)),
        bm.verts.new(uvz(s, -s, -0.02)),
        bm.verts.new(uvz(s, s, -0.02)),
        bm.verts.new(uvz(-s, s, -0.02)),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_rev2_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.26, 0.26, 0.25, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_rev2_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(fname, pos, tgt, lens=28.0):
        cam.location = uvz(*pos)
        cam.rotation_euler = (uvz(*tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        sc.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"  [REVIEW r02] Rendered {fname}", flush=True)

    # 4 Fresh Independent Exterior Probes targeting EXT-1, EXT-2, NE Penthouse, Roof Hatch & South SE Window
    ext_probes = [
        ("ext_01_north_canopy_columns_eyebrow.png", (-14.5,  67.5,  5.5), ( -1.5,  47.5,  4.8), 32.0, 34.0, 150.0),
        ("ext_02_ne_penthouse_stair_vestibule.png", ( 34.0,  62.0,  7.2), ( 13.0,  40.0,  4.5), 32.0, 35.0, 115.0),
        ("ext_03_nw_corner_west_piers_brick.png",   (-56.0,  46.0,  7.5), (-27.0,   4.0,  6.5), 32.0, 35.0, 215.0),
        ("ext_04_se_rtus_roof_hatch_south_win.png", ( 54.0, -68.0, 16.5), ( 12.0, -28.0,  6.5), 32.0, 35.0,  45.0),
    ]
    for fn, p, t, l, el, rot in ext_probes:
        setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.16, exposure=0.0)
        shoot(fn, p, t, l)

    bpy.data.objects.remove(gnd, do_unlink=True)

    # 9 Fresh Independent Interior Probes targeting ALL r01 findings + all new r02 rooms/features
    setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.12)
    int_probes = [
        ("int_01_bleachers_zfight_recheck.png",       (-23.5,  25.0,  5.4), ( 11.0,  -2.0,  5.2), 20.0),
        ("int_02_lobby_stair_penthouse_skywalk.png",  ( -3.5,  45.5,  2.1), ( 12.5,  41.5,  3.6), 20.0),
        ("int_03_diving_tower_stairs_springboards.png",(-17.5,-26.5,  4.2), ( -8.5, -43.5,  5.0), 22.0),
        ("int_04_blocks_flags_bulkheads_equip.png",   (  9.5,  34.5,  1.8), ( -4.0,   6.0,  1.5), 22.0),
        ("int_05_locker_wet_zone_vanities.png",       ( 18.2,  25.0,  1.75),( 19.6,  35.5,  1.45), 20.0),
        ("int_06_ne_skywalk_and_natatorium_link.png", (  4.5,  23.5,  5.2), ( 14.5,  36.5,  5.4), 22.0),
        ("int_07_se_mezzanine_video_suite_rev.png",   (  7.5, -44.5,  6.3), ( 14.5, -31.0,  5.8), 20.0),
        ("int_08_se_filtration_plant_reverse.png",    ( 19.5, -27.5,  2.0), ( 10.0, -40.5,  1.5), 20.0),
        ("int_09_east_restroom_ada_stalls.png",       ( 13.8,   6.5,  1.75),( 22.0,   6.5,  1.45), 20.0),
    ]
    for fn, p, t, l in int_probes:
        shoot(fn, p, t, l)


if __name__ == "__main__":
    sc = run_audit()
    if "--audit-only" not in sys.argv:
        render_probes(sc)
        print("[REVIEW r02 AQUA] All independent probes complete!", flush=True)
