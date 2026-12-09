#!/usr/bin/env python3
"""
Second-Pass Exterior + Interior Builder for Rank 173:
Clayton W. Dement Fire Station / Purdue Fire Department (DMNT)
Manifest ID: massing_purdue_fire_department_520430b (kind = detailed, LOCAL coordinates)

Run via Blender 5.3:
  blender.exe --background --factory-startup --python <win_path_to_this_script>
"""
import hashlib
import pathlib
import sys
import bpy

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "audit" / "massing_purdue_fire_department_520430b" / "second_pass" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from dmnt_common import build_materials
from dmnt_exterior import build_exterior
from dmnt_apparatus_bay import build_apparatus_bay_and_west_wing
from dmnt_living_quarters import build_living_quarters

ASSET_ID        = "massing_purdue_fire_department_520430b"
SCENE_NAME      = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME       = f"AssetRoot_{ASSET_ID}"
OUT_BLEND       = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"


def clear_all_data():
    """Start completely clean from factory-startup with exact manifest scene & collection."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes[0]
    scene.name = SCENE_NAME
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'

    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    return scene, coll


def build():
    scene, coll = clear_all_data()

    # Create exact manifest AssetRoot empty at local (0, 0, 0)
    root_obj = bpy.data.objects.new(ROOT_NAME, None)
    root_obj.empty_display_type = 'PLAIN_AXES'
    root_obj.location = (0.0, 0.0, 0.0)
    root_obj.rotation_euler = (0.0, 0.0, 0.0)
    root_obj.scale = (1.0, 1.0, 1.0)
    coll.objects.link(root_obj)

    mats = build_materials()

    ext_objs   = build_exterior(coll, root_obj, mats)
    bay_objs   = build_apparatus_bay_and_west_wing(coll, root_obj, mats)
    east_objs  = build_living_quarters(coll, root_obj, mats)

    # Ensure every single image is packed cleanly
    for img in bpy.data.images:
        if img.packed_file is None:
            img.pack()

    # Purge any orphaned datablocks
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    # Verify zero stray cameras or fonts
    assert len(bpy.data.cameras) == 0, f"Leaked cameras: {[c.name for c in bpy.data.cameras]}"
    assert len(bpy.data.fonts) == 0, f"Leaked fonts: {[f.name for f in bpy.data.fonts]}"

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)

    sha = hashlib.sha256(OUT_BLEND.read_bytes()).hexdigest()
    n_meshes = sum(1 for o in coll.objects if o.type == 'MESH')
    n_lights = sum(1 for o in coll.objects if o.type == 'LIGHT')
    n_verts  = sum(len(o.data.vertices) for o in coll.objects if o.type == 'MESH')
    n_polys  = sum(len(o.data.polygons) for o in coll.objects if o.type == 'MESH')
    print(
        f"[DMNT BUILD OK] {OUT_BLEND.name} | {OUT_BLEND.stat().st_size:,} bytes | SHA256={sha}\n"
        f"  Scene={scene.name} | Coll={coll.name} | Root={root_obj.name}\n"
        f"  Meshes={n_meshes} ({n_verts:,} verts, {n_polys:,} polys) | Lights={n_lights} | "
        f"Images={len(bpy.data.images)} (packed={sum(1 for i in bpy.data.images if i.packed_file)})"
    )


if __name__ == "__main__":
    build()
