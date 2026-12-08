"""Matched-angle physical-sky exterior, 4-level BMesh floor cutaways, and 100%-native interior review renderer
for Rank 73: Franklin Levering Cary Quadrangle East (CQE, massing_cary_quadrangle_east_cqe_230c813).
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

CX, CY = -277.8764, 551.9038
THETA = math.radians(0.284508)
CT, ST = math.cos(THETA), math.sin(THETA)

def uvz(u, v, z):
    return Vector((CX + u * CT - v * ST, CY + u * ST + v * CT, z))


def setup_scene(is_interior=False, samples=22, res_x=1040, res_y=660):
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

    w = bpy.data.worlds.new("CQE_ReviewWorld")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(135.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

    if not is_interior:
        bpy.ops.mesh.primitive_plane_add(size=420.0, location=(CX, CY, -0.02))
        gp = bpy.context.active_object
        gp.name = "CQE_GroundPlane"
        gm = bpy.data.materials.new("CQE_GroundMat")
        gm.use_nodes = True
        gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.30, 0.26, 1.0)
        gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
        gp.data.materials.append(gm)

    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = 0.12 if is_interior else 0.0


def render_cam(name, out_dir, loc_uvz, tgt_uvz, lens=26.0, ortho_scale=None):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name + "_cam")
    if ortho_scale is not None:
        cd.type = "ORTHO"; cd.ortho_scale = ortho_scale
    else:
        cd.type = "PERSP"; cd.lens = lens
    cd.clip_start = 0.08; cd.clip_end = 600.0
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
    setup_scene(is_interior=False, samples=22, res_x=1100, res_y=720)
    views = [
        # Matched to V1: Central East Cross-Gable Portal & 'Franklin Levering Cary Memorial Hall' carved frieze
        ("matched_east_center_v1", (27.5, -1.5, 4.2), (6.5, 0.0, 6.8), 26.0),
        # Matched to V2/V3: East street oblique showing full 82m elevation, 3 cross-gables, 6 dormers, 4 chimneys
        ("matched_east_south_v3", (38.0, -56.0, 5.2), (4.0, -6.0, 7.2), 26.0),
        # Matched to V4: Straight-on North Gable End elevation w/ 8-step stone stair, lantern & full 3-pot chimney
        ("matched_north_end_v4", (0.0, 68.5, 4.8), (0.0, 40.5, 8.6), 26.0),
        # Matched to V5: SE Corner oblique (South gable end + East street flank)
        ("matched_se_corner_v5", (28.0, -64.0, 4.5), (0.0, -32.0, 7.2), 26.0),
        # Full East Street Elevation (complete 82m uncropped facade!)
        ("matched_east_full_elevation", (84.0, 0.0, 8.5), (6.5, 0.0, 7.8), 32.0),
        # West Cary Quad Courtyard Oblique (symmetrical courtyard portal, cross-gables, dormers & roof wells)
        ("matched_west_courtyard", (-38.0, 52.0, 6.5), (-4.0, 6.0, 7.5), 26.0),
        # NW Corner Oblique (North gable end + West courtyard wing)
        ("matched_nw_corner_v7", (-26.0, 62.0, 4.8), (0.0, 32.0, 7.2), 26.0),
        # Closeup of Central East Tudor Portal, Chiseled Serif Frieze & Open-Cage Lantern
        ("matched_east_portal_closeup", (20.5, -1.0, 5.2), (6.8, 0.0, 5.4), 30.0),
        # Straight-on South Gable End (solid South limestone platform wall + East side-entry stairs + arched attic window!)
        ("matched_south_end_v6", (2.0, -68.0, 4.8), (0.5, -40.5, 8.2), 26.0),
        # Aerial Roof Ortho matched to 2023 Indiana Orthophoto A1 (north-up, full uncropped 82m roof & all 4 chimneys!)
        ("matched_roof_aerial_a1", (0.0, 0.0, 120.0), (0.0, 0.0, 12.0), 26.0, 138.0),
    ]
    for v in views:
        name = v[0]
        if only_views is not None and name not in only_views:
            continue
        if len(v) == 5:
            render_cam(name, ext_dir, v[1], v[2], ortho_scale=v[4])
        else:
            render_cam(name, ext_dir, v[1], v[2], lens=v[3])


def render_cutaways():
    for fname, z_cut in (("cutaway_bsm", 0.65), ("cutaway_f1", 3.60), ("cutaway_f2", 6.75), ("cutaway_f3", 9.85)):
        if only_views is not None and fname not in only_views:
            continue
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        setup_scene(is_interior=False, samples=16, res_x=640, res_y=1200)
        if fname == "cutaway_bsm" and "CQE_GroundPlane" in bpy.data.objects:
            bpy.data.objects["CQE_GroundPlane"].location.z = -1.85
        for o in list(bpy.data.objects):
            if o.type != "MESH" or o.name == "CQE_GroundPlane":
                continue
            if o.name == "CQE_Exterior_Roof":
                o.hide_render = True
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0),
                                   clear_outer=True, clear_inner=False)
            bm.to_mesh(o.data); bm.free(); o.data.update()
        render_cam(fname, int_dir, (0.0, 0.0, 110.0), (0.0, 0.0, 0.0), ortho_scale=92.0)


def render_int_batch(batch):
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    setup_scene(is_interior=True, samples=20, res_x=1000, res_y=640)
    views_1 = [
        # 1. Basement Renovated Cary TV & Student Lounge (matched to pbuildings:2685!)
        ("int_bsm_rec_lounge", (-4.8, -10.4, -0.05), (3.5, 2.5, -0.45), 21.0),
        # 2. Basement Game Room (pool table w/ spherical balls & anchored pendant + ping-pong)
        ("int_bsm_game_room", (-3.8, 13.8, -0.05), (1.2, 21.0, -0.55), 21.0),
        # 3. Floor 1 Heritage Commons Lounge & Grand Entry Gallery (fireplace, sofas, coffered ceiling, plaque)
        ("int_f1_heritage_commons", (4.8, 1.2, 3.00), (-3.8, -5.2, 2.75), 21.0),
        # 4. Floor 1 Central Switchback Stairwell & F1 Corridor
        ("int_f1_central_stairwell", (-1.6, 2.2, 3.00), (4.2, 6.2, 3.20), 21.0),
        # 4b. Floor 1 North End Vestibule & East-Bay Stairwell (100% unobstructed entry door & airtight plaster!)
        ("int_f1_north_stair", (-1.8, 37.8, 3.00), (2.2, 40.2, 2.85), 20.0),
        # 4c. Floor 1 Heritage Commons East Vista (showing right-reading brass plaque, terrazzo, rug & stairs!)
        ("int_f1_commons_plaque", (-4.8, -5.2, 3.00), (2.5, 4.5, 2.80), 21.0),
    ]
    views_2 = [
        # 5. Floor 1 North Residential Corridor (oak suite doors, brass plaques, carpet runner, drums)
        ("int_f1_corridor", (0.0, 8.2, 3.00), (0.0, 26.0, 2.85), 22.0),
        # 6. Floor 2 Central Collegiate Study Lounge (walnut tables, stocked bookcases, whiteboard, 6 coupled windows)
        ("int_f2_study_lounge", (4.8, 2.8, 6.12), (-3.2, -5.5, 5.80), 21.0),
        # 7. Floor 2 Renovated Cary East Double Suite (2 beds w/ draped comforters/plump pillows, desks, dresser, painterly art)
        ("int_f2_double_suite", (1.65, 7.65, 6.12), (5.20, 11.40, 5.65), 20.0),
        # 8. Floor 2 Semi-Private Tiled Suite Bathroom (flush shower tile, clear shower glass, metallic chrome faucets, mirror)
        ("int_f2_suite_bathroom", (1.65, 14.55, 6.12), (4.20, 12.60, 5.60), 20.0),
        # 8b. Floor 2 Semi-Private Bathroom Shower Wall Angle (flush floor-to-ceiling subway tile & clear glass!)
        ("int_f2_bath_shower", (4.40, 12.85, 6.12), (2.80, 14.85, 5.75), 20.0),
        # 9. Floor 3 Study Lounge & Balcony Guardrail Vista
        ("int_f3_study_lounge", (-4.8, -5.8, 9.20), (3.5, 4.8, 8.95), 21.0),
        # 10. Basement South Commercial Laundry Room (8 washers, 8 dryers, folding tables, carts, full lighting!)
        ("int_bsm_laundry", (-2.6, -23.6, -0.05), (1.2, -14.5, -0.55), 21.0),
        # 11. Basement Far-North Game Hall (foosball, air hockey, ping-pong, pub tables, full lighting!)
        ("int_bsm_game_north", (-3.8, 21.5, -0.05), (1.0, 32.0, -0.55), 21.0),
    ]
    chosen = views_1 + views_2 if batch == "int_all" else (views_1 if batch == "int1" else views_2)
    for name, loc, tgt, lens in chosen:
        if only_views is not None and name not in only_views:
            continue
        render_cam(name, int_dir, loc, tgt, lens=lens)


if mode == "ext":
    render_ext()
elif mode == "cut":
    render_cutaways()
elif mode in ("int1", "int2", "int_all"):
    render_int_batch(mode)
else:
    render_ext(); render_cutaways(); render_int_batch("int1"); render_int_batch("int2")
