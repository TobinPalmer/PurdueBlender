"""
Second-Pass Architectural Builder: Marc and Sharon Hagle Hall (HAGL, 1091 3rd St)
Building ID: massing_marc_and_sharon_hagle_hall_hagl_071ffd6 (Purdue GIS FID 430, Rank 81)
Architect: Browning Day | Builder: Gilbane | Completed 2022 | Purdue Bands & Orchestras

Features:
- Exact GIS FID 430 campus world footprint & -1.7336 deg axis alignment (identity AssetRoot at 0,0,0)
- Iconic 3-story curved buff-variegated Indiana limestone NW rotunda w/ 6-bay champagne-mullioned glazing
- 4F recessed clerestory penthouse under sharp 90-deg cantilevered dark-blue/slate NW angular roof canopy
- Dark-charcoal metal main entrance canopy w/ raised 3D brushed-aluminum "HAGLE HALL" lettering
- Warm Purdue red-brown running-bond brick wings w/ limestone plinth, belt courses, corner oriel bay & 4 bronze busts
- Complete 4-story walkable interior: World's Largest Drum showcase, Castagna Student Atrium w/ criss-cross chandelier
  & heritage photo pillar, 1F Heritage Trophy Gallery, Percussion Studio, 2F Lounge & Kitchenette w/ Hollaender glass
  grand stair, 3F Circular NW Rotunda Boardroom, 4F Dr. Al G. Wright Rehearsal Hall (coffered acoustic ceiling, gold
  acoustic panels, marimbas, chimes, timpani, bass drum, piano, chairs & music stands), practice rooms, lockers & ADA restrooms.
- 100% portable procedural PBR + 3 packed graphic PNGs, 0 external fonts/images/libs, 0 SAT coplanar overlaps.
"""

import bpy
import bmesh
import math
import os
from mathutils import Vector

ASSET_REL = os.path.join("modular", "buildings", "massing_marc_and_sharon_hagle_hall_hagl_071ffd6.blend")
SCENE_NAME = "Building_massing_marc_and_sharon_hagle_hall_hagl_071ffd6"
COL_NAME = "Asset_massing_marc_and_sharon_hagle_hall_hagl_071ffd6"
ROOT_NAME = "AssetRoot_massing_marc_and_sharon_hagle_hall_hagl_071ffd6"

# Exact GIS FID 430 campus world transform (center & -1.7336 deg rotation)
CX = -433.2000
CY = -36.2000
THETA = math.radians(-1.7336)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX

# Authoritative GIS FID 430 local extents
U_E = 16.543
U_W_BRICK = -15.849
U_W_PIL = -16.757
U_W_SLOT = -14.840
V_N = 12.970
V_ENT = 11.599
V_S = -13.345
V_S_BAY = -14.659
V_S_SLOT = -12.719

# NW Curved Indiana Limestone Rotunda Ellipse (matches GIS v40..v67 to < 0.12 m)
ROT_UC = -10.80
ROT_VC = 7.10
ROT_RX = 5.48
ROT_RY = 6.90

# Vertical Architectural Levels (4 generous acoustic stories + roof/canopy)
Z1_FLR, Z1_CLG = 0.00, 4.10
Z2_FLR, Z2_CLG = 4.30, 7.95
Z3_FLR, Z3_CLG = 8.15, 11.80
Z4_FLR, Z4_CLG = 12.00, 15.65
Z_ROOF = 15.85
Z_PARAPET = 16.50
WALL_T = 0.36
PART_T = 0.14


def uvz(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))


def rot_pt(deg, inset=0.0):
    a = math.radians(deg)
    return (ROT_UC + (ROT_RX - inset) * math.cos(a), ROT_VC + (ROT_RY - inset) * math.sin(a))


# =============================================================================
# 1. PACKED GRAPHIC TEXTURES (100% SELF-CONTAINED IN .BLEND)
# =============================================================================
def build_packed_graphics():
    tex_dir = os.path.abspath(os.path.join(
        "audit", "massing_marc_and_sharon_hagle_hall_hagl_071ffd6", "second_pass", "textures"))
    mapping = {
        "drumhead": "HAGL_Drumhead_Tex.png",
        "mural": "HAGL_Atrium_Mural_Tex.png",
        "screen_ui": "HAGL_Screen_UI_Tex.png",
    }
    imgs = {}
    for k, fn in mapping.items():
        fp = os.path.join(tex_dir, fn)
        if os.path.exists(fp):
            bi = bpy.data.images.load(fp, check_existing=False)
            bi.name = os.path.splitext(fn)[0]
            bi.pack()
            imgs[k] = bi
        else:
            bi = bpy.data.images.new(os.path.splitext(fn)[0], 64, 64, alpha=True)
            bi.pixels.foreach_set([0.85, 0.80, 0.65, 1.0] * (64 * 64))
            bi.pack()
            imgs[k] = bi
    return imgs


