"""Independent probe renders for review_r02 (read-only; never saves the asset).
Usage: blender -b -P render_probes_r02.py -- <group>   group in ext|int|cut
"""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import inspect_and_render as R

W = R.uv_to_world
group = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "ext"
bpy.ops.wm.open_mainfile(filepath=R.ASSET_PATH)
cam, ground = R.setup_render_scene()
scene = bpy.context.scene
os.makedirs(R.RENDER_DIR, exist_ok=True)

EXT = [
 ("x01_west_front_wide.png", W(-34, 21, 5.5), W(0, 21, 6.5), 30),
 ("x02_sw_oblique.png", W(-24, -10, 7), W(2, 14, 6), 30),
 ("x03_nw_oblique.png", W(-24, 52, 8), W(0, 28, 6), 30),
 ("x04_north_rear_elev.png", W(2, 60, 6), W(2, 36, 6), 30),
 ("x05_east_rear_elev.png", W(38, 22, 6), W(8, 22, 6), 28),
 ("x06_se_oblique.png", W(32, -8, 8), W(8, 12, 6), 30),
 ("x07_aerial_topdown.png", W(1, 21, 70), W(1, 21, 0), 45),
 ("x08_roof_ne_aerial.png", W(34, 52, 30), W(2, 22, 8), 34),
 ("x09_roof_sw_aerial.png", W(-30, -8, 28), W(2, 20, 8), 34),
 ("x10_portal_close.png", W(-7.0, 9.6, 2.2), W(0.2, 10.6, 2.5), 42),
 ("x11_limestone_bay_close.png", W(-14.5, 13.5, 5.5), W(-5.4, 16.3, 6.2), 38),
 ("x12_gable_roof_eaves_close.png", W(-19.5, 17.5, 10.5), W(-6.0, 20.6, 11.2), 36),
 ("x13_oriel_north_eave_close.png", W(-16.5, 31.5, 9.5), W(-6.5, 29.0, 9.4), 38),
 ("x14_rear_chimney_dormer_close.png", W(22.0, 14.0, 10.5), W(7.5, 12.0, 10.5), 35),
 ("x15_north_rear_close.png", W(16.0, 34.5, 4.5), W(1.5, 29.0, 4.8), 32),
 ("x16_west_wing_south_close.png", W(-14, 0, 4), W(-1, 4, 5), 32),
 ("x17_east_courtyard_side.png", W(14, 2, 5), W(4, 8, 5), 32),
]
INT = [
 ("i01_foyer_entry_door_back.png", W(5.6, 10.6, 1.85), W(0.3, 10.6, 1.85), 24),
 ("i02_foyer_stair.png", W(1.0, 9.0, 1.7), W(6.0, 13.0, 2.0), 22),
 ("i03_great_room_closeup.png", W(1.5, 2.5, 1.55), W(7.3, 5.2, 1.45), 26),
 ("i04_library_limestone_bay.png", W(-1.0, 21.8, 1.70), W(-5.2, 16.3, 1.65), 24),
 ("i05_dining.png", W(1.2, 16.2, 1.75), W(6.0, 21.8, 1.65), 26),
 ("i06_kitchen.png", W(7.3, 18.2, 1.70), W(10.8, 22.8, 1.35), 22),
 ("i07_chapter_room_oriel.png", W(-2.0, 24.6, 1.65), W(-4.2, 31.0, 1.45), 22),
 ("i08_north_stairwell.png", W(-2.0, 32.5, 1.65), W(-4.8, 34.0, 1.95), 20),
 ("i09_laundry.png", W(-5.1, 35.6, 1.65), W(-2.2, 38.6, 1.25), 20),
 ("i10_powder.png", W(-2.2, 35.6, 1.65), W(-1.8, 38.6, 1.25), 20),
 ("i11_2f_stair_gallery_bay.png", W(5.6, 13.5, 5.10), W(-4.5, 16.5, 4.95), 24),
 ("i12_2f_bathroom.png", W(1.5, 18.0, 5.15), W(5.8, 21.5, 4.80), 22),
 ("i13_2f_north_corridor.png", W(-1.8, 25.0, 5.15), W(-2.2, 37.5, 4.95), 22),
 ("i14_3f_stair_landing.png", W(2.0, 15.2, 8.15), W(5.6, 10.5, 7.90), 24),
 ("i15_3f_corridor.png", W(-1.8, 25.0, 8.2), W(-2.2, 37.5, 8.0), 22),
 ("i16_2f_south_wing_room.png", W(-3, 4, 5.1), W(4, 3, 4.9), 22),
 ("i17_3f_south_wing_room.png", W(-3, 4, 8.2), W(4, 3, 8.0), 22),
]


def shoot(items, show_ground, samples=64):
    ground.hide_render = not show_ground
    scene.cycles.samples = samples
    for fname, loc, tgt, lens in items:
        R.aim_camera(cam, loc, tgt, lens=lens)
        scene.render.filepath = os.path.join(R.RENDER_DIR, fname)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print("Rendered", fname, round(time.time() - t0, 1), flush=True)


