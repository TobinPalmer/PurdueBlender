"""
Museum-Grade Second-Pass Exterior + Interior Builder for
Rank 179: Kozuch Football Performance Complex (`massing_purdue_football_performance_complex_f106c29`).

Imports clean modular builders under audit/massing_purdue_football_performance_complex_f106c29/second_pass/scripts/:
  - kfpc_core.py       (exact master-aligned GIS FID 1202 coords, PBR shaders, 19 packed RGBA textures, MeshGroup)
  - kfpc_exterior.py   (22-vertex GIS shell, Populous V-inflected champagne aerospace roofline, NW Motion P fin, 5 parallel SAF columns & plaza)
  - kfpc_fixtures.py   (ajar doors, custom Purdue football lockers, Sorinex squat racks, auditorium chairs, trophy cases, ADA restroom fixtures)
  - kfpc_int_l1.py     (3-story Blake Lobby, Hydrotherapy Recovery Suite, Player Locker Room, ADA Restroom, 2-story Dauch Weight Room)
  - kfpc_int_l2_l3.py  (Tiered Team Auditorium, Player Lounge w/ Billiards, Position Rooms, Head Coach Suite, Recruiting War Room & Offices)

Preserves exact manifest contract:
  id = massing_purdue_football_performance_complex_f106c29, kind = detailed (LOCAL coords aligned to placement_origin_xy_m),
  scene = Building_massing_purdue_football_performance_complex_f106c29,
  collection = Asset_massing_purdue_football_performance_complex_f106c29.
"""
import bpy
import math
import os
import sys

SCRIPTS_DIR = os.path.abspath("audit/massing_purdue_football_performance_complex_f106c29/second_pass/scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from kfpc_core import (
    ASSET_ID, SCENE_NAME, COL_NAME, ROOT_NAME, OUT_BLEND, PLACEMENT_ORIGIN_XY,
    THETA, Z_L1_CEIL, Z_L2_CEIL, Z_L3_CEIL, W, init_materials, MeshGroup,
)
from kfpc_exterior import build_exterior_and_site
from kfpc_int_l1 import build_interior_l1
from kfpc_int_l2_l3 import build_interior_l2_l3


