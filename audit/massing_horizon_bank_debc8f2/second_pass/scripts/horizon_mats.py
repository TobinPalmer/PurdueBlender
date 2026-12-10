"""Packed Principled BSDF materials for Rank 231: Horizon Bank (single-sheet Backfacing glazing & packed RGBA textures)."""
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
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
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
        bump.inputs["Distance"].default_value = 0.015
        nt.links.new(tex.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _new_arch_glass(name: str, tint: tuple[float, float, float], transp_front: float = 0.72) -> bpy.types.Material:
    """Single-sheet architectural glazing using Geometry Backfacing so interiors are sunlit & exterior has realistic reflection."""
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
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.89, 0.90, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.42
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.55
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_materials() -> dict[str, bpy.types.Material]:
    return {
        # Packed exterior & interior architectural textures
        "brick_horizon": _new_tex_mat("HB_Brick", "hb_brick.png", roughness=0.82, bump_strength=0.14),
        "limestone_plinth": _new_tex_mat("HB_Limestone_Plinth", "hb_limestone_plinth.png", roughness=0.78, bump_strength=0.16),
        "fluted_stone": _new_tex_mat("HB_Fluted_Stone", "hb_fluted_stone.png", roughness=0.68, bump_strength=0.12),
        "shingle_roof": _new_tex_mat("HB_Shingle_Roof", "hb_shingle_roof.png", roughness=0.93, bump_strength=0.28, specular=0.14),
        "travertine_floor": _new_tex_mat("HB_Travertine_Floor", "hb_travertine_floor.png", roughness=0.34, bump_strength=0.04),
        "wood_floor": _new_tex_mat("HB_Wood_Floor", "hb_wood_floor.png", roughness=0.38, bump_strength=0.05),
        "subway_tile": _new_tex_mat("HB_Subway_Tile", "hb_subway_tile.png", roughness=0.28, bump_strength=0.06),
        # Packed signage, artwork & active displays
        "tex_tower_sign": _new_tex_mat("HB_Tower_Sign", "hb_tower_sign.png", roughness=0.32, emission=0.22),
        "tex_monument_sign": _new_tex_mat("HB_Monument_Sign", "hb_monument_sign.png", roughness=0.36, emission=0.10),
        "tex_atm_header": _new_tex_mat("HB_ATM_Header", "hb_atm_header.png", roughness=0.32, emission=0.28),
        "tex_teller_brand": _new_tex_mat("HB_Teller_Brand", "hb_teller_brand.png", roughness=0.34, emission=0.12),
        "tex_conf_screen": _new_tex_mat("HB_Conf_Screen", "hb_conf_screen.png", roughness=0.20, emission=0.45),
        "tex_teller_screen": _new_tex_mat("HB_Teller_Screen", "hb_teller_screen.png", roughness=0.18, emission=0.55),
        "tex_art_bell": _new_tex_mat("HB_Art_Bell", "hb_art_bell_tower.png", roughness=0.42),
        "tex_art_wabash": _new_tex_mat("HB_Art_Wabash", "hb_art_wabash.png", roughness=0.42),
        "tex_us_flag": _new_tex_mat("HB_US_Flag", "hb_us_flag.png", roughness=0.72),
        # Exterior trims, metals, glazing & site
        "limestone_trim": _new_bsdf("HB_Limestone_Trim", (0.64, 0.61, 0.53), roughness=0.68),
        "cream_cornice": _new_bsdf("HB_Cream_Cornice", (0.72, 0.69, 0.63), roughness=0.58),
        "bronze_frame": _new_bsdf("HB_Bronze_Frame", (0.09, 0.08, 0.07), roughness=0.34, metallic=0.65),
        "horizon_green": _new_bsdf("HB_Horizon_Green", (0.025, 0.16, 0.095), roughness=0.34, metallic=0.05),
        "sign_charcoal": _new_bsdf("HB_Sign_Charcoal", (0.08, 0.09, 0.09), roughness=0.42, metallic=0.20),
        "stainless_brushed": _new_bsdf("HB_Stainless", (0.74, 0.76, 0.78), roughness=0.26, metallic=0.88),
        "stainless_satin": _new_bsdf("HB_Stainless_Satin", (0.48, 0.51, 0.54), roughness=0.28, metallic=0.90),
        "vault_steel": _new_bsdf("HB_Vault_Steel", (0.58, 0.61, 0.64), roughness=0.22, metallic=0.94),
        "chrome_metal": _new_bsdf("HB_Chrome", (0.86, 0.88, 0.90), roughness=0.14, metallic=0.96),
        "brass_metal": _new_bsdf("HB_Brass", (0.72, 0.54, 0.22), roughness=0.26, metallic=0.88),
        "glass_arch": _new_arch_glass("HB_Glass_Arch", (0.24, 0.32, 0.36), transp_front=0.70),
        "glass_interior": _new_arch_glass("HB_Glass_Interior", (0.72, 0.80, 0.82), transp_front=0.86),
        "glass_frosted": _new_frosted_glass("HB_Glass_Frosted"),
        "concrete_lot": _new_bsdf("HB_Concrete_Lot", (0.42, 0.41, 0.38), roughness=0.88),
        "concrete_walk": _new_bsdf("HB_Concrete_Walk", (0.52, 0.50, 0.47), roughness=0.84),
        "paint_white": _new_bsdf("HB_Paint_White", (0.88, 0.88, 0.86), roughness=0.62),
        "paint_blue_ada": _new_bsdf("HB_Paint_ADA", (0.12, 0.34, 0.66), roughness=0.60),
        "lawn_grass": _new_bsdf("HB_Lawn_Grass", (0.13, 0.26, 0.09), roughness=0.92),
        "mulch_dark": _new_bsdf("HB_Mulch_Dark", (0.11, 0.075, 0.05), roughness=0.94),
        "bark_brown": _new_bsdf("HB_Bark_Brown", (0.19, 0.14, 0.09), roughness=0.90),
        "leaf_dark": _new_bsdf("HB_Leaf_Dark", (0.06, 0.18, 0.05), roughness=0.72),
        "leaf_mid": _new_bsdf("HB_Leaf_Mid", (0.10, 0.25, 0.07), roughness=0.68),
        "leaf_light": _new_bsdf("HB_Leaf_Light", (0.15, 0.31, 0.09), roughness=0.66),
        "leaf_box": _new_bsdf("HB_Leaf_Boxwood", (0.08, 0.21, 0.06), roughness=0.70),
        "blossom_white": _new_bsdf("HB_Blossom_White", (0.90, 0.88, 0.84), roughness=0.65),
        "blossom_cream": _new_bsdf("HB_Blossom_Cream", (0.84, 0.82, 0.74), roughness=0.68),
        "hvac_grey": _new_bsdf("HB_HVAC_Grey", (0.32, 0.34, 0.36), roughness=0.58, metallic=0.35),
        # Interior finishes & furniture (rich warm tones!)
        "plaster_warm": _new_bsdf("HB_Plaster_Warm", (0.80, 0.77, 0.71), roughness=0.74),
        "plaster_sage": _new_bsdf("HB_Plaster_Sage", (0.64, 0.70, 0.65), roughness=0.72),
        "ceiling_white": _new_bsdf("HB_Ceiling_White", (0.88, 0.87, 0.84), roughness=0.80),
        "walnut_trim": _new_bsdf("HB_Walnut_Trim", (0.18, 0.10, 0.055), roughness=0.38),
        "oak_cabinet": _new_bsdf("HB_Oak_Cabinet", (0.42, 0.28, 0.15), roughness=0.44),
        "quartz_counter": _new_bsdf("HB_Quartz_Counter", (0.84, 0.83, 0.79), roughness=0.22),
        "granite_dark": _new_bsdf("HB_Granite_Dark", (0.15, 0.16, 0.17), roughness=0.24),
        "leather_cognac": _new_bsdf("HB_Leather_Cognac", (0.34, 0.15, 0.065), roughness=0.44),
        "leather_dark": _new_bsdf("HB_Leather_Dark", (0.09, 0.085, 0.085), roughness=0.42),
        "fabric_forest": _new_bsdf("HB_Fabric_Forest", (0.06, 0.20, 0.13), roughness=0.82),
        "rug_forest": _new_bsdf("HB_Rug_Forest", (0.07, 0.20, 0.13), roughness=0.90),
        "rug_cream": _new_bsdf("HB_Rug_Cream", (0.68, 0.64, 0.56), roughness=0.90),
        "porcelain_white": _new_bsdf("HB_Porcelain_White", (0.94, 0.94, 0.92), roughness=0.14),
        "mirror_glass": _new_bsdf("HB_Mirror", (0.88, 0.90, 0.92), roughness=0.03, metallic=0.98),
        "lamp_shade": _new_bsdf("HB_Lamp_Shade", (0.98, 0.95, 0.88), roughness=0.45, emission=2.2),
        "book_green": _new_bsdf("HB_Book_Green", (0.12, 0.32, 0.20), roughness=0.72),
        "book_navy": _new_bsdf("HB_Book_Navy", (0.12, 0.20, 0.38), roughness=0.72),
        "book_burgundy": _new_bsdf("HB_Book_Burgundy", (0.44, 0.14, 0.16), roughness=0.72),
        "book_tan": _new_bsdf("HB_Book_Tan", (0.68, 0.56, 0.38), roughness=0.72),
    }
