"""Second-pass museum-grade exterior + interior builder for Rank 219: Purdue Center for Regional Development — Schowe House."""
from __future__ import annotations

import os
import sys
from pathlib import Path
import bpy

REPO = Path(__file__).resolve().parents[2]
ASSET_ID = "massing_purdue_center_for_regional_development_scho_a2375c9"
SCRIPTS_DIR = REPO / "audit" / ASSET_ID / "second_pass" / "scripts"
BLEND_OUT = REPO / "modular" / "buildings" / f"{ASSET_ID}.blend"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from scho_core import MeshBuilder, uvw_to_local
from scho_mats import build_materials
from scho_exterior import build_exterior
from scho_site import build_site
from scho_interior_f1 import build_interior_f1
from scho_interior_f2 import build_interior_f2


def _add_area_light(
    col: bpy.types.Collection,
    parent: bpy.types.Object,
    name: str,
    u: float,
    v: float,
    z: float,
    energy: float,
    size_x: float = 1.6,
    size_y: float = 1.6,
    color: tuple[float, float, float] = (1.0, 0.94, 0.84),
) -> bpy.types.Object:
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.shape = "RECTANGLE"
    ldata.size = size_x
    ldata.size_y = size_y
    ldata.color = color
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = uvw_to_local(u, v, z)
    lobj.rotation_euler = (0.0, 0.0, 0.349764)  # +20.04 deg
    # Invisible to camera & glossy rays so zero white rectangles float in renders!
    lobj.visible_camera = False
    lobj.visible_glossy = False
    lobj.visible_transmission = False
    col.objects.link(lobj)
    lobj.parent = parent
    return lobj


def build_all() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = f"Building_{ASSET_ID}"
    scene.render.engine = "CYCLES"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    col = bpy.data.collections.new(f"Asset_{ASSET_ID}")
    scene.collection.children.link(col)

    root = bpy.data.objects.new(f"AssetRoot_{ASSET_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()

    mb_ext = MeshBuilder("SCHO_Exterior_Shell")
    mb_trim = MeshBuilder("SCHO_Exterior_Trim")
    mb_glass = MeshBuilder("SCHO_Exterior_Glass")
    mb_site = MeshBuilder("SCHO_Site_Ground")
    mb_foliage = MeshBuilder("SCHO_Site_Foliage")
    mb_f1 = MeshBuilder("SCHO_Interior_F1")
    mb_f2 = MeshBuilder("SCHO_Interior_F2")

    build_exterior(mb_ext, mb_trim, mb_glass, mb_f1)
    build_site(mb_site, mb_foliage)
    build_interior_f1(mb_f1)
    build_interior_f2(mb_f2)

    for mb in (mb_ext, mb_trim, mb_glass, mb_site, mb_foliage, mb_f1, mb_f2):
        mb.build_object(col, mats, parent=root)

    # Native invisible Cycles warm architectural fill lights for all 1F & 2F rooms
    lights_spec = [
        # Level 1 (z = 2.95 m, below ceiling 3.25 m)
        ("SCHO_Light_F1_FoyerN", 7.85, 5.55, 2.95, 160.0, 1.8, 1.8),
        ("SCHO_Light_F1_FoyerS", 8.35, 2.15, 2.95, 140.0, 1.6, 1.6),
        ("SCHO_Light_F1_BoardW", 2.15, -5.95, 2.95, 210.0, 2.2, 2.2),
        ("SCHO_Light_F1_BoardE", 4.65, -5.95, 2.95, 210.0, 2.2, 2.2),
        ("SCHO_Light_F1_Director", 9.35, -3.75, 2.95, 175.0, 1.8, 2.2),
        ("SCHO_Light_F1_Kitchen", 2.65, 0.25, 2.95, 165.0, 2.0, 1.8),
        ("SCHO_Light_F1_LabN", -4.75, 5.75, 2.95, 220.0, 2.6, 2.2),
        ("SCHO_Light_F1_LabS", -4.55, 2.35, 2.95, 180.0, 2.2, 1.8),
        ("SCHO_Light_F1_SouthBay", -6.45, -1.25, 2.82, 110.0, 1.4, 1.4),
        ("SCHO_Light_F1_Restroom", -7.85, 1.48, 2.95, 115.0, 1.2, 1.2),
        # Level 2 (z = 5.52 m, below ceiling 5.82 m)
        ("SCHO_Light_F2_GalleryN", 8.35, 5.45, 5.52, 150.0, 1.8, 1.8),
        ("SCHO_Light_F2_GalleryS", 8.35, 2.25, 5.52, 130.0, 1.6, 1.6),
        ("SCHO_Light_F2_SouthSuite", 3.45, -6.85, 5.52, 190.0, 2.0, 2.4),
        ("SCHO_Light_F2_SouthHall", 3.45, -2.85, 5.52, 135.0, 1.6, 1.8),
        ("SCHO_Light_F2_EastSuite", 8.45, -3.72, 5.52, 165.0, 1.8, 1.6),
        ("SCHO_Light_F2_Collab", -3.20, 4.45, 5.52, 210.0, 2.4, 2.0),
        ("SCHO_Light_F2_WestHall", -7.85, 5.35, 5.52, 120.0, 1.4, 1.4),
        ("SCHO_Light_F2_Restroom", -7.85, 3.05, 5.52, 110.0, 1.2, 1.2),
    ]
    for name, u, v, z, e, sx, sy in lights_spec:
        _add_area_light(col, root, name, u, v, z, e, sx, sy)

    # Pack all external RGBA textures into .blend
    bpy.ops.file.pack_all()
    os.makedirs(BLEND_OUT.parent, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"Saved {BLEND_OUT} ({BLEND_OUT.stat().st_size / 1e6:.2f} MB), objects={len(col.objects)}")


if __name__ == "__main__":
    build_all()
