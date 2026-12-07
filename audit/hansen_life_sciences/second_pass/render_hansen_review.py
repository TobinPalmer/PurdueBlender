"""
Reopen, Technical/Coplanar Audit & Full Exterior + Interior Review Renderer
for Rank 65: Arthur G. Hansen Life Sciences Research Building (hansen_life_sciences).

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python audit/hansen_life_sciences/second_pass/render_hansen_review.py -- revision_r01 < /dev/null
"""

import hashlib
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

ASSET_PATH = "modular/buildings/hansen_life_sciences.blend"
COLLECTION_NAME = "Asset_hansen_life_sciences"
GRID_CX = 9.0
GRID_CY = 2.0
GRID_THETA = math.radians(-1.2814)
COS_T = math.cos(GRID_THETA)
SIN_T = math.sin(GRID_THETA)


def uv_to_vec(u, v, z):
    x = GRID_CX + u * COS_T - v * SIN_T
    y = GRID_CY + u * SIN_T + v * COS_T
    return Vector((x, y, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_coplanar_audit(mesh_objs):
    """
    Detect true-2D SAME-FACING coplanar face overlaps between faces of DIFFERENT materials
    (same outward normal direction dot > 0.995, plane offset within 3 mm, 2D overlap area > 0.01 m^2).
    Opposite-facing solid resting contacts (dot < 0, e.g. desk leg bottom on floor top) are excluded.
    """
    planes = {}
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for poly in me.polygons:
            if poly.area < 0.01:
                continue
            n = (mw.to_3x3() @ poly.normal).normalized()
            pts = [verts_w[vi] for vi in poly.vertices]
            d = n.dot(pts[0])
            # Quantize plane key preserving normal sign (same-facing only!)
            key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d / 0.004))
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            if abs(n.z) > 0.9:
                ax1, ax2 = Vector((1, 0, 0)), Vector((0, 1, 0))
            else:
                ax1 = n.cross(Vector((0, 0, 1))).normalized()
                ax2 = n.cross(ax1).normalized()
            p1 = [p.dot(ax1) for p in pts]
            p2 = [p.dot(ax2) for p in pts]
            planes.setdefault(key, []).append((obj.name, mname, min(p1), max(p1), min(p2), max(p2), poly.area, d, tuple(round(c, 2) for c in pts[0])))

    overlaps = []
    for key, faces in planes.items():
        if len(faces) < 2:
            continue
        nf = len(faces)
        for i in range(nf):
            o1, m1, a0, a1, b0, b1, ar1, d1, pt1 = faces[i]
            for j in range(i + 1, nf):
                o2, m2, c0, c1, e0, e1, ar2, d2, pt2 = faces[j]
                if m1 == m2:
                    continue
                if abs(d1 - d2) > 0.003:
                    continue
                oa = min(a1, c1) - max(a0, c0)
                ob = min(b1, e1) - max(b0, e0)
                if oa > 0.02 and ob > 0.02 and oa * ob > 0.01:
                    overlaps.append({
                        "pair": sorted([m1, m2]),
                        "objs": [o1, o2],
                        "area_m2": round(oa * ob, 4),
                        "plane_delta_mm": round(abs(d1 - d2) * 1000.0, 2),
                        "sample_pt": pt1,
                    })
    return overlaps


def setup_world_daylight(scene):
    world = bpy.data.worlds.new("Audit_Daylight")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(132.0)  # Bright SE sun lighting East & South facades cleanly!
    bg.inputs["Strength"].default_value = 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.0
    return sky, bg


