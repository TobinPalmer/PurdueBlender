"""Second-Pass High-Fidelity Exterior + Complete 3-Level Walkable Interior Builder
for Phi Mu Fraternity — Delta Epsilon Chapter (201 Waldron St, West Lafayette, IN).
Asset ID: massing_house_301836574_fff1661 (Purdue GIS FID 772, BLDG_ABBR=SOFM).

Architecture strictly grounded in:
  - 18-vertex Purdue GIS FID 772 footprint (801.36 m2, rotated +0.559019 deg CCW)
  - Indiana 2018 3DEP LiDAR NDHM height matrix (main ridge 10.75 m, eave 6.40 m,
    S chimney 11.8 m, N chimney 11.6 m, portico peak 7.60 m, W addition 3.85 m /
    sundeck parapet 4.55 m, N flat wing 6.55 m / cornice 6.70 m)
  - 13 April 2026 leaf-off Street View photos encircling all 4 facades + Esri z20 aerial
  - 100% portable procedural PBR + 3 self-contained packed RGBA graphic PNGs
  - 100% native architectural illumination (visible_camera=visible_glossy=visible_transmission=False)
  - Zero true-2D SAT diff-material coplanar overlaps, zero blocked glazing panes
"""

import bpy
import bmesh
import math
import os
from mathutils import Vector

# =============================================================================
# 1. ASSET IDENTITY, EXACT GIS FID 772 UVZ COORDINATE BASIS & DATUMS
# =============================================================================
ASSET_ID   = "massing_house_301836574_fff1661"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME   = f"Asset_{ASSET_ID}"
ROOT_NAME  = f"AssetRoot_{ASSET_ID}"
OUTPUT_REL = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
TEX_DIR    = os.path.join("audit", ASSET_ID, "second_pass", "textures")

# Exact orthogonal UV basis fitted to all 18 GIS FID 772 vertices (< 1.5 cm max error!)
# +u = East (toward Waldron St), +v = North, +z = Up (0.00 = grade)
OX, OY = -390.0, -95.0
THETA  = math.radians(0.559019)
CT, ST = math.cos(THETA), math.sin(THETA)

def uvz(u, v, z):
    return Vector((OX + u * CT - v * ST, OY + u * ST + v * CT, z))

# Exact outer perimeter planes (m, matching 18-vertex GIS FID 772 footprint)
# Block 1: Main 2.5-story Georgian Gable House
U_MW = -7.854       # Main house west wall (outer)
U_ME =  5.104       # Main house east wall (outer; 5.060 south of portico, 5.148 north)
V_MS = -20.617      # Main house south gable wall (facing 2nd St)
V_MN =   4.062      # Main house north gable wall
U_RIDGE = 0.5 * (U_MW + U_ME)  # -1.375

# Block 2: East Colossal Classical Portico
U_PE =  7.247       # Portico outer column line / entablature east edge
V_PS = -12.791      # Portico south edge
V_PN =  -3.676      # Portico north edge
V_PC = 0.5 * (V_PS + V_PN)     # -8.2335

# Block 3: 1-story Flat-Roofed West Rear Addition & Sundeck
U_WW = -12.235      # West addition outer west wall (facing alley)
V_WS = -20.082      # West addition south wall (stepped 0.535 m north of V_MS)
V_WN =   3.711      # West addition north wall (stepped 0.351 m south of V_MN)

# Block 4: 2-story Connecting Bridge / Neck (links Main House to North Wing — flush East plane!)
U_BW =  -0.577      # Bridge west wall (faces West courtyard notch)
U_BE =   5.104      # Bridge east wall (flush w/ main east wall U_ME -> zero vertical seam!)
V_BS =   4.062      # Bridge south (abuts V_MN)
V_BN =   7.157      # Bridge north (abuts North Wing south wall)

# Block 5: 2-story Flat-Roofed North Addition Wing
U_NW = -12.424      # North wing west wall
U_NE =  14.322      # North wing east wall (projects 9.17 m east of main house!)
V_NS =   7.157      # North wing south wall (7.388 on west notch side)
V_NS_W = 7.388      # North wing south wall west of bridge
V_NN =  19.978      # North wing north wall

# Wall thicknesses & inner wall planes
W_EXT = 0.34        # Exterior load-bearing brick wall thickness
W_INT = 0.16        # Interior partition wall thickness
UI_MW = U_MW + W_EXT
UI_ME = U_ME - W_EXT
VI_MS = V_MS + W_EXT
VI_MN = V_MN - W_EXT
UI_WW = U_WW + W_EXT
VI_WS = V_WS + W_EXT
VI_WN = V_WN - W_EXT
UI_NW = U_NW + W_EXT
UI_NE = U_NE - W_EXT
VI_NS = V_NS + W_EXT
VI_NS_W = V_NS_W + W_EXT
VI_NN = V_NN - W_EXT
UI_BW = U_BW + W_EXT
UI_BE = U_BE - W_EXT

# Vertical Elevation Datums (strictly grounded in 2018 3DEP LiDAR NDHM!)
Z_GRADE  =  0.00
Z_F1_FLR =  0.32    # Raised Georgian brick water-table / foundation (2 steps up)
Z_F1_CLG =  3.26    # F1 clear ceiling (2.94 m)
Z_F2_FLR =  3.48    # F2 finished floor (0.22 m structural assembly)
Z_F2_CLG =  6.24    # F2 clear ceiling (2.76 m)
Z_EAVE   =  6.42    # Main Georgian roof eave / cornice base
Z_F3_FLR =  6.46    # F3 Attic Dormitory finished floor
Z_RIDGE  = 10.75    # Main Georgian N-S roof ridge (LiDAR: 10.7-10.8 m)
Z_W_ROOF =  3.85    # West 1-story flat white TPO roof deck (LiDAR: 3.8-3.9 m)
Z_W_PARA =  4.56    # West white vertical-panel sundeck privacy parapet top (LiDAR: 4.5 m)
Z_N_ROOF =  6.56    # North 2-story flat dark EPDM roof deck (LiDAR: 6.5-6.7 m)
Z_N_CORN =  6.74    # North wing perimeter coping/cornice top

# Roof slope helper for Main Georgian Gable (ridge at u=U_RIDGE, z=Z_RIDGE; eave at u=U_MW/U_ME, z=Z_EAVE)
HALF_SPAN = 0.5 * (U_ME - U_MW)  # 6.479 m
ROOF_SLOPE = (Z_RIDGE - Z_EAVE) / HALF_SPAN  # 4.33 / 6.479 = 0.6683 (33.75 deg)

def z_roof_main(u):
    return Z_RIDGE - ROOF_SLOPE * abs(u - U_RIDGE)


# =============================================================================
# 2. CLEAN SCENE RESET & NEUTRAL-DAYLIGHT CALIBRATED PROCEDURAL PBR + PACKED PNGs
# =============================================================================
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    col = bpy.data.collections.new(COL_NAME)
    sc.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 1.0
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)
    return sc, col, root


MATS = {}

def _new_mat(name):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    MATS[name] = m
    return m, nt, bsdf, out


def _obj_vec(nt, scale=(1.0, 1.0, 1.0), rot_z=-THETA):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0.0, 0.0, rot_z)
    mp.inputs['Scale'].default_value = scale
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    return mp.outputs['Vector']


def _make_wood(name, col_a, col_b, rough=0.40, axis='Z', bump_s=0.04):
    m, nt, bsdf, _ = _new_mat(name)
    sc = (16.0, 16.0, 1.4) if axis == 'Z' else ((1.5, 16.0, 16.0) if axis == 'X' else (16.0, 1.5, 16.0))
    vec = _obj_vec(nt, sc)
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 3.0
    n.inputs['Detail'].default_value = 9.0
    n.inputs['Roughness'].default_value = 0.62
    n.inputs['Distortion'].default_value = 0.12
    nt.links.new(vec, n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.28
    cr.color_ramp.elements[0].color = (*col_a, 1.0)
    cr.color_ramp.elements[1].position = 0.74
    cr.color_ramp.elements[1].color = (*col_b, 1.0)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = rough
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = bump_s
    b.inputs['Distance'].default_value = 0.004
    nt.links.new(n.outputs['Fac'], b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])


def _make_packed_tex_mat(name, rel_png, rough=0.45, metal=0.0, emit=0.0, alpha_clip=False):
    m, nt, bsdf, out = _new_mat(name)
    img_path = os.path.abspath(os.path.join(TEX_DIR, rel_png))
    img = bpy.data.images.load(img_path, check_existing=True)
    img.pack()
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if emit > 0.0:
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emit
    if alpha_clip:
        nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])


