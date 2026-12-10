import os, sys, bpy

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BID = "life_science_plant_and_soils_laboratory"
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from lsps_common import build_materials, MeshBuilder
from lsps_exterior import build_exterior
from lsps_site import build_site
from lsps_interior_l1 import build_interior_l1
from lsps_interior_upper import build_interior_upper_and_basement

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # EXACT manifest contract: scene = "Scene", collection = "Asset_life_science_plant_and_soils_laboratory"!
    scene = bpy.context.scene
    scene.name = "Scene"
    for s in list(bpy.data.scenes):
        if s != scene: bpy.data.scenes.remove(s)

    col = bpy.data.collections.new(f"Asset_{BID}")
    scene.collection.children.link(col)
    root = bpy.data.objects.new(f"AssetRoot_{BID}", None)
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()
    mb_ext = MeshBuilder("LSPS_Exterior", mats)
    mb_site = MeshBuilder("LSPS_Site", mats)
    mb_shell = MeshBuilder("LSPS_Int_Shell", mats)
    mb_furn = MeshBuilder("LSPS_Int_Furn", mats)

    build_exterior(mb_ext)
    build_site(mb_site)
    build_interior_l1(mb_shell, mb_furn, col, root)
    build_interior_upper_and_basement(mb_shell, mb_furn, col, root)

    for mb in (mb_ext, mb_site, mb_shell, mb_furn):
        mb.to_object(col, root)

    bpy.ops.file.pack_all()
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    out_blend = os.path.join(ROOT_WIN, "modular", "buildings", f"{BID}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
    nv = sum(len(o.data.vertices) for o in col.objects if o.type == "MESH")
    nf = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH")
    nl = sum(1 for o in col.objects if o.type == "LIGHT")
    print(f"SAVED {out_blend} | objs={len(col.objects)} meshes=4 verts={nv} faces={nf} lights={nl} imgs={len(bpy.data.images)}")

if __name__ == "__main__":
    main()