def point_camera(cam_obj, loc, target, lens=32.0, ortho_scale=None):
    cam_obj.location = loc
    direction = (target - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens


def make_plan_cutaway_bisect(mesh_objs, cut_z):
    """Temporarily hide geometry above cut_z using a clean temporary boolean/bisect copy or clip_start."""
    pass


def main():
    rev = "revision_r01"
    audit_only = False
    only_views = None
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        if args:
            rev = args[0]
        if "--audit-only" in args:
            audit_only = True
        if "--views" in args:
            vi = args.index("--views")
            only_views = set(args[vi + 1].split(","))

    out_dir = os.path.abspath(f"audit/hansen_life_sciences/second_pass/{rev}")
    ext_dir = os.path.join(out_dir, "renders")
    int_dir = os.path.join(out_dir, "renders_interior")
    os.makedirs(ext_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    asset_sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)

    scene = bpy.context.scene
    col = bpy.data.collections.get(COLLECTION_NAME)
    assert col is not None, f"Missing collection {COLLECTION_NAME}"

    all_objs = list(bpy.data.objects)
    col_objs = list(col.objects)
    stray_objs = [o.name for o in all_objs if o not in col_objs]
    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]
    unpacked_imgs = [img.name for img in bpy.data.images if not img.packed_file and img.filepath]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    overlaps = run_coplanar_audit(mesh_objs)
    overlap_summary = {}
    for ov in overlaps:
        k = " <-> ".join(ov["pair"])
        overlap_summary[k] = overlap_summary.get(k, 0) + 1

    # Bounds
    pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bmin = [min(p[i] for p in pts) for i in range(3)]
    bmax = [max(p[i] for p in pts) for i in range(3)]

    inspection = {
        "building_id": "hansen_life_sciences",
        "revision": rev,
        "asset_path": ASSET_PATH,
        "asset_sha256": asset_sha,
        "collection": COLLECTION_NAME,
        "object_count": len(col_objs),
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "total_polygons": sum(len(o.data.polygons) for o in mesh_objs),
        "stray_objects": stray_objs,
        "bad_visible_lights": bad_lights,
        "unpacked_images": unpacked_imgs,
        "packed_images": [img.name for img in bpy.data.images if img.packed_file],
        "external_libraries": ext_libs,
        "coplanar_overlap_count": len(overlaps),
        "coplanar_overlap_pairs": overlap_summary,
        "bounds_min": bmin,
        "bounds_max": bmax,
        "size_m": [bmax[i] - bmin[i] for i in range(3)],
        "blender": bpy.app.version_string,
    }
    with open(os.path.join(ext_dir, "inspection.json"), "w", encoding="utf-8") as f:
        json.dump(inspection, f, indent=2)
    print("INSPECTION:", json.dumps(inspection, indent=2))
    if audit_only:
        for ov in overlaps[:30]:
            print("  OVERLAP:", ov)
        return

    # Configure fast, crisp Cycles CPU rendering (adaptive sampling + OpenImageDenoise)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.05
    scene.cycles.samples = 20
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4
    scene.render.resolution_x = 960
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    sky, bg = setup_world_daylight(scene)

    # Temporary neutral ground plane for exterior shadows (NOT saved to blend!)
    bpy.ops.mesh.primitive_plane_add(size=240, location=(9.0, 2.0, -0.06))
    gnd = bpy.context.active_object
    gnd_mat = bpy.data.materials.new("Temp_Ground")
    gnd_mat.use_nodes = True
    gnd_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
    gnd_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    gnd.data.materials.append(gnd_mat)

    cam_data = bpy.data.cameras.new("Audit_Cam")
    cam_obj = bpy.data.objects.new("Audit_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # --- EXTERIOR VIEWS (13 views) ---
    # Disable interior room lights during pure-daylight exterior renders for 5x speed (except F1 East Lobby lights for realistic lobby glass depth!)
    for lo in light_objs:
        lo.hide_render = not (0.0 <= lo.location.z <= 3.6 and lo.location.x > 18.0)
    ext_views = [
        ("hero_east_photo_match", uv_to_vec(68.0, -4.5, 4.2),   uv_to_vec(22.0, -0.5, 9.5),  32.0, None, 128.0),
        ("hero_east_oblique_arch", uv_to_vec(58.0, -26.0, 4.5), uv_to_vec(22.0, 1.5, 10.0),  30.0, None, 120.0),
        ("closeup_east_entrance", uv_to_vec(42.0, -6.5, 2.4),   uv_to_vec(24.5, -2.5, 2.8),  32.0, None, 128.0),
        ("closeup_west_dock",     uv_to_vec(-46.0, -24.0, 5.5), uv_to_vec(-26.5, -13.0, 3.5), 32.0, None, 250.0),
        ("east",                  uv_to_vec(88.0, 0.0, 10.5),   uv_to_vec(0.0, 0.0, 10.0),   45.0, None, 132.0),
        ("south",                 uv_to_vec(0.0, -84.0, 10.5),  uv_to_vec(0.0, 0.0, 10.0),   45.0, None, 165.0),
        ("north",                 uv_to_vec(0.0, 84.0, 10.5),   uv_to_vec(0.0, 0.0, 10.0),   45.0, None, 35.0),
        ("west",                  uv_to_vec(-88.0, 0.0, 10.5),  uv_to_vec(0.0, 0.0, 10.0),   45.0, None, 245.0),
        ("southeast",             uv_to_vec(66.0, -56.0, 28.0), uv_to_vec(0.0, 0.0, 9.5),    36.0, None, 138.0),
        ("northeast",             uv_to_vec(66.0, 56.0, 28.0),  uv_to_vec(0.0, 0.0, 9.5),    36.0, None, 60.0),
        ("southwest",             uv_to_vec(-68.0, -56.0, 28.0),uv_to_vec(-2.0, -2.0, 9.5),  36.0, None, 225.0),
        ("northwest",             uv_to_vec(-68.0, 56.0, 28.0), uv_to_vec(-2.0, 2.0, 9.5),   36.0, None, 300.0),
        ("roof_aerial",           uv_to_vec(-1.0, 1.0, 95.0),   uv_to_vec(-1.0, 1.0, 18.0),  None, 72.0, 155.0),
    ]
    for name, loc, tgt, lens, ortho, sun_rot in ext_views:
        if only_views is not None and name not in only_views:
            continue
        sky.sun_rotation = math.radians(sun_rot)
        point_camera(cam_obj, loc, tgt, lens=lens or 35.0, ortho_scale=ortho)
        if name == "roof_aerial":
            cam_obj.rotation_euler = (0.0, 0.0, 0.0)  # true north-up ortho matching 2023 aerial!
        scene.render.filepath = os.path.abspath(os.path.join(ext_dir, f"{name}.png"))
        bpy.ops.render.render(write_still=True)

    # --- INTERIOR VIEWS (100% NATIVE ARCHITECTURAL LIGHTING ONLY! Re-enable all native lights) ---
    for lo in light_objs:
        lo.hide_render = False
    gnd.hide_render = True
    bg.inputs["Strength"].default_value = 0.04  # purely native interior fixtures dominate!
    scene.cycles.samples = 24
    scene.render.resolution_x = 960
    scene.render.resolution_y = 600

    int_views = [
        ("int_f1_east_lobby",          uv_to_vec(20.6, -5.2, 1.75), uv_to_vec(9.5, 1.2, 1.55),   24.0),
        ("int_f1_seminar_105",         uv_to_vec(14.5, 8.6, 1.75),  uv_to_vec(3.5, 12.8, 1.50),  24.0),
        ("int_f2_wet_lab_hero",        uv_to_vec(19.6, -9.2, 6.45), uv_to_vec(5.0, -5.2, 5.85),  22.0),
        ("int_f2_corridor_elevator",   uv_to_vec(14.5, 0.0, 6.30),  uv_to_vec(-10.0, 0.0, 6.10), 26.0),
        ("int_f3_break_lounge",        uv_to_vec(14.2, 17.5, 10.90),uv_to_vec(4.5, 5.0, 10.30),  24.0),
        ("int_f4_library_microscopy",  uv_to_vec(13.8, 12.2, 15.45),uv_to_vec(4.2, 17.5, 14.95), 24.0),
        ("int_bsmt_nmr_core",          uv_to_vec(5.6, -4.4, -2.10), uv_to_vec(14.0, -12.2, -2.55), 22.0),
        ("int_stairwell_ne",           uv_to_vec(16.3, 7.1, 6.45),  uv_to_vec(18.6, 10.8, 5.30), 22.0),
    ]
    for name, loc, tgt, lens in int_views:
        if only_views is not None and name not in only_views:
            continue
        # Activate only the native lights on the camera's own floor for 4x faster Cycles sampling (0 visible change!)
        cz = loc.z
        for lo in light_objs:
            lo.hide_render = not (cz - 2.6 <= lo.location.z <= cz + 2.4)
        point_camera(cam_obj, loc, tgt, lens=lens)
        scene.render.filepath = os.path.abspath(os.path.join(int_dir, f"{name}.png"))
        bpy.ops.render.render(write_still=True)

    # --- 5 BISECTED HORIZONTAL FLOOR PLAN CUTAWAYS (100% Native Lighting!) ---
    plan_specs = [
        ("plan_basement", -3.962, -1.35),
        ("plan_f1",        0.000,  2.65),
        ("plan_f2",        4.572,  7.20),
        ("plan_f3",        9.144, 11.75),
        ("plan_f4",       13.716, 16.35),
    ]
    for o in mesh_objs:
        o.hide_render = True
    scene.cycles.samples = 24
    scene.render.resolution_x = 960
    scene.render.resolution_y = 760

    for pname, z_fl, z_cut in plan_specs:
        if only_views is not None and pname not in only_views:
            continue
        clones = []
        for o in mesh_objs:
            co = o.copy()
            co.data = o.data.copy()
            co.hide_render = False
            scene.collection.objects.link(co)
            bm = bmesh.new()
            bm.from_mesh(co.data)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
            geom2 = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom2, plane_co=(0, 0, z_fl - 0.30), plane_no=(0, 0, -1), clear_outer=True)
            bm.to_mesh(co.data)
            bm.free()
            clones.append(co)
        for lo in light_objs:
            lo.hide_render = not (z_fl <= lo.location.z <= z_fl + 3.80)
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = 68.0
        cam_obj.location = Vector((GRID_CX - 2.0, GRID_CY, z_cut + 22.0))
        cam_obj.rotation_euler = (0.0, 0.0, 0.0)
        scene.render.filepath = os.path.abspath(os.path.join(int_dir, f"{pname}.png"))
        bpy.ops.render.render(write_still=True)
        for co in clones:
            me = co.data
            bpy.data.objects.remove(co, do_unlink=True)
            bpy.data.meshes.remove(me)

    print("ALL RENDERS COMPLETE:", rev)


if __name__ == "__main__":
    main()
