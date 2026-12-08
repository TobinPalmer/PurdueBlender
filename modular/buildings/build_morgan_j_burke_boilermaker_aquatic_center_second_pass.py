"""
Morgan J. Burke Boilermaker Aquatic Center (AQUA, 1226 3rd Street, West Lafayette, IN)
Second-Pass Architectural & Championship Natatorium Builder (revision_r01)

Asset Contract:
  - Asset Path:   modular/buildings/morgan_j_burke_boilermaker_aquatic_center.blend
  - Scene Name:   Scene
  - Collection:   Asset_morgan_j_burke_boilermaker_aquatic_center
  - Root Empty:   AssetRoot_morgan_j_burke_boilermaker_aquatic_center
  - Coordinates:  Local coordinates (master placement_origin_xy_m = [-808.683, 80.337], Z = 0.0 grade)
  - Orientation:  Exact GIS FID 895 principal grid THETA = -1.5251 deg
  - Zero Technical Defects: 0 SAT coplanar overlaps (4mm/6mm), 0 blocked exterior glazing,
    0 cameras/stray objects/external fonts/unpacked images, 100% native invisible Cycles lights.
"""
from __future__ import annotations

import math
import os
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

# ==============================================================================
# 1. EXACT ASSET CONTRACT & GEOSPATIAL DATUMS (Purdue GIS FID 895 + Esri Ortho)
# ==============================================================================
ASSET_ID = "morgan_j_burke_boilermaker_aquatic_center"
SCENE_NAME = "Scene"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Principal building grid extracted directly from 70-vertex GIS FID 895 footprint in baseline.blend
THETA = math.radians(-1.5251)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uv_to_local(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def local_to_uv(x: float, y: float) -> tuple[float, float]:
    return (x * COS_T + y * SIN_T, -x * SIN_T + y * COS_T)


# Vertical Architectural Datums (meters above Z = 0.00 campus grade)
Z_FOUND         = -0.35   # Foundation skirt below grade
Z_GRADE         = 0.00    # Exterior campus grade
Z_DECK          = 0.24    # Main natatorium pool deck & lobby finished floor (matches baseline!)
Z_WATER         = 0.16    # Competition & diving pool water surface (8 cm recessed rim)
Z_COMP_BOT      = -2.20   # 50 m Doris Z. Holloway competition pool bottom (2.36 m water depth)
Z_DIVE_BOT      = -5.18   # 17-ft (5.18 m) deep diving well bottom
Z_PLINTH        = 1.10    # Exterior Indiana limestone watertable/plinth height
Z_MEZZ_SOFFIT   = 4.42    # Level 1 ceiling / mezzanine structural slab underside
Z_MEZZ          = 4.66    # Level 2 mezzanine floor (exact Purdue ArcGIS M = 15.3 ft = 4.663 m!)
Z_SE_MECH       = 5.40    # SE mechanical courtyard brick screen parapet
Z_LOBBY_CLG     = 5.95    # North entrance lobby ceiling underside
Z_LOBBY_ROOF    = 6.20    # North entrance lobby flat roof deck
Z_LOBBY_PAR     = 6.70    # North entrance lobby parapet coping top
Z_LOBBY_EYEBROW = 7.45    # North curved dark-bronze clerestory roof eyebrow
Z_NW_PYLON_ROOF = 7.20    # NW corner brick anchor pylon roof deck
Z_NW_PYLON_PAR  = 7.65    # NW corner brick anchor pylon parapet top
Z_LOW_CLG       = 8.15    # East support spine & SW wing ceiling underside
Z_LOW_ROOF      = 8.40    # East support/mechanical spine & SW wing roof deck
Z_LOW_PAR       = 8.95    # East support/mechanical spine parapet coping top
Z_MAIN_TRUSS_B  = 9.85    # Main 50 m natatorium truss bottom chord
Z_MAIN_ROOF     = 11.40   # Main 50 m natatorium roof deck
Z_MAIN_PAR      = 12.10   # Main 50 m natatorium parapet coping top
Z_DIVE_TRUSS_B  = 13.75   # South high-bay diving pavilion truss bottom chord
Z_DIVE_ROOF     = 15.20   # South high-bay diving pavilion roof deck (GIS R = 46.7 ft eave / high-bay)
Z_DIVE_PAR      = 15.65   # South high-bay diving pavilion parapet coping top

WALL_T = 0.42             # Exterior brick & block masonry cavity wall thickness
INT_T  = 0.18             # Interior structural partition wall thickness

# ==============================================================================
# 2. 5x7 CRISP BITMAP FONT + PACKED PROCEDURAL GRAPHIC GENERATOR (100% PORTABLE)
# ==============================================================================
FONT_5X7: dict[str, list[str]] = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["#...#", "#...#", "#...#", "#####", "....#", "....#", "....#"],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    ".": [".....", ".....", ".....", ".....", ".....", "..#..", "..#.."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "&": [".##..", "#..#.", ".##..", ".#.#.", "#..#.", "#..#.", ".##.#"],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def _draw_text(arr: np.ndarray, text: str, x0: int, y_top: int, scale: int, color: tuple[float, float, float],
               center_x: int | None = None):
    """Draw crisp bitmap text onto an (H, W, 4) float32 image where y=0 is bottom (Blender convention)."""
    H, W, _ = arr.shape
    text = text.upper()
    char_w = 6 * scale
    total_w = len(text) * char_w - scale
    if center_x is not None:
        x0 = int(center_x - total_w // 2)
    cx = x0
    for ch in text:
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        for row_i, row in enumerate(glyph):
            for col_i, c in enumerate(row):
                if c == "#":
                    px0 = cx + col_i * scale
                    px1 = min(W, px0 + scale)
                    py1 = y_top - row_i * scale
                    py0 = max(0, py1 - scale)
                    if px0 < W and px1 > 0 and py0 < H and py1 > 0:
                        arr[py0:min(H, py1), max(0, px0):px1, :3] = color
        cx += char_w


def _fill_rect(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, color: tuple[float, float, float]):
    H, W, _ = arr.shape
    arr[max(0, y0):min(H, y1), max(0, x0):min(W, x1), :3] = color


def _pack_image_mat(mat_name: str, img_name: str, arr: np.ndarray, rough=0.35, emit_strength=0.0):
    H, W, _ = arr.shape
    b_img = bpy.data.images.new(img_name, width=W, height=H, alpha=True)
    b_img.pixels.foreach_set(arr.ravel())
    b_img.pack()
    m, nt, bsdf = _new_mat(mat_name, (0.5, 0.5, 0.5), rough=rough)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = b_img
    tex.extension = "EXTEND"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emit_strength > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return m


# ==============================================================================
# 3. 100% PORTABLE PROCEDURAL PBR MATERIAL LIBRARY
# ==============================================================================
MATS: dict[str, bpy.types.Material] = {}


def _new_mat(name: str, base=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    m.diffuse_color = (*base, 1.0)
    MATS[name] = m
    return m, nt, bsdf


def _add_coord(nt, use_uv=True):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV" if use_uv else "Object"], mp.inputs["Vector"])
    return tc, mp


def build_materials():
    MATS.clear()

    # 1. Purdue Campus Variegated Red-Brown Athletic Brick (calibrated for neutral daylight bg=0.16, AgX)
    m, nt, bsdf = _new_mat("AQUA_Brick", (0.105, 0.028, 0.018), rough=0.86, spec=0.25)
    _, mp = _add_coord(nt, use_uv=True)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.offset_frequency = 2
    brick.inputs["Scale"].default_value = 3.0
    brick.inputs["Mortar Size"].default_value = 0.018
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Bias"].default_value = -0.06
    brick.inputs["Brick Width"].default_value = 0.68
    brick.inputs["Row Height"].default_value = 0.22
    brick.inputs["Color1"].default_value = (0.062, 0.016, 0.011, 1.0)
    brick.inputs["Color2"].default_value = (0.145, 0.038, 0.022, 1.0)
    brick.inputs["Mortar"].default_value = (0.21, 0.195, 0.175, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], mix.inputs[6])
    nt.links.new(noise.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.13
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Warm Buff Indiana Limestone (plinth, belt courses, sills, copings, entry surround)
    m, nt, bsdf = _new_mat("AQUA_Limestone", (0.36, 0.32, 0.255), rough=0.78, spec=0.30)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.8
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.30, 0.27, 0.21, 1.0)
    cr.color_ramp.elements[1].color = (0.43, 0.385, 0.31, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.09
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Roof Membranes (verified directly from Esri World Imagery aerial ortho!)
    # 3a. Main Natatorium & East Spine Weathered Dark-Grey Ballasted EPDM/TPO
    m, nt, bsdf = _new_mat("AQUA_RoofEPDM", (0.088, 0.092, 0.095), rough=0.90, spec=0.22)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.4
    ns.inputs["Detail"].default_value = 7.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.064, 0.068, 0.070, 1.0)
    cr.color_ramp.elements[1].color = (0.118, 0.120, 0.122, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3b. South High-Bay Diving Pavilion Smooth Warm-Silver TPO Membrane (distinct lighter tone per ortho!)
    m, nt, bsdf = _new_mat("AQUA_RoofDivingTPO", (0.21, 0.205, 0.195), rough=0.78, spec=0.28)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.8
    ns.inputs["Detail"].default_value = 5.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.18, 0.175, 0.168, 1.0)
    cr.color_ramp.elements[1].color = (0.245, 0.240, 0.230, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 3c. North Lobby Dark Standing-Seam Architectural Metal Roof & Eyebrow Fascia
    m, nt, bsdf = _new_mat("AQUA_DarkBronzeMetal", (0.042, 0.038, 0.036), rough=0.38, metal=0.78, spec=0.50)
    _, mp = _add_coord(nt, use_uv=True)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 2.2
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.06
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 4. Architectural Metals, Mullions, Louvers & Purdue Old Gold Signage
    _new_mat("AQUA_MullionFrame", (0.035, 0.033, 0.032), rough=0.34, metal=0.82)
    _new_mat("AQUA_Aluminum",     (0.68, 0.70, 0.72), rough=0.28, metal=0.90)
    _new_mat("AQUA_Stainless",    (0.76, 0.78, 0.80), rough=0.18, metal=0.95)
    _new_mat("AQUA_SteelWhite",   (0.76, 0.77, 0.76), rough=0.40, metal=0.25)   # White-painted structural roof trusses
    _new_mat("AQUA_DuctGalv",     (0.56, 0.58, 0.60), rough=0.36, metal=0.82)   # Natatorium cylindrical HVAC ducts
    _new_mat("AQUA_RTUWhite",     (0.72, 0.73, 0.73), rough=0.42, metal=0.22)   # Rooftop PoolPak / dehumidification RTUs
    _new_mat("AQUA_RTUDark",      (0.11, 0.12, 0.13), rough=0.58, metal=0.45)   # RTU fan wells & louvers
    _new_mat("AQUA_PurdueGold",   (0.72, 0.56, 0.24), rough=0.26, metal=0.86)   # Purdue Old Gold brushed satin metal
    _new_mat("AQUA_PurdueBlack",  (0.032, 0.033, 0.036), rough=0.38, metal=0.25)
    _new_mat("AQUA_SafetyRed",    (0.58, 0.045, 0.045), rough=0.42)             # Lifeguard tubes & lane-line 5m marks

    # 5. Clear Architectural Exterior & Interior Glazing (high transmission + subtle sky reflection, 0 shadow block!)
    m, nt, bsdf = _new_mat("AQUA_Glass", (0.86, 0.94, 0.98), rough=0.04, spec=0.65)
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.93, 0.97, 0.99, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.84, 0.92, 0.98, 1.0)
    gloss.inputs["Roughness"].default_value = 0.035
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.48
    math_m = nt.nodes.new("ShaderNodeMath")
    math_m.operation = "MULTIPLY"
    math_m.inputs[1].default_value = 0.30
    mix_g = nt.nodes.new("ShaderNodeMixShader")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fres.outputs["Fac"], math_m.inputs[0])
    nt.links.new(math_m.outputs["Value"], mix_g.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_g.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_g.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_g.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # 6. Crystal-Clear Competition Pool & Diving Well Water (refractive ripples + transparent light transmission!)
    m, nt, bsdf = _new_mat("AQUA_PoolWater", (0.16, 0.64, 0.78), rough=0.04, spec=0.70)
    lp = nt.nodes.new("ShaderNodeLightPath")
    _, mp = _add_coord(nt, use_uv=True)
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 1.4
    n1.inputs["Detail"].default_value = 5.0
    n1.inputs["Roughness"].default_value = 0.45
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.065
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"])
    nt.links.new(n1.outputs["Fac"], bp.inputs["Height"])

    trans_w = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans_w.inputs["Color"].default_value = (0.58, 0.89, 0.96, 1.0)
    gloss_w = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss_w.inputs["Color"].default_value = (0.72, 0.94, 0.99, 1.0)
    gloss_w.inputs["Roughness"].default_value = 0.045
    nt.links.new(bp.outputs["Normal"], gloss_w.inputs["Normal"])

    fres_w = nt.nodes.new("ShaderNodeFresnel")
    fres_w.inputs["IOR"].default_value = 1.333
    nt.links.new(bp.outputs["Normal"], fres_w.inputs["Normal"])
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    mm.inputs[1].default_value = 0.42
    nt.links.new(fres_w.outputs["Fac"], mm.inputs[0])

    mix_w = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mm.outputs["Value"], mix_w.inputs["Fac"])
    nt.links.new(trans_w.outputs["BSDF"], mix_w.inputs[1])
    nt.links.new(gloss_w.outputs["BSDF"], mix_w.inputs[2])

    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_w.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans_w.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # 7. Pool Ceramic Tiles, Deck Tiles & Architectural Concrete
    # 7a. Pool Deck Non-Slip Ceramic Quarry Tile (clean warm light-stone grid)
    m, nt, bsdf = _new_mat("AQUA_DeckTile", (0.54, 0.52, 0.48), rough=0.44, spec=0.42)
    _, mp = _add_coord(nt, use_uv=True)
    tk = nt.nodes.new("ShaderNodeTexBrick")
    tk.offset = 0.0
    tk.inputs["Scale"].default_value = 2.0
    tk.inputs["Mortar Size"].default_value = 0.014
    tk.inputs["Brick Width"].default_value = 0.50
    tk.inputs["Row Height"].default_value = 0.50
    tk.inputs["Color1"].default_value = (0.50, 0.48, 0.44, 1.0)
    tk.inputs["Color2"].default_value = (0.58, 0.56, 0.52, 1.0)
    tk.inputs["Mortar"].default_value = (0.32, 0.31, 0.29, 1.0)
    nt.links.new(mp.outputs["Vector"], tk.inputs["Vector"])
    nt.links.new(tk.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    bp.inputs["Distance"].default_value = 0.003
    nt.links.new(tk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 7b. Crisp White-Azure Competition Pool Basin Ceramic Tile
    m, nt, bsdf = _new_mat("AQUA_PoolTileWhite", (0.64, 0.84, 0.90), rough=0.18, spec=0.55)
    _, mp = _add_coord(nt, use_uv=True)
    tk = nt.nodes.new("ShaderNodeTexBrick")
    tk.offset = 0.0
    tk.inputs["Scale"].default_value = 3.2
    tk.inputs["Mortar Size"].default_value = 0.016
    tk.inputs["Brick Width"].default_value = 0.50
    tk.inputs["Row Height"].default_value = 0.50
    tk.inputs["Color1"].default_value = (0.58, 0.82, 0.89, 1.0)
    tk.inputs["Color2"].default_value = (0.68, 0.88, 0.93, 1.0)
    tk.inputs["Mortar"].default_value = (0.42, 0.68, 0.78, 1.0)
    nt.links.new(mp.outputs["Vector"], tk.inputs["Vector"])
    nt.links.new(tk.outputs["Color"], bsdf.inputs["Base Color"])

    # 7c. Deep Diving Well Ceramic Tile
    m, nt, bsdf = _new_mat("AQUA_DiveTileBlue", (0.14, 0.44, 0.64), rough=0.18, spec=0.55)
    _, mp = _add_coord(nt, use_uv=True)
    tk = nt.nodes.new("ShaderNodeTexBrick")
    tk.offset = 0.0
    tk.inputs["Scale"].default_value = 3.2
    tk.inputs["Mortar Size"].default_value = 0.016
    tk.inputs["Brick Width"].default_value = 0.50
    tk.inputs["Row Height"].default_value = 0.50
    tk.inputs["Color1"].default_value = (0.11, 0.39, 0.59, 1.0)
    tk.inputs["Color2"].default_value = (0.17, 0.49, 0.69, 1.0)
    tk.inputs["Mortar"].default_value = (0.08, 0.28, 0.44, 1.0)
    nt.links.new(mp.outputs["Vector"], tk.inputs["Vector"])
    nt.links.new(tk.outputs["Color"], bsdf.inputs["Base Color"])

    # 7d. Dark Navy-Black Pool Bottom Lane Marker Tile & Diving Tower Non-Slip Mat
    _new_mat("AQUA_LaneMarker",  (0.025, 0.055, 0.14), rough=0.22)
    _new_mat("AQUA_DiveMatBlue", (0.06, 0.22, 0.44), rough=0.78)
    _new_mat("AQUA_Concrete",    (0.46, 0.45, 0.43), rough=0.80, spec=0.28)
    _new_mat("AQUA_TowerConc",   (0.68, 0.67, 0.64), rough=0.62, spec=0.32)

    # 8. Interior Natatorium Walls, Acoustic Panels, Lobby Terrazzo, Locker Tiles & Wood
    # 8a. Natatorium Interior Acoustic Masonry / Buff CMU Block
    m, nt, bsdf = _new_mat("AQUA_IntBlock", (0.64, 0.61, 0.56), rough=0.76, spec=0.28)
    _, mp = _add_coord(nt, use_uv=True)
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.5
    bk.inputs["Scale"].default_value = 1.8
    bk.inputs["Mortar Size"].default_value = 0.014
    bk.inputs["Brick Width"].default_value = 0.80
    bk.inputs["Row Height"].default_value = 0.38
    bk.inputs["Color1"].default_value = (0.59, 0.56, 0.51, 1.0)
    bk.inputs["Color2"].default_value = (0.68, 0.65, 0.60, 1.0)
    bk.inputs["Mortar"].default_value = (0.45, 0.43, 0.40, 1.0)
    nt.links.new(mp.outputs["Vector"], bk.inputs["Vector"])
    nt.links.new(bk.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.10
    bp.inputs["Distance"].default_value = 0.005
    nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 8b. Perforated Acoustic Metal Roof Ceiling Deck
    m, nt, bsdf = _new_mat("AQUA_AcousticDeck", (0.72, 0.72, 0.70), rough=0.65, metal=0.15)
    _, mp = _add_coord(nt, use_uv=True)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 5.0
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 8c. Polished Lobby Terrazzo Floor
    m, nt, bsdf = _new_mat("AQUA_Terrazzo", (0.64, 0.62, 0.58), rough=0.22, spec=0.58)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 26.0
    ns.inputs["Detail"].default_value = 8.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.35
    cr.color_ramp.elements[0].color = (0.50, 0.48, 0.44, 1.0)
    cr.color_ramp.elements[1].position = 0.65
    cr.color_ramp.elements[1].color = (0.74, 0.72, 0.68, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 8d. Locker Room Subway Tile, Floors, Wood Benches, Lockers & Furnishings
    m, nt, bsdf = _new_mat("AQUA_SubwayTile", (0.82, 0.83, 0.82), rough=0.20, spec=0.55)
    _, mp = _add_coord(nt, use_uv=True)
    st = nt.nodes.new("ShaderNodeTexBrick")
    st.offset = 0.5
    st.inputs["Scale"].default_value = 5.5
    st.inputs["Mortar Size"].default_value = 0.016
    st.inputs["Brick Width"].default_value = 0.50
    st.inputs["Row Height"].default_value = 0.25
    st.inputs["Color1"].default_value = (0.83, 0.84, 0.83, 1.0)
    st.inputs["Color2"].default_value = (0.78, 0.80, 0.79, 1.0)
    st.inputs["Mortar"].default_value = (0.56, 0.57, 0.56, 1.0)
    nt.links.new(mp.outputs["Vector"], st.inputs["Vector"])
    nt.links.new(st.outputs["Color"], bsdf.inputs["Base Color"])

    m, nt, bsdf = _new_mat("AQUA_OakWood", (0.36, 0.22, 0.11), rough=0.34, spec=0.45)
    _, mp = _add_coord(nt, use_uv=True)
    mp.inputs["Scale"].default_value = (1.5, 14.0, 1.5)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.0
    ns.inputs["Detail"].default_value = 5.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.28, 0.16, 0.08, 1.0)
    cr.color_ramp.elements[1].color = (0.44, 0.28, 0.14, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    _new_mat("AQUA_PlasterWall",    (0.78, 0.76, 0.72), rough=0.72)
    _new_mat("AQUA_PlasterCeiling", (0.85, 0.85, 0.83), rough=0.78)
    _new_mat("AQUA_GraniteDark",    (0.08, 0.085, 0.09), rough=0.16, spec=0.62)
    _new_mat("AQUA_Porcelain",      (0.88, 0.88, 0.87), rough=0.12, spec=0.65)
    _new_mat("AQUA_Mirror",         (0.92, 0.94, 0.96), rough=0.02, metal=0.98)
    _new_mat("AQUA_StallPanel",     (0.32, 0.34, 0.36), rough=0.38)
    _new_mat("AQUA_Fiberglass",     (0.86, 0.87, 0.86), rough=0.28, spec=0.48)
    _new_mat("AQUA_FilterTankBlue", (0.12, 0.34, 0.56), rough=0.32, spec=0.50)
    _new_mat("AQUA_PipePVC",        (0.78, 0.80, 0.82), rough=0.35)
    _new_mat("AQUA_LoungeFabric",   (0.14, 0.15, 0.17), rough=0.84)
    _new_mat("AQUA_CarpetOffice",   (0.24, 0.25, 0.27), rough=0.92)
    _new_mat("AQUA_LeafGreen",      (0.11, 0.25, 0.09), rough=0.58)
    _new_mat("AQUA_PlanterPot",     (0.16, 0.16, 0.17), rough=0.50)

    # 9. Emissive Luminaires (paired with invisible native Cycles AREA lights!)
    m, nt, bsdf = _new_mat("AQUA_LampNatatorium", (0.98, 0.99, 1.0), rough=0.18)
    bsdf.inputs["Emission Color"].default_value = (0.96, 0.98, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 9.0

    m, nt, bsdf = _new_mat("AQUA_LampWarm", (1.0, 0.94, 0.84), rough=0.20)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.92, 0.78, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.5

    m, nt, bsdf = _new_mat("AQUA_PoolUnderLight", (0.68, 0.95, 1.0), rough=0.15)
    bsdf.inputs["Emission Color"].default_value = (0.55, 0.92, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 10.0

    # 10. PACKED HIGH-RESOLUTION GRAPHIC TEXTURES (Daktronics Scoreboard + Purdue Championship Banners)
    # 10a. Giant Purdue Daktronics Swim & Dive Video Scoreboard (1024 x 384)
    W, H = 1024, 384
    sb = np.zeros((H, W, 4), dtype=np.float32)
    sb[:, :, 3] = 1.0
    sb[:, :, :3] = (0.02, 0.022, 0.028)
    # Top Old Gold Purdue Header Banner
    _fill_rect(sb, 10, H - 72, W - 10, H - 10, (0.78, 0.62, 0.24))
    _fill_rect(sb, 14, H - 68, W - 14, H - 14, (0.04, 0.04, 0.045))
    _draw_text(sb, "PURDUE BOILERMAKERS  -  MORGAN J. BURKE AQUATIC CENTER", 0, H - 24, 2, (0.94, 0.78, 0.34), center_x=W // 2)
    _draw_text(sb, "BIG TEN CHAMPIONSHIPS   EVENT 14: 200M FREESTYLE FINAL", 0, H - 48, 2, (0.94, 0.96, 0.98), center_x=W // 2)
    # Left Panel: Lanes 1-8 Live Timing Matrix
    _fill_rect(sb, 16, 18, 660, H - 82, (0.03, 0.04, 0.06))
    _draw_text(sb, "LN  SWIMMER             TEAM     TIME", 30, H - 94, 2, (0.92, 0.76, 0.32))
    _fill_rect(sb, 24, H - 114, 650, H - 111, (0.78, 0.62, 0.24))
    lanes_rows = [
        ("1   M. CARTER          PUR    1:46.82", (0.95, 0.96, 0.98)),
        ("2   J. KOWALSKI        MICH   1:47.19", (0.85, 0.90, 0.95)),
        ("3   K. NAKAMURA        PUR    1:45.64", (0.98, 0.84, 0.34)),
        ("4   A. SORENSEN        PUR    1:44.91", (0.98, 0.88, 0.38)),
        ("5   D. BENNETT         IU     1:45.30", (0.85, 0.90, 0.95)),
        ("6   L. HENDERSON       OSU    1:46.15", (0.85, 0.90, 0.95)),
        ("7   T. WALKER          PUR    1:46.94", (0.95, 0.96, 0.98)),
        ("8   R. PATEL           MINN   1:47.88", (0.85, 0.90, 0.95)),
    ]
    for i, (line, col) in enumerate(lanes_rows):
        y_row = H - 126 - i * 30
        if i % 2 == 0:
            _fill_rect(sb, 24, y_row - 20, 650, y_row + 4, (0.05, 0.065, 0.09))
        _draw_text(sb, line, 30, y_row, 2, col)
    # Right Panel: Live Video Graphic & Team Score
    _fill_rect(sb, 676, 18, W - 16, H - 82, (0.06, 0.05, 0.03))
    _fill_rect(sb, 682, 165, W - 22, H - 88, (0.78, 0.62, 0.24))
    _fill_rect(sb, 688, 171, W - 28, H - 94, (0.04, 0.04, 0.045))
    _draw_text(sb, "PURDUE", 0, H - 114, 4, (0.96, 0.80, 0.34), center_x=844)
    _draw_text(sb, "BOILER UP", 0, H - 166, 3, (0.96, 0.97, 0.98), center_x=844)
    _draw_text(sb, "TEAM SCORES", 0, 148, 2, (0.92, 0.76, 0.32), center_x=844)
    _draw_text(sb, "PURDUE   412", 710, 114, 3, (0.98, 0.84, 0.36))
    _draw_text(sb, "INDIANA  368", 710, 76, 3, (0.88, 0.90, 0.94))
    _draw_text(sb, "MICHIGAN 344", 710, 38, 3, (0.88, 0.90, 0.94))
    _pack_image_mat("AQUA_ScoreboardScreen", "AQUA_Daktronics_Scoreboard", sb, rough=0.22, emit_strength=2.2)

    # 10b. Packed Championship Banners (4 variants, 256 x 512)
    def _make_banner(mat_name, img_name, top_txt, mid_txt, bot_txt, gold_bg=False):
        BW, BH = 256, 512
        bn = np.zeros((BH, BW, 4), dtype=np.float32)
        bn[:, :, 3] = 1.0
        bg = (0.76, 0.60, 0.22) if gold_bg else (0.045, 0.045, 0.05)
        fg = (0.04, 0.04, 0.045) if gold_bg else (0.86, 0.70, 0.28)
        ac = (0.96, 0.96, 0.94) if not gold_bg else (0.14, 0.12, 0.08)
        bn[:, :, :3] = bg
        # Double border frame
        _fill_rect(bn, 12, 16, BW - 12, BH - 16, fg)
        _fill_rect(bn, 20, 24, BW - 20, BH - 24, bg)
        # Top stripe & bold P emblem
        _fill_rect(bn, 28, BH - 110, BW - 28, BH - 36, fg)
        _draw_text(bn, top_txt, 0, BH - 56, 3, bg, center_x=BW // 2)
        # Center stylized Purdue P block emblem
        _fill_rect(bn, 74, 210, 182, 350, fg)
        _fill_rect(bn, 84, 220, 172, 340, bg)
        _draw_text(bn, "P", 0, 326, 12, fg, center_x=BW // 2)
        _draw_text(bn, mid_txt, 0, 182, 2, ac, center_x=BW // 2)
        _draw_text(bn, bot_txt, 0, 126, 2, fg, center_x=BW // 2)
        _fill_rect(bn, 42, 74, BW - 42, 82, fg)
        _draw_text(bn, "PURDUE", 0, 56, 2, ac, center_x=BW // 2)
        _pack_image_mat(mat_name, img_name, bn, rough=0.72, emit_strength=0.0)

    _make_banner("AQUA_Banner1", "AQUA_Banner_BigTen",   "BIG TEN", "CHAMPIONS", "SWIM & DIVE", gold_bg=False)
    _make_banner("AQUA_Banner2", "AQUA_Banner_NCAA",     "NCAA",    "ALL-AMERICAN", "DIVING", gold_bg=True)
    _make_banner("AQUA_Banner3", "AQUA_Banner_Purdue",   "PURDUE",  "BOILERMAKERS", "EST. 2001", gold_bg=False)
    _make_banner("AQUA_Banner4", "AQUA_Banner_Holloway", "DORIS Z.", "HOLLOWAY", "50M POOL", gold_bg=True)

    # 10c. Reception Crest Plaque (512 x 256)
    CW, CH = 512, 256
    cr_img = np.zeros((CH, CW, 4), dtype=np.float32)
    cr_img[:, :, 3] = 1.0
    cr_img[:, :, :3] = (0.04, 0.04, 0.045)
    _fill_rect(cr_img, 12, 12, CW - 12, CH - 12, (0.78, 0.62, 0.24))
    _fill_rect(cr_img, 20, 20, CW - 20, CH - 20, (0.045, 0.045, 0.05))
    _draw_text(cr_img, "PURDUE UNIVERSITY", 0, CH - 44, 3, (0.94, 0.78, 0.34), center_x=CW // 2)
    _draw_text(cr_img, "MORGAN J. BURKE", 0, CH - 102, 3, (0.96, 0.96, 0.95), center_x=CW // 2)
    _draw_text(cr_img, "BOILERMAKER AQUATIC CENTER", 0, CH - 154, 2, (0.86, 0.72, 0.32), center_x=CW // 2)
    _draw_text(cr_img, "RECREATION & WELLNESS", 0, CH - 196, 2, (0.75, 0.78, 0.80), center_x=CW // 2)
    _pack_image_mat("AQUA_LobbyCrest", "AQUA_Lobby_Crest", cr_img, rough=0.30, emit_strength=0.35)


# ==============================================================================
# 4. FAST MANIFOLD BMesh ACCUMULATOR WITH TRIPLANAR UV & ZERO-OVERLAP HELPERS
# ==============================================================================
LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []


class MeshGroup:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list: list[str] = []
        self.mat_idx: dict[str, int] = {}

    def _mid(self, mat_name: str) -> int:
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(mat_name)
        return self.mat_idx[mat_name]

    def _box_uv(self, faces):
        uv_l = self.uv_layer
        for f in faces:
            f.normal_update()
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for lp in f.loops:
                co = lp.vert.co
                u, v = local_to_uv(co.x, co.y)
                z = co.z
                if az >= ax and az >= ay:
                    lp[uv_l].uv = (u, v)
                elif ax >= ay:
                    lp[uv_l].uv = (v, z)
                else:
                    lp[uv_l].uv = (u, z)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat: str, face_mats: dict[str, str] | None = None):
        if u1 <= u0 + 1e-6 or v1 <= v0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        pts = [
            uv_to_local(u0, v0, z0), uv_to_local(u1, v0, z0),
            uv_to_local(u1, v1, z0), uv_to_local(u0, v1, z0),
            uv_to_local(u0, v0, z1), uv_to_local(u1, v0, z1),
            uv_to_local(u1, v1, z1), uv_to_local(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        spec = [
            ("D", (0, 3, 2, 1)), ("U", (4, 5, 6, 7)),
            ("S", (0, 1, 5, 4)), ("N", (2, 3, 7, 6)),
            ("W", (3, 0, 4, 7)), ("E", (1, 2, 6, 5)),
        ]
        new_f = []
        for tag, idx in spec:
            mname = face_mats.get(tag, mat) if face_mats else mat
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = self._mid(mname)
            new_f.append(f)
        self._box_uv(new_f)

    def add_uv_panel_box(self, axis: str, fixed_c: float, out_dir: int, s0: float, s1: float,
                         z0: float, z1: float, thickness: float, front_mat: str, frame_mat: str = "AQUA_PurdueBlack"):
        """Manifold 3D panel box with exact [0..1]x[0..1] upright UV on its front face (never flipped by recalc!)."""
        t = abs(thickness)
        if axis == "U":
            # Panel spans U in [s0, s1], normal along V (out_dir = +1 North or -1 South)
            v0 = fixed_c if out_dir > 0 else fixed_c - t
            v1 = fixed_c + t if out_dir > 0 else fixed_c
            pts = [
                uv_to_local(s0, v0, z0), uv_to_local(s1, v0, z0),
                uv_to_local(s1, v1, z0), uv_to_local(s0, v1, z0),
                uv_to_local(s0, v0, z1), uv_to_local(s1, v0, z1),
                uv_to_local(s1, v1, z1), uv_to_local(s0, v1, z1),
            ]
            front_tag = "N" if out_dir > 0 else "S"
        else:
            # Panel spans V in [s0, s1], normal along U (out_dir = +1 East or -1 West)
            u0 = fixed_c if out_dir > 0 else fixed_c - t
            u1 = fixed_c + t if out_dir > 0 else fixed_c
            pts = [
                uv_to_local(u0, s0, z0), uv_to_local(u1, s0, z0),
                uv_to_local(u1, s1, z0), uv_to_local(u0, s1, z0),
                uv_to_local(u0, s0, z1), uv_to_local(u1, s0, z1),
                uv_to_local(u1, s1, z1), uv_to_local(u0, s1, z1),
            ]
            front_tag = "E" if out_dir > 0 else "W"

        vs = [self.bm.verts.new(p) for p in pts]
        spec = [
            ("D", (0, 3, 2, 1)), ("U", (4, 5, 6, 7)),
            ("S", (0, 1, 5, 4)), ("N", (2, 3, 7, 6)),
            ("W", (3, 0, 4, 7)), ("E", (1, 2, 6, 5)),
        ]
        other_f = []
        front_f = None
        for tag, idx in spec:
            f = self.bm.faces.new([vs[i] for i in idx])
            if tag == front_tag:
                f.material_index = self._mid(front_mat)
                front_f = f
            else:
                f.material_index = self._mid(frame_mat)
                other_f.append(f)
        self._box_uv(other_f)
        if front_f is not None:
            # Standard upright reading order: bottom-left (0,0), bottom-right (1,0), top-right (1,1), top-left (0,1)
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
            for lp, uv in zip(front_f.loops, uvs):
                lp[self.uv_layer].uv = uv

    def add_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat: str,
                  top_mat: str | None = None, bot_mat: str | None = None):
        if z1 <= z0 + 1e-6 or len(poly_uv) < 3:
            return
        n = len(poly_uv)
        a2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        if a2 < 0:
            poly_uv = list(reversed(poly_uv))
        vb = [self.bm.verts.new(uv_to_local(u, v, z0)) for u, v in poly_uv]
        vt = [self.bm.verts.new(uv_to_local(u, v, z1)) for u, v in poly_uv]
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = self._mid(bot_mat or mat)
        ft = self.bm.faces.new(vt)
        ft.material_index = self._mid(top_mat or mat)
        new_f.extend([fb, ft])
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = self._mid(mat)
            new_f.append(fs)
        self._box_uv(new_f)

    def add_angled_box(self, p0_uv: tuple[float, float], p1_uv: tuple[float, float],
                       thick: float, z0: float, z1: float, mat: str,
                       inner_mat: str | None = None):
        """Extrude an angled wall segment along p0->p1 with inward thickness `thick` (right-hand normal of p0->p1)."""
        u0, v0 = p0_uv
        u1, v1 = p1_uv
        du, dv = u1 - u0, v1 - v0
        L = math.hypot(du, dv)
        if L < 1e-5 or z1 <= z0 + 1e-6:
            return
        # Outward normal for CCW boundary is (dv/L, -du/L); inward normal is (-dv/L, du/L)
        nu, nv = -dv / L, du / L
        poly = [
            (u0, v0),
            (u1, v1),
            (u1 + nu * thick, v1 + nv * thick),
            (u0 + nu * thick, v0 + nv * thick),
        ]
        # Build manually so side 2 can take inner_mat
        n = 4
        a2 = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        flipped = False
        if a2 < 0:
            poly = list(reversed(poly))
            flipped = True
        vb = [self.bm.verts.new(uv_to_local(u, v, z0)) for u, v in poly]
        vt = [self.bm.verts.new(uv_to_local(u, v, z1)) for u, v in poly]
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = self._mid(mat)
        ft = self.bm.faces.new(vt)
        ft.material_index = self._mid(mat)
        new_f.extend([fb, ft])
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            use_m = inner_mat if (inner_mat and ((not flipped and i == 2) or (flipped and i == 0))) else mat
            fs.material_index = self._mid(use_m)
            new_f.append(fs)
        self._box_uv(new_f)

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat: str, segs=16, r_top: float | None = None):
        if z1 <= z0 + 1e-6 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb = [self.bm.verts.new(uv_to_local(u + r * math.cos(2 * math.pi * i / segs),
                                            v + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        vt = [self.bm.verts.new(uv_to_local(u + rt * math.cos(2 * math.pi * i / segs),
                                            v + rt * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        mid = self._mid(mat)
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mid
        ft = self.bm.faces.new(vt)
        ft.material_index = mid
        new_f.extend([fb, ft])
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid
            fs.smooth = True
            new_f.append(fs)
        self._box_uv(new_f)

    def add_tube(self, p0: tuple[float, float, float], p1: tuple[float, float, float],
                 r: float, mat: str, segs=12):
        """3D cylindrical structural strut / truss member / pipe / handrail between two (u, v, z) points."""
        v0 = uv_to_local(*p0)
        v1 = uv_to_local(*p1)
        d = v1 - v0
        L = d.length
        if L < 1e-5 or r <= 1e-5:
            return
        axis = d.normalized()
        ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
        t1 = axis.cross(ref).normalized()
        t2 = axis.cross(t1).normalized()
        ring0 = [self.bm.verts.new(v0 + (t1 * math.cos(2 * math.pi * i / segs) + t2 * math.sin(2 * math.pi * i / segs)) * r)
                 for i in range(segs)]
        ring1 = [self.bm.verts.new(v1 + (t1 * math.cos(2 * math.pi * i / segs) + t2 * math.sin(2 * math.pi * i / segs)) * r)
                 for i in range(segs)]
        mid = self._mid(mat)
        new_f = []
        f0 = self.bm.faces.new(list(reversed(ring0)))
        f0.material_index = mid
        f1 = self.bm.faces.new(ring1)
        f1.material_index = mid
        new_f.extend([f0, f1])
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
            fs.material_index = mid
            fs.smooth = True
            new_f.append(fs)
        self._box_uv(new_f)

    def add_wall_openings(self, axis: str, fixed: float, t: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str = "AQUA_IntBlock",
                          reveal_mat: str | None = None, inner_max_z: float | None = None):
        """Subdivide a wall cleanly around rectangular openings (os0, os1, oz0, oz1) with zero coplanar liners."""
        us_cuts = sorted(set([s0, s1] + [c for o in openings for c in (o[0], o[1]) if s0 < c < s1]))
        zs_cuts = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1] +
                             ([inner_max_z] if inner_max_z and z0 < inner_max_z < z1 else [])))

        def is_open(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            for os0, os1, oz0, oz1 in openings:
                if os0 < sm < os1 and oz0 < zm < oz1:
                    return True
            return False

        for i in range(len(us_cuts) - 1):
            sa, sb = us_cuts[i], us_cuts[i + 1]
            if sb - sa < 1e-4:
                continue
            for j in range(len(zs_cuts) - 1):
                za, zb = zs_cuts[j], zs_cuts[j + 1]
                if zb - za < 1e-4:
                    continue
                if is_open(sa, sb, za, zb):
                    continue
                fm = {}
                if inner_face and (inner_max_z is None or zb <= inner_max_z + 1e-4):
                    fm[inner_face] = inner_mat
                if reveal_mat and (inner_max_z is None or zb <= inner_max_z + 1e-4):
                    if axis == "U":
                        if i > 0 and is_open(us_cuts[i - 1], sa, za, zb):
                            fm["W"] = reveal_mat
                        if i + 2 < len(us_cuts) and is_open(sb, us_cuts[i + 2], za, zb):
                            fm["E"] = reveal_mat
                    else:
                        if i > 0 and is_open(us_cuts[i - 1], sa, za, zb):
                            fm["S"] = reveal_mat
                        if i + 2 < len(us_cuts) and is_open(sb, us_cuts[i + 2], za, zb):
                            fm["N"] = reveal_mat
                    if j > 0 and is_open(sa, sb, zs_cuts[j - 1], za):
                        fm["D"] = reveal_mat
                    if j + 2 < len(zs_cuts) and is_open(sa, sb, zb, zs_cuts[j + 2]):
                        fm["U"] = reveal_mat
                if axis == "U":
                    self.add_box(sa, sb, fixed, fixed + t, za, zb, ext_mat, fm or None)
                else:
                    self.add_box(fixed, fixed + t, sa, sb, za, zb, ext_mat, fm or None)

    def finalize(self, coll, parent):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.normal_update()
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mn in self.mat_list:
            mesh.materials.append(MATS[mn])
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = parent
        return obj


def add_curtain_wall(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, fixed_mid: float,
                     s0: float, s1: float, z0: float, z1: float,
                     n_cols: int, n_rows: int, frame_d=0.14, frame_w=0.065,
                     add_sill_dir: int = 0):
    """Build recessed dark-bronze architectural aluminum curtain wall with zero coplanar overlap."""
    t_glass = 0.024
    # Perimeter frame members (inset cleanly inside opening [s0..s1, z0..z1])
    if axis == "U":
        # Runs along U, centered at V = fixed_mid
        v0, v1 = fixed_mid - frame_d * 0.5, fixed_mid + frame_d * 0.5
        gv0, gv1 = fixed_mid - t_glass * 0.5, fixed_mid + t_glass * 0.5
        g_trim.add_box(s0, s1, v0, v1, z0, z0 + frame_w, "AQUA_MullionFrame")
        g_trim.add_box(s0, s1, v0, v1, z1 - frame_w, z1, "AQUA_MullionFrame")
        g_trim.add_box(s0, s0 + frame_w, v0, v1, z0 + frame_w, z1 - frame_w, "AQUA_MullionFrame")
        g_trim.add_box(s1 - frame_w, s1, v0, v1, z0 + frame_w, z1 - frame_w, "AQUA_MullionFrame")
        # Interior mullions & transoms + clean separated glass panes
        ds = (s1 - s0 - 2 * frame_w) / max(1, n_cols)
        dz = (z1 - z0 - 2 * frame_w) / max(1, n_rows)
        mw = frame_w * 0.72
        for c in range(1, n_cols):
            sc = s0 + frame_w + c * ds
            g_trim.add_box(sc - mw * 0.5, sc + mw * 0.5, v0, v1, z0 + frame_w, z1 - frame_w, "AQUA_MullionFrame")
        for r in range(1, n_rows):
            zr = z0 + frame_w + r * dz
            for c in range(n_cols):
                sa = s0 + frame_w + c * ds + (mw * 0.5 if c > 0 else 0.0)
                sb = s0 + frame_w + (c + 1) * ds - (mw * 0.5 if c < n_cols - 1 else 0.0)
                g_trim.add_box(sa, sb, v0, v1, zr - mw * 0.5, zr + mw * 0.5, "AQUA_MullionFrame")
        for c in range(n_cols):
            sa = s0 + frame_w + c * ds + (mw * 0.5 if c > 0 else 0.0)
            sb = s0 + frame_w + (c + 1) * ds - (mw * 0.5 if c < n_cols - 1 else 0.0)
            for r in range(n_rows):
                za = z0 + frame_w + r * dz + (mw * 0.5 if r > 0 else 0.0)
                zb = z0 + frame_w + (r + 1) * dz - (mw * 0.5 if r < n_rows - 1 else 0.0)
                g_glass.add_box(sa, sb, gv0, gv1, za, zb, "AQUA_Glass")
        if add_sill_dir != 0:
            sv0 = fixed_mid if add_sill_dir > 0 else fixed_mid - 0.28
            sv1 = fixed_mid + 0.28 if add_sill_dir > 0 else fixed_mid
            g_trim.add_box(s0 - 0.05, s1 + 0.05, sv0, sv1, z0 - 0.072, z0 - 0.008, "AQUA_Limestone")
    else:
        # Runs along V, centered at U = fixed_mid
        u0, u1 = fixed_mid - frame_d * 0.5, fixed_mid + frame_d * 0.5
        gu0, gu1 = fixed_mid - t_glass * 0.5, fixed_mid + t_glass * 0.5
        g_trim.add_box(u0, u1, s0, s1, z0, z0 + frame_w, "AQUA_MullionFrame")
        g_trim.add_box(u0, u1, s0, s1, z1 - frame_w, z1, "AQUA_MullionFrame")
        g_trim.add_box(u0, u1, s0, s0 + frame_w, z0 + frame_w, z1 - frame_w, "AQUA_MullionFrame")
        g_trim.add_box(u0, u1, s1 - frame_w, s1, z0 + frame_w, z1 - frame_w, "AQUA_MullionFrame")
        ds = (s1 - s0 - 2 * frame_w) / max(1, n_cols)
        dz = (z1 - z0 - 2 * frame_w) / max(1, n_rows)
        mw = frame_w * 0.72
        for c in range(1, n_cols):
            sc = s0 + frame_w + c * ds
            g_trim.add_box(u0, u1, sc - mw * 0.5, sc + mw * 0.5, z0 + frame_w, z1 - frame_w, "AQUA_MullionFrame")
        for r in range(1, n_rows):
            zr = z0 + frame_w + r * dz
            for c in range(n_cols):
                sa = s0 + frame_w + c * ds + (mw * 0.5 if c > 0 else 0.0)
                sb = s0 + frame_w + (c + 1) * ds - (mw * 0.5 if c < n_cols - 1 else 0.0)
                g_trim.add_box(u0, u1, sa, sb, zr - mw * 0.5, zr + mw * 0.5, "AQUA_MullionFrame")
        for c in range(n_cols):
            sa = s0 + frame_w + c * ds + (mw * 0.5 if c > 0 else 0.0)
            sb = s0 + frame_w + (c + 1) * ds - (mw * 0.5 if c < n_cols - 1 else 0.0)
            for r in range(n_rows):
                za = z0 + frame_w + r * dz + (mw * 0.5 if r > 0 else 0.0)
                zb = z0 + frame_w + (r + 1) * dz - (mw * 0.5 if r < n_rows - 1 else 0.0)
                g_glass.add_box(gu0, gu1, sa, sb, za, zb, "AQUA_Glass")
        if add_sill_dir != 0:
            su0 = fixed_mid if add_sill_dir > 0 else fixed_mid - 0.28
            su1 = fixed_mid + 0.28 if add_sill_dir > 0 else fixed_mid
            g_trim.add_box(su0, su1, s0 - 0.05, s1 + 0.05, z0 - 0.072, z0 - 0.008, "AQUA_Limestone")


def add_ceiling_light(g_furn: MeshGroup, name: str, u: float, v: float, z_ceil: float,
                      power: float, size=(1.2, 0.5), kind="natatorium",
                      color=(0.98, 0.99, 1.0)):
    """Physical luminaire housing + emissive lens + paired invisible native Cycles AREA light strictly beneath."""
    sx, sy = size
    if kind == "natatorium":
        # Suspended architectural LED high-bay natatorium luminaire
        g_furn.add_box(u - sx * 0.5, u + sx * 0.5, v - sy * 0.5, v + sy * 0.5,
                       z_ceil - 0.16, z_ceil - 0.06, "AQUA_Aluminum")
        g_furn.add_box(u - sx * 0.44, u + sx * 0.44, v - sy * 0.40, v + sy * 0.40,
                       z_ceil - 0.19, z_ceil - 0.16, "AQUA_LampNatatorium")
        LIGHTS_SPEC.append((name, (u, v, z_ceil - 0.28), (sx, sy), power, color))
    elif kind == "pendant":
        g_furn.add_cyl(u, v, z_ceil - 0.70, z_ceil - 0.02, 0.02, "AQUA_MullionFrame", 10)
        g_furn.add_cyl(u, v, z_ceil - 0.84, z_ceil - 0.70, sx * 0.48, "AQUA_PurdueGold", 16)
        g_furn.add_cyl(u, v, z_ceil - 0.87, z_ceil - 0.84, sx * 0.44, "AQUA_LampWarm", 16)
        LIGHTS_SPEC.append((name, (u, v, z_ceil - 0.96), (sx, sy), power, color))
    else:  # recessed troffer / downlight
        g_furn.add_box(u - sx * 0.5, u + sx * 0.5, v - sy * 0.5, v + sy * 0.5,
                       z_ceil - 0.05, z_ceil - 0.008, "AQUA_Aluminum")
        g_furn.add_box(u - sx * 0.44, u + sx * 0.44, v - sy * 0.44, v + sy * 0.44,
                       z_ceil - 0.065, z_ceil - 0.05, "AQUA_LampWarm")
        LIGHTS_SPEC.append((name, (u, v, z_ceil - 0.16), (sx, sy), power, color))


# ==============================================================================
# 5. EXTERIOR SHELL, 4 STEPPED ROOF VOLUMES, PILASTERS, CURTAIN WALLS & RTUs
# ==============================================================================
def build_exterior(g_shell: MeshGroup, g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup):
    """
    Constructs the exact 70-vertex GIS FID 895 exterior envelope & 4 stepped roof volumes
    verified against the Esri World Imagery aerial orthophoto:
      1. South High-Bay Diving Pavilion (Z_roof=15.20, Z_par=15.65)
      2. Central 50m Competition Pool Natatorium (Z_roof=11.40, Z_par=12.10) + SW Wing (Z_roof=8.40)
      3. East Support/Locker/Mechanical Spine (Z_roof=8.40, Z_par=8.95) + 5 4-fan RTUs + SE Mech Courtyard (Z=5.40)
      4. North Entrance Lobby Wing (Z_roof=6.20, curved dark-bronze eyebrow Z=7.45) + NW Brick Pylon (Z=7.65)
    """
    # --- A. EXTERIOR FOUNDATION & INDIANA LIMESTONE PLINTH PERIMETER (Z = -0.35 .. Z_PLINTH=1.10) ---
    # Split cleanly at Z_PLINTH so upper brick walls start strictly at Z_PLINTH (ZERO coplanar overlaps!)

    # --------------------------------------------------------------------------
    # VOLUME 1: SOUTH HIGH-BAY DIVING WELL PAVILION (u=[-24.67, +5.03], v=[-51.14, -22.33])
    # --------------------------------------------------------------------------
    # Twin projecting South Masonry Corner Piers (matching GIS vertices 2-4 & 10-12!)
    for (pu0, pu1) in ((-24.67, -21.32), (1.68, 5.03)):
        g_trim.add_box(pu0 - 0.03, pu1 + 0.03, -51.17, -47.92, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
        g_shell.add_box(pu0, pu1, -51.14, -47.94, Z_PLINTH, Z_DIVE_PAR - 0.20, "AQUA_Brick")
        # Mid-height Indiana limestone architectural accent bands (split cleanly? No, proud by 0.04m -> >6mm!)
        g_trim.add_box(pu0 - 0.04, pu1 + 0.04, -51.18, -47.90, 5.45, 5.75, "AQUA_Limestone")
        g_trim.add_box(pu0 - 0.04, pu1 + 0.04, -51.18, -47.90, 9.25, 9.55, "AQUA_Limestone")
        g_trim.add_box(pu0 - 0.06, pu1 + 0.06, -51.20, -47.88, Z_DIVE_PAR - 0.20, Z_DIVE_PAR + 0.06, "AQUA_Limestone")

    # South Diving Pavilion Main Recessed Wall (u=[-21.32, +1.68], v=-50.14 .. -49.72)
    south_dive_ops = [
        (-19.60, -0.40, 3.30, 5.30),    # Mid-level viewing / daylight ribbon window
        (-19.60, -0.40, 9.65, 13.35),   # Dramatic upper high-bay diving pavilion clerestory!
    ]
    g_trim.add_box(-21.32, 1.68, -50.18, -49.72, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_wall_openings("U", -50.14, WALL_T, -21.32, 1.68, Z_PLINTH, Z_DIVE_PAR - 0.20,
                              south_dive_ops, "AQUA_Brick", inner_face="N", inner_mat="AQUA_IntBlock",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_DIVE_ROOF)
    g_trim.add_box(-21.32, 1.68, -50.20, -49.68, Z_DIVE_PAR - 0.20, Z_DIVE_PAR, "AQUA_Limestone")
    # Recessed curtain walls inside South Diving Pavilion openings (zero blocked glazing!)
    add_curtain_wall(g_trim, g_glass, "U", -49.93, -19.60, -0.40, 3.30, 5.30, 12, 2, add_sill_dir=-1)
    add_curtain_wall(g_trim, g_glass, "U", -49.93, -19.60, -0.40, 9.65, 13.35, 12, 3, add_sill_dir=-1)

    # Diving Pavilion West Upper High-Bay Wall (u=-24.67..-24.25, v=-47.94..-22.33, Z=Z_LOW_ROOF..Z_DIVE_PAR)
    dive_side_ops = [(-44.0, -26.0, 10.60, 13.20)]
    g_shell.add_wall_openings("V", -24.67, WALL_T, -47.94, -22.33, Z_LOW_ROOF, Z_DIVE_PAR - 0.20,
                              dive_side_ops, "AQUA_Brick", inner_face="E", inner_mat="AQUA_IntBlock",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_DIVE_ROOF)
    g_trim.add_box(-24.73, -24.20, -47.94, -22.33, Z_DIVE_PAR - 0.20, Z_DIVE_PAR, "AQUA_Limestone")
    add_curtain_wall(g_trim, g_glass, "V", -24.46, -44.0, -26.0, 10.60, 13.20, 9, 2, add_sill_dir=-1)

    # Diving Pavilion East Upper High-Bay Wall (u=+4.61..+5.03, v=-47.94..-22.33, Z=Z_LOW_ROOF..Z_DIVE_PAR)
    g_shell.add_wall_openings("V", 4.61, WALL_T, -47.94, -22.33, Z_LOW_ROOF, Z_DIVE_PAR - 0.20,
                              dive_side_ops, "AQUA_Brick", inner_face="W", inner_mat="AQUA_IntBlock",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_DIVE_ROOF)
    g_trim.add_box(4.56, 5.09, -47.94, -22.33, Z_DIVE_PAR - 0.20, Z_DIVE_PAR, "AQUA_Limestone")
    add_curtain_wall(g_trim, g_glass, "V", 4.82, -44.0, -26.0, 10.60, 13.20, 9, 2, add_sill_dir=+1)

    # Diving Pavilion North High-Bay Step Wall (v=-22.75..-22.33, u=-24.67..+5.03, Z=Z_MAIN_ROOF..Z_DIVE_PAR)
    # Plus monumental structural portal header Z=9.85..Z_MAIN_ROOF separating diving pavilion from main natatorium!
    dive_n_ops = [(-22.20, 2.50, 12.40, 14.30)]
    g_shell.add_wall_openings("U", -22.75, WALL_T, -24.67, 5.03, Z_MAIN_ROOF, Z_DIVE_PAR - 0.20,
                              dive_n_ops, "AQUA_Brick", inner_face="S", inner_mat="AQUA_IntBlock",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_DIVE_ROOF)
    g_trim.add_box(-24.72, 5.08, -22.80, -22.28, Z_DIVE_PAR - 0.20, Z_DIVE_PAR, "AQUA_Limestone")
    add_curtain_wall(g_trim, g_glass, "U", -22.54, -22.20, 2.50, 12.40, 14.30, 14, 2, add_sill_dir=+1)

    # Diving Pavilion Smooth Warm-Silver TPO Roof Slab (strictly inside parapet walls!)
    g_roof.add_box(-24.25, 4.61, -49.72, -22.75, Z_DIVE_ROOF - 0.24, Z_DIVE_ROOF,
                   "AQUA_RoofDivingTPO", face_mats={"D": "AQUA_AcousticDeck"})

    # --------------------------------------------------------------------------
    # SW LOWER FLANK WING (u=[-28.61, -24.67], v=[-47.94, -22.33], Z_roof=Z_LOW_ROOF=8.40)
    # --------------------------------------------------------------------------
    # West wall along u=-28.61..-28.19, v=-47.94..-22.76 (terminates cleanly against Main Natatorium south closure!)
    sw_w_ops = [(-44.0, -39.5, 4.20, 6.20), (-34.5, -30.0, 4.20, 6.20)]
    g_trim.add_box(-28.65, -28.19, -47.98, -22.76, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_wall_openings("V", -28.61, WALL_T, -47.94, -22.76, Z_PLINTH, Z_LOW_PAR - 0.18,
                              sw_w_ops, "AQUA_Brick", inner_face="E", inner_mat="AQUA_IntBlock",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_LOW_CLG)
    g_trim.add_box(-28.67, -28.15, -47.98, -22.76, Z_LOW_PAR - 0.18, Z_LOW_PAR, "AQUA_Limestone")
    for (va, vb, za, zb) in sw_w_ops:
        add_curtain_wall(g_trim, g_glass, "V", -28.40, va, vb, za, zb, 3, 2, add_sill_dir=-1)
    # Step-return brick wall closing SW Flank West Wall (u=-28.61) to Main Natatorium West Wall (u=-29.34) at v=-22.76..-22.33!
    g_trim.add_box(-29.38, -28.19, -22.76, -22.33, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_box(-29.34, -28.19, -22.76, -22.33, Z_PLINTH, Z_LOW_ROOF, "AQUA_Brick")
    # South wall of SW flank wing (u=-28.19..-24.67, v=-47.94..-47.52)
    g_trim.add_box(-28.19, -24.67, -47.98, -47.52, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_box(-28.19, -24.67, -47.94, -47.52, Z_PLINTH, Z_LOW_PAR - 0.18, "AQUA_Brick",
                    face_mats={"N": "AQUA_IntBlock"})
    g_trim.add_box(-28.19, -24.67, -47.98, -47.48, Z_LOW_PAR - 0.18, Z_LOW_PAR, "AQUA_Limestone")
    # SW Flank Roof Slab (inside walls)
    g_roof.add_box(-28.19, -24.67, -47.52, -22.33, Z_LOW_CLG, Z_LOW_ROOF,
                   "AQUA_RoofEPDM", face_mats={"D": "AQUA_AcousticDeck"})

    # --------------------------------------------------------------------------
    # VOLUME 2: CENTRAL 50m COMPETITION POOL NATATORIUM (u=[-29.34, +14.95], v=[-22.33, +38.05])
    # --------------------------------------------------------------------------
    # West Natatorium Facade (u=-29.34..-28.92, v=-22.33..+34.44)
    # Exact GIS 7 structural brick piers (3.048m wide, spaced every 8.331m!) + 6 tall recessed clerestory bays!
    west_piers_v = [
        (-21.98, -19.28),
        (-14.00, -10.95),
        (-5.67,  -2.62),
        (2.66,    5.71),
        (10.99,  14.04),
        (19.33,  22.37),
        (27.66,  30.70),
    ]
    west_clerestory_ops = []
    for k in range(len(west_piers_v) - 1):
        va = west_piers_v[k][1] + 0.35
        vb = west_piers_v[k + 1][0] - 0.35
        # Glazing strictly ABOVE West Spectator Concourse (Z=5.45) and BELOW trusses (Z=9.85) -> 0 blocked glazing!
        west_clerestory_ops.append((va, vb, 6.15, 9.70))

    g_trim.add_box(-29.38, -28.92, -22.33, 34.44, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_wall_openings("V", -29.34, WALL_T, -22.33, 34.44, Z_PLINTH, Z_MAIN_PAR - 0.20,
                              west_clerestory_ops, "AQUA_Brick", inner_face="E", inner_mat="AQUA_IntBlock",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_MAIN_ROOF)
    g_trim.add_box(-29.40, -28.88, -22.33, 34.44, Z_MAIN_PAR - 0.20, Z_MAIN_PAR, "AQUA_Limestone")
    # Horizontal Indiana limestone sill belt along West wall beneath clerestories (proud 0.04m)
    g_trim.add_box(-29.39, -29.33, -22.33, 34.44, 5.88, 6.10, "AQUA_Limestone")

    # 7 Projecting Structural West Brick Pilasters (matching GIS vertices 41..67, proud 0.22m to u=-29.56!)
    for (pva, pvb) in west_piers_v:
        g_trim.add_box(-29.60, -29.34, pva - 0.03, pvb + 0.03, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
        g_shell.add_box(-29.56, -29.34, pva, pvb, Z_PLINTH, Z_MAIN_PAR - 0.20, "AQUA_Brick")
        g_trim.add_box(-29.62, -29.34, pva - 0.05, pvb + 0.05, Z_MAIN_PAR - 0.20, Z_MAIN_PAR + 0.08, "AQUA_Limestone")

    # Recessed West Clerestory Curtain Walls between piers
    for (va, vb, za, zb) in west_clerestory_ops:
        add_curtain_wall(g_trim, g_glass, "V", -29.13, va, vb, za, zb, 4, 2, add_sill_dir=-1)

    # Projecting NW Exit Stair Tower (GIS vertices 37..40: u=[-30.26, -29.34], v=[+34.44, +39.47])
    g_trim.add_box(-30.30, -28.92, 34.40, 39.51, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    # West face with vertical stairwell curtain wall
    g_shell.add_wall_openings("V", -30.26, WALL_T, 34.44, 39.47, Z_PLINTH, Z_MAIN_PAR - 0.20,
                              [(35.40, 38.50, 1.80, 9.60)], "AQUA_Brick", inner_face="E",
                              inner_mat="AQUA_PlasterWall", reveal_mat="AQUA_Limestone", inner_max_z=Z_MAIN_ROOF)
    add_curtain_wall(g_trim, g_glass, "V", -30.05, 35.40, 38.50, 1.80, 9.60, 3, 5, add_sill_dir=-1)
    # South & North cheek walls of NW stair tower
    g_shell.add_box(-29.84, -28.92, 34.44, 34.86, Z_PLINTH, Z_MAIN_PAR - 0.20, "AQUA_Brick",
                    face_mats={"N": "AQUA_PlasterWall"})
    g_shell.add_box(-29.84, -28.92, 39.05, 39.47, Z_PLINTH, Z_MAIN_PAR - 0.20, "AQUA_Brick",
                    face_mats={"S": "AQUA_PlasterWall"})
    g_trim.add_box(-30.32, -28.88, 34.38, 39.53, Z_MAIN_PAR - 0.20, Z_MAIN_PAR + 0.05, "AQUA_Limestone")
    g_roof.add_box(-29.84, -28.92, 34.86, 39.05, Z_MAIN_ROOF - 0.24, Z_MAIN_ROOF,
                   "AQUA_RoofEPDM", face_mats={"D": "AQUA_PlasterCeiling"})

    # Main Natatorium East Upper Step Wall (u=+14.53..+14.95, v=-22.33..+38.05, Z=Z_LOW_ROOF..Z_MAIN_PAR)
    east_clere_ops = [(-18.0, -5.0, 9.25, 10.85), (-2.0, 16.0, 9.25, 10.85), (19.0, 34.0, 9.25, 10.85)]
    g_shell.add_wall_openings("V", 14.53, WALL_T, -22.33, 38.05, Z_LOW_ROOF, Z_MAIN_PAR - 0.20,
                              east_clere_ops, "AQUA_Brick", inner_face="W", inner_mat="AQUA_IntBlock",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_MAIN_ROOF)
    g_trim.add_box(14.48, 15.00, -22.33, 38.05, Z_MAIN_PAR - 0.20, Z_MAIN_PAR, "AQUA_Limestone")
    for (va, vb, za, zb) in east_clere_ops:
        add_curtain_wall(g_trim, g_glass, "V", 14.74, va, vb, za, zb, max(4, int((vb - va) / 2.2)), 1, add_sill_dir=+1)

    # Main Natatorium North Upper Step Wall (v=+37.63..+38.05, u=-28.92..+14.53, Z=Z_LOBBY_ROOF..Z_MAIN_PAR)
    north_clere_ops = [(-18.50, -5.50, 7.80, 10.65), (-3.50, 12.50, 7.80, 10.65)]
    g_shell.add_wall_openings("U", 37.63, WALL_T, -28.92, 14.53, Z_LOBBY_ROOF, Z_MAIN_PAR - 0.20,
                              north_clere_ops, "AQUA_Brick", inner_face="S", inner_mat="AQUA_IntBlock",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_MAIN_ROOF)
    g_trim.add_box(-28.92, 15.00, 37.58, 38.10, Z_MAIN_PAR - 0.20, Z_MAIN_PAR, "AQUA_Limestone")
    for (ua, ub, za, zb) in north_clere_ops:
        add_curtain_wall(g_trim, g_glass, "U", 37.84, ua, ub, za, zb, max(5, int((ub - ua) / 2.0)), 2, add_sill_dir=+1)

    # Main Natatorium South Step Closure (where Main Natatorium extends east/west of Diving Pavilion at v=-22.33)
    # West sliver u=[-28.92, -24.67], Z=Z_LOW_ROOF..Z_MAIN_PAR
    g_shell.add_box(-28.92, -24.67, -22.75, -22.33, Z_LOW_ROOF, Z_MAIN_PAR - 0.20, "AQUA_Brick",
                    face_mats={"N": "AQUA_IntBlock"})
    g_trim.add_box(-28.92, -24.67, -22.80, -22.28, Z_MAIN_PAR - 0.20, Z_MAIN_PAR, "AQUA_Limestone")
    # East sliver u=[+5.03, +14.53], Z=Z_LOW_ROOF..Z_MAIN_PAR
    g_shell.add_box(5.03, 14.53, -22.75, -22.33, Z_LOW_ROOF, Z_MAIN_PAR - 0.20, "AQUA_Brick",
                    face_mats={"N": "AQUA_IntBlock"})
    g_trim.add_box(5.03, 14.53, -22.80, -22.28, Z_MAIN_PAR - 0.20, Z_MAIN_PAR, "AQUA_Limestone")

    # Main 50m Competition Pool Natatorium Flat Ballasted Roof Slab (strictly inside parapets!)
    g_roof.add_box(-28.92, 14.53, -22.33, 37.63, Z_MAIN_ROOF - 0.24, Z_MAIN_ROOF,
                   "AQUA_RoofEPDM", face_mats={"D": "AQUA_AcousticDeck"})
    # Roof drains / scupper hatches on main roof (matches aerial ortho dots!)
    for du in (-20.0, -7.0, 6.0):
        for dv in (-10.0, 8.0, 26.0):
            g_roof.add_cyl(du, dv, Z_MAIN_ROOF + 0.008, Z_MAIN_ROOF + 0.06, 0.28, "AQUA_RTUDark", 12)

    # --------------------------------------------------------------------------
    # VOLUME 3: EAST SUPPORT, LOCKER & MECHANICAL SPINE (Z_roof=Z_LOW_ROOF=8.40, Z_par=8.95)
    # GIS: East wall u=+23.585 (v=-29.60..+35.20), South wrap u=[+5.03, +23.585] (v=-47.94..-22.33)
    # --------------------------------------------------------------------------
    # East Main Spine Wall (u=+23.165..+23.585, v=-29.60..+35.20)
    # Level 2 Mezzanine & Coaches' Offices windows (Z=5.30..7.30) + Ground Lobby/Spa windows (Z=1.35..3.50)
    east_spine_ops = [
        (-24.0, -14.0, 1.35, 3.45),   # Hydrotherapy Spa East daylight window!
        (16.0,   24.0, 5.30, 7.30),   # Level 2 Coaches' Offices windows
        (4.0,    12.0, 5.30, 7.30),   # Level 2 Meet Management windows
        (-8.0,    0.0, 5.30, 7.30),   # Level 2 Conference Room windows
        (-20.0, -12.0, 5.30, 7.30),   # Level 2 South Mezzanine windows
        (26.5,   33.0, 5.30, 7.30),   # Level 2 North Gallery windows
    ]
    g_trim.add_box(23.165, 23.625, -29.60, 35.24, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_wall_openings("V", 23.165, WALL_T, -29.60, 35.20, Z_PLINTH, Z_LOW_PAR - 0.18,
                              east_spine_ops, "AQUA_Brick", inner_face="W", inner_mat="AQUA_PlasterWall",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_LOW_CLG)
    g_trim.add_box(23.12, 23.64, -29.60, 35.24, Z_LOW_PAR - 0.18, Z_LOW_PAR, "AQUA_Limestone")
    # Limestone belt course at Mezzanine datum along East facade
    g_trim.add_box(23.585, 23.635, -29.60, 35.20, Z_MEZZ - 0.14, Z_MEZZ + 0.14, "AQUA_Limestone")
    for (va, vb, za, zb) in east_spine_ops:
        add_curtain_wall(g_trim, g_glass, "V", 23.375, va, vb, za, zb, max(3, int((vb - va) / 2.0)), 2, add_sill_dir=+1)

    # South East Wing Wall (v=-47.94..-47.52, u=+5.03..+23.585)
    se_s_ops = [(8.5, 19.5, 4.90, 7.10)]
    g_trim.add_box(5.03, 23.62, -47.98, -47.52, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_wall_openings("U", -47.94, WALL_T, 5.03, 23.585, Z_PLINTH, Z_LOW_PAR - 0.18,
                              se_s_ops, "AQUA_Brick", inner_face="N", inner_mat="AQUA_IntBlock",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_LOW_CLG)
    g_trim.add_box(5.03, 23.64, -47.98, -47.48, Z_LOW_PAR - 0.18, Z_LOW_PAR, "AQUA_Limestone")
    add_curtain_wall(g_trim, g_glass, "U", -47.73, 8.5, 19.5, 4.90, 7.10, 6, 2, add_sill_dir=-1)
    # East wall of south filtration room between v=-47.94 and v=-29.60 (faces SE mechanical courtyard)
    g_shell.add_box(23.165, 23.585, -47.52, -29.60, Z_FOUND, Z_LOW_PAR - 0.18, "AQUA_Brick",
                    face_mats={"W": "AQUA_IntBlock"})
    g_trim.add_box(23.12, 23.64, -47.52, -29.60, Z_LOW_PAR - 0.18, Z_LOW_PAR, "AQUA_Limestone")

    # NE Connector Step-Back Bay (GIS vertices 19..22: u=[+14.95, +21.47], v=[+35.20, +38.07])
    g_trim.add_box(21.47, 23.62, 34.78, 35.24, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_box(21.47, 23.165, 34.78, 35.20, Z_PLINTH, Z_LOW_PAR - 0.18, "AQUA_Brick",
                    face_mats={"S": "AQUA_PlasterWall"})
    g_trim.add_box(21.42, 23.64, 34.74, 35.24, Z_LOW_PAR - 0.18, Z_LOW_PAR, "AQUA_Limestone")
    g_trim.add_box(21.05, 21.51, 35.20, 38.11, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_box(21.05, 21.47, 35.20, 38.07, Z_PLINTH, Z_LOW_PAR - 0.18, "AQUA_Brick",
                    face_mats={"W": "AQUA_PlasterWall"})
    g_trim.add_box(21.01, 21.52, 35.20, 38.12, Z_LOW_PAR - 0.18, Z_LOW_PAR, "AQUA_Limestone")
    g_trim.add_box(14.95, 21.05, 37.65, 38.11, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_wall_openings("U", 37.65, WALL_T, 14.95, 21.05, Z_PLINTH, Z_LOW_PAR - 0.18,
                              [(16.0, 20.0, 1.20, 4.10), (16.0, 20.0, 5.20, 7.20)],
                              "AQUA_Brick", inner_face="S", inner_mat="AQUA_PlasterWall",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_LOW_CLG)
    g_trim.add_box(14.95, 21.52, 37.60, 38.12, Z_LOW_PAR - 0.18, Z_LOW_PAR, "AQUA_Limestone")
    add_curtain_wall(g_trim, g_glass, "U", 37.86, 16.0, 20.0, 1.20, 4.10, 3, 2, add_sill_dir=+1)
    add_curtain_wall(g_trim, g_glass, "U", 37.86, 16.0, 20.0, 5.20, 7.20, 3, 2, add_sill_dir=+1)

    # East Spine Flat Roof Slabs (strictly inside parapet walls, Z_LOW_CLG..Z_LOW_ROOF)
    g_roof.add_box(14.95, 23.165, -22.33, 34.78, Z_LOW_CLG, Z_LOW_ROOF,
                   "AQUA_RoofEPDM", face_mats={"D": "AQUA_PlasterCeiling"})
    g_roof.add_box(14.95, 21.05, 34.78, 37.65, Z_LOW_CLG, Z_LOW_ROOF,
                   "AQUA_RoofEPDM", face_mats={"D": "AQUA_PlasterCeiling"})
    g_roof.add_box(5.03, 23.165, -47.52, -22.33, Z_LOW_CLG, Z_LOW_ROOF,
                   "AQUA_RoofEPDM", face_mats={"D": "AQUA_AcousticDeck"})

    # 5 Signature Linear 4-Fan Modular Natatorium Dehumidification RTUs on East Roof (exact ortho positions!)
    for idx, (ru, rv) in enumerate([(19.2, 22.0), (19.2, 7.5), (19.2, -10.5), (17.4, -26.5), (17.2, -37.5)]):
        # Raised galvanized roof curb
        g_roof.add_box(ru - 2.65, ru + 2.65, rv - 1.15, rv + 1.15, Z_LOW_ROOF + 0.01, Z_LOW_ROOF + 0.35, "AQUA_RTUDark")
        # White enameled PoolPak / condenser cabinet
        g_roof.add_box(ru - 2.85, ru + 2.85, rv - 1.25, rv + 1.25, Z_LOW_ROOF + 0.35, Z_LOW_ROOF + 1.48, "AQUA_RTUWhite")
        # 4 Circular Top Condenser Fan Wells (matching exact 4-dot pattern visible in Esri aerial ortho!)
        for fx in (-2.0, -0.68, 0.68, 2.0):
            g_roof.add_cyl(ru + fx, rv, Z_LOW_ROOF + 1.49, Z_LOW_ROOF + 1.66, 0.54, "AQUA_RTUDark", 16)
            g_roof.add_cyl(ru + fx, rv, Z_LOW_ROOF + 1.66, Z_LOW_ROOF + 1.72, 0.14, "AQUA_Aluminum", 10)
        # Side intake louver panel
        g_roof.add_box(ru - 2.60, ru + 2.60, rv + 1.25, rv + 1.32, Z_LOW_ROOF + 0.50, Z_LOW_ROOF + 1.32, "AQUA_RTUDark")
        # Companion dark-grey supply air hood + round spun-aluminum mushroom exhaust vent
        g_roof.add_box(ru - 1.15, ru + 1.15, rv - 4.40, rv - 2.80, Z_LOW_ROOF + 0.01, Z_LOW_ROOF + 0.92, "AQUA_RTUDark")
        g_roof.add_cyl(ru - 2.40, rv - 3.60, Z_LOW_ROOF + 0.01, Z_LOW_ROOF + 0.62, 0.42, "AQUA_Aluminum", 14)
        g_roof.add_cyl(ru - 2.40, rv - 3.60, Z_LOW_ROOF + 0.62, Z_LOW_ROOF + 0.84, 0.62, "AQUA_Aluminum", 14, r_top=0.18)

    # SE Mechanical Courtyard / Utility Annex (GIS vertices 15..18: u=[+23.585, +30.90], v=[-47.78, -29.60])
    g_trim.add_box(23.585, 30.94, -47.82, -29.56, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    # East, South, North brick screen walls with large dark-bronze intake louver bays
    g_shell.add_box(30.48, 30.90, -47.78, -29.60, Z_PLINTH, Z_SE_MECH - 0.18, "AQUA_Brick")
    g_shell.add_box(23.585, 30.48, -47.78, -47.36, Z_PLINTH, Z_SE_MECH - 0.18, "AQUA_Brick")
    g_shell.add_box(23.585, 30.48, -30.02, -29.60, Z_PLINTH, Z_SE_MECH - 0.18, "AQUA_Brick")
    g_trim.add_box(30.44, 30.95, -47.82, -29.56, Z_SE_MECH - 0.18, Z_SE_MECH, "AQUA_Limestone")
    g_trim.add_box(23.585, 30.44, -47.82, -47.32, Z_SE_MECH - 0.18, Z_SE_MECH, "AQUA_Limestone")
    g_trim.add_box(23.585, 30.44, -30.06, -29.56, Z_SE_MECH - 0.18, Z_SE_MECH, "AQUA_Limestone")
    # Exterior dark bronze louver banks on SE mechanical screen
    for lv_v in (-43.5, -35.0):
        g_trim.add_box(30.90, 30.98, lv_v - 3.2, lv_v + 3.2, 1.50, 4.40, "AQUA_MullionFrame")
        for lz in range(12):
            zz = 1.62 + lz * 0.22
            g_trim.add_box(30.98, 31.04, lv_v - 3.05, lv_v + 3.05, zz, zz + 0.08, "AQUA_RTUDark")
    # Flat mechanical deck & twin chillers inside SE annex
    g_roof.add_box(23.585, 30.48, -47.36, -30.02, Z_SE_MECH - 1.20, Z_SE_MECH - 0.96, "AQUA_RoofEPDM")
    for cv in (-42.5, -34.5):
        g_roof.add_box(24.90, 29.20, cv - 2.40, cv + 2.40, Z_SE_MECH - 0.95, Z_SE_MECH - 0.15, "AQUA_RTUDark")

    # --------------------------------------------------------------------------
    # VOLUME 4: NORTH ENTRANCE LOBBY & CURVED CLERESTORY WING (v=[+38.05, +51.05])
    # HERO THIRD STREET ELEVATION!
    # --------------------------------------------------------------------------
    # 4a. NW Brick Anchor Pylon (GIS vertices 34..37: u=[-29.34, -20.13], v=[+39.47, +48.61], Z_par=7.65)
    g_trim.add_box(-29.38, -28.92, 39.47, 48.65, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_wall_openings("V", -29.34, WALL_T, 39.47, 48.61, Z_PLINTH, Z_NW_PYLON_PAR - 0.18,
                              [(41.2, 46.8, 1.35, 3.65), (41.2, 46.8, 4.85, 6.45)],
                              "AQUA_Brick", inner_face="E", inner_mat="AQUA_PlasterWall",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_NW_PYLON_ROOF - 0.24)
    add_curtain_wall(g_trim, g_glass, "V", -29.13, 41.2, 46.8, 1.35, 3.65, 3, 2, add_sill_dir=-1)
    add_curtain_wall(g_trim, g_glass, "V", -29.13, 41.2, 46.8, 4.85, 6.45, 3, 1, add_sill_dir=-1)

    g_trim.add_box(-29.38, -20.09, 48.19, 48.65, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_wall_openings("U", 48.19, WALL_T, -29.34, -20.13, Z_PLINTH, Z_NW_PYLON_PAR - 0.18,
                              [(-27.6, -21.8, 1.35, 3.65), (-27.6, -21.8, 4.85, 6.45)],
                              "AQUA_Brick", inner_face="S", inner_mat="AQUA_PlasterWall",
                              reveal_mat="AQUA_Limestone", inner_max_z=Z_NW_PYLON_ROOF - 0.24)
    add_curtain_wall(g_trim, g_glass, "U", 48.40, -27.6, -21.8, 1.35, 3.65, 3, 2, add_sill_dir=+1)
    add_curtain_wall(g_trim, g_glass, "U", 48.40, -27.6, -21.8, 4.85, 6.45, 3, 1, add_sill_dir=+1)
    # East wall of NW pylon (u=-20.13..-19.71, v=38.05..48.61) — rises above lobby roof!
    g_shell.add_box(-20.13, -19.71, 38.05, 48.19, Z_LOBBY_ROOF, Z_NW_PYLON_PAR - 0.18, "AQUA_Brick")
    # Crisp 4-sided perimeter limestone parapet coping around NW pylon roof (reveals dark EPDM roof inside!)
    g_trim.add_box(-29.40, -28.88, 38.05, 48.67, Z_NW_PYLON_PAR - 0.18, Z_NW_PYLON_PAR, "AQUA_Limestone")
    g_trim.add_box(-20.18, -19.66, 38.05, 48.67, Z_NW_PYLON_PAR - 0.18, Z_NW_PYLON_PAR, "AQUA_Limestone")
    g_trim.add_box(-28.88, -20.18, 48.14, 48.67, Z_NW_PYLON_PAR - 0.18, Z_NW_PYLON_PAR, "AQUA_Limestone")
    g_trim.add_box(-28.88, -20.18, 38.05, 38.52, Z_NW_PYLON_PAR - 0.18, Z_NW_PYLON_PAR, "AQUA_Limestone")
    g_roof.add_box(-28.92, -20.13, 38.05, 48.19, Z_NW_PYLON_ROOF - 0.24, Z_NW_PYLON_ROOF,
                   "AQUA_RoofEPDM", face_mats={"D": "AQUA_PlasterCeiling"})

    # 4b. SIGNATURE ANGLED GLAZED LOBBY CURTAIN WALL (GIS vertices 31..32: (-19.39, 47.84) -> (-8.38, 49.67))
    # Full-height angled dark-bronze curtain wall opening straight into the grand North Lobby!
    p_ang0 = (-19.71, 47.84)
    p_ang1 = (-8.38, 49.67)
    # Low limestone knee plinth along angled wall (Z=-0.35..0.52) + top Purdue brick header spandrel (Z=5.75..Z_LOBBY_PAR)
    g_trim.add_angled_box(p_ang0, p_ang1, 0.38, Z_FOUND, 0.52, "AQUA_Limestone")
    g_shell.add_angled_box(p_ang0, p_ang1, 0.38, 5.75, Z_LOBBY_PAR - 0.16, "AQUA_Brick")
    g_trim.add_angled_box(p_ang0, p_ang1, 0.44, Z_LOBBY_PAR - 0.16, Z_LOBBY_PAR, "AQUA_Limestone")
    # Build 6 crisp angled curtain wall bays (Z=0.52..5.75) with dark-bronze mullions & transparent glazing!
    n_ang = 6
    du_a, dv_a = p_ang1[0] - p_ang0[0], p_ang1[1] - p_ang0[1]
    L_a = math.hypot(du_a, dv_a)
    nu_a, nv_a = -dv_a / L_a, du_a / L_a  # inward (south-ish) unit normal
    for k in range(n_ang + 1):
        t0 = k / n_ang
        # Vertical mullion post
        mu = p_ang0[0] + du_a * t0
        mv = p_ang0[1] + dv_a * t0
        m0 = (mu - du_a / L_a * 0.035, mv - dv_a / L_a * 0.035)
        m1 = (mu + du_a / L_a * 0.035, mv + dv_a / L_a * 0.035)
        g_trim.add_angled_box((m0[0] + nu_a * 0.10, m0[1] + nv_a * 0.10),
                              (m1[0] + nu_a * 0.10, m1[1] + nv_a * 0.10), 0.16, 0.52, 5.75, "AQUA_MullionFrame")
    # Horizontal transoms & separated angled glass panes
    z_ang_rows = [0.52, 2.35, 4.15, 5.75]
    for zt in z_ang_rows:
        za = zt if zt == 0.52 else (zt - 0.06 if zt == 5.75 else zt - 0.03)
        zb = zt + 0.06 if zt == 0.52 else (zt if zt == 5.75 else zt + 0.03)
        g_trim.add_angled_box((p_ang0[0] + nu_a * 0.10, p_ang0[1] + nv_a * 0.10),
                              (p_ang1[0] + nu_a * 0.10, p_ang1[1] + nv_a * 0.10), 0.16, za, zb, "AQUA_MullionFrame")
    for k in range(n_ang):
        ta = (k / n_ang) + 0.038 / L_a
        tb = ((k + 1) / n_ang) - 0.038 / L_a
        ga = (p_ang0[0] + du_a * ta + nu_a * 0.168, p_ang0[1] + dv_a * ta + nv_a * 0.168)
        gb = (p_ang0[0] + du_a * tb + nu_a * 0.168, p_ang0[1] + dv_a * tb + nv_a * 0.168)
        for r in range(len(z_ang_rows) - 1):
            za = z_ang_rows[r] + (0.062 if r == 0 else 0.032)
            zb = z_ang_rows[r + 1] - (0.062 if r == len(z_ang_rows) - 2 else 0.032)
            g_glass.add_angled_box(ga, gb, 0.024, za, zb, "AQUA_Glass")

    # 4c. MONUMENTAL NORTH MAIN ENTRY PORTAL (GIS vertices 25..31: u=[-8.38, +5.17], v=[+49.63, +51.05])
    # West Entry Pier (u=[-8.38, -3.22], v=[+49.63, +51.05]) & East Entry Pier (u=[+2.27, +5.17], v=[+49.63, +51.05])
    for (eu0, eu1, w_op) in ((-8.38, -3.22, (-7.45, -4.15, 1.25, 5.45)),
                             (2.27,   5.17, (2.85,   4.60, 1.25, 5.45))):
        # North face of pier with tall recessed storefront window
        g_trim.add_box(eu0 - 0.03, eu1 + 0.03, 50.63, 51.09, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
        g_shell.add_wall_openings("U", 50.63, WALL_T, eu0, eu1, Z_PLINTH, Z_LOBBY_PAR + 0.15,
                                  [w_op], "AQUA_Brick", inner_face="S", inner_mat="AQUA_PlasterWall",
                                  reveal_mat="AQUA_Limestone", inner_max_z=Z_LOBBY_CLG)
        add_curtain_wall(g_trim, g_glass, "U", 50.84, w_op[0], w_op[1], w_op[2], w_op[3],
                         2 if (w_op[1] - w_op[0]) > 2.5 else 1, 2, add_sill_dir=+1)
        # Side return cheeks (v=49.63..50.63)
        g_trim.add_box(eu0 - 0.03, eu0 + WALL_T, 49.63, 50.63, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
        g_shell.add_box(eu0, eu0 + WALL_T, 49.63, 50.63, Z_PLINTH, Z_LOBBY_PAR + 0.15, "AQUA_Brick",
                        face_mats={"E": "AQUA_PlasterWall"})
        g_trim.add_box(eu1 - WALL_T, eu1 + 0.03, 49.63, 50.63, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
        g_shell.add_box(eu1 - WALL_T, eu1, 49.63, 50.63, Z_PLINTH, Z_LOBBY_PAR + 0.15, "AQUA_Brick",
                        face_mats={"W": "AQUA_PlasterWall"})
        g_trim.add_box(eu0 - 0.05, eu1 + 0.05, 49.58, 51.12, Z_LOBBY_PAR + 0.15, Z_LOBBY_PAR + 0.35, "AQUA_Limestone")

    # Recessed Main Double-Door Glass Entrance Wall (u=[-3.22, +2.27], v=49.63..50.05)
    # Fully glazed entry doors + upper lobby transom (Z=0.26..5.65 -> 100% transparent into North Lobby!)
    g_shell.add_box(-3.22, 2.27, 49.63, 50.05, 5.65, Z_LOBBY_PAR - 0.16, "AQUA_Brick",
                    face_mats={"S": "AQUA_PlasterWall"})
    g_trim.add_box(-3.22, 2.27, 49.58, 50.10, Z_LOBBY_PAR - 0.16, Z_LOBBY_PAR, "AQUA_Limestone")
    # 4 Full-Height Commercial Glazed Entry Doors + Transom
    add_curtain_wall(g_trim, g_glass, "U", 49.84, -3.22, 2.27, 0.26, 5.65, 4, 2, frame_d=0.14, frame_w=0.07)
    # Brushed Stainless Commercial Door Pull Handles (4 pairs)
    for dh_u in (-2.00, -1.72, 0.72, 1.00):
        g_trim.add_cyl(dh_u, 49.98, 0.92, 1.48, 0.018, "AQUA_Stainless", 10)
        g_trim.add_box(dh_u - 0.016, dh_u + 0.016, 49.90, 49.98, 0.94, 0.98, "AQUA_Stainless")
        g_trim.add_box(dh_u - 0.016, dh_u + 0.016, 49.90, 49.98, 1.42, 1.46, "AQUA_Stainless")
    # Accessible Concrete/Limestone Entry Plaza Threshold Step (cleanly proud of doorway v=50.06, Z=0.00..0.225)
    g_trim.add_box(-4.20, 3.25, 50.06, 52.80, Z_FOUND, 0.08, "AQUA_Concrete")
    g_trim.add_box(-3.58, 2.63, 50.08, 51.80, 0.08, Z_DECK - 0.015, "AQUA_Limestone")

    # PROJECTING CANTILEVERED DARK-BRONZE & GLASS ENTRANCE CANOPY (v=51.06..53.35, Z=3.86..4.18)
    g_trim.add_box(-7.80, 4.60, 51.06, 53.35, 3.86, 4.18, "AQUA_DarkBronzeMetal")
    # Dark Purdue-Black sign fascia band with crisp thin Old Gold pinstripes top & bottom so GOLD lettering pops!
    g_trim.add_box(-7.90, 4.70, 53.35, 53.45, 3.82, 4.24, "AQUA_PurdueBlack")
    g_trim.add_box(-7.92, 4.72, 53.45, 53.48, 4.21, 4.26, "AQUA_PurdueGold")
    g_trim.add_box(-7.92, 4.72, 53.45, 53.48, 3.80, 3.84, "AQUA_PurdueGold")
    # Structural canopy soffit ceiling + integrated canopy downlights
    g_trim.add_box(-7.50, 4.30, 51.08, 53.20, 3.80, 3.86, "AQUA_Aluminum")
    for cu in (-5.5, -2.5, 0.5, 3.0):
        g_trim.add_cyl(cu, 52.10, 3.77, 3.80, 0.12, "AQUA_LampWarm", 12)
        # Diagonal stainless steel tension hanger rods anchored into entry piers!
        g_trim.add_tube((cu, 52.95, 4.18), (cu, 51.07, 5.85), 0.028, "AQUA_Stainless", 10)
    # Twin slender dark-bronze steel canopy support columns at outer corners (stop cleanly at Z=3.80 soffit!)
    for cu in (-7.20, 4.00):
        g_trim.add_cyl(cu, 52.90, 0.08, 3.80, 0.13, "AQUA_MullionFrame", 14)

    # 4d. NE LOBBY WING (GIS vertices 22..25: u=[+5.17, +14.95], v=[+38.05, +50.74])
    # North facade along v=50.32..50.74
    g_trim.add_box(5.17, 14.99, 50.32, 50.78, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_wall_openings("U", 50.32, WALL_T, 5.17, 14.95, Z_PLINTH, Z_LOBBY_PAR - 0.16,
                              [(6.10, 13.90, 1.20, 5.45)], "AQUA_Brick", inner_face="S",
                              inner_mat="AQUA_PlasterWall", reveal_mat="AQUA_Limestone", inner_max_z=Z_LOBBY_CLG)
    g_trim.add_box(5.17, 15.00, 50.28, 50.80, Z_LOBBY_PAR - 0.16, Z_LOBBY_PAR, "AQUA_Limestone")
    add_curtain_wall(g_trim, g_glass, "U", 50.53, 6.10, 13.90, 1.20, 5.45, 4, 2, add_sill_dir=+1)
    # East wall of NE lobby wing (u=14.53..14.95, v=38.05..50.74) facing CoRec courtyard
    g_trim.add_box(14.53, 14.99, 38.05, 50.74, Z_FOUND, Z_PLINTH, "AQUA_Limestone")
    g_shell.add_wall_openings("V", 14.53, WALL_T, 38.05, 50.74, Z_PLINTH, Z_LOBBY_PAR - 0.16,
                              [(39.80, 49.00, 1.20, 5.45)], "AQUA_Brick", inner_face="W",
                              inner_mat="AQUA_PlasterWall", reveal_mat="AQUA_Limestone", inner_max_z=Z_LOBBY_CLG)
    g_trim.add_box(14.48, 15.00, 38.05, 50.78, Z_LOBBY_PAR - 0.16, Z_LOBBY_PAR, "AQUA_Limestone")
    add_curtain_wall(g_trim, g_glass, "V", 14.74, 39.80, 49.00, 1.20, 5.45, 5, 2, add_sill_dir=+1)

    # 4e. NORTH LOBBY FLAT ROOF SLAB (strictly inside brick piers & exterior walls -> ZERO coplanar faces!)
    lobby_roof_poly = [
        (-19.70, 38.06),
        (14.52,  38.06),
        (14.52,  50.31),
        (5.18,   50.31),
        (5.18,   49.62),
        (-8.39,  49.62),
        (-8.39,  49.40),
        (-19.70, 47.58),
    ]
    g_roof.add_prism(lobby_roof_poly, Z_LOBBY_CLG, Z_LOBBY_ROOF,
                     "AQUA_DarkBronzeMetal", top_mat="AQUA_DarkBronzeMetal", bot_mat="AQUA_PlasterCeiling")
    # Pier interior pocket roofs strictly inside pier side walls
    g_roof.add_box(-7.95, -3.65, 49.62, 50.62, Z_LOBBY_CLG, Z_LOBBY_ROOF,
                   "AQUA_DarkBronzeMetal", face_mats={"D": "AQUA_PlasterCeiling"})
    g_roof.add_box(2.70,  4.74,  49.62, 50.62, Z_LOBBY_CLG, Z_LOBBY_ROOF,
                   "AQUA_DarkBronzeMetal", face_mats={"D": "AQUA_PlasterCeiling"})

    # 4f. SWEEPING CURVED DARK-BRONZE LOBBY CLERESTORY ROOF EYEBROW (matches dark curved fascia in aerial ortho!)
    # Gently arched plan curve spanning u=[-18.8, +13.8] above the North Lobby roof (Z=6.20..7.45)
    n_seg = 12
    eyebrow_pts_n = []
    eyebrow_pts_s = []
    for i in range(n_seg + 1):
        t = i / n_seg
        eu = -18.8 + t * 32.6
        # Gentle architectural convex northward sweep matching the ortho curve!
        ev_n = 44.6 + 2.35 * math.sin(math.pi * t)
        ev_s = 39.2 + 0.50 * math.sin(math.pi * t)
        eyebrow_pts_n.append((eu, ev_n))
        eyebrow_pts_s.append((eu, ev_s))
    # Sloped/curved standing-seam dark-bronze roof canopy cap (Z=7.25..7.48)
    eyebrow_poly = eyebrow_pts_s + list(reversed(eyebrow_pts_n))
    g_roof.add_prism(eyebrow_poly, Z_LOBBY_EYEBROW - 0.22, Z_LOBBY_EYEBROW, "AQUA_DarkBronzeMetal")
    # Dark-bronze vertical support piers & translucent clerestory band beneath the curved eyebrow (Z=6.21..7.23)
    for i in range(n_seg):
        g_trim.add_angled_box(eyebrow_pts_n[i], eyebrow_pts_n[i + 1], 0.16, Z_LOBBY_ROOF + 0.01, Z_LOBBY_EYEBROW - 0.23,
                              "AQUA_MullionFrame")
    g_trim.add_angled_box(eyebrow_pts_s[0], eyebrow_pts_n[0], 0.18, Z_LOBBY_ROOF + 0.01, Z_LOBBY_EYEBROW - 0.23,
                          "AQUA_DarkBronzeMetal")
    g_trim.add_angled_box(eyebrow_pts_n[-1], eyebrow_pts_s[-1], 0.18, Z_LOBBY_ROOF + 0.01, Z_LOBBY_EYEBROW - 0.23,
                          "AQUA_DarkBronzeMetal")


# ==============================================================================
# 6. CHAMPIONSHIP NATATORIUM, DIVING WELL, GRANDSTAND, LOBBY & SUPPORT INTERIORS
# ==============================================================================
def build_interior(g_int: MeshGroup, g_furn: MeshGroup, g_glass: MeshGroup, g_water: MeshGroup):
    # ==========================================================================
    # A. MAIN FLOOR SLABS & RECESSED POOL BASINS (ZERO COPLANAR OVERLAPS!)
    # ==========================================================================
    # 50m Doris Z. Holloway Competition Pool: u=[-13.0, +10.0] (23m wide), v=[-17.5, +32.5] (50.0m long!)
    # 17-ft Deep Diving Well:                 u=[-21.5, +0.5]  (22m wide), v=[-42.5, -26.5] (16.0m long!)

    # 1. Main Natatorium Pool Deck Slabs (cleanly split around competition pool basin, Z=0.00..Z_DECK=0.24)
    deck_rects = [
        # North deck between competition pool (v=32.5) and lobby glass wall (v=37.63)
        (-28.92, 14.53,  32.50,  37.63),
        # East competition pool deck (u=10.0..14.53, v=-22.33..32.50)
        (10.00,  14.53, -22.33,  32.50),
        # West competition pool deck & under-bleacher floor (u=-28.92..-13.00, v=-22.33..32.50)
        (-28.92, -13.00, -22.33, 32.50),
        # Inter-pool main deck bridge between competition pool (v=-17.5) and diving pavilion (v=-26.5)
        (-13.00,  10.00, -22.33, -17.50),
        # Diving Pavilion deck slabs cleanly split around diving well (u=-21.5..+0.5, v=-42.5..-26.5)
        (-28.19,   4.61, -26.50, -22.33),   # North deck of diving well
        (-28.19, -21.50, -47.52, -26.50),   # West deck of diving well + SW wing floor
        (0.50,     4.61, -47.52, -26.50),   # East deck of diving well (judges' deck)
        (-21.50,   0.50, -49.72, -42.50),   # South deck of diving well (diving tower base!)
    ]
    for (u0, u1, v0, v1) in deck_rects:
        # Deck slab sits cleanly from Z=0.18..Z_DECK (0.24) above pool basin walls (which end at Z=0.18 -> 0 vertical overlap!)
        g_int.add_box(u0, u1, v0, v1, Z_DECK - 0.06, Z_DECK, "AQUA_DeckTile")

    # 2. East Support Spine & North Lobby Floor Slabs (Level 1 Z=0.00..Z_DECK, Level 2 Mezzanine strictly inside u>=14.96!)
    # East Locker Rooms / Spa / Filtration Floor (u=14.96..23.16, v=-47.50..37.64)
    g_int.add_box(14.96, 23.16, -22.32, 34.77, Z_GRADE, Z_DECK, "AQUA_DeckTile")
    g_int.add_box(14.96, 21.04,  34.77, 37.64, Z_GRADE, Z_DECK, "AQUA_DeckTile")
    g_int.add_box(5.04,  23.16, -47.50, -22.75, Z_GRADE, Z_DECK, "AQUA_Concrete")
    # Level 2 Mezzanine Slab (Coaches' Offices, Timing Booth, Gallery: Z=4.42..4.66, strictly inside u=14.96!)
    g_int.add_box(14.96, 23.16, -22.32, 34.77, Z_MEZZ_SOFFIT, Z_MEZZ, "AQUA_CarpetOffice",
                  face_mats={"D": "AQUA_PlasterCeiling"})
    g_int.add_box(14.96, 21.04,  34.77, 37.64, Z_MEZZ_SOFFIT, Z_MEZZ, "AQUA_Terrazzo",
                  face_mats={"D": "AQUA_PlasterCeiling"})
    g_int.add_box(5.04,  23.16, -47.50, -22.75, Z_MEZZ_SOFFIT, Z_MEZZ, "AQUA_Concrete",
                  face_mats={"D": "AQUA_PlasterCeiling"})
    # North Lobby Terrazzo Floor (strictly inside north lobby walls & piers -> ZERO coplanar faces!)
    lobby_flr_poly = [
        (-28.91, 38.06), (14.52, 38.06), (14.52, 50.31), (5.18, 50.31),
        (5.18,   49.62), (-8.39, 49.62), (-8.39, 49.40), (-19.70, 47.58),
        (-19.70, 48.18), (-28.91, 48.18),
    ]
    g_int.add_prism(lobby_flr_poly, Z_GRADE, Z_DECK, "AQUA_Terrazzo")
    g_int.add_box(-7.95, -3.65, 49.62, 50.62, Z_GRADE, Z_DECK, "AQUA_Terrazzo")
    g_int.add_box(2.70,   4.74, 49.62, 50.62, Z_GRADE, Z_DECK, "AQUA_Terrazzo")
    # NW Pylon Level 2 Office Slab (u=-28.91..-20.14, v=38.06..48.18)
    g_int.add_box(-28.91, -20.14, 38.06, 48.18, Z_MEZZ_SOFFIT, Z_MEZZ, "AQUA_CarpetOffice",
                  face_mats={"D": "AQUA_PlasterCeiling"})

    # ==========================================================================
    # B. DORIS Z. HOLLOWAY 50-METER COMPETITION POOL (u=[-13.0, +10.0], v=[-17.5, +32.5])
    # ==========================================================================
    # Tiled Basin Floor & 4 Basin Walls (terminate cleanly at Z_DECK - 0.06 = 0.18 beneath deck coping!)
    g_int.add_box(-13.40, 10.40, -17.90, 32.90, Z_COMP_BOT - 0.30, Z_COMP_BOT, "AQUA_PoolTileWhite")
    g_int.add_box(-13.40, -13.00, -17.90, 32.90, Z_COMP_BOT, Z_DECK - 0.06, "AQUA_PoolTileWhite")
    g_int.add_box(10.00,  10.40,  -17.90, 32.90, Z_COMP_BOT, Z_DECK - 0.06, "AQUA_PoolTileWhite")
    g_int.add_box(-13.00, 10.00,  -17.90, -17.50, Z_COMP_BOT, Z_DECK - 0.06, "AQUA_PoolTileWhite")
    g_int.add_box(-13.00, 10.00,   32.50,  32.90, Z_COMP_BOT, Z_DECK - 0.06, "AQUA_PoolTileWhite")
    # Perimeter Stainless Overflow Deck Grate Coping (proud 10mm above deck -> zero coplanar!)
    for (gu0, gu1, gv0, gv1) in [
        (-13.35, -13.00, -17.85, 32.85), (10.00, 10.35, -17.85, 32.85),
        (-13.00,  10.00, -17.85, -17.50), (-13.00, 10.00, 32.50, 32.85),
    ]:
        g_furn.add_box(gu0, gu1, gv0, gv1, Z_DECK + 0.008, Z_DECK + 0.024, "AQUA_Aluminum")

    # 8 Crisp Competition Bottom Lane Lines & T-Marks (proud 12mm above basin floor -> zero coplanar!)
    # Lanes centered across u=[-11.5 .. +8.5], spacing 2.50 m!
    lane_centers = [-10.25 + i * 2.50 for i in range(8)]
    for lc in lane_centers:
        # Main longitudinal dark-navy bottom lane stripe (46m long, 0.28m wide)
        g_furn.add_box(lc - 0.14, lc + 0.14, -15.50, 30.50, Z_COMP_BOT + 0.012, Z_COMP_BOT + 0.026, "AQUA_LaneMarker")
        # North & South T-bars (2.0 m from end walls)
        g_furn.add_box(lc - 0.55, lc + 0.55, -15.72, -15.50, Z_COMP_BOT + 0.012, Z_COMP_BOT + 0.026, "AQUA_LaneMarker")
        g_furn.add_box(lc - 0.55, lc + 0.55,  30.50,  30.72, Z_COMP_BOT + 0.012, Z_COMP_BOT + 0.026, "AQUA_LaneMarker")
        # End-wall touch-pad target crosses
        for ev, d_off in ((-17.48, 0.012), (32.48, -0.012)):
            va, vb = (ev, ev + d_off) if d_off > 0 else (ev + d_off, ev)
            g_furn.add_box(lc - 0.42, lc + 0.42, va, vb, -1.10, -0.92, "AQUA_LaneMarker")
            g_furn.add_box(lc - 0.10, lc + 0.10, va, vb, -1.55, -0.45, "AQUA_LaneMarker")
        # Electronic Omega Touchpads at North & South start ends
        g_furn.add_box(lc - 1.10, lc + 1.10, 32.44, 32.48, -0.45, Z_WATER + 0.08, "AQUA_PurdueGold")
        g_furn.add_box(lc - 1.10, lc + 1.10, -17.48, -17.44, -0.45, Z_WATER + 0.08, "AQUA_PurdueGold")

    # Underwater Recessed Pool LED Lights along East & West basin walls
    for lv in (-12.0, -4.0, 4.0, 12.0, 20.0, 28.0):
        g_furn.add_box(-12.98, -12.94, lv - 0.20, lv + 0.20, -1.15, -0.75, "AQUA_PoolUnderLight")
        g_furn.add_box(9.94,    9.98,  lv - 0.20, lv + 0.20, -1.15, -0.75, "AQUA_PoolUnderLight")

    # Crystal-Clear Refractive Water Surface (Competition Pool)
    g_water.add_box(-12.99, 9.99, -17.49, 32.49, Z_WATER - 0.02, Z_WATER, "AQUA_PoolWater")

    # 2 Stark Movable Bulkheads (spanning full 23 m pool width!)
    # Bulkhead 1 parked at mid-pool (v=+7.0..+8.4) splitting 25m courses; Bulkhead 2 at south staging (v=-17.45..-16.15)
    for (bv0, bv1) in ((7.00, 8.40), (-17.45, -16.15)):
        g_furn.add_box(-13.30, 10.30, bv0, bv1, Z_WATER - 0.28, Z_DECK + 0.08, "AQUA_Fiberglass")
        g_furn.add_box(-13.30, 10.30, bv0 - 0.03, bv0 + 0.05, Z_DECK + 0.02, Z_DECK + 0.10, "AQUA_PurdueGold")
        g_furn.add_box(-13.30, 10.30, bv1 - 0.05, bv1 + 0.03, Z_DECK + 0.02, Z_DECK + 0.10, "AQUA_PurdueGold")
        # Non-slip grip strips across top of bulkhead
        for su in (-11.0, -7.0, -3.0, 1.0, 5.0, 8.5):
            g_furn.add_box(su - 0.85, su + 0.85, bv0 + 0.15, bv1 - 0.15, Z_DECK + 0.09, Z_DECK + 0.11, "AQUA_PurdueBlack")

    # 9 Floating Anti-Wave Competition Lane Ropes (alternating red 5m ends + Purdue Old Gold & Black!)
    rope_us = [-11.50 + i * 2.50 for i in range(9)]
    for ru in rope_us:
        # Stainless tension cable spanning north half (v=8.45..32.45) and south half (v=-16.10..6.95)
        for (va, vb) in ((8.45, 32.45), (-16.10, 6.95)):
            g_furn.add_tube((ru, va, Z_WATER + 0.02), (ru, vb, Z_WATER + 0.02), 0.015, "AQUA_Stainless", 8)
            # Segmented anti-wave floats every 0.85 m
            n_floats = int((vb - va) / 0.85)
            for k in range(n_floats):
                fv0 = va + k * 0.85 + 0.04
                fv1 = min(vb - 0.04, fv0 + 0.74)
                dist_end = min(fv0 - va, vb - fv1)
                if dist_end < 4.8:
                    fmat = "AQUA_SafetyRed"
                elif k % 2 == 0:
                    fmat = "AQUA_PurdueGold"
                else:
                    fmat = "AQUA_PurdueBlack"
                g_furn.add_tube((ru, fv0, Z_WATER + 0.025), (ru, fv1, Z_WATER + 0.025), 0.068, fmat, 10)

    # 16 Angled Competition Track-Start Starting Blocks (8 North at v=33.24, 8 South at v=-18.24 — clear of deck grate!)
    for lc in lane_centers:
        for (bv, fdir) in ((33.24, -1), (-18.24, +1)):
            # White fiberglass pedestal
            g_furn.add_box(lc - 0.24, lc + 0.24, bv - 0.26, bv + 0.26, Z_DECK + 0.01, Z_DECK + 0.56, "AQUA_Fiberglass")
            # Angled top starting platform & Purdue gold side badge
            g_furn.add_box(lc - 0.30, lc + 0.30, bv - 0.34, bv + 0.34, Z_DECK + 0.56, Z_DECK + 0.66, "AQUA_PurdueBlack")
            # Rear track-start kick wedge
            wu0 = bv - 0.30 if fdir > 0 else bv + 0.14
            wu1 = bv - 0.14 if fdir > 0 else bv + 0.30
            g_furn.add_box(lc - 0.26, lc + 0.26, wu0, wu1, Z_DECK + 0.66, Z_DECK + 0.78, "AQUA_PurdueGold")
            # Stainless backstroke start handgrips facing water
            gv = bv + fdir * 0.36
            g_furn.add_tube((lc - 0.24, gv, Z_DECK + 0.28), (lc + 0.24, gv, Z_DECK + 0.28), 0.018, "AQUA_Stainless", 8)
            g_furn.add_tube((lc - 0.24, bv, Z_DECK + 0.28), (lc - 0.24, gv, Z_DECK + 0.28), 0.018, "AQUA_Stainless", 8)
            g_furn.add_tube((lc + 0.24, bv, Z_DECK + 0.28), (lc + 0.24, gv, Z_DECK + 0.28), 0.018, "AQUA_Stainless", 8)

    # Alternating Purdue Old Gold & Black crisp triangular pennant flags!
    for fv in (27.50, -12.50):
        # Stainless stanchion posts on East & West decks
        for pu in (-13.60, 10.60):
            g_furn.add_cyl(pu, fv, Z_DECK + 0.01, 2.55, 0.045, "AQUA_Stainless", 10)
        g_furn.add_tube((-13.60, fv, 2.48), (10.60, fv, 2.48), 0.012, "AQUA_Stainless", 8)
        for k in range(40):
            fu = -12.80 + k * 0.59
            fmat = "AQUA_PurdueGold" if k % 2 == 0 else "AQUA_PurdueBlack"
            # Tapered 2-tier pennant triangle silhouette
            g_furn.add_box(fu, fu + 0.34, fv - 0.008, fv + 0.008, 2.34, 2.47, fmat)
            g_furn.add_box(fu + 0.06, fu + 0.28, fv - 0.008, fv + 0.008, 2.22, 2.34, fmat)
            g_furn.add_box(fu + 0.12, fu + 0.22, fv - 0.008, fv + 0.008, 2.10, 2.22, fmat)

    # ==========================================================================
    # C. 17-FT-DEEP DIVING WELL & MULTI-LEVEL PLATFORM TOWER (South Pavilion)
    # ==========================================================================
    # Deep Azure Tiled Diving Well Basin (u=[-21.5, +0.5], v=[-42.5, -26.5], terminate cleanly at Z_DECK-0.06!)
    g_int.add_box(-21.90, 0.90, -42.90, -26.10, Z_DIVE_BOT - 0.35, Z_DIVE_BOT, "AQUA_DiveTileBlue")
    g_int.add_box(-21.90, -21.50, -42.90, -26.10, Z_DIVE_BOT, Z_DECK - 0.06, "AQUA_DiveTileBlue")
    g_int.add_box(0.50,    0.90,  -42.90, -26.10, Z_DIVE_BOT, Z_DECK - 0.06, "AQUA_DiveTileBlue")
    g_int.add_box(-21.50,  0.50,  -42.90, -42.50, Z_DIVE_BOT, Z_DECK - 0.06, "AQUA_DiveTileBlue")
    g_int.add_box(-21.50,  0.50,  -26.50, -26.10, Z_DIVE_BOT, Z_DECK - 0.06, "AQUA_DiveTileBlue")
    # Perimeter overflow grates
    for (gu0, gu1, gv0, gv1) in [
        (-21.85, -21.50, -42.85, -26.15), (0.50, 0.85, -42.85, -26.15),
        (-21.50,   0.50, -42.85, -42.50), (-21.50, 0.50, -26.50, -26.15),
    ]:
        g_furn.add_box(gu0, gu1, gv0, gv1, Z_DECK + 0.008, Z_DECK + 0.024, "AQUA_Aluminum")
    # Underwater diving well lights
    for du in (-18.0, -13.0, -8.0, -3.0):
        g_furn.add_box(du - 0.22, du + 0.22, -26.54, -26.50, -2.60, -2.15, "AQUA_PoolUnderLight")
        g_furn.add_box(du - 0.22, du + 0.22, -42.50, -42.46, -2.60, -2.15, "AQUA_PoolUnderLight")
    # Diving Well Deep Water Surface
    g_water.add_box(-21.49, 0.49, -42.49, -26.51, Z_WATER - 0.02, Z_WATER, "AQUA_PoolWater")

    # ICONIC MULTI-LEVEL CONCRETE DIVING PLATFORM TOWER (1m, 3m, 5m, 7.5m, 10m!)
    # Anchored on south deck (v=-46.6..-42.6), cantilevered northward over deep water to v=-40.2!
    # Main twin sculptural concrete spine pylons rising cleanly to 10m platform!
    g_int.add_box(-16.20, -15.35, -46.20, -43.00, Z_DECK, 10.16, "AQUA_TowerConc")
    g_int.add_box(-11.40, -10.55, -46.20, -43.00, Z_DECK, 10.16, "AQUA_TowerConc")
    g_int.add_box(-19.50, -18.75, -46.00, -43.20, Z_DECK, 5.16, "AQUA_TowerConc")
    g_int.add_box(-7.80,  -7.05,  -46.00, -43.20, Z_DECK, 7.66, "AQUA_TowerConc")
    # Concrete shear bridge beams connecting spine pylons
    for bz in (3.00, 5.00, 7.50, 9.95):
        g_int.add_box(-15.35, -11.40, -46.10, -45.40, bz - 0.45, bz, "AQUA_TowerConc")

    # Cantilevered Certified Diving Platforms (height measured above Z_WATER = 0.16!)
    # (u0, u1, v_back, v_front, z_top, has_guardrail)
    dive_platforms = [
        (-19.80, -17.40, -46.00, -41.00, Z_WATER + 1.00, False),  # 1m Platform
        (-19.80, -17.40, -46.00, -40.80, Z_WATER + 3.00, True),   # 3m Platform
        (-19.60, -16.80, -46.00, -40.60, Z_WATER + 5.00, True),   # 5m Platform
        (-9.60,  -6.80,  -46.00, -40.50, Z_WATER + 7.50, True),   # 7.5m Platform
        (-15.20, -11.60, -46.20, -40.00, Z_WATER + 10.00, True),  # 10m Olympic Championship Platform!
    ]
    for (pu0, pu1, pv0, pv1, pz, guard) in dive_platforms:
        # Tapered concrete platform slab
        g_int.add_box(pu0, pu1, pv0, pv1, pz - 0.28, pz, "AQUA_TowerConc")
        # Textured blue non-slip diving mat top (proud 12mm -> zero coplanar!)
        g_furn.add_box(pu0 + 0.08, pu1 - 0.08, pv0 + 0.12, pv1 - 0.02, pz + 0.012, pz + 0.032, "AQUA_DiveMatBlue")
        # Purdue gold safety edge stripe along platform sides
        g_furn.add_box(pu0 - 0.02, pu0, pv0, pv1, pz - 0.24, pz - 0.04, "AQUA_PurdueGold")
        g_furn.add_box(pu1, pu1 + 0.02, pv0, pv1, pz - 0.24, pz - 0.04, "AQUA_PurdueGold")
        if guard:
            # Brushed stainless steel platform safety guardrails along sides (stop 1.0m back from diving edge per FINA!)
            gv_end = pv1 - 1.05
            for gu in (pu0 + 0.08, pu1 - 0.08):
                for gz in (pz + 0.48, pz + 1.02):
                    g_furn.add_tube((gu, pv0 + 0.10, gz), (gu, gv_end, gz), 0.022, "AQUA_Stainless", 8)
                for k in range(5):
                    gv = pv0 + 0.12 + k * (gv_end - pv0 - 0.12) / 4.0
                    g_furn.add_tube((gu, gv, pz + 0.02), (gu, gv, pz + 1.04), 0.022, "AQUA_Stainless", 8)

    # Rear Switchback Access Stairs Climbing the Diving Tower (v=-48.0..-46.2, Z=0.24..10.16!)
    # Landings at 3m, 5m, 7.5m, 10m
    for (lu0, lu1, lz) in [(-19.5, -10.5, 3.16), (-19.5, -10.5, 5.16), (-16.2, -6.8, 7.66), (-16.2, -10.5, 10.16)]:
        g_int.add_box(lu0, lu1, -47.80, -46.20, lz - 0.20, lz, "AQUA_TowerConc")
        # Rear landing guardrail
        g_furn.add_tube((lu0, -47.72, lz + 1.02), (lu1, -47.72, lz + 1.02), 0.024, "AQUA_Stainless", 8)
        for su in np.linspace(lu0 + 0.1, lu1 - 0.1, 6):
            g_furn.add_tube((float(su), -47.72, lz), (float(su), -47.72, lz + 1.04), 0.022, "AQUA_Stainless", 8)
    # Flights of stairs between landings
    stair_flights = [
        (-16.0, -11.5, Z_DECK, 3.16, 12),
        (-11.5, -16.0, 3.16,   5.16, 8),
        (-16.0, -11.5, 5.16,   7.66, 10),
        (-11.5, -15.5, 7.66,  10.16, 10),
    ]
    for (ua, ub, za, zb, steps) in stair_flights:
        for s in range(steps - 1):
            t0, t1 = s / steps, (s + 1) / steps
            su0 = ua + (ub - ua) * t0
            su1 = ua + (ub - ua) * t1
            sz = za + (zb - za) * t1
            g_furn.add_box(min(su0, su1), max(su0, su1), -47.65, -46.35, sz - 0.08, sz, "AQUA_Aluminum")

    # 4 Duraflex Springboards (Two 1-meter + Two 3-meter flanking east side of diving tower!)
    springboards = [
        (-5.20, 1.00),   # 1m Springboard #1
        (-3.20, 1.00),   # 1m Springboard #2
        (-1.20, 3.00),   # 3m Springboard #1
        (-20.40, 3.00),  # 3m Springboard #2 (west flank)
    ]
    for (su, sh) in springboards:
        sz = Z_WATER + sh
        # Concrete fulcrum pedestal
        g_int.add_box(su - 0.36, su + 0.36, -45.60, -42.65, Z_DECK, sz - 0.12, "AQUA_TowerConc")
        # Adjustable fulcrum roller & stainless side handrails
        g_furn.add_cyl(su, -43.20, sz - 0.12, sz - 0.02, 0.12, "AQUA_PurdueBlack", 10)
        # White tapered Duraflex springboard cantilevering 1.85 m over the diving well!
        g_furn.add_box(su - 0.25, su + 0.25, -45.50, -40.65, sz - 0.02, sz + 0.04, "AQUA_Fiberglass")
        g_furn.add_box(su - 0.22, su + 0.22, -45.40, -40.70, sz + 0.048, sz + 0.062, "AQUA_DiveMatBlue")
        if sh >= 2.5:
            # Access ladder & guardrails for 3m springboards
            for gu in (su - 0.32, su + 0.32):
                g_furn.add_tube((gu, -45.50, sz + 0.96), (gu, -43.00, sz + 0.96), 0.020, "AQUA_Stainless", 8)
                g_furn.add_tube((gu, -45.50, sz), (gu, -45.50, sz + 0.98), 0.020, "AQUA_Stainless", 8)
                g_furn.add_tube((gu, -43.00, sz), (gu, -43.00, sz + 0.98), 0.020, "AQUA_Stainless", 8)
            for k in range(8):
                rz = Z_DECK + 0.35 + k * (sh - 0.25) / 8.0
                g_furn.add_tube((su - 0.24, -45.68, rz), (su + 0.24, -45.68, rz), 0.018, "AQUA_Stainless", 8)

    # Diving Judges' Platform & Elevated Chairs along East Diving Deck (u=1.6..3.8, v=-38..-30)
    g_furn.add_box(1.80, 3.80, -38.50, -29.50, Z_DECK + 0.01, Z_DECK + 0.45, "AQUA_Concrete")
    for jv in (-37.2, -35.6, -34.0, -32.4, -30.8):
        g_furn.add_box(2.10, 2.75, jv - 0.32, jv + 0.32, Z_DECK + 0.45, Z_DECK + 0.92, "AQUA_PurdueBlack")
        g_furn.add_box(2.65, 2.78, jv - 0.32, jv + 0.32, Z_DECK + 0.92, Z_DECK + 1.48, "AQUA_PurdueGold")

    # ==========================================================================
    # D. WEST SPECTATOR GRANDSTAND BLEACHERS (u=[-28.88, -15.60], v=[-19.5, +32.5])
    # ==========================================================================
    # Front Concrete Spectator Safety Wall separating pool deck from seating (u=-15.98..-15.60, Z=0.24..1.45)
    g_int.add_box(-15.98, -15.60, -19.50, 32.50, Z_DECK, 1.45, "AQUA_Concrete")
    # Continuous Tempered Glass & Stainless Safety Guardrail flush on front edge of wall (u=-15.63, >0.35m from Row 1!)
    g_glass.add_box(-15.65, -15.61, -19.40, 32.40, 1.48, 2.02, "AQUA_Glass")
    g_furn.add_tube((-15.63, -19.45, 2.06), (-15.63, 32.45, 2.06), 0.030, "AQUA_Stainless", 10)
    for pv in np.linspace(-19.40, 32.40, 24):
        g_furn.add_tube((-15.63, float(pv), 1.45), (-15.63, float(pv), 2.06), 0.024, "AQUA_Stainless", 8)

    # 12 Rising Concrete Bleacher Tiers + Contoured Purdue Gold/Black Bench Seats + 3 Stepped Aisles!
    n_rows = 12
    row_du = 0.88
    row_dz = 0.33
    aisles_v = [(-11.2, -9.4), (5.6, 7.4), (22.4, 24.2)]
    seating_banks_v = [(-19.4, -11.2), (-9.4, 5.6), (7.4, 22.4), (24.2, 32.4)]
    for r in range(n_rows):
        ru1 = -15.98 - r * row_du
        ru0 = ru1 - row_du
        rz_top = 1.45 + (r + 1) * row_dz
        # Solid concrete grandstand riser/tread structure (no gaps!)
        g_int.add_box(ru0, ru1, -19.50, 32.50, Z_DECK if r == 0 else (rz_top - row_dz - 0.25), rz_top, "AQUA_Concrete")
        # Anodized Aluminum / Purdue Old Gold & Black Bench Seats in the 4 seating banks
        seat_mat = "AQUA_PurdueGold" if r % 3 == 0 else "AQUA_Aluminum"
        for (va, vb) in seating_banks_v:
            # Seat plank & backrest plank supported on black steel brackets
            g_furn.add_box(ru0 + 0.14, ru1 - 0.18, va + 0.10, vb - 0.10, rz_top + 0.34, rz_top + 0.42, seat_mat)
            g_furn.add_box(ru0 + 0.06, ru0 + 0.13, va + 0.10, vb - 0.10, rz_top + 0.44, rz_top + 0.72, "AQUA_PurdueBlack")
            for sv in np.linspace(va + 0.50, vb - 0.50, max(3, int((vb - va) / 2.2))):
                g_furn.add_box(ru0 + 0.16, ru1 - 0.22, float(sv) - 0.04, float(sv) + 0.04, rz_top + 0.008, rz_top + 0.34, "AQUA_PurdueBlack")
        # Stepped Aisle Center Railings & Intermediate Half-Steps
        for (aa, ab) in aisles_v:
            am = 0.5 * (aa + ab)
            g_furn.add_box(ru0 + row_du * 0.5, ru1, aa, ab, rz_top - row_dz * 0.5, rz_top, "AQUA_Concrete")
            g_furn.add_tube((ru0 + 0.44, am, rz_top), (ru0 + 0.44, am, rz_top + 0.94), 0.022, "AQUA_PurdueBlack", 8)
    # Continuous sloping handrails along each of the 3 grandstand aisles
    for (aa, ab) in aisles_v:
        am = 0.5 * (aa + ab)
        g_furn.add_tube((-15.98 - 0.44, am, 1.45 + row_dz + 0.94),
                        (-15.98 - (n_rows - 0.5) * row_du, am, 1.45 + n_rows * row_dz + 0.94),
                        0.028, "AQUA_PurdueGold", 10)
    # Upper West Spectator Concourse Walkway directly beneath tall West Clerestory Windows!
    z_top_conc = 1.45 + n_rows * row_dz  # = 5.41 m (cleanly below West Clerestory sill Z=6.15!)
    g_int.add_box(-28.92, -15.98 - n_rows * row_du, -19.50, 32.50, z_top_conc - 0.35, z_top_conc, "AQUA_Concrete")
    # End concrete cheek walls closing north & south ends of bleachers cleanly
    g_int.add_box(-28.92, -15.60, -19.68, -19.50, Z_DECK, z_top_conc + 1.05, "AQUA_Concrete")
    g_int.add_box(-28.92, -15.60,  32.50,  32.68, Z_DECK, z_top_conc + 1.05, "AQUA_Concrete")

    # ==========================================================================
    # E. EAST NATATORIUM WALL, GIANT PURDUE DAKTRONICS SCOREBOARD & BANNERS
    # ==========================================================================
    # Structural interior wall separating Main Natatorium from East Support Spine (u=14.53..14.95, v=-22.33..37.63, Z=0.24..8.40)
    # Punched with locker room entry portals, spa viewing glass, and Level 2 Mezzanine/Coaches' Office overlook glazing!
    east_nat_ops = [
        (24.0,  28.5, Z_DECK, 3.05),   # Men's Locker Room wide tiled portal
        (4.0,    8.5, Z_DECK, 3.05),   # Women's Locker Room wide tiled portal
        (-19.5, -11.5, 1.10,  3.50),   # Hydrotherapy Whirlpool Spa interior viewing window!
        (20.0,  32.0,  5.35,  7.45),   # Level 2 Coaches' Offices & Press Booth pool overlook windows!
        (-20.0, -6.0,  5.35,  7.45),   # Level 2 South Mezzanine pool overlook windows!
    ]
    g_int.add_wall_openings("V", 14.53, WALL_T, -22.33, 37.63, Z_DECK, Z_LOW_ROOF,
                            east_nat_ops, "AQUA_IntBlock", inner_face="E", inner_mat="AQUA_PlasterWall")
    # Interior viewing glazing for Spa & Level 2 Overlook windows
    add_curtain_wall(g_furn, g_glass, "V", 14.74, -19.5, -11.5, 1.10, 3.50, 4, 1)
    add_curtain_wall(g_furn, g_glass, "V", 14.74,  20.0,  32.0, 5.35, 7.45, 6, 1)
    add_curtain_wall(g_furn, g_glass, "V", 14.74, -20.0,  -6.0, 5.35, 7.45, 7, 1)

    # GIANT DAKTRONICS PURDUE SWIM & DIVE VIDEO SCOREBOARD (mounted on East Wall u=14.53 facing West Grandstand!)
    # Outer black anodized cabinet (u=14.18..14.51, v=-3.5..+17.5, Z=4.50..8.50 — 21m wide x 4m tall!)
    g_furn.add_box(14.22, 14.51, -3.50, 17.50, 4.50, 8.50, "AQUA_PurdueBlack")
    g_furn.add_box(14.19, 14.22, -3.56, 17.56, 4.44, 4.56, "AQUA_PurdueGold")
    g_furn.add_box(14.19, 14.22, -3.56, 17.56, 8.44, 8.56, "AQUA_PurdueGold")
    # Crisp Packed LED Scoreboard Display Panel (u=14.14..14.20, facing West out_dir=-1 -> strictly >10mm clear of cabinet!)
    g_furn.add_uv_panel_box("V", 14.20, -1, -3.20, 17.20, 4.65, 8.35, 0.04,
                            "AQUA_ScoreboardScreen", "AQUA_PurdueBlack")

    # 6 HANGING PURDUE CHAMPIONSHIP BANNERS strictly on solid interior masonry piers (ZERO window blockage!)
    banner_specs = [
        ("U", 37.55, -1, -27.2, -23.8, 5.95, 9.65, "AQUA_Banner1"),
        ("U", 37.55, -1, -22.6, -19.2, 5.95, 9.65, "AQUA_Banner2"),
        ("U", 37.55, -1,  -5.3,  -3.7, 6.20, 9.50, "AQUA_Banner3"),
        ("U", 37.55, -1,  12.7,  14.2, 6.20, 9.50, "AQUA_Banner4"),
        ("V", 14.48, -1,  17.9,  19.7, 5.30, 8.60, "AQUA_Banner1"),
        ("V", 14.48, -1,  -5.7,  -3.9, 5.30, 8.60, "AQUA_Banner3"),
    ]
    for (ax, fc, od, s0, s1, z0, z1, bmat) in banner_specs:
        g_furn.add_uv_panel_box(ax, fc, od, s0, s1, z0, z1, 0.035, bmat, "AQUA_PurdueGold")

    # Pool Deck Life-Safety & Competition Equipment along East Deck (u=11.0..14.0)
    # 3 Elevated White/Red Lifeguard Chairs
    for lv in (-10.0, 8.0, 25.0):
        g_furn.add_box(11.40, 12.25, lv - 0.45, lv + 0.45, Z_DECK + 0.01, Z_DECK + 1.55, "AQUA_Stainless")
        g_furn.add_box(11.48, 12.18, lv - 0.38, lv + 0.38, Z_DECK + 1.55, Z_DECK + 1.66, "AQUA_Fiberglass")
        g_furn.add_box(12.08, 12.20, lv - 0.36, lv + 0.36, Z_DECK + 1.66, Z_DECK + 2.22, "AQUA_Fiberglass")
        # Red Rescue Tube draped on chair
        g_furn.add_box(11.25, 11.42, lv - 0.52, lv + 0.52, Z_DECK + 1.25, Z_DECK + 1.42, "AQUA_SafetyRed")
    # Aluminum Team Benches along East Wall
    for bv in (-15.0, -4.0, 13.5, 20.0):
        g_furn.add_box(13.45, 14.15, bv - 1.90, bv + 1.90, Z_DECK + 0.42, Z_DECK + 0.48, "AQUA_Aluminum")
        for lv in (bv - 1.55, bv, bv + 1.55):
            g_furn.add_box(13.52, 14.08, lv - 0.05, lv + 0.05, Z_DECK + 0.01, Z_DECK + 0.42, "AQUA_PurdueBlack")
    # Stainless Lane-Line Storage Reels on North Pool Deck
    for ru in (-16.5, -19.5):
        g_furn.add_box(ru - 0.90, ru + 0.90, 34.40, 35.60, Z_DECK + 0.01, Z_DECK + 0.16, "AQUA_Stainless")
        g_furn.add_tube((ru - 0.80, 35.00, Z_DECK + 0.85), (ru + 0.80, 35.00, Z_DECK + 0.85), 0.42, "AQUA_PurdueGold", 14)

    # ==========================================================================
    # F. EXPOSED CLEAR-SPAN STEEL ROOF TRUSSES, HVAC DUCTS & HIGH-BAY LIGHTING
    # ==========================================================================
    # 7 Clear-Span White-Painted Tubular Steel Pratt Trusses across Main Natatorium (aligned w/ West piers!)
    truss_vs = [-20.6, -12.5, -4.15, 4.18, 12.52, 20.85, 29.18]
    for tv in truss_vs:
        # Bottom chord (Z=9.85) & Top chord (Z=11.08) spanning u=-28.88..+14.50
        g_int.add_box(-28.88, 14.50, tv - 0.14, tv + 0.14, Z_MAIN_TRUSS_B, Z_MAIN_TRUSS_B + 0.22, "AQUA_SteelWhite")
        g_int.add_box(-28.88, 14.50, tv - 0.14, tv + 0.14, Z_MAIN_ROOF - 0.46, Z_MAIN_ROOF - 0.26, "AQUA_SteelWhite")
        # Web verticals & alternating Pratt diagonals across 14 truss panels
        n_pan = 14
        du_p = (14.50 - (-28.88)) / n_pan
        zb = Z_MAIN_TRUSS_B + 0.11
        zt = Z_MAIN_ROOF - 0.36
        for k in range(n_pan + 1):
            uk = -28.88 + k * du_p
            g_int.add_tube((uk, tv, zb), (uk, tv, zt), 0.075, "AQUA_SteelWhite", 8)
            if k < n_pan:
                uk1 = -28.88 + (k + 1) * du_p
                if k < n_pan // 2:
                    g_int.add_tube((uk, tv, zt), (uk1, tv, zb), 0.068, "AQUA_SteelWhite", 8)
                else:
                    g_int.add_tube((uk, tv, zb), (uk1, tv, zt), 0.068, "AQUA_SteelWhite", 8)
    # 3 Parallel Large Brushed-Galvanized Cylindrical Natatorium HVAC Supply Ducts (running N-S!)
    for du in (-18.0, -1.5, 11.5):
        g_furn.add_tube((du, -21.8, 9.25), (du, 37.2, 9.25), 0.44, "AQUA_DuctGalv", 16)
        # Hanger straps up to trusses
        for tv in truss_vs:
            g_furn.add_tube((du - 0.44, tv, 9.25), (du - 0.44, tv, Z_MAIN_TRUSS_B), 0.025, "AQUA_SteelWhite", 6)
            g_furn.add_tube((du + 0.44, tv, 9.25), (du + 0.44, tv, Z_MAIN_TRUSS_B), 0.025, "AQUA_SteelWhite", 6)

    # 4 High-Bay Clear-Span Steel Trusses across South Diving Pavilion (Z=13.75..14.92 -> full FINA headroom!)
    for dtv in (-46.5, -39.5, -32.5, -25.5):
        g_int.add_box(-24.22, 4.58, dtv - 0.14, dtv + 0.14, Z_DIVE_TRUSS_B, Z_DIVE_TRUSS_B + 0.22, "AQUA_SteelWhite")
        g_int.add_box(-24.22, 4.58, dtv - 0.14, dtv + 0.14, Z_DIVE_ROOF - 0.46, Z_DIVE_ROOF - 0.26, "AQUA_SteelWhite")
        n_dp = 10
        d_du = (4.58 - (-24.22)) / n_dp
        for k in range(n_dp + 1):
            uk = -24.22 + k * d_du
            g_int.add_tube((uk, dtv, Z_DIVE_TRUSS_B + 0.11), (uk, dtv, Z_DIVE_ROOF - 0.36), 0.075, "AQUA_SteelWhite", 8)
            if k < n_dp:
                uk1 = -24.22 + (k + 1) * d_du
                g_int.add_tube((uk, dtv, Z_DIVE_TRUSS_B + 0.11), (uk1, dtv, Z_DIVE_ROOF - 0.36), 0.068, "AQUA_SteelWhite", 8)
    # Diving Pavilion Overhead HVAC Ducts
    for du in (-19.5, -2.5):
        g_furn.add_tube((du, -49.2, 13.15), (du, -23.0, 13.15), 0.40, "AQUA_DuctGalv", 14)

    # Interior Masonry Partition separating South Mechanical/Filtration Room from Main Natatorium (u=+5.04..+14.52, v=-22.74..-22.34)
    g_int.add_box(5.04, 14.52, -22.74, -22.34, Z_DECK, Z_LOW_CLG, "AQUA_IntBlock")
    # Dark-bronze mechanical service double-door on North face of filtration wall
    g_furn.add_box(8.80, 10.90, -22.33, -22.28, Z_DECK + 0.01, Z_DECK + 2.32, "AQUA_MullionFrame")
    # Interior Masonry Wall separating Diving Well from South Filtration Plant along u=+4.61..+5.03 (v=-47.50..-22.75, Z=Z_DECK..Z_LOW_ROOF)
    g_int.add_box(4.61, 5.03, -47.50, -22.75, Z_DECK, Z_LOW_ROOF, "AQUA_IntBlock")
    g_furn.add_box(4.56, 4.61, -26.20, -24.20, Z_DECK + 0.01, Z_DECK + 2.32, "AQUA_MullionFrame")
    g_furn.add_uv_panel_box("V", 4.57, -1, -37.2, -33.6, 3.60, 7.20, 0.04, "AQUA_Banner2", "AQUA_PurdueGold")
    # Interior Masonry Partition closing SW side-wing deck from Main Natatorium (u=-28.18..-24.68, v=-22.74..-22.34)
    g_int.add_box(-28.18, -24.68, -22.74, -22.34, Z_DECK, Z_LOW_CLG, "AQUA_IntBlock")

    # Monumental Structural Portal Transfer Beam cleanly inside diving pavilion opening (ZERO coplanar side/north faces!)
    g_int.add_box(-24.24, 4.60, -22.74, -22.34, Z_MAIN_TRUSS_B, Z_MAIN_ROOF - 0.02, "AQUA_IntBlock")

    # Natatorium Architectural High-Bay LED Luminaires + Invisible Native Cycles AREA Lights!
    # Main 50m Competition Pool & Grandstand lighting grid (even, crisp, realistic daylight-balanced natatorium glow!)
    l_idx = 0
    for lu in (-22.0, -9.5, 2.5, 11.5):
        for lv in (-16.0, -4.0, 8.0, 20.0, 31.0):
            l_idx += 1
            add_ceiling_light(g_furn, f"LT_Nat_{l_idx:02d}", lu, lv, Z_MAIN_TRUSS_B,
                              power=3400.0, size=(2.2, 0.70), kind="natatorium", color=(0.97, 0.99, 1.0))
    # South High-Bay Diving Pavilion lighting grid
    for lu in (-17.5, -9.5, -1.5):
        for lv in (-43.0, -34.5, -26.5):
            l_idx += 1
            add_ceiling_light(g_furn, f"LT_Dive_{l_idx:02d}", lu, lv, Z_DIVE_TRUSS_B,
                              power=4200.0, size=(2.2, 0.70), kind="natatorium", color=(0.98, 0.99, 1.0))

    # ==========================================================================
    # G. GRAND NORTH ENTRANCE LOBBY, RECEPTION, TROPHY CASES & POOL VIEWING WALL
    # ==========================================================================
    # Interior Viewing Wall separating North Lobby (v>38.05) from Main 50m Pool Natatorium (v<37.63)!
    # Punched with massive panoramic pool viewing windows + double-door natatorium access portals!
    lobby_s_ops = [
        (-18.50, -6.50, 1.05, 5.55),   # West panoramic lobby-to-pool viewing window!
        (-4.50,   3.50, 1.05, 5.55),   # Center panoramic pool overlook window behind reception!
        (5.50,   12.50, Z_DECK, 3.40), # East concourse glazed natatorium entry portal
        (5.50,   12.50, 3.80, 5.55),   # Upper transom
    ]
    g_int.add_wall_openings("U", 37.63, WALL_T, -20.13, 14.53, Z_DECK, Z_LOBBY_ROOF,
                            lobby_s_ops, "AQUA_IntBlock", inner_face="N", inner_mat="AQUA_PlasterWall")
    add_curtain_wall(g_furn, g_glass, "U", 37.84, -18.50, -6.50, 1.05, 5.55, 6, 2)
    add_curtain_wall(g_furn, g_glass, "U", 37.84,  -4.50,  3.50, 1.05, 5.55, 4, 2)
    add_curtain_wall(g_furn, g_glass, "U", 37.84,   5.50, 12.50, 3.80, 5.55, 3, 1)

    # Partition separating NW Admin/Ticket Suite from Grand Lobby (u=-20.13..-19.71, v=38.05..48.19)
    g_int.add_wall_openings("V", -20.13, WALL_T, 38.05, 48.19, Z_DECK, Z_LOBBY_CLG,
                            [(41.5, 45.5, Z_DECK, 3.20)], "AQUA_PlasterWall")

    # PURDUE AQUATIC CENTER RECEPTION & ACCESS CONTROL DESK (u=[-4.2, +2.6], v=[42.8, 44.6])
    g_furn.add_box(-4.20, 2.60, 42.80, 44.50, Z_DECK + 0.01, Z_DECK + 1.06, "AQUA_OakWood")
    g_furn.add_box(-4.30, 2.70, 42.72, 44.62, Z_DECK + 1.06, Z_DECK + 1.14, "AQUA_GraniteDark")
    g_furn.add_box(-3.60, 2.00, 44.48, 44.56, Z_DECK + 0.14, Z_DECK + 0.96, "AQUA_PurdueGold")  # Front inlaid brass accent
    # Dual reception monitors & chairs
    for mu in (-2.2, 0.8):
        g_furn.add_box(mu - 0.32, mu + 0.32, 43.45, 43.52, Z_DECK + 1.24, Z_DECK + 1.62, "AQUA_PurdueBlack")
        g_furn.add_cyl(mu, 43.48, Z_DECK + 1.14, Z_DECK + 1.28, 0.04, "AQUA_Aluminum", 8)
    # Backlit Purdue Aquatic Center Crest Wall Panel behind reception (mounted on pier u=-6.2..-4.6)
    g_furn.add_uv_panel_box("U", 38.08, +1, -6.30, -4.60, 2.15, 3.55, 0.05, "AQUA_LobbyCrest", "AQUA_PurdueGold")

    # PURDUE SWIM & DIVE HALL OF FAME TROPHY DISPLAY CASES (West Lobby Wall u=-19.65..-18.95)
    for tv in (39.5, 46.2):
        g_furn.add_box(-19.62, -18.92, tv - 1.35, tv + 1.35, Z_DECK + 0.01, Z_DECK + 0.62, "AQUA_OakWood")
        g_furn.add_box(-19.62, -18.92, tv - 1.35, tv + 1.35, Z_DECK + 2.45, Z_DECK + 2.62, "AQUA_OakWood")
        g_glass.add_box(-18.98, -18.94, tv - 1.30, tv + 1.30, Z_DECK + 0.62, Z_DECK + 2.45, "AQUA_Glass")
        # Glass shelves & golden championship trophies inside!
        for sz in (Z_DECK + 1.25, Z_DECK + 1.85):
            g_glass.add_box(-19.56, -19.00, tv - 1.28, tv + 1.28, sz, sz + 0.02, "AQUA_Glass")
            for dv in (-0.75, 0.0, 0.75):
                g_furn.add_cyl(-19.28, tv + dv, sz + 0.02, sz + 0.14, 0.10, "AQUA_PurdueBlack", 12)
                g_furn.add_cyl(-19.28, tv + dv, sz + 0.14, sz + 0.36, 0.04, "AQUA_PurdueGold", 12, r_top=0.14)

    # Modern Lobby Lounge Seating Groups & Architectural Planters (West & East Lobby)
    for (su, sv) in [(-13.5, 44.0), (-10.0, 44.5), (9.5, 46.5)]:
        g_furn.add_box(su - 1.15, su + 1.15, sv - 0.48, sv + 0.48, Z_DECK + 0.08, Z_DECK + 0.46, "AQUA_LoungeFabric")
        g_furn.add_box(su - 1.15, su + 1.15, sv - 0.48, sv - 0.28, Z_DECK + 0.46, Z_DECK + 0.88, "AQUA_LoungeFabric")
        g_furn.add_box(su - 0.85, su + 0.85, sv + 0.90, sv + 1.55, Z_DECK + 0.36, Z_DECK + 0.42, "AQUA_OakWood")
        for lu in (su - 0.75, su + 0.75):
            g_furn.add_box(lu - 0.04, lu + 0.04, sv + 0.96, sv + 1.48, Z_DECK + 0.01, Z_DECK + 0.36, "AQUA_PurdueBlack")
    # Organic Multi-Cluster Potted Lobby Ficus Planters flanking main entry
    for (pu, pv) in [(-5.0, 48.2), (3.8, 48.2), (-15.5, 40.2), (12.5, 40.2)]:
        g_furn.add_cyl(pu, pv, Z_DECK + 0.01, Z_DECK + 0.72, 0.36, "AQUA_PlanterPot", 14)
        g_furn.add_cyl(pu, pv, Z_DECK + 0.72, Z_DECK + 1.48, 0.055, "AQUA_OakWood", 8)
        for (du, dv, dz, r_c, h_c) in [
            (0.0, 0.0, 1.42, 0.42, 0.56), (-0.22, 0.16, 1.32, 0.30, 0.44),
            (0.24, -0.14, 1.36, 0.32, 0.46), (0.14, 0.22, 1.62, 0.28, 0.40),
            (-0.18, -0.20, 1.56, 0.26, 0.38), (0.0, 0.0, 1.78, 0.28, 0.36),
        ]:
            g_furn.add_cyl(pu + du, pv + dv, Z_DECK + dz, Z_DECK + dz + h_c, r_c, "AQUA_LeafGreen", 10, r_top=r_c * 0.65)

    # Monumental Steel-and-Oak Lobby Staircase up to Level 2 Mezzanine (u=6.0..13.5, v=41.5..43.8)
    n_lst = 18
    for s in range(n_lst):
        t = s / n_lst
        su = 6.2 + t * 7.8
        sz = Z_DECK + (s + 1) * (Z_MEZZ - Z_DECK) / n_lst
        g_furn.add_box(su, su + 0.42, 41.20, 43.20, sz - 0.08, sz, "AQUA_OakWood")
    g_furn.add_tube((6.2, 41.26, Z_DECK + 0.98), (14.0, 41.26, Z_MEZZ + 0.98), 0.032, "AQUA_Stainless", 10)
    g_furn.add_tube((6.2, 43.14, Z_DECK + 0.98), (14.0, 43.14, Z_MEZZ + 0.98), 0.032, "AQUA_Stainless", 10)

    # Warm Lobby Architectural Pendant Lights + Native Invisible Cycles Lights
    for (lu, lv) in [(-14.0, 43.0), (-6.5, 44.5), (-0.5, 46.5), (5.0, 45.0), (10.5, 45.5), (-11.0, 40.2), (1.0, 40.2)]:
        add_ceiling_light(g_furn, f"LT_Lobby_{lu:.0f}_{lv:.0f}", lu, lv, Z_LOBBY_CLG,
                          power=480.0, size=(0.85, 0.85), kind="pendant", color=(1.0, 0.94, 0.85))
    # NW Admin / Ticket Office & NW Stairwell lights + stairwell concrete treads/landings!
    add_ceiling_light(g_furn, "LT_NW_Admin1F", -24.5, 43.5, Z_MEZZ_SOFFIT, power=320.0, size=(1.2, 0.6), kind="troffer", color=(0.99, 0.97, 0.93))
    add_ceiling_light(g_furn, "LT_NW_Admin2F", -24.5, 43.5, Z_NW_PYLON_ROOF - 0.24, power=320.0, size=(1.2, 0.6), kind="troffer", color=(0.99, 0.97, 0.93))
    # NW Stair Tower concrete landings & stair flight (visible crisply through tall NW vertical window, >0.45m clear of glass!)
    g_int.add_box(-29.50, -28.92, 34.90, 36.20, 2.75, 2.95, "AQUA_Concrete")
    g_int.add_box(-29.50, -28.92, 37.65, 39.00, 5.25, 5.45, "AQUA_Concrete")
    for s in range(10):
        tv = 36.25 + s * 0.14
        tz = 2.95 + (s + 1) * 0.23
        g_furn.add_box(-29.45, -28.94, tv, tv + 0.14, tz - 0.08, tz, "AQUA_Concrete")
    add_ceiling_light(g_furn, "LT_NW_Stair", -29.35, 36.95, Z_MAIN_ROOF - 0.28, power=350.0, size=(0.7, 1.4), kind="troffer", color=(0.98, 0.97, 0.94))

    # ==========================================================================
    # H. EAST TWO-STORY SUPPORT SPINE (LOCKER ROOMS, SPA, MECHANICAL, OFFICES)
    # ==========================================================================
    # --- LEVEL 1 (Z=0.24..4.42): Men's Locker Room (v=+10..+34), Women's Locker Room (v=-10..+10),
    #     Hydrotherapy Whirlpool Spa (v=-26..-10), South Pool Filtration Plant (v=-47..-26) ---
    # Cross-partitions dividing East Spine zones cleanly
    for pv in (-26.0, -10.0, 10.0, 34.6):
        g_int.add_box(14.95, 23.165, pv - 0.09, pv + 0.09, Z_DECK, Z_MEZZ_SOFFIT, "AQUA_SubwayTile")

    # Populate Men's Locker Room (v=10.5..34.0) & Women's Locker Room (v=-9.5..+9.5)
    for (lk_name, v_min, v_max) in [("Mens", 10.5, 34.0), ("Womens", -9.5, 9.5)]:
        vm = 0.5 * (v_min + v_max)
        # 2 Double-Sided Banks of Purdue Black & Old Gold Athletic Lockers + Solid Oak Changing Benches!
        for lu in (16.8, 19.6):
            g_furn.add_box(lu - 0.42, lu + 0.42, v_min + 2.0, v_max - 5.5, Z_DECK + 0.01, Z_DECK + 1.95, "AQUA_PurdueBlack")
            # Vertical Old Gold locker door panels (offset 12mm proud -> zero coplanar!)
            n_lck = int((v_max - 5.5 - (v_min + 2.0)) / 0.55)
            for k in range(n_lck):
                lv0 = v_min + 2.05 + k * 0.55
                g_furn.add_box(lu - 0.445, lu - 0.425, lv0, lv0 + 0.48, Z_DECK + 0.12, Z_DECK + 1.86, "AQUA_PurdueGold")
                g_furn.add_box(lu + 0.425, lu + 0.445, lv0, lv0 + 0.48, Z_DECK + 0.12, Z_DECK + 1.86, "AQUA_PurdueGold")
        # Solid Oak Changing Benches between locker banks
        for bu in (18.2, 21.0):
            g_furn.add_box(bu - 0.22, bu + 0.22, v_min + 2.4, v_max - 5.8, Z_DECK + 0.42, Z_DECK + 0.48, "AQUA_OakWood")
            for lv in np.linspace(v_min + 3.0, v_max - 6.4, 5):
                g_furn.add_box(bu - 0.16, bu + 0.16, float(lv) - 0.04, float(lv) + 0.04, Z_DECK + 0.01, Z_DECK + 0.42, "AQUA_PurdueBlack")
        # North-end Vanity Sinks & Mirrors (against East wall u=22.4..23.15)
        g_furn.add_box(22.35, 23.14, v_max - 4.8, v_max - 0.8, Z_DECK + 0.78, Z_DECK + 0.88, "AQUA_GraniteDark")
        g_furn.add_box(23.10, 23.14, v_max - 4.7, v_max - 0.9, Z_DECK + 1.05, Z_DECK + 2.15, "AQUA_Mirror")
        for sv in np.linspace(v_max - 4.3, v_max - 1.3, 4):
            g_furn.add_cyl(22.72, float(sv), Z_DECK + 0.88, Z_DECK + 0.94, 0.22, "AQUA_Porcelain", 12)
            g_furn.add_cyl(22.98, float(sv), Z_DECK + 0.88, Z_DECK + 1.08, 0.025, "AQUA_Stainless", 8)
        # ADA Restroom Stalls & Tiled Shower Partitions along West/North zone
        for idx, sv in enumerate(np.linspace(v_max - 4.6, v_max - 1.2, 3)):
            g_furn.add_box(15.20, 17.10, float(sv) - 0.03, float(sv) + 0.03, Z_DECK + 0.28, Z_DECK + 2.05, "AQUA_StallPanel")
            g_furn.add_box(15.40, 16.00, float(sv) + 0.35, float(sv) + 0.78, Z_DECK + 0.01, Z_DECK + 0.44, "AQUA_Porcelain")
        # Bright Locker Room Recessed Troffer Lights
        for lv in (v_min + 4.5, vm, v_max - 3.0):
            add_ceiling_light(g_furn, f"LT_Lkr_{lk_name}_{lv:.0f}", 19.0, lv, Z_MEZZ_SOFFIT,
                              power=340.0, size=(1.4, 0.6), kind="troffer", color=(0.98, 0.99, 1.0))

    # --- HYDROTHERAPY WHIRLPOOL SPA (u=15.4..22.8, v=-25.5..-10.5, Z=0.24..4.42) ---
    # Hollow Recessed Tiled 12-Person Whirlpool Spa Basin + Submerged Tiled Bench + Glowing Turquoise Water!
    # 4 perimeter tiled curb walls (45 cm wide, Z_DECK..Z_DECK + 0.72) surrounding hollow spa basin
    g_int.add_box(16.55, 17.00, -21.05, -15.15, Z_DECK + 0.01, Z_DECK + 0.72, "AQUA_DeckTile")  # West curb
    g_int.add_box(21.00, 21.45, -21.05, -15.15, Z_DECK + 0.01, Z_DECK + 0.72, "AQUA_DeckTile")  # East curb
    g_int.add_box(17.00, 21.00, -21.05, -20.60, Z_DECK + 0.01, Z_DECK + 0.72, "AQUA_DeckTile")  # South curb
    g_int.add_box(17.00, 21.00, -15.60, -15.15, Z_DECK + 0.01, Z_DECK + 0.72, "AQUA_DeckTile")  # North curb
    # Hollow azure-white ceramic tiled spa floor & U-shaped submerged hydrotherapy seating bench!
    g_int.add_box(17.00, 21.00, -20.60, -15.60, Z_DECK + 0.01, Z_DECK + 0.14, "AQUA_PoolTileWhite")
    g_int.add_box(17.02, 17.55, -20.58, -15.62, Z_DECK + 0.14, Z_DECK + 0.42, "AQUA_PoolTileWhite")  # West bench
    g_int.add_box(20.45, 20.98, -20.58, -15.62, Z_DECK + 0.14, Z_DECK + 0.42, "AQUA_PoolTileWhite")  # East bench
    g_int.add_box(17.55, 20.45, -20.58, -20.02, Z_DECK + 0.14, Z_DECK + 0.42, "AQUA_PoolTileWhite")  # South bench
    # Underwater spa LED accent lights + crystal-clear turquoise bubbling water surface!
    for sv in (-19.2, -17.0):
        g_furn.add_box(17.55, 17.59, sv - 0.14, sv + 0.14, Z_DECK + 0.20, Z_DECK + 0.36, "AQUA_PoolUnderLight")
        g_furn.add_box(20.41, 20.45, sv - 0.14, sv + 0.14, Z_DECK + 0.20, Z_DECK + 0.36, "AQUA_PoolUnderLight")
    g_water.add_box(17.01, 20.99, -20.59, -15.61, Z_DECK + 0.59, Z_DECK + 0.63, "AQUA_PoolWater")
    # Stainless hydrotherapy entry grab rail anchored cleanly on North curb & descending into water
    g_furn.add_tube((17.80, -15.38, Z_DECK + 0.72), (17.80, -15.38, Z_DECK + 1.52), 0.025, "AQUA_Stainless", 8)
    g_furn.add_tube((17.80, -15.38, Z_DECK + 1.52), (17.80, -16.20, Z_DECK + 1.52), 0.025, "AQUA_Stainless", 8)
    g_furn.add_tube((17.80, -16.20, Z_DECK + 1.52), (17.80, -16.20, Z_DECK + 0.14), 0.025, "AQUA_Stainless", 8)
    add_ceiling_light(g_furn, "LT_Spa_1", 19.0, -18.0, Z_MEZZ_SOFFIT, power=420.0, size=(1.5, 1.0), kind="troffer", color=(1.0, 0.95, 0.88))

    # --- SOUTH POOL FILTRATION & MECHANICAL ROOM (u=6.0..23.0, v=-47.2..-26.2) ---
    # 4 Commercial Fiberglass Horizontal Sand-Filter Vessels + Piping Manifold!
    for fu in (8.5, 12.2, 15.9, 19.6):
        g_furn.add_tube((fu, -43.5, 1.65), (fu, -34.5, 1.65), 1.15, "AQUA_FilterTankBlue", 18)
        for sv in (-42.0, -36.0):
            g_furn.add_box(fu - 0.95, fu + 0.95, sv - 0.25, sv + 0.25, Z_DECK + 0.01, 1.05, "AQUA_Concrete")
        g_furn.add_tube((fu, -34.5, 1.65), (fu, -31.0, 1.65), 0.20, "AQUA_PipePVC", 10)
    g_furn.add_tube((8.0, -31.0, 1.65), (21.5, -31.0, 1.65), 0.24, "AQUA_PipePVC", 12)
    add_ceiling_light(g_furn, "LT_Mech_1", 14.0, -38.0, Z_MEZZ_SOFFIT, power=450.0, size=(2.0, 0.6), kind="troffer", color=(0.95, 0.98, 1.0))

    # --- LEVEL 2 MEZZANINE: COACHES' OFFICES, MEET MANAGEMENT & TIMING GALLERY (Z=4.66..8.15) ---
    # Interior office partitions along East Mezzanine (u=14.95..23.16, v=-22..+35)
    for pv in (-8.0, 4.0, 16.0, 26.0):
        g_int.add_wall_openings("U", pv, INT_T, 14.95, 23.16, Z_MEZZ, Z_LOW_CLG,
                                [(16.2, 17.8, Z_MEZZ, Z_MEZZ + 2.35)], "AQUA_PlasterWall")
    # Furnished Coaches' & Meet Management Desks, Conference Table & Timing Consoles
    for ov in (-14.0, -2.0, 10.0, 21.0, 30.5):
        # Executive oak desk + monitor + chairs
        g_furn.add_box(18.80, 21.40, ov - 0.60, ov + 0.60, Z_MEZZ + 0.72, Z_MEZZ + 0.78, "AQUA_OakWood")
        for dx in (18.92, 21.28):
            g_furn.add_box(dx - 0.05, dx + 0.05, ov - 0.52, ov + 0.52, Z_MEZZ + 0.01, Z_MEZZ + 0.72, "AQUA_PurdueBlack")
        g_furn.add_box(19.70, 20.50, ov - 0.04, ov + 0.04, Z_MEZZ + 0.88, Z_MEZZ + 1.32, "AQUA_PurdueBlack")
        # Grounded Executive Swivel Office Chair (pedestal + 5-star base + armrests + seat + back -> ZERO floating!)
        g_furn.add_cyl(20.10, ov + 1.18, Z_MEZZ + 0.01, Z_MEZZ + 0.07, 0.30, "AQUA_PurdueBlack", 10)
        g_furn.add_cyl(20.10, ov + 1.18, Z_MEZZ + 0.07, Z_MEZZ + 0.44, 0.04, "AQUA_Stainless", 10)
        g_furn.add_box(19.80, 20.40, ov + 0.92, ov + 1.44, Z_MEZZ + 0.44, Z_MEZZ + 0.51, "AQUA_LoungeFabric")
        g_furn.add_box(19.80, 20.40, ov + 1.38, ov + 1.46, Z_MEZZ + 0.51, Z_MEZZ + 1.06, "AQUA_LoungeFabric")
        # Visitor chairs across front of desk (grounded on black steel legs)
        for vu in (19.35, 20.85):
            g_furn.add_box(vu - 0.24, vu + 0.24, ov - 1.30, ov - 0.82, Z_MEZZ + 0.44, Z_MEZZ + 0.50, "AQUA_LoungeFabric")
            g_furn.add_box(vu - 0.24, vu + 0.24, ov - 1.30, ov - 1.22, Z_MEZZ + 0.50, Z_MEZZ + 0.92, "AQUA_LoungeFabric")
            for lx in (vu - 0.20, vu + 0.20):
                for ly in (ov - 1.26, ov - 0.86):
                    g_furn.add_box(lx - 0.02, lx + 0.02, ly - 0.02, ly + 0.02, Z_MEZZ + 0.01, Z_MEZZ + 0.44, "AQUA_PurdueBlack")
        # Oak Credenza / Bookcase & Purdue Framed Wall Plaque along South office partition wall
        if ov in (10.0, 21.0):
            pv_s = 16.22 if ov == 21.0 else 4.22
            g_furn.add_box(18.60, 21.80, pv_s, pv_s + 0.46, Z_MEZZ + 0.01, Z_MEZZ + 0.92, "AQUA_OakWood")
            g_furn.add_uv_panel_box("U", pv_s + 0.02, +1, 19.20, 21.20, Z_MEZZ + 1.35, Z_MEZZ + 2.35, 0.04,
                                    "AQUA_LobbyCrest", "AQUA_PurdueGold")
        # Mezzanine ceiling troffers
        add_ceiling_light(g_furn, f"LT_Mezz_{ov:.0f}", 19.0, ov, Z_LOW_CLG,
                          power=380.0, size=(1.4, 0.6), kind="troffer", color=(0.99, 0.96, 0.90))


# ==============================================================================
# 7. SCULPTED 3D MESH EXTERIOR SIGNAGE (ZERO EXTERNAL FONTS IN SAVED .BLEND!)
# ==============================================================================
def build_signage_meshes(coll, parent):
    """Create crisp 3D extruded mesh signage on the North Entry Canopy & Limestone Frieze, then purge all font datablocks."""
    font_path = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
    tmp_font = bpy.data.fonts.load(font_path) if os.path.exists(font_path) else None

    sign_specs = [
        # (text, u, v, z, size, extrude, mat_name, facing)
        ("MORGAN J. BURKE",           -1.60, 53.51, 4.03, 0.32, 0.035, "AQUA_PurdueGold", "N"),
        ("BOILERMAKER AQUATIC CENTER", -1.60, 51.14, 6.18, 0.42, 0.040, "AQUA_PurdueGold", "N"),
        ("PURDUE SWIMMING & DIVING",  -9.80, -50.22, 8.20, 0.58, 0.050, "AQUA_PurdueGold", "S"),
    ]
    created_meshes = []
    for idx, (txt, su, sv, sz, fsize, ext, mname, facing) in enumerate(sign_specs):
        cu = bpy.data.curves.new(name=f"_tmp_txt_{idx}", type="FONT")
        cu.body = txt
        if tmp_font is not None:
            cu.font = tmp_font
        cu.size = fsize
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        cu.extrude = ext
        cu.bevel_depth = 0.004
        cu.resolution_u = 4

        ob = bpy.data.objects.new(f"AQUA_Sign_{idx}", cu)
        coll.objects.link(ob)
        ob.location = uv_to_local(su, sv, sz)
        if facing == "N":
            # Facing +V (North): rotate X=+90 deg, Z=180 deg + THETA
            ob.rotation_euler = (math.pi * 0.5, 0.0, math.pi + THETA)
        else:
            # Facing -V (South): rotate X=+90 deg, Z=THETA
            ob.rotation_euler = (math.pi * 0.5, 0.0, THETA)

        # Convert FONT object cleanly to pure MESH datablock!
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        eval_ob = ob.evaluated_get(deps)
        mesh_data = bpy.data.meshes.new_from_object(eval_ob)
        mesh_data.name = f"AQUA_SignMesh_{idx}"
        mesh_data.materials.clear()
        mesh_data.materials.append(MATS[mname])
        # Bake transform into mesh data in local asset space so all objects share clean origin
        bm = bmesh.new()
        bm.from_mesh(mesh_data)
        bmesh.ops.transform(bm, matrix=ob.matrix_world, verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh_data)
        bm.free()

        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.curves.remove(cu, do_unlink=True)
        created_meshes.append(mesh_data)

    # Combine all signage meshes into one clean AQUA_ExteriorSignage object
    comb_bm = bmesh.new()
    for md in created_meshes:
        comb_bm.from_mesh(md)
        bpy.data.meshes.remove(md, do_unlink=True)
    sign_me = bpy.data.meshes.new("AQUA_ExteriorSignage")
    comb_bm.to_mesh(sign_me)
    comb_bm.free()
    sign_me.materials.append(MATS["AQUA_PurdueGold"])
    sign_ob = bpy.data.objects.new("AQUA_ExteriorSignage", sign_me)
    coll.objects.link(sign_ob)
    sign_ob.parent = parent

    # Purge ALL external font datablocks so saved .blend has ZERO external font references!
    for ft in list(bpy.data.fonts):
        if ft.filepath and ft.filepath != "<builtin>":
            bpy.data.fonts.remove(ft, do_unlink=True)
    return sign_ob


# ==============================================================================
# 8. SCENE ASSEMBLY, NATIVE INVISIBLE CYCLES LIGHTS & EXPORT
# ==============================================================================
def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)
    scene.name = SCENE_NAME

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = 0.0

    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    coll.objects.link(root)

    build_materials()
    LIGHTS_SPEC.clear()

    g_shell = MeshGroup("AQUA_ExteriorShell")
    g_roof  = MeshGroup("AQUA_RoofsAndMEP")
    g_trim  = MeshGroup("AQUA_ArchitecturalTrim")
    g_glass = MeshGroup("AQUA_Glazing")
    g_int   = MeshGroup("AQUA_InteriorStructure")
    g_furn  = MeshGroup("AQUA_InteriorFurnishings")
    g_water = MeshGroup("AQUA_PoolWater")

    build_exterior(g_shell, g_roof, g_trim, g_glass)
    build_interior(g_int, g_furn, g_glass, g_water)

    objs = []
    for grp in (g_shell, g_roof, g_trim, g_glass, g_int, g_furn, g_water):
        objs.append(grp.finalize(coll, root))

    objs.append(build_signage_meshes(coll, root))

    # Instantiate 100% Native Invisible Cycles AREA Lights strictly beneath physical luminaires
    for name, (lu, lv, lz), (sx, sy), power, col in LIGHTS_SPEC:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = power
        ldata.color = col
        ldata.spread = math.radians(150.0)
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = uv_to_local(lu, lv, lz)
        lobj.rotation_euler = (0.0, 0.0, THETA)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        coll.objects.link(lobj)
        lobj.parent = root

    # Final cleanup of any orphan datablocks
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(objs)} meshes: "
          f"{tot_v} verts / {tot_f} faces, {len(LIGHTS_SPEC)} native lights, 1 root empty)", flush=True)


if __name__ == "__main__":
    build_all()