def build_native_lighting(col, root):
    """100% Native Invisible Cycles AREA Lighting across all 3 levels (0 visible_camera/glossy/transmission/shadow!)."""
    def add_area(name, u, v, z, sx, sy, energy, color=(0.98, 0.99, 1.00)):
        ld = bpy.data.lights.new(name + "_Data", type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(120.0)
        lo = bpy.data.objects.new(name, ld)
        lo.location = W(u, v, z)
        lo.rotation_euler = (0.0, 0.0, THETA)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.visible_shadow = False
        lo.visible_volume_scatter = False
        lo.visible_diffuse = True
        lo.parent = root
        col.objects.link(lo)

    z1 = Z_L1_CEIL - 0.16   # 4.19 m
    z2 = Z_L2_CEIL - 0.16   # 8.29 m
    z3 = Z_L3_CEIL - 0.16   # 11.59 m

    # 1. Blake Lobby 3-Story Grand Atrium (high ceiling + mid-level warm fill!)
    for i, lu in enumerate((-75.0, -66.0, -58.0)):
        add_area(f"KFPC_L_Blake_Top_{i+1}", lu, 8.0, z3, 7.5, 16.0, 1400, (1.00, 0.97, 0.92))
        add_area(f"KFPC_L_Blake_Mid_{i+1}", lu, 8.0, 5.8, 7.0, 14.0, 480, (1.00, 0.96, 0.88))

    # 2. Level 1 Hydrotherapy Recovery Suite & Athletic Training Bay
    add_area("KFPC_L_Hydro_Pier", -46.2, 9.6, z1, 3.6, 11.0, 520, (1.00, 0.94, 0.80))
    add_area("KFPC_L_Hydro_PoolW", -50.8, 9.6, z1, 4.6, 11.0, 460, (0.90, 0.97, 1.00))
    add_area("KFPC_L_Hydro_PoolE", -41.6, 9.6, z1, 4.6, 11.0, 460, (0.90, 0.97, 1.00))
    add_area("KFPC_L_Hydro_Deck", -46.2, 1.2, z1, 13.0, 4.0, 380, (0.98, 0.98, 1.00))
    add_area("KFPC_L_TrainingBay_N", -33.6, 10.5, z1, 7.6, 8.0, 950, (0.98, 0.99, 1.00))
    add_area("KFPC_L_TrainingBay_S", -33.6, 1.2, z1, 7.6, 8.0, 950, (0.98, 0.99, 1.00))

    # 3. Level 1 Boilermaker Player Locker Room & ADA Restroom Core (bright overhead locker lighting + Weight Room corridor threshold fill!)
    for i, lu in enumerate((-20.0, -10.8, -1.5, 7.5, 16.5)):
        add_area(f"KFPC_L_Locker_{i+1}", lu, 9.5, z1, 7.8, 13.0, 1350, (1.00, 0.97, 0.90))
    add_area("KFPC_L_LockerDoorFill", 28.5, 12.5, z1, 6.2, 6.0, 950, (1.00, 0.96, 0.88))
    add_area("KFPC_L_BathL1", 28.0, -0.4, z1, 6.4, 7.6, 820, (0.99, 0.98, 0.96))

    # 4. Level 1-2 Soaring Double-Height Dauch Strength & Conditioning Weight Room
    for i, lu in enumerate((38.0, 48.0, 58.0, 68.0, 78.0)):
        add_area(f"KFPC_L_WeightN_{i+1}", lu, 13.5, z2, 8.6, 12.0, 1250, (0.98, 0.99, 1.00))
        add_area(f"KFPC_L_WeightS_{i+1}", lu, 3.0, z2, 8.6, 8.0, 950, (0.98, 0.99, 1.00))
    for i, lu in enumerate((40.0, 54.0, 68.0)):
        add_area(f"KFPC_L_WeightUnder_{i+1}", lu, -12.0, z1, 12.0, 12.0, 540, (0.99, 0.98, 0.95))

    # 5. Level 2 Team Auditorium, Player Development Lounge & Position Meeting Rooms
    for i, lu in enumerate((-47.0, -39.0, -32.0)):
        add_area(f"KFPC_L_Aud_{i+1}", lu, 6.2, z2, 6.5, 16.0, 560, (0.98, 0.97, 0.94))
    for i, lu in enumerate((-22.0, -12.0, -2.0)):
        add_area(f"KFPC_L_Lounge_{i+1}", lu, 12.5, z2, 8.8, 14.0, 620, (1.00, 0.97, 0.92))
    add_area("KFPC_L_PosRoom1", 12.5, 5.5, z2, 10.5, 12.0, 920, (0.99, 0.99, 1.00))
    add_area("KFPC_L_PosRoom2", 25.5, 5.5, z2, 10.5, 12.0, 920, (0.99, 0.99, 1.00))
    add_area("KFPC_L_L2Corr", 19.0, 17.0, z2, 24.0, 6.0, 620, (0.99, 0.99, 1.00))
    for i, lu in enumerate((40.0, 55.0, 70.0)):
        add_area(f"KFPC_L_L2Mezz_{i+1}", lu, -13.5, z2, 13.0, 16.0, 760, (1.00, 0.98, 0.94))

    # 6. Level 3 Head Coach Suite, Recruiting War Room, Coordinators' Offices, Corridor & SE Wing
    add_area("KFPC_L_HeadCoach_W", -46.5, 16.4, z3, 10.0, 8.6, 560, (1.00, 0.97, 0.91))
    add_area("KFPC_L_HeadCoach_E", -36.5, 16.4, z3, 10.0, 8.6, 560, (1.00, 0.97, 0.91))
    for i, lu in enumerate((-22.0, -13.0, -4.0)):
        add_area(f"KFPC_L_WarRoom_{i+1}", lu, 16.4, z3, 8.2, 8.6, 560, (0.99, 0.98, 0.95))
    for i, lu in enumerate((15.0, 36.0, 58.0, 72.0)):
        add_area(f"KFPC_L_OffL3_{i+1}", lu, 16.4, z3, 12.0, 8.6, 520, (0.99, 0.99, 1.00))
    for i, lu in enumerate((-40.0, -15.0, 12.0, 42.0, 68.0)):
        add_area(f"KFPC_L_CorrL3_{i+1}", lu, 7.0, z3, 20.0, 6.0, 480, (0.99, 0.99, 1.00))
    for i, lu in enumerate((42.0, 56.0, 70.0)):
        add_area(f"KFPC_L_L3SE_{i+1}", lu, -11.5, z3, 13.0, 18.0, 680, (0.99, 0.98, 0.95))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = 'CYCLES'
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Base Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.0
    scene["building_id"] = ASSET_ID
    scene["placement_origin_xy_m"] = PLACEMENT_ORIGIN_XY
    scene["local_coordinates"] = True
    scene["coordinate_frame"] = "local; master placement marker supplies XY origin"

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    init_materials()
    mg = MeshGroup()

    build_exterior_and_site(mg)
    build_interior_l1(mg)
    build_interior_l2_l3(mg)

    n_meshes = mg.build_objects(col, root)
    build_native_lighting(col, root)

    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights):
        for item in list(blk):
            if item.users == 0:
                blk.remove(item)
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(os.path.abspath(OUT_BLEND)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

    verts = sum(len(o.data.vertices) for o in col.all_objects if o.type == 'MESH')
    faces = sum(len(o.data.polygons) for o in col.all_objects if o.type == 'MESH')
    lights = sum(1 for o in col.all_objects if o.type == 'LIGHT')
    print(f"SAVED {OUT_BLEND}: {n_meshes} meshes ({verts:,} verts, {faces:,} faces), "
          f"{lights} invisible native lights, {len(bpy.data.materials)} materials, "
          f"{len(bpy.data.images)} packed images")


if __name__ == "__main__":
    main()
