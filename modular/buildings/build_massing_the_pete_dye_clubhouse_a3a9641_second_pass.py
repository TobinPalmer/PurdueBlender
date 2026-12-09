"""Modular Second-Pass Builder for Rank 217: The Pete Dye Clubhouse (massing_the_pete_dye_clubhouse_a3a9641)."""
import sys
from pathlib import Path
import bpy

SCRIPT_DIR = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_the_pete_dye_clubhouse_a3a9641\second_pass\scripts")
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from pdc_config import SCENE_NAME, COLL_NAME, BLEND_PATH, BMBuilder
from pdc_mats import build_materials
from pdc_exterior import build_exterior_shell
from pdc_site import build_exterior_site
from pdc_interior_f1 import build_interior_f1
from pdc_interior_f2 import build_interior_f2


def init_clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    return scene, coll


def main():
    print("=== [1/5] Initializing clean Pete Dye Clubhouse scene & collection ===")
    scene, coll = init_clean_scene()
    mats = build_materials()

    print("=== [2/5] Building authentic 2-story Indiana fieldstone exterior shell, dark-slate gable roof & 2F terrace ===")
    b_shell = BMBuilder("PDC_Ext_Shell_Roof_Terrace", mats)
    build_exterior_shell(b_shell)
    b_shell.finalize(coll)

    print("=== [3/5] Building golf-complex site, limestone monument sign, 3 flagpoles, 18th green & smooth foliage ===")
    b_site = BMBuilder("PDC_Ext_Site_GolfComplex", mats)
    build_exterior_site(b_site)
    b_site.finalize(coll)

    print("=== [4/5] Building Floor 1 Clubhouse (Two-Story Wine Wall/Stair, Pro Shop, 19th Hole, Lockers & ADA Restroom) ===")
    b_f1_arch = BMBuilder("PDC_Int_F1_Arch", mats)
    b_f1_furn = BMBuilder("PDC_Int_F1_Furn", mats)
    build_interior_f1(b_f1_arch, b_f1_furn, coll)
    b_f1_arch.finalize(coll)
    b_f1_furn.finalize(coll)

    print("=== [5/5] Building Floor 2 BOILERHOUSE PRIME (Grand Curved Bar, Plaid Dining Room & Private Dining) ===")
    b_f2_arch = BMBuilder("PDC_Int_F2_Arch", mats)
    b_f2_furn = BMBuilder("PDC_Int_F2_Furn", mats)
    build_interior_f2(b_f2_arch, b_f2_furn, coll)
    b_f2_arch.finalize(coll)
    b_f2_furn.finalize(coll)

    # Pack all 16 2x-supersampled RGBA images, purge orphans & save .blend
    bpy.ops.file.pack_all()
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    BLEND_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH.resolve()), compress=True)
    meshes = [o for o in coll.all_objects if o.type == "MESH"]
    lights = [o for o in coll.all_objects if o.type == "LIGHT"]
    faces = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {BLEND_PATH} | meshes={len(meshes)} faces={faces:,} lights={len(lights)} packed_imgs={len([i for i in bpy.data.images if i.packed_file])}")


if __name__ == "__main__":
    main()
