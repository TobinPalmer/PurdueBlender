"""
Museum-Grade Second-Pass Exterior + Interior Builder for
Rank 175: David and Bonnie Brunner Farm Animal Hospital (`david_and_bonnie_brunner_farm_animal_hospital`, BRFM).

Imports clean modular builders under audit/david_and_bonnie_brunner_farm_animal_hospital/second_pass/scripts/:
  - brfm_core.py               (exact GIS FID 408 local coords, PBR shaders, 19 packed RGBA textures, MeshGroup)
  - brfm_exterior.py           (16-vertex GIS shell, North & East clay-tile hip roofs, central TPO roof w/ AHU & site)
  - brfm_fixtures.py           (cattle fences, headgate stanchions, surgical lamps, red hose reels, unit heaters, doors)
  - brfm_int_north_west.py     (Reception Lobby w/ barnwood desk & limestone title wall, Offices, Drive-Through, Isolation)
  - brfm_int_clinical_south.py (Small Farm Treatment 187, Cattle Arena 142, Surgery 120, Curved Cattle Stalls 158-168, East Wing)

Preserves exact manifest contract:
  id = david_and_bonnie_brunner_farm_animal_hospital, kind = detailed (LOCAL coordinates around (0,0,0)),
  collection = Asset_david_and_bonnie_brunner_farm_animal_hospital.
"""
import bpy
import math
import os
import sys

SCRIPTS_DIR = os.path.abspath("audit/david_and_bonnie_brunner_farm_animal_hospital/second_pass/scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from brfm_core import (
    ASSET_ID, SCENE_NAME, COL_NAME, ROOT_NAME, OUT_BLEND, PLACEMENT_ORIGIN_XY,
    THETA, Z_OFF_CEIL, Z_SURG_CEIL, Z_BARN_CEIL, W, init_materials, MeshGroup,
)
from brfm_exterior import build_exterior_and_site
from brfm_int_north_west import build_interior_north_west
from brfm_int_clinical_south import build_interior_clinical_south


