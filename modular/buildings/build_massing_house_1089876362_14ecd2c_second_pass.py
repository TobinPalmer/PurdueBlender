import os, sys, bpy

BID = "massing_house_1089876362_14ecd2c"
ROOT_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
SCRIPTS_DIR = os.path.join(ROOT_DIR, "audit", BID, "second_pass", "scripts")
OUT_BLEND = os.path.join(ROOT_DIR, "modular", "buildings", f"{BID}.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from kdr_common import create_materials
from kdr_exterior_shell import build_exterior_shell
from kdr_exterior_roof_site import build_exterior_roof_and_site
from kdr_interior_f1 import build_interior_f1
from kdr_interior_upper import build_interior_upper

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.data.scenes.new(f"Building_{BID}")
    for s in list(bpy.data.scenes):
        if s != scn:
            bpy.data.scenes.remove(s)
    bpy.context.window.scene = scn

    scn.render.engine = "CYCLES"
    scn.view_settings.view_transform = "AgX"

    col = bpy.data.collections.new(f"Asset_{BID}")
    scn.collection.children.link(col)

    root = bpy.data.objects.new(f"AssetRoot_{BID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = create_materials()
    o_shell, o_glz = build_exterior_shell(mats, col, root)
    o_roof, o_dglz = build_exterior_roof_and_site(mats, col, root)
    o_f1a, o_f1p   = build_interior_f1(mats, col, root)
    o_upa, o_upp   = build_interior_upper(mats, col, root)

    # Pack all 16 generated RGBA textures into .blend
    bpy.ops.file.pack_all()

    # Clean unused orphan datablocks
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    n_mesh = sum(1 for o in col.objects if o.type == "MESH")
    n_lgt  = sum(1 for o in col.objects if o.type == "LIGHT")
    n_v = sum(len(o.data.vertices) for o in col.objects if o.type == "MESH")
    n_f = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH")
    print(f"SAVED {OUT_BLEND} | objs={len(col.objects)} meshes={n_mesh} lights={n_lgt} verts={n_v} faces={n_f} imgs={len(bpy.data.images)}")

if __name__ == "__main__":
    main()