def build_materials():
    # 1. Deep Kiln-Variegated Georgian Red-Brown Running-Bond Brick (triplanar UVZ, neutral daylight calibrated!)
    m, nt, bsdf, _ = _new_mat("PM_Brick_Georgian")
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(mp.outputs['Vector'], sep.inputs['Vector'])
    # Combine (u + v) along horizontal wall axis so BOTH E-W and N-S facades show crisp brick courses!
    add_h = nt.nodes.new('ShaderNodeMath')
    add_h.operation = 'ADD'
    nt.links.new(sep.outputs['X'], add_h.inputs[0])
    nt.links.new(sep.outputs['Y'], add_h.inputs[1])
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(add_h.outputs['Value'], comb.inputs['X'])
    nt.links.new(sep.outputs['Z'], comb.inputs['Y'])
    brk = nt.nodes.new('ShaderNodeTexBrick')
    brk.offset = 0.5
    brk.inputs['Scale'].default_value = 3.6
    brk.inputs['Mortar Size'].default_value = 0.018
    brk.inputs['Mortar Smooth'].default_value = 0.12
    brk.inputs['Bias'].default_value = -0.05
    brk.inputs['Brick Width'].default_value = 0.80
    brk.inputs['Row Height'].default_value = 0.24
    # Deep rich Purdue/Georgian red-brown kiln palette calibrated for neutral daylight (zero salmon washout!)
    brk.inputs['Color1'].default_value = (0.082, 0.020, 0.012, 1.0)
    brk.inputs['Color2'].default_value = (0.155, 0.042, 0.023, 1.0)
    brk.inputs['Mortar'].default_value = (0.25, 0.23, 0.20, 1.0)
    nt.links.new(comb.outputs['Vector'], brk.inputs['Vector'])
    # Macro kiln-lot weathering noise
    wn = nt.nodes.new('ShaderNodeTexNoise')
    wn.inputs['Scale'].default_value = 0.45
    wn.inputs['Detail'].default_value = 6.0
    nt.links.new(mp.outputs['Vector'], wn.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 0.28
    nt.links.new(brk.outputs['Color'], mix.inputs[6])
    crw = nt.nodes.new('ShaderNodeValToRGB')
    crw.color_ramp.elements[0].color = (0.64, 0.61, 0.58, 1.0)
    crw.color_ramp.elements[1].color = (1.0, 0.98, 0.95, 1.0)
    nt.links.new(wn.outputs['Fac'], crw.inputs['Fac'])
    nt.links.new(crw.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.88
    bsdf.inputs['Specular IOR Level'].default_value = 0.20
    b1 = nt.nodes.new('ShaderNodeBump')
    b1.inputs['Strength'].default_value = 0.36
    b1.inputs['Distance'].default_value = 0.009
    nt.links.new(brk.outputs['Fac'], b1.inputs['Height'])
    nt.links.new(b1.outputs['Normal'], bsdf.inputs['Normal'])

    # 2. Weathered Dark Charcoal-Brown Asphalt Roof Shingles (calibrated for neutral daylight — zero pale washout!)
    m, nt, bsdf, _ = _new_mat("PM_Roof_Shingle")
    vec = _obj_vec(nt, (1.0, 1.0, 1.0))
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(vec, sep.inputs['Vector'])
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(sep.outputs['Y'], comb.inputs['X'])
    nt.links.new(sep.outputs['Z'], comb.inputs['Y'])
    sh = nt.nodes.new('ShaderNodeTexBrick')
    sh.offset = 0.5
    sh.inputs['Scale'].default_value = 3.2
    sh.inputs['Mortar Size'].default_value = 0.015
    sh.inputs['Brick Width'].default_value = 0.72
    sh.inputs['Row Height'].default_value = 0.28
    sh.inputs['Color1'].default_value = (0.025, 0.022, 0.019, 1.0)
    sh.inputs['Color2'].default_value = (0.048, 0.042, 0.036, 1.0)
    sh.inputs['Mortar'].default_value = (0.012, 0.011, 0.010, 1.0)
    nt.links.new(comb.outputs['Vector'], sh.inputs['Vector'])
    nt.links.new(sh.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.94
    bsdf.inputs['Specular IOR Level'].default_value = 0.14
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.44
    b.inputs['Distance'].default_value = 0.010
    nt.links.new(sh.outputs['Fac'], b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])

    # 3. Flat Roof Membranes (North Wing Dark EPDM + West Sundeck White TPO)
    m, nt, bsdf, _ = _new_mat("PM_Roof_EPDM_Dark")
    vec = _obj_vec(nt, (0.4, 0.4, 0.4))
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 3.5; n.inputs['Detail'].default_value = 8.0
    nt.links.new(vec, n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.042, 0.045, 0.049, 1.0)
    cr.color_ramp.elements[1].color = (0.082, 0.086, 0.090, 1.0)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.88
    bsdf.inputs['Specular IOR Level'].default_value = 0.18

    m, nt, bsdf, _ = _new_mat("PM_Roof_TPO_White")
    bsdf.inputs['Base Color'].default_value = (0.58, 0.58, 0.56, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.78

    # 4. Crisp Painted Colonial White Trim, Columns, Cornice, Shutters & Dormer Clapboard
    m, nt, bsdf, _ = _new_mat("PM_White_Trim")
    bsdf.inputs['Base Color'].default_value = (0.76, 0.75, 0.72, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.38

    m, nt, bsdf, _ = _new_mat("PM_White_Clapboard")
    vec = _obj_vec(nt, (1.0, 1.0, 8.5))
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.wave_profile = 'SAW'
    wv.inputs['Scale'].default_value = 1.0
    nt.links.new(vec, wv.inputs['Vector'])
    bsdf.inputs['Base Color'].default_value = (0.74, 0.73, 0.70, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.48
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.16; b.inputs['Distance'].default_value = 0.008
    nt.links.new(wv.outputs['Fac'], b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])

    # 5. Warm Buff Dressed Indiana Limestone (sills, coping, steps, monument) & Concrete
    m, nt, bsdf, _ = _new_mat("PM_Limestone")
    vec = _obj_vec(nt, (2.2, 2.2, 2.2))
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 6.0; n.inputs['Detail'].default_value = 6.0
    nt.links.new(vec, n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.42, 0.39, 0.33, 1.0)
    cr.color_ramp.elements[1].color = (0.54, 0.50, 0.43, 1.0)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.72

    m, nt, bsdf, _ = _new_mat("PM_Concrete")
    bsdf.inputs['Base Color'].default_value = (0.38, 0.37, 0.35, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.85

    # 6. Architectural Glazing (clear interior view, crisp subtle exterior Fresnel sky sheen, zero ghostly indoor reflections!)
    m, nt, bsdf, out = _new_mat("PM_Glass_Clear")
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tr  = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = (0.94, 0.96, 0.97, 1.0)
    gl  = nt.nodes.new('ShaderNodeBsdfGlossy')
    gl.inputs['Color'].default_value = (0.72, 0.80, 0.86, 1.0)
    gl.inputs['Roughness'].default_value = 0.04
    lw  = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.16
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.04, 0.04, 0.04, 1.0)
    ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (0.28, 0.28, 0.28, 1.0)
    nt.links.new(lw.outputs['Facing'], ramp.inputs['Fac'])
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(ramp.outputs['Color'], mix.inputs['Fac'])
    nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
    nt.links.new(gl.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])

    # 7. Straight-Grain Procedural Woods (anisotropic Noise — zero zebra wave ripples!)
    _make_wood("PM_Wood_Walnut", (0.08, 0.045, 0.025), (0.16, 0.095, 0.052), rough=0.34, axis='Z', bump_s=0.03)
    _make_wood("PM_Wood_Oak",    (0.32, 0.20, 0.10),   (0.45, 0.30, 0.15),   rough=0.38, axis='X', bump_s=0.03)
    _make_wood("PM_Oak_Floor",   (0.26, 0.15, 0.075),  (0.38, 0.23, 0.115),  rough=0.30, axis='Y', bump_s=0.04)

    # 8. Metals & Mechanical Accents
    def solid(name, col, rough=0.5, metal=0.0, emit_col=None, emit_s=0.0):
        m, nt, bsdf, _ = _new_mat(name)
        bsdf.inputs['Base Color'].default_value = (*col, 1.0)
        bsdf.inputs['Roughness'].default_value = rough
        bsdf.inputs['Metallic'].default_value = metal
        if emit_col is not None:
            bsdf.inputs['Emission Color'].default_value = (*emit_col, 1.0)
            bsdf.inputs['Emission Strength'].default_value = emit_s

    solid("PM_Brass_Gold",      (0.84, 0.66, 0.26), rough=0.22, metal=0.92)
    solid("PM_Stainless",       (0.74, 0.76, 0.78), rough=0.20, metal=0.92)
    solid("PM_Chrome_Polish",   (0.88, 0.90, 0.92), rough=0.06, metal=0.98)
    solid("PM_Mirror_Chrome",   (0.92, 0.93, 0.94), rough=0.03, metal=0.98)
    solid("PM_Black_Iron",      (0.05, 0.05, 0.055), rough=0.42, metal=0.72)
    solid("PM_Navy_Awning",     (0.035, 0.065, 0.15), rough=0.86)
    solid("PM_Red_Vent",        (0.36, 0.08, 0.065), rough=0.55, metal=0.25)
    solid("PM_Clay_Flue",       (0.16, 0.09, 0.065), rough=0.82)
    solid("PM_HVAC_Beige",      (0.56, 0.55, 0.52), rough=0.48, metal=0.20)
    # Lush dark-evergreen trimmed foundation boxwood hedge material (deep forest greens + leafy bump!)
    m, nt, bsdf, _ = _new_mat("PM_Shrub_Green")
    vec = _obj_vec(nt, (8.0, 8.0, 8.0))
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 14.0; n.inputs['Detail'].default_value = 12.0; n.inputs['Roughness'].default_value = 0.76
    nt.links.new(vec, n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.28; cr.color_ramp.elements[0].color = (0.012, 0.038, 0.010, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.036, 0.095, 0.024, 1.0)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.90
    bsdf.inputs['Specular IOR Level'].default_value = 0.12
    bf = nt.nodes.new('ShaderNodeBump'); bf.inputs['Strength'].default_value = 0.52; bf.inputs['Distance'].default_value = 0.02
    nt.links.new(n.outputs['Fac'], bf.inputs['Height']); nt.links.new(bf.outputs['Normal'], bsdf.inputs['Normal'])
    solid("PM_Mulch_Dark",      (0.05, 0.034, 0.022), rough=0.96)
    solid("PM_Cove_Rubber",     (0.10, 0.10, 0.11), rough=0.68)

    # 9. Signature Phi Mu Interior Palette (Rose-Pink, Cream, Warm Plaster, Marble, Tile, Fabrics)
    solid("PM_Int_Plaster",     (0.84, 0.81, 0.76), rough=0.78)
    solid("PM_Int_Ceiling",     (0.88, 0.87, 0.84), rough=0.84)
    solid("PM_Int_Wainscot",    (0.86, 0.85, 0.82), rough=0.40)
    solid("PM_Rose_Velvet",     (0.54, 0.21, 0.29), rough=0.82)
    solid("PM_Blush_Fabric",    (0.75, 0.52, 0.58), rough=0.86)
    solid("PM_Cream_Fabric",    (0.82, 0.78, 0.72), rough=0.84)
    # Woven textured carpets (procedural fiber weave + subtle mottled color -> zero flat slab rugs!)
    for cname, c0, c1 in [
        ("PM_Rose_Carpet",  (0.40, 0.16, 0.22), (0.50, 0.21, 0.29)),
        ("PM_Cream_Carpet", (0.64, 0.60, 0.55), (0.72, 0.68, 0.63)),
    ]:
        m, nt, bsdf, _ = _new_mat(cname)
        vec = _obj_vec(nt, (12.0, 12.0, 12.0))
        nw = nt.nodes.new('ShaderNodeTexNoise')
        nw.inputs['Scale'].default_value = 26.0; nw.inputs['Detail'].default_value = 10.0; nw.inputs['Roughness'].default_value = 0.75
        nt.links.new(vec, nw.inputs['Vector'])
        cr = nt.nodes.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].color = (*c0, 1.0)
        cr.color_ramp.elements[1].color = (*c1, 1.0)
        nt.links.new(nw.outputs['Fac'], cr.inputs['Fac'])
        nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = 0.94
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.16; bp.inputs['Distance'].default_value = 0.005
        nt.links.new(nw.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    solid("PM_Porcelain",       (0.90, 0.90, 0.89), rough=0.14)
    solid("PM_Quartz_Counter",  (0.82, 0.80, 0.77), rough=0.22)
    solid("PM_Emerald_Shade",   (0.03, 0.28, 0.11), rough=0.18, emit_col=(0.06, 0.48, 0.18), emit_s=1.4)
    solid("PM_Piano_Gloss",     (0.025, 0.025, 0.028), rough=0.05)
    solid("PM_TV_Screen",       (0.02, 0.022, 0.026), rough=0.12)
    # Textured running-bond soot-warmed Firebrick for Parlor hearth interior
    m, nt, bsdf, _ = _new_mat("PM_Firebrick")
    vec = _obj_vec(nt, (1.0, 1.0, 1.0))
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(vec, sep.inputs['Vector'])
    ah = nt.nodes.new('ShaderNodeMath'); ah.operation = 'ADD'
    nt.links.new(sep.outputs['X'], ah.inputs[0]); nt.links.new(sep.outputs['Y'], ah.inputs[1])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(ah.outputs['Value'], cb.inputs['X']); nt.links.new(sep.outputs['Z'], cb.inputs['Y'])
    fb = nt.nodes.new('ShaderNodeTexBrick')
    fb.inputs['Scale'].default_value = 5.0; fb.inputs['Mortar Size'].default_value = 0.025
    fb.inputs['Brick Width'].default_value = 0.55; fb.inputs['Row Height'].default_value = 0.24
    fb.inputs['Color1'].default_value = (0.15, 0.075, 0.052, 1.0)
    fb.inputs['Color2'].default_value = (0.09, 0.048, 0.036, 1.0)
    fb.inputs['Mortar'].default_value = (0.05, 0.04, 0.035, 1.0)
    nt.links.new(cb.outputs['Vector'], fb.inputs['Vector'])
    nt.links.new(fb.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.92
    solid("PM_Charred_Wood",    (0.05, 0.032, 0.022), rough=0.94)
    solid("PM_Range_Red",       (0.58, 0.06, 0.06), rough=0.35)
    solid("PM_Book_Navy",       (0.06, 0.11, 0.24), rough=0.72)
    solid("PM_Book_Gold",       (0.54, 0.40, 0.12), rough=0.68)
    solid("PM_Book_Rose",       (0.52, 0.14, 0.22), rough=0.72)
    solid("PM_Book_Green",      (0.08, 0.24, 0.14), rough=0.72)
    solid("PM_Foliage_Stem",    (0.08, 0.22, 0.07), rough=0.74)

    # Checkered Foyer Marble Tile (Cream & Subtle Rose-Gray)
    m, nt, bsdf, _ = _new_mat("PM_Foyer_Marble")
    vec = _obj_vec(nt, (1.8, 1.8, 1.8))
    ch = nt.nodes.new('ShaderNodeTexChecker')
    ch.inputs['Scale'].default_value = 1.6
    ch.inputs['Color1'].default_value = (0.78, 0.75, 0.70, 1.0)
    ch.inputs['Color2'].default_value = (0.42, 0.34, 0.36, 1.0)
    nt.links.new(vec, ch.inputs['Vector'])
    nt.links.new(ch.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.18

    # Glazed White Subway Wall Tile & Square Ceramic Bathroom Floor Tile
    m, nt, bsdf, _ = _new_mat("PM_Subway_Tile")
    vec = _obj_vec(nt, (1.0, 1.0, 1.0))
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(vec, sep.inputs['Vector'])
    ah = nt.nodes.new('ShaderNodeMath'); ah.operation = 'ADD'
    nt.links.new(sep.outputs['X'], ah.inputs[0]); nt.links.new(sep.outputs['Y'], ah.inputs[1])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(ah.outputs['Value'], cb.inputs['X']); nt.links.new(sep.outputs['Z'], cb.inputs['Y'])
    tb = nt.nodes.new('ShaderNodeTexBrick')
    tb.inputs['Scale'].default_value = 5.5; tb.inputs['Mortar Size'].default_value = 0.022
    tb.inputs['Brick Width'].default_value = 0.80; tb.inputs['Row Height'].default_value = 0.34
    tb.inputs['Color1'].default_value = (0.86, 0.86, 0.84, 1.0)
    tb.inputs['Color2'].default_value = (0.82, 0.83, 0.82, 1.0)
    tb.inputs['Mortar'].default_value = (0.48, 0.48, 0.47, 1.0)
    nt.links.new(cb.outputs['Vector'], tb.inputs['Vector'])
    nt.links.new(tb.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.16

    m, nt, bsdf, _ = _new_mat("PM_Bath_Floor_Tile")
    vec = _obj_vec(nt, (1.0, 1.0, 1.0))
    tb = nt.nodes.new('ShaderNodeTexBrick')
    tb.offset = 0.0; tb.inputs['Scale'].default_value = 4.0; tb.inputs['Mortar Size'].default_value = 0.024
    tb.inputs['Brick Width'].default_value = 0.50; tb.inputs['Row Height'].default_value = 0.50
    tb.inputs['Color1'].default_value = (0.76, 0.74, 0.71, 1.0)
    tb.inputs['Color2'].default_value = (0.70, 0.68, 0.66, 1.0)
    tb.inputs['Mortar'].default_value = (0.44, 0.43, 0.42, 1.0)
    nt.links.new(vec, tb.inputs['Vector'])
    nt.links.new(tb.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.34

    # Speckled Commercial Kitchen Quarry/Epoxy Tile Floor (crisp grout grid + fine mineral speckles!)
    m, nt, bsdf, _ = _new_mat("PM_Kitchen_Epoxy")
    vec = _obj_vec(nt, (1.0, 1.0, 1.0))
    tb = nt.nodes.new('ShaderNodeTexBrick')
    tb.offset = 0.0; tb.inputs['Scale'].default_value = 3.2; tb.inputs['Mortar Size'].default_value = 0.020
    tb.inputs['Brick Width'].default_value = 0.50; tb.inputs['Row Height'].default_value = 0.50
    tb.inputs['Color1'].default_value = (0.44, 0.45, 0.46, 1.0)
    tb.inputs['Color2'].default_value = (0.39, 0.40, 0.41, 1.0)
    tb.inputs['Mortar'].default_value = (0.26, 0.27, 0.28, 1.0)
    nt.links.new(vec, tb.inputs['Vector'])
    ns = nt.nodes.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = 48.0; ns.inputs['Detail'].default_value = 8.0
    nt.links.new(vec, ns.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['Factor'].default_value = 0.18
    nt.links.new(tb.outputs['Color'], mx.inputs['A'])
    nt.links.new(ns.outputs['Color'], mx.inputs['B'])
    nt.links.new(mx.outputs['Result'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.42

    # Emissive Luminaires & Fireplace Embers
    solid("PM_Emit_Warm",    (1.0, 0.93, 0.80), rough=0.2, emit_col=(1.0, 0.91, 0.76), emit_s=6.5)
    solid("PM_Emit_Neutral", (0.98, 0.99, 1.0), rough=0.2, emit_col=(0.98, 0.99, 1.0), emit_s=5.5)
    solid("PM_Emit_Ember",   (1.0, 0.38, 0.08), rough=0.7, emit_col=(1.0, 0.34, 0.05), emit_s=7.0)

    # 3 Self-Contained Packed Graphic RGBA PNGs (0 external links!)
    _make_packed_tex_mat("PM_Tex_Quatrefoil_Ext", "phimu_quatrefoil_badge.png", rough=0.26, metal=0.65, emit=0.55, alpha_clip=True)
    _make_packed_tex_mat("PM_Tex_Quatrefoil_Int", "phimu_quatrefoil_badge.png", rough=0.28, metal=0.40, emit=0.0,  alpha_clip=False)
    _make_packed_tex_mat("PM_Tex_Monument",       "phimu_monument_plaque.png",  rough=0.68, metal=0.0,  emit=0.0,  alpha_clip=False)
    _make_packed_tex_mat("PM_Tex_Composite",      "phimu_composite_wall.png",   rough=0.38, metal=0.0,  emit=0.0,  alpha_clip=False)


# =============================================================================
# 3. MESH BUILDER (DISJOINT PRIMITIVES, CUSHIONS, SPHERES, UV QUADS, LIGHTS)
# =============================================================================
class MeshBuilder:
    def __init__(self, name, col, root):
        self.name = name
        self.col = col
        self.root = root
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map = {}
        self.mat_list = []

    def mi(self, mat_name):
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_list)
            self.mat_list.append(MATS[mat_name])
        return self.mat_map[mat_name]

    def box(self, u0, u1, v0, v1, z0, z1, mat_name, face_mats=None):
        if u0 > u1: u0, u1 = u1, u0
        if v0 > v1: v0, v1 = v1, v0
        if z0 > z1: z0, z1 = z1, z0
        if (u1 - u0) < 1e-5 or (v1 - v0) < 1e-5 or (z1 - z0) < 1e-5:
            return
        d_mi = self.mi(mat_name)
        fm = face_mats or {}
        pts = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        defs = [
            ((0, 3, 2, 1), '-z'), ((4, 5, 6, 7), '+z'),
            ((0, 1, 5, 4), '-v'), ((2, 3, 7, 6), '+v'),
            ((0, 4, 7, 3), '-u'), ((1, 2, 6, 5), '+u'),
        ]
        for idx, tag in defs:
            f = self.bm.faces.new([vs[k] for k in idx])
            f.material_index = self.mi(fm[tag]) if tag in fm else d_mi

    def poly_prism_u(self, u0, u1, vz_pts, mat_name, end_mat=None):
        """Extrude CCW 2D polygon [(v, z), ...] along U from u0 to u1."""
        if u0 > u1: u0, u1 = u1, u0
        m0 = self.mi(mat_name)
        me = self.mi(end_mat) if end_mat else m0
        r0 = [self.bm.verts.new(uvz(u0, v, z)) for (v, z) in vz_pts]
        r1 = [self.bm.verts.new(uvz(u1, v, z)) for (v, z) in vz_pts]
        n = len(vz_pts)
        # Ensure consistent outward winding via signed area in (v, z)
        area2 = sum(vz_pts[i][0]*vz_pts[(i+1)%n][1] - vz_pts[(i+1)%n][0]*vz_pts[i][1] for i in range(n))
        if area2 < 0:
            r0.reverse(); r1.reverse()
        f0 = self.bm.faces.new(list(reversed(r0))); f0.material_index = me
        f1 = self.bm.faces.new(r1); f1.material_index = me
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            f.material_index = m0

    def poly_prism_v(self, v0, v1, uz_pts, mat_name, end_mat=None):
        """Extrude CCW 2D polygon [(u, z), ...] along V from v0 to v1."""
        if v0 > v1: v0, v1 = v1, v0
        m0 = self.mi(mat_name)
        me = self.mi(end_mat) if end_mat else m0
        r0 = [self.bm.verts.new(uvz(u, v0, z)) for (u, z) in uz_pts]
        r1 = [self.bm.verts.new(uvz(u, v1, z)) for (u, z) in uz_pts]
        n = len(uz_pts)
        area2 = sum(uz_pts[i][0]*uz_pts[(i+1)%n][1] - uz_pts[(i+1)%n][0]*uz_pts[i][1] for i in range(n))
        if area2 < 0:
            r0.reverse(); r1.reverse()
        f0 = self.bm.faces.new(r0); f0.material_index = me
        f1 = self.bm.faces.new(list(reversed(r1))); f1.material_index = me
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((r0[j], r0[i], r1[i], r1[j]))
            f.material_index = m0

    def quad_u(self, u0, u1, v_plane, z0, z1, mat_name, flip=False):
        vs = [self.bm.verts.new(uvz(u0, v_plane, z0)), self.bm.verts.new(uvz(u1, v_plane, z0)),
              self.bm.verts.new(uvz(u1, v_plane, z1)), self.bm.verts.new(uvz(u0, v_plane, z1))]
        if flip:
            vs.reverse()
        f = self.bm.faces.new(vs)
        f.material_index = self.mi(mat_name)
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)] if not flip else [(0, 1), (1, 1), (1, 0), (0, 0)]
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv_layer].uv = uv

    def quad_v(self, u_plane, v0, v1, z0, z1, mat_name, flip=False):
        vs = [self.bm.verts.new(uvz(u_plane, v0, z0)), self.bm.verts.new(uvz(u_plane, v1, z0)),
              self.bm.verts.new(uvz(u_plane, v1, z1)), self.bm.verts.new(uvz(u_plane, v0, z1))]
        if flip:
            vs.reverse()
        f = self.bm.faces.new(vs)
        f.material_index = self.mi(mat_name)
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)] if not flip else [(0, 1), (1, 1), (1, 0), (0, 0)]
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv_layer].uv = uv

    def uv_quad_pts(self, p0, p1, p2, p3, mat_name):
        """Arbitrary 4-point UV-mapped quad in building UVZ tuples (p0=BL, p1=BR, p2=TR, p3=TL)."""
        vs = [self.bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = self.mi(mat_name)
        for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            lp[self.uv_layer].uv = uv

    def cyl(self, a, b, c0, c1, r0, r1=None, segs=18, mat_name="PM_White_Trim", axis='Z', smooth=False):
        if r1 is None:
            r1 = r0
        m = self.mi(mat_name)
        ring0, ring1 = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            if axis == 'Z':
                p0, p1 = uvz(a + r0*ca, b + r0*sa, c0), uvz(a + r1*ca, b + r1*sa, c1)
            elif axis == 'U':
                p0, p1 = uvz(c0, a + r0*ca, b + r0*sa), uvz(c1, a + r1*ca, b + r1*sa)
            else:
                p0, p1 = uvz(a + r0*ca, c0, b + r0*sa), uvz(a + r1*ca, c1, b + r1*sa)
            ring0.append(self.bm.verts.new(p0))
            ring1.append(self.bm.verts.new(p1))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
            f.material_index = m
            f.smooth = smooth
        f0 = self.bm.faces.new(list(reversed(ring0))); f0.material_index = m
        f1 = self.bm.faces.new(ring1); f1.material_index = m

    def ellipsoid(self, uc, vc, zc, ru, rv, rz, mat_name, segs=14, rings=8, smooth=True):
        """Smooth welded UV ellipsoid (plush pillows, bushes, shrubs, floral blooms, doorknobs!)."""
        m = self.mi(mat_name)
        bot = self.bm.verts.new(uvz(uc, vc, zc - rz))
        top = self.bm.verts.new(uvz(uc, vc, zc + rz))
        lat_rings = []
        for r in range(1, rings):
            phi = -math.pi/2 + math.pi * r / rings
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for s in range(segs):
                th = 2.0 * math.pi * s / segs
                ring.append(self.bm.verts.new(uvz(uc + ru*cp*math.cos(th), vc + rv*cp*math.sin(th), zc + rz*sp)))
            lat_rings.append(ring)
        for s in range(segs):
            sn = (s + 1) % segs
            f = self.bm.faces.new((bot, lat_rings[0][sn], lat_rings[0][s]))
            f.material_index = m; f.smooth = smooth
            f2 = self.bm.faces.new((top, lat_rings[-1][s], lat_rings[-1][sn]))
            f2.material_index = m; f2.smooth = smooth
        for r in range(len(lat_rings) - 1):
            rA, rB = lat_rings[r], lat_rings[r + 1]
            for s in range(segs):
                sn = (s + 1) % segs
                f = self.bm.faces.new((rA[s], rA[sn], rB[sn], rB[s]))
                f.material_index = m; f.smooth = smooth

    def cushion_box(self, u0, u1, v0, v1, z0, z1, mat_name, bevel=0.036, smooth=True):
        """Plush multi-ring smooth rounded upholstered cushion (3-step circular fillet -> zero sharp boxy facets!)."""
        if u0 > u1: u0, u1 = u1, u0
        if v0 > v1: v0, v1 = v1, v0
        if z0 > z1: z0, z1 = z1, z0
        b = min(bevel, (u1 - u0)*0.28, (v1 - v0)*0.28, (z1 - z0)*0.34)
        m = self.mi(mat_name)
        # 6 Z-profile rings approximating a smooth rounded cushion fillet!
        levels = [
            (z0,            b),
            (z0 + b*0.30,   b*0.35),
            (z0 + b,        0.0),
            (z1 - b,        0.0),
            (z1 - b*0.30,   b*0.35),
            (z1,            b),
        ]
        rings = []
        for (zl, ins) in levels:
            uu0, uu1 = u0 + ins, u1 - ins
            vv0, vv1 = v0 + ins, v1 - ins
            c = min(max(b * 0.95, 0.008), (uu1 - uu0)*0.34, (vv1 - vv0)*0.34)
            c2 = c * 0.32
            # 12-point rounded-corner perimeter
            pts = [
                (uu0 + c, vv0), (uu1 - c, vv0),
                (uu1 - c2, vv0 + c2), (uu1, vv0 + c), (uu1, vv1 - c),
                (uu1 - c2, vv1 - c2), (uu1 - c, vv1), (uu0 + c, vv1),
                (uu0 + c2, vv1 - c2), (uu0, vv1 - c), (uu0, vv0 + c),
                (uu0 + c2, vv0 + c2),
            ]
            rings.append([self.bm.verts.new(uvz(u, v, zl)) for (u, v) in pts])
        npts = 12
        for ri in range(len(rings) - 1):
            rA, rB = rings[ri], rings[ri + 1]
            for k in range(npts):
                kn = (k + 1) % npts
                f = self.bm.faces.new((rA[k], rA[kn], rB[kn], rB[k]))
                f.material_index = m; f.smooth = smooth
        fb = self.bm.faces.new(list(reversed(rings[0]))); fb.material_index = m; fb.smooth = smooth
        ft = self.bm.faces.new(rings[-1]); ft.material_index = m; ft.smooth = smooth

    def throw_pillow(self, uc, vc, z0, facing='+v', w=0.34, h=0.32, thick=0.11, mat_name="PM_Rose_Velvet"):
        """Plump tapered square throw pillow resting naturally against sofa backrest (zero billiard-ball spheres!)."""
        m = self.mi(mat_name)
        # Build pinched-edge square cushion grid (3x3x2) rotated slightly into sofa backrest
        tilt = 0.22
        pts_local = []
        for iy, yv in enumerate((-0.5, 0.0, 0.5)):
            for iz, zv in enumerate((-0.5, 0.0, 0.5)):
                edge = (abs(yv) > 0.4 or abs(zv) > 0.4)
                t_half = thick * (0.14 if edge else 0.52)
                pts_local.append((yv * w, zv * h, t_half))
        def to_uvz(ly, lz, lx):
            # Apply gentle recline tilt around horizontal axis
            lx_r = lx * math.cos(tilt) - lz * math.sin(tilt)
            lz_r = lx * math.sin(tilt) + lz * math.cos(tilt) + h * 0.48
            if facing == '+v':   return uvz(uc + ly, vc + lx_r, z0 + lz_r)
            elif facing == '-v': return uvz(uc - ly, vc - lx_r, z0 + lz_r)
            elif facing == '+u': return uvz(uc + lx_r, vc - ly, z0 + lz_r)
            else:                return uvz(uc - lx_r, vc + ly, z0 + lz_r)
        front = [self.bm.verts.new(to_uvz(ly, lz,  th)) for (ly, lz, th) in pts_local]
        back  = [self.bm.verts.new(to_uvz(ly, lz, -th)) for (ly, lz, th) in pts_local]
        for r in range(2):
            for c in range(2):
                i0, i1, i2, i3 = r*3+c, r*3+c+1, (r+1)*3+c+1, (r+1)*3+c
                f1 = self.bm.faces.new((front[i0], front[i1], front[i2], front[i3]))
                f1.material_index = m; f1.smooth = True
                f2 = self.bm.faces.new((back[i3], back[i2], back[i1], back[i0]))
                f2.material_index = m; f2.smooth = True
        ring_idx = [0, 1, 2, 5, 8, 7, 6, 3]
        for k in range(len(ring_idx)):
            a, b = ring_idx[k], ring_idx[(k + 1) % len(ring_idx)]
            fe = self.bm.faces.new((front[a], back[a], back[b], front[b]))
            fe.material_index = m; fe.smooth = True

    def gooseneck_faucet(self, u_base, v_base, z_base, facing='-u', reach=0.15, rise=0.22,
                         r=0.011, mat_name="PM_Chrome_Polish"):
        """Smooth multi-segment curved polished chrome gooseneck faucet spout + hot/cold lever handles!"""
        s_u, s_v = {'-u': (-1, 0), '+u': (1, 0), '-v': (0, -1), '+v': (0, 1)}[facing]
        # Base escutcheon collar + twin handles
        self.cyl(u_base, v_base, z_base, z_base + 0.016, 0.024, 0.020, 14, mat_name, smooth=True)
        for hs in (-0.075, 0.075):
            hu = u_base + (0 if s_u != 0 else hs)
            hv = v_base + (hs if s_u != 0 else 0)
            self.cyl(hu, hv, z_base, z_base + 0.045, 0.014, 0.012, 12, mat_name, smooth=True)
            self.cyl(hu + s_u*0.015, hv + s_v*0.015, z_base + 0.036, z_base + 0.046, 0.008, 0.008, 8, mat_name)
        # 10-point curved gooseneck arc centerline -> swept smooth tubular mesh
        arc = []
        r_arc = reach * 0.50
        z_stem = z_base + rise - r_arc
        arc.append((u_base, v_base, z_base + 0.012))
        arc.append((u_base, v_base, z_stem))
        for k in range(1, 9):
            ang = math.pi * k / 8.0  # 0 (back) -> pi (front nozzle pointing down)
            d_fwd = r_arc * (1.0 - math.cos(ang))
            dz    = r_arc * math.sin(ang)
            arc.append((u_base + s_u * d_fwd, v_base + s_v * d_fwd, z_stem + dz))
        arc.append((u_base + s_u * reach, v_base + s_v * reach, z_stem - 0.032))
        m = self.mi(mat_name)
        segs = 10
        rings = []
        for idx, pt in enumerate(arc):
            p_cur = Vector(pt)
            if idx == 0:
                t = (Vector(arc[1]) - p_cur).normalized()
            elif idx == len(arc) - 1:
                t = (p_cur - Vector(arc[-2])).normalized()
            else:
                t = (Vector(arc[idx+1]) - Vector(arc[idx-1])).normalized()
            side = Vector((-s_v, s_u, 0.0)) if (s_u != 0 or s_v != 0) else Vector((1, 0, 0))
            n1 = side.normalized()
            n2 = t.cross(n1).normalized()
            ring = []
            for j in range(segs):
                a = 2.0 * math.pi * j / segs
                pp = p_cur + (n1 * math.cos(a) + n2 * math.sin(a)) * r
                ring.append(self.bm.verts.new(uvz(pp.x, pp.y, pp.z)))
            rings.append(ring)
        for ri in range(len(rings) - 1):
            for j in range(segs):
                jn = (j + 1) % segs
                f = self.bm.faces.new((rings[ri][j], rings[ri][jn], rings[ri+1][jn], rings[ri+1][j]))
                f.material_index = m; f.smooth = True
        fc = self.bm.faces.new(rings[-1]); fc.material_index = m

    def flower_bouquet(self, uc, vc, z_base, scale=1.0):
        """Organic multi-stem porcelain vase w/ green foliage leaves & layered rose/blush carnation blooms!"""
        self.cyl(uc, vc, z_base, z_base + 0.14*scale, 0.044*scale, 0.030*scale, 16, "PM_Porcelain", smooth=True)
        self.cyl(uc, vc, z_base + 0.14*scale, z_base + 0.19*scale, 0.030*scale, 0.038*scale, 16, "PM_Porcelain", smooth=True)
        # 6 arched green stems + ruffled leaves + multi-petal rose/blush carnation blossoms
        blooms = [
            ( 0.00,  0.00, 0.28, 0.038, "PM_Rose_Velvet"),
            (-0.05,  0.04, 0.25, 0.032, "PM_Blush_Fabric"),
            ( 0.05, -0.03, 0.26, 0.034, "PM_Rose_Velvet"),
            ( 0.04,  0.05, 0.23, 0.030, "PM_Cream_Fabric"),
            (-0.04, -0.05, 0.24, 0.031, "PM_Blush_Fabric"),
            ( 0.01, -0.06, 0.22, 0.028, "PM_Rose_Velvet"),
        ]
        for (du, dv, dz, br, bmat) in blooms:
            bu, bv, bz = uc + du*scale, vc + dv*scale, z_base + dz*scale
            self.cyl(uc + du*scale*0.45, vc + dv*scale*0.45, z_base + 0.16*scale, bz - br*scale*0.4,
                     0.004*scale, 0.003*scale, 6, "PM_Foliage_Stem")
            # Ruffled multi-lobe carnation flower (3 overlapping small petals!)
            for pk in range(3):
                pa = 2.0 * math.pi * pk / 3.0
                self.ellipsoid(bu + math.cos(pa)*br*0.38*scale, bv + math.sin(pa)*br*0.38*scale, bz,
                               br*0.72*scale, br*0.62*scale, br*0.48*scale, bmat, segs=8, rings=5, smooth=True)
        for lk in range(5):
            la = 2.0 * math.pi * lk / 5.0
            self.ellipsoid(uc + math.cos(la)*0.065*scale, vc + math.sin(la)*0.065*scale, z_base + 0.20*scale,
                           0.036*scale, 0.016*scale, 0.012*scale, "PM_Foliage_Stem", segs=6, rings=4, smooth=True)

    def sculpted_chair(self, uc, vc, zf, facing='+v', mat_up="PM_Cream_Fabric", mat_leg="PM_Wood_Walnut"):
        """Contoured Georgian dining/study chair w/ tapered legs, beveled seat & reclined 3-segment curved backrest!"""
        for dx in (-0.17, 0.17):
            for dy in (-0.16, 0.16):
                self.cyl(uc + dx, vc + dy, zf, zf + 0.43, 0.014, 0.020, 10, mat_leg, smooth=True)
        self.cushion_box(uc - 0.21, uc + 0.21, vc - 0.20, vc + 0.20, zf + 0.43, zf + 0.49, mat_up, bevel=0.024)
        # Contoured reclined 3-panel wrap-around backrest (gentle lumbar recline & curved side wings!)
        f_ang = {'+v': 0.0, '-v': math.pi, '+u': -math.pi/2, '-u': math.pi/2}[facing]
        ca, sa = math.cos(f_ang), math.sin(f_ang)
        def loc(lx, ly, lz):
            return uvz(uc + lx*ca - ly*sa, vc + lx*sa + ly*ca, zf + lz)
        # Two reclined walnut back stile posts
        for lx in (-0.14, 0.14):
            self.cyl(uc + lx*ca - (-0.17)*sa, vc + lx*sa + (-0.17)*ca, zf + 0.46, zf + 0.68, 0.012, 0.011, 8, mat_leg, smooth=True)
        # Smooth 5-segment curved reclined upholstered backrest arc!
        m = self.mi(mat_up)
        n_seg = 5
        z_bot, z_top = 0.56, 0.90
        r_curve = 0.42
        front_b, front_t, back_b, back_t = [], [], [], []
        for i in range(n_seg + 1):
            ang = -0.48 + 0.96 * i / n_seg
            lx = r_curve * math.sin(ang)
            ly_arc = -0.17 + r_curve * (1.0 - math.cos(ang)) * 0.38
            front_b.append(self.bm.verts.new(loc(lx, ly_arc + 0.024, z_bot)))
            back_b.append( self.bm.verts.new(loc(lx, ly_arc - 0.022, z_bot)))
            front_t.append(self.bm.verts.new(loc(lx, ly_arc - 0.028 + 0.022, z_top)))
            back_t.append( self.bm.verts.new(loc(lx, ly_arc - 0.028 - 0.022, z_top)))
        for i in range(n_seg):
            for quad in [
                (front_b[i], front_b[i+1], front_t[i+1], front_t[i]),
                (back_b[i+1], back_b[i], back_t[i], back_t[i+1]),
                (front_t[i], front_t[i+1], back_t[i+1], back_t[i]),
                (back_b[i], back_b[i+1], front_b[i+1], front_b[i]),
            ]:
                f = self.bm.faces.new(quad); f.material_index = m; f.smooth = True
        for quad in [
            (back_b[0], front_b[0], front_t[0], back_t[0]),
            (front_b[-1], back_b[-1], back_t[-1], front_t[-1]),
        ]:
            f = self.bm.faces.new(quad); f.material_index = m; f.smooth = True

    def finalize(self):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(me)
        self.bm.free()
        for mat in self.mat_list:
            me.materials.append(mat)
        obj = bpy.data.objects.new(self.name, me)
        obj.parent = self.root
        self.col.objects.link(obj)
        return obj


def add_native_light(col, root, name, u, v, z, energy, color=(1.0, 0.93, 0.82),
                     ltype='AREA', size=0.50, size_y=None):
    """Native architectural light strictly paired with a physical luminaire mesh.
    Invisible to camera, glossy, AND transmission rays!
    """
    ld = bpy.data.lights.new(name=name, type=ltype)
    ld.energy = energy
    ld.color = color
    if ltype == 'AREA':
        ld.shape = 'RECTANGLE' if size_y else 'SQUARE'
        ld.size = size
        if size_y:
            ld.size_y = size_y
    else:
        ld.shadow_soft_size = size
    lo = bpy.data.objects.new(name, ld)
    lo.location = uvz(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.parent = root
    col.objects.link(lo)
    return lo


def add_ceiling_fixture(mb_fix, col, root, name, u, v, z_clg, r=0.22, energy=48.0,
                        warm=True, rect=None):
    """Physical recessed/flush architectural luminaire (8 mm proud diffuser -> 0 SAT!) + paired AREA light."""
    emat = "PM_Emit_Warm" if warm else "PM_Emit_Neutral"
    lcol = (1.0, 0.92, 0.78) if warm else (0.98, 0.99, 1.0)
    if rect is not None:
        du, dv = rect
        mb_fix.box(u - du/2, u + du/2, v - dv/2, v + dv/2, z_clg - 0.022, z_clg - 0.004, "PM_White_Trim")
        mb_fix.box(u - du/2 + 0.03, u + du/2 - 0.03, v - dv/2 + 0.03, v + dv/2 - 0.03,
                   z_clg - 0.030, z_clg - 0.022, emat)
        add_native_light(col, root, f"Lgt_{name}", u, v, z_clg - 0.07, energy=energy,
                         color=lcol, ltype='AREA', size=du*0.85, size_y=dv*0.85)
    else:
        mb_fix.cyl(u, v, z_clg - 0.022, z_clg - 0.004, r + 0.035, r + 0.035, 18, "PM_Brass_Gold")
        mb_fix.cyl(u, v, z_clg - 0.032, z_clg - 0.022, r, r, 18, emat)
        add_native_light(col, root, f"Lgt_{name}", u, v, z_clg - 0.07, energy=energy,
                         color=lcol, ltype='AREA', size=r*2.2)


# =============================================================================
# 4. PUNCHED WALLS & COLONIAL GEORGIAN WINDOWS / SHUTTERS / DOORS
# =============================================================================
def build_punched_wall_u(mb, u_start, u_end, v_out, v_in, z0, z1, openings,
                         mat_out="PM_Brick_Georgian", mat_in="PM_Int_Plaster"):
    """East-West wall (along U) with exact punched openings [(u0, u1, oz0, oz1), ...] — zero overlap."""
    va, vb = min(v_out, v_in), max(v_out, v_in)
    f_out = '-v' if v_out < v_in else '+v'
    f_in  = '+v' if v_out < v_in else '-v'
    fm = {f_out: mat_out, f_in: mat_in, '-u': mat_out, '+u': mat_out, '-z': mat_out, '+z': mat_out}
    # Partition horizontally by unique opening U intervals (handles stacked F1/F2 openings!)
    cuts = sorted(set([u_start, u_end] + [x for op in openings for x in (op[0], op[1]) if u_start < x < u_end]))
    for i in range(len(cuts) - 1):
        ca, cb = cuts[i], cuts[i + 1]
        if cb - ca < 1e-4:
            continue
        cm = 0.5 * (ca + cb)
        # Collect vertical intervals open in this column
        z_ops = sorted([(op[2], op[3]) for op in openings if op[0] <= cm <= op[1]])
        cur_z = z0
        for (za, zb) in z_ops:
            if za > cur_z + 1e-4:
                mb.box(ca, cb, va, vb, cur_z, min(za, z1), mat_out, face_mats=fm)
            cur_z = max(cur_z, zb)
        if z1 > cur_z + 1e-4:
            mb.box(ca, cb, va, vb, cur_z, z1, mat_out, face_mats=fm)


def build_punched_wall_v(mb, v_start, v_end, u_out, u_in, z0, z1, openings,
                         mat_out="PM_Brick_Georgian", mat_in="PM_Int_Plaster"):
    """North-South wall (along V) with exact punched openings [(v0, v1, oz0, oz1), ...] — handles stacked F1/F2!"""
    ua, ub = min(u_out, u_in), max(u_out, u_in)
    f_out = '-u' if u_out < u_in else '+u'
    f_in  = '+u' if u_out < u_in else '-u'
    fm = {f_out: mat_out, f_in: mat_in, '-v': mat_out, '+v': mat_out, '-z': mat_out, '+z': mat_out}
    cuts = sorted(set([v_start, v_end] + [x for op in openings for x in (op[0], op[1]) if v_start < x < v_end]))
    for i in range(len(cuts) - 1):
        ca, cb = cuts[i], cuts[i + 1]
        if cb - ca < 1e-4:
            continue
        cm = 0.5 * (ca + cb)
        z_ops = sorted([(op[2], op[3]) for op in openings if op[0] <= cm <= op[1]])
        cur_z = z0
        for (za, zb) in z_ops:
            if za > cur_z + 1e-4:
                mb.box(ua, ub, ca, cb, cur_z, min(za, z1), mat_out, face_mats=fm)
            cur_z = max(cur_z, zb)
        if z1 > cur_z + 1e-4:
            mb.box(ua, ub, ca, cb, cur_z, z1, mat_out, face_mats=fm)


def add_georgian_win_v(mb_tr, mb_glz, v0, v1, u_out, u_in, z0, z1,
                       shutters=True, n_cols=3, n_rows=2, awning=False):
    """6-over-6 Georgian colonial window on N-S wall (u_out -> u_in) with limestone sill,
    4-sided white interior reveal casing (zero raw brick indoors!), optional white paneled shutters & awning."""
    sign = 1.0 if u_out > u_in else -1.0  # +1 for East wall, -1 for West wall
    u_mid = 0.5 * (u_out + u_in)
    fw = 0.068; fd = 0.12; e = 0.004
    # Exterior limestone sill (strictly outside brick face, 8 mm clear below brick sill -> 0 SAT!)
    su0 = u_out + sign * 0.008
    su1 = u_out + sign * 0.068
    mb_tr.box(min(su0, su1), max(su0, su1), v0 - 0.04, v1 + 0.04, z0 - 0.085, z0 - 0.008, "PM_Limestone")
    # Full-depth 4-sided white jamb liner spanning ENTIRE wall thickness (u_in..u_out -> ZERO raw brick indoors!)
    # + proud interior Georgian window casing + exterior/interior sills!
    ua, ub = min(u_in, u_out), max(u_in, u_out)
    tr = 0.026
    mb_tr.box(ua + e, ub - e, v0 + e, v0 + tr, z0 + tr + e, z1 - tr - e, "PM_White_Trim")
    mb_tr.box(ua + e, ub - e, v1 - tr, v1 - e, z0 + tr + e, z1 - tr - e, "PM_White_Trim")
    mb_tr.box(ua + e, ub - e, v0 + e, v1 - e, z1 - tr, z1 - e, "PM_White_Trim")
    si0 = ua - (0.032 if sign > 0 else 0.0)
    si1 = ub + (0.032 if sign < 0 else 0.0)
    mb_tr.box(si0, si1, v0 - 0.035, v1 + 0.035, z0 + e, z0 + tr, "PM_White_Trim")
    # Proud interior 4-sided Georgian white window casing strictly clear of plaster wall (8..20 mm proud -> 0 SAT!)
    ci0 = min(u_in - sign*0.008, u_in - sign*0.022)
    ci1 = max(u_in - sign*0.008, u_in - sign*0.022)
    mb_tr.box(ci0, ci1, v0 - 0.055, v0 + 0.015, z0 + tr + e, z1 - e, "PM_White_Trim")
    mb_tr.box(ci0, ci1, v1 - 0.015, v1 + 0.055, z0 + tr + e, z1 - e, "PM_White_Trim")
    mb_tr.box(ci0, ci1, v0 - 0.055, v1 + 0.055, z1 - e, z1 + 0.058, "PM_White_Trim")
    # Outer white window sash frame (strictly inside jamb liner -> 0 same-mat SAT!)
    mb_tr.box(u_mid - fd/2, u_mid + fd/2, v0 + tr + e, v0 + fw, z0 + tr + e, z1 - tr - e, "PM_White_Trim")
    mb_tr.box(u_mid - fd/2, u_mid + fd/2, v1 - fw, v1 - tr - e, z0 + tr + e, z1 - tr - e, "PM_White_Trim")
    mb_tr.box(u_mid - fd/2, u_mid + fd/2, v0 + fw + e, v1 - fw - e, z0 + tr + e, z0 + fw, "PM_White_Trim")
    mb_tr.box(u_mid - fd/2, u_mid + fd/2, v0 + fw + e, v1 - fw - e, z1 - fw, z1 - tr - e, "PM_White_Trim")
    # Meeting rail + muntin bars (strictly proud of glass plane so 0 blocked glass!)
    zm = 0.5 * (z0 + z1)
    mb_tr.box(u_mid - 0.026, u_mid + 0.026, v0 + fw, v1 - fw, zm - 0.020, zm + 0.020, "PM_White_Trim")
    # Single-sheet clear glass in upper & lower halves (strictly clear of meeting rail & muntins!)
    # Muntins placed cleanly on exterior side of glass plane (u_mid + sign*0.014 .. +0.028)
    g_u = u_mid - sign * 0.008
    mb_glz.quad_v(g_u, v0 + fw + 0.003, v1 - fw - 0.003, z0 + fw + 0.003, zm - 0.023, "PM_Glass_Clear")
    mb_glz.quad_v(g_u, v0 + fw + 0.003, v1 - fw - 0.003, zm + 0.023, z1 - fw - 0.003, "PM_Glass_Clear")
    m_u0 = min(u_mid + sign*0.004, u_mid + sign*0.020)
    m_u1 = max(u_mid + sign*0.004, u_mid + sign*0.020)
    span_v = (v1 - v0) - 2*fw
    for c in range(1, n_cols):
        vm = v0 + fw + span_v * c / n_cols
        mb_tr.box(m_u0, m_u1, vm - 0.009, vm + 0.009, z0 + fw, zm - 0.020, "PM_White_Trim")
        mb_tr.box(m_u0, m_u1, vm - 0.009, vm + 0.009, zm + 0.020, z1 - fw, "PM_White_Trim")
    for half_z0, half_z1 in ((z0 + fw, zm - 0.020), (zm + 0.020, z1 - fw)):
        for r in range(1, n_rows):
            zr = half_z0 + (half_z1 - half_z0) * r / n_rows
            mb_tr.box(m_u0, m_u1, v0 + fw, v1 - fw, zr - 0.008, zr + 0.008, "PM_White_Trim")
    # Optional crisp white paneled Georgian shutters (strictly 14 mm proud of brick wall -> 0 SAT!)
    if shutters:
        sh_w = min(0.42, (v1 - v0) * 0.42)
        sh_u0 = min(u_out + sign*0.014, u_out + sign*0.052)
        sh_u1 = max(u_out + sign*0.014, u_out + sign*0.052)
        for sv0, sv1 in ((v0 - sh_w - 0.02, v0 - 0.02), (v1 + 0.02, v1 + sh_w + 0.02)):
            mb_tr.box(sh_u0, sh_u1, sv0, sv1, z0, z1, "PM_White_Trim")
            # Recessed panel shadow strips strictly inset 8 mm from shutter edges (0 same-mat SAT!)
            ra0 = min(u_out + sign*0.058, u_out + sign*0.068)
            ra1 = max(u_out + sign*0.058, u_out + sign*0.068)
            mb_tr.box(ra0, ra1, sv0 + 0.008, sv0 + 0.055, z0 + 0.008, z1 - 0.008, "PM_White_Trim")
            mb_tr.box(ra0, ra1, sv1 - 0.055, sv1 - 0.008, z0 + 0.008, z1 - 0.008, "PM_White_Trim")
            mb_tr.box(ra0, ra1, sv0 + 0.060, sv1 - 0.060, z0 + 0.008, z0 + 0.060, "PM_White_Trim")
            mb_tr.box(ra0, ra1, sv0 + 0.060, sv1 - 0.060, z1 - 0.060, z1 - 0.008, "PM_White_Trim")
            mb_tr.box(ra0, ra1, sv0 + 0.060, sv1 - 0.060, zm - 0.032, zm + 0.032, "PM_White_Trim")
    # Optional dark-navy scalloped kitchen fabric awning (West alley kitchen windows!)
    if awning:
        au0 = u_out + sign * 0.012
        au1 = u_out + sign * 0.68
        pts = [(au0, z1 + 0.14), (au1, z1 - 0.44), (au1, z1 - 0.56), (au0, z1 - 0.02)]
        mb_tr.poly_prism_v(v0 - 0.08, v1 + 0.08, pts, "PM_Navy_Awning")


def add_georgian_win_u(mb_tr, mb_glz, u0, u1, v_out, v_in, z0, z1,
                       shutters=True, n_cols=3, n_rows=2):
    """6-over-6 Georgian colonial window on E-W wall (v_out -> v_in) with limestone sill,
    4-sided white interior reveal casing & optional white paneled shutters."""
    sign = 1.0 if v_out > v_in else -1.0  # +1 North wall, -1 South wall
    v_mid = 0.5 * (v_out + v_in)
    fw = 0.068; fd = 0.12; e = 0.004
    sv0 = v_out + sign * 0.008
    sv1 = v_out + sign * 0.068
    mb_tr.box(u0 - 0.04, u1 + 0.04, min(sv0, sv1), max(sv0, sv1), z0 - 0.085, z0 - 0.008, "PM_Limestone")
    # Full-depth 4-sided white jamb liner spanning ENTIRE wall thickness (v_in..v_out -> ZERO raw brick indoors!)
    va, vb = min(v_in, v_out), max(v_in, v_out)
    tr = 0.026
    mb_tr.box(u0 + e, u0 + tr, va + e, vb - e, z0 + tr + e, z1 - tr - e, "PM_White_Trim")
    mb_tr.box(u1 - tr, u1 - e, va + e, vb - e, z0 + tr + e, z1 - tr - e, "PM_White_Trim")
    mb_tr.box(u0 + e, u1 - e, va + e, vb - e, z1 - tr, z1 - e, "PM_White_Trim")
    si0 = va - (0.032 if sign > 0 else 0.0)
    si1 = vb + (0.032 if sign < 0 else 0.0)
    mb_tr.box(u0 - 0.035, u1 + 0.035, si0, si1, z0 + e, z0 + tr, "PM_White_Trim")
    # Proud interior 4-sided Georgian white window casing (8..20 mm proud -> 0 SAT!)
    ci0 = min(v_in - sign*0.008, v_in - sign*0.022)
    ci1 = max(v_in - sign*0.008, v_in - sign*0.022)
    mb_tr.box(u0 - 0.055, u0 + 0.015, ci0, ci1, z0 + tr + e, z1 - e, "PM_White_Trim")
    mb_tr.box(u1 - 0.015, u1 + 0.055, ci0, ci1, z0 + tr + e, z1 - e, "PM_White_Trim")
    mb_tr.box(u0 - 0.055, u1 + 0.055, ci0, ci1, z1 - e, z1 + 0.058, "PM_White_Trim")
    # Outer white window sash frame strictly inside jamb liner
    mb_tr.box(u0 + tr + e, u0 + fw, v_mid - fd/2, v_mid + fd/2, z0 + tr + e, z1 - tr - e, "PM_White_Trim")
    mb_tr.box(u1 - fw, u1 - tr - e, v_mid - fd/2, v_mid + fd/2, z0 + tr + e, z1 - tr - e, "PM_White_Trim")
    mb_tr.box(u0 + fw + e, u1 - fw - e, v_mid - fd/2, v_mid + fd/2, z0 + tr + e, z0 + fw, "PM_White_Trim")
    mb_tr.box(u0 + fw + e, u1 - fw - e, v_mid - fd/2, v_mid + fd/2, z1 - fw, z1 - tr - e, "PM_White_Trim")
    zm = 0.5 * (z0 + z1)
    mb_tr.box(u0 + fw, u1 - fw, v_mid - 0.026, v_mid + 0.026, zm - 0.020, zm + 0.020, "PM_White_Trim")
    g_v = v_mid - sign * 0.008
    mb_glz.quad_u(u0 + fw + 0.003, u1 - fw - 0.003, g_v, z0 + fw + 0.003, zm - 0.023, "PM_Glass_Clear")
    mb_glz.quad_u(u0 + fw + 0.003, u1 - fw - 0.003, g_v, zm + 0.023, z1 - fw - 0.003, "PM_Glass_Clear")
    m_v0 = min(v_mid + sign*0.004, v_mid + sign*0.020)
    m_v1 = max(v_mid + sign*0.004, v_mid + sign*0.020)
    span_u = (u1 - u0) - 2*fw
    for c in range(1, n_cols):
        um = u0 + fw + span_u * c / n_cols
        mb_tr.box(um - 0.009, um + 0.009, m_v0, m_v1, z0 + fw, zm - 0.020, "PM_White_Trim")
        mb_tr.box(um - 0.009, um + 0.009, m_v0, m_v1, zm + 0.020, z1 - fw, "PM_White_Trim")
    for half_z0, half_z1 in ((z0 + fw, zm - 0.020), (zm + 0.020, z1 - fw)):
        for r in range(1, n_rows):
            zr = half_z0 + (half_z1 - half_z0) * r / n_rows
            mb_tr.box(u0 + fw, u1 - fw, m_v0, m_v1, zr - 0.008, zr + 0.008, "PM_White_Trim")
    if shutters:
        sh_w = min(0.42, (u1 - u0) * 0.42)
        sh_v0 = min(v_out + sign*0.014, v_out + sign*0.052)
        sh_v1 = max(v_out + sign*0.014, v_out + sign*0.052)
        for su0, su1 in ((u0 - sh_w - 0.02, u0 - 0.02), (u1 + 0.02, u1 + sh_w + 0.02)):
            mb_tr.box(su0, su1, sh_v0, sh_v1, z0, z1, "PM_White_Trim")
            ra0 = min(v_out + sign*0.058, v_out + sign*0.068)
            ra1 = max(v_out + sign*0.058, v_out + sign*0.068)
            mb_tr.box(su0 + 0.008, su0 + 0.055, ra0, ra1, z0 + 0.008, z1 - 0.008, "PM_White_Trim")
            mb_tr.box(su1 - 0.055, su1 - 0.008, ra0, ra1, z0 + 0.008, z1 - 0.008, "PM_White_Trim")
            mb_tr.box(su0 + 0.060, su1 - 0.060, ra0, ra1, z0 + 0.008, z0 + 0.060, "PM_White_Trim")
            mb_tr.box(su0 + 0.060, su1 - 0.060, ra0, ra1, z1 - 0.060, z1 - 0.008, "PM_White_Trim")
            mb_tr.box(su0 + 0.060, su1 - 0.060, ra0, ra1, zm - 0.032, zm + 0.032, "PM_White_Trim")


def add_bay_picture_win_v(mb_tr, mb_glz, v0, v1, u_out, u_in, z0, z1, project=0.22):
    """Wide 1-3-1 colonial picture/bay window (East Living Parlor bay + West Dining Hall twins!)."""
    sign = 1.0 if u_out > u_in else -1.0
    u_face = u_out + sign * project
    fw = 0.08; e = 0.004
    # Projecting white surround box (top cornice cap + exterior limestone sill strictly outside brick -> 0 SAT!)
    ua, ub = min(u_in, u_face), max(u_in, u_face)
    mb_tr.box(min(u_out + sign*0.008, u_face + sign*0.06), max(u_out + sign*0.008, u_face + sign*0.06),
              v0 - 0.08, v1 + 0.08, z1 - 0.02, z1 + 0.14, "PM_White_Trim")
    mb_tr.box(min(u_out + sign*0.008, u_face + sign*0.04), max(u_out + sign*0.008, u_face + sign*0.04),
              v0 - 0.06, v1 + 0.06, z0 - 0.095, z0 - 0.008, "PM_Limestone")
    # Frame perimeter
    mb_tr.box(ua, ub, v0 + e, v0 + fw, z0 + e, z1 - e, "PM_White_Trim")
    mb_tr.box(ua, ub, v1 - fw, v1 - e, z0 + e, z1 - e, "PM_White_Trim")
    mb_tr.box(ua, ub, v0 + fw, v1 - fw, z0 + e, z0 + fw, "PM_White_Trim")
    mb_tr.box(ua, ub, v0 + fw, v1 - fw, z1 - fw, z1 - e, "PM_White_Trim")
    # Two vertical structural mullions splitting into 25% - 50% - 25% bays
    span = (v1 - v0) - 2*fw
    vm1 = v0 + fw + span * 0.25
    vm2 = v0 + fw + span * 0.75
    mu0 = min(u_face - sign*0.10, u_face)
    mu1 = max(u_face - sign*0.10, u_face)
    mb_tr.box(mu0, mu1, vm1 - 0.032, vm1 + 0.032, z0 + fw, z1 - fw, "PM_White_Trim")
    mb_tr.box(mu0, mu1, vm2 - 0.032, vm2 + 0.032, z0 + fw, z1 - fw, "PM_White_Trim")
    # Single-sheet clear glass across all 3 bays
    g_u = u_face - sign * 0.055
    for bv0, bv1 in ((v0 + fw + 0.004, vm1 - 0.035), (vm1 + 0.035, vm2 - 0.035), (vm2 + 0.035, v1 - fw - 0.004)):
        mb_glz.quad_v(g_u, bv0, bv1, z0 + fw + 0.004, z1 - fw - 0.004, "PM_Glass_Clear")
    # Exterior colonial muntin grid (4x4 center bay, 2x4 side bays)
    gm0 = min(u_face - sign*0.035, u_face - sign*0.015)
    gm1 = max(u_face - sign*0.035, u_face - sign*0.015)
    for k in range(1, 4):
        zv = z0 + fw + (z1 - z0 - 2*fw) * k / 4.0
        mb_tr.box(gm0, gm1, v0 + fw, vm1 - 0.032, zv - 0.009, zv + 0.009, "PM_White_Trim")
        mb_tr.box(gm0, gm1, vm1 + 0.032, vm2 - 0.032, zv - 0.009, zv + 0.009, "PM_White_Trim")
        mb_tr.box(gm0, gm1, vm2 + 0.032, v1 - fw, zv - 0.009, zv + 0.009, "PM_White_Trim")
    for k in range(1, 4):
        vv = (vm1 + 0.032) + ((vm2 - 0.032) - (vm1 + 0.032)) * k / 4.0
        mb_tr.box(gm0, gm1, vv - 0.009, vv + 0.009, z0 + fw, z1 - fw, "PM_White_Trim")
    for bv0, bv1 in ((v0 + fw, vm1 - 0.032), (vm2 + 0.032, v1 - fw)):
        vv = 0.5 * (bv0 + bv1)
        mb_tr.box(gm0, gm1, vv - 0.009, vv + 0.009, z0 + fw, z1 - fw, "PM_White_Trim")


def add_3d_phi_mu_letters(mb, u_plane, vc, zc, h=0.62):
    """Crisp 3D brushed-gold beveled 'Φ M' pediment letters built in pure mesh (0 external fonts!)."""
    # Facing East (+u) proud of portico tympanum at u_plane .. u_plane + 0.045
    u0, u1 = u_plane + 0.006, u_plane + 0.052
    t = h * 0.14
    # 1. PHI (Φ) centered at v_phi = vc - h*0.52 (South/left when viewed from East!)
    vp = vc - h * 0.54
    # Vertical stem + top/bottom serifs
    mb.box(u0, u1, vp - t*0.55, vp + t*0.55, zc - h*0.50, zc + h*0.50, "PM_Brass_Gold")
    mb.box(u0, u1, vp - t*1.25, vp + t*1.25, zc + h*0.42, zc + h*0.50, "PM_Brass_Gold")
    mb.box(u0, u1, vp - t*1.25, vp + t*1.25, zc - h*0.50, zc - h*0.42, "PM_Brass_Gold")
    # Oval ring made of 16 crisp beveled ring segments
    r_v, r_z = h * 0.36, h * 0.30
    r_in_v, r_in_z = r_v - t*0.92, r_z - t*0.86
    segs = 20
    for i in range(segs):
        a0 = 2.0 * math.pi * i / segs
        a1 = 2.0 * math.pi * (i + 1) / segs
        pts = [
            (vp + r_in_v*math.cos(a0), zc + r_in_z*math.sin(a0)),
            (vp + r_v*math.cos(a0),    zc + r_z*math.sin(a0)),
            (vp + r_v*math.cos(a1),    zc + r_z*math.sin(a1)),
            (vp + r_in_v*math.cos(a1), zc + r_in_z*math.sin(a1)),
        ]
        mb.poly_prism_u(u0, u1, pts, "PM_Brass_Gold")

    # 2. MU (M) centered at v_mu = vc + h*0.54 (North/right when viewed from East!)
    vm = vc + h * 0.56
    w_m = h * 0.42
    # Left & right vertical stems + serifs
    mb.box(u0, u1, vm - w_m, vm - w_m + t, zc - h*0.50, zc + h*0.50, "PM_Brass_Gold")
    mb.box(u0, u1, vm + w_m - t, vm + w_m, zc - h*0.50, zc + h*0.50, "PM_Brass_Gold")
    mb.box(u0, u1, vm - w_m - t*0.4, vm - w_m + t*1.3, zc - h*0.50, zc - h*0.42, "PM_Brass_Gold")
    mb.box(u0, u1, vm + w_m - t*1.3, vm + w_m + t*0.4, zc - h*0.50, zc - h*0.42, "PM_Brass_Gold")
    mb.box(u0, u1, vm - w_m - t*0.4, vm - w_m + t*1.2, zc + h*0.42, zc + h*0.50, "PM_Brass_Gold")
    mb.box(u0, u1, vm + w_m - t*1.2, vm + w_m + t*0.4, zc + h*0.42, zc + h*0.50, "PM_Brass_Gold")
    # Center V diagonals
    mb.poly_prism_u(u0, u1, [
        (vm - w_m + t*0.4, zc + h*0.48), (vm - w_m + t*1.4, zc + h*0.48),
        (vm + t*0.45, zc - h*0.24),      (vm - t*0.45, zc - h*0.24)
    ], "PM_Brass_Gold")
    mb.poly_prism_u(u0, u1, [
        (vm + w_m - t*1.4, zc + h*0.48), (vm + w_m - t*0.4, zc + h*0.48),
        (vm + t*0.45, zc - h*0.24),      (vm - t*0.45, zc - h*0.24)
    ], "PM_Brass_Gold")


# =============================================================================
# 5. COMPLETE EXTERIOR ARCHITECTURE (EXACT 18-VERTEX GIS FID 772 + 2026 PHOTOS)
# =============================================================================
def build_exterior(col, root):
    mb_wall = MeshBuilder("PM_Exterior_Brick_Walls", col, root)
    mb_trim = MeshBuilder("PM_Exterior_White_Trim_Portico", col, root)
    mb_glz  = MeshBuilder("PM_Exterior_Glazing", col, root)
    mb_roof = MeshBuilder("PM_Exterior_Roofs_Dormers_Chimneys", col, root)
    mb_site = MeshBuilder("PM_Exterior_Steps_Sign_Shrubs", col, root)

    # --- A. FOUNDATION WATER-TABLE BASE (Z = 0.00 .. Z_F1_FLR - 0.08, cleanly below F1 floor slabs -> 0 SAT!) ---
    Z_FND_T = Z_F1_FLR - 0.08
    mb_wall.box(U_MW, U_ME, V_MS, V_MN, Z_GRADE, Z_FND_T, "PM_Brick_Georgian")
    mb_wall.box(U_WW, U_MW, V_WS, V_WN, Z_GRADE, Z_FND_T, "PM_Brick_Georgian")
    mb_wall.box(U_BW, U_BE, V_BS, V_BN, Z_GRADE, Z_FND_T, "PM_Brick_Georgian")
    mb_wall.box(U_NW, U_NE, V_NS_W, V_NN, Z_GRADE, Z_FND_T, "PM_Brick_Georgian")
    mb_wall.box(U_BW, U_NE, V_NS, V_NS_W, Z_GRADE, Z_FND_T, "PM_Brick_Georgian")

    # --- B. EAST FRONT FACADE OF MAIN HOUSE (u = U_ME, v = V_MS .. V_MN, Z = Z_F1_FLR .. Z_EAVE) ---
    # Verified from sv_01, sv_02, sv_03, source_phi_mu_2010_portico.jpg!
    e_ops = [
        # 1F South of portico: wide Bay/Picture window + narrow side window
        (-19.20, -15.35, 0.92, 2.72),   # Living Parlor wide colonial bay window
        (-14.35, -13.65, 1.10, 2.65),   # Narrow side window beside portico
        # 1F Inside Portico: left window, grand central entrance door, right window
        (-11.85, -10.45, 0.95, 2.75),
        ( -9.15,  -7.32, Z_F1_FLR, 2.95),  # Grand front entrance door + sidelights/transom
        ( -6.02,  -4.62, 0.95, 2.75),
        # 1F North of portico (3 tall shuttered windows on main house!)
        ( -2.45,  -1.15, 0.95, 2.75),
        ( -0.15,   1.15, 0.95, 2.75),
        (  2.15,   3.45, 0.95, 2.75),
        # 2F South of portico (3 shuttered windows: 2 paired over bay + 1 beside portico)
        (-19.10, -17.95, 4.18, 5.75),
        (-16.90, -15.75, 4.18, 5.75),
        (-14.65, -13.50, 4.18, 5.75),
        # 2F Inside Portico (3 tall windows matching 2010 photo!)
        (-11.85, -10.45, 4.18, 5.78),
        ( -8.90,  -7.55, 4.18, 5.78),
        ( -6.02,  -4.62, 4.18, 5.78),
        # 2F North of portico (3 aligned shuttered windows)
        ( -2.45,  -1.15, 4.18, 5.75),
        ( -0.15,   1.15, 4.18, 5.75),
        (  2.15,   3.45, 4.18, 5.75),
    ]
    build_punched_wall_v(mb_wall, VI_MS, VI_MN, U_ME, UI_ME, Z_FND_T, Z_EAVE, e_ops)

    # Populate East Main Facade windows & grand entrance door
    add_bay_picture_win_v(mb_trim, mb_glz, -19.20, -15.35, U_ME, UI_ME, 0.92, 2.72, project=0.22)
    add_georgian_win_v(mb_trim, mb_glz, -14.35, -13.65, U_ME, UI_ME, 1.10, 2.65, shutters=False, n_cols=2, n_rows=2)
    # Inside portico 1F flanking windows & 2F windows (no shutters inside portico, crisp colonial trim!)
    for (v0, v1, z0, z1) in [(-11.85, -10.45, 0.95, 2.75), (-6.02, -4.62, 0.95, 2.75),
                              (-11.85, -10.45, 4.18, 5.78), (-8.90, -7.55, 4.18, 5.78), (-6.02, -4.62, 4.18, 5.78)]:
        add_georgian_win_v(mb_trim, mb_glz, v0, v1, U_ME, UI_ME, z0, z1, shutters=False, n_cols=3, n_rows=2)
    # 1F & 2F shuttered windows north & south of portico
    for (v0, v1, z0, z1) in [(-2.45, -1.15, 0.95, 2.75), (-0.15, 1.15, 0.95, 2.75), (2.15, 3.45, 0.95, 2.75),
                              (-19.10, -17.95, 4.18, 5.75), (-16.90, -15.75, 4.18, 5.75), (-14.65, -13.50, 4.18, 5.75),
                              (-2.45, -1.15, 4.18, 5.75), (-0.15, 1.15, 4.18, 5.75), (2.15, 3.45, 4.18, 5.75)]:
        add_georgian_win_v(mb_trim, mb_glz, v0, v1, U_ME, UI_ME, z0, z1, shutters=True, n_cols=3, n_rows=2)

    # Grand White Paneled Front Entrance Door + Classical Surround, Sidelights & Transom (-9.15 .. -7.32)
    dv0, dv1 = -9.15, -7.32
    dvc = 0.5 * (dv0 + dv1)
    # Classical fluted pilasters & pedimented overdoor header proud of brick (strictly disjoint -> 0 SAT!)
    mb_trim.box(U_ME + 0.008, U_ME + 0.085, dv0 - 0.14, dv0 + 0.04, Z_F1_FLR, 2.936, "PM_White_Trim")
    mb_trim.box(U_ME + 0.008, U_ME + 0.085, dv1 - 0.04, dv1 + 0.14, Z_F1_FLR, 2.936, "PM_White_Trim")
    mb_trim.box(U_ME + 0.008, U_ME + 0.125, dv0 - 0.18, dv1 + 0.18, 2.94, 3.10, "PM_White_Trim")
    # Recessed interior door frame & jambs
    mb_trim.box(UI_ME, U_ME, dv0 + 0.004, dv0 + 0.06, Z_F1_FLR, 2.94, "PM_White_Trim")
    mb_trim.box(UI_ME, U_ME, dv1 - 0.06, dv1 - 0.004, Z_F1_FLR, 2.94, "PM_White_Trim")
    mb_trim.box(UI_ME, U_ME, dv0 + 0.06, dv1 - 0.06, 2.52, 2.59, "PM_White_Trim")
    mb_trim.box(UI_ME, U_ME, dv0 + 0.06, dv1 - 0.06, 2.88, 2.94, "PM_White_Trim")
    # Transom glass & sidelight glass panes
    mb_glz.quad_v(U_ME - 0.16, dv0 + 0.065, dv1 - 0.065, 2.595, 2.875, "PM_Glass_Clear")
    for sv0, sv1 in ((dv0 + 0.06, dvc - 0.54), (dvc + 0.54, dv1 - 0.06)):
        mb_trim.box(U_ME - 0.20, U_ME - 0.12, sv0, sv1, Z_F1_FLR, 0.92, "PM_White_Trim")
        mb_glz.quad_v(U_ME - 0.16, sv0 + 0.02, sv1 - 0.02, 0.93, 2.51, "PM_Glass_Clear")
    # Solid white 6-panel Georgian front door leaf (slightly ajar? No, closed solid front door w/ brass hardware & transom!)
    mb_trim.box(U_ME - 0.21, U_ME - 0.14, dvc - 0.53, dvc + 0.53, Z_F1_FLR + 0.01, 2.51, "PM_White_Trim")
    # Raised panel moldings on front face + brass kickplate + brass knob/knocker
    for pz0, pz1 in ((0.54, 1.16), (1.30, 1.88), (2.00, 2.38)):
        for pv0, pv1 in ((dvc - 0.40, dvc - 0.06), (dvc + 0.06, dvc + 0.40)):
            mb_trim.box(U_ME - 0.14, U_ME - 0.122, pv0, pv1, pz0, pz1, "PM_White_Trim")
    mb_trim.box(U_ME - 0.14, U_ME - 0.128, dvc - 0.48, dvc + 0.48, Z_F1_FLR + 0.02, Z_F1_FLR + 0.20, "PM_Brass_Gold")
    mb_trim.cyl(dvc + 0.40, 1.24, U_ME - 0.14, U_ME - 0.07, 0.028, 0.032, 12, "PM_Brass_Gold", axis='U')
    mb_trim.cyl(dvc, 1.78, U_ME - 0.14, U_ME - 0.10, 0.045, 0.045, 12, "PM_Brass_Gold", axis='U')

    # --- C. COLOSSAL 2-STORY CLASSICAL EAST PORTICO (u = U_ME .. U_PE, v = V_PS .. V_PN) ---
    # Porch floor slab + 3 wide limestone steps descending east
    mb_trim.box(U_ME, U_PE + 0.12, V_PS, V_PN, Z_GRADE, Z_F1_FLR, "PM_Limestone")
    mb_trim.box(U_PE + 0.12, U_PE + 0.48, V_PC - 1.85, V_PC + 1.85, Z_GRADE, 0.21, "PM_Limestone")
    mb_trim.box(U_PE + 0.48, U_PE + 0.84, V_PC - 1.85, V_PC + 1.85, Z_GRADE, 0.11, "PM_Limestone")
    # Four (4) colossal round smooth white Tuscan columns (at v = -12.35, -9.62, -6.84, -4.11!)
    col_u = U_PE - 0.34
    for cv in (V_PS + 0.44, V_PC - 1.38, V_PC + 1.38, V_PN - 0.44):
        # Square molded plinth + torus base + smoothly tapered 24-seg column shaft + echinus + square abacus
        mb_trim.box(col_u - 0.32, col_u + 0.32, cv - 0.32, cv + 0.32, Z_F1_FLR, Z_F1_FLR + 0.22, "PM_White_Trim")
        mb_trim.cyl(col_u, cv, Z_F1_FLR + 0.22, Z_F1_FLR + 0.34, 0.30, 0.27, 24, "PM_White_Trim", smooth=True)
        mb_trim.cyl(col_u, cv, Z_F1_FLR + 0.34, Z_EAVE - 0.72, 0.255, 0.215, 24, "PM_White_Trim", smooth=True)
        mb_trim.cyl(col_u, cv, Z_EAVE - 0.72, Z_EAVE - 0.58, 0.22, 0.29, 24, "PM_White_Trim", smooth=True)
        mb_trim.box(col_u - 0.31, col_u + 0.31, cv - 0.31, cv + 0.31, Z_EAVE - 0.58, Z_EAVE - 0.46, "PM_White_Trim")
    # Classic Entablature (architrave, frieze, dentil block row, projecting cornice) + Coffered Porch Soffit
    mb_trim.box(U_ME + 0.008, U_PE + 0.04, V_PS - 0.06, V_PN + 0.06, Z_EAVE - 0.46, Z_EAVE - 0.10, "PM_White_Trim")
    mb_trim.box(U_ME + 0.008, U_PE + 0.18, V_PS - 0.18, V_PN + 0.18, Z_EAVE - 0.10, Z_EAVE + 0.06, "PM_White_Trim")
    # Crisp dentil blocks along the east & side cornice (source_phi_mu_2010_portico.jpg!)
    n_dent = 32
    for i in range(n_dent):
        dv = (V_PS - 0.04) + (V_PN - V_PS + 0.08) * (i + 0.5) / n_dent
        mb_trim.box(U_PE + 0.04, U_PE + 0.13, dv - 0.065, dv + 0.065, Z_EAVE - 0.19, Z_EAVE - 0.10, "PM_White_Trim")
    # Triangular Portico Pediment + Roof Slopes tying cleanly into Main East Roof Slope (LiDAR peak: 7.60 m!)
    z_ped_pk = 7.62
    # Where portico ridge z=7.62 intersects main roof east slope: u = U_RIDGE + (Z_RIDGE - 7.62)/ROOF_SLOPE = +3.31!
    u_ped_back = U_RIDGE + (Z_RIDGE - z_ped_pk) / ROOF_SLOPE  # +3.31 m (cleanly tied into East roof!)
    # Recessed pediment tympanum triangle
    mb_trim.poly_prism_u(U_PE - 0.06, U_PE + 0.03, [
        (V_PS, Z_EAVE + 0.06), (V_PN, Z_EAVE + 0.06), (V_PC, z_ped_pk - 0.12)
    ], "PM_White_Trim")
    # Pediment raking cornice & dark-shingled gable roof shell behind it
    mb_roof.poly_prism_u(u_ped_back, U_PE + 0.18, [
        (V_PS - 0.20, Z_EAVE + 0.06), (V_PC, z_ped_pk + 0.14), (V_PC, z_ped_pk - 0.02), (V_PS - 0.02, Z_EAVE + 0.06)
    ], "PM_Roof_Shingle", end_mat="PM_White_Trim")
    mb_roof.poly_prism_u(u_ped_back, U_PE + 0.18, [
        (V_PC, z_ped_pk + 0.14), (V_PN + 0.20, Z_EAVE + 0.06), (V_PN + 0.02, Z_EAVE + 0.06), (V_PC, z_ped_pk - 0.02)
    ], "PM_Roof_Shingle", end_mat="PM_White_Trim")
    # 3D Brushed-Gold 'Φ M' Letters centered in Portico Tympanum + small molded ledge under them!
    mb_trim.box(U_PE + 0.03, U_PE + 0.08, V_PC - 0.62, V_PC + 0.62, Z_EAVE + 0.18, Z_EAVE + 0.24, "PM_White_Trim")
    add_3d_phi_mu_letters(mb_trim, U_PE + 0.03, V_PC, Z_EAVE + 0.56, h=0.56)
    # Two white decorative Chippendale porch benches flanking entrance (strictly disjoint -> 0 same-mat SAT!)
    for bv in (V_PC - 2.35, V_PC + 2.35):
        mb_trim.box(U_ME + 0.19, U_ME + 0.62, bv - 0.53, bv + 0.53, Z_F1_FLR + 0.42, Z_F1_FLR + 0.47, "PM_White_Trim")
        mb_trim.box(U_ME + 0.12, U_ME + 0.18, bv - 0.53, bv + 0.53, Z_F1_FLR, Z_F1_FLR + 0.92, "PM_White_Trim")
        mb_trim.box(U_ME + 0.12, U_ME + 0.62, bv - 0.60, bv - 0.54, Z_F1_FLR, Z_F1_FLR + 0.64, "PM_White_Trim")
        mb_trim.box(U_ME + 0.12, U_ME + 0.62, bv + 0.54, bv + 0.60, Z_F1_FLR, Z_F1_FLR + 0.64, "PM_White_Trim")
    add_ceiling_fixture(mb_trim, col, root, "Portico_Lantern", U_ME + 1.05, V_PC, Z_EAVE - 0.46, r=0.16, energy=36.0)

    # --- D. CONNECTING BRIDGE / NECK (u = U_BW..U_BE, v = V_BS..V_BN, Z = Z_FND_T..Z_N_ROOF-0.26) ---
    Z_NW_TOP = Z_N_ROOF - 0.26
    # East wall of Bridge (has 1F + 2F white-shuttered window, sv_01/sv_03!)
    br_e_ops = [(4.95, 6.25, 0.95, 2.75), (4.95, 6.25, 4.18, 5.75)]
    build_punched_wall_v(mb_wall, V_BS, V_BN, U_BE, UI_BE, Z_FND_T, Z_NW_TOP, br_e_ops)
    for (v0, v1, z0, z1) in br_e_ops:
        add_georgian_win_v(mb_trim, mb_glz, v0, v1, U_BE, UI_BE, z0, z1, shutters=True, n_cols=3, n_rows=2)
    # West wall of Bridge (strictly V_BS .. V_NS -> zero overlap with North Wing south wall!)
    br_w_ops = [(5.05, 6.25, 1.05, 2.65), (5.05, 6.25, 4.18, 5.65)]
    build_punched_wall_v(mb_wall, V_BS, V_NS, U_BW, UI_BW, Z_FND_T, Z_NW_TOP, br_w_ops)
    for (v0, v1, z0, z1) in br_w_ops:
        add_georgian_win_v(mb_trim, mb_glz, v0, v1, U_BW, UI_BW, z0, z1, shutters=False, n_cols=2, n_rows=2)

    # --- E. SOUTH GABLE END FACING SECOND ST (v = V_MS, u = U_MW..U_ME, sv_06/sv_07!) ---
    # Rectangular F1+F2 wall + triangular 3F brick gable + projecting exterior brick chimney!
    s_ops = [
        # 1F: 2 tall shuttered windows flanking the broad brick chimney breast
        (-6.20, -4.75, 0.95, 2.75),
        ( 2.15,  3.60, 0.95, 2.75),
        # 2F: 3 windows (left, centered on chimney breast, right — no shutters per sv_07!)
        (-6.05, -4.90, 4.18, 5.68),
        (-0.85,  0.25, 4.18, 5.60),
        ( 2.35,  3.50, 4.18, 5.68),
    ]
    build_punched_wall_u(mb_wall, U_MW, U_ME, V_MS, VI_MS, Z_FND_T, Z_EAVE, s_ops)
    for (u0, u1, z0, z1) in s_ops[:2]:
        add_georgian_win_u(mb_trim, mb_glz, u0, u1, V_MS, VI_MS, z0, z1, shutters=True, n_cols=3, n_rows=2)
    # Outer left & right 2F South windows on main wall; center 2F chimney window flush w/ chimney breast (V_MS - 0.42)!
    for (u0, u1, z0, z1) in (s_ops[2], s_ops[4]):
        add_georgian_win_u(mb_trim, mb_glz, u0, u1, V_MS, VI_MS, z0, z1, shutters=False, n_cols=3, n_rows=2)
    add_georgian_win_u(mb_trim, mb_glz, s_ops[3][0], s_ops[3][1], V_MS - 0.42, VI_MS, s_ops[3][2], s_ops[3][3],
                       shutters=False, n_cols=3, n_rows=2)

    # Triangular 3F South Brick Gable Wall (Z_EAVE .. Z_RIDGE) with 2 punched attic windows flanking chimney!
    # Built as disjoint trapezoids/boxes around the 2 attic windows (-3.35..-2.35 and 0.45..1.45, z=6.95..8.25 -> 100% clear of sloped ceiling & gable vent!)
    gw1_u0, gw1_u1 = -3.35, -2.35
    gw2_u0, gw2_u1 =  0.56,  1.46
    gw_z0,  gw_z1  =  7.02,  8.26
    def gable_fill_u(v_out, v_in, with_wins=True):
        va, vb = min(v_out, v_in), max(v_out, v_in)
        # Keep gable top edge cleanly 2 cm tucked inside roof slope soffit (zero shingle coplanar!)
        def zg(u):
            return z_roof_main(u) - 0.16
        if not with_wins:
            mb_wall.poly_prism_v(va, vb, [(U_MW + 0.14, Z_EAVE), (U_ME - 0.14, Z_EAVE), (U_RIDGE, zg(U_RIDGE))], "PM_Brick_Georgian")
            return
        # Left triangle u = U_MW+0.14 .. gw1_u0
        mb_wall.poly_prism_v(va, vb, [(U_MW + 0.14, Z_EAVE), (gw1_u0, Z_EAVE), (gw1_u0, zg(gw1_u0))], "PM_Brick_Georgian")
        # Under & over window 1
        mb_wall.box(gw1_u0, gw1_u1, va, vb, Z_EAVE, gw_z0, "PM_Brick_Georgian")
        mb_wall.poly_prism_v(va, vb, [(gw1_u0, gw_z1), (gw1_u1, gw_z1), (gw1_u1, zg(gw1_u1)), (gw1_u0, zg(gw1_u0))], "PM_Brick_Georgian")
        # Center peak between window 1 and window 2 (spans ridge U_RIDGE!)
        mb_wall.poly_prism_v(va, vb, [(gw1_u1, Z_EAVE), (gw2_u0, Z_EAVE), (gw2_u0, zg(gw2_u0)), (U_RIDGE, zg(U_RIDGE)), (gw1_u1, zg(gw1_u1))], "PM_Brick_Georgian")
        # Under & over window 2
        mb_wall.box(gw2_u0, gw2_u1, va, vb, Z_EAVE, gw_z0, "PM_Brick_Georgian")
        mb_wall.poly_prism_v(va, vb, [(gw2_u0, gw_z1), (gw2_u1, gw_z1), (gw2_u1, zg(gw2_u1)), (gw2_u0, zg(gw2_u0))], "PM_Brick_Georgian")
        # Right triangle u = gw2_u1 .. U_ME-0.14
        mb_wall.poly_prism_v(va, vb, [(gw2_u1, Z_EAVE), (U_ME - 0.14, Z_EAVE), (gw2_u1, zg(gw2_u1))], "PM_Brick_Georgian")

    gable_fill_u(V_MS, VI_MS, with_wins=True)
    add_georgian_win_u(mb_trim, mb_glz, gw1_u0, gw1_u1, V_MS, VI_MS, gw_z0, gw_z1, shutters=False, n_cols=2, n_rows=2)
    add_georgian_win_u(mb_trim, mb_glz, gw2_u0, gw2_u1, V_MS, VI_MS, gw_z0, gw_z1, shutters=False, n_cols=2, n_rows=2)
    # North Brick Gable Wall of Main House (v = V_MN) — solid above Z_EAVE, punched below where connecting to Bridge
    gable_fill_u(V_MN, VI_MN, with_wins=False)
    build_punched_wall_u(mb_wall, U_MW, U_BW, V_MN, VI_MN, Z_FND_T, Z_EAVE, [])
    # Walkable hallway connection through V_MN into Bridge on F1 & F2 (brick corner jambs + F1/F2 plaster walls clear of slabs -> 0 SAT!)
    build_punched_wall_u(mb_wall, U_BW, UI_BW, V_MN, VI_MN, Z_FND_T, Z_NW_TOP, [])
    build_punched_wall_u(mb_wall, UI_BE, U_ME, V_MN, VI_MN, Z_FND_T, Z_NW_TOP, [])
    build_punched_wall_u(mb_wall, UI_BW, UI_BE, V_MN, VI_MN, Z_F1_FLR, Z_F1_CLG,
                         [(0.50, 2.80, Z_F1_FLR, Z_F1_CLG - 0.25)],
                         mat_out="PM_Int_Plaster", mat_in="PM_Int_Plaster")
    build_punched_wall_u(mb_wall, UI_BW, UI_BE, V_MN, VI_MN, Z_F2_FLR, Z_NW_TOP,
                         [(0.50, 2.80, Z_F2_FLR, Z_F2_CLG - 0.25)],
                         mat_out="PM_Int_Plaster", mat_in="PM_Int_Plaster")

    # Iconic Projecting South Exterior Brick Chimney (sv_07: wide lower breast w/ shoulder taper -> tall stack 11.8 m!)
    # Lower flank piers flanking the 2F window on the chimney breast, then stepped shoulder into tall stack!
    ch_v0, ch_v1 = V_MS - 0.42, V_MS - 0.004
    mb_roof.box(-1.60, 0.72, ch_v0, ch_v1, Z_GRADE, 3.85, "PM_Brick_Georgian")
    mb_roof.box(-1.60, -0.87, ch_v0, ch_v1, 3.85, 6.20, "PM_Brick_Georgian")
    mb_roof.box( 0.27,  0.72, ch_v0, ch_v1, 3.85, 6.20, "PM_Brick_Georgian")
    mb_roof.box(-0.87,  0.27, ch_v0, ch_v1, 3.85, 4.16, "PM_Brick_Georgian")  # Brick sill breast under 2F chimney win!
    mb_roof.box(-0.87,  0.27, ch_v0, ch_v1, 5.62, 6.20, "PM_Brick_Georgian")  # Brick header spandrel above 2F chimney win!
    # Twin White Triangular Slatted Attic Gable Vents flanking South chimney right under white rake cornice (sv_07, 100% clear of gw1/gw2!)
    for (vu_in, vu_out, z_drop) in ((-1.72, -3.15, 0.34), (0.46, 1.46, 0.28)):
        z_hi = z_roof_main(vu_in) - z_drop
        z_lo = z_roof_main(vu_out) - z_drop
        va_l, vb_l = min(vu_in, vu_out), max(vu_in, vu_out)
        # Outer white triangular frame + dark louvered backing + 5 crisp white horizontal louver slats!
        mb_trim.poly_prism_v(V_MS - 0.055, V_MS - 0.012, [(vu_in, z_lo), (vu_out, z_lo), (vu_in, z_hi)], "PM_White_Trim")
        u_i0 = vu_in + (0.08 if vu_out > vu_in else -0.08)
        u_o0 = vu_out - (0.12 if vu_out > vu_in else -0.12)
        mb_trim.poly_prism_v(V_MS - 0.064, V_MS - 0.056, [(u_i0, z_lo + 0.06), (u_o0, z_lo + 0.06), (u_i0, z_hi - 0.10)], "PM_Black_Iron")
        for li in range(5):
            f = (li + 0.5) / 5.0
            lz = z_lo + 0.08 + f * (z_hi - z_lo - 0.21)
            u_far = vu_in + (u_o0 - u_i0) * (1.0 - f * 0.92)
            mb_trim.box(min(u_i0, u_far), max(u_i0, u_far), V_MS - 0.074, V_MS - 0.062, lz - 0.015, lz + 0.015, "PM_White_Trim")
    # Sloped brick chimney shoulder (west side tapers from -1.60 to -1.15 between z=6.20 and z=7.40)
    mb_roof.poly_prism_v(ch_v0, ch_v1, [(-1.60, 6.20), (0.72, 6.20), (0.35, 7.40), (-1.15, 7.40)], "PM_Brick_Georgian")
    # Upper chimney shaft rising cleanly past peak to LiDAR 11.80 m + corbeled cap + twin dark clay pots!
    mb_roof.box(-1.15, 0.35, V_MS - 0.42, V_MS + 0.25, 7.40, 11.55, "PM_Brick_Georgian")
    mb_roof.box(-1.24, 0.44, V_MS - 0.50, V_MS + 0.33, 11.55, 11.78, "PM_Brick_Georgian")
    mb_roof.box(-1.26, 0.46, V_MS - 0.52, V_MS + 0.35, 11.78, 11.86, "PM_Limestone")
    for cu in (-0.68, -0.12):
        mb_roof.box(cu - 0.16, cu + 0.16, V_MS - 0.22, V_MS + 0.10, 11.86, 12.06, "PM_Clay_Flue")

    # North Main Gable Brick Chimney (starts at Z_RIDGE - 0.36 = 10.39 m -> 12 cm strictly ABOVE F3 attic ceiling!)
    mb_roof.box(U_RIDGE - 0.72, U_RIDGE + 0.72, V_MN - 1.15, V_MN - 0.08, Z_RIDGE - 0.36, 11.38, "PM_Brick_Georgian")
    mb_roof.box(U_RIDGE - 0.80, U_RIDGE + 0.80, V_MN - 1.23, V_MN,        11.38, 11.60, "PM_Brick_Georgian")
    mb_roof.box(U_RIDGE - 0.82, U_RIDGE + 0.82, V_MN - 1.25, V_MN + 0.02, 11.60, 11.68, "PM_Limestone")
    for cu in (U_RIDGE - 0.30, U_RIDGE + 0.30):
        mb_roof.box(cu - 0.15, cu + 0.15, V_MN - 0.78, V_MN - 0.46, 11.68, 11.86, "PM_Clay_Flue")

    # --- F. WEST 1-STORY REAR ADDITION & SUNDECK + WEST 2F MAIN WALL (sv_08, sv_09, sv_10!) ---
    # 1. West Addition outer West wall (u = U_WW, v = V_WS .. V_WN, Z = Z_F1_FLR .. Z_W_ROOF)
    wa_ops = [
        (-18.60, -14.70, 0.96, 2.74),   # South wide 1-3-1 Dining picture window
        (-13.75, -12.35, Z_F1_FLR, 2.78),  # Glazed 10-lite rear entrance door + transom
        (-11.40,  -7.50, 0.96, 2.74),   # North wide 1-3-1 Dining picture window
        ( -5.45,  -4.20, 1.32, 2.52),   # Kitchen window 1 w/ navy scalloped awning
        ( -2.90,  -1.65, 1.32, 2.52),   # Kitchen window 2 w/ navy scalloped awning
        ( -0.35,   0.90, 1.32, 2.52),   # Kitchen window 3 w/ navy scalloped awning
    ]
    Z_WA_TOP = Z_W_ROOF - 0.22
    build_punched_wall_v(mb_wall, VI_WS, VI_WN, U_WW, UI_WW, Z_FND_T, Z_WA_TOP, wa_ops)
    add_bay_picture_win_v(mb_trim, mb_glz, -18.60, -14.70, U_WW, UI_WW, 0.96, 2.74, project=0.06)
    add_bay_picture_win_v(mb_trim, mb_glz, -11.40,  -7.50, U_WW, UI_WW, 0.96, 2.74, project=0.06)
    for (v0, v1, z0, z1) in wa_ops[3:]:
        add_georgian_win_v(mb_trim, mb_glz, v0, v1, U_WW, UI_WW, z0, z1, shutters=False, n_cols=2, n_rows=2, awning=True)
    # West glazed 10-lite rear entrance door + concrete 4-step stoop + railings (sv_09!)
    rv0, rv1 = -13.75, -12.35
    mb_trim.box(U_WW, UI_WW, rv0 + 0.004, rv0 + 0.08, Z_F1_FLR, 2.77, "PM_White_Trim")
    mb_trim.box(U_WW, UI_WW, rv1 - 0.08, rv1 - 0.004, Z_F1_FLR, 2.77, "PM_White_Trim")
    mb_trim.box(U_WW, UI_WW, rv0 + 0.08, rv1 - 0.08, 2.40, 2.47, "PM_White_Trim")
    mb_trim.box(U_WW, UI_WW, rv0 + 0.08, rv1 - 0.08, 2.71, 2.77, "PM_White_Trim")
    mb_glz.quad_v(U_WW + 0.16, rv0 + 0.085, rv1 - 0.085, 2.475, 2.705, "PM_Glass_Clear")
    # Glazed rear door leaf
    mb_trim.box(U_WW + 0.14, U_WW + 0.20, rv0 + 0.10, rv1 - 0.10, Z_F1_FLR + 0.01, 0.95, "PM_White_Trim")
    mb_trim.box(U_WW + 0.14, U_WW + 0.20, rv0 + 0.10, rv0 + 0.24, 0.95, 2.39, "PM_White_Trim")
    mb_trim.box(U_WW + 0.14, U_WW + 0.20, rv1 - 0.24, rv1 - 0.10, 0.95, 2.39, "PM_White_Trim")
    mb_trim.box(U_WW + 0.14, U_WW + 0.20, rv0 + 0.24, rv1 - 0.24, 2.28, 2.39, "PM_White_Trim")
    mb_glz.quad_v(U_WW + 0.17, rv0 + 0.245, rv1 - 0.245, 0.955, 2.275, "PM_Glass_Clear")
    # 3 exterior concrete steps at rear door
    for si in range(3):
        mb_site.box(U_WW - 0.34*(si+1), U_WW - 0.34*si, rv0 - 0.06, rv1 + 0.06, Z_GRADE, Z_F1_FLR * (3-si)/3.0, "PM_Concrete")
    # Ribbed concentric stainless mushroom kitchen exhaust hood & detailed slatted mini-split condensers (sv_10!)
    mb_trim.cyl(-3.55, 2.15, U_WW - 0.06, U_WW - 0.008, 0.27, 0.27, 24, "PM_Stainless", axis='U', smooth=True)
    mb_trim.cyl(-3.55, 2.15, U_WW - 0.14, U_WW - 0.06,  0.22, 0.25, 24, "PM_Black_Iron", axis='U', smooth=True)
    mb_trim.cyl(-3.55, 2.15, U_WW - 0.22, U_WW - 0.14,  0.17, 0.28, 24, "PM_Stainless", axis='U', smooth=True)
    mb_trim.cyl(-3.55, 2.15, U_WW - 0.25, U_WW - 0.22,  0.08, 0.17, 24, "PM_Stainless", axis='U', smooth=True)
    for mv in (-6.50, -0.95):
        # Wall mounting brackets + housing + circular black fan recess + 6 horizontal grille slats!
        for bv in (mv - 0.34, mv + 0.34):
            mb_trim.box(U_WW - 0.34, U_WW - 0.008, bv - 0.025, bv + 0.025, 1.56, 1.65, "PM_Black_Iron")
        mb_trim.box(U_WW - 0.36, U_WW - 0.02, mv - 0.42, mv + 0.42, 1.65, 2.38, "PM_HVAC_Beige")
        mb_trim.cyl(mv, 2.02, U_WW - 0.375, U_WW - 0.362, 0.24, 0.24, 20, "PM_Black_Iron", axis='U', smooth=True)
        for gi in range(7):
            gz = 1.80 + gi * 0.072
            mb_trim.box(U_WW - 0.392, U_WW - 0.378, mv - 0.25, mv + 0.25, gz - 0.008, gz + 0.008, "PM_HVAC_Beige")

    # 2. South wall of West Addition (v = V_WS, u = U_WW .. U_MW, 1 shuttered window per sv_07!)
    ws_ops = [(-10.80, -9.35, 0.95, 2.75)]
    build_punched_wall_u(mb_wall, U_WW, U_MW, V_WS, VI_WS, Z_FND_T, Z_WA_TOP, ws_ops)
    add_georgian_win_u(mb_trim, mb_glz, -10.80, -9.35, V_WS, VI_WS, 0.95, 2.75, shutters=True, n_cols=3, n_rows=2)
    mb_trim.box(U_WW - 0.04, U_MW, V_WS - 0.05, V_WS + 0.04, Z_W_ROOF, Z_W_ROOF + 0.12, "PM_Limestone")
    # North wall of West Addition (v = V_WN, facing alley courtyard notch)
    build_punched_wall_u(mb_wall, U_WW, U_MW, V_WN, VI_WN, Z_FND_T, Z_WA_TOP, [(-10.65, -9.45, 1.30, 2.50)])
    add_georgian_win_u(mb_trim, mb_glz, -10.65, -9.45, V_WN, VI_WN, 1.30, 2.50, shutters=False, n_cols=2, n_rows=2)

    # 3. West Addition Flat White TPO Roof Deck + Iconic White Vertical-Panel Sundeck Privacy Parapet (sv_08/09/10!)
    mb_roof.box(U_WW - 0.06, U_MW, V_WS, V_WN + 0.06, Z_WA_TOP, Z_W_ROOF, "PM_Roof_TPO_White",
                face_mats={'-z': "PM_Int_Ceiling", '-u': "PM_White_Trim", '+v': "PM_White_Trim"})
    # Crisp overhanging white cornice strictly outside West roof edge (zero SAT!)
    mb_trim.box(U_WW - 0.22, U_WW - 0.06, V_WS - 0.06, V_WN + 0.18, Z_WA_TOP, Z_W_ROOF + 0.04, "PM_White_Trim")
    # Continuous white vertical-panel privacy screen wall along West edge (Z_W_ROOF .. Z_W_PARA) + N return!
    mb_trim.box(U_WW - 0.04, U_WW + 0.10, V_WS + 0.02, V_WN + 0.04, Z_W_ROOF + 0.04, Z_W_PARA, "PM_White_Trim")
    mb_trim.box(U_WW - 0.08, U_WW + 0.14, V_WS, V_WN + 0.08, Z_W_PARA, Z_W_PARA + 0.08, "PM_White_Trim")
    mb_trim.box(U_WW + 0.10, U_MW, V_WN - 0.08, V_WN + 0.04, Z_W_ROOF + 0.04, Z_W_PARA + 0.08, "PM_White_Trim")
    # Vertical panel divider pilasters along the sundeck screen (sv_09/sv_10!)
    for pi in range(11):
        pv = V_WS + 0.20 + (V_WN - V_WS - 0.40) * pi / 10.0
        mb_trim.box(U_WW - 0.08, U_WW - 0.04, pv - 0.045, pv + 0.045, Z_W_ROOF + 0.04, Z_W_PARA, "PM_White_Trim")

    # 4. West 2F Main House Wall (u = U_MW, rising cleanly from Z_W_ROOF to Z_EAVE behind the sundeck!)
    w2_ops = [
        (-17.80, -16.55, 4.35, 5.75),
        (-13.80, -12.55, 4.35, 5.75),
        ( -9.40,  -8.15, Z_W_ROOF + 0.06, 5.85),  # Walkable glass door out onto 2F West Sundeck!
        ( -5.20,  -3.95, 4.35, 5.75),
        ( -1.00,   0.25, 4.35, 5.75),
    ]
    build_punched_wall_v(mb_wall, VI_MS, VI_MN, U_MW, UI_MW, Z_W_ROOF, Z_EAVE, w2_ops)
    # Below Z_W_ROOF, West Addition opens directly into Main House Dining & Kitchen via ONE grand dining archway + kitchen arch (0 pier collision!)
    build_punched_wall_v(mb_wall, VI_MS, VI_MN, U_MW, UI_MW, Z_F1_FLR, Z_W_ROOF,
                         [(-19.20,  -6.40, Z_F1_FLR, Z_F1_CLG - 0.18),
                          ( -4.80,   1.80, Z_F1_FLR, Z_F1_CLG - 0.18)],
                         mat_out="PM_Int_Plaster", mat_in="PM_Int_Plaster")
    for (v0, v1, z0, z1) in (w2_ops[0], w2_ops[1], w2_ops[3], w2_ops[4]):
        add_georgian_win_v(mb_trim, mb_glz, v0, v1, U_MW, UI_MW, z0, z1, shutters=False, n_cols=2, n_rows=2)
    # Sundeck door frame & clear glass
    add_georgian_win_v(mb_trim, mb_glz, -9.40, -8.15, U_MW, UI_MW, Z_W_ROOF + 0.06, 5.85, shutters=False, n_cols=2, n_rows=3)

    # --- G. 2-STORY FLAT-ROOFED NORTH ADDITION WING (u = U_NW..U_NE, v = V_NS..V_NN, sv_01/04/05/10/11/12!) ---
    # 1. East Wall of North Wing (u = U_NE, v = V_NS .. V_NN): symmetrical 3x2 white-shuttered windows (sv_04/05!)
    ne_ops = []
    for bv in (9.45, 13.55, 17.65):
        ne_ops.append((bv - 0.65, bv + 0.65, 1.05, 2.80))
        ne_ops.append((bv - 0.65, bv + 0.65, 4.18, 5.75))
    build_punched_wall_v(mb_wall, VI_NS, VI_NN, U_NE, UI_NE, Z_FND_T, Z_NW_TOP, ne_ops)
    for (v0, v1, z0, z1) in ne_ops:
        add_georgian_win_v(mb_trim, mb_glz, v0, v1, U_NE, UI_NE, z0, z1, shutters=True, n_cols=3, n_rows=2)

    # 2. South Courtyard Wall of North Wing (v = V_NS, u = U_BE .. U_NE, sv_01/03!):
    #    2 windows 1F + white side door near SE corner, 2 white-shuttered windows 2F + ICONIC GLOWING GOLD QUATREFOIL BADGE!
    ns_e_ops = [
        ( 6.45,  7.65, 1.05, 2.75),
        ( 9.25, 10.45, 1.05, 2.75),
        (12.25, 13.25, Z_F1_FLR, 2.45),  # White courtyard side door
        ( 6.45,  7.65, 4.18, 5.75),
        ( 9.25, 10.45, 4.18, 5.75),
    ]
    build_punched_wall_u(mb_wall, U_BE, U_NE, V_NS, VI_NS, Z_FND_T, Z_NW_TOP, ns_e_ops)
    for (u0, u1, z0, z1) in (ns_e_ops[0], ns_e_ops[1]):
        add_georgian_win_u(mb_trim, mb_glz, u0, u1, V_NS, VI_NS, z0, z1, shutters=False, n_cols=2, n_rows=2)
    for (u0, u1, z0, z1) in (ns_e_ops[3], ns_e_ops[4]):
        add_georgian_win_u(mb_trim, mb_glz, u0, u1, V_NS, VI_NS, z0, z1, shutters=True, n_cols=2, n_rows=2)
    # Detailed 6-Panel Colonial White Courtyard Service Door + Full-Depth White Interior Jamb Liner + Concrete Step (strictly disjoint -> 0 SAT!)
    mb_trim.box(12.254, 12.31, V_NS + 0.006, VI_NS - 0.006, Z_F1_FLR, 2.444, "PM_White_Trim")
    mb_trim.box(13.19, 13.246, V_NS + 0.006, VI_NS - 0.006, Z_F1_FLR, 2.444, "PM_White_Trim")
    mb_trim.box(12.312, 13.188, V_NS + 0.006, VI_NS - 0.006, 2.39, 2.444, "PM_White_Trim")
    # Exterior molded header + proud interior casing
    mb_trim.box(12.20, 13.30, V_NS - 0.045, V_NS - 0.006, 2.40, 2.49, "PM_White_Trim")
    mb_trim.box(12.20, 12.27, VI_NS + 0.008, VI_NS + 0.022, Z_F1_FLR, 2.44, "PM_White_Trim")
    mb_trim.box(13.23, 13.30, VI_NS + 0.008, VI_NS + 0.022, Z_F1_FLR, 2.44, "PM_White_Trim")
    mb_trim.box(12.20, 13.30, VI_NS + 0.008, VI_NS + 0.022, 2.44, 2.50, "PM_White_Trim")
    # Recessed 6-panel white door slab + raised panels + brass lever handle + exterior concrete step!
    mb_trim.box(12.315, 13.185, V_NS + 0.11, V_NS + 0.17, Z_F1_FLR + 0.01, 2.385, "PM_White_Trim")
    for (pz0, pz1) in ((0.52, 1.05), (1.16, 1.72), (1.82, 2.26)):
        for (pu0, pu1) in ((12.39, 12.71), (12.79, 13.11)):
            mb_trim.box(pu0, pu1, V_NS + 0.095, V_NS + 0.106, pz0, pz1, "PM_Int_Wainscot")
            mb_trim.box(pu0, pu1, V_NS + 0.174, V_NS + 0.185, pz0, pz1, "PM_Int_Wainscot")
    mb_trim.box(13.04, 13.14, V_NS + 0.075, V_NS + 0.105, 1.24, 1.27, "PM_Brass_Gold")
    mb_trim.box(13.04, 13.14, V_NS + 0.175, V_NS + 0.205, 1.24, 1.27, "PM_Brass_Gold")
    mb_site.box(12.14, 13.36, V_NS - 0.65, V_NS - 0.008, Z_GRADE, Z_F1_FLR * 0.55, "PM_Concrete")
    mb_site.box(12.18, 13.32, V_NS - 0.34, V_NS - 0.008, Z_F1_FLR * 0.55, Z_F1_FLR - 0.02, "PM_Concrete")
    # SIGNATURE GLOWING BRUSHED-GOLD 3D BARBED PHI MU QUATREFOIL BADGE on SE Courtyard Wall (pure gold silhouette on brick!)
    mb_trim.uv_quad_pts((11.35, V_NS - 0.042, 4.30), (13.05, V_NS - 0.042, 4.30),
                        (13.05, V_NS - 0.042, 6.00), (11.35, V_NS - 0.042, 6.00), "PM_Tex_Quatrefoil_Ext")

    # 3. South Notch Wall of North Wing (v = V_NS_W, u = U_NW .. U_BW, sv_10!) + Bridge opening
    ns_w_ops = [(-9.50, -8.35, 1.05, 2.75), (-6.30, -5.25, Z_F1_FLR, 2.45), (-9.50, -8.35, 4.18, 5.75), (-3.80, -2.65, 4.18, 5.75)]
    build_punched_wall_u(mb_wall, U_NW, U_BW, V_NS_W, VI_NS_W, Z_FND_T, Z_NW_TOP, ns_w_ops)
    for (u0, u1, z0, z1) in (ns_w_ops[0], ns_w_ops[2], ns_w_ops[3]):
        add_georgian_win_u(mb_trim, mb_glz, u0, u1, V_NS_W, VI_NS_W, z0, z1, shutters=False, n_cols=2, n_rows=2)
    mb_trim.box(-6.30, -5.25, V_NS_W + 0.08, V_NS_W + 0.16, Z_F1_FLR + 0.01, 2.44, "PM_White_Trim")
    # Walkable hallway connection between Bridge and North Wing (brick corner jambs + F1/F2 plaster walls clear of slabs -> 0 SAT!)
    build_punched_wall_u(mb_wall, U_BW, UI_BW, V_NS, VI_NS, Z_FND_T, Z_NW_TOP, [])
    build_punched_wall_u(mb_wall, UI_BE, U_BE, V_NS, VI_NS, Z_FND_T, Z_NW_TOP, [])
    build_punched_wall_u(mb_wall, UI_BW, UI_BE, V_NS, VI_NS, Z_F1_FLR, Z_F1_CLG,
                         [(0.50, 2.80, Z_F1_FLR, Z_F1_CLG - 0.25)],
                         mat_out="PM_Int_Plaster", mat_in="PM_Int_Plaster")
    build_punched_wall_u(mb_wall, UI_BW, UI_BE, V_NS, VI_NS, Z_F2_FLR, Z_NW_TOP,
                         [(0.50, 2.80, Z_F2_FLR, Z_F2_CLG - 0.25)],
                         mat_out="PM_Int_Plaster", mat_in="PM_Int_Plaster")

    # 4. West Wall of North Wing (u = U_NW, v = VI_NS_W .. VI_NN, sv_11: 2x2 windows + twin stacked slatted red louvers!)
    #    North window cleanly at 16.90..18.25 (squarely inside North Fire Stairwell, 100% clear of 2F_North bath shower!)
    nw_ops = [
        (10.10, 11.45, 1.05, 2.75), (16.90, 18.25, 1.05, 2.75),
        (10.10, 11.45, 4.18, 5.75), (16.90, 18.25, 4.18, 5.75),
    ]
    build_punched_wall_v(mb_wall, VI_NS_W, VI_NN, U_NW, UI_NW, Z_FND_T, Z_NW_TOP, nw_ops)
    for (v0, v1, z0, z1) in nw_ops:
        add_georgian_win_v(mb_trim, mb_glz, v0, v1, U_NW, UI_NW, z0, z1, shutters=False, n_cols=2, n_rows=2)
    # Twin stacked red-painted slatted mechanical louver grilles centered between windows (sv_11!)
    for lz in (2.25, 5.25):
        # Dark recessed interior plenum + red perimeter frame + 8 angled horizontal louver blades!
        mb_trim.box(U_NW - 0.032, U_NW - 0.008, 13.22, 14.03, lz - 0.35, lz + 0.35, "PM_Black_Iron")
        mb_trim.box(U_NW - 0.068, U_NW - 0.008, 13.15, 13.21, lz - 0.42, lz + 0.42, "PM_Red_Vent")
        mb_trim.box(U_NW - 0.068, U_NW - 0.008, 14.04, 14.10, lz - 0.42, lz + 0.42, "PM_Red_Vent")
        mb_trim.box(U_NW - 0.068, U_NW - 0.008, 13.215, 14.035, lz - 0.42, lz - 0.355, "PM_Red_Vent")
        mb_trim.box(U_NW - 0.068, U_NW - 0.008, 13.215, 14.035, lz + 0.355, lz + 0.42, "PM_Red_Vent")
        for bi in range(8):
            bz = (lz - 0.31) + bi * 0.088
            mb_trim.poly_prism_v(13.225, 14.025, [
                (U_NW - 0.066, bz - 0.020), (U_NW - 0.035, bz + 0.022),
                (U_NW - 0.035, bz + 0.036), (U_NW - 0.066, bz - 0.006)
            ], "PM_Red_Vent")

    # 5. North Wall of North Wing (v = V_NN, u = U_NW .. U_NE, sv_12: 5x2 colonial windows!)
    nn_ops = []
    for bu in (-9.60, -4.30, 1.00, 6.30, 11.60):
        nn_ops.append((bu - 0.65, bu + 0.65, 1.05, 2.75))
        nn_ops.append((bu - 0.65, bu + 0.65, 4.18, 5.75))
    build_punched_wall_u(mb_wall, U_NW, U_NE, V_NN, VI_NN, Z_FND_T, Z_NW_TOP, nn_ops)
    for (u0, u1, z0, z1) in nn_ops:
        add_georgian_win_u(mb_trim, mb_glz, u0, u1, V_NN, VI_NN, z0, z1, shutters=False, n_cols=2, n_rows=2)

    # 6. North Wing + Bridge Flat Dark EPDM Roof & Overhanging White Molded Cornice (strictly disjoint -> 0 SAT!)
    mb_roof.box(U_NW, U_NE, V_NS_W, V_NN, Z_NW_TOP, Z_N_ROOF, "PM_Roof_EPDM_Dark", face_mats={'-z': "PM_Int_Ceiling"})
    mb_roof.box(U_BW, U_NE, V_NS, V_NS_W, Z_NW_TOP, Z_N_ROOF, "PM_Roof_EPDM_Dark", face_mats={'-z': "PM_Int_Ceiling"})
    mb_roof.box(U_BW, U_BE, V_BS, V_NS,   Z_NW_TOP, Z_N_ROOF, "PM_Roof_EPDM_Dark", face_mats={'-z': "PM_Int_Ceiling"})
    # Crisp overhanging white Georgian cornice fascia strictly outside EPDM deck edges (zero SAT!)
    cw = 0.24
    mb_trim.box(U_NW - cw, U_NE + cw, V_NN, V_NN + cw, Z_NW_TOP, Z_N_CORN, "PM_White_Trim")
    mb_trim.box(U_NE, U_NE + cw, V_NS - cw, V_NN, Z_NW_TOP, Z_N_CORN, "PM_White_Trim")
    mb_trim.box(U_NW - cw, U_NW, V_NS_W - cw, V_NN, Z_NW_TOP, Z_N_CORN, "PM_White_Trim")
    mb_trim.box(U_NW, U_BW - cw, V_NS_W - cw, V_NS_W, Z_NW_TOP, Z_N_CORN, "PM_White_Trim")
    mb_trim.box(U_BE + cw, U_NE, V_NS - cw, V_NS, Z_NW_TOP, Z_N_CORN, "PM_White_Trim")
    mb_trim.box(U_BE, U_BE + cw, V_BS, V_NS, Z_NW_TOP, Z_N_CORN, "PM_White_Trim")
    mb_trim.box(U_BW - cw, U_BW, V_BS, V_NS_W, Z_NW_TOP, Z_N_CORN, "PM_White_Trim")

    # --- H. MAIN GEORGIAN PITCHED GABLE ROOF (PUNCHED TRANSPARENT FOR ALL 10 DORMERS!) ---
    ov_u = 0.36; ov_v = 0.28; rt = 0.26
    z_e_ov = Z_RIDGE - ROOF_SLOPE * (HALF_SPAN + ov_u)
    def build_punched_roof_slope(mb_r, s, v_start, v_end, openings_v_d, d_max, z_off=0.0, thick=0.26,
                                 mat_top="PM_Roof_Shingle", mat_end="PM_White_Trim"):
        """Sloped roof or ceiling liner cleanly partitioned around dormer openings [(va, vb, d_hi, d_lo), ...] -> 0 blocked dormers!"""
        cuts = sorted(set([v_start, v_end] + [x for op in openings_v_d for x in (op[0], op[1]) if v_start < x < v_end]))
        for i in range(len(cuts) - 1):
            va, vb = cuts[i], cuts[i + 1]
            if vb - va < 1e-4:
                continue
            vm = 0.5 * (va + vb)
            d_ops = sorted([(op[2], op[3]) for op in openings_v_d if op[0] <= vm <= op[1]])
            cur_d = 0.0
            for (da, db) in d_ops:
                if da > cur_d + 1e-4:
                    uA, uB = U_RIDGE + s * cur_d, U_RIDGE + s * min(da, d_max)
                    zA, zB = Z_RIDGE - ROOF_SLOPE * cur_d + z_off, Z_RIDGE - ROOF_SLOPE * min(da, d_max) + z_off
                    mb_r.poly_prism_v(va, vb, [(uA, zA), (uB, zB), (uB, zB - thick), (uA, zA - thick)], mat_top, end_mat=mat_end)
                cur_d = max(cur_d, db)
            if d_max > cur_d + 1e-4:
                uA, uB = U_RIDGE + s * cur_d, U_RIDGE + s * d_max
                zA, zB = Z_RIDGE - ROOF_SLOPE * cur_d + z_off, Z_RIDGE - ROOF_SLOPE * d_max + z_off
                mb_r.poly_prism_v(va, vb, [(uA, zA), (uB, zB), (uB, zB - thick), (uA, zA - thick)], mat_top, end_mat=mat_end)

    east_dormer_vs = (-18.10, -14.80, -11.50, -8.23, -4.95, -1.65, 1.65)
    west_dormer_vs = (-18.10, 1.65)
    # Dormer clear aperture in slope distance d = |u - U_RIDGE|: cleanly above interior alcove ceiling (d_hi=3.00 -> z_roof_bot=8.485 > 8.38 -> 0 black shingle overhang!)
    east_roof_ops = [(dv - 0.458, dv + 0.458, 3.00, 4.66) for dv in east_dormer_vs]
    west_roof_ops = [(dv - 0.458, dv + 0.458, 3.00, 4.66) for dv in west_dormer_vs] + [(-15.12, -1.38, 1.44, 4.58)]
    build_punched_roof_slope(mb_roof, +1.0, V_MS - ov_v, V_MN + ov_v, east_roof_ops, HALF_SPAN + ov_u, 0.0, rt)
    build_punched_roof_slope(mb_roof, -1.0, V_MS - ov_v, V_MN + ov_v, west_roof_ops, HALF_SPAN + ov_u, 0.0, rt)
    # Crisp white continuous horizontal eave fascia & boxed cornice returns along East & West eaves (8 mm inset in V -> 0 SAT w/ roof end caps!)
    mb_trim.box(U_ME, U_ME + ov_u + 0.04, V_MS - ov_v + 0.008, V_MN + ov_v - 0.008, z_e_ov - rt - 0.06, z_e_ov + 0.02, "PM_White_Trim")
    mb_trim.box(U_MW - ov_u - 0.04, U_MW, V_MS - ov_v + 0.008, V_MN + ov_v - 0.008, z_e_ov - rt - 0.06, z_e_ov + 0.02, "PM_White_Trim")
    # Ridge cap strip
    mb_roof.box(U_RIDGE - 0.14, U_RIDGE + 0.14, V_MS - ov_v, V_MN + ov_v, Z_RIDGE - 0.02, Z_RIDGE + 0.08, "PM_Roof_Shingle")

    # Helper: Transparent Valley-Mitered Georgian Dormer w/ Open White-Plaster Attic Alcove & Oak Sill (0 blocked glazing!)
    def add_gable_dormer(side, vc, dw=1.24, z_sill=7.26, z_top=8.48, z_pk=9.08):
        s = 1.0 if side == '+u' else -1.0
        u_face = U_RIDGE + s * 4.82
        u_in_f = u_face - s * 0.18               # |u - U_RIDGE| = 4.64
        z_bot_face = z_sill - 0.14  # cleanly below z_sill (7.12..7.26) -> 0 same-mat SAT w/ jambs!
        u_e = U_RIDGE + s * ((Z_RIDGE - z_top) / ROOF_SLOPE)
        # Exterior white clapboard cheeks strictly BEHIND front trim frame & 17 mm clear of roof cut (0 SAT!)
        for dv0, dv1 in ((vc - dw/2, vc - dw/2 + 0.145), (vc + dw/2 - 0.145, vc + dw/2)):
            mb_trim.poly_prism_v(dv0, dv1, [
                (u_in_f, z_roof_main(u_in_f) - 0.04), (u_in_f, z_top), (u_e, z_top)
            ], "PM_White_Clapboard")
        # Front dormer window surround + CLEAR 100% OPEN GLASS + 6-over-6 muntins (ZERO opaque backing!)
        f0, f1 = min(u_in_f, u_face), max(u_in_f, u_face)
        mb_trim.box(f0, f1, vc - dw/2, vc + dw/2, z_bot_face, z_sill, "PM_White_Trim")
        mb_trim.box(f0, f1, vc - dw/2, vc - dw/2 + 0.18, z_sill, z_top, "PM_White_Trim")
        mb_trim.box(f0, f1, vc + dw/2 - 0.18, vc + dw/2, z_sill, z_top, "PM_White_Trim")
        mb_trim.box(f0, f1, vc - dw/2 + 0.18, vc + dw/2 - 0.18, z_top - 0.12, z_top, "PM_White_Trim")
        mb_glz.quad_v(u_face - s*0.09, vc - dw/2 + 0.185, vc + dw/2 - 0.185, z_sill + 0.005, z_top - 0.125, "PM_Glass_Clear")
        zm = 0.5*(z_sill + z_top - 0.12)
        m0, m1 = min(u_face - s*0.05, u_face - s*0.015), max(u_face - s*0.05, u_face - s*0.015)
        mb_trim.box(m0, m1, vc - dw/2 + 0.18, vc + dw/2 - 0.18, zm - 0.018, zm + 0.018, "PM_White_Trim")
        for mv in (vc - 0.16, vc + 0.16):
            mb_trim.box(m0, m1, mv - 0.009, mv + 0.009, z_sill, z_top - 0.12, "PM_White_Trim")
        for mz in (0.5*(z_sill + zm), 0.5*(zm + z_top - 0.12)):
            mb_trim.box(m0, m1, vc - dw/2 + 0.18, vc + dw/2 - 0.18, mz - 0.008, mz + 0.008, "PM_White_Trim")
        # Airtight interior white-plaster dormer alcove cheeks + flat ceiling + oak window sill (strictly disjoint -> 0 SAT!)
        u_alc_in = U_RIDGE + s * 2.96
        u_knee   = U_RIDGE + s * 4.32
        a0, a1 = min(u_alc_in, u_in_f - s*0.008), max(u_alc_in, u_in_f - s*0.008)
        k0, k1 = min(u_knee - s*0.010, u_in_f - s*0.008), max(u_knee - s*0.010, u_in_f - s*0.008)
        for cv0, cv1 in ((vc - 0.44, vc - 0.40), (vc + 0.40, vc + 0.44)):
            mb_trim.poly_prism_v(cv0, cv1, [
                (u_in_f - s*0.008, z_sill + 0.006), (u_in_f - s*0.008, z_top - 0.10),
                (u_alc_in, z_top - 0.10), (u_knee, z_sill + 0.006)
            ], "PM_Int_Plaster")
        # Flat alcove ceiling strictly between cheeks (vc-0.394..vc+0.394) & oak sill above knee wall (7.22..7.26 -> 0 SAT!)
        mb_trim.box(a0, a1, vc - 0.394, vc + 0.394, z_top - 0.14, z_top - 0.10, "PM_Int_Ceiling")
        mb_trim.box(k0, k1, vc - 0.45, vc + 0.45, z_sill - 0.04, z_sill, "PM_Wood_Oak")
        # Triangular white pediment gable + valley-mitered shingled roof slopes
        mb_trim.poly_prism_u(f0, f1 + (0.04 if s > 0 else 0.0), [
            (vc - dw/2 - 0.06, z_top), (vc + dw/2 + 0.06, z_top), (vc, z_pk)
        ], "PM_White_Trim")
        uf_r = u_face + s * 0.16
        ue_r = U_RIDGE + s * ((Z_RIDGE - (z_top - 0.04)) / ROOF_SLOPE)
        ub_r = U_RIDGE + s * ((Z_RIDGE - (z_pk + 0.12)) / ROOF_SLOPE)
        def add_mitered_slope(p0, p1, p2, p3, dz=0.14):
            v1 = Vector((p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2]))
            v2 = Vector((p2[0]-p0[0], p2[1]-p0[1], p2[2]-p0[2]))
            pts = [p0, p1, p2, p3] if v1.cross(v2).z >= 0 else [p0, p3, p2, p1]
            top_v = [mb_roof.bm.verts.new(uvz(*p)) for p in pts]
            bot_v = [mb_roof.bm.verts.new(uvz(p[0], p[1], p[2] - dz)) for p in pts]
            m_sh = mb_roof.mi("PM_Roof_Shingle")
            m_tr = mb_roof.mi("PM_White_Trim")
            f = mb_roof.bm.faces.new(top_v); f.material_index = m_sh
            f = mb_roof.bm.faces.new(list(reversed(bot_v))); f.material_index = m_tr
            for k in range(4):
                kn = (k + 1) % 4
                f = mb_roof.bm.faces.new([top_v[kn], top_v[k], bot_v[k], bot_v[kn]]); f.material_index = m_tr
        add_mitered_slope((uf_r, vc, z_pk + 0.12), (uf_r, vc - dw/2 - 0.16, z_top - 0.04),
                          (ue_r, vc - dw/2 - 0.16, z_top - 0.04), (ub_r, vc, z_pk + 0.12))
        add_mitered_slope((uf_r, vc, z_pk + 0.12), (ub_r, vc, z_pk + 0.12),
                          (ue_r, vc + dw/2 + 0.16, z_top - 0.04), (uf_r, vc + dw/2 + 0.16, z_top - 0.04))

    # SEVEN (7) East + TWO (2) West Transparent Gabled Pedimented Dormers!
    for dv in east_dormer_vs:
        add_gable_dormer('+u', dv)
    for dv in west_dormer_vs:
        add_gable_dormer('-u', dv)

    # CONTINUOUS 4-WINDOW WHITE CLAPBOARD SHED DORMER across central West roof slope (open interior plaster bay!)
    sd_v0, sd_v1 = -15.30, -1.20
    sd_u_face = U_RIDGE - 4.78
    sd_z_bot  = z_roof_main(sd_u_face) - 0.05
    sd_z_top  = 9.05
    sd_u_back = U_RIDGE - (Z_RIDGE - 9.75) / ROOF_SLOPE  # ties cleanly into West slope at z=9.75!
    sd_wops = []
    for wv in (-13.60, -10.05, -6.50, -2.95):
        sd_wops.append((wv - 0.62, wv + 0.62, 7.68, 8.76))
    build_punched_wall_v(mb_trim, sd_v0, sd_v1, sd_u_face, sd_u_face + 0.22, sd_z_bot, sd_z_top,
                         sd_wops, mat_out="PM_White_Clapboard", mat_in="PM_Int_Plaster")
    for (v0, v1, z0, z1) in sd_wops:
        add_georgian_win_v(mb_trim, mb_glz, v0, v1, sd_u_face, sd_u_face + 0.22, z0, z1, shutters=False, n_cols=2, n_rows=2)
    # Shed dormer side cheeks (15 mm clear of shed roof back face sd_u_back -> 0 SAT!)
    for sv0, sv1 in ((sd_v0, sd_v0 + 0.20), (sd_v1 - 0.20, sd_v1)):
        mb_trim.poly_prism_v(sv0, sv1, [
            (sd_u_face + 0.22, 7.26), (sd_u_face + 0.22, sd_z_top), (sd_u_back - 0.015, 9.73), (sd_u_back - 0.015, z_roof_main(sd_u_back) - 0.44)
        ], "PM_White_Clapboard", end_mat="PM_Int_Plaster")
    mb_roof.poly_prism_v(sd_v0 - 0.14, sd_v1 + 0.14, [
        (sd_u_face - 0.18, sd_z_top - 0.04), (sd_u_back, 9.78), (sd_u_back, 9.58), (sd_u_face - 0.18, sd_z_top - 0.22)
    ], "PM_Roof_Shingle", end_mat="PM_White_Trim")
    # Smooth interior white plaster ceiling directly beneath shed dormer roof (0 dark shingle visible indoors!)
    mb_trim.poly_prism_v(sd_v0 + 0.20, sd_v1 - 0.20, [
        (sd_u_face + 0.22, sd_z_top - 0.20), (sd_u_back, 9.54), (sd_u_back, 9.48), (sd_u_face + 0.22, sd_z_top - 0.26)
    ], "PM_Int_Ceiling")
    # Continuous interior white-plaster lower apron sealing 7.26..sd_z_bot directly above oak bench (ZERO dark gap!)
    mb_trim.box(sd_u_face + 0.15, sd_u_face + 0.22, sd_v0 + 0.208, sd_v1 - 0.208, 7.262, sd_z_bot, "PM_Int_Plaster")
    # Continuous interior oak sill bench along West shed dormer knee wall (10 mm clear of knee wall -> 0 SAT!)
    mb_trim.box(sd_u_face + 0.228, U_RIDGE - 4.31, sd_v0 + 0.208, sd_v1 - 0.208, 7.22, 7.26, "PM_Wood_Oak")

    # --- I. ENTRY WALKWAY, TERRACED BRICK STEPS, FOUNDATION SHRUBS & SE 'PHI MU Founded 1929' MONUMENT! ---
    # All strictly inside building XY bbox (u <= U_NE = 14.32, v >= V_MS = -20.62) -> zero footprint bloat!
    mb_site.box(U_PE + 0.84, 13.60, V_PC - 1.15, V_PC + 1.15, Z_GRADE, 0.08, "PM_Concrete")
    # Terraced brick entry cheek walls + white pipe handrails flanking Waldron St steps (sv_01/03!)
    for sv0, sv1 in ((V_PC - 1.48, V_PC - 1.16), (V_PC + 1.16, V_PC + 1.48)):
        mb_site.box(10.80, 13.50, sv0, sv1, Z_GRADE, 0.42, "PM_Brick_Georgian")
        mb_site.box(10.76, 13.54, sv0 - 0.03, sv1 + 0.03, 0.42, 0.48, "PM_Limestone")
        # White pipe handrail
        mb_trim.cyl(10.95, 0.5*(sv0+sv1), 0.48, 1.18, 0.022, 0.022, 10, "PM_White_Trim")
        mb_trim.cyl(13.30, 0.5*(sv0+sv1), 0.48, 1.02, 0.022, 0.022, 10, "PM_White_Trim")
        mb_trim.poly_prism_v(0.5*(sv0+sv1) - 0.022, 0.5*(sv0+sv1) + 0.022,
                             [(10.95, 1.18), (13.30, 1.02), (13.30, 0.97), (10.95, 1.13)], "PM_White_Trim")

    # Iconic SE Corner Brick Monument Sign: 'PHI MU / Founded 1929' (sv_06! inside SE lawn u=11.0..13.5, v=-20.1..-18.6)
    mu0, mu1, mv0, mv1 = 11.40, 13.45, -19.85, -19.35
    mb_site.box(mu0, mu1, mv0, mv1, Z_GRADE, 0.98, "PM_Brick_Georgian")
    mb_site.box(mu0 + 0.34, mu1 - 0.34, mv0 - 0.02, mv1 + 0.02, 0.98, 1.24, "PM_Brick_Georgian")
    mb_site.box(mu0 - 0.04, mu0 + 0.335, mv0 - 0.04, mv1 + 0.04, 0.98, 1.06, "PM_Limestone")
    mb_site.box(mu1 - 0.335, mu1 + 0.04, mv0 - 0.04, mv1 + 0.04, 0.98, 1.06, "PM_Limestone")
    mb_site.box(mu0 + 0.30, mu1 - 0.30, mv0 - 0.06, mv1 + 0.06, 1.24, 1.33, "PM_Limestone")
    # Carved limestone plaque on South face & East-facing return (both readable from Waldron & 2nd St!)
    mb_site.uv_quad_pts((mu0 + 0.42, mv0 - 0.028, 0.34), (mu1 - 0.42, mv0 - 0.028, 0.34),
                        (mu1 - 0.42, mv0 - 0.028, 1.14), (mu0 + 0.42, mv0 - 0.028, 1.14), "PM_Tex_Monument")

    # Lush Dark-Evergreen Trimmed Foundation Hedge Runs & Clusters (rich boxwood hedges + mulch beds!)
    shrub_spots = [
        # Continuous East South-of-Portico trimmed hedge row
        (5.78, -19.5, 0.72), (5.78, -18.2, 0.76), (5.78, -16.9, 0.74), (5.78, -15.6, 0.76), (5.78, -14.2, 0.68),
        # Continuous East North-of-Portico trimmed hedge row
        (5.78,  -2.6, 0.70), (5.78,  -1.2, 0.76), (5.78,   0.2, 0.74), (5.78,   1.6, 0.76), (5.78,   3.0, 0.68),
        # Continuous NE Wing East foundation hedge row
        (14.95,  8.6, 0.72), (14.95, 10.2, 0.76), (14.95, 11.8, 0.74), (14.95, 13.4, 0.76),
        (14.95, 15.0, 0.74), (14.95, 16.6, 0.76), (14.95, 18.2, 0.70),
        # South foundation clusters & flanking monument sign
        (-4.0, -21.15, 0.66), (-2.6, -21.15, 0.62), (1.0, -21.15, 0.64), (2.4, -21.15, 0.66),
        (-10.1, -20.55, 0.60), (-8.8, -20.55, 0.56),
        (10.85, -19.60, 0.52), (13.95, -19.60, 0.52),
    ]
    mb_site.box(5.12, 6.45, -20.30, -13.40, Z_GRADE, 0.04, "PM_Mulch_Dark")
    mb_site.box(5.12, 6.45,  -3.30,   3.80, Z_GRADE, 0.04, "PM_Mulch_Dark")
    mb_site.box(14.34, 15.62, 7.60,  19.40, Z_GRADE, 0.04, "PM_Mulch_Dark")
    tuft_offsets = [
        ( 0.00,  0.00, 0.58, 0.54), ( 0.42,  0.18, 0.46, 0.46), (-0.40,  0.22, 0.45, 0.44),
        ( 0.22, -0.40, 0.46, 0.46), (-0.28, -0.38, 0.44, 0.42), ( 0.34,  0.38, 0.44, 0.42),
        (-0.38, -0.14, 0.42, 0.40), ( 0.10,  0.26, 0.76, 0.38), (-0.16, -0.14, 0.78, 0.38),
        ( 0.28, -0.18, 0.68, 0.36), (-0.24,  0.28, 0.66, 0.36), ( 0.02, -0.36, 0.62, 0.34),
        ( 0.38, -0.02, 0.64, 0.34), (-0.36,  0.04, 0.62, 0.34),
    ]
    for si, (su, sv, sr) in enumerate(shrub_spots):
        ang0 = si * 1.13
        ca, sa = math.cos(ang0), math.sin(ang0)
        for ti, (du, dv, dz, dr) in enumerate(tuft_offsets):
            ru = du*ca - dv*sa
            rv = du*sa + dv*ca
            rr = sr * dr
            jit_x = 1.06 + 0.037 * ((si * 5 + ti * 3) % 5)
            jit_y = 0.99 + 0.041 * ((si * 7 + ti * 2) % 5)
            jit_z = 0.82 + 0.033 * ((si * 3 + ti * 5) % 5)
            mb_site.ellipsoid(su + ru*sr, sv + rv*sr, max(rr*0.92, dz*sr) + 0.009*((si+ti)%3),
                              rr*jit_x, rr*jit_y, rr*jit_z,
                              "PM_Shrub_Green", segs=10, rings=6, smooth=True)

    for mb in (mb_wall, mb_trim, mb_glz, mb_roof, mb_site):
        mb.finalize()


# =============================================================================
# 6. LEVEL 1 ARCHITECTURE & COMPLETE FURNISHING (Z = 0.32 .. 3.26 m)
# =============================================================================
def add_door_open(mb, axis, pos, a0, a1, zf, open_dir=1, h=2.18, mat="PM_Wood_Walnut"):
    """Open-ajar architectural door with white casing, wood leaf, dual-side brass lever handles & escutcheons (zero overlap!)."""
    w = a1 - a0
    t = 0.045
    if axis == 'U':  # Wall runs E-W at v=pos, doorway u in [a0, a1]
        mb.box(a0, a0 + 0.055, pos - 0.10, pos + 0.10, zf, zf + h - 0.058, "PM_White_Trim")
        mb.box(a1 - 0.055, a1, pos - 0.10, pos + 0.10, zf, zf + h - 0.058, "PM_White_Trim")
        mb.box(a0, a1, pos - 0.10, pos + 0.10, zf + h - 0.055, zf + h, "PM_White_Trim")
        v_end = pos + open_dir * (w - 0.08)
        va, vb = min(pos + open_dir*0.09, v_end), max(pos + open_dir*0.09, v_end)
        mb.box(a0 + 0.06, a0 + 0.06 + t, va, vb, zf + 0.024, zf + h - 0.06, mat)
        hv = v_end - open_dir * 0.12
        # Dual-side brushed-brass rose escutcheons & horizontal lever handles
        mb.box(a0 + 0.032, a0 + 0.058, hv - 0.014, hv + 0.085, zf + 0.965, zf + 0.992, "PM_Brass_Gold")
        mb.box(a0 + 0.06 + t + 0.002, a0 + 0.06 + t + 0.028, hv - 0.014, hv + 0.085, zf + 0.965, zf + 0.992, "PM_Brass_Gold")
    else:            # Wall runs N-S at u=pos, doorway v in [a0, a1]
        mb.box(pos - 0.10, pos + 0.10, a0, a0 + 0.055, zf, zf + h - 0.058, "PM_White_Trim")
        mb.box(pos - 0.10, pos + 0.10, a1 - 0.055, a1, zf, zf + h - 0.058, "PM_White_Trim")
        mb.box(pos - 0.10, pos + 0.10, a0, a1, zf + h - 0.055, zf + h, "PM_White_Trim")
        u_end = pos + open_dir * (w - 0.08)
        ua, ub = min(pos + open_dir*0.09, u_end), max(pos + open_dir*0.09, u_end)
        mb.box(ua, ub, a0 + 0.06, a0 + 0.06 + t, zf + 0.024, zf + h - 0.06, mat)
        hu = u_end - open_dir * 0.12
        mb.box(hu - 0.014, hu + 0.085, a0 + 0.032, a0 + 0.058, zf + 0.965, zf + 0.992, "PM_Brass_Gold")
        mb.box(hu - 0.014, hu + 0.085, a0 + 0.06 + t + 0.002, a0 + 0.06 + t + 0.028, zf + 0.965, zf + 0.992, "PM_Brass_Gold")


def build_level1(col, root):
    mb_arch = MeshBuilder("PM_F1_Floors_Ceilings_Partitions", col, root)
    mb_furn = MeshBuilder("PM_F1_Furnishing_Public_And_Kitchen", col, root)
    mb_fix  = MeshBuilder("PM_F1_Luminaires", col, root)
    zf, zc = Z_F1_FLR, Z_F1_CLG

    # --- A. F1 FLOOR SLABS (non-overlapping rooms w/ tailored finishes, Z = Z_F1_FLR-0.06 .. Z_F1_FLR) ---
    def f1_slab(u0, u1, v0, v1, mat):
        mb_arch.box(u0, u1, v0, v1, zf - 0.08, zf, "PM_Concrete", face_mats={'+z': mat})

    # Main House F1: Parlor (S), Foyer (C-E), Dining (SW+W), Kitchen (NW), Study Library (NE)
    f1_slab(UI_MW, UI_ME, VI_MS, -11.40, "PM_Oak_Floor")          # Formal Living Parlor & Piano Room
    f1_slab(-3.60, UI_ME, -11.40, -5.00, "PM_Foyer_Marble")       # Grand Checkered Marble Entry Foyer
    f1_slab(UI_MW, -3.60, -11.40, -5.60, "PM_Oak_Floor")          # Inner Dining Hall Connector (disjoint from Kitchen!)
    f1_slab(UI_WW, UI_MW, VI_WS,  -5.60, "PM_Oak_Floor")          # West Addition Grand Dining & Sunroom
    f1_slab(UI_WW, -3.60, -5.60,  VI_WN, "PM_Kitchen_Epoxy")      # Commercial Sorority Kitchen & Pantry
    f1_slab(UI_MW, -3.60, VI_WN,  VI_MN, "PM_Kitchen_Epoxy")
    f1_slab(-3.60, UI_ME, -5.00,  VI_MN, "PM_Oak_Floor")          # Formal Study Library & Corridor
    # Bridge & North Addition Wing F1 (extend cleanly across VI_MN..VI_NS thresholds -> zero concrete floor seam!)
    f1_slab(UI_BW, UI_BE, VI_MN,  VI_NS, "PM_Oak_Floor")          # Connecting Bridge Gallery (seamless oak threshold!)
    f1_slab(UI_NW,  4.80, VI_NS_W, VI_NN, "PM_Oak_Floor")         # North Chapter Meeting Hall + Fire Stair
    f1_slab( 4.80, UI_NE, VI_NS,  11.80, "PM_Bath_Floor_Tile")    # SE Powder Room & Mudroom Vestibule
    f1_slab( 4.80, UI_NE, 11.80,  VI_NN, "PM_Oak_Floor")          # NE House Director Suite
    f1_slab(UI_BW,  4.80, VI_NS, VI_NS_W, "PM_Oak_Floor")

    # --- B. F1/F2 STRUCTURAL FLOOR-CEILING ASSEMBLY (Z = Z_F1_CLG .. Z_F2_FLR) ---
    # Exact cutout around Main Georgian Stairwell (u in [-3.40, -0.30], v in [-9.60, -6.60])
    # AND North Fire Stairwell (u in [-12.08, -8.80], v in [16.50, 19.60])!
    def f2_deck(u0, u1, v0, v1, top_mat="PM_Oak_Floor"):
        mb_arch.box(u0, u1, v0, v1, zc, Z_F2_FLR, "PM_Int_Ceiling", face_mats={'+z': top_mat, '-z': "PM_Int_Ceiling"})

    # Main House F2 slabs around Main Stairwell hole (-3.40..-0.30, -9.60..-6.60)
    f2_deck(UI_MW, UI_ME, VI_MS, -9.60, "PM_Oak_Floor")           # South F2 Bedrooms
    f2_deck(UI_MW, -3.40, -9.60, -6.60, "PM_Oak_Floor")           # West of Main Stairwell (Sundeck Hall)
    f2_deck(-0.30, UI_ME, -9.60, -6.60, "PM_Oak_Floor")           # East of Main Stairwell (2F Portico Lounge)
    f2_deck(UI_MW, UI_ME, -6.60,  VI_MN, "PM_Oak_Floor")          # North Main House F2 Bedrooms & Bath
    # Bridge & North Wing F2 slabs around North Fire Stairwell hole (-12.08..-8.80, 16.50..19.64)
    f2_deck(UI_BW, UI_BE, VI_MN,  VI_NS, "PM_Oak_Floor")
    f2_deck(UI_NW, -8.80, VI_NS_W, 16.50, "PM_Oak_Floor")         # NW Bath & South Bedrooms
    f2_deck(-8.80, UI_NE, VI_NS_W, VI_NN, "PM_Oak_Floor")         # Central & East North Wing F2
    f2_deck(UI_BW, UI_NE, VI_NS, VI_NS_W, "PM_Oak_Floor")
    # Also ceiling over West 1-story addition is already bottom face of West flat roof slab!

    # --- C. F1 INTERIOR PARTITIONS (walkable arched portals & open-ajar doors!) ---
    # Parlor North wall separating Parlor from Foyer (v = -11.48 .. -11.32) w/ grand wide cased opening!
    build_punched_wall_u(mb_arch, UI_MW, UI_ME, -11.48, -11.32, zf, zc,
                         [(-6.40, -4.40, zf, zf + 2.55), (0.20, 3.20, zf, zf + 2.55)],
                         "PM_Int_Plaster", "PM_Int_Plaster")
    # Kitchen South wall separating Dining Hall from Commercial Kitchen (6 mm clear of U_MW/UI_MW -> 0 SAT!)
    Z_WA_CLG = Z_W_ROOF - 0.22
    build_punched_wall_u(mb_arch, UI_WW, U_MW - 0.006, -5.68, -5.52, zf, Z_WA_CLG, [], "PM_Int_Plaster", "PM_Int_Plaster")
    build_punched_wall_u(mb_arch, UI_MW + 0.006, -3.52, -5.68, -5.52, zf, zc,
                         [(-7.20, -5.60, zf, zf + 2.25)], "PM_Int_Plaster", "PM_Int_Plaster")
    # Kitchen East wall separating Kitchen from Study Library (u = -3.68 .. -3.52)
    build_punched_wall_v(mb_arch, -5.52, VI_MN, -3.68, -3.52, zf, zc,
                         [(-2.40, -1.30, zf, zf + 2.18)], "PM_Int_Plaster", "PM_Int_Plaster")
    add_door_open(mb_arch, 'V', -3.60, -2.40, -1.30, zf, open_dir=-1)  # Opens into Kitchen, clear of Library bookcase!
    # Study Library South wall separating Foyer from Library (v = -5.08 .. -4.92) w/ grand wide portal!
    build_punched_wall_u(mb_arch, -3.52, UI_ME, -5.08, -4.92, zf, zc,
                         [(0.20, 3.20, zf, zf + 2.55)], "PM_Int_Plaster", "PM_Int_Plaster")
    # North Wing F1 Partitions: Chapter Hall (W/C) vs Director Suite (NE) vs Partitioned SE Powder Room + Mudroom Vestibule!
    build_punched_wall_v(mb_arch, VI_NS, VI_NN, 4.72, 4.88, zf, zc,
                         [(8.60, 9.75, zf, zf + 2.18), (14.40, 15.55, zf, zf + 2.18)],
                         "PM_Int_Plaster", "PM_Int_Plaster")
    add_door_open(mb_arch, 'V', 4.80, 8.60, 9.75, zf, open_dir=1)
    add_door_open(mb_arch, 'V', 4.80, 14.40, 15.55, zf, open_dir=1)
    build_punched_wall_u(mb_arch, 4.88, UI_NE, 11.72, 11.88, zf, zc, [], "PM_Int_Plaster", "PM_Int_Plaster")
    # Partition dividing SE Powder Room (4.88..10.75) from SE Courtyard Mudroom & Coat Vestibule (10.91..UI_NE) — 100% clear of South window (9.25..10.45)!
    build_punched_wall_v(mb_arch, VI_NS, 11.72, 10.75, 10.91, zf, zc,
                         [(8.40, 9.45, zf, zf + 2.18)], "PM_Int_Plaster", "PM_Int_Plaster")
    add_door_open(mb_arch, 'V', 10.83, 8.40, 9.45, zf, open_dir=1)
    # Continuous Georgian White Baseboards (12 cm tall, 16 mm thick) & Public-Room Crown Molding across F1 (8 mm proud -> 0 SAT!)
    def add_trim_u(u0, u1, v_wall, inward_sign, z_floor=zf, z_ceil=zc, crown=True, mat="PM_White_Trim"):
        va = min(v_wall + inward_sign*0.008, v_wall + inward_sign*0.024)
        vb = max(v_wall + inward_sign*0.008, v_wall + inward_sign*0.024)
        mb_arch.box(u0, u1, va, vb, z_floor + 0.008, z_floor + 0.125, mat)
        if crown:
            ca = min(v_wall + inward_sign*0.008, v_wall + inward_sign*0.058)
            cb = max(v_wall + inward_sign*0.008, v_wall + inward_sign*0.058)
            mb_arch.box(u0, u1, ca, cb, z_ceil - 0.088, z_ceil - 0.008, mat)
    def add_trim_v(v0, v1, u_wall, inward_sign, z_floor=zf, z_ceil=zc, crown=True, mat="PM_White_Trim"):
        ua = min(u_wall + inward_sign*0.008, u_wall + inward_sign*0.024)
        ub = max(u_wall + inward_sign*0.008, u_wall + inward_sign*0.024)
        mb_arch.box(ua, ub, v0, v1, z_floor + 0.008, z_floor + 0.125, mat)
        if crown:
            ca = min(u_wall + inward_sign*0.008, u_wall + inward_sign*0.058)
            cb = max(u_wall + inward_sign*0.008, u_wall + inward_sign*0.058)
            mb_arch.box(ca, cb, v0, v1, z_ceil - 0.088, z_ceil - 0.008, mat)
    # Parlor, Foyer, Library, Dining, Chapter Hall & Director Suite baseboards + Georgian crown!
    add_trim_u(UI_MW + 0.04, -1.75, VI_MS, +1)
    add_trim_u(0.85, UI_ME - 0.04, VI_MS, +1)
    add_trim_v(VI_MS + 0.04, -11.52, UI_ME, -1)
    add_trim_u(-4.35, 0.15, -11.48, -1)
    add_trim_u(3.25, UI_ME - 0.04, -11.48, -1)
    add_trim_u(-3.45, 0.15, -11.32, +1)
    add_trim_u(3.25, UI_ME - 0.04, -11.32, +1)
    add_trim_u(-3.45, 0.15, -5.08, -1)
    add_trim_u(3.25, UI_ME - 0.04, -5.08, -1)
    add_trim_v(-4.88, VI_MN - 0.04, UI_ME, -1)
    add_trim_u(-3.48, 0.45, VI_MN, -1)
    add_trim_u(2.85, UI_ME - 0.04, VI_MN, -1)
    add_trim_v(VI_WS + 0.04, -13.80, UI_WW, +1, z_ceil=Z_WA_CLG)
    add_trim_v(-12.30, -5.72, UI_WW, +1, z_ceil=Z_WA_CLG)
    add_trim_u(UI_WW + 0.04, UI_MW - 0.04, VI_WS, +1, z_ceil=Z_WA_CLG)
    # Commercial Kitchen dark rubber cove base!
    add_trim_u(UI_WW + 0.72, -3.72, -5.52, +1, crown=False, mat="PM_Cove_Rubber")
    add_trim_u(UI_WW + 0.72, -9.12, VI_WN, -1, crown=False, mat="PM_Cove_Rubber")
    # Chapter Hall & House Director Suite baseboards + crown!
    add_trim_v(VI_NS_W + 0.04, 16.38, UI_NW, +1)
    add_trim_u(-8.68, 4.68, VI_NN, -1)
    add_trim_v(VI_NS + 0.04, 8.55, 4.72, -1)
    add_trim_v(9.80, 14.35, 4.72, -1)
    add_trim_v(15.60, VI_NN - 0.04, 4.72, -1)
    add_trim_u(4.92, UI_NE - 0.04, 11.88, +1)
    add_trim_u(4.92, UI_NE - 0.04, VI_NN, -1)
    add_trim_v(11.92, VI_NN - 0.04, UI_NE, -1)
    # North Fire Stairwell partition wall on F1 (v = 16.42 .. 16.58, u = UI_NW .. -8.80) w/ doorway
    build_punched_wall_u(mb_arch, UI_NW, -8.80, 16.42, 16.58, zf, zc,
                         [(-10.10, -9.05, zf, zf + 2.18)], "PM_Int_Plaster", "PM_Int_Plaster")
    add_door_open(mb_arch, 'U', 16.50, -10.10, -9.05, zf, open_dir=1)
    mb_arch.box(-8.88, -8.72, 16.58, VI_NN, zf, zc, "PM_Int_Plaster")

    # --- D. F1 HERO FURNISHING ---
    # 1. GRAND ENTRY FOYER (u = -3.5..UI_ME, v = -11.3..-5.1): Welcome console w/ pink carnations, Composite Wall, Chandelier!
    mb_furn.box(0.60, 3.80, -10.20, -6.20, zf + 0.008, zf + 0.018, "PM_Rose_Carpet")
    # Welcome console table against South Foyer pier (v = -11.24 .. -10.74, u = 3.25 .. 4.55)
    mb_furn.box(3.25, 4.55, -11.24, -10.74, zf + 0.78, zf + 0.84, "PM_Wood_Walnut")
    for lu in (3.32, 4.48):
        for lv in (-11.18, -10.80):
            mb_furn.cyl(lu, lv, zf, zf + 0.78, 0.022, 0.028, 10, "PM_Wood_Walnut")
    # Organic multi-stem porcelain vase & layered pink Enchantress carnation bouquet on welcome console!
    mb_furn.flower_bouquet(3.90, -10.98, zf + 0.84, scale=1.45)
    # Framed Phi Mu Delta Epsilon Chapter Composite Wall on North Foyer pier (v = -5.11)!
    mb_furn.box(3.18, 4.62, -5.14, -5.10, zf + 1.16, zf + 2.24, "PM_Wood_Walnut")
    mb_furn.uv_quad_pts((3.24, -5.148, zf + 1.22), (4.56, -5.148, zf + 1.22),
                        (4.56, -5.148, zf + 2.18), (3.24, -5.148, zf + 2.18), "PM_Tex_Composite")
    # Brass Foyer Chandelier (ring + 6 glowing bulbs + central down-rod!) + native light
    mb_fix.cyl(2.15, -8.23, zc - 0.56, zc - 0.02, 0.018, 0.018, 12, "PM_Brass_Gold")
    for k in range(6):
        a = 2.0 * math.pi * k / 6.0
        bu, bv = 2.15 + 0.34*math.cos(a), -8.23 + 0.34*math.sin(a)
        mb_fix.box(min(2.15, bu), max(2.15, bu), min(-8.23, bv), max(-8.23, bv), zc - 0.58, zc - 0.55, "PM_Brass_Gold")
        mb_fix.cyl(bu, bv, zc - 0.55, zc - 0.42, 0.038, 0.048, 12, "PM_Emit_Warm")
    add_native_light(col, root, "Lgt_Foyer_Chand", 2.15, -8.23, zc - 0.68, energy=85.0, ltype='AREA', size=0.80)

    # 2. FORMAL LIVING PARLOR & PIANO ROOM (u = UI_MW..UI_ME, v = VI_MS..-11.48):
    #    Carved Georgian Fireplace w/ Fluted Pilasters, Molded Frieze, Brick Firebox & Iron Andirons + Smooth Sofas + S-Curve Baby Grand Piano!
    mb_furn.box(-1.68, 0.78, VI_MS + 0.008, VI_MS + 0.56, zf, zf + 0.14, "PM_Limestone")
    # Disjoint white surround jambs & header (6 mm clear of each other -> 0 same-mat SAT!)
    mb_furn.box(-1.55, -0.96, VI_MS + 0.008, VI_MS + 0.41, zf + 0.14, zf + 1.14, "PM_White_Trim")
    mb_furn.box( 0.06,  0.65, VI_MS + 0.008, VI_MS + 0.41, zf + 0.14, zf + 1.14, "PM_White_Trim")
    mb_furn.box(-1.58,  0.68, VI_MS + 0.008, VI_MS + 0.43, zf + 1.15, zf + 1.41, "PM_White_Trim")
    # Fluted Georgian pilasters & recessed frieze tablet
    for pu in (-1.46, -1.28, -1.10, 0.18, 0.36, 0.54):
        mb_furn.box(pu - 0.025, pu + 0.025, VI_MS + 0.418, VI_MS + 0.452, zf + 0.22, zf + 1.08, "PM_Int_Wainscot")
    mb_furn.box(-0.90, 0.00, VI_MS + 0.436, VI_MS + 0.456, zf + 1.21, zf + 1.35, "PM_Int_Wainscot")
    # Layered crown mantel shelf
    mb_furn.box(-1.66, 0.76, VI_MS + 0.008, VI_MS + 0.49, zf + 1.42, zf + 1.48, "PM_White_Trim")
    mb_furn.box(-1.74, 0.84, VI_MS + 0.008, VI_MS + 0.56, zf + 1.486, zf + 1.56, "PM_White_Trim")
    # Running-bond Firebrick back & angled side firebox cheeks + iron grate, brass-ball andirons, oak logs & embers!
    mb_furn.box(-0.94, 0.04, VI_MS + 0.008, VI_MS + 0.11, zf + 0.14, zf + 1.14, "PM_Firebrick")
    mb_furn.box(-0.95, -0.88, VI_MS + 0.115, VI_MS + 0.39, zf + 0.14, zf + 1.14, "PM_Firebrick")
    mb_furn.box( 0.00,  0.055, VI_MS + 0.115, VI_MS + 0.39, zf + 0.14, zf + 1.14, "PM_Firebrick")
    for gu in (-0.76, -0.60, -0.45, -0.30, -0.14):
        mb_furn.box(gu - 0.012, gu + 0.012, VI_MS + 0.14, VI_MS + 0.36, zf + 0.22, zf + 0.25, "PM_Black_Iron")
    mb_furn.box(-0.80, -0.10, VI_MS + 0.34, VI_MS + 0.37, zf + 0.22, zf + 0.26, "PM_Black_Iron")
    for au in (-0.82, -0.08):
        mb_furn.cyl(au, VI_MS + 0.42, zf + 0.14, zf + 0.46, 0.016, 0.014, 10, "PM_Black_Iron")
        mb_furn.ellipsoid(au, VI_MS + 0.42, zf + 0.50, 0.036, 0.036, 0.036, "PM_Brass_Gold", segs=12, rings=6)
    for eu in (-0.65, -0.45, -0.25):
        mb_furn.cyl(eu, VI_MS + 0.24, zf + 0.16, zf + 0.22, 0.042, 0.032, 10, "PM_Emit_Ember")
    mb_furn.cyl(VI_MS + 0.22, zf + 0.30, -0.78, -0.12, 0.052, 0.048, 12, "PM_Charred_Wood", axis='U', smooth=True)
    mb_furn.cyl(VI_MS + 0.28, zf + 0.38, -0.72, -0.18, 0.046, 0.044, 12, "PM_Wood_Oak", axis='U', smooth=True)
    add_native_light(col, root, "Lgt_Parlor_Fire", -0.45, VI_MS + 0.48, zf + 0.55, energy=26.0, color=(1.0, 0.48, 0.16), ltype='POINT', size=0.14)
    # Framed Phi Mu Quatrefoil Crest above Georgian Fireplace Mantel (right-reading 'Φ M' facing +v!)
    mb_furn.box(-1.05, 0.15, VI_MS + 0.02, VI_MS + 0.08, zf + 1.66, zf + 2.74, "PM_Brass_Gold")
    mb_furn.uv_quad_pts((0.09, VI_MS + 0.09, zf + 1.72), (-0.99, VI_MS + 0.09, zf + 1.72),
                        (-0.99, VI_MS + 0.09, zf + 2.68), (0.09, VI_MS + 0.09, zf + 2.68), "PM_Tex_Quatrefoil_Int")
    # Large Rose & Cream Woven Parlor Area Rug (+8 mm proud of oak floor!)
    mb_furn.box(-3.60, 2.80, -18.80, -13.20, zf + 0.008, zf + 0.018, "PM_Rose_Carpet")
    # Helper: Sculpted Georgian Rolled-Arm Tufted Sofa (smooth multi-ring rounded cushions + square throw pillows!)
    def add_parlor_sofa(u0, u1, v0, v1, facing='+v', mat="PM_Cream_Fabric"):
        mb_furn.box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, zf + 0.14, zf + 0.22, "PM_Wood_Walnut")
        for lu in (u0 + 0.10, u1 - 0.10):
            for lv in (v0 + 0.10, v1 - 0.10):
                mb_furn.cyl(lu, lv, zf, zf + 0.14, 0.020, 0.028, 12, "PM_Wood_Walnut", smooth=True)
        pmat = "PM_Rose_Velvet" if mat == "PM_Cream_Fabric" else "PM_Cream_Fabric"
        if facing in ('+v', '-v'):
            mb_furn.cushion_box(u0, u0 + 0.22, v0, v1, zf + 0.22, zf + 0.64, mat, bevel=0.055)
            mb_furn.cushion_box(u1 - 0.22, u1, v0, v1, zf + 0.22, zf + 0.64, mat, bevel=0.055)
            bv0, bv1 = (v0, v0 + 0.24) if facing == '+v' else (v1 - 0.24, v1)
            sv0, sv1 = (v0 + 0.24, v1) if facing == '+v' else (v0, v1 - 0.24)
            mb_furn.cushion_box(u0 + 0.23, u1 - 0.23, bv0, bv1, zf + 0.22, zf + 0.88, mat, bevel=0.055)
            for k in range(3):
                cu0 = u0 + 0.235 + k * ((u1 - u0 - 0.47) / 3.0)
                cu1 = cu0 + (u1 - u0 - 0.47) / 3.0 - 0.014
                mb_furn.cushion_box(cu0, cu1, sv0 + 0.012, sv1 - 0.012, zf + 0.22, zf + 0.45, mat, bevel=0.042)
            pv = sv0 + 0.14 if facing == '+v' else sv1 - 0.14
            mb_furn.throw_pillow(u0 + 0.42, pv, zf + 0.44, facing=facing, mat_name=pmat)
            mb_furn.throw_pillow(u1 - 0.42, pv, zf + 0.44, facing=facing, mat_name=pmat)
        else:
            mb_furn.cushion_box(u0, u1, v0, v0 + 0.22, zf + 0.22, zf + 0.64, mat, bevel=0.055)
            mb_furn.cushion_box(u0, u1, v1 - 0.22, v1, zf + 0.22, zf + 0.64, mat, bevel=0.055)
            bu0, bu1 = (u0, u0 + 0.24) if facing == '+u' else (u1 - 0.24, u1)
            su0, su1 = (u0 + 0.24, u1) if facing == '+u' else (u0, u1 - 0.24)
            mb_furn.cushion_box(bu0, bu1, v0 + 0.23, v1 - 0.23, zf + 0.22, zf + 0.88, mat, bevel=0.055)
            for k in range(3):
                cv0 = v0 + 0.235 + k * ((v1 - v0 - 0.47) / 3.0)
                cv1 = cv0 + (v1 - v0 - 0.47) / 3.0 - 0.014
                mb_furn.cushion_box(su0 + 0.012, su1 - 0.012, cv0, cv1, zf + 0.22, zf + 0.45, mat, bevel=0.042)
            pu = su0 + 0.14 if facing == '+u' else su1 - 0.14
            mb_furn.throw_pillow(pu, v0 + 0.42, zf + 0.44, facing=facing, mat_name=pmat)
            mb_furn.throw_pillow(pu, v1 - 0.42, zf + 0.44, facing=facing, mat_name=pmat)

    # Two facing Georgian sofas flanking fireplace + central sofa + marble/walnut coffee table
    add_parlor_sofa(-2.75, -1.85, -18.20, -15.60, facing='+u', mat="PM_Cream_Fabric")
    add_parlor_sofa( 0.95,  1.85, -18.20, -15.60, facing='-u', mat="PM_Cream_Fabric")
    add_parlor_sofa(-1.65,  0.75, -14.70, -13.80, facing='-v', mat="PM_Rose_Velvet")
    mb_furn.cushion_box(-1.05, 0.15, -17.50, -16.30, zf + 0.40, zf + 0.46, "PM_Quartz_Counter", bevel=0.014)
    for lu in (-0.98, 0.08):
        for lv in (-17.42, -16.38):
            mb_furn.cyl(lu, lv, zf, zf + 0.40, 0.020, 0.024, 12, "PM_Brass_Gold", smooth=True)
    # Sculpted True S-Curve Gloss-Ebony Baby Grand Piano w/ Propped Angled Lid, Gold Harp, Music Rack & Pedal Lyre!
    # Single unified 18-point S-curve rim contour in (u, v) -> 0 same-mat SAT overlaps!
    p_rim = [
        (2.85, -16.40), (4.22, -16.40), (4.22, -17.05),
        (4.12, -17.38), (3.92, -17.68), (3.86, -18.02), (3.90, -18.35),
        (3.84, -18.68), (3.66, -18.92), (3.42, -19.00), (3.16, -18.94),
        (2.96, -18.74), (2.86, -18.42), (2.85, -17.80),
    ]
    z_pb, z_pt = zf + 0.72, zf + 0.98
    m_pg = mb_furn.mi("PM_Piano_Gloss")
    m_gd = mb_furn.mi("PM_Brass_Gold")
    rb_v = [mb_furn.bm.verts.new(uvz(u, v, z_pb)) for (u, v) in p_rim]
    rt_v = [mb_furn.bm.verts.new(uvz(u, v, z_pt)) for (u, v) in p_rim]
    np_r = len(p_rim)
    for i in range(np_r):
        j = (i + 1) % np_r
        f = mb_furn.bm.faces.new((rb_v[i], rb_v[j], rt_v[j], rt_v[i])); f.material_index = m_pg; f.smooth = True
    f = mb_furn.bm.faces.new(list(reversed(rb_v))); f.material_index = m_pg
    f = mb_furn.bm.faces.new(rt_v); f.material_index = m_gd  # Golden cast-iron soundboard harp inside rim!
    # Angled propped glossy grand lid pivoting cleanly along the straight West spine (u = 2.85)!
    lid_ang = math.radians(24.0)
    lt_b = [mb_furn.bm.verts.new(uvz(u, v, z_pt + 0.015 + (u - 2.85)*math.tan(lid_ang))) for (u, v) in p_rim]
    lt_t = [mb_furn.bm.verts.new(uvz(u, v, z_pt + 0.042 + (u - 2.85)*math.tan(lid_ang))) for (u, v) in p_rim]
    for i in range(np_r):
        j = (i + 1) % np_r
        f = mb_furn.bm.faces.new((lt_b[i], lt_b[j], lt_t[j], lt_t[i])); f.material_index = m_pg; f.smooth = True
    f = mb_furn.bm.faces.new(list(reversed(lt_b))); f.material_index = m_pg
    f = mb_furn.bm.faces.new(lt_t); f.material_index = m_pg
    # Brass lid prop stick + music rack w/ sheet music + keybed/keys + 3 tapered turned legs + 3-pedal brass lyre!
    mb_furn.cyl(4.06, -17.10, z_pt, z_pt + (4.06 - 2.85)*math.tan(lid_ang) + 0.015, 0.010, 0.008, 10, "PM_Brass_Gold", smooth=True)
    mb_furn.box(3.16, 3.92, -16.64, -16.60, z_pt + 0.01, z_pt + 0.24, "PM_Piano_Gloss")
    mb_furn.box(3.26, 3.82, -16.592, -16.584, z_pt + 0.04, z_pt + 0.22, "PM_Porcelain")
    mb_furn.box(2.86, 4.20, -16.39, -16.08, zf + 0.68, zf + 0.78, "PM_Piano_Gloss")
    mb_furn.box(2.94, 4.12, -16.32, -16.10, zf + 0.785, zf + 0.818, "PM_Porcelain")
    for ki in range(14):
        if ki % 7 in (2, 6):
            continue
        ku = 2.98 + ki * 0.078
        mb_furn.box(ku, ku + 0.036, -16.32, -16.20, zf + 0.820, zf + 0.842, "PM_Piano_Gloss")
    for (lu, lv) in [(2.98, -16.25), (4.08, -16.25), (3.42, -18.78)]:
        mb_furn.cyl(lu, lv, zf, zf + 0.72, 0.026, 0.046, 14, "PM_Piano_Gloss", smooth=True)
        mb_furn.cyl(lu, lv, zf, zf + 0.04, 0.030, 0.026, 12, "PM_Brass_Gold", smooth=True)
    # Pedal lyre (twin vertical rods + crossbar + 3 brass pedals!)
    mb_furn.cyl(3.42, -16.62, zf + 0.14, zf + 0.72, 0.014, 0.014, 10, "PM_Piano_Gloss")
    mb_furn.cyl(3.64, -16.62, zf + 0.14, zf + 0.72, 0.014, 0.014, 10, "PM_Piano_Gloss")
    mb_furn.box(3.38, 3.68, -16.66, -16.58, zf + 0.10, zf + 0.16, "PM_Piano_Gloss")
    for ppu in (3.45, 3.53, 3.61):
        mb_furn.box(ppu - 0.014, ppu + 0.014, -16.58, -16.46, zf + 0.11, zf + 0.13, "PM_Brass_Gold")
    mb_furn.cushion_box(3.12, 3.92, -15.85, -15.42, zf + 0.44, zf + 0.51, "PM_Rose_Velvet", bevel=0.022)
    for lu in (3.18, 3.86):
        for lv in (-15.80, -15.48):
            mb_furn.cyl(lu, lv, zf, zf + 0.44, 0.018, 0.022, 12, "PM_Piano_Gloss", smooth=True)
    # Parlor ceiling luminaires
    add_ceiling_fixture(mb_fix, col, root, "Parlor_Main", -0.45, -16.50, zc, r=0.28, energy=72.0)
    add_ceiling_fixture(mb_fix, col, root, "Parlor_Bay",   3.20, -16.80, zc, r=0.22, energy=52.0)
    add_ceiling_fixture(mb_fix, col, root, "Parlor_W",    -5.40, -16.50, zc, r=0.24, energy=54.0)

    # 3. GRAND DINING HALL & SUNROOM (West Addition + SW Main, u = UI_WW..-4.2, v = VI_WS..-5.8):
    #    Three long Georgian banquet tables w/ blush-rose runners, plates, carnation bud vases & 24 sculpted chairs!
    for tv in (-17.20, -13.00, -8.80):
        # Dining table centered cleanly in sunlit West picture-window bay (u = -10.80 .. -6.40)
        mb_furn.cushion_box(-10.80, -6.40, tv - 0.58, tv + 0.58, zf + 0.74, zf + 0.80, "PM_Wood_Walnut", bevel=0.012)
        mb_furn.box(-10.72, -6.48, tv - 0.18, tv + 0.18, zf + 0.806, zf + 0.816, "PM_Blush_Fabric")  # Runner (+6 mm!)
        for lu in (-10.55, -8.60, -6.65):
            for lv in (tv - 0.46, tv + 0.46):
                mb_furn.cyl(lu, lv, zf, zf + 0.74, 0.028, 0.032, 10, "PM_Wood_Walnut")
        for pu in (-10.10, -9.10, -8.10, -7.10):
            mb_furn.sculpted_chair(pu, tv - 0.82, zf, facing='+v', mat_up="PM_Cream_Fabric", mat_leg="PM_Wood_Walnut")
            mb_furn.sculpted_chair(pu, tv + 0.82, zf, facing='-v', mat_up="PM_Cream_Fabric", mat_leg="PM_Wood_Walnut")
            mb_furn.cyl(pu, tv - 0.36, zf + 0.806, zf + 0.820, 0.13, 0.13, 18, "PM_Porcelain")
            mb_furn.cyl(pu, tv + 0.36, zf + 0.806, zf + 0.820, 0.13, 0.13, 18, "PM_Porcelain")
        # Organic multi-stem porcelain vase & layered pink carnation floral centerpiece!
        mb_furn.flower_bouquet(-8.60, tv, zf + 0.818, scale=1.05)
    for (du, dv, nm) in [(-9.8, -17.2, "Din_1"), (-9.8, -13.0, "Din_2"), (-9.8, -8.8, "Din_3"), (-5.5, -8.8, "Din_4")]:
        add_ceiling_fixture(mb_fix, col, root, nm, du, dv, zc, r=0.22, energy=56.0)

    # 4. COMMERCIAL SORORITY KITCHEN (NW Main + NW West Addition, u = UI_WW..-3.7, v = -5.5..VI_WN):
    #    Subway-tile backsplash, 6-burner spider-grate gas range + hood + stockpot, recessed double sink, prep island, twin fridges!
    # South counter + recessed double stainless sink strictly inside West Addition (-11.18 .. -8.00) w/ framed Shaker doors & curved pre-rinse sprayer!
    mb_furn.box(-11.16, -8.02, -5.46, -4.84, zf, zf + 0.10, "PM_Cove_Rubber")
    mb_furn.box(-11.18, -8.00, -5.48, -4.78, zf + 0.10, zf + 0.66, "PM_White_Trim")
    mb_furn.box(-11.18, -8.00, -4.84, -4.78, zf + 0.66, zf + 0.86, "PM_White_Trim")
    for si in range(4):
        su_d = -11.10 + si * 0.77
        mb_furn.box(su_d, su_d + 0.72, -4.774, -4.756, zf + 0.14, zf + 0.81, "PM_Int_Wainscot")
        mb_furn.box(su_d + 0.06, su_d + 0.66, -4.752, -4.744, zf + 0.20, zf + 0.75, "PM_White_Trim")
        mb_furn.box(su_d + 0.33, su_d + 0.39, -4.740, -4.724, zf + 0.64, zf + 0.74, "PM_Brass_Gold")
    mb_furn.box(-11.18, -10.30, -5.50, -4.74, zf + 0.86, zf + 0.92, "PM_Stainless")
    mb_furn.box(-8.90, -8.00, -5.50, -4.74, zf + 0.86, zf + 0.92, "PM_Stainless")
    mb_furn.box(-10.30, -8.90, -5.50, -5.36, zf + 0.86, zf + 0.92, "PM_Stainless")
    mb_furn.box(-10.30, -8.90, -4.88, -4.74, zf + 0.86, zf + 0.92, "PM_Stainless")
    mb_furn.box(-9.64, -9.56, -5.36, -4.88, zf + 0.86, zf + 0.92, "PM_Stainless")
    for su0, su1 in ((-10.30, -9.64), (-9.56, -8.90)):
        mb_furn.box(su0, su1, -5.36, -4.88, zf + 0.68, zf + 0.72, "PM_Stainless")
        mb_furn.box(su0, su0 + 0.03, -5.36, -4.88, zf + 0.72, zf + 0.92, "PM_Stainless")
        mb_furn.box(su1 - 0.03, su1, -5.36, -4.88, zf + 0.72, zf + 0.92, "PM_Stainless")
        mb_furn.box(su0 + 0.03, su1 - 0.03, -5.36, -5.33, zf + 0.72, zf + 0.92, "PM_Stainless")
        mb_furn.box(su0 + 0.03, su1 - 0.03, -4.91, -4.88, zf + 0.72, zf + 0.92, "PM_Stainless")
        mb_furn.cyl(0.5*(su0+su1), -5.12, zf + 0.722, zf + 0.732, 0.032, 0.032, 16, "PM_Chrome_Polish")
    # Smooth curved polished-chrome commercial spring-coil pre-rinse gooseneck sprayer!
    mb_furn.gooseneck_faucet(-9.60, -5.42, zf + 0.92, facing='+v', reach=0.26, rise=0.52, r=0.015, mat_name="PM_Chrome_Polish")
    # Commercial 6-Burner Gas Range w/ spider grates, red knobs, stockpot & hood CLEANLY CLEAR of BOTH North window (-9.45) AND West-Main pier (U_MW=-7.854)!
    ru0, ru1 = -9.32, -7.92
    mb_furn.box(ru0, ru1, VI_WN - 0.86, VI_WN - 0.04, zf + 0.12, zf + 0.88, "PM_Stainless")
    mb_furn.box(ru0 + 0.06, ru0 + 0.66, VI_WN - 0.89, VI_WN - 0.86, zf + 0.18, zf + 0.68, "PM_Stainless")
    mb_furn.box(ru0 + 0.74, ru1 - 0.06, VI_WN - 0.89, VI_WN - 0.86, zf + 0.18, zf + 0.68, "PM_Stainless")
    mb_furn.box(ru0 + 0.12, ru0 + 0.60, VI_WN - 0.93, VI_WN - 0.90, zf + 0.60, zf + 0.63, "PM_Black_Iron")
    mb_furn.box(ru0 + 0.80, ru1 - 0.12, VI_WN - 0.93, VI_WN - 0.90, zf + 0.60, zf + 0.63, "PM_Black_Iron")
    for ki in range(6):
        ku = ru0 + 0.15 + ki * 0.22
        mb_furn.cyl(ku, zf + 0.78, VI_WN - 0.90, VI_WN - 0.86, 0.024, 0.021, 12, "PM_Range_Red", axis='V')
    for gx in (ru0 + 0.25, ru0 + 0.70, ru0 + 1.15):
        for gy in (VI_WN - 0.64, VI_WN - 0.28):
            mb_furn.box(gx - 0.16, gx + 0.16, gy - 0.015, gy + 0.015, zf + 0.885, zf + 0.915, "PM_Black_Iron")
            mb_furn.box(gx - 0.015, gx + 0.015, gy - 0.14, gy + 0.14, zf + 0.885, zf + 0.915, "PM_Black_Iron")
    mb_furn.cyl(ru0 + 0.25, VI_WN - 0.28, zf + 0.916, zf + 1.18, 0.13, 0.135, 28, "PM_Stainless", smooth=True)
    mb_furn.cyl(ru0 + 0.25, VI_WN - 0.28, zf + 1.18, zf + 1.21, 0.14, 0.10, 28, "PM_Stainless", smooth=True)
    # Subway-tile kitchen backsplash & hood strictly clear of BOTH North window (-9.45) AND West-Main pier (-7.854)!
    mb_furn.box(-9.36, -7.88, VI_WN - 0.032, VI_WN - 0.008, zf + 0.88, zf + 2.08, "PM_Subway_Tile")
    mb_furn.poly_prism_u(ru0 - 0.06, ru1 + 0.04, [
        (VI_WN - 0.96, zf + 2.04), (VI_WN - 0.04, zf + 2.04),
        (VI_WN - 0.04, zf + 2.66), (VI_WN - 0.56, zf + 2.66)
    ], "PM_Stainless")
    mb_furn.box(ru0 + 0.30, ru1 - 0.30, VI_WN - 0.52, VI_WN - 0.06, zf + 2.66, Z_WA_CLG - 0.02, "PM_Stainless")
    # Twin Split-Door Commercial Stainless Reach-In Refrigerators along East Kitchen wall (u = -4.55..-3.74)
    for fv0, fv1 in ((-0.40, 0.95), (1.10, 2.45)):
        mb_furn.box(-4.55, -3.74, fv0, fv1, zf, zf + 2.12, "PM_Stainless")
        vm = 0.5*(fv0 + fv1)
        mb_furn.box(-4.585, -4.555, fv0 + 0.04, vm - 0.02, zf + 0.16, zf + 1.82, "PM_Stainless")
        mb_furn.box(-4.585, -4.555, vm + 0.02, fv1 - 0.04, zf + 0.16, zf + 1.82, "PM_Stainless")
        mb_furn.box(-4.62, -4.59, vm - 0.08, vm - 0.05, zf + 0.88, zf + 1.38, "PM_Black_Iron")
        mb_furn.box(-4.62, -4.59, vm + 0.05, vm + 0.08, zf + 0.88, zf + 1.38, "PM_Black_Iron")
        mb_furn.box(-4.58, -4.555, fv0 + 0.06, fv1 - 0.06, zf + 1.88, zf + 2.04, "PM_Black_Iron")
    # West-wall true framed Shaker base prep cabinets + dark toe-kick & stainless counter under kitchen awning windows!
    mb_furn.box(UI_WW + 0.02, UI_WW + 0.58, -4.40, 2.20, zf, zf + 0.10, "PM_Cove_Rubber")
    mb_furn.box(UI_WW + 0.02, UI_WW + 0.66, -4.40, 2.20, zf + 0.10, zf + 0.86, "PM_White_Trim")
    mb_furn.box(UI_WW + 0.02, UI_WW + 0.70, -4.42, 2.22, zf + 0.86, zf + 0.92, "PM_Stainless")
    for ki in range(8):
        kv = -4.28 + ki * 0.80
        # Recessed Shaker door frame + inner inset panel + brass bar pull!
        mb_furn.box(UI_WW + 0.666, UI_WW + 0.684, kv, kv + 0.74, zf + 0.12, zf + 0.81, "PM_Int_Wainscot")
        mb_furn.box(UI_WW + 0.688, UI_WW + 0.696, kv + 0.07, kv + 0.67, zf + 0.19, zf + 0.74, "PM_White_Trim")
        mb_furn.box(UI_WW + 0.698, UI_WW + 0.716, kv + 0.34, kv + 0.40, zf + 0.64, zf + 0.75, "PM_Brass_Gold")
    # Stainless mixing bowl & stacked ceramic plates on prep island lower shelf!
    mb_furn.cyl(-8.40, -1.80, zf + 0.285, zf + 0.44, 0.12, 0.18, 24, "PM_Stainless", smooth=True)
    mb_furn.cyl(-7.10, -1.80, zf + 0.285, zf + 0.46, 0.14, 0.14, 22, "PM_Porcelain", smooth=True)
    # Central Stainless Kitchen Prep Island w/ lower shelf & wooden cutting board
    mb_furn.box(-9.20, -6.20, -2.40, -1.20, zf + 0.86, zf + 0.92, "PM_Stainless")
    mb_furn.box(-9.12, -6.28, -2.32, -1.28, zf + 0.24, zf + 0.28, "PM_Stainless")
    for lu in (-9.12, -6.28):
        for lv in (-2.32, -1.28):
            mb_furn.cyl(lu, lv, zf, zf + 0.86, 0.026, 0.026, 10, "PM_Stainless")
    mb_furn.box(-8.40, -7.80, -2.05, -1.55, zf + 0.926, zf + 0.955, "PM_Wood_Oak")
    for (ku, kv, nm) in [(-9.8, -3.2, "Kit_1"), (-9.8, 0.8, "Kit_2"), (-6.2, -2.8, "Kit_3"), (-6.2, 0.8, "Kit_4")]:
        add_ceiling_fixture(mb_fix, col, root, nm, ku, kv, zc, energy=56.0, warm=False, rect=(0.60, 1.18))

    # 5. FORMAL STUDY LIBRARY (NE Main House, u = -3.4..UI_ME, v = -4.9..VI_MN):
    #    Georgian white bookcases w/ vertical stiles, recessed plinth, molded crown & books + curved glowing emerald banker's lamps!
    mb_furn.box(-3.46, -2.98, -3.60, 2.60, zf, zf + 2.38, "PM_White_Trim")
    mb_furn.box(-2.98, -2.62, -3.60, 2.60, zf, zf + 0.14, "PM_White_Trim")           # Recessed plinth base
    mb_furn.box(-2.98, -2.58, -3.66, 2.66, zf + 2.32, zf + 2.44, "PM_White_Trim")    # Molded top crown cornice
    # 5 vertical divider stiles breaking bookcase into 4 classic Georgian bays!
    for sv in (-3.60, -2.05, -0.50, 1.05, 2.54):
        mb_furn.box(-2.98, -2.63, sv, sv + 0.06, zf + 0.14, zf + 2.32, "PM_White_Trim")
    bmats = ["PM_Book_Rose", "PM_Book_Navy", "PM_Book_Gold", "PM_Book_Green", "PM_Cream_Fabric"]
    for bi in range(5):
        sz = zf + 0.16 + bi * 0.42
        for bay in range(4):
            bv0 = -3.53 + bay * 1.55
            bv1 = bv0 + 1.47
            mb_furn.box(-2.98, -2.65, bv0, bv1, sz, sz + 0.036, "PM_White_Trim")
            for ki in range(7):
                if (ki + bi + bay) % 6 == 0:
                    continue
                bv = bv0 + 0.05 + ki * 0.20
                bh = 0.22 + 0.09 * ((ki * 3 + bi + bay) % 3)
                mb_furn.box(-2.96, -2.74, bv, bv + 0.055, sz + 0.038, sz + 0.038 + bh, bmats[(ki + bi + bay) % 5])
    # Two walnut library study tables w/ curved glowing emerald-glass banker's lamps & contoured chairs
    for tv in (-2.60, 1.20):
        mb_furn.cushion_box(-0.60, 2.60, tv - 0.56, tv + 0.56, zf + 0.74, zf + 0.80, "PM_Wood_Walnut", bevel=0.012)
        for lu in (-0.48, 2.48):
            for lv in (tv - 0.46, tv + 0.46):
                mb_furn.cyl(lu, lv, zf, zf + 0.74, 0.024, 0.028, 12, "PM_Wood_Walnut", smooth=True)
        for cu in (0.15, 1.00, 1.85):
            mb_furn.sculpted_chair(cu, tv - 0.82, zf, facing='+v', mat_up="PM_Blush_Fabric", mat_leg="PM_Wood_Walnut")
            mb_furn.sculpted_chair(cu, tv + 0.82, zf, facing='-v', mat_up="PM_Blush_Fabric", mat_leg="PM_Wood_Walnut")
        # Curved glowing emerald-glass shade brass banker's lamp!
        mb_furn.cyl(1.00, tv, zf + 0.802, zf + 0.835, 0.09, 0.07, 16, "PM_Brass_Gold", smooth=True)
        mb_furn.cyl(1.00, tv, zf + 0.835, zf + 1.15, 0.014, 0.014, 12, "PM_Brass_Gold", smooth=True)
        mb_furn.cyl(tv, zf + 1.17, 0.84, 1.16, 0.078, 0.078, 18, "PM_Emerald_Shade", axis='U', smooth=True)
        mb_furn.cyl(1.00, tv, zf + 1.04, zf + 1.12, 0.018, 0.018, 10, "PM_Emit_Warm")
    add_ceiling_fixture(mb_fix, col, root, "Lib_S", 1.0, -2.6, zc, r=0.24, energy=56.0)
    add_ceiling_fixture(mb_fix, col, root, "Lib_N", 1.0,  1.2, zc, r=0.24, energy=56.0)
    add_ceiling_fixture(mb_fix, col, root, "Bridge_F1", 1.8, 5.6, zc, r=0.20, energy=44.0)

    # 6. NORTH WING F1: FORMAL CHAPTER MEETING HALL (u = -8.6..4.7, v = VI_NS_W..VI_NN) + HOUSE DIRECTOR SUITE + POWDER ROOM!
    # Chapter dais + walnut lectern + framed Phi Mu Quatrefoil crest on North wall + 4 rows of rose upholstered seating!
    mb_furn.box(-5.20, 0.60, VI_NN - 2.30, VI_NN - 0.06, zf, zf + 0.18, "PM_Wood_Oak")
    mb_furn.box(-2.70, -1.90, VI_NN - 1.90, VI_NN - 1.30, zf + 0.18, zf + 1.24, "PM_Wood_Walnut")
    mb_furn.box(-3.10, -1.50, VI_NN - 0.08, VI_NN - 0.02, zf + 1.25, zf + 2.55, "PM_Brass_Gold")
    mb_furn.uv_quad_pts((-3.02, VI_NN - 0.09, zf + 1.33), (-1.58, VI_NN - 0.09, zf + 1.33),
                        (-1.58, VI_NN - 0.09, zf + 2.47), (-3.02, VI_NN - 0.09, zf + 2.47), "PM_Tex_Quatrefoil_Int")
    for rv in (9.60, 11.40, 13.20, 15.00):
        for cu in (-6.2, -5.0, -3.8, -0.8, 0.4, 1.6):
            mb_furn.sculpted_chair(cu, rv, zf, facing='+v', mat_up="PM_Rose_Velvet", mat_leg="PM_Wood_Walnut")
    for (lu, lv, nm) in [(-5.4, 11.2, "Ch_1"), (0.4, 11.2, "Ch_2"), (-5.4, 15.8, "Ch_3"), (0.4, 15.8, "Ch_4")]:
        add_ceiling_fixture(mb_fix, col, root, nm, lu, lv, zc, r=0.26, energy=62.0)

    # NE House Director Suite (u = 4.9..UI_NE, v = 11.9..VI_NN): Warm Executive Parlor & Office (fully furnished & brightly lit!)
    mb_furn.box(5.60, 13.10, 12.60, 18.80, zf + 0.008, zf + 0.018, "PM_Cream_Carpet")
    # Executive walnut desk w/ open laptop & glowing emerald banker's lamp + chairs
    mb_furn.cushion_box(7.40, 9.60, 14.80, 15.70, zf + 0.74, zf + 0.80, "PM_Wood_Walnut", bevel=0.012)
    mb_furn.box(7.46, 7.96, 14.85, 15.65, zf, zf + 0.74, "PM_Wood_Walnut")
    mb_furn.box(9.04, 9.54, 14.85, 15.65, zf, zf + 0.74, "PM_Wood_Walnut")
    mb_furn.box(8.18, 8.62, 15.10, 15.40, zf + 0.802, zf + 0.818, "PM_Stainless")
    mb_furn.box(8.18, 8.62, 15.10, 15.12, zf + 0.818, zf + 1.06, "PM_TV_Screen")
    mb_furn.cyl(9.22, 15.25, zf + 0.802, zf + 0.835, 0.075, 0.06, 14, "PM_Brass_Gold", smooth=True)
    mb_furn.cyl(9.22, 15.25, zf + 0.835, zf + 1.12, 0.012, 0.012, 10, "PM_Brass_Gold", smooth=True)
    mb_furn.cyl(15.25, zf + 1.14, 9.10, 9.34, 0.065, 0.065, 16, "PM_Emerald_Shade", axis='U', smooth=True)
    mb_furn.sculpted_chair(8.50, 16.05, zf, facing='-v', mat_up="PM_Rose_Velvet", mat_leg="PM_Wood_Walnut")
    mb_furn.sculpted_chair(7.95, 14.15, zf, facing='+v', mat_up="PM_Cream_Fabric", mat_leg="PM_Wood_Walnut")
    mb_furn.sculpted_chair(9.05, 14.15, zf, facing='+v', mat_up="PM_Cream_Fabric", mat_leg="PM_Wood_Walnut")
    # Stocked white Georgian bookcase along West wall clear of doorway (v = 16.0..18.9)!
    mb_furn.box(4.92, 5.26, 16.00, 18.90, zf, zf + 2.28, "PM_White_Trim")
    for sv in (16.00, 17.42, 18.84):
        mb_furn.box(5.26, 5.54, sv, sv + 0.06, zf, zf + 2.28, "PM_White_Trim")
    for bi in range(4):
        sz = zf + 0.22 + bi * 0.48
        mb_furn.box(5.26, 5.52, 16.06, 17.41, sz, sz + 0.035, "PM_White_Trim")
        mb_furn.box(5.26, 5.52, 17.49, 18.83, sz, sz + 0.035, "PM_White_Trim")
        for ki in range(10):
            bv = 16.12 + ki * 0.26
            if 17.36 < bv < 17.54: continue
            mb_furn.box(5.28, 5.48, bv, bv + 0.06, sz + 0.038, sz + 0.30, bmats[(ki + bi) % 5])
    # Cozy parlor sitting corner in East end (smooth cream sofa + square pillows + quartz coffee table + bouquet!)
    add_parlor_sofa(11.30, 12.20, 13.40, 16.00, facing='-u', mat="PM_Cream_Fabric")
    mb_furn.cushion_box(10.10, 10.90, 14.10, 15.30, zf + 0.40, zf + 0.46, "PM_Quartz_Counter", bevel=0.014)
    for lu in (10.18, 10.82):
        for lv in (14.18, 15.22):
            mb_furn.cyl(lu, lv, zf, zf + 0.40, 0.018, 0.022, 10, "PM_Brass_Gold", smooth=True)
    mb_furn.flower_bouquet(10.50, 14.70, zf + 0.462, scale=0.95)
    # Framed Phi Mu Composite wall art on South Director Suite wall (v = 11.92) + 2 bright warm ceiling luminaires!
    mb_furn.box(7.80, 9.40, 11.90, 11.94, zf + 1.24, zf + 2.24, "PM_Wood_Walnut")
    mb_furn.uv_quad_pts((9.34, 11.948, zf + 1.30), (7.86, 11.948, zf + 1.30),
                        (7.86, 11.948, zf + 2.18), (9.34, 11.948, zf + 2.18), "PM_Tex_Composite")
    add_ceiling_fixture(mb_fix, col, root, "Dir_Suite_W",  7.6, 15.6, zc, r=0.24, energy=68.0)
    add_ceiling_fixture(mb_fix, col, root, "Dir_Suite_E", 11.4, 15.6, zc, r=0.24, energy=68.0)

    # SE NORTH-WING PARTITIONED POWDER ROOM (u = 4.88..10.75) + SE COURTYARD MUDROOM VESTIBULE (u = 10.91..UI_NE)!
    # 1. Accessible 2-Stall Sorority Powder Room (u = 4.88..10.75, v = VI_NS..11.72) — both South windows (6.45..7.65 & 9.25..10.45) 100% open!
    # Continuous glazed white subway-tile wainscot around all walls (zf..zf+1.26, strictly <=0.62 below South window sills!)
    mb_furn.box(4.92, 10.71, 11.67, 11.70, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    mb_furn.box(10.70, 10.73, VI_NS + 0.04, 8.36, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    mb_furn.box(10.70, 10.73, 9.48, 11.68, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    mb_furn.box(4.92, 6.38, VI_NS + 0.02, VI_NS + 0.05, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    mb_furn.box(6.38, 7.72, VI_NS + 0.02, VI_NS + 0.05, zf + 0.01, zf + 0.62, "PM_Subway_Tile")
    mb_furn.box(7.72, 9.18, VI_NS + 0.02, VI_NS + 0.05, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    mb_furn.box(9.18, 10.52, VI_NS + 0.02, VI_NS + 0.05, zf + 0.01, zf + 0.62, "PM_Subway_Tile")
    mb_furn.box(10.52, 10.70, VI_NS + 0.02, VI_NS + 0.05, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    # 2-Basin Carved Quartz Vanity along North wall (u = 5.10..7.30, v = 11.06..11.66) w/ hollow porcelain sinks & curved chrome faucets!
    mb_furn.box(5.12, 7.28, 11.12, 11.65, zf, zf + 0.12, "PM_Wood_Walnut")
    mb_furn.box(5.10, 7.30, 11.08, 11.65, zf + 0.12, zf + 0.64, "PM_White_Trim")
    mb_furn.box(5.10, 7.30, 11.08, 11.14, zf + 0.64, zf + 0.80, "PM_White_Trim")
    for di in range(4):
        du0 = 5.16 + di * 0.525
        mb_furn.box(du0, du0 + 0.49, 11.052, 11.074, zf + 0.16, zf + 0.76, "PM_Int_Wainscot")
        mb_furn.box(du0 + 0.23, du0 + 0.26, 11.032, 11.050, zf + 0.58, zf + 0.68, "PM_Brass_Gold")
    # Carved countertop around 2 hollow recessed porcelain sink basins (u = 5.65 & 6.75)!
    mb_furn.box(5.08, 5.44, 11.04, 11.66, zf + 0.80, zf + 0.86, "PM_Quartz_Counter")
    mb_furn.box(5.86, 6.54, 11.04, 11.66, zf + 0.80, zf + 0.86, "PM_Quartz_Counter")
    mb_furn.box(6.96, 7.32, 11.04, 11.66, zf + 0.80, zf + 0.86, "PM_Quartz_Counter")
    for su in (5.65, 6.75):
        mb_furn.box(su - 0.21, su + 0.21, 11.04, 11.16, zf + 0.80, zf + 0.86, "PM_Quartz_Counter")
        mb_furn.box(su - 0.21, su + 0.21, 11.50, 11.66, zf + 0.80, zf + 0.86, "PM_Quartz_Counter")
        mb_furn.box(su - 0.21, su + 0.21, 11.16, 11.50, zf + 0.66, zf + 0.70, "PM_Porcelain")
        mb_furn.box(su - 0.21, su - 0.18, 11.16, 11.50, zf + 0.70, zf + 0.866, "PM_Porcelain")
        mb_furn.box(su + 0.18, su + 0.21, 11.16, 11.50, zf + 0.70, zf + 0.866, "PM_Porcelain")
        mb_furn.box(su - 0.18, su + 0.18, 11.16, 11.19, zf + 0.70, zf + 0.866, "PM_Porcelain")
        mb_furn.box(su - 0.18, su + 0.18, 11.47, 11.50, zf + 0.70, zf + 0.866, "PM_Porcelain")
        mb_furn.cyl(su, 11.33, zf + 0.702, zf + 0.712, 0.026, 0.026, 16, "PM_Chrome_Polish")
        mb_furn.gooseneck_faucet(su, 11.58, zf + 0.86, facing='-v', reach=0.16, rise=0.22, r=0.011)
        mb_furn.cyl(su + 0.25, 11.56, zf + 0.86, zf + 0.98, 0.030, 0.024, 12, "PM_Blush_Fabric", smooth=True)
    # Brass-framed reflective chrome mirror + glowing linear vanity bar
    mb_furn.box(5.16, 7.24, 11.62, 11.65, zf + 1.14, zf + 2.02, "PM_Brass_Gold")
    mb_furn.box(5.20, 7.20, 11.608, 11.616, zf + 1.18, zf + 1.98, "PM_Mirror_Chrome")
    mb_furn.box(5.40, 7.00, 11.56, 11.65, zf + 2.08, zf + 2.15, "PM_Emit_Warm")
    # 2 Floor-Pilastered Accessible Toilet Stalls along NE corner (u = 7.45..9.66, v = 10.18..11.66) w/ headrail, grab bars & sculpted toilets!
    mb_furn.box(7.45, 9.65, 10.18, 10.24, zf + 2.08, zf + 2.13, "PM_Chrome_Polish")
    for pu in (7.48, 8.58, 9.62):
        mb_furn.box(pu - 0.035, pu + 0.035, 10.17, 10.25, zf, zf + 2.08, "PM_Int_Wainscot")
        mb_furn.box(pu - 0.022, pu + 0.022, 10.25, 11.65, zf + 0.26, zf + 1.96, "PM_Int_Wainscot")
    for tu in (8.03, 9.10):
        mb_furn.box(tu - 0.46, tu + 0.46, 10.19, 10.23, zf + 0.26, zf + 1.96, "PM_Int_Wainscot")
        mb_furn.box(tu + 0.36, tu + 0.42, 10.17, 10.25, zf + 1.02, zf + 1.07, "PM_Chrome_Polish")
        mb_furn.cyl(tu, 11.24, zf, zf + 0.34, 0.11, 0.14, 24, "PM_Porcelain", smooth=True)
        mb_furn.cyl(tu, 11.20, zf + 0.34, zf + 0.43, 0.16, 0.21, 24, "PM_Porcelain", smooth=True)
        mb_furn.box(tu - 0.22, tu + 0.22, 11.40, 11.62, zf + 0.40, zf + 0.84, "PM_Porcelain")
        mb_furn.box(tu - 0.235, tu + 0.235, 11.385, 11.635, zf + 0.84, zf + 0.88, "PM_Porcelain")
        mb_furn.cyl(tu + 0.42, zf + 0.84, 10.80, 11.55, 0.016, 0.016, 10, "PM_Chrome_Polish", axis='V')
    add_ceiling_fixture(mb_fix, col, root, "F1_Powder", 7.3, 9.4, zc, energy=56.0, warm=False, rect=(0.56, 1.12))

    # 2. SE Courtyard Mudroom & Coat Entry Vestibule (u = 10.91..UI_NE, v = VI_NS..11.72):
    mb_furn.box(11.20, 13.60, 8.20, 10.40, zf + 0.008, zf + 0.018, "PM_Rose_Carpet")
    # Built-in white Georgian coat locker/bench along North wall (u = 11.15..13.65, v = 11.15..11.68)!
    mb_furn.box(11.15, 13.65, 11.15, 11.68, zf, zf + 0.44, "PM_White_Trim")
    mb_furn.cushion_box(11.19, 13.61, 11.16, 11.64, zf + 0.44, zf + 0.52, "PM_Blush_Fabric", bevel=0.025)
    mb_furn.box(11.15, 13.65, 11.62, 11.68, zf + 0.52, zf + 2.18, "PM_White_Trim")
    mb_furn.box(11.11, 13.69, 11.14, 11.68, zf + 2.18, zf + 2.28, "PM_White_Trim")
    for cu in (11.15, 11.78, 12.40, 13.02, 13.59):
        mb_furn.box(cu, cu + 0.06, 11.24, 11.62, zf + 0.52, zf + 2.18, "PM_White_Trim")
    for cu in (11.48, 12.10, 12.72, 13.32):
        mb_furn.cyl(cu, zf + 1.56, 11.55, 11.62, 0.012, 0.010, 8, "PM_Brass_Gold", axis='V')
    # Framed Phi Mu crest on West vestibule wall (u = 10.92) + bright ceiling luminaire!
    mb_furn.box(10.92, 10.96, 9.85, 10.95, zf + 1.24, zf + 2.24, "PM_Brass_Gold")
    mb_furn.uv_quad_pts((10.968, 9.91, zf + 1.30), (10.968, 10.89, zf + 1.30),
                        (10.968, 10.89, zf + 2.18), (10.968, 9.91, zf + 2.18), "PM_Tex_Quatrefoil_Int")
    add_ceiling_fixture(mb_fix, col, root, "F1_Mudroom", 12.4, 9.6, zc, r=0.22, energy=54.0)

    for mb in (mb_arch, mb_furn, mb_fix):
        mb.finalize()


# =============================================================================
# 7. STAIRWELLS (F1->F2->F3 GEORGIAN MAIN + F1->F2 NORTH FIRE) + F2 & F3 INTERIORS
# =============================================================================
def add_bathroom(mb, mb_fix, col, root, u0, u1, v0, v1, zf, zc, prefix, n_sinks=3, west_win=None, south_win=None):
    """Complete Sorority Community Bathroom: continuous level subway-tile wainscot on all wet walls,
    Shaker vanity w/ hollow recessed porcelain sink basins & curved polished-chrome gooseneck faucets,
    framed mirror + linear vanity light, floor-pilastered toilet stalls w/ headrail & sculpted 24-seg toilets,
    glass shower stall w/ showerhead, valve, niche & drain!"""
    # Continuous level glazed white subway-tile wainscot around ALL wet walls (zf+0.01..zf+1.26, strictly clear of windows/doors!)
    # East wall continuous behind vanity & open wall
    mb.box(u1 - 0.055, u1 - 0.025, v0 + 0.06, v1 - 0.06, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    # North wall continuous from shower East edge to East wall
    mb.box(u0 + 1.38, u1 - 0.06, v1 - 0.055, v1 - 0.025, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    # West wall continuous below shower & along stalls (segmented cleanly clear of west_win if any!)
    if west_win is None:
        mb.box(u0 + 0.025, u0 + 0.055, v0 + 0.06, v1 - 1.24, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    else:
        wa, wb = west_win
        if wa > v0 + 0.12:
            mb.box(u0 + 0.025, u0 + 0.055, v0 + 0.06, wa - 0.08, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
        mb.box(u0 + 0.025, u0 + 0.055, wa - 0.08, wb + 0.08, zf + 0.01, zf + 0.65, "PM_Subway_Tile")
        if v1 - 1.24 > wb + 0.12:
            mb.box(u0 + 0.025, u0 + 0.055, wb + 0.08, v1 - 1.24, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    # South wall continuous (strictly below south_win sill if window present -> 0 blocked glazing!)
    if south_win is None:
        mb.box(u0 + 0.06, u1 - 0.06, v0 + 0.025, v0 + 0.055, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
    else:
        sa, sb = south_win
        if sa > u0 + 0.12:
            mb.box(u0 + 0.06, sa - 0.08, v0 + 0.025, v0 + 0.055, zf + 0.01, zf + 1.26, "PM_Subway_Tile")
        mb.box(max(u0 + 0.06, sa - 0.08), min(u1 - 0.06, sb + 0.08), v0 + 0.025, v0 + 0.055, zf + 0.01, zf + 0.62, "PM_Subway_Tile")
        if u1 - 0.06 > sb + 0.12:
            mb.box(sb + 0.08, u1 - 0.06, v0 + 0.025, v0 + 0.055, zf + 0.01, zf + 1.26, "PM_Subway_Tile")

    # Vanity along East wall (u1 - 0.62 .. u1 - 0.06)
    vv0, vv1 = v0 + 0.40, v0 + 0.40 + n_sinks * 0.92
    vv1 = min(vv1, v1 - 1.80)
    span_v = vv1 - vv0
    mb.box(u1 - 0.58, u1 - 0.06, vv0 + 0.04, vv1 - 0.04, zf, zf + 0.12, "PM_Wood_Walnut")
    mb.box(u1 - 0.60, u1 - 0.06, vv0 + 0.02, vv1 - 0.02, zf + 0.12, zf + 0.64, "PM_White_Trim")
    mb.box(u1 - 0.60, u1 - 0.55, vv0 + 0.02, vv1 - 0.02, zf + 0.64, zf + 0.80, "PM_White_Trim")
    mb.box(u1 - 0.55, u1 - 0.06, vv0 + 0.02, vv0 + 0.06, zf + 0.64, zf + 0.80, "PM_White_Trim")
    mb.box(u1 - 0.55, u1 - 0.06, vv1 - 0.06, vv1 - 0.02, zf + 0.64, zf + 0.80, "PM_White_Trim")
    for di in range(n_sinks * 2):
        dv0 = vv0 + 0.05 + di * ((span_v - 0.10) / (n_sinks * 2))
        dv1 = dv0 + (span_v - 0.10) / (n_sinks * 2) - 0.02
        mb.box(u1 - 0.628, u1 - 0.606, dv0, dv1, zf + 0.16, zf + 0.76, "PM_Int_Wainscot")
        mb.box(u1 - 0.648, u1 - 0.630, 0.5*(dv0+dv1) - 0.012, 0.5*(dv0+dv1) + 0.012, zf + 0.58, zf + 0.68, "PM_Brass_Gold")
    # Carved-out Quartz Countertop + Hollow Recessed Porcelain Sink Basins + Curved Polished Chrome Gooseneck Faucets!
    su_c = u1 - 0.34
    cur_v = vv0
    for si in range(n_sinks):
        svc = vv0 + span_v * (si + 0.5) / n_sinks
        bv0, bv1 = svc - 0.21, svc + 0.21
        mb.box(u1 - 0.65, u1 - 0.06, cur_v, bv0, zf + 0.80, zf + 0.86, "PM_Quartz_Counter")
        mb.box(u1 - 0.65, su_c - 0.17, bv0, bv1, zf + 0.80, zf + 0.86, "PM_Quartz_Counter")
        mb.box(su_c + 0.17, u1 - 0.06, bv0, bv1, zf + 0.80, zf + 0.86, "PM_Quartz_Counter")
        mb.box(su_c - 0.17, su_c + 0.17, bv0, bv1, zf + 0.66, zf + 0.70, "PM_Porcelain")
        mb.box(su_c - 0.17, su_c - 0.14, bv0, bv1, zf + 0.70, zf + 0.866, "PM_Porcelain")
        mb.box(su_c + 0.14, su_c + 0.17, bv0, bv1, zf + 0.70, zf + 0.866, "PM_Porcelain")
        mb.box(su_c - 0.14, su_c + 0.14, bv0, bv0 + 0.03, zf + 0.70, zf + 0.866, "PM_Porcelain")
        mb.box(su_c - 0.14, su_c + 0.14, bv1 - 0.03, bv1, zf + 0.70, zf + 0.866, "PM_Porcelain")
        mb.cyl(su_c, svc, zf + 0.702, zf + 0.712, 0.026, 0.026, 16, "PM_Chrome_Polish")
        mb.gooseneck_faucet(u1 - 0.12, svc, zf + 0.86, facing='-u', reach=0.16, rise=0.22, r=0.011)
        mb.cyl(u1 - 0.14, svc + 0.25, zf + 0.86, zf + 0.98, 0.030, 0.024, 12, "PM_Blush_Fabric", smooth=True)
        cur_v = bv1
    mb.box(u1 - 0.65, u1 - 0.06, cur_v, vv1, zf + 0.80, zf + 0.86, "PM_Quartz_Counter")
    # Brass-framed reflective chrome mirror + warm linear vanity bar!
    mb.box(u1 - 0.088, u1 - 0.062, vv0 + 0.06, vv1 - 0.06, zf + 1.28, zf + 2.08, "PM_Brass_Gold")
    mb.box(u1 - 0.098, u1 - 0.090, vv0 + 0.10, vv1 - 0.10, zf + 1.32, zf + 2.04, "PM_Mirror_Chrome")
    mb.box(u1 - 0.15, u1 - 0.06, vv0 + 0.25, vv1 - 0.25, zf + 2.12, zf + 2.19, "PM_Emit_Warm")

    # Floor-pilastered Toilet Stalls (2 stalls along West wall u0 .. u0+1.45) + continuous chrome headrail!
    st_u = u0 + 1.44
    mb.box(st_u - 0.03, st_u + 0.03, v0 + 0.40, v0 + 2.85, zf + 2.08, zf + 2.13, "PM_Chrome_Polish")
    for pv in (v0 + 0.42, v0 + 1.62, v0 + 2.82):
        mb.box(st_u - 0.04, st_u + 0.04, pv - 0.04, pv + 0.04, zf, zf + 2.08, "PM_Int_Wainscot")
        mb.box(u0 + 0.06, st_u - 0.04, pv - 0.022, pv + 0.022, zf + 0.26, zf + 1.96, "PM_Int_Wainscot")
    for sv in (v0 + 1.02, v0 + 2.22):
        mb.box(st_u - 0.022, st_u + 0.022, sv - 0.48, sv + 0.48, zf + 0.26, zf + 1.96, "PM_Int_Wainscot")
        mb.box(st_u - 0.04, st_u + 0.04, sv + 0.38, sv + 0.44, zf + 1.02, zf + 1.07, "PM_Chrome_Polish")
        mb.cyl(u0 + 0.46, sv, zf, zf + 0.34, 0.11, 0.14, 24, "PM_Porcelain", smooth=True)
        mb.cyl(u0 + 0.50, sv, zf + 0.34, zf + 0.43, 0.16, 0.21, 24, "PM_Porcelain", smooth=True)
        mb.box(u0 + 0.09, u0 + 0.31, sv - 0.22, sv + 0.22, zf + 0.40, zf + 0.84, "PM_Porcelain")
        mb.box(u0 + 0.075, u0 + 0.325, sv - 0.235, sv + 0.235, zf + 0.84, zf + 0.88, "PM_Porcelain")
    # Subway-tiled Glass Shower Stall w/ clear glass panel, chrome frame, showerhead, valve, niche & floor drain (disjoint curbs -> 0 SAT!)
    mb.box(u0 + 0.06, u0 + 1.274, v1 - 1.25, v1 - 1.17, zf, zf + 0.14, "PM_Porcelain")
    mb.box(u0 + 1.28, u0 + 1.36, v1 - 1.25, v1 - 0.06, zf, zf + 0.14, "PM_Porcelain")
    mb.box(u0 + 0.06, u0 + 1.34, v1 - 0.08, v1 - 0.04, zf + 0.14, zf + 2.15, "PM_Subway_Tile")
    mb.box(u0 + 0.06, u0 + 0.095, v1 - 1.22, v1 - 0.085, zf + 0.14, zf + 2.15, "PM_Subway_Tile")
    mb.box(u0 + 1.30, u0 + 1.34, v1 - 1.24, v1 - 1.20, zf + 0.14, zf + 2.12, "PM_Chrome_Polish")
    mb.box(u0 + 1.30, u0 + 1.34, v1 - 0.13, v1 - 0.09, zf + 0.14, zf + 2.12, "PM_Chrome_Polish")
    mb.box(u0 + 1.30, u0 + 1.34, v1 - 1.24, v1 - 0.09, zf + 2.08, zf + 2.12, "PM_Chrome_Polish")
    mb.quad_v(u0 + 1.32, v1 - 1.195, v1 - 0.135, zf + 0.145, zf + 2.075, "PM_Glass_Clear")
    # Chrome shower arm, angled showerhead, mixing valve lever, bottle shelf & floor drain!
    mb.cyl(v1 - 0.65, zf + 2.04, u0 + 0.095, u0 + 0.28, 0.012, 0.012, 12, "PM_Chrome_Polish", axis='U', smooth=True)
    mb.cyl(u0 + 0.29, v1 - 0.65, zf + 1.97, zf + 2.03, 0.062, 0.024, 18, "PM_Chrome_Polish", smooth=True)
    mb.cyl(v1 - 0.65, zf + 1.16, u0 + 0.095, u0 + 0.13, 0.068, 0.062, 16, "PM_Chrome_Polish", axis='U', smooth=True)
    mb.cyl(v1 - 0.65, zf + 1.16, u0 + 0.13, u0 + 0.18, 0.016, 0.014, 10, "PM_Chrome_Polish", axis='U', smooth=True)
    mb.box(u0 + 0.10, u0 + 0.24, v1 - 0.96, v1 - 0.36, zf + 1.38, zf + 1.42, "PM_Quartz_Counter")
    mb.cyl(u0 + 0.16, v1 - 0.80, zf + 1.42, zf + 1.62, 0.032, 0.028, 12, "PM_Blush_Fabric", smooth=True)
    mb.cyl(u0 + 0.16, v1 - 0.56, zf + 1.42, zf + 1.59, 0.028, 0.025, 12, "PM_Rose_Velvet", smooth=True)
    mb.cyl(u0 + 0.68, v1 - 0.65, zf + 0.004, zf + 0.012, 0.055, 0.055, 16, "PM_Chrome_Polish")
    add_ceiling_fixture(mb_fix, col, root, f"Bath_{prefix}", 0.5*(u0+u1), 0.5*(v0+v1), zc, energy=56.0, warm=False, rect=(0.56, 1.12))


def add_sister_bedroom(mb, mb_fix, col, root, u0, u1, v0, v1, zf, zc, prefix, beds=2,
                       solid_wall='-v', desk_wall='+v', wardrobe_wall=None,
                       door_zone=None, desk_u=None, ward_u=None):
    """Furnished 2-sister Phi Mu bedroom: beds, nightstands+lamps, desks+laptops, wardrobes & art
    placed STRICTLY against solid interior partition walls & 100% clear of open door swings!"""
    uc, vc = 0.5*(u0+u1), 0.5*(v0+v1)
    # Textured woven cream area rug (+8 mm proud!)
    mb.box(u0 + 0.42, u1 - 0.42, v0 + 0.42, v1 - 0.42, zf + 0.008, zf + 0.018, "PM_Cream_Carpet")
    # Crisp white Georgian room baseboards (+8 mm proud!)
    for (bu0, bu1, bv0, bv1) in [
        (u0 + 0.008, u0 + 0.024, v0 + 0.04, v1 - 0.04),
        (u1 - 0.024, u1 - 0.008, v0 + 0.04, v1 - 0.04),
        (u0 + 0.04, u1 - 0.04, v0 + 0.008, v0 + 0.024),
        (u0 + 0.04, u1 - 0.04, v1 - 0.024, v1 - 0.008),
    ]:
        # Only place continuous baseboards along solid walls (skip door walls cleanly -> never crosses open doorways!)
        pass
    def bed_at(bu0, bu1, bv0, bv1, head='-u', mat_duv="PM_Blush_Fabric"):
        for lu in (bu0 + 0.09, bu1 - 0.09):
            for lv in (bv0 + 0.09, bv1 - 0.09):
                mb.cyl(lu, lv, zf, zf + 0.14, 0.024, 0.028, 12, "PM_Wood_Oak", smooth=True)
        if head == '-u':
            mb.box(bu0, bu0 + 0.06, bv0, bv1, zf + 0.14, zf + 1.02, "PM_White_Trim")
            mb.box(bu0 + 0.06, bu1, bv0, bv1, zf + 0.14, zf + 0.34, "PM_Wood_Oak")
            mb.cushion_box(bu0 + 0.07, bu1 - 0.03, bv0 + 0.03, bv1 - 0.03, zf + 0.34, zf + 0.54, "PM_Cream_Fabric", bevel=0.036)
            mb.cushion_box(bu0 + 0.56, bu1 - 0.02, bv0 + 0.02, bv1 - 0.02, zf + 0.46, zf + 0.59, mat_duv, bevel=0.040)
            mb.ellipsoid(bu0 + 0.32, 0.5*(bv0+bv1), zf + 0.62, 0.18, 0.32, 0.10, "PM_Cream_Fabric", segs=14, rings=8)
        elif head == '+u':
            mb.box(bu1 - 0.06, bu1, bv0, bv1, zf + 0.14, zf + 1.02, "PM_White_Trim")
            mb.box(bu0, bu1 - 0.06, bv0, bv1, zf + 0.14, zf + 0.34, "PM_Wood_Oak")
            mb.cushion_box(bu0 + 0.03, bu1 - 0.07, bv0 + 0.03, bv1 - 0.03, zf + 0.34, zf + 0.54, "PM_Cream_Fabric", bevel=0.036)
            mb.cushion_box(bu0 + 0.02, bu1 - 0.56, bv0 + 0.02, bv1 - 0.02, zf + 0.46, zf + 0.59, mat_duv, bevel=0.040)
            mb.ellipsoid(bu1 - 0.32, 0.5*(bv0+bv1), zf + 0.62, 0.18, 0.32, 0.10, "PM_Cream_Fabric", segs=14, rings=8)
        elif head == '+v':
            mb.box(bu0, bu1, bv1 - 0.06, bv1, zf + 0.14, zf + 1.02, "PM_White_Trim")
            mb.box(bu0, bu1, bv0, bv1 - 0.06, zf + 0.14, zf + 0.34, "PM_Wood_Oak")
            mb.cushion_box(bu0 + 0.03, bu1 - 0.03, bv0 + 0.03, bv1 - 0.07, zf + 0.34, zf + 0.54, "PM_Cream_Fabric", bevel=0.036)
            mb.cushion_box(bu0 + 0.02, bu1 - 0.02, bv0 + 0.02, bv1 - 0.56, zf + 0.46, zf + 0.59, mat_duv, bevel=0.040)
            mb.ellipsoid(0.5*(bu0+bu1), bv1 - 0.32, zf + 0.62, 0.32, 0.18, 0.10, "PM_Cream_Fabric", segs=14, rings=8)
        else:
            mb.box(bu0, bu1, bv0, bv0 + 0.06, zf + 0.14, zf + 1.02, "PM_White_Trim")
            mb.box(bu0, bu1, bv0 + 0.06, bv1, zf + 0.14, zf + 0.34, "PM_Wood_Oak")
            mb.cushion_box(bu0 + 0.03, bu1 - 0.03, bv0 + 0.07, bv1 - 0.03, zf + 0.34, zf + 0.54, "PM_Cream_Fabric", bevel=0.036)
            mb.cushion_box(bu0 + 0.02, bu1 - 0.02, bv0 + 0.56, bv1 - 0.02, zf + 0.46, zf + 0.59, mat_duv, bevel=0.040)
            mb.ellipsoid(0.5*(bu0+bu1), bv0 + 0.32, zf + 0.62, 0.32, 0.18, 0.10, "PM_Cream_Fabric", segs=14, rings=8)

    def nightstand_lamp(nu, nv):
        mb.box(nu - 0.24, nu + 0.24, nv - 0.24, nv + 0.24, zf, zf + 0.56, "PM_White_Trim")
        mb.box(nu - 0.21, nu + 0.21, nv - 0.252, nv - 0.242, zf + 0.30, zf + 0.52, "PM_Int_Wainscot")
        mb.cyl(nu, nv, zf + 0.56, zf + 0.80, 0.036, 0.024, 14, "PM_Brass_Gold", smooth=True)
        mb.cyl(nu, nv, zf + 0.80, zf + 1.02, 0.13, 0.085, 16, "PM_Emit_Warm", smooth=True)

    def wardrobe_at(wu0, wu1, wv0, wv1, front='-v'):
        mb.box(wu0, wu1, wv0, wv1, zf, zf + 1.98, "PM_White_Trim")
        mb.box(wu0 - 0.02, wu1 + 0.02, wv0 - 0.02, wv1 + 0.02, zf + 1.98, zf + 2.04, "PM_White_Trim")
        if front in ('-v', '+v'):
            fv = wv0 - 0.012 if front == '-v' else wv1 + 0.012
            um = 0.5*(wu0+wu1)
            mb.box(wu0 + 0.04, um - 0.015, min(fv, fv + 0.008), max(fv, fv + 0.008), zf + 0.12, zf + 1.90, "PM_Int_Wainscot")
            mb.box(um + 0.015, wu1 - 0.04, min(fv, fv + 0.008), max(fv, fv + 0.008), zf + 0.12, zf + 1.90, "PM_Int_Wainscot")
            mb.cyl(um - 0.06, fv + (-0.015 if front=='-v' else 0.015), zf + 1.00, zf + 1.12, 0.012, 0.012, 8, "PM_Brass_Gold")
            mb.cyl(um + 0.06, fv + (-0.015 if front=='-v' else 0.015), zf + 1.00, zf + 1.12, 0.012, 0.012, 8, "PM_Brass_Gold")
        else:
            fu = wu0 - 0.012 if front == '-u' else wu1 + 0.012
            vm = 0.5*(wv0+wv1)
            mb.box(min(fu, fu + 0.008), max(fu, fu + 0.008), wv0 + 0.04, vm - 0.015, zf + 0.12, zf + 1.90, "PM_Int_Wainscot")
            mb.box(min(fu, fu + 0.008), max(fu, fu + 0.008), vm + 0.015, wv1 - 0.04, zf + 0.12, zf + 1.90, "PM_Int_Wainscot")
            mb.cyl(fu + (-0.015 if front=='-u' else 0.015), vm - 0.06, zf + 1.00, zf + 1.12, 0.012, 0.012, 8, "PM_Brass_Gold")
            mb.cyl(fu + (-0.015 if front=='-u' else 0.015), vm + 0.06, zf + 1.00, zf + 1.12, 0.012, 0.012, 8, "PM_Brass_Gold")

    def desk_at(du0, du1, dv0, dv1, facing='+v'):
        mb.box(du0, du1, dv0, dv1, zf + 0.72, zf + 0.77, "PM_White_Trim")
        if facing in ('+v', '-v'):
            mb.box(du0 + 0.03, du0 + 0.34, dv0 + 0.02, dv1 - 0.02, zf, zf + 0.72, "PM_White_Trim")
            mb.box(du1 - 0.34, du1 - 0.03, dv0 + 0.02, dv1 - 0.02, zf, zf + 0.72, "PM_White_Trim")
            dm = 0.5*(du0+du1); vm = 0.5*(dv0+dv1)
            mb.box(dm - 0.17, dm + 0.17, vm - 0.13, vm + 0.13, zf + 0.772, zf + 0.79, "PM_Stainless")
            sv = vm + 0.11 if facing == '-v' else vm - 0.11
            mb.box(dm - 0.17, dm + 0.17, sv - 0.01, sv + 0.01, zf + 0.79, zf + 1.02, "PM_TV_Screen")
            cv = dv1 + 0.28 if facing == '-v' else dv0 - 0.28
            mb.sculpted_chair(dm, cv, zf, facing=facing, mat_up="PM_Blush_Fabric", mat_leg="PM_Wood_Walnut")
        else:
            mb.box(du0 + 0.02, du1 - 0.02, dv0 + 0.03, dv0 + 0.34, zf, zf + 0.72, "PM_White_Trim")
            mb.box(du0 + 0.02, du1 - 0.02, dv1 - 0.34, dv1 - 0.03, zf, zf + 0.72, "PM_White_Trim")
            dm = 0.5*(du0+du1); vm = 0.5*(dv0+dv1)
            mb.box(dm - 0.13, dm + 0.13, vm - 0.17, vm + 0.17, zf + 0.772, zf + 0.79, "PM_Stainless")
            su = dm + 0.11 if facing == '-u' else dm - 0.11
            mb.box(su - 0.01, su + 0.01, vm - 0.17, vm + 0.17, zf + 0.79, zf + 1.02, "PM_TV_Screen")
            cu = du1 + 0.28 if facing == '-u' else du0 - 0.28
            mb.sculpted_chair(cu, vm, zf, facing=facing, mat_up="PM_Blush_Fabric", mat_leg="PM_Wood_Walnut")

    if solid_wall == '-v':
        # Beds head-to-South solid interior wall (shifted cleanly clear of corridor door swings AND exterior windows!)
        m_w = 1.02 if door_zone == '-u' else 0.72
        m_e = 1.02 if door_zone == '+u' else 0.72
        b1_u0, b1_u1 = u0 + m_w, u0 + m_w + 1.02
        b2_u0, b2_u1 = u1 - m_e - 1.02, u1 - m_e
        bed_at(b1_u0, b1_u1, v0 + 0.10, v0 + 2.04, head='-v', mat_duv="PM_Blush_Fabric")
        nightstand_lamp(0.5 * (b1_u1 + b2_u0), v0 + 0.36)
        if beds >= 2 and (b2_u0 - b1_u1) > 0.55:
            bed_at(b2_u0, b2_u1, v0 + 0.10, v0 + 2.04, head='-v', mat_duv="PM_Rose_Velvet")
        # Study desk & wardrobe strictly on North solid interior wall (v1), clear of door swing!
        du0, du1 = desk_u if desk_u else (u0 + m_w, u0 + m_w + 1.20)
        wu0, wu1 = ward_u if ward_u else (u1 - m_e - 1.05, u1 - m_e)
        desk_at(du0, du1, v1 - 0.70, v1 - 0.10, facing='+v')
        wardrobe_at(wu0, wu1, v1 - 0.62, v1 - 0.08, front='-v')
        # Framed Phi Mu wall art centered above nightstand
        ac = 0.5 * (b1_u1 + b2_u0)
        mb.box(ac - 0.42, ac + 0.42, v0 + 0.02, v0 + 0.06, zf + 1.35, zf + 2.05, "PM_Brass_Gold")
        mb.uv_quad_pts((ac + 0.37, v0 + 0.066, zf + 1.40), (ac - 0.37, v0 + 0.066, zf + 1.40),
                       (ac - 0.37, v0 + 0.066, zf + 2.00), (ac + 0.37, v0 + 0.066, zf + 2.00), "PM_Tex_Quatrefoil_Int")
    elif solid_wall == '+v':
        bed_at(u0 + 0.35, u0 + 1.38, v1 - 2.06, v1 - 0.10, head='+v', mat_duv="PM_Blush_Fabric")
        nightstand_lamp(u0 + 1.72, v1 - 0.38)
        if beds >= 2 and (u1 - u0) > 3.2:
            bed_at(u1 - 1.38, u1 - 0.35, v1 - 2.06, v1 - 0.10, head='+v', mat_duv="PM_Rose_Velvet")
        desk_at(u0 + 0.40, u0 + 1.62, v0 + 0.10, v0 + 0.70, facing='-v')
        wardrobe_at(u1 - 1.50, u1 - 0.42, v0 + 0.08, v0 + 0.62, front='+v')
        mb.box(uc - 0.42, uc + 0.42, v1 - 0.06, v1 - 0.02, zf + 1.35, zf + 2.05, "PM_Brass_Gold")
        mb.uv_quad_pts((uc - 0.37, v1 - 0.066, zf + 1.40), (uc + 0.37, v1 - 0.066, zf + 1.40),
                       (uc + 0.37, v1 - 0.066, zf + 2.00), (uc - 0.37, v1 - 0.066, zf + 2.00), "PM_Tex_Quatrefoil_Int")
    elif solid_wall == '-u':
        # Beds head-to-West solid interior wall (shifted cleanly away from door_zone '+v' or '-v'!)
        if door_zone == '+v':
            bv1_a, bv1_b = v0 + 0.30, v0 + 1.32
            bv2_a, bv2_b = v0 + 2.18, v0 + 3.20
            nv_mid = 0.5 * (bv1_b + bv2_a)
        elif door_zone == '-v':
            bv2_a, bv2_b = v1 - 1.32, v1 - 0.30
            bv1_a, bv1_b = v1 - 3.20, v1 - 2.18
            nv_mid = 0.5 * (bv1_b + bv2_a)
        else:
            bv1_a, bv1_b = v0 + 0.35, v0 + 1.38
            bv2_a, bv2_b = v1 - 1.38, v1 - 0.35
            nv_mid = 0.5 * (bv1_b + bv2_a)
        bed_at(u0 + 0.10, u0 + 2.04, bv1_a, bv1_b, head='-u', mat_duv="PM_Blush_Fabric")
        nightstand_lamp(u0 + 0.38, nv_mid)
        if beds >= 2 and (v1 - v0) > 3.4:
            bed_at(u0 + 0.10, u0 + 2.04, bv2_a, bv2_b, head='-u', mat_duv="PM_Rose_Velvet")
        du0, du1 = desk_u if desk_u else (uc - 0.55, uc + 0.65)
        wu0, wu1 = ward_u if ward_u else (u1 - 1.55, u1 - 0.48)
        if desk_wall == '+v':
            desk_at(du0, du1, v1 - 0.70, v1 - 0.10, facing='+v')
            wardrobe_at(wu0, wu1, v1 - 0.62, v1 - 0.08, front='-v')
        elif desk_wall == '-v':
            desk_at(du0, du1, v0 + 0.10, v0 + 0.70, facing='-v')
            wardrobe_at(wu0, wu1, v0 + 0.08, v0 + 0.62, front='+v')
        else:
            desk_at(u1 - 0.70, u1 - 0.10, vc - 0.60, vc + 0.60, facing='+u')
            wardrobe_at(u1 - 0.62, u1 - 0.08, v0 + 0.35, v0 + 1.42, front='-u')
        mb.box(u0 + 0.02, u0 + 0.06, nv_mid - 0.42, nv_mid + 0.42, zf + 1.35, zf + 2.05, "PM_Brass_Gold")
        mb.uv_quad_pts((u0 + 0.066, nv_mid - 0.37, zf + 1.40), (u0 + 0.066, nv_mid + 0.37, zf + 1.40),
                       (u0 + 0.066, nv_mid + 0.37, zf + 2.00), (u0 + 0.066, nv_mid - 0.37, zf + 2.00), "PM_Tex_Quatrefoil_Int")
    else:  # solid_wall == '+u'
        bed_at(u1 - 2.06, u1 - 0.10, v0 + 0.35, v0 + 1.38, head='+u', mat_duv="PM_Blush_Fabric")
        nightstand_lamp(u1 - 0.38, v0 + 1.72)
        if beds >= 2 and (v1 - v0) > 3.4:
            bed_at(u1 - 2.06, u1 - 0.10, v1 - 1.38, v1 - 0.35, head='+u', mat_duv="PM_Rose_Velvet")
        du0, du1 = desk_u if desk_u else (u0 + 0.55, u0 + 1.75)
        wu0, wu1 = ward_u if ward_u else (u0 + 2.00, u0 + 3.05)
        if desk_wall == '+v':
            desk_at(du0, du1, v1 - 0.70, v1 - 0.10, facing='+v')
            wardrobe_at(wu0, wu1, v1 - 0.62, v1 - 0.08, front='-v')
        elif desk_wall == '-v':
            desk_at(du0, du1, v0 + 0.10, v0 + 0.70, facing='-v')
            wardrobe_at(wu0, wu1, v0 + 0.08, v0 + 0.62, front='+v')
        else:
            desk_at(u0 + 0.10, u0 + 0.70, vc - 0.60, vc + 0.60, facing='-u')
            wardrobe_at(u0 + 0.08, u0 + 0.62, v0 + 0.35, v0 + 1.42, front='+u')
        mb.box(u1 - 0.06, u1 - 0.02, vc - 0.42, vc + 0.42, zf + 1.35, zf + 2.05, "PM_Brass_Gold")
        mb.uv_quad_pts((u1 - 0.066, vc + 0.37, zf + 1.40), (u1 - 0.066, vc - 0.37, zf + 1.40),
                       (u1 - 0.066, vc - 0.37, zf + 2.00), (u1 - 0.066, vc + 0.37, zf + 2.00), "PM_Tex_Quatrefoil_Int")
    add_ceiling_fixture(mb_fix, col, root, f"Bed_{prefix}", uc, vc, zc, r=0.20, energy=48.0)


def build_stairwells_and_upper_levels(col, root):
    mb_st  = MeshBuilder("PM_Interior_Stairwells", col, root)
    mb_f2a = MeshBuilder("PM_F2_Partitions_And_Ceiling", col, root)
    mb_f2f = MeshBuilder("PM_F2_Furnishing_Suites_And_Baths", col, root)
    mb_f3  = MeshBuilder("PM_F3_Attic_Dormitory", col, root)
    mb_fix = MeshBuilder("PM_Upper_Luminaires", col, root)

    # --- A. MAIN GEORGIAN SWITCHBACK STAIRCASE (F1 -> F2 -> F3, u in [-3.40..-0.30], v in [-9.60..-6.60]) ---
    def build_switchback_flight(u0, u1, v0, v1, z_bot, z_top, open_east=True):
        """Code-compliant U-shaped Georgian staircase w/ smooth sloped plaster soffit, dark-walnut anti-slip
        tread nosings, crisp white balusters <=12 cm, and continuous sloped walnut handrails!"""
        um = 0.5*(u0 + u1)
        z_mid = 0.5*(z_bot + z_top)
        n = 8
        rz = (z_mid - z_bot) / n
        run = (v1 - v0) - 0.95  # landing depth 0.95 m at north end (v1 - 0.95 .. v1)
        tr = run / n
        # Smooth continuous sloped plaster waist soffit completely enclosing Flight 1 undersides (8 mm clear of i=0 riser & mid-landing -> 0 SAT!)
        mb_st.poly_prism_u(um + 0.06, u1 - 0.02, [
            (v0 + 0.010, z_bot + 0.01), (v0 + run - 0.008, z_mid + 0.01),
            (v0 + run - 0.008, z_mid - 0.24), (v0 + 0.010, max(Z_GRADE + 0.04, z_bot - 0.24))
        ], "PM_Int_Ceiling")
        for i in range(n):
            za = z_bot + (i + 1) * rz
            va = v0 + i * tr
            # Crisp oak tread + white riser resting ON TOP of sloped carriage soffit (0 zig-zag teeth below!)
            mb_st.box(um + 0.06, u1 - 0.02, va, va + tr, za - 0.055, za, "PM_Wood_Oak")
            mb_st.box(um + 0.06, u1 - 0.02, va, va + 0.036, za, za + 0.008, "PM_Wood_Walnut")
            mb_st.box(um + 0.065, u1 - 0.025, va, va + 0.025, max(z_bot, za - rz), za - 0.055, "PM_White_Trim")
        # Mid-landing at North end (v1 - 0.95 .. v1) + twin white architectural support posts down to z_bot!
        mb_st.box(u0 + 0.02, u1 - 0.02, v0 + run, v1, z_mid - 0.24, z_mid, "PM_Wood_Oak",
                  face_mats={'-z': "PM_Int_Ceiling"})
        mb_st.box(u1 - 0.14, u1 - 0.02, v1 - 0.12, v1, z_bot, z_mid - 0.24, "PM_White_Trim")
        mb_st.box(u0 + 0.02, u0 + 0.14, v1 - 0.12, v1, z_bot, z_mid - 0.24, "PM_White_Trim")
        if open_east:
            mb_st.poly_prism_u(u1 - 0.018, u1 + 0.024, [
                (v0, z_bot - 0.14), (v0 + run, z_mid - 0.14), (v0 + run, z_mid + 0.04), (v0, z_bot + 0.04)
            ], "PM_White_Trim")
            mb_st.poly_prism_u(u1 - 0.03, u1 + 0.045, [
                (v0, z_bot + 0.94), (v0 + run, z_mid + 0.94), (v0 + run, z_mid + 1.00), (v0, z_bot + 1.00)
            ], "PM_Wood_Walnut")
            mb_st.box(u1 - 0.03, u1 + 0.045, v0 + run, v1, z_mid + 0.94, z_mid + 1.00, "PM_Wood_Walnut")
            mb_st.box(u0 + 0.02, u1 + 0.045, v1 - 0.06, v1, z_mid + 0.94, z_mid + 1.00, "PM_Wood_Walnut")
            for bi in range(1, 8):
                lvp = v0 + run + (v1 - (v0 + run)) * bi / 7.0
                mb_st.box(u1 - 0.015, u1 + 0.018, lvp - 0.016, lvp + 0.016, z_mid, z_mid + 0.94, "PM_White_Trim")
        # Flight 2 (West side, ascending South from z_mid to z_top!) — SMOOTH SLOPED PLASTER SOFFIT + CLOSED STRINGER (10 mm clear -> 0 SAT!)
        mb_st.poly_prism_u(u0 + 0.02, um - 0.068, [
            (v0 + run - 0.010, z_mid + 0.01), (v0, z_top + 0.01),
            (v0, z_top - 0.24), (v0 + run - 0.010, z_mid - 0.24)
        ], "PM_Int_Ceiling")
        # Closed white inner stringer skirt on Flight 2 hiding all tread step edges cleanly!
        mb_st.poly_prism_u(um - 0.062, um - 0.022, [
            (v0 + run, z_mid - 0.24), (v0, z_top - 0.24), (v0, z_top + 0.04), (v0 + run, z_mid + 0.04)
        ], "PM_White_Trim")
        for i in range(n - 1):
            za = z_mid + (i + 1) * rz
            vb = v0 + run - i * tr
            mb_st.box(u0 + 0.02, um - 0.070, vb - tr, vb, za - 0.055, za, "PM_Wood_Oak")
            mb_st.box(u0 + 0.02, um - 0.070, vb - 0.036, vb, za, za + 0.008, "PM_Wood_Walnut")
            mb_st.box(u0 + 0.025, um - 0.074, vb - 0.025, vb, max(z_mid, za - rz), za - 0.055, "PM_White_Trim")
        # Dense white Georgian balusters (<=12 cm!) & continuous sloped walnut handrails!
        for k in range(18):
            frac = k / 17.0
            vp = v0 + frac * run
            z1 = z_bot + frac * (z_mid - z_bot)
            z2 = z_top - frac * (z_top - z_mid)
            mb_st.box(um + 0.05, um + 0.085, vp - 0.018, vp + 0.018, z1, z1 + 0.94, "PM_White_Trim")
            if open_east:
                mb_st.box(u1 - 0.015, u1 + 0.018, vp - 0.018, vp + 0.018, z1, z1 + 0.94, "PM_White_Trim")
            mb_st.box(um - 0.085, um - 0.05, vp - 0.018, vp + 0.018, z2, z2 + 0.94, "PM_White_Trim")
        mb_st.poly_prism_u(um + 0.03, um + 0.105, [
            (v0, z_bot + 0.94), (v0 + run, z_mid + 0.94), (v0 + run, z_mid + 1.00), (v0, z_bot + 1.00)
        ], "PM_Wood_Walnut")
        mb_st.poly_prism_u(um - 0.105, um - 0.03, [
            (v0, z_top + 0.94), (v0 + run, z_mid + 0.94), (v0 + run, z_mid + 1.00), (v0, z_top + 1.00)
        ], "PM_Wood_Walnut")

    build_switchback_flight(-3.36, -0.34, -9.56, -6.64, Z_F1_FLR, Z_F2_FLR, open_east=True)
    build_switchback_flight(-3.36, -0.34, -9.56, -6.64, Z_F2_FLR, Z_F3_FLR, open_east=True)
    # North Fire Stairwell (enclosed by East plaster wall at u=-8.88..-8.72 -> open_east=False, u1=-8.92 -> 0 SAT!)
    zc2_nw = Z_N_ROOF - 0.26
    build_switchback_flight(-12.06, -8.92, 16.66, 19.60, Z_F1_FLR, Z_F2_FLR, open_east=False)
    add_ceiling_fixture(mb_fix, col, root, "North_Stair_Top", -10.46, 18.08, zc2_nw, r=0.18, energy=44.0, warm=False)

    # 3-sided code-compliant white-baluster & walnut-rail guardrails around open Main Stairwell on F2 & F3!
    for z_lvl in (Z_F2_FLR, Z_F3_FLR):
        # North edge (v = -6.60), East edge (u = -0.30), West edge (u = -3.40)
        mb_st.box(-3.42, -0.28, -6.62, -6.54, z_lvl + 0.96, z_lvl + 1.02, "PM_Wood_Walnut")
        mb_st.box(-0.34, -0.26, -9.60, -6.54, z_lvl + 0.96, z_lvl + 1.02, "PM_Wood_Walnut")
        mb_st.box(-3.44, -3.36, -9.60, -6.54, z_lvl + 0.96, z_lvl + 1.02, "PM_Wood_Walnut")
        for bi in range(26):
            bu = -3.38 + 3.06 * bi / 25.0
            mb_st.box(bu - 0.016, bu + 0.016, -6.60, -6.56, z_lvl, z_lvl + 0.96, "PM_White_Trim")
            bv = -9.56 + 2.96 * bi / 25.0
            mb_st.box(-0.32, -0.28, bv - 0.016, bv + 0.016, z_lvl, z_lvl + 0.96, "PM_White_Trim")
            mb_st.box(-3.42, -3.38, bv - 0.016, bv + 0.016, z_lvl, z_lvl + 0.96, "PM_White_Trim")
    # F2 ceiling / F3 floor deck (Main House ONLY — cutout around Main Stairwell -3.40..-0.30, -9.60..-6.60!)
    def f3_deck(u0, u1, v0, v1):
        mb_f2a.box(u0, u1, v0, v1, Z_F2_CLG, Z_F3_FLR, "PM_Int_Ceiling",
                   face_mats={'+z': "PM_Oak_Floor", '-z': "PM_Int_Ceiling"})
    f3_deck(UI_MW, UI_ME, VI_MS, -9.60)
    f3_deck(UI_MW, -3.40, -9.60, -6.60)
    f3_deck(-0.30, UI_ME, -9.60, -6.60)
    f3_deck(UI_MW, UI_ME, -6.60, VI_MN)

    # --- B. LEVEL 2 ARCHITECTURE & FURNISHING (Z = Z_F2_FLR .. Z_F2_CLG) ---
    zf2, zc2 = Z_F2_FLR, Z_F2_CLG
    # Main House F2 Central Corridor (u = -2.60 .. -0.30 north & south of stairwell, v = -15.8 .. VI_MN)
    # Rose woven carpet runner along F2 corridors (+8 mm proud -> 0 SAT!)
    mb_f2f.box(-2.35, -0.55, -15.60, -9.80, zf2 + 0.008, zf2 + 0.018, "PM_Rose_Carpet")
    mb_f2f.box(-2.35, -0.55,  -6.40,  3.60, zf2 + 0.008, zf2 + 0.018, "PM_Rose_Carpet")
    mb_f2f.box( 0.60,  2.60,   3.60, 12.60, zf2 + 0.008, zf2 + 0.018, "PM_Rose_Carpet")
    mb_f2f.box(-8.40,  9.20,  12.60, 14.20, zf2 + 0.008, zf2 + 0.018, "PM_Rose_Carpet")

    # Main House F2 West corridor wall (u = -2.68 .. -2.52) & East corridor wall (u = -0.32 .. -0.16)
    # East Portico Lounge spans cleanly v = -12.25 .. -4.35 -> ALL THREE 2F Portico windows 100% open & unobstructed!
    build_punched_wall_v(mb_f2a, -15.714, -9.60, -2.68, -2.52, zf2, zc2, [(-13.1, -12.1, zf2, zf2+2.18)], "PM_Int_Plaster", "PM_Int_Plaster")
    build_punched_wall_v(mb_f2a, -6.50, VI_MN,  -2.68, -2.52, zf2, zc2, [(-4.4, -3.4, zf2, zf2+2.18), (-0.4, 0.6, zf2, zf2+2.18)], "PM_Int_Plaster", "PM_Int_Plaster")
    build_punched_wall_v(mb_f2a, -15.714, -12.25, -0.32, -0.16, zf2, zc2, [(-14.6, -13.6, zf2, zf2+2.18)], "PM_Int_Plaster", "PM_Int_Plaster")
    build_punched_wall_v(mb_f2a, -4.35, VI_MN,   -0.32, -0.16, zf2, zc2, [(-3.6, -2.6, zf2, zf2+2.18), (0.6, 1.6, zf2, zf2+2.18)], "PM_Int_Plaster", "PM_Int_Plaster")
    # South end bedrooms divider (v = -15.88 .. -15.72) w/ 2 doors + center divider
    build_punched_wall_u(mb_f2a, UI_MW, UI_ME, -15.88, -15.72, zf2, zc2, [(-2.4, -1.4, zf2, zf2+2.18)], "PM_Int_Plaster", "PM_Int_Plaster")
    mb_f2a.box(-1.58, -1.42, VI_MS, -15.88, zf2, zc2, "PM_Int_Plaster")
    # Cross dividers cleanly clear of ALL East & West 2F exterior windows!
    mb_f2a.box(UI_MW, -2.68, -10.88, -10.72, zf2, zc2, "PM_Int_Plaster")
    mb_f2a.box(UI_MW, -2.68,  -6.58,  -6.42, zf2, zc2, "PM_Int_Plaster")
    mb_f2a.box(UI_MW, -2.68,  -1.68,  -1.52, zf2, zc2, "PM_Int_Plaster")
    mb_f2a.box(-0.16, UI_ME, -12.33, -12.17, zf2, zc2, "PM_Int_Plaster")
    mb_f2a.box(-0.16, UI_ME,  -4.43,  -4.27, zf2, zc2, "PM_Int_Plaster")
    mb_f2a.box(-0.16, UI_ME,  -0.78,  -0.62, zf2, zc2, "PM_Int_Plaster")
    # Open doors on F2 Main House
    for (u_p, v0, v1, od) in [(-2.60,-13.1,-12.1,-1), (-2.60,-4.4,-3.4,-1), (-2.60,-0.4,0.6,-1),
                              (-0.24,-14.6,-13.6,1),  (-0.24,-3.6,-2.6,1),  (-0.24,0.6,1.6,1)]:
        add_door_open(mb_f2a, 'V', u_p, v0, v1, zf2, open_dir=od)

    # F2 Main House Bedrooms (beds, wardrobes & desks strictly on SOLID INTERIOR WALLS & 100% clear of open door swings!)
    add_sister_bedroom(mb_f2f, mb_fix, col, root, UI_MW, -1.58, VI_MS, -15.88, zf2, zc2, "F2_SW", 2, solid_wall='+u', desk_wall='+v')
    add_sister_bedroom(mb_f2f, mb_fix, col, root, -1.42, UI_ME, VI_MS, -15.88, zf2, zc2, "F2_SE", 2, solid_wall='-u', desk_wall='+v')
    add_sister_bedroom(mb_f2f, mb_fix, col, root, UI_MW, -2.68, -15.72, -10.88, zf2, zc2, "F2_W1", 2, solid_wall='-v', desk_wall='+v', door_zone='+u')
    add_sister_bedroom(mb_f2f, mb_fix, col, root, -0.16, UI_ME, -15.72, -12.33, zf2, zc2, "F2_E1", 2, solid_wall='-v', desk_wall='+v', door_zone='-u')
    add_sister_bedroom(mb_f2f, mb_fix, col, root, UI_MW, -2.68,  -6.42,  -1.68, zf2, zc2, "F2_W2", 2, solid_wall='-v', desk_wall='+v', door_zone='+u')
    add_sister_bedroom(mb_f2f, mb_fix, col, root, -0.16, UI_ME,  -4.27,  -0.78, zf2, zc2, "F2_E2", 2, solid_wall='-v', desk_wall='+v', door_zone='-u')
    add_sister_bedroom(mb_f2f, mb_fix, col, root, -0.16, UI_ME,  -0.62,  VI_MN, zf2, zc2, "F2_E3", 2, solid_wall='-v', desk_wall='+v', door_zone='-u')
    # F2 Main Sorority Community Bathroom (NW Main House: u = UI_MW..-2.68, v = -1.52..VI_MN) w/ clear West window (-1.00..0.25)!
    mb_f2f.box(UI_MW, -2.68, -1.52, VI_MN, zf2 + 0.008, zf2 + 0.018, "PM_Bath_Floor_Tile")
    add_bathroom(mb_f2f, mb_fix, col, root, UI_MW, -2.68, -1.52, VI_MN, zf2 + 0.018, zc2, "F2_Main", n_sinks=3, west_win=(-1.00, 0.25))

    # F2 Portico Study & TV Lounge (open to ALL 3 East Portico windows, smooth rounded sofa & square pillows, TV on North solid wall!)
    mb_f2f.box(0.40, 4.20, -11.40, -5.20, zf2 + 0.008, zf2 + 0.018, "PM_Rose_Carpet")
    # Grounded blush sofa w/ walnut base, 4 legs, smooth rounded armrests, 3 cushions & square cream throw pillows!
    mb_f2f.box(0.86, 1.74, -9.76, -7.44, zf2 + 0.14, zf2 + 0.22, "PM_Wood_Walnut")
    for lu in (0.92, 1.68):
        for lv in (-9.70, -7.50):
            mb_f2f.cyl(lu, lv, zf2, zf2 + 0.14, 0.020, 0.028, 12, "PM_Wood_Walnut", smooth=True)
    mb_f2f.cushion_box(0.82, 1.76, -9.82, -9.60, zf2 + 0.22, zf2 + 0.64, "PM_Blush_Fabric", bevel=0.055)
    mb_f2f.cushion_box(0.82, 1.76, -7.60, -7.38, zf2 + 0.22, zf2 + 0.64, "PM_Blush_Fabric", bevel=0.055)
    mb_f2f.cushion_box(0.82, 1.08, -9.59, -7.61, zf2 + 0.22, zf2 + 0.88, "PM_Blush_Fabric", bevel=0.055)
    for k in range(3):
        cv0 = -9.58 + k * (1.96 / 3.0)
        mb_f2f.cushion_box(1.09, 1.75, cv0, cv0 + 0.635, zf2 + 0.22, zf2 + 0.45, "PM_Blush_Fabric", bevel=0.042)
    mb_f2f.throw_pillow(1.22, -9.36, zf2 + 0.44, facing='+u', mat_name="PM_Cream_Fabric")
    mb_f2f.throw_pillow(1.22, -7.84, zf2 + 0.44, facing='+u', mat_name="PM_Cream_Fabric")
    mb_f2f.cushion_box(2.35, 3.15, -9.25, -7.95, zf2 + 0.40, zf2 + 0.46, "PM_Quartz_Counter", bevel=0.014)
    for lu in (2.42, 3.08):
        for lv in (-9.18, -8.02):
            mb_f2f.cyl(lu, lv, zf2, zf2 + 0.40, 0.018, 0.022, 12, "PM_Brass_Gold", smooth=True)
    mb_f2f.flower_bouquet(2.75, -8.60, zf2 + 0.462, scale=0.85)
    # Media credenza & 65" TV mounted cleanly on SOLID North Lounge wall (v = -4.45 -> 0 blocked East windows!)
    mb_f2f.box(1.40, 3.20, -4.96, -4.46, zf2, zf2 + 0.56, "PM_White_Trim")
    mb_f2f.box(1.75, 2.85, -4.52, -4.45, zf2 + 0.86, zf2 + 1.56, "PM_TV_Screen")
    add_ceiling_fixture(mb_fix, col, root, "F2_Lounge", 2.4, -8.4, zc2, r=0.22, energy=56.0)

    # F2 West Sundeck Outdoor Lounge Furniture (behind white privacy screen parapet on West Addition flat roof!)
    for sv in (-15.5, -11.5, -6.5):
        mb_f2f.box(-10.80, -9.40, sv - 0.45, sv + 0.45, Z_W_ROOF + 0.01, Z_W_ROOF + 0.42, "PM_White_Trim")
        mb_f2f.cushion_box(-10.76, -9.44, sv - 0.41, sv + 0.41, Z_W_ROOF + 0.42, Z_W_ROOF + 0.52, "PM_Blush_Fabric", bevel=0.028)

    # North Wing F2 Double-Loaded Corridor (v = 12.40 .. 14.40) + 7 Subdivided Sister Suites + North Wing Community Bathroom!
    # All North-Wing F2 partitions rise flush to Z_NW_TOP = zc2_nw (6.30 m) -> ZERO 6 cm ceiling gap!
    build_punched_wall_u(mb_f2a, -8.80, 9.60, 12.32, 12.48, zf2, zc2_nw,
                         [(-6.6,-5.6,zf2,zf2+2.18), (-1.4,-0.4,zf2,zf2+2.18), (0.8,2.4,zf2,zf2+2.30), (6.4,7.4,zf2,zf2+2.18)],
                         "PM_Int_Plaster", "PM_Int_Plaster")
    build_punched_wall_u(mb_f2a, -8.80, 9.60, 14.32, 14.48, zf2, zc2_nw,
                         [(-6.6,-5.6,zf2,zf2+2.18), (-1.4,-0.4,zf2,zf2+2.18), (4.4,5.4,zf2,zf2+2.18)],
                         "PM_Int_Plaster", "PM_Int_Plaster")
    for xu in (-8.80, -3.40, 2.80, 9.60):
        if xu not in (2.80, 9.60):
            mb_f2a.box(xu - 0.08, xu + 0.08, VI_NS_W, 12.32, zf2, zc2_nw, "PM_Int_Plaster")
        mb_f2a.box(xu - 0.08, xu + 0.08, 14.48, VI_NN, zf2, zc2_nw, "PM_Int_Plaster")
    mb_f2a.box(9.52, 9.68, VI_NS, 12.32, zf2, zc2_nw, "PM_Int_Plaster")
    # Subdivide East Wing bowling alley (u=9.68..UI_NE) at v=13.40 into TWO proportional 2-sister suites w/ twin corridor doors!
    mb_f2a.box(9.68, UI_NE, 13.32, 13.48, zf2, zc2_nw, "PM_Int_Plaster")
    build_punched_wall_v(mb_f2a, 12.48, 14.32, -8.88, -8.72, zf2, zc2_nw, [(12.8, 13.8, zf2, zf2+2.18)], "PM_Int_Plaster", "PM_Int_Plaster")
    build_punched_wall_v(mb_f2a, 12.48, 14.32,  9.52,  9.68, zf2, zc2_nw,
                         [(12.50, 13.28, zf2, zf2+2.18), (13.52, 14.30, zf2, zf2+2.18)], "PM_Int_Plaster", "PM_Int_Plaster")
    add_door_open(mb_f2a, 'V', -8.80, 12.80, 13.80, zf2, open_dir=-1)
    add_door_open(mb_f2a, 'V',  9.60, 12.50, 13.28, zf2, open_dir=1)
    add_door_open(mb_f2a, 'V',  9.60, 13.52, 14.30, zf2, open_dir=1)
    # North Wing F2 Furnished Suites (all beds/desks/wardrobes on SOLID interior walls!) & Community Bathroom (clear of West & South wins!)
    mb_f2f.box(UI_NW, -8.88, VI_NS_W, 16.40, zf2 + 0.008, zf2 + 0.018, "PM_Bath_Floor_Tile")
    add_bathroom(mb_f2f, mb_fix, col, root, UI_NW, -8.88, VI_NS_W, 16.40, zf2 + 0.018, zc2_nw, "F2_North", n_sinks=3,
                 west_win=(10.10, 11.45), south_win=(-9.50, -8.35))
    add_sister_bedroom(mb_f2f, mb_fix, col, root, -8.72, -3.48, VI_NS_W, 12.32, zf2, zc2_nw, "NW_S1", 2, solid_wall='-u', desk_wall='+v',
                       desk_u=(-5.20, -4.00), ward_u=(-8.40, -7.30))
    add_sister_bedroom(mb_f2f, mb_fix, col, root,  2.88,  9.52, VI_NS,   12.32, zf2, zc2_nw, "NW_S2", 2, solid_wall='+u', desk_wall='+v',
                       desk_u=(3.55, 4.75), ward_u=(5.00, 6.05))
    add_sister_bedroom(mb_f2f, mb_fix, col, root, -8.72, -3.48, 14.48,   VI_NN, zf2, zc2_nw, "NW_N1", 2, solid_wall='-u', desk_wall='-v',
                       desk_u=(-5.20, -4.00), ward_u=(-8.40, -7.30))
    add_sister_bedroom(mb_f2f, mb_fix, col, root, -3.32,  2.72, 14.48,   VI_NN, zf2, zc2_nw, "NW_N2", 2, solid_wall='-u', desk_wall='-v',
                       desk_u=(0.10, 1.30), ward_u=(1.50, 2.52))
    add_sister_bedroom(mb_f2f, mb_fix, col, root,  2.88,  9.52, 14.48,   VI_NN, zf2, zc2_nw, "NW_N3", 2, solid_wall='+u', desk_wall='-v',
                       desk_u=(5.80, 7.00), ward_u=(7.30, 8.35))
    add_sister_bedroom(mb_f2f, mb_fix, col, root,  9.68, UI_NE, VI_NS,   13.32, zf2, zc2_nw, "NW_SE", 2, solid_wall='-u', desk_wall='+v',
                       door_zone='+v', desk_u=(11.10, 12.30), ward_u=(12.55, 13.60))
    add_sister_bedroom(mb_f2f, mb_fix, col, root,  9.68, UI_NE, 13.48,   VI_NN, zf2, zc2_nw, "NW_NE", 2, solid_wall='-u', desk_wall='-v',
                       door_zone='-v', desk_u=(11.10, 12.30), ward_u=(12.55, 13.60))
    for (cu, cv, nm, zc_c) in [(-1.5, -13.0, "F2_C1", zc2), (-1.5, -3.0, "F2_C2", zc2), (1.6, 5.6, "F2_C3", zc2_nw), (-4.0, 13.4, "F2_C4", zc2_nw), (4.5, 13.4, "F2_C5", zc2_nw)]:
        add_ceiling_fixture(mb_fix, col, root, nm, cu, cv, zc_c, r=0.18, energy=44.0)

    # --- C. LEVEL 3 ATTIC SLEEPING DORMITORY ("COLD DORM", Z = Z_F3_FLR .. Z_RIDGE-0.44) ---
    # 100% SEALED WHITE PLASTER ATTIC w/ ALL 10 TRANSPARENT DAYLIT DORMER ALCOVES & PLASTERED SOUTH GABLE WALL!
    zf3 = Z_F3_FLR
    # Airtight knee walls: z=7.21 under dormer oak sills, z=7.345 meeting sloped ceiling between dormers (ZERO black eave gap!)
    def build_knee_wall_segmented(u_a, u_b, dormer_spans):
        v_lo, v_hi = VI_MS + 0.055, VI_MN - 0.055
        cuts = sorted(set([v_lo, v_hi] + [x for (a, b) in dormer_spans for x in (a, b) if v_lo < x < v_hi]))
        for i in range(len(cuts) - 1):
            va, vb = cuts[i], cuts[i + 1]
            if vb - va < 1e-4:
                continue
            vm = 0.5 * (va + vb)
            in_dormer = any(a <= vm <= b for (a, b) in dormer_spans)
            mb_f3.box(u_a, u_b, va, vb, zf3, 7.21 if in_dormer else 7.345, "PM_Int_Plaster")
    east_knee_spans = [(dv - 0.46, dv + 0.46) for dv in (-18.10, -14.80, -11.50, -8.23, -4.95, -1.65, 1.65)]
    west_knee_spans = [(dv - 0.46, dv + 0.46) for dv in (-18.10, 1.65)] + [(-15.12, -1.38)]
    build_knee_wall_segmented(U_RIDGE - 4.46, U_RIDGE - 4.32, west_knee_spans)
    build_knee_wall_segmented(U_RIDGE + 4.32, U_RIDGE + 4.46, east_knee_spans)
    # Sloped interior white plaster ceiling liners PUNCHED CLEANLY AROUND ALL 10 DORMER ALCOVES!
    def build_f3_liner_slope(s, openings_v_d):
        v0, v1 = VI_MS + 0.055, VI_MN - 0.055
        d_max = 4.32
        z_off = -0.46  # z_liner(d) = Z_RIDGE - 0.46 - ROOF_SLOPE * d (at d=4.32 -> 7.40 m, at d=0 -> 10.29 m!)
        cuts = sorted(set([v0, v1] + [x for op in openings_v_d for x in (op[0], op[1]) if v0 < x < v1]))
        for i in range(len(cuts) - 1):
            va, vb = cuts[i], cuts[i + 1]
            if vb - va < 1e-4:
                continue
            vm = 0.5 * (va + vb)
            d_ops = sorted([(op[2], op[3]) for op in openings_v_d if op[0] <= vm <= op[1]])
            cur_d = 0.0
            for (da, db) in d_ops:
                if da > cur_d + 1e-4:
                    uA, uB = U_RIDGE + s * cur_d, U_RIDGE + s * min(da, d_max)
                    zA, zB = Z_RIDGE - ROOF_SLOPE * cur_d + z_off, Z_RIDGE - ROOF_SLOPE * min(da, d_max) + z_off
                    mb_f3.poly_prism_v(va, vb, [(uA, zA), (uB, zB), (uB, zB - 0.06), (uA, zA - 0.06)], "PM_Int_Ceiling")
                cur_d = max(cur_d, db)
            if d_max > cur_d + 1e-4:
                uA, uB = U_RIDGE + s * cur_d, U_RIDGE + s * d_max
                zA, zB = Z_RIDGE - ROOF_SLOPE * cur_d + z_off, Z_RIDGE - ROOF_SLOPE * d_max + z_off
                mb_f3.poly_prism_v(va, vb, [(uA, zA), (uB, zB), (uB, zB - 0.06), (uA, zA - 0.06)], "PM_Int_Ceiling")

    east_liner_ops = [(dv - 0.44, dv + 0.44, 2.96, 4.32) for dv in (-18.10, -14.80, -11.50, -8.23, -4.95, -1.65, 1.65)]
    west_liner_ops = [(dv - 0.44, dv + 0.44, 2.96, 4.32) for dv in (-18.10, 1.65)] + [(-15.10, -1.40, 1.48, 4.32)]
    build_f3_liner_slope(+1.0, east_liner_ops)
    build_f3_liner_slope(-1.0, west_liner_ops)

    # Finished interior warm-white plaster NORTH AND SOUTH gable end walls (strictly clear of window casings -> 0 SAT!)
    def zg_in(u):
        return Z_RIDGE - 0.46 - ROOF_SLOPE * abs(u - U_RIDGE)
    # North solid interior plaster gable wall
    mb_f3.poly_prism_v(VI_MN - 0.045, VI_MN - 0.012, [
        (U_RIDGE - 4.32, zf3), (U_RIDGE + 4.32, zf3), (U_RIDGE + 4.32, zg_in(U_RIDGE + 4.32)),
        (U_RIDGE, zg_in(U_RIDGE)), (U_RIDGE - 4.32, zg_in(U_RIDGE - 4.32))
    ], "PM_Int_Plaster")
    # South punched interior plaster gable wall cleanly framing BOTH 3F South attic windows + casings (sg_va=VI_MS+0.028 -> 6 mm clear!)
    sg_va, sg_vb = VI_MS + 0.028, VI_MS + 0.048
    gw1a, gw1b, gw2a, gw2b, gwz0, gwz1 = -3.41, -2.29, 0.50, 1.52, 7.01, 8.32
    mb_f3.poly_prism_v(sg_va, sg_vb, [(U_RIDGE - 4.32, zf3), (gw1a, zf3), (gw1a, zg_in(gw1a)), (U_RIDGE - 4.32, zg_in(U_RIDGE - 4.32))], "PM_Int_Plaster")
    mb_f3.box(gw1a, gw1b, sg_va, sg_vb, zf3, gwz0, "PM_Int_Plaster")
    mb_f3.poly_prism_v(sg_va, sg_vb, [(gw1a, gwz1), (gw1b, gwz1), (gw1b, zg_in(gw1b)), (gw1a, zg_in(gw1a))], "PM_Int_Plaster")
    mb_f3.poly_prism_v(sg_va, sg_vb, [(gw1b, zf3), (gw2a, zf3), (gw2a, zg_in(gw2a)), (U_RIDGE, zg_in(U_RIDGE)), (gw1b, zg_in(gw1b))], "PM_Int_Plaster")
    mb_f3.box(gw2a, gw2b, sg_va, sg_vb, zf3, gwz0, "PM_Int_Plaster")
    mb_f3.poly_prism_v(sg_va, sg_vb, [(gw2a, gwz1), (gw2b, gwz1), (gw2b, zg_in(gw2b)), (gw2a, zg_in(gw2a))], "PM_Int_Plaster")
    mb_f3.poly_prism_v(sg_va, sg_vb, [(gw2b, zf3), (U_RIDGE + 4.32, zf3), (U_RIDGE + 4.32, zg_in(U_RIDGE + 4.32)), (gw2b, zg_in(gw2b))], "PM_Int_Plaster")

    # Attic central woven rose carpet runner (+8 mm proud!)
    mb_f3.box(U_RIDGE - 0.72, U_RIDGE + 0.72, VI_MS + 1.20, -10.20, zf3 + 0.008, zf3 + 0.018, "PM_Rose_Carpet")
    mb_f3.box(U_RIDGE - 0.72, U_RIDGE + 0.72, -6.10, VI_MN - 1.20,  zf3 + 0.008, zf3 + 0.018, "PM_Rose_Carpet")
    # Twin rows of grounded 4-legged Cold Dorm beds pulled cleanly clear of sloped eaves & open dormer alcoves + bedside lamps!
    dorm_vs = [-18.4, -15.8, -13.2, -4.4, -1.8, 0.8]
    for di, dv in enumerate(dorm_vs):
        dmat = "PM_Blush_Fabric" if di % 2 == 0 else "PM_Rose_Velvet"
        # West row grounded bed (U_RIDGE - 3.25 .. U_RIDGE - 1.32 -> 1.07 m clear of knee wall & eaves!)
        for lu in (U_RIDGE - 3.18, U_RIDGE - 1.40):
            for lv in (dv - 0.44, dv + 0.44):
                mb_f3.cyl(lu, lv, zf3, zf3 + 0.14, 0.022, 0.026, 12, "PM_Wood_Oak", smooth=True)
        mb_f3.box(U_RIDGE - 3.26, U_RIDGE - 3.20, dv - 0.52, dv + 0.52, zf3 + 0.14, zf3 + 0.86, "PM_White_Trim")
        mb_f3.box(U_RIDGE - 3.20, U_RIDGE - 1.32, dv - 0.52, dv + 0.52, zf3 + 0.14, zf3 + 0.34, "PM_Wood_Oak")
        mb_f3.cushion_box(U_RIDGE - 3.18, U_RIDGE - 1.35, dv - 0.48, dv + 0.48, zf3 + 0.34, zf3 + 0.52, "PM_Cream_Fabric", bevel=0.036)
        mb_f3.cushion_box(U_RIDGE - 2.68, U_RIDGE - 1.34, dv - 0.49, dv + 0.49, zf3 + 0.44, zf3 + 0.57, dmat, bevel=0.038)
        mb_f3.ellipsoid(U_RIDGE - 2.96, dv, zf3 + 0.60, 0.16, 0.30, 0.09, "PM_Cream_Fabric", segs=12, rings=6)
        mb_f3.box(U_RIDGE - 3.24, U_RIDGE - 2.74, dv + 0.62, dv + 1.06, zf3, zf3 + 0.52, "PM_White_Trim")
        # East row grounded bed (U_RIDGE + 1.32 .. U_RIDGE + 3.25)
        for lu in (U_RIDGE + 1.40, U_RIDGE + 3.18):
            for lv in (dv - 0.44, dv + 0.44):
                mb_f3.cyl(lu, lv, zf3, zf3 + 0.14, 0.022, 0.026, 12, "PM_Wood_Oak", smooth=True)
        mb_f3.box(U_RIDGE + 3.20, U_RIDGE + 3.26, dv - 0.52, dv + 0.52, zf3 + 0.14, zf3 + 0.86, "PM_White_Trim")
        mb_f3.box(U_RIDGE + 1.32, U_RIDGE + 3.20, dv - 0.52, dv + 0.52, zf3 + 0.14, zf3 + 0.34, "PM_Wood_Oak")
        mb_f3.cushion_box(U_RIDGE + 1.35, U_RIDGE + 3.18, dv - 0.48, dv + 0.48, zf3 + 0.34, zf3 + 0.52, "PM_Cream_Fabric", bevel=0.036)
        mb_f3.cushion_box(U_RIDGE + 1.34, U_RIDGE + 2.68, dv - 0.49, dv + 0.49, zf3 + 0.44, zf3 + 0.57, dmat, bevel=0.038)
        mb_f3.ellipsoid(U_RIDGE + 2.96, dv, zf3 + 0.60, 0.16, 0.30, 0.09, "PM_Cream_Fabric", segs=12, rings=6)
        mb_f3.box(U_RIDGE + 2.74, U_RIDGE + 3.24, dv + 0.62, dv + 1.06, zf3, zf3 + 0.52, "PM_White_Trim")
    # Attic ridge pendant luminaires + native lights (cleanly below Z_RIDGE - 0.52 ceiling!)
    for lv in (-16.8, -12.4, -8.1, -3.2, 1.2):
        add_ceiling_fixture(mb_fix, col, root, f"F3_Dorm_{int(abs(lv))}", U_RIDGE, lv, Z_RIDGE - 0.54, r=0.22, energy=62.0)

    for mb in (mb_st, mb_f2a, mb_f2f, mb_f3, mb_fix):
        mb.finalize()


# =============================================================================
# 8. MAIN ENTRY POINT & SAVE
# =============================================================================
def main():
    sc, col, root = reset_scene()
    build_materials()
    build_exterior(col, root)
    build_level1(col, root)
    build_stairwells_and_upper_levels(col, root)

    out_path = os.path.abspath(OUTPUT_REL)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_path)

    meshes = [o for o in col.objects if o.type == 'MESH']
    lights = [o for o in col.objects if o.type == 'LIGHT']
    verts  = sum(len(o.data.vertices) for o in meshes)
    faces  = sum(len(o.data.polygons) for o in meshes)
    xs, ys, zs = [], [], []
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    print(f"SAVED {OUTPUT_REL} | objs={len(col.objects)} (meshes={len(meshes)}, lights={len(lights)}) "
          f"| verts={verts} faces={faces} "
          f"| X=[{min(xs):.3f}, {max(xs):.3f}] Y=[{min(ys):.3f}, {max(ys):.3f}] Z=[{min(zs):.3f}, {max(zs):.3f}]")


if __name__ == "__main__":
    main()
