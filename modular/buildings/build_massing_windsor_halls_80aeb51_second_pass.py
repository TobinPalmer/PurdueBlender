"""Master Second-Pass Builder for Rank 102: Windsor Halls (massing_windsor_halls_80aeb51).

4-Component Purdue GIS Complex (LOCAL coordinates, kind='detailed', placement_origin_xy_m=[-617.8, -96.6]):
  - Warren Hall (FID 63)
  - Wood Hall (FID 64)
  - Vawter Hall (FID 65)
  - Windsor Dining Court (FID 66)
Strictly clear of excluded 10/10 certified sisters Shealy (FID 277) & Duhme (FID 278)!
"""
import os
import sys
import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRIPTS_DIR = os.path.join(ROOT, "audit", "massing_windsor_halls_80aeb51", "second_pass", "scripts")
TEX_DIR = os.path.join(ROOT, "audit", "massing_windsor_halls_80aeb51", "second_pass", "textures")
OUT_BLEND = os.path.join(ROOT, "modular", "buildings", "massing_windsor_halls_80aeb51.blend")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from windsor_core import Frame, MeshBuilder, build_materials
from windsor_chevron import build_chevron_hall
from windsor_dining import build_dining_court, build_wood_sw_annex_and_site
from windsor_interiors import build_all_residence_interiors

BID = "massing_windsor_halls_80aeb51"
SCENE_NAME = f"Building_{BID}"
COL_NAME = f"Asset_{BID}"
ROOT_NAME = f"AssetRoot_{BID}"


HALL_CFGS = {
    "warren": {
        "origin": (+22.15, -13.59),
        "yaw_deg": 180.29,
        "z_f1": 1.20, "z_f2": 4.68, "z_f3": 7.76, "z_eave": 10.80,
        "z_ridge": 17.85, "z_gable": 18.70,   # LiDAR NDHM p95=18.21, max=18.77 m
        "L_left": 31.30, "L_right": 31.30, "w_wing": 11.30,
        "n_bays_l": 8, "n_bays_r": 8,
        "portal_on_courtyard": False,
        "plaque_key": "tex_plaque_warren",
    },
    "vawter": {
        "origin": (+21.83, +71.10),
        "yaw_deg": +0.29,
        "z_f1": 1.22, "z_f2": 4.74, "z_f3": 7.88, "z_eave": 11.00,
        "z_ridge": 18.45, "z_gable": 19.40,   # LiDAR NDHM p95=18.59, max=19.48 m
        "L_left": 31.30, "L_right": 31.30, "w_wing": 11.30,
        "n_bays_l": 8, "n_bays_r": 8,
        "portal_on_courtyard": False,
        "plaque_key": "tex_plaque_vawter",
    },
    "wood": {
        "origin": (-55.70, -24.40),
        "yaw_deg": +90.29,
        "z_f1": 1.18, "z_f2": 4.62, "z_f3": 7.66, "z_eave": 10.65,
        "z_ridge": 17.50, "z_gable": 18.65,   # LiDAR NDHM p95=17.51, max=18.78 m
        "L_left": 32.00, "L_right": 32.00, "w_wing": 11.30,
        "n_bays_l": 8, "n_bays_r": 8,
        "portal_on_courtyard": True,          # Soaring 3-story East Limestone Oriel Portal facing 3rd St. Circular Plaza!
        "plaque_key": "tex_plaque_wood",
    },
}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    col = bpy.data.collections.new(COL_NAME)
    sc.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)
    return sc, col, root


def main():
    sc, col, root = reset_scene()
    mats = build_materials(TEX_DIR)

    # 8 Semantic Meshes (strictly parented to AssetRoot_massing_windsor_halls_80aeb51)
    mb_shell   = MeshBuilder("Windsor_Exterior_Shell")
    mb_trim    = MeshBuilder("Windsor_Limestone_Trim_Signage")
    mb_glass   = MeshBuilder("Windsor_Glazing")
    mb_roof    = MeshBuilder("Windsor_Slate_Roofs")
    mb_site    = MeshBuilder("Windsor_Site_Plaza_Walks")
    mb_foliage = MeshBuilder("Windsor_Foliage_Landscaping")
    mb_int_sh  = MeshBuilder("Windsor_Interior_Walls_Floors")
    mb_int_fu  = MeshBuilder("Windsor_Interior_Furniture")

    # 1. Build 3 Walter Scholer Tudor-Revival Chevron Residence Halls (Warren, Vawter, Wood)
    hall_frames = {}
    for key in ("warren", "vawter", "wood"):
        cfg = HALL_CFGS[key]
        fr_hall = Frame(cfg["origin"][0], cfg["origin"][1], cfg["yaw_deg"])
        hall_frames[key] = build_chevron_hall(
            mb_shell, mb_trim, mb_glass, mb_roof, mb_int_sh, fr_hall, cfg, mats
        )

    # 2. Build Windsor Dining Court (FID 66) Exterior + Signature Marketplace Interior
    build_dining_court(mb_shell, mb_trim, mb_glass, mb_roof, mb_int_sh, mb_int_fu, root, col, mats)

    # 3. Build Wood SW 1-Story Service Annex + 3rd St. Circular Pink-Petunia Sculpture Plaza + Landscaping
    build_wood_sw_annex_and_site(mb_shell, mb_trim, mb_roof, mb_site, mb_foliage, mats)

    # 4. Populate Multi-Hall Furnished Interiors across Wood, Warren & Vawter + Native Invisible AREA Lights
    build_all_residence_interiors(mb_int_sh, mb_int_fu, hall_frames, HALL_CFGS, mats, root, col)

    # 5. Finalize all 8 semantic meshes & link to Asset collection under AssetRoot
    total_v, total_f = 0, 0
    for mb in (mb_shell, mb_trim, mb_glass, mb_roof, mb_site, mb_foliage, mb_int_sh, mb_int_fu):
        obj = mb.build(col, parent=root)
        nv, nf = len(obj.data.vertices), len(obj.data.polygons)
        total_v += nv
        total_f += nf
        print(f"  Mesh {obj.name:30s}: {nv:7d} verts, {nf:7d} faces")

    # 6. Pack all 20 RGBA procedural/typography images & purge orphans
    bpy.ops.file.pack_all()
    for block_col in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights):
        for b in list(block_col):
            if b.users == 0:
                block_col.remove(b)

    n_lights = sum(1 for o in col.objects if o.type == "LIGHT")
    n_imgs = len(bpy.data.images)
    print(f"TOTAL: {len(col.objects)} objects (8 meshes [{total_v} verts, {total_f} faces], {n_lights} lights, 1 root), {n_imgs} packed images.")

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    print(f"SAVED: {OUT_BLEND} ({os.path.getsize(OUT_BLEND)} bytes)")


if __name__ == "__main__":
    main()
