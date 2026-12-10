import os, sys, bpy

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BID = "biochemistry_building"
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from bchm_common import build_materials, MeshBuilder
from bchm_exterior_historic import build_exterior_historic
from bchm_exterior_roof_site import build_exterior_roof_site
from bchm_interior_l1 import build_interior_l1
from bchm_interior_upper import build_interior_upper

OUT_BLEND = os.path.join(ROOT_WIN, "modular", "buildings", f"{BID}.blend")

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # EXACT manifest contract for detailed building: scene = "Scene", collection = "Asset_biochemistry_building",
    # root = "AssetRoot_biochemistry_building" at LOCAL origin (0, 0, 0)!
    scene = bpy.context.scene
    scene.name = "Scene"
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

    # 1. Exterior Historic + 1981 West Wing + Annexes Shell
    mb_ext = MeshBuilder("BCHM_Exterior_Shell", mats)
    build_exterior_historic(mb_ext)
    mb_ext.to_object(col, root)

    # 2. Exterior Terracotta Mansard Roof, 15 Verdigris Dormers, 24.1m Cupola, Penthouse & Site
    mb_roof = MeshBuilder("BCHM_Exterior_Roof_Site", mats)
    build_exterior_roof_site(mb_roof)
    mb_roof.to_object(col, root)

    # 3 & 4. Interior Architecture & Furniture (Levels 1, 2, 3)
    ms = MeshBuilder("BCHM_Interior_Structure", mats)
    mf = MeshBuilder("BCHM_Interior_Furniture", mats)
    build_interior_l1(ms, mf, col, root)
    build_interior_upper(ms, mf, col, root)
    ms.to_object(col, root)
    mf.to_object(col, root)

    # Pack all 22 RGBA textures & purge any unused orphans
    bpy.ops.file.pack_all()
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    n_verts = sum(len(o.data.vertices) for o in col.objects if o.type == "MESH")
    n_faces = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH")
    n_lights = sum(1 for o in col.objects if o.type == "LIGHT")
    n_imgs = len(bpy.data.images)
    print(f"SAVED {OUT_BLEND} | objs={len(col.objects)} meshes=4 verts={n_verts} faces={n_faces} lights={n_lights} imgs={n_imgs}")

if __name__ == "__main__":
    main()
