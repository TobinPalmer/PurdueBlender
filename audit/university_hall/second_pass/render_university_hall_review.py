"""Render matched-angle exterior shots + 4 cutaway floor plans + 7 eye-level interior views
from the exact saved modular/buildings/university_hall.blend (read-only).

Usage:
  blender --background --threads 2 --python audit/university_hall/second_pass/render_university_hall_review.py < /dev/null -- <out_root> [samples]
"""
import sys
import os
import math
import json
import bpy
import bmesh
from mathutils import Vector

ASSET_PATH = "modular/buildings/university_hall.blend"

# Same rigid building-frame transform as build_university_hall_second_pass.py
CX, CY = -7.530, 0.390
YAW_RAD = math.radians(1.12)
COS_Y, SIN_Y = math.cos(YAW_RAD), math.sin(YAW_RAD)


def to_local(bx, by, bz):
    return Vector((CX + bx * COS_Y - by * SIN_Y, CY + bx * SIN_Y + by * COS_Y, bz))


def setup_cycles(sc, res_x=1000, res_y=640, samples=24, exposure=-0.3):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    sc.view_settings.exposure = exposure

    # Neutral daylight sky + warm sun (for exterior & sunlight streaming into interior windows!)
    w = bpy.data.worlds.new("UH_ReviewWorld")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.64, 0.75, 0.90, 1.0)
    bg.inputs[1].default_value = 0.85
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    sun_d = bpy.data.lights.new("UH_RevSun", 'SUN')
    sun_d.energy = 3.2
    sun_d.angle = math.radians(1.8)
    sun = bpy.data.objects.new("UH_RevSun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), math.radians(8), math.radians(42))
    return sun


def add_ground(sc):
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(CX, CY, -0.015))
    g = bpy.context.active_object
    g.name = "UH_RevGround"
    m = bpy.data.materials.new("UH_RevGroundMat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.32, 0.28, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    g.data.materials.append(m)
    return g


def set_cam(sc, loc_b, tgt_b, lens=28.0, ortho=None):
    for o in list(bpy.data.objects):
        if o.name.startswith("UH_RevCam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("UH_RevCam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 1000.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    c = bpy.data.objects.new("UH_RevCam", cd)
    sc.collection.objects.link(c)
    p0 = to_local(*loc_b)
    p1 = to_local(*tgt_b)
    c.location = p0
    d = p1 - p0
    if abs(d.x) < 1e-4 and abs(d.y) < 1e-4:
        c.rotation_euler = (0.0, 0.0, YAW_RAD)
    else:
        c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c
    return c


def render_matched_exterior(sc, out_ext):
    os.makedirs(out_ext, exist_ok=True)
    views = [
        # Matched to U01 msktd_2.jpg (NE oblique ground eye-level)
        ("matched_ne_u01", (29.0, 36.0, 2.2), (0.0, 0.0, 11.5), 36.0),
        # Matched to U02 purdue_2025_hero.jpg (SE low upward oblique showcasing tower/spire & central arches)
        ("matched_se_u02", (26.0, -24.0, 2.4), (5.0, -5.0, 15.0), 32.0),
        # Matched to U08 streetview_east_frontal_2019.png (East frontal from Oval Drive)
        ("matched_east_u08", (32.0, 0.0, 2.2), (5.0, 0.0, 11.0), 26.0),
        # Matched to U05 maps_west_denis_2022.png (West lawn frontal)
        ("matched_west_u05", (-36.0, 0.0, 2.0), (-5.0, 0.0, 10.5), 28.0),
        # Close-up of SE Tower, Spire, Louvers & Finial
        ("detail_spire_tower", (24.0, -16.0, 18.0), (8.0, -8.9, 22.8), 45.0),
        # Close-up of NE Portal, East Stair, Lanterns & Cornice Brackets
        ("detail_ne_portal", (21.5, 13.5, 3.2), (10.5, 8.9, 6.0), 38.0),
    ]
    for name, loc, tgt, lens in views:
        set_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.abspath(os.path.join(out_ext, f"{name}.png"))
        bpy.ops.render.render(write_still=True)
        print("RENDERED EXT:", name)


def render_interior_perspectives(sc, out_int, only=None):
    os.makedirs(out_int, exist_ok=True)
    # Slightly brighter exposure for crisp interior architectural photography
    sc.view_settings.exposure = 0.35
    views = [
        # 1. Academy Overlook -> 2-Story Student Commons & Reclaimed Timber Book Art Wall (matched to v12.jpg!)
        ("int_gallery_overlook", (6.8, -3.9, 8.55), (-1.2, 4.2, 5.6), 20.0),
        # 2. 1st-Floor Marcel Sassola III Student Commons eye-level (matched to v16.jpg!)
        ("int_student_commons", (4.5, -4.4, 4.35), (1.0, 5.2, 5.6), 21.0),
        # 3. Ground-Floor Student Services Reception, Lounge & Historic Cast-Iron Columns #1 & #2 (matched to v13.jpg!)
        ("int_ground_reception", (1.8, -4.6, 1.45), (2.2, 2.8, 1.25), 21.0),
        # 4. 2nd-Floor Corridor & Seminar Room 245 glass storefront + portrait (matched to v14.jpg!)
        ("int_seminar_245", (0.2, 8.9, 8.45), (8.2, 9.1, 8.25), 22.0),
        # 5. 1st-Floor Renovated Classroom 162 (teal accent wall, whiteboard, screen, lectern, desks: v110.jpg!)
        ("int_classroom_162", (1.2, 19.6, 4.25), (5.2, 12.6, 4.05), 22.0),
        # 6. South Stairwell + Historic 1877 Cast-Iron Column #5 + West Entry Door/Transom (matched to v111-1.jpg!)
        ("int_south_stairwell", (-4.8, -6.5, 4.65), (-9.6, -9.2, 3.65), 20.0),
        # 7. 3rd-Floor Dean's Conference Room 345 (walnut table, pendants, glass wall, arched east windows: v213.jpg!)
        ("int_deans_conference", (5.9, 4.4, 12.75), (6.1, -5.0, 12.35), 21.0),
        # 8. 3rd-Floor Dean's Reception & Historic Columns #3/#4 (matched to v19-1.jpg!)
        ("int_deans_reception", (3.2, 9.8, 12.65), (-0.8, 5.2, 12.35), 22.0),
        # 9. 1st-Floor South Classroom looking directly at unobstructed open oak doorway into corridor
        ("int_south_classroom_1f", (4.5, -19.5, 4.25), (2.2, -12.4, 4.00), 22.0),
        # 10. Ground-Floor North Men's Restroom (doored entry, marble vanity, gooseneck faucets, stalls, urinals)
        ("int_ground_restroom_n", (-2.6, 1.85, 1.45), (-7.2, 1.15, 1.25), 20.0),
        # 11. Ground-Floor South Women's Restroom (3 individual privacy stalls w/ doors, sculpted toilets, vanity)
        ("int_ground_restroom_s", (-2.6, -2.55, 1.45), (-7.2, -3.55, 1.25), 20.0),
    ]
    sel = set(only.split(",")) if only else None
    for name, loc, tgt, lens in views:
        if sel and name not in sel:
            continue
        set_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.abspath(os.path.join(out_int, f"{name}.png"))
        bpy.ops.render.render(write_still=True)
        print("RENDERED INT:", name)


def render_cutaway_floorplans(sc, out_int, samples=16):
    """Render 4 crisp top-down orthographic cutaway floor plans (Ground, 1st, 2nd, 3rd) by temporarily
    slicing meshes above each floor cut height (never saving the .blend!)."""
    sc.render.resolution_x = 900
    sc.render.resolution_y = 1200
    sc.cycles.samples = samples
    sc.view_settings.exposure = 0.25

    cuts = [
        ("cutaway_f0_ground", 2.05, 25.0),
        ("cutaway_f1_first",  5.30, 28.0),
        ("cutaway_f2_second", 9.60, 32.0),
        ("cutaway_f3_third", 13.80, 36.0),
    ]
    for name, z_cut, z_cam in cuts:
        # Fresh reload each cutaway so slicing is clean and exact
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
        sc = bpy.context.scene
        setup_cycles(sc, res_x=860, res_y=1200, samples=samples, exposure=0.20)
        sc.world.node_tree.nodes["Background"].inputs[1].default_value = 1.35

        # Clip every mesh vertex/face cleanly above z_cut using bmesh bisect!
        for o in list(bpy.data.objects):
            if o.type != 'MESH':
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            if geom:
                bmesh.ops.bisect_plane(
                    bm, geom=geom,
                    plane_co=(0.0, 0.0, z_cut),
                    plane_no=(0.0, 0.0, 1.0),
                    clear_outer=True,
                )
            bm.to_mesh(o.data)
            bm.free()

        set_cam(sc, (0.0, 0.0, z_cam), (0.0, 0.0, z_cut - 1.5), ortho=47.0)
        sc.render.filepath = os.path.abspath(os.path.join(out_int, f"{name}.png"))
        bpy.ops.render.render(write_still=True)
        print("RENDERED CUTAWAY:", name)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out_root = argv[0] if argv else "audit/university_hall/second_pass/revision_r02"
    samples = int(argv[1]) if len(argv) > 1 else 20
    mode = argv[2] if len(argv) > 2 else "all"
    only = argv[3] if len(argv) > 3 else None

    out_ext = os.path.join(out_root, "renders")
    out_int = os.path.join(out_root, "renders_interior")
    os.makedirs(out_ext, exist_ok=True)
    os.makedirs(out_int, exist_ok=True)

    if mode in ("all", "matched", "interior"):
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
        sc = bpy.context.scene
        setup_cycles(sc, res_x=1000, res_y=640, samples=samples, exposure=-0.30)
        add_ground(sc)
        if mode in ("all", "matched"):
            render_matched_exterior(sc, out_ext)
        if mode in ("all", "interior"):
            render_interior_perspectives(sc, out_int, only=only)
    if mode in ("all", "cutaways"):
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
        sc = bpy.context.scene
        render_cutaway_floorplans(sc, out_int, samples=max(16, samples - 4))


if __name__ == "__main__":
    main()
