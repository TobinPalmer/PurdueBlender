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

    # 2. Exterior Spectator Entrance Plaque
    c = PixelCanvas(512, 128, (230, 224, 212, 255))
    c.rect(6, 6, 506, 122, (42, 38, 34, 255))
    c.rect(12, 12, 500, 116, (236, 232, 222, 255))
    c.text(256, 86, "SPECTATOR'S ENTRANCE", scale=3, col=(34, 30, 28, 255), center=True)
    c.text(256, 44, "LAMBERT FIELDHOUSE", scale=2, col=(82, 68, 44, 255), center=True)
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

def make_brick_mat(name):
    """True 3D triplanar variegated 1937 Purdue dark red-brown kiln brick (calibrated for neutral daylight!)."""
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

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 2.65
    brk.inputs["Brick Width"].default_value = 0.54
    brk.inputs["Row Height"].default_value = 0.175
    brk.inputs["Mortar Size"].default_value = 0.014
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Color1"].default_value = (0.095, 0.024, 0.016, 1.0)
    brk.inputs["Color2"].default_value = (0.042, 0.013, 0.009, 1.0)
    brk.inputs["Mortar"].default_value = (0.24, 0.22, 0.19, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])

    # Subtle weathered kiln variation
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.8
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.28
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.10

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.48
    bmp.inputs["Distance"].default_value = 0.014
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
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

def make_clear_glass_mat(name, tint=(0.68, 0.75, 0.80)):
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
    lw.inputs["Blend"].default_value = 0.22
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

def build_materials(imgs):
    mats = {}
    mats["brick"]          = make_brick_mat("LAMB_Brick_Purdue")
    mats["limestone"]      = make_limestone_mat("LAMB_Limestone_Indiana")
    mats["glass_block"]    = make_glass_block_mat("LAMB_Glass_Block")
    mats["glass_clear"]    = make_clear_glass_mat("LAMB_Glass_Clear")
    mats["roof_metal"]     = make_standing_seam_metal_mat("LAMB_Roof_StandingSeam")
    mats["roof_flat"]      = make_simple_mat("LAMB_Roof_Membrane", (0.42, 0.43, 0.44), rough=0.84, spec=0.18)
    mats["skylight_glass"] = make_clear_glass_mat("LAMB_Skylight_Glass", tint=(0.82, 0.88, 0.94))
    mats["white_frame"]    = make_simple_mat("LAMB_Frame_White", (0.82, 0.81, 0.78), rough=0.40, spec=0.35)
    mats["bronze_metal"]   = make_simple_mat("LAMB_Metal_DarkBronze", (0.12, 0.11, 0.10), rough=0.38, metal=0.65)
    mats["steel_truss"]    = make_simple_mat("LAMB_Steel_Truss", (0.28, 0.30, 0.32), rough=0.48, metal=0.72)
    mats["steel_bright"]   = make_simple_mat("LAMB_Steel_Bright", (0.64, 0.66, 0.68), rough=0.32, metal=0.82)
    mats["chrome"]         = make_simple_mat("LAMB_Chrome", (0.82, 0.84, 0.86), rough=0.12, metal=0.95)
    mats["purdue_gold"]    = make_simple_mat("LAMB_Purdue_Gold", (0.72, 0.56, 0.24), rough=0.32, metal=0.55)
    mats["concrete"]       = make_simple_mat("LAMB_Concrete_Gray", (0.50, 0.49, 0.47), rough=0.82, spec=0.18)
    mats["plaster"]        = make_simple_mat("LAMB_Plaster_Cream", (0.78, 0.75, 0.69), rough=0.78, spec=0.18)
    mats["plaster_ceil"]   = make_simple_mat("LAMB_Ceiling_White", (0.84, 0.84, 0.82), rough=0.82, spec=0.14)
    mats["acoustic_deck"]  = make_simple_mat("LAMB_Acoustic_Deck", (0.68, 0.67, 0.64), rough=0.85, spec=0.15)
    mats["terrazzo"]       = make_terrazzo_mat("LAMB_Terrazzo_Lobby")
    mats["maple_gym"]      = make_maple_hardwood_mat("LAMB_Maple_Hardwood")
    mats["oak_wood"]       = make_simple_mat("LAMB_Wood_Oak", (0.20, 0.11, 0.05), rough=0.42, spec=0.28)
    mats["track_red"]      = make_track_rekortan_mat("LAMB_Track_Rekortan")
    mats["infield_dark"]   = make_simple_mat("LAMB_Infield_Charcoal", (0.11, 0.12, 0.13), rough=0.84, spec=0.14)
    mats["infield_turf"]   = make_simple_mat("LAMB_Infield_Turf", (0.09, 0.22, 0.10), rough=0.90, spec=0.10)
    mats["sand_pit"]       = make_simple_mat("LAMB_Sand_Pit", (0.60, 0.50, 0.34), rough=0.95, spec=0.05)
    mats["paint_white"]    = make_simple_mat("LAMB_Paint_White", (0.90, 0.90, 0.88), rough=0.55, spec=0.20)
    mats["paint_gold"]     = make_simple_mat("LAMB_Paint_Gold", (0.68, 0.49, 0.14), rough=0.45, spec=0.25)
    mats["paint_black"]    = make_simple_mat("LAMB_Paint_Black", (0.04, 0.04, 0.05), rough=0.45, spec=0.25)
    mats["wrestle_mat"]    = make_simple_mat("LAMB_Wrestling_Mat", (0.055, 0.058, 0.068), rough=0.52, spec=0.26)
    mats["pad_gold"]       = make_simple_mat("LAMB_Pad_Gold", (0.52, 0.37, 0.12), rough=0.58, spec=0.22)
    mats["jump_mat_blue"]  = make_simple_mat("LAMB_Jump_Mat", (0.08, 0.14, 0.28), rough=0.64, spec=0.20)
    mats["carpet_dark"]    = make_carpet_tile_mat("LAMB_Carpet_Academic")
    mats["tile_wall"]      = make_tile_mat("LAMB_Tile_Subway", (0.84, 0.84, 0.82), (0.78, 0.79, 0.77), scale=3.6, w_rat=1.0, h_rat=0.48)
    mats["tile_floor"]     = make_simple_mat("LAMB_Tile_Floor", (0.56, 0.57, 0.58), rough=0.42, spec=0.30)
    mats["porcelain"]      = make_simple_mat("LAMB_Porcelain", (0.92, 0.92, 0.90), rough=0.14, spec=0.55)
    mats["locker_gray"]    = make_simple_mat("LAMB_Locker_Steel", (0.28, 0.30, 0.33), rough=0.38, metal=0.55)
    mats["fabric_chair"]   = make_simple_mat("LAMB_Fabric_Charcoal", (0.14, 0.15, 0.17), rough=0.88, spec=0.12)
    mats["whiteboard"]     = make_simple_mat("LAMB_Whiteboard", (0.90, 0.91, 0.92), rough=0.18, spec=0.45)
    mats["led_warm"]       = make_simple_mat("LAMB_LED_Warm", (1.0, 0.95, 0.86), rough=0.2, emit=(1.0, 0.92, 0.78), emit_str=7.5)
    mats["led_arena"]      = make_simple_mat("LAMB_LED_Arena", (0.98, 0.98, 1.0), rough=0.2, emit=(0.98, 0.97, 0.95), emit_str=11.0)
    mats["led_lantern"]    = make_simple_mat("LAMB_LED_Lantern", (1.0, 0.88, 0.65), rough=0.2, emit=(1.0, 0.85, 0.55), emit_str=6.0)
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

def add_spectator_double_door_ew(glz_mb, u_door, v_ctr, z0=0.08, width=1.88, height=2.52, face_sign=1):
    """White-painted 8-lite historic double spectator doors (matching sv_06, sv_11, sv_12, sv_15, sv_16!)."""
    hw = 0.5 * width
    # Outer white frame (inset cleanly inside stone opening -> ZERO SAT!)
    glz_mb.box(u_door - 0.08, u_door + 0.08, v_ctr - hw + 0.02, v_ctr - hw + 0.09, z0, z0 + height, "white_frame")
    glz_mb.box(u_door - 0.08, u_door + 0.08, v_ctr + hw - 0.09, v_ctr + hw - 0.02, z0, z0 + height, "white_frame")
    glz_mb.box(u_door - 0.08, u_door + 0.08, v_ctr - hw + 0.09, v_ctr + hw - 0.09, z0 + height - 0.08, z0 + height, "white_frame")
    # Two multi-lite door leaves (left & right of center meeting stile)
    for sgn in (-1, 1):
        va = v_ctr + (0.015 if sgn > 0 else -(hw - 0.10))
        vb = v_ctr + ((hw - 0.10) if sgn > 0 else -0.015)
        vm = 0.5 * (va + vb)
        # Bottom kick panel & stiles
        glz_mb.box(u_door - 0.035, u_door + 0.035, va, vb, z0 + 0.02, z0 + 0.44, "white_frame")
        glz_mb.box(u_door - 0.035, u_door + 0.035, va, va + 0.09, z0 + 0.44, z0 + height - 0.09, "white_frame")
        glz_mb.box(u_door - 0.035, u_door + 0.035, vb - 0.09, vb, z0 + 0.44, z0 + height - 0.09, "white_frame")
        glz_mb.box(u_door - 0.035, u_door + 0.035, va + 0.09, vb - 0.09, z0 + height - 0.18, z0 + height - 0.09, "white_frame")
        # Vertical center muntin + 3 horizontal muntins -> 8 crisp glass lites per leaf!
        glz_mb.box(u_door - 0.022, u_door + 0.022, vm - 0.018, vm + 0.018, z0 + 0.44, z0 + height - 0.18, "white_frame")
        for k_m in range(1, 4):
            zm = z0 + 0.44 + k_m * ((height - 0.62) / 4.0)
            glz_mb.box(u_door - 0.022, u_door + 0.022, va + 0.09, vb - 0.09, zm - 0.016, zm + 0.016, "white_frame")
        # Clear door glass sheet (centered cleanly inside rails, edges=None -> ZERO SAT!)
        glz_mb.box(u_door - 0.006, u_door + 0.006, va + 0.095, vb - 0.095, z0 + 0.45, z0 + height - 0.19, "glass_clear",
                   face_mats={"top": None, "bottom": None, "north": None, "south": None})
        # Push-bar chrome handle
        hx = u_door + face_sign * 0.065
        glz_mb.box(hx - 0.018, hx + 0.018, va + 0.14, vb - 0.14, z0 + 0.96, z0 + 1.02, "chrome")

