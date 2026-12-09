"""Second-Pass Exterior + Multi-Story Interior Builder for Rank 201: 3rd and West (massing_3rd_and_west_ffa3d05)."""
import sys
from pathlib import Path
import bpy

SCRIPTS_DIR = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_3rd_and_west_ffa3d05\second_pass\scripts")
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from w3_config import ASSET_ID, SCENE_NAME, COLL_NAME, BLEND_PATH, BMBuilder
from w3_mats import build_materials
from w3_exterior_shell import build_exterior_shell
from w3_exterior_site import build_exterior_site
from w3_interior_f1 import build_interior_f1
from w3_interior_upper import build_interior_upper


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    return sc, coll


def main():
    print("=== [1/5] Initializing clean 3rd & West scene & collection ===")
    sc, coll = reset_scene()
    mats = build_materials()

    print("=== [2/5] Building authentic 5-story SCB exterior shell, signage & rooftops ===")
    b_shell = BMBuilder("W3_Ext_Shell", mats)
    build_exterior_shell(b_shell)
    b_shell.finalize(coll)

    print("=== [3/5] Building NE public plaza, North & South courtyards, hammock grove & organic foliage ===")
    b_site = BMBuilder("W3_Ext_Site_Courtyards", mats)
    build_exterior_site(b_site)
    b_site.finalize(coll)

    print("=== [4/5] Building walkable Floor 1 Amenity Hub + Floors 2–5 Residences & Showcase Suite 204 ===")
    b_f1_arch = BMBuilder("W3_Int_F1_Arch", mats)
    b_f1_furn = BMBuilder("W3_Int_F1_Furn", mats)
    build_interior_f1(b_f1_arch, b_f1_furn, coll)
    b_f1_arch.finalize(coll)
    b_f1_furn.finalize(coll)

    b_f2_arch = BMBuilder("W3_Int_F2_Arch", mats)
    b_f2_furn = BMBuilder("W3_Int_F2_Furn", mats)
    b_up_arch = BMBuilder("W3_Int_Upper_F3_F5", mats)
    build_interior_upper(b_f2_arch, b_f2_furn, b_up_arch, coll)
    b_f2_arch.finalize(coll)
    b_f2_furn.finalize(coll)
    b_up_arch.finalize(coll)

    print("=== [5/5] Packing all 14 RGBA images, purging orphans & saving .blend ===")
    bpy.ops.file.pack_all()
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    BLEND_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH.resolve()), compress=True)
    meshes = [o for o in coll.all_objects if o.type == "MESH"]
    lights = [o for o in coll.all_objects if o.type == "LIGHT"]
    faces = sum(len(o.data.polygons) for o in meshes)
    packed = sum(1 for im in bpy.data.images if im.packed_file is not None)
    print(f"SAVED {BLEND_PATH} | meshes={len(meshes)} faces={faces:,} lights={len(lights)} packed_imgs={packed}")


if __name__ == "__main__":
    main()
