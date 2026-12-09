"""Top-level Second-Pass Museum-Grade Exterior + Interior Builder for Rank 191: South Hall (`south_hall`).
Manifest contract:
  id = south_hall | kind = detailed (LOCAL coordinates around (0,0,0))
  scene = Building_south_hall | collection = Asset_south_hall | root = AssetRoot_south_hall
  output = modular/buildings/south_hall.blend
"""
import os
import sys
import bpy

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRIPTS_DIR = os.path.join(ROOT_DIR, "audit", "south_hall", "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from sh_core import BLEND_OUT, FLOOR_Z, build_materials, sw_xy
from sh_exterior import build_exterior
from sh_int_l1 import build_level1
from sh_int_upper import build_upper_floors


def _add_area_light(name, loc, sx, sy, energy, color, coll, root):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    # 100% invisible in camera, mirror & glass reflections; visible to diffuse lighting!
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_diffuse = True
    coll.objects.link(lo)
    lo.parent = root
    return lo


def add_interior_lighting(coll, root):
    WARM = (1.0, 0.93, 0.82)
    NEUT = (1.0, 0.97, 0.92)
    COOL = (0.94, 0.97, 1.0)
    idx = 0

    def put(x, y, z, sx, sy, e, c):
        nonlocal idx
        idx += 1
        _add_area_light(f"SH_Light_{idx:03d}", (x, y, z), sx, sy, e, c, coll, root)

    # Level 1 Community Hub & Data Mine Podium (Z_light = 3.55 m)
    z1 = 3.55
    # Main Terrazzo Lobby & 24-Hr Front Desk
    put(36.5, -44.2, z1, 4.5, 4.5, 420, WARM)
    put(43.2, -44.2, z1, 4.5, 4.5, 380, WARM)
    put(42.8, -49.6, z1, 4.0, 3.2, 300, WARM)
    put(28.0, -49.2, z1, 4.0, 3.2, 280, WARM)
    put(27.6, -37.2, z1, 3.6, 2.8, 220, NEUT)  # Parcel alcove
    # Sushi Boss Retail Dining
    put(13.8, -46.2, z1, 5.5, 2.8, 360, WARM)
    put(13.8, -50.4, z1, 6.0, 2.6, 300, WARM)
    # Elevator Lobby & Stair
    put(9.2, -39.2, z1, 4.2, 3.6, 260, NEUT)
    # Data Mine Labs 104 & 102
    put(-18.2, -31.5, z1, 6.5, 5.0, 520, NEUT)
    put(-34.2, -31.5, z1, 6.5, 5.0, 480, NEUT)
    # Game & Esports Lounge
    put(-3.0, -32.2, z1, 6.0, 4.5, 380, WARM)
    # Community Kitchen & L1 Restrooms
    put(-17.8, -20.8, z1, 5.0, 2.4, 280, NEUT)
    put(-38.6, -20.8, z1, 4.0, 2.4, 240, COOL)
    put(-30.0, -20.8, z1, 4.0, 2.4, 240, COOL)
    # Central 1F Laundry & North Dining Link
    put(-21.3, -10.5, z1, 3.5, 6.5, 380, COOL)
    put(-12.8, 12.0, z1, 5.0, 6.0, 360, WARM)
    # SW Diagonal Wing Data Mine Capstone Hall
    sx, sy = sw_xy(11.0, 0.0)
    put(sx, sy, z1, 5.0, 5.0, 420, NEUT)

    # Upper Residential Floors (L2..L8): illuminate ALL 7 stacked Corner Social Lounges + Hero L2 & L5 rooms!
    for fi in range(1, 8):
        zl = FLOOR_Z[fi] + 2.58
        # Stacked Corner Social Lounges (visible through exterior 7-story glass bays!)
        put(44.2, -48.4, zl, 3.4, 3.4, 220, WARM)
        put(44.2, -38.0, zl, 3.0, 2.8, 180, WARM)
        put(3.5, -19.2, zl, 3.2, 2.8, 180, WARM)
        ax, ay = sw_xy(19.2, 0.0)
        put(ax, ay, zl, 3.0, 3.0, 180, WARM)

        if fi in (1, 4):  # Hero walkable L2 & L5
            # Double rooms along East Wing South (centered cleanly on exact PIER_XS room centers -> ZERO wall intersection!)
            for k in range(3, 10):
                rx = 4.09 + (k + 0.5) * 3.3674
                put(rx, -48.6, zl, 1.6, 3.0, 140, WARM)
            # Single rooms, Study & Music Practice along East Wing North
            for rx in (17.5, 20.2, 22.9, 25.6):
                put(rx, -37.6, zl, 1.6, 2.8, 110, WARM)
            put(30.0, -37.6, zl, 3.2, 3.2, 180, NEUT)  # Study room
            put(36.0, -37.6, zl, 3.2, 3.2, 170, WARM)  # Music practice room
            # East Wing corridor
            put(27.5, -42.8, zl, 8.0, 1.4, 180, NEUT)
            # Hero Triple Room & flanking doubles in Central Spine
            put(-21.2, -33.8, zl, 3.2, 3.6, 180, WARM)
            put(-26.0, -33.8, zl, 2.0, 3.2, 130, WARM)
            put(-16.3, -33.8, zl, 2.0, 3.2, 130, WARM)
            # Pod Restroom
            put(-31.2, -22.8, zl, 4.0, 3.2, 210, COOL)
            # Central Spine corridor
            put(-22.0, -28.3, zl, 8.0, 1.4, 180, NEUT)
    return idx


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Building_south_hall"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"

    coll = bpy.data.collections.new("Asset_south_hall")
    scene.collection.children.link(coll)
    root = bpy.data.objects.new("AssetRoot_south_hall", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    print("STAGE 1: build_materials", flush=True)
    M = build_materials()
    print("STAGE 2: build_exterior", flush=True)
    ext_objs = build_exterior(M, coll, root)
    print("STAGE 3: build_level1", flush=True)
    l1_objs = build_level1(M, coll, root)
    print("STAGE 4: build_upper_floors", flush=True)
    up_objs = build_upper_floors(M, coll, root)
    print("STAGE 5: add_interior_lighting", flush=True)
    n_lights = add_interior_lighting(coll, root)
    print("STAGE 6: pack_all & save", flush=True)

    # Pack all 16 RGBA textures so .blend is 100% self-contained!
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT, compress=True)
    print(f"BUILT south_hall.blend: ext={len(ext_objs)} l1={len(l1_objs)} upper={len(up_objs)} "
          f"lights={n_lights} mats={len(bpy.data.materials)} imgs={len(bpy.data.images)}")


if __name__ == "__main__":
    main()
