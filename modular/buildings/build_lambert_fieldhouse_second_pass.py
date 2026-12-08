"""
Second-Pass 10/10 Architectural Builder for:
  Rank 93: Ward L. Lambert Fieldhouse and Gymnasium (LAMB)
  800 W. Stadium Avenue, West Lafayette, IN 47907
  Purdue GIS Feature ID 261 (1937, Walter Scholer — PWA Art Deco / Moderne)

Manifest contract (modular/manifest.json):
  - id: lambert_fieldhouse
  - file: modular/buildings/lambert_fieldhouse.blend
  - collection: Asset_lambert_fieldhouse
  - local_coordinates: true, centered at (0, 0, 0), placement_origin_xy_m = [-190.035, 531.692]
  - Dominant GIS footprint axis rotation: THETA = -0.6144 deg

100% procedural PBR materials + 6 self-contained packed RGBA graphics,
100% native invisible Cycles AREA illumination + physical luminaires,
0 external images/libraries/fonts, 0 stray objects, 0 cameras,
and 0 exact 2D-clipped SAT coplanar overlaps (<= 5 mm, >= 0.005 m^2).
"""

import bpy
import bmesh
import math
import json
from pathlib import Path
from mathutils import Vector

# ============================================================================
# 1. EXACT MANIFEST CONTRACT & BUILDING COORDINATE FRAME
# ============================================================================
BUILDING_ID = "lambert_fieldhouse"
SCENE_NAME  = "Building_lambert_fieldhouse"
COLL_NAME   = "Asset_lambert_fieldhouse"
ASSET_REL   = Path("modular/buildings/lambert_fieldhouse.blend")

THETA = math.radians(-0.6144)
CT, ST = math.cos(THETA), math.sin(THETA)

def W(u, v, z):
    """Transform building-local (u=East, v=North, z=Up) to manifest local (X, Y, Z)."""
    return (u * CT - v * ST, u * ST + v * CT, z)

# Exact verified 20-vertex GIS FID 261 footprint envelopes in (u, v) meters:
# North Fieldhouse Main Hall (91.80 x 52.18 m)
U_FH_W, U_FH_E = -45.87, 45.93
V_FH_S, V_FH_N = -5.75, 46.43
V_FH_C = 0.5 * (V_FH_S + V_FH_N)  # 20.34 m

# West & East Projecting Art Deco Limestone Spectator Entrance Pavilions
U_WP_W, U_WP_E = -49.73, -45.87
V_WP_S, V_WP_N = 6.31, 34.55

U_EP_W, U_EP_E = 45.93, 49.29
V_EP_S, V_EP_N = 5.96, 33.98

# South Gymnasium & Health/Kinesiology Headhouse (64.16 x 33.64 m)
U_GH_W, U_GH_E = -32.11, 32.05
V_GH_S, V_GH_N = -39.39, -5.75

# South Central Art Deco Entrance Pavilion (800 W Stadium Ave, 14.17 x 7.46 m)
U_SP_W, U_SP_E = -7.11, 7.06
V_SP_S, V_SP_N = -46.85, -39.39

# Verified vertical datums (meters, Z_min = 0.000):
Z_F1 = 0.08
Z_F2 = 4.65
Z_F3 = 9.15
Z_GH_ROOF = 13.45
Z_GH_TOP  = 13.85
Z_SP_BRK  = 15.05
Z_SP_FIN  = 15.85

Z_FH_FLAT  = 14.55
Z_FH_EAVE  = 15.05
Z_FH_RIDGE = 21.00  # Matches GIS Extrution = 69 ft (21.03 m)
V_GABLE_S  = 0.80
V_GABLE_N  = 39.88

def fh_roof_z(v):
    """Exact pitched Fieldhouse roof profile (flat strips on N/S eaves, gable peak at V_FH_C)."""
    if v <= V_GABLE_S or v >= V_GABLE_N:
        return Z_FH_EAVE
    half_span = 0.5 * (V_GABLE_N - V_GABLE_S)
    frac = 1.0 - abs(v - V_FH_C) / half_span
    return Z_FH_EAVE + max(0.0, frac) * (Z_FH_RIDGE - Z_FH_EAVE)


