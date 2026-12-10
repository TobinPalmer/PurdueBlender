import os, sys, bpy

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BID = "massing_house_301841251_8a9a05b"
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from acacia_common import build_materials, MeshBuilder
from acacia_exterior import build_exterior
from acacia_site import build_site
from acacia_interior_l1 import build_interior_l1
from acacia_interior_upper import build_interior_upper

OUT_BLEND = os.path.join(ROOT_WIN, "modular", "buildings", f"{BID}.blend")

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # EXACT manifest contract: scene = "Building_massing_house_301841251_8a9a05b",
    # collection = "Asset_massing_house_301841251_8a9a05b", root = "AssetRoot_massing_house_301841251_8a9a05b" at (0,0,0)!
    scene = bpy.context.scene
    scene.name = f"Building_{BID}"
    for sc in list(bpy.data.scenes):
        if sc != scene:
            bpy.data.scenes.remove(sc)

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"

    col = bpy.data.collections.new(f"Asset_{BID}")
    scene.collection.children.link(col)
    root = bpy.data.objects.new(f"AssetRoot_{BID}", None)
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()

    mb_ext = MeshBuilder("Acacia_Exterior_Shell", mats)
    build_exterior(mb_ext)
    mb_ext.to_object(col, root)

    mb_site = MeshBuilder("Acacia_Site_Grounds", mats)
    build_site(mb_site)
    mb_site.to_object(col, root)

    ms = MeshBuilder("Acacia_Interior_Structure", mats)
    mf = MeshBuilder("Acacia_Interior_Furniture", mats)
    build_interior_l1(ms, mf, col, root)
    build_interior_upper(ms, mf, col, root)
    ms.to_object(col, root)
    mf.to_object(col, root)

    bpy.ops.file.pack_all()
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    nv = sum(len(o.data.vertices) for o in col.objects if o.type == "MESH")
    nf = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH")
    nl = sum(1 for o in col.objects if o.type == "LIGHT")
    print(f"SAVED {OUT_BLEND} | objs={len(col.objects)} meshes=4 verts={nv} faces={nf} lights={nl} imgs={len(bpy.data.images)}")

if __name__ == "__main__":
    main()
