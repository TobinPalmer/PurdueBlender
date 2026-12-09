"""
Second-Pass Museum-Grade Exterior + Interior Modular Builder for:
  Rank 167: Turf Recreation Exercise Center (TREC)
  Asset ID: massing_turf_recreation_exercise_center_9622f45

Splits construction across compact modular scripts under:
  audit/massing_turf_recreation_exercise_center_9622f45/second_pass/scripts/
    - trec_core.py          (world campus GIS transform, bmesh builder, invisible Cycles lights)
    - trec_mats.py          (procedural PBR + single-sheet Backfacing glazing + 7 packed RGBA textures)
    - trec_exterior.py      (GIS-exact 4 facades, NE 2-story glass lobby + canopy, standing-seam roof, site & shrubs)
    - trec_interior_turf.py (60x40 yd lined turf pitch, tapered steel portal frames, HVAC, LEDs, goals, bleachers, scoreboard)
    - trec_interior_core.py (L1 NE lobby/check-in, Control Office, lockers, ADA restrooms w/ hollow sinks, NW mech, L2 gallery)
"""
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[2]
ASSET_ID = "massing_turf_recreation_exercise_center_9622f45"
SCRIPTS_DIR = ROOT / "audit" / ASSET_ID / "second_pass" / "scripts"
OUT_BLEND = ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from trec_core import SCENE_NAME, COL_NAME
from trec_mats import build_materials
from trec_exterior import build_exterior
from trec_interior_turf import build_interior_turf
from trec_interior_core import build_interior_core


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = "CYCLES"
    scene.view_settings.view_transform = "AgX"

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)

    mats = build_materials()
    ext_objs = build_exterior(col, mats)
    turf_objs = build_interior_turf(col, mats)
    core_objs = build_interior_core(col, mats)

    # Pack all file-backed images strictly inside .blend
    bpy.ops.file.pack_all()

    # Pre-save strict contract assertions
    col_set = set(col.all_objects)
    leaked = [o.name for o in bpy.data.objects if o not in col_set]
    cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    bad_lights = [
        o.name for o in col.all_objects
        if o.type == "LIGHT" and (o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_volume_scatter)
    ]
    unpacked = [im.name for im in bpy.data.images if im.source == "FILE" and im.packed_file is None]

    assert not leaked, f"Leaked objects outside {COL_NAME}: {leaked}"
    assert not cams, f"Unexpected cameras: {cams}"
    assert not fonts, f"Unexpected fonts: {fonts}"
    assert not bad_lights, f"Bad visible lights: {bad_lights}"
    assert not unpacked, f"Unpacked images: {unpacked}"

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND.resolve()), compress=True)

    meshes = [o for o in col.all_objects if o.type == "MESH"]
    lights = [o for o in col.all_objects if o.type == "LIGHT"]
    total_v = sum(len(o.data.vertices) for o in meshes)
    total_f = sum(len(o.data.polygons) for o in meshes)
    print(f"BUILT {OUT_BLEND}: {len(meshes)} meshes, {len(lights)} invisible lights, "
          f"{len(bpy.data.images)} packed images, {total_v} verts, {total_f} faces "
          f"(ext={len(ext_objs)}, turf={len(turf_objs)}, core={len(core_objs)})")


if __name__ == "__main__":
    main()