def cutaway(z, fname, loc, tgt, lens, ortho=None):
    ground.hide_render = True
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(816.5, -396.0, z + 20.0))
    cutter = bpy.context.active_object
    cutter.scale = (80.0, 80.0, 40.0)
    cutter.hide_render = True
    for obj in list(bpy.data.objects):
        if obj.type == 'MESH' and obj not in (ground, cutter):
            mod = obj.modifiers.new("_Cut", 'BOOLEAN')
            mod.operation = 'DIFFERENCE'
            mod.object = cutter
    scene.cycles.samples = 48
    R.aim_camera(cam, loc, tgt, lens=lens)
    if ortho:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho
    scene.render.filepath = os.path.join(R.RENDER_DIR, fname)
    bpy.ops.render.render(write_still=True)
    print("Rendered", fname, flush=True)


if group == "ext":
    shoot(EXT, True)
elif group == "int":
    shoot(INT, False)
elif group == "int2":
    shoot([
     ("j01_2f_bath.png", W(1.6, 18.4, 5.15), W(4.2, 21.8, 4.85), 22),
     ("j02_2f_bedroom_suite.png", W(0.9, 1.2, 5.10), W(6.2, 3.8, 4.85), 22),
     ("j03_3f_landing.png", W(3.95, 14.8, 8.15), W(6.2, 11.6, 7.80), 24),
     ("j04_chapter_fireplace.png", W(-2.1, 31.8, 1.70), W(-3.9, 23.8, 1.55), 22),
     ("j05_kitchen_hood.png", W(10.2, 22.6, 1.70), W(8.2, 18.0, 1.55), 22),
     ("j06_laundry.png", W(-4.1, 34.8, 1.65), W(-4.8, 38.6, 1.25), 20),
     ("j07_great_room_wide.png", W(-3, 1.0, 1.6), W(5, 6, 1.4), 20),
    ], False)
elif group == "cut":
    c = W(1, 21, 0)
    for z, tag in ((3.4, "1f"), (6.7, "2f"), (9.6, "3f")):
        for mod in [o for o in bpy.data.objects if o.type == 'MESH']:
            for m in list(mod.modifiers):
                if m.name == "_Cut":
                    mod.modifiers.remove(m)
        # plan view
        cutaway(z, f"c_{tag}_plan.png", W(1, 21, 60), W(1, 21, 0), 40, ortho=52)
        cam.data.type = 'PERSP'
        cutaway(z, f"c_{tag}_iso.png", W(-26, -8, z + 22), W(1, 20, z - 2), 34)
        cam.data.type = 'PERSP'
        for mod in [o for o in bpy.data.objects if o.type == 'MESH']:
            for m in list(mod.modifiers):
                if m.name == "_Cut":
                    mod.modifiers.remove(m)
        for o in list(bpy.data.objects):
            if o.type == 'MESH' and o.name.startswith("Cube"):
                bpy.data.objects.remove(o)


if group == "extra":
    EX = [
     # (file, cut_z, loc, target, lens)  -- dollhouse close-ups
     ("d01_2f_bath_dollhouse.png", 6.2, W(-8, 8, 16), W(3, 19, 4.8), 30),
     ("d02_2f_south_wing_dollhouse.png", 6.2, W(-10, -10, 14), W(1, 3, 4.8), 30),
     ("d03_2f_north_wing_dollhouse.png", 6.2, W(-10, 24, 14), W(-2, 33, 4.8), 30),
     ("d04_2f_stair_gallery_dollhouse.png", 6.2, W(14, 4, 14), W(2, 14, 4.8), 30),
     ("d05_3f_south_dollhouse.png", 8.95, W(-10, -10, 16), W(1, 3, 7.9), 30),
     ("d06_3f_center_dollhouse.png", 8.95, W(-10, 8, 18), W(3, 17, 7.9), 30),
     ("d07_3f_north_dollhouse.png", 8.95, W(-10, 24, 16), W(-2, 33, 7.9), 30),
     ("d08_1f_laundry_north_dollhouse.png", 2.95, W(-12, 28, 12), W(-3, 36, 1.5), 30),
     ("d09_1f_kitchen_dollhouse.png", 2.95, W(20, 10, 12), W(9, 20, 1.5), 30),
     ("d10_attic_from_above.png", 10.2, W(-12, 6, 24), W(0, 17, 9), 32),
     ("d11_attic_north_from_above.png", 10.2, W(-12, 24, 24), W(-2, 33, 9), 32),
     ("d12_3f_iso_full.png", 8.95, W(-26, -8, 30), W(1, 20, 6), 34),
    ]
    ground.hide_render = True
    scene.cycles.samples = 48
    for fname, z, loc, tgt, lens in EX:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(816.5, -396.0, z + 20.0))
        cutter = bpy.context.active_object
        cutter.scale = (80.0, 80.0, 40.0)
        cutter.hide_render = True
        mods = []
        for obj in list(bpy.data.objects):
            if obj.type == 'MESH' and obj not in (ground, cutter) and not obj.name.startswith("Cube"):
                mod = obj.modifiers.new("_Cut", 'BOOLEAN')
                mod.operation = 'DIFFERENCE'
                mod.object = cutter
                mods.append((obj, mod))
        R.aim_camera(cam, loc, tgt, lens=lens)
        scene.render.filepath = os.path.join(R.RENDER_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print("Rendered", fname, flush=True)
        for obj, mod in mods:
            obj.modifiers.remove(mod)
        bpy.data.objects.remove(cutter)
