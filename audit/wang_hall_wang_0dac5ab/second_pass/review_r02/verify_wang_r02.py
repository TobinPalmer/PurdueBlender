"""Independent verifier geometry, portability, clipping, and 100%-native interior renderer for Wang Hall (r02)."""
import os
import json
import math
import hashlib
from collections import defaultdict, Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = os.path.abspath("modular/buildings/massing_wang_hall_wang_0dac5ab.blend")
OUT_DIR = os.path.abspath("audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders")
OUT_JSON = os.path.abspath("audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/geometry_inspection.json")
EXPECTED_COL = "Asset_massing_wang_hall_wang_0dac5ab"

UX, UY = 0.637036, -0.770834
VX, VY = 0.770834, 0.637036
UMIN = -52.8330
VMIN = -19.0670


def uvz(u, v, z):
    ru = u + UMIN
    rv = v + VMIN
    return Vector((ru * UX + rv * VX, ru * UY + rv * VY, z))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def get_world_bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type not in {"MESH", "CURVE", "FONT"}:
            continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx


def run_geometry_inspection():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    digest = sha256(ASSET_PATH)

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    col = bpy.data.collections.get(EXPECTED_COL)
    objs = list(col.all_objects) if col else []
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    mn, mx = get_world_bbox(objs)

    total_verts = 0
    total_faces = 0
    mesh_count = 0
    light_count = 0
    visible_lights = []
    for o in objs:
        if o.type == "LIGHT":
            light_count += 1
            if getattr(o, "visible_camera", True) or getattr(o, "visible_glossy", True):
                visible_lights.append({
                    "name": o.name,
                    "visible_camera": getattr(o, "visible_camera", None),
                    "visible_glossy": getattr(o, "visible_glossy", None),
                })
        elif o.type == "MESH":
            mesh_count += 1
            total_verts += len(o.data.vertices)
            total_faces += len(o.data.polygons)

    packed_images = [img.name for img in bpy.data.images if img.packed_file is not None]
    unpacked_images = [
        {"name": img.name, "filepath": img.filepath}
        for img in bpy.data.images if img.source == "FILE" and img.packed_file is None
    ]
    libraries = [lib.filepath for lib in bpy.data.libraries]

    # Coplanar same-normal z-fighting check
    faces = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "None" for m in o.data.materials]
        for p in o.data.polygons:
            if p.area < 0.08:
                continue
            verts = [mw @ o.data.vertices[vi].co for vi in p.vertices]
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            faces.append((o.name, p.index, mname, c, n, p.area, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

    grid = defaultdict(list)
    for i, f in enumerate(faces):
        bb = f[6]
        x0, x1 = int(math.floor(bb[0] / 3.0)), int(math.floor(bb[1] / 3.0))
        y0, y1 = int(math.floor(bb[2] / 3.0)), int(math.floor(bb[3] / 3.0))
        z0, z1 = int(math.floor(bb[4] / 3.0)), int(math.floor(bb[5] / 3.0))
        if (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 150:
            continue
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    grid[(gx, gy, gz)].append(i)

    seen = set()
    same_norm_pairs = Counter()
    diff_mat_total = 0
    diff_mat_samples = []
    for idxs in grid.values():
        if len(idxs) < 2 or len(idxs) > 80:
            continue
        for a in range(len(idxs)):
            i = idxs[a]; fi = faces[i]
            for b in range(a + 1, len(idxs)):
                j = idxs[b]
                if (i, j) in seen:
                    continue
                seen.add((i, j))
                fj = faces[j]
                if fi[4].dot(fj[4]) < 0.999:
                    continue
                dplane = abs((fj[3] - fi[3]).dot(fi[4]))
                if dplane > 0.002:
                    continue
                bi, bj = fi[6], fj[6]
                ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
                oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
                oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
                ov = sorted([ox, oy, oz], reverse=True)
                if ov[0] > 0.05 and ov[1] > 0.05:
                    key = tuple(sorted([(fi[0], fi[2]), (fj[0], fj[2])]))
                    same_norm_pairs[f"{key[0][0]}:{key[0][1]} vs {key[1][0]}:{key[1][1]}"] += 1
                    if fi[2] != fj[2]:
                        diff_mat_total += 1
                        if len(diff_mat_samples) < 35:
                            diff_mat_samples.append({
                                "a": f"{fi[0]}:{fi[2]}", "b": f"{fj[0]}:{fj[2]}",
                                "plane_dist": round(dplane, 5),
                                "overlap": [round(ov[0], 3), round(ov[1], 3)],
                                "center_a": [round(v, 3) for v in fi[3]],
                            })

    # Exterior glazing obstruction raycast
    ext_wall_bm = bmesh.new()
    glass_polys = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        has_glass = any("glass" in m.lower() or "glaz" in m.lower() for m in mats)
        is_wall_or_slab = any(k in o.name.lower() for k in ("wall", "slab", "floor", "brick", "partition", "core"))
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(o.data)
        bm_tmp.transform(mw)
        bm_tmp.faces.ensure_lookup_table()
        if has_glass and ("ext" in o.name.lower() or "win" in o.name.lower() or "glass" in o.name.lower()):
            for f in bm_tmp.faces:
                mname = mats[f.material_index] if f.material_index < len(mats) else ""
                if ("glass" in mname.lower() or "glaz" in mname.lower()) and f.calc_area() > 0.15 and abs(f.normal.z) < 0.3:
                    glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
        if is_wall_or_slab and not ("glass" in o.name.lower() or "railing" in o.name.lower()):
            del_f = [f for f in bm_tmp.faces if "glass" in (mats[f.material_index] if f.material_index < len(mats) else "").lower()]
            if del_f:
                bmesh.ops.delete(bm_tmp, geom=del_f, context="FACES")
            me_tmp = bpy.data.meshes.new("_tmp_w")
            bm_tmp.to_mesh(me_tmp)
            ext_wall_bm.from_mesh(me_tmp)
            bpy.data.meshes.remove(me_tmp)
        bm_tmp.free()

    bvh_w = BVHTree.FromBMesh(ext_wall_bm)
    ext_wall_bm.free()

    blocked = []
    for oname, fidx, c, n, area, mname in glass_polys:
        for sign in (1.0, -1.0):
            hit, hn, hidx, dist = bvh_w.ray_cast(c + n * (sign * 0.03), n * sign, 0.25)
            if hit is not None:
                blocked.append({
                    "obj": oname, "face": fidx, "mat": mname, "area": round(area, 3),
                    "center": [round(v, 3) for v in c], "dir_sign": sign,
                    "hit_dist": round(dist, 4), "hit_loc": [round(v, 3) for v in hit],
                })

    report = {
        "asset_path": ASSET_PATH,
        "asset_sha256": digest,
        "expected_collection": EXPECTED_COL,
        "collection_found": col is not None,
        "object_count": len(objs),
        "mesh_count": mesh_count,
        "light_count": light_count,
        "visible_lights": visible_lights,
        "leaked_objects": leaked,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "packed_images": packed_images,
        "unpacked_external_images": unpacked_images,
        "external_libraries": libraries,
        "same_normal_coplanar_total": sum(same_norm_pairs.values()),
        "same_normal_coplanar_top": dict(same_norm_pairs.most_common(25)),
        "diff_material_coplanar_total": diff_mat_total,
        "diff_material_zfight_samples": diff_mat_samples,
        "glazing_checked": len(glass_polys),
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_sample": blocked[:20],
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("WANG r02 SHA256:", digest)
    print("Collection:", col is not None, "Objects:", len(objs), "Meshes:", mesh_count, "Lights:", light_count, "VisLights:", len(visible_lights), "Leaked:", len(leaked))
    print("Bounds:", report["bounds_min"], "..", report["bounds_max"], "Size:", report["size_m"])
    print("Packed imgs:", packed_images, "Unpacked:", len(unpacked_images))
    print("Same-normal coplanar:", report["same_normal_coplanar_total"], "Diff-mat:", diff_mat_total)
    print("Glazing checked:", len(glass_polys), "Blocked:", len(blocked), flush=True)


def setup_scene(rx, ry, samples, interior=False):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.use_light_tree = False
    sc.cycles.sample_clamp_indirect = 3.0
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.05 if interior else -0.05

    w = bpy.data.worlds.new("VER_WANG_W")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.54, 0.64, 0.78, 1.0)
    bg.inputs[1].default_value = 0.85
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"):
            bpy.data.objects.remove(o, do_unlink=True)

    sd = bpy.data.lights.new("VER_Sun", "SUN")
    sd.energy = 3.6; sd.angle = math.radians(1.5)
    sun = bpy.data.objects.new("VER_Sun", sd)
    sc.collection.objects.link(sun)
    az = math.radians(210.0); el = math.radians(44.0)
    d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()

    if not interior:
        bpy.ops.mesh.primitive_plane_add(size=450.0, location=(0.0, 0.0, -0.015))
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM"); gm.use_nodes = True
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.36, 0.36, 0.35, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc


def render_cam(sc, fn, loc, tgt, lens=28.0, ortho=None, rot_z=None):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens; cd.clip_start = 0.08; cd.clip_end = 800.0
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    c = bpy.data.objects.new("VER_Cam", cd)
    sc.collection.objects.link(c)
    c.location = loc
    if rot_z is not None:
        c.rotation_euler = (0.0, 0.0, rot_z)
    else:
        c.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fn, flush=True)


def run_renders():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Exterior independent views matching CSO & Purdue photos
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(780, 500, 12, interior=False)
    ext_shots = [
        ("ext_match_nw_corner.png", uvz(-22.0, -18.0, 2.8), uvz(36.0, 12.0, 9.0), 26.0, None, None),
        ("ext_match_sw_atrium.png", uvz(30.0, -24.0, 2.6), uvz(52.0, 4.0, 9.8), 32.0, None, None),
        ("ext_match_se_elevated.png", uvz(132.0, -26.0, 22.0), uvz(68.0, 15.0, 10.5), 28.0, None, None),
        ("ext_match_ne_parking.png", uvz(118.0, 72.0, 16.0), uvz(52.0, 22.0, 9.0), 28.0, None, None),
        ("ext_detail_se_radome.png", uvz(124.0, 10.0, 8.5), uvz(104.0, 22.0, 10.5), 26.0, None, None),
        ("ext_roof_ortho.png", Vector((uvz(53.5, 18.0, 0.0).x, uvz(53.5, 18.0, 0.0).y, 120.0)), uvz(53.5, 18.0, 0.0), 35.0, 118.0, math.atan2(UY, UX)),
    ]
    for fn, loc, tgt, lens, ortho, rz in ext_shots:
        render_cam(sc, fn, loc, tgt, lens=lens, ortho=ortho, rot_z=rz)

    # 2. Interior eye-level views — 100% NATIVE LIGHTING (ZERO injected studio lights!)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(760, 480, 12, interior=True)
    int_shots = [
        ("int_atrium_4story.png", uvz(50.5, 4.5, 2.1), uvz(52.5, 26.0, 9.2), 19.0),
        ("int_L2_open_neighborhood.png", uvz(77.5, 11.2, 6.1), uvz(91.0, 18.5, 5.7), 21.0),
        ("int_L2_mediascape_alcove.png", uvz(64.5, 20.5, 6.1), uvz(65.5, 25.8, 5.8), 21.0),
        ("int_L3_ideas_makerspace.png", uvz(86.8, 12.6, 10.0), uvz(94.5, 20.0, 9.7), 20.0),
        ("int_L2_red_soffit_kitchenette.png", uvz(66.5, 3.6, 6.1), uvz(72.5, 8.8, 5.8), 20.0),
        ("int_L2_prof_ed_corridor.png", uvz(36.2, 22.4, 6.05), uvz(28.0, 23.5, 6.0), 19.0),
        ("int_L2_seminar_classroom.png", uvz(18.0, 4.2, 6.1), uvz(6.0, 14.5, 5.7), 20.0),
        ("int_L1_ece_power_labs.png", uvz(78.2, 4.2, 1.9), uvz(89.5, 16.5, 1.5), 21.0),
    ]
    for fn, loc, tgt, lens in int_shots:
        render_cam(sc, fn, loc, tgt, lens=lens)

    # 3. Independent bisected orthographic floor cutaways (ALL 4 FLOORS: L4 -> L3 -> L2 -> L1)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(960, 520, 10, interior=False)
    sc.view_settings.exposure = -0.25
    col = bpy.data.collections.get(EXPECTED_COL)
    for o in list(bpy.data.objects):
        if o.type == "LIGHT" and o.name != "VER_Sun":
            o.hide_render = True
    center = uvz(53.5, 18.0, 0.0)
    for fn, z_slice in [("cutaway_L4.png", 14.65), ("cutaway_L3.png", 10.75), ("cutaway_L2.png", 6.85), ("cutaway_L1.png", 3.00)]:
        for o in list(col.all_objects):
            if o.type != "MESH":
                continue
            if o.name.startswith("WANG_ExtRoof") or o.name.startswith("WANG_ExtTower") or o.name.startswith("WANG_IntCeil"):
                o.hide_render = True
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.bisect_plane(
                bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                plane_co=(0.0, 0.0, z_slice), plane_no=(0.0, 0.0, 1.0),
                clear_outer=True, clear_inner=False
            )
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
        render_cam(sc, fn, Vector((center.x, center.y, 48.0)), center, ortho=116.0, rot_z=math.atan2(UY, UX))


if __name__ == "__main__":
    run_geometry_inspection()
    run_renders()
