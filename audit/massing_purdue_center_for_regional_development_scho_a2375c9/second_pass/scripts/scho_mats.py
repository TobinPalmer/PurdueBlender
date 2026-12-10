"""Calibrated linear-RGB PBR material library for Schowe House / PCRD (Rank 219)."""
from __future__ import annotations

from pathlib import Path
import bpy

TEX_DIR = Path(__file__).resolve().parent.parent / "textures"


def _principled(
    name: str,
    color: tuple[float, float, float],
    roughness: float = 0.6,
    metallic: float = 0.0,
    specular: float = 0.35,
    coat: float = 0.0,
    emission: tuple[float, float, float] | None = None,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def _textured(
    name: str,
    filename: str,
    roughness: float = 0.7,
    specular: float = 0.3,
    bump_strength: float = 0.0,
    emission_strength: float = 0.0,
    uv_scale: float = 1.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular

    tex_path = TEX_DIR / filename
    img = bpy.data.images.load(str(tex_path), check_existing=True)
    img.pack()

    tex_node = nt.nodes.new("ShaderNodeTexImage")
    tex_node.image = img
    tex_node.location = (-450, 200)

    if abs(uv_scale - 1.0) > 1e-4:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale, uv_scale, 1.0)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex_node.inputs["Vector"])

    nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_strength > 0.0:
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.015
        nt.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _glass_backfacing(name: str, tint: tuple[float, float, float], rough: float, mix_fac: float) -> bpy.types.Material:
    """Single-sheet Backfacing architectural glass (crisp exterior reflection + unobstructed interior daylight)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (*tint, 1.0)
    glossy.inputs["Roughness"].default_value = rough
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    mix_ext.inputs["Fac"].default_value = mix_fac
    nt.links.new(trans.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_ext.inputs[2])
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_bf.inputs[2])
    nt.links.new(mix_bf.outputs["Shader"], out.inputs["Surface"])
    return mat


def _glass_frosted(name: str) -> bpy.types.Material:
    """Translucent frosted privacy glass for restroom windows."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    transl.inputs["Color"].default_value = (0.78, 0.82, 0.85, 1.0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.82, 0.85, 0.88, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.45
    nt.links.new(transl.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def build_materials() -> dict[str, bpy.types.Material]:
    m: dict[str, bpy.types.Material] = {}

    # Exterior Tudor / Cotswold masonry, wood cladding & ultra-matte weathered slate roof
    m["brick_tudor"] = _textured("SCHO_Brick_Tudor", "scho_tudor_brick.png", roughness=0.86, specular=0.14, bump_strength=0.18, uv_scale=1.15)
    m["limestone_coursed"] = _textured("SCHO_Limestone_Coursed", "scho_coursed_limestone.png", roughness=0.86, specular=0.12, bump_strength=0.18, uv_scale=1.0)
    m["limestone_trim"] = _principled("SCHO_Limestone_Trim", (0.45, 0.42, 0.36), roughness=0.80, specular=0.14)
    m["wood_lap_cedar"] = _textured("SCHO_Wood_Lap_Cedar", "scho_wood_lap_cedar.png", roughness=0.84, specular=0.12, bump_strength=0.18, uv_scale=1.1)
    m["wood_lap_dark"] = _textured("SCHO_Wood_Lap_Dark", "scho_wood_lap_dark.png", roughness=0.86, specular=0.10, bump_strength=0.18, uv_scale=1.1)
    # Ultra-matte weathered dark slate roof (rough=0.95, spec=0.04 so zero glare under sunlight!)
    m["slate_roof"] = _textured("SCHO_Slate_Roof", "scho_slate_roof.png", roughness=0.95, specular=0.04, bump_strength=0.22, uv_scale=1.3)
    m["bronze_frame"] = _principled("SCHO_Bronze_Frame", (0.065, 0.052, 0.044), roughness=0.45, metallic=0.55, specular=0.35)
    m["copper_dark"] = _principled("SCHO_Copper_Dark", (0.08, 0.065, 0.052), roughness=0.50, metallic=0.65, specular=0.35)
    m["chimney_flue"] = _principled("SCHO_Chimney_Flue", (0.22, 0.13, 0.10), roughness=0.86, specular=0.12)
    m["door_oak"] = _principled("SCHO_Door_Oak", (0.14, 0.075, 0.038), roughness=0.55, specular=0.25)
    m["garage_brown"] = _principled("SCHO_Garage_Brown", (0.072, 0.048, 0.036), roughness=0.72, specular=0.14)
    m["garage_panel"] = _principled("SCHO_Garage_Panel", (0.055, 0.036, 0.026), roughness=0.76, specular=0.12)
    m["garage_glass"] = _principled("SCHO_Garage_Glass", (0.045, 0.052, 0.062), roughness=0.08, metallic=0.15, specular=0.65, coat=0.50)
    m["glass_arch"] = _glass_backfacing("SCHO_Glass_Arch", (0.72, 0.78, 0.84), rough=0.06, mix_fac=0.24)
    m["glass_frosted"] = _glass_frosted("SCHO_Glass_Frosted")

    # Site, concrete, asphalt, signage & low-spec organic foliage
    m["concrete_walk"] = _principled("SCHO_Concrete_Walk", (0.44, 0.43, 0.40), roughness=0.88, specular=0.10)
    m["asphalt_drive"] = _principled("SCHO_Asphalt_Drive", (0.12, 0.12, 0.13), roughness=0.92, specular=0.08)
    m["lawn_grass"] = _principled("SCHO_Lawn_Grass", (0.075, 0.145, 0.045), roughness=0.95, specular=0.05)
    m["mulch_bed"] = _principled("SCHO_Mulch_Bed", (0.085, 0.055, 0.035), roughness=0.95, specular=0.05)
    m["bark_wood"] = _principled("SCHO_Bark_Wood", (0.095, 0.070, 0.052), roughness=0.92, specular=0.06)
    m["foliage_spruce_a"] = _principled("SCHO_Foliage_Spruce_A", (0.032, 0.078, 0.042), roughness=0.92, specular=0.06)
    m["foliage_spruce_b"] = _principled("SCHO_Foliage_Spruce_B", (0.045, 0.095, 0.052), roughness=0.92, specular=0.06)
    m["foliage_tree_a"] = _principled("SCHO_Foliage_Tree_A", (0.055, 0.125, 0.038), roughness=0.90, specular=0.06)
    m["foliage_tree_b"] = _principled("SCHO_Foliage_Tree_B", (0.078, 0.155, 0.045), roughness=0.90, specular=0.06)
    m["foliage_shrub_a"] = _principled("SCHO_Foliage_Shrub_A", (0.048, 0.112, 0.036), roughness=0.90, specular=0.06)
    m["foliage_shrub_b"] = _principled("SCHO_Foliage_Shrub_B", (0.068, 0.138, 0.046), roughness=0.90, specular=0.06)
    m["sign_black"] = _principled("SCHO_Sign_Black", (0.025, 0.025, 0.028), roughness=0.50, metallic=0.25, specular=0.25)

    # Interior architectural finishes
    m["oak_floor"] = _textured("SCHO_Oak_Floor", "scho_oak_planks.png", roughness=0.48, specular=0.28, bump_strength=0.06, uv_scale=0.85)
    m["ceramic_floor"] = _textured("SCHO_Ceramic_Floor", "scho_ceramic_floor.png", roughness=0.52, specular=0.26, bump_strength=0.05, uv_scale=1.1)
    m["subway_tile"] = _textured("SCHO_Subway_Tile", "scho_subway_tile.png", roughness=0.26, specular=0.45, bump_strength=0.08, uv_scale=1.4)
    m["plaster_warm"] = _principled("SCHO_Plaster_Warm", (0.76, 0.72, 0.64), roughness=0.84, specular=0.10)
    m["plaster_cream"] = _principled("SCHO_Plaster_Cream", (0.82, 0.79, 0.72), roughness=0.82, specular=0.10)
    m["ceiling_white"] = _principled("SCHO_Ceiling_White", (0.86, 0.84, 0.80), roughness=0.86, specular=0.08)
    m["walnut_trim"] = _principled("SCHO_Walnut_Trim", (0.145, 0.082, 0.042), roughness=0.46, specular=0.28)
    m["oak_cabinet"] = _principled("SCHO_Oak_Cabinet", (0.28, 0.175, 0.095), roughness=0.48, specular=0.26)
    m["granite_counter"] = _principled("SCHO_Granite_Counter", (0.16, 0.155, 0.15), roughness=0.22, specular=0.48, coat=0.35)
    m["porcelain_white"] = _principled("SCHO_Porcelain_White", (0.86, 0.86, 0.85), roughness=0.16, specular=0.50, coat=0.40)
    m["chrome_metal"] = _principled("SCHO_Chrome_Metal", (0.76, 0.78, 0.80), roughness=0.18, metallic=0.92, specular=0.55)
    m["stainless_brushed"] = _principled("SCHO_Stainless_Brushed", (0.50, 0.52, 0.55), roughness=0.32, metallic=0.88, specular=0.50)
    m["brass_metal"] = _principled("SCHO_Brass_Metal", (0.68, 0.52, 0.24), roughness=0.28, metallic=0.86, specular=0.50)
    m["mirror_glass"] = _principled("SCHO_Mirror_Glass", (0.88, 0.90, 0.92), roughness=0.04, metallic=0.96, specular=0.60)
    m["leather_dark"] = _principled("SCHO_Leather_Dark", (0.095, 0.062, 0.045), roughness=0.46, specular=0.30)
    m["leather_cognac"] = _principled("SCHO_Leather_Cognac", (0.24, 0.11, 0.052), roughness=0.48, specular=0.28)
    m["rug_navy"] = _principled("SCHO_Rug_Navy", (0.075, 0.11, 0.18), roughness=0.92, specular=0.05)
    m["rug_burgundy"] = _principled("SCHO_Rug_Burgundy", (0.22, 0.068, 0.068), roughness=0.92, specular=0.05)
    m["rug_gold"] = _principled("SCHO_Rug_Gold", (0.46, 0.36, 0.20), roughness=0.92, specular=0.05)
    m["lamp_shade"] = _principled("SCHO_Lamp_Shade", (0.94, 0.89, 0.76), roughness=0.60, specular=0.15, emission=(1.0, 0.90, 0.72), emission_strength=1.35)
    m["screen_glow"] = _principled("SCHO_Screen_Glow", (0.14, 0.22, 0.34), roughness=0.18, specular=0.45, emission=(0.35, 0.52, 0.75), emission_strength=0.65)
    m["fire_ember"] = _principled("SCHO_Fire_Ember", (0.85, 0.26, 0.05), roughness=0.70, emission=(1.0, 0.38, 0.06), emission_strength=3.5)
    m["char_log"] = _principled("SCHO_Char_Log", (0.045, 0.036, 0.032), roughness=0.92, specular=0.06)
    m["book_navy"] = _principled("SCHO_Book_Navy", (0.06, 0.10, 0.22), roughness=0.75, specular=0.12)
    m["book_burgundy"] = _principled("SCHO_Book_Burgundy", (0.26, 0.055, 0.06), roughness=0.75, specular=0.12)
    m["book_gold"] = _principled("SCHO_Book_Gold", (0.48, 0.36, 0.14), roughness=0.72, specular=0.14)
    m["book_forest"] = _principled("SCHO_Book_Forest", (0.055, 0.16, 0.095), roughness=0.75, specular=0.12)
    m["book_cream"] = _principled("SCHO_Book_Cream", (0.68, 0.64, 0.55), roughness=0.78, specular=0.10)

    # Packed RGBA Graphic Signage & Artwork
    m["tex_monument"] = _textured("SCHO_Tex_Monument", "scho_monument_sign.png", roughness=0.42, specular=0.22)
    m["tex_foyer_plaque"] = _textured("SCHO_Tex_Foyer_Plaque", "scho_foyer_plaque.png", roughness=0.36, specular=0.30)
    m["tex_pcrd_screen"] = _textured("SCHO_Tex_PCRD_Screen", "scho_pcrd_map_screen.png", roughness=0.22, specular=0.35, emission_strength=0.55)
    m["tex_whiteboard"] = _textured("SCHO_Tex_Whiteboard", "scho_whiteboard.png", roughness=0.28, specular=0.30)
    m["tex_collab_board"] = _textured("SCHO_Tex_Collab_Board", "scho_collab_board.png", roughness=0.28, specular=0.30)
    m["tex_allen_photo"] = _textured("SCHO_Tex_Allen_Photo", "scho_allen_photo.png", roughness=0.38, specular=0.22)
    m["tex_bell_tower"] = _textured("SCHO_Tex_Bell_Tower", "scho_bell_tower_art.png", roughness=0.38, specular=0.22)
    m["tex_wabash_art"] = _textured("SCHO_Tex_Wabash_Art", "scho_wabash_art.png", roughness=0.38, specular=0.22)
    m["tex_campus_quad"] = _textured("SCHO_Tex_Campus_Quad", "scho_campus_quad_art.png", roughness=0.38, specular=0.22)
    m["tex_monitor_gis"] = _textured("SCHO_Tex_Monitor_GIS", "scho_monitor_gis.png", roughness=0.18, specular=0.35, emission_strength=0.60)
    m["tex_history_plaque"] = _textured("SCHO_Tex_History_Plaque", "scho_history_plaque.png", roughness=0.38, specular=0.24)

    return m
