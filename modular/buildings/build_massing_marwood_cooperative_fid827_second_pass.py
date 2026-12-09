"""Second-pass museum-grade exterior + interior builder for Marwood Cooperative (FID 827).

Manifest contract:
  id         = massing_marwood_cooperative_fid827
  kind       = massing (WORLD CAMPUS COORDINATES — identity placement!)
  file       = modular/buildings/massing_marwood_cooperative_fid827.blend
  scene      = Building_massing_marwood_cooperative_fid827
  collection = Asset_massing_marwood_cooperative_fid827
  root_empty = AssetRoot_massing_marwood_cooperative_fid827 at (0.0, 0.0, 0.0)
"""
import sys
from pathlib import Path
import bpy

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = REPO_ROOT / "audit" / "massing_marwood_cooperative_fid827" / "second_pass" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from marwood_core import MeshGroup, build_materials
from marwood_exterior import add_exterior
from marwood_interior import add_interior, add_interior_lights

SCENE_NAME = "Building_massing_marwood_cooperative_fid827"
COLLECTION_NAME = "Asset_massing_marwood_cooperative_fid827"
ROOT_NAME = "AssetRoot_massing_marwood_cooperative_fid827"
OUT_BLEND = REPO_ROOT / "modular" / "buildings" / "massing_marwood_cooperative_fid827.blend"


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)
    return scene, col, root


def build_all():
    scene, col, root = reset_scene()
    mats = build_materials()

    mg_ext = MeshGroup("Marwood_Exterior_Shell", mats)
    add_exterior(mg_ext)
    mg_ext.build_object(col, root)

    mg_int = MeshGroup("Marwood_Interior_Architecture_And_Furnishings", mats)
    add_interior(mg_int)
    mg_int.build_object(col, root)

    add_interior_lights(col, root)

    # Pack all external textures cleanly & verify zero cameras/fonts leaked into saved asset!
    bpy.ops.file.pack_all()
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam)
    for fnt in list(bpy.data.fonts):
        bpy.data.fonts.remove(fnt)

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)

    n_mesh = sum(1 for o in col.objects if o.type == "MESH")
    n_light = sum(1 for o in col.objects if o.type == "LIGHT")
    n_verts = sum(len(o.data.vertices) for o in col.objects if o.type == "MESH")
    n_faces = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH")
    n_imgs = len(bpy.data.images)
    n_unpacked = sum(1 for i in bpy.data.images if i.packed_file is None)
    print(f"Saved {OUT_BLEND}")
    print(f"  Scene={scene.name} Collection={col.name} Root={root.name}")
    print(f"  Meshes={n_mesh} Lights={n_light} Verts={n_verts} Faces={n_faces} Images={n_imgs} Unpacked={n_unpacked}")


if __name__ == "__main__":
    build_all()
