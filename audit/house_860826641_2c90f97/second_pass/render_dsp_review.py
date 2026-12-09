"""Matched-angle physical-sky exterior, BMesh floor cutaways, and 100%-native interior review renderer
for Delta Sigma Phi (341 Northwestern Ave, massing_house_860826641_2c90f97).
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend_path = os.path.abspath(argv[0])
ext_dir = os.path.abspath(argv[1])
int_dir = os.path.abspath(argv[2])
mode = argv[3] if len(argv) > 3 else "all"
only_views = set(argv[4].split(",")) if len(argv) > 4 and argv[4] else None
os.makedirs(ext_dir, exist_ok=True)
os.makedirs(int_dir, exist_ok=True)

THETA = math.radians(129.44405524991802)
CT, ST = math.cos(THETA), math.sin(THETA)

def uvz(u, v, z):
    return Vector((u * CT - v * ST, u * ST + v * CT, z))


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

    w = bpy.data.worlds.new("DSP_ReviewWorld")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.18
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(40.0)
    sky.sun_rotation = math.radians(145.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

    if not is_interior:
        bpy.ops.mesh.primitive_plane_add(size=320.0, location=(0.0, 0.0, -0.02))
        gp = bpy.context.active_object
        gp.name = "DSP_GroundPlane"
        gm = bpy.data.materials.new("DSP_GroundMat")
        gm.use_nodes = True
        gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
        gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
        gp.data.materials.append(gm)

    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = 0.15 if is_interior else 0.0


def render_cam(name, out_dir, loc_uvz, tgt_uvz, lens=26.0, ortho_scale=None):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name + "_cam")
    if ortho_scale is not None:
        cd.type = "ORTHO"; cd.ortho_scale = ortho_scale
    else:
        cd.type = "PERSP"; cd.lens = lens
    cd.clip_start = 0.08; cd.clip_end = 500.0
    co = bpy.data.objects.new(name + "_cam", cd)
    sc.collection.objects.link(co)
    p = uvz(*loc_uvz); t = uvz(*tgt_uvz)
    co.location = p
    co.rotation_euler = (t - p).normalized().to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    out_path = os.path.join(out_dir, name + ".png")
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", out_path)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd)


def render_ext():
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    setup_scene(is_interior=False, samples=24, res_x=1100, res_y=720)
    views = [
        # Matched to V1 (Northwestern Ave street oblique: front entry, tall cross-gable, flagpole, NW 2-bay loggia)
        ("matched_ne_street_v1", (-12.0, -29.0, 2.5), (3.5, -9.0, 4.8), 26.0),
        # Close-up of Main Front Entrance, Pointed Brick Gable, Crest Plaque & Tall Cross-Gable
        ("closeup_ne_entrance", (-3.5, -20.5, 2.4), (0.8, -9.0, 3.6), 28.0),
        # Full NE Northwestern Ave elevation (all 5 dormers, tall cross-gable, SE chimney, NW loggia)
        ("matched_ne_full_facade", (-3.5, -44.0, 5.2), (-3.5, -9.0, 5.2), 30.0),
        # Matched to V3 (NW walkway & SW Arm-2 2-bay arched loggia + AC units + round exhaust drum)
        ("matched_nw_sw_v3", (22.0, 22.0, 2.8), (8.5, 9.0, 4.2), 26.0),
        # Full NW Walkway Elevation (all 4 dormers + 2 GIS projecting bays + side door + AC pad)
        ("matched_nw_full_walkway", (38.0, 2.8, 5.2), (12.0, 2.8, 5.0), 30.0),
        # Matched to V4 (SW parking courtyard oblique: 45-deg chamfered inner-L arcade + SW Arm-2 loggia)
        ("matched_sw_courtyard_v4", (-15.0, 22.0, 4.5), (0.5, 4.0, 4.4), 26.0),
        # SE gable end oblique (massive external stepped brick/limestone fireplace chimney, full flue pots visible!)
        ("matched_se_chimney", (-35.5, -14.5, 5.8), (-18.0, -4.5, 5.8), 27.0),
        # Aerial roof matched to Esri A1 (full uncropped mansard slopes, flat central gray membrane decks, 13 dormers)
        ("matched_roof_aerial_a1", (-3.0, 2.5, 76.0), (-3.0, 2.5, 6.0), 42.0),
    ]
    for name, loc, tgt, lens in views:
        if only_views is None or name in only_views:
            render_cam(name, ext_dir, loc, tgt, lens=lens)


def render_cutaways():
    for fname, z_cut in (("cutaway_floor1", 2.95), ("cutaway_floor2", 6.20), ("cutaway_floor3", 9.30)):
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        setup_scene(is_interior=False, samples=18, res_x=1000, res_y=1000)
        for o in list(bpy.data.objects):
            if o.type != "MESH" or o.name == "DSP_GroundPlane":
                continue
            if o.name == "DSP_Exterior_Roof" and z_cut < 7.0:
                o.hide_render = True
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0),
                                   clear_outer=True, clear_inner=False)
            bm.to_mesh(o.data); bm.free(); o.data.update()
        render_cam(fname, int_dir, (-2.5, 2.5, 65.0), (-2.5, 2.5, 0.0), ortho_scale=46.0)


def render_int_batch(batch):
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    setup_scene(is_interior=True, samples=20, res_x=1000, res_y=640)
    views_1 = [
        # 1. Great Chapter Living Parlor (limestone fireplace, painting, Chesterfield sofas, piano, coffered ceiling)
        ("int_living_parlor", (2.2, -5.8, 2.25), (10.5, -2.6, 2.15), 21.0),
        # 2. Grand Entry Foyer & Monumental Oak Staircase (ΔΣΦ crest plaque, checkered floor, oak stair)
        ("int_entry_foyer", (-3.5, -7.8, 2.25), (0.4, -2.2, 2.15), 21.0),
        # 3. The "War Room" Academic Study & Library (stocked oak bookshelves, conference table, whiteboard, banker lamps)
        ("int_war_room_library", (-4.8, -8.1, 2.25), (-10.5, -4.4, 2.05), 21.0),
        # 4. Formal Fraternity Dining Hall (SE limestone fireplace, composite art, banquet tables & chandeliers)
        ("int_dining_hall", (-12.2, -8.2, 2.25), (-18.4, -3.5, 2.15), 21.0),
    ]
    views_2 = [
        # 5. Commercial Fraternity Kitchen (stainless range, hood, prep island, fridge, sink)
        ("int_kitchen", (-4.8, -0.2, 2.25), (-10.5, -2.5, 1.95), 21.0),
        # 6. Brotherhood Rec Lounge & Chapter Gym (pool table, ping-pong, leather sofa, squat rack, mirror)
        ("int_rec_lounge", (2.4, 1.8, 1.75), (9.8, 7.2, 1.45), 21.0),
        ("int_chapter_gym", (2.8, 13.8, 1.75), (9.6, 10.6, 1.45), 21.0),
        # 7. Floor 2 Study-Bedroom Suite & Gang Bathroom (showing BOTH 4-basin vanity/mirror AND sage toilet stalls!)
        ("int_f2_bedroom", (-15.15, -8.45, 5.75), (-18.4, -6.5, 5.30), 21.0),
        ("int_f2_bathroom", (9.35, 1.72, 5.75), (9.05, 5.35, 5.25), 20.0),
        # 8. Floor 3 Cold-Air Sleeping Dormitory (bunk beds under dormer windows)
        ("int_f3_dormitory", (6.8, 2.2, 8.85), (6.9, 12.2, 8.45), 21.0),
    ]
    chosen = views_1 + views_2 if batch == "int_all" else (views_1 if batch == "int1" else views_2)
    for name, loc, tgt, lens in chosen:
        if only_views is None or name in only_views:
            render_cam(name, int_dir, loc, tgt, lens=lens)


if mode == "ext":
    render_ext()
elif mode == "cut":
    render_cutaways()
elif mode in ("int1", "int2", "int_all"):
    render_int_batch(mode)
elif mode == "polish_int":
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    setup_scene(is_interior=True, samples=20, res_x=1000, res_y=640)
    for name, loc, tgt, lens in [
        ("int_entry_foyer", (-3.5, -7.8, 2.25), (0.4, -2.2, 2.15), 21.0),
        ("int_f2_bedroom", (-15.15, -8.45, 5.75), (-18.4, -6.5, 5.30), 21.0),
        ("int_f2_bathroom", (9.35, 1.72, 5.75), (9.05, 5.35, 5.25), 20.0),
        ("int_f3_dormitory", (6.8, 2.2, 8.85), (6.9, 12.2, 8.45), 21.0),
    ]:
        render_cam(name, int_dir, loc, tgt, lens=lens)
else:
    render_ext(); render_cutaways(); render_int_batch("int1"); render_int_batch("int2")
