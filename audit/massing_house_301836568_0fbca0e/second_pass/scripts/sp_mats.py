"""Packed Principled BSDF materials for Rank 86: Sigma Pi Tudor Revival Chapter House."""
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
    transp.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1.0)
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
    bsdf.inputs["Base Color"].default_value = (0.86, 0.89, 0.90, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.42
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.55
    return m


def build_materials() -> dict[str, bpy.types.Material]:
    return {
        # Packed architectural masonry, timber, stucco & flooring textures
        "brick_clinker": _new_tex_mat("SP_Brick_Clinker", "sp_brick_clinker.png", roughness=0.86, bump_strength=0.18, specular=0.22),
        "fieldstone": _new_tex_mat("SP_Fieldstone", "sp_fieldstone.png", roughness=0.88, bump_strength=0.26, specular=0.18),
        "stucco_cream": _new_tex_mat("SP_Stucco_Cream", "sp_stucco.png", roughness=0.84, bump_strength=0.10, specular=0.18),
        "shingle_roof": _new_tex_mat("SP_Shingle_Roof", "sp_shingle.png", roughness=0.93, bump_strength=0.28, specular=0.14),
        "oak_floor": _new_tex_mat("SP_Oak_Floor", "sp_oak_floor.png", roughness=0.38, bump_strength=0.05),
        "herringbone": _new_tex_mat("SP_Herringbone", "sp_herringbone.png", roughness=0.34, bump_strength=0.04),
        "subway_tile": _new_tex_mat("SP_Subway_Tile", "sp_subway_tile.png", roughness=0.26, bump_strength=0.06),
        # Packed fraternity insignia, signage, banners & artwork
        "tex_monument": _new_tex_mat("SP_Monument_Plaque", "sp_monument_sign.png", roughness=0.72, bump_strength=0.08),
        "tex_greek_badge": _new_tex_mat("SP_Greek_Badge", "sp_greek_badge.png", roughness=0.28, emission=0.85, use_alpha=True),
        "tex_crest_shield": _new_tex_mat("SP_Crest_Shield", "sp_crest_shield.png", roughness=0.40),
        "tex_bench_letters": _new_tex_mat("SP_Bench_Letters", "sp_bench_letters.png", roughness=0.52),
        "tex_heritage_wall": _new_tex_mat("SP_Heritage_Wall", "sp_heritage_wall.png", roughness=0.36, emission=0.12),
        "tex_composite": _new_tex_mat("SP_Composite_Board", "sp_composite_board.png", roughness=0.38),
        "tex_chapter_banner": _new_tex_mat("SP_Chapter_Banner", "sp_chapter_banner.png", roughness=0.68, emission=0.08),
        "tex_study_board": _new_tex_mat("SP_Study_Board", "sp_study_board.png", roughness=0.26, emission=0.14),
        "tex_art_purdue": _new_tex_mat("SP_Art_Purdue", "sp_art_purdue.png", roughness=0.42),
        "tex_us_flag": _new_tex_mat("SP_US_Flag", "sp_us_flag.png", roughness=0.72),
        "tex_persian_rug": _new_tex_mat("SP_Persian_Rug", "sp_rug_persian.png", roughness=0.90),
        # Exterior Tudor trims, roofs, metals, site & glazing
        "timber_espresso": _new_bsdf("SP_Timber_Espresso", (0.052, 0.032, 0.022), roughness=0.64),
        "roof_flat_dark": _new_bsdf("SP_Roof_Flat_Dark", (0.075, 0.078, 0.082), roughness=0.92),
        "limestone_cap": _new_bsdf("SP_Limestone_Cap", (0.58, 0.56, 0.51), roughness=0.76),
        "concrete_walk": _new_bsdf("SP_Concrete_Walk", (0.50, 0.49, 0.46), roughness=0.86),
        "asphalt_lot": _new_bsdf("SP_Asphalt_Lot", (0.16, 0.16, 0.17), roughness=0.90),
        "paint_white": _new_bsdf("SP_Paint_White", (0.88, 0.88, 0.86), roughness=0.64),
        "sand_court": _new_bsdf("SP_Sand_Court", (0.62, 0.50, 0.34), roughness=0.95),
        "iron_black": _new_bsdf("SP_Iron_Black", (0.06, 0.06, 0.065), roughness=0.38, metallic=0.80),
        "sigma_purple": _new_bsdf("SP_Sigma_Purple", (0.20, 0.08, 0.38), roughness=0.52),
        "sigma_gold": _new_bsdf("SP_Sigma_Gold", (0.76, 0.56, 0.12), roughness=0.32, metallic=0.55),
        "door_crimson": _new_bsdf("SP_Door_Crimson", (0.24, 0.035, 0.035), roughness=0.40),
        "stainless_brushed": _new_bsdf("SP_Stainless", (0.72, 0.74, 0.76), roughness=0.26, metallic=0.88),
        "stainless_satin": _new_bsdf("SP_Stainless_Satin", (0.48, 0.51, 0.54), roughness=0.28, metallic=0.90),
        "chrome_metal": _new_bsdf("SP_Chrome", (0.86, 0.88, 0.90), roughness=0.14, metallic=0.96),
        "brass_metal": _new_bsdf("SP_Brass", (0.72, 0.54, 0.20), roughness=0.26, metallic=0.88),
        "glass_arch": _new_arch_glass("SP_Glass_Arch", (0.24, 0.30, 0.34), transp_front=0.72),
        "glass_solarium": _new_arch_glass("SP_Glass_Solarium", (0.36, 0.44, 0.48), transp_front=0.78),
        "glass_frosted": _new_frosted_glass("SP_Glass_Frosted"),
        "lawn_grass": _new_bsdf("SP_Lawn_Grass", (0.13, 0.26, 0.09), roughness=0.92),
        "mulch_dark": _new_bsdf("SP_Mulch_Dark", (0.11, 0.075, 0.05), roughness=0.94),
        "bark_brown": _new_bsdf("SP_Bark_Brown", (0.18, 0.13, 0.09), roughness=0.90),
        "leaf_dark": _new_bsdf("SP_Leaf_Dark", (0.06, 0.18, 0.05), roughness=0.72),
        "leaf_mid": _new_bsdf("SP_Leaf_Mid", (0.10, 0.25, 0.07), roughness=0.68),
        "leaf_light": _new_bsdf("SP_Leaf_Light", (0.15, 0.31, 0.09), roughness=0.66),
        "leaf_box": _new_bsdf("SP_Leaf_Boxwood", (0.08, 0.21, 0.06), roughness=0.70),
        # Interior finishes, oak millwork & furnishings
        "plaster_warm": _new_bsdf("SP_Plaster_Warm", (0.82, 0.78, 0.71), roughness=0.76),
        "plaster_sage": _new_bsdf("SP_Plaster_Sage", (0.64, 0.68, 0.63), roughness=0.74),
        "ceiling_white": _new_bsdf("SP_Ceiling_White", (0.88, 0.87, 0.84), roughness=0.80),
        "walnut_dark": _new_bsdf("SP_Walnut_Dark", (0.11, 0.062, 0.032), roughness=0.38),
        "oak_warm": _new_bsdf("SP_Oak_Warm", (0.38, 0.24, 0.12), roughness=0.44),
        "quartz_counter": _new_bsdf("SP_Quartz", (0.84, 0.83, 0.79), roughness=0.22),
        "felt_green": _new_bsdf("SP_Felt_Green", (0.05, 0.28, 0.12), roughness=0.88),
        "leather_cognac": _new_bsdf("SP_Leather_Cognac", (0.30, 0.13, 0.055), roughness=0.44),
        "leather_dark": _new_bsdf("SP_Leather_Dark", (0.09, 0.08, 0.075), roughness=0.42),
        "fabric_navy": _new_bsdf("SP_Fabric_Navy", (0.08, 0.13, 0.24), roughness=0.84),
        "bed_white": _new_bsdf("SP_Bed_White", (0.90, 0.89, 0.86), roughness=0.84),
        "fire_glow": _new_bsdf("SP_Fire_Glow", (1.0, 0.45, 0.08), roughness=0.4, emission=6.5),
        "lamp_shade": _new_bsdf("SP_Lamp_Shade", (0.98, 0.94, 0.84), roughness=0.45, emission=2.4),
        "porcelain_white": _new_bsdf("SP_Porcelain", (0.94, 0.94, 0.92), roughness=0.14),
        "mirror_glass": _new_bsdf("SP_Mirror", (0.88, 0.90, 0.92), roughness=0.03, metallic=0.98),
        "charcoal_metal": _new_bsdf("SP_Charcoal_Metal", (0.09, 0.09, 0.10), roughness=0.40, metallic=0.35),
        "book_burgundy": _new_bsdf("SP_Book_Burgundy", (0.42, 0.11, 0.14), roughness=0.72),
        "book_navy": _new_bsdf("SP_Book_Navy", (0.11, 0.19, 0.36), roughness=0.72),
        "book_green": _new_bsdf("SP_Book_Green", (0.11, 0.30, 0.18), roughness=0.72),
        "book_tan": _new_bsdf("SP_Book_Tan", (0.64, 0.52, 0.34), roughness=0.72),
        "laptop_screen": _new_bsdf("SP_Laptop_Screen", (0.72, 0.84, 0.96), roughness=0.18, emission=1.15),
    }
