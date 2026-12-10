"""Second-Pass Master Builder for Rank 100: Our Saviour Lutheran Church (massing_our_saviour_lutheran_church_118afa2, OSLC).
Preserves exact manifest scene, collection & AssetRoot at WORLD (0,0,0) matching OSM way 860901797 & surveyed 2018 5-ft 3DEP LiDAR."""
import os, sys, bpy

SCRIPTS_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_our_saviour_lutheran_church_118afa2\second_pass\scripts"
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from oslc_core import MeshBuilder, build_materials, add_interior_area_light
from oslc_exterior import build_exterior_shell, build_roof_assembly, build_site_grounds
from oslc_interior_sanctuary import build_interior_sanctuary
from oslc_interior_west import build_interior_west

BID = "massing_our_saviour_lutheran_church_118afa2"
SCENE_NAME = f"Building_{BID}"
COL_NAME = f"Asset_{BID}"
ROOT_NAME = f"AssetRoot_{BID}"
OUT_BLEND = rf"C:\Users\Tobin\Documents\Blender\PurdueMap\modular\buildings\{BID}.blend"


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()

    mb_ext  = MeshBuilder("OSLC_Exterior_Shell", mats)
    mb_roof = MeshBuilder("OSLC_Roof_And_Vault", mats)
    mb_site = MeshBuilder("OSLC_Site", mats)
    mb_sanc = MeshBuilder("OSLC_Interior_Sanctuary", mats)
    mb_west = MeshBuilder("OSLC_Interior_West", mats)
    mb_ceil = MeshBuilder("OSLC_West_Ceilings", mats)

    build_exterior_shell(mb_ext)
    build_roof_assembly(mb_roof)
    build_site_grounds(mb_site)
    build_interior_sanctuary(mb_sanc, mb_roof)
    build_interior_west(mb_west, mb_ceil)

    objs = [
        mb_ext.finalize(col, root),
        mb_roof.finalize(col, root),
        mb_site.finalize(col, root),
        mb_sanc.finalize(col, root),
        mb_west.finalize(col, root),
        mb_ceil.finalize(col, root),
    ]

    # 16 Camera-, Glossy- & Transmission-Invisible Native Cycles AREA Lights (strictly inside concave vault -> 0 exterior roof bleed!)
    lights = [
        # Cathedral Sanctuary Nave & Chancel Warm Architectural Lighting (half-width strictly inside sanc_roof_u_at_z(z) - 0.65m!)
        ("OSLC_Light_Chancel_Hero",   0.0,  11.2, 8.20, 2.8, 3.4,  760, (1.0, 0.92, 0.78)),
        ("OSLC_Light_TreeOfLife",     0.0,  12.6, 11.2, 1.4, 1.8,  520, (1.0, 0.88, 0.70)),
        ("OSLC_Light_Nave_North",     0.0,   4.8, 8.40, 2.8, 4.8,  680, (1.0, 0.94, 0.84)),
        ("OSLC_Light_Nave_Mid",       0.0,  -1.8, 8.40, 2.8, 4.8,  660, (1.0, 0.94, 0.84)),
        ("OSLC_Light_Nave_South",     0.0,  -7.8, 7.60, 3.0, 4.2,  580, (1.0, 0.94, 0.84)),
        ("OSLC_Light_Balcony",        0.0, -11.6, 8.80, 2.4, 2.6,  520, (1.0, 0.93, 0.82)),
        ("OSLC_Light_UnderBalc",      0.0, -11.8, 3.85, 4.2, 3.2,  320, (1.0, 0.94, 0.84)),
        ("OSLC_Light_PianoAccent",   -3.4,   7.8, 4.20, 1.8, 2.2,  290, (1.0, 0.93, 0.82)),
        # SW Diagonal Narthex & Entry Vestibule
        ("OSLC_Light_Narthex_SW",   -16.2,  -5.6, 3.60, 2.8, 2.6,  320, (1.0, 0.95, 0.86)),
        ("OSLC_Light_Vestibule",     -9.4,  -4.2, 3.42, 3.6, 3.4,  340, (1.0, 0.95, 0.86)),
        # West Wing Fellowship Hall, Hospitality Kitchenette, Pastor's Study & ADA Restroom
        ("OSLC_Light_Fellow_S",     -11.4,   2.2, 3.60, 4.8, 3.6,  360, (1.0, 0.95, 0.86)),
        ("OSLC_Light_Fellow_N",     -11.4,   6.2, 3.60, 4.8, 3.6,  360, (1.0, 0.95, 0.86)),
        ("OSLC_Light_Kitchen",      -14.5,   8.2, 3.60, 2.8, 2.0,  290, (1.0, 0.97, 0.90)),
        ("OSLC_Light_Study",        -13.6,  11.8, 3.60, 3.4, 2.8,  320, (1.0, 0.93, 0.82)),
        ("OSLC_Light_Restroom",      -8.5,  11.8, 3.60, 2.6, 2.8,  260, (0.98, 0.99, 1.0)),
        ("OSLC_Light_SouthStained",   0.0, -12.2, 10.4, 1.8, 1.8,  360, (0.94, 0.96, 1.0)),
    ]
    for nm, u, v, z, sx, sy, en, col_rgb in lights:
        add_interior_area_light(col, root, nm, u, v, z, sx, sy, en, col_rgb)

    bpy.ops.file.pack_all()
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    total_v = sum(len(o.data.vertices) for o in objs)
    total_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND} | Meshes={len(objs)} | Verts={total_v} | Faces={total_f} | Lights={len(lights)} | Images={len(bpy.data.images)}", flush=True)


if __name__ == "__main__":
    main()