def add_lantern_ew(glz_mb, u_wall, v_ctr, z_ctr, face_sign=1):
    """Hanging black wrought-iron Art Deco cage lantern above spectator doors."""
    u_c = u_wall + face_sign * 0.24
    # Bracket arm + top hood + bottom cap + glowing glass lantern cage
    glz_mb.box(min(u_wall, u_c), max(u_wall, u_c), v_ctr - 0.025, v_ctr + 0.025, z_ctr + 0.26, z_ctr + 0.30, "bronze_metal")
    glz_mb.box(u_c - 0.13, u_c + 0.13, v_ctr - 0.13, v_ctr + 0.13, z_ctr + 0.18, z_ctr + 0.24, "bronze_metal")
    glz_mb.box(u_c - 0.11, u_c + 0.11, v_ctr - 0.11, v_ctr + 0.11, z_ctr - 0.22, z_ctr - 0.17, "bronze_metal")
    glz_mb.box(u_c - 0.085, u_c + 0.085, v_ctr - 0.085, v_ctr + 0.085, z_ctr - 0.165, z_ctr + 0.175, "led_lantern")

def add_lantern_ns(glz_mb, u_ctr, v_wall, z_ctr, face_sign=-1):
    """Hanging black wrought-iron Art Deco cage lantern on South pavilion wall."""
    v_c = v_wall + face_sign * 0.24
    glz_mb.box(u_ctr - 0.025, u_ctr + 0.025, min(v_wall, v_c), max(v_wall, v_c), z_ctr + 0.26, z_ctr + 0.30, "bronze_metal")
    glz_mb.box(u_ctr - 0.13, u_ctr + 0.13, v_c - 0.13, v_c + 0.13, z_ctr + 0.18, z_ctr + 0.24, "bronze_metal")
    glz_mb.box(u_ctr - 0.11, u_ctr + 0.11, v_c - 0.11, v_c + 0.11, z_ctr - 0.22, z_ctr - 0.17, "bronze_metal")
    glz_mb.box(u_ctr - 0.085, u_ctr + 0.085, v_c - 0.085, v_c + 0.085, z_ctr - 0.165, z_ctr + 0.175, "led_lantern")

def add_industrial_window_ns(glz_mb, u0, u1, v_ctr, z0, z1, n_bays=4):
    """Multi-pane 1937 industrial steel sash window ribbon along E-W wall (South Headhouse)."""
    glz_mb.box(u0 + 0.01, u1 - 0.01, v_ctr - 0.06, v_ctr + 0.06, z0 + 0.01, z0 + 0.06, "white_frame")
    glz_mb.box(u0 + 0.01, u1 - 0.01, v_ctr - 0.06, v_ctr + 0.06, z1 - 0.06, z1 - 0.01, "white_frame")
    glz_mb.box(u0 + 0.01, u0 + 0.06, v_ctr - 0.06, v_ctr + 0.06, z0 + 0.06, z1 - 0.06, "white_frame")
    glz_mb.box(u1 - 0.06, u1 - 0.01, v_ctr - 0.06, v_ctr + 0.06, z0 + 0.06, z1 - 0.06, "white_frame")
    # Vertical mullions & 2 horizontal muntins
    for k in range(1, n_bays):
        um = u0 + k * ((u1 - u0) / n_bays)
        glz_mb.box(um - 0.025, um + 0.025, v_ctr - 0.045, v_ctr + 0.045, z0 + 0.06, z1 - 0.06, "white_frame")
    for frac in (0.33, 0.67):
        zm = z0 + frac * (z1 - z0)
        glz_mb.box(u0 + 0.06, u1 - 0.06, v_ctr - 0.03, v_ctr + 0.03, zm - 0.018, zm + 0.018, "white_frame")
    # Continuous clear glazing plane cleanly inside frame (edges None -> ZERO SAT!)
    glz_mb.box(u0 + 0.068, u1 - 0.068, v_ctr - 0.008, v_ctr + 0.008, z0 + 0.068, z1 - 0.068, "glass_clear",
               face_mats={"top": None, "bottom": None, "east": None, "west": None})

