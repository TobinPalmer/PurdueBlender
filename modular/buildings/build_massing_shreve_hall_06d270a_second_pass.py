"""
Second-Pass Museum-Grade Exterior + Interior Rebuild Orchestrator for:
  Rank 169: Eleanor B. Shreve Residence Hall (SHRV, 1275 Third Street, 1970)
  Architects: Walter Scholer & Associates (1970)
  Stable Asset ID: massing_shreve_hall_06d270a

Manifest Contract:
  - File: modular/buildings/massing_shreve_hall_06d270a.blend
  - Scene: Building_massing_shreve_hall_06d270a
  - Collection: Asset_massing_shreve_hall_06d270a
  - Kind: massing (identity campus world coordinates in meters: X East, Y North, Z Up)

Modular architecture (all modules under audit/massing_shreve_hall_06d270a/second_pass/scripts/):
  - shreve_config.py         : Geodetic constants, Purdue GIS FID 258 bounds & BMBuilder
  - shreve_mats.py           : Procedural PBR + 12 packed TrueType RGBA materials + Backfacing glass
  - shreve_furniture.py      : Museum-grade 3D furniture, fixtures & organic multi-frond botanicals
  - shreve_exterior.py       : Twin 8-story H-plan towers, URSC colonnade, porticos, penthouses & site
  - shreve_interior_f1.py    : 1F URSC, Purdue IT lab, 24-Hr Front Desk, Grand Piano Lounge, Rec, Kitchen, Laundry
  - shreve_interior_upper.py : 2F URSC Overlook, Study Rooms, Conference A & B & all 8 tower floors
"""
import os
import sys
from pathlib import Path
import bpy

# Ensure repo root & modular scripts directory are on sys.path regardless of CWD
REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "audit" / "massing_shreve_hall_06d270a" / "second_pass" / "scripts"
os.chdir(str(REPO_ROOT))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from shreve_config import ASSET_ID, ASSET_REL, SCENE_NAME, COLL_NAME
from shreve_mats import build_materials
from shreve_exterior import build_exterior
from shreve_interior_f1 import build_interior_f1
from shreve_interior_upper import build_interior_upper


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Base Contrast"
    except Exception:
        pass

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    return scene, coll


def main():
    import time
    t0 = time.time()
    print("[1/5] Resetting scene & building materials...", flush=True)
    scene, coll = reset_scene()
    mats = build_materials()

    print(f"[2/5] Building exterior ({time.time()-t0:.1f}s)...", flush=True)
    ext_objs = build_exterior(coll, mats)
    print(f"[3/5] Building 1F commons interior ({time.time()-t0:.1f}s)...", flush=True)
    f1_objs = build_interior_f1(coll, mats)
    print(f"[4/5] Building 2F & 8-story tower interiors ({time.time()-t0:.1f}s)...", flush=True)
    up_objs = build_interior_upper(coll, mats)
    print(f"[5/5] Packing textures & saving ({time.time()-t0:.1f}s)...", flush=True)

    # Guarantee every image is packed and zero leaked/camera/font objects exist
    bpy.ops.file.pack_all()
    for o in list(bpy.data.objects):
        if o.type in ("CAMERA", "FONT"):
            bpy.data.objects.remove(o, do_unlink=True)
    coll_set = set(coll.all_objects)
    for o in list(scene.objects):
        if o not in coll_set:
            coll.objects.link(o)
            if o.name in scene.collection.objects:
                scene.collection.objects.unlink(o)

    # Remove unused datablocks
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    out_path = str((REPO_ROOT / ASSET_REL).resolve())
    bpy.ops.wm.save_as_mainfile(filepath=out_path, compress=True)
    print(f"[BUILD OK] Saved {out_path}")
    print(f"  Scene: {scene.name} | Collection: {coll.name} | Objects: {len(coll.all_objects)}")
    print(f"  Meshes: {sum(1 for o in coll.all_objects if o.type == 'MESH')} | Lights: {sum(1 for o in coll.all_objects if o.type == 'LIGHT')}")
    print(f"  Packed Images: {sum(1 for i in bpy.data.images if i.packed_file is not None)}")


if __name__ == "__main__":
    main()
