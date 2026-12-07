"""Matched-angle exterior + cutaway floor plan + 100%-native interior review renderer for Marriott Hall.

Run:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python audit/massing_marriot_hall_7cd3eb5/second_pass/render_mrrt_review.py < /dev/null -- \
    modular/buildings/massing_marriot_hall_7cd3eb5.blend \
    audit/massing_marriot_hall_7cd3eb5/second_pass/revision_r01/renders \
    audit/massing_marriot_hall_7cd3eb5/second_pass/revision_r01/renders_interior \
    <mode: ext | cut | int1 | int2 | all>
"""

import bpy
import sys
import os
import math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend_path = os.path.abspath(argv[0])
ext_dir = os.path.abspath(argv[1])
int_dir = os.path.abspath(argv[2])
mode = argv[3] if len(argv) > 3 else "all"

os.makedirs(ext_dir, exist_ok=True)
os.makedirs(int_dir, exist_ok=True)

OX, OY, ANG = -280.50, -311.00, 0.0040579
CA, SA = math.cos(ANG), math.sin(ANG)

def uvz(u, v, z):
    return Vector((OX + u * CA - v * SA, OY + u * SA + v * CA, z))


def setup_scene(is_interior=False, samples=22, res_x=1000, res_y=640):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 5
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.image_settings.file_format = "PNG"

    # Physical daylight sky (matching neutral multiple-scattering sky; zero fake interior fill!)
    w = bpy.data.worlds.new("MRRT_ReviewWorld")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.18
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(40.0)
    sky.sun_rotation = math.radians(135.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

    # Neutral ground plane for exterior context
    if not is_interior:
        bpy.ops.mesh.primitive_plane_add(size=400.0, location=(OX, OY, -0.02))
        gp = bpy.context.active_object
        gp.name = "MRRT_GroundPlane"
        gm = bpy.data.materials.new("MRRT_GroundMat")
        gm.use_nodes = True
        gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
        gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
        gp.data.materials.append(gm)

    # Color management
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = 0.15 if is_interior else 0.0


def render_cam(name, out_dir, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name + "_cam")
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.type = "PERSP"
        cd.lens = lens
    cd.clip_start = 0.08
    cd.clip_end = 600.0
    co = bpy.data.objects.new(name + "_cam", cd)
    sc.collection.objects.link(co)
    p = uvz(*loc_uvz)
    t = uvz(*tgt_uvz)
    co.location = p
    direction = (t - p).normalized()
    co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    out_path = os.path.join(out_dir, name + ".png")
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", out_path)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd)


def render_ext():
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    setup_scene(is_interior=False, samples=28, res_x=1100, res_y=720)
    views = [
        # Matched to CSO V2 (SE corner daylight oblique — State St + University St)
        ("matched_se_oblique_v2", (36.0, -52.0, 2.8), (1.0, -14.0, 5.2), 28.0),
        # Matched to CSO V1 (East University St oblique — SE pier, Lavazza, MARRIOTT HALL, 7 windows)
        ("matched_east_oblique_v1", (36.0, -40.0, 2.4), (10.0, -12.0, 5.0), 26.0),
        # Matched to Purdue V3 (SE Entrance & MARRIOTT HALL close-up)
        ("matched_se_entry_v3", (28.5, -33.5, 2.0), (14.5, -19.5, 4.4), 24.0),
        # South elevation (State St 5-bay facade + sunshades + SW pier)
        ("matched_south_facade", (2.0, -64.0, 5.0), (2.0, -31.0, 5.5), 32.0),
        # West facade (1-story John Purdue Room chimney + 4 West windows + 2F West wing + North Wing)
        ("matched_west_oblique", (-42.0, -36.0, 6.5), (-12.0, -4.0, 4.5), 26.0),
        # North-East oblique (North Wing brick, loading dock, roof parapet, NE corner loggia)
        ("matched_ne_north_oblique", (34.0, 50.0, 10.5), (-1.0, 12.0, 4.8), 28.0),
        # Aerial roof matched to Esri A1 (north-up top oblique)
        ("matched_roof_aerial_a1", (0.0, -18.0, 82.0), (0.0, 0.0, 5.0), 42.0),
    ]
    for name, loc, tgt, lens in views:
        render_cam(name, ext_dir, loc, tgt, lens=lens)


def render_cutaways():
    import bmesh
    for fname, z_cut in (("cutaway_floor1", 2.85), ("cutaway_floor2", 7.35)):
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        setup_scene(is_interior=False, samples=20, res_x=1000, res_y=1200)
        for o in list(bpy.data.objects):
            if o.type != "MESH" or o.name == "MRRT_GroundPlane":
                continue
            if o.name in ("MRRT_Roof_Terracotta", "MRRT_Roof_Flat_HVAC"):
                o.hide_render = True
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.bisect_plane(
                bm,
                geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                plane_co=(OX, OY, z_cut),
                plane_no=(0.0, 0.0, 1.0),
                clear_outer=True,
                clear_inner=False,
            )
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
        render_cam(fname, int_dir, (0.0, 0.0, 88.0), (0.0, 0.0, 0.0), ortho_scale=72.0)


def render_int_batch(batch):
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    setup_scene(is_interior=True, samples=20, res_x=1000, res_y=640)
    views_1 = [
        # 1. Two-Story Main Atrium & South Lounge (matched to CSO I10!)
        ("int_atrium_lounge_i10", (-4.8, -29.2, 1.65), (5.5, -17.5, 2.90), 21.0),
        # 2. Boiler Bistro & Open Monumental Staircase (matched to CSO I4, unobstructed hero view!)
        ("int_boiler_bistro_i4", (-1.0, -20.2, 1.60), (-4.2, -12.6, 1.85), 21.0),
        # 3. Lavazza Espression Cafe (matched to CSO I9!)
        ("int_lavazza_cafe_i9", (10.2, -25.2, 1.65), (15.6, -19.8, 1.95), 22.0),
        # 4. John Purdue Room Fine-Dining Restaurant & Limestone Fireplace (matched to CSO I7!)
        ("int_john_purdue_room_i7", (-11.6, -18.1, 1.60), (-18.4, -18.1, 1.65), 21.0),
    ]
    views_2 = [
        # 5. Double-Height Tiered Culinary Demonstration Auditorium (matched to CSO I5!)
        ("int_demo_auditorium_i5", (5.8, 14.8, 3.10), (-5.5, 6.8, 2.35), 20.0),
        # 6. Floor 2 Executive Glass-Walled Conference Room (matched to CSO I6: 4-bay glass left + East windows right!)
        ("int_f2_conference_i6", (7.8, -12.4, 6.35), (14.8, -19.2, 6.30), 20.0),
        # 7. Commercial Production Kitchen (West/North stainless prep islands & hoods)
        ("int_production_kitchen", (-17.5, -8.5, 1.70), (-12.5, 2.5, 1.45), 22.0),
        # 8. Floor 2 East Ribbon-Window HTM Classroom & Corridor
        ("int_f2_classroom_east", (12.2, -4.6, 6.40), (16.5, -9.8, 6.10), 22.0),
        # 9. Floor 2 Central HTM Dean's Reception & Student Study Commons
        ("int_f2_commons", (0.5, -18.5, 6.40), (-3.2, -7.2, 6.10), 20.0),
    ]
    chosen = views_1 if batch == "int1" else views_2
    for name, loc, tgt, lens in chosen:
        render_cam(name, int_dir, loc, tgt, lens=lens)


if mode == "ext":
    render_ext()
elif mode == "cut":
    render_cutaways()
elif mode in ("int1", "int2"):
    render_int_batch(mode)
elif mode == "polish_ext":
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    setup_scene(is_interior=False, samples=24, res_x=1100, res_y=720)
    for name, loc, tgt, lens in [
        ("matched_se_oblique_v2", (36.0, -52.0, 2.8), (1.0, -14.0, 5.2), 28.0),
        ("matched_east_oblique_v1", (36.0, -40.0, 2.4), (10.0, -12.0, 5.0), 26.0),
        ("matched_se_entry_v3", (28.5, -33.5, 2.0), (14.5, -19.5, 4.4), 24.0),
        ("matched_south_facade", (2.0, -64.0, 5.0), (2.0, -31.0, 5.5), 32.0),
        ("matched_roof_aerial_a1", (0.0, -18.0, 82.0), (0.0, 0.0, 5.0), 42.0),
    ]:
        render_cam(name, ext_dir, loc, tgt, lens=lens)
elif mode == "polish_int":
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    setup_scene(is_interior=True, samples=20, res_x=1000, res_y=640)
    render_cam("int_f2_commons", int_dir, (0.5, -18.5, 6.40), (-3.2, -7.2, 6.10), lens=20.0)
else:
    render_ext()
    render_cutaways()
    render_int_batch("int1")
    render_int_batch("int2")
