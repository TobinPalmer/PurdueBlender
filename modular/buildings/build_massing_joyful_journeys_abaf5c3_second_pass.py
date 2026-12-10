"""Second-Pass Master Builder for Rank 223: Joyful Journey Adult Day Service (massing_joyful_journeys_abaf5c3).
600 Lindberg Road, West Lafayette, IN 47906 (NW corner of Lindberg Rd & N Salisbury St).
Preserves exact manifest WORLD coordinates, Scene, Collection & Root Empty contract!
"""
import os, sys, math
import bpy

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", "massing_joyful_journeys_abaf5c3", "second_pass", "scripts")
OUT_BLEND = os.path.join(ROOT_WIN, "modular", "buildings", "massing_joyful_journeys_abaf5c3.blend")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from jj_core import THETA, uv_to_world, MeshBuilder, build_materials
from jj_exterior import build_exterior_shell, build_roofs_and_cupola
from jj_interior_f1 import build_floor1_interiors
from jj_interior_f2 import build_floor2_suite


def _add_area_light(col, root, name, u, v, z, energy, size_u, size_v, color=(1.0, 0.94, 0.85)):
    """Create invisible native Cycles AREA ceiling light aligned to building's +17.875 deg rotation."""
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "RECTANGLE"
    ld.size = size_u
    ld.size_y = size_v
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = uv_to_world(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    col.objects.link(lo)
    lo.parent = root
    return lo


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Exact manifest contract: Scene, Collection, Root Empty at world identity (0, 0, 0)!
    scene = bpy.data.scenes.new("Building_massing_joyful_journeys_abaf5c3")
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    col = bpy.data.collections.new("Asset_massing_joyful_journeys_abaf5c3")
    scene.collection.children.link(col)

    root = bpy.data.objects.new("AssetRoot_massing_joyful_journeys_abaf5c3", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()

    mb_ext  = MeshBuilder("JJ_Exterior_Shell", mats)
    mb_roof = MeshBuilder("JJ_Roof", mats)
    mb_f1   = MeshBuilder("JJ_Interior_F1", mats)
    mb_f2   = MeshBuilder("JJ_Interior_F2_And_Ceils", mats)

    build_exterior_shell(mb_ext)
    build_roofs_and_cupola(mb_roof)
    build_floor1_interiors(mb_f1, mb_f2)
    build_floor2_suite(mb_f2, mb_roof)

    objs = [
        mb_ext.finalize(col, root),
        mb_roof.finalize(col, root),
        mb_f1.finalize(col, root),
        mb_f2.finalize(col, root),
    ]

    # Native invisible Cycles interior AREA lights (0 visible_camera/glossy/transmission!)
    lights = [
        ("JJ_Light_Porch",      1.45, -7.85, 2.86,  65.0, 1.4, 1.0, (1.00, 0.91, 0.78)),
        ("JJ_Light_Foyer",      1.45, -5.20, 2.80, 130.0, 1.8, 1.6, (1.00, 0.94, 0.85)),
        ("JJ_Light_Corridor",   1.45, -0.60, 2.80, 110.0, 1.8, 1.6, (1.00, 0.94, 0.85)),
        ("JJ_Light_Hearth_S",  -4.40, -4.60, 2.80, 185.0, 2.4, 2.2, (1.00, 0.93, 0.83)),
        ("JJ_Light_Hearth_N",  -4.40, -0.80, 2.80, 150.0, 2.0, 1.8, (1.00, 0.94, 0.85)),
        ("JJ_Light_FireGlow",  -6.50, -5.00, 1.35,  48.0, 0.8, 0.8, (1.00, 0.62, 0.28)),
        ("JJ_Light_OMA_S",    -13.50, -1.60, 2.80, 195.0, 2.6, 2.2, (1.00, 0.96, 0.90)),
        ("JJ_Light_OMA_N",    -13.50,  2.20, 2.80, 195.0, 2.6, 2.2, (1.00, 0.96, 0.90)),
        ("JJ_Light_OMA_Gall",  -8.60,  6.80, 2.80, 175.0, 2.4, 2.0, (1.00, 0.96, 0.90)),
        ("JJ_Light_Dining",     6.00, -3.60, 2.80, 185.0, 2.4, 2.2, (1.00, 0.94, 0.84)),
        ("JJ_Light_Kitchen",    6.00,  2.40, 2.80, 190.0, 2.4, 2.2, (1.00, 0.96, 0.90)),
        ("JJ_Light_Games_S",   13.60, -3.00, 2.80, 190.0, 2.4, 2.2, (1.00, 0.94, 0.85)),
        ("JJ_Light_Games_N",   13.60,  1.20, 2.80, 165.0, 2.2, 2.0, (1.00, 0.94, 0.85)),
        ("JJ_Light_ADA",       -0.20,  3.70, 2.80, 145.0, 1.8, 1.6, (1.00, 0.98, 0.95)),
        ("JJ_Light_F2_Office", 14.20, -2.20, 5.66, 195.0, 2.4, 2.2, (1.00, 0.95, 0.88)),
        ("JJ_Light_F2_Consult",12.60,  1.20, 5.66, 185.0, 2.2, 2.0, (1.00, 0.95, 0.88)),
        ("JJ_Light_F2_Stair",  12.90,  4.20, 5.66, 125.0, 1.8, 1.4, (1.00, 0.94, 0.85)),
    ]
    for nm, u, v, z, en, su, sv, col_rgb in lights:
        _add_area_light(col, root, nm, u, v, z, en, su, sv, col_rgb)

    bpy.ops.file.pack_all()
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND} | Meshes={len(objs)} | Verts={tot_v:,} | Faces={tot_f:,} | Lights={len(lights)}")


if __name__ == "__main__":
    main()
