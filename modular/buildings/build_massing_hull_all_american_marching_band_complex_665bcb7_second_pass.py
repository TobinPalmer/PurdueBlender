"""Second-pass museum-grade exterior + interior builder for Rank 181 Hull AAMB Complex (HULL)."""
from __future__ import annotations
import sys
from pathlib import Path
import bpy

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "audit" / "massing_hull_all_american_marching_band_complex_665bcb7" / "second_pass" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from hull_common import (
    SCENE_NAME, COLL_NAME, ROOT_NAME, BLEND_OUT,
    MeshBuilder, build_materials,
)
from hull_exterior import build_exterior
from hull_interior_shell import build_interior_shell
from hull_interior_props import build_interior_props


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    col = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()

    g_shell = MeshBuilder("Hull_Exterior_Shell", mats)
    g_trim = MeshBuilder("Hull_Exterior_Trim_Signage", mats)
    g_roof = MeshBuilder("Hull_Roof_System", mats)
    g_gl = MeshBuilder("Hull_Glazing", mats)
    g_int_s = MeshBuilder("Hull_Interior_Shell_Structure", mats)
    g_int_p = MeshBuilder("Hull_Interior_Band_Props", mats)

    build_exterior(g_shell, g_trim, g_roof, g_gl)
    build_interior_shell(g_int_s, g_gl, col, root)
    build_interior_props(g_int_p)

    meshes = [
        g_shell.build_object(col, root),
        g_trim.build_object(col, root),
        g_roof.build_object(col, root),
        g_gl.build_object(col, root),
        g_int_s.build_object(col, root),
        g_int_p.build_object(col, root),
    ]

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))

    v_tot = sum(len(o.data.vertices) for o in meshes)
    f_tot = sum(len(o.data.polygons) for o in meshes)
    lights = [o for o in col.objects if o.type == "LIGHT"]
    packed = sum(1 for im in bpy.data.images if im.packed_file is not None)
    print(f"HULL_SECOND_PASS_SAVED {BLEND_OUT}: {len(col.objects)} objects ({len(meshes)} meshes: {v_tot} verts / {f_tot} faces, {len(lights)} invisible AREA lights, {packed} packed images)")


if __name__ == "__main__":
    main()
