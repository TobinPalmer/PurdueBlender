"""Second-Pass 10/10 Exterior + Interior Builder for Rank 211:
Circle Pines Cooperative (massing_house_301841609_c6c9ac4, 1000 David Ross Rd, Purdue GIS FID 761)."""
import math
import os
import sys
import bpy

BID = "massing_house_301841609_c6c9ac4"
BASE_DIR = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
if not os.path.exists(BASE_DIR):
    BASE_DIR = "C:/Users/Tobin/Documents/Blender/PurdueMap"
SCRIPTS_DIR = os.path.join(BASE_DIR, "audit", BID, "second_pass", "scripts")
OUT_BLEND = os.path.join(BASE_DIR, "modular", "buildings", f"{BID}.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from cp_core import F_TH, SLAB_T, Z_L2, Z_ROOF, build_materials, f_xy  # noqa: E402
from cp_exterior import build_exterior  # noqa: E402
from cp_interior import build_interior  # noqa: E402


def _add_area_light(coll, name, u, v, z, energy, sx, sy, color=(1.0, 0.94, 0.85)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    x, y = f_xy(u, v)
    lo.location = (x, y, z)
    lo.rotation_euler = (0.0, 0.0, F_TH)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_diffuse = True
    coll.objects.link(lo)
    return lo


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = f"Building_{BID}"
    scene.render.engine = "CYCLES"
    coll = bpy.data.collections.new(f"Asset_{BID}")
    scene.collection.children.link(coll)

    print("STAGE 1: build_materials", flush=True)
    M = build_materials()
    print("STAGE 2: build_exterior", flush=True)
    ext_objs = build_exterior(M, coll)
    print("STAGE 3: build_interior", flush=True)
    int_objs = build_interior(M, coll)
    print("STAGE 4: add_interior_lighting", flush=True)

    zl1 = Z_L2 - SLAB_T - 0.14
    zl2 = Z_ROOF - 0.36
    warm = (1.0, 0.93, 0.82)
    crisp = (0.98, 0.98, 1.0)
    lights_spec = [
        # L1 Foyer, Living Room, Dining Hall, Kitchen, Rec Lounge, Study, Bath & SE Corridor
        ("L1_Foyer_Main",     -12.4, -3.15, zl1, 340, 2.8, 3.6, warm),
        ("L1_Foyer_Stair",     -7.2, -2.00, zl2, 320, 2.8, 3.2, warm),
        ("L1_Living_South",   -13.6,  5.60, zl1, 380, 4.2, 3.2, warm),
        ("L1_Living_Hearth",  -13.6, 10.60, zl1, 420, 4.2, 3.2, warm),
        ("L1_Dining_West",    -14.2, 20.00, zl1, 440, 4.4, 5.2, warm),
        ("L1_Dining_East",     -6.2, 20.00, zl1, 440, 4.4, 5.2, warm),
        ("L1_Kitchen_South",   -4.6,  5.20, zl1, 380, 2.8, 3.4, crisp),
        ("L1_Kitchen_North",   -4.6, 10.20, zl1, 380, 2.8, 3.4, crisp),
        ("L1_Rec_Billiards",  -13.6, -12.4, zl1, 420, 4.4, 3.4, warm),
        ("L1_Study_West",      -4.6, -12.4, zl1, 380, 3.8, 3.4, crisp),
        ("L1_Study_East",       2.0, -12.4, zl1, 360, 3.6, 3.4, crisp),
        ("L1_Bath_1F",         10.4,  -6.3, zl1, 360, 2.8, 2.4, crisp),
        ("L1_SE_Suites_W",     12.5, -13.4, zl1, 320, 5.5, 2.6, warm),
        ("L1_SE_Suites_E",     25.0, -13.4, zl1, 320, 5.5, 2.6, warm),
        # L2 Clerestory Lounge, Showcase Suites, North Wing, Bath & SE Suites
        ("L2_Lounge_Entry",   -12.5, -3.15, zl2, 380, 3.0, 4.4, warm),
        ("L2_Suite_SW_Hero",  -16.1, -12.4, zl2, 300, 2.6, 3.2, warm),
        ("L2_Suite_N_West1",  -14.6,  5.10, zl2, 320, 3.6, 3.2, warm),
        ("L2_Suite_N_West2",  -14.6, 17.00, zl2, 320, 3.6, 4.4, warm),
        ("L2_Suite_N_East",    -4.4, 14.00, zl2, 320, 3.6, 5.0, warm),
        ("L2_Bath_2F",         10.4,  -6.3, zl2, 380, 2.8, 2.4, crisp),
        ("L2_SE_Suites_W",      3.0, -13.4, zl2, 320, 5.5, 2.6, warm),
        ("L2_SE_Suites_Mid",   14.8, -13.4, zl2, 320, 5.5, 2.6, warm),
        ("L2_SE_Suites_East",  26.5, -13.4, zl2, 320, 5.5, 2.6, warm),
    ]
    for args in lights_spec:
        _add_area_light(coll, *args)

    print("STAGE 5: pack_all & save", flush=True)
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    print(
        f"BUILT {BID}.blend: ext={len(ext_objs)} int={len(int_objs)} "
        f"lights={len(lights_spec)} mats={len(bpy.data.materials)} imgs={len(bpy.data.images)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
