"""Packed Principled BSDF materials for Rank 104: Alpha Tau Omega (Maltese Manor, NRHP #02000197)."""
from __future__ import annotations

from pathlib import Path
import bpy

TEX_DIR = Path(__file__).resolve().parents[1] / "textures"


def _new_bsdf(
    name: str,
    color: tuple[float, float, float],
    roughness: float = 0.55,
    metallic: float = 0.0,
    emission: float = 0.0,
) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission > 0.0 and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def _new_tex_mat(
    name: str,
    filename: str,
    roughness: float = 0.65,
    metallic: float = 0.0,
    bump_strength: float = 0.0,
    emission: float = 0.0,
    specular: float | None = None,
    use_alpha: bool = False,
) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(TEX_DIR / filename), check_existing=True)
    img.pack()
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if use_alpha and "Alpha" in bsdf.inputs:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if specular is not None and "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if emission > 0.0 and "Emission Strength" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.018
        nt.links.new(tex.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _new_arch_glass(name: str, tint: tuple[float, float, float], transp_front: float = 0.72) -> bpy.types.Material:
    """Single-sheet architectural glazing using Geometry Backfacing for sunlit interiors & crisp exterior reflection."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (*tint, 1.0)
    glossy.inputs["Roughness"].default_value = 0.04
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    mix_ext.inputs["Fac"].default_value = 1.0 - transp_front
    nt.links.new(transp.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_ext.inputs[2])
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_bf.inputs[2])
    nt.links.new(mix_bf.outputs["Shader"], out.inputs["Surface"])
    return m


def _new_frosted_glass(name: str) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.88, 0.90, 0.91, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.44
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.52
    return m


def build_materials() -> dict[str, bpy.types.Material]:
    return {
        # Packed architectural masonry, slate, flagstone & flooring textures
        "brick_clinker": _new_tex_mat("ATO_Brick_Clinker", "ato_brick_clinker.png", roughness=0.88, bump_strength=0.20, specular=0.18),
        "limestone_ashlar": _new_tex_mat("ATO_Limestone_Ashlar", "ato_limestone_ashlar.png", roughness=0.80, bump_strength=0.16, specular=0.18),
        "flagstone_foyer": _new_tex_mat("ATO_Flagstone_Foyer", "ato_flagstone_foyer.png", roughness=0.62, bump_strength=0.14, specular=0.24),
        "slate_shingle": _new_tex_mat("ATO_Slate_Shingle", "ato_slate_shingle.png", roughness=0.92, bump_strength=0.28, specular=0.14),
        "stucco_cream": _new_tex_mat("ATO_Stucco_Cream", "ato_stucco_cream.png", roughness=0.84, bump_strength=0.10, specular=0.18),
        "oak_floor": _new_tex_mat("ATO_Oak_Floor", "ato_oak_floor.png", roughness=0.38, bump_strength=0.05),
        "subway_tile": _new_tex_mat("ATO_Subway_Tile", "ato_subway_tile.png", roughness=0.26, bump_strength=0.06),
        "tex_persian_rug": _new_tex_mat("ATO_Persian_Rug", "ato_rug_persian.png", roughness=0.90),
        # Packed ATO Maltese Manor signage, crests, plaques & artwork
        "tex_maltese_crest": _new_tex_mat("ATO_Maltese_Crest", "ato_maltese_crest.png", roughness=0.30, emission=0.45, use_alpha=True),
        "tex_tower_plaque": _new_tex_mat("ATO_Tower_Plaque", "ato_tower_plaque.png", roughness=0.70, bump_strength=0.06),
        "tex_fireplace_motto": _new_tex_mat("ATO_Fireplace_Motto", "ato_fireplace_motto.png", roughness=0.42, metallic=0.35),
        "tex_heritage_wall": _new_tex_mat("ATO_Heritage_Wall", "ato_heritage_wall.png", roughness=0.36, emission=0.12),
        "tex_composite": _new_tex_mat("ATO_Composite_Board", "ato_composite_board.png", roughness=0.38),
        "tex_chapter_banner": _new_tex_mat("ATO_Chapter_Banner", "ato_chapter_banner.png", roughness=0.68, emission=0.08),
        "tex_study_board": _new_tex_mat("ATO_Study_Board", "ato_study_board.png", roughness=0.26, emission=0.14),
        "tex_art_purdue": _new_tex_mat("ATO_Art_Purdue", "ato_art_purdue.png", roughness=0.42),
        # Exterior Collegiate Gothic trim, limestone, crisp white muntins, roofs, metals & site
        "limestone_trim": _new_bsdf("ATO_Limestone_Trim", (0.66, 0.62, 0.54), roughness=0.78),
        "window_white": _new_bsdf("ATO_Window_White", (0.90, 0.90, 0.88), roughness=0.48),
        "timber_espresso": _new_bsdf("ATO_Timber_Espresso", (0.055, 0.034, 0.022), roughness=0.64),
        "roof_flat_dark": _new_bsdf("ATO_Roof_Flat_Dark", (0.08, 0.082, 0.088), roughness=0.92),
        "copper_aged": _new_bsdf("ATO_Copper_Aged", (0.14, 0.11, 0.085), roughness=0.44, metallic=0.75),
        "concrete_walk": _new_bsdf("ATO_Concrete_Walk", (0.56, 0.55, 0.52), roughness=0.86),
        "asphalt_lot": _new_bsdf("ATO_Asphalt_Lot", (0.17, 0.17, 0.18), roughness=0.90),
        "paint_white": _new_bsdf("ATO_Paint_White", (0.88, 0.88, 0.86), roughness=0.64),
        "iron_black": _new_bsdf("ATO_Iron_Black", (0.055, 0.055, 0.06), roughness=0.38, metallic=0.82),
        "ato_azure": _new_bsdf("ATO_Azure_Blue", (0.045, 0.16, 0.38), roughness=0.58),
        "ato_gold": _new_bsdf("ATO_Old_Gold", (0.76, 0.56, 0.12), roughness=0.32, metallic=0.58),
        "door_mahogany": _new_bsdf("ATO_Door_Mahogany", (0.045, 0.014, 0.008), roughness=0.30),
        "stainless_brushed": _new_bsdf("ATO_Stainless", (0.72, 0.74, 0.76), roughness=0.26, metallic=0.88),
        "stainless_satin": _new_bsdf("ATO_Stainless_Satin", (0.48, 0.51, 0.54), roughness=0.28, metallic=0.90),
        "chrome_metal": _new_bsdf("ATO_Chrome", (0.86, 0.88, 0.90), roughness=0.14, metallic=0.96),
        "brass_metal": _new_bsdf("ATO_Brass", (0.72, 0.54, 0.20), roughness=0.26, metallic=0.88),
        "glass_arch": _new_arch_glass("ATO_Glass_Arch", (0.24, 0.30, 0.36), transp_front=0.72),
        "glass_frosted": _new_frosted_glass("ATO_Glass_Frosted"),
        "lawn_grass": _new_bsdf("ATO_Lawn_Grass", (0.13, 0.26, 0.09), roughness=0.92),
        "bark_brown": _new_bsdf("ATO_Bark_Brown", (0.18, 0.13, 0.09), roughness=0.90),
        "leaf_dark": _new_bsdf("ATO_Leaf_Dark", (0.06, 0.18, 0.05), roughness=0.72),
        "leaf_mid": _new_bsdf("ATO_Leaf_Mid", (0.10, 0.25, 0.07), roughness=0.68),
        "leaf_light": _new_bsdf("ATO_Leaf_Light", (0.15, 0.31, 0.09), roughness=0.66),
        "leaf_box": _new_bsdf("ATO_Leaf_Boxwood", (0.08, 0.21, 0.06), roughness=0.70),
        # Interior plaster, oak/walnut millwork & furnishings
        "plaster_warm": _new_bsdf("ATO_Plaster_Warm", (0.82, 0.78, 0.72), roughness=0.76),
        "ceiling_white": _new_bsdf("ATO_Ceiling_White", (0.89, 0.88, 0.85), roughness=0.80),
        "walnut_dark": _new_bsdf("ATO_Walnut_Dark", (0.10, 0.056, 0.028), roughness=0.38),
        "oak_warm": _new_bsdf("ATO_Oak_Warm", (0.36, 0.23, 0.115), roughness=0.44),
        "quartz_counter": _new_bsdf("ATO_Quartz", (0.84, 0.83, 0.79), roughness=0.22),
        "felt_green": _new_bsdf("ATO_Felt_Green", (0.05, 0.28, 0.12), roughness=0.88),
        "leather_cognac": _new_bsdf("ATO_Leather_Cognac", (0.28, 0.12, 0.05), roughness=0.44),
        "leather_dark": _new_bsdf("ATO_Leather_Dark", (0.09, 0.08, 0.075), roughness=0.42),
        "fabric_navy": _new_bsdf("ATO_Fabric_Navy", (0.07, 0.12, 0.24), roughness=0.84),
        "bed_white": _new_bsdf("ATO_Bed_White", (0.90, 0.89, 0.86), roughness=0.84),
        "fire_glow": _new_bsdf("ATO_Fire_Glow", (1.0, 0.45, 0.08), roughness=0.4, emission=6.5),
        "lamp_shade": _new_bsdf("ATO_Lamp_Shade", (0.98, 0.94, 0.84), roughness=0.45, emission=2.4),
        "porcelain_white": _new_bsdf("ATO_Porcelain", (0.94, 0.94, 0.92), roughness=0.14),
        "mirror_glass": _new_bsdf("ATO_Mirror", (0.88, 0.90, 0.92), roughness=0.03, metallic=0.98),
        "charcoal_metal": _new_bsdf("ATO_Charcoal_Metal", (0.09, 0.09, 0.10), roughness=0.40, metallic=0.35),
        "book_burgundy": _new_bsdf("ATO_Book_Burgundy", (0.42, 0.11, 0.14), roughness=0.72),
        "book_navy": _new_bsdf("ATO_Book_Navy", (0.11, 0.19, 0.36), roughness=0.72),
        "book_green": _new_bsdf("ATO_Book_Green", (0.11, 0.30, 0.18), roughness=0.72),
        "book_tan": _new_bsdf("ATO_Book_Tan", (0.64, 0.52, 0.34), roughness=0.72),
        # r03: 2023-24 Revive 314 addition + site (GSV 2024+, Evergreen listing photos)
        "brick_revive": _new_tex_mat("ATO_Brick_Revive", "ato_brick_revive.png", roughness=0.86, bump_strength=0.18, specular=0.2),
        "lvp_grey": _new_tex_mat("ATO_LVP_Grey", "ato_lvp_grey.png", roughness=0.34, bump_strength=0.04),
        "carpet_tile": _new_tex_mat("ATO_Carpet_Tile", "ato_carpet_tile.png", roughness=0.95, bump_strength=0.06),
        "concrete_pad": _new_tex_mat("ATO_Concrete_Pad", "ato_concrete_pad.png", roughness=0.88, bump_strength=0.05),
        "glass_revive": _new_arch_glass("ATO_Glass_Revive", (0.20, 0.27, 0.27), transp_front=0.66),
        "alum_white": _new_bsdf("ATO_Alum_White", (0.86, 0.86, 0.84), roughness=0.36, metallic=0.25),
        "blind_white": _new_bsdf("ATO_Blind_White", (0.80, 0.80, 0.77), roughness=0.70),
        "alum_dark": _new_bsdf("ATO_Alum_Dark", (0.06, 0.065, 0.07), roughness=0.40, metallic=0.6),
        "galvanized": _new_bsdf("ATO_Galvanized", (0.52, 0.54, 0.55), roughness=0.42, metallic=0.85),
        "transformer_green": _new_bsdf("ATO_Transformer_Green", (0.07, 0.15, 0.08), roughness=0.55),
        "paint_blue": _new_bsdf("ATO_Paint_ADA_Blue", (0.02, 0.12, 0.42), roughness=0.6),
        "paint_line_white": _new_bsdf("ATO_Paint_Line_White", (0.85, 0.85, 0.82), roughness=0.7),
        "gravel": _new_bsdf("ATO_Gravel", (0.42, 0.38, 0.33), roughness=0.95),
        "mulch": _new_bsdf("ATO_Mulch", (0.14, 0.08, 0.05), roughness=0.95),
        "rubber_black": _new_bsdf("ATO_Rubber_Black", (0.03, 0.03, 0.03), roughness=0.8),
        "sign_red": _new_bsdf("ATO_Sign_Red", (0.45, 0.03, 0.03), roughness=0.5),
        # r03 interiors: Revive apartment finishes + historic dark oak
        "oak_dark": _new_bsdf("ATO_Oak_Dark", (0.075, 0.042, 0.022), roughness=0.42),
        "cab_espresso": _new_bsdf("ATO_Cabinet_Espresso", (0.045, 0.030, 0.022), roughness=0.40),
        "door_white": _new_bsdf("ATO_Door_White_Paint", (0.86, 0.86, 0.84), roughness=0.42),
        "paint_grey": _new_bsdf("ATO_Paint_Agreeable_Grey", (0.66, 0.64, 0.60), roughness=0.75),
        "fabric_grey": _new_bsdf("ATO_Fabric_Grey", (0.30, 0.30, 0.31), roughness=0.9),
        "fabric_mustard": _new_bsdf("ATO_Fabric_Mustard", (0.62, 0.42, 0.06), roughness=0.85),
        "fabric_oxblood": _new_bsdf("ATO_Fabric_Oxblood", (0.22, 0.05, 0.04), roughness=0.8),
        "mesh_black": _new_bsdf("ATO_Mesh_Black", (0.025, 0.025, 0.028), roughness=0.7),
        "table_white": _new_bsdf("ATO_Table_White", (0.88, 0.88, 0.86), roughness=0.3),
        "walnut_furn": _new_bsdf("ATO_Walnut_Furniture", (0.20, 0.11, 0.06), roughness=0.45),
        "ceramic_floor": _new_bsdf("ATO_Ceramic_Floor_Grey", (0.40, 0.40, 0.40), roughness=0.4),
        "vinyl_safety": _new_bsdf("ATO_Safety_Vinyl", (0.36, 0.35, 0.33), roughness=0.6),
        "concrete_floor": _new_bsdf("ATO_Sealed_Concrete", (0.46, 0.45, 0.43), roughness=0.5),
        "laptop_screen": _new_bsdf("ATO_Laptop_Screen", (0.72, 0.84, 0.96), roughness=0.18, emission=1.15),
    }
