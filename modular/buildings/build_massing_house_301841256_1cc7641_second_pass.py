"""
Second-Pass Museum-Grade Exterior + Interior Builder for:
  Rank 215: Delta Upsilon Fraternity — Purdue Chapter (SODU)
  1300 W. Stadium Avenue, West Lafayette, IN 47906
  Building ID: massing_house_301841256_1cc7641 (Purdue GIS FID 751, kind=detailed, LOCAL coords)
"""
import os, sys, bpy

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BID = "massing_house_301841256_1cc7641"
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from du_common import build_materials
from du_exterior_shell import build_exterior_shell
from du_exterior_roof_site import build_exterior_roof, build_exterior_site
from du_interior_f1 import build_interior_f1
from du_interior_upper import build_interior_upper

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = f"Building_{BID}"
    scene.render.engine = "CYCLES"

    col = bpy.data.collections.new(f"Asset_{BID}")
    scene.collection.children.link(col)

    root = bpy.data.objects.new(f"AssetRoot_{BID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()

    build_exterior_shell(mats, col, root)
    build_exterior_roof(mats, col, root)
    build_exterior_site(mats, col, root)
    build_interior_f1(mats, col, root)
    build_interior_upper(mats, col, root)

    # Pack all 23 TrueType RGBA textures & purge any unused data-blocks
    bpy.ops.file.pack_all()
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    out_blend = os.path.join(ROOT_WIN, "modular", "buildings", f"{BID}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
    meshes = [o for o in col.objects if o.type == "MESH"]
    lights = [o for o in col.objects if o.type == "LIGHT"]
    tot_v = sum(len(o.data.vertices) for o in meshes)
    tot_f = sum(len(o.data.polygons) for o in meshes)
    print(f"BUILT {out_blend}: {len(col.objects)} objs ({len(meshes)} meshes: {tot_v} verts / {tot_f} faces, {len(lights)} lights, {len(bpy.data.images)} packed images)")

if __name__ == "__main__":
    main()
