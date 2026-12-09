import os, sys, bpy

BID = "massing_house_301841330_f58ae87"
ROOT_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
SCRIPTS_DIR = os.path.join(ROOT_DIR, "audit", BID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from sn_common import make_materials
from sn_exterior_shell import build_exterior_shell
from sn_exterior_roof_site import build_exterior_roof_and_site
from sn_interior_f1 import build_interior_f1
from sn_interior_upper import build_interior_upper

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.name = f"Building_{BID}"

    col = bpy.data.collections.new(f"Asset_{BID}")
    scn.collection.children.link(col)

    root = bpy.data.objects.new(f"AssetRoot_{BID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = make_materials()
    build_exterior_shell(mats, col, root)
    build_exterior_roof_and_site(mats, col, root)
    build_interior_f1(mats, col, root)
    build_interior_upper(mats, col, root)

    bpy.ops.file.pack_all()
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    out_blend = os.path.join(ROOT_DIR, "modular", "buildings", f"{BID}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
    meshes = [o for o in col.objects if o.type == "MESH"]
    lights = [o for o in col.objects if o.type == "LIGHT"]
    tv = sum(len(o.data.vertices) for o in meshes)
    tf = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {out_blend} | objs={len(col.objects)} meshes={len(meshes)} lights={len(lights)} verts={tv} faces={tf} imgs={len(bpy.data.images)}")

if __name__ == "__main__":
    main()