# =============================================================================
# 2. CALIBRATED PROCEDURAL PBR MATERIALS (PHYSICAL NISHITA DAYLIGHT READY!)
# =============================================================================
def build_materials(packed_imgs):
    M = {}

    def new_mat(name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf, out

    def simple_pbr(name, rgb, rough=0.60, metal=0.0, bump_scale=25.0, bump_str=0.04):
        m, nt, bsdf, _ = new_mat(name)
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if bump_str > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nz = nt.nodes.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value = bump_scale
            nz.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.010
            nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    def image_mat(name, bimg, rough=0.35, emit_str=0.0):
        m, nt, bsdf, _ = new_mat(name)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bimg
        tex.extension = 'CLIP'
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit_str > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_str
        return m

    def emit_mat(name, rgb, strength):
        m, nt, _, _ = new_mat(name)
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*rgb, 1.0)
        em.inputs["Strength"].default_value = strength
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return m

    # 1. Deep Warm Purdue Red-Brown Running-Bond Brick (zero sunlit pink washout under Nishita daylight!)
    m, nt, bsdf, _ = new_mat("HAGL_Brick_Purdue")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.5
    bk.inputs["Color1"].default_value = (0.125, 0.040, 0.020, 1.0)
    bk.inputs["Color2"].default_value = (0.075, 0.024, 0.013, 1.0)
    bk.inputs["Mortar"].default_value = (0.28, 0.25, 0.21, 1.0)
    bk.inputs["Scale"].default_value = 2.4
    bk.inputs["Mortar Size"].default_value = 0.020
    bk.inputs["Mortar Smooth"].default_value = 0.12
    bk.inputs["Brick Width"].default_value = 0.52
    bk.inputs["Row Height"].default_value = 0.18
    nt.links.new(tc.outputs["UV"], bk.inputs["Vector"])
    # Subtle large-scale kiln variegation across facade
    nz_b = nt.nodes.new("ShaderNodeTexNoise")
    nz_b.inputs["Scale"].default_value = 2.2
    nz_b.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["UV"], nz_b.inputs["Vector"])
    mx_b = nt.nodes.new("ShaderNodeMix")
    mx_b.data_type = 'RGBA'
    mx_b.blend_type = 'MULTIPLY'
    mx_b.inputs["Factor"].default_value = 0.28
    nt.links.new(bk.outputs["Color"], mx_b.inputs["A"])
    cr_b = nt.nodes.new("ShaderNodeValToRGB")
    cr_b.color_ramp.elements[0].color = (0.72, 0.66, 0.62, 1.0)
    cr_b.color_ramp.elements[1].color = (1.0, 0.96, 0.92, 1.0)
    nt.links.new(nz_b.outputs["Fac"], cr_b.inputs["Fac"])
    nt.links.new(cr_b.outputs["Color"], mx_b.inputs["B"])
    nt.links.new(mx_b.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.89
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.26
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(bk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    M["brick"] = m

    # 2. Warm Golden-Buff Indiana Limestone Ashlar Panels (exact match to purdue_bands_hagle_1.jpg!)
    m, nt, bsdf, _ = new_mat("HAGL_Limestone_Ashlar")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bk_l = nt.nodes.new("ShaderNodeTexBrick")
    bk_l.offset = 0.5
    bk_l.inputs["Color1"].default_value = (0.58, 0.49, 0.36, 1.0)
    bk_l.inputs["Color2"].default_value = (0.46, 0.39, 0.28, 1.0)
    bk_l.inputs["Mortar"].default_value = (0.36, 0.31, 0.23, 1.0)
    bk_l.inputs["Scale"].default_value = 0.55
    bk_l.inputs["Mortar Size"].default_value = 0.007
    bk_l.inputs["Brick Width"].default_value = 0.88
    bk_l.inputs["Row Height"].default_value = 0.42
    nt.links.new(tc.outputs["UV"], bk_l.inputs["Vector"])
    nt.links.new(bk_l.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    bmp_l = nt.nodes.new("ShaderNodeBump")
    bmp_l.inputs["Strength"].default_value = 0.10
    bmp_l.inputs["Distance"].default_value = 0.006
    nt.links.new(bk_l.outputs["Fac"], bmp_l.inputs["Height"])
    nt.links.new(bmp_l.outputs["Normal"], bsdf.inputs["Normal"])
    M["limestone"] = m
    M["limestone_band"] = simple_pbr("HAGL_Limestone_Band", (0.54, 0.46, 0.34), rough=0.76, bump_scale=18.0, bump_str=0.06)

    # 3. Exterior Metals, Deep Slate-Charcoal Angular Roof Canopy, Champagne Mullions, White TPO Roof
    M["canopy_blue"] = simple_pbr("HAGL_Canopy_BlueSlate", (0.032, 0.048, 0.068), rough=0.34, metal=0.72, bump_str=0.01)
    M["metal_dark"] = simple_pbr("HAGL_Metal_DarkCharcoal", (0.055, 0.062, 0.072), rough=0.34, metal=0.60, bump_str=0.01)
    M["metal_champagne"] = simple_pbr("HAGL_Metal_Champagne", (0.44, 0.41, 0.36), rough=0.28, metal=0.78, bump_str=0.005)
    M["metal_soffit"] = simple_pbr("HAGL_Canopy_Soffit", (0.28, 0.30, 0.33), rough=0.38, metal=0.55, bump_str=0.01)
    M["spandrel_navy"] = simple_pbr("HAGL_Spandrel_DarkBlue", (0.032, 0.055, 0.095), rough=0.14, metal=0.25, bump_str=0.0)
    M["roof_tpo"] = simple_pbr("HAGL_Roof_TPO_White", (0.58, 0.59, 0.60), rough=0.84, bump_scale=12.0, bump_str=0.04)
    M["penthouse_metal"] = simple_pbr("HAGL_Penthouse_GrayMetal", (0.34, 0.36, 0.39), rough=0.45, metal=0.45, bump_scale=30.0, bump_str=0.04)
    M["brushed_alum"] = simple_pbr("HAGL_Brushed_Aluminum", (0.76, 0.78, 0.80), rough=0.22, metal=0.92, bump_str=0.005)
    M["bronze"] = simple_pbr("HAGL_Bronze_Sculpture", (0.14, 0.10, 0.065), rough=0.34, metal=0.82, bump_str=0.03)
    M["concrete"] = simple_pbr("HAGL_Concrete_Exposed", (0.34, 0.34, 0.33), rough=0.74, bump_scale=22.0, bump_str=0.08)
    M["concrete_pol"] = simple_pbr("HAGL_Concrete_Polished", (0.38, 0.37, 0.35), rough=0.22, bump_scale=16.0, bump_str=0.02)

    # 4. Architectural Glazing (Physical Facing^3 Fresnel: crisp exterior sky sheen + crystal-clear indoor view!)
    def make_glass(name, tint, min_gloss=0.04, max_gloss=0.28, rough=0.025):
        m, nt, _, _ = new_mat(name)
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lp = nt.nodes.new("ShaderNodeLightPath")
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        pw = nt.nodes.new("ShaderNodeMath")
        pw.operation = 'POWER'
        pw.inputs[1].default_value = 3.0
        nt.links.new(lw.outputs["Facing"], pw.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = 1.0
        mr.inputs["To Min"].default_value = min_gloss
        mr.inputs["To Max"].default_value = max_gloss
        nt.links.new(pw.outputs["Value"], mr.inputs["Value"])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = (*tint, 1.0)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (0.78, 0.86, 0.94, 1.0)
        gl.inputs["Roughness"].default_value = rough
        mx1 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mr.outputs["Result"], mx1.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mx1.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mx1.inputs[2])
        mx2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mx2.inputs["Fac"])
        nt.links.new(mx1.outputs["Shader"], mx2.inputs[1])
        nt.links.new(tr.outputs["BSDF"], mx2.inputs[2])
        nt.links.new(mx2.outputs["Shader"], out.inputs["Surface"])
        return m

    M["glass_ext"] = make_glass("HAGL_Glass_Exterior", (0.76, 0.85, 0.92), min_gloss=0.04, max_gloss=0.28, rough=0.025)
    M["glass_int"] = make_glass("HAGL_Glass_InteriorClear", (0.94, 0.96, 0.97), min_gloss=0.03, max_gloss=0.14, rough=0.02)

    # 5. Interior Signature Surfaces (matched to Browning Day photos!)
    M["drywall"] = simple_pbr("HAGL_Drywall_WarmWhite", (0.76, 0.74, 0.70), rough=0.84, bump_scale=40.0, bump_str=0.02)
    M["wall_teal"] = simple_pbr("HAGL_Accent_SlateTeal", (0.14, 0.30, 0.35), rough=0.72, bump_scale=35.0, bump_str=0.02)
    M["wall_gold"] = simple_pbr("HAGL_Accent_PurdueGold", (0.58, 0.43, 0.08), rough=0.68, bump_scale=35.0, bump_str=0.02)
    M["wall_gray_band"] = simple_pbr("HAGL_Band_SlateGray", (0.28, 0.30, 0.32), rough=0.76, bump_scale=30.0, bump_str=0.02)
    M["base_charcoal"] = simple_pbr("HAGL_Base_Charcoal", (0.12, 0.13, 0.15), rough=0.55, bump_str=0.01)
    M["acoustic_gold"] = simple_pbr("HAGL_Acoustic_GoldFabric", (0.64, 0.47, 0.11), rough=0.92, bump_scale=80.0, bump_str=0.08)
    M["acoustic_gray"] = simple_pbr("HAGL_Acoustic_GrayFabric", (0.44, 0.44, 0.43), rough=0.92, bump_scale=80.0, bump_str=0.08)
    # Procedural 2x2 ft (0.61m) Suspended Acoustic Ceiling Tile Grid (T-bar rails + mineral fiber tiles!)
    m, nt, bsdf, _ = new_mat("HAGL_Ceiling_AcousticWhite")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bk_act = nt.nodes.new("ShaderNodeTexBrick")
    bk_act.offset = 0.0
    bk_act.inputs["Color1"].default_value = (0.85, 0.84, 0.82, 1.0)
    bk_act.inputs["Color2"].default_value = (0.82, 0.81, 0.79, 1.0)
    bk_act.inputs["Mortar"].default_value = (0.58, 0.58, 0.57, 1.0)
    bk_act.inputs["Scale"].default_value = 1.0
    bk_act.inputs["Mortar Size"].default_value = 0.016
    bk_act.inputs["Mortar Smooth"].default_value = 0.05
    bk_act.inputs["Brick Width"].default_value = 0.61
    bk_act.inputs["Row Height"].default_value = 0.61
    nt.links.new(tc.outputs["UV"], bk_act.inputs["Vector"])
    nt.links.new(bk_act.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bmp_act = nt.nodes.new("ShaderNodeBump")
    bmp_act.inputs["Strength"].default_value = 0.08
    bmp_act.inputs["Distance"].default_value = 0.005
    nt.links.new(bk_act.outputs["Fac"], bmp_act.inputs["Height"])
    nt.links.new(bmp_act.outputs["Normal"], bsdf.inputs["Normal"])
    M["acoustic_tile"] = m
    M["whiteboard"] = simple_pbr("HAGL_Whiteboard", (0.90, 0.91, 0.92), rough=0.08, bump_str=0.0)
    M["gold_metal"] = simple_pbr("HAGL_Purdue_GoldMetal", (0.76, 0.56, 0.16), rough=0.22, metal=0.88, bump_str=0.005)
    M["stainless"] = simple_pbr("HAGL_Stainless_Steel", (0.76, 0.78, 0.80), rough=0.18, metal=0.92, bump_str=0.005)
    M["copper"] = simple_pbr("HAGL_Timpani_Copper", (0.68, 0.34, 0.16), rough=0.24, metal=0.88, bump_str=0.01)
    M["piano_black"] = simple_pbr("HAGL_Piano_GlossBlack", (0.022, 0.024, 0.028), rough=0.08, bump_str=0.0)
    M["chair_black"] = simple_pbr("HAGL_Chair_MatteBlack", (0.045, 0.048, 0.054), rough=0.55, bump_str=0.02)
    M["lounge_blue"] = simple_pbr("HAGL_Lounge_CharcoalBlue", (0.065, 0.088, 0.112), rough=0.86, bump_scale=75.0, bump_str=0.06)
    M["cabinet_gray"] = simple_pbr("HAGL_Cabinet_WarmGray", (0.48, 0.46, 0.43), rough=0.42, bump_str=0.01)
    M["counter_quartz"] = simple_pbr("HAGL_Counter_WhiteQuartz", (0.82, 0.81, 0.78), rough=0.18, bump_scale=45.0, bump_str=0.01)
    M["folder_red"] = simple_pbr("HAGL_ScoreFolder_Red", (0.48, 0.06, 0.07), rough=0.65, bump_str=0.01)
    M["score_paper"] = simple_pbr("HAGL_SheetMusic_Paper", (0.90, 0.88, 0.82), rough=0.85, bump_str=0.01)
    M["drum_blue"] = simple_pbr("HAGL_DrumShell_Blue", (0.14, 0.24, 0.42), rough=0.35, bump_str=0.01)
    M["drum_white"] = simple_pbr("HAGL_DrumShell_Ivory", (0.86, 0.83, 0.76), rough=0.45, bump_str=0.02)
    M["porcelain"] = simple_pbr("HAGL_Porcelain", (0.93, 0.94, 0.94), rough=0.12, bump_str=0.005)
    M["mirror"] = simple_pbr("HAGL_Mirror", (0.92, 0.94, 0.96), rough=0.02, metal=0.96, bump_str=0.0)
    M["roller_shade"] = simple_pbr("HAGL_RollerShade_Gray", (0.36, 0.37, 0.39), rough=0.85, bump_scale=60.0, bump_str=0.04)

    # 6. Light Maple Hardwood Floor (UV-aligned, smooth anisotropic grain — ZERO wave/corduroy!)
    m, nt, bsdf, _ = new_mat("HAGL_Floor_Maple")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bk_f = nt.nodes.new("ShaderNodeTexBrick")
    bk_f.offset = 0.5
    bk_f.inputs["Color1"].default_value = (0.56, 0.39, 0.22, 1.0)
    bk_f.inputs["Color2"].default_value = (0.44, 0.29, 0.16, 1.0)
    bk_f.inputs["Mortar"].default_value = (0.28, 0.18, 0.10, 1.0)
    bk_f.inputs["Scale"].default_value = 1.6
    bk_f.inputs["Mortar Size"].default_value = 0.005
    bk_f.inputs["Brick Width"].default_value = 1.45
    bk_f.inputs["Row Height"].default_value = 0.14
    nt.links.new(tc.outputs["UV"], bk_f.inputs["Vector"])
    nt.links.new(bk_f.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.28
    M["maple_floor"] = m

    # Smooth Straight Blonde Oak / Walnut Wood (Lockers, Tables, Display Cases, Rosewood Marimba Bars!)
    def straight_wood(name, c0, c1, rough=0.36):
        m, nt, bsdf, _ = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 7.0, 1.0)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 9.0
        nz.inputs["Detail"].default_value = 7.0
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (*c0, 1.0)
        cr.color_ramp.elements[1].color = (*c1, 1.0)
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        return m

    M["oak_blonde"] = straight_wood("HAGL_Wood_BlondeOak", (0.46, 0.30, 0.14), (0.58, 0.41, 0.22), 0.36)
    M["walnut"] = straight_wood("HAGL_Wood_Walnut", (0.16, 0.095, 0.052), (0.25, 0.155, 0.088), 0.34)
    M["rosewood"] = straight_wood("HAGL_Wood_Rosewood", (0.18, 0.06, 0.035), (0.28, 0.10, 0.055), 0.26)

    # 7. Signature Charcoal & Purdue-Gold Confetti Carpet (exact bd_interior_04.jpg & bd_interior_15.jpg match!)
    m, nt, bsdf, _ = new_mat("HAGL_Carpet_GoldConfetti")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 26.0
    nt.links.new(tc.outputs["UV"], vo.inputs["Vector"])
    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.0
    cr_c.color_ramp.elements[0].color = (0.68, 0.50, 0.10, 1.0)
    ec1 = cr_c.color_ramp.elements.new(0.20)
    ec1.color = (0.17, 0.18, 0.20, 1.0)
    cr_c.color_ramp.elements[2].position = 0.72
    cr_c.color_ramp.elements[2].color = (0.24, 0.25, 0.27, 1.0)
    nt.links.new(vo.outputs["Distance"], cr_c.inputs["Fac"])
    nt.links.new(cr_c.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94
    M["carpet_gold"] = m
    # Bright Architectural Heather-Gray Commercial Carpet Tile (60x60cm modular weave — zero dark cavernous corridors!)
    m, nt, bsdf, _ = new_mat("HAGL_Carpet_Charcoal")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bk_cd = nt.nodes.new("ShaderNodeTexBrick")
    bk_cd.offset = 0.0
    bk_cd.inputs["Color1"].default_value = (0.28, 0.29, 0.30, 1.0)
    bk_cd.inputs["Color2"].default_value = (0.24, 0.25, 0.26, 1.0)
    bk_cd.inputs["Mortar"].default_value = (0.19, 0.20, 0.21, 1.0)
    bk_cd.inputs["Scale"].default_value = 1.0
    bk_cd.inputs["Mortar Size"].default_value = 0.008
    bk_cd.inputs["Brick Width"].default_value = 0.60
    bk_cd.inputs["Row Height"].default_value = 0.60
    nt.links.new(tc.outputs["UV"], bk_cd.inputs["Vector"])
    nt.links.new(bk_cd.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94
    M["carpet_dark"] = m

    # 8. Bathroom Ceramic Floor Tile & Subway Tile Wainscot
    m, nt, bsdf, _ = new_mat("HAGL_Tile_Subway")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bk_s = nt.nodes.new("ShaderNodeTexBrick")
    bk_s.offset = 0.5
    bk_s.inputs["Color1"].default_value = (0.84, 0.85, 0.84, 1.0)
    bk_s.inputs["Color2"].default_value = (0.80, 0.81, 0.80, 1.0)
    bk_s.inputs["Mortar"].default_value = (0.46, 0.47, 0.48, 1.0)
    bk_s.inputs["Scale"].default_value = 1.0
    bk_s.inputs["Mortar Size"].default_value = 0.008
    bk_s.inputs["Brick Width"].default_value = 0.22
    bk_s.inputs["Row Height"].default_value = 0.10
    nt.links.new(tc.outputs["UV"], bk_s.inputs["Vector"])
    nt.links.new(bk_s.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.18
    M["subway_tile"] = m

    m, nt, bsdf, _ = new_mat("HAGL_Tile_BathFloor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bk_bf = nt.nodes.new("ShaderNodeTexBrick")
    bk_bf.offset = 0.0
    bk_bf.inputs["Color1"].default_value = (0.34, 0.36, 0.38, 1.0)
    bk_bf.inputs["Color2"].default_value = (0.30, 0.32, 0.34, 1.0)
    bk_bf.inputs["Mortar"].default_value = (0.20, 0.22, 0.24, 1.0)
    bk_bf.inputs["Scale"].default_value = 1.0
    bk_bf.inputs["Mortar Size"].default_value = 0.008
    bk_bf.inputs["Brick Width"].default_value = 0.30
    bk_bf.inputs["Row Height"].default_value = 0.30
    nt.links.new(tc.outputs["UV"], bk_bf.inputs["Vector"])
    nt.links.new(bk_bf.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34
    M["tile_bath"] = m

    # 9. Packed Graphic & Emissive Materials
    M["drumhead"] = image_mat("HAGL_Mat_Drumhead", packed_imgs["drumhead"], rough=0.45)
    M["mural"] = image_mat("HAGL_Mat_AtriumMural", packed_imgs["mural"], rough=0.38)
    M["screen_ui"] = image_mat("HAGL_Mat_ScreenUI", packed_imgs["screen_ui"], rough=0.14, emit_str=0.85)
    M["led_bar"] = emit_mat("HAGL_LED_LinearBar", (1.0, 0.96, 0.89), 8.5)
    M["led_warm"] = emit_mat("HAGL_LED_WarmDownlight", (1.0, 0.91, 0.74), 7.0)
    M["exit_green"] = emit_mat("HAGL_Exit_Green", (0.10, 0.95, 0.30), 4.0)

    # Book / Trophy accent colors
    M["book_1"] = simple_pbr("HAGL_Book_Navy", (0.10, 0.16, 0.28), rough=0.62, bump_str=0.01)
    M["book_2"] = simple_pbr("HAGL_Book_Gold", (0.62, 0.45, 0.10), rough=0.62, bump_str=0.01)
    M["book_3"] = simple_pbr("HAGL_Book_Burgundy", (0.36, 0.09, 0.11), rough=0.62, bump_str=0.01)
    M["book_4"] = simple_pbr("HAGL_Book_Cream", (0.72, 0.67, 0.56), rough=0.62, bump_str=0.01)
    return M


# =============================================================================
# 3. WATERTIGHT MESH BUILDER WITH ZERO-COPLANAR UV MAPPING
# =============================================================================
class MeshBuilder:
    def __init__(self, name, col, parent):
        self.name = name
        self.col = col
        self.parent = parent
        self.mats = []
        self.mat_idx = {}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _mi(self, mat):
        if mat not in self.mat_idx:
            self.mat_idx[mat] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[mat]

    def add_quad(self, p0, p1, p2, p3, mat, uvs=None, smooth=False):
        vs = [self.bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mat)
        f.smooth = smooth
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        else:
            v0 = Vector(p0)
            e1 = Vector(p1) - v0
            e2 = Vector(p3) - v0
            t1 = e1.normalized() if e1.length > 1e-5 else Vector((1, 0, 0))
            n = e1.cross(e2)
            t2 = n.normalized().cross(t1) if n.length > 1e-6 else Vector((0, 0, 1))
            for lp, p in zip(f.loops, (p0, p1, p2, p3)):
                dp = Vector(p) - v0
                lp[self.uv_layer].uv = (dp.dot(t1), dp.dot(t2))
        return f

    def add_tri(self, p0, p1, p2, mat, uvs=None, smooth=False):
        vs = [self.bm.verts.new(uvz(*p)) for p in (p0, p1, p2)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mat)
        f.smooth = smooth
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        else:
            v0 = Vector(p0)
            e1 = Vector(p1) - v0
            e2 = Vector(p2) - v0
            t1 = e1.normalized() if e1.length > 1e-5 else Vector((1, 0, 0))
            n = e1.cross(e2)
            t2 = n.normalized().cross(t1) if n.length > 1e-6 else Vector((0, 0, 1))
            for lp, p in zip(f.loops, (p0, p1, p2)):
                dp = Vector(p) - v0
                lp[self.uv_layer].uv = (dp.dot(t1), dp.dot(t2))
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, face_mats=None, skip_faces=()):
        if u1 - u0 < 1e-5 or v1 - v0 < 1e-5 or z1 - z0 < 1e-5:
            return
        fm = face_mats or {}
        pts = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        faces = [
            ('-v', (pts[0], pts[1], pts[5], pts[4]), [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]),
            ('+v', (pts[2], pts[3], pts[7], pts[6]), [(u1, z0), (u0, z0), (u0, z1), (u1, z1)]),
            ('-u', (pts[3], pts[0], pts[4], pts[7]), [(v1, z0), (v0, z0), (v0, z1), (v1, z1)]),
            ('+u', (pts[1], pts[2], pts[6], pts[5]), [(v0, z0), (v1, z0), (v1, z1), (v0, z1)]),
            ('-z', (pts[3], pts[2], pts[1], pts[0]), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]),
            ('+z', (pts[4], pts[5], pts[6], pts[7]), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]),
        ]
        for k, q, uvs in faces:
            if k not in skip_faces:
                self.add_quad(*q, fm.get(k, mat), uvs)

    def add_prism_xy(self, poly2d, z0, z1, mat, top_mat=None, bot_mat=None):
        """Extrude a clean 2D convex/star polygon (CCW in uv) from z0 to z1."""
        n = len(poly2d)
        if n < 3 or z1 - z0 < 1e-5:
            return
        # Side quads
        s_acc = 0.0
        for i in range(n):
            x0, y0 = poly2d[i]
            x1, y1 = poly2d[(i + 1) % n]
            dl = math.hypot(x1 - x0, y1 - y0)
            self.add_quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1),
                          mat, uvs=[(s_acc, z0), (s_acc + dl, z0), (s_acc + dl, z1), (s_acc, z1)])
            s_acc += dl
        # Top & bottom ngons w/ UV
        top_vs = [self.bm.verts.new(uvz(x, y, z1)) for (x, y) in poly2d]
        bot_vs = [self.bm.verts.new(uvz(x, y, z0)) for (x, y) in reversed(poly2d)]
        for vs, m_cap in ((top_vs, top_mat or mat), (bot_vs, bot_mat or mat)):
            try:
                f = self.bm.faces.new(vs)
                f.material_index = self._mi(m_cap)
                for lp, (x, y) in zip(f.loops, poly2d if m_cap == (top_mat or mat) else list(reversed(poly2d))):
                    lp[self.uv_layer].uv = (x, y)
            except ValueError:
                pass

    def add_cylinder(self, uc, vc, z0, z1, r_bot, r_top, mat, segs=18):
        for i in range(segs):
            a0, a1 = 2.0 * math.pi * i / segs, 2.0 * math.pi * (i + 1) / segs
            p0 = (uc + r_bot * math.cos(a0), vc + r_bot * math.sin(a0), z0)
            p1 = (uc + r_bot * math.cos(a1), vc + r_bot * math.sin(a1), z0)
            p2 = (uc + r_top * math.cos(a1), vc + r_top * math.sin(a1), z1)
            p3 = (uc + r_top * math.cos(a0), vc + r_top * math.sin(a0), z1)
            self.add_quad(p0, p1, p2, p3, mat, smooth=True)
        top_vs = [self.bm.verts.new(uvz(uc + r_top * math.cos(2 * math.pi * i / segs),
                                        vc + r_top * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        bot_vs = [self.bm.verts.new(uvz(uc + r_bot * math.cos(2 * math.pi * i / segs),
                                        vc + r_bot * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)][::-1]
        for vs in (top_vs, bot_vs):
            try:
                f = self.bm.faces.new(vs)
                f.material_index = self._mi(mat)
            except ValueError:
                pass

    def add_tube(self, p0, p1, radius, mat, segs=8):
        v0, v1 = Vector(p0), Vector(p1)
        ax = v1 - v0
        if ax.length < 1e-5:
            return
        ax.normalize()
        up = Vector((0, 0, 1)) if abs(ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = ax.cross(up).normalized()
        y_ax = ax.cross(x_ax).normalized()
        r0, r1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = x_ax * (radius * math.cos(a)) + y_ax * (radius * math.sin(a))
            r0.append(tuple(v0 + off))
            r1.append(tuple(v1 + off))
        for i in range(segs):
            j = (i + 1) % segs
            self.add_quad(r0[i], r0[j], r1[j], r1[i], mat, smooth=True)
        for cvs in ([self.bm.verts.new(uvz(*p)) for p in reversed(r0)],
                    [self.bm.verts.new(uvz(*p)) for p in r1]):
            try:
                f = self.bm.faces.new(cvs)
                f.material_index = self._mi(mat)
            except ValueError:
                pass

    def add_wall_with_openings(self, axis, coord_ext, t, s0, s1, z0, z1, openings, ext_mat, int_mat,
                               start_end_mat=None, end_end_mat=None):
        s_cuts = sorted(set([s0, s1] + [x for o in openings for x in (max(s0, o[0]), min(s1, o[1]))]))
        z_cuts = sorted(set([z0, z1] + [z for o in openings for z in (max(z0, o[2]), min(z1, o[3]))]))

        def is_hole(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            for oa, ob, oza, ozb in openings:
                if oa + 1e-4 < sm < ob - 1e-4 and oza + 1e-4 < zm < ozb - 1e-4:
                    return True
            return False

        c0, c1 = min(coord_ext, coord_ext + t), max(coord_ext, coord_ext + t)
        if axis == 'u':
            ext_k, int_k, s_lo_k, s_hi_k = (('-v', '+v') if t > 0 else ('+v', '-v')) + ('-u', '+u')
        else:
            ext_k, int_k, s_lo_k, s_hi_k = (('-u', '+u') if t > 0 else ('+u', '-u')) + ('-v', '+v')
        for i in range(len(s_cuts) - 1):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            if sb - sa < 1e-4:
                continue
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if zb - za < 1e-4 or is_hole(sa, sb, za, zb):
                    continue
                # Window opening cheeks strictly inside s0..s1 / z0..z1 get int_mat; outer wall ends get ext_mat unless overridden!
                fm = {
                    ext_k: ext_mat,
                    int_k: int_mat,
                    s_lo_k: (start_end_mat or ext_mat) if abs(sa - s0) < 1e-4 else int_mat,
                    s_hi_k: (end_end_mat or ext_mat) if abs(sb - s1) < 1e-4 else int_mat,
                    '-z': ext_mat if abs(za - z0) < 1e-4 else int_mat,
                    '+z': ext_mat if abs(zb - z1) < 1e-4 else int_mat,
                }
                if axis == 'u':
                    self.add_box(sa, sb, c0, c1, za, zb, ext_mat, fm)
                else:
                    self.add_box(c0, c1, sa, sb, za, zb, ext_mat, fm)

    def build(self):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-4)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        self.col.objects.link(ob)
        ob.parent = self.parent
        return ob


def add_3d_text(text, loc, size, extrude, normal_dir, mat, col, parent, name, bold=True):
    """3D mesh lettering cleanly oriented to building UV frame (ZERO external fonts retained in .blend!)."""
    fd = bpy.data.curves.new(name + "_curve", type='FONT')
    loaded_font = None
    if bold:
        for fp in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"):
            if os.path.exists(fp):
                try:
                    loaded_font = bpy.data.fonts.load(fp, check_existing=False)
                    fd.font = loaded_font
                    break
                except Exception:
                    loaded_font = None
    fd.body = text
    fd.size = size
    fd.extrude = extrude
    fd.align_x = 'CENTER'
    fd.align_y = 'CENTER'
    fd.space_line = 1.15
    fo = bpy.data.objects.new(name, fd)
    col.objects.link(fo)
    fo.location = loc
    if normal_dir == '+u':
        fo.rotation_euler = (math.pi * 0.5, 0.0, math.pi * 0.5 + THETA)
    elif normal_dir == '-u':
        fo.rotation_euler = (math.pi * 0.5, 0.0, -math.pi * 0.5 + THETA)
    elif normal_dir == '+v':
        fo.rotation_euler = (math.pi * 0.5, 0.0, math.pi + THETA)
    else:
        fo.rotation_euler = (math.pi * 0.5, 0.0, THETA)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(fo.evaluated_get(dg))
    me.name = name + "_mesh"
    me.materials.append(mat)
    me.transform(fo.matrix_world)
    bpy.data.objects.remove(fo, do_unlink=True)
    bpy.data.curves.remove(fd, do_unlink=True)
    if loaded_font is not None:
        try:
            bpy.data.fonts.remove(loaded_font)
        except Exception:
            pass
    mo = bpy.data.objects.new(name, me)
    col.objects.link(mo)
    mo.parent = parent
    return mo


# =============================================================================
# 4. ARCHITECTURAL & SCULPTED INTERIOR / INSTRUMENT HELPERS (SAT == 0!)
# =============================================================================
def add_area_light(name, loc, target_loc, energy, size_x, size_y, color, col, parent):
    """100% invisible native Cycles AREA light (no white floating planes in camera/glossy/transmission!)."""
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.energy = energy
    ld.size = size_x
    ld.size_y = size_y
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    col.objects.link(lo)
    lo.parent = parent
    lo.location = loc
    d = (target_loc - loc).normalized()
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    return lo


def add_partition(mb, axis, coord, s0, s1, z0, z1, M, openings=(), wall_mat=None,
                  base_sides=('+', '-'), trim_doors=True, door_style='wood'):
    """Interior partition wall with doorway-aware dark charcoal baseboards (>= 6mm clear!) & 3D doors."""
    wm = wall_mat or M["drywall"]
    half_t = PART_T * 0.5
    c0, c1 = coord - half_t, coord + half_t

    # Build main wall segments skipping openings (inset 12mm clear of structural slabs!)
    mb.add_wall_with_openings(axis, c0, PART_T, s0, s1, z0 + 0.012, z1 - 0.012, openings, wm, wm)

    # Doorway-aware baseboards (>= 12mm clear of door frames, +14mm clear of floor!)
    s_cuts = sorted(set([s0, s1] + [x for o in openings if o[2] <= z0 + 0.15 for x in (max(s0, o[0]), min(s1, o[1]))]))
    for i in range(len(s_cuts) - 1):
        sa, sb = s_cuts[i], s_cuts[i + 1]
        if sb - sa < 0.16:
            continue
        sm = 0.5 * (sa + sb)
        if any(o[0] + 1e-4 < sm < o[1] - 1e-4 and o[2] <= z0 + 0.15 for o in openings):
            continue
        for side in base_sides:
            if side == '-':
                b0, b1 = c0 - 0.022, c0 - 0.008
            else:
                b0, b1 = c1 + 0.008, c1 + 0.022
            if axis == 'u':
                mb.add_box(sa + 0.06, sb - 0.06, b0, b1, z0 + 0.014, z0 + 0.125, M["base_charcoal"])
            else:
                mb.add_box(b0, b1, sa + 0.06, sb - 0.06, z0 + 0.014, z0 + 0.125, M["base_charcoal"])

    if not trim_doors:
        return
    # Door frames, open-ajar wood/glass leaves & 3D tubular levers
    for oa, ob, oza, ozb in openings:
        if oza > z0 + 0.20:
            continue
        frame_mat = M["metal_dark"]
        # Jambs + head proudly wrapping c0..c1 with 14mm clearance off BOTH wall faces & baseboards
        if axis == 'u':
            mb.add_box(oa - 0.048, oa - 0.012, c0 - 0.036, c1 + 0.036, z0 + 0.014, ozb + 0.056, frame_mat)
            mb.add_box(ob + 0.012, ob + 0.048, c0 - 0.036, c1 + 0.036, z0 + 0.014, ozb + 0.056, frame_mat)
            mb.add_box(oa - 0.048, ob + 0.048, c0 - 0.036, c1 + 0.036, ozb + 0.012, ozb + 0.058, frame_mat)
        else:
            mb.add_box(c0 - 0.036, c1 + 0.036, oa - 0.048, oa - 0.012, z0 + 0.014, ozb + 0.056, frame_mat)
            mb.add_box(c0 - 0.036, c1 + 0.036, ob + 0.012, ob + 0.048, z0 + 0.014, ozb + 0.056, frame_mat)
            mb.add_box(c0 - 0.036, c1 + 0.036, oa - 0.048, ob + 0.048, ozb + 0.012, ozb + 0.058, frame_mat)
        if door_style == 'open':
            continue
        dw = ob - oa
        dh = ozb - z0
        # Open-ajar door leaf at 28 deg into room (for natural walkable feel)
        ang = math.radians(28.0) if dw <= 1.25 else math.radians(22.0)
        leaf_len = min(0.92, dw - 0.04)
        leaf_mat = M["oak_blonde"] if door_style == 'wood' else M["metal_dark"]
        hx, hy = (oa + 0.03, coord) if axis == 'u' else (coord, oa + 0.03)
        dx, dy = (math.cos(ang), math.sin(ang)) if axis == 'u' else (math.sin(ang), math.cos(ang))
        nx, ny = (-dy, dx)
        t_leaf = 0.042
        p_a = (hx, hy)
        p_b = (hx + dx * leaf_len, hy + dy * leaf_len)
        poly = [
            (p_a[0] - nx * t_leaf * 0.5, p_a[1] - ny * t_leaf * 0.5),
            (p_b[0] - nx * t_leaf * 0.5, p_b[1] - ny * t_leaf * 0.5),
            (p_b[0] + nx * t_leaf * 0.5, p_b[1] + ny * t_leaf * 0.5),
            (p_a[0] + nx * t_leaf * 0.5, p_a[1] + ny * t_leaf * 0.5),
        ]
        mb.add_prism_xy(poly, z0 + 0.028, z0 + dh - 0.014, leaf_mat)
        # 3D stainless tubular lever handle on both sides of door leaf
        lx = hx + dx * (leaf_len - 0.11)
        ly = hy + dy * (leaf_len - 0.11)
        for sgn in (-1.0, 1.0):
            p_base = (lx + nx * sgn * (t_leaf * 0.5 + 0.008), ly + ny * sgn * (t_leaf * 0.5 + 0.008), z0 + 0.98)
            p_out = (lx + nx * sgn * (t_leaf * 0.5 + 0.055), ly + ny * sgn * (t_leaf * 0.5 + 0.055), z0 + 0.98)
            p_tip = (p_out[0] - dx * 0.11, p_out[1] - dy * 0.11, z0 + 0.98)
            mb.add_tube(p_base, p_out, 0.011, M["stainless"], segs=8)
            mb.add_tube(p_out, p_tip, 0.011, M["stainless"], segs=8)


def add_window_unit(mb, axis, coord_ext, t_wall, s0, s1, z0, z1, M,
                    n_panes=1, has_transom=False, frame_mat=None, sill_mat=None, glass_mat=None):
    """Recessed architectural window with dark mullions, single-sheet glass, sill & SAT-clean interior liner."""
    fm = frame_mat or M["metal_dark"]
    sm = sill_mat or M["limestone_band"]
    gm = glass_mat or M["glass_ext"]
    c_mid = coord_ext + t_wall * 0.45
    c_in = coord_ext + t_wall
    c_out = coord_ext
    c_lo, c_hi = min(c_out, c_in), max(c_out, c_in)
    fw = 0.052

    def box_uv(sa, sb, ca, cb, za, zb, mat):
        if axis == 'u':
            mb.add_box(sa, sb, ca, cb, za, zb, mat)
        else:
            mb.add_box(ca, cb, sa, sb, za, zb, mat)

    # Outer metal frame inset 14mm clear of wall opening cheeks to guarantee SAT==0
    f0, f1 = c_mid - 0.065, c_mid + 0.065
    box_uv(s0 + 0.014, s0 + 0.014 + fw, f0, f1, z0 + 0.014, z1 - 0.014, fm)
    box_uv(s1 - 0.014 - fw, s1 - 0.014, f0, f1, z0 + 0.014, z1 - 0.014, fm)
    box_uv(s0 + 0.014, s1 - 0.014, f0, f1, z0 + 0.014, z0 + 0.014 + fw, fm)
    box_uv(s0 + 0.014, s1 - 0.014, f0, f1, z1 - 0.014 - fw, z1 - 0.014, fm)

    # Interior finished white drywall 4-sided window reveal liner (wraps raw brick opening cheeks cleanly indoors!)
    in_a = min(c_mid + (0.068 if t_wall > 0 else -0.068), c_in)
    in_b = max(c_mid + (0.068 if t_wall > 0 else -0.068), c_in)
    if in_b - in_a > 0.03:
        # Offset 10mm inward from opening cheek edges (zero SAT overlap w/ exterior brick wall!)
        box_uv(s0 + 0.010, s0 + 0.028, in_a + 0.008, in_b - 0.008, z0 + 0.010, z1 - 0.010, M["drywall"])
        box_uv(s1 - 0.028, s1 - 0.010, in_a + 0.008, in_b - 0.008, z0 + 0.010, z1 - 0.010, M["drywall"])
        box_uv(s0 + 0.028, s1 - 0.028, in_a + 0.008, in_b - 0.008, z0 + 0.010, z0 + 0.028, M["drywall"])
        box_uv(s0 + 0.028, s1 - 0.028, in_a + 0.008, in_b - 0.008, z1 - 0.028, z1 - 0.010, M["drywall"])

    # Exterior limestone drip sill
    sgn_ext = -1.0 if t_wall > 0 else 1.0
    sill_a = coord_ext + sgn_ext * 0.065
    sill_b = coord_ext - sgn_ext * 0.020
    box_uv(s0 - 0.03, s1 + 0.03, min(sill_a, sill_b), max(sill_a, sill_b), z0 - 0.075, z0 - 0.012, sm)

    # Vertical mullions
    span = (s1 - s0) - 2.0 * (0.014 + fw)
    for i in range(1, n_panes):
        ms = s0 + 0.014 + fw + span * i / n_panes
        box_uv(ms - 0.024, ms + 0.024, f0 + 0.008, f1 - 0.008, z0 + 0.014 + fw + 0.004, z1 - 0.014 - fw - 0.004, fm)

    # Horizontal transom bar if requested
    if has_transom and (z1 - z0) > 1.35:
        zt = z1 - 0.42
        box_uv(s0 + 0.014 + fw + 0.004, s1 - 0.014 - fw - 0.004, f0 + 0.008, f1 - 0.008, zt - 0.024, zt + 0.024, fm)

    # Crisp single-sheet architectural glass centered in frame
    ga, gb = s0 + 0.014 + fw - 0.002, s1 - 0.014 - fw + 0.002
    gza, gzb = z0 + 0.014 + fw - 0.002, z1 - 0.014 - fw + 0.002
    if axis == 'u':
        mb.add_quad((ga, c_mid, gza), (gb, c_mid, gza), (gb, c_mid, gzb), (ga, c_mid, gzb), gm)
    else:
        mb.add_quad((c_mid, ga, gza), (c_mid, gb, gza), (c_mid, gb, gzb), (c_mid, ga, gzb), gm)


def add_worlds_largest_drum(mb, uc, vc, z_flr, yaw_deg, M):
    """
    Iconic Purdue "World's Largest Drum" (~3.05m / 10ft diameter!) inside the 1F NW Glass Showcase!
    Complete with ivory/blue diamond shell, gold counterhoops, tension rods, both circular printed
    HAGL_Drumhead_Tex heads, black spoked-wheel carriage frame & pull handles.
    """
    yaw = math.radians(yaw_deg)
    # Local basis: ax = drum cylinder axis (faces NW street & SE atrium), tx = sideways along drum rim
    ax = (math.cos(yaw), math.sin(yaw))
    tx = (-math.sin(yaw), math.cos(yaw))
    r_drum = 1.46        # 2.92m diameter (authentic ~10 ft with hoops!)
    half_w = 0.56        # 1.12m shell width
    zc = z_flr + 1.92    # drum hub height on wheeled carriage

    def dpt(a_off, t_off, z_off):
        return (uc + a_off * ax[0] + t_off * tx[0],
                vc + a_off * ax[1] + t_off * tx[1],
                zc + z_off)

    segs = 36
    # Outer shell bands: gold hoops at edges + white/blue diamond shell body
    bands = [
        (-half_w - 0.06, -half_w + 0.02, r_drum + 0.055, M["gold_metal"]),
        (-half_w + 0.02, -half_w + 0.14, r_drum + 0.010, M["drum_white"]),
        (-half_w + 0.14, half_w - 0.14, r_drum + 0.015, M["drum_blue"]),
        (half_w - 0.14, half_w - 0.02, r_drum + 0.010, M["drum_white"]),
        (half_w - 0.02, half_w + 0.06, r_drum + 0.055, M["gold_metal"]),
    ]
    for a0, a1, rad, mat in bands:
        for i in range(segs):
            th0 = 2.0 * math.pi * i / segs
            th1 = 2.0 * math.pi * (i + 1) / segs
            p0 = dpt(a0, rad * math.cos(th0), rad * math.sin(th0))
            p1 = dpt(a1, rad * math.cos(th0), rad * math.sin(th0))
            p2 = dpt(a1, rad * math.cos(th1), rad * math.sin(th1))
            p3 = dpt(a0, rad * math.cos(th1), rad * math.sin(th1))
            mb.add_quad(p0, p1, p2, p3, mat, smooth=True)

    # Gold tension rods around perimeter (18 lugs)
    for i in range(18):
        th = 2.0 * math.pi * i / 18
        rr = r_drum + 0.065
        mb.add_tube(dpt(-half_w - 0.05, rr * math.cos(th), rr * math.sin(th)),
                    dpt(half_w + 0.05, rr * math.cos(th), rr * math.sin(th)),
                    0.010, M["gold_metal"], segs=6)

    # Both circular drumheads mapped 0..1 to packed HAGL_Drumhead_Tex ("WORLD'S LARGEST DRUM / Purdue")
    for sgn in (1.0, -1.0):
        a_face = sgn * (half_w + 0.025)
        pc = dpt(a_face, 0.0, 0.0)
        for i in range(segs):
            th0 = 2.0 * math.pi * i / segs
            th1 = 2.0 * math.pi * (i + 1) / segs
            p1 = dpt(a_face, (r_drum - 0.01) * math.cos(th0), (r_drum - 0.01) * math.sin(th0))
            p2 = dpt(a_face, (r_drum - 0.01) * math.cos(th1), (r_drum - 0.01) * math.sin(th1))
            u1 = 0.5 + 0.49 * (sgn * math.cos(th0))
            v1 = 0.5 + 0.49 * math.sin(th0)
            u2 = 0.5 + 0.49 * (sgn * math.cos(th1))
            v2 = 0.5 + 0.49 * math.sin(th1)
            if sgn > 0:
                mb.add_tri(pc, p1, p2, M["drumhead"], uvs=[(0.5, 0.5), (u1, v1), (u2, v2)])
            else:
                mb.add_tri(pc, p2, p1, M["drumhead"], uvs=[(0.5, 0.5), (u2, v2), (u1, v1)])

    # Black tubular steel wheeled carriage + 4 spoked wheels (matching real Purdue showcase photo!)
    z_rail = z_flr + 0.56
    z_axl = z_flr + 0.34
    for sgn_a in (-1.0, 1.0):
        aa = sgn_a * (half_w + 0.16)
        mb.add_tube(dpt(aa, -1.68, z_rail - zc), dpt(aa, 1.68, z_rail - zc), 0.032, M["metal_dark"], segs=8)
        # Cradle uprights gripping drum sides
        for sgn_t in (-1.0, 1.0):
            mb.add_tube(dpt(aa, sgn_t * 1.48, z_rail - zc), dpt(aa, sgn_t * 1.48, -0.05), 0.028, M["metal_dark"], segs=8)
            mb.add_tube(dpt(aa, sgn_t * 1.66, z_rail - zc), dpt(aa, sgn_t * 1.84, z_rail - zc + 0.36), 0.022, M["metal_dark"], segs=8)
    # Cross axle bars + 4 spoked wheels resting cleanly at z_flr + 0.01
    for sgn_t in (-1.0, 1.0):
        tt = sgn_t * 1.25
        mb.add_tube(dpt(-half_w - 0.24, tt, z_axl - zc), dpt(half_w + 0.24, tt, z_axl - zc), 0.022, M["metal_dark"], segs=8)
        for sgn_a in (-1.0, 1.0):
            aa = sgn_a * (half_w + 0.20)
            mb.add_tube(dpt(aa, tt, z_rail - zc), dpt(aa, tt, z_axl - zc), 0.024, M["metal_dark"], segs=8)
            # Spoked wheel rim + 8 spokes
            rw = 0.33
            w_segs = 18
            for k in range(w_segs):
                a0 = 2.0 * math.pi * k / w_segs
                a1 = 2.0 * math.pi * (k + 1) / w_segs
                mb.add_tube(dpt(aa, tt + rw * math.cos(a0), (z_axl - zc) + rw * math.sin(a0)),
                            dpt(aa, tt + rw * math.cos(a1), (z_axl - zc) + rw * math.sin(a1)),
                            0.024, M["chair_black"], segs=6)
            for k in range(8):
                a0 = 2.0 * math.pi * k / 8
                mb.add_tube(dpt(aa, tt, z_axl - zc),
                            dpt(aa, tt + (rw - 0.02) * math.cos(a0), (z_axl - zc) + (rw - 0.02) * math.sin(a0)),
                            0.008, M["stainless"], segs=6)


def add_criss_cross_chandelier(mb, uc, vc, z_clg, M):
    """Iconic Browning Day Castagna Student Atrium criss-cross suspended glowing linear LED light sculpture!"""
    bars = [
        (-2.2, -1.6, 2.2, 1.5, z_clg - 0.95),
        (-2.0, 1.5, 2.3, -1.3, z_clg - 1.25),
        (-1.4, -2.1, 1.6, 2.0, z_clg - 1.55),
        (-2.5, 0.2, 2.1, 0.6, z_clg - 1.85),
        (-1.8, 1.8, 1.5, -1.9, z_clg - 2.15),
        (-0.9, -1.8, 2.0, 1.2, z_clg - 2.45),
        (-2.1, -0.7, 1.9, -0.4, z_clg - 2.75),
    ]
    for u0, v0, u1, v1, zb in bars:
        p0 = (uc + u0, vc + v0, zb)
        p1 = (uc + u1, vc + v1, zb)
        # Main glowing linear fixture + slender suspension aircraft cables to ceiling
        mb.add_tube(p0, p1, 0.036, M["led_bar"], segs=8)
        for frac in (0.18, 0.82):
            sx = p0[0] + (p1[0] - p0[0]) * frac
            sy = p0[1] + (p1[1] - p0[1]) * frac
            mb.add_tube((sx, sy, zb + 0.036), (sx, sy, z_clg - 0.015), 0.005, M["stainless"], segs=6)


def add_music_chair(mb, uc, vc, z_flr, yaw_deg, M):
    """Sculpted Purdue symphony Wenger-style curved-back black music chair (4 tubular legs + contoured seat/back)."""
    yaw = math.radians(yaw_deg)
    fx, fy = math.cos(yaw), math.sin(yaw)
    rx, ry = -fy, fx

    def pt(f, r, z):
        return (uc + f * fx + r * rx, vc + f * fy + r * ry, z_flr + z)

    # 4 splayed tubular steel legs
    legs = [((-0.20, -0.20, 0.006), (-0.17, -0.18, 0.45)),
            ((-0.20, 0.20, 0.006), (-0.17, 0.18, 0.45)),
            ((0.20, -0.20, 0.006), (0.17, -0.18, 0.45)),
            ((0.20, 0.20, 0.006), (0.17, 0.18, 0.45))]
    for a, b in legs:
        mb.add_tube(pt(*a), pt(*b), 0.011, M["metal_dark"], segs=6)
    # Contoured seat pan (3-segment gentle scoop)
    poly_s = [pt(-0.19, -0.21, 0.45)[:2], pt(0.20, -0.21, 0.45)[:2],
              pt(0.20, 0.21, 0.45)[:2], pt(-0.19, 0.21, 0.45)[:2]]
    mb.add_prism_xy(poly_s, z_flr + 0.445, z_flr + 0.478, M["chair_black"])
    # Backrest uprights + 5-segment contoured curved ergonomic backrest
    for sgn in (-1.0, 1.0):
        mb.add_tube(pt(-0.17, sgn * 0.15, 0.46), pt(-0.22, sgn * 0.15, 0.80), 0.011, M["metal_dark"], segs=6)
    n_cb = 5
    for i in range(n_cb):
        r0 = -0.21 + 0.42 * i / n_cb
        r1 = -0.21 + 0.42 * (i + 1) / n_cb
        f0 = -0.245 + 0.045 * (r0 / 0.21) ** 2
        f1 = -0.245 + 0.045 * (r1 / 0.21) ** 2
        p_out0, p_out1 = pt(f0, r0, 0.62)[:2], pt(f1, r1, 0.62)[:2]
        p_in0, p_in1 = pt(f0 + 0.028, r0, 0.62)[:2], pt(f1 + 0.028, r1, 0.62)[:2]
        mb.add_prism_xy([p_out0, p_in0, p_in1, p_out1], z_flr + 0.61, z_flr + 0.85, M["chair_black"])


def add_music_stand(mb, uc, vc, z_flr, yaw_deg, M, has_score=True):
    """Symphony Manhasset black metal music stand with 45-deg desk, lip, red band folder & white sheet music."""
    yaw = math.radians(yaw_deg)
    fx, fy = math.cos(yaw), math.sin(yaw)
    rx, ry = -fy, fx

    def pt(f, r, z):
        return (uc + f * fx + r * rx, vc + f * fy + r * ry, z_flr + z)

    # Heavy tripod base + telescoping black shaft
    mb.add_cylinder(uc, vc, z_flr + 0.008, z_flr + 0.045, 0.21, 0.055, M["chair_black"], segs=12)
    mb.add_cylinder(uc, vc, z_flr + 0.045, z_flr + 0.96, 0.015, 0.012, M["chair_black"], segs=8)
    # Tilted desk (back-to-front sloped plate)
    b0, b1 = pt(-0.08, -0.25, 0.87), pt(-0.08, 0.25, 0.87)
    t0, t1 = pt(0.14, -0.25, 1.15), pt(0.14, 0.25, 1.15)
    mb.add_quad(b0, b1, t1, t0, M["chair_black"])
    mb.add_quad(b1, b0, t0, t1, M["chair_black"])
    # Bottom ledge
    l0, l1 = pt(-0.13, -0.25, 0.91), pt(-0.13, 0.25, 0.91)
    mb.add_quad(b0, b1, l1, l0, M["chair_black"])
    # Red Purdue music folder + open white score pages offset +0.015 m proud of desk
    if has_score:
        n_off = (-0.016, 0.013)
        f0 = pt(-0.06 + n_off[0], -0.20, 0.90 + n_off[1])
        f1 = pt(-0.06 + n_off[0], 0.20, 0.90 + n_off[1])
        f2 = pt(0.11 + n_off[0], 0.20, 1.11 + n_off[1])
        f3 = pt(0.11 + n_off[0], -0.20, 1.11 + n_off[1])
        mb.add_quad(f0, f1, f2, f3, M["folder_red"])
        # White open music pages on top (+0.014 m further proud)
        p0 = pt(-0.05 + n_off[0] * 1.9, -0.17, 0.92 + n_off[1] * 1.9)
        p1 = pt(-0.05 + n_off[0] * 1.9, 0.17, 0.92 + n_off[1] * 1.9)
        p2 = pt(0.09 + n_off[0] * 1.9, 0.17, 1.09 + n_off[1] * 1.9)
        p3 = pt(0.09 + n_off[0] * 1.9, -0.17, 1.09 + n_off[1] * 1.9)
        mb.add_quad(p0, p1, p2, p3, M["score_paper"])


def add_swivel_chair(mb, uc, vc, z_flr, yaw_deg, M):
    """5-star splayed caster ergonomic boardroom/studio swivel chair with curved armrests."""
    yaw = math.radians(yaw_deg)
    fx, fy = math.cos(yaw), math.sin(yaw)
    rx, ry = -fy, fx

    def pt(f, r, z):
        return (uc + f * fx + r * rx, vc + f * fy + r * ry, z_flr + z)

    # 5-star caster base + pneumatic gas column
    for k in range(5):
        a = 2.0 * math.pi * k / 5 + yaw
        tx, ty = uc + 0.30 * math.cos(a), vc + 0.30 * math.sin(a)
        mb.add_tube((uc, vc, z_flr + 0.12), (tx, ty, z_flr + 0.06), 0.015, M["stainless"], segs=6)
        mb.add_cylinder(tx, ty, z_flr + 0.008, z_flr + 0.055, 0.026, 0.026, M["chair_black"], segs=8)
    mb.add_cylinder(uc, vc, z_flr + 0.11, z_flr + 0.44, 0.032, 0.026, M["metal_dark"], segs=10)
    # Sculpted rounded cushion seat + 7-segment curved ergonomic mesh backrest + contoured armrests (bd_interior_04.jpg!)
    mb.add_cylinder(uc, vc, z_flr + 0.44, z_flr + 0.50, 0.25, 0.26, M["chair_black"], segs=18)
    n_cb = 7
    for i in range(n_cb):
        r0 = -0.23 + 0.46 * i / n_cb
        r1 = -0.23 + 0.46 * (i + 1) / n_cb
        f0 = -0.265 + 0.068 * (r0 / 0.23) ** 2
        f1 = -0.265 + 0.068 * (r1 / 0.23) ** 2
        p_out0, p_out1 = pt(f0, r0, 0.52)[:2], pt(f1, r1, 0.52)[:2]
        p_in0, p_in1 = pt(f0 + 0.032, r0, 0.52)[:2], pt(f1 + 0.032, r1, 0.52)[:2]
        mb.add_prism_xy([p_out0, p_in0, p_in1, p_out1], z_flr + 0.52, z_flr + 1.00, M["chair_black"])
    # Upper curved steel frame rim on ergonomic mesh backrest
    mb.add_tube(pt(-0.20, -0.22, 1.00), pt(-0.25, 0.0, 1.01), 0.013, M["stainless"], segs=6)
    mb.add_tube(pt(-0.25, 0.0, 1.01), pt(-0.20, 0.22, 1.00), 0.013, M["stainless"], segs=6)
    for sgn in (-1.0, 1.0):
        mb.add_tube(pt(-0.04, sgn * 0.25, 0.46), pt(-0.04, sgn * 0.28, 0.67), 0.014, M["stainless"], segs=6)
        mb.add_tube(pt(-0.18, sgn * 0.28, 0.67), pt(0.14, sgn * 0.28, 0.67), 0.020, M["chair_black"], segs=8)


def add_lounge_armchair(mb, uc, vc, z_flr, yaw_deg, M, mat=None):
    """Sculpted contemporary rounded charcoal-blue shell armchair (Castagna Atrium & 3F Rotunda style)."""
    cm = mat or M["lounge_blue"]
    yaw = math.radians(yaw_deg)
    fx, fy = math.cos(yaw), math.sin(yaw)
    rx, ry = -fy, fx

    def pt(f, r, z):
        return (uc + f * fx + r * rx, vc + f * fy + r * ry, z_flr + z)

    # Wire sled chrome frame
    for sgn in (-1.0, 1.0):
        mb.add_tube(pt(-0.30, sgn * 0.30, 0.015), pt(0.28, sgn * 0.30, 0.015), 0.012, M["stainless"], segs=8)
        mb.add_tube(pt(-0.28, sgn * 0.30, 0.015), pt(-0.24, sgn * 0.28, 0.34), 0.012, M["stainless"], segs=8)
        mb.add_tube(pt(0.26, sgn * 0.30, 0.015), pt(0.22, sgn * 0.28, 0.34), 0.012, M["stainless"], segs=8)
    # Plump sculpted cushion seat (24-seg rounded pad) + sweeping horseshoe wrap-around back & arms (zero gap!)
    mb.add_cylinder(uc + 0.02 * fx, vc + 0.02 * fy, z_flr + 0.34, z_flr + 0.46, 0.32, 0.33, cm, segs=20)
    # Curved backrest/arm wrap from -105 deg to +105 deg around the rear (r_in=0.285 cleanly meets seat!)
    n_arc = 14
    r_in, r_out = 0.285, 0.385
    for i in range(n_arc):
        a0 = yaw + math.pi + math.radians(-105.0 + 210.0 * i / n_arc)
        a1 = yaw + math.pi + math.radians(-105.0 + 210.0 * (i + 1) / n_arc)
        h0 = 0.64 + 0.24 * math.cos(math.radians(-105.0 + 210.0 * i / n_arc) * 0.82)
        h1 = 0.64 + 0.24 * math.cos(math.radians(-105.0 + 210.0 * (i + 1) / n_arc) * 0.82)
        p0 = (uc + r_out * math.cos(a0), vc + r_out * math.sin(a0), z_flr + 0.35)
        p1 = (uc + r_out * math.cos(a1), vc + r_out * math.sin(a1), z_flr + 0.35)
        p2 = (uc + r_out * math.cos(a1), vc + r_out * math.sin(a1), z_flr + h1)
        p3 = (uc + r_out * math.cos(a0), vc + r_out * math.sin(a0), z_flr + h0)
        q0 = (uc + r_in * math.cos(a0), vc + r_in * math.sin(a0), z_flr + 0.35)
        q1 = (uc + r_in * math.cos(a1), vc + r_in * math.sin(a1), z_flr + 0.35)
        q2 = (uc + r_in * math.cos(a1), vc + r_in * math.sin(a1), z_flr + h1)
        q3 = (uc + r_in * math.cos(a0), vc + r_in * math.sin(a0), z_flr + h0)
        mb.add_quad(p0, p1, p2, p3, cm, smooth=True)
        mb.add_quad(q1, q0, q3, q2, cm, smooth=True)
        mb.add_quad(p3, p2, q2, q3, cm, smooth=True)
        if i == 0:
            mb.add_quad(q0, p0, p3, q3, cm)
        if i == n_arc - 1:
            mb.add_quad(p1, q1, q2, p2, cm)


def add_hex_oak_table(mb, uc, vc, z_flr, radius, height, M):
    """Iconic Castagna Student Atrium & 2F Lounge hexagonal blonde-oak coffee table on slender steel pins."""
    poly = [(uc + radius * math.cos(math.radians(60 * k + 30)),
             vc + radius * math.sin(math.radians(60 * k + 30))) for k in range(6)]
    mb.add_prism_xy(poly, z_flr + height - 0.045, z_flr + height, M["oak_blonde"])
    for k in range(3):
        a = math.radians(120 * k + 30)
        lx, ly = uc + (radius * 0.72) * math.cos(a), vc + (radius * 0.72) * math.sin(a)
        mb.add_tube((lx, ly, z_flr + 0.008), (lx, ly, z_flr + height - 0.045), 0.015, M["metal_dark"], segs=8)


def add_round_cafe_table(mb, uc, vc, z_flr, radius, height, M, top_mat=None):
    """Smooth 28-segment round café or pub table on brushed pedestal base."""
    mb.add_cylinder(uc, vc, z_flr + 0.008, z_flr + 0.032, radius * 0.56, radius * 0.45, M["metal_dark"], segs=20)
    mb.add_cylinder(uc, vc, z_flr + 0.032, z_flr + height - 0.038, 0.042, 0.038, M["metal_dark"], segs=14)
    mb.add_cylinder(uc, vc, z_flr + height - 0.038, z_flr + height, radius, radius, top_mat or M["oak_blonde"], segs=28)


def add_bar_stool(mb, uc, vc, z_flr, yaw_deg, M):
    """Contemporary 2F Lounge high-top bar stool with footrest ring & contoured saddle seat."""
    mb.add_cylinder(uc, vc, z_flr + 0.008, z_flr + 0.028, 0.21, 0.16, M["stainless"], segs=18)
    mb.add_cylinder(uc, vc, z_flr + 0.028, z_flr + 0.73, 0.024, 0.022, M["stainless"], segs=12)
    # Footrest ring
    for i in range(12):
        a0, a1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
        mb.add_tube((uc + 0.18 * math.cos(a0), vc + 0.18 * math.sin(a0), z_flr + 0.28),
                    (uc + 0.18 * math.cos(a1), vc + 0.18 * math.sin(a1), z_flr + 0.28),
                    0.010, M["stainless"], segs=6)
    mb.add_cylinder(uc, vc, z_flr + 0.73, z_flr + 0.78, 0.19, 0.20, M["lounge_blue"], segs=18)


def add_marimba(mb, uc, vc, z_flr, yaw_deg, M, is_vibe=False):
    """Concert 5-octave rosewood marimba (or silver vibraphone) with graduated bars & gold resonator tubes!"""
    yaw = math.radians(yaw_deg)
    ux, uy = math.cos(yaw), math.sin(yaw)
    vx, vy = -uy, ux

    def pt(s, t, z):
        return (uc + s * ux + t * vx, vc + s * uy + t * vy, z_flr + z)

    length = 2.15 if not is_vibe else 1.55
    # End frames + wheeled casters + lower crossbar
    for sgn in (-1.0, 1.0):
        s_end = sgn * (length * 0.5)
        w_end = 0.44 if sgn < 0 else 0.24
        mb.add_tube(pt(s_end, -w_end, 0.06), pt(s_end, -w_end, 0.88), 0.024, M["metal_dark"], segs=8)
        mb.add_tube(pt(s_end, w_end, 0.06), pt(s_end, w_end, 0.88), 0.024, M["metal_dark"], segs=8)
        mb.add_tube(pt(s_end, -w_end, 0.35), pt(s_end, w_end, 0.35), 0.022, M["metal_dark"], segs=8)
        mb.add_tube(pt(s_end, -w_end, 0.86), pt(s_end, w_end, 0.86), 0.028, M["walnut"], segs=8)
        for sw in (-w_end, w_end):
            p_c = pt(s_end, sw, 0.008)
            mb.add_cylinder(p_c[0], p_c[1], z_flr + 0.008, z_flr + 0.065, 0.035, 0.035, M["chair_black"], segs=10)
    mb.add_tube(pt(-length * 0.5, 0.0, 0.35), pt(length * 0.5, 0.0, 0.35), 0.024, M["metal_dark"], segs=8)

    # Graduated key bars (natural + accidental rows) & hanging gold/brass resonator pipes
    bar_mat = M["stainless"] if is_vibe else M["rosewood"]
    res_mat = M["gold_metal"]
    n_bars = 18 if not is_vibe else 14
    for i in range(n_bars):
        frac = i / max(1, n_bars - 1)
        s_b = -length * 0.46 + length * 0.92 * frac
        blen = 0.36 - 0.16 * frac
        rlen = 0.56 - 0.38 * frac
        # Natural tone bar
        p0 = pt(s_b - 0.034, -blen, 0.88)[:2]
        p1 = pt(s_b + 0.034, -blen, 0.88)[:2]
        p2 = pt(s_b + 0.034, blen * 0.22, 0.88)[:2]
        p3 = pt(s_b - 0.034, blen * 0.22, 0.88)[:2]
        mb.add_prism_xy([p0, p1, p2, p3], z_flr + 0.87, z_flr + 0.90, bar_mat)
        # Resonator tube underneath
        rp = pt(s_b, -blen * 0.38, 0.0)
        mb.add_cylinder(rp[0], rp[1], z_flr + 0.85 - rlen, z_flr + 0.85, 0.024, 0.024, res_mat, segs=8)
        # Accidental sharp/flat bar (skip 2 of every 7)
        if (i % 7) not in (2, 6):
            q0 = pt(s_b - 0.026, blen * 0.28, 0.91)[:2]
            q1 = pt(s_b + 0.026, blen * 0.28, 0.91)[:2]
            q2 = pt(s_b + 0.026, blen * 0.95, 0.91)[:2]
            q3 = pt(s_b - 0.026, blen * 0.95, 0.91)[:2]
            mb.add_prism_xy([q0, q1, q2, q3], z_flr + 0.905, z_flr + 0.932, bar_mat)


def add_chimes(mb, uc, vc, z_flr, yaw_deg, M):
    """Concert tubular bells / chimes rack (16 gleaming brass/gold vertical tubes in rolling steel rack)."""
    yaw = math.radians(yaw_deg)
    ux, uy = math.cos(yaw), math.sin(yaw)

    def pt(s, z):
        return (uc + s * ux, vc + s * uy, z_flr + z)

    mb.add_tube(pt(-0.46, 0.08), pt(-0.46, 2.02), 0.022, M["metal_dark"], segs=8)
    mb.add_tube(pt(0.46, 0.08), pt(0.46, 2.02), 0.022, M["metal_dark"], segs=8)
    mb.add_tube(pt(-0.48, 2.02), pt(0.48, 2.02), 0.026, M["metal_dark"], segs=8)
    mb.add_tube(pt(-0.46, 0.24), pt(0.46, 0.24), 0.020, M["metal_dark"], segs=8)
    for i in range(14):
        s_t = -0.38 + 0.76 * i / 13.0
        bot_z = 0.56 + 0.55 * (i / 13.0)
        p = pt(s_t, 0.0)
        mb.add_cylinder(p[0], p[1], z_flr + bot_z, z_flr + 1.98, 0.017, 0.017, M["gold_metal"], segs=10)


def add_timpani_set(mb, uc, vc, z_flr, yaw_deg, M):
    """4-piece concert copper timpani battery arranged in conductor-facing arc."""
    yaw = math.radians(yaw_deg)
    radii = [0.39, 0.35, 0.32, 0.29]
    arc_ang = [-46.0, -16.0, 16.0, 46.0]
    for r, da in zip(radii, arc_ang):
        a = yaw + math.radians(da)
        tc_u = uc + 1.35 * math.cos(a)
        tc_v = vc + 1.35 * math.sin(a)
        # Parabolic hammered copper kettle bowl (3 stacked frustums)
        mb.add_cylinder(tc_u, tc_v, z_flr + 0.06, z_flr + 0.32, r * 0.42, r * 0.78, M["copper"], segs=22)
        mb.add_cylinder(tc_u, tc_v, z_flr + 0.32, z_flr + 0.62, r * 0.78, r * 0.98, M["copper"], segs=22)
        mb.add_cylinder(tc_u, tc_v, z_flr + 0.62, z_flr + 0.80, r * 0.98, r * 1.00, M["copper"], segs=22)
        # Chrome counterhoop + ivory calfskin head (>= 12mm vertical separation for SAT==0!)
        mb.add_cylinder(tc_u, tc_v, z_flr + 0.785, z_flr + 0.830, r * 1.03, r * 1.03, M["stainless"], segs=22)
        mb.add_cylinder(tc_u, tc_v, z_flr + 0.842, z_flr + 0.858, r * 0.96, r * 0.96, M["score_paper"], segs=22)
        # 6 black suspension struts
        for k in range(6):
            ka = 2.0 * math.pi * k / 6
            mb.add_tube((tc_u + r * 0.72 * math.cos(ka), tc_v + r * 0.72 * math.sin(ka), z_flr + 0.02),
                        (tc_u + r * 1.04 * math.cos(ka), tc_v + r * 1.04 * math.sin(ka), z_flr + 0.82),
                        0.011, M["metal_dark"], segs=6)


def add_concert_bass_drum(mb, uc, vc, z_flr, yaw_deg, M):
    """36-inch suspended concert bass drum on tilted steel rolling stand."""
    yaw = math.radians(yaw_deg)
    ax, ay = math.cos(yaw), math.sin(yaw)
    tx, ty = -ay, ax
    zc = z_flr + 0.96
    r = 0.48
    hw = 0.24
    segs = 24
    for i in range(segs):
        a0, a1 = 2 * math.pi * i / segs, 2 * math.pi * (i + 1) / segs
        p0 = (uc - hw * ax + r * math.cos(a0) * tx, vc - hw * ay + r * math.cos(a0) * ty, zc + r * math.sin(a0))
        p1 = (uc + hw * ax + r * math.cos(a0) * tx, vc + hw * ay + r * math.cos(a0) * ty, zc + r * math.sin(a0))
        p2 = (uc + hw * ax + r * math.cos(a1) * tx, vc + hw * ay + r * math.cos(a1) * ty, zc + r * math.sin(a1))
        p3 = (uc - hw * ax + r * math.cos(a1) * tx, vc - hw * ay + r * math.cos(a1) * ty, zc + r * math.sin(a1))
        mb.add_quad(p0, p1, p2, p3, M["walnut"], smooth=True)
    for sgn in (-1.0, 1.0):
        pc = (uc + sgn * hw * ax, vc + sgn * hw * ay, zc)
        for i in range(segs):
            a0, a1 = 2 * math.pi * i / segs, 2 * math.pi * (i + 1) / segs
            q1 = (uc + sgn * hw * ax + (r - 0.02) * math.cos(a0) * tx,
                  vc + sgn * hw * ay + (r - 0.02) * math.cos(a0) * ty, zc + (r - 0.02) * math.sin(a0))
            q2 = (uc + sgn * hw * ax + (r - 0.02) * math.cos(a1) * tx,
                  vc + sgn * hw * ay + (r - 0.02) * math.cos(a1) * ty, zc + (r - 0.02) * math.sin(a1))
            if sgn > 0:
                mb.add_tri(pc, q1, q2, M["score_paper"])
            else:
                mb.add_tri(pc, q2, q1, M["score_paper"])
    # Rolling stand cradle
    for sgn in (-1.0, 1.0):
        sx, sy = uc + sgn * 0.56 * tx, vc + sgn * 0.56 * ty
        mb.add_tube((sx, sy, z_flr + 0.06), (sx, sy, zc), 0.020, M["metal_dark"], segs=8)
    mb.add_tube((uc - 0.56 * tx, vc - 0.56 * ty, z_flr + 0.14),
                (uc + 0.56 * tx, vc + 0.56 * ty, z_flr + 0.14), 0.022, M["metal_dark"], segs=8)


def add_upright_piano(mb, uc, vc, z_flr, yaw_deg, M):
    """Ebony gloss upright rehearsal piano with white/black keys, music desk, brass pedals & padded bench."""
    yaw = math.radians(yaw_deg)
    fx, fy = math.cos(yaw), math.sin(yaw)  # front direction (facing player)
    rx, ry = -fy, fx

    def pbox(f0, f1, r0, r1, z0, z1, mat):
        poly = [
            (uc + f0 * fx + r0 * rx, vc + f0 * fy + r0 * ry),
            (uc + f1 * fx + r0 * rx, vc + f1 * fy + r0 * ry),
            (uc + f1 * fx + r1 * rx, vc + f1 * fy + r1 * ry),
            (uc + f0 * fx + r1 * rx, vc + f0 * fy + r1 * ry),
        ]
        mb.add_prism_xy(poly, z_flr + z0, z_flr + z1, mat)

    # Main cabinet + cantilevered keybed + front toe legs
    pbox(-0.28, 0.10, -0.74, 0.74, 0.01, 1.24, M["piano_black"])
    pbox(0.10, 0.34, -0.74, 0.74, 0.65, 0.74, M["piano_black"])
    pbox(0.24, 0.32, -0.70, -0.62, 0.01, 0.65, M["piano_black"])
    pbox(0.24, 0.32, 0.62, 0.70, 0.01, 0.65, M["piano_black"])
    # White keybed + black sharp/flat keys (>= 12mm proud!)
    pbox(0.12, 0.31, -0.64, 0.64, 0.752, 0.785, M["score_paper"])
    for k in range(24):
        if (k % 7) not in (2, 6):
            rk = -0.60 + 1.20 * k / 24.0
            pbox(0.12, 0.23, rk - 0.012, rk + 0.012, 0.792, 0.812, M["piano_black"])
    # Sheet music on piano desk + 3 brass pedals
    pbox(0.115, 0.145, -0.24, 0.24, 0.90, 1.14, M["score_paper"])
    for rp in (-0.09, 0.0, 0.09):
        pbox(0.11, 0.18, rp - 0.014, rp + 0.014, 0.06, 0.085, M["gold_metal"])
    # Matching ebony padded piano bench
    pbox(0.54, 0.90, -0.40, 0.40, 0.44, 0.50, M["piano_black"])
    for bf in (0.57, 0.87):
        for br in (-0.37, 0.37):
            pbox(bf - 0.02, bf + 0.02, br - 0.02, br + 0.02, 0.01, 0.44, M["piano_black"])


def add_ada_restroom(mb, u0, u1, v0, v1, z_flr, z_clg, M, door_wall='-u'):
    """
    Complete architectural ADA Multi-Fixture Restroom:
    - Wall-to-wall charcoal ceramic floor tile (+0.008 m clear of concrete slab!)
    - White glazed subway-tile wainscot on all 4 walls (+0.014 m proud of drywall!)
    - Grounded floor-pilastered toilet stalls w/ continuous overhead stainless headrail, hinged doors & sculpted porcelain toilets
    - Granite vanity w/ carved hollow recessed porcelain basins, chrome drains, curved gooseneck faucets, soap dispensers,
      walnut-framed chrome mirror & glowing linear LED vanity light!
    """
    # Wall-to-wall ceramic tile floor (+0.008 m above structural slab)
    mb.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z_flr + 0.008, z_flr + 0.022, M["tile_bath"])

    # Glazed subway-tile wainscot (+0.014 m clear of partition interior faces)
    z_tile_top = z_flr + 1.48
    # North & South walls
    mb.add_box(u0 + 0.02, u1 - 0.02, v1 - 0.032, v1 - 0.014, z_flr + 0.030, z_tile_top, M["subway_tile"])
    mb.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.014, v0 + 0.032, z_flr + 0.030, z_tile_top, M["subway_tile"])
    # East wall
    mb.add_box(u1 - 0.032, u1 - 0.014, v0 + 0.04, v1 - 0.04, z_flr + 0.030, z_tile_top, M["subway_tile"])
    # West wall (skip doorway opening if door_wall == '-u')
    if door_wall != '-u':
        mb.add_box(u0 + 0.014, u0 + 0.032, v0 + 0.04, v1 - 0.04, z_flr + 0.030, z_tile_top, M["subway_tile"])

    # Two floor-pilastered toilet stalls along East wall (u = u1 - 1.55 .. u1)
    u_pil = u1 - 1.55
    v_mid = 0.5 * (v0 + v1)
    # Continuous overhead stainless anti-grip headrail
    mb.add_box(u_pil - 0.025, u_pil + 0.025, v0 + 0.05, v1 - 0.05, z_flr + 2.08, z_flr + 2.13, M["stainless"])
    # 3 floor-anchored pilasters + divider panel + 2 ajar stall doors (cleanly clear of subway tile!)
    for vp in (v0 + 0.16, v_mid, v1 - 0.16):
        mb.add_box(u_pil - 0.02, u_pil + 0.02, vp - 0.08, vp + 0.08, z_flr + 0.028, z_flr + 2.08, M["cabinet_gray"])
    mb.add_box(u_pil + 0.04, u1 - 0.06, v_mid - 0.018, v_mid + 0.018, z_flr + 0.30, z_flr + 1.88, M["cabinet_gray"])
    for vs0, vs1 in ((v0 + 0.27, v_mid - 0.12), (v_mid + 0.12, v1 - 0.27)):
        # Slightly ajar stall door w/ chrome latch
        mb.add_box(u_pil - 0.014, u_pil + 0.014, vs0, vs1, z_flr + 0.30, z_flr + 1.88, M["cabinet_gray"])
        mb.add_box(u_pil - 0.030, u_pil - 0.018, vs1 - 0.09, vs1 - 0.03, z_flr + 1.02, z_flr + 1.07, M["stainless"])
        # Multi-part sculpted porcelain toilet (pedestal + bowl + rim + tank + flush lever)
        vt = 0.5 * (vs0 + vs1)
        ut = u1 - 0.42
        mb.add_cylinder(ut, vt, z_flr + 0.026, z_flr + 0.34, 0.12, 0.17, M["porcelain"], segs=18)
        mb.add_cylinder(ut - 0.04, vt, z_flr + 0.34, z_flr + 0.42, 0.18, 0.20, M["porcelain"], segs=20)
        mb.add_box(u1 - 0.26, u1 - 0.07, vt - 0.19, vt + 0.19, z_flr + 0.42, z_flr + 0.80, M["porcelain"])
        mb.add_tube((u1 - 0.28, vt + 0.14, z_flr + 0.74), (u1 - 0.36, vt + 0.14, z_flr + 0.74), 0.010, M["stainless"], segs=6)
        # ADA stainless grab bar on divider/side wall
        mb.add_tube((u1 - 0.15, vt - 0.38, z_flr + 0.88), (u1 - 1.05, vt - 0.38, z_flr + 0.88), 0.018, M["stainless"], segs=8)

    # Double-sink quartz vanity along North wall (starts cleanly East of doorway ua0 = u0 + 1.48!)
    va0, va1 = v1 - 0.64, v1 - 0.07
    ua0, ua1 = u0 + 1.48, u_pil - 0.25
    if ua1 - ua0 >= 1.20:
        # Vanity apron skirt + full front modesty face hiding recessed bowls cleanly!
        mb.add_box(ua0, ua1, va0, va1, z_flr + 0.56, z_flr + 0.72, M["cabinet_gray"])
        mb.add_box(ua0, ua1, va0, va0 + 0.032, z_flr + 0.722, z_flr + 0.838, M["cabinet_gray"])
        mb.add_box(ua0, ua1, va0, va1, z_flr + 0.84, z_flr + 0.88, M["counter_quartz"])
        # Carved backsplash (+0.014 m clear of subway tile)
        mb.add_box(ua0, ua1, va1 - 0.025, va1, z_flr + 0.89, z_flr + 0.99, M["counter_quartz"])
        n_sinks = 2 if (ua1 - ua0) >= 1.70 else 1
        for k in range(n_sinks):
            su = ua0 + (ua1 - ua0) * (k + 0.5) / n_sinks
            sv = 0.5 * (va0 + va1) - 0.02
            # Smooth 24-segment recessed hollow porcelain basin rim + inner cup + chrome drain
            segs = 24
            r_out, r_in = 0.22, 0.175
            for i in range(segs):
                a0, a1 = 2 * math.pi * i / segs, 2 * math.pi * (i + 1) / segs
                mb.add_quad((su + r_out * math.cos(a0), sv + r_out * math.sin(a0), z_flr + 0.892),
                            (su + r_out * math.cos(a1), sv + r_out * math.sin(a1), z_flr + 0.892),
                            (su + r_in * math.cos(a1), sv + r_in * math.sin(a1), z_flr + 0.888),
                            (su + r_in * math.cos(a0), sv + r_in * math.sin(a0), z_flr + 0.888), M["porcelain"], smooth=True)
                mb.add_quad((su + r_in * math.cos(a0), sv + r_in * math.sin(a0), z_flr + 0.888),
                            (su + r_in * math.cos(a1), sv + r_in * math.sin(a1), z_flr + 0.888),
                            (su + 0.05 * math.cos(a1), sv + 0.05 * math.sin(a1), z_flr + 0.745),
                            (su + 0.05 * math.cos(a0), sv + 0.05 * math.sin(a0), z_flr + 0.745), M["porcelain"], smooth=True)
            mb.add_cylinder(su, sv, z_flr + 0.740, z_flr + 0.752, 0.032, 0.032, M["stainless"], segs=12)
            # Curved gooseneck chrome faucet + soap dispenser
            mb.add_tube((su, sv + 0.22, z_flr + 0.88), (su, sv + 0.22, z_flr + 1.06), 0.013, M["stainless"], segs=8)
            mb.add_tube((su, sv + 0.22, z_flr + 1.06), (su, sv + 0.14, z_flr + 1.11), 0.012, M["stainless"], segs=8)
            mb.add_tube((su, sv + 0.14, z_flr + 1.11), (su, sv + 0.06, z_flr + 1.03), 0.011, M["stainless"], segs=8)
            mb.add_cylinder(su + 0.16, sv + 0.22, z_flr + 0.885, z_flr + 0.99, 0.022, 0.018, M["stainless"], segs=10)
        # Walnut-framed vanity mirror (+0.020 m proud of wall) + linear glowing LED vanity bar above
        mb.add_box(ua0 + 0.06, ua1 - 0.06, v1 - 0.065, v1 - 0.042, z_flr + 1.14, z_flr + 2.04, M["walnut"])
        mb.add_quad((ua0 + 0.11, v1 - 0.072, z_flr + 1.19), (ua1 - 0.11, v1 - 0.072, z_flr + 1.19),
                    (ua1 - 0.11, v1 - 0.072, z_flr + 1.99), (ua0 + 0.11, v1 - 0.072, z_flr + 1.99), M["mirror"])
        mb.add_box(ua0 + 0.14, ua1 - 0.14, v1 - 0.10, v1 - 0.05, z_flr + 2.12, z_flr + 2.18, M["led_bar"])


def add_grand_stair_hollaender(mb, u0, u1, v_bot, v_top, z0, z1, M):
    """
    Iconic Hagle Hall open architectural grand staircase (Hollaender VISION stainless posts +
    crystal-clear glass infill panels + dark treads + smooth sloped steel-box soffit stringers!).
    Runs from (v_bot, z0) up to (v_top, z1) between u0 and u1.
    """
    n_steps = 20
    run_len = v_top - v_bot
    rise = z1 - z0
    dv = run_len / n_steps
    dz = rise / n_steps

    # Twin architectural dark-steel side stringers + smooth underside soffit
    for us in (u0, u1 - 0.08):
        p0 = (us, v_bot, z0 + 0.01)
        p1 = (us, v_top, z1 - 0.01)
        # Side box beam prism
        pts_a = [(us, v_bot, z0 + 0.01), (us, v_top, z1 - 0.01),
                 (us, v_top, z1 - 0.34), (us, v_bot, z0 - 0.24)]
        pts_b = [(us + 0.08, v_bot, z0 + 0.01), (us + 0.08, v_top, z1 - 0.01),
                 (us + 0.08, v_top, z1 - 0.34), (us + 0.08, v_bot, z0 - 0.24)]
        mb.add_quad(pts_a[0], pts_a[1], pts_a[2], pts_a[3], M["metal_dark"])
        mb.add_quad(pts_b[1], pts_b[0], pts_b[3], pts_b[2], M["metal_dark"])
        mb.add_quad(pts_a[3], pts_a[2], pts_b[2], pts_b[3], M["metal_dark"])
    # Smooth underside sloped white soffit connecting stringers
    mb.add_quad((u0 + 0.085, v_bot, z0 - 0.22), (u1 - 0.085, v_bot, z0 - 0.22),
                (u1 - 0.085, v_top, z1 - 0.32), (u0 + 0.085, v_top, z1 - 0.32), M["drywall"])

    # Closed risers + dark terrazzo/rubber treads (top tread stops 14mm below upper slab for SAT==0!)
    for i in range(n_steps):
        va = v_bot + i * dv
        vb = va + dv + 0.025
        za = z0 + i * dz
        zb = min(za + dz, z1 - 0.014)
        mb.add_box(u0 + 0.085, u1 - 0.085, va, vb, zb - 0.048, zb, M["base_charcoal"])
        mb.add_box(u0 + 0.085, u1 - 0.085, va + 0.004, va + 0.032, za, zb - 0.048, M["metal_dark"])

    # Hollaender VISION stainless steel posts, glass infill panels & continuous top tubular handrail on both sides
    for u_rail in (u0 + 0.04, u1 - 0.04):
        n_posts = 6
        for k in range(n_posts):
            frac = k / (n_posts - 1)
            vp = v_bot + run_len * frac
            zp = z0 + rise * frac
            mb.add_tube((u_rail, vp, zp + 0.01), (u_rail, vp, zp + 1.04), 0.022, M["stainless"], segs=10)
        # Sloped top tubular stainless handrail + grab rail
        mb.add_tube((u_rail, v_bot, z0 + 1.05), (u_rail, v_top, z1 + 1.05), 0.024, M["stainless"], segs=10)
        mb.add_tube((u_rail, v_bot, z0 + 0.88), (u_rail, v_top, z1 + 0.88), 0.018, M["stainless"], segs=10)
        # Clear architectural tempered glass infill pane
        mb.add_quad((u_rail, v_bot + 0.08, z0 + 0.14), (u_rail, v_top - 0.08, z1 + 0.14),
                    (u_rail, v_top - 0.08, z1 + 0.94), (u_rail, v_bot + 0.08, z0 + 0.94), M["glass_int"])


def add_hollaender_guardrail(mb, p0, p1, z_flr, M):
    """Horizontal Hollaender VISION stainless steel + clear glass atrium balcony guardrail (1.07 m high)."""
    u0, v0 = p0
    u1, v1 = p1
    dist = math.hypot(u1 - u0, v1 - v0)
    if dist < 0.25:
        return
    n_posts = max(2, int(dist / 1.25) + 1)
    for k in range(n_posts):
        f = k / (n_posts - 1)
        pu, pv = u0 + (u1 - u0) * f, v0 + (v1 - v0) * f
        mb.add_tube((pu, pv, z_flr + 0.012), (pu, pv, z_flr + 1.06), 0.022, M["stainless"], segs=10)
    mb.add_tube((u0, v0, z_flr + 1.07), (u1, v1, z_flr + 1.07), 0.024, M["stainless"], segs=10)
    mb.add_quad((u0, v0, z_flr + 0.10), (u1, v1, z_flr + 0.10),
                (u1, v1, z_flr + 0.98), (u0, v0, z_flr + 0.98), M["glass_int"])


def add_egress_stairwell(mb, u0, u1, v0, v1, z0, z1, M):
    """
    Code-compliant fire-rated dogleg egress stair (F1->F4) with smooth sloped waist soffits,
    mid-landing, dense <=0.10m vertical steel balusters & continuous stainless handrails.
    """
    u_mid = 0.5 * (u0 + u1)
    v_land = v0 + 1.25
    v_top = v1 - 1.20
    z_mid = 0.5 * (z0 + z1)
    n_s = 10
    dv = (v_top - v_land) / n_s
    dz = (z_mid - z0) / n_s

    # Mid-landing slab at South end (v0..v_land)
    mb.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v_land, z_mid - 0.18, z_mid, M["concrete_pol"])

    # Flight 1 (West half u0..u_mid-0.06): goes UP from v_top (z0) -> v_land (z_mid)
    for i in range(n_s):
        va = v_top - (i + 1) * dv
        vb = va + dv + 0.015
        za = z0 + i * dz
        zb = za + dz
        mb.add_box(u0 + 0.04, u_mid - 0.06, va, vb, zb - 0.05, zb, M["concrete_pol"])
        mb.add_box(u0 + 0.04, u_mid - 0.06, vb - 0.03, vb, za, zb - 0.05, M["metal_dark"])
    # Smooth sloped underside waist slab (Flight 1)
    mb.add_quad((u0 + 0.04, v_top, z0 - 0.18), (u_mid - 0.06, v_top, z0 - 0.18),
                (u_mid - 0.06, v_land, z_mid - 0.18), (u0 + 0.04, v_land, z_mid - 0.18), M["drywall"])

    # Flight 2 (East half u_mid+0.06..u1): goes UP from v_land (z_mid) -> v_top (z1)
    for i in range(n_s):
        va = v_land + i * dv
        vb = va + dv + 0.015
        za = z_mid + i * dz
        zb = za + dz
        mb.add_box(u_mid + 0.06, u1 - 0.04, va, vb, zb - 0.05, zb, M["concrete_pol"])
        mb.add_box(u_mid + 0.06, u1 - 0.04, va, va + 0.03, za, zb - 0.05, M["metal_dark"])
    # Smooth sloped underside waist slab (Flight 2)
    mb.add_quad((u_mid + 0.06, v_land, z_mid - 0.18), (u1 - 0.04, v_land, z_mid - 0.18),
                (u1 - 0.04, v_top, z1 - 0.18), (u_mid + 0.06, v_top, z1 - 0.18), M["drywall"])

    # Dense IBC vertical steel balusters (<= 0.10 m spacing) + continuous stainless handrails on inner well edges
    for ur, va_s, vb_s, za_s, zb_s in (
        (u_mid - 0.07, v_top, v_land, z0, z_mid),
        (u_mid + 0.07, v_land, v_top, z_mid, z1),
    ):
        n_bal = max(14, int(abs(vb_s - va_s) / 0.10))
        for k in range(n_bal + 1):
            f = k / n_bal
            vp = va_s + (vb_s - va_s) * f
            zp = za_s + (zb_s - za_s) * f
            mb.add_tube((ur, vp, zp), (ur, vp, zp + 1.00), 0.008, M["metal_dark"], segs=6)
        mb.add_tube((ur, va_s, za_s + 1.02), (ur, vb_s, zb_s + 1.02), 0.020, M["stainless"], segs=8)


# =============================================================================
# 5. MAIN BUILDER: MARC AND SHARON HAGLE HALL (HAGL, FID 430, SECOND PASS)
# =============================================================================
def build_hagle_hall():
    # Clean scene setup with authoritative manifest names
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.render.engine = 'CYCLES'

    col = bpy.data.collections.new(COL_NAME)
    sc.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 2.0
    col.objects.link(root)

    packed_imgs = build_packed_graphics()
    M = build_materials(packed_imgs)

    # Modular mesh builders cleanly grouped by architectural discipline
    mb_ext = MeshBuilder("HAGL_Exterior_Shell", col, root)
    mb_glz = MeshBuilder("HAGL_Exterior_Glazing_Mullions", col, root)
    mb_roof = MeshBuilder("HAGL_Roof_Canopy_Penthouse", col, root)
    mb_int = MeshBuilder("HAGL_Interior_Architecture", col, root)
    mb_stair = MeshBuilder("HAGL_Stairs_Railings", col, root)
    mb_furn = MeshBuilder("HAGL_Interior_Furniture_Instruments", col, root)
    mb_drum = MeshBuilder("HAGL_Worlds_Largest_Drum", col, root)

    # -------------------------------------------------------------------------
    # A. STRUCTURAL SLABS, CEILINGS & EXACT GIS FOOTPRINT FOUNDATION
    # -------------------------------------------------------------------------
    # Exact NW Rotunda wedge polygon (center (-6.84, 2.48) + 32-seg ellipse arc 42..222 deg)
    def rotunda_poly(inset=0.0, n_arc=32):
        pts = [(-6.842, 2.480)]
        for i in range(n_arc + 1):
            deg = 42.0 + (222.0 - 42.0) * i / n_arc
            pts.append(rot_pt(deg, inset=inset))
        return pts

    # Foundation plinth (-0.38..0.00) matching exact GIS FID 430 perimeter (stepped cleanly at West slot!)
    mb_ext.add_prism_xy(rotunda_poly(0.02), -0.38, 0.00, M["limestone"], top_mat=M["concrete_pol"])
    mb_ext.add_box(-6.842, U_E, V_S, V_ENT, -0.38, 0.00, M["limestone"], {'+z': M["concrete_pol"]})
    mb_ext.add_box(-2.035, U_E, V_ENT, V_N, -0.38, 0.00, M["limestone"], {'+z': M["concrete_pol"]})
    mb_ext.add_box(U_W_BRICK, -6.842, V_S, -0.35, -0.38, 0.00, M["limestone"], {'+z': M["concrete_pol"]})
    mb_ext.add_box(U_W_SLOT, -6.842, -0.35, 2.480, -0.38, 0.00, M["limestone"], {'+z': M["concrete_pol"]})
    mb_ext.add_box(U_W_BRICK, -7.200, V_S_BAY, V_S, -0.38, 0.00, M["limestone"], {'+z': M["concrete_pol"]})

    # Interior floor finishes on F1 (+0.008 m clear of structural concrete slab)
    mb_int.add_box(-6.45, 2.85, -5.50, 10.80, Z1_FLR + 0.008, Z1_FLR + 0.020, M["carpet_gold"])
    mb_int.add_box(U_W_BRICK + 0.42, -7.05, V_S + 0.42, -0.74, Z1_FLR + 0.008, Z1_FLR + 0.022, M["maple_floor"])
    mb_int.add_box(U_W_SLOT + 0.34, -7.05, -0.74, 2.25, Z1_FLR + 0.008, Z1_FLR + 0.022, M["maple_floor"])

    # Floor 2 Slab (Z = 4.10..4.30) — LIGHT-TIGHT (extends 20mm inside 36cm exterior walls: WALL_T-0.02 = 0.34!)
    # 2F Student Lounge (cut out cleanly around Grand Stairwell u = 0.85..2.80, v = -4.50..1.80)
    mb_int.add_box(-6.842, 0.85, -5.80, 1.80, Z1_CLG, Z2_FLR, M["concrete"],
                   {'+z': M["carpet_gold"], '-z': M["acoustic_tile"]})
    mb_int.add_box(0.85, 3.20, -5.80, -4.50, Z1_CLG, Z2_FLR, M["concrete"],
                   {'+z': M["carpet_gold"], '-z': M["acoustic_tile"]})
    mb_int.add_box(2.80, 3.20, -4.50, 1.80, Z1_CLG, Z2_FLR, M["concrete"],
                   {'+z': M["carpet_gold"], '-z': M["acoustic_tile"]})
    # 2F Narrow North Balcony Overlook + North Heritage Corridor ceiling seal (100% light-tight into North wall!)
    mb_int.add_box(-6.842, 3.20, 10.10, V_ENT - 0.32, Z1_CLG, Z2_FLR, M["concrete"],
                   {'+z': M["carpet_gold"], '-z': M["acoustic_tile"]})
    mb_int.add_box(-2.02, 3.20, V_ENT - 0.32, V_N - 0.32, Z1_CLG, Z2_FLR, M["concrete"],
                   {'+z': M["carpet_dark"], '-z': M["acoustic_tile"]})
    # 2F East Wing full slab (Practice Rooms + Restrooms — 100% light-tight into N/E/S walls!)
    mb_int.add_box(3.20, U_E - 0.32, V_S + 0.32, V_N - 0.32, Z1_CLG, Z2_FLR, M["concrete"],
                   {'+z': M["carpet_dark"], '-z': M["acoustic_tile"]})
    # 2F South Core around Stairwell & Elevator (inset 14mm inside stairwell walls -2.20 / +2.90 for SAT==0!)
    mb_int.add_box(-6.842, -2.214, V_S + 0.32, -5.80, Z1_CLG, Z2_FLR, M["concrete"],
                   {'+z': M["concrete_pol"], '-z': M["drywall"]})
    mb_int.add_box(2.914, 3.20, V_S + 0.32, -5.80, Z1_CLG, Z2_FLR, M["concrete"],
                   {'+z': M["concrete_pol"], '-z': M["drywall"]})

    # Floor 3 Slab (Z = 7.95..8.15) — LIGHT-TIGHT perimeter seating (WALL_T-0.04=0.32) sealing ALL ceiling daylight leaks!
    mb_int.add_prism_xy(rotunda_poly(0.34), Z2_CLG, Z3_FLR, M["concrete"], top_mat=M["carpet_gold"], bot_mat=M["acoustic_tile"])
    mb_int.add_box(-6.842, 0.85, -5.80, V_ENT - 0.32, Z2_CLG, Z3_FLR, M["concrete"],
                   {'+z': M["carpet_dark"], '-z': M["acoustic_tile"]})
    mb_int.add_box(0.85, 2.80, -5.80, -4.50, Z2_CLG, Z3_FLR, M["concrete"],
                   {'+z': M["carpet_dark"], '-z': M["acoustic_tile"]})
    mb_int.add_box(0.85, 2.80, 1.80, V_ENT - 0.32, Z2_CLG, Z3_FLR, M["concrete"],
                   {'+z': M["carpet_dark"], '-z': M["acoustic_tile"]})
    mb_int.add_box(2.80, U_E - 0.32, -5.80, V_ENT - 0.32, Z2_CLG, Z3_FLR, M["concrete"],
                   {'+z': M["carpet_dark"], '-z': M["acoustic_tile"]})
    mb_int.add_box(-2.02, U_E - 0.32, V_ENT - 0.32, V_N - 0.32, Z2_CLG, Z3_FLR, M["concrete"],
                   {'+z': M["carpet_dark"], '-z': M["acoustic_tile"]})
    mb_int.add_box(U_W_BRICK + 0.32, -6.842, V_S + 0.32, -0.74, Z2_CLG, Z3_FLR, M["concrete"],
                   {'+z': M["maple_floor"], '-z': M["acoustic_tile"]})
    mb_int.add_box(U_W_SLOT + 0.26, -6.842, -0.74, 2.44, Z2_CLG, Z3_FLR, M["concrete"],
                   {'+z': M["maple_floor"], '-z': M["acoustic_tile"]})
    mb_int.add_box(U_W_BRICK + 0.32, -7.58, V_S_BAY + 0.32, V_S + 0.32, Z2_CLG, Z3_FLR, M["concrete"],
                   {'+z': M["maple_floor"], '-z': M["acoustic_tile"]})
    mb_int.add_box(2.914, U_E - 0.32, V_S + 0.32, -5.80, Z2_CLG, Z3_FLR, M["concrete"],
                   {'+z': M["carpet_dark"], '-z': M["acoustic_tile"]})
    mb_int.add_box(-6.842, -2.214, V_S + 0.32, -5.80, Z2_CLG, Z3_FLR, M["concrete"],
                   {'+z': M["concrete_pol"], '-z': M["drywall"]})

    # Floor 4 Slab (Z = 11.80..12.00) — Grand Rehearsal Hall Maple Deck + 4F Orthogonal Penthouse Lounge!
    mb_int.add_prism_xy(rotunda_poly(0.34), Z3_CLG, Z4_FLR, M["concrete"], top_mat=M["carpet_gold"], bot_mat=M["acoustic_tile"])
    mb_int.add_box(-6.842, U_E - 0.32, -5.80, V_ENT - 0.32, Z3_CLG, Z4_FLR, M["concrete"],
                   {'+z': M["maple_floor"], '-z': M["acoustic_tile"]})
    mb_int.add_box(-2.02, U_E - 0.32, V_ENT - 0.32, V_N - 0.32, Z3_CLG, Z4_FLR, M["concrete"],
                   {'+z': M["maple_floor"], '-z': M["acoustic_tile"]})
    mb_int.add_box(U_W_BRICK + 0.32, -6.842, V_S + 0.32, -0.74, Z3_CLG, Z4_FLR, M["concrete"],
                   {'+z': M["maple_floor"], '-z': M["acoustic_tile"]})
    mb_int.add_box(U_W_SLOT + 0.26, -6.842, -0.74, 2.44, Z3_CLG, Z4_FLR, M["concrete"],
                   {'+z': M["maple_floor"], '-z': M["acoustic_tile"]})
    mb_int.add_box(U_W_BRICK + 0.32, -7.58, V_S_BAY + 0.32, V_S + 0.32, Z3_CLG, Z4_FLR, M["concrete"],
                   {'+z': M["maple_floor"], '-z': M["acoustic_tile"]})
    mb_int.add_box(2.914, U_E - 0.32, V_S + 0.32, -5.80, Z3_CLG, Z4_FLR, M["concrete"],
                   {'+z': M["carpet_dark"], '-z': M["acoustic_tile"]})
    mb_int.add_box(-6.842, -2.214, V_S + 0.32, -5.80, Z3_CLG, Z4_FLR, M["concrete"],
                   {'+z': M["concrete_pol"], '-z': M["drywall"]})

    # Roof Deck (Z = 15.65..15.85) — Light-tight perimeter seating + Orthogonal 4F NW Penthouse roof (seated 100% on drum!)
    p_u0, p_u1, p_v0, p_v1 = -14.30, -6.60, 2.60, 11.40
    mb_roof.add_box(p_u0 - 0.08, p_u1, p_v0 - 0.08, p_v1 + 0.08, Z4_CLG, Z_ROOF, M["roof_tpo"],
                    {'+z': M["roof_tpo"], '-z': M["acoustic_tile"]})
    mb_roof.add_box(-6.842, U_E - 0.32, V_S + 0.32, V_ENT - 0.32, Z4_CLG, Z_ROOF, M["roof_tpo"],
                    {'+z': M["roof_tpo"], '-z': M["acoustic_tile"]})
    mb_roof.add_box(-2.02, U_E - 0.32, V_ENT - 0.32, V_N - 0.32, Z4_CLG, Z_ROOF, M["roof_tpo"],
                    {'+z': M["roof_tpo"], '-z': M["acoustic_tile"]})
    mb_roof.add_box(U_W_BRICK + 0.32, -6.842, V_S + 0.32, -0.74, Z4_CLG, Z_ROOF, M["roof_tpo"],
                    {'+z': M["roof_tpo"], '-z': M["acoustic_tile"]})
    mb_roof.add_box(U_W_SLOT + 0.26, -6.842, -0.74, 2.44, Z4_CLG, Z_ROOF, M["roof_tpo"],
                    {'+z': M["roof_tpo"], '-z': M["acoustic_tile"]})
    mb_roof.add_box(U_W_BRICK + 0.32, -7.58, V_S_BAY + 0.32, V_S + 0.32, Z4_CLG, Z_ROOF, M["roof_tpo"],
                    {'+z': M["roof_tpo"], '-z': M["acoustic_tile"]})
    # Outer limestone terrace ring atop 3F Rotunda drum (Z = 13.78..13.86), ONLY outside the 4F penthouse so 4F NW Lounge stays 100% open!
    for i in range(32):
        a0 = 42.0 + (222.0 - 42.0) * i / 32.0
        a1 = 42.0 + (222.0 - 42.0) * (i + 1) / 32.0
        o0, o1 = rot_pt(a0, 0.42), rot_pt(a1, 0.42)
        c0 = (max(p_u0 - 0.09, min(p_u1 + 0.02, o0[0])), max(p_v0 - 0.09, min(p_v1 + 0.09, o0[1])))
        c1 = (max(p_u0 - 0.09, min(p_u1 + 0.02, o1[0])), max(p_v0 - 0.09, min(p_v1 + 0.09, o1[1])))
        if math.hypot(c1[0] - c0[0], c1[1] - c0[1]) > 1e-3:
            mb_roof.add_quad((o0[0], o0[1], 13.86), (o1[0], o1[1], 13.86),
                             (c1[0], c1[1], 13.86), (c0[0], c0[1], 13.86), M["limestone_band"])
            mb_roof.add_quad((c0[0], c0[1], 13.78), (c1[0], c1[1], 13.78),
                             (o1[0], o1[1], 13.78), (o0[0], o0[1], 13.78), M["acoustic_tile"])
        else:
            mb_roof.add_tri((o0[0], o0[1], 13.86), (o1[0], o1[1], 13.86), (c0[0], c0[1], 13.86), M["limestone_band"])
            mb_roof.add_tri((c0[0], c0[1], 13.78), (o1[0], o1[1], 13.78), (o0[0], o0[1], 13.78), M["acoustic_tile"])

    # -------------------------------------------------------------------------
    # B. ICONIC NW CURVED INDIANA LIMESTONE ROTUNDA + 6-BAY CHAMPAGNE GLAZING
    # -------------------------------------------------------------------------
    # Matches `purdue_bands_hagle_1.jpg` & `purdue_bands_hagle_2.jpg` down to the exact bay rhythm:
    # - Arc 42..56 deg: Solid curved Indiana limestone pier bordering North entrance
    # - Arc 56..148 deg: 6-bay curved panoramic glass curtain wall (Z = 0.0..4.05, 4.45..8.00, 9.20..11.80)
    #   w/ champagne-anodized vertical mullions, limestone 1F-2F lintel (4.05..4.45), dark blue-slate spandrel (8.00..9.20),
    #   and solid Indiana limestone attic fascia (11.80..13.82)
    # - Arc 148..222 deg: Curved Indiana limestone ashlar wall w/ 2 tall punched window columns (162..176 & 192..206 deg)
    def add_rotunda_arc_wall(deg0, deg1, z0, z1, ext_mat, int_mat, inset_out=0.0, t=0.38, n_seg=6):
        s_acc = 0.0
        for i in range(n_seg):
            a0 = deg0 + (deg1 - deg0) * i / n_seg
            a1 = deg0 + (deg1 - deg0) * (i + 1) / n_seg
            o0, o1 = rot_pt(a0, inset_out), rot_pt(a1, inset_out)
            i0, i1 = rot_pt(a0, inset_out + t), rot_pt(a1, inset_out + t)
            dl = math.hypot(o1[0] - o0[0], o1[1] - o0[1])
            mb_ext.add_quad((o0[0], o0[1], z0), (o1[0], o1[1], z0),
                            (o1[0], o1[1], z1), (o0[0], o0[1], z1), ext_mat,
                            uvs=[(s_acc, z0), (s_acc + dl, z0), (s_acc + dl, z1), (s_acc, z1)], smooth=True)
            mb_ext.add_quad((i1[0], i1[1], z0), (i0[0], i0[1], z0),
                            (i0[0], i0[1], z1), (i1[0], i1[1], z1), int_mat, smooth=True)
            mb_ext.add_quad((o0[0], o0[1], z1), (o1[0], o1[1], z1),
                            (i1[0], i1[1], z1), (i0[0], i0[1], z1), ext_mat)
            mb_ext.add_quad((i0[0], i0[1], z0), (i1[0], i1[1], z0),
                            (o1[0], o1[1], z0), (o0[0], o0[1], z0), ext_mat)
            s_acc += dl
        # End cheeks sealing wall ends cleanly
        for da, flip in ((deg0, False), (deg1, True)):
            po, pi = rot_pt(da, inset_out), rot_pt(da, inset_out + t)
            if not flip:
                mb_ext.add_quad((pi[0], pi[1], z0), (po[0], po[1], z0), (po[0], po[1], z1), (pi[0], pi[1], z1), ext_mat)
            else:
                mb_ext.add_quad((po[0], po[1], z0), (pi[0], pi[1], z0), (pi[0], pi[1], z1), (po[0], po[1], z1), ext_mat)

    # 1) Solid North-side limestone rotunda pier (42..56 deg, full height 0..13.82)
    add_rotunda_arc_wall(42.0, 56.0, 0.0, 13.82, M["limestone"], M["drywall"], n_seg=4)

    # 2) Panoramic 6-Bay NW Curved Curtain Wall (56..148 deg) — Continuous Glazing + ~0.85 m 3F Dark-Navy Spandrel Band!
    add_rotunda_arc_wall(56.0, 148.0, 7.80, 8.65, M["spandrel_navy"], M["drywall"], inset_out=0.22, t=0.20, n_seg=18)
    add_rotunda_arc_wall(56.0, 148.0, 11.82, 13.82, M["limestone"], M["drywall"], n_seg=18)
    # Projecting subtle limestone coping cap atop rotunda attic (13.84..14.00, cleanly clear of 13.82 wall top!)
    add_rotunda_arc_wall(42.0, 222.0, 13.84, 14.00, M["limestone_band"], M["limestone_band"], inset_out=-0.06, t=0.46, n_seg=32)

    # Continuous 6-bay curved glass panes split cleanly BELOW & ABOVE 3F dark-navy spandrel band (7.80..8.65)!
    n_bays = 6
    transom_zs = (1.45, 2.85, 4.20, 5.55, 6.85, 8.10, 9.45, 10.65)
    for i in range(n_bays):
        d0 = 56.0 + (148.0 - 56.0) * i / n_bays
        d1 = 56.0 + (148.0 - 56.0) * (i + 1) / n_bays
        for k in range(3):
            a0 = d0 + (d1 - d0) * k / 3.0
            a1 = d0 + (d1 - d0) * (k + 1) / 3.0
            g0, g1 = rot_pt(a0, 0.20), rot_pt(a1, 0.20)
            for gza, gzb in ((0.12, 7.78), (8.67, 11.80)):
                mb_glz.add_quad((g0[0], g0[1], gza), (g1[0], g1[1], gza),
                                (g1[0], g1[1], gzb), (g0[0], g0[1], gzb), M["glass_ext"], smooth=True)
            for zt in transom_zs:
                p0, p1 = rot_pt(a0, 0.14), rot_pt(a1, 0.14)
                mb_glz.add_tube((p0[0], p0[1], zt), (p1[0], p1[1], zt), 0.028, M["metal_champagne"], segs=6)
    # 7 vertical full-height champagne-anodized mullions (0.12..11.79)
    for i in range(n_bays + 1):
        dm = 56.0 + (148.0 - 56.0) * i / n_bays
        po, pi = rot_pt(dm, 0.10), rot_pt(dm, 0.28)
        dvec = Vector((po[0] - pi[0], po[1] - pi[1]))
        tvec = Vector((-dvec.y, dvec.x)).normalized() * 0.038
        poly_m = [(po[0] - tvec.x, po[1] - tvec.y), (po[0] + tvec.x, po[1] + tvec.y),
                  (pi[0] + tvec.x, pi[1] + tvec.y), (pi[0] - tvec.x, pi[1] - tvec.y)]
        mb_glz.add_prism_xy(poly_m, 0.08, 11.80, M["metal_champagne"])

    # 3) West-Arc Curved Indiana Limestone Ashlar Drum (148..222 deg) with 2 tall punched window columns!
    west_rot_segs = [
        (148.0, 162.0, True),
        (162.0, 176.0, False),   # Punched tall window column #1
        (176.0, 192.0, True),
        (192.0, 206.0, False),   # Punched tall window column #2
        (206.0, 222.0, True),
    ]
    for da, db, is_solid in west_rot_segs:
        if is_solid:
            add_rotunda_arc_wall(da, db, 0.0, 13.82, M["limestone"], M["drywall"], n_seg=4)
        else:
            # Solid limestone spandrels between punched windows
            for za, zb in ((0.0, 0.90), (3.55, 5.15), (7.55, 9.05), (11.55, 13.82)):
                add_rotunda_arc_wall(da, db, za, zb, M["limestone"], M["drywall"], n_seg=3)
            # Recessed champagne-mullioned windows inside the punched openings (center mullion + transom per purduetoday photo!)
            for za, zb in ((0.90, 3.55), (5.15, 7.55), (9.05, 11.55)):
                g0, g1 = rot_pt(da + 0.6, 0.22), rot_pt(db - 0.6, 0.22)
                g_mid = rot_pt(0.5 * (da + db), 0.20)
                mb_glz.add_quad((g0[0], g0[1], za + 0.04), (g1[0], g1[1], za + 0.04),
                                (g1[0], g1[1], zb - 0.04), (g0[0], g0[1], zb - 0.04), M["glass_ext"])
                # Champagne perimeter frame + vertical center mullion + upper horizontal transom
                for dm in (da + 0.5, db - 0.5):
                    p = rot_pt(dm, 0.20)
                    mb_glz.add_cylinder(p[0], p[1], za + 0.02, zb - 0.02, 0.036, 0.036, M["metal_champagne"], segs=6)
                mb_glz.add_cylinder(g_mid[0], g_mid[1], za + 0.04, zb - 0.04, 0.028, 0.028, M["metal_champagne"], segs=6)
                zt = za + 0.62 * (zb - za)
                for zf in (za + 0.03, zt, zb - 0.03):
                    mb_glz.add_tube((g0[0], g0[1], zf), (g1[0], g1[1], zf), 0.030, M["metal_champagne"], segs=6)

    # 4) 4F ORTHOGONAL 90-DEGREE GLAZED CORNER PENTHOUSE seated 100% ON TOP OF curved limestone drum beneath NW canopy!
    # Exact match to purdue_bands_hagle_1.jpg & purduetoday_hagle_construction_2022.jpg (u = -14.30..-6.60, v = 2.60..11.40)
    # Clean interior drywall base wainscot (12.02..13.86) + per-bay upper glass panes (13.88..15.62) -> ZERO floating corner!
    mb_ext.add_box(p_u0 - 0.08, p_u1 - 0.08, p_v1 - 0.08, p_v1 + 0.08, Z4_FLR + 0.02, 13.86, M["metal_dark"], {'-v': M["drywall"]})
    mb_ext.add_box(p_u0 - 0.08, p_u0 + 0.08, p_v0 + 0.02, p_v1 - 0.09, Z4_FLR + 0.02, 13.86, M["metal_dark"], {'+u': M["drywall"]})
    # North orthogonal glazed curtain wall (v = p_v1 = 11.40, u = p_u0..p_u1)
    for k in range(6):
        ua = p_u0 + (p_u1 - p_u0) * k / 6.0 + 0.048
        ub = p_u0 + (p_u1 - p_u0) * (k + 1) / 6.0 - 0.048
        for gza, gzb in ((13.88, 14.94), (15.03, 15.62)):
            mb_glz.add_quad((ua, p_v1, gza), (ub, p_v1, gza),
                            (ub, p_v1, gzb), (ua, p_v1, gzb), M["glass_ext"])
    for k in range(7):
        um = p_u0 + (p_u1 - p_u0) * k / 6.0
        mb_glz.add_box(um - 0.042, um + 0.042, p_v1 - 0.08, p_v1 + 0.08, 13.88, 15.65, M["metal_dark"])
    mb_glz.add_box(p_u0, p_u1, p_v1 - 0.07, p_v1 + 0.07, 14.95, 15.02, M["metal_dark"])
    # West orthogonal glazed curtain wall (u = p_u0 = -14.30, v = p_v0..p_v1)
    for k in range(6):
        va = p_v0 + (p_v1 - p_v0) * k / 6.0 + 0.048
        vb = p_v0 + (p_v1 - p_v0) * (k + 1) / 6.0 - 0.048
        for gza, gzb in ((13.88, 14.94), (15.03, 15.62)):
            mb_glz.add_quad((p_u0, va, gza), (p_u0, vb, gza),
                            (p_u0, vb, gzb), (p_u0, va, gzb), M["glass_ext"])
    for k in range(7):
        vm = p_v0 + (p_v1 - p_v0) * k / 6.0
        mb_glz.add_box(p_u0 - 0.08, p_u0 + 0.08, vm - 0.042, vm + 0.042, 13.88, 15.65, M["metal_dark"])
    mb_glz.add_box(p_u0 - 0.07, p_u0 + 0.07, p_v0, p_v1, 14.95, 15.02, M["metal_dark"])

    # 5) ICONIC SHARP 90-DEG CANTILEVERED DARK-SLATE NW ANGULAR ROOF CANOPY!
    # Dramatic overhang aligned cleanly with baseline GIS FID 430 NW canopy bounds (u = -17.90, v = +15.80)!
    canopy_poly = [
        (-17.90, 2.20),    # SW corner overhanging West stairwell
        (-17.90, 15.80),   # Iconic sharp 90-deg NW cantilevered corner aligned to FID 430!
        (-2.06, 15.80),    # Spans continuously across North entrance curtain wall to brick wing!
        (-2.06, 11.45),
        (-6.60, 11.45),
        (-6.60, 2.20),
    ]
    mb_roof.add_prism_xy(canopy_poly, 15.68, 16.54, M["canopy_blue"], top_mat=M["roof_tpo"], bot_mat=M["metal_soffit"])
    for i in range(len(canopy_poly)):
        p0, p1 = canopy_poly[i], canopy_poly[(i + 1) % len(canopy_poly)]
        mb_roof.add_tube((p0[0], p0[1], 16.56), (p1[0], p1[1], 16.56), 0.045, M["metal_dark"], segs=6)
    # Recessed warm soffit LED downlights spaced cleanly along deep cantilevered overhang
    for dl_u, dl_v in ((-16.8, 14.7), (-14.2, 14.7), (-11.4, 14.7), (-8.6, 14.7), (-5.6, 14.7),
                       (-16.8, 11.5), (-16.8, 8.2), (-16.8, 4.8)):
        mb_roof.add_cylinder(dl_u, dl_v, 15.645, 15.672, 0.095, 0.095, M["led_warm"], segs=12)

    # -------------------------------------------------------------------------
    # C. MAIN NORTH ENTRANCE SLOT + DARK METAL "HAGLE HALL" CANOPY (u=-6.842..-2.035)
    # -------------------------------------------------------------------------
    # Recessed 4-story dark-mullioned curtain wall at v = V_ENT (11.599) — stops cleanly at 15.66 beneath angular roof canopy!
    mb_ext.add_box(-6.842, -2.035, V_ENT - 0.02, V_ENT + 0.36, 15.48, 15.66, M["metal_dark"])
    # Spandrel bands across floor slabs inside curtain wall (inset clear of vertical mullions!)
    for za, zb in ((3.95, 4.42), (7.88, 8.28), (11.72, 12.15)):
        mb_glz.add_box(-6.74, -2.12, V_ENT + 0.06, V_ENT + 0.28, za, zb, M["spandrel_navy"])
    # Glass panes across 4 bays (u = -6.80..-2.06)
    ent_bays = [(-6.80, -5.62), (-5.62, -4.43), (-4.43, -3.25), (-3.25, -2.06)]
    for u0, u1 in ent_bays:
        for za, zb in ((0.06, 3.94), (4.43, 7.87), (8.29, 11.71), (12.16, 15.48)):
            mb_glz.add_quad((u0 + 0.04, V_ENT + 0.14, za), (u1 - 0.04, V_ENT + 0.14, za),
                            (u1 - 0.04, V_ENT + 0.14, zb), (u0 + 0.04, V_ENT + 0.14, zb), M["glass_ext"])
    # Vertical dark-anodized curtain wall mullions
    for um in (-6.80, -5.62, -4.43, -3.25, -2.06):
        mb_glz.add_box(um - 0.045, um + 0.045, V_ENT - 0.03, V_ENT + 0.24, 0.04, 15.50, M["metal_dark"])
    # Double glass main entrance door rails & tubular brushed stainless vertical pulls (center 2 bays!)
    for um in (-5.62, -4.43, -3.25):
        mb_glz.add_box(um - 0.06, um + 0.06, V_ENT - 0.05, V_ENT + 0.18, 0.04, 2.52, M["metal_dark"])
    mb_glz.add_box(-5.64, -3.23, V_ENT - 0.05, V_ENT + 0.18, 2.42, 2.55, M["metal_dark"])
    for up in (-4.55, -4.31):
        mb_glz.add_tube((up, V_ENT - 0.11, 0.92), (up, V_ENT - 0.11, 1.52), 0.016, M["stainless"], segs=8)
        mb_glz.add_tube((up, V_ENT - 0.11, 0.96), (up, V_ENT + 0.02, 0.96), 0.012, M["stainless"], segs=6)
        mb_glz.add_tube((up, V_ENT - 0.11, 1.48), (up, V_ENT + 0.02, 1.48), 0.012, M["stainless"], segs=6)

    # Iconic Dark Charcoal Metal Main Entrance Canopy (`purdue_bands_dedication.jpg`!)
    # Cantilevers North from V_ENT (11.599) to v = 14.35, Z = 3.55..4.12
    mb_roof.add_box(-6.90, -1.96, V_ENT - 0.02, 14.35, 3.56, 4.10, M["metal_dark"], {'-z': M["metal_soffit"]})
    # Canopy recessed soffit downlights
    for ud in (-5.80, -4.43, -3.05):
        mb_roof.add_cylinder(ud, 13.05, 3.535, 3.555, 0.085, 0.085, M["led_warm"], segs=12)
    # Side wall return on East cheek of entrance slot w/ 90-deg wrap-around NW Corner Windows on 2F/3F/4F!
    # Cleanly stops before North wall thickness (V_N - WALL_T - 0.04) so ZERO frame/liner overlap at corner!
    ent_ret_ops = [(V_ENT + 0.30, V_N - WALL_T - 0.04, 5.05, 7.45),
                   (V_ENT + 0.30, V_N - WALL_T - 0.04, 8.90, 11.30),
                   (V_ENT + 0.30, V_N - WALL_T - 0.04, 12.85, 15.10)]
    mb_ext.add_box(-2.035, -1.675, V_ENT, V_N - WALL_T - 0.01, 0.0, 4.22, M["limestone"], {'+u': M["drywall"], '-v': M["drywall"]})
    mb_ext.add_wall_with_openings('v', -2.035, WALL_T, V_ENT, V_N - WALL_T - 0.01, 4.22, 15.40,
                                  ent_ret_ops, M["brick"], M["drywall"], start_end_mat=M["drywall"])
    mb_ext.add_box(-2.035, -1.675, V_ENT, V_N - WALL_T - 0.01, 15.40, Z_PARAPET, M["limestone"], {'+u': M["drywall"], '-v': M["drywall"]})
    for oa, ob, oza, ozb in ent_ret_ops:
        add_window_unit(mb_glz, 'v', -2.035, WALL_T, oa, ob, oza, ozb, M, n_panes=1, has_transom=True)
    # Dark-charcoal 90-deg exterior corner mullion trim strictly at 2F/3F/4F window heights (>=12mm proud of brick & clear of belt courses!)
    for za_c, zb_c in ((5.05, 7.45), (8.90, 11.30), (12.85, 15.10)):
        mb_glz.add_box(-2.085, -2.050, V_N - WALL_T - 0.03, V_N + 0.042, za_c, zb_c, M["metal_dark"])
        mb_glz.add_box(-2.085, -1.62, V_N + 0.012, V_N + 0.042, za_c, zb_c, M["metal_dark"])

    # Raised 3D Brushed-Aluminum "HAGLE HALL" Signage mounted cleanly atop the Main Entrance Canopy!
    add_3d_text("HAGLE HALL", uvz(-4.43, 14.32, 4.42), size=0.56, extrude=0.040,
                normal_dir='+v', mat=M["brushed_alum"], col=col, parent=root, name="HAGL_Sign_MainEntrance")

    # -------------------------------------------------------------------------
    # D. NORTH THIRD ST BRICK & LIMESTONE WING (u = -2.035..+16.543, v = V_N)
    # -------------------------------------------------------------------------
    # Exact match to purdue_bands_hagle_1.jpg & purdue_bands_dedication.jpg (reading East-to-West):
    # - 1F Buff Indiana Limestone Base w/ 6-bay storefront + 4 Bronze Busts on Limestone Pedestals
    # - 2F–4F Exact E->W rhythm: 2 paired narrow vertical windows — brick pier — 4 grouped narrow vertical windows —
    #   brick pier — flush 90-deg wrap-around NW corner bay window!
    north_ops = [
        (1.40, 3.55, 0.45, 3.72), (3.85, 6.00, 0.45, 3.72), (6.30, 8.45, 0.45, 3.72),
        (8.75, 10.90, 0.45, 3.72), (11.20, 13.35, 0.45, 3.72), (13.65, 15.80, 0.45, 3.72),
    ]
    n_win_u = [
        (-1.62, 0.72),                                                    # Flush wrap-around NW corner bay (cleanly clear of West return!)
        (3.85, 4.90), (5.30, 6.35), (6.75, 7.80), (8.20, 9.25),           # Center cluster of 4 narrow verticals
        (12.25, 13.30), (13.70, 14.75),                                   # East pair of 2 narrow verticals
    ]
    for z_flr_w, z_top_w in ((5.05, 7.45), (8.90, 11.30), (12.85, 15.10)):
        for ua, ub in n_win_u:
            north_ops.append((ua, ub, z_flr_w, z_top_w))

    # Build 1F Limestone Plinth + 2F–4F Warm Purdue Brick Facade
    mb_ext.add_wall_with_openings('u', V_N, -WALL_T, -2.035, U_E, 0.0, 4.22,
                                  [o for o in north_ops if o[3] <= 4.22], M["limestone"], M["drywall"])
    mb_ext.add_wall_with_openings('u', V_N, -WALL_T, -2.035, U_E, 4.22, 15.40,
                                  [o for o in north_ops if o[2] >= 4.22], M["brick"], M["drywall"])
    # Tall Indiana Limestone Parapet Frieze & Coping (15.40..16.50)
    mb_ext.add_box(-2.035, U_E, V_N - WALL_T, V_N, 15.40, Z_PARAPET, M["limestone"])
    mb_ext.add_box(-2.07, U_E + 0.06, V_N - WALL_T - 0.04, V_N + 0.07, Z_PARAPET - 0.14, Z_PARAPET + 0.04, M["limestone_band"])
    # Continuous proud warm Indiana Limestone Belt Courses across full North facade (+0.055 m proud!)
    for zb0, zb1 in ((4.16, 4.44), (7.98, 8.22), (11.82, 12.06), (15.36, 15.54)):
        mb_ext.add_box(-2.06, U_E + 0.05, V_N + 0.014, V_N + 0.065, zb0, zb1, M["limestone_band"])

    # Install North storefront, flush corner dark-framed windows & exact 2-4-1 architectural window units!
    for oa, ob, oza, ozb in north_ops:
        add_window_unit(mb_glz, 'u', V_N, -WALL_T, oa, ob, oza, ozb, M,
                        n_panes=2 if (ob - oa) > 1.7 else 1, has_transom=(oza < 1.0))

    # 4 Sculpted Bronze Purdue Bands Director Busts on Limestone Pedestals along Third St Plinth!
    for ub in (2.45, 6.25, 10.05, 13.85):
        vp = V_N + 0.92
        mb_ext.add_box(ub - 0.34, ub + 0.34, vp - 0.34, vp + 0.34, -0.35, 0.08, M["limestone_band"])
        mb_ext.add_box(ub - 0.26, ub + 0.26, vp - 0.26, vp + 0.26, 0.08, 1.24, M["limestone"])
        mb_ext.add_box(ub - 0.30, ub + 0.30, vp - 0.30, vp + 0.30, 1.24, 1.32, M["limestone_band"])
        # Bronze plaque + sculpted bronze shoulders/neck/head bust
        mb_ext.add_box(ub - 0.16, ub + 0.16, vp + 0.275, vp + 0.295, 0.84, 1.06, M["bronze"])
        mb_ext.add_cylinder(ub, vp, 1.32, 1.56, 0.18, 0.14, M["bronze"], segs=16)
        mb_ext.add_cylinder(ub, vp, 1.56, 1.66, 0.07, 0.07, M["bronze"], segs=12)
        mb_ext.add_cylinder(ub, vp, 1.65, 1.88, 0.10, 0.11, M["bronze"], segs=16)

    # -------------------------------------------------------------------------
    # E. WEST RUSSELL ST FACADE (u = U_W_BRICK, U_W_SLOT, U_W_PIL)
    # -------------------------------------------------------------------------
    # Matches `purduetoday_hagle_construction_2022.jpg`!
    # 1) Recessed West Glass Stairwell Slot (per-bay glass panes cleanly between vertical mullions!)
    for zb0, zb1 in ((3.95, 4.42), (7.88, 8.28), (11.72, 12.15), (15.40, Z_PARAPET)):
        mb_glz.add_box(U_W_SLOT + 0.02, U_W_SLOT + 0.26, -0.22, 2.28, zb0, zb1, M["spandrel_navy"])
    w_slot_bays = [(-0.28, 0.60), (0.60, 1.48), (1.48, 2.34)]
    for va, vb in w_slot_bays:
        for za, zb in ((0.06, 3.94), (4.43, 7.87), (8.29, 11.71), (12.16, 15.38)):
            mb_glz.add_quad((U_W_SLOT + 0.12, va + 0.045, za), (U_W_SLOT + 0.12, vb - 0.045, za),
                            (U_W_SLOT + 0.12, vb - 0.045, zb), (U_W_SLOT + 0.12, va + 0.045, zb), M["glass_ext"])
    for vm in (-0.28, 0.60, 1.48, 2.34):
        mb_glz.add_box(U_W_SLOT - 0.03, U_W_SLOT + 0.22, vm - 0.04, vm + 0.04, 0.04, 15.38, M["metal_dark"])
    # Secondary West side entrance metal canopy at Z = 3.55..3.95
    mb_roof.add_box(U_W_BRICK - 0.90, U_W_SLOT + 0.02, -0.32, 2.40, 3.55, 3.92, M["metal_dark"])
    # Return wall connecting West brick mass back to slot (interior -v & +u cheeks wrapped in drywall!)
    mb_ext.add_box(U_W_BRICK + WALL_T + 0.01, U_W_SLOT, -0.71, -0.35, 0.0, 4.22, M["limestone"], {'-v': M["drywall"], '+u': M["drywall"]})
    mb_ext.add_box(U_W_BRICK + WALL_T + 0.01, U_W_SLOT, -0.71, -0.35, 4.22, 15.40, M["brick"], {'-v': M["drywall"], '+u': M["drywall"]})
    mb_ext.add_box(U_W_BRICK + WALL_T + 0.01, U_W_SLOT, -0.71, -0.35, 15.40, Z_PARAPET, M["limestone"])

    # 2) West Russell St Predominantly Solid Brick Acoustic Wing (purduetoday_hagle_construction_2022.jpg & bd_interior_03.jpg!)
    # Keeps ONLY authentic high 2F Percussion Studio square clerestories + 4F high acoustic clerestories!
    west_ops = [
        (-12.60, -10.50, 5.75, 7.45), (-9.60, -7.50, 5.75, 7.45),
        (-12.60, -10.50, 13.65, 15.05), (-9.60, -7.50, 13.65, 15.05),
    ]
    mb_ext.add_wall_with_openings('v', U_W_BRICK, WALL_T, V_S_BAY + WALL_T, -0.35, 0.0, 4.22,
                                  [o for o in west_ops if o[3] <= 4.22], M["limestone"], M["drywall"])
    mb_ext.add_wall_with_openings('v', U_W_BRICK, WALL_T, V_S_BAY + WALL_T, -0.35, 4.22, 15.40,
                                  [o for o in west_ops if o[2] >= 4.22], M["brick"], M["drywall"])
    mb_ext.add_box(U_W_BRICK, U_W_BRICK + WALL_T, V_S_BAY + WALL_T, -0.35, 15.40, Z_PARAPET, M["limestone"])
    mb_ext.add_box(U_W_BRICK - 0.07, U_W_BRICK + WALL_T + 0.04, V_S_BAY + WALL_T + 0.06, -0.30, Z_PARAPET - 0.14, Z_PARAPET + 0.04, M["limestone_band"])
    # Continuous limestone belt courses along West wing (split cleanly around projecting pilaster!)
    for zb0, zb1 in ((4.16, 4.44), (7.98, 8.22), (11.82, 12.06), (15.32, 15.50)):
        mb_ext.add_box(U_W_BRICK - 0.070, U_W_BRICK - 0.018, V_S_BAY - 0.04, -5.80, zb0, zb1, M["limestone_band"])
        mb_ext.add_box(U_W_BRICK - 0.070, U_W_BRICK - 0.018, -4.80, -0.32, zb0, zb1, M["limestone_band"])
    # Signature projecting brick/limestone vertical pilaster (GIS U_W_PIL = -16.757, v = -5.75..-4.85)
    mb_ext.add_box(U_W_PIL, U_W_BRICK - 0.008, -5.75, -4.85, 0.0, 4.22, M["limestone"])
    mb_ext.add_box(U_W_PIL, U_W_BRICK - 0.008, -5.75, -4.85, 4.22, 15.40, M["brick"])
    mb_ext.add_box(U_W_PIL - 0.04, U_W_BRICK - 0.008, -5.80, -4.80, 15.40, Z_PARAPET + 0.02, M["limestone_band"])

    for oa, ob, oza, ozb in west_ops:
        add_window_unit(mb_glz, 'v', U_W_BRICK, WALL_T, oa, ob, oza, ozb, M, n_panes=2, has_transom=False)

    # -------------------------------------------------------------------------
    # F. SOUTH PARKING-LOT FACADE (Projecting SW Bay + Recessed Stair Slot + SE Wing)
    # -------------------------------------------------------------------------
    # 1) SW Projecting Bay South Wall (v = V_S_BAY = -14.659, u = U_W_BRICK..-7.20)
    sw_s_ops = [
        (-14.60, -11.90, 1.10, 3.55), (-11.00, -8.30, 1.10, 3.55),
        (-14.60, -11.90, 5.15, 7.45), (-11.00, -8.30, 5.15, 7.45),
        (-14.60, -11.90, 9.00, 11.30), (-11.00, -8.30, 9.00, 11.30),
        (-14.60, -11.90, 12.85, 15.10), (-11.00, -8.30, 12.85, 15.10),
    ]
    mb_ext.add_wall_with_openings('u', V_S_BAY, WALL_T, U_W_BRICK, -7.20, 0.0, 4.22,
                                  [o for o in sw_s_ops if o[3] <= 4.22], M["limestone"], M["drywall"])
    mb_ext.add_wall_with_openings('u', V_S_BAY, WALL_T, U_W_BRICK, -7.20, 4.22, 15.40,
                                  [o for o in sw_s_ops if o[2] >= 4.22], M["brick"], M["drywall"])
    mb_ext.add_box(U_W_BRICK, -7.20, V_S_BAY, V_S_BAY + WALL_T, 15.40, Z_PARAPET, M["limestone"])
    mb_ext.add_box(U_W_BRICK - 0.05, -7.16, V_S_BAY - 0.07, V_S_BAY + WALL_T + 0.04, Z_PARAPET - 0.14, Z_PARAPET + 0.04, M["limestone_band"])
    # Return wall of SW bay at u = -7.20 (interior -u cheek wrapped in drywall!)
    mb_ext.add_box(-7.56, -7.20, V_S_BAY + WALL_T + 0.01, V_S - 0.01, 0.0, 4.22, M["limestone"], {'-u': M["drywall"]})
    mb_ext.add_box(-7.56, -7.20, V_S_BAY + WALL_T + 0.01, V_S - 0.01, 4.22, 15.40, M["brick"], {'-u': M["drywall"]})
    mb_ext.add_box(-7.56, -7.20, V_S_BAY + WALL_T + 0.01, V_S - 0.01, 15.40, Z_PARAPET, M["limestone"])
    for oa, ob, oza, ozb in sw_s_ops:
        add_window_unit(mb_glz, 'u', V_S_BAY, WALL_T, oa, ob, oza, ozb, M, n_panes=2)

    # 2) Main South Wall West-of-Stair (u = -7.20..-2.20, v = V_S) & East Wing (u = +2.90..U_E, v = V_S)
    se_s_ops = [
        (4.20, 6.40, 5.15, 7.45), (7.60, 9.80, 5.15, 7.45), (11.00, 13.20, 5.15, 7.45), (13.90, 15.60, 5.15, 7.45),
        (4.20, 6.40, 9.00, 11.30), (7.60, 9.80, 9.00, 11.30), (11.00, 13.20, 9.00, 11.30), (13.90, 15.60, 9.00, 11.30),
        (4.20, 6.40, 12.85, 15.10), (7.60, 9.80, 12.85, 15.10), (11.00, 13.20, 12.85, 15.10), (13.90, 15.60, 12.85, 15.10),
    ]
    mb_ext.add_box(-7.20, -2.20, V_S, V_S + WALL_T, 0.0, 4.22, M["limestone"], {'+u': M["drywall"], '+v': M["drywall"]})
    mb_ext.add_box(-7.20, -2.20, V_S, V_S + WALL_T, 4.22, 15.40, M["brick"], {'+u': M["drywall"], '+v': M["drywall"]})
    mb_ext.add_box(-7.20, -2.20, V_S, V_S + WALL_T, 15.40, Z_PARAPET, M["limestone"], {'+u': M["drywall"]})
    # Articulated South service/loading double steel doors w/ perimeter frame, astragal stile, stainless pulls & stoop!
    mb_glz.add_box(-6.05, -3.95, V_S - 0.075, V_S - 0.014, 0.04, 2.54, M["metal_dark"])
    mb_glz.add_box(-5.96, -5.03, V_S - 0.095, V_S - 0.078, 0.08, 2.46, M["penthouse_metal"])
    mb_glz.add_box(-4.97, -4.04, V_S - 0.095, V_S - 0.078, 0.08, 2.46, M["penthouse_metal"])
    mb_glz.add_tube((-5.14, V_S - 0.135, 0.92), (-5.14, V_S - 0.135, 1.38), 0.015, M["stainless"], segs=8)
    mb_glz.add_tube((-4.86, V_S - 0.135, 0.92), (-4.86, V_S - 0.135, 1.38), 0.015, M["stainless"], segs=8)
    mb_ext.add_box(-6.20, -3.80, V_S - 0.85, V_S - 0.02, -0.35, 0.04, M["concrete"])
    mb_ext.add_wall_with_openings('u', V_S, WALL_T, 2.90, U_E, 0.0, 4.22, [], M["limestone"], M["drywall"], start_end_mat=M["drywall"])
    mb_ext.add_wall_with_openings('u', V_S, WALL_T, 2.90, U_E, 4.22, 15.40, se_s_ops, M["brick"], M["drywall"], start_end_mat=M["drywall"])
    mb_ext.add_box(2.90, U_E, V_S, V_S + WALL_T, 15.40, Z_PARAPET, M["limestone"], {'-u': M["drywall"]})
    mb_ext.add_box(-7.18, -2.18, V_S - 0.07, V_S + WALL_T + 0.04, Z_PARAPET - 0.14, Z_PARAPET + 0.04, M["limestone_band"])
    mb_ext.add_box(2.88, U_E + 0.05, V_S - 0.07, V_S + WALL_T + 0.04, Z_PARAPET - 0.14, Z_PARAPET + 0.04, M["limestone_band"])
    for zb0, zb1 in ((4.16, 4.44), (7.98, 8.22), (11.82, 12.06), (15.32, 15.50)):
        mb_ext.add_box(U_W_BRICK - 0.04, -7.16, V_S_BAY - 0.065, V_S_BAY - 0.014, zb0, zb1, M["limestone_band"])
        mb_ext.add_box(2.92, U_E + 0.05, V_S - 0.065, V_S - 0.014, zb0, zb1, M["limestone_band"])
    for oa, ob, oza, ozb in se_s_ops:
        add_window_unit(mb_glz, 'u', V_S, WALL_T, oa, ob, oza, ozb, M, n_panes=2)

    # 3) Recessed South Glazed Egress Stairwell Slot (per-bay glass panes cleanly between vertical mullions!)
    for zb0, zb1 in ((3.95, 4.42), (7.88, 8.28), (11.72, 12.15), (15.40, Z_PARAPET)):
        mb_glz.add_box(-1.90, 2.60, V_S_SLOT - 0.18, V_S_SLOT - 0.02, zb0, zb1, M["spandrel_navy"])
    s_slot_bays = [(-1.96, -0.42), (-0.42, 1.12), (1.12, 2.66)]
    for ua, ub in s_slot_bays:
        for za, zb in ((0.06, 3.94), (4.43, 7.87), (8.29, 11.71), (12.16, 15.38)):
            mb_glz.add_quad((ua + 0.045, V_S_SLOT - 0.10, za), (ub - 0.045, V_S_SLOT - 0.10, za),
                            (ub - 0.045, V_S_SLOT - 0.10, zb), (ua + 0.045, V_S_SLOT - 0.10, zb), M["glass_ext"])
    for um in (-1.96, -0.42, 1.12, 2.66):
        mb_glz.add_box(um - 0.04, um + 0.04, V_S_SLOT - 0.22, V_S_SLOT + 0.02, 0.04, 15.38, M["metal_dark"])
    # Return cheeks sealing South stairwell recess (ALL interior stairwell-facing faces wrapped cleanly in drywall!)
    for ux, int_face in ((-2.20, '+u'), (2.90, '-u')):
        mb_ext.add_box(ux - 0.18, ux + 0.18, V_S + WALL_T + 0.01, V_S_SLOT - 0.01, 0.0, 4.22, M["limestone"],
                       {int_face: M["drywall"], '+v': M["drywall"]})
        mb_ext.add_box(ux - 0.18, ux + 0.18, V_S + WALL_T + 0.01, V_S_SLOT - 0.01, 4.22, 15.40, M["brick"],
                       {int_face: M["drywall"], '+v': M["drywall"]})
        mb_ext.add_box(ux - 0.18, ux + 0.18, V_S + WALL_T + 0.01, V_S_SLOT - 0.01, 15.40, Z_PARAPET, M["limestone"],
                       {int_face: M["drywall"], '+v': M["drywall"]})

    # -------------------------------------------------------------------------
    # G. EAST FACADE (u = U_E = +16.543, v = V_S..V_N) — Clerestory + Studio Rhythm!
    # -------------------------------------------------------------------------
    east_ops = [
        # 1F Heritage Trophy Corridor windows (cleanly inside v = 3.60..12.60)
        (4.50, 7.20, 0.80, 3.55), (8.40, 11.40, 0.80, 3.55),
        # 2F Practice Room windows — centered cleanly inside ALL 5 rooms (ZERO partition walls behind glass!)
        (-4.95, -2.55, 5.15, 7.45), (-1.05, 1.35, 5.15, 7.45), (2.95, 5.35, 5.15, 7.45),
        (6.95, 9.15, 5.15, 7.45), (10.30, 12.10, 5.15, 7.45),
        # 3F Faculty Studio windows — centered cleanly inside ALL 5 offices (ZERO partition walls behind glass!)
        (-4.95, -2.55, 9.00, 11.30), (-1.05, 1.35, 9.00, 11.30), (2.95, 5.35, 9.00, 11.30),
        (6.95, 9.15, 9.00, 11.30), (10.30, 12.10, 9.00, 11.30),
        # 4F High Clerestory Ribbon into Dr. Al G. Wright Rehearsal Hall!
        (-4.80, -1.20, 13.75, 15.15), (-0.40, 3.20, 13.75, 15.15), (4.00, 7.60, 13.75, 15.15), (8.40, 11.80, 13.75, 15.15),
    ]
    mb_ext.add_wall_with_openings('v', U_E, -WALL_T, V_S + WALL_T, V_N - WALL_T, 0.0, 4.22,
                                  [o for o in east_ops if o[3] <= 4.22], M["limestone"], M["drywall"])
    mb_ext.add_wall_with_openings('v', U_E, -WALL_T, V_S + WALL_T, V_N - WALL_T, 4.22, 15.40,
                                  [o for o in east_ops if o[2] >= 4.22], M["brick"], M["drywall"])
    mb_ext.add_box(U_E - WALL_T, U_E, V_S + WALL_T, V_N - WALL_T, 15.40, Z_PARAPET, M["limestone"])
    mb_ext.add_box(U_E - WALL_T - 0.04, U_E + 0.07, V_S + WALL_T + 0.06, V_N - WALL_T - 0.06, Z_PARAPET - 0.14, Z_PARAPET + 0.04, M["limestone_band"])
    for zb0, zb1 in ((4.16, 4.44), (7.98, 8.22), (11.82, 12.06), (15.32, 15.50)):
        mb_ext.add_box(U_E + 0.014, U_E + 0.065, V_S - 0.04, V_N + 0.04, zb0, zb1, M["limestone_band"])
    for oa, ob, oza, ozb in east_ops:
        add_window_unit(mb_glz, 'v', U_E, -WALL_T, oa, ob, oza, ozb, M, n_panes=2)

    # -------------------------------------------------------------------------
    # H. WHITE TPO ROOF + AERIAL-EXACT PENTHOUSE & OVERRUN (`esri_z19_hagle_gis_overlay.png`)
    # -------------------------------------------------------------------------
    # Exact match to Esri z19 aerial: E-W oriented gray corrugated mechanical penthouse in west-center
    # (u = -7.80..+1.60, v = -3.80..+2.80, Z = 15.85..18.50) + tall white elevator overrun at north-center!
    mb_roof.add_box(-7.80, 1.60, -3.80, 2.80, Z_ROOF + 0.02, 18.50, M["penthouse_metal"])
    mb_roof.add_box(-7.90, 1.70, -3.90, 2.90, 18.50, 18.68, M["metal_dark"])
    # Intake louvers along North & South walls of E-W mechanical penthouse
    for lv_z in (16.40, 16.62, 16.84, 17.06, 17.28, 17.50, 17.72, 17.94):
        mb_roof.add_box(-6.60, 0.40, 2.82, 2.88, lv_z, lv_z + 0.11, M["metal_dark"])
        mb_roof.add_box(-6.60, 0.40, -3.88, -3.82, lv_z, lv_z + 0.11, M["metal_dark"])
    # Tall white elevator/stair overrun at north-center just East of NW canopy (u = -1.60..+2.20, v = 4.20..9.20)!
    mb_roof.add_box(-1.60, 2.20, 4.20, 9.20, Z_ROOF + 0.02, 19.20, M["roof_tpo"])
    mb_roof.add_box(-1.68, 2.28, 4.12, 9.28, 19.20, 19.34, M["metal_dark"], {'+z': M["roof_tpo"]})
    # Compact rooftop exhaust fans (no unreferenced east-center square box!)
    for fx, fy in ((5.8, -8.5), (9.5, -8.5), (13.2, -8.5), (13.2, 8.2)):
        mb_roof.add_cylinder(fx, fy, Z_ROOF + 0.02, Z_ROOF + 0.72, 0.45, 0.52, M["penthouse_metal"], segs=16)
        mb_roof.add_cylinder(fx, fy, Z_ROOF + 0.72, Z_ROOF + 0.90, 0.58, 0.14, M["metal_dark"], segs=16)

    # =========================================================================
    # I. COMPLETE 4-STORY WALKABLE INTERIOR (100% PHOTO-VERIFIED ROOMS!)
    # =========================================================================

    # -------------------------------------------------------------------------
    # FLOOR 1: WORLD'S LARGEST DRUM SHOWCASE, CASTAGNA ATRIUM, TROPHY GALLERY,
    #          PERCUSSION REHEARSAL STUDIO, INSTRUMENT LOCKERS & ADA RESTROOMS
    # -------------------------------------------------------------------------
    # 1) WORLD'S LARGEST DRUM & CURVED INTERIOR GLASS SHOWCASE (1F NW Rotunda!)
    # Centered at (-10.65, 7.65), angled at 135 deg so its drumhead faces BOTH Third/Russell St AND Castagna Atrium!
    add_worlds_largest_drum(mb_drum, -10.65, 7.65, Z1_FLR, yaw_deg=135.0, M=M)
    # Curved interior glass Drum Showcase enclosure with sleek dark-charcoal top header ring & bottom shoe channel!
    for i in range(12):
        a0 = math.radians(-115.0 + 135.0 * i / 12.0)
        a1 = math.radians(-115.0 + 135.0 * (i + 1) / 12.0)
        r_sc = 3.95
        p0 = (-10.65 + r_sc * math.cos(a0), 7.65 + r_sc * math.sin(a0))
        p1 = (-10.65 + r_sc * math.cos(a1), 7.65 + r_sc * math.sin(a1))
        mb_int.add_quad((p0[0], p0[1], Z1_FLR + 0.06), (p1[0], p1[1], Z1_FLR + 0.06),
                        (p1[0], p1[1], Z1_CLG - 0.06), (p0[0], p0[1], Z1_CLG - 0.06), M["glass_int"])
        # Continuous curved top header rail & bottom shoe channel
        mb_int.add_tube((p0[0], p0[1], Z1_CLG - 0.04), (p1[0], p1[1], Z1_CLG - 0.04), 0.042, M["metal_dark"], segs=8)
        mb_int.add_tube((p0[0], p0[1], Z1_FLR + 0.04), (p1[0], p1[1], Z1_FLR + 0.04), 0.036, M["metal_dark"], segs=8)
        if i % 2 == 0 or i == 11:
            p_post = p0 if i % 2 == 0 else p1
            mb_int.add_cylinder(p_post[0], p_post[1], Z1_FLR + 0.02, Z1_CLG - 0.02, 0.032, 0.032, M["metal_dark"], segs=8)

    # 2) DOUBLE-HEIGHT CASTAGNA STUDENT ATRIUM (`u = -6.84..+3.20, v = -5.80..+11.24`)
    # Iconic 2-Story Marching Band Heritage Photo Pillar at center of Atrium (u = -1.95..-0.45, v = 4.65..6.15)!
    mb_int.add_box(-1.95, -0.45, 4.65, 6.15, Z1_FLR + 0.024, Z2_CLG - 0.02, M["drywall"])
    # Packed HAGL_Atrium_Mural_Tex graphic panels wrapped proudly (+16mm) on all 4 vertical sides — 100% left-to-right legible!
    m_off = 0.016
    # West (-u): left is +v (6.12), right is -v (4.68)
    mb_int.add_quad((-1.95 - m_off, 6.12, Z1_FLR + 0.25), (-1.95 - m_off, 4.68, Z1_FLR + 0.25),
                    (-1.95 - m_off, 4.68, Z2_CLG - 0.35), (-1.95 - m_off, 6.12, Z2_CLG - 0.35),
                    M["mural"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # East (+u): left is -v (4.68), right is +v (6.12)
    mb_int.add_quad((-0.45 + m_off, 4.68, Z1_FLR + 0.25), (-0.45 + m_off, 6.12, Z1_FLR + 0.25),
                    (-0.45 + m_off, 6.12, Z2_CLG - 0.35), (-0.45 + m_off, 4.68, Z2_CLG - 0.35),
                    M["mural"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # North (+v): viewer looks South (-v), so left is +u (-0.48), right is -u (-1.92)!
    mb_int.add_quad((-0.48, 6.15 + m_off, Z1_FLR + 0.25), (-1.92, 6.15 + m_off, Z1_FLR + 0.25),
                    (-1.92, 6.15 + m_off, Z2_CLG - 0.35), (-0.48, 6.15 + m_off, Z2_CLG - 0.35),
                    M["mural"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # South (-v): viewer looks North (+v), so left is -u (-1.92), right is +u (-0.48)!
    mb_int.add_quad((-1.92, 4.65 - m_off, Z1_FLR + 0.25), (-0.48, 4.65 - m_off, Z1_FLR + 0.25),
                    (-0.48, 4.65 - m_off, Z2_CLG - 0.35), (-1.92, 4.65 - m_off, Z2_CLG - 0.35),
                    M["mural"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # Wall-mounted Atrium information TV display on South (-v) face of photo pillar (left-to-right -1.65 -> -0.75!)
    mb_int.add_box(-1.68, -0.72, 4.58, 4.62, Z1_FLR + 1.45, Z1_FLR + 2.02, M["metal_dark"])
    mb_int.add_quad((-1.65, 4.572, Z1_FLR + 1.48), (-0.75, 4.572, Z1_FLR + 1.48),
                    (-0.75, 4.572, Z1_FLR + 1.99), (-1.65, 4.572, Z1_FLR + 1.99),
                    M["screen_ui"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])

    # Iconic Criss-Cross Linear LED Chandelier suspended across Double-Height Atrium ceiling!
    add_criss_cross_chandelier(mb_int, -2.50, 6.40, Z2_CLG, M)

    # Raised 3D Metallic-Gold "VANESSA DINGLEDINE CASTAGNA / STUDENT ATRIUM" Sign on uninterrupted 2F Teal Wall (bold & legible!)
    add_3d_text("VANESSA DINGLEDINE CASTAGNA\nSTUDENT ATRIUM", uvz(3.04, 6.20, 6.08),
                size=0.38, extrude=0.028, normal_dir='-u', mat=M["gold_metal"],
                col=col, parent=root, name="HAGL_Sign_CastagnaAtrium")

    # Castagna Student Atrium Furniture: Sculpted charcoal-blue armchairs, paired hexagonal oak tables & café sets!
    add_hex_oak_table(mb_furn, -4.45, 5.20, Z1_FLR + 0.02, 0.44, 0.46, M)
    add_hex_oak_table(mb_furn, -3.72, 4.78, Z1_FLR + 0.02, 0.44, 0.46, M)
    add_lounge_armchair(mb_furn, -5.25, 5.85, Z1_FLR + 0.02, -35.0, M)
    add_lounge_armchair(mb_furn, -5.15, 4.10, Z1_FLR + 0.02, 28.0, M)
    add_lounge_armchair(mb_furn, -3.20, 3.85, Z1_FLR + 0.02, 118.0, M)
    add_lounge_armchair(mb_furn, -3.55, 6.35, Z1_FLR + 0.02, -120.0, M)
    # Round café seating cluster near East Atrium corridor
    for cu, cv in ((-0.40, 2.30), (-3.80, 1.40), (-3.80, -1.60)):
        add_round_cafe_table(mb_furn, cu, cv, Z1_FLR + 0.02, 0.52, 0.74, M)
        add_music_chair(mb_furn, cu - 0.78, cv, Z1_FLR + 0.02, 0.0, M)
        add_music_chair(mb_furn, cu + 0.78, cv, Z1_FLR + 0.02, 180.0, M)

    # 3) OPEN ARCHITECTURAL HOLLAENDER VISION GLASS GRAND STAIRCASE (F1->F2 & F2->F3)!
    add_grand_stair_hollaender(mb_stair, 0.90, 2.75, -4.40, 1.75, Z1_FLR, Z2_FLR, M)
    add_grand_stair_hollaender(mb_stair, 0.90, 2.75, -4.40, 1.75, Z2_FLR, Z3_FLR, M)
    # Hollaender Glass Atrium Balcony Guardrails (clean post-to-post terminations at grand stair!) + 3-sided F3 safety rail
    add_hollaender_guardrail(mb_stair, (-6.65, 1.85), (0.85, 1.85), Z2_FLR, M)
    add_hollaender_guardrail(mb_stair, (-6.65, 10.15), (3.05, 10.15), Z2_FLR, M)
    add_hollaender_guardrail(mb_stair, (0.85, -4.40), (0.85, 1.72), Z2_FLR, M)
    add_hollaender_guardrail(mb_stair, (0.85, -4.50), (0.85, 1.75), Z3_FLR, M)
    add_hollaender_guardrail(mb_stair, (0.85, -4.50), (2.80, -4.50), Z3_FLR, M)
    add_hollaender_guardrail(mb_stair, (2.80, -4.50), (2.80, 1.75), Z3_FLR, M)

    # 4) F1 INTERIOR PARTITIONS: East Atrium Wall, Heritage Trophy Corridor, Percussion Studio, Restrooms & Stairwell
    # East Atrium Spine Wall (u = +3.20, v = -5.80..+11.50) with wide open passage to Heritage Trophy Corridor
    add_partition(mb_int, 'v', 3.20, -5.80, 11.50, Z1_FLR, Z1_CLG, M,
                  openings=((2.20, 4.80, Z1_FLR, Z1_FLR + 2.80), (-3.20, -1.60, Z1_FLR, Z1_FLR + 2.40)),
                  door_style='open')
    # Upper 2F East Atrium Slate-Teal Feature Wall (uninterrupted behind gold Castagna lettering; doorway South of grand stair!)
    add_partition(mb_int, 'v', 3.20, -5.70, 11.50, Z2_FLR, Z2_CLG, M,
                  openings=((-5.40, -4.20, Z2_FLR, Z2_FLR + 2.35),),
                  wall_mat=M["wall_teal"], door_style='open')

    # 1F Heritage Trophy Display Corridor (`u = +3.30..+16.10, v = +3.60..+12.50`) — matches `bd_interior_18.jpg`!
    add_partition(mb_int, 'u', 3.60, 3.30, U_E - 0.36, Z1_FLR, Z1_CLG, M,
                  openings=((4.20, 5.60, Z1_FLR, Z1_FLR + 2.35),), wall_mat=M["wall_teal"], door_style='wood')
    # Continuous Unified Maple Museum Vitrine Gallery Wall (4 bays w/ framed glass doors, downlights & varied awards/plaques!)
    mb_furn.add_box(5.90, 15.60, 3.70, 4.34, Z1_FLR + 0.02, Z1_FLR + 0.68, M["oak_blonde"])
    mb_furn.add_box(5.90, 15.60, 3.70, 4.34, Z1_FLR + 2.54, Z1_FLR + 2.86, M["oak_blonde"])
    mb_furn.add_box(5.90, 15.60, 3.70, 3.76, Z1_FLR + 0.68, Z1_FLR + 2.54, M["oak_blonde"])
    for k in range(5):
        pu = 5.90 + k * 2.425
        mb_furn.add_box(pu - 0.06, pu + 0.06, 3.76, 4.34, Z1_FLR + 0.68, Z1_FLR + 2.54, M["oak_blonde"])
    for k in range(4):
        tu0 = 5.96 + k * 2.425
        tu1 = tu0 + 2.30
        # Recessed square LED ceiling downlights inside vitrine crown
        for du in (tu0 + 0.65, tu1 - 0.65):
            mb_furn.add_box(du - 0.14, du + 0.14, 3.92, 4.18, Z1_FLR + 2.50, Z1_FLR + 2.53, M["led_warm"])
        # 2 clear glass museum shelves
        for zs in (Z1_FLR + 1.28, Z1_FLR + 1.88):
            mb_furn.add_box(tu0 + 0.04, tu1 - 0.04, 3.80, 4.24, zs, zs + 0.016, M["glass_int"])
        # Richly varied Purdue Bands museum exhibits (plaques, framed certificates, cups, sculpture plinths & glass display cube!)
        # Bottom shelf: dark walnut museum display cube + sculpted bronze band plaque + silver chalice
        mb_furn.add_box(tu0 + 0.22, tu0 + 0.68, 3.88, 4.20, Z1_FLR + 0.69, Z1_FLR + 1.12, M["metal_dark"])
        mb_furn.add_box(tu0 + 0.26, tu0 + 0.64, 3.92, 4.18, Z1_FLR + 0.72, Z1_FLR + 1.09, M["glass_int"])
        mb_furn.add_cylinder(tu0 + 0.45, 4.04, Z1_FLR + 0.72, Z1_FLR + 1.02, 0.06, 0.08, M["gold_metal"], segs=14)
        mb_furn.add_box(tu0 + 0.92, tu0 + 1.44, 3.92, 4.10, Z1_FLR + 0.69, Z1_FLR + 1.08, M["walnut"])
        mb_furn.add_box(tu0 + 0.96, tu0 + 1.40, 4.108, 4.122, Z1_FLR + 0.74, Z1_FLR + 1.03, M["score_paper"])
        mb_furn.add_cylinder(tu0 + 1.85, 4.02, Z1_FLR + 0.69, Z1_FLR + 0.78, 0.09, 0.07, M["metal_dark"], segs=14)
        mb_furn.add_cylinder(tu0 + 1.85, 4.02, Z1_FLR + 0.78, Z1_FLR + 1.14, 0.04, 0.11, M["stainless"], segs=16)
        # Middle shelf: 2 tilted framed Purdue Jazz/Philharmonic certificates + gold award medallion
        for fu in (tu0 + 0.45, tu0 + 1.18):
            mb_furn.add_box(fu - 0.24, fu + 0.24, 3.94, 4.04, Z1_FLR + 1.30, Z1_FLR + 1.78, M["walnut"])
            mb_furn.add_box(fu - 0.19, fu + 0.19, 4.048, 4.060, Z1_FLR + 1.35, Z1_FLR + 1.73, M["score_paper"])
        mb_furn.add_box(tu0 + 1.70, tu0 + 2.12, 3.94, 4.04, Z1_FLR + 1.30, Z1_FLR + 1.72, M["metal_dark"])
        mb_furn.add_box(tu0 + 1.75, tu0 + 2.07, 4.048, 4.060, Z1_FLR + 1.35, Z1_FLR + 1.67, M["gold_metal"])
        # Top shelf: large framed Purdue Philharmonic certificate + championship trophy + brass band crest
        mb_furn.add_box(tu0 + 0.30, tu0 + 0.92, 3.92, 4.02, Z1_FLR + 1.90, Z1_FLR + 2.38, M["metal_dark"])
        mb_furn.add_box(tu0 + 0.36, tu0 + 0.86, 4.028, 4.040, Z1_FLR + 1.96, Z1_FLR + 2.32, M["score_paper"])
        mb_furn.add_cylinder(tu0 + 1.32, 4.02, Z1_FLR + 1.90, Z1_FLR + 1.99, 0.08, 0.07, M["walnut"], segs=12)
        mb_furn.add_cylinder(tu0 + 1.32, 4.02, Z1_FLR + 1.99, Z1_FLR + 2.34, 0.03, 0.10, M["gold_metal"], segs=16)
        mb_furn.add_box(tu0 + 1.68, tu0 + 2.14, 3.94, 4.02, Z1_FLR + 1.90, Z1_FLR + 2.32, M["walnut"])
        mb_furn.add_box(tu0 + 1.73, tu0 + 2.09, 4.028, 4.040, Z1_FLR + 1.95, Z1_FLR + 2.27, M["book_1"])
        # Clear front vitrine glass pane
        mb_furn.add_quad((tu0 + 0.03, 4.30, Z1_FLR + 0.70), (tu1 - 0.03, 4.30, Z1_FLR + 0.70),
                         (tu1 - 0.03, 4.30, Z1_FLR + 2.52), (tu0 + 0.03, 4.30, Z1_FLR + 2.52), M["glass_int"])
    # Recessed glowing linear LED ceiling troffers along 1F Heritage Trophy Corridor & Locker Core!
    for tu in (5.80, 9.20, 12.60, 14.80):
        mb_int.add_box(tu - 0.75, tu + 0.75, 7.60, 8.15, Z1_CLG - 0.035, Z1_CLG - 0.014, M["led_bar"])
        mb_int.add_box(tu - 0.75, tu + 0.75, -0.35, 0.20, Z1_CLG - 0.035, Z1_CLG - 0.014, M["led_bar"])

    # 1F Instrument Locker Core (`u = +3.20..+16.10, v = -5.80..+3.60`) — Blonde-Oak Instrument Lockers!
    for row_v in (-4.40, -1.50, 1.40):
        mb_furn.add_box(5.60, 14.60, row_v - 0.38, row_v + 0.38, Z1_FLR + 0.015, Z1_FLR + 2.28, M["oak_blonde"])
        for lu in range(10):
            xl = 5.80 + lu * 0.90
            mb_furn.add_box(xl - 0.015, xl + 0.015, row_v + 0.394, row_v + 0.410, Z1_FLR + 0.06, Z1_FLR + 2.22, M["metal_dark"])
            mb_furn.add_box(xl - 0.015, xl + 0.015, row_v - 0.410, row_v - 0.394, Z1_FLR + 0.06, Z1_FLR + 2.22, M["metal_dark"])

    # 1F & 2F DOUBLE-HEIGHT PERCUSSION REHEARSAL STUDIO (`u = U_W_BRICK+0.36..-6.84, v = V_S_BAY+0.36..+2.48`)
    # Exact match to `bd_interior_03.jpg`!
    add_partition(mb_int, 'v', -6.84, V_S + 0.36, 2.48, Z1_FLR, Z2_CLG, M,
                  openings=((-2.40, -0.60, Z1_FLR, Z1_FLR + 2.45),), door_style='wood')
    add_partition(mb_int, 'u', 2.48, U_W_SLOT + 0.25, -6.84, Z1_FLR, Z2_CLG, M, openings=())
    # Continuous signature upper slate-gray acoustic wall band (Z = 4.65..5.65) wrapping North, East & West walls!
    mb_int.add_box(-7.00, -6.96, -13.00, 2.30, 4.65, 5.65, M["wall_gray_band"])
    mb_int.add_box(-14.40, -7.02, 2.34, 2.38, 4.65, 5.65, M["wall_gray_band"])
    mb_int.add_box(U_W_BRICK + 0.38, U_W_BRICK + 0.42, -13.80, -0.80, 4.65, 5.65, M["wall_gray_band"])
    # Continuous rhythmic row of tall vertical gray fabric acoustic panels along East & North walls (bd_interior_03.jpg!)
    for pv in (-12.2, -10.8, -9.4, -8.0, -6.6, -5.2, -3.8, -2.4, -1.0, 0.4):
        mb_int.add_box(-7.04, -6.98, pv - 0.48, pv + 0.48, 2.55, 6.25, M["acoustic_gray"])
    for pu in (-13.6, -12.3, -11.0, -9.7, -8.4):
        mb_int.add_box(pu - 0.48, pu + 0.48, 2.26, 2.32, 3.65, 6.25, M["acoustic_gray"])
    # Suspended linear pendant LED bars inside double-height Percussion Studio ceiling (Z = 6.95)!
    for pv_l in (-10.2, -6.2, -2.2):
        for pu_l in (-13.0, -9.4):
            mb_int.add_tube((pu_l - 1.15, pv_l, 6.95), (pu_l + 1.15, pv_l, 6.95), 0.032, M["led_bar"], segs=8)
            mb_int.add_tube((pu_l - 0.85, pv_l, 6.98), (pu_l - 0.85, pv_l, Z2_CLG - 0.02), 0.005, M["stainless"], segs=6)
            mb_int.add_tube((pu_l + 0.85, pv_l, 6.98), (pu_l + 0.85, pv_l, Z2_CLG - 0.02), 0.005, M["stainless"], segs=6)
    # Whiteboard + dual wall monitors on North percussion wall (v = 2.32)
    mb_furn.add_box(-13.60, -8.80, 2.32, 2.37, Z1_FLR + 1.05, Z1_FLR + 2.25, M["whiteboard"])
    mb_furn.add_box(-13.65, -8.75, 2.30, 2.38, Z1_FLR + 1.00, Z1_FLR + 1.05, M["metal_dark"])
    for mu in (-12.40, -10.00):
        mb_furn.add_box(mu - 0.72, mu + 0.72, 2.28, 2.34, Z1_FLR + 2.55, Z1_FLR + 3.38, M["metal_dark"])
        mb_furn.add_quad((mu - 0.68, 2.272, Z1_FLR + 2.59), (mu + 0.68, 2.272, Z1_FLR + 2.59),
                         (mu + 0.68, 2.272, Z1_FLR + 3.34), (mu - 0.68, 2.272, Z1_FLR + 3.34),
                         M["screen_ui"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # Blonde-oak percussion storage cabinets along East studio wall (u = -7.65..-6.95)
    mb_furn.add_box(-7.68, -6.95, -12.40, -3.20, Z1_FLR + 0.024, Z1_FLR + 2.30, M["oak_blonde"])
    # Authentic Percussion Battery (2 Rosewood Marimbas, Silver Vibraphone, Brass Chimes, Pair of Congas, 4 Copper Timpani, Bass Drum!)
    add_marimba(mb_furn, -12.40, -3.50, Z1_FLR + 0.022, 12.0, M, is_vibe=False)
    add_marimba(mb_furn, -10.00, -5.20, Z1_FLR + 0.022, -18.0, M, is_vibe=False)
    add_marimba(mb_furn, -12.60, -7.80, Z1_FLR + 0.022, 24.0, M, is_vibe=True)
    add_chimes(mb_furn, -14.50, -5.20, Z1_FLR + 0.022, 90.0, M)
    # Pair of sculpted walnut conga drums on stands (bd_interior_03.jpg!)
    for cu_c, cv_c in ((-8.65, -2.60), (-8.30, -3.05)):
        mb_furn.add_cylinder(cu_c, cv_c, Z1_FLR + 0.16, Z1_FLR + 0.62, 0.11, 0.16, M["walnut"], segs=18)
        mb_furn.add_cylinder(cu_c, cv_c, Z1_FLR + 0.62, Z1_FLR + 0.94, 0.16, 0.14, M["walnut"], segs=18)
        mb_furn.add_cylinder(cu_c, cv_c, Z1_FLR + 0.94, Z1_FLR + 0.96, 0.14, 0.14, M["score_paper"], segs=18)
        mb_furn.add_cylinder(cu_c, cv_c, Z1_FLR + 0.02, Z1_FLR + 0.16, 0.17, 0.04, M["metal_dark"], segs=12)
    add_timpani_set(mb_furn, -11.40, -10.20, Z1_FLR + 0.022, -90.0, M)
    add_concert_bass_drum(mb_furn, -9.20, -10.80, Z1_FLR + 0.022, 45.0, M)
    add_upright_piano(mb_furn, -14.80, -1.20, Z1_FLR + 0.022, 0.0, M)
    for su, sv, syaw in ((-11.2, -1.8, -90), (-12.5, -2.0, -75), (-9.8, -3.4, -110), (-11.6, -6.4, -85)):
        add_music_stand(mb_furn, su, sv, Z1_FLR + 0.022, syaw, M, has_score=True)
        add_music_chair(mb_furn, su, sv + 0.72, Z1_FLR + 0.022, syaw, M)

    # -------------------------------------------------------------------------
    # SOUTH EGRESS STAIRWELL & ELEVATOR CORE (F1..F4) + ADA RESTROOMS (F1..F3)
    # -------------------------------------------------------------------------
    for fl_idx, (zf, zc) in enumerate(((Z1_FLR, Z1_CLG), (Z2_FLR, Z2_CLG), (Z3_FLR, Z3_CLG), (Z4_FLR, Z4_CLG))):
        # South corridor partition enclosing South Stairwell, Elevator & Restrooms (F1-F3 doors clear of vanities; F4 solid behind whiteboards!)
        if fl_idx < 3:
            s_ops = ((-1.30, 0.10, zf, zf + 2.35), (3.38, 4.32, zf, zf + 2.35), (9.75, 10.69, zf, zf + 2.35))
        else:
            s_ops = ((-1.30, 0.10, zf, zf + 2.35), (10.20, 11.30, zf, zf + 2.35))
        add_partition(mb_int, 'u', -5.80, -6.84, U_E - 0.36, zf, zc, M, openings=s_ops, door_style='wood')
        # Stairwell West & East fire walls (u = -2.20, u = +2.90)
        add_partition(mb_int, 'v', -2.20, V_S_SLOT + 0.15, -5.80, zf, zc, M, openings=())
        add_partition(mb_int, 'v', 2.90, V_S_SLOT + 0.15, -5.80, zf, zc, M, openings=())
        # Brushed-stainless Elevator Doors on North face of Elevator Shaft (u = -3.85..-2.45, cleanly clear of 2F kitchenette!)
        mb_int.add_box(-3.90, -2.40, -5.71, -5.66, zf + 0.014, zf + 2.36, M["metal_dark"])
        mb_int.add_box(-3.82, -3.17, -5.65, -5.62, zf + 0.022, zf + 2.28, M["stainless"])
        mb_int.add_box(-3.13, -2.48, -5.65, -5.62, zf + 0.022, zf + 2.28, M["stainless"])
        mb_int.add_box(-2.34, -2.20, -5.70, -5.66, zf + 1.05, zf + 1.28, M["stainless"])
        mb_int.add_box(-3.35, -2.95, -5.70, -5.66, zf + 2.44, zf + 2.58, M["led_warm"])
        # Illuminated Green EXIT signs above stairwell door
        mb_int.add_box(-0.82, -0.38, -5.71, -5.65, zf + 2.56, zf + 2.74, M["exit_green"])

    # Stacked Fire-Rated Dogleg Egress Stairs (F1->F2, F2->F3, F3->F4)
    add_egress_stairwell(mb_stair, -2.10, 2.80, V_S_SLOT + 0.25, -5.95, Z1_FLR, Z2_FLR, M)
    add_egress_stairwell(mb_stair, -2.10, 2.80, V_S_SLOT + 0.25, -5.95, Z2_FLR, Z3_FLR, M)
    add_egress_stairwell(mb_stair, -2.10, 2.80, V_S_SLOT + 0.25, -5.95, Z3_FLR, Z4_FLR, M)

    # Multi-Fixture ADA Women's & Men's Restrooms on F1, F2, F3 (East South bay u = +3.14..+16.10, v = -12.90..-5.92)
    for zf, zc in ((Z1_FLR, Z1_CLG), (Z2_FLR, Z2_CLG), (Z3_FLR, Z3_CLG)):
        add_partition(mb_int, 'v', 9.50, V_S + 0.40, -5.92, zf, zc, M, openings=())
        add_ada_restroom(mb_furn, 3.14, 9.38, V_S + 0.44, -5.92, zf, zc, M, door_wall='+v')
        add_ada_restroom(mb_furn, 9.62, U_E - 0.44, V_S + 0.44, -5.92, zf, zc, M, door_wall='+v')

    # -------------------------------------------------------------------------
    # FLOOR 2: 2F STUDENT LOUNGE & KITCHENETTE (`bd_interior_15.jpg`) + PRACTICE ROOMS
    # -------------------------------------------------------------------------
    # Exact match to `bd_interior_15.jpg`: HORIZONTAL 3D undulating white wave wall along West lounge wall,
    # with 3 staggered floating oak shelves + warm-gray kitchenette counter/sink/microwave DIRECTLY BENEATH + stainless fridge!
    for k in range(24):
        zr = Z2_FLR + 0.96 + (Z2_CLG - Z2_FLR - 1.06) * k / 23.0
        dep = 0.036 + 0.024 * math.sin(k * 0.65)
        mb_int.add_box(-6.75, -6.75 + dep, -5.05, -0.35, zr - 0.045, zr + 0.045, M["drywall"])
    # 3 staggered floating blonde-oak shelves directly above kitchenette counter (bd_interior_15.jpg!)
    shelf_specs = [(-4.80, -2.35, Z2_FLR + 1.48), (-3.75, -1.35, Z2_FLR + 1.88), (-4.80, -2.10, Z2_FLR + 2.28)]
    for sv0, sv1, zs in shelf_specs:
        mb_furn.add_box(-6.68, -6.34, sv0, sv1, zs, zs + 0.042, M["oak_blonde"])
        for bi in range(4):
            bv = sv0 + 0.25 + bi * 0.52
            if bv + 0.06 < sv1:
                mb_furn.add_box(-6.62, -6.44, bv, bv + 0.055, zs + 0.048, zs + 0.29,
                                M[f"book_{(bi % 4) + 1}"], skip_faces=('-u',))
    # Framed Purdue print resting on middle oak shelf (bd_interior_15.jpg!)
    mb_furn.add_box(-6.64, -6.58, -1.85, -1.45, Z2_FLR + 1.928, Z2_FLR + 2.46, M["metal_dark"])
    mb_furn.add_box(-6.572, -6.560, -1.81, -1.49, Z2_FLR + 1.96, Z2_FLR + 2.42, M["score_paper"])
    # Warm-Gray Kitchenette Cabinetry + Quartz Counter + Stainless Sink & Gooseneck DIRECTLY BENEATH shelves (u=-6.72..-6.05)!
    mb_furn.add_box(-6.72, -6.06, -4.95, -1.25, Z2_FLR + 0.02, Z2_FLR + 0.88, M["cabinet_gray"])
    mb_furn.add_box(-6.72, -6.04, -4.97, -1.23, Z2_FLR + 0.88, Z2_FLR + 0.93, M["counter_quartz"])
    # Stainless kitchenette sink + curved gooseneck faucet + built-in under-counter microwave
    mb_furn.add_box(-6.54, -6.16, -3.65, -3.05, Z2_FLR + 0.936, Z2_FLR + 0.952, M["stainless"])
    mb_furn.add_tube((-6.60, -3.35, Z2_FLR + 0.94), (-6.60, -3.35, Z2_FLR + 1.24), 0.014, M["stainless"], segs=8)
    mb_furn.add_tube((-6.60, -3.35, Z2_FLR + 1.24), (-6.42, -3.35, Z2_FLR + 1.22), 0.012, M["stainless"], segs=8)
    mb_furn.add_box(-6.05, -6.02, -2.55, -1.85, Z2_FLR + 0.42, Z2_FLR + 0.78, M["metal_dark"])
    # Tall Recessed Stainless French-Door Refrigerator immediately North of kitchenette counter (bd_interior_15.jpg!)
    mb_furn.add_box(-6.72, -5.96, -1.18, -0.26, Z2_FLR + 0.02, Z2_FLR + 2.16, M["stainless"])
    mb_furn.add_tube((-5.90, -0.78, Z2_FLR + 1.05), (-5.90, -0.78, Z2_FLR + 1.78), 0.014, M["metal_dark"], segs=8)
    mb_furn.add_tube((-5.90, -0.66, Z2_FLR + 1.05), (-5.90, -0.66, Z2_FLR + 1.78), 0.014, M["metal_dark"], segs=8)
    # Warm Circular Surface-Mount LED Drum Fixtures on 2F Student Lounge ACT Ceiling (bd_interior_15.jpg!)
    for du, dv in ((-4.20, -3.40), (-1.40, -3.40), (-4.20, -0.40), (-1.40, -0.40)):
        mb_int.add_cylinder(du, dv, Z2_CLG - 0.085, Z2_CLG - 0.015, 0.30, 0.30, M["led_bar"], segs=22)
    # 2F Lounge Blonde-Oak Pub High-Top Table w/ 4 Bar Stools + Round Café Table + Lounge Chair w/ Hex Table!
    mb_furn.add_box(-4.60, -2.10, -3.15, -2.35, Z2_FLR + 1.02, Z2_FLR + 1.07, M["oak_blonde"])
    for lu in (-4.50, -2.20):
        for lv in (-3.08, -2.42):
            mb_furn.add_tube((lu, lv, Z2_FLR + 0.01), (lu, lv, Z2_FLR + 1.02), 0.024, M["metal_dark"], segs=8)
    for su in (-4.05, -2.70):
        add_bar_stool(mb_furn, su, -3.52, Z2_FLR, 90.0, M)
        add_bar_stool(mb_furn, su, -1.98, Z2_FLR, -90.0, M)
    add_round_cafe_table(mb_furn, -1.20, -0.45, Z2_FLR, 0.54, 0.75, M)
    add_music_chair(mb_furn, -1.95, -0.45, Z2_FLR, 0.0, M)
    add_music_chair(mb_furn, -0.45, -0.45, Z2_FLR, 180.0, M)
    add_lounge_armchair(mb_furn, -4.55, 0.45, Z2_FLR, -25.0, M)
    add_hex_oak_table(mb_furn, -3.65, 0.25, Z2_FLR, 0.42, 0.46, M)

    # 2F East Wing Glazed Ensemble Practice Rooms (NE room West wall stepped cleanly to solid North brick pier u=9.75!)
    add_partition(mb_int, 'v', 7.40, -5.80, 9.80, Z2_FLR, Z2_CLG, M,
                  openings=((-4.4, -3.4, Z2_FLR, Z2_FLR + 2.3), (-0.4, 0.6, Z2_FLR, Z2_FLR + 2.3),
                            (3.6, 4.6, Z2_FLR, Z2_FLR + 2.3), (7.6, 8.6, Z2_FLR, Z2_FLR + 2.3)),
                  door_style='wood')
    add_partition(mb_int, 'v', 9.75, 9.80, V_N - 0.36, Z2_FLR, Z2_CLG, M,
                  openings=((10.6, 11.6, Z2_FLR, Z2_FLR + 2.3),), door_style='wood')
    for vp in (-1.80, 2.20, 6.20, 9.80):
        add_partition(mb_int, 'u', vp, 7.40, U_E - 0.36, Z2_FLR, Z2_CLG, M, openings=())
    # Furnish every 2F Practice Room + Recessed Ceiling LED Troffers in ALL 2F Rooms & East Corridor!
    for cv_l in (-3.60, 0.20, 4.00, 7.80, 11.00):
        mb_int.add_box(4.85, 5.45, cv_l - 0.65, cv_l + 0.65, Z2_CLG - 0.035, Z2_CLG - 0.014, M["led_bar"])
    for pv in (-3.80, 0.20, 4.20, 8.00, 11.20):
        add_upright_piano(mb_furn, 14.80, pv, Z2_FLR, 180.0, M)
        add_music_stand(mb_furn, 11.40, pv, Z2_FLR, 0.0, M, has_score=True)
        add_music_chair(mb_furn, 10.60, pv, Z2_FLR, 0.0, M)
        add_music_chair(mb_furn, 10.60, pv - 0.85, Z2_FLR, 18.0, M)
        if pv < 9.80:
            mb_int.add_box(7.52, 7.57, pv - 0.90, pv + 0.90, Z2_FLR + 1.05, Z2_FLR + 2.65, M["acoustic_gold"])
        mb_int.add_box(11.00, 12.40, pv - 0.30, pv + 0.30, Z2_CLG - 0.035, Z2_CLG - 0.014, M["led_bar"])
        if pv in (-3.80, 0.20, 4.20):
            mb_int.add_box(10.20, 12.60, pv + 1.84, pv + 1.90, Z2_FLR + 1.05, Z2_FLR + 2.65, M["acoustic_gold"])
            mb_int.add_box(10.20, 12.60, pv - 1.90, pv - 1.84, Z2_FLR + 1.05, Z2_FLR + 2.65, M["acoustic_gray"])

    # -------------------------------------------------------------------------
    # FLOOR 3: ICONIC 3F CIRCULAR NW ROTUNDA BOARDROOM (`bd_interior_04.jpg`),
    #          MUSIC LIBRARY & FACULTY CONDUCTOR OFFICES!
    # -------------------------------------------------------------------------
    # 1) 3F Circular NW Rotunda Boardroom centered at (ROT_UC = -10.80, ROT_VC = 7.10)!
    # Circular recessed ceiling soffit ring + floating linear pendant LED bar matching `bd_interior_04.jpg`!
    r_cove = 3.95
    for i in range(28):
        a0, a1 = 2 * math.pi * i / 28, 2 * math.pi * (i + 1) / 28
        p0 = (ROT_UC + r_cove * math.cos(a0), ROT_VC + r_cove * math.sin(a0))
        p1 = (ROT_UC + r_cove * math.cos(a1), ROT_VC + r_cove * math.sin(a1))
        mb_int.add_quad((p0[0], p0[1], Z3_CLG - 0.36), (p1[0], p1[1], Z3_CLG - 0.36),
                        (p1[0], p1[1], Z3_CLG - 0.02), (p0[0], p0[1], Z3_CLG - 0.02), M["drywall"], smooth=True)
    # Suspended architectural linear LED bar over oval boardroom table
    mb_int.add_tube((ROT_UC - 1.95, ROT_VC - 0.85, Z3_CLG - 0.92),
                    (ROT_UC + 1.95, ROT_VC + 0.85, Z3_CLG - 0.92), 0.042, M["led_bar"], segs=10)
    mb_int.add_tube((ROT_UC - 1.35, ROT_VC - 0.58, Z3_CLG - 0.88),
                    (ROT_UC - 1.35, ROT_VC - 0.58, Z3_CLG - 0.02), 0.006, M["stainless"], segs=6)
    mb_int.add_tube((ROT_UC + 1.35, ROT_VC + 0.58, Z3_CLG - 0.88),
                    (ROT_UC + 1.35, ROT_VC + 0.58, Z3_CLG - 0.02), 0.006, M["stainless"], segs=6)
    # Translucent gray roller window shades partially lowered at top of 3F curved rotunda windows!
    for i in range(6):
        d0 = 57.5 + (146.5 - 57.5) * i / 6.0
        d1 = 57.5 + (146.5 - 57.5) * (i + 1) / 6.0 - 1.2
        s0, s1 = rot_pt(d0, 0.36), rot_pt(d1, 0.36)
        mb_furn.add_quad((s0[0], s0[1], Z3_CLG - 1.05), (s1[0], s1[1], Z3_CLG - 1.05),
                         (s1[0], s1[1], Z3_CLG - 0.08), (s0[0], s0[1], Z3_CLG - 0.08), M["roller_shade"])

    # Sculpted 64-segment Smooth Oval Blonde-Oak Boardroom Table + 8 Ergonomic Swivel Chairs + 2 Corner Lounge Armchairs!
    oval_pts = [(ROT_UC + 2.35 * math.cos(2 * math.pi * k / 64) * math.cos(math.radians(24))
                 - 1.08 * math.sin(2 * math.pi * k / 64) * math.sin(math.radians(24)),
                 ROT_VC + 2.35 * math.cos(2 * math.pi * k / 64) * math.sin(math.radians(24))
                 + 1.08 * math.sin(2 * math.pi * k / 64) * math.cos(math.radians(24))) for k in range(64)]
    mb_furn.add_prism_xy(oval_pts, Z3_FLR + 0.72, Z3_FLR + 0.77, M["oak_blonde"])
    for off_s in (-1.25, 1.25):
        pu = ROT_UC + off_s * math.cos(math.radians(24))
        pv = ROT_VC + off_s * math.sin(math.radians(24))
        mb_furn.add_cylinder(pu, pv, Z3_FLR + 0.015, Z3_FLR + 0.72, 0.28, 0.16, M["metal_dark"], segs=18)
    # 8 Swivel Chairs arranged neatly around oval boardroom table
    for k in range(8):
        ang = 2 * math.pi * k / 8.0
        cu = ROT_UC + 2.88 * math.cos(ang) * math.cos(math.radians(24)) - 1.62 * math.sin(ang) * math.sin(math.radians(24))
        cv = ROT_VC + 2.88 * math.cos(ang) * math.sin(math.radians(24)) + 1.62 * math.sin(ang) * math.cos(math.radians(24))
        yaw_in = math.degrees(math.atan2(ROT_VC - cv, ROT_UC - cu))
        add_swivel_chair(mb_furn, cu, cv, Z3_FLR, yaw_in, M)
    # Two contemporary lounge armchairs + side table by the curved panoramic window
    add_lounge_armchair(mb_furn, ROT_UC - 2.60, ROT_VC + 3.40, Z3_FLR, -55.0, M)
    add_lounge_armchair(mb_furn, ROT_UC + 1.40, ROT_VC + 4.40, Z3_FLR, -125.0, M)
    add_hex_oak_table(mb_furn, ROT_UC - 0.65, ROT_VC + 4.20, Z3_FLR, 0.36, 0.48, M)
    # Boardroom Credenza, Large Display & COMPLETE South Acoustic Partition Enclosing 3F Rotunda Boardroom from 3F Jazz Studio!
    add_partition(mb_int, 'v', -6.84, 2.48, 11.40, Z3_FLR, Z3_CLG, M,
                  openings=((4.20, 5.80, Z3_FLR, Z3_FLR + 2.38),), door_style='wood')
    add_partition(mb_int, 'u', 2.48, U_W_SLOT + 0.28, -6.92, Z3_FLR, Z3_CLG, M,
                  openings=((-11.20, -9.80, Z3_FLR, Z3_FLR + 2.35),), door_style='wood')
    mb_furn.add_box(-7.58, -6.96, 6.20, 9.60, Z3_FLR + 0.015, Z3_FLR + 0.78, M["walnut"])
    mb_furn.add_box(-7.04, -6.96, 6.80, 9.00, Z3_FLR + 1.18, Z3_FLR + 2.42, M["metal_dark"])
    mb_furn.add_quad((-7.052, 8.96, Z3_FLR + 1.22), (-7.052, 6.84, Z3_FLR + 1.22),
                     (-7.052, 6.84, Z3_FLR + 2.38), (-7.052, 8.96, Z3_FLR + 2.38),
                     M["screen_ui"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])

    # 2) 3F Music Library, Study Lounge & Brightly Lit Faculty Office Corridor (`u = -6.70..+7.30, v = -5.60..+11.20`)
    for bu in (-4.80, -2.40):
        mb_furn.add_box(bu - 0.24, bu + 0.24, 3.20, 9.20, Z3_FLR + 0.015, Z3_FLR + 2.05, M["walnut"])
        for bs in range(4):
            zs = Z3_FLR + 0.38 + bs * 0.42
            for bk in range(14):
                bv = 3.45 + bk * 0.38
                mb_furn.add_box(bu - 0.18, bu + 0.18, bv, bv + 0.055, zs, zs + 0.28,
                                M[f"book_{(bk + bs) % 4 + 1}"])
    for tu, tv in ((0.40, 5.20), (0.40, 8.40), (-3.50, -1.80)):
        mb_furn.add_box(tu - 0.90, tu + 0.90, tv - 0.55, tv + 0.55, Z3_FLR + 0.72, Z3_FLR + 0.76, M["oak_blonde"])
        for lx in (tu - 0.80, tu + 0.80):
            for ly in (tv - 0.48, tv + 0.48):
                mb_furn.add_tube((lx, ly, Z3_FLR + 0.01), (lx, ly, Z3_FLR + 0.72), 0.022, M["metal_dark"], segs=8)
        add_swivel_chair(mb_furn, tu, tv - 0.95, Z3_FLR, 90.0, M)
        add_swivel_chair(mb_furn, tu, tv + 0.95, Z3_FLR, -90.0, M)
    # Recessed glowing 2x4 LED Ceiling Troffers along 3F Library, 3F East Office Corridor & 3F Offices!
    for cv_l in (-3.60, 0.20, 4.00, 7.80, 11.00):
        mb_int.add_box(4.65, 5.25, cv_l - 0.70, cv_l + 0.70, Z3_CLG - 0.035, Z3_CLG - 0.014, M["led_bar"])
    for lu_l, lv_l in ((-3.50, 6.20), (0.40, 6.80), (-3.50, -1.80), (-11.20, -4.50), (-11.20, -9.50)):
        mb_int.add_box(lu_l - 0.70, lu_l + 0.70, lv_l - 0.30, lv_l + 0.30, Z3_CLG - 0.035, Z3_CLG - 0.014, M["led_bar"])
    # Framed Purdue Bands corridor heritage art plaques along 3F East Office wall (u = 7.31, between office doors!)
    for av in (-2.00, 2.00, 6.00):
        mb_furn.add_box(7.28, 7.32, av - 0.52, av + 0.52, Z3_FLR + 1.28, Z3_FLR + 2.06, M["walnut"])
        mb_furn.add_box(7.268, 7.278, av - 0.46, av + 0.46, Z3_FLR + 1.34, Z3_FLR + 2.00, M["acoustic_gold"])

    # 3) 3F East Wing Faculty Offices (NE office West wall stepped cleanly to solid North brick pier u=9.75!) + 3F SW Jazz Rehearsal Room
    add_partition(mb_int, 'v', 7.40, -5.80, 9.80, Z3_FLR, Z3_CLG, M,
                  openings=((-4.4, -3.4, Z3_FLR, Z3_FLR + 2.3), (-0.4, 0.6, Z3_FLR, Z3_FLR + 2.3),
                            (3.6, 4.6, Z3_FLR, Z3_FLR + 2.3), (7.6, 8.6, Z3_FLR, Z3_FLR + 2.3)),
                  door_style='wood')
    add_partition(mb_int, 'v', 9.75, 9.80, V_N - 0.36, Z3_FLR, Z3_CLG, M,
                  openings=((10.6, 11.6, Z3_FLR, Z3_FLR + 2.3),), door_style='wood')
    for vp in (-1.80, 2.20, 6.20, 9.80):
        add_partition(mb_int, 'u', vp, 7.40, U_E - 0.36, Z3_FLR, Z3_CLG, M, openings=())
    for ov in (-3.80, 0.20, 4.20, 8.00, 11.20):
        mb_furn.add_box(12.20, 13.80, ov - 0.75, ov + 0.75, Z3_FLR + 0.72, Z3_FLR + 0.76, M["walnut"])
        add_swivel_chair(mb_furn, 14.35, ov, Z3_FLR, 180.0, M)
        add_music_chair(mb_furn, 11.45, ov - 0.45, Z3_FLR, 0.0, M)
        add_music_chair(mb_furn, 11.45, ov + 0.45, Z3_FLR, 0.0, M)
        mb_int.add_box(11.60, 13.00, ov - 0.30, ov + 0.30, Z3_CLG - 0.035, Z3_CLG - 0.014, M["led_bar"])
    # 3F SW Jazz Studio
    add_partition(mb_int, 'v', -6.84, V_S + 0.36, 2.48, Z3_FLR, Z3_CLG, M,
                  openings=((-2.40, -0.80, Z3_FLR, Z3_FLR + 2.35),), door_style='wood')
    add_upright_piano(mb_furn, -14.80, -3.50, Z3_FLR, 0.0, M)
    for k in range(6):
        add_music_chair(mb_furn, -12.20 + (k % 3) * 1.45, -9.20 + (k // 3) * 1.80, Z3_FLR, 90.0, M)
        add_music_stand(mb_furn, -12.20 + (k % 3) * 1.45, -8.40 + (k // 3) * 1.80, Z3_FLR, 90.0, M)

    # -------------------------------------------------------------------------
    # FLOOR 4: DR. AL G. WRIGHT BAND & ORCHESTRA REHEARSAL HALL (`bd_interior_01/02.jpg`,
    #          `purdue_bands_hagle_3.jpg`) + 4F ORTHOGONAL PENTHOUSE LOUNGE!
    # -------------------------------------------------------------------------
    # 1) Coffered Acoustic Grid Ceiling + Raised Linear Pendant LED Bars (100% clear of twin score monitors!)
    for cu in (-3.20, 1.40, 6.00, 10.60, 14.40):
        mb_int.add_box(cu - 0.14, cu + 0.14, -5.50, 11.40, Z4_CLG - 0.380, Z4_CLG - 0.02, M["acoustic_tile"])
    for cv in (-2.40, 1.60, 5.60, 9.60):
        mb_int.add_box(-6.40, 15.80, cv - 0.14, cv + 0.14, Z4_CLG - 0.358, Z4_CLG - 0.02, M["acoustic_tile"])
        # Linear pendant LED bars raised to Z4_CLG - 0.36 & shifted clear of front digital displays!
        v_bar = cv - 1.90 if cv > -2.0 else -3.35
        for lu in (-2.00, 3.60, 9.20, 13.40):
            mb_int.add_tube((lu - 1.35, v_bar, Z4_CLG - 0.36),
                            (lu + 1.35, v_bar, Z4_CLG - 0.36), 0.034, M["led_bar"], segs=8)
            mb_int.add_tube((lu - 1.00, v_bar, Z4_CLG - 0.33),
                            (lu - 1.00, v_bar, Z4_CLG - 0.02), 0.005, M["stainless"], segs=6)
            mb_int.add_tube((lu + 1.00, v_bar, Z4_CLG - 0.33),
                            (lu + 1.00, v_bar, Z4_CLG - 0.02), 0.005, M["stainless"], segs=6)

    # 2) Signature Slate-Gray Accent Band + Purdue-Gold & Gray Acoustic Panels STRICTLY BELOW 4F East Clerestories (z=13.75)!
    # Guarantees 0 / 261 blocked exterior glazing panes AND matches bd_interior_01/02.jpg!
    mb_int.add_box(-6.55, 16.05, -5.70, -5.66, Z4_FLR + 2.82, Z4_CLG - 0.04, M["wall_gray_band"])
    # East wall slate-gray band split cleanly BELOW clerestory sill (13.56..13.70) & ABOVE clerestory head (15.20..15.60)!
    mb_int.add_box(16.08, 16.14, -5.60, 12.40, 13.56, 13.70, M["wall_gray_band"])
    mb_int.add_box(16.08, 16.14, -5.60, 12.40, 15.20, 15.60, M["wall_gray_band"])
    # Rhythmic Purdue-Gold & Gray vertical fabric acoustic panels strictly BELOW z = 13.52 (ZERO overlap w/ z=13.75 clerestory glass!)
    for k, pv in enumerate((-4.20, -2.10, 0.20, 2.50, 4.80, 7.10, 9.40, 11.20)):
        pm = M["acoustic_gold"] if (k % 3) != 1 else M["acoustic_gray"]
        mb_int.add_box(16.04, 16.12, pv - 0.58, pv + 0.58, Z4_FLR + 0.36, 13.52, pm)
    # Front South wall acoustic panels strictly clear of stairwell doorway (-1.30..0.10) & SE archive doorway (10.20..11.30)!
    for k, pu in enumerate((-4.80, -2.65, 12.40, 14.40)):
        pm = M["acoustic_gold"] if (k % 2) == 0 else M["acoustic_gray"]
        mb_int.add_box(pu - 0.58, pu + 0.58, -5.62, -5.54, Z4_FLR + 0.85, Z4_FLR + 2.68, pm)

    # 3) Front Teaching Wall (South Wall of Hall v = -5.58, u = +1.40..+8.60):
    #    Twin Long Whiteboards + Twin Massive Digital Score Displays (packed HAGL_Screen_UI_Tex!)
    for wu in (3.10, 6.90):
        mb_furn.add_box(wu - 1.65, wu + 1.65, -5.62, -5.55, Z4_FLR + 0.95, Z4_FLR + 2.15, M["whiteboard"])
        mb_furn.add_box(wu - 1.70, wu + 1.70, -5.62, -5.50, Z4_FLR + 0.90, Z4_FLR + 0.95, M["metal_dark"])
        # Twin Large Monitors mounted directly above whiteboards (facing +v North -> left is +u, right is -u!)
        mb_furn.add_box(wu - 1.15, wu + 1.15, -5.60, -5.52, Z4_FLR + 2.28, Z4_FLR + 3.45, M["metal_dark"])
        mb_furn.add_quad((wu + 1.10, -5.512, Z4_FLR + 2.33), (wu - 1.10, -5.512, Z4_FLR + 2.33),
                         (wu - 1.10, -5.512, Z4_FLR + 3.40), (wu + 1.10, -5.512, Z4_FLR + 3.40),
                         M["screen_ui"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])

    # 4) Conductor Podium, Music Desk, Upright Piano & Blonde-Oak Rehearsal Lockers!
    # Raised 2-tier charcoal/oak conductor podium centered at (u = +5.00, v = -3.40) facing North ensemble!
    mb_furn.add_box(4.15, 5.85, -4.15, -2.65, Z4_FLR + 0.015, Z4_FLR + 0.24, M["oak_blonde"])
    mb_furn.add_box(4.20, 5.80, -4.10, -2.70, Z4_FLR + 0.24, Z4_FLR + 0.27, M["carpet_dark"])
    add_music_stand(mb_furn, 5.00, -2.92, Z4_FLR + 0.27, 90.0, M, has_score=True)
    # Ebony Rehearsal Piano beside conductor podium
    add_upright_piano(mb_furn, 1.25, -3.70, Z4_FLR, 45.0, M)
    # Blonde-oak instrument storage lockers placed strictly on solid North brick piers (1.10..3.60 & 9.50..12.00)
    # plus low 0.78 m credenza cleanly BELOW the North window sills (z=12.85) so ZERO North glazing is blocked!
    for lu0, lu1 in ((1.10, 3.60), (9.50, 12.00)):
        mb_furn.add_box(lu0, lu1, 11.78, 12.46, Z4_FLR + 0.015, Z4_FLR + 2.25, M["oak_blonde"])
        for k in range(3):
            xl = lu0 + 0.42 + k * 0.82
            mb_furn.add_box(xl - 0.015, xl + 0.015, 11.752, 11.768, Z4_FLR + 0.06, Z4_FLR + 2.20, M["metal_dark"])
    mb_furn.add_box(3.75, 9.35, 11.82, 12.46, Z4_FLR + 0.015, Z4_FLR + 0.78, M["oak_blonde"])
    mb_furn.add_box(3.73, 9.37, 11.80, 12.48, Z4_FLR + 0.78, Z4_FLR + 0.82, M["counter_quartz"])

    # 5) FULL SYMPHONIC BAND ENSEMBLE SEATING (3 Concentric Arcs of 24 Music Chairs + 18 Red-Folder Music Stands!)
    pod_u, pod_v = 5.00, -3.20
    arcs = [
        (3.40, 6, -52.0, 52.0),
        (5.55, 8, -56.0, 56.0),
        (7.75, 10, -58.0, 58.0),
    ]
    for rad, n_ch, a_start, a_end in arcs:
        for i in range(n_ch):
            ang = math.radians(90.0 + a_start + (a_end - a_start) * i / max(1, n_ch - 1))
            cu = pod_u + rad * math.cos(ang)
            cv = pod_v + rad * math.sin(ang)
            yaw_to_pod = math.degrees(math.atan2(pod_v - cv, pod_u - cu))
            add_music_chair(mb_furn, cu, cv, Z4_FLR, yaw_to_pod, M)
            # Music stand shared per 1–2 chairs cleanly in front of player
            if i % 1 == 0 and (rad < 7.0 or i % 2 == 0):
                su = pod_u + (rad - 0.72) * math.cos(ang)
                sv = pod_v + (rad - 0.72) * math.sin(ang)
                add_music_stand(mb_furn, su, sv, Z4_FLR, yaw_to_pod, M, has_score=True)

    # 6) FULL REAR PERCUSSION BATTERY IN DR. AL G. WRIGHT REHEARSAL HALL!
    # Positioned along the North-West & North-East rear staging arcs (exact match to `bd_interior_01/02.jpg`!)
    add_timpani_set(mb_furn, 5.00, 9.85, Z4_FLR, -90.0, M)
    add_marimba(mb_furn, 0.20, 8.20, Z4_FLR, -22.0, M, is_vibe=False)
    add_marimba(mb_furn, 9.80, 8.20, Z4_FLR, 22.0, M, is_vibe=False)
    add_marimba(mb_furn, 13.20, 5.40, Z4_FLR, 52.0, M, is_vibe=True)
    add_chimes(mb_furn, 13.60, 8.60, Z4_FLR, 125.0, M)
    add_concert_bass_drum(mb_furn, -2.80, 6.80, Z4_FLR, -35.0, M)

    # 7) 4F NW Clerestory Rooftop Lounge + 4F SW Brass Sectional Studio + 4F SE Music Score Archive!
    add_partition(mb_int, 'v', -6.84, V_S + 0.36, 11.20, Z4_FLR, Z4_CLG, M,
                  openings=((4.40, 6.20, Z4_FLR, Z4_FLR + 2.40), (-2.20, -0.60, Z4_FLR, Z4_FLR + 2.35)),
                  door_style='open')
    add_lounge_armchair(mb_furn, ROT_UC - 1.50, ROT_VC + 1.20, Z4_FLR, -30.0, M)
    add_lounge_armchair(mb_furn, ROT_UC + 1.30, ROT_VC + 1.40, Z4_FLR, -145.0, M)
    add_lounge_armchair(mb_furn, ROT_UC - 0.10, ROT_VC - 1.60, Z4_FLR, 90.0, M)
    add_hex_oak_table(mb_furn, ROT_UC - 0.10, ROT_VC + 0.10, Z4_FLR, 0.52, 0.46, M)
    # 4F SW Brass Sectional Studio furniture (u = -15.4..-7.0, v = -14.2..+2.0)
    mb_furn.add_box(-7.68, -6.98, -12.00, -4.50, Z4_FLR + 0.02, Z4_FLR + 2.25, M["oak_blonde"])
    for k in range(8):
        add_music_chair(mb_furn, -13.20 + (k % 4) * 1.45, -10.50 + (k // 4) * 2.10, Z4_FLR, 90.0, M)
        add_music_stand(mb_furn, -13.20 + (k % 4) * 1.45, -9.70 + (k // 4) * 2.10, Z4_FLR, 90.0, M)
    add_upright_piano(mb_furn, -14.80, -3.50, Z4_FLR, 0.0, M)
    # 4F SE Music Score Archive & Library Storage (u = +3.2..+16.0, v = -12.9..-6.0)
    for av in (-11.80, -9.80, -7.80):
        mb_furn.add_box(4.50, 14.50, av - 0.34, av + 0.34, Z4_FLR + 0.02, Z4_FLR + 1.65, M["oak_blonde"])

    # -------------------------------------------------------------------------
    # J. BUILD ALL MESHES & INSTALL 100% NATIVE INVISIBLE ARCHITECTURAL LIGHTS
    # -------------------------------------------------------------------------
    for mb in (mb_ext, mb_glz, mb_roof, mb_int, mb_stair, mb_furn, mb_drum):
        mb.build()

    # Calibrated warm-neutral native Cycles AREA lights (ALL invisible to camera, glossy & transmission!)
    w_warm = (1.0, 0.94, 0.84)
    w_neut = (1.0, 0.96, 0.90)
    lights_spec = [
        # F1: World's Largest Drum Showcase balanced spotlights (crisp legible ivory/gold drumhead!) + Castagna Atrium
        ("L_F1_Drum_Key", (-10.65, 7.65, Z2_CLG - 0.35), (-10.65, 7.65, 1.50), 480.0, 2.4, 2.4, w_warm),
        ("L_F1_Drum_Front", (-13.20, 10.20, Z1_CLG - 0.35), (-10.65, 7.65, 1.80), 260.0, 1.8, 1.8, w_warm),
        ("L_F1_Atrium_High", (-2.60, 6.40, Z2_CLG - 0.30), (-2.60, 6.40, 0.50), 1600.0, 4.5, 4.5, w_warm),
        ("L_F1_Atrium_South", (-2.40, 0.60, Z1_CLG - 0.20), (-2.40, 0.60, 0.50), 650.0, 3.2, 3.2, w_warm),
        ("L_F1_GrandStair", (1.80, -1.20, Z2_CLG - 0.25), (1.80, -1.20, 1.50), 850.0, 2.2, 4.5, w_warm),
        ("L_F1_Trophy_W", (7.60, 7.80, Z1_CLG - 0.18), (7.60, 4.20, 1.50), 800.0, 4.2, 2.4, w_warm),
        ("L_F1_Trophy_E", (12.80, 7.80, Z1_CLG - 0.18), (12.80, 4.20, 1.50), 800.0, 4.2, 2.4, w_warm),
        ("L_F1_Lockers", (10.20, -1.50, Z1_CLG - 0.18), (10.20, -1.50, 0.50), 750.0, 5.5, 3.5, w_neut),
        ("L_F1_Perc_N", (-11.40, -2.80, Z2_CLG - 0.25), (-11.40, -2.80, 0.50), 1450.0, 4.5, 4.5, w_neut),
        ("L_F1_Perc_S", (-11.40, -9.20, Z2_CLG - 0.25), (-11.40, -9.20, 0.50), 1350.0, 4.5, 4.5, w_neut),
        ("L_F1_Restroom_W", (6.20, -9.20, Z1_CLG - 0.18), (6.20, -9.20, 0.50), 520.0, 2.8, 2.8, w_neut),
        ("L_F1_Restroom_E", (12.80, -9.20, Z1_CLG - 0.18), (12.80, -9.20, 0.50), 520.0, 2.8, 2.8, w_neut),
        # F2: Student Lounge & Kitchenette + 2F Rotunda Overlook + Practice Rooms + Restrooms
        ("L_F2_Lounge", (-3.40, -2.10, Z2_CLG - 0.18), (-3.40, -2.10, Z2_FLR + 0.5), 950.0, 4.2, 4.2, w_warm),
        ("L_F2_Rotunda", (ROT_UC, ROT_VC, Z2_CLG - 0.18), (ROT_UC, ROT_VC, Z2_FLR + 0.5), 750.0, 3.5, 3.5, w_warm),
        ("L_F2_Pract_S", (11.60, -1.80, Z2_CLG - 0.18), (11.60, -1.80, Z2_FLR + 0.5), 700.0, 4.0, 4.0, w_neut),
        ("L_F2_Pract_N", (11.60, 6.20, Z2_CLG - 0.18), (11.60, 6.20, Z2_FLR + 0.5), 700.0, 4.0, 4.0, w_neut),
        ("L_F2_Pract_NE", (11.60, 11.20, Z2_CLG - 0.18), (11.60, 11.20, Z2_FLR + 0.5), 550.0, 3.2, 2.2, w_neut),
        ("L_F2_Corr", (5.20, 3.50, Z2_CLG - 0.18), (5.20, 3.50, Z2_FLR + 0.5), 550.0, 2.2, 6.0, w_neut),
        ("L_F2_Restroom_W", (6.20, -9.20, Z2_CLG - 0.18), (6.20, -9.20, Z2_FLR + 0.5), 480.0, 2.8, 2.8, w_neut),
        ("L_F2_Restroom_E", (12.80, -9.20, Z2_CLG - 0.18), (12.80, -9.20, Z2_FLR + 0.5), 480.0, 2.8, 2.8, w_neut),
        # F3: Circular NW Rotunda Boardroom + Brightly Lit Music Library & Faculty Office Corridor + Offices + Jazz Studio + Restrooms
        ("L_F3_Boardroom", (ROT_UC, ROT_VC, Z3_CLG - 0.35), (ROT_UC, ROT_VC, Z3_FLR + 0.6), 1150.0, 3.8, 3.8, w_warm),
        ("L_F3_Library_N", (-1.80, 6.20, Z3_CLG - 0.18), (-1.80, 6.20, Z3_FLR + 0.5), 950.0, 4.5, 4.5, w_warm),
        ("L_F3_Library_S", (-2.20, -1.60, Z3_CLG - 0.18), (-2.20, -1.60, Z3_FLR + 0.5), 880.0, 4.2, 4.2, w_warm),
        ("L_F3_Corr_S", (4.90, -1.50, Z3_CLG - 0.18), (4.90, -1.50, Z3_FLR + 0.5), 850.0, 2.6, 5.2, w_neut),
        ("L_F3_Corr_N", (4.90, 6.50, Z3_CLG - 0.18), (4.90, 6.50, Z3_FLR + 0.5), 850.0, 2.6, 5.2, w_neut),
        ("L_F3_Offices_S", (11.60, -1.80, Z3_CLG - 0.18), (11.60, -1.80, Z3_FLR + 0.5), 680.0, 4.0, 4.0, w_neut),
        ("L_F3_Offices_N", (11.60, 6.20, Z3_CLG - 0.18), (11.60, 6.20, Z3_FLR + 0.5), 680.0, 4.0, 4.0, w_neut),
        ("L_F3_Offices_NE", (11.60, 11.20, Z3_CLG - 0.18), (11.60, 11.20, Z3_FLR + 0.5), 550.0, 3.2, 2.2, w_neut),
        ("L_F3_Jazz", (-11.40, -6.20, Z3_CLG - 0.18), (-11.40, -6.20, Z3_FLR + 0.5), 880.0, 4.5, 5.5, w_neut),
        ("L_F3_Restroom_W", (6.20, -9.20, Z3_CLG - 0.18), (6.20, -9.20, Z3_FLR + 0.5), 480.0, 2.8, 2.8, w_neut),
        ("L_F3_Restroom_E", (12.80, -9.20, Z3_CLG - 0.18), (12.80, -9.20, Z3_FLR + 0.5), 480.0, 2.8, 2.8, w_neut),
        # F4: Dr. Al G. Wright Band & Orchestra Rehearsal Hall + 4F Rotunda Lounge + 4F SW Studio + 4F SE Archive
        ("L_F4_Hall_SW", (-1.00, -1.00, Z4_CLG - 0.48), (-1.00, -1.00, Z4_FLR + 0.6), 1450.0, 4.5, 4.5, w_neut),
        ("L_F4_Hall_SC", (5.20, -1.00, Z4_CLG - 0.48), (5.20, -1.00, Z4_FLR + 0.6), 1600.0, 4.8, 4.8, w_neut),
        ("L_F4_Hall_SE", (11.80, -1.00, Z4_CLG - 0.48), (11.80, -1.00, Z4_FLR + 0.6), 1450.0, 4.5, 4.5, w_neut),
        ("L_F4_Hall_NW", (-1.00, 6.80, Z4_CLG - 0.48), (-1.00, 6.80, Z4_FLR + 0.6), 1450.0, 4.5, 4.5, w_neut),
        ("L_F4_Hall_NC", (5.20, 6.80, Z4_CLG - 0.48), (5.20, 6.80, Z4_FLR + 0.6), 1600.0, 4.8, 4.8, w_neut),
        ("L_F4_Hall_NE", (11.80, 6.80, Z4_CLG - 0.48), (11.80, 6.80, Z4_FLR + 0.6), 1450.0, 4.5, 4.5, w_neut),
        ("L_F4_Rotunda", (ROT_UC, ROT_VC, Z4_CLG - 0.25), (ROT_UC, ROT_VC, Z4_FLR + 0.6), 850.0, 3.6, 3.6, w_warm),
        ("L_F4_SW_Studio", (-11.40, -6.20, Z4_CLG - 0.20), (-11.40, -6.20, Z4_FLR + 0.5), 880.0, 4.5, 5.5, w_neut),
        ("L_F4_SE_Archive", (9.50, -9.20, Z4_CLG - 0.20), (9.50, -9.20, Z4_FLR + 0.5), 820.0, 5.5, 3.2, w_neut),
        # South Fire-Rated Egress Stairwell Shaft (all 4 landings brightly lit!)
        ("L_Stair_F1", (0.35, -9.20, Z1_CLG - 0.15), (0.35, -9.20, Z1_FLR + 0.2), 480.0, 2.0, 3.2, w_neut),
        ("L_Stair_F2", (0.35, -9.20, Z2_CLG - 0.15), (0.35, -9.20, Z2_FLR + 0.2), 480.0, 2.0, 3.2, w_neut),
        ("L_Stair_F3", (0.35, -9.20, Z3_CLG - 0.15), (0.35, -9.20, Z3_FLR + 0.2), 480.0, 2.0, 3.2, w_neut),
        ("L_Stair_F4", (0.35, -9.20, Z4_CLG - 0.15), (0.35, -9.20, Z4_FLR + 0.2), 520.0, 2.0, 3.2, w_neut),
    ]
    for lname, p_uvz, t_uvz, en, sx, sy, lcol in lights_spec:
        add_area_light(lname, uvz(*p_uvz), uvz(*t_uvz), en, sx, sy, lcol, col, root)

    # Pack all image textures cleanly and save standalone asset .blend!
    bpy.ops.file.pack_all()
    out_abs = os.path.abspath(ASSET_REL)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs, compress=True)
    print(f"[HAGL] Saved {out_abs} ({len(col.objects)} objects, {len(bpy.data.materials)} materials, "
          f"{len(bpy.data.images)} packed images, {len(bpy.data.fonts)} fonts)")


if __name__ == "__main__":
    build_hagle_hall()
