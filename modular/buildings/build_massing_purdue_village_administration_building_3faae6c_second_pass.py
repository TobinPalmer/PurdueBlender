"""Second-Pass Museum-Grade Exterior + Interior Builder for Rank 189: Purdue Village Administration Building (PVAB)."""
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "audit" / "massing_purdue_village_administration_building_3faae6c" / "second_pass" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from pvab_config import ASSET_ID, SCENE_NAME, COLL_NAME, BLEND_PATH, TEX_DIR
from pvab_mats import build_materials
from pvab_exterior import build_exterior
from pvab_interior_office import build_interior_office
from pvab_interior_warehouse import build_interior_warehouse


def _reset_blend():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    for sc in list(bpy.data.scenes):
        if sc != scene:
            bpy.data.scenes.remove(sc)
    bpy.context.window.scene = scene
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    scene.render.engine = "CYCLES"
    scene["building_id"] = ASSET_ID
    scene["gis_fid"] = 524
    scene["export_collection"] = COLL_NAME
    return scene, coll


def _purge_orphans():
    for _ in range(3):
        try:
            bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
        except Exception:
            break


def main():
    if not (TEX_DIR / "tex_pvab_lobby_crest.png").exists():
        import gen_pvab_textures
        print("=== [1/5] Generating 12 high-res 2x-supersampled PVAB TrueType RGBA textures ===")
        gen_pvab_textures.main()
    else:
        print("=== [1/5] Using pre-generated 12 PVAB TrueType RGBA textures ===")

    print("=== [2/5] Initializing clean PVAB scene & collection ===")
    scene, coll = _reset_blend()
    mats = build_materials()

    print("=== [3/5] Building authentic 2-tier GIS FID 524 PVAB exterior + docks + roof mechanicals ===")
    ext_objs = build_exterior(coll, mats)

    print("=== [4/5] Building complete walkable NW Admin Office Wing + 23,360 sq ft Shops & Warehouse interior ===")
    off_objs = build_interior_office(coll, mats)
    wh_objs = build_interior_warehouse(coll, mats)

    print("=== [5/5] Packing all RGBA images, purging orphans & saving .blend ===")
    for img in bpy.data.images:
        if img.packed_file is None:
            img.pack()
    _purge_orphans()

    BLEND_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH.resolve()), compress=True)
    n_mesh = sum(1 for o in coll.objects if o.type == "MESH")
    n_light = sum(1 for o in coll.objects if o.type == "LIGHT")
    n_faces = sum(len(o.data.polygons) for o in coll.objects if o.type == "MESH")
    print(f"SAVED {BLEND_PATH} | meshes={n_mesh} faces={n_faces:,} lights={n_light} packed_imgs={len(bpy.data.images)}")


if __name__ == "__main__":
    main()