# ============================================================================
# 2. SELF-CONTAINED PACKED RGBA GRAPHICS (PIXEL CANVAS + VECTOR FONT)
# ============================================================================
FONT_5X7 = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "C": ["01111","10000","10000","10000","10000","10000","01111"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "G": ["01111","10000","10000","10111","10001","10001","01111"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["11111","00100","00100","00100","00100","00100","11111"],
    "J": ["00111","00010","00010","00010","10010","10010","01100"],
    "K": ["10001","10010","10100","11000","10100","10010","10001"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "M": ["10001","11011","10101","10101","10001","10001","10001"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "P": ["11110","10001","10001","11110","10000","10000","10000"],
    "Q": ["01110","10001","10001","10001","10101","10010","01101"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "U": ["10001","10001","10001","10001","10001","10001","01110"],
    "V": ["10001","10001","10001","10001","10001","01010","00100"],
    "W": ["10001","10001","10001","10101","10101","11011","10001"],
    "X": ["10001","10001","01010","00100","01010","10001","10001"],
    "Y": ["10001","10001","01010","00100","00100","00100","00100"],
    "Z": ["11111","00001","00010","00100","01000","10000","11111"],
    "0": ["01110","10011","10101","10101","11001","10001","01110"],
    "1": ["00100","01100","00100","00100","00100","00100","01110"],
    "2": ["01110","10001","00001","00110","01000","10000","11111"],
    "3": ["11110","00001","00001","01110","00001","00001","11110"],
    "4": ["00010","00110","01010","10010","11111","00010","00010"],
    "5": ["11111","10000","11110","00001","00001","10001","01110"],
    "6": ["01110","10000","11110","10001","10001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
    "8": ["01110","10001","10001","01110","10001","10001","01110"],
    "9": ["01110","10001","10001","01111","00001","00001","01110"],
    "-": ["00000","00000","00000","11111","00000","00000","00000"],
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    "'": ["00100","00100","00000","00000","00000","00000","00000"],
    "&": ["01100","10010","10100","01000","10101","10010","01101"],
    ":": ["00000","00100","00100","00000","00100","00100","00000"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
}

class PixelCanvas:
    def __init__(self, w, h, bg=(20, 20, 20, 255)):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def rect(self, x0, y0, x1, y1, col):
        x0 = max(0, min(self.w, int(x0))); x1 = max(0, min(self.w, int(x1)))
        y0 = max(0, min(self.h, int(y0))); y1 = max(0, min(self.h, int(y1)))
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(col) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 4
            self.buf[i:i + len(row)] = row

    def circle(self, cx, cy, r, col):
        r2 = r * r
        x0, x1 = max(0, int(cx - r)), min(self.w, int(cx + r) + 1)
        y0, y1 = max(0, int(cy - r)), min(self.h, int(cy + r) + 1)
        for y in range(y0, y1):
            dy2 = (y - cy) * (y - cy)
            for x in range(x0, x1):
                if (x - cx) * (x - cx) + dy2 <= r2:
                    i = (y * self.w + x) * 4
                    self.buf[i:i + 4] = bytes(col)

    def text(self, x, y, s, scale=3, col=(245, 245, 245, 255), center=False):
        s = s.upper()
        tw = len(s) * 6 * scale - scale
        sx = int(x - tw // 2) if center else int(x)
        for ch in s:
            g = FONT_5X7.get(ch, FONT_5X7[" "])
            for ry, rstr in enumerate(g):
                for rx, c in enumerate(rstr):
                    if c == "1":
                        # Blender image Y=0 is bottom, so flip ry
                        py = int(y) - (ry + 1) * scale
                        self.rect(sx + rx * scale, py, sx + (rx + 1) * scale, py + scale, col)
            sx += 6 * scale

    def to_packed_image(self, name):
        img = bpy.data.images.new(name=name, width=self.w, height=self.h, alpha=True)
        img.pixels.foreach_set([b / 255.0 for b in self.buf])
        img.pack()
        return img

def build_packed_graphics():
    imgs = {}
    # 1. Lobby Bronze & Gold Commemorative Plaque
    c = PixelCanvas(640, 320, (34, 28, 22, 255))
    c.rect(10, 10, 630, 310, (192, 158, 92, 255))
    c.rect(18, 18, 622, 302, (34, 28, 22, 255))
    c.rect(26, 26, 614, 294, (192, 158, 92, 255))
    c.rect(30, 30, 610, 290, (36, 30, 24, 255))
    c.text(320, 260, "WARD L. LAMBERT", scale=5, col=(222, 190, 118, 255), center=True)
    c.text(320, 200, "FIELDHOUSE & GYMNASIUM", scale=3, col=(238, 226, 198, 255), center=True)
    c.rect(90, 152, 550, 156, (192, 158, 92, 255))
    c.text(320, 132, "DEDICATED 1937 - PURDUE UNIVERSITY", scale=2, col=(212, 188, 136, 255), center=True)
    c.text(320, 82, "800 WEST STADIUM AVENUE", scale=2, col=(188, 174, 146, 255), center=True)
    imgs["plaque_lobby"] = c.to_packed_image("LAMB_Packed_Plaque_Lobby")

    # 2. Exterior Spectator Entrance Plaque (bold double-stroke black incised lettering on warm carved limestone tablet)
    c = PixelCanvas(512, 128, (186, 178, 160, 255))
    c.rect(4, 4, 508, 124, (18, 17, 16, 255))
    c.rect(14, 14, 498, 114, (192, 184, 166, 255))
    c.rect(20, 20, 492, 108, (32, 29, 26, 255))
    c.rect(25, 25, 487, 103, (202, 194, 176, 255))
    # Double-bold crisp black incised lettering for unmistakable readability even from medium distance
    c.text(257, 93, "SPECTATOR'S ENTRANCE", scale=4, col=(10, 10, 12, 255), center=True)
    c.text(256, 94, "SPECTATOR'S ENTRANCE", scale=4, col=(10, 10, 12, 255), center=True)
    c.rect(68, 54, 444, 59, (22, 20, 18, 255))
    c.text(257, 45, "WARD L. LAMBERT FIELDHOUSE", scale=2, col=(14, 13, 12, 255), center=True)
    c.text(256, 46, "WARD L. LAMBERT FIELDHOUSE", scale=2, col=(14, 13, 12, 255), center=True)
    imgs["spectator_sign"] = c.to_packed_image("LAMB_Packed_Spectator_Sign")

    # 3. Fieldhouse LED Track & Field Scoreboard
    c = PixelCanvas(768, 320, (16, 16, 18, 255))
    c.rect(8, 8, 760, 312, (198, 162, 82, 255))
    c.rect(16, 16, 752, 304, (14, 15, 18, 255))
    c.rect(16, 240, 752, 304, (192, 154, 72, 255))
    c.text(384, 290, "PURDUE TRACK & FIELD", scale=4, col=(18, 18, 20, 255), center=True)
    c.text(160, 210, "EVENT", scale=3, col=(235, 228, 205, 255), center=True)
    c.text(384, 210, "HEAT", scale=3, col=(235, 228, 205, 255), center=True)
    c.text(608, 210, "TIME", scale=3, col=(235, 228, 205, 255), center=True)
    c.rect(60, 110, 260, 175, (28, 24, 18, 255))
    c.rect(294, 110, 474, 175, (28, 24, 18, 255))
    c.rect(508, 110, 708, 175, (28, 24, 18, 255))
    c.text(160, 160, "200M", scale=5, col=(255, 198, 56, 255), center=True)
    c.text(384, 160, "01", scale=5, col=(255, 198, 56, 255), center=True)
    c.text(608, 160, "20.84", scale=5, col=(255, 198, 56, 255), center=True)
    c.text(384, 68, "WARD L. LAMBERT FIELDHOUSE", scale=3, col=(212, 184, 118, 255), center=True)
    imgs["scoreboard"] = c.to_packed_image("LAMB_Packed_Scoreboard")

    # 4. Blake Wrestling Training Center Banner
    c = PixelCanvas(768, 256, (18, 18, 20, 255))
    c.rect(10, 10, 758, 246, (204, 168, 86, 255))
    c.rect(20, 20, 748, 236, (20, 20, 22, 255))
    c.text(384, 198, "PURDUE WRESTLING", scale=5, col=(218, 182, 96, 255), center=True)
    c.rect(80, 134, 688, 140, (204, 168, 86, 255))
    c.text(384, 112, "BLAKE WRESTLING TRAINING CENTER", scale=3, col=(244, 242, 236, 255), center=True)
    c.text(384, 62, "BOILER UP - HAMMER DOWN", scale=2, col=(198, 168, 96, 255), center=True)
    imgs["wrestling_banner"] = c.to_packed_image("LAMB_Packed_Wrestling_Banner")

    # 5. Hall of Heritage Archival Purdue Basketball Collage
    c = PixelCanvas(512, 320, (44, 36, 28, 255))
    c.rect(12, 12, 500, 308, (214, 198, 168, 255))
    # Archival arched roof illustration in sepia
    c.rect(24, 96, 488, 292, (164, 144, 118, 255))
    for k in range(7):
        bx = 50 + k * 60
        bh = 90 + (3 - abs(k - 3)) * 22
        c.rect(bx, 130, bx + 42, 130 + bh, (226, 214, 192, 255))
    c.rect(24, 96, 488, 132, (82, 66, 52, 255))
    c.text(256, 76, "PURDUE HERITAGE - 1937", scale=3, col=(42, 34, 26, 255), center=True)
    c.text(256, 42, "COACH WARD PIGGY LAMBERT", scale=2, col=(88, 70, 44, 255), center=True)
    imgs["heritage_photo"] = c.to_packed_image("LAMB_Packed_Heritage_Photo")

    # 6. Purdue Old Gold & Black Motion-P Center Emblem (Track Infield & Upper Gym)
    c = PixelCanvas(512, 512, (26, 26, 28, 255))
    c.circle(256, 256, 242, (206, 170, 88, 255))
    c.circle(256, 256, 224, (22, 22, 24, 255))
    # Bold Motion-P silhouette
    # Gold outline + black inner + gold face
    c.rect(136, 108, 210, 404, (206, 170, 88, 255))
    c.rect(190, 256, 368, 404, (206, 170, 88, 255))
    c.circle(344, 330, 74, (206, 170, 88, 255))
    c.rect(210, 294, 326, 366, (22, 22, 24, 255))
    c.circle(324, 330, 36, (22, 22, 24, 255))
    c.rect(112, 108, 234, 140, (206, 170, 88, 255))
    c.rect(112, 372, 234, 404, (206, 170, 88, 255))
    imgs["motion_p"] = c.to_packed_image("LAMB_Packed_Motion_P")

    return imgs


# ============================================================================
# 3. 100% PORTABLE PROCEDURAL PBR MATERIALS (CALIBRATED FOR NEUTRAL DAYLIGHT)
# ============================================================================
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out

def make_simple_mat(name, color, rough=0.65, metal=0.0, spec=0.35, emit=None, emit_str=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m

def make_packed_sign_mat(name, img, rough=0.35, emit_str=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit_str > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m

def make_brick_mat(name, dark_shift=1.0):
    """True 3D triplanar variegated 1937 Purdue dark red-brown kiln brick (zero oblique moire!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    # Combine X+Y so both E-W and N-S vertical walls get running-bond horizontal courses
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    # Softened Mortar Smooth (0.55) + low-contrast dark mortar eliminates oblique Nyquist starburst moire!
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 2.35
    brk.inputs["Brick Width"].default_value = 0.56
    brk.inputs["Row Height"].default_value = 0.18
    brk.inputs["Mortar Size"].default_value = 0.011
    brk.inputs["Mortar Smooth"].default_value = 0.55
    brk.inputs["Color1"].default_value = (0.068 * dark_shift, 0.017 * dark_shift, 0.011 * dark_shift, 1.0)
    brk.inputs["Color2"].default_value = (0.032 * dark_shift, 0.009 * dark_shift, 0.006 * dark_shift, 1.0)
    brk.inputs["Mortar"].default_value = (0.092 * dark_shift, 0.078 * dark_shift, 0.066 * dark_shift, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])

    # Two-scale macro Perlin kiln & weathering modulation (authentic variegated Purdue red-brown!)
    ns_macro = nt.nodes.new("ShaderNodeTexNoise")
    ns_macro.inputs["Scale"].default_value = 0.28
    ns_macro.inputs["Detail"].default_value = 4.0
    ns_macro.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], ns_macro.inputs["Vector"])

    cr_macro = nt.nodes.new("ShaderNodeValToRGB")
    cr_macro.color_ramp.elements[0].position = 0.25
    cr_macro.color_ramp.elements[0].color = (0.68, 0.62, 0.58, 1.0)
    cr_macro.color_ramp.elements[1].position = 0.78
    cr_macro.color_ramp.elements[1].color = (1.18, 1.08, 1.02, 1.0)
    nt.links.new(ns_macro.outputs["Fac"], cr_macro.inputs["Fac"])

    mix1 = nt.nodes.new("ShaderNodeMix"); mix1.data_type = "RGBA"; mix1.blend_type = "MULTIPLY"
    mix1.inputs["Factor"].default_value = 0.55
    nt.links.new(brk.outputs["Color"], mix1.inputs["A"])
    nt.links.new(cr_macro.outputs["Color"], mix1.inputs["B"])

    ns_med = nt.nodes.new("ShaderNodeTexNoise")
    ns_med.inputs["Scale"].default_value = 1.65
    ns_med.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns_med.inputs["Vector"])
    mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"; mix2.blend_type = "MULTIPLY"
    mix2.inputs["Factor"].default_value = 0.22
    nt.links.new(mix1.outputs["Result"], mix2.inputs["A"])
    nt.links.new(ns_med.outputs["Color"], mix2.inputs["B"])
    nt.links.new(mix2.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.91
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.08

    # Gentle blended bump (zero specular moire rings at grazing angles!)
    bmp_mix = nt.nodes.new("ShaderNodeMath"); bmp_mix.operation = "MULTIPLY_ADD"
    bmp_mix.inputs[1].default_value = 0.45
    nt.links.new(brk.outputs["Fac"], bmp_mix.inputs[0])
    nt.links.new(ns_med.outputs["Fac"], bmp_mix.inputs[2])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.18
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(bmp_mix.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def make_limestone_mat(name):
    """Warm buff Indiana limestone ashlar with subtle coursing & weathering."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.inputs["Scale"].default_value = 0.85
    brk.inputs["Brick Width"].default_value = 1.10
    brk.inputs["Row Height"].default_value = 0.45
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Color1"].default_value = (0.37, 0.33, 0.26, 1.0)
    brk.inputs["Color2"].default_value = (0.30, 0.26, 0.21, 1.0)
    brk.inputs["Mortar"].default_value = (0.22, 0.19, 0.15, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.4
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.85
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.009
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def make_glass_block_mat(name):
    """Authentic 1937 gridded translucent glass-block wall shader (matches sv_06..sv_16 & wiki_01!)."""
    m, nt, _, out = _new_mat(name)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    grid = nt.nodes.new("ShaderNodeTexBrick")
    grid.offset = 0.0
    grid.inputs["Scale"].default_value = 4.2
    grid.inputs["Brick Width"].default_value = 1.0
    grid.inputs["Row Height"].default_value = 1.0
    grid.inputs["Mortar Size"].default_value = 0.065
    grid.inputs["Mortar Smooth"].default_value = 0.15
    grid.inputs["Color1"].default_value = (0.34, 0.39, 0.43, 1.0)
    grid.inputs["Color2"].default_value = (0.28, 0.33, 0.37, 1.0)
    grid.inputs["Mortar"].default_value = (0.15, 0.16, 0.17, 1.0)
    nt.links.new(comb.outputs["Vector"], grid.inputs["Vector"])

    # Mix translucent glass block + subtle glossy sky reflection
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.58, 0.65, 0.70, 1.0)
    diff = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(grid.outputs["Color"], diff.inputs["Base Color"])
    diff.inputs["Roughness"].default_value = 0.22
    diff.inputs["Metallic"].default_value = 0.05
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    bmp.inputs["Distance"].default_value = 0.01
    nt.links.new(grid.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], diff.inputs["Normal"])

    # Mortar is opaque, block interior is semi-translucent (transmits interior daylight cleanly!)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    mix_sh.inputs["Fac"].default_value = 0.52
    nt.links.new(diff.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m

def make_clear_glass_mat(name, tint=(0.68, 0.75, 0.80), fresnel_blend=0.22):
    """Crystal-clear Fresnel architectural glass (zero milky diffuse alpha haze!)."""
    m, nt, _, _ = _new_mat(name)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.88, 0.93, 0.98, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = fresnel_blend
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], ms.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], ms.inputs[1])
    nt.links.new(gl.outputs["BSDF"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], out.inputs["Surface"])
    return m

def make_standing_seam_metal_mat(name):
    """Brushed silver-gray standing-seam Fieldhouse metal gable roof (matches indiana_current_ortho_lamb.jpg!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # Standing seams run N-S (along roof slope, spaced every ~0.60 m along U/X!)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 0.95
    wave.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.08
    cr.color_ramp.elements[0].color = (0.28, 0.30, 0.32, 1.0)
    cr.color_ramp.elements[1].position = 0.20
    cr.color_ramp.elements[1].color = (0.50, 0.52, 0.54, 1.0)
    nt.links.new(wave.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.55
    bsdf.inputs["Roughness"].default_value = 0.42
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(wave.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def make_maple_hardwood_mat(name):
    """Anisotropic straight-grain maple gymnasium strip flooring (zero wavy zigzag artifacts!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.35
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Brick Width"].default_value = 1.40
    brk.inputs["Row Height"].default_value = 0.08
    brk.inputs["Mortar Size"].default_value = 0.004
    brk.inputs["Color1"].default_value = (0.46, 0.29, 0.13, 1.0)
    brk.inputs["Color2"].default_value = (0.36, 0.21, 0.09, 1.0)
    brk.inputs["Mortar"].default_value = (0.22, 0.13, 0.05, 1.0)
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.24
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35
        bsdf.inputs["Coat Roughness"].default_value = 0.14
    return m

def make_terrazzo_mat(name):
    """Warm 1937 Art Deco cream-speckled terrazzo lobby floor."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 48.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.15
    cr.color_ramp.elements[0].color = (0.36, 0.32, 0.26, 1.0)
    cr.color_ramp.elements[1].position = 0.38
    cr.color_ramp.elements[1].color = (0.68, 0.64, 0.56, 1.0)
    nt.links.new(vor.outputs["Distance"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.22
    return m

def make_track_rekortan_mat(name):
    """Textured red-terracotta Rekortan 200m indoor running track surface."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 65.0
    ns.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.24, 0.045, 0.028, 1.0)
    cr.color_ramp.elements[1].color = (0.33, 0.065, 0.040, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.15
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def make_carpet_tile_mat(name, c1=(0.11, 0.12, 0.15), c2=(0.08, 0.09, 0.11)):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 1.65
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.015
    brk.inputs["Color1"].default_value = (*c1, 1.0)
    brk.inputs["Color2"].default_value = (*c2, 1.0)
    brk.inputs["Mortar"].default_value = (0.09, 0.10, 0.12, 1.0)
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    return m

def make_tile_mat(name, c1=(0.82, 0.83, 0.84), c2=(0.76, 0.78, 0.80), scale=4.0, w_rat=1.0, h_rat=0.5):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Brick Width"].default_value = w_rat
    brk.inputs["Row Height"].default_value = h_rat
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Color1"].default_value = (*c1, 1.0)
    brk.inputs["Color2"].default_value = (*c2, 1.0)
    brk.inputs["Mortar"].default_value = (0.48, 0.48, 0.48, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.25
    return m

def make_floor_tile_mat(name, c1=(0.24, 0.26, 0.29), c2=(0.18, 0.20, 0.23), grout=(0.11, 0.12, 0.14), scale=7.0):
    """Grouted dark ceramic mosaic floor tile (XY plane -> zero blown-out white floor!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.035
    brk.inputs["Mortar Smooth"].default_value = 0.20
    brk.inputs["Color1"].default_value = (*c1, 1.0)
    brk.inputs["Color2"].default_value = (*c2, 1.0)
    brk.inputs["Mortar"].default_value = (*grout, 1.0)
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.36
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.16
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def build_materials(imgs):
    mats = {}
    mats["brick"]          = make_brick_mat("LAMB_Brick_Purdue", dark_shift=1.0)
    mats["brick_arena"]    = make_brick_mat("LAMB_Brick_Arena", dark_shift=1.35)
    mats["limestone"]      = make_limestone_mat("LAMB_Limestone_Indiana")
    mats["glass_block"]    = make_glass_block_mat("LAMB_Glass_Block")
    mats["glass_clear"]    = make_clear_glass_mat("LAMB_Glass_Clear")
    mats["glass_backboard"]= make_clear_glass_mat("LAMB_Glass_Backboard", tint=(0.94, 0.97, 1.0), fresnel_blend=0.07)
    mats["roof_metal"]     = make_standing_seam_metal_mat("LAMB_Roof_StandingSeam")
    mats["roof_flat"]      = make_simple_mat("LAMB_Roof_Membrane", (0.42, 0.43, 0.44), rough=0.84, spec=0.18)
    mats["skylight_glass"] = make_clear_glass_mat("LAMB_Skylight_Glass", tint=(0.76, 0.84, 0.92), fresnel_blend=0.28)
    mats["white_frame"]    = make_simple_mat("LAMB_Frame_White", (0.82, 0.81, 0.78), rough=0.40, spec=0.35)
    mats["bronze_metal"]   = make_simple_mat("LAMB_Metal_DarkBronze", (0.10, 0.095, 0.09), rough=0.36, metal=0.65)
    mats["steel_truss"]    = make_simple_mat("LAMB_Steel_Truss", (0.28, 0.30, 0.32), rough=0.48, metal=0.72)
    mats["steel_bright"]   = make_simple_mat("LAMB_Steel_Bright", (0.64, 0.66, 0.68), rough=0.32, metal=0.82)
    mats["chrome"]         = make_simple_mat("LAMB_Chrome", (0.82, 0.84, 0.86), rough=0.12, metal=0.95)
    mats["purdue_gold"]    = make_simple_mat("LAMB_Purdue_Gold", (0.72, 0.56, 0.24), rough=0.32, metal=0.55)
    mats["hoop_orange"]    = make_simple_mat("LAMB_Hoop_Orange", (0.90, 0.20, 0.02), rough=0.26, metal=0.45)
    mats["concrete"]       = make_simple_mat("LAMB_Concrete_Gray", (0.50, 0.49, 0.47), rough=0.82, spec=0.18)
    mats["plaster"]        = make_simple_mat("LAMB_Plaster_Cream", (0.76, 0.73, 0.67), rough=0.78, spec=0.16)
    mats["plaster_ceil"]   = make_simple_mat("LAMB_Ceiling_White", (0.84, 0.84, 0.82), rough=0.82, spec=0.14)
    mats["acoustic_deck"]  = make_simple_mat("LAMB_Acoustic_Deck", (0.68, 0.67, 0.64), rough=0.85, spec=0.15)
    mats["terrazzo"]       = make_terrazzo_mat("LAMB_Terrazzo_Lobby")
    mats["maple_gym"]      = make_maple_hardwood_mat("LAMB_Maple_Hardwood")
    mats["oak_wood"]       = make_simple_mat("LAMB_Wood_Oak", (0.20, 0.11, 0.05), rough=0.42, spec=0.28)
    mats["walnut_wood"]    = make_simple_mat("LAMB_Wood_Walnut", (0.11, 0.055, 0.025), rough=0.36, spec=0.32)
    mats["track_red"]      = make_track_rekortan_mat("LAMB_Track_Rekortan")
    mats["infield_dark"]   = make_simple_mat("LAMB_Infield_Charcoal", (0.11, 0.12, 0.13), rough=0.84, spec=0.14)
    mats["infield_turf"]   = make_simple_mat("LAMB_Infield_Turf", (0.09, 0.22, 0.10), rough=0.90, spec=0.10)
    mats["sand_pit"]       = make_simple_mat("LAMB_Sand_Pit", (0.60, 0.50, 0.34), rough=0.95, spec=0.05)
    mats["rope_tan"]       = make_simple_mat("LAMB_Rope_Hemp", (0.52, 0.41, 0.24), rough=0.92, spec=0.06)
    mats["paint_white"]    = make_simple_mat("LAMB_Paint_White", (0.90, 0.90, 0.88), rough=0.55, spec=0.20)
    mats["paint_gold"]     = make_simple_mat("LAMB_Paint_Gold", (0.68, 0.49, 0.14), rough=0.45, spec=0.25)
    mats["paint_black"]    = make_simple_mat("LAMB_Paint_Black", (0.04, 0.04, 0.05), rough=0.45, spec=0.25)
    mats["wrestle_mat"]    = make_simple_mat("LAMB_Wrestling_Mat", (0.055, 0.058, 0.068), rough=0.52, spec=0.26)
    mats["pad_gold"]       = make_simple_mat("LAMB_Pad_Gold", (0.52, 0.37, 0.12), rough=0.58, spec=0.22)
    mats["jump_mat_blue"]  = make_simple_mat("LAMB_Jump_Mat", (0.08, 0.14, 0.28), rough=0.64, spec=0.20)
    mats["carpet_dark"]    = make_carpet_tile_mat("LAMB_Carpet_Academic")
    mats["tile_wall"]      = make_tile_mat("LAMB_Tile_Subway", (0.68, 0.69, 0.68), (0.62, 0.64, 0.63), scale=3.8, w_rat=1.0, h_rat=0.48)
    mats["tile_floor"]     = make_floor_tile_mat("LAMB_Tile_Floor", (0.24, 0.26, 0.29), (0.18, 0.20, 0.23), (0.10, 0.11, 0.13), scale=7.0)
    mats["porcelain"]      = make_simple_mat("LAMB_Porcelain", (0.92, 0.92, 0.90), rough=0.14, spec=0.55)
    mats["locker_gray"]    = make_simple_mat("LAMB_Locker_Steel", (0.20, 0.22, 0.25), rough=0.38, metal=0.55)
    mats["fabric_chair"]   = make_simple_mat("LAMB_Fabric_Charcoal", (0.14, 0.15, 0.17), rough=0.88, spec=0.12)
    mats["whiteboard"]     = make_simple_mat("LAMB_Whiteboard", (0.88, 0.90, 0.91), rough=0.20, spec=0.40)
    mats["screen_blue"]    = make_simple_mat("LAMB_Screen_Data", (0.08, 0.24, 0.44), rough=0.18, emit=(0.14, 0.44, 0.78), emit_str=1.6)
    mats["screen_clock"]   = make_simple_mat("LAMB_Score_Clock", (0.08, 0.04, 0.02), rough=0.22, emit=(0.95, 0.35, 0.08), emit_str=2.4)
    mats["led_warm"]       = make_simple_mat("LAMB_LED_Warm", (1.0, 0.95, 0.86), rough=0.2, emit=(1.0, 0.92, 0.78), emit_str=7.5)
    mats["led_arena"]      = make_simple_mat("LAMB_LED_Arena", (0.98, 0.98, 1.0), rough=0.2, emit=(0.98, 0.97, 0.95), emit_str=11.0)
    mats["led_lantern"]    = make_simple_mat("LAMB_LED_Lantern", (1.0, 0.84, 0.52), rough=0.25, emit=(1.0, 0.78, 0.38), emit_str=4.5)
    mats["sign_plaque"]    = make_packed_sign_mat("LAMB_Sign_Plaque", imgs["plaque_lobby"], rough=0.30)
    mats["sign_spectator"] = make_packed_sign_mat("LAMB_Sign_Spectator", imgs["spectator_sign"], rough=0.42)
    mats["sign_scoreboard"]= make_packed_sign_mat("LAMB_Sign_Scoreboard", imgs["scoreboard"], rough=0.25, emit_str=2.2)
    mats["sign_wrestling"] = make_packed_sign_mat("LAMB_Sign_Wrestling", imgs["wrestling_banner"], rough=0.65)
    mats["sign_heritage"]  = make_packed_sign_mat("LAMB_Sign_Heritage", imgs["heritage_photo"], rough=0.35)
    mats["sign_motion_p"]  = make_packed_sign_mat("LAMB_Sign_MotionP", imgs["motion_p"], rough=0.40)
    return mats


# ============================================================================
# 4. CLEAN BMESH BUILDER HELPER (WITH EXACT UV & MATERIAL INDEX MANAGEMENT)
# ============================================================================
class MeshBuilder:
    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_idx = {}

    def _mi(self, key):
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats[key])
        return self.mat_idx[key]

    def _v(self, u, v, z):
        return self.bm.verts.new(W(u, v, z))

    def box(self, u0, u1, v0, v1, z0, z1, mat_key, face_mats=None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        fm = face_mats or {}
        vs = [
            self._v(u0, v0, z0), self._v(u1, v0, z0), self._v(u1, v1, z0), self._v(u0, v1, z0),
            self._v(u0, v0, z1), self._v(u1, v0, z1), self._v(u1, v1, z1), self._v(u0, v1, z1),
        ]
        specs = [
            ("bottom", (0, 3, 2, 1)), ("top", (4, 5, 6, 7)),
            ("south",  (0, 1, 5, 4)), ("north", (2, 3, 7, 6)),
            ("west",   (3, 0, 4, 7)), ("east",  (1, 2, 6, 5)),
        ]
        for fname, idxs in specs:
            mk = fm.get(fname, mat_key)
            if mk is None:
                continue
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self._mi(mk)
            except ValueError:
                pass

    def prism_poly(self, pts2, z0, z1, mat_side, mat_top=None, mat_bot=None):
        if len(pts2) < 3 or z1 <= z0 + 1e-5:
            return
        mt = mat_side if mat_top is None else mat_top
        vb = [self._v(u, v, z0) for u, v in pts2]
        vt = [self._v(u, v, z1) for u, v in pts2]
        n = len(pts2)
        if mt is not False:
            try:
                f = self.bm.faces.new(vt)
                f.material_index = self._mi(mt)
            except ValueError:
                pass
        if mat_bot not in (None, False):
            try:
                f = self.bm.faces.new(list(reversed(vb)))
                f.material_index = self._mi(mat_bot)
            except ValueError:
                pass
        if mat_side is not None:
            for i in range(n):
                j = (i + 1) % n
                try:
                    f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
                    f.material_index = self._mi(mat_side)
                except ValueError:
                    pass

    def ramp_v(self, u0, u1, v0, v1, z0_bot, z0_top, z1_bot, z1_top, mat_key, face_mats=None):
        fm = face_mats or {}
        vs = [
            self._v(u0, v0, z0_bot), self._v(u1, v0, z0_bot), self._v(u1, v1, z1_bot), self._v(u0, v1, z1_bot),
            self._v(u0, v0, z0_top), self._v(u1, v0, z0_top), self._v(u1, v1, z1_top), self._v(u0, v1, z1_top),
        ]
        specs = [
            ("bottom", (0, 3, 2, 1)), ("top", (4, 5, 6, 7)),
            ("south",  (0, 1, 5, 4)), ("north", (2, 3, 7, 6)),
            ("west",   (3, 0, 4, 7)), ("east",  (1, 2, 6, 5)),
        ]
        for fname, idxs in specs:
            mk = fm.get(fname, mat_key)
            if mk is None:
                continue
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self._mi(mk)
            except ValueError:
                pass

    def ramp_u(self, u0, u1, v0, v1, z0_bot, z0_top, z1_bot, z1_top, mat_key, face_mats=None):
        fm = face_mats or {}
        vs = [
            self._v(u0, v0, z0_bot), self._v(u1, v0, z1_bot), self._v(u1, v1, z1_bot), self._v(u0, v1, z0_bot),
            self._v(u0, v0, z0_top), self._v(u1, v0, z1_top), self._v(u1, v1, z1_top), self._v(u0, v1, z0_top),
        ]
        specs = [
            ("bottom", (0, 3, 2, 1)), ("top", (4, 5, 6, 7)),
            ("south",  (0, 1, 5, 4)), ("north", (2, 3, 7, 6)),
            ("west",   (3, 0, 4, 7)), ("east",  (1, 2, 6, 5)),
        ]
        for fname, idxs in specs:
            mk = fm.get(fname, mat_key)
            if mk is None:
                continue
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self._mi(mk)
            except ValueError:
                pass

    def quad(self, p0, p1, p2, p3, mat_key, uv=False):
        vs = [self._v(*p) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
            f.material_index = self._mi(mat_key)
            if uv:
                uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
                for lp, c in zip(f.loops, uvs):
                    lp[self.uv_layer].uv = c
        except ValueError:
            pass

    def cylinder(self, cu, cv, z0, z1, r, mat_key, segs=16, cap_bot=True, cap_top=True):
        vb = [self._v(cu + r * math.cos(2 * math.pi * k / segs), cv + r * math.sin(2 * math.pi * k / segs), z0) for k in range(segs)]
        vt = [self._v(cu + r * math.cos(2 * math.pi * k / segs), cv + r * math.sin(2 * math.pi * k / segs), z1) for k in range(segs)]
        mi = self._mi(mat_key)
        for k in range(segs):
            kn = (k + 1) % segs
            f = self.bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
            f.material_index = mi
        if cap_top:
            f = self.bm.faces.new(vt); f.material_index = mi
        if cap_bot:
            f = self.bm.faces.new(list(reversed(vb))); f.material_index = mi

    def finalize(self, coll):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for mat in self.mat_list:
            me.materials.append(mat)
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        return obj


# ============================================================================
# 5. ARCHITECTURAL COMPONENT HELPERS (ART DECO PILASTERS, DOORS, STAIRS, TRACK)
# ============================================================================
def add_art_deco_pilaster_ns(mb, u_ctr, v_face, face_sign, z0, z_top, width=1.12, depth=0.38, mat_key="limestone"):
    """Fluted 3-step Art Deco Indiana limestone pilaster projecting in +v (face_sign=+1) or -v (face_sign=-1)."""
    hw = 0.5 * width
    # Base plinth projection
    if face_sign > 0:
        mb.box(u_ctr - hw, u_ctr + hw, v_face, v_face + depth * 0.60, z0, z_top - 0.35, mat_key)
        mb.box(u_ctr - hw * 0.72, u_ctr + hw * 0.72, v_face + depth * 0.60, v_face + depth * 0.85, z0, z_top - 0.16, mat_key)
        mb.box(u_ctr - hw * 0.40, u_ctr + hw * 0.40, v_face + depth * 0.85, v_face + depth, z0, z_top, mat_key)
    else:
        mb.box(u_ctr - hw, u_ctr + hw, v_face - depth * 0.60, v_face, z0, z_top - 0.35, mat_key)
        mb.box(u_ctr - hw * 0.72, u_ctr + hw * 0.72, v_face - depth * 0.85, v_face - depth * 0.60, z0, z_top - 0.16, mat_key)
        mb.box(u_ctr - hw * 0.40, u_ctr + hw * 0.40, v_face - depth, v_face - depth * 0.85, z0, z_top, mat_key)

def add_art_deco_pilaster_ew(mb, u_face, face_sign, v_ctr, z0, z_top, width=1.18, depth=0.40, mat_key="limestone"):
    """Fluted 3-step Art Deco Indiana limestone pilaster projecting in +u (East) or -u (West)."""
    hw = 0.5 * width
    if face_sign > 0:
        mb.box(u_face, u_face + depth * 0.60, v_ctr - hw, v_ctr + hw, z0, z_top - 0.40, mat_key)
        mb.box(u_face + depth * 0.60, u_face + depth * 0.85, v_ctr - hw * 0.72, v_ctr + hw * 0.72, z0, z_top - 0.18, mat_key)
        mb.box(u_face + depth * 0.85, u_face + depth, v_ctr - hw * 0.38, v_ctr + hw * 0.38, z0, z_top, mat_key)
    else:
        mb.box(u_face - depth * 0.60, u_face, v_ctr - hw, v_ctr + hw, z0, z_top - 0.40, mat_key)
        mb.box(u_face - depth * 0.85, u_face - depth * 0.60, v_ctr - hw * 0.72, v_ctr + hw * 0.72, z0, z_top - 0.18, mat_key)
        mb.box(u_face - depth, u_face - depth * 0.85, v_ctr - hw * 0.38, v_ctr + hw * 0.38, z0, z_top, mat_key)

def add_spectator_double_door_ew(glz_mb, u_door, v_ctr, z0=0.36, width=1.94, height=2.38, face_sign=1):
    """Dark charcoal/anodized-bronze Art Deco storefront double spectator doors w/ narrow vertical glass lites & dark transom."""
    hw = 0.5 * width
    z_door_top = z0 + height - 0.36  # leaves 0.36 m dark glazed transom band at top!
    # Outer dark anodized bronze storefront frame (inset cleanly inside stone opening -> ZERO SAT!)
    glz_mb.box(u_door - 0.085, u_door + 0.085, v_ctr - hw + 0.015, v_ctr - hw + 0.085, z0, z0 + height, "bronze_metal")
    glz_mb.box(u_door - 0.085, u_door + 0.085, v_ctr + hw - 0.085, v_ctr + hw - 0.015, z0, z0 + height, "bronze_metal")
    glz_mb.box(u_door - 0.085, u_door + 0.085, v_ctr - hw + 0.085, v_ctr + hw - 0.085, z0 + height - 0.07, z0 + height, "bronze_metal")
    # Dark transom bar separating door leaves from upper dark transom glazing
    glz_mb.box(u_door - 0.085, u_door + 0.085, v_ctr - hw + 0.085, v_ctr + hw - 0.085, z_door_top, z_door_top + 0.065, "bronze_metal")
    glz_mb.box(u_door - 0.03, u_door + 0.03, v_ctr - 0.025, v_ctr + 0.025, z_door_top + 0.065, z0 + height - 0.07, "bronze_metal")
    glz_mb.box(u_door - 0.006, u_door + 0.006, v_ctr - hw + 0.09, v_ctr + hw - 0.09, z_door_top + 0.07, z0 + height - 0.075, "glass_clear",
               face_mats={"top": None, "bottom": None, "north": None, "south": None})
    # Two dark storefront door leaves with tall narrow vertical glass lites
    for sgn in (-1, 1):
        va = v_ctr + (0.014 if sgn > 0 else -(hw - 0.092))
        vb = v_ctr + ((hw - 0.092) if sgn > 0 else -0.014)
        vm = 0.5 * (va + vb)
        # Dark anodized kickplate, vertical stiles & top rail
        glz_mb.box(u_door - 0.038, u_door + 0.038, va, vb, z0 + 0.015, z0 + 0.36, "bronze_metal")
        glz_mb.box(u_door - 0.038, u_door + 0.038, va, va + 0.085, z0 + 0.36, z_door_top - 0.01, "bronze_metal")
        glz_mb.box(u_door - 0.038, u_door + 0.038, vb - 0.085, vb, z0 + 0.36, z_door_top - 0.01, "bronze_metal")
        glz_mb.box(u_door - 0.038, u_door + 0.038, va + 0.085, vb - 0.085, z_door_top - 0.11, z_door_top - 0.01, "bronze_metal")
        # Single vertical slim center mullion -> 2 tall narrow architectural vertical glass lites per leaf!
        glz_mb.box(u_door - 0.024, u_door + 0.024, vm - 0.018, vm + 0.018, z0 + 0.36, z_door_top - 0.11, "bronze_metal")
        # Horizontal mid lock-rail bar
        glz_mb.box(u_door - 0.024, u_door + 0.024, va + 0.085, vb - 0.085, z0 + 0.96, z0 + 1.03, "bronze_metal")
        # Clear architectural glass inside leaf (edges None -> ZERO SAT!)
        glz_mb.box(u_door - 0.006, u_door + 0.006, va + 0.09, vb - 0.09, z0 + 0.37, z_door_top - 0.12, "glass_clear",
                   face_mats={"top": None, "bottom": None, "north": None, "south": None})
        # Satin chrome horizontal panic push-bar
        hx = u_door + face_sign * 0.068
        glz_mb.box(hx - 0.016, hx + 0.016, va + 0.12, vb - 0.12, z0 + 0.97, z0 + 1.02, "chrome")
        glz_mb.box(min(u_door, hx), max(u_door, hx), va + 0.12, va + 0.16, z0 + 0.97, z0 + 1.02, "bronze_metal")
        glz_mb.box(min(u_door, hx), max(u_door, hx), vb - 0.16, vb - 0.12, z0 + 0.97, z0 + 1.02, "bronze_metal")

def add_lantern_ew(glz_mb, u_wall, v_ctr, z_ctr, face_sign=1):
    """Open-frame dark wrought-iron Art Deco cage lantern on stepped swan-neck bronze bracket."""
    u_c = u_wall + face_sign * 0.28
    # Wall rosette backplate + curved/stepped iron bracket arm + hanging stem
    glz_mb.box(u_wall, u_wall + face_sign * 0.04 if face_sign > 0 else u_wall, v_ctr - 0.05, v_ctr + 0.05, z_ctr + 0.18, z_ctr + 0.44, "bronze_metal") if face_sign > 0 else glz_mb.box(u_wall - 0.04, u_wall, v_ctr - 0.05, v_ctr + 0.05, z_ctr + 0.18, z_ctr + 0.44, "bronze_metal")
    glz_mb.box(min(u_wall, u_c), max(u_wall, u_c), v_ctr - 0.022, v_ctr + 0.022, z_ctr + 0.34, z_ctr + 0.38, "bronze_metal")
    glz_mb.cylinder(u_c, v_ctr, z_ctr + 0.24, z_ctr + 0.36, 0.018, "bronze_metal", 8)
    # Stepped Art Deco pagoda hood cap + bottom cage frame & finial
    glz_mb.box(u_c - 0.145, u_c + 0.145, v_ctr - 0.145, v_ctr + 0.145, z_ctr + 0.17, z_ctr + 0.21, "bronze_metal")
    glz_mb.box(u_c - 0.095, u_c + 0.095, v_ctr - 0.095, v_ctr + 0.095, z_ctr + 0.21, z_ctr + 0.25, "bronze_metal")
    glz_mb.box(u_c - 0.125, u_c + 0.125, v_ctr - 0.125, v_ctr + 0.125, z_ctr - 0.23, z_ctr - 0.18, "bronze_metal")
    glz_mb.cylinder(u_c, v_ctr, z_ctr - 0.30, z_ctr - 0.23, 0.028, "bronze_metal", 8)
    # 4 distinct outer wrought-iron corner cage bars + horizontal mid ring framing recessed warm amber glass
    for du_c in (-0.115, 0.115):
        for dv_c in (-0.115, 0.115):
            glz_mb.box(u_c + du_c - 0.014, u_c + du_c + 0.014, v_ctr + dv_c - 0.014, v_ctr + dv_c + 0.014, z_ctr - 0.18, z_ctr + 0.17, "bronze_metal")
    glz_mb.box(u_c - 0.125, u_c + 0.125, v_ctr - 0.125, v_ctr - 0.105, z_ctr - 0.015, z_ctr + 0.015, "bronze_metal")
    glz_mb.box(u_c - 0.125, u_c + 0.125, v_ctr + 0.105, v_ctr + 0.125, z_ctr - 0.015, z_ctr + 0.015, "bronze_metal")
    glz_mb.box(u_c - 0.125, u_c - 0.105, v_ctr - 0.105, v_ctr + 0.105, z_ctr - 0.015, z_ctr + 0.015, "bronze_metal")
    glz_mb.box(u_c + 0.105, u_c + 0.125, v_ctr - 0.105, v_ctr + 0.105, z_ctr - 0.015, z_ctr + 0.015, "bronze_metal")
    # Recessed warm amber frosted glass core inside wrought-iron cage
    glz_mb.cylinder(u_c, v_ctr, z_ctr - 0.17, z_ctr + 0.16, 0.072, "led_lantern", 12)

def add_lantern_ns(glz_mb, u_ctr, v_wall, z_ctr, face_sign=-1):
    """Open-frame dark wrought-iron Art Deco cage lantern on South pavilion pilasters."""
    v_c = v_wall + face_sign * 0.28
    glz_mb.box(u_ctr - 0.05, u_ctr + 0.05, min(v_wall, v_wall + face_sign * 0.04), max(v_wall, v_wall + face_sign * 0.04), z_ctr + 0.18, z_ctr + 0.44, "bronze_metal")
    glz_mb.box(u_ctr - 0.022, u_ctr + 0.022, min(v_wall, v_c), max(v_wall, v_c), z_ctr + 0.34, z_ctr + 0.38, "bronze_metal")
    glz_mb.cylinder(u_ctr, v_c, z_ctr + 0.24, z_ctr + 0.36, 0.018, "bronze_metal", 8)
    glz_mb.box(u_ctr - 0.145, u_ctr + 0.145, v_c - 0.145, v_c + 0.145, z_ctr + 0.17, z_ctr + 0.21, "bronze_metal")
    glz_mb.box(u_ctr - 0.095, u_ctr + 0.095, v_c - 0.095, v_c + 0.095, z_ctr + 0.21, z_ctr + 0.25, "bronze_metal")
    glz_mb.box(u_ctr - 0.125, u_ctr + 0.125, v_c - 0.125, v_c + 0.125, z_ctr - 0.23, z_ctr - 0.18, "bronze_metal")
    glz_mb.cylinder(u_ctr, v_c, z_ctr - 0.30, z_ctr - 0.23, 0.028, "bronze_metal", 8)
    for du_c in (-0.115, 0.115):
        for dv_c in (-0.115, 0.115):
            glz_mb.box(u_ctr + du_c - 0.014, u_ctr + du_c + 0.014, v_c + dv_c - 0.014, v_c + dv_c + 0.014, z_ctr - 0.18, z_ctr + 0.17, "bronze_metal")
    glz_mb.box(u_ctr - 0.125, u_ctr + 0.125, v_c - 0.125, v_c - 0.105, z_ctr - 0.015, z_ctr + 0.015, "bronze_metal")
    glz_mb.box(u_ctr - 0.125, u_ctr + 0.125, v_c + 0.105, v_c + 0.125, z_ctr - 0.015, z_ctr + 0.015, "bronze_metal")
    glz_mb.box(u_ctr - 0.125, u_ctr - 0.105, v_c - 0.105, v_c + 0.105, z_ctr - 0.015, z_ctr + 0.015, "bronze_metal")
    glz_mb.box(u_ctr + 0.105, u_ctr + 0.125, v_c - 0.105, v_c + 0.105, z_ctr - 0.015, z_ctr + 0.015, "bronze_metal")
    glz_mb.cylinder(u_ctr, v_c, z_ctr - 0.17, z_ctr + 0.16, 0.072, "led_lantern", 12)

def add_industrial_window_ns(glz_mb, u0, u1, v_ctr, z0, z1, n_bays=4, frame_mat="white_frame"):
    """Multi-pane 1937 industrial steel sash window ribbon along E-W wall (South Headhouse & Pavilion)."""
    glz_mb.box(u0 + 0.01, u1 - 0.01, v_ctr - 0.06, v_ctr + 0.06, z0 + 0.01, z0 + 0.06, frame_mat)
    glz_mb.box(u0 + 0.01, u1 - 0.01, v_ctr - 0.06, v_ctr + 0.06, z1 - 0.06, z1 - 0.01, frame_mat)
    glz_mb.box(u0 + 0.01, u0 + 0.06, v_ctr - 0.06, v_ctr + 0.06, z0 + 0.06, z1 - 0.06, frame_mat)
    glz_mb.box(u1 - 0.06, u1 - 0.01, v_ctr - 0.06, v_ctr + 0.06, z0 + 0.06, z1 - 0.06, frame_mat)
    # Vertical mullions & 2 horizontal muntins
    for k in range(1, n_bays):
        um = u0 + k * ((u1 - u0) / n_bays)
        glz_mb.box(um - 0.025, um + 0.025, v_ctr - 0.045, v_ctr + 0.045, z0 + 0.06, z1 - 0.06, frame_mat)
    for frac in (0.33, 0.67):
        zm = z0 + frac * (z1 - z0)
        glz_mb.box(u0 + 0.06, u1 - 0.06, v_ctr - 0.03, v_ctr + 0.03, zm - 0.018, zm + 0.018, frame_mat)
    # Continuous clear glazing plane cleanly inside frame (edges None -> ZERO SAT!)
    glz_mb.box(u0 + 0.068, u1 - 0.068, v_ctr - 0.008, v_ctr + 0.008, z0 + 0.068, z1 - 0.068, "glass_clear",
               face_mats={"top": None, "bottom": None, "east": None, "west": None})

def add_industrial_window_ew(glz_mb, u_ctr, v0, v1, z0, z1, n_bays=4, frame_mat="white_frame"):
    """Multi-pane 1937 industrial steel sash window ribbon along N-S wall (East & West Headhouse)."""
    glz_mb.box(u_ctr - 0.06, u_ctr + 0.06, v0 + 0.01, v1 - 0.01, z0 + 0.01, z0 + 0.06, frame_mat)
    glz_mb.box(u_ctr - 0.06, u_ctr + 0.06, v0 + 0.01, v1 - 0.01, z1 - 0.06, z1 - 0.01, frame_mat)
    glz_mb.box(u_ctr - 0.06, u_ctr + 0.06, v0 + 0.01, v0 + 0.06, z0 + 0.06, z1 - 0.06, frame_mat)
    glz_mb.box(u_ctr - 0.06, u_ctr + 0.06, v1 - 0.06, v1 - 0.01, z0 + 0.06, z1 - 0.06, frame_mat)
    for k in range(1, n_bays):
        vm = v0 + k * ((v1 - v0) / n_bays)
        glz_mb.box(u_ctr - 0.045, u_ctr + 0.045, vm - 0.025, vm + 0.025, z0 + 0.06, z1 - 0.06, frame_mat)
    for frac in (0.33, 0.67):
        zm = z0 + frac * (z1 - z0)
        glz_mb.box(u_ctr - 0.03, u_ctr + 0.03, v0 + 0.06, v1 - 0.06, zm - 0.018, zm + 0.018, frame_mat)
    glz_mb.box(u_ctr - 0.008, u_ctr + 0.008, v0 + 0.068, v1 - 0.068, z0 + 0.068, z1 - 0.068, "glass_clear",
               face_mats={"top": None, "bottom": None, "north": None, "south": None})

def add_interior_window_casing_ns(int_mb, u0, u1, v_wall_in, z0, z1, sill_mat="oak_wood"):
    """Crisp interior plaster reveal liner + oak sill board & painted casing around E-W window (ZERO raw brick indoors!)."""
    # Window frame sits at v_wall_in - 0.22 +- 0.06 (so interior reveal runs v_wall_in - 0.155 .. v_wall_in + 0.06)
    va, vb = v_wall_in - 0.152, v_wall_in + 0.068
    # Oak interior window sill projecting cleanly inside room
    int_mb.box(u0 - 0.06, u1 + 0.06, va, vb + 0.055, z0 - 0.045, z0 + 0.012, sill_mat)
    # Top head reveal liner + left & right jamb reveal liners (tucked 8mm off exterior masonry -> ZERO SAT!)
    int_mb.box(u0 + 0.012, u1 - 0.012, va, vb, z1 - 0.012, z1 + 0.028, "white_frame")
    int_mb.box(u0 + 0.012, u0 + 0.052, va, vb, z0 + 0.014, z1 - 0.014, "white_frame")
    int_mb.box(u1 - 0.052, u1 - 0.012, va, vb, z0 + 0.014, z1 - 0.014, "white_frame")
    # Interior face trim casing frame (proud of interior plaster liner at v_wall_in + 0.06!)
    int_mb.box(u0 - 0.05, u1 + 0.05, vb, vb + 0.022, z1 - 0.01, z1 + 0.075, "white_frame")
    int_mb.box(u0 - 0.05, u0 + 0.04, vb, vb + 0.022, z0 + 0.014, z1 - 0.012, "white_frame")
    int_mb.box(u1 - 0.04, u1 + 0.05, vb, vb + 0.022, z0 + 0.014, z1 - 0.012, "white_frame")

def add_interior_window_casing_ew(int_mb, u_wall_in, sgn_in, v0, v1, z0, z1, sill_mat="oak_wood"):
    """Crisp interior reveal liner + oak sill board & painted casing around N-S window (sgn_in=+1 West wall, -1 East wall)."""
    if sgn_in > 0:
        ua, ub = u_wall_in - 0.152, u_wall_in + 0.068
        s_a, s_b = ua, ub + 0.055
        c_a, c_b = ub, ub + 0.022
    else:
        ua, ub = u_wall_in - 0.068, u_wall_in + 0.152
        s_a, s_b = ua - 0.055, ub
        c_a, c_b = ua - 0.022, ua
    int_mb.box(s_a, s_b, v0 - 0.06, v1 + 0.06, z0 - 0.045, z0 + 0.012, sill_mat)
    int_mb.box(ua, ub, v0 + 0.012, v1 - 0.012, z1 - 0.012, z1 + 0.028, "white_frame")
    int_mb.box(ua, ub, v0 + 0.012, v0 + 0.052, z0 + 0.014, z1 - 0.014, "white_frame")
    int_mb.box(ua, ub, v1 - 0.052, v1 - 0.012, z0 + 0.014, z1 - 0.014, "white_frame")
    int_mb.box(c_a, c_b, v0 - 0.05, v1 + 0.05, z1 - 0.01, z1 + 0.075, "white_frame")
    int_mb.box(c_a, c_b, v0 - 0.05, v0 + 0.04, z0 + 0.014, z1 - 0.012, "white_frame")
    int_mb.box(c_a, c_b, v1 - 0.04, v1 + 0.05, z0 + 0.014, z1 - 0.012, "white_frame")

def add_framed_double_door_ns(glz_mb, u_ctr, v_ctr, z_fl, width=2.56, height=2.55, leaf_mat="oak_wood"):
    """Framed interior double oak/vision-lite athletic doors along an E-W partition wall."""
    hw = 0.5 * width
    # Outer jambs & header casing
    glz_mb.box(u_ctr - hw, u_ctr - hw + 0.08, v_ctr - 0.11, v_ctr + 0.11, z_fl + 0.01, z_fl + height, leaf_mat)
    glz_mb.box(u_ctr + hw - 0.08, u_ctr + hw, v_ctr - 0.11, v_ctr + 0.11, z_fl + 0.01, z_fl + height, leaf_mat)
    glz_mb.box(u_ctr - hw + 0.08, u_ctr + hw - 0.08, v_ctr - 0.11, v_ctr + 0.11, z_fl + height - 0.08, z_fl + height, leaf_mat)
    # Two oak door leaves with recessed narrow vision-lite glass windows & chrome push-bars!
    for sgn in (-1, 1):
        ua = u_ctr + (0.012 if sgn > 0 else -(hw - 0.09))
        ub = u_ctr + ((hw - 0.09) if sgn > 0 else -0.012)
        um = 0.5 * (ua + ub)
        glz_mb.box(ua, ub, v_ctr - 0.032, v_ctr + 0.032, z_fl + 0.015, z_fl + 1.05, leaf_mat)
        glz_mb.box(ua, ub, v_ctr - 0.032, v_ctr + 0.032, z_fl + 2.22, z_fl + height - 0.09, leaf_mat)
        glz_mb.box(ua, um - 0.14, v_ctr - 0.032, v_ctr + 0.032, z_fl + 1.05, z_fl + 2.22, leaf_mat)
        glz_mb.box(um + 0.14, ub, v_ctr - 0.032, v_ctr + 0.032, z_fl + 1.05, z_fl + 2.22, leaf_mat)
        glz_mb.box(um - 0.135, um + 0.135, v_ctr - 0.008, v_ctr + 0.008, z_fl + 1.06, z_fl + 2.21, "glass_clear",
                   face_mats={"top": None, "bottom": None, "east": None, "west": None})
        # Brushed steel kickplate & chrome push-bar on both faces
        glz_mb.box(ua + 0.04, ub - 0.04, v_ctr - 0.038, v_ctr - 0.033, z_fl + 0.02, z_fl + 0.24, "steel_bright")
        glz_mb.box(ua + 0.04, ub - 0.04, v_ctr + 0.033, v_ctr + 0.038, z_fl + 0.02, z_fl + 0.24, "steel_bright")
        glz_mb.box(ua + 0.10, ub - 0.10, v_ctr - 0.072, v_ctr - 0.048, z_fl + 0.94, z_fl + 0.99, "chrome")
        glz_mb.box(ua + 0.10, ub - 0.10, v_ctr + 0.048, v_ctr + 0.072, z_fl + 0.94, z_fl + 0.99, "chrome")

def add_trestle_table(furn_mb, cu, cv, z_fl, length=7.20, depth=0.84, height=0.78, n_trestles=4):
    """Sturdy 4-leg dark steel trestle classroom/conference table with crossbars & oak modesty apron."""
    hl, hd = 0.5 * length, 0.5 * depth
    # Beveled oak tabletop + under-edge dark steel apron rail
    furn_mb.box(cu - hl, cu + hl, cv - hd, cv + hd, z_fl + height - 0.055, z_fl + height, "oak_wood")
    furn_mb.box(cu - hl + 0.14, cu + hl - 0.14, cv + hd - 0.09, cv + hd - 0.055, z_fl + height - 0.34, z_fl + height - 0.06, "oak_wood")
    # Horizontal under-frame longitudinal steel beam
    furn_mb.box(cu - hl + 0.16, cu + hl - 0.16, cv - 0.03, cv + 0.03, z_fl + height - 0.12, z_fl + height - 0.06, "bronze_metal")
    # Trestle leg pairs (each has front & back vertical leg + bottom foot crossbar!)
    for k in range(n_trestles):
        tx = (cu - hl + 0.24) + k * ((length - 0.48) / max(1, n_trestles - 1))
        furn_mb.box(tx - 0.026, tx + 0.026, cv - hd + 0.10, cv + hd - 0.10, z_fl + 0.025, z_fl + 0.065, "bronze_metal", face_mats={"bottom": None})
        furn_mb.box(tx - 0.024, tx + 0.024, cv - hd + 0.14, cv - hd + 0.19, z_fl + 0.065, z_fl + height - 0.06, "bronze_metal")
        furn_mb.box(tx - 0.024, tx + 0.024, cv + hd - 0.19, cv + hd - 0.14, z_fl + 0.065, z_fl + height - 0.06, "bronze_metal")

def add_av_lectern(furn_mb, cu, cv, z_fl, facing_south=True):
    """Profiled multi-part Purdue AV instructor lectern w/ recessed pedestal, angled oak top, monitor & mic."""
    # Recessed dark steel base plinth + sculpted oak pedestal cabinet
    furn_mb.box(cu - 0.44, cu + 0.44, cv - 0.34, cv + 0.34, z_fl + 0.025, z_fl + 0.10, "bronze_metal", face_mats={"bottom": None})
    furn_mb.box(cu - 0.40, cu + 0.40, cv - 0.28, cv + 0.28, z_fl + 0.10, z_fl + 0.96, "oak_wood")
    # Decorative Purdue gold front vertical trim panel on front face
    vf = (cv - 0.295) if facing_south else (cv + 0.285)
    furn_mb.box(cu - 0.24, cu + 0.24, vf, vf + 0.015, z_fl + 0.26, z_fl + 0.86, "walnut_wood")
    furn_mb.box(cu - 0.16, cu + 0.16, vf - (0.008 if facing_south else -0.015), vf + (0.002 if facing_south else 0.025), z_fl + 0.62, z_fl + 0.78, "purdue_gold")
    # Angled sloped reading top + side privacy cheeks + AV touch-panel monitor & chrome gooseneck mic
    furn_mb.ramp_v(cu - 0.48, cu + 0.48, cv - 0.34, cv + 0.34, z_fl + 0.96, z_fl + 1.06, z_fl + 0.96, z_fl + 1.15, "oak_wood")
    furn_mb.box(cu - 0.24, cu + 0.24, cv + 0.04, cv + 0.10, z_fl + 1.13, z_fl + 1.44, "bronze_metal")
    furn_mb.box(cu - 0.21, cu + 0.21, cv + 0.102, cv + 0.112, z_fl + 1.16, z_fl + 1.41, "screen_blue")
    furn_mb.cylinder(cu + 0.34, cv - 0.14, z_fl + 1.04, z_fl + 1.38, 0.009, "chrome", 8)

def add_arched_steel_girder(struct_mb, u_ctr, v_s, v_n, z_base=0.08, flange_w=0.56):
    """
    Monumental 1937 solid-web riveted steel plate-girder arch spanning column-free N-S inside Lambert Fieldhouse
    (1:1 matched to wiki_01_interior_1938.jpg!).
    """
    # Arch centerline: rises steeply from concrete haunch piers at v_s+0.55 & v_n-0.55,
    # sweeps smoothly inward & upward into the pitched gable crown below Z_FH_RIDGE - 0.45!
    pts_outer = []
    pts_inner = []
    n_seg = 18
    # Build symmetric curve from South haunch -> crown -> North haunch
    v_a = v_s + 0.55
    v_b = v_n - 0.55
    v_mid = 0.5 * (v_a + v_b)
    half_w = 0.5 * (v_b - v_a)
    for k in range(n_seg + 1):
        t = -1.0 + 2.0 * k / n_seg  # -1 = South, 0 = Center Ridge, +1 = North
        v_p = v_mid + t * half_w
        # Outer edge hugs roof underside cleanly (-0.28m below roof surface)
        if abs(t) > 0.78:
            # Steep haunch curving down to floor gallery wall
            f_h = (abs(t) - 0.78) / 0.22
            z_out = (Z_FH_EAVE - 0.35) - f_h * 7.8
            z_in  = z_out - (1.25 + 0.55 * (1.0 - f_h))
            v_in  = v_p - (1.0 if t > 0 else -1.0) * (1.15 * f_h + 0.25)
        else:
            # Sweeping pitched gable arch crown
            frac = 1.0 - abs(t) / 0.78
            z_out = (Z_FH_EAVE - 0.35) + frac * ((Z_FH_RIDGE - 0.35) - (Z_FH_EAVE - 0.35))
            # Smooth vaulted soffit depth: deeper at knees (1.65 m), sleeker at ridge (1.05 m)
            depth = 1.05 + 0.65 * (1.0 - frac) ** 1.3
            z_in  = z_out - depth
            v_in  = v_p
        pts_outer.append((v_p, z_out))
        pts_inner.append((v_in, z_in))

    hw = 0.5 * flange_w
    web_hw = 0.12
    for k in range(n_seg):
        v0o, z0o = pts_outer[k]; v1o, z1o = pts_outer[k + 1]
        v0i, z0i = pts_inner[k]; v1i, z1i = pts_inner[k + 1]
        # Solid steel web plate between inner & outer chord
        vs = [
            struct_mb._v(u_ctr - web_hw, v0i, z0i), struct_mb._v(u_ctr + web_hw, v0i, z0i),
            struct_mb._v(u_ctr + web_hw, v1i, z1i), struct_mb._v(u_ctr - web_hw, v1i, z1i),
            struct_mb._v(u_ctr - web_hw, v0o, z0o), struct_mb._v(u_ctr + web_hw, v0o, z0o),
            struct_mb._v(u_ctr + web_hw, v1o, z1o), struct_mb._v(u_ctr - web_hw, v1o, z1o),
        ]
        mi = struct_mb._mi("steel_truss")
        for idxs in [(0,1,2,3), (4,7,6,5), (3,2,6,7), (0,4,5,1), (0,3,7,4), (1,5,6,2)]:
            try:
                f = struct_mb.bm.faces.new([vs[i] for i in idxs])
                f.material_index = mi
            except ValueError:
                pass
        # Heavy bottom riveted steel flange bar (10mm offset clear of web -> ZERO same-mat SAT!)
        vsf = [
            struct_mb._v(u_ctr - hw, v0i, z0i - 0.11), struct_mb._v(u_ctr + hw, v0i, z0i - 0.11),
            struct_mb._v(u_ctr + hw, v1i, z1i - 0.11), struct_mb._v(u_ctr - hw, v1i, z1i - 0.11),
            struct_mb._v(u_ctr - hw, v0i, z0i - 0.01), struct_mb._v(u_ctr + hw, v0i, z0i - 0.01),
            struct_mb._v(u_ctr + hw, v1i, z1i - 0.01), struct_mb._v(u_ctr - hw, v1i, z1i - 0.01),
        ]
        for idxs in [(0,1,2,3), (4,7,6,5), (0,3,7,4), (1,5,6,2)]:
            try:
                f = struct_mb.bm.faces.new([vsf[i] for i in idxs])
                f.material_index = mi
            except ValueError:
                pass
    # Concrete base haunch pedestals supporting arch legs at North & South walls
    struct_mb.box(u_ctr - 0.45, u_ctr + 0.45, v_s + 0.40, v_s + 1.80, z_base + 0.01, 6.80, "concrete")
    struct_mb.box(u_ctr - 0.45, u_ctr + 0.45, v_n - 1.80, v_n - 0.40, z_base + 0.01, 6.80, "concrete")

def add_oval_ring(mb, cu, cv, straight_half, r_in, r_out, z0, z1, mat_key, segs_turn=24):
    """Exact smooth stadium-oval ring (for 200m 6-lane Rekortan track & crisp white lane lines, bottom=None -> ZERO SAT!)."""
    pts_in = []
    pts_out = []
    # East semicircle (theta: -pi/2 -> +pi/2)
    for k in range(segs_turn + 1):
        a = -0.5 * math.pi + math.pi * k / segs_turn
        pts_in.append((cu + straight_half + r_in * math.cos(a), cv + r_in * math.sin(a)))
        pts_out.append((cu + straight_half + r_out * math.cos(a), cv + r_out * math.sin(a)))
    # West semicircle (theta: +pi/2 -> 3*pi/2)
    for k in range(segs_turn + 1):
        a = 0.5 * math.pi + math.pi * k / segs_turn
        pts_in.append((cu - straight_half + r_in * math.cos(a), cv + r_in * math.sin(a)))
        pts_out.append((cu - straight_half + r_out * math.cos(a), cv + r_out * math.sin(a)))

    n = len(pts_in)
    mi = mb._mi(mat_key)
    vi_t = [mb._v(u, v, z1) for u, v in pts_in]
    vo_t = [mb._v(u, v, z1) for u, v in pts_out]
    vi_b = [mb._v(u, v, z0) for u, v in pts_in]
    vo_b = [mb._v(u, v, z0) for u, v in pts_out]
    for i in range(n):
        j = (i + 1) % n
        # Top face + inner & outer edge rims (bottom omitted -> zero SAT with floor below!)
        for quad_vs in [
            [vi_t[i], vo_t[i], vo_t[j], vi_t[j]],
            [vo_b[i], vo_b[j], vo_t[j], vo_t[i]],
            [vi_b[j], vi_b[i], vi_t[i], vi_t[j]],
        ]:
            try:
                f = mb.bm.faces.new(quad_vs)
                f.material_index = mi
            except ValueError:
                pass

def add_switchback_stair(mb, u0, u1, v0, v1, z_levels):
    """Code-compliant concrete/terrazzo switchback stairwell w/ smooth soffits, dense balusters, wall rails & top-floor guardrails."""
    um = 0.5 * (u0 + u1)
    v_f0 = v0 + 1.10
    v_f1 = v1 - 1.10
    for li in range(len(z_levels) - 1):
        za, zb = z_levels[li], z_levels[li + 1]
        zm = 0.5 * (za + zb)
        n_steps = 10
        dz = (zm - za) / n_steps
        dv = (v_f1 - v_f0) / n_steps
        # Flight 1 (West u0..um-0.06, climbs South -> North)
        mb.ramp_v(u0 + 0.048, um - 0.068, v_f0 + 0.008, v_f1 - 0.008, max(0.02, za - 0.24), za + 0.02, zm - 0.24, zm, "plaster")
        for s in range(n_steps):
            vs0 = v_f0 + s * dv
            zs = za + (s + 1) * dz
            mb.box(u0 + 0.04, um - 0.06, vs0, vs0 + dv + 0.01, max(0.02, zs - dz + 0.03), zs, "terrazzo")
            mb.box(u0 + 0.05, um - 0.07, vs0 + 0.004, vs0 + 0.048, zs + 0.006, zs + 0.012, "bronze_metal", face_mats={"bottom": None})
        # Mid-landing
        mb.box(u0 + 0.04, u1 - 0.04, v_f1 + 0.01, v1 - 0.04, zm - 0.20, zm, "terrazzo", face_mats={"bottom": "plaster"})
        # Flight 2 (East um+0.06..u1-0.04, climbs North -> South up to zb + 0.022 -> ZERO SAT w/ floor slab!)
        dz2 = ((zb + 0.022) - zm) / n_steps
        mb.ramp_v(um + 0.068, u1 - 0.048, v_f1 - 0.008, v_f0 + 0.008, zm - 0.24, zm + 0.02, zb - 0.22, zb + 0.022, "plaster")
        for s in range(n_steps):
            vs1 = v_f1 - s * dv
            zs = zm + (s + 1) * dz2
            mb.box(um + 0.06, u1 - 0.04, vs1 - dv - 0.01, vs1, zs - dz2 + 0.03, zs, "terrazzo")
            mb.box(um + 0.07, u1 - 0.05, vs1 - 0.048, vs1 - 0.004, zs + 0.006, zs + 0.012, "bronze_metal", face_mats={"bottom": None})
        # Upper landing (top at zb+0.022 -> 22mm off concrete slab -> ZERO SAT!)
        mb.box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v_f0 - 0.01, zb - 0.20, zb + 0.022, "terrazzo", face_mats={"bottom": "plaster"})
        # Dense vertical steel balusters (<= 0.10m spacing) terminating cleanly inside sloped handrails
        n_bal = 26
        for kb in range(1, n_bal):
            frac = kb / float(n_bal)
            vb = v_f0 + frac * (v_f1 - v_f0)
            zb1 = za + frac * (zm - za)
            zb2 = zb - frac * (zb - zm)
            mb.box(um - 0.056, um - 0.032, vb - 0.011, vb + 0.011, zb1 + 0.01, zb1 + 0.955, "bronze_metal")
            mb.box(um + 0.032, um + 0.056, vb - 0.011, vb + 0.011, zb2 + 0.01, zb2 + 0.955, "bronze_metal")
        # Corner newel posts + continuous sloped steel handrails + flush turn bridge caps
        mb.box(um - 0.065, um - 0.022, v_f0 - 0.022, v_f0 + 0.022, za + 0.01, za + 0.99, "bronze_metal")
        mb.box(um - 0.065, um - 0.022, v_f1 - 0.022, v_f1 + 0.022, zm + 0.01, zm + 0.99, "bronze_metal")
        mb.box(um + 0.022, um + 0.065, v_f1 - 0.022, v_f1 + 0.022, zm + 0.01, zm + 0.99, "bronze_metal")
        mb.box(um + 0.022, um + 0.065, v_f0 - 0.022, v_f0 + 0.022, zb + 0.015, zb + 0.99, "bronze_metal")
        mb.ramp_v(um - 0.068, um - 0.020, v_f0, v_f1, za + 0.94, za + 0.99, zm + 0.94, zm + 0.99, "bronze_metal")
        mb.ramp_v(um + 0.020, um + 0.068, v_f1, v_f0, zm + 0.94, zm + 0.99, zb + 0.94, zb + 0.99, "bronze_metal")
        mb.box(um - 0.068, um + 0.068, v_f1 - 0.026, v_f1 + 0.026, zm + 0.945, zm + 0.995, "bronze_metal")
        mb.box(um - 0.068, um + 0.068, v_f0 - 0.026, v_f0 + 0.026, zb + 0.945, zb + 0.995, "bronze_metal")
        # Code-compliant wall-mounted handrails on BOTH outer walls with brass/bronze wall standoff brackets & landing returns!
        mb.ramp_v(u0 + 0.070, u0 + 0.125, v_f0 - 0.12, v_f1 + 0.12, za + 0.86, za + 0.92, zm + 0.86, zm + 0.92, "bronze_metal")
        mb.ramp_v(u1 - 0.125, u1 - 0.070, v_f1 + 0.12, v_f0 - 0.12, zm + 0.86, zm + 0.92, zb + 0.86, zb + 0.92, "bronze_metal")
        for kb_w in range(5):
            fw = kb_w / 4.0
            vw = v_f0 + fw * (v_f1 - v_f0)
            zw1 = za + fw * (zm - za) + 0.86
            zw2 = zb - fw * (zb - zm) + 0.86
            mb.box(u0 + 0.005, u0 + 0.072, vw - 0.018, vw + 0.018, zw1 - 0.03, zw1 + 0.01, "chrome")
            mb.box(u1 - 0.072, u1 - 0.005, vw - 0.018, vw + 0.018, zw2 - 0.03, zw2 + 0.01, "chrome")
        # Mid-landing North wall connecting handrail
        mb.box(u0 + 0.07, u1 - 0.07, v1 - 0.125, v1 - 0.070, zm + 0.86, zm + 0.92, "bronze_metal")
        for ku_w in (u0 + 0.45, um, u1 - 0.45):
            mb.box(ku_w - 0.018, ku_w + 0.018, v1 - 0.072, v1 - 0.005, zm + 0.83, zm + 0.87, "chrome")
        # Topmost-floor safety guardrail closing unused Flight 1 well ONLY on top level
        if li == len(z_levels) - 2:
            mb.box(u0 + 0.05, um - 0.02, v_f0 - 0.026, v_f0 + 0.026, zb + 0.945, zb + 0.995, "bronze_metal")
            mb.box(u0 + 0.05, um - 0.02, v_f0 - 0.020, v_f0 + 0.020, zb + 0.04, zb + 0.08, "bronze_metal")
            n_lg = max(8, int((um - u0 - 0.10) / 0.105))
            for kg in range(n_lg + 1):
                ug = u0 + 0.07 + kg * ((um - u0 - 0.12) / n_lg)
                mb.box(ug - 0.011, ug + 0.011, v_f0 - 0.011, v_f0 + 0.011, zb + 0.08, zb + 0.95, "bronze_metal")
        # Wall sconces on mid & upper landings
        mb.box(u0 + 0.04, u0 + 0.10, v1 - 0.55, v1 - 0.15, zm + 2.05, zm + 2.18, "bronze_metal")
        mb.box(u0 + 0.104, u0 + 0.122, v1 - 0.52, v1 - 0.18, zm + 2.07, zm + 2.16, "led_warm")
        mb.box(u1 - 0.10, u1 - 0.04, v0 + 0.15, v0 + 0.55, zb + 2.05, zb + 2.18, "bronze_metal")
        mb.box(u1 - 0.122, u1 - 0.104, v0 + 0.18, v0 + 0.52, zb + 2.07, zb + 2.16, "led_warm")

def add_ergo_chair(mb, cu, cv, z_fl, facing_deg=0.0):
    """Contoured curved-back ergonomic office/classroom chair (zero rigid 90-deg flat slabs!)."""
    a = math.radians(facing_deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(lx, ly):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca)
    # Central chrome pedestal + 5-star caster legs
    mb.cylinder(cu, cv, z_fl + 0.06, z_fl + 0.44, 0.025, "chrome", 10)
    for k in range(5):
        la = a + k * (2.0 * math.pi / 5.0)
        x1, y1 = cu + 0.26 * math.cos(la), cv + 0.26 * math.sin(la)
        mb.cylinder(x1, y1, z_fl + 0.008, z_fl + 0.06, 0.022, "bronze_metal", 8)
        # Star spoke
        nx, ny = -math.sin(la) * 0.016, math.cos(la) * 0.016
        poly = [(cu - nx, cv - ny), (cu + nx, cv + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny)]
        mb.prism_poly(poly, z_fl + 0.055, z_fl + 0.082, "bronze_metal", mat_bot=None)
    # Contoured seat cushion
    seat = [pt(-0.22, -0.22), pt(0.22, -0.22), pt(0.23, 0.21), pt(-0.23, 0.21)]
    mb.prism_poly(seat, z_fl + 0.44, z_fl + 0.495, "fabric_chair")
    # Curved 5-segment backrest arc reclined slightly back (-ly)
    for k in range(5):
        t0 = -1.0 + 2.0 * k / 5.0
        t1 = -1.0 + 2.0 * (k + 1) / 5.0
        x0, y0 = 0.21 * t0, -0.20 - 0.05 * (1.0 - t0 * t0)
        x1, y1 = 0.21 * t1, -0.20 - 0.05 * (1.0 - t1 * t1)
        poly = [pt(x0, y0 - 0.022), pt(x1, y1 - 0.022), pt(x1, y1 + 0.022), pt(x0, y0 + 0.022)]
        mb.prism_poly(poly, z_fl + 0.56, z_fl + 0.92, "fabric_chair")
    # Backrest spine post
    sp = [pt(-0.025, -0.26), pt(0.025, -0.26), pt(0.025, -0.18), pt(-0.025, -0.18)]
    mb.prism_poly(sp, z_fl + 0.45, z_fl + 0.62, "bronze_metal")


# ============================================================================
# 6. MAIN BUILDING BUILDER (1:1 EXTERIOR + COMPLETE WALKABLE INTERIOR)
# ============================================================================
def build_lambert_fieldhouse():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    imgs = build_packed_graphics()
    mats = build_materials(imgs)

    ext_mb    = MeshBuilder("LAMB_Exterior_Brick_Limestone", mats)
    roof_mb   = MeshBuilder("LAMB_Roofs_Skylights_Vents",    mats)
    glz_mb    = MeshBuilder("LAMB_Glazing_Doors_Lanterns",   mats)
    struct_mb = MeshBuilder("LAMB_Fieldhouse_Trusses_Track", mats)
    int_mb    = MeshBuilder("LAMB_Headhouse_Rooms_Stairs",   mats)
    furn_mb   = MeshBuilder("LAMB_Furniture_Gym_Signage",    mats)

    WT = 0.44  # Exterior masonry wall thickness

    # ========================================================================
    # PART A: NORTH FIELDHOUSE EXTERIOR SHELL (1:1 MATCH TO SV_06..SV_16 + ORTHO)
    # ========================================================================
    # 1. Ground Foundation Floor Slab across entire footprint (Z = 0.00 .. Z_F1=0.08)
    struct_mb.box(U_FH_W + 0.12, U_FH_E - 0.12, V_FH_S + 0.12, V_FH_N - 0.12, 0.00, Z_F1, "concrete", face_mats={"bottom": None})
    int_mb.box(U_GH_W + 0.12, U_GH_E - 0.12, V_GH_S + 0.12, V_GH_N - 0.05, 0.00, Z_F1, "concrete", face_mats={"bottom": None})
    int_mb.box(U_SP_W + 0.12, U_SP_E - 0.12, V_SP_S + 0.12, V_SP_N + 0.12, 0.00, Z_F1, "concrete", face_mats={"bottom": None})
    # West & East spectator pavilion floor slabs
    struct_mb.box(U_WP_W + 0.12, U_WP_E + 0.12, V_WP_S + 0.12, V_WP_N - 0.12, 0.00, Z_F1, "concrete", face_mats={"bottom": None})
    struct_mb.box(U_EP_W - 0.12, U_EP_E - 0.12, V_EP_S + 0.12, V_EP_N - 0.12, 0.00, Z_F1, "concrete", face_mats={"bottom": None})

    # 2. NORTH FACADE (v = V_FH_N = +46.43, 91.80 m wide: 10 giant glass-block bays + 11 fluted pilasters + NW/NE bastions!)
    # Exact match to sv_08, sv_09, sv_10!
    v_n_in, v_n_out = V_FH_N - WT, V_FH_N
    # Rusticated Indiana limestone base plinth (Z = 0.00..2.75) with punched ground service/exit doors in bays 0, 2, 7, 9
    n_bay_u0, n_bay_u1 = -34.50, 34.50
    n_bays = 10
    n_pitch = (n_bay_u1 - n_bay_u0) / n_bays  # 6.90 m per bay!
    # Solid NW & NE brick corner bastions strictly outside outer pilasters (u = U_FH_W..n_bay_u0-0.57 & n_bay_u1+0.57..U_FH_E -> ZERO SAT!)
    for ua, ub in [(U_FH_W, n_bay_u0 - 0.57), (n_bay_u1 + 0.57, U_FH_E)]:
        ext_mb.box(ua, ub, v_n_in, v_n_out, 0.00, 2.65, "limestone")
        ext_mb.box(ua, ub, v_n_out + 0.008, v_n_out + 0.09, 2.65, 2.82, "limestone")
        ext_mb.box(ua, ub, v_n_in, v_n_out, 2.82, Z_FH_EAVE - 0.24, "brick")
        ext_mb.box(ua, ub, v_n_out + 0.008, v_n_out + 0.09, Z_FH_EAVE - 2.35, Z_FH_EAVE - 2.02, "limestone")
        ext_mb.box(ua, ub, v_n_in - 0.04, v_n_out + 0.08, Z_FH_EAVE - 0.24, Z_FH_EAVE, "limestone")

    # 11 Full-Height Fluted Art Deco Indiana Limestone Pilasters along North Facade
    for k in range(n_bays + 1):
        pu = n_bay_u0 + k * n_pitch
        ext_mb.box(pu - 0.56, pu + 0.56, v_n_in, v_n_out, 0.00, Z_FH_EAVE - 0.24, "limestone")
        add_art_deco_pilaster_ns(ext_mb, pu, v_n_out + 0.008, +1, 0.00, Z_FH_EAVE + 0.42, width=1.10, depth=0.38)
    # 10 Punched Glass-Block Bays along North Facade
    for k in range(n_bays):
        ua = n_bay_u0 + k * n_pitch + 0.57
        ub = n_bay_u0 + (k + 1) * n_pitch - 0.57
        um = 0.5 * (ua + ub)
        # Limestone base plinth (punch recessed sectional garage doors in bays 0, 9 & dark double utility doors in bays 2, 7!)
        if k in (0, 2, 7, 9):
            dw = 2.60 if k in (0, 9) else 2.00
            ext_mb.box(ua, um - 0.5 * dw, v_n_in, v_n_out, 0.00, 2.75, "limestone")
            ext_mb.box(um + 0.5 * dw, ub, v_n_in, v_n_out, 0.00, 2.75, "limestone")
            ext_mb.box(um - 0.5 * dw, um + 0.5 * dw, v_n_in, v_n_out, 2.45, 2.75, "limestone")
            # Dark bronze recessed door frame surround
            glz_mb.box(um - 0.5 * dw + 0.01, um - 0.5 * dw + 0.08, v_n_in + 0.08, v_n_out - 0.08, 0.08, 2.44, "bronze_metal")
            glz_mb.box(um + 0.5 * dw - 0.08, um + 0.5 * dw - 0.01, v_n_in + 0.08, v_n_out - 0.08, 0.08, 2.44, "bronze_metal")
            glz_mb.box(um - 0.5 * dw + 0.08, um + 0.5 * dw - 0.08, v_n_in + 0.08, v_n_out - 0.08, 2.36, 2.44, "bronze_metal")
            if k in (0, 9):
                # Recessed sectional horizontal-ribbed overhead steel garage door w/ 4 top vision lites
                glz_mb.box(um - 0.5 * dw + 0.08, um + 0.5 * dw - 0.08, v_n_in + 0.14, v_n_out - 0.16, 0.08, 2.36, "locker_gray")
                for z_rib in (0.50, 0.94, 1.38, 1.82):
                    glz_mb.box(um - 0.5 * dw + 0.09, um + 0.5 * dw - 0.09, v_n_out - 0.158, v_n_out - 0.135, z_rib - 0.014, z_rib + 0.014, "bronze_metal")
                # 4 recessed glazed vision panels in top garage section
                for kv_g in range(4):
                    ug0 = (um - 0.5 * dw + 0.18) + kv_g * ((dw - 0.36) / 4.0)
                    ug1 = ug0 + ((dw - 0.36) / 4.0) - 0.10
                    glz_mb.box(ug0, ug1, v_n_out - 0.158, v_n_out - 0.132, 1.94, 2.24, "bronze_metal")
                    glz_mb.box(ug0 + 0.03, ug1 - 0.03, v_n_out - 0.124, v_n_out - 0.118, 1.97, 2.21, "glass_clear",
                               face_mats={"top": None, "bottom": None, "east": None, "west": None})
            else:
                # Recessed dark charcoal/bronze double steel utility doors w/ vertical vision lites & chrome push-bars
                glz_mb.box(um - 0.5 * dw + 0.08, um - 0.015, v_n_in + 0.14, v_n_out - 0.14, 0.08, 2.36, "bronze_metal")
                glz_mb.box(um + 0.015, um + 0.5 * dw - 0.08, v_n_in + 0.14, v_n_out - 0.14, 0.08, 2.36, "bronze_metal")
                for du_l in (um - 0.38, um + 0.38):
                    glz_mb.box(du_l - 0.10, du_l + 0.10, v_n_out - 0.128, v_n_out - 0.122, 1.38, 2.16, "glass_clear",
                               face_mats={"top": None, "bottom": None, "east": None, "west": None})
                    glz_mb.box(du_l - 0.24, du_l + 0.24, v_n_out - 0.13, v_n_out - 0.09, 0.96, 1.01, "chrome")
        else:
            ext_mb.box(ua, ub, v_n_in, v_n_out, 0.00, 2.75, "limestone")
        # Brick spandrel wall below glass block (Z = 2.75..6.31) + limestone window sill (6.32..6.46 -> ZERO SAT!)
        ext_mb.box(ua, ub, v_n_in, v_n_out, 2.75, 6.31, "brick")
        ext_mb.box(ua, ub, v_n_in - 0.02, v_n_out + 0.06, 6.32, 6.46, "limestone")
        # PUNCHED Giant Glass-Block Window Bay (Z = 6.46..12.45) w/ depth-staggered transoms & vertical mullion (ZERO SAT!)
        glz_mb.box(ua + 0.04, ub - 0.04, v_n_in + 0.18, v_n_in + 0.24, 6.48, 12.42, "glass_block",
                   face_mats={"top": None, "bottom": None, "east": None, "west": None})
        for z_tr in (8.45, 10.45):
            glz_mb.box(ua + 0.02, ub - 0.02, v_n_in + 0.15, v_n_out - 0.11, z_tr - 0.045, z_tr + 0.045, "white_frame")
        glz_mb.box(um - 0.045, um + 0.045, v_n_in + 0.12, v_n_out - 0.08, 6.48, 12.42, "white_frame")
        # Dark steel structural lintel / louver header seated FLUSH on the glass-block window head (Z = 12.46..12.88 -> ZERO float!)
        glz_mb.box(ua + 0.02, ub - 0.02, v_n_in + 0.04, v_n_out + 0.04, 12.46, 12.88, "bronze_metal")
        for z_lv in (12.56, 12.67, 12.78):
            glz_mb.box(ua + 0.18, ub - 0.18, v_n_out + 0.042, v_n_out + 0.068, z_lv - 0.018, z_lv + 0.018, "steel_truss")
        # Upper brick frieze above lintel & limestone parapet coping (Z = 12.89..Z_FH_EAVE)
        ext_mb.box(ua, ub, v_n_in, v_n_out, 12.89, Z_FH_EAVE - 0.25, "brick")
        ext_mb.box(ua, ub, v_n_in - 0.04, v_n_out + 0.08, Z_FH_EAVE - 0.24, Z_FH_EAVE, "limestone")

    # 3. SOUTH WALL OF FIELDHOUSE (v = V_FH_S = -5.75):
    v_fs_in, v_fs_out = V_FH_S, V_FH_S + WT
    for ua, ub in [(U_FH_W, U_GH_W - 0.01), (U_GH_E + 0.01, U_FH_E)]:
        ext_mb.box(ua, ub, v_fs_in, v_fs_out, 0.00, 2.65, "limestone")
        ext_mb.box(ua, ub, v_fs_in - 0.09, v_fs_in - 0.008, 2.65, 2.82, "limestone")
        ext_mb.box(ua, ub, v_fs_in, v_fs_out, 2.82, Z_FH_EAVE - 0.25, "brick")
        ext_mb.box(ua, ub, v_fs_in - 0.09, v_fs_in - 0.008, Z_FH_EAVE - 2.35, Z_FH_EAVE - 2.02, "limestone")
        ext_mb.box(ua, ub, v_fs_in - 0.08, v_fs_out + 0.04, Z_FH_EAVE - 0.24, Z_FH_EAVE, "limestone")
    # Dividing wall between Headhouse & Fieldhouse (u = U_GH_W..U_GH_E)
    ext_mb.box(U_GH_W, -3.20, v_fs_in, v_fs_out, 0.00, Z_FH_EAVE - 0.25, "brick")
    ext_mb.box( 3.20, U_GH_E, v_fs_in, v_fs_out, 0.00, Z_FH_EAVE - 0.25, "brick")
    ext_mb.box(-3.20,  3.20, v_fs_in, v_fs_out, 3.25, Z_FH_EAVE - 0.25, "brick")
    ext_mb.box(U_GH_W, U_GH_E, v_fs_in - 0.04, v_fs_out + 0.04, Z_FH_EAVE - 0.24, Z_FH_EAVE, "limestone")
    # Interior central double doors connecting South Lobby Hall directly into Fieldhouse Arena!
    glz_mb.box(-3.16, 3.16, v_fs_in + 0.14, v_fs_out - 0.14, 3.12, 3.23, "bronze_metal")
    for du in (-1.50, 1.50):
        glz_mb.box(du - 1.40, du + 1.40, v_fs_in + 0.18, v_fs_in + 0.24, 0.12, 3.10, "glass_clear",
                   face_mats={"top": None, "bottom": None, "east": None, "west": None})
        glz_mb.box(du - 1.42, du - 1.32, v_fs_in + 0.15, v_fs_out - 0.15, 0.10, 3.12, "bronze_metal")
        glz_mb.box(du + 1.32, du + 1.42, v_fs_in + 0.15, v_fs_out - 0.15, 0.10, 3.12, "bronze_metal")

    # 4. EAST & WEST MONUMENTAL ART DECO GLASS-BLOCK GABLE ENDS (7 STEPPED BAYS: 2-3-4-5-4-3-2, sv_15 & sv_16!)
    # 7 bays spanning V_FH_C - 16.45 .. V_FH_C + 16.45 (bay pitch = 4.70 m!), framed by 8 fluted Art Deco limestone pilasters!
    gb_v0 = V_FH_C - 3.5 * 4.70  # 3.89 m
    gb_pitch = 4.70
    tier_counts = [2, 3, 4, 5, 4, 3, 2]
    tier_h = 2.02  # each glass-block tier = 2.02 m high -> 2 tiers=4.04m, 5 tiers=10.10m!
    z_gb_sill = 7.45  # clearly above the 4.55m Spectator Entrance Pavilion roof!

    for side, u_ext, sgn, pav_u0, pav_u1, pav_v0, pav_v1 in [
        ("W", U_FH_W, -1, U_WP_W, U_WP_E, V_WP_S, V_WP_N),
        ("E", U_FH_E, +1, U_EP_W, U_EP_E, V_EP_S, V_EP_N),
    ]:
        u_a = u_ext if sgn < 0 else (u_ext - WT)
        u_b = (u_ext + WT) if sgn < 0 else u_ext
        # Solid North & South corner brick bastions strictly outside outer pilasters & corner copings (ZERO SAT!)
        gb_v1 = gb_v0 + 7 * gb_pitch  # 36.79 m
        for va, vb in [(V_FH_S + WT + 0.06, gb_v0 - 0.55), (gb_v1 + 0.55, V_FH_N - WT - 0.06)]:
            ext_mb.box(u_a, u_b, va, vb, 0.00, 2.65, "limestone")
            # Water table drip molding cleanly proud of outer face
            u_m0 = (u_ext - 0.09) if sgn < 0 else (u_ext + 0.008)
            u_m1 = (u_ext - 0.008) if sgn < 0 else (u_ext + 0.09)
            ext_mb.box(u_m0, u_m1, va, vb, 2.65, 2.82, "limestone")
            ext_mb.box(u_a, u_b, va, vb, 2.82, Z_FH_EAVE - 0.25, "brick")
            ext_mb.box(u_m0, u_m1, va, vb, Z_FH_EAVE - 2.35, Z_FH_EAVE - 2.02, "limestone")
            ext_mb.box(u_a - 0.06, u_b + 0.06, va, vb, Z_FH_EAVE - 0.24, Z_FH_EAVE, "limestone")

        # 8 Full-Height Fluted Art Deco Indiana Limestone Pilasters rising right into stepped gable finials!
        for k in range(8):
            pv = gb_v0 + k * gb_pitch
            z_roof_here = fh_roof_z(pv)
            z_fin = z_roof_here + 0.62
            ext_mb.box(u_a, u_b, pv - 0.54, pv + 0.54, 0.00, z_roof_here, "limestone")
            add_art_deco_pilaster_ew(ext_mb, u_ext + sgn * 0.008, sgn, pv, 0.00, z_fin, width=1.08, depth=0.42)

        # 7 PUNCHED Stepped Glass-Block Bays (2-3-4-5-4-3-2 tiers high!) + Sloped Brick Gable Spandrels & Coping!
        for k in range(7):
            va = gb_v0 + k * gb_pitch + 0.55
            vb = gb_v0 + (k + 1) * gb_pitch - 0.55
            ntiers = tier_counts[k]
            z_gb_top = z_gb_sill + ntiers * tier_h
            # Lower brick wall behind Spectator Entrance Pavilion (Z = 4.45..z_gb_sill; open doorways below 4.45 inside pavilion!)
            if k in (1, 2, 3, 4, 5):
                # Open walkable passage from Spectator Pavilion into Fieldhouse Arena (Z = 0.08..3.40), brick above 3.40!
                ext_mb.box(u_a, u_b, va, vb, 3.40, z_gb_sill - 0.14, "brick")
            else:
                ext_mb.box(u_a, u_b, va, vb, 0.00, 2.75, "limestone")
                ext_mb.box(u_a, u_b, va, vb, 2.75, z_gb_sill - 0.14, "brick")
            # Limestone sill below glass block
            ext_mb.box(u_a - 0.03, u_b + 0.03, va, vb, z_gb_sill - 0.14, z_gb_sill, "limestone")
            # PUNCHED Giant Glass-Block Window Bay (inset cleanly inside brick reveals -> ZERO SAT!)
            u_g = 0.5 * (u_a + u_b)
            glz_mb.box(u_g - 0.035, u_g + 0.035, va + 0.04, vb - 0.04, z_gb_sill + 0.02, z_gb_top - 0.02, "glass_block",
                       face_mats={"top": None, "bottom": None, "north": None, "south": None})
            # Crisp thin horizontal white/silver muntin transoms between every glass-block tier!
            for kt in range(1, ntiers):
                z_tr = z_gb_sill + kt * tier_h
                glz_mb.box(u_g - 0.08, u_g + 0.08, va + 0.02, vb - 0.02, z_tr - 0.045, z_tr + 0.045, "white_frame")
            # Limestone header lintel above glass block
            ext_mb.box(u_a - 0.02, u_b + 0.02, va, vb, z_gb_top, z_gb_top + 0.15, "limestone")
            # Sloped upper brick gable wall between z_gb_top+0.15 and exact pitched roof fh_roof_z(v)!
            za_r = fh_roof_z(va)
            zb_r = fh_roof_z(vb)
            if k == 3:
                # Center peak bay splits cleanly at ridge V_FH_C!
                ext_mb.ramp_v(u_a, u_b, va, V_FH_C, z_gb_top + 0.15, za_r - 0.22, z_gb_top + 0.15, Z_FH_RIDGE - 0.22, "brick")
                ext_mb.ramp_v(u_a, u_b, V_FH_C, vb, z_gb_top + 0.15, Z_FH_RIDGE - 0.22, z_gb_top + 0.15, zb_r - 0.22, "brick")
                ext_mb.ramp_v(u_a - 0.06, u_b + 0.06, va, V_FH_C, za_r - 0.22, za_r, Z_FH_RIDGE - 0.22, Z_FH_RIDGE, "limestone")
                ext_mb.ramp_v(u_a - 0.06, u_b + 0.06, V_FH_C, vb, Z_FH_RIDGE - 0.22, Z_FH_RIDGE, zb_r - 0.22, zb_r, "limestone")
            else:
                ext_mb.ramp_v(u_a, u_b, va, vb, z_gb_top + 0.15, za_r - 0.22, z_gb_top + 0.15, zb_r - 0.22, "brick")
                ext_mb.ramp_v(u_a - 0.06, u_b + 0.06, va, vb, za_r - 0.22, za_r, zb_r - 0.22, zb_r, "limestone")

        # 5. PROJECTING ART DECO INDIANA LIMESTONE SPECTATOR ENTRANCE PAVILION (sv_06, sv_11, sv_12, sv_15, sv_16!)
        z_pav_top = 4.55
        u_pf = pav_u0 if sgn < 0 else pav_u1  # outer front face of pavilion
        u_pa = pav_u0 if sgn < 0 else (pav_u1 - 0.42)
        u_pb = (pav_u0 + 0.42) if sgn < 0 else pav_u1
        pav_vc = 0.5 * (pav_v0 + pav_v1)
        # Solid North & South return walls + flat roof slab of entrance pavilion
        ext_mb.box(pav_u0, pav_u1, pav_v0, pav_v0 + 0.42, 0.00, z_pav_top, "limestone")
        ext_mb.box(pav_u0, pav_u1, pav_v1 - 0.42, pav_v1, 0.00, z_pav_top, "limestone")
        roof_mb.box(pav_u0 + 0.08, pav_u1 - 0.08, pav_v0 + 0.08, pav_v1 - 0.08, z_pav_top - 0.28, z_pav_top - 0.04, "roof_flat")
        # 4 Fluted Art Deco limestone pilasters on front of Spectator Pavilion (framing 3 central door bays + 2 outer ticket bays!)
        p_vs = [pav_vc - 8.10, pav_vc - 2.70, pav_vc + 2.70, pav_vc + 8.10]
        for pv in p_vs:
            ext_mb.box(u_pa, u_pb, pv - 0.52, pv + 0.52, 0.00, z_pav_top, "limestone")
            add_art_deco_pilaster_ew(ext_mb, u_pf + sgn * 0.008, sgn, pv, 0.00, z_pav_top + 0.48, width=1.02, depth=0.34)
        # 3 Central Door Bays (each has 2 PAIRS of dark bronze Art Deco storefront double doors + wrought-iron cage lantern!)
        for bi in range(3):
            bva = p_vs[bi] + 0.53
            bvb = p_vs[bi + 1] - 0.53
            bvm = 0.5 * (bva + bvb)
            # Limestone threshold sill base (0.00..0.36) + header fascia above doors (Z = 2.74..z_pav_top)
            ext_mb.box(u_pa, u_pb, bva, bvb, 0.00, 0.36, "limestone", face_mats={"bottom": None})
            ext_mb.box(u_pa, u_pb, bva, bvb, 2.74, z_pav_top, "limestone")
            # Narrow limestone mullion pier between the 2 pairs of double doors
            ext_mb.box(u_pa, u_pb, bvm - 0.16, bvm + 0.16, 0.36, 2.74, "limestone")
            # Pair 1 & Pair 2 dark bronze/charcoal storefront double spectator doors w/ dark transoms
            add_spectator_double_door_ew(glz_mb, 0.5 * (u_pa + u_pb), 0.5 * (bva + bvm - 0.16), z0=0.36, width=1.94, height=2.38, face_sign=sgn)
            add_spectator_double_door_ew(glz_mb, 0.5 * (u_pa + u_pb), 0.5 * (bvm + 0.16 + bvb), z0=0.36, width=1.94, height=2.38, face_sign=sgn)
            # Open-frame dark wrought-iron Art Deco cage lantern centered on header (strictly below sign bezel at z=3.54!)
            add_lantern_ew(glz_mb, u_pf + sgn * 0.01, bvm, 3.04, face_sign=sgn)
        # Framed high-contrast "SPECTATOR'S ENTRANCE" incised limestone tablet above central pavilion bay
        u_sg = u_pf + sgn * 0.048
        if sgn < 0:
            ext_mb.box(u_pf - 0.042, u_pf - 0.008, pav_vc - 1.24, pav_vc + 1.24, 3.54, 4.18, "bronze_metal")
            furn_mb.quad((u_sg, pav_vc + 1.18, 3.58), (u_sg, pav_vc - 1.18, 3.58),
                         (u_sg, pav_vc - 1.18, 4.14), (u_sg, pav_vc + 1.18, 4.14), "sign_spectator", uv=True)
        else:
            ext_mb.box(u_pf + 0.008, u_pf + 0.042, pav_vc - 1.24, pav_vc + 1.24, 3.54, 4.18, "bronze_metal")
            furn_mb.quad((u_sg, pav_vc - 1.18, 3.58), (u_sg, pav_vc + 1.18, 3.58),
                         (u_sg, pav_vc + 1.18, 4.14), (u_sg, pav_vc - 1.18, 4.14), "sign_spectator", uv=True)
        # 2 Flanking Solid Limestone Ticket-Booth End Bays (each w/ 1 rectangular glass-block window!)
        for tva, tvb in [(pav_v0 + 0.43, p_vs[0] - 0.53), (p_vs[3] + 0.53, pav_v1 - 0.43)]:
            tvm = 0.5 * (tva + tvb)
            ext_mb.box(u_pa, u_pb, tva, tvb, 0.00, 1.38, "limestone")
            ext_mb.box(u_pa, u_pb, tva, tvb, 2.52, z_pav_top, "limestone")
            ext_mb.box(u_pa, u_pb, tva, tvm - 0.90, 1.38, 2.52, "limestone")
            ext_mb.box(u_pa, u_pb, tvm + 0.90, tvb, 1.38, 2.52, "limestone")
            glz_mb.box(0.5*(u_pa+u_pb)-0.03, 0.5*(u_pa+u_pb)+0.03, tvm - 0.88, tvm + 0.88, 1.40, 2.50, "glass_block",
                       face_mats={"top": None, "bottom": None, "north": None, "south": None})
        # Multi-step Indiana limestone entrance stairs & sleek black wrought-iron handrails on BOTH West & East Pavilions (cleanly outside pilaster tips!)
        v_st0, v_st1 = pav_vc - 8.45, pav_vc + 8.45
        if sgn < 0:
            # 3-riser wide limestone stoop + landing (Z = 0.00..0.12..0.24..0.36)
            ext_mb.box(pav_u0 - 1.25, pav_u0 - 0.36, v_st0, v_st1, 0.00, 0.36, "limestone", face_mats={"bottom": None})
            ext_mb.box(pav_u0 - 1.62, pav_u0 - 1.25, v_st0, v_st1, 0.00, 0.24, "limestone", face_mats={"bottom": None})
            ext_mb.box(pav_u0 - 1.98, pav_u0 - 1.62, v_st0, v_st1, 0.00, 0.12, "limestone", face_mats={"bottom": None})
            for rv in (v_st0 + 0.18, pav_vc, v_st1 - 0.18):
                glz_mb.ramp_u(pav_u0 - 1.92, pav_u0 - 1.22, rv - 0.022, rv + 0.022, 0.96, 1.01, 1.24, 1.29, "bronze_metal")
                glz_mb.box(pav_u0 - 1.22, pav_u0 - 0.42, rv - 0.022, rv + 0.022, 1.24, 1.29, "bronze_metal")
                glz_mb.cylinder(pav_u0 - 1.88, rv, 0.12, 0.99, 0.022, "bronze_metal", 8)
                glz_mb.cylinder(pav_u0 - 1.22, rv, 0.36, 1.27, 0.022, "bronze_metal", 8)
                glz_mb.cylinder(pav_u0 - 0.46, rv, 0.36, 1.27, 0.022, "bronze_metal", 8)
            # Interior 2-riser concrete step inside West vestibule down to Z_F1
            struct_mb.box(pav_u0 + 0.44, pav_u0 + 0.90, pav_vc - 7.80, pav_vc + 7.80, Z_F1 + 0.01, 0.22, "concrete", face_mats={"bottom": None})
        else:
            ext_mb.box(pav_u1 + 0.36, pav_u1 + 1.25, v_st0, v_st1, 0.00, 0.36, "limestone", face_mats={"bottom": None})
            ext_mb.box(pav_u1 + 1.25, pav_u1 + 1.62, v_st0, v_st1, 0.00, 0.24, "limestone", face_mats={"bottom": None})
            ext_mb.box(pav_u1 + 1.62, pav_u1 + 1.98, v_st0, v_st1, 0.00, 0.12, "limestone", face_mats={"bottom": None})
            for rv in (v_st0 + 0.18, pav_vc, v_st1 - 0.18):
                glz_mb.ramp_u(pav_u1 + 1.22, pav_u1 + 1.92, rv - 0.022, rv + 0.022, 1.24, 1.29, 0.96, 1.01, "bronze_metal")
                glz_mb.box(pav_u1 + 0.42, pav_u1 + 1.22, rv - 0.022, rv + 0.022, 1.24, 1.29, "bronze_metal")
                glz_mb.cylinder(pav_u1 + 1.88, rv, 0.12, 0.99, 0.022, "bronze_metal", 8)
                glz_mb.cylinder(pav_u1 + 1.22, rv, 0.36, 1.27, 0.022, "bronze_metal", 8)
                glz_mb.cylinder(pav_u1 + 0.46, rv, 0.36, 1.27, 0.022, "bronze_metal", 8)
            struct_mb.box(pav_u1 - 0.90, pav_u1 - 0.44, pav_vc - 7.80, pav_vc + 7.80, Z_F1 + 0.01, 0.22, "concrete", face_mats={"bottom": None})

    # 6. NORTH FIELDHOUSE ROOF (STANDING-SEAM METAL PITCHED GABLE + FLAT N/S DECKS + 6 RIDGE VENTS + 3 S PENTHOUSES!)
    # Flat N & S perimeter membrane roof decks (strictly clear of masonry walls & gable coping -> ZERO SAT!)
    roof_mb.box(U_FH_W + 0.50, U_FH_E - 0.50, V_FH_S + 0.48, V_GABLE_S + 0.15, Z_FH_FLAT - 0.25, Z_FH_FLAT, "roof_flat", face_mats={"bottom": "acoustic_deck"})
    roof_mb.box(U_FH_W + 0.50, U_FH_E - 0.50, V_GABLE_N - 0.15, V_FH_N - 0.48, Z_FH_FLAT - 0.25, Z_FH_FLAT, "roof_flat", face_mats={"bottom": "acoustic_deck"})
    # Pitched standing-seam silver-gray metal gable roof (strictly tucked inside E/W gable walls -> ZERO coping SAT!)
    roof_mb.ramp_v(U_FH_W + 0.52, U_FH_E - 0.52, V_GABLE_S, V_FH_C - 0.01,
                   Z_FH_FLAT - 0.22, Z_FH_EAVE - 0.04, Z_FH_RIDGE - 0.36, Z_FH_RIDGE - 0.04,
                   "roof_metal", face_mats={"bottom": "acoustic_deck"})
    roof_mb.ramp_v(U_FH_W + 0.52, U_FH_E - 0.52, V_FH_C + 0.01, V_GABLE_N,
                   Z_FH_RIDGE - 0.36, Z_FH_RIDGE - 0.04, Z_FH_FLAT - 0.22, Z_FH_EAVE - 0.04,
                   "roof_metal", face_mats={"bottom": "acoustic_deck"})
    # Metal ridge cap seam along full 90.8 m E-W ridge peak
    roof_mb.box(U_FH_W + 0.52, U_FH_E - 0.52, V_FH_C - 0.24, V_FH_C + 0.24, Z_FH_RIDGE - 0.03, Z_FH_RIDGE + 0.14, "steel_bright")
    # 6 Rectangular Exhaust / Ridge Stacks along North slope (exact match to indiana_current_ortho_lamb.jpg!)
    for vu in (-36.0, -21.6, -7.2, 7.2, 21.6, 36.0):
        z_v = fh_roof_z(V_FH_C + 2.60)
        roof_mb.box(vu - 0.45, vu + 0.45, V_FH_C + 1.80, V_FH_C + 3.40, z_v - 0.20, z_v + 1.25, "steel_bright")
        roof_mb.box(vu - 0.52, vu + 0.52, V_FH_C + 1.72, V_FH_C + 3.48, z_v + 1.25, z_v + 1.40, "bronze_metal")
    # 3 Square Mechanical Penthouse Boxes on South low flat roof strip (indiana_current_ortho_lamb.jpg!)
    for mu in (-27.0, 0.0, 27.0):
        roof_mb.box(mu - 2.10, mu + 2.10, V_FH_S + 0.85, V_FH_S + 4.30, Z_FH_FLAT + 0.01, Z_FH_FLAT + 2.10, "steel_bright")
        roof_mb.box(mu - 2.18, mu + 2.18, V_FH_S + 0.78, V_FH_S + 4.38, Z_FH_FLAT + 2.10, Z_FH_FLAT + 2.26, "bronze_metal")


    # ========================================================================
    # PART B: SOUTH GYMNASIUM HEADHOUSE & CENTRAL ART DECO PAVILION (SV_01..05)
    # ========================================================================
    # 1. CENTRAL SOUTH ART DECO ENTRANCE PAVILION (800 W Stadium Ave, u=-7.11..+7.06, v=-46.85..-39.39)
    # Flanking solid dark red-brown brick corner piers strictly clear of pilasters (-4.67 / +4.67 -> ZERO SAT!)
    for ua, ub in [(U_SP_W, -4.67), (4.67, U_SP_E)]:
        ext_mb.box(ua, ub, V_SP_S, V_SP_S + WT, 0.00, 2.30, "limestone")
        ext_mb.box(ua, ub, V_SP_S, V_SP_S + WT, 2.30, Z_SP_BRK - 0.21, "brick")
        ext_mb.box(ua, ub, V_SP_S - 0.04, V_SP_S + WT + 0.04, Z_SP_BRK - 0.20, Z_SP_BRK, "limestone")
    # East & West brick side walls of projecting South Entrance Pavilion (strictly clear of front coping -> ZERO SAT!)
    for s_ua, s_ub in [(U_SP_W, U_SP_W + WT), (U_SP_E - WT, U_SP_E)]:
        ext_mb.box(s_ua, s_ub, V_SP_S + WT + 0.06, V_SP_N - 0.01, 0.00, 2.30, "limestone")
        ext_mb.box(s_ua, s_ub, V_SP_S + WT + 0.06, V_SP_N - 0.01, 2.30, Z_SP_BRK - 0.21, "brick")
        ext_mb.box(s_ua - 0.04, s_ub + 0.04, V_SP_S + WT + 0.06, V_SP_N - 0.01, Z_SP_BRK - 0.20, Z_SP_BRK, "limestone")
    # Pavilion flat roof deck (Z = Z_SP_BRK - 0.45)
    roof_mb.box(U_SP_W + WT + 0.02, U_SP_E - WT - 0.02, V_SP_S + WT + 0.02, V_SP_N + 0.10, Z_SP_BRK - 0.65, Z_SP_BRK - 0.42, "roof_flat", face_mats={"bottom": "plaster_ceil"})

    # 4 Monumental Fluted Indiana Limestone Art Deco Pilasters w/ 4 Ziggurat Finials (Z = 15.85 m, sv_01!)
    sp_pil_us = [-4.30, -1.43, 1.43, 4.30]
    for pu in sp_pil_us:
        ext_mb.box(pu - 0.36, pu + 0.36, V_SP_S, V_SP_S + WT, 0.00, Z_SP_BRK + 0.25, "limestone")
        add_art_deco_pilaster_ns(ext_mb, pu, V_SP_S - 0.008, -1, 0.00, Z_SP_FIN, width=0.72, depth=0.38)
    # 3 Recessed Carved Limestone Entrance Bays (dark bronze storefronts + fluted dark spandrels + dark bronze 2F/3F windows!)
    for bi in range(3):
        bua = sp_pil_us[bi] + 0.37
        bub = sp_pil_us[bi + 1] - 0.37
        bum = 0.5 * (bua + bub)
        # Limestone threshold sill (0.00..0.36) + dark bronze storefront double doors (0.36..2.62) + tall bronze transom (2.62..4.55)
        ext_mb.box(bua, bub, V_SP_S + 0.04, V_SP_S + WT, 0.00, 0.36, "limestone", face_mats={"bottom": None})
        glz_mb.box(bua + 0.082, bub - 0.082, V_SP_S + 0.14, V_SP_S + 0.26, 2.58, 2.66, "bronze_metal")
        glz_mb.box(bua + 0.02, bua + 0.08, V_SP_S + 0.14, V_SP_S + 0.26, 0.36, 4.55, "bronze_metal")
        glz_mb.box(bub - 0.08, bub - 0.02, V_SP_S + 0.14, V_SP_S + 0.26, 0.36, 4.55, "bronze_metal")
        # Dark bronze storefront door leaves with tall narrow glass lites & satin chrome panic push-bars
        for sgn in (-1, 1):
            da = bum + (0.015 if sgn > 0 else -(0.5*(bub-bua) - 0.085))
            db = bum + ((0.5*(bub-bua) - 0.085) if sgn > 0 else -0.015)
            dm = 0.5 * (da + db)
            glz_mb.box(da, db, V_SP_S + 0.17, V_SP_S + 0.24, 0.36, 0.68, "bronze_metal")
            glz_mb.box(da, da + 0.075, V_SP_S + 0.17, V_SP_S + 0.24, 0.68, 2.58, "bronze_metal")
            glz_mb.box(db - 0.075, db, V_SP_S + 0.17, V_SP_S + 0.24, 0.68, 2.58, "bronze_metal")
            glz_mb.box(da + 0.075, db - 0.075, V_SP_S + 0.17, V_SP_S + 0.24, 2.48, 2.58, "bronze_metal")
            glz_mb.box(dm - 0.016, dm + 0.016, V_SP_S + 0.18, V_SP_S + 0.23, 0.68, 2.48, "bronze_metal")
            glz_mb.box(da + 0.08, db - 0.08, V_SP_S + 0.20, V_SP_S + 0.216, 0.69, 2.47, "glass_clear",
                       face_mats={"top": None, "bottom": None, "east": None, "west": None})
            glz_mb.box(da + 0.10, db - 0.10, V_SP_S + 0.12, V_SP_S + 0.16, 1.24, 1.29, "chrome")
        # Tall dark-bronze glazed transom grille above doors (Z = 2.66..4.55)
        glz_mb.box(bua + 0.08, bub - 0.08, V_SP_S + 0.20, V_SP_S + 0.216, 2.68, 4.52, "glass_clear",
                   face_mats={"top": None, "bottom": None, "east": None, "west": None})
        for z_tm in (3.28, 3.92):
            glz_mb.box(bua + 0.08, bub - 0.08, V_SP_S + 0.16, V_SP_S + 0.26, z_tm - 0.025, z_tm + 0.025, "bronze_metal")
        glz_mb.box(bum - 0.025, bum + 0.025, V_SP_S + 0.16, V_SP_S + 0.26, 2.66, 4.54, "bronze_metal")
        # Limestone + recessed dark-bronze fluted Art Deco spandrel panels & dark-bronze 2F / 3F windows + limestone crown
        ext_mb.box(bua, bub, V_SP_S + 0.08, V_SP_S + WT, 4.55, 5.65, "limestone")
        glz_mb.box(bua + 0.08, bub - 0.08, V_SP_S + 0.03, V_SP_S + 0.075, 4.68, 5.52, "bronze_metal")
        for kr_s in range(5):
            ur_s = bua + 0.28 + kr_s * ((bub - bua - 0.56) / 4.0)
            glz_mb.box(ur_s - 0.025, ur_s + 0.025, V_SP_S + 0.01, V_SP_S + 0.03, 4.72, 5.48, "steel_truss")
        add_industrial_window_ns(glz_mb, bua, bub, V_SP_S + 0.22, 5.65, 8.15, n_bays=2, frame_mat="bronze_metal")
        ext_mb.box(bua, bub, V_SP_S + 0.08, V_SP_S + WT, 8.15, 10.05, "limestone")
        glz_mb.box(bua + 0.08, bub - 0.08, V_SP_S + 0.03, V_SP_S + 0.075, 8.35, 9.85, "bronze_metal")
        for kr_s in range(5):
            ur_s = bua + 0.28 + kr_s * ((bub - bua - 0.56) / 4.0)
            glz_mb.box(ur_s - 0.025, ur_s + 0.025, V_SP_S + 0.01, V_SP_S + 0.03, 8.40, 9.80, "steel_truss")
        add_industrial_window_ns(glz_mb, bua, bub, V_SP_S + 0.22, 10.05, 12.15, n_bays=2, frame_mat="bronze_metal")
        ext_mb.box(bua, bub, V_SP_S + 0.04, V_SP_S + WT, 12.15, Z_SP_BRK + 0.22, "limestone")
    # Classic open-frame black wrought-iron Art Deco cage lanterns on South Entrance Pavilion pilasters (sv_01!)
    for pu in sp_pil_us:
        add_lantern_ns(glz_mb, pu, V_SP_S - 0.39, 3.20, face_sign=-1)
    # Wide 3-step Indiana limestone entrance stoop & landing with bronze side railings (cleanly outside pilaster tips!)
    ext_mb.box(U_SP_W + 1.40, U_SP_E - 1.40, V_SP_S - 1.35, V_SP_S - 0.40, 0.00, 0.36, "limestone", face_mats={"bottom": None})
    ext_mb.box(U_SP_W + 1.40, U_SP_E - 1.40, V_SP_S - 1.72, V_SP_S - 1.35, 0.00, 0.24, "limestone", face_mats={"bottom": None})
    ext_mb.box(U_SP_W + 1.40, U_SP_E - 1.40, V_SP_S - 2.08, V_SP_S - 1.72, 0.00, 0.12, "limestone", face_mats={"bottom": None})
    for ru_sp in (U_SP_W + 1.56, U_SP_E - 1.56):
        glz_mb.ramp_v(ru_sp - 0.022, ru_sp + 0.022, V_SP_S - 2.02, V_SP_S - 1.32, 0.96, 1.01, 1.24, 1.29, "bronze_metal")
        glz_mb.box(ru_sp - 0.022, ru_sp + 0.022, V_SP_S - 1.32, V_SP_S - 0.44, 1.24, 1.29, "bronze_metal")
        glz_mb.cylinder(ru_sp, V_SP_S - 1.98, 0.12, 0.99, 0.022, "bronze_metal", 8)
        glz_mb.cylinder(ru_sp, V_SP_S - 1.32, 0.36, 1.27, 0.022, "bronze_metal", 8)
        glz_mb.cylinder(ru_sp, V_SP_S - 0.48, 0.36, 1.27, 0.022, "bronze_metal", 8)
    # Neat interior 2-step terrazzo threshold inside South Pavilion doors down to Z_F1
    int_mb.box(-4.35, 4.35, V_SP_S + WT + 0.05, V_SP_S + WT + 0.62, Z_F1 + 0.024, 0.22, "terrazzo", face_mats={"bottom": None})

    # 2. SOUTH HEADHOUSE FLANKING WINGS (W Stadium Ave, v = V_GH_S = -39.39)
    v_gs_out, v_gs_in = V_GH_S, V_GH_S + WT
    for wa, wb in [(U_GH_W, U_SP_W - 0.05), (U_SP_E + 0.05, U_GH_E)]:
        p_in_a = wa + (2.20 if wa < 0 else 1.40)
        p_in_b = wb - (1.40 if wa < 0 else 2.20)
        # Limestone foundation plinth (0.00..2.25) with 5 recessed dark grilled basement window wells (sv_02 & sv_03!)
        ext_mb.box(wa, wb, v_gs_out, v_gs_in, 0.00, 0.34, "limestone", face_mats={"bottom": None})
        ext_mb.box(wa, wb, v_gs_out, v_gs_in, 1.46, 2.25, "limestone")
        # Solid inner masonry backing behind basement wells so interior L1 floor stays watertight
        ext_mb.box(wa, wb, v_gs_in - 0.16, v_gs_in, 0.34, 1.46, "limestone")
        n_bw = 5
        cur_bu = wa
        for kb in range(n_bw):
            bu_c = p_in_a + (kb + 0.5) * ((p_in_b - p_in_a) / n_bw)
            ba, bb = bu_c - 0.85, bu_c + 0.85
            ext_mb.box(cur_bu, ba, v_gs_out, v_gs_in - 0.16, 0.34, 1.46, "limestone")
            # Dark bronze recessed basement window frame + glazed pane + 4 vertical security grille bars!
            glz_mb.box(ba + 0.01, bb - 0.01, v_gs_out + 0.10, v_gs_in - 0.17, 0.35, 0.41, "bronze_metal")
            glz_mb.box(ba + 0.01, bb - 0.01, v_gs_out + 0.10, v_gs_in - 0.17, 1.40, 1.45, "bronze_metal")
            glz_mb.box(ba + 0.01, ba + 0.06, v_gs_out + 0.10, v_gs_in - 0.17, 0.41, 1.40, "bronze_metal")
            glz_mb.box(bb - 0.06, bb - 0.01, v_gs_out + 0.10, v_gs_in - 0.17, 0.41, 1.40, "bronze_metal")
            glz_mb.box(ba + 0.06, bb - 0.06, v_gs_in - 0.21, v_gs_in - 0.19, 0.41, 1.40, "paint_black")
            for kg_b in range(1, 5):
                ug_b = ba + 0.06 + kg_b * ((bb - ba - 0.12) / 5.0)
                glz_mb.box(ug_b - 0.014, ug_b + 0.014, v_gs_out + 0.11, v_gs_out + 0.145, 0.41, 1.40, "bronze_metal")
            glz_mb.box(ba + 0.06, bb - 0.06, v_gs_out + 0.11, v_gs_out + 0.145, 0.89, 0.92, "bronze_metal")
            cur_bu = bb
        ext_mb.box(cur_bu, wb, v_gs_out, v_gs_in - 0.16, 0.34, 1.46, "limestone")
        ext_mb.box(wa, wb, v_gs_out - 0.07, v_gs_out - 0.008, 2.25, 2.40, "limestone")
        ext_mb.box(wa, p_in_a, v_gs_out, v_gs_in, 2.40, Z_GH_TOP - 0.29, "brick")
        ext_mb.box(p_in_b, wb, v_gs_out, v_gs_in, 2.40, Z_GH_TOP - 0.29, "brick")
        # 3 Horizontal Ribbon Window Bands (3F raised to 10.08..11.98 for authentic 0.93m interior knee wall!)
        ext_mb.box(p_in_a, p_in_b, v_gs_out, v_gs_in, 4.42, 5.66, "brick")
        ext_mb.box(p_in_a, p_in_b, v_gs_out, v_gs_in, 7.95, 9.99, "brick")
        ext_mb.box(p_in_a, p_in_b, v_gs_out, v_gs_in, 11.98, Z_GH_TOP - 0.29, "brick")
        for z_sill, z_top in [(2.42, 4.42), (5.75, 7.95), (10.08, 11.98)]:
            ext_mb.box(p_in_a + 0.01, p_in_b - 0.01, v_gs_out - 0.04, v_gs_in + 0.02, z_sill - 0.08, z_sill, "limestone")
            add_industrial_window_ns(glz_mb, p_in_a, p_in_b, v_gs_out + 0.22, z_sill, z_top, n_bays=10)
        # Continuous upper limestone belt course cleanly proud of outer brick face + coping
        ext_mb.box(wa, wb, v_gs_out - 0.08, v_gs_out - 0.008, 11.98, 12.22, "limestone")
        ext_mb.box(wa, wb, v_gs_out - 0.06, v_gs_in + 0.04, Z_GH_TOP - 0.28, Z_GH_TOP, "limestone")

    # 3. WEST & EAST HEADHOUSE SIDE FACADES (strictly clear of South corner coping -> ZERO SAT!)
    for side, u_ext, sgn in [("W", U_GH_W, -1), ("E", U_GH_E, +1)]:
        u_a = u_ext if sgn < 0 else (u_ext - WT)
        u_b = (u_ext + WT) if sgn < 0 else u_ext
        u_m0 = (u_ext - 0.08) if sgn < 0 else (u_ext + 0.008)
        u_m1 = (u_ext - 0.008) if sgn < 0 else (u_ext + 0.08)
        va0, vb0 = V_GH_S + WT + 0.06, V_GH_N - 0.09
        wva, wvb = va0 + 2.54, vb0 - 1.72
        # Limestone plinth with 5 recessed grilled basement window wells along West & East sides too!
        ext_mb.box(u_a, u_b, va0, vb0, 0.00, 0.34, "limestone", face_mats={"bottom": None})
        ext_mb.box(u_a, u_b, va0, vb0, 1.46, 2.25, "limestone")
        u_bk0 = (u_b - 0.16) if sgn < 0 else u_a
        u_bk1 = u_b if sgn < 0 else (u_a + 0.16)
        u_fr0 = u_a if sgn < 0 else (u_a + 0.16)
        u_fr1 = (u_b - 0.16) if sgn < 0 else u_b
        ext_mb.box(u_bk0, u_bk1, va0, vb0, 0.34, 1.46, "limestone")
        cur_bv = va0
        for kb in range(5):
            bv_c = wva + (kb + 0.5) * ((wvb - wva) / 5.0)
            bva_w, bvb_w = bv_c - 0.90, bv_c + 0.90
            ext_mb.box(u_fr0, u_fr1, cur_bv, bva_w, 0.34, 1.46, "limestone")
            u_g0 = (u_a + 0.10) if sgn < 0 else (u_a + 0.17)
            u_g1 = (u_b - 0.17) if sgn < 0 else (u_b - 0.10)
            glz_mb.box(u_g0, u_g1, bva_w + 0.01, bvb_w - 0.01, 0.35, 0.41, "bronze_metal")
            glz_mb.box(u_g0, u_g1, bva_w + 0.01, bvb_w - 0.01, 1.40, 1.45, "bronze_metal")
            glz_mb.box(u_g0, u_g1, bva_w + 0.01, bva_w + 0.06, 0.41, 1.40, "bronze_metal")
            glz_mb.box(u_g0, u_g1, bvb_w - 0.06, bvb_w - 0.01, 0.41, 1.40, "bronze_metal")
            u_gl = (u_b - 0.21) if sgn < 0 else (u_a + 0.19)
            glz_mb.box(u_gl, u_gl + 0.02, bva_w + 0.06, bvb_w - 0.06, 0.41, 1.40, "paint_black")
            u_gr = (u_a + 0.11) if sgn < 0 else (u_b - 0.145)
            for kg_b in range(1, 5):
                vg_b = bva_w + 0.06 + kg_b * ((bvb_w - bva_w - 0.12) / 5.0)
                glz_mb.box(u_gr, u_gr + 0.035, vg_b - 0.014, vg_b + 0.014, 0.41, 1.40, "bronze_metal")
            glz_mb.box(u_gr, u_gr + 0.035, bva_w + 0.06, bvb_w - 0.06, 0.89, 0.92, "bronze_metal")
            cur_bv = bvb_w
        ext_mb.box(u_fr0, u_fr1, cur_bv, vb0, 0.34, 1.46, "limestone")
        ext_mb.box(u_m0, u_m1, va0, vb0, 2.25, 2.40, "limestone")
        ext_mb.box(u_a, u_b, va0, wva, 2.40, Z_GH_TOP - 0.29, "brick")
        ext_mb.box(u_a, u_b, wvb, vb0, 2.40, Z_GH_TOP - 0.29, "brick")
        # 1F & 3F ribbons (3F raised to 10.08..11.98 for authentic 0.93m interior knee wall!)
        for z_sill, z_top in [(2.42, 4.42), (10.08, 11.98)]:
            ext_mb.box(u_a - 0.03, u_b + 0.03, wva + 0.01, wvb - 0.01, z_sill - 0.08, z_sill, "limestone")
            add_industrial_window_ew(glz_mb, 0.5 * (u_a + u_b), wva, wvb, z_sill, z_top, n_bays=12)
        # 2F Solid Brick Band punctured by 6 narrow vertical slot windows (brick stops below sill z=5.86 -> ZERO SAT!)
        ext_mb.box(u_a, u_b, wva, wvb, 4.42, 5.86, "brick")
        ext_mb.box(u_a, u_b, wva, wvb, 7.75, 9.99, "brick")
        slot_vs = [wva + (k + 0.5) * ((wvb - wva) / 6.0) for k in range(6)]
        cur_v = wva
        for sv in slot_vs:
            sa, sb = sv - 0.46, sv + 0.46
            ext_mb.box(u_a, u_b, cur_v, sa, 5.86, 7.75, "brick")
            ext_mb.box(u_a - 0.03, u_b + 0.03, sa + 0.01, sb - 0.01, 5.87, 5.95, "limestone")
            add_industrial_window_ew(glz_mb, 0.5 * (u_a + u_b), sa, sb, 5.95, 7.75, n_bays=1)
            cur_v = sb
        ext_mb.box(u_a, u_b, cur_v, wvb, 5.86, 7.75, "brick")
        ext_mb.box(u_a, u_b, wva, wvb, 11.98, Z_GH_TOP - 0.29, "brick")
        ext_mb.box(u_m0, u_m1, va0, vb0, 11.98, 12.22, "limestone")
        ext_mb.box(u_a - 0.05, u_b + 0.05, va0, vb0, Z_GH_TOP - 0.28, Z_GH_TOP, "limestone")

    # 4. SOUTH HEADHOUSE FLAT ROOF + 4 ICONIC PARALLEL N-S SKYLIGHT MONITORS (indiana_current_ortho_lamb.jpg!)
    # Punch 4 real skylight openings cleanly through the roof slab directly above the Upper Gymnasium!
    sky_us = [-21.0, -7.0, 7.0, 21.0]
    sky_hw = 3.65  # each monitor 7.30 m wide x 15.80 m long (v = -24.4..-8.6)
    sky_v0, sky_v1 = -24.40, -8.60
    # South roof strip (v = V_GH_S+WT..sky_v0) + North strip (v = sky_v1..V_GH_N)
    roof_mb.box(U_GH_W + WT + 0.01, U_GH_E - WT - 0.01, V_GH_S + WT + 0.01, sky_v0, Z_GH_ROOF - 0.26, Z_GH_ROOF, "roof_flat", face_mats={"bottom": "plaster_ceil"})
    roof_mb.box(U_GH_W + WT + 0.01, U_GH_E - WT - 0.01, sky_v1, V_GH_N - 0.01, Z_GH_ROOF - 0.26, Z_GH_ROOF, "roof_flat", face_mats={"bottom": "acoustic_deck"})
    # Roof strips between & flanking the 4 skylight monitors
    u_prev = U_GH_W + WT + 0.01
    for su in sky_us:
        roof_mb.box(u_prev, su - sky_hw, sky_v0, sky_v1, Z_GH_ROOF - 0.26, Z_GH_ROOF, "roof_flat", face_mats={"bottom": "acoustic_deck"})
        # Watertight Skylight Monitor Penthouse (solid North & South end walls sealed cleanly up to roof cap at +1.515!)
        roof_mb.box(su - sky_hw, su + sky_hw, sky_v0, sky_v0 + 0.35, Z_GH_ROOF - 0.26, Z_GH_ROOF + 1.515, "steel_bright")
        roof_mb.box(su - sky_hw, su + sky_hw, sky_v1 - 0.35, sky_v1, Z_GH_ROOF - 0.26, Z_GH_ROOF + 1.515, "steel_bright")
        # Side curbs + framed mullioned E & W skylight clerestory glazing
        for sgn_m in (-1, 1):
            ux = su + sgn_m * (sky_hw - 0.14)
            roof_mb.box(ux - 0.14, ux + 0.14, sky_v0 + 0.35, sky_v1 - 0.35, Z_GH_ROOF - 0.26, Z_GH_ROOF + 0.42, "steel_bright")
            # Top & bottom steel glazing header/sill channels
            glz_mb.box(ux - 0.055, ux + 0.055, sky_v0 + 0.355, sky_v1 - 0.355, Z_GH_ROOF + 0.422, Z_GH_ROOF + 0.47, "bronze_metal")
            glz_mb.box(ux - 0.055, ux + 0.055, sky_v0 + 0.355, sky_v1 - 0.355, Z_GH_ROOF + 1.46, Z_GH_ROOF + 1.515, "bronze_metal")
            # 8 vertical structural steel skylight mullions along E & W sides
            for km_s in range(1, 9):
                vm_s = (sky_v0 + 0.36) + km_s * ((sky_v1 - sky_v0 - 0.72) / 9.0)
                glz_mb.box(ux - 0.045, ux + 0.045, vm_s - 0.03, vm_s + 0.03, Z_GH_ROOF + 0.47, Z_GH_ROOF + 1.46, "bronze_metal")
            glz_mb.box(ux - 0.012, ux + 0.012, sky_v0 + 0.36, sky_v1 - 0.36, Z_GH_ROOF + 0.472, Z_GH_ROOF + 1.458, "skylight_glass",
                       face_mats={"top": None, "bottom": None, "north": None, "south": None})
        # Monitor watertight roof cap + perimeter metal flashing drip edge
        roof_mb.box(su - sky_hw - 0.12, su + sky_hw + 0.12, sky_v0 - 0.10, sky_v1 + 0.10, Z_GH_ROOF + 1.52, Z_GH_ROOF + 1.78, "roof_flat", face_mats={"bottom": "plaster_ceil"})
        roof_mb.box(su - sky_hw - 0.15, su + sky_hw + 0.15, sky_v0 - 0.13, sky_v0 - 0.102, Z_GH_ROOF + 1.50, Z_GH_ROOF + 1.80, "bronze_metal")
        roof_mb.box(su - sky_hw - 0.15, su + sky_hw + 0.15, sky_v1 + 0.102, sky_v1 + 0.13, Z_GH_ROOF + 1.50, Z_GH_ROOF + 1.80, "bronze_metal")
        u_prev = su + sky_hw
    roof_mb.box(u_prev, U_GH_E - WT - 0.01, sky_v0, sky_v1, Z_GH_ROOF - 0.26, Z_GH_ROOF, "roof_flat", face_mats={"bottom": "acoustic_deck"})


    # ========================================================================
    # PART C: NORTH FIELDHOUSE INTERIOR — 200M TRACK ARENA & STEEL ARCHES
    # ========================================================================
    # 1. 10 Monumental Sweeping Solid-Web Riveted Steel Plate-Girder Arches (wide center bay u=-6.8..+6.8 clears Scoreboard by >2.1m!)
    arch_us = [-39.6, -31.4, -23.2, -15.0, -6.8, 6.8, 15.0, 23.2, 31.4, 39.6]
    for au in arch_us:
        add_arched_steel_girder(struct_mb, au, V_FH_S + WT + 0.02, V_FH_N - WT - 0.02, z_base=Z_F1)
    # Articulated Interior Arena Masonry Stringcourses & Purdue Championship Banners on South Fieldhouse Wall (rich 1937 depth!)
    for idx_b in range(len(arch_us) - 1):
        ua_w = arch_us[idx_b] + 0.55
        ub_w = arch_us[idx_b + 1] - 0.55
        um_w = 0.5 * (ua_w + ub_w)
        # Limestone dado & upper belt stringcourses segmented cleanly between arch piers (ZERO SAT!)
        struct_mb.box(ua_w, ub_w, V_FH_S + WT + 0.015, V_FH_S + WT + 0.085, 6.18, 6.38, "limestone")
        struct_mb.box(ua_w, ub_w, V_FH_S + WT + 0.015, V_FH_S + WT + 0.065, 11.85, 12.05, "limestone")
        # Articulated brick wall relief panels in upper masonry zone
        if abs(um_w) > 8.0:
            struct_mb.box(ua_w + 0.45, ub_w - 0.45, V_FH_S + WT + 0.015, V_FH_S + WT + 0.055, 6.45, 11.78, "brick_arena")
            # Hanging Purdue Old Gold & Black Championship Banners in bays flanking the scoreboard!
            if abs(um_w) < 34.0:
                furn_mb.box(um_w - 1.15, um_w + 1.15, V_FH_S + WT + 0.08, V_FH_S + WT + 0.14, 11.35, 11.45, "bronze_metal")
                furn_mb.box(um_w - 1.05, um_w + 1.05, V_FH_S + WT + 0.09, V_FH_S + WT + 0.13, 8.20, 11.35, "paint_black")
                furn_mb.box(um_w - 0.92, um_w + 0.92, V_FH_S + WT + 0.132, V_FH_S + WT + 0.145, 8.38, 11.18, "purdue_gold")
                furn_mb.box(um_w - 0.72, um_w + 0.72, V_FH_S + WT + 0.146, V_FH_S + WT + 0.156, 8.65, 10.90, "paint_black")
                furn_mb.box(um_w - 0.50, um_w + 0.50, V_FH_S + WT + 0.158, V_FH_S + WT + 0.166, 9.65, 10.25, "purdue_gold")
    # Longitudinal Steel Roof Purlins spanning E-W between all 10 steel arches
    for pv_p in [V_GABLE_S + 2.5, V_GABLE_S + 7.5, V_GABLE_S + 13.0, V_FH_C, V_GABLE_N - 13.0, V_GABLE_N - 7.5, V_GABLE_N - 2.5]:
        z_p = fh_roof_z(pv_p) - 0.42
        struct_mb.box(U_FH_W + WT + 0.05, U_FH_E - WT - 0.05, pv_p - 0.11, pv_p + 0.11, z_p - 0.24, z_p, "steel_truss")
    # Suspended Arena High-Bay Industrial LED Pendant Fixtures hanging cleanly from the steel arches!
    for au in (-32.0, -16.0, 0.0, 16.0, 32.0):
        for pv_l in (V_FH_C - 10.5, V_FH_C, V_FH_C + 10.5):
            z_hang = fh_roof_z(pv_l) - 2.40
            z_top_r = fh_roof_z(pv_l) - 0.50
            struct_mb.cylinder(au, pv_l, z_hang + 0.18, z_top_r, 0.028, "bronze_metal", 8)
            struct_mb.cylinder(au, pv_l, z_hang + 0.06, z_hang + 0.22, 0.52, "steel_bright", 16)
            struct_mb.cylinder(au, pv_l, z_hang, z_hang + 0.05, 0.46, "led_arena", 16, cap_top=False)

    # 2. 200-Meter 6-Lane Red-Terracotta Rekortan Indoor Track Oval (100% clear of bleachers!)
    # Fits cleanly inside u = -37.5..+37.5 (75m length), v = V_FH_C-16.5..V_FH_C+16.5 (33m width)!
    trk_sh = 19.8  # half-straightaway length
    r_in_trk = 10.20
    r_out_trk = 16.20  # 6 lanes x 1.00 m each!
    add_oval_ring(struct_mb, 0.0, V_FH_C, trk_sh, r_in_trk, r_out_trk, Z_F1 + 0.008, Z_F1 + 0.022, "track_red", segs_turn=28)
    # 7 Crisp Painted White Lane Lines (bottom=None, +8mm above track surface -> ZERO SAT!)
    for kl in range(7):
        rl = r_in_trk + kl * 1.00
        add_oval_ring(struct_mb, 0.0, V_FH_C, trk_sh, rl - 0.03, rl + 0.03, Z_F1 + 0.028, Z_F1 + 0.034, "paint_white", segs_turn=28)
    # Start / Finish white line across South straightaway (+8mm proud above lane lines -> ZERO same-mat SAT!)
    struct_mb.box(6.0, 6.12, V_FH_C - r_out_trk + 0.05, V_FH_C - r_in_trk - 0.05, Z_F1 + 0.036, Z_F1 + 0.043, "paint_white", face_mats={"bottom": None})

    # 3. Purdue Old Gold & Black Infield Arena (long-jump runway + sand pit, high-jump mat, pole-vault mat, Motion-P emblem!)
    # Dark charcoal athletic infield slab inside oval
    in_pts = []
    for k in range(25):
        a = -0.5 * math.pi + math.pi * k / 24
        in_pts.append((trk_sh + (r_in_trk - 0.04) * math.cos(a), V_FH_C + (r_in_trk - 0.04) * math.sin(a)))
    for k in range(25):
        a = 0.5 * math.pi + math.pi * k / 24
        in_pts.append((-trk_sh + (r_in_trk - 0.04) * math.cos(a), V_FH_C + (r_in_trk - 0.04) * math.sin(a)))
    struct_mb.prism_poly(in_pts, Z_F1 + 0.008, Z_F1 + 0.020, "infield_dark", mat_top="infield_dark", mat_bot=None)
    # Center Purdue Motion-P Infield Medallion (8.0 m x 8.0 m packed emblem, +10mm proud -> ZERO SAT!)
    struct_mb.quad((-4.2, V_FH_C - 4.2, Z_F1 + 0.030), (4.2, V_FH_C - 4.2, Z_F1 + 0.030),
                   (4.2, V_FH_C + 4.2, Z_F1 + 0.030), (-4.2, V_FH_C + 4.2, Z_F1 + 0.030), "sign_motion_p", uv=True)
    # Long-Jump / Triple-Jump Rekortan Runway & Recessed Sand Pit (South infield)
    struct_mb.box(-22.0, 12.0, V_FH_C - 7.80, V_FH_C - 6.40, Z_F1 + 0.026, Z_F1 + 0.036, "track_red", face_mats={"bottom": None})
    struct_mb.box(12.05, 12.35, V_FH_C - 7.75, V_FH_C - 6.45, Z_F1 + 0.028, Z_F1 + 0.038, "paint_white", face_mats={"bottom": None})
    struct_mb.box(12.50, 21.50, V_FH_C - 8.50, V_FH_C - 5.70, Z_F1 + 0.026, Z_F1 + 0.095, "concrete", face_mats={"bottom": None})
    struct_mb.box(12.75, 21.25, V_FH_C - 8.25, V_FH_C - 5.95, Z_F1 + 0.102, Z_F1 + 0.115, "sand_pit", face_mats={"bottom": None})
    # High-Jump Landing Mat & Steel Standards (West infield)
    furn_mb.box(-24.5, -18.5, V_FH_C - 2.4, V_FH_C + 2.4, Z_F1 + 0.028, Z_F1 + 0.72, "jump_mat_blue", face_mats={"bottom": None})
    for sv_hj in (V_FH_C - 2.65, V_FH_C + 2.65):
        furn_mb.box(-18.2, -17.6, sv_hj - 0.25, sv_hj + 0.25, Z_F1 + 0.028, Z_F1 + 0.09, "steel_bright", face_mats={"bottom": None})
        furn_mb.cylinder(-17.9, sv_hj, Z_F1 + 0.09, Z_F1 + 2.45, 0.032, "steel_bright", 10)
    furn_mb.box(-17.94, -17.86, V_FH_C - 2.65, V_FH_C + 2.65, Z_F1 + 2.02, Z_F1 + 2.06, "purdue_gold")
    # Pole-Vault Runway, Landing Pit & Tall Standards (North-East infield)
    struct_mb.box(-16.0, 14.0, V_FH_C + 6.40, V_FH_C + 7.60, Z_F1 + 0.026, Z_F1 + 0.036, "track_red", face_mats={"bottom": None})
    furn_mb.box(14.5, 21.5, V_FH_C + 4.4, V_FH_C + 9.4, Z_F1 + 0.028, Z_F1 + 0.88, "jump_mat_blue", face_mats={"bottom": None})
    for sv_pv in (V_FH_C + 4.2, V_FH_C + 9.6):
        furn_mb.cylinder(14.8, sv_pv, Z_F1 + 0.03, Z_F1 + 5.60, 0.04, "steel_bright", 10)
    furn_mb.box(14.76, 14.84, V_FH_C + 4.2, V_FH_C + 9.6, Z_F1 + 4.95, Z_F1 + 5.00, "purdue_gold")

    # 4. Elevated North & South Spectator Bleacher Grandstands (strictly OUTSIDE track oval -> v < 2.2 and v > 38.4!)
    for side_b, v_front, dir_v in [("S", 1.85, -1), ("N", 38.85, +1)]:
        for u_sec0, u_sec1 in [(-33.5, -5.0), (5.0, 33.5)]:
            for row in range(8):
                vr0 = v_front + dir_v * (row * 0.72)
                vr1 = vr0 + dir_v * 0.70
                va_r, vb_r = min(vr0, vr1), max(vr0, vr1)
                zr = Z_F1 + 0.45 + row * 0.44
                struct_mb.box(u_sec0, u_sec1, va_r, vb_r, Z_F1 + 0.01, zr, "concrete", face_mats={"bottom": None})
                # Warm oak bench plank on each spectator tier (+10mm above concrete riser!)
                furn_mb.box(u_sec0 + 0.15, u_sec1 - 0.15, va_r + 0.12, vb_r - 0.12, zr + 0.012, zr + 0.075, "oak_wood", face_mats={"bottom": None})
            # Front safety rail along bleacher aisle
            vr_g = v_front - dir_v * 0.10
            furn_mb.box(u_sec0, u_sec1, vr_g - 0.025, vr_g + 0.025, Z_F1 + 0.96, Z_F1 + 1.02, "bronze_metal")
            for k_p in range(10):
                up = u_sec0 + k_p * ((u_sec1 - u_sec0) / 9.0)
                furn_mb.cylinder(up, vr_g, Z_F1 + 0.01, Z_F1 + 0.96, 0.024, "bronze_metal", 8)

    # 5. Glowing Purdue Track & Field LED Scoreboard mounted cleanly inside wide u=-6.8..+6.8 central clear bay (>2.1m clear of all arches!)
    furn_mb.box(-4.20, 4.20, V_FH_S + WT + 0.04, V_FH_S + WT + 0.34, 6.55, 10.15, "bronze_metal")
    furn_mb.box(-4.26, 4.26, V_FH_S + WT + 0.04, V_FH_S + WT + 0.38, 10.15, 10.26, "purdue_gold")
    furn_mb.box(-4.26, 4.26, V_FH_S + WT + 0.04, V_FH_S + WT + 0.38, 6.44, 6.55, "purdue_gold")
    furn_mb.quad((4.02, V_FH_S + WT + 0.355, 6.72), (-4.02, V_FH_S + WT + 0.355, 6.72),
                 (-4.02, V_FH_S + WT + 0.355, 9.98), (4.02, V_FH_S + WT + 0.355, 9.98), "sign_scoreboard", uv=True)


    # ========================================================================
    # PART D: SOUTH GYMNASIUM HEADHOUSE — COMPLETE WALKABLE 3-LEVEL INTERIOR!
    # ========================================================================
    # 1. Clean Interior Plaster Wall Linings wrapping South/East/West Headhouse Walls (ZERO raw brick indoors!)
    #    South Headhouse Room Zoning:
    #      LEVEL 1 (Z = 0.08..4.65):
    #        - Central Grand Art Deco Lobby & Purdue Hall of Heritage: u = -7.2..+7.2, v = -46.4..-5.8 (straight through to Fieldhouse!)
    #        - West Wing (u = -31.6..-7.4, v = -38.9..-5.8): Blake Wrestling Training Center (v=-28.5..-6.2) + SW Stairwell & Lobby Vestibule!
    #        - East Wing (u = +7.4..+31.6, v = -38.9..-5.8): HK Biomechanics Lab (South), Admin Offices (Mid), Men's/Women's Tiled Locker/ADA Restrooms (North), SE Stairwell!
    #      LEVEL 2 (Z = 4.65..9.15) & DOUBLE-HEIGHT UPPER GYMNASIUM (Z = 4.65..13.20!):
    #        - Historic 1937 Upper Main Gymnasium: u = -31.5..+31.5, v = -25.8..-6.2 (2 full regulation maple basketball courts directly beneath the 4 glowing skylight monitors!)
    #        - South 2F Academic Corridor & Health/Kinesiology Classrooms: u = -31.5..+31.5, v = -38.9..-26.1
    #      LEVEL 3 (Z = 9.15..13.20, South Academic Wing ONLY, v = -38.9..-26.1):
    #        - Athletic Training Lab (West), Film/Conference Room (Center Pavilion), Exercise Physiology Lab (East), overlooking Gym!

    # Structural Floor Slabs (L2 & L3) cleanly leaving openings for BOTH East & West switchback stairwells!
    # Stairwell shafts: West Stair (u = -11.4..-7.4, v = -32.8..-26.4), East Stair (u = +7.4..+11.4, v = -32.8..-26.4)
    # Level 2 slab (Z_F2 - 0.28 .. Z_F2 = 4.65):
    int_mb.box(U_GH_W + WT + 0.02, U_GH_E - WT - 0.02, -26.35, V_GH_N - 0.02, Z_F2 - 0.28, Z_F2, "concrete", face_mats={"bottom": "plaster_ceil"})
    int_mb.box(U_GH_W + WT + 0.02, -11.45, V_GH_S + WT + 0.02, -26.36, Z_F2 - 0.28, Z_F2, "concrete", face_mats={"bottom": "plaster_ceil"})
    int_mb.box(11.45, U_GH_E - WT - 0.02, V_GH_S + WT + 0.02, -26.36, Z_F2 - 0.28, Z_F2, "concrete", face_mats={"bottom": "plaster_ceil"})
    int_mb.box(-7.35, 7.35, V_GH_S + WT + 0.02, -26.36, Z_F2 - 0.28, Z_F2, "concrete", face_mats={"bottom": "plaster_ceil"})
    int_mb.box(-11.44, -7.36, V_GH_S + WT + 0.02, -32.85, Z_F2 - 0.28, Z_F2, "concrete", face_mats={"bottom": "plaster_ceil"})
    int_mb.box(7.36, 11.44, V_GH_S + WT + 0.02, -32.85, Z_F2 - 0.28, Z_F2, "concrete", face_mats={"bottom": "plaster_ceil"})
    # South Pavilion 2F & 3F slabs
    int_mb.box(U_SP_W + WT + 0.02, U_SP_E - WT - 0.02, V_SP_S + WT + 0.02, V_SP_N + 0.02, Z_F2 - 0.28, Z_F2, "concrete", face_mats={"bottom": "plaster_ceil"})
    int_mb.box(U_SP_W + WT + 0.02, U_SP_E - WT - 0.02, V_SP_S + WT + 0.02, V_SP_N + 0.02, Z_F3 - 0.28, Z_F3, "concrete", face_mats={"bottom": "plaster_ceil"})
    # Level 3 slab (South Academic Wing v = V_GH_S+WT..-26.35 ONLY, leaving v = -26.35..-5.75 double-height Upper Gymnasium!)
    int_mb.box(U_GH_W + WT + 0.02, -11.45, V_GH_S + WT + 0.02, -26.36, Z_F3 - 0.28, Z_F3, "concrete", face_mats={"bottom": "plaster_ceil"})
    int_mb.box(11.45, U_GH_E - WT - 0.02, V_GH_S + WT + 0.02, -26.36, Z_F3 - 0.28, Z_F3, "concrete", face_mats={"bottom": "plaster_ceil"})
    int_mb.box(-7.35, 7.35, V_GH_S + WT + 0.02, -26.36, Z_F3 - 0.28, Z_F3, "concrete", face_mats={"bottom": "plaster_ceil"})
    int_mb.box(-11.44, -7.36, V_GH_S + WT + 0.02, -32.85, Z_F3 - 0.28, Z_F3, "concrete", face_mats={"bottom": "plaster_ceil"})
    int_mb.box(7.36, 11.44, V_GH_S + WT + 0.02, -32.85, Z_F3 - 0.28, Z_F3, "concrete", face_mats={"bottom": "plaster_ceil"})

    # Full-height interior wall separating South Academic Wing (v < -26.35) from Upper Gymnasium (v > -26.35) on L2 & L3
    # With twin framed double oak & glass gymnasium entrances on L2 at u = -16.0 and +16.0!
    for ua_g, ub_g in [(U_GH_W + WT + 0.05, -17.30), (-14.70, 14.70), (17.30, U_GH_E - WT - 0.05)]:
        int_mb.box(ua_g, ub_g, -26.34, -26.06, Z_F2 + 0.01, Z_GH_ROOF - 0.28, "plaster")
    for du_g in (-16.0, 16.0):
        int_mb.box(du_g - 1.30, du_g + 1.30, -26.34, -26.06, Z_F2 + 2.57, Z_GH_ROOF - 0.28, "plaster")
        add_framed_double_door_ns(glz_mb, du_g, -26.20, Z_F2 + 0.01, width=2.56, height=2.56, leaf_mat="oak_wood")

    # Clean Interior Plaster Perimeter Lining strictly between floor/ceiling datums (ZERO slab-edge SAT & ZERO raw brick indoors!)
    # 1) South face of Fieldhouse dividing wall lined in plaster across Headhouse L1, L2, L3 (leaving central lobby portal u=-3.2..+3.2 open on L1!)
    for ua_d, ub_d in [(U_GH_W + WT + 0.08, -3.25), (3.25, U_GH_E - WT - 0.08)]:
        int_mb.box(ua_d, ub_d, V_GH_N - 0.07, V_GH_N - 0.02, Z_F1 + 0.03, Z_F2 - 0.31, "plaster")
    int_mb.box(-3.25, 3.25, V_GH_N - 0.07, V_GH_N - 0.02, 3.26, Z_F2 - 0.31, "plaster")
    int_mb.box(U_GH_W + WT + 0.08, U_GH_E - WT - 0.08, V_GH_N - 0.07, V_GH_N - 0.02, Z_F2 + 0.03, Z_GH_ROOF - 0.30, "plaster")
    # 2) Horizontal plaster spandrel linings below/above EVERY window band on South, East, West Headhouse walls (incl. 0.93m 3F knee wall!)
    #    South Headhouse wall (has L1, L2, L3 slabs!)
    for z_la, z_lb in [(Z_F1 + 0.03, 2.38), (Z_F2 + 0.03, 5.71), (7.98, Z_F3 - 0.30), (Z_F3 + 0.03, 10.04), (12.01, Z_GH_ROOF - 0.30)]:
        int_mb.box(U_GH_W + WT + 0.07, U_SP_W - 0.02, V_GH_S + WT + 0.015, V_GH_S + WT + 0.06, z_la, z_lb, "plaster")
        int_mb.box(U_SP_E + 0.02, U_GH_E - WT - 0.07, V_GH_S + WT + 0.015, V_GH_S + WT + 0.06, z_la, z_lb, "plaster")
    #    West & East Headhouse walls split cleanly at v = -26.35 (South Academic Wing has L3 slab; North Upper Gym is double-height!)
    for u_pa, u_pb in [(U_GH_W + WT + 0.015, U_GH_W + WT + 0.06), (U_GH_E - WT - 0.06, U_GH_E - WT - 0.015)]:
        # Full length L1 lower (0.11..2.38), L2 lower (4.68..5.71), and 3F upper header (12.01..13.15)
        for z_la, z_lb in [(Z_F1 + 0.03, 2.38), (Z_F2 + 0.03, 5.71), (12.01, Z_GH_ROOF - 0.30)]:
            int_mb.box(u_pa, u_pb, V_GH_S + WT + 0.07, V_GH_N - 0.08, z_la, z_lb, "plaster")
        # South Academic Wing (v = V_GH_S+WT+0.07 .. -26.36): L2 upper (7.98..8.85) + L3 proper 0.93m knee wall (9.18..10.04)!
        int_mb.box(u_pa, u_pb, V_GH_S + WT + 0.07, -26.36, 7.98, Z_F3 - 0.30, "plaster")
        int_mb.box(u_pa, u_pb, V_GH_S + WT + 0.07, -26.36, Z_F3 + 0.03, 10.04, "plaster")
        # North Double-Height Upper Gym (v = -26.05 .. V_GH_N - 0.08): continuous solid plaster from 7.98 ALL THE WAY UP to 10.04 (ZERO raw brick strip!)
        int_mb.box(u_pa, u_pb, -26.05, V_GH_N - 0.08, 7.98, 10.04, "plaster")
    # 3) Corner brick pier interior plaster wraps across 1F, 2F & 3F window bands (ZERO raw brick patches!)
    for z_wa, z_wb in [(2.38, 4.35), (5.71, 7.98), (10.04, 12.01)]:
        # South Headhouse corner piers (West & East ends + flanking South Pavilion)
        int_mb.box(U_GH_W + WT + 0.07, U_GH_W + 2.20, V_GH_S + WT + 0.015, V_GH_S + WT + 0.06, z_wa, z_wb, "plaster")
        int_mb.box(U_SP_W - 1.40, U_SP_W - 0.02, V_GH_S + WT + 0.015, V_GH_S + WT + 0.06, z_wa, z_wb, "plaster")
        int_mb.box(U_SP_E + 0.02, U_SP_E + 1.40, V_GH_S + WT + 0.015, V_GH_S + WT + 0.06, z_wa, z_wb, "plaster")
        int_mb.box(U_GH_E - 2.20, U_GH_E - WT - 0.07, V_GH_S + WT + 0.015, V_GH_S + WT + 0.06, z_wa, z_wb, "plaster")
        # East & West Headhouse corner piers (South & North ends)
        va0_i, vb0_i = V_GH_S + WT + 0.07, V_GH_N - 0.09
        wva_i, wvb_i = va0_i + 2.53, vb0_i - 1.72
        for u_pa, u_pb in [(U_GH_W + WT + 0.015, U_GH_W + WT + 0.06), (U_GH_E - WT - 0.06, U_GH_E - WT - 0.015)]:
            int_mb.box(u_pa, u_pb, va0_i, wva_i, z_wa, z_wb, "plaster")
            int_mb.box(u_pa, u_pb, wvb_i, vb0_i, z_wa, z_wb, "plaster")
    # 4) Interior plaster lining segmented cleanly around the 6 East & West 2F vertical slot windows + interior casings on ALL windows!
    va0_s, vb0_s = V_GH_S + WT + 0.06, V_GH_N - 0.09
    wva_s, wvb_s = va0_s + 2.54, vb0_s - 1.72
    slot_vs_i = [wva_s + (k + 0.5) * ((wvb_s - wva_s) / 6.0) for k in range(6)]
    for u_pa, u_pb in [(U_GH_W + WT + 0.015, U_GH_W + WT + 0.06), (U_GH_E - WT - 0.06, U_GH_E - WT - 0.015)]:
        int_mb.box(u_pa, u_pb, wva_s, wvb_s, 5.71, 5.93, "plaster")
        int_mb.box(u_pa, u_pb, wva_s, wvb_s, 7.77, 7.98, "plaster")
        cur_vi = wva_s
        for svi in slot_vs_i:
            sa_i, sb_i = svi - 0.47, svi + 0.47
            int_mb.box(u_pa, u_pb, cur_vi, sa_i, 5.93, 7.77, "plaster")
            cur_vi = sb_i
        int_mb.box(u_pa, u_pb, cur_vi, wvb_s, 5.93, 7.77, "plaster")
    # Interior window reveal liners, oak sill boards & painted white casings for ALL Headhouse windows (ZERO raw brick peeking in reveals!)
    for wa, wb in [(U_GH_W, U_SP_W - 0.05), (U_SP_E + 0.05, U_GH_E)]:
        p_in_a = wa + (2.20 if wa < 0 else 1.40)
        p_in_b = wb - (1.40 if wa < 0 else 2.20)
        for z_sill, z_top in [(2.42, 4.34), (5.75, 7.95), (10.08, 11.98)]:
            add_interior_window_casing_ns(int_mb, p_in_a, p_in_b, V_GH_S + WT, z_sill, z_top, sill_mat="oak_wood")
    for u_in_w, sgn_in_w in [(U_GH_W + WT, +1), (U_GH_E - WT, -1)]:
        for z_sill, z_top in [(2.42, 4.34), (10.08, 11.98)]:
            add_interior_window_casing_ew(int_mb, u_in_w, sgn_in_w, wva_s, wvb_s, z_sill, z_top, sill_mat="oak_wood")
        for svi in slot_vs_i:
            add_interior_window_casing_ew(int_mb, u_in_w, sgn_in_w, svi - 0.46, svi + 0.46, 5.95, 7.75, sill_mat="oak_wood")
    # 5) South Central Pavilion COMPLETE Interior Plaster Lining (East, West AND South walls around all 3 windows on L1, L2 & L3!)
    for z_pa, z_pb in [(Z_F1 + 0.03, Z_F2 - 0.31), (Z_F2 + 0.03, Z_F3 - 0.31), (Z_F3 + 0.03, Z_SP_BRK - 0.68)]:
        int_mb.box(U_SP_W + WT + 0.015, U_SP_W + WT + 0.06, V_SP_S + WT + 0.07, V_SP_N - 0.02, z_pa, z_pb, "plaster")
        int_mb.box(U_SP_E - WT - 0.06, U_SP_E - WT - 0.015, V_SP_S + WT + 0.07, V_SP_N - 0.02, z_pa, z_pb, "plaster")
    # L1 South Pavilion flanking piers lined cleanly indoors
    int_mb.box(U_SP_W + WT + 0.07, -4.67, V_SP_S + WT + 0.015, V_SP_S + WT + 0.06, Z_F1 + 0.03, Z_F2 - 0.31, "plaster")
    int_mb.box( 4.67, U_SP_E - WT - 0.07, V_SP_S + WT + 0.015, V_SP_S + WT + 0.06, Z_F1 + 0.03, Z_F2 - 0.31, "plaster")
    # L2 & L3 South Pavilion South Wall continuous interior plaster lining cleanly punched ONLY for the 3 recessed windows + oak sills!
    for z_fl_p, z_cl_p, zw0_p, zw1_p in [(Z_F2, Z_F3 - 0.30, 5.65, 8.15), (Z_F3, Z_SP_BRK - 0.68, 10.05, 12.15)]:
        int_mb.box(U_SP_W + WT + 0.07, U_SP_E - WT - 0.07, V_SP_S + WT + 0.015, V_SP_S + WT + 0.06, z_fl_p + 0.03, zw0_p - 0.02, "plaster")
        int_mb.box(U_SP_W + WT + 0.07, U_SP_E - WT - 0.07, V_SP_S + WT + 0.015, V_SP_S + WT + 0.06, zw1_p + 0.02, z_cl_p - 0.01, "plaster")
        cur_up = U_SP_W + WT + 0.07
        for bi in range(3):
            bua_p = sp_pil_us[bi] + 0.37
            bub_p = sp_pil_us[bi + 1] - 0.37
            int_mb.box(cur_up, bua_p, V_SP_S + WT + 0.015, V_SP_S + WT + 0.06, zw0_p - 0.02, zw1_p + 0.02, "plaster")
            add_interior_window_casing_ns(int_mb, bua_p, bub_p, V_SP_S + WT, zw0_p, zw1_p, sill_mat="oak_wood")
            cur_up = bub_p
        int_mb.box(cur_up, U_SP_E - WT - 0.07, V_SP_S + WT + 0.015, V_SP_S + WT + 0.06, zw0_p - 0.02, zw1_p + 0.02, "plaster")
    # Continuous dark-oak interior baseboards across L1, L2 & L3 Headhouse perimeter rooms!
    for z_bb in (Z_F1 + 0.026, Z_F2 + 0.026, Z_F3 + 0.026):
        int_mb.box(U_SP_W + WT + 0.062, U_SP_W + WT + 0.082, V_SP_S + WT + 0.08, V_SP_N - 0.04, z_bb, z_bb + 0.14, "walnut_wood", face_mats={"bottom": None})
        int_mb.box(U_SP_E - WT - 0.082, U_SP_E - WT - 0.062, V_SP_S + WT + 0.08, V_SP_N - 0.04, z_bb, z_bb + 0.14, "walnut_wood", face_mats={"bottom": None})
        if z_bb > Z_F2:
            int_mb.box(U_SP_W + WT + 0.085, U_SP_E - WT - 0.085, V_SP_S + WT + 0.062, V_SP_S + WT + 0.082, z_bb, z_bb + 0.14, "walnut_wood", face_mats={"bottom": None})
        int_mb.box(U_GH_W + WT + 0.085, U_SP_W - 0.04, V_GH_S + WT + 0.062, V_GH_S + WT + 0.082, z_bb, z_bb + 0.14, "walnut_wood", face_mats={"bottom": None})
        int_mb.box(U_SP_E + 0.04, U_GH_E - WT - 0.085, V_GH_S + WT + 0.062, V_GH_S + WT + 0.082, z_bb, z_bb + 0.14, "walnut_wood", face_mats={"bottom": None})
        int_mb.box(U_GH_W + WT + 0.062, U_GH_W + WT + 0.082, V_GH_S + WT + 0.085, -26.40, z_bb, z_bb + 0.14, "walnut_wood", face_mats={"bottom": None})
        int_mb.box(U_GH_E - WT - 0.082, U_GH_E - WT - 0.062, V_GH_S + WT + 0.085, -26.40, z_bb, z_bb + 0.14, "walnut_wood", face_mats={"bottom": None})

    # 2. GRAND SOUTH ART DECO ENTRANCE LOBBY & PURDUE HALL OF HERITAGE (L1, u=-7.0..+7.0, v=-46.2..-5.9)
    int_mb.box(-6.62, 6.62, V_SP_S + WT + 0.05, V_GH_N - 0.06, Z_F1 + 0.008, Z_F1 + 0.022, "terrazzo", face_mats={"bottom": None})
    # Inlaid Art Deco Dark-Bronze & Old-Gold Geometric Lobby Floor Border + Center Diamond Medallion (+8mm proud of terrazzo!)
    int_mb.box(-4.40, 4.40, -44.36, -44.22, Z_F1 + 0.026, Z_F1 + 0.032, "bronze_metal", face_mats={"bottom": None})
    int_mb.box(-4.40, 4.40, -24.32, -24.18, Z_F1 + 0.026, Z_F1 + 0.032, "bronze_metal", face_mats={"bottom": None})
    int_mb.box(-4.40, -4.26, -44.22, -24.32, Z_F1 + 0.026, Z_F1 + 0.032, "bronze_metal", face_mats={"bottom": None})
    int_mb.box( 4.26,  4.40, -44.22, -24.32, Z_F1 + 0.026, Z_F1 + 0.032, "bronze_metal", face_mats={"bottom": None})
    int_mb.box(-4.20, 4.20, -44.16, -44.02, Z_F1 + 0.028, Z_F1 + 0.034, "purdue_gold", face_mats={"bottom": None})
    int_mb.box(-4.20, 4.20, -24.52, -24.38, Z_F1 + 0.028, Z_F1 + 0.034, "purdue_gold", face_mats={"bottom": None})
    int_mb.box(-4.20, -4.06, -44.02, -24.52, Z_F1 + 0.028, Z_F1 + 0.034, "purdue_gold", face_mats={"bottom": None})
    int_mb.box( 4.06,  4.20, -44.02, -24.52, Z_F1 + 0.028, Z_F1 + 0.034, "purdue_gold", face_mats={"bottom": None})
    # Central Art Deco diamond terrazzo medallion ahead of reception desk
    int_mb.prism_poly([(0.0, -41.6), (1.8, -39.8), (0.0, -38.0), (-1.8, -39.8)], Z_F1 + 0.026, Z_F1 + 0.032, "bronze_metal", mat_top="bronze_metal", mat_bot=None)
    int_mb.prism_poly([(0.0, -41.2), (1.4, -39.8), (0.0, -38.4), (-1.4, -39.8)], Z_F1 + 0.033, Z_F1 + 0.039, "purdue_gold", mat_top="purdue_gold", mat_bot=None)
    # East & West Lobby Partitions (u = -7.25 & +7.25) with wide framed corridor openings into East & West wings!
    for sgn_l in (-1, 1):
        ul = sgn_l * 7.25
        int_mb.box(ul - 0.12, ul + 0.12, -38.88, -35.2, Z_F1 + 0.02, Z_F2 - 0.30, "plaster")
        int_mb.box(ul - 0.12, ul + 0.12, -32.6, -18.0, Z_F1 + 0.02, Z_F2 - 0.30, "plaster")
        int_mb.box(ul - 0.12, ul + 0.12, -15.2,  -5.9, Z_F1 + 0.02, Z_F2 - 0.30, "plaster")
        int_mb.box(ul - 0.12, ul + 0.12, -35.2, -32.6, Z_F1 + 2.65, Z_F2 - 0.30, "plaster")
        int_mb.box(ul - 0.12, ul + 0.12, -18.0, -15.2, Z_F1 + 2.65, Z_F2 - 0.30, "plaster")
        # Walnut door jamb casings around corridor portals + lobby baseboards
        for vp_a, vp_b in [(-35.2, -32.6), (-18.0, -15.2)]:
            glz_mb.box(ul - 0.14, ul + 0.14, vp_a - 0.02, vp_a + 0.06, Z_F1 + 0.025, Z_F1 + 2.65, "walnut_wood")
            glz_mb.box(ul - 0.14, ul + 0.14, vp_b - 0.06, vp_b + 0.02, Z_F1 + 0.025, Z_F1 + 2.65, "walnut_wood")
            glz_mb.box(ul - 0.14, ul + 0.14, vp_a + 0.06, vp_b - 0.06, Z_F1 + 2.57, Z_F1 + 2.65, "walnut_wood")
        # Fluted Art Deco limestone lobby piers projecting strictly INTO the lobby (clear of stairwells -> ZERO SAT!)
        for vp in (-37.0, -31.0, -24.5, -19.5, -13.0, -8.0):
            pa_u, pb_u = (-7.12, -6.82) if sgn_l < 0 else (6.82, 7.12)
            int_mb.box(pa_u, pb_u, vp - 0.34, vp + 0.34, Z_F1 + 0.032, Z_F2 - 0.312, "limestone", face_mats={"top": None, "bottom": None})
        # Dark walnut baseboards cleanly segmented between lobby limestone piers & trophy cases (ZERO SAT!)
        ub_0, ub_1 = (-7.125, -7.105) if sgn_l < 0 else (7.105, 7.125)
        for vba, vbb in [(-38.80, -37.38), (-36.62, -35.25), (-32.55, -31.38), (-30.62, -30.22),
                         (-26.78, -24.88), (-24.12, -23.92), (-20.48, -19.88), (-19.12, -18.05),
                         (-15.15, -13.38), (-12.62, -8.38), (-7.62, -6.00)]:
            int_mb.box(ub_0, ub_1, vba, vbb, Z_F1 + 0.026, Z_F1 + 0.165, "walnut_wood", face_mats={"bottom": None})
    # Lobby Ceiling Art Deco Coffered Linear LED Panels
    for vc_l in (-42.5, -36.5, -30.5, -24.5, -18.5, -12.5, -8.5):
        int_mb.box(-2.20, 2.20, vc_l - 0.35, vc_l + 0.35, Z_F2 - 0.34, Z_F2 - 0.29, "bronze_metal", face_mats={"top": None})
        int_mb.box(-2.05, 2.05, vc_l - 0.24, vc_l + 0.24, Z_F2 - 0.36, Z_F2 - 0.342, "led_warm", face_mats={"top": None})
    # Richly Stocked Illuminated Walnut & Glass Purdue Hall of Heritage Trophy Cases along BOTH West & East Lobby Walls!
    for sgn_t in (-1, 1):
        ut_w = sgn_t * 7.12
        ut_f = sgn_t * 6.46
        ua_t, ub_t = min(ut_w, ut_f), max(ut_w, ut_f)
        uc_t = 0.5 * (ua_t + ub_t)
        for vt_c in (-28.5, -22.2):
            furn_mb.box(ua_t, ub_t, vt_c - 1.68, vt_c + 1.68, Z_F1 + 0.025, Z_F1 + 0.78, "walnut_wood", face_mats={"bottom": None})
            furn_mb.box(ua_t, ub_t, vt_c - 1.68, vt_c + 1.68, Z_F1 + 2.38, Z_F1 + 2.60, "walnut_wood")
            furn_mb.box(ua_t, ub_t, vt_c - 1.68, vt_c - 1.56, Z_F1 + 0.78, Z_F1 + 2.38, "walnut_wood")
            furn_mb.box(ua_t, ub_t, vt_c + 1.56, vt_c + 1.68, Z_F1 + 0.78, Z_F1 + 2.38, "walnut_wood")
            # Purdue Gold crown trim band on trophy case header
            uf_tr = (ub_t - 0.01) if sgn_t < 0 else (ua_t - 0.01)
            furn_mb.box(uf_tr, uf_tr + 0.02, vt_c - 1.66, vt_c + 1.66, Z_F1 + 2.45, Z_F1 + 2.52, "purdue_gold")
            # Warm cream/bronze-framed velvet backing + framed archival Heritage photo centered inside every case!
            ub_bk = (ut_w + 0.02) if sgn_t < 0 else (ut_w - 0.05)
            furn_mb.box(ub_bk, ub_bk + 0.03, vt_c - 1.54, vt_c + 1.54, Z_F1 + 0.80, Z_F1 + 2.36, "bronze_metal")
            uh_p = (ub_bk + 0.042) if sgn_t < 0 else (ub_bk - 0.012)
            if sgn_t < 0:
                furn_mb.quad((uh_p, vt_c + 0.56, 1.54), (uh_p, vt_c - 0.56, 1.54),
                             (uh_p, vt_c - 0.56, 2.24), (uh_p, vt_c + 0.56, 2.24), "sign_heritage", uv=True)
            else:
                furn_mb.quad((uh_p, vt_c - 0.56, 1.54), (uh_p, vt_c + 0.56, 1.54),
                             (uh_p, vt_c + 0.56, 2.24), (uh_p, vt_c - 0.56, 2.24), "sign_heritage", uv=True)
            # Glass shelves + stepped oak display risers + varied gold/chrome championship cups & game basketballs!
            for zs_t in (1.34, 1.88):
                furn_mb.box(ua_t + 0.07, ub_t - 0.07, vt_c - 1.52, vt_c + 1.52, zs_t, zs_t + 0.024, "glass_backboard")
            for idx_tr, dv_tr in enumerate((-1.10, -0.45, 0.45, 1.10)):
                # Bottom shelf: stepped walnut plinth + gleaming Purdue Gold / Chrome championship cup
                cup_mat = "purdue_gold" if idx_tr % 2 == 0 else "chrome"
                furn_mb.box(uc_t - 0.14, uc_t + 0.14, vt_c + dv_tr - 0.14, vt_c + dv_tr + 0.14, Z_F1 + 0.79, Z_F1 + 0.94, "oak_wood")
                furn_mb.cylinder(uc_t, vt_c + dv_tr, Z_F1 + 0.94, Z_F1 + 1.08, 0.045, cup_mat, 10)
                furn_mb.cylinder(uc_t, vt_c + dv_tr, Z_F1 + 1.08, Z_F1 + 1.22, 0.105, cup_mat, 14)
                # Middle shelf: championship game basketball / trophy plaque
                if idx_tr in (0, 3):
                    furn_mb.cylinder(uc_t, vt_c + dv_tr, 1.37, 1.44, 0.075, "purdue_gold", 10)
                    furn_mb.cylinder(uc_t, vt_c + dv_tr, 1.44, 1.72, 0.125, "hoop_orange", 14)
                else:
                    furn_mb.cylinder(uc_t, vt_c + dv_tr, 1.37, 1.78, 0.095, "purdue_gold", 12)
                # Top shelf: tall gold championship chalices flanking center photo
                if idx_tr in (0, 3):
                    furn_mb.cylinder(uc_t, vt_c + dv_tr, 1.91, 2.02, 0.085, "oak_wood", 10)
                    furn_mb.cylinder(uc_t, vt_c + dv_tr, 2.02, 2.28, 0.105, "purdue_gold", 12)
            # Ultra-clear front showcase glass + bright overhead LED strip inside case
            uf_g = ut_f - sgn_t * 0.04
            furn_mb.box(uf_g - 0.008, uf_g + 0.008, vt_c - 1.54, vt_c + 1.54, Z_F1 + 0.80, Z_F1 + 2.36, "glass_backboard",
                        face_mats={"top": None, "bottom": None, "north": None, "south": None})
            furn_mb.box(uc_t - 0.08, uc_t + 0.08, vt_c - 1.45, vt_c + 1.45, Z_F1 + 2.34, Z_F1 + 2.37, "led_warm", face_mats={"top": None})
    # Art Deco Slatted Walnut & Tufted Charcoal-Leather Lobby Benches flanking the Hall of Heritage!
    for sgn_b in (-1, 1):
        ub_c = sgn_b * 4.85
        furn_mb.box(ub_c - 0.36, ub_c + 0.36, -39.4, -36.6, Z_F1 + 0.34, Z_F1 + 0.40, "walnut_wood")
        for ks_c in range(3):
            vs_a = -39.32 + ks_c * 0.90
            furn_mb.box(ub_c - 0.33, ub_c + 0.33, vs_a, vs_a + 0.84, Z_F1 + 0.402, Z_F1 + 0.50, "fabric_chair")
        for vb_leg in (-39.15, -38.00, -36.85):
            furn_mb.box(ub_c - 0.32, ub_c + 0.32, vb_leg - 0.05, vb_leg + 0.05, Z_F1 + 0.025, Z_F1 + 0.34, "bronze_metal", face_mats={"bottom": None})
    # Packed Commemorative Bronze Plaque ("WARD L. LAMBERT FIELDHOUSE & GYMNASIUM — 1937") + Heritage Archival Collage
    furn_mb.box(-7.10, -7.02, -38.10, -35.90, Z_F1 + 1.32, Z_F1 + 2.42, "bronze_metal")
    furn_mb.quad((-7.005, -35.98, Z_F1 + 1.38), (-7.005, -38.02, Z_F1 + 1.38),
                 (-7.005, -38.02, Z_F1 + 2.36), (-7.005, -35.98, Z_F1 + 2.36), "sign_plaque", uv=True)
    furn_mb.box(7.02, 7.10, -38.10, -35.90, Z_F1 + 1.32, Z_F1 + 2.42, "walnut_wood")
    furn_mb.quad((7.005, -38.02, Z_F1 + 1.38), (7.005, -35.98, Z_F1 + 1.38),
                 (7.005, -35.98, Z_F1 + 2.36), (7.005, -38.02, Z_F1 + 2.36), "sign_heritage", uv=True)
    # Profiled Stepped 1937 Art Deco Walnut, Limestone & Brushed-Brass Reception Desk (u=-2.4..+2.4, v=-35.3..-34.1)
    furn_mb.box(-2.15, 2.15, -35.12, -34.30, Z_F1 + 0.025, Z_F1 + 0.14, "bronze_metal", face_mats={"bottom": None})  # recessed dark toe-kick
    furn_mb.box(-2.25, 2.25, -35.22, -34.22, Z_F1 + 0.14, Z_F1 + 1.04, "walnut_wood")  # main fluted walnut body
    # Stepped Art Deco limestone side wings & fluted Purdue Gold vertical front pilasters!
    furn_mb.box(-2.55, -2.25, -35.06, -34.28, Z_F1 + 0.025, Z_F1 + 0.88, "limestone", face_mats={"bottom": None})
    furn_mb.box( 2.25,  2.55, -35.06, -34.28, Z_F1 + 0.025, Z_F1 + 0.88, "limestone", face_mats={"bottom": None})
    for u_fl in (-1.95, -1.65, -1.35, 1.35, 1.65, 1.95):
        furn_mb.box(u_fl - 0.035, u_fl + 0.035, -35.26, -35.22, Z_F1 + 0.16, Z_F1 + 1.02, "purdue_gold")
    # Center framed commemorative Purdue Crest / Plaque inlaid on front of reception desk
    furn_mb.box(-0.96, 0.96, -35.265, -35.22, Z_F1 + 0.30, Z_F1 + 0.92, "bronze_metal")
    furn_mb.quad((-0.90, -35.272, Z_F1 + 0.35), (0.90, -35.272, Z_F1 + 0.35),
                 (0.90, -35.272, Z_F1 + 0.87), (-0.90, -35.272, Z_F1 + 0.87), "sign_plaque", uv=True)
    # Overhanging stepped Indiana limestone transaction cap + brass trim rail
    furn_mb.box(-2.36, 2.36, -35.34, -34.16, Z_F1 + 1.04, Z_F1 + 1.12, "limestone")
    furn_mb.box(-2.38, 2.38, -35.35, -35.32, Z_F1 + 1.01, Z_F1 + 1.04, "purdue_gold")
    # Dual glowing check-in monitors + brass Art Deco banker's desk lamp + ergonomic chair
    for dm_u in (-0.58, 0.58):
        furn_mb.cylinder(dm_u, -34.62, Z_F1 + 1.12, Z_F1 + 1.24, 0.024, "bronze_metal", 8)
        furn_mb.box(dm_u - 0.34, dm_u + 0.34, -34.66, -34.60, Z_F1 + 1.22, Z_F1 + 1.58, "bronze_metal")
        furn_mb.box(dm_u - 0.31, dm_u + 0.31, -34.598, -34.588, Z_F1 + 1.25, Z_F1 + 1.55, "screen_blue")
    furn_mb.cylinder(1.65, -34.72, Z_F1 + 1.12, Z_F1 + 1.48, 0.025, "purdue_gold", 10)
    furn_mb.cylinder(1.65, -34.72, Z_F1 + 1.48, Z_F1 + 1.58, 0.14, "led_warm", 12)
    add_ergo_chair(furn_mb, 0.0, -33.55, Z_F1 + 0.022, facing_deg=-90.0)

    # 3. BLAKE WRESTLING TRAINING CENTER (L1 West Wing, u = -31.5..-11.6, v = -28.0..-6.2, former 1937 pool converted 2006!)
    int_mb.box(-31.48, -14.20, -28.20, -28.00, Z_F1 + 0.028, Z_F2 - 0.30, "plaster")  # South wall w/ framed double doors at u=-14.2..-11.6!
    int_mb.box(-14.20, -11.50, -28.20, -28.00, Z_F1 + 2.57, Z_F2 - 0.30, "plaster")
    add_framed_double_door_ns(glz_mb, -12.90, -28.10, Z_F1 + 0.01, width=2.56, height=2.56, leaf_mat="oak_wood")
    # Continuous Black & Old Gold Padded Wrestling Mat Floor (+12mm proud of concrete -> ZERO SAT!)
    furn_mb.box(-30.8, -11.8, -27.4, -6.8, Z_F1 + 0.012, Z_F1 + 0.068, "wrestle_mat", face_mats={"bottom": None})
    # 2 Regulation Gold Competition Circles inlaid cleanly (+8mm above wrestling mat!)
    for cw_u, cw_v in [(-25.8, -17.1), (-16.8, -17.1)]:
        add_oval_ring(furn_mb, cw_u, cw_v, 0.0, 3.60, 3.85, Z_F1 + 0.072, Z_F1 + 0.080, "paint_gold", segs_turn=24)
        add_oval_ring(furn_mb, cw_u, cw_v, 0.0, 1.05, 1.22, Z_F1 + 0.072, Z_F1 + 0.080, "paint_gold", segs_turn=18)
    # Protective Black/Gold Padded Wall Mats with Vertical Pad Seam Dividers every 1.25m around Wrestling Room perimeter!
    furn_mb.box(-31.56, -31.40, -27.5, -6.5, Z_F1 + 0.08, Z_F1 + 2.25, "pad_gold")
    for kv_p in range(17):
        vp_s = -27.0 + kv_p * 1.25
        furn_mb.box(-31.395, -31.375, vp_s - 0.015, vp_s + 0.015, Z_F1 + 0.08, Z_F1 + 2.25, "paint_black")
    furn_mb.box(-31.2, -11.8, -6.28, -6.12, Z_F1 + 0.08, Z_F1 + 2.25, "wrestle_mat")
    for ku_p in range(15):
        up_s = -30.6 + ku_p * 1.30
        furn_mb.box(up_s - 0.015, up_s + 0.015, -6.30, -6.282, Z_F1 + 0.08, Z_F1 + 2.25, "purdue_gold")
    # Bold FORWARD-READING "PURDUE WRESTLING — BLAKE WRESTLING TRAINING CENTER" Wall Banner on North Wall (facing South -v!)
    furn_mb.box(-27.15, -14.85, -6.28, -6.20, 2.34, 4.21, "bronze_metal")
    furn_mb.quad((-27.0, -6.30, 2.40), (-15.0, -6.30, 2.40),
                 (-15.0, -6.30, 4.15), (-27.0, -6.30, 4.15), "sign_wrestling", uv=True)
    # Glowing Wall-Mounted Digital Wrestling Bout Scoreclock / Timer on North-East wall!
    furn_mb.box(-14.30, -12.10, -6.32, -6.18, 2.55, 3.65, "bronze_metal")
    furn_mb.box(-14.18, -12.22, -6.33, -6.322, 2.68, 3.52, "screen_clock")
    # 2 Braided Hemp Climbing Ropes hanging from steel ceiling anchors along West-North zone!
    for vr_c in (-11.6, -9.2):
        furn_mb.cylinder(-29.8, vr_c, Z_F1 + 0.42, Z_F2 - 0.30, 0.036, "rope_tan", 10)
        furn_mb.box(-30.05, -29.55, vr_c - 0.16, vr_c + 0.16, Z_F2 - 0.34, Z_F2 - 0.29, "bronze_metal", face_mats={"top": None})
    # Multi-Station Black Steel Pull-Up / Chin-Up Training Rig along East Wall (u=-12.8..-11.8, v=-17.5..-10.0)
    for vp_r in (-17.2, -14.8, -12.4, -10.0):
        furn_mb.box(-12.70, -12.58, vp_r - 0.05, vp_r + 0.05, Z_F1 + 0.07, Z_F1 + 2.52, "bronze_metal")
        furn_mb.box(-12.58, -11.72, vp_r - 0.04, vp_r + 0.04, Z_F1 + 2.36, Z_F1 + 2.46, "bronze_metal")
    furn_mb.box(-12.66, -12.60, -17.20, -10.00, Z_F1 + 2.38, Z_F1 + 2.44, "chrome")
    # 2 Slatted Oak Athletic Team Benches flanking South-West mat edge
    for ub_w in (-26.5, -20.5):
        furn_mb.box(ub_w - 1.50, ub_w + 1.50, -27.95, -27.45, Z_F1 + 0.44, Z_F1 + 0.50, "oak_wood")
        for ul_w in (ub_w - 1.25, ub_w + 1.25):
            furn_mb.box(ul_w - 0.04, ul_w + 0.04, -27.90, -27.50, Z_F1 + 0.025, Z_F1 + 0.44, "bronze_metal", face_mats={"bottom": None})
    # 3 Cardio Rowing Ergometers / Training Bikes lined along East side of Wrestling Center
    for ve_r in (-25.5, -23.0, -20.5):
        furn_mb.box(-13.6, -12.0, ve_r - 0.22, ve_r + 0.22, Z_F1 + 0.32, Z_F1 + 0.42, "steel_truss")
        furn_mb.cylinder(-12.3, ve_r, Z_F1 + 0.08, Z_F1 + 0.72, 0.22, "bronze_metal", 12)
        furn_mb.box(-13.4, -12.9, ve_r - 0.16, ve_r + 0.16, Z_F1 + 0.43, Z_F1 + 0.49, "fabric_chair")
    # Ceiling LED Troffers in Wrestling Center
    for wu in (-26.5, -21.0, -15.5):
        for wv in (-22.5, -16.5, -10.5):
            int_mb.box(wu - 1.10, wu + 1.10, wv - 0.25, wv + 0.25, Z_F2 - 0.34, Z_F2 - 0.29, "white_frame", face_mats={"top": None})
            int_mb.box(wu - 1.02, wu + 1.02, wv - 0.18, wv + 0.18, Z_F2 - 0.36, Z_F2 - 0.342, "led_warm", face_mats={"top": None})

    # 3B. SW L1 HEALTH & KINESIOLOGY ACADEMIC ADVISING & STUDENT LOUNGE (u = -31.5..-11.6, v = -38.8..-28.3 -> richly furnished!)
    int_mb.box(-31.48, -11.60, -38.80, -28.30, Z_F1 + 0.008, Z_F1 + 0.022, "carpet_dark", face_mats={"bottom": None})
    for su_a in (-26.0, -20.0, -14.5):
        add_trestle_table(furn_mb, su_a, -34.2, Z_F1, length=2.60, depth=1.30, height=0.78, n_trestles=2)
        add_ergo_chair(furn_mb, su_a - 0.55, -32.9, Z_F1 + 0.025, facing_deg=-90.0)
        add_ergo_chair(furn_mb, su_a + 0.55, -35.5, Z_F1 + 0.025, facing_deg=90.0)
    # Framed Whiteboard w/ Aluminum Marker Tray + Tall Oak Bookcase + Tufted Lounge Sofa & Coffee Table!
    furn_mb.box(-26.08, -16.92, -28.29, -28.21, Z_F1 + 1.04, Z_F1 + 2.41, "bronze_metal")
    furn_mb.box(-26.00, -17.00, -28.32, -28.292, Z_F1 + 1.10, Z_F1 + 2.35, "whiteboard")
    furn_mb.box(-25.80, -17.20, -28.40, -28.29, Z_F1 + 1.04, Z_F1 + 1.08, "steel_bright")
    # Tall Oak Bookcase along West wall (v=-33.6..-30.0) stocked with reference books
    furn_mb.box(-31.48, -31.02, -33.60, -30.00, Z_F1 + 0.025, Z_F1 + 2.18, "oak_wood", face_mats={"bottom": None})
    for z_sh in (0.48, 0.90, 1.32, 1.74):
        furn_mb.box(-31.01, -30.95, -33.46, -30.14, Z_F1 + z_sh, Z_F1 + z_sh + 0.03, "walnut_wood")
        for kb_v in range(5):
            vb_k = -33.30 + kb_v * 0.62
            bk_m = ["purdue_gold", "jump_mat_blue", "bronze_metal", "brick_arena", "walnut_wood"][kb_v]
            furn_mb.box(-31.22, -30.98, vb_k, vb_k + 0.42, Z_F1 + z_sh + 0.032, Z_F1 + z_sh + 0.28, bk_m)
    # Tufted Charcoal Lounge Sofa & Oak Coffee Table in SW corner (v=-38.2..-36.6)
    furn_mb.box(-30.50, -27.50, -38.45, -37.55, Z_F1 + 0.14, Z_F1 + 0.46, "fabric_chair")
    furn_mb.box(-30.50, -27.50, -38.45, -38.18, Z_F1 + 0.46, Z_F1 + 0.88, "fabric_chair")
    furn_mb.box(-30.00, -28.00, -37.20, -36.50, Z_F1 + 0.42, Z_F1 + 0.47, "oak_wood")
    for lx_s in (-29.85, -28.15):
        for ly_s in (-37.10, -36.60):
            furn_mb.cylinder(lx_s, ly_s, Z_F1 + 0.025, Z_F1 + 0.42, 0.024, "bronze_metal", 8)
    for lu in (-27.0, -21.0, -15.0):
        int_mb.box(lu - 0.90, lu + 0.90, -34.5, -34.0, Z_F2 - 0.34, Z_F2 - 0.29, "white_frame", face_mats={"top": None})
        int_mb.box(lu - 0.82, lu + 0.82, -34.43, -34.07, Z_F2 - 0.36, Z_F2 - 0.342, "led_warm", face_mats={"top": None})

    # 4. EAST WING L1 — HEALTH & KINESIOLOGY BIOMECHANICS LAB (South) + TILED LOCKER / ADA RESTROOMS (North)!
    # South Biomechanics Lab (u = +11.6..+31.5, v = -38.8..-22.5)
    int_mb.box(7.40, 31.55, -22.60, -22.36, Z_F1 + 0.02, Z_F2 - 0.30, "plaster")  # Lab / Restroom dividing wall
    int_mb.box(11.60, 31.45, -38.80, -22.70, Z_F1 + 0.008, Z_F1 + 0.022, "carpet_dark", face_mats={"bottom": None})
    # Force-Plate Gait-Analysis Runway with 2 Embedded Stainless-Steel Instrumented Force Plates!
    furn_mb.box(14.8, 28.6, -31.8, -29.8, Z_F1 + 0.028, Z_F1 + 0.052, "track_red", face_mats={"bottom": None})
    for fp_u in (20.1, 21.8):
        furn_mb.box(fp_u - 0.62, fp_u + 0.62, -31.32, -30.28, Z_F1 + 0.054, Z_F1 + 0.060, "paint_black", face_mats={"bottom": None})
        furn_mb.box(fp_u - 0.56, fp_u + 0.56, -31.26, -30.34, Z_F1 + 0.061, Z_F1 + 0.066, "steel_bright", face_mats={"bottom": None})
    # Overhead Matte-Black Aluminum Motion-Capture Camera Gantry Rail + 6 Angled MoCap Camera Pods w/ Glowing Blue LED Rings!
    z_gant = 3.55
    furn_mb.box(15.2, 28.2, -33.45, -33.33, z_gant, z_gant + 0.10, "bronze_metal")
    furn_mb.box(15.2, 28.2, -28.27, -28.15, z_gant, z_gant + 0.10, "bronze_metal")
    furn_mb.box(15.2, 15.32, -33.33, -28.27, z_gant, z_gant + 0.10, "bronze_metal")
    furn_mb.box(28.08, 28.20, -33.33, -28.27, z_gant, z_gant + 0.10, "bronze_metal")
    for gu_r in (15.26, 21.70, 28.14):
        for gv_r in (-33.39, -28.21):
            furn_mb.cylinder(gu_r, gv_r, z_gant + 0.10, Z_F2 - 0.30, 0.022, "steel_truss", 8)
            # MoCap camera housing + glowing cyan/blue optical tracking LED lens ring
            furn_mb.box(gu_r - 0.14, gu_r + 0.14, gv_r - 0.12, gv_r + 0.12, z_gant - 0.22, z_gant - 0.02, "bronze_metal")
            furn_mb.cylinder(gu_r, gv_r, z_gant - 0.25, z_gant - 0.22, 0.065, "screen_blue", 12)
    # Commercial Biomechanics Treadmill (u = 28.4..30.6, v = -28.0..-26.8) + Stationary Cycle Ergometer (v = -25.4)
    furn_mb.box(28.4, 30.6, -28.0, -26.9, Z_F1 + 0.03, Z_F1 + 0.22, "bronze_metal", face_mats={"bottom": None})
    furn_mb.box(28.5, 30.1, -27.9, -27.0, Z_F1 + 0.225, Z_F1 + 0.245, "wrestle_mat", face_mats={"bottom": None})
    furn_mb.box(30.2, 30.55, -27.95, -26.95, Z_F1 + 0.22, Z_F1 + 1.38, "steel_truss")
    furn_mb.box(30.02, 30.48, -27.85, -27.05, Z_F1 + 1.32, Z_F1 + 1.58, "bronze_metal")
    furn_mb.box(29.99, 30.015, -27.76, -27.14, Z_F1 + 1.36, Z_F1 + 1.54, "screen_blue")
    # Stationary Cycle Ergometer beside treadmill
    furn_mb.box(28.6, 30.1, -25.55, -25.15, Z_F1 + 0.03, Z_F1 + 0.14, "bronze_metal", face_mats={"bottom": None})
    furn_mb.cylinder(29.8, -25.35, Z_F1 + 0.14, Z_F1 + 0.62, 0.24, "steel_bright", 14)
    furn_mb.box(28.85, 29.05, -25.44, -25.26, Z_F1 + 0.14, Z_F1 + 0.92, "steel_truss")
    furn_mb.box(28.78, 29.12, -25.48, -25.22, Z_F1 + 0.92, Z_F1 + 0.99, "fabric_chair")
    furn_mb.box(29.68, 29.82, -25.42, -25.28, Z_F1 + 0.62, Z_F1 + 1.15, "steel_truss")
    furn_mb.box(29.64, 29.86, -25.68, -25.02, Z_F1 + 1.12, Z_F1 + 1.18, "bronze_metal")
    # Tall steel lab equipment cabinets + lower cabinetry w/ stainless countertop along North wall (v = -23.3..-22.7)
    for cu_cb in (13.0, 15.0, 27.5, 29.5):
        furn_mb.box(cu_cb - 0.72, cu_cb + 0.72, -23.30, -22.68, Z_F1 + 0.028, Z_F1 + 2.15, "locker_gray", face_mats={"bottom": None})
        furn_mb.box(cu_cb - 0.015, cu_cb + 0.015, -23.32, -23.302, Z_F1 + 0.12, Z_F1 + 2.08, "bronze_metal")
        furn_mb.cylinder(cu_cb - 0.10, -23.34, Z_F1 + 1.00, Z_F1 + 1.24, 0.014, "chrome", 8)
        furn_mb.cylinder(cu_cb + 0.10, -23.34, Z_F1 + 1.00, Z_F1 + 1.24, 0.014, "chrome", 8)
    # 3 Dual-Screen Biomechanics Analysis Workstations w/ Glowing Data Waveform Screens, Keyboards & Trestle Frames!
    for du_l in (15.5, 20.5, 25.5):
        add_trestle_table(furn_mb, du_l, -36.5, Z_F1, length=2.40, depth=1.20, height=0.78, n_trestles=2)
        for dm_off in (-0.42, 0.42):
            furn_mb.cylinder(du_l + dm_off, -36.85, Z_F1 + 0.78, Z_F1 + 0.90, 0.022, "bronze_metal", 8)
            furn_mb.box(du_l + dm_off - 0.34, du_l + dm_off + 0.34, -36.90, -36.83, Z_F1 + 0.88, Z_F1 + 1.32, "bronze_metal")
            furn_mb.box(du_l + dm_off - 0.31, du_l + dm_off + 0.31, -36.828, -36.818, Z_F1 + 0.91, Z_F1 + 1.29, "screen_blue")
        furn_mb.box(du_l - 0.28, du_l + 0.28, -36.32, -36.12, Z_F1 + 0.782, Z_F1 + 0.806, "bronze_metal")
        furn_mb.box(du_l + 0.84, du_l + 1.08, -36.88, -36.42, Z_F1 + 0.782, Z_F1 + 1.22, "locker_gray")
        add_ergo_chair(furn_mb, du_l, -35.15, Z_F1 + 0.025, facing_deg=-90.0)
    # Framed Wall Whiteboard w/ Aluminum Marker Tray & Plotted Gait-Force Chart Lines in Biomechanics Lab
    furn_mb.box(17.42, 25.58, -22.75, -22.65, Z_F1 + 1.04, Z_F1 + 2.41, "bronze_metal")
    furn_mb.box(17.50, 25.50, -22.78, -22.752, Z_F1 + 1.10, Z_F1 + 2.35, "whiteboard")
    furn_mb.box(17.65, 25.35, -22.86, -22.75, Z_F1 + 1.04, Z_F1 + 1.08, "steel_bright")
    # Subtle biomechanics axis & bar-chart diagram lines on whiteboard
    furn_mb.box(18.20, 22.80, -22.79, -22.782, Z_F1 + 1.42, Z_F1 + 1.45, "bronze_metal")
    furn_mb.box(18.20, 18.24, -22.79, -22.782, Z_F1 + 1.42, Z_F1 + 2.15, "bronze_metal")
    for kb_c, bh_c in enumerate((0.28, 0.52, 0.44, 0.62, 0.36)):
        furn_mb.box(18.60 + kb_c * 0.78, 19.04 + kb_c * 0.78, -22.79, -22.782, Z_F1 + 1.46, Z_F1 + 1.46 + bh_c, "purdue_gold" if kb_c % 2 == 0 else "jump_mat_blue")
    # Ceiling LED Troffers in Biomechanics Lab
    for lu in (15.5, 21.5, 27.5):
        for lv in (-35.0, -28.0):
            int_mb.box(lu - 0.90, lu + 0.90, lv - 0.25, lv + 0.25, Z_F2 - 0.34, Z_F2 - 0.29, "white_frame", face_mats={"top": None})
            int_mb.box(lu - 0.82, lu + 0.82, lv - 0.18, lv + 0.18, Z_F2 - 0.36, Z_F2 - 0.342, "led_warm", face_mats={"top": None})

    # North Tiled Team Locker Room & ADA Restrooms (u = +11.6..+31.5, v = -22.3..-6.0 — rich grouted slate mosaic + urinals + lockers!)
    int_mb.box(11.60, 31.45, -22.25, -6.10, Z_F1 + 0.008, Z_F1 + 0.022, "tile_floor", face_mats={"bottom": None})
    # 3 Recessed Stainless-Steel Square Floor Drains
    for u_dr, v_dr in [(18.0, -14.2), (24.5, -14.2), (26.5, -18.5)]:
        furn_mb.box(u_dr - 0.14, u_dr + 0.14, v_dr - 0.14, v_dr + 0.14, Z_F1 + 0.024, Z_F1 + 0.029, "steel_bright", face_mats={"bottom": None})
    # Ceramic subway-tile wainscot + Purdue Old Gold & Dark Charcoal Decorative Mosaic Accent Stripe!
    int_mb.box(11.65, 31.40, -22.32, -22.24, Z_F1 + 0.025, Z_F1 + 2.40, "tile_wall")
    int_mb.box(11.65, 31.40, -6.24,  -6.16,  Z_F1 + 0.025, Z_F1 + 2.40, "tile_wall")
    int_mb.box(11.68, 31.38, -22.238, -22.222, Z_F1 + 1.44, Z_F1 + 1.56, "purdue_gold")
    int_mb.box(11.68, 31.38, -6.258,  -6.242,  Z_F1 + 1.44, Z_F1 + 1.56, "purdue_gold")
    # Shortened Tiled Wet-Wall Partition separating Locker Area (u=11.6..21.0) & Restroom (u=21.2..31.4) w/ Wide Archway at v=-14.6..-10.5!
    int_mb.box(21.00, 21.22, -22.20, -14.60, Z_F1 + 0.025, Z_F2 - 0.30, "tile_wall")
    int_mb.box(21.222, 21.236, -22.15, -14.65, Z_F1 + 1.44, Z_F1 + 1.56, "purdue_gold")
    # 3 Sculpted Wall-Hung White Porcelain Urinals w/ Chrome Flushometers & 2 Dark Privacy Divider Screens along u = 21.24!
    for idx_u, vu_u in enumerate((-20.0, -18.0, -16.0)):
        furn_mb.box(21.24, 21.38, vu_u - 0.24, vu_u + 0.24, Z_F1 + 0.56, Z_F1 + 1.24, "porcelain")
        furn_mb.box(21.38, 21.62, vu_u - 0.22, vu_u + 0.22, Z_F1 + 0.54, Z_F1 + 0.72, "porcelain")
        furn_mb.box(21.38, 21.56, vu_u - 0.22, vu_u - 0.16, Z_F1 + 0.72, Z_F1 + 1.22, "porcelain")
        furn_mb.box(21.38, 21.56, vu_u + 0.16, vu_u + 0.22, Z_F1 + 0.72, Z_F1 + 1.22, "porcelain")
        # Chrome flushometer valve & vertical spud pipe
        furn_mb.cylinder(21.36, vu_u, Z_F1 + 1.24, Z_F1 + 1.52, 0.018, "chrome", 10)
        furn_mb.box(21.24, 21.42, vu_u - 0.05, vu_u + 0.05, Z_F1 + 1.48, Z_F1 + 1.56, "chrome")
        if idx_u < 2:
            furn_mb.box(21.24, 21.84, vu_u + 0.97, vu_u + 1.03, Z_F1 + 0.48, Z_F1 + 1.72, "locker_gray")
    # 3 Rich Banks of Vented Charcoal-Steel Athletic Lockers w/ Purdue Gold Header Trim & Slatted Oak Team Benches (u=12.4..20.4)!
    for lu_r in (12.6, 16.0, 19.4):
        for k_lk in range(7):
            vl = -20.8 + k_lk * 1.48
            furn_mb.box(lu_r - 0.42, lu_r + 0.42, vl, vl + 1.38, Z_F1 + 0.028, Z_F1 + 2.04, "locker_gray", face_mats={"bottom": None})
            # Purdue Gold top locker trim header + dark louver vents + chrome pull handles!
            furn_mb.box(lu_r - 0.43, lu_r + 0.43, vl + 0.01, vl + 1.37, Z_F1 + 2.04, Z_F1 + 2.14, "purdue_gold")
            for k_dr in range(2):
                vdr = vl + 0.08 + k_dr * 0.64
                furn_mb.box(lu_r + 0.422, lu_r + 0.435, vdr, vdr + 0.56, Z_F1 + 1.62, Z_F1 + 1.88, "bronze_metal")
                furn_mb.box(lu_r + 0.422, lu_r + 0.435, vdr, vdr + 0.56, Z_F1 + 0.18, Z_F1 + 0.36, "bronze_metal")
                furn_mb.box(lu_r + 0.424, lu_r + 0.455, vdr + 0.44, vdr + 0.48, Z_F1 + 1.02, Z_F1 + 1.18, "chrome")
        if lu_r < 19.0:
            # Slatted oak & steel athletic team bench centered in each locker aisle!
            ub_b = lu_r + 1.68
            furn_mb.box(ub_b - 0.24, ub_b + 0.24, -20.2, -10.8, Z_F1 + 0.44, Z_F1 + 0.50, "oak_wood")
            for vl_b in (-19.6, -15.5, -11.4):
                furn_mb.box(ub_b - 0.20, ub_b + 0.20, vl_b - 0.04, vl_b + 0.04, Z_F1 + 0.025, Z_F1 + 0.44, "bronze_metal", face_mats={"bottom": None})
    # Tiled ADA Restroom (u=21.3..31.4): Shaker Vanity w/ Hollow-Rim Oval Sinks, Soap/Towel Dispensers, Waste Bin & Framed Mirror!
    furn_mb.box(22.85, 28.75, -22.18, -21.54, Z_F1 + 0.03, Z_F1 + 0.14, "bronze_metal", face_mats={"bottom": None})
    furn_mb.box(22.80, 28.80, -22.18, -21.44, Z_F1 + 0.14, Z_F1 + 0.84, "oak_wood")
    for kd in range(6):
        uda = 22.92 + kd * 0.96
        udb = uda + 0.88
        furn_mb.box(uda, udb, -21.43, -21.40, Z_F1 + 0.20, Z_F1 + 0.78, "oak_wood")
        furn_mb.box(uda + 0.08, udb - 0.08, -21.40, -21.385, Z_F1 + 0.28, Z_F1 + 0.70, "bronze_metal")
        furn_mb.cylinder(udb - 0.12 if kd % 2 == 0 else uda + 0.12, -21.36, Z_F1 + 0.62, Z_F1 + 0.74, 0.012, "chrome", 8)
    furn_mb.box(22.75, 28.85, -22.20, -21.36, Z_F1 + 0.84, Z_F1 + 0.90, "limestone")
    # 3 Hollow-Rim Porcelain Basins + Gooseneck Chrome Faucets + Chrome Soap Dispensers!
    for us_k in (23.9, 25.8, 27.7):
        add_oval_ring(furn_mb, us_k, -21.74, 0.0, 0.18, 0.27, Z_F1 + 0.906, Z_F1 + 0.96, "porcelain", segs_turn=18)
        furn_mb.cylinder(us_k, -21.74, Z_F1 + 0.906, Z_F1 + 0.916, 0.175, "bronze_metal", 16, cap_bot=False)
        furn_mb.cylinder(us_k, -21.74, Z_F1 + 0.918, Z_F1 + 0.924, 0.036, "chrome", 10, cap_bot=False)
        furn_mb.cylinder(us_k, -22.05, Z_F1 + 0.906, Z_F1 + 1.14, 0.018, "chrome", 10)
        furn_mb.box(us_k - 0.016, us_k + 0.016, -22.05, -21.82, Z_F1 + 1.10, Z_F1 + 1.14, "chrome")
        # Countertop chrome soap dispenser beside each basin
        furn_mb.cylinder(us_k + 0.34, -21.96, Z_F1 + 0.906, Z_F1 + 1.04, 0.022, "chrome", 10)
        furn_mb.box(us_k + 0.32, us_k + 0.36, -21.96, -21.86, Z_F1 + 1.02, Z_F1 + 1.05, "chrome")
    # Recessed Stainless-Steel Paper-Towel Dispenser & Floor Waste Bin right of vanity (u = 29.4)
    furn_mb.box(29.20, 29.75, -22.22, -22.06, Z_F1 + 1.18, Z_F1 + 1.84, "steel_bright")
    furn_mb.box(29.28, 29.67, -22.058, -22.04, Z_F1 + 1.24, Z_F1 + 1.32, "paint_black")
    furn_mb.box(29.22, 29.74, -22.16, -21.66, Z_F1 + 0.028, Z_F1 + 0.72, "steel_bright", face_mats={"bottom": None})
    # Dark-bronze framed reflective chrome mirror + overhead LED vanity bar
    furn_mb.box(22.84, 28.76, -22.22, -22.17, Z_F1 + 1.12, Z_F1 + 2.24, "bronze_metal")
    furn_mb.box(22.92, 28.68, -22.165, -22.14, Z_F1 + 1.18, Z_F1 + 2.18, "chrome")
    furn_mb.box(23.2, 28.4, -22.20, -22.08, Z_F1 + 2.28, Z_F1 + 2.36, "led_warm")
    # 3 Hinged Restroom Stalls along North tiled wall (v = -8.4..-6.25, u = 22.4..29.6; center door ajar showing porcelain toilet & ADA grab bars!)
    for ks in range(4):
        us_p = 22.4 + ks * 2.30
        furn_mb.box(us_p - 0.03, us_p + 0.03, -8.40, -6.28, Z_F1 + 0.25, Z_F1 + 2.08, "locker_gray")
        furn_mb.cylinder(us_p, -8.34, Z_F1 + 0.025, Z_F1 + 0.25, 0.024, "chrome", 8)
        if ks < 3:
            # Stall door (middle stall ks=1 slightly ajar inward so porcelain toilet & chrome flushometer read clearly!)
            if ks == 1:
                furn_mb.box(us_p + 0.06, us_p + 0.85, -8.42, -8.36, Z_F1 + 0.28, Z_F1 + 2.02, "locker_gray")
                furn_mb.box(us_p + 1.98, us_p + 2.24, -8.42, -8.36, Z_F1 + 0.28, Z_F1 + 2.02, "locker_gray")
            else:
                furn_mb.box(us_p + 0.06, us_p + 2.24, -8.42, -8.36, Z_F1 + 0.28, Z_F1 + 2.02, "locker_gray")
                furn_mb.box(us_p + 2.04, us_p + 2.18, -8.46, -8.42, Z_F1 + 1.02, Z_F1 + 1.10, "chrome")
            ut_c = us_p + 1.15
            furn_mb.cylinder(ut_c, -6.82, Z_F1 + 0.025, Z_F1 + 0.42, 0.20, "porcelain", 14)
            furn_mb.box(ut_c - 0.24, ut_c + 0.24, -6.62, -6.34, Z_F1 + 0.42, Z_F1 + 0.86, "porcelain")
            furn_mb.cylinder(ut_c, -6.48, Z_F1 + 0.86, Z_F1 + 1.06, 0.018, "chrome", 8)
            # Chrome ADA grab bars in stall 2 (end stall)
            if ks == 2:
                furn_mb.box(us_p + 0.08, us_p + 0.14, -7.85, -6.55, Z_F1 + 0.84, Z_F1 + 0.88, "chrome")
                furn_mb.box(ut_c - 0.48, ut_c + 0.48, -6.34, -6.28, Z_F1 + 0.84, Z_F1 + 0.88, "chrome")
    # Restroom Ceiling LEDs
    for ru in (15.5, 25.8):
        for rv in (-18.0, -11.5):
            int_mb.box(ru - 0.85, ru + 0.85, rv - 0.25, rv + 0.25, Z_F2 - 0.34, Z_F2 - 0.29, "white_frame", face_mats={"top": None})
            int_mb.box(ru - 0.78, ru + 0.78, rv - 0.18, rv + 0.18, Z_F2 - 0.36, Z_F2 - 0.342, "led_warm", face_mats={"top": None})

    # 5. EAST & WEST CODE-COMPLIANT SWITCHBACK STAIRWELLS (L1 -> L2 -> L3, u=-11.4..-7.4 & +7.4..+11.4, v=-32.8..-26.4)
    for sgn_st in (-1, 1):
        su0, su1 = (-11.38, -7.48) if sgn_st < 0 else (7.48, 11.38)
        int_mb.box(su0 - 0.10, su0, -32.82, -26.38, Z_F1 + 0.032, Z_GH_ROOF - 0.30, "plaster")
        int_mb.box(su1, su1 + 0.10, -32.82, -26.38, Z_F1 + 0.032, Z_GH_ROOF - 0.30, "plaster")
        int_mb.box(su0, su1, -26.48, -26.36, Z_F1 + 0.032, Z_GH_ROOF - 0.30, "plaster")
        add_switchback_stair(int_mb, su0 + 0.04, su1 - 0.04, -32.78, -26.52, [Z_F1, Z_F2, Z_F3])

    # 6. HISTORIC 1937 UPPER MAIN GYMNASIUM (DOUBLE-HEIGHT L2-L3: u=-31.5..+31.5, v=-26.0..-6.2, Z=4.65..13.20!)
    # Gleaming maple strip hardwood floor (+10mm proud of L2 slab -> ZERO SAT!)
    int_mb.box(U_GH_W + WT + 0.08, U_GH_E - WT - 0.08, -26.02, V_GH_N - 0.08, Z_F2 + 0.010, Z_F2 + 0.024, "maple_gym", face_mats={"bottom": None})
    # Protective Oak & Gold Padded Wall Wainscot with Vertical Pad Seam Dividers every 1.25m along North & South Gymnasium walls!
    int_mb.box(U_GH_W + WT + 0.10, U_GH_E - WT - 0.10, -6.22, -6.10, Z_F2 + 0.028, Z_F2 + 2.35, "pad_gold")
    for k_gn in range(48):
        ug_s = U_GH_W + WT + 0.60 + k_gn * 1.30
        if ug_s < U_GH_E - WT - 0.50:
            int_mb.box(ug_s - 0.014, ug_s + 0.014, -6.235, -6.222, Z_F2 + 0.028, Z_F2 + 2.35, "paint_black")
    for ua_p, ub_p in [(U_GH_W + WT + 0.10, -17.35), (-14.65, 14.65), (17.35, U_GH_E - WT - 0.10)]:
        int_mb.box(ua_p, ub_p, -26.04, -25.92, Z_F2 + 0.028, Z_F2 + 2.35, "pad_gold")
        cur_ps = ua_p + 0.80
        while cur_ps < ub_p - 0.40:
            int_mb.box(cur_ps - 0.014, cur_ps + 0.014, -25.918, -25.905, Z_F2 + 0.028, Z_F2 + 2.35, "paint_black")
            cur_ps += 1.28
    # Exposed Steel Roof Trusses spanning across Upper Gymnasium (strictly BETWEEN the 4 skylight monitors!)
    for tu_g in (-28.0, -14.0, 0.0, 14.0, 28.0):
        struct_mb.box(tu_g - 0.16, tu_g + 0.16, -26.0, -6.1, Z_GH_ROOF - 1.05, Z_GH_ROOF - 0.30, "steel_truss")
    # Suspended Linear Gym LED High-Bays mounted CLEANLY UNDERNEATH the 5 Solid Steel Roof Trusses (ZERO fixtures in open skylight wells!)
    for gu in (-28.0, -14.0, 0.0, 14.0, 28.0):
        for gv in (-21.0, -16.0, -11.0):
            # Short twin vertical steel hanger stems anchoring fixture directly into solid steel roof truss!
            int_mb.cylinder(gu, gv - 0.85, Z_GH_ROOF - 1.32, Z_GH_ROOF - 1.04, 0.018, "bronze_metal", 8)
            int_mb.cylinder(gu, gv + 0.85, Z_GH_ROOF - 1.32, Z_GH_ROOF - 1.04, 0.018, "bronze_metal", 8)
            int_mb.box(gu - 0.24, gu + 0.24, gv - 1.35, gv + 1.35, Z_GH_ROOF - 1.40, Z_GH_ROOF - 1.30, "white_frame")
            int_mb.box(gu - 0.18, gu + 0.18, gv - 1.28, gv + 1.28, Z_GH_ROOF - 1.44, Z_GH_ROOF - 1.405, "led_arena", face_mats={"top": None})
    # 2 Full Side-by-Side Regulation NCAA Basketball Courts (West Court u=-15.0, East Court u=+15.0, N-S orientation!)
    for cu_c in (-15.0, 15.0):
        cv_c = -16.0
        # Court outer boundary lines (+8mm above maple hardwood -> ZERO SAT!)
        furn_mb.box(cu_c - 7.60, cu_c + 7.60, cv_c - 8.50, cv_c - 8.40, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        furn_mb.box(cu_c - 7.60, cu_c + 7.60, cv_c + 8.40, cv_c + 8.50, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        furn_mb.box(cu_c - 7.60, cu_c - 7.50, cv_c - 8.40, cv_c + 8.40, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        furn_mb.box(cu_c + 7.50, cu_c + 7.60, cv_c - 8.40, cv_c + 8.40, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        # Center court line + crisp Center Jump Circle framing the Purdue Motion-P Center Emblem!
        furn_mb.box(cu_c - 7.50, cu_c - 2.15, cv_c - 0.05, cv_c + 0.05, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        furn_mb.box(cu_c + 2.15, cu_c + 7.50, cv_c - 0.05, cv_c + 0.05, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        add_oval_ring(furn_mb, cu_c, cv_c, 0.0, 2.02, 2.14, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", segs_turn=24)
        furn_mb.quad((cu_c - 1.92, cv_c - 1.92, Z_F2 + 0.036), (cu_c + 1.92, cv_c - 1.92, Z_F2 + 0.036),
                     (cu_c + 1.92, cv_c + 1.92, Z_F2 + 0.036), (cu_c - 1.92, cv_c + 1.92, Z_F2 + 0.036), "sign_motion_p", uv=True)
        # Painted Purdue Gold Free-Throw Lanes, Free-Throw Circles, Lane Hashes, 3-Point Arcs & Pro Hanging Glass Basketball Goals!
        for sgn_k in (-1, 1):
            vk0 = cv_c + sgn_k * 4.50
            vk1 = cv_c + sgn_k * 8.38
            va_k, vb_k = min(vk0, vk1), max(vk0, vk1)
            furn_mb.box(cu_c - 1.85, cu_c + 1.85, va_k, vb_k, Z_F2 + 0.028, Z_F2 + 0.034, "paint_gold", face_mats={"bottom": None})
            # Crisp black lane outline & 4 lane hash marks on each side!
            furn_mb.box(cu_c - 1.93, cu_c - 1.85, va_k, vb_k, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
            furn_mb.box(cu_c + 1.85, cu_c + 1.93, va_k, vb_k, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
            furn_mb.box(cu_c - 1.93, cu_c + 1.93, vk0 - 0.04, vk0 + 0.04, Z_F2 + 0.036, Z_F2 + 0.042, "paint_black", face_mats={"bottom": None})
            for kh in range(4):
                vh = vk0 + sgn_k * (0.75 + kh * 0.72)
                furn_mb.box(cu_c - 2.22, cu_c - 1.94, vh - 0.04, vh + 0.04, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
                furn_mb.box(cu_c + 1.94, cu_c + 2.22, vh - 0.04, vh + 0.04, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
            # Free-throw circle centered at (cu_c, vk0)
            add_oval_ring(furn_mb, cu_c, vk0, 0.0, 1.78, 1.86, Z_F2 + 0.036, Z_F2 + 0.042, "paint_black", segs_turn=20)
            # NCAA 3-Point Arc (18 segments centered on basket + straight corner wings, cleanly clear of Center Jump Circle!)
            v_hoop = cv_c + sgn_k * 7.52
            r_3pt = 5.15
            n_3s = 18
            for ks3 in range(n_3s):
                a0 = (0.08 * math.pi + ks3 * (0.84 * math.pi / n_3s)) * (-sgn_k)
                a1 = (0.08 * math.pi + (ks3 + 1) * (0.84 * math.pi / n_3s)) * (-sgn_k)
                p0_in  = (cu_c + (r_3pt - 0.045) * math.cos(a0), v_hoop + (r_3pt - 0.045) * math.sin(a0))
                p0_out = (cu_c + (r_3pt + 0.045) * math.cos(a0), v_hoop + (r_3pt + 0.045) * math.sin(a0))
                p1_out = (cu_c + (r_3pt + 0.045) * math.cos(a1), v_hoop + (r_3pt + 0.045) * math.sin(a1))
                p1_in  = (cu_c + (r_3pt - 0.045) * math.cos(a1), v_hoop + (r_3pt - 0.045) * math.sin(a1))
                furn_mb.prism_poly([p0_in, p0_out, p1_out, p1_in], Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", mat_top="paint_black", mat_bot=None)
            # Straight 3-point corner wings connecting arc endpoints to baseline
            u_3w = r_3pt * math.cos(0.08 * math.pi)
            v_3e = v_hoop - sgn_k * r_3pt * math.sin(0.08 * math.pi)
            for sgn_3w in (-1, 1):
                furn_mb.box(cu_c + sgn_3w * u_3w - 0.045, cu_c + sgn_3w * u_3w + 0.045, min(v_3e, vk1), max(v_3e, vk1), Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})

            # PRO CEILING-HUNG BASKETBALL GOAL: Solid Overhead Cross-Beam + Main Mast + 2 Diagonal Sway Braces + Clear Glass Backboard w/ White Frame & Shooter's Square + Bright Safety-Orange Rim + White Nylon Net!
            vb_b = cv_c + sgn_k * 7.82
            tu_near = -14.0 if cu_c < 0 else 14.0
            # Overhead horizontal steel mounting header spanning solidly from roof truss to backboard mast!
            furn_mb.box(min(tu_near, cu_c) - 0.14, max(tu_near, cu_c) + 0.14, vb_b - 0.09, vb_b + 0.09, Z_GH_ROOF - 0.72, Z_GH_ROOF - 0.56, "steel_truss")
            # Main vertical steel mast + 2 angled diagonal sway-brace struts!
            furn_mb.cylinder(cu_c, vb_b + sgn_k * 0.10, Z_F2 + 3.45, Z_GH_ROOF - 0.62, 0.055, "steel_truss", 10)
            for ds_u in (-1, 1):
                # Diagonal steel sway-brace strut from backboard rear frame up to ceiling steel beam
                furn_mb.ramp_u(cu_c + ds_u * 0.08, cu_c + ds_u * 1.15, vb_b + sgn_k * 0.08, vb_b + sgn_k * 0.15,
                               Z_F2 + 3.85 if ds_u > 0 else Z_GH_ROOF - 0.78, Z_F2 + 3.92 if ds_u > 0 else Z_GH_ROOF - 0.71,
                               Z_GH_ROOF - 0.78 if ds_u > 0 else Z_F2 + 3.85, Z_GH_ROOF - 0.71 if ds_u > 0 else Z_F2 + 3.92, "steel_truss")
            # Rear horizontal backboard support crossbar
            furn_mb.box(cu_c - 0.88, cu_c + 0.88, vb_b + sgn_k * 0.04, vb_b + sgn_k * 0.14, Z_F2 + 3.42, Z_F2 + 3.52, "steel_truss")
            # Ultra-clear tempered glass backboard (16 mm pane, edges None -> crystal-clear, ZERO dark black slab!)
            furn_mb.box(cu_c - 0.88, cu_c + 0.88, vb_b - 0.008, vb_b + 0.008, Z_F2 + 3.00, Z_F2 + 4.00, "glass_backboard",
                        face_mats={"top": None, "bottom": None, "east": None, "west": None})
            # Crisp 4-sided white padded outer backboard frame + dark safety pad on bottom edge
            furn_mb.box(cu_c - 0.94, cu_c + 0.94, vb_b - 0.032, vb_b + 0.032, Z_F2 + 4.00, Z_F2 + 4.07, "paint_white")
            furn_mb.box(cu_c - 0.94, cu_c - 0.88, vb_b - 0.032, vb_b + 0.032, Z_F2 + 2.94, Z_F2 + 4.00, "paint_white")
            furn_mb.box(cu_c + 0.88, cu_c + 0.94, vb_b - 0.032, vb_b + 0.032, Z_F2 + 2.94, Z_F2 + 4.00, "paint_white")
            furn_mb.box(cu_c - 0.95, cu_c + 0.95, vb_b - 0.040, vb_b + 0.040, Z_F2 + 2.92, Z_F2 + 3.00, "paint_black")
            # Crisp White Inner Shooter's Square (0.61 m x 0.46 m cleanly offset 8mm proud of glass front face -> ZERO SAT!)
            vf_sq = vb_b - sgn_k * 0.020
            furn_mb.box(cu_c - 0.305, cu_c + 0.305, vf_sq - 0.004, vf_sq + 0.004, Z_F2 + 3.08, Z_F2 + 3.12, "paint_white")
            furn_mb.box(cu_c - 0.305, cu_c + 0.305, vf_sq - 0.004, vf_sq + 0.004, Z_F2 + 3.50, Z_F2 + 3.54, "paint_white")
            furn_mb.box(cu_c - 0.305, cu_c - 0.265, vf_sq - 0.004, vf_sq + 0.004, Z_F2 + 3.12, Z_F2 + 3.50, "paint_white")
            furn_mb.box(cu_c + 0.265, cu_c + 0.305, vf_sq - 0.004, vf_sq + 0.004, Z_F2 + 3.12, Z_F2 + 3.50, "paint_white")
            # Bright Safety-Orange Steel Rim + Orange Mounting Bracket Plate!
            v_rm = vb_b - sgn_k * 0.30
            furn_mb.box(cu_c - 0.08, cu_c + 0.08, min(vb_b, v_rm + sgn_k * 0.20), max(vb_b, v_rm + sgn_k * 0.20), Z_F2 + 3.02, Z_F2 + 3.11, "hoop_orange")
            add_oval_ring(furn_mb, cu_c, v_rm, 0.0, 0.21, 0.245, Z_F2 + 3.04, Z_F2 + 3.075, "hoop_orange", segs_turn=16)
            # Tapered Woven White Nylon Basketball Net (12 crisscross white cords hanging 0.42 m below rim!)
            for kn_n in range(12):
                an0 = 2.0 * math.pi * kn_n / 12.0
                an1 = 2.0 * math.pi * (kn_n + 1.5) / 12.0
                u_t, v_t = cu_c + 0.215 * math.cos(an0), v_rm + 0.215 * math.sin(an0)
                u_b, v_b = cu_c + 0.125 * math.cos(an1), v_rm + 0.125 * math.sin(an1)
                furn_mb.quad((u_t - 0.008, v_t, Z_F2 + 3.04), (u_t + 0.008, v_t, Z_F2 + 3.04),
                             (u_b + 0.008, v_b, Z_F2 + 2.62), (u_b - 0.008, v_b, Z_F2 + 2.62), "paint_white")
            add_oval_ring(furn_mb, cu_c, v_rm, 0.0, 0.12, 0.135, Z_F2 + 2.61, Z_F2 + 2.64, "paint_white", segs_turn=12)
    # Center-Aisle Oak Team Benches & Scorer's Table w/ Scoreboard Console & Chairs between the 2 Basketball Courts (u=-1.4..+1.4)!
    furn_mb.box(-0.75, 0.75, -17.6, -14.4, Z_F2 + 0.028, Z_F2 + 0.78, "walnut_wood", face_mats={"bottom": None})
    furn_mb.box(-0.82, 0.82, -17.68, -14.32, Z_F2 + 0.78, Z_F2 + 0.84, "oak_wood")
    furn_mb.box(-0.78, -0.755, -17.3, -14.7, Z_F2 + 0.16, Z_F2 + 0.68, "purdue_gold")
    furn_mb.box( 0.755,  0.78, -17.3, -14.7, Z_F2 + 0.16, Z_F2 + 0.68, "purdue_gold")
    furn_mb.box(-0.28, 0.28, -16.4, -15.6, Z_F2 + 0.845, Z_F2 + 1.02, "bronze_metal")
    furn_mb.box(-0.22, 0.22, -16.32, -15.68, Z_F2 + 1.022, Z_F2 + 1.032, "screen_clock")
    for vb_gy in (-21.8, -10.2):
        furn_mb.box(-1.80, 1.80, vb_gy - 0.30, vb_gy + 0.30, Z_F2 + 0.44, Z_F2 + 0.50, "oak_wood")
        for ul_gy in (-1.50, 0.0, 1.50):
            furn_mb.box(ul_gy - 0.04, ul_gy + 0.04, vb_gy - 0.24, vb_gy + 0.24, Z_F2 + 0.026, Z_F2 + 0.44, "bronze_metal", face_mats={"bottom": None})

    # 7. SOUTH 2F & 3F HEALTH & KINESIOLOGY CLASSROOMS, FILM ROOM & ATHLETIC TRAINING LAB (v = -38.9..-26.4)
    for z_fl_a, z_cl_a in [(Z_F2, Z_F3 - 0.30), (Z_F3, Z_GH_ROOF - 0.30)]:
        # Carpeted floors across West Wing, Center Pavilion (strictly inside U_SP_W+WT..U_SP_E-WT -> ZERO exterior bleed!), East Wing
        int_mb.box(U_GH_W + WT + 0.08, -11.50, V_GH_S + WT + 0.08, -26.45, z_fl_a + 0.008, z_fl_a + 0.022, "carpet_dark", face_mats={"bottom": None})
        int_mb.box(11.50, U_GH_E - WT - 0.08, V_GH_S + WT + 0.08, -26.45, z_fl_a + 0.008, z_fl_a + 0.022, "carpet_dark", face_mats={"bottom": None})
        int_mb.box(-7.25, 7.25, V_GH_S + WT + 0.08, -26.45, z_fl_a + 0.008, z_fl_a + 0.022, "carpet_dark", face_mats={"bottom": None})
        int_mb.box(U_SP_W + WT + 0.08, U_SP_E - WT - 0.08, V_SP_S + WT + 0.08, V_GH_S + WT + 0.06, z_fl_a + 0.008, z_fl_a + 0.022, "carpet_dark", face_mats={"bottom": None})
        # Classroom 4-Leg Trestle Tables, Framed Whiteboards w/ Marker Trays & Diagram Lines, Angled AV Lecterns & Ceiling Projectors!
        for cu_r in (-21.5, 21.5):
            for rv_t in (-36.0, -33.2, -30.4):
                add_trestle_table(furn_mb, cu_r, rv_t, z_fl_a, length=7.20, depth=0.84, height=0.78, n_trestles=4)
                for cx_s in (cu_r - 2.4, cu_r - 0.8, cu_r + 0.8, cu_r + 2.4):
                    add_ergo_chair(furn_mb, cx_s, rv_t - 0.75, z_fl_a + 0.025, facing_deg=90.0)
            # Framed front lecture whiteboard w/ aluminum marker tray, colored markers, diagram lines & overhead screen housing!
            furn_mb.box(cu_r - 3.28, cu_r + 3.28, -26.44, -26.36, z_fl_a + 1.09, z_fl_a + 2.41, "bronze_metal")
            furn_mb.box(cu_r - 3.20, cu_r + 3.20, -26.47, -26.442, z_fl_a + 1.15, z_fl_a + 2.35, "whiteboard")
            furn_mb.box(cu_r - 3.10, cu_r + 3.10, -26.55, -26.44, z_fl_a + 1.09, z_fl_a + 1.13, "steel_bright")
            # Subtle plotted lecture notes & kinesiology diagram lines on whiteboard
            furn_mb.box(cu_r - 2.75, cu_r - 0.65, -26.48, -26.472, z_fl_a + 2.12, z_fl_a + 2.16, "bronze_metal")
            furn_mb.box(cu_r - 2.75, cu_r - 1.05, -26.48, -26.472, z_fl_a + 1.94, z_fl_a + 1.97, "jump_mat_blue")
            furn_mb.box(cu_r - 2.75, cu_r - 1.35, -26.48, -26.472, z_fl_a + 1.78, z_fl_a + 1.81, "jump_mat_blue")
            furn_mb.box(cu_r + 0.35, cu_r + 2.65, -26.48, -26.472, z_fl_a + 1.54, z_fl_a + 1.57, "bronze_metal")
            furn_mb.box(cu_r + 0.35, cu_r + 0.39, -26.48, -26.472, z_fl_a + 1.54, z_fl_a + 2.18, "bronze_metal")
            for k_lg, h_lg in enumerate((0.22, 0.44, 0.56, 0.38)):
                furn_mb.box(cu_r + 0.65 + k_lg * 0.48, cu_r + 0.92 + k_lg * 0.48, -26.48, -26.472, z_fl_a + 1.58, z_fl_a + 1.58 + h_lg, "purdue_gold")
            # Ceiling-mounted retractable projection screen housing + ceiling LCD projector on steel drop pole!
            furn_mb.box(cu_r - 2.10, cu_r + 2.10, -26.78, -26.62, z_cl_a - 0.16, z_cl_a - 0.02, "white_frame")
            furn_mb.cylinder(cu_r, -32.20, z_cl_a - 0.42, z_cl_a - 0.01, 0.025, "steel_bright", 8)
            furn_mb.box(cu_r - 0.24, cu_r + 0.24, -32.42, -31.98, z_cl_a - 0.56, z_cl_a - 0.40, "white_frame")
            furn_mb.cylinder(cu_r, -31.96, z_cl_a - 0.51, z_cl_a - 0.45, 0.04, "bronze_metal", 10)
            # Profiled multi-part Purdue AV instructor lectern at front-left of classroom!
            add_av_lectern(furn_mb, cu_r - 4.00, -27.70, z_fl_a, facing_south=True)
        # South Central Pavilion 2F & 3F Executive Conference / Film Review Room (u = -6.5..+6.5, v = -46.2..-39.5)
        add_trestle_table(furn_mb, 0.0, -42.30, z_fl_a, length=4.80, depth=1.65, height=0.78, n_trestles=3)
        # Center brushed-brass conference power/AV grommet inlay strip
        furn_mb.box(-1.55, 1.55, -42.38, -42.22, z_fl_a + 0.782, z_fl_a + 0.790, "purdue_gold", face_mats={"bottom": None})
        for cx_c in (-1.6, 0.0, 1.6):
            add_ergo_chair(furn_mb, cx_c, -40.85, z_fl_a + 0.025, facing_deg=-90.0)
            add_ergo_chair(furn_mb, cx_c, -43.75, z_fl_a + 0.025, facing_deg=90.0)
        add_ergo_chair(furn_mb, -3.10, -42.30, z_fl_a + 0.025, facing_deg=0.0)
        add_ergo_chair(furn_mb,  3.10, -42.30, z_fl_a + 0.025, facing_deg=180.0)
        # Wall-mounted 75" Dark-Bezel Conference Film Display Screen on West Pavilion Wall (u = U_SP_W + WT + 0.08)
        furn_mb.box(U_SP_W + WT + 0.08, U_SP_W + WT + 0.16, -43.45, -41.15, z_fl_a + 1.15, z_fl_a + 2.42, "bronze_metal")
        furn_mb.box(U_SP_W + WT + 0.162, U_SP_W + WT + 0.175, -43.38, -41.22, z_fl_a + 1.22, z_fl_a + 2.35, "screen_blue")
        # Walnut Credenza Sideboard + Framed Archival Purdue Heritage Print on East Pavilion Wall (u = U_SP_E - WT - 0.56)
        furn_mb.box(U_SP_E - WT - 0.58, U_SP_E - WT - 0.09, -43.80, -40.80, z_fl_a + 0.025, z_fl_a + 0.84, "walnut_wood", face_mats={"bottom": None})
        furn_mb.box(U_SP_E - WT - 0.61, U_SP_E - WT - 0.09, -43.84, -40.76, z_fl_a + 0.84, z_fl_a + 0.89, "limestone")
        furn_mb.box(U_SP_E - WT - 0.14, U_SP_E - WT - 0.08, -43.20, -41.40, z_fl_a + 1.28, z_fl_a + 2.34, "walnut_wood")
        furn_mb.quad((U_SP_E - WT - 0.152, -41.48, z_fl_a + 1.34), (U_SP_E - WT - 0.152, -43.12, z_fl_a + 1.34),
                     (U_SP_E - WT - 0.152, -43.12, z_fl_a + 2.28), (U_SP_E - WT - 0.152, -41.48, z_fl_a + 2.28), "sign_heritage", uv=True)
        # Ceiling LED Troffers on L2 & L3 Academic Rooms (strictly off-axis from center South Pavilion windows -> 0 troffers in glass sightlines!)
        for lu in (-25.0, -18.0, -5.0, 5.0, 18.0, 25.0):
            for lv in (-36.0, -30.0):
                int_mb.box(lu - 0.85, lu + 0.85, lv - 0.25, lv + 0.25, z_cl_a - 0.05, z_cl_a - 0.01, "white_frame", face_mats={"top": None})
                int_mb.box(lu - 0.78, lu + 0.78, lv - 0.18, lv + 0.18, z_cl_a - 0.07, z_cl_a - 0.052, "led_warm", face_mats={"top": None})
        for pu_tr in (-5.10, 5.10):
            int_mb.box(pu_tr - 0.75, pu_tr + 0.75, -42.80, -41.80, z_cl_a - 0.05, z_cl_a - 0.01, "white_frame", face_mats={"top": None})
            int_mb.box(pu_tr - 0.68, pu_tr + 0.68, -42.72, -41.88, z_cl_a - 0.07, z_cl_a - 0.052, "led_warm", face_mats={"top": None})

    # Finalize all 6 clean procedural PBR mesh groups
    for mb in (ext_mb, roof_mb, glz_mb, struct_mb, int_mb, furn_mb):
        mb.finalize(coll)

    # ========================================================================
    # PART E: 100% NATIVE INVISIBLE CYCLES AREA LIGHTS (0 BAD VISIBLE LIGHTS!)
    # ========================================================================
    lights = []
    def add_area_light(name, u, v, z, sx, sy, energy, color=(1.0, 0.96, 0.90), rot_xyz=(0.0, 0.0, 0.0)):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name=name, object_data=ld)
        lo.location = W(u, v, z)
        lo.rotation_euler = (rot_xyz[0], rot_xyz[1], rot_xyz[2] + THETA)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        coll.objects.link(lo)
        lights.append(lo)

    # 1. Fieldhouse Track Arena High-Bay Lights (bright, crisp indoor stadium daylight feel!)
    for au in (-32.0, -16.0, 0.0, 16.0, 32.0):
        for pv_l in (V_FH_C - 10.5, V_FH_C, V_FH_C + 10.5):
            z_l = fh_roof_z(pv_l) - 2.65
            add_area_light(f"L_Arena_{int(au)}_{int(pv_l)}", au, pv_l, z_l, 4.5, 4.5, 4200.0, (1.0, 0.98, 0.94))
    # East & West Spectator Entrance Vestibule Lights
    add_area_light("L_Vest_W", -47.5, V_FH_C, 3.85, 2.2, 8.0, 900.0, (1.0, 0.94, 0.84))
    add_area_light("L_Vest_E",  47.5, V_FH_C, 3.85, 2.2, 8.0, 900.0, (1.0, 0.94, 0.84))

    # 2. Grand South Art Deco Lobby & Hall of Heritage Lights (L1)
    for vc_l in (-42.5, -36.5, -30.5, -24.5, -18.5, -12.5, -8.5):
        add_area_light(f"L_Lobby_{int(vc_l)}", 0.0, vc_l, Z_F2 - 0.55, 3.8, 1.8, 850.0, (1.0, 0.93, 0.82))

    # 3. Blake Wrestling Training Center & SW Advising Lounge Lights (L1 West)
    for wu in (-26.5, -21.0, -15.5):
        for wv in (-22.5, -16.5, -10.5):
            add_area_light(f"L_Wrestle_{int(wu)}_{int(wv)}", wu, wv, Z_F2 - 0.55, 3.2, 2.4, 720.0, (1.0, 0.96, 0.90))
    for su_a in (-27.0, -21.0, -15.0):
        add_area_light(f"L_Advise_{int(su_a)}", su_a, -34.2, Z_F2 - 0.55, 2.8, 2.2, 680.0, (1.0, 0.96, 0.90))

    # 4. East Wing L1 Biomechanics Lab, Locker Room & ADA Restroom Lights
    for lu in (15.5, 21.5, 27.5):
        for lv in (-35.0, -28.0):
            add_area_light(f"L_BioLab_{int(lu)}_{int(lv)}", lu, lv, Z_F2 - 0.55, 2.8, 2.2, 680.0, (1.0, 0.97, 0.92))
    for ru in (15.5, 25.8):
        for rv in (-18.0, -11.5):
            add_area_light(f"L_Restroom_{int(ru)}_{int(rv)}", ru, rv, Z_F2 - 0.55, 2.6, 2.2, 380.0, (1.0, 0.96, 0.90))

    # 5. Historic 1937 Upper Main Gymnasium High-Bay Lights (strictly aligned under the 5 solid steel trusses, ZERO inside skylights!)
    for gu in (-28.0, -14.0, 0.0, 14.0, 28.0):
        for gv in (-21.0, -16.0, -11.0):
            add_area_light(f"L_Gym_{int(gu)}_{int(gv)}", gu, gv, Z_GH_ROOF - 1.65, 3.6, 3.2, 1950.0, (1.0, 0.98, 0.94))

    # 6. South 2F & 3F Classrooms & Pavilion Conference Room Lights
    for fl_idx, z_cl_l in [(2, Z_F3 - 0.55), (3, Z_GH_ROOF - 0.55)]:
        for lu in (-25.0, -18.0, 0.0, 18.0, 25.0):
            for lv in (-36.0, -30.0):
                add_area_light(f"L_F{fl_idx}_{int(lu)}_{int(lv)}", lu, lv, z_cl_l, 2.8, 2.2, 620.0, (1.0, 0.96, 0.90))
        add_area_light(f"L_F{fl_idx}_Conf", 0.0, -42.30, z_cl_l, 3.6, 2.2, 720.0, (1.0, 0.95, 0.88))

    # 7. East & West Switchback Stairwell Full-Shaft Lights
    for s_tag, su_c in [("W", -9.40), ("E", 9.40)]:
        for z_st in (2.30, 4.30, 6.80, 8.80, 11.40):
            add_area_light(f"L_Stair_{s_tag}_{int(z_st*10)}", su_c, -29.60, z_st, 1.8, 2.4, 380.0, (1.0, 0.94, 0.84))

    # Pack all images & save clean asset
    bpy.ops.file.pack_all()
    out_path = Path.cwd() / ASSET_REL
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))

    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    meshes = [o for o in coll.objects if o.type == "MESH"]
    summary = {
        "saved_asset": str(ASSET_REL),
        "scene": scene.name,
        "collection": coll.name,
        "object_count": len(coll.objects),
        "mesh_count": len(meshes),
        "lights_count": len(lights),
        "bad_lights": bad_lights,
        "total_verts": sum(len(m.data.vertices) for m in meshes),
        "total_faces": sum(len(m.data.polygons) for m in meshes),
        "materials_count": len(bpy.data.materials),
        "packed_images": sorted([i.name for i in bpy.data.images if i.packed_file is not None]),
        "external_images": sorted([i.name for i in bpy.data.images if i.packed_file is None]),
    }
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    build_lambert_fieldhouse()