def add_industrial_window_ew(glz_mb, u_ctr, v0, v1, z0, z1, n_bays=4):
    """Multi-pane 1937 industrial steel sash window ribbon along N-S wall (East & West Headhouse)."""
    glz_mb.box(u_ctr - 0.06, u_ctr + 0.06, v0 + 0.01, v1 - 0.01, z0 + 0.01, z0 + 0.06, "white_frame")
    glz_mb.box(u_ctr - 0.06, u_ctr + 0.06, v0 + 0.01, v1 - 0.01, z1 - 0.06, z1 - 0.01, "white_frame")
    glz_mb.box(u_ctr - 0.06, u_ctr + 0.06, v0 + 0.01, v0 + 0.06, z0 + 0.06, z1 - 0.06, "white_frame")
    glz_mb.box(u_ctr - 0.06, u_ctr + 0.06, v1 - 0.06, v1 - 0.01, z0 + 0.06, z1 - 0.06, "white_frame")
    for k in range(1, n_bays):
        vm = v0 + k * ((v1 - v0) / n_bays)
        glz_mb.box(u_ctr - 0.045, u_ctr + 0.045, vm - 0.025, vm + 0.025, z0 + 0.06, z1 - 0.06, "white_frame")
    for frac in (0.33, 0.67):
        zm = z0 + frac * (z1 - z0)
        glz_mb.box(u_ctr - 0.03, u_ctr + 0.03, v0 + 0.06, v1 - 0.06, zm - 0.018, zm + 0.018, "white_frame")
    glz_mb.box(u_ctr - 0.008, u_ctr + 0.008, v0 + 0.068, v1 - 0.068, z0 + 0.068, z1 - 0.068, "glass_clear",
               face_mats={"top": None, "bottom": None, "north": None, "south": None})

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
        # Wall-mounted handrails on outer walls
        mb.ramp_v(u0 + 0.075, u0 + 0.115, v_f0, v_f1, za + 0.88, za + 0.92, zm + 0.88, zm + 0.92, "bronze_metal")
        mb.ramp_v(u1 - 0.115, u1 - 0.075, v_f1, v_f0, zm + 0.88, zm + 0.92, zb + 0.88, zb + 0.92, "bronze_metal")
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
        # Limestone base plinth (punch service/exit doors in bays 0, 2, 7, 9 matching sv_09 & sv_10!)
        if k in (0, 2, 7, 9):
            dw = 2.60 if k in (0, 9) else 2.00
            ext_mb.box(ua, um - 0.5 * dw, v_n_in, v_n_out, 0.00, 2.75, "limestone")
            ext_mb.box(um + 0.5 * dw, ub, v_n_in, v_n_out, 0.00, 2.75, "limestone")
            ext_mb.box(um - 0.5 * dw, um + 0.5 * dw, v_n_in, v_n_out, 2.45, 2.75, "limestone")
            glz_mb.box(um - 0.5 * dw + 0.04, um + 0.5 * dw - 0.04, v_n_in + 0.08, v_n_out - 0.14, 0.08, 2.42, "white_frame")
            glz_mb.box(um - 0.02, um + 0.02, v_n_out - 0.16, v_n_out - 0.12, 0.10, 2.40, "bronze_metal")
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
        # Upper brick frieze & dark louver header + limestone parapet coping (Z = 12.46..Z_FH_EAVE)
        ext_mb.box(ua, ub, v_n_in, v_n_out, 12.46, Z_FH_EAVE - 0.25, "brick")
        glz_mb.box(ua + 0.45, ub - 0.45, v_n_out + 0.008, v_n_out + 0.055, 13.05, 13.55, "bronze_metal")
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
        # 3 Central Door Bays (each has 2 PAIRS of white 8-lite double spectator doors -> 6 double doors total + hanging lantern!)
        for bi in range(3):
            bva = p_vs[bi] + 0.53
            bvb = p_vs[bi + 1] - 0.53
            bvm = 0.5 * (bva + bvb)
            # Limestone header fascia above doors (Z = 2.62..z_pav_top)
            ext_mb.box(u_pa, u_pb, bva, bvb, 2.62, z_pav_top, "limestone")
            # Narrow limestone mullion pier between the 2 pairs of double doors
            ext_mb.box(u_pa, u_pb, bvm - 0.16, bvm + 0.16, 0.08, 2.62, "limestone")
            # Pair 1 & Pair 2 white 8-lite double spectator doors
            add_spectator_double_door_ew(glz_mb, 0.5 * (u_pa + u_pb), 0.5 * (bva + bvm - 0.16), z0=0.08, width=1.94, height=2.52, face_sign=sgn)
            add_spectator_double_door_ew(glz_mb, 0.5 * (u_pa + u_pb), 0.5 * (bvm + 0.16 + bvb), z0=0.08, width=1.94, height=2.52, face_sign=sgn)
            # Hanging black wrought-iron Art Deco cage lantern centered on header
            add_lantern_ew(glz_mb, u_pf + sgn * 0.01, bvm, 3.05, face_sign=sgn)
        # Packed "SPECTATOR'S ENTRANCE" plaque above central pavilion bay
        u_sg = u_pf + sgn * 0.025
        if sgn < 0:
            furn_mb.quad((u_sg, pav_vc + 1.15, 3.58), (u_sg, pav_vc - 1.15, 3.58),
                         (u_sg, pav_vc - 1.15, 4.10), (u_sg, pav_vc + 1.15, 4.10), "sign_spectator", uv=True)
        else:
            furn_mb.quad((u_sg, pav_vc - 1.15, 3.58), (u_sg, pav_vc + 1.15, 3.58),
                         (u_sg, pav_vc + 1.15, 4.10), (u_sg, pav_vc - 1.15, 4.10), "sign_spectator", uv=True)
        # 2 Flanking Solid Limestone Ticket-Booth End Bays (each w/ 1 rectangular glass-block window!)
        for tva, tvb in [(pav_v0 + 0.43, p_vs[0] - 0.53), (p_vs[3] + 0.53, pav_v1 - 0.43)]:
            tvm = 0.5 * (tva + tvb)
            ext_mb.box(u_pa, u_pb, tva, tvb, 0.00, 1.38, "limestone")
            ext_mb.box(u_pa, u_pb, tva, tvb, 2.52, z_pav_top, "limestone")
            ext_mb.box(u_pa, u_pb, tva, tvm - 0.90, 1.38, 2.52, "limestone")
            ext_mb.box(u_pa, u_pb, tvm + 0.90, tvb, 1.38, 2.52, "limestone")
            glz_mb.box(0.5*(u_pa+u_pb)-0.03, 0.5*(u_pa+u_pb)+0.03, tvm - 0.88, tvm + 0.88, 1.40, 2.50, "glass_block",
                       face_mats={"top": None, "bottom": None, "north": None, "south": None})
        # West concrete entry landing & low steps cleanly outside projecting pilasters (ZERO SAT!)
        if sgn < 0:
            ext_mb.box(pav_u0 - 1.85, pav_u0 - 0.36, pav_vc - 8.40, pav_vc + 8.40, 0.00, 0.14, "concrete", face_mats={"bottom": None})
            for rv in (pav_vc - 8.20, pav_vc + 8.20):
                glz_mb.box(pav_u0 - 1.75, pav_u0 - 0.42, rv - 0.025, rv + 0.025, 0.98, 1.03, "bronze_metal")
                glz_mb.cylinder(pav_u0 - 1.68, rv, 0.14, 1.00, 0.024, "bronze_metal", 8)
                glz_mb.cylinder(pav_u0 - 0.50, rv, 0.14, 1.00, 0.024, "bronze_metal", 8)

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
    # 3 Recessed Carved Limestone Entrance Bays (3 pairs white multi-lite double doors + tall bronze transoms + 2F/3F windows!)
    for bi in range(3):
        bua = sp_pil_us[bi] + 0.37
        bub = sp_pil_us[bi + 1] - 0.37
        bum = 0.5 * (bua + bub)
        # Ground floor: white multi-lite double entry door (Z = 0.08..2.46) + dark bronze transom grille (Z = 2.50..4.55)
        glz_mb.box(bua + 0.03, bub - 0.03, V_SP_S + 0.16, V_SP_S + 0.24, 2.46, 2.54, "bronze_metal")
        # Door leaves
        for sgn in (-1, 1):
            da = bum + (0.015 if sgn > 0 else -(0.5*(bub-bua) - 0.06))
            db = bum + ((0.5*(bub-bua) - 0.06) if sgn > 0 else -0.015)
            glz_mb.box(da, db, V_SP_S + 0.18, V_SP_S + 0.24, 0.10, 0.42, "white_frame")
            glz_mb.box(da, da + 0.08, V_SP_S + 0.18, V_SP_S + 0.24, 0.42, 2.45, "white_frame")
            glz_mb.box(db - 0.08, db, V_SP_S + 0.18, V_SP_S + 0.24, 0.42, 2.45, "white_frame")
            glz_mb.box(da + 0.08, db - 0.08, V_SP_S + 0.18, V_SP_S + 0.24, 2.36, 2.45, "white_frame")
            glz_mb.box(da + 0.085, db - 0.085, V_SP_S + 0.20, V_SP_S + 0.216, 0.43, 2.35, "glass_clear",
                       face_mats={"top": None, "bottom": None, "east": None, "west": None})
        # Tall dark-bronze glazed transom above doors (Z = 2.54..4.55)
        glz_mb.box(bua + 0.04, bub - 0.04, V_SP_S + 0.20, V_SP_S + 0.216, 2.56, 4.52, "glass_clear",
                   face_mats={"top": None, "bottom": None, "east": None, "west": None})
        for z_tm in (3.20, 3.88):
            glz_mb.box(bua + 0.02, bub - 0.02, V_SP_S + 0.16, V_SP_S + 0.26, z_tm - 0.025, z_tm + 0.025, "bronze_metal")
        glz_mb.box(bum - 0.025, bum + 0.025, V_SP_S + 0.16, V_SP_S + 0.26, 2.54, 4.54, "bronze_metal")
        # Carved limestone spandrels & 2F / 3F windows + limestone crown
        ext_mb.box(bua, bub, V_SP_S + 0.04, V_SP_S + WT, 4.55, 5.75, "limestone")
        add_industrial_window_ns(glz_mb, bua, bub, V_SP_S + 0.22, 5.75, 8.15, n_bays=2)
        ext_mb.box(bua, bub, V_SP_S + 0.04, V_SP_S + WT, 8.15, 9.60, "limestone")
        add_industrial_window_ns(glz_mb, bua, bub, V_SP_S + 0.22, 9.60, 12.00, n_bays=2)
        ext_mb.box(bua, bub, V_SP_S + 0.04, V_SP_S + WT, 12.00, Z_SP_BRK + 0.22, "limestone")
    # Classic hanging black lanterns on South Entrance Pavilion pilasters (sv_01!)
    for pu in sp_pil_us:
        add_lantern_ns(glz_mb, pu, V_SP_S - 0.39, 3.15, face_sign=-1)
    # Wide granite/concrete entry threshold steps cleanly outside pilaster tips (ZERO SAT!)
    ext_mb.box(U_SP_W + 1.60, U_SP_E - 1.60, V_SP_S - 1.75, V_SP_S - 0.40, 0.00, 0.12, "concrete", face_mats={"bottom": None})

    # 2. SOUTH HEADHOUSE FLANKING WINGS (W Stadium Ave, v = V_GH_S = -39.39)
    v_gs_out, v_gs_in = V_GH_S, V_GH_S + WT
    for wa, wb in [(U_GH_W, U_SP_W - 0.05), (U_SP_E + 0.05, U_GH_E)]:
        ext_mb.box(wa, wb, v_gs_out, v_gs_in, 0.00, 2.25, "limestone")
        ext_mb.box(wa, wb, v_gs_out - 0.07, v_gs_out - 0.008, 2.25, 2.40, "limestone")
        p_in_a = wa + (2.20 if wa < 0 else 1.40)
        p_in_b = wb - (1.40 if wa < 0 else 2.20)
        ext_mb.box(wa, p_in_a, v_gs_out, v_gs_in, 2.40, Z_GH_TOP - 0.29, "brick")
        ext_mb.box(p_in_b, wb, v_gs_out, v_gs_in, 2.40, Z_GH_TOP - 0.29, "brick")
        # 3 Horizontal Ribbon Window Bands (brick stops strictly below each 8cm limestone sill -> ZERO SAT!)
        ext_mb.box(p_in_a, p_in_b, v_gs_out, v_gs_in, 4.42, 5.66, "brick")
        ext_mb.box(p_in_a, p_in_b, v_gs_out, v_gs_in, 7.95, 9.16, "brick")
        ext_mb.box(p_in_a, p_in_b, v_gs_out, v_gs_in, 11.35, Z_GH_TOP - 0.29, "brick")
        for z_sill, z_top in [(2.42, 4.42), (5.75, 7.95), (9.25, 11.35)]:
            ext_mb.box(p_in_a + 0.01, p_in_b - 0.01, v_gs_out - 0.04, v_gs_in + 0.02, z_sill - 0.08, z_sill, "limestone")
            add_industrial_window_ns(glz_mb, p_in_a, p_in_b, v_gs_out + 0.22, z_sill, z_top, n_bays=10)
        # Continuous upper limestone belt course cleanly proud of outer brick face + coping
        ext_mb.box(wa, wb, v_gs_out - 0.08, v_gs_out - 0.008, 11.35, 11.58, "limestone")
        ext_mb.box(wa, wb, v_gs_out - 0.06, v_gs_in + 0.04, Z_GH_TOP - 0.28, Z_GH_TOP, "limestone")

    # 3. WEST & EAST HEADHOUSE SIDE FACADES (strictly clear of South corner coping -> ZERO SAT!)
    for side, u_ext, sgn in [("W", U_GH_W, -1), ("E", U_GH_E, +1)]:
        u_a = u_ext if sgn < 0 else (u_ext - WT)
        u_b = (u_ext + WT) if sgn < 0 else u_ext
        u_m0 = (u_ext - 0.08) if sgn < 0 else (u_ext + 0.008)
        u_m1 = (u_ext - 0.008) if sgn < 0 else (u_ext + 0.08)
        va0, vb0 = V_GH_S + WT + 0.06, V_GH_N - 0.09
        ext_mb.box(u_a, u_b, va0, vb0, 0.00, 2.25, "limestone")
        ext_mb.box(u_m0, u_m1, va0, vb0, 2.25, 2.40, "limestone")
        wva, wvb = va0 + 2.54, vb0 - 1.72
        ext_mb.box(u_a, u_b, va0, wva, 2.40, Z_GH_TOP - 0.29, "brick")
        ext_mb.box(u_a, u_b, wvb, vb0, 2.40, Z_GH_TOP - 0.29, "brick")
        # 1F & 3F ribbons (brick stops strictly below each limestone sill -> ZERO SAT!)
        for z_sill, z_top in [(2.42, 4.42), (9.25, 11.35)]:
            ext_mb.box(u_a - 0.03, u_b + 0.03, wva + 0.01, wvb - 0.01, z_sill - 0.08, z_sill, "limestone")
            add_industrial_window_ew(glz_mb, 0.5 * (u_a + u_b), wva, wvb, z_sill, z_top, n_bays=12)
        # 2F Solid Brick Band punctured by 6 narrow vertical slot windows (brick stops below sill z=5.86 -> ZERO SAT!)
        ext_mb.box(u_a, u_b, wva, wvb, 4.42, 5.86, "brick")
        ext_mb.box(u_a, u_b, wva, wvb, 7.75, 9.16, "brick")
        slot_vs = [wva + (k + 0.5) * ((wvb - wva) / 6.0) for k in range(6)]
        cur_v = wva
        for sv in slot_vs:
            sa, sb = sv - 0.46, sv + 0.46
            ext_mb.box(u_a, u_b, cur_v, sa, 5.86, 7.75, "brick")
            ext_mb.box(u_a - 0.03, u_b + 0.03, sa + 0.01, sb - 0.01, 5.87, 5.95, "limestone")
            add_industrial_window_ew(glz_mb, 0.5 * (u_a + u_b), sa, sb, 5.95, 7.75, n_bays=1)
            cur_v = sb
        ext_mb.box(u_a, u_b, cur_v, wvb, 5.86, 7.75, "brick")
        ext_mb.box(u_a, u_b, wva, wvb, 11.35, Z_GH_TOP - 0.29, "brick")
        ext_mb.box(u_m0, u_m1, va0, vb0, 11.35, 11.58, "limestone")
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
        # Raised Skylight Monitor Penthouse (curb + continuous E & W translucent skylight clerestory + pitched/flat metal cap!)
        roof_mb.box(su - sky_hw, su + sky_hw, sky_v0, sky_v0 + 0.35, Z_GH_ROOF - 0.26, Z_GH_ROOF + 1.65, "steel_bright")
        roof_mb.box(su - sky_hw, su + sky_hw, sky_v1 - 0.35, sky_v1, Z_GH_ROOF - 0.26, Z_GH_ROOF + 1.65, "steel_bright")
        # Side curbs + clerestory skylight glazing
        for sgn_m in (-1, 1):
            ux = su + sgn_m * (sky_hw - 0.14)
            roof_mb.box(ux - 0.14, ux + 0.14, sky_v0 + 0.35, sky_v1 - 0.35, Z_GH_ROOF - 0.26, Z_GH_ROOF + 0.42, "steel_bright")
            glz_mb.box(ux - 0.02, ux + 0.02, sky_v0 + 0.38, sky_v1 - 0.38, Z_GH_ROOF + 0.44, Z_GH_ROOF + 1.50, "skylight_glass",
                       face_mats={"top": None, "bottom": None, "north": None, "south": None})
        # Monitor top roof cap + glowing interior diffuser strip at monitor ceiling
        roof_mb.box(su - sky_hw - 0.12, su + sky_hw + 0.12, sky_v0 - 0.10, sky_v1 + 0.10, Z_GH_ROOF + 1.52, Z_GH_ROOF + 1.78, "roof_flat", face_mats={"bottom": "plaster_ceil"})
        u_prev = su + sky_hw
    roof_mb.box(u_prev, U_GH_E - WT - 0.01, sky_v0, sky_v1, Z_GH_ROOF - 0.26, Z_GH_ROOF, "roof_flat", face_mats={"bottom": "acoustic_deck"})


    # ========================================================================
    # PART C: NORTH FIELDHOUSE INTERIOR — 200M TRACK ARENA & STEEL ARCHES
    # ========================================================================
    # 1. 10 Monumental Sweeping Solid-Web Riveted Steel Plate-Girder Arches (wide center bay u=-5.7..+5.7 frames Scoreboard cleanly!)
    arch_us = [-38.5, -30.3, -22.1, -13.9, -5.7, 5.7, 13.9, 22.1, 30.3, 38.5]
    for au in arch_us:
        add_arched_steel_girder(struct_mb, au, V_FH_S + WT + 0.02, V_FH_N - WT - 0.02, z_base=Z_F1)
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

    # 5. Glowing Purdue Track & Field LED Scoreboard mounted on South Fieldhouse Wall (centered above central doors!)
    furn_mb.box(-5.20, 5.20, V_FH_S + WT + 0.04, V_FH_S + WT + 0.42, 6.20, 10.60, "bronze_metal")
    furn_mb.quad((5.00, V_FH_S + WT + 0.435, 6.40), (-5.00, V_FH_S + WT + 0.435, 6.40),
                 (-5.00, V_FH_S + WT + 0.435, 10.40), (5.00, V_FH_S + WT + 0.435, 10.40), "sign_scoreboard", uv=True)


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
    # With twin wide double-door entrances on L2 at u = -16.0 and +16.0 + upper clerestory viewing glass on L3!
    for ua_g, ub_g in [(U_GH_W + WT + 0.05, -17.5), (-14.5, 14.5), (17.5, U_GH_E - WT - 0.05)]:
        int_mb.box(ua_g, ub_g, -26.34, -26.06, Z_F2 + 0.01, Z_GH_ROOF - 0.28, "plaster")
    for du_g in (-16.0, 16.0):
        int_mb.box(du_g - 1.50, du_g + 1.50, -26.34, -26.06, Z_F2 + 2.65, Z_GH_ROOF - 0.28, "plaster")
        glz_mb.box(du_g - 1.46, du_g + 1.46, -26.26, -26.14, Z_F2 + 2.55, Z_F2 + 2.64, "oak_wood")
        glz_mb.box(du_g - 1.46, du_g - 1.38, -26.26, -26.14, Z_F2 + 0.02, Z_F2 + 2.55, "oak_wood")
        glz_mb.box(du_g + 1.38, du_g + 1.46, -26.26, -26.14, Z_F2 + 0.02, Z_F2 + 2.55, "oak_wood")

    # Clean Interior Plaster Perimeter Lining strictly between floor/ceiling datums (ZERO slab-edge SAT & ZERO raw brick indoors!)
    # 1) South face of Fieldhouse dividing wall lined in plaster across Headhouse L1, L2, L3 (leaving central lobby portal u=-3.2..+3.2 open on L1!)
    for ua_d, ub_d in [(U_GH_W + WT + 0.08, -3.25), (3.25, U_GH_E - WT - 0.08)]:
        int_mb.box(ua_d, ub_d, V_GH_N - 0.07, V_GH_N - 0.02, Z_F1 + 0.03, Z_F2 - 0.31, "plaster")
    int_mb.box(-3.25, 3.25, V_GH_N - 0.07, V_GH_N - 0.02, 3.26, Z_F2 - 0.31, "plaster")
    int_mb.box(U_GH_W + WT + 0.08, U_GH_E - WT - 0.08, V_GH_N - 0.07, V_GH_N - 0.02, Z_F2 + 0.03, Z_GH_ROOF - 0.30, "plaster")
    # 2) Horizontal plaster spandrel linings below/above windows on East, West, South Headhouse walls
    for z_la, z_lb in [(Z_F1 + 0.03, 2.36), (4.68, 5.70), (8.00, 8.84), (11.42, Z_GH_ROOF - 0.30)]:
        int_mb.box(U_GH_W + WT + 0.015, U_GH_W + WT + 0.06, V_GH_S + WT + 0.07, V_GH_N - 0.08, z_la, z_lb, "plaster")
        int_mb.box(U_GH_E - WT - 0.06, U_GH_E - WT - 0.015, V_GH_S + WT + 0.07, V_GH_N - 0.08, z_la, z_lb, "plaster")
        int_mb.box(U_GH_W + WT + 0.07, U_SP_W - 0.02, V_GH_S + WT + 0.015, V_GH_S + WT + 0.06, z_la, z_lb, "plaster")
        int_mb.box(U_SP_E + 0.02, U_GH_E - WT - 0.07, V_GH_S + WT + 0.015, V_GH_S + WT + 0.06, z_la, z_lb, "plaster")
    # 3) Corner brick pier interior plaster wraps across 1F, 2F & 3F window bands (eliminates SE/SW corner brick patches in int_06!)
    for z_wa, z_wb in [(2.37, 4.35), (5.71, 7.99), (9.18, 11.41)]:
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
    # 4) Interior plaster lining segmented cleanly around the 6 East & West 2F vertical slot windows (eliminates raw brick in int_05 & int_08!)
    va0_s, vb0_s = V_GH_S + WT + 0.06, V_GH_N - 0.09
    wva_s, wvb_s = va0_s + 2.54, vb0_s - 1.72
    slot_vs_i = [wva_s + (k + 0.5) * ((wvb_s - wva_s) / 6.0) for k in range(6)]
    for u_pa, u_pb in [(U_GH_W + WT + 0.015, U_GH_W + WT + 0.06), (U_GH_E - WT - 0.06, U_GH_E - WT - 0.015)]:
        int_mb.box(u_pa, u_pb, wva_s, wvb_s, 5.71, 5.93, "plaster")
        int_mb.box(u_pa, u_pb, wva_s, wvb_s, 7.77, 7.99, "plaster")
        cur_vi = wva_s
        for svi in slot_vs_i:
            sa_i, sb_i = svi - 0.47, svi + 0.47
            int_mb.box(u_pa, u_pb, cur_vi, sa_i, 5.93, 7.77, "plaster")
            cur_vi = sb_i
        int_mb.box(u_pa, u_pb, cur_vi, wvb_s, 5.93, 7.77, "plaster")
    # 5) South Pavilion interior plaster side linings strictly clear of L2 & L3 floor slabs (ZERO SAT!)
    for z_pa, z_pb in [(Z_F1 + 0.03, Z_F2 - 0.31), (Z_F2 + 0.03, Z_F3 - 0.31), (Z_F3 + 0.03, Z_SP_BRK - 0.68)]:
        int_mb.box(U_SP_W + WT + 0.015, U_SP_W + WT + 0.06, V_SP_S + WT + 0.04, V_SP_N - 0.02, z_pa, z_pb, "plaster")
        int_mb.box(U_SP_E - WT - 0.06, U_SP_E - WT - 0.015, V_SP_S + WT + 0.04, V_SP_N - 0.02, z_pa, z_pb, "plaster")

    # 2. GRAND SOUTH ART DECO ENTRANCE LOBBY & PURDUE HALL OF HERITAGE (L1, u=-7.0..+7.0, v=-46.2..-5.9)
    int_mb.box(-6.62, 6.62, V_SP_S + WT + 0.05, V_GH_N - 0.06, Z_F1 + 0.008, Z_F1 + 0.022, "terrazzo", face_mats={"bottom": None})
    # Inlaid Old-Gold & Bronze Art Deco lobby floor border stripes (+8mm proud of terrazzo!)
    int_mb.box(-4.20, 4.20, -44.20, -44.04, Z_F1 + 0.028, Z_F1 + 0.034, "purdue_gold", face_mats={"bottom": None})
    int_mb.box(-4.20, 4.20, -24.50, -24.34, Z_F1 + 0.028, Z_F1 + 0.034, "purdue_gold", face_mats={"bottom": None})
    int_mb.box(-4.20, -4.04, -44.04, -24.50, Z_F1 + 0.028, Z_F1 + 0.034, "purdue_gold", face_mats={"bottom": None})
    int_mb.box( 4.04,  4.20, -44.04, -24.50, Z_F1 + 0.028, Z_F1 + 0.034, "purdue_gold", face_mats={"bottom": None})
    # East & West Lobby Partitions (u = -7.25 & +7.25) with wide arched corridor openings into East & West wings!
    for sgn_l in (-1, 1):
        ul = sgn_l * 7.25
        int_mb.box(ul - 0.12, ul + 0.12, -38.88, -35.2, Z_F1 + 0.02, Z_F2 - 0.30, "plaster")
        int_mb.box(ul - 0.12, ul + 0.12, -32.6, -18.0, Z_F1 + 0.02, Z_F2 - 0.30, "plaster")
        int_mb.box(ul - 0.12, ul + 0.12, -15.2,  -5.9, Z_F1 + 0.02, Z_F2 - 0.30, "plaster")
        # Doorway headers
        int_mb.box(ul - 0.12, ul + 0.12, -35.2, -32.6, Z_F1 + 2.65, Z_F2 - 0.30, "plaster")
        int_mb.box(ul - 0.12, ul + 0.12, -18.0, -15.2, Z_F1 + 2.65, Z_F2 - 0.30, "plaster")
        # Fluted Art Deco limestone lobby piers projecting strictly INTO the lobby (clear of stairwells -> ZERO SAT!)
        for vp in (-37.0, -31.0, -24.5, -19.5, -13.0, -8.0):
            pa_u, pb_u = (-7.12, -6.82) if sgn_l < 0 else (6.82, 7.12)
            int_mb.box(pa_u, pb_u, vp - 0.34, vp + 0.34, Z_F1 + 0.032, Z_F2 - 0.312, "limestone", face_mats={"top": None, "bottom": None})
    # Lobby Ceiling Art Deco Coffered Linear LED Panels
    for vc_l in (-42.5, -36.5, -30.5, -24.5, -18.5, -12.5, -8.5):
        int_mb.box(-2.20, 2.20, vc_l - 0.35, vc_l + 0.35, Z_F2 - 0.34, Z_F2 - 0.29, "bronze_metal", face_mats={"top": None})
        int_mb.box(-2.05, 2.05, vc_l - 0.24, vc_l + 0.24, Z_F2 - 0.36, Z_F2 - 0.342, "led_warm", face_mats={"top": None})
    # Illuminated Oak & Glass Purdue Athletics / Ward Lambert Trophy Cases along BOTH West & East Lobby Walls!
    for sgn_t in (-1, 1):
        ut_w = sgn_t * 7.12
        ut_f = sgn_t * 6.52
        ua_t, ub_t = min(ut_w, ut_f), max(ut_w, ut_f)
        for vt_c in (-28.5, -22.2):
            furn_mb.box(ua_t, ub_t, vt_c - 1.65, vt_c + 1.65, Z_F1 + 0.025, Z_F1 + 0.78, "oak_wood", face_mats={"bottom": None})
            furn_mb.box(ua_t, ub_t, vt_c - 1.65, vt_c + 1.65, Z_F1 + 2.38, Z_F1 + 2.58, "oak_wood")
            furn_mb.box(ua_t, ub_t, vt_c - 1.65, vt_c - 1.54, Z_F1 + 0.78, Z_F1 + 2.38, "oak_wood")
            furn_mb.box(ua_t, ub_t, vt_c + 1.54, vt_c + 1.65, Z_F1 + 0.78, Z_F1 + 2.38, "oak_wood")
            # Dark velvet/bronze backing inside trophy case so golden Purdue trophies pop dramatically!
            ub_bk = (ut_w + 0.02) if sgn_t < 0 else (ut_w - 0.05)
            furn_mb.box(ub_bk, ub_bk + 0.03, vt_c - 1.52, vt_c + 1.52, Z_F1 + 0.80, Z_F1 + 2.36, "bronze_metal")
            # Glass shelves & golden championship trophies inside case!
            for zs_t in (1.35, 1.88):
                furn_mb.box(ua_t + 0.07, ub_t - 0.07, vt_c - 1.50, vt_c + 1.50, zs_t, zs_t + 0.025, "glass_clear")
            for dv_tr in (-0.95, 0.0, 0.95):
                # Gold trophy base + stem + chalice cup
                furn_mb.cylinder(0.5*(ua_t+ub_t), vt_c + dv_tr, Z_F1 + 0.79, Z_F1 + 0.92, 0.11, "oak_wood", 12)
                furn_mb.cylinder(0.5*(ua_t+ub_t), vt_c + dv_tr, Z_F1 + 0.92, Z_F1 + 1.24, 0.07, "purdue_gold", 12)
                furn_mb.cylinder(0.5*(ua_t+ub_t), vt_c + dv_tr, 1.38, 1.76, 0.085, "purdue_gold", 12)
                furn_mb.cylinder(0.5*(ua_t+ub_t), vt_c + dv_tr, 1.91, 2.24, 0.095, "purdue_gold", 12)
            # Clear front showcase glass + top internal LED strip
            uf_g = ut_f - sgn_t * 0.04
            furn_mb.box(uf_g - 0.008, uf_g + 0.008, vt_c - 1.52, vt_c + 1.52, Z_F1 + 0.80, Z_F1 + 2.36, "glass_clear",
                        face_mats={"top": None, "bottom": None, "north": None, "south": None})
            furn_mb.box(0.5*(ua_t+ub_t)-0.08, 0.5*(ua_t+ub_t)+0.08, vt_c - 1.40, vt_c + 1.40, Z_F1 + 2.34, Z_F1 + 2.37, "led_warm", face_mats={"top": None})
    # Art Deco Leather & Oak Lobby Benches flanking the Hall of Heritage!
    for sgn_b in (-1, 1):
        ub_c = sgn_b * 4.85
        furn_mb.box(ub_c - 0.34, ub_c + 0.34, -39.2, -36.8, Z_F1 + 0.38, Z_F1 + 0.48, "fabric_chair")
        for vb_leg in (-38.9, -37.1):
            furn_mb.box(ub_c - 0.30, ub_c + 0.30, vb_leg - 0.06, vb_leg + 0.06, Z_F1 + 0.025, Z_F1 + 0.38, "oak_wood", face_mats={"bottom": None})
    # Packed Commemorative Bronze Plaque ("WARD L. LAMBERT FIELDHOUSE & GYMNASIUM — 1937") + Heritage Archival Collage
    furn_mb.box(-7.10, -7.02, -38.10, -35.90, Z_F1 + 1.32, Z_F1 + 2.42, "bronze_metal")
    furn_mb.quad((-7.005, -35.98, Z_F1 + 1.38), (-7.005, -38.02, Z_F1 + 1.38),
                 (-7.005, -38.02, Z_F1 + 2.36), (-7.005, -35.98, Z_F1 + 2.36), "sign_plaque", uv=True)
    furn_mb.box(7.02, 7.10, -38.10, -35.90, Z_F1 + 1.32, Z_F1 + 2.42, "oak_wood")
    furn_mb.quad((7.005, -38.02, Z_F1 + 1.38), (7.005, -35.98, Z_F1 + 1.38),
                 (7.005, -35.98, Z_F1 + 2.36), (7.005, -38.02, Z_F1 + 2.36), "sign_heritage", uv=True)
    # Reception / Check-In Desk in Lobby Center-North (u = -2.0..+2.0, v = -35.2..-33.8)
    furn_mb.box(-2.10, 2.10, -35.20, -34.25, Z_F1 + 0.025, Z_F1 + 1.06, "oak_wood", face_mats={"bottom": None})
    furn_mb.box(-2.18, 2.18, -35.28, -34.18, Z_F1 + 1.06, Z_F1 + 1.12, "limestone")
    furn_mb.box(-0.45, 0.45, -34.80, -34.72, Z_F1 + 1.13, Z_F1 + 1.62, "bronze_metal")  # monitor
    add_ergo_chair(furn_mb, 0.0, -33.60, Z_F1 + 0.022, facing_deg=-90.0)

    # 3. BLAKE WRESTLING TRAINING CENTER (L1 West Wing, u = -31.5..-11.6, v = -28.0..-6.2, former 1937 pool converted 2006!)
    int_mb.box(-31.48, -14.20, -28.20, -28.00, Z_F1 + 0.028, Z_F2 - 0.30, "plaster")  # South wall w/ wide entry doorway at u=-14.2..-11.6!
    int_mb.box(-14.20, -11.50, -28.20, -28.00, Z_F1 + 2.65, Z_F2 - 0.30, "plaster")
    # Continuous Black & Old Gold Padded Wrestling Mat Floor (+12mm proud of concrete -> ZERO SAT!)
    furn_mb.box(-30.8, -11.8, -27.4, -6.8, Z_F1 + 0.012, Z_F1 + 0.068, "wrestle_mat", face_mats={"bottom": None})
    # 2 Regulation Gold Competition Circles inlaid cleanly (+8mm above wrestling mat!)
    for cw_u, cw_v in [(-25.8, -17.1), (-16.8, -17.1)]:
        add_oval_ring(furn_mb, cw_u, cw_v, 0.0, 3.60, 3.85, Z_F1 + 0.072, Z_F1 + 0.080, "paint_gold", segs_turn=24)
        add_oval_ring(furn_mb, cw_u, cw_v, 0.0, 1.05, 1.22, Z_F1 + 0.072, Z_F1 + 0.080, "paint_gold", segs_turn=18)
    # Protective Black/Gold Padded Wall Mats around Wrestling Room perimeter
    furn_mb.box(-31.56, -31.40, -27.5, -6.5, Z_F1 + 0.08, Z_F1 + 2.25, "pad_gold")
    furn_mb.box(-31.2, -11.8, -6.28, -6.12, Z_F1 + 0.08, Z_F1 + 2.25, "wrestle_mat")
    # Bold FORWARD-READING "PURDUE WRESTLING — BLAKE WRESTLING TRAINING CENTER" Wall Banner on North Wall (facing South -v!)
    furn_mb.box(-27.15, -14.85, -6.28, -6.20, 2.34, 4.21, "bronze_metal")
    furn_mb.quad((-27.0, -6.30, 2.40), (-15.0, -6.30, 2.40),
                 (-15.0, -6.30, 4.15), (-27.0, -6.30, 4.15), "sign_wrestling", uv=True)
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

    # 3B. SW L1 HEALTH & KINESIOLOGY ACADEMIC ADVISING & STUDENT LOUNGE (u = -31.5..-11.6, v = -38.8..-28.3 -> 0 empty rooms!)
    int_mb.box(-31.48, -11.60, -38.80, -28.30, Z_F1 + 0.008, Z_F1 + 0.022, "carpet_dark", face_mats={"bottom": None})
    for su_a in (-27.0, -21.0, -15.0):
        furn_mb.box(su_a - 1.25, su_a + 1.25, -35.8, -34.2, Z_F1 + 0.74, Z_F1 + 0.80, "oak_wood")
        for lx in (su_a - 1.10, su_a + 1.10):
            for ly in (-35.65, -34.35):
                furn_mb.cylinder(lx, ly, Z_F1 + 0.025, Z_F1 + 0.74, 0.028, "bronze_metal", 8)
        add_ergo_chair(furn_mb, su_a - 0.55, -33.4, Z_F1 + 0.025, facing_deg=-90.0)
        add_ergo_chair(furn_mb, su_a + 0.55, -36.6, Z_F1 + 0.025, facing_deg=90.0)
    furn_mb.box(-26.0, -17.0, -28.30, -28.22, Z_F1 + 1.10, Z_F1 + 2.35, "whiteboard")
    for lu in (-27.0, -21.0, -15.0):
        int_mb.box(lu - 0.90, lu + 0.90, -34.5, -34.0, Z_F2 - 0.34, Z_F2 - 0.29, "white_frame", face_mats={"top": None})
        int_mb.box(lu - 0.82, lu + 0.82, -34.43, -34.07, Z_F2 - 0.36, Z_F2 - 0.342, "led_warm", face_mats={"top": None})

    # 4. EAST WING L1 — HEALTH & KINESIOLOGY BIOMECHANICS LAB (South) + TILED LOCKER / ADA RESTROOMS (North)!
    # South Biomechanics Lab (u = +11.6..+31.5, v = -38.8..-22.5)
    int_mb.box(7.40, 31.55, -22.60, -22.36, Z_F1 + 0.02, Z_F2 - 0.30, "plaster")  # Lab / Restroom dividing wall
    int_mb.box(11.60, 31.45, -38.80, -22.70, Z_F1 + 0.008, Z_F1 + 0.022, "carpet_dark", face_mats={"bottom": None})
    # Force-Plate Gait-Analysis Runway + Commercial Treadmill + Lab Cabinets + Workstations!
    furn_mb.box(15.0, 28.5, -31.8, -29.8, Z_F1 + 0.028, Z_F1 + 0.055, "track_red", face_mats={"bottom": None})
    # Commercial Biomechanics Treadmill (u = 28.8..30.6, v = -28.0..-26.8)
    furn_mb.box(28.5, 30.6, -28.0, -27.0, Z_F1 + 0.03, Z_F1 + 0.22, "bronze_metal", face_mats={"bottom": None})
    furn_mb.box(30.2, 30.55, -27.95, -27.05, Z_F1 + 0.22, Z_F1 + 1.38, "steel_truss")
    furn_mb.box(30.05, 30.50, -27.85, -27.15, Z_F1 + 1.32, Z_F1 + 1.54, "bronze_metal")
    # Tall steel lab equipment cabinets along North wall (v = -23.3..-22.7)
    for cu_cb in (13.0, 15.0, 27.5, 29.5):
        furn_mb.box(cu_cb - 0.75, cu_cb + 0.75, -23.30, -22.70, Z_F1 + 0.028, Z_F1 + 2.15, "locker_gray", face_mats={"bottom": None})
    for du_l in (15.5, 20.5, 25.5):
        furn_mb.box(du_l - 1.15, du_l + 1.15, -37.2, -35.8, Z_F1 + 0.74, Z_F1 + 0.80, "oak_wood")
        for lx in (du_l - 1.05, du_l + 1.05):
            for ly in (-37.1, -35.9):
                furn_mb.cylinder(lx, ly, Z_F1 + 0.025, Z_F1 + 0.74, 0.028, "bronze_metal", 8)
        furn_mb.box(du_l - 0.38, du_l + 0.38, -36.85, -36.77, Z_F1 + 0.82, Z_F1 + 1.28, "bronze_metal")
        add_ergo_chair(furn_mb, du_l, -35.10, Z_F1 + 0.025, facing_deg=-90.0)
    # Framed Wall Whiteboard in Biomechanics Lab
    furn_mb.box(17.42, 25.58, -22.75, -22.65, Z_F1 + 1.04, Z_F1 + 2.41, "bronze_metal")
    furn_mb.box(17.50, 25.50, -22.78, -22.752, Z_F1 + 1.10, Z_F1 + 2.35, "whiteboard")
    # Ceiling LED Troffers in Biomechanics Lab
    for lu in (15.5, 21.5, 27.5):
        for lv in (-35.0, -28.0):
            int_mb.box(lu - 0.90, lu + 0.90, lv - 0.25, lv + 0.25, Z_F2 - 0.34, Z_F2 - 0.29, "white_frame", face_mats={"top": None})
            int_mb.box(lu - 0.82, lu + 0.82, lv - 0.18, lv + 0.18, Z_F2 - 0.36, Z_F2 - 0.342, "led_warm", face_mats={"top": None})

    # North Tiled Locker Room & ADA Restrooms (u = +11.6..+31.5, v = -22.3..-6.0)
    int_mb.box(11.60, 31.45, -22.25, -6.10, Z_F1 + 0.008, Z_F1 + 0.022, "tile_floor", face_mats={"bottom": None})
    # Ceramic subway-tile wainscot lining East, North & South walls of Restroom/Locker zone
    int_mb.box(11.65, 31.40, -22.32, -22.24, Z_F1 + 0.025, Z_F1 + 2.40, "tile_wall")
    int_mb.box(11.65, 31.40, -6.24,  -6.16,  Z_F1 + 0.025, Z_F1 + 2.40, "tile_wall")
    # Dividing wall separating Locker Area (West u=11.6..21.0) & Tiled Restroom (East u=21.2..31.4)
    int_mb.box(21.00, 21.22, -22.20, -10.50, Z_F1 + 0.025, Z_F2 - 0.30, "tile_wall")
    # Steel Athletic Lockers & Oak Locker Benches (West side, u=12.5..20.5)
    for lu_r in (13.2, 16.8):
        for k_lk in range(8):
            vl = -20.5 + k_lk * 1.40
            furn_mb.box(lu_r - 0.45, lu_r + 0.45, vl, vl + 1.32, Z_F1 + 0.028, Z_F1 + 2.02, "locker_gray", face_mats={"bottom": None})
        furn_mb.box(lu_r + 1.25, lu_r + 1.65, -20.2, -10.0, Z_F1 + 0.44, Z_F1 + 0.50, "oak_wood")
        for vl_b in (-19.5, -15.0, -10.5):
            furn_mb.cylinder(lu_r + 1.45, vl_b, Z_F1 + 0.025, Z_F1 + 0.44, 0.03, "bronze_metal", 8)
    # Tiled ADA Restroom (u=21.3..31.4): 3 Toilet Stalls w/ Doors + Shaker Vanity w/ Hollow-Rim Oval Porcelain Sinks, Chrome Faucets & Framed Mirror!
    # Vanity counter w/ recessed toe-kick + 6 raised shaker doors & chrome pulls along South tiled wall (v = -22.2..-21.42, u = 22.8..28.8)
    furn_mb.box(22.85, 28.75, -22.18, -21.54, Z_F1 + 0.03, Z_F1 + 0.14, "bronze_metal", face_mats={"bottom": None})
    furn_mb.box(22.80, 28.80, -22.18, -21.44, Z_F1 + 0.14, Z_F1 + 0.84, "oak_wood")
    for kd in range(6):
        uda = 22.92 + kd * 0.96
        udb = uda + 0.88
        furn_mb.box(uda, udb, -21.43, -21.40, Z_F1 + 0.20, Z_F1 + 0.78, "oak_wood")
        furn_mb.box(uda + 0.08, udb - 0.08, -21.40, -21.385, Z_F1 + 0.28, Z_F1 + 0.70, "bronze_metal")
        furn_mb.cylinder(udb - 0.12 if kd % 2 == 0 else uda + 0.12, -21.36, Z_F1 + 0.62, Z_F1 + 0.74, 0.012, "chrome", 8)
    furn_mb.box(22.75, 28.85, -22.20, -21.36, Z_F1 + 0.84, Z_F1 + 0.90, "limestone")
    # 3 Hollow-Rim Porcelain Basins (raised white porcelain rim ring + recessed dark drain bowl + tall gooseneck chrome faucets!)
    for us_k in (23.9, 25.8, 27.7):
        add_oval_ring(furn_mb, us_k, -21.74, 0.0, 0.18, 0.27, Z_F1 + 0.906, Z_F1 + 0.96, "porcelain", segs_turn=18)
        furn_mb.cylinder(us_k, -21.74, Z_F1 + 0.906, Z_F1 + 0.916, 0.175, "bronze_metal", 16, cap_bot=False)
        furn_mb.cylinder(us_k, -21.74, Z_F1 + 0.918, Z_F1 + 0.924, 0.036, "chrome", 10, cap_bot=False)
        furn_mb.cylinder(us_k, -22.05, Z_F1 + 0.906, Z_F1 + 1.14, 0.018, "chrome", 10)
        furn_mb.box(us_k - 0.016, us_k + 0.016, -22.05, -21.82, Z_F1 + 1.10, Z_F1 + 1.14, "chrome")
    # Dark-bronze framed reflective chrome mirror + overhead LED vanity bar
    furn_mb.box(22.84, 28.76, -22.22, -22.17, Z_F1 + 1.12, Z_F1 + 2.24, "bronze_metal")
    furn_mb.box(22.92, 28.68, -22.165, -22.14, Z_F1 + 1.18, Z_F1 + 2.18, "chrome")
    furn_mb.box(23.2, 28.4, -22.20, -22.08, Z_F1 + 2.28, Z_F1 + 2.36, "led_warm")
    # 3 Hinged Restroom Stalls along North tiled wall (v = -8.4..-6.25, u = 22.4..29.6)
    for ks in range(4):
        us_p = 22.4 + ks * 2.30
        furn_mb.box(us_p - 0.03, us_p + 0.03, -8.40, -6.28, Z_F1 + 0.25, Z_F1 + 2.08, "locker_gray")
        if ks < 3:
            # Stall door + chrome latch + porcelain toilet
            furn_mb.box(us_p + 0.06, us_p + 2.24, -8.42, -8.36, Z_F1 + 0.28, Z_F1 + 2.02, "locker_gray")
            furn_mb.box(us_p + 2.04, us_p + 2.18, -8.46, -8.42, Z_F1 + 1.02, Z_F1 + 1.10, "chrome")
            ut_c = us_p + 1.15
            furn_mb.cylinder(ut_c, -6.78, Z_F1 + 0.025, Z_F1 + 0.42, 0.20, "porcelain", 14)
            furn_mb.box(ut_c - 0.24, ut_c + 0.24, -6.58, -6.32, Z_F1 + 0.42, Z_F1 + 0.86, "porcelain")
    # Restroom Ceiling LEDs
    for ru in (15.5, 25.8):
        for rv in (-18.0, -11.5):
            int_mb.box(ru - 0.85, ru + 0.85, rv - 0.25, rv + 0.25, Z_F2 - 0.34, Z_F2 - 0.29, "white_frame", face_mats={"top": None})
            int_mb.box(ru - 0.78, ru + 0.78, rv - 0.18, rv + 0.18, Z_F2 - 0.36, Z_F2 - 0.342, "led_warm", face_mats={"top": None})

    # 5. EAST & WEST CODE-COMPLIANT SWITCHBACK STAIRWELLS (L1 -> L2 -> L3, u=-11.4..-7.4 & +7.4..+11.4, v=-32.8..-26.4)
    for sgn_st in (-1, 1):
        su0, su1 = (-11.38, -7.48) if sgn_st < 0 else (7.48, 11.38)
        # Enclosed plaster stairwell walls strictly clear of lobby partition (|u|=7.37) & bottom slab (ZERO SAT!)
        int_mb.box(su0 - 0.10, su0, -32.82, -26.38, Z_F1 + 0.032, Z_GH_ROOF - 0.30, "plaster")
        int_mb.box(su1, su1 + 0.10, -32.82, -26.38, Z_F1 + 0.032, Z_GH_ROOF - 0.30, "plaster")
        int_mb.box(su0, su1, -26.48, -26.36, Z_F1 + 0.032, Z_GH_ROOF - 0.30, "plaster")
        add_switchback_stair(int_mb, su0 + 0.04, su1 - 0.04, -32.78, -26.52, [Z_F1, Z_F2, Z_F3])

    # 6. HISTORIC 1937 UPPER MAIN GYMNASIUM (DOUBLE-HEIGHT L2-L3: u=-31.5..+31.5, v=-26.0..-6.2, Z=4.65..13.20!)
    # Gleaming maple strip hardwood floor (+10mm proud of L2 slab -> ZERO SAT!)
    int_mb.box(U_GH_W + WT + 0.08, U_GH_E - WT - 0.08, -26.02, V_GH_N - 0.08, Z_F2 + 0.010, Z_F2 + 0.024, "maple_gym", face_mats={"bottom": None})
    # Protective Oak & Gold Padded Wall Wainscot along North & South Gymnasium walls
    int_mb.box(U_GH_W + WT + 0.10, U_GH_E - WT - 0.10, -6.22, -6.10, Z_F2 + 0.028, Z_F2 + 2.35, "pad_gold")
    int_mb.box(U_GH_W + WT + 0.10, -17.6, -26.04, -25.92, Z_F2 + 0.028, Z_F2 + 2.35, "pad_gold")
    int_mb.box(-14.4, 14.4, -26.04, -25.92, Z_F2 + 0.028, Z_F2 + 2.35, "pad_gold")
    int_mb.box(17.6, U_GH_E - WT - 0.10, -26.04, -25.92, Z_F2 + 0.028, Z_F2 + 2.35, "pad_gold")
    # 2 Full Side-by-Side Regulation Basketball Courts (West Court centered u=-15.0, East Court centered u=+15.0, N-S orientation!)
    for cu_c in (-15.0, 15.0):
        cv_c = -16.0
        # Court outer boundary lines (+8mm above maple hardwood -> ZERO SAT!)
        furn_mb.box(cu_c - 7.60, cu_c + 7.60, cv_c - 8.50, cv_c - 8.40, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        furn_mb.box(cu_c - 7.60, cu_c + 7.60, cv_c + 8.40, cv_c + 8.50, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        furn_mb.box(cu_c - 7.60, cu_c - 7.50, cv_c - 8.40, cv_c + 8.40, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        furn_mb.box(cu_c + 7.50, cu_c + 7.60, cv_c - 8.40, cv_c + 8.40, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        # Center court line split cleanly around Purdue Motion-P Center Circle (ZERO SAT!)
        furn_mb.box(cu_c - 7.50, cu_c - 2.00, cv_c - 0.05, cv_c + 0.05, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        furn_mb.box(cu_c + 2.00, cu_c + 7.50, cv_c - 0.05, cv_c + 0.05, Z_F2 + 0.030, Z_F2 + 0.036, "paint_black", face_mats={"bottom": None})
        furn_mb.quad((cu_c - 1.95, cv_c - 1.95, Z_F2 + 0.036), (cu_c + 1.95, cv_c - 1.95, Z_F2 + 0.036),
                     (cu_c + 1.95, cv_c + 1.95, Z_F2 + 0.036), (cu_c - 1.95, cv_c + 1.95, Z_F2 + 0.036), "sign_motion_p", uv=True)
        # Painted Purdue Gold Free-Throw Lanes + Ceiling-Hung Glass Basketball Backboards & Rims at North & South ends!
        for sgn_k in (-1, 1):
            vk0 = cv_c + sgn_k * 4.50
            vk1 = cv_c + sgn_k * 8.38
            va_k, vb_k = min(vk0, vk1), max(vk0, vk1)
            furn_mb.box(cu_c - 1.85, cu_c + 1.85, va_k, vb_k, Z_F2 + 0.028, Z_F2 + 0.034, "paint_gold", face_mats={"bottom": None})
            # Ceiling-hung steel mast + clear glass backboard + gold border + orange/gold rim
            vb_b = cv_c + sgn_k * 7.80
            furn_mb.cylinder(cu_c, vb_b, Z_F2 + 3.45, Z_GH_ROOF - 0.30, 0.06, "steel_truss", 10)
            furn_mb.box(cu_c - 0.92, cu_c + 0.92, vb_b - 0.04, vb_b + 0.04, Z_F2 + 2.95, Z_F2 + 4.02, "glass_clear")
            furn_mb.box(cu_c - 0.94, cu_c + 0.94, vb_b - 0.05, vb_b + 0.05, Z_F2 + 2.93, Z_F2 + 2.98, "white_frame")
            furn_mb.box(cu_c - 0.94, cu_c + 0.94, vb_b - 0.05, vb_b + 0.05, Z_F2 + 4.00, Z_F2 + 4.05, "white_frame")
            add_oval_ring(furn_mb, cu_c, vb_b - sgn_k * 0.28, 0.0, 0.20, 0.24, Z_F2 + 3.04, Z_F2 + 3.08, "pad_gold", segs_turn=14)
    # Exposed Steel Roof Trusses spanning across Upper Gymnasium (between the 4 skylight monitors!)
    for tu_g in (-28.0, -14.0, 0.0, 14.0, 28.0):
        struct_mb.box(tu_g - 0.16, tu_g + 0.16, -26.0, -6.1, Z_GH_ROOF - 1.05, Z_GH_ROOF - 0.30, "steel_truss")
    # Suspended Linear Gym LED High-Bays along Upper Gymnasium
    for gu in (-21.0, -7.0, 7.0, 21.0):
        for gv in (-21.0, -16.0, -11.0):
            int_mb.box(gu - 1.40, gu + 1.40, gv - 0.22, gv + 0.22, Z_GH_ROOF - 0.50, Z_GH_ROOF - 0.36, "white_frame")
            int_mb.box(gu - 1.32, gu + 1.32, gv - 0.16, gv + 0.16, Z_GH_ROOF - 0.54, Z_GH_ROOF - 0.505, "led_arena", face_mats={"top": None})

    # 7. SOUTH 2F & 3F HEALTH & KINESIOLOGY CLASSROOMS, FILM ROOM & ATHLETIC TRAINING LAB (v = -38.9..-26.4)
    for z_fl_a, z_cl_a in [(Z_F2, Z_F3 - 0.30), (Z_F3, Z_GH_ROOF - 0.30)]:
        # Carpeted floors across West Wing, Center Pavilion (strictly inside U_SP_W+WT..U_SP_E-WT -> ZERO exterior bleed!), East Wing
        int_mb.box(U_GH_W + WT + 0.08, -11.50, V_GH_S + WT + 0.08, -26.45, z_fl_a + 0.008, z_fl_a + 0.022, "carpet_dark", face_mats={"bottom": None})
        int_mb.box(11.50, U_GH_E - WT - 0.08, V_GH_S + WT + 0.08, -26.45, z_fl_a + 0.008, z_fl_a + 0.022, "carpet_dark", face_mats={"bottom": None})
        int_mb.box(-7.25, 7.25, V_GH_S + WT + 0.08, -26.45, z_fl_a + 0.008, z_fl_a + 0.022, "carpet_dark", face_mats={"bottom": None})
        int_mb.box(U_SP_W + WT + 0.08, U_SP_E - WT - 0.08, V_SP_S + WT + 0.08, V_GH_S + WT + 0.06, z_fl_a + 0.008, z_fl_a + 0.022, "carpet_dark", face_mats={"bottom": None})
        # Classroom Tables, Framed Whiteboards, Instructor Podiums & Contoured Chairs in West & East Sunlit Classrooms
        for cu_r in (-21.5, 21.5):
            for rv_t in (-36.0, -33.2, -30.4):
                furn_mb.box(cu_r - 3.60, cu_r + 3.60, rv_t - 0.42, rv_t + 0.42, z_fl_a + 0.74, z_fl_a + 0.80, "oak_wood")
                for lx in (cu_r - 3.4, cu_r, cu_r + 3.4):
                    furn_mb.cylinder(lx, rv_t, z_fl_a + 0.025, z_fl_a + 0.74, 0.028, "bronze_metal", 8)
                for cx_s in (cu_r - 2.4, cu_r - 0.8, cu_r + 0.8, cu_r + 2.4):
                    add_ergo_chair(furn_mb, cx_s, rv_t - 0.75, z_fl_a + 0.025, facing_deg=90.0)
            # Framed front lecture whiteboard + oak instructor lectern at front of classroom
            furn_mb.box(cu_r - 3.28, cu_r + 3.28, -26.44, -26.36, z_fl_a + 1.09, z_fl_a + 2.41, "bronze_metal")
            furn_mb.box(cu_r - 3.20, cu_r + 3.20, -26.47, -26.442, z_fl_a + 1.15, z_fl_a + 2.35, "whiteboard")
            furn_mb.box(cu_r - 4.40, cu_r - 3.55, -28.00, -27.35, z_fl_a + 0.025, z_fl_a + 1.12, "oak_wood", face_mats={"bottom": None})
        # South Central Pavilion Conference / Film Review Room (u = -6.0..+6.0, v = -45.5..-39.5)
        furn_mb.box(-2.40, 2.40, -43.20, -41.40, z_fl_a + 0.74, z_fl_a + 0.80, "oak_wood")
        for lx in (-1.9, 1.9):
            furn_mb.cylinder(lx, -42.30, z_fl_a + 0.025, z_fl_a + 0.74, 0.055, "bronze_metal", 10)
        for cx_c in (-1.5, 0.0, 1.5):
            add_ergo_chair(furn_mb, cx_c, -40.75, z_fl_a + 0.025, facing_deg=-90.0)
            add_ergo_chair(furn_mb, cx_c, -43.85, z_fl_a + 0.025, facing_deg=90.0)
        # Ceiling LED Troffers on L2 & L3 Academic Rooms
        for lu in (-25.0, -18.0, 0.0, 18.0, 25.0):
            for lv in (-36.0, -30.0):
                int_mb.box(lu - 0.85, lu + 0.85, lv - 0.25, lv + 0.25, z_cl_a - 0.05, z_cl_a - 0.01, "white_frame", face_mats={"top": None})
                int_mb.box(lu - 0.78, lu + 0.78, lv - 0.18, lv + 0.18, z_cl_a - 0.07, z_cl_a - 0.052, "led_warm", face_mats={"top": None})
        int_mb.box(-1.60, 1.60, -42.60, -42.00, z_cl_a - 0.05, z_cl_a - 0.01, "white_frame", face_mats={"top": None})
        int_mb.box(-1.50, 1.50, -42.50, -42.10, z_cl_a - 0.07, z_cl_a - 0.052, "led_warm", face_mats={"top": None})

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
            add_area_light(f"L_Restroom_{int(ru)}_{int(rv)}", ru, rv, Z_F2 - 0.55, 2.6, 2.2, 720.0, (1.0, 0.97, 0.94))

    # 5. Historic 1937 Upper Main Gymnasium High-Bay & Skylight Wash Lights (L2-L3 Double Height!)
    for gu in (-21.0, -7.0, 7.0, 21.0):
        for gv in (-21.0, -16.0, -11.0):
            add_area_light(f"L_Gym_{int(gu)}_{int(gv)}", gu, gv, Z_GH_ROOF - 0.85, 4.2, 3.6, 2400.0, (1.0, 0.98, 0.94))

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