def build_native_lighting(col, root):
    """100% Native Invisible Cycles Area Lighting across all 9 programmatic zones (0 visible_camera/glossy/transmission/shadow!)."""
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

    zo = Z_OFF_CEIL - 0.14   # 3.21 m
    zs = Z_SURG_CEIL - 0.14  # 3.91 m
    zb = Z_BARN_CEIL - 0.18  # 4.17 m

    # 1. Zone 1: Reception Lobby, Offices, Conference, Restrooms & North Corridor 1H03
    add_area("BRFM_L_Rec_W", -4.2, 22.8, zo, 4.2, 4.6, 320, (1.0, 0.97, 0.91))
    add_area("BRFM_L_Rec_E", 0.2, 20.6, zo, 4.2, 4.8, 340, (1.0, 0.97, 0.91))
    add_area("BRFM_L_Conf107", 6.2, 21.4, zo, 5.2, 5.8, 360, (1.0, 0.97, 0.92))
    add_area("BRFM_L_Off109", 12.4, 21.4, zo, 4.6, 5.8, 320, (1.0, 0.97, 0.92))
    add_area("BRFM_L_Rec192", -12.2, 19.6, zo, 8.2, 3.4, 280, (1.0, 0.98, 0.94))
    add_area("BRFM_L_Bath113", 18.2, 19.6, zo, 3.8, 3.4, 220, (1.0, 0.97, 0.92))
    add_area("BRFM_L_Bath117", 23.4, 19.6, zo, 3.8, 3.4, 220, (1.0, 0.97, 0.92))
    for i, cu in enumerate((-13.0, -5.0, 3.0, 11.0, 19.5)):
        add_area(f"BRFM_L_CorrN_{i+1}", cu, 15.88, zo, 6.4, 1.8, 220, (1.0, 0.98, 0.95))

    # 2. Zone 2 & 3: Drive-Through Unloading Bay (1H11) & Chute Alley / Crowding Tub (128)
    for i, dv in enumerate((-16.0, -7.0, 2.0, 11.0)):
        add_area(f"BRFM_L_DriveThru_{i+1}", -27.2, dv, zb, 4.8, 7.6, 480, (0.98, 0.99, 1.0))
        add_area(f"BRFM_L_ChuteAlley_{i+1}", -21.2, dv, zb, 4.6, 7.6, 420, (0.98, 0.99, 1.0))
    add_area("BRFM_L_CrowdTub", -16.2, -2.0, zb, 5.4, 5.4, 420, (0.98, 0.99, 1.0))

    # 3. Zone 4: NW Separation / Isolation Stalls (130A / 130B)
    add_area("BRFM_L_Iso130B", -12.9, 5.6, zb, 6.8, 4.6, 420, (0.98, 0.99, 1.0))
    add_area("BRFM_L_Iso130A", -12.9, 11.4, zb, 6.8, 4.6, 420, (0.98, 0.99, 1.0))

    # 4. Zone 5: Small Farm Animal Treatment (187), Pens (1210-1220 / 1H09), Lab/Pharmacy
    add_area("BRFM_L_Rm187_W", -5.2, 11.6, zb, 4.8, 4.4, 440, (0.97, 0.99, 1.0))
    add_area("BRFM_L_Rm187_E", 0.2, 11.6, zb, 4.4, 4.4, 420, (0.97, 0.99, 1.0))
    add_area("BRFM_L_Pens_W", -4.8, 6.8, zb, 6.2, 3.4, 380, (0.98, 0.99, 1.0))
    add_area("BRFM_L_Pens_E", 1.8, 6.8, zb, 6.2, 3.4, 380, (0.98, 0.99, 1.0))
    add_area("BRFM_L_Pharm", 7.6, 11.6, zb, 7.4, 4.4, 420, (0.98, 0.99, 1.0))
    add_area("BRFM_L_PharmS", 7.6, 6.8, zb, 6.4, 3.2, 340, (0.98, 0.99, 1.0))

    # 5. Zone 6: Central Cattle Treatment Arena (142) — High-Output Clinical Arena Lighting (100% clear of Isolation walls!)
    add_area("BRFM_L_ArenaN_1", -6.5, 0.0, zb, 3.2, 3.6, 480, (0.98, 0.99, 1.0))
    add_area("BRFM_L_ArenaS_1", -7.2, -4.4, zb, 4.4, 4.8, 500, (0.98, 0.99, 1.0))
    for i, au in enumerate((-2.4, 3.6, 8.8), start=2):
        add_area(f"BRFM_L_ArenaN_{i}", au, 1.4, zb, 4.4, 4.2, 520, (0.98, 0.99, 1.0))
        add_area(f"BRFM_L_ArenaS_{i}", au, -4.4, zb, 4.4, 4.8, 520, (0.98, 0.99, 1.0))

    # 6. Zone 7: Anesthesia & Large-Animal Surgery Complex (120) + Recovery Stall (124)
    for i, su in enumerate((15.4, 21.8)):
        add_area(f"BRFM_L_SurgN_{i+1}", su, 10.6, zs, 5.2, 5.4, 520, (0.97, 0.99, 1.0))
        add_area(f"BRFM_L_SurgS_{i+1}", su, 3.6, zs, 5.2, 5.8, 540, (0.97, 0.99, 1.0))
    add_area("BRFM_L_Recov124", 18.8, -5.0, zb, 10.2, 5.2, 460, (0.98, 0.99, 1.0))

    # 7. Zone 8: Calf Stalls (141-149 / 1H06) & South Cattle Hospital Stalls (158-168 / 1H07)
    for i, cu in enumerate((-10.0, -2.0, 6.0, 14.0, 21.5)):
        add_area(f"BRFM_L_AlleyS_{i+1}", cu, -21.1, zb, 6.8, 3.2, 440, (0.98, 0.99, 1.0))
        add_area(f"BRFM_L_StallsS_{i+1}", cu, -16.6, zb, 6.8, 3.8, 380, (1.0, 0.98, 0.94))
        add_area(f"BRFM_L_Calf_{i+1}", cu, -11.4, zb, 6.4, 3.8, 360, (1.0, 0.98, 0.94))

    # 8. Zone 9: East Support, Feed/Hay Storage & Mechanical Wing
    for i, ev in enumerate((-11.5, -4.0, 4.0, 11.5)):
        add_area(f"BRFM_L_East_{i+1}", 28.1, ev, zb, 3.2, 5.8, 280, (1.0, 0.97, 0.92))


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

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    init_materials()
    mg = MeshGroup()

    build_exterior_and_site(mg)
    build_interior_north_west(mg)
    build_interior_clinical_south(mg)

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
