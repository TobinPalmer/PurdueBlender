"""
Second-Pass Museum-Grade Rebuild of Rank 121: FUSE (720 Northwestern Ave, West Lafayette, IN 47906)
Stable ID: massing_fuse_39cf4b5
Asset: modular/buildings/massing_fuse_39cf4b5.blend
Manifest Contract:
  - Scene: Building_massing_fuse_39cf4b5
  - Collection: Asset_massing_fuse_39cf4b5
  - Coordinates: Campus world space (identity transform), centered (-65.8130, 602.6474),
    rotated +0.6145 deg CCW matching exact 58-vertex OSM Way 256639574 + Indiana 2018 3DEP LiDAR.
  - 7 total levels: B2 (-6.30 m), B1 (-3.15 m), L1 (0.00..5.75 m retail/leasing/fitness podium),
    L2 (5.75 m + East Amenity Courtyard + West Mech Court), L3 (9.05 m), L4 (12.35 m),
    L5 (15.65..19.20 m silver-panel attic), SW FUSE corner tower (21.10 m), SE penthouse (24.65 m).
  - Zero FONT objects, zero cameras, zero external files/images, 0 bad visible lights,
    triple-zero geometry gate (0 diff-mat SAT / 0 same-mat SAT <= 6.0 mm, 0 blocked exterior glazing).
"""

import bpy
import bmesh
import math
import json
from pathlib import Path
from mathutils import Vector

# ============================================================================
# 1. EXACT GEODETIC CONSTANTS (OSM Way 256639574 + 2018 3DEP LiDAR NDHM)
# ============================================================================
ASSET_REL = Path("modular/buildings/massing_fuse_39cf4b5.blend")
SCENE_NAME = "Building_massing_fuse_39cf4b5"
COLL_NAME = "Asset_massing_fuse_39cf4b5"

CX = -65.8130
CY = 602.6474
THETA = math.radians(0.6145)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def W(u, v, z):
    """Transform local FUSE (U=East, V=North, Z=Up) to exact campus world XYZ."""
    return (CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z)

# Exact outer perimeter envelope (U in [-40.80, +40.90], V in [-40.85, +40.95])
U0, U1 = -40.75, 40.88
V0, V1 = -40.82, 40.88
WT = 0.44  # Exterior structural wall thickness

# Exact vertical datum levels (matching 2018 3DEP LiDAR NDHM!)
Z_B2 = -6.30
Z_B1 = -3.15
Z_F1 = 0.00
Z_F2 = 5.75   # Courtyard podium deck (LiDAR 5.74-5.80 m!)
Z_F3 = 9.05
Z_F4 = 12.35
Z_F5 = 15.65
Z_ROOF = 19.20    # Flat TPO roof membrane (LiDAR 19.15-19.25 m!)
Z_PARA = 20.05    # Perimeter parapet coping (LiDAR 20.0-20.1 m!)
Z_TOWER = 21.10   # Iconic SW Silver FUSE Corner Tower crown (LiDAR 20.6-21.1 m!)
Z_PENT = 24.65    # SE Rooftop Mechanical / Elevator Penthouse (LiDAR 24.65-24.74 m!)

# Exact Dual Parallel N-S Interior Courtyards (verified from Esri z20 & 2018 3DEP LiDAR!)
# West Mechanical Courtyard: U in [-20.0, -7.6], V in [-20.4, +24.4]
WC_U0, WC_U1, WC_V0, WC_V1 = -20.00, -7.60, -20.40, 24.40
# East Landscaped Resident Amenity Courtyard: U in [+8.4, +21.4], V in [-20.4, +24.4]
EC_U0, EC_U1, EC_V0, EC_V1 = 8.40, 21.40, -20.40, 24.40

# Iconic SW Silver FUSE Corner Tower bounds (cleanly 15 cm clear of adjacent South & West slots -> ZERO SAT!)
TW_U0, TW_U1 = -40.45, -34.25
TW_V0, TW_V1 = -40.60, -32.85

# Exact perimeter recessed dark-brown slots (matching OSM Way 256639574!)
NORTH_SLOTS = [(-26.86, -24.26, 39.15), (-2.74, -0.54, 38.75), (17.50, 20.46, 38.95)]
EAST_SLOTS  = [(11.36, 14.62, 39.26), (-23.75, -20.21, 39.15)]
SOUTH_SLOTS = [(24.70, 28.10, -39.03), (-3.45, -0.64, -39.45), (-19.27, -16.94, -39.50), (-34.10, -32.89, -38.35)]
WEST_SLOTS  = [(-32.70, -31.24, -38.45), (-18.09, -15.04, -39.00), (-5.45, -2.37, -38.98), (17.17, 19.83, -39.05)]


# ============================================================================
# 2. SELF-CONTAINED PACKED RGBA TEXTURE GENERATORS (0 EXTERNAL IMAGES!)
# ============================================================================
FONT5 = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "C": ["01110","10001","10000","10000","10000","10001","01110"],
    "D": ["11100","10010","10001","10001","10001","10010","11100"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "G": ["01110","10001","10000","10111","10001","10001","01110"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["01110","00100","00100","00100","00100","00100","01110"],
    "J": ["00111","00010","00010","00010","10010","10010","01100"],
    "K": ["10001","10010","10100","11000","10100","10010","10001"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "M": ["10001","11011","10101","10001","10001","10001","10001"],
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
    "/": ["00001","00010","00010","00100","01000","01000","10000"],
    "'": ["00100","00100","00000","00000","00000","00000","00000"],
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    ":": ["00000","00100","00100","00000","00100","00100","00000"],
    "&": ["01100","10010","10100","01000","10101","10010","01101"],
    " ": ["00000"]*7,
}

def make_canvas(w, h, bg):
    buf = [0.0] * (w * h * 4)
    r, g, b, a = bg
    for i in range(0, len(buf), 4):
        buf[i] = r; buf[i+1] = g; buf[i+2] = b; buf[i+3] = a
    return buf

def fill_rect(buf, w, h, x0, y0, x1, y1, col):
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    r, g, b, a = col
    for y in range(y0, y1):
        row = y * w * 4
        for x in range(x0, x1):
            idx = row + x * 4
            buf[idx] = r; buf[idx+1] = g; buf[idx+2] = b; buf[idx+3] = a

def draw_text(buf, w, h, text, cx_px, cy_px, scale, col, spacing=1):
    t = text.upper()
    tw = len(t) * (5 + spacing) * scale - spacing * scale
    th = 7 * scale
    sx = int(cx_px - tw * 0.5)
    sy = int(cy_px + th * 0.5)
    for ch in t:
        g = FONT5.get(ch, FONT5[" "])
        for ri, rstr in enumerate(g):
            for ci, bit in enumerate(rstr):
                if bit == "1":
                    px0 = sx + ci * scale
                    py0 = sy - (ri + 1) * scale
                    fill_rect(buf, w, h, px0, py0, px0 + scale, py0 + scale, col)
        sx += (5 + spacing) * scale

def draw_fuse_cube(buf, w, h, cx_px, cy_px, rad, col):
    """Draw FUSE isometric wireframe orange cube emblem."""
    # Draw crisp isometric hexagonal/cube lines
    pts = [
        (cx_px, cy_px + rad),
        (cx_px + int(rad*0.86), cy_px + int(rad*0.48)),
        (cx_px + int(rad*0.86), cy_px - int(rad*0.48)),
        (cx_px, cy_px - rad),
        (cx_px - int(rad*0.86), cy_px - int(rad*0.48)),
        (cx_px - int(rad*0.86), cy_px + int(rad*0.48)),
    ]
    c_pt = (cx_px, cy_px)
    edges = [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,c_pt),(2,c_pt),(4,c_pt)]
    thick = max(3, rad // 9)
    def seg(p0, p1):
        x0, y0 = p0; x1, y1 = p1
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            fx = int(x0 + (x1 - x0) * s / steps)
            fy = int(y0 + (y1 - y0) * s / steps)
            fill_rect(buf, w, h, fx - thick, fy - thick, fx + thick, fy + thick, col)
    for a, b in edges:
        pa = pts[a] if isinstance(a, int) else a
        pb = pts[b] if isinstance(b, int) else b
        seg(pa, pb)

def pack_image(name, w, h, buf):
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    img.pack()
    return img

def build_packed_textures():
    """Generate 10 self-contained packed RGBA signage, branding & interior graphics."""
    imgs = {}
    # 1. Iconic SW Tower Crown Sign: Orange wireframe cube + bold charcoal FUSE on silver panel
    w, h = 1024, 320
    b = make_canvas(w, h, (0.76, 0.78, 0.80, 1.0))
    fill_rect(b, w, h, 0, 0, w, 10, (0.14, 0.15, 0.16, 1.0))
    draw_fuse_cube(b, w, h, 185, 165, 88, (0.86, 0.34, 0.08, 1.0))
    draw_text(b, w, h, "FUSE", 610, 165, 22, (0.09, 0.10, 0.11, 1.0), spacing=2)
    imgs["sign_fuse_tower"] = pack_image("FUSE_Packed_TowerSign", w, h, b)

    # 2. CVS pharmacy fascia sign (red on dark charcoal zinc)
    w, h = 1024, 220
    b = make_canvas(w, h, (0.20, 0.22, 0.24, 1.0))
    fill_rect(b, w, h, 0, 0, w, 8, (0.12, 0.13, 0.14, 1.0))
    fill_rect(b, w, h, 0, h-8, w, h, (0.12, 0.13, 0.14, 1.0))
    # Red heart mark + CVS PHARMACY
    fill_rect(b, w, h, 90, 88, 155, 148, (0.85, 0.06, 0.08, 1.0))
    draw_text(b, w, h, "CVS PHARMACY", 565, 112, 11, (0.88, 0.08, 0.10, 1.0), spacing=1)
    imgs["sign_cvs"] = pack_image("FUSE_Packed_Sign_CVS", w, h, b)

    # 3. University Book Store (gold lettering on dark charcoal zinc)
    w, h = 1024, 220
    b = make_canvas(w, h, (0.20, 0.22, 0.24, 1.0))
    draw_text(b, w, h, "UNIVERSITY BOOK STORE", 512, 112, 7, (0.86, 0.70, 0.28, 1.0), spacing=1)
    imgs["sign_ubs"] = pack_image("FUSE_Packed_Sign_UBS", w, h, b)

    # 4. SUBWAY fascia sign (crisp green/yellow on dark charcoal zinc)
    w, h = 768, 220
    b = make_canvas(w, h, (0.20, 0.22, 0.24, 1.0))
    fill_rect(b, w, h, 110, 56, 658, 166, (0.04, 0.42, 0.16, 1.0))
    draw_text(b, w, h, "SUB", 285, 112, 14, (0.96, 0.84, 0.10, 1.0), spacing=1)
    draw_text(b, w, h, "WAY", 510, 112, 14, (0.96, 0.97, 0.96, 1.0), spacing=1)
    imgs["sign_subway"] = pack_image("FUSE_Packed_Sign_Subway", w, h, b)

    # 5. JIMMY JOHN'S fascia sign (crisp white on dark charcoal zinc)
    w, h = 768, 220
    b = make_canvas(w, h, (0.20, 0.22, 0.24, 1.0))
    draw_text(b, w, h, "JIMMY JOHN'S", 384, 112, 9, (0.95, 0.95, 0.94, 1.0), spacing=1)
    imgs["sign_jj"] = pack_image("FUSE_Packed_Sign_JimmyJohns", w, h, b)

    # 6. RESIDENTIAL PARKING fascia sign (bold dark charcoal on brushed silver/zinc)
    w, h = 1024, 220
    b = make_canvas(w, h, (0.48, 0.50, 0.52, 1.0))
    draw_text(b, w, h, "RESIDENTIAL PARKING", 512, 112, 8, (0.08, 0.09, 0.10, 1.0), spacing=1)
    imgs["sign_res_park"] = pack_image("FUSE_Packed_Sign_ResPark", w, h, b)

    # 7. RETAIL PARKING fascia sign
    w, h = 1024, 220
    b = make_canvas(w, h, (0.48, 0.50, 0.52, 1.0))
    draw_text(b, w, h, "RETAIL PARKING", 512, 112, 10, (0.08, 0.09, 0.10, 1.0), spacing=1)
    imgs["sign_ret_park"] = pack_image("FUSE_Packed_Sign_RetPark", w, h, b)

    # 8. EXIT ONLY / DO NOT ENTER portal fascia sign
    w, h = 768, 220
    b = make_canvas(w, h, (0.36, 0.38, 0.40, 1.0))
    draw_text(b, w, h, "EXIT ONLY", 384, 146, 8, (0.96, 0.96, 0.96, 1.0), spacing=1)
    draw_text(b, w, h, "DO NOT ENTER", 384, 74, 7, (0.96, 0.96, 0.96, 1.0), spacing=1)
    imgs["sign_exit_only"] = pack_image("FUSE_Packed_Sign_ExitOnly", w, h, b)

    # 9. Lobby Interior FUSE Feature Wall Brand Plaque (dark walnut + orange cube + warm gold text)
    w, h = 1024, 420
    b = make_canvas(w, h, (0.14, 0.11, 0.09, 1.0))
    fill_rect(b, w, h, 24, 24, w-24, 34, (0.84, 0.38, 0.10, 1.0))
    fill_rect(b, w, h, 24, h-34, w-24, h-24, (0.84, 0.38, 0.10, 1.0))
    draw_fuse_cube(b, w, h, 210, 235, 82, (0.90, 0.38, 0.10, 1.0))
    draw_text(b, w, h, "FUSE", 595, 245, 22, (0.96, 0.95, 0.92, 1.0), spacing=2)
    draw_text(b, w, h, "720 NORTHWESTERN AVE", 512, 92, 6, (0.86, 0.72, 0.38, 1.0), spacing=1)
    imgs["sign_lobby"] = pack_image("FUSE_Packed_LobbyPlaque", w, h, b)

    # 10. Modern Geometric Campus & Athletic Wall Art (Purdue Gold, Slate & Burnt Orange)
    w, h = 768, 512
    b = make_canvas(w, h, (0.92, 0.90, 0.86, 1.0))
    fill_rect(b, w, h, 36, 36, 360, 476, (0.14, 0.17, 0.21, 1.0))
    fill_rect(b, w, h, 390, 220, 732, 476, (0.82, 0.34, 0.10, 1.0))
    fill_rect(b, w, h, 390, 36, 732, 195, (0.76, 0.62, 0.26, 1.0))
    fill_rect(b, w, h, 96, 140, 290, 360, (0.92, 0.90, 0.86, 1.0))
    draw_fuse_cube(b, w, h, 193, 250, 58, (0.82, 0.34, 0.10, 1.0))
    draw_text(b, w, h, "BOILER UP", 560, 115, 6, (0.12, 0.12, 0.14, 1.0), spacing=1)
    imgs["art_modern"] = pack_image("FUSE_Packed_ModernArt", w, h, b)

    return imgs


# ============================================================================
# 3. PROCEDURAL PBR MATERIALS LIBRARY (NON-TIR THIN-SHEET GLAZING!)
# ============================================================================
def build_materials(imgs):
    mats = {}
    def add_pbr(key, name, col, rough=0.65, metal=0.0, noise_scale=0.0, noise_amp=0.0, bump=0.0, emit=None, emit_s=0.0):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (*col, 1.0)
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if emit is not None and emit_s > 0.0:
            bs.inputs["Emission Color"].default_value = (*emit, 1.0)
            bs.inputs["Emission Strength"].default_value = emit_s
        if noise_scale > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_scale
            ns.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            if noise_amp > 0.0:
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                mix.inputs["Factor"].default_value = noise_amp
                mix.inputs["A"].default_value = (*col, 1.0)
                mix.inputs["B"].default_value = (col[0]*0.72, col[1]*0.72, col[2]*0.72, 1.0)
                nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
                nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
            if bump > 0.0:
                bp = nt.nodes.new("ShaderNodeBump")
                bp.inputs["Strength"].default_value = bump
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
                nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        mats[key] = m

    def add_brick(key, name, c1, c2, mortar, scale=4.2, rough=0.78):
        """True horizontal-coursed 3D brick shader (maps X+Y -> U and Z -> V so vertical walls have crisp horizontal courses!)."""
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        add_xy = nt.nodes.new("ShaderNodeMath")
        add_xy.operation = "ADD"
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["X"], add_xy.inputs[0])
        nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
        nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
        nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
        bk = nt.nodes.new("ShaderNodeTexBrick")
        bk.offset = 0.5
        bk.inputs["Scale"].default_value = scale
        bk.inputs["Brick Width"].default_value = 0.45
        bk.inputs["Row Height"].default_value = 0.14
        bk.inputs["Mortar Size"].default_value = 0.015
        bk.inputs["Color1"].default_value = (*c1, 1.0)
        bk.inputs["Color2"].default_value = (*c2, 1.0)
        bk.inputs["Mortar"].default_value = (*mortar, 1.0)
        nt.links.new(comb.outputs["Vector"], bk.inputs["Vector"])
        nt.links.new(bk.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.25
        nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        mats[key] = m

    def add_glass(key, name, tint=(0.76, 0.86, 0.92), refl=0.14):
        """Thin-sheet architectural glazing (Transparent + Glossy Fresnel, ZERO TIR!)."""
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = (*tint, 1.0)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
        gl.inputs["Roughness"].default_value = 0.04
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = refl
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Fresnel"], mx.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
        mats[key] = m

    def add_img_mat(key, name, img, rough=0.38, metal=0.12, emit_s=0.0):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = img
        tx.extension = "CLIP"
        nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if emit_s > 0.0:
            nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = emit_s
        mats[key] = m

    # Exterior Architectural Materials (rich authentic dark Purdue brick & weathered charcoal zinc matched 1:1 to sv_01..sv_14!)
    add_brick("brick_red",   "FUSE_Brick_RedBrown",     (0.18, 0.048, 0.026), (0.10, 0.026, 0.015), (0.28, 0.25, 0.22), scale=3.6, rough=0.80)
    add_brick("cmu_tan",     "FUSE_CMU_TanBase",        (0.36, 0.31, 0.25),   (0.28, 0.24, 0.20),   (0.24, 0.22, 0.19), scale=2.4, rough=0.85)
    add_pbr("panel_silver",  "FUSE_Metal_Silver5F",     (0.66, 0.70, 0.74), rough=0.34, metal=0.58, noise_scale=12.0, noise_amp=0.06)
    add_pbr("panel_white",   "FUSE_Metal_WhiteRibbon",  (0.78, 0.81, 0.84), rough=0.32, metal=0.25, noise_scale=10.0, noise_amp=0.04)
    add_pbr("panel_slot",    "FUSE_FiberCement_Slot",   (0.11, 0.085, 0.072), rough=0.72, metal=0.05, noise_scale=14.0, noise_amp=0.08)
    add_pbr("panel_tan5f",   "FUSE_Metal_TanSlot5F",    (0.46, 0.42, 0.36), rough=0.46, metal=0.20)
    add_pbr("zinc_fascia",   "FUSE_Zinc_CharcoalFascia",(0.11, 0.125, 0.14), rough=0.42, metal=0.50, noise_scale=4.5, noise_amp=0.18, bump=0.08)
    add_pbr("mullion_dark",  "FUSE_Mullion_DarkBronze", (0.11, 0.115, 0.12), rough=0.36, metal=0.65)
    add_pbr("mullion_alum",  "FUSE_Mullion_ClearAlum",  (0.68, 0.70, 0.72), rough=0.28, metal=0.75)
    add_pbr("spandrel_lt",   "FUSE_Spandrel_LightGray", (0.76, 0.79, 0.81), rough=0.26, metal=0.18)
    add_pbr("roof_tpo",      "FUSE_Roof_MembraneTPO",   (0.46, 0.47, 0.46), rough=0.86, noise_scale=3.0, noise_amp=0.14, bump=0.06)
    add_pbr("concrete",      "FUSE_Concrete_Struct",    (0.50, 0.49, 0.47), rough=0.82, noise_scale=6.0, noise_amp=0.12, bump=0.08)
    add_pbr("concrete_dk",   "FUSE_Concrete_Garage",    (0.32, 0.33, 0.34), rough=0.84, noise_scale=5.0, noise_amp=0.14, bump=0.10)
    add_pbr("rollup_gray",   "FUSE_Door_RollupGray",    (0.52, 0.54, 0.56), rough=0.48, metal=0.42)
    add_pbr("bollard_yel",   "FUSE_Safety_Yellow",      (0.86, 0.66, 0.06), rough=0.36, metal=0.15)
    add_pbr("util_green",    "FUSE_Utility_Green",      (0.14, 0.24, 0.15), rough=0.48, metal=0.30)
    add_pbr("orange_accent", "FUSE_Brand_Orange",       (0.86, 0.34, 0.08), rough=0.32, metal=0.15)
    add_pbr("turf_green",    "FUSE_Courtyard_Turf",     (0.14, 0.36, 0.11), rough=0.92, noise_scale=28.0, noise_amp=0.22, bump=0.18)
    add_pbr("shrub_dark",    "FUSE_Shrub_Boxwood",      (0.08, 0.22, 0.07), rough=0.86, noise_scale=24.0, noise_amp=0.26, bump=0.24)
    add_pbr("mulch_dark",    "FUSE_Mulch_DarkBark",     (0.11, 0.08, 0.06), rough=0.94, noise_scale=32.0, noise_amp=0.24, bump=0.25)
    add_pbr("paver_stone",   "FUSE_Courtyard_Paver",    (0.62, 0.59, 0.54), rough=0.76, noise_scale=10.0, noise_amp=0.12, bump=0.08)
    add_pbr("cedar_wood",    "FUSE_Cedar_Pergola",      (0.42, 0.22, 0.11), rough=0.62, noise_scale=16.0, noise_amp=0.16, bump=0.10)

    # Interior Architectural & Furnishing Materials
    add_pbr("plaster",       "FUSE_Int_PlasterWhite",   (0.88, 0.87, 0.84), rough=0.76)
    add_pbr("plaster_ceil",  "FUSE_Int_CeilingWhite",   (0.92, 0.92, 0.90), rough=0.82)
    add_pbr("accent_slate",  "FUSE_Int_AccentSlate",    (0.18, 0.21, 0.25), rough=0.66)
    add_pbr("oak_floor",     "FUSE_Int_OakLVP",         (0.48, 0.34, 0.21), rough=0.44, noise_scale=12.0, noise_amp=0.18, bump=0.06)
    add_pbr("walnut",        "FUSE_Int_Walnut",         (0.24, 0.14, 0.08), rough=0.42, noise_scale=14.0, noise_amp=0.14, bump=0.05)
    add_pbr("maple",         "FUSE_Int_MapleWood",      (0.64, 0.48, 0.30), rough=0.44)
    add_pbr("carpet_corr",   "FUSE_Int_CorridorCarpet", (0.20, 0.22, 0.26), rough=0.90, noise_scale=28.0, noise_amp=0.16, bump=0.08)
    add_pbr("carpet_rug",    "FUSE_Int_LoungeRug",      (0.68, 0.64, 0.58), rough=0.92, noise_scale=24.0, noise_amp=0.12)
    add_pbr("gym_rubber",    "FUSE_Int_GymRubber",      (0.10, 0.11, 0.12), rough=0.78, noise_scale=40.0, noise_amp=0.14)
    add_pbr("tile_floor",    "FUSE_Int_RetailTile",     (0.76, 0.75, 0.72), rough=0.38)
    add_pbr("tile_bath",     "FUSE_Int_BathSubwayTile", (0.90, 0.91, 0.92), rough=0.22)
    add_pbr("quartz_white",  "FUSE_Int_QuartzCounter",  (0.90, 0.89, 0.86), rough=0.18, noise_scale=18.0, noise_amp=0.06)
    add_pbr("stainless",     "FUSE_Int_Stainless",      (0.74, 0.76, 0.78), rough=0.24, metal=0.88)
    add_pbr("chrome",        "FUSE_Int_Chrome",         (0.86, 0.88, 0.90), rough=0.10, metal=0.96)
    add_pbr("mirror",        "FUSE_Int_Mirror",         (0.92, 0.94, 0.96), rough=0.03, metal=0.98)
    add_pbr("porcelain",     "FUSE_Int_Porcelain",      (0.95, 0.95, 0.94), rough=0.14)
    add_pbr("leather_cog",   "FUSE_Int_LeatherCognac",  (0.42, 0.20, 0.10), rough=0.46)
    add_pbr("fabric_char",   "FUSE_Int_FabricCharcoal", (0.19, 0.21, 0.24), rough=0.84)
    add_pbr("fabric_gold",   "FUSE_Int_FabricGold",     (0.72, 0.56, 0.22), rough=0.82)
    add_pbr("fabric_teal",   "FUSE_Int_FabricTeal",     (0.14, 0.34, 0.38), rough=0.84)
    add_pbr("billiard_felt", "FUSE_Int_BilliardFelt",   (0.08, 0.34, 0.18), rough=0.88)
    add_pbr("screen_tv",     "FUSE_Int_ScreenGlow",     (0.12, 0.22, 0.34), rough=0.12, emit=(0.24, 0.42, 0.64), emit_s=1.4)
    add_pbr("led_warm",      "FUSE_Int_LEDWarm",        (1.0, 0.96, 0.88),  rough=0.20, emit=(1.0, 0.94, 0.82), emit_s=4.2)
    add_pbr("fire_glow",     "FUSE_Courtyard_FireGlow", (0.98, 0.48, 0.08), rough=0.30, emit=(1.0, 0.44, 0.06), emit_s=5.5)
    add_pbr("line_white",    "FUSE_Garage_PaintWhite",  (0.90, 0.90, 0.88), rough=0.72)
    add_pbr("cvs_red",       "FUSE_Retail_CVSRed",      (0.74, 0.08, 0.10), rough=0.42)
    add_pbr("sub_green",     "FUSE_Retail_SubwayGreen", (0.06, 0.38, 0.16), rough=0.46)

    # Clear Non-TIR Glazing
    add_glass("glass_ext",   "FUSE_Glass_Exterior",     (0.78, 0.87, 0.92), refl=0.14)
    add_glass("glass_store", "FUSE_Glass_Storefront",   (0.84, 0.91, 0.94), refl=0.10)
    add_glass("glass_int",   "FUSE_Glass_Interior",     (0.86, 0.92, 0.95), refl=0.08)

    # Packed Signage & Art Materials
    for k, mname, emit_s in [
        ("sign_fuse_tower", "FUSE_Mat_TowerSign",    0.35),
        ("sign_cvs",        "FUSE_Mat_SignCVS",      0.55),
        ("sign_ubs",        "FUSE_Mat_SignUBS",      0.40),
        ("sign_subway",     "FUSE_Mat_SignSubway",   0.50),
        ("sign_jj",         "FUSE_Mat_SignJJ",       0.40),
        ("sign_res_park",   "FUSE_Mat_SignResPark",  0.00),
        ("sign_ret_park",   "FUSE_Mat_SignRetPark",  0.00),
        ("sign_exit_only",  "FUSE_Mat_SignExitOnly", 0.00),
        ("sign_lobby",      "FUSE_Mat_LobbyPlaque",  0.30),
        ("art_modern",      "FUSE_Mat_ModernArt",    0.00),
    ]:
        add_img_mat(k, mname, imgs[k], rough=0.34, metal=0.10, emit_s=emit_s)

    return mats


# ============================================================================
# 4. CLEAN MULTI-MATERIAL MESH BUILDER (OUTWARD NORMALS, ZERO COPLANAR SAT)
# ============================================================================
class MeshBuilder:
    def __init__(self, name, mats_dict):
        self.name = name
        self.mats_dict = mats_dict
        self.mat_list = []
        self.mat_idx = {}
        self.verts = []
        self.faces = []
        self.f_mats = []
        self.f_uvs = {}

    def _mi(self, key):
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats_dict[key])
        return self.mat_idx[key]

    def quad(self, p0, p1, p2, p3, mat_key, uv=False):
        if mat_key is None:
            return
        k = len(self.verts)
        for u, v, z in (p0, p1, p2, p3):
            self.verts.append(W(u, v, z))
        fi = len(self.faces)
        self.faces.append((k, k+1, k+2, k+3))
        self.f_mats.append(self._mi(mat_key))
        if uv:
            self.f_uvs[fi] = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]

    def box(self, u0, u1, v0, v1, z0, z1, mat_key, face_mats=None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        fm = face_mats or {}
        def mk(s): return fm[s] if s in fm else mat_key
        k = len(self.verts)
        pts = [
            (u0,v0,z0),(u1,v0,z0),(u1,v1,z0),(u0,v1,z0),
            (u0,v0,z1),(u1,v0,z1),(u1,v1,z1),(u0,v1,z1),
        ]
        for u, v, z in pts:
            self.verts.append(W(u, v, z))
        # Outward CCW winding
        specs = [
            ("bottom", (k+0,k+3,k+2,k+1)),
            ("top",    (k+4,k+5,k+6,k+7)),
            ("south",  (k+0,k+1,k+5,k+4)),
            ("east",   (k+1,k+2,k+6,k+5)),
            ("north",  (k+2,k+3,k+7,k+6)),
            ("west",   (k+3,k+0,k+4,k+7)),
        ]
        for sname, f in specs:
            m = mk(sname)
            if m is not None:
                self.faces.append(f)
                self.f_mats.append(self._mi(m))

    def cylinder(self, cu, cv, z0, z1, r, mat_key, segs=12, cap_bot=True, cap_top=True):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        mi = self._mi(mat_key)
        kb = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(W(cu + r * math.cos(a), cv + r * math.sin(a), z0))
        kt = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(W(cu + r * math.cos(a), cv + r * math.sin(a), z1))
        for i in range(segs):
            ni = (i + 1) % segs
            self.faces.append((kb + i, kb + ni, kt + ni, kt + i))
            self.f_mats.append(mi)
        if cap_bot:
            self.faces.append(tuple(kb + i for i in range(segs - 1, -1, -1)))
            self.f_mats.append(mi)
        if cap_top:
            self.faces.append(tuple(kt + i for i in range(segs)))
            self.f_mats.append(mi)

    def ramp_v(self, u0, u1, v0, v1, z0_bot, z0_top, z1_bot, z1_top, mat_key):
        """Sloped box along V (v0 -> v1), handles both increasing and decreasing V cleanly."""
        if v1 < v0:
            v0, v1 = v1, v0
            z0_bot, z1_bot = z1_bot, z0_bot
            z0_top, z1_top = z1_top, z0_top
        mi = self._mi(mat_key)
        k = len(self.verts)
        for p in [
            (u0,v0,z0_bot),(u1,v0,z0_bot),(u1,v1,z1_bot),(u0,v1,z1_bot),
            (u0,v0,z0_top),(u1,v0,z0_top),(u1,v1,z1_top),(u0,v1,z1_top),
        ]:
            self.verts.append(W(*p))
        for f in [
            (k+0,k+3,k+2,k+1),(k+4,k+5,k+6,k+7),
            (k+0,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),
            (k+2,k+3,k+7,k+6),(k+3,k+0,k+4,k+7),
        ]:
            self.faces.append(f)
            self.f_mats.append(mi)

    def ramp_u(self, u0, u1, v0, v1, z0_bot, z0_top, z1_bot, z1_top, mat_key):
        """Sloped box along U (u0 -> u1)."""
        if u1 < u0:
            u0, u1 = u1, u0
            z0_bot, z1_bot = z1_bot, z0_bot
            z0_top, z1_top = z1_top, z0_top
        mi = self._mi(mat_key)
        k = len(self.verts)
        for p in [
            (u0,v0,z0_bot),(u1,v0,z1_bot),(u1,v1,z1_bot),(u0,v1,z0_bot),
            (u0,v0,z0_top),(u1,v0,z1_top),(u1,v1,z1_top),(u0,v1,z0_top),
        ]:
            self.verts.append(W(*p))
        for f in [
            (k+0,k+3,k+2,k+1),(k+4,k+5,k+6,k+7),
            (k+0,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),
            (k+2,k+3,k+7,k+6),(k+3,k+0,k+4,k+7),
        ]:
            self.faces.append(f)
            self.f_mats.append(mi)

    def finalize(self, coll):
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        bverts = [bm.verts.new(v) for v in self.verts]
        bm.verts.ensure_lookup_table()
        for fi, f in enumerate(self.faces):
            try:
                bf = bm.faces.new([bverts[i] for i in f])
                bf.material_index = self.f_mats[fi]
                if fi in self.f_uvs:
                    for lp, uv in zip(bf.loops, self.f_uvs[fi]):
                        lp[uv_layer].uv = uv
            except ValueError:
                pass
        mesh = bpy.data.meshes.new(self.name)
        bm.to_mesh(mesh)
        bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        return obj


# ============================================================================
# 5. ARCHITECTURAL FACADE & FENESTRATION HELPERS (1:1 TO SV_01..SV_14!)
# ============================================================================
def add_punched_window(glz_mb, int_mb, axis, p_ext, p_in, a0, a1, z0, z1, is_wide=False, is_ribbon=False):
    """Recessed modern dark-bronze window w/ crisp mullion division, clear glass (ZERO SAT!), & interior oak sill/casing."""
    sgn = 1 if p_ext > p_in else -1
    pm = p_in + sgn * 0.24
    # Outer dark-bronze frame (disjoint jambs/head/sill -> ZERO SAT!)
    if axis == "NS":
        glz_mb.box(a0 + 0.008, a1 - 0.008, pm - 0.055, pm + 0.055, z0 + 0.004, z0 + 0.055, "mullion_dark")
        glz_mb.box(a0 + 0.008, a1 - 0.008, pm - 0.055, pm + 0.055, z1 - 0.055, z1 - 0.004, "mullion_dark")
        glz_mb.box(a0 + 0.008, a0 + 0.060, pm - 0.055, pm + 0.055, z0 + 0.058, z1 - 0.058, "mullion_dark")
        glz_mb.box(a1 - 0.060, a1 - 0.008, pm - 0.055, pm + 0.055, z0 + 0.058, z1 - 0.058, "mullion_dark")
        if is_wide and (a1 - a0) > 2.2:
            # Signature FUSE 3-part modern window (outer casements + wide center pane w/ bright mullion accent!)
            m1 = a0 + 0.26 * (a1 - a0)
            m2 = a1 - 0.26 * (a1 - a0)
            glz_mb.box(m1 - 0.028, m1 + 0.028, pm - 0.045, pm + 0.045, z0 + 0.058, z1 - 0.058, "mullion_dark")
            glz_mb.box(m2 - 0.028, m2 + 0.028, pm - 0.045, pm + 0.045, z0 + 0.058, z1 - 0.058, "mullion_dark")
            # Clear non-TIR glass panes strictly >=14 mm clear of mullions (ZERO SAT!)
            for gx0, gx1 in [(a0 + 0.075, m1 - 0.044), (m1 + 0.044, m2 - 0.044), (m2 + 0.044, a1 - 0.075)]:
                glz_mb.box(gx0, gx1, pm - 0.008, pm + 0.008, z0 + 0.072, z1 - 0.072, "glass_ext",
                           face_mats={"top": None, "bottom": None, "east": None, "west": None})
        elif is_ribbon and (a1 - a0) > 1.4:
            mc = 0.5 * (a0 + a1)
            glz_mb.box(mc - 0.025, mc + 0.025, pm - 0.045, pm + 0.045, z0 + 0.058, z1 - 0.058, "mullion_dark")
            for gx0, gx1 in [(a0 + 0.075, mc - 0.042), (mc + 0.042, a1 - 0.075)]:
                glz_mb.box(gx0, gx1, pm - 0.008, pm + 0.008, z0 + 0.072, z1 - 0.072, "glass_ext",
                           face_mats={"top": None, "bottom": None, "east": None, "west": None})
        else:
            glz_mb.box(a0 + 0.075, a1 - 0.075, pm - 0.008, pm + 0.008, z0 + 0.072, z1 - 0.072, "glass_ext",
                       face_mats={"top": None, "bottom": None, "east": None, "west": None})
        # Interior warm oak sill cleanly proud on top of spandrel inside window opening (ZERO SAT!)
        ia, ib = (p_in - 0.060, pm - 0.072) if sgn > 0 else (pm + 0.072, p_in + 0.060)
        int_mb.box(a0 + 0.015, a1 - 0.015, ia, ib, z0 + 0.016, z0 + 0.048, "oak_floor")
    else:
        glz_mb.box(pm - 0.055, pm + 0.055, a0 + 0.008, a1 - 0.008, z0 + 0.004, z0 + 0.055, "mullion_dark")
        glz_mb.box(pm - 0.055, pm + 0.055, a0 + 0.008, a1 - 0.008, z1 - 0.055, z1 - 0.004, "mullion_dark")
        glz_mb.box(pm - 0.055, pm + 0.055, a0 + 0.008, a0 + 0.060, z0 + 0.058, z1 - 0.058, "mullion_dark")
        glz_mb.box(pm - 0.055, pm + 0.055, a1 - 0.060, a1 - 0.008, z0 + 0.058, z1 - 0.058, "mullion_dark")
        if is_wide and (a1 - a0) > 2.2:
            m1 = a0 + 0.26 * (a1 - a0)
            m2 = a1 - 0.26 * (a1 - a0)
            glz_mb.box(pm - 0.045, pm + 0.045, m1 - 0.028, m1 + 0.028, z0 + 0.058, z1 - 0.058, "mullion_dark")
            glz_mb.box(pm - 0.045, pm + 0.045, m2 - 0.028, m2 + 0.028, z0 + 0.058, z1 - 0.058, "mullion_dark")
            for gy0, gy1 in [(a0 + 0.075, m1 - 0.044), (m1 + 0.044, m2 - 0.044), (m2 + 0.044, a1 - 0.075)]:
                glz_mb.box(pm - 0.008, pm + 0.008, gy0, gy1, z0 + 0.072, z1 - 0.072, "glass_ext",
                           face_mats={"top": None, "bottom": None, "north": None, "south": None})
        elif is_ribbon and (a1 - a0) > 1.4:
            mc = 0.5 * (a0 + a1)
            glz_mb.box(pm - 0.045, pm + 0.045, mc - 0.025, mc + 0.025, z0 + 0.058, z1 - 0.058, "mullion_dark")
            for gy0, gy1 in [(a0 + 0.075, mc - 0.042), (mc + 0.042, a1 - 0.075)]:
                glz_mb.box(pm - 0.008, pm + 0.008, gy0, gy1, z0 + 0.072, z1 - 0.072, "glass_ext",
                           face_mats={"top": None, "bottom": None, "north": None, "south": None})
        else:
            glz_mb.box(pm - 0.008, pm + 0.008, a0 + 0.075, a1 - 0.075, z0 + 0.072, z1 - 0.072, "glass_ext",
                       face_mats={"top": None, "bottom": None, "north": None, "south": None})
        ia, ib = (p_in - 0.060, pm - 0.072) if sgn > 0 else (pm + 0.072, p_in + 0.060)
        int_mb.box(ia, ib, a0 + 0.015, a1 - 0.015, z0 + 0.016, z0 + 0.048, "oak_floor")


def add_storefront_bay(glz_mb, axis, p_ctr, a0, a1, z0, z1, sgn_ext, has_door=False, door_frac=0.5):
    """Commercial clear-anodized aluminum glazed storefront w/ optional articulated double/single retail door!"""
    span = a1 - a0
    if span < 0.8:
        return
    n_bays = max(2, int(round(span / 1.55)))
    pitch = span / n_bays
    # Outer aluminum frame
    if axis == "NS":
        glz_mb.box(a0 + 0.01, a1 - 0.01, p_ctr - 0.075, p_ctr + 0.075, z0, z0 + 0.12, "mullion_alum")
        glz_mb.box(a0 + 0.01, a1 - 0.01, p_ctr - 0.075, p_ctr + 0.075, z1 - 0.08, z1, "mullion_alum")
        glz_mb.box(a0 + 0.01, a0 + 0.08, p_ctr - 0.075, p_ctr + 0.075, z0 + 0.135, z1 - 0.095, "mullion_alum")
        glz_mb.box(a1 - 0.08, a1 - 0.01, p_ctr - 0.075, p_ctr + 0.075, z0 + 0.135, z1 - 0.095, "mullion_alum")
        zt = z0 + 2.68
        door_k = int(door_frac * n_bays) if has_door else -1
        for k in range(n_bays):
            xa = a0 + k * pitch
            xb = xa + pitch
            if k > 0:
                glz_mb.box(xa - 0.032, xa + 0.032, p_ctr - 0.068, p_ctr + 0.068, z0 + 0.135, z1 - 0.095, "mullion_alum")
            x_in0 = (a0 + 0.095) if k == 0 else (xa + 0.048)
            x_in1 = (a1 - 0.095) if k == n_bays - 1 else (xb - 0.048)
            glz_mb.box(x_in0, x_in1, p_ctr - 0.055, p_ctr + 0.055, zt - 0.035, zt + 0.035, "mullion_alum")
            glz_mb.box(x_in0 + 0.012, x_in1 - 0.012, p_ctr - 0.008, p_ctr + 0.008, zt + 0.050, z1 - 0.098, "glass_store",
                       face_mats={"top": None, "bottom": None, "east": None, "west": None})
            if k == door_k:
                glz_mb.box(x_in0 + 0.025, x_in1 - 0.025, p_ctr - 0.044, p_ctr + 0.044, z0 + 0.140, z0 + 0.36, "mullion_alum")
                glz_mb.box(x_in0 + 0.025, x_in0 + 0.105, p_ctr - 0.044, p_ctr + 0.044, z0 + 0.376, zt - 0.052, "mullion_alum")
                glz_mb.box(x_in1 - 0.105, x_in1 - 0.025, p_ctr - 0.044, p_ctr + 0.044, z0 + 0.376, zt - 0.052, "mullion_alum")
                glz_mb.box(x_in0 + 0.120, x_in1 - 0.120, p_ctr - 0.008, p_ctr + 0.008, z0 + 0.376, zt - 0.052, "glass_store",
                           face_mats={"top": None, "bottom": None, "east": None, "west": None})
                hx = 0.5 * (x_in0 + x_in1) + 0.16
                glz_mb.box(hx - 0.014, hx + 0.014, p_ctr + sgn_ext * 0.068, p_ctr + sgn_ext * 0.102, z0 + 0.92, z0 + 1.38, "chrome")
                glz_mb.box(x_in0 + 0.14, x_in1 - 0.14, p_ctr - sgn_ext * 0.085, p_ctr - sgn_ext * 0.055, z0 + 0.98, z0 + 1.04, "chrome")
            else:
                glz_mb.box(x_in0 + 0.012, x_in1 - 0.012, p_ctr - 0.008, p_ctr + 0.008, z0 + 0.140, zt - 0.052, "glass_store",
                           face_mats={"top": None, "bottom": None, "east": None, "west": None})
    else:
        glz_mb.box(p_ctr - 0.075, p_ctr + 0.075, a0 + 0.01, a1 - 0.01, z0, z0 + 0.12, "mullion_alum")
        glz_mb.box(p_ctr - 0.075, p_ctr + 0.075, a0 + 0.01, a1 - 0.01, z1 - 0.08, z1, "mullion_alum")
        glz_mb.box(p_ctr - 0.075, p_ctr + 0.075, a0 + 0.01, a0 + 0.08, z0 + 0.135, z1 - 0.095, "mullion_alum")
        glz_mb.box(p_ctr - 0.075, p_ctr + 0.075, a1 - 0.08, a1 - 0.01, z0 + 0.135, z1 - 0.095, "mullion_alum")
        zt = z0 + 2.68
        door_k = int(door_frac * n_bays) if has_door else -1
        for k in range(n_bays):
            ya = a0 + k * pitch
            yb = ya + pitch
            if k > 0:
                glz_mb.box(p_ctr - 0.068, p_ctr + 0.068, ya - 0.032, ya + 0.032, z0 + 0.135, z1 - 0.095, "mullion_alum")
            y_in0 = (a0 + 0.095) if k == 0 else (ya + 0.048)
            y_in1 = (a1 - 0.095) if k == n_bays - 1 else (yb - 0.048)
            glz_mb.box(p_ctr - 0.055, p_ctr + 0.055, y_in0, y_in1, zt - 0.035, zt + 0.035, "mullion_alum")
            glz_mb.box(p_ctr - 0.008, p_ctr + 0.008, y_in0 + 0.012, y_in1 - 0.012, zt + 0.050, z1 - 0.098, "glass_store",
                       face_mats={"top": None, "bottom": None, "north": None, "south": None})
            if k == door_k:
                glz_mb.box(p_ctr - 0.044, p_ctr + 0.044, y_in0 + 0.025, y_in1 - 0.025, z0 + 0.140, z0 + 0.36, "mullion_alum")
                glz_mb.box(p_ctr - 0.044, p_ctr + 0.044, y_in0 + 0.025, y_in0 + 0.105, z0 + 0.376, zt - 0.052, "mullion_alum")
                glz_mb.box(p_ctr - 0.044, p_ctr + 0.044, y_in1 - 0.105, y_in1 - 0.025, z0 + 0.376, zt - 0.052, "mullion_alum")
                glz_mb.box(p_ctr - 0.008, p_ctr + 0.008, y_in0 + 0.120, y_in1 - 0.120, z0 + 0.376, zt - 0.052, "glass_store",
                           face_mats={"top": None, "bottom": None, "north": None, "south": None})
                hy = 0.5 * (y_in0 + y_in1) + 0.16
                glz_mb.box(p_ctr + sgn_ext * 0.068, p_ctr + sgn_ext * 0.102, hy - 0.014, hy + 0.014, z0 + 0.92, z0 + 1.38, "chrome")
                glz_mb.box(p_ctr - sgn_ext * 0.085, p_ctr - sgn_ext * 0.055, y_in0 + 0.14, y_in1 - 0.14, z0 + 0.98, z0 + 1.04, "chrome")
            else:
                glz_mb.box(p_ctr - 0.008, p_ctr + 0.008, y_in0 + 0.012, y_in1 - 0.012, z0 + 0.140, zt - 0.052, "glass_store",
                           face_mats={"top": None, "bottom": None, "north": None, "south": None})


def add_residential_facade_bay(ext_mb, glz_mb, int_mb, axis, p_ext, p_in, a0, a1, ribbon_frac=0.36, seed=0):
    """
    Signature Shepley Bulfinch FUSE residential elevation bay (L2..L5, Z=5.75..20.05 m):
    - L2, L3, L4: Rich dark red-brown brick w/ full-height vertical WHITE/SILVER metal window ribbon
      + staggered wide 3-part modern windows & narrow vertical slit windows (1:1 to sv_01..sv_14!)
    - L5: Full light silver-gray metal panel attic story w/ crisp dark horizontal/vertical seam lines
      + dark bronze coping parapet!
    - Watertight warm-white interior drywall plaster lining (ZERO raw brick visible inside!).
    """
    sgn = 1 if p_ext > p_in else -1
    pa, pb = min(p_ext, p_in), max(p_ext, p_in)
    # Interior drywall plane strictly 16 mm inside p_in (ZERO SAT!)
    ia, ib = (p_in - 0.055, p_in - 0.016) if sgn > 0 else (p_in + 0.016, p_in + 0.055)
    # Trim interior plaster strictly clear of perpendicular corner walls (WT + 0.14 = 0.58 m) -> ZERO corner SAT!
    ai0, ai1 = a0 + WT + 0.14, a1 - WT - 0.14
    span = a1 - a0

    def wbox(mb, sa, sb, za, zb, mat, fm=None):
        if sb <= sa + 0.01 or zb <= za + 0.01:
            return
        if axis == "NS":
            mb.box(sa, sb, pa, pb, za, zb, mat, face_mats=fm)
        else:
            mb.box(pa, pb, sa, sb, za, zb, mat, face_mats=fm)

    def ibox(sa, sb, za, zb, mat="plaster"):
        sa, sb = max(sa, ai0), min(sb, ai1)
        if sb <= sa + 0.01 or zb <= za + 0.01:
            return
        if axis == "NS":
            int_mb.box(sa, sb, ia, ib, za, zb, mat)
        else:
            int_mb.box(ia, ib, sa, sb, za, zb, mat)

    # Full-height vertical white/silver ribbon band bounds (only if bay >= 10 m)
    has_ribbon = span >= 10.5
    rb_w = 2.45
    rb_c = a0 + ribbon_frac * span
    rb0 = max(a0 + 1.4, min(a1 - 1.4 - rb_w, rb_c - 0.5 * rb_w))
    rb1 = rb0 + rb_w

    # Process each residential floor: L2 (5.75..9.05), L3 (9.05..12.35), L4 (12.35..15.65), L5 (15.65..19.20)
    floors = [
        (0, Z_F2, Z_F3, "brick_red", 0.92, 2.52),
        (1, Z_F3, Z_F4, "brick_red", 0.92, 2.52),
        (2, Z_F4, Z_F5, "brick_red", 0.92, 2.52),
        (3, Z_F5, Z_ROOF, "panel_silver", 0.95, 2.58),
    ]
    for fi, zf0, zf1, wall_mat, sill_rel, head_rel in floors:
        zw0 = zf0 + sill_rel
        zw1 = zf0 + head_rel
        # Horizontal spandrel below window sill & above window head (split around vertical white ribbon on L2-L4!)
        for za_sp, zb_sp in [(zf0, zw0), (zw1, zf1)]:
            if has_ribbon and fi < 3:
                wbox(ext_mb, a0, rb0 - 0.018, za_sp, zb_sp, wall_mat)
                wbox(ext_mb, rb0 + 0.018, rb1 - 0.018, za_sp, zb_sp, "panel_white")
                wbox(ext_mb, rb1 + 0.018, a1, za_sp, zb_sp, wall_mat)
            else:
                wbox(ext_mb, a0, a1, za_sp, zb_sp, wall_mat)
            iz0 = max(za_sp + (0.018 if za_sp == zw1 else 0.0), zf0 + 0.03)
            iz1 = min(zb_sp - (0.018 if zb_sp == zw0 else 0.0), zf1 - 0.28)
            if iz1 > iz0 + 0.02:
                ibox(ai0, ai1, iz0, iz1, "plaster")

        # Continuous oak/walnut baseboard at floor line inside residential rooms
        if axis == "NS":
            ba, bb = (ia - 0.022, ia - 0.002) if sgn > 0 else (ib + 0.002, ib + 0.022)
            int_mb.box(ai0 + 0.02, ai1 - 0.02, ba, bb, zf0 + 0.026, zf0 + 0.14, "walnut", face_mats={"bottom": None})
        else:
            ba, bb = (ia - 0.022, ia - 0.002) if sgn > 0 else (ib + 0.002, ib + 0.022)
            int_mb.box(ba, bb, ai0 + 0.02, ai1 - 0.02, zf0 + 0.026, zf0 + 0.14, "walnut", face_mats={"bottom": None})

        # Compose authentic staggered FUSE window list (wide 3-part windows, narrow slit windows, + stacked ribbon window!)
        wins = []  # (wa, wb, is_wide, is_ribbon)
        if has_ribbon and fi < 3:
            wins.append((rb0 + 0.14, rb1 - 0.14, False, True))
        # Generate staggered bays left & right of ribbon (or across full bay on L5 / narrow bays)
        zones = [(a0 + 0.85, rb0 - 0.65), (rb1 + 0.65, a1 - 0.85)] if (has_ribbon and fi < 3) else [(a0 + 0.85, a1 - 0.85)]
        for zi, (za, zb) in enumerate(zones):
            zspan = zb - za
            if zspan < 1.2:
                continue
            if fi == 3:
                # L5 Silver attic: crisp modern paired & single dark-framed punched windows
                n_w = max(1, int(zspan / 3.4))
                st = zspan / n_w
                for k in range(n_w):
                    wc = za + (k + 0.5) * st
                    hw = 1.10 if ((k + seed) % 3 == 0 and st > 3.0) else 0.48
                    wins.append((max(za, wc - hw), min(zb, wc + hw), False, hw > 0.8))
            else:
                # L2-L4 Brick bays: alternating staggered wide 3-part picture window (~3.2m) + narrow slit (~0.78m)!
                cur = za + (0.45 if ((fi + seed + zi) % 2 == 1 and zspan > 5.0) else 0.0)
                toggle = (fi + seed + zi) % 2
                while cur + 0.85 <= zb:
                    if toggle % 2 == 0 and cur + 3.15 <= zb:
                        wins.append((cur, cur + 3.05, True, False))
                        cur += 4.35
                    else:
                        wins.append((cur, cur + 0.82, False, False))
                        cur += 2.35
                    toggle += 1
        wins.sort(key=lambda t: t[0])
        # Build brick/panel piers strictly between windows + punch real transparent glazing!
        cur = a0
        for wa, wb, is_w, is_r in wins:
            if wa <= cur + 0.08:
                continue
            # Fill solid exterior pier (keeping 18 mm gap at white ribbon seam -> ZERO SAT!)
            if has_ribbon and fi < 3 and cur < rb0 and wa > rb0:
                wbox(ext_mb, cur, rb0 - 0.018, zw0, zw1, wall_mat)
                wbox(ext_mb, rb0 + 0.018, wa, zw0, zw1, "panel_white")
            elif has_ribbon and fi < 3 and cur < rb1 and wa > rb1:
                wbox(ext_mb, cur, rb1 - 0.018, zw0, zw1, "panel_white")
                wbox(ext_mb, rb1 + 0.018, wa, zw0, zw1, wall_mat)
            elif has_ribbon and fi < 3 and cur >= rb0 - 0.018 and wa <= rb1 + 0.018:
                wbox(ext_mb, cur, wa, zw0, zw1, "panel_white")
            else:
                wbox(ext_mb, cur, wa, zw0, zw1, wall_mat)
            ibox(cur + (0.020 if cur > a0 else 0.0), wa - 0.020, zw0 + 0.020, zw1 - 0.020, "plaster")
            add_punched_window(glz_mb, int_mb, axis, p_ext, p_in, wa, wb, zw0, zw1, is_wide=is_w, is_ribbon=is_r)
            cur = wb
        if a1 > cur + 0.02:
            if has_ribbon and fi < 3 and cur < rb1 and a1 > rb1:
                wbox(ext_mb, cur, rb1 - 0.018, zw0, zw1, "panel_white")
                wbox(ext_mb, rb1 + 0.018, a1, zw0, zw1, wall_mat)
            else:
                wbox(ext_mb, cur, a1, zw0, zw1, wall_mat)
            ibox(cur + 0.020, a1, zw0 + 0.020, zw1 - 0.020, "plaster")

    # Crisp dark horizontal metal seam reveal lines on L5 silver attic + perimeter parapet coping (trimmed 12 mm at ends -> ZERO corner SAT!)
    wbox(ext_mb, a0, a1, Z_ROOF, Z_PARA - 0.10, "panel_silver")
    if axis == "NS":
        ext_mb.box(a0 + 0.012, a1 - 0.012, pa - 0.04, pb + 0.04, Z_PARA - 0.10, Z_PARA, "mullion_dark")
        ext_mb.box(a0 + 0.012, a1 - 0.012, p_ext + (0.010 if sgn > 0 else -0.045), p_ext + (0.045 if sgn > 0 else -0.010), Z_F5 - 0.04, Z_F5 + 0.04, "mullion_dark")
    else:
        ext_mb.box(pa - 0.04, pb + 0.04, a0 + 0.012, a1 - 0.012, Z_PARA - 0.10, Z_PARA, "mullion_dark")
        ext_mb.box(p_ext + (0.010 if sgn > 0 else -0.045), p_ext + (0.045 if sgn > 0 else -0.010), a0 + 0.012, a1 - 0.012, Z_F5 - 0.04, Z_F5 + 0.04, "mullion_dark")


def add_recessed_slot_bay(ext_mb, glz_mb, int_mb, axis, p_outer, p_slot, a0, a1, sgn_ext):
    """
    Signature FUSE recessed vertical dark-brown fiber-cement architectural slot (sv_02, sv_03, sv_06, sv_07, sv_11, sv_13!):
    - Deep dark-brown side return cheeks bridging p_outer -> p_slot on L2..L5
    - L1 white metal panel fascia header above recessed storefront/vestibule
    - L2..L4 dark-brown fiber-cement back wall w/ signature narrow horizontal ribbon corridor windows
    - L5 tan/beige metal inset band w/ horizontal transom window + dark coping!
    """
    p_in = p_slot - sgn_ext * WT
    pa, pb = min(p_slot, p_in), max(p_slot, p_in)
    # Side cheeks strictly INSIDE slot bounds (a0..a0+0.30 & a1-0.30..a1) so adjacent bay walls & copings NEVER SAT!
    ca, cb = (p_slot + 0.02, p_outer - WT - 0.02) if sgn_ext > 0 else (p_outer + WT + 0.02, p_slot - 0.02)
    ch_w = min(0.28, 0.22 * (a1 - a0))
    if cb > ca + 0.04:
        for side_a0, side_a1 in [(a0 + 0.015, a0 + ch_w), (a1 - ch_w, a1 - 0.015)]:
            if axis == "NS":
                ext_mb.box(side_a0, side_a1, ca, cb, Z_F2, Z_F5, "brick_red")
                ext_mb.box(side_a0, side_a1, ca, cb, Z_F5, Z_PARA - 0.12, "panel_silver")
                ext_mb.box(side_a0, side_a1, ca + 0.02, cb - 0.02, Z_PARA - 0.12, Z_PARA - 0.02, "mullion_dark")
            else:
                ext_mb.box(ca, cb, side_a0, side_a1, Z_F2, Z_F5, "brick_red")
                ext_mb.box(ca, cb, side_a0, side_a1, Z_F5, Z_PARA - 0.12, "panel_silver")
                ext_mb.box(ca + 0.02, cb - 0.02, side_a0, side_a1, Z_PARA - 0.12, Z_PARA - 0.02, "mullion_dark")
    # L1 White/Silver fascia header accent directly inside each vertical slot (strictly clear of L2 slab -> ZERO SAT!)
    if axis == "NS":
        ext_mb.box(a0 + 0.02, a1 - 0.02, pa, pb, 4.35, Z_F2 - 0.025, "panel_white")
    else:
        ext_mb.box(pa, pb, a0 + 0.02, a1 - 0.02, 4.35, Z_F2 - 0.025, "panel_white")

    # L2..L4 dark-brown fiber-cement wall + L5 tan metal band w/ horizontal slot windows!
    ia, ib = (p_in - 0.055, p_in - 0.016) if sgn_ext > 0 else (p_in + 0.016, p_in + 0.055)
    sa0, sa1 = a0 + ch_w + 0.015, a1 - ch_w - 0.015
    for fi, zf0, zf1, mat_k in [
        (0, Z_F2, Z_F3, "panel_slot"),
        (1, Z_F3, Z_F4, "panel_slot"),
        (2, Z_F4, Z_F5, "panel_slot"),
        (3, Z_F5, Z_ROOF, "panel_tan5f"),
    ]:
        zw0, zw1 = zf0 + 1.55, zf0 + 2.25
        for za, zb in [(zf0, zw0), (zw1, zf1)]:
            if axis == "NS":
                ext_mb.box(sa0, sa1, pa, pb, za, zb, mat_k)
                iz0, iz1 = max(za + (0.018 if za == zw1 else 0.0), zf0 + 0.03), min(zb - (0.018 if zb == zw0 else 0.0), zf1 - 0.28)
                if iz1 > iz0 + 0.02:
                    int_mb.box(sa0 + 0.06, sa1 - 0.06, ia, ib, iz0, iz1, "plaster")
            else:
                ext_mb.box(pa, pb, sa0, sa1, za, zb, mat_k)
                iz0, iz1 = max(za + (0.018 if za == zw1 else 0.0), zf0 + 0.03), min(zb - (0.018 if zb == zw0 else 0.0), zf1 - 0.28)
                if iz1 > iz0 + 0.02:
                    int_mb.box(ia, ib, sa0 + 0.06, sa1 - 0.06, iz0, iz1, "plaster")
        wa, wb = sa0 + 0.14, sa1 - 0.14
        if wb > wa + 0.35:
            for s0, s1 in [(sa0, wa), (wb, sa1)]:
                if axis == "NS":
                    ext_mb.box(s0, s1, pa, pb, zw0, zw1, mat_k)
                else:
                    ext_mb.box(pa, pb, s0, s1, zw0, zw1, mat_k)
            add_punched_window(glz_mb, int_mb, axis, p_slot, p_in, wa, wb, zw0, zw1, is_wide=False, is_ribbon=False)
        else:
            if axis == "NS":
                ext_mb.box(sa0, sa1, pa, pb, zw0, zw1, mat_k)
            else:
                ext_mb.box(pa, pb, sa0, sa1, zw0, zw1, mat_k)

    # Top parapet inside slot
    if axis == "NS":
        ext_mb.box(sa0, sa1, pa, pb, Z_ROOF, Z_PARA - 0.60, "panel_tan5f")
        ext_mb.box(sa0, sa1, pa - 0.04, pb + 0.04, Z_PARA - 0.60, Z_PARA - 0.50, "mullion_dark")
    else:
        ext_mb.box(pa, pb, sa0, sa1, Z_ROOF, Z_PARA - 0.60, "panel_tan5f")
        ext_mb.box(pa - 0.04, pb + 0.04, sa0, sa1, Z_PARA - 0.60, Z_PARA - 0.50, "mullion_dark")


def add_organic_shrub(site_mb, cu, cv, z0, r=0.55, h=0.68):
    """Multi-lobe organic rounded dark-forest boxwood shrub (coprime segs & staggered Z -> ZERO SAT!)."""
    lobes = [
        (0.0, 0.0, r * 0.72, h * 0.90, 0.000, 9),
        (r * 0.38, r * 0.22, r * 0.54, h * 0.76, 0.015, 11),
        (-r * 0.36, r * 0.24, r * 0.52, h * 0.68, 0.030, 13),
        (r * 0.24, -r * 0.36, r * 0.50, h * 0.72, 0.045, 7),
        (-r * 0.30, -r * 0.28, r * 0.48, h * 0.62, 0.060, 15),
    ]
    for du, dv, lr, lh, dz, sg in lobes:
        za = z0 + dz
        site_mb.cylinder(cu + du, cv + dv, za, za + lh * 0.34, lr * 0.82, "shrub_dark", sg, cap_bot=False, cap_top=False)
        site_mb.cylinder(cu + du, cv + dv, za + lh * 0.34, za + lh * 0.74, lr, "shrub_dark", sg, cap_bot=False, cap_top=False)
        site_mb.cylinder(cu + du, cv + dv, za + lh * 0.74, za + lh, lr * 0.66, "shrub_dark", sg, cap_bot=False, cap_top=True)


# ============================================================================
# 6. ARTICULATED INTERIOR FURNITURE & FIXTURE HELPERS
# ============================================================================
def add_ergo_chair(mb, cu, cv, z_fl, deg=0.0, fab="fabric_char"):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(lx, ly): return (cu + lx*ca - ly*sa, cv + lx*sa + ly*ca)
    mb.cylinder(cu, cv, z_fl + 0.05, z_fl + 0.44, 0.024, "chrome", 8)
    for k in range(5):
        la = a + k * 2.0 * math.pi / 5.0
        x1, y1 = cu + 0.24 * math.cos(la), cv + 0.24 * math.sin(la)
        mb.cylinder(x1, y1, z_fl + 0.008, z_fl + 0.055, 0.020, "mullion_dark", 6)
    mb.box(cu - 0.22, cu + 0.22, cv - 0.22, cv + 0.22, z_fl + 0.44, z_fl + 0.495, fab)
    # Backrest oriented behind facing vector (+X when deg=0 -> back at -X)
    bx, by = pt(-0.20, 0.0)
    if abs(ca) > 0.5:
        mb.box(bx - 0.035, bx + 0.035, by - 0.21, by + 0.21, z_fl + 0.52, z_fl + 0.90, fab)
    else:
        mb.box(bx - 0.21, bx + 0.21, by - 0.035, by + 0.035, z_fl + 0.52, z_fl + 0.90, fab)

def add_sofa(mb, cu, cv, z_fl, length=2.20, depth=0.88, facing="+V", fab="leather_cog"):
    """Grounded plush 3-cushion sofa w/ strictly offset cushions, backrest & arms (ZERO SAT!)."""
    hl, hd = 0.5 * length, 0.5 * depth
    if facing in ("+V", "-V"):
        sgn = 1 if facing == "+V" else -1
        for lx in (cu - hl + 0.12, cu + hl - 0.12):
            for ly in (cv - hd + 0.12, cv + hd - 0.12):
                mb.cylinder(lx, ly, z_fl + 0.01, z_fl + 0.14, 0.028, "walnut", 8)
        mb.box(cu - hl, cu + hl, cv - hd, cv + hd, z_fl + 0.14, z_fl + 0.34, fab)
        cw = (length - 0.38) / 3.0
        for k in range(3):
            xa = cu - hl + 0.19 + k * cw + 0.015
            mb.box(xa, xa + cw - 0.03, cv - hd + (0.24 if sgn > 0 else 0.04), cv + hd - (0.04 if sgn > 0 else 0.24), z_fl + 0.352, z_fl + 0.48, fab)
        ba, bb = (cv - hd + 0.015, cv - hd + 0.21) if sgn > 0 else (cv + hd - 0.21, cv + hd - 0.015)
        mb.box(cu - hl + 0.015, cu + hl - 0.015, ba, bb, z_fl + 0.352, z_fl + 0.84, fab)
        ya_arm = cv - hd + (0.225 if sgn > 0 else 0.015)
        yb_arm = cv + hd - (0.015 if sgn > 0 else 0.225)
        mb.box(cu - hl + 0.015, cu - hl + 0.16, ya_arm, yb_arm, z_fl + 0.352, z_fl + 0.64, fab)
        mb.box(cu + hl - 0.16, cu + hl - 0.015, ya_arm, yb_arm, z_fl + 0.352, z_fl + 0.64, fab)
    else:
        sgn = 1 if facing == "+U" else -1
        for lx in (cu - hd + 0.12, cu + hd - 0.12):
            for ly in (cv - hl + 0.12, cv + hl - 0.12):
                mb.cylinder(lx, ly, z_fl + 0.01, z_fl + 0.14, 0.028, "walnut", 8)
        mb.box(cu - hd, cu + hd, cv - hl, cv + hl, z_fl + 0.14, z_fl + 0.34, fab)
        cw = (length - 0.38) / 3.0
        for k in range(3):
            ya = cv - hl + 0.19 + k * cw + 0.015
            mb.box(cu - hd + (0.24 if sgn > 0 else 0.04), cu + hd - (0.04 if sgn > 0 else 0.24), ya, ya + cw - 0.03, z_fl + 0.352, z_fl + 0.48, fab)
        ba, bb = (cu - hd + 0.015, cu - hd + 0.21) if sgn > 0 else (cu + hd - 0.21, cu + hd - 0.015)
        mb.box(ba, bb, cv - hl + 0.015, cv + hl - 0.015, z_fl + 0.352, z_fl + 0.84, fab)
        xa_arm = cu - hd + (0.225 if sgn > 0 else 0.015)
        xb_arm = cu + hd - (0.015 if sgn > 0 else 0.225)
        mb.box(xa_arm, xb_arm, cv - hl + 0.015, cv - hl + 0.16, z_fl + 0.352, z_fl + 0.64, fab)
        mb.box(xa_arm, xb_arm, cv + hl - 0.16, cv + hl - 0.015, z_fl + 0.352, z_fl + 0.64, fab)

def add_table(mb, cu, cv, z_fl, lu=2.0, lv=1.0, h=0.76, top_mat="walnut", leg_mat="mullion_dark"):
    hu, hv = 0.5 * lu, 0.5 * lv
    mb.box(cu - hu, cu + hu, cv - hv, cv + hv, z_fl + h - 0.05, z_fl + h, top_mat)
    for lx in (cu - hu + 0.10, cu + hu - 0.10):
        for ly in (cv - hv + 0.10, cv + hv - 0.10):
            mb.box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_fl + 0.015, z_fl + h - 0.052, leg_mat, face_mats={"bottom": None})

def add_bed(mb, cu, cv, z_fl, axis="V", blanket="fabric_teal"):
    """Grounded student queen bed w/ wooden frame, mattress, pillows & folded blanket."""
    if axis == "V":
        # Headboard at +V, length 2.08m along V, width 1.52m along U
        for lx in (cu - 0.72, cu + 0.72):
            for ly in (cv - 0.98, cv + 0.98):
                mb.box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_fl + 0.015, z_fl + 0.26, "walnut", face_mats={"bottom": None})
        mb.box(cu - 0.78, cu + 0.78, cv - 1.04, cv + 1.04, z_fl + 0.26, z_fl + 0.40, "walnut")
        mb.box(cu - 0.74, cu + 0.74, cv - 1.00, cv + 0.96, z_fl + 0.405, z_fl + 0.62, "porcelain")
        mb.box(cu - 0.75, cu + 0.75, cv - 1.01, cv + 0.30, z_fl + 0.42, z_fl + 0.65, blanket)
        mb.box(cu - 0.62, cu - 0.06, cv + 0.52, cv + 0.90, z_fl + 0.625, z_fl + 0.76, "porcelain")
        mb.box(cu + 0.06, cu + 0.62, cv + 0.52, cv + 0.90, z_fl + 0.625, z_fl + 0.76, "porcelain")
        mb.box(cu - 0.80, cu + 0.80, cv + 0.98, cv + 1.06, z_fl + 0.405, z_fl + 1.18, "walnut")
    else:
        for lx in (cu - 0.98, cu + 0.98):
            for ly in (cv - 0.72, cv + 0.72):
                mb.box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_fl + 0.015, z_fl + 0.26, "walnut", face_mats={"bottom": None})
        mb.box(cu - 1.04, cu + 1.04, cv - 0.78, cv + 0.78, z_fl + 0.26, z_fl + 0.40, "walnut")
        mb.box(cu - 0.96, cu + 1.00, cv - 0.74, cv + 0.74, z_fl + 0.405, z_fl + 0.62, "porcelain")
        mb.box(cu - 0.30, cu + 1.01, cv - 0.75, cv + 0.75, z_fl + 0.42, z_fl + 0.65, blanket)
        mb.box(cu - 0.90, cu - 0.52, cv - 0.62, cv - 0.06, z_fl + 0.625, z_fl + 0.76, "porcelain")
        mb.box(cu - 0.90, cu - 0.52, cv + 0.06, cv + 0.62, z_fl + 0.625, z_fl + 0.76, "porcelain")
        mb.box(cu - 1.06, cu - 0.98, cv - 0.80, cv + 0.80, z_fl + 0.405, z_fl + 1.18, "walnut")

def add_treadmill(mb, cu, cv, z_fl, facing="+U"):
    """Articulated commercial treadmill w/ running belt, dual side rails & LCD console (ZERO SAT!)."""
    sgn = 1 if facing == "+U" else -1
    mb.box(cu - 0.98, cu + 0.98, cv - 0.42, cv + 0.42, z_fl + 0.02, z_fl + 0.16, "mullion_dark", face_mats={"bottom": None})
    fx = cu + sgn * 0.82
    bx0, bx1 = (cu - 0.86, fx - 0.165) if sgn > 0 else (fx + 0.165, cu + 0.86)
    mb.box(bx0, bx1, cv - 0.31, cv + 0.31, z_fl + 0.172, z_fl + 0.20, "gym_rubber")
    mb.box(fx - 0.14, fx + 0.14, cv - 0.40, cv + 0.40, z_fl + 0.172, z_fl + 0.38, "accent_slate")
    for sy in (-0.36, 0.36):
        mb.box(fx - 0.035, fx + 0.035, cv + sy - 0.03, cv + sy + 0.03, z_fl + 0.39, z_fl + 1.15, "stainless")
        hx0, hx1 = (fx - 0.65, fx - 0.04) if sgn > 0 else (fx + 0.04, fx + 0.65)
        mb.box(hx0, hx1, cv + sy - 0.022, cv + sy + 0.022, z_fl + 0.96, z_fl + 1.00, "mullion_dark")
    mb.box(fx - 0.12, fx + 0.12, cv - 0.38, cv + 0.38, z_fl + 1.16, z_fl + 1.38, "mullion_dark")
    sx0, sx1 = (fx - 0.142, fx - 0.130) if sgn > 0 else (fx + 0.130, fx + 0.142)
    mb.box(sx0, sx1, cv - 0.24, cv + 0.24, z_fl + 1.20, z_fl + 1.35, "screen_tv")

def add_spin_bike(mb, cu, cv, z_fl):
    """Articulated commercial stationary bike w/ flywheel, angled frame, saddle & handlebars (ZERO SAT!)."""
    mb.box(cu - 0.56, cu + 0.56, cv - 0.26, cv + 0.26, z_fl + 0.018, z_fl + 0.06, "mullion_dark", face_mats={"bottom": None})
    mb.cylinder(cu + 0.34, cv, z_fl + 0.36, z_fl + 0.42, 0.24, "stainless", 14)
    mb.box(cu + 0.12, cu + 0.56, cv - 0.044, cv + 0.044, z_fl + 0.12, z_fl + 0.58, "stainless")
    mb.box(cu - 0.38, cu + 0.10, cv - 0.028, cv + 0.028, z_fl + 0.30, z_fl + 0.42, "orange_accent")
    mb.box(cu - 0.34, cu - 0.28, cv - 0.022, cv + 0.022, z_fl + 0.43, z_fl + 0.87, "chrome")
    mb.box(cu - 0.44, cu - 0.18, cv - 0.10, cv + 0.10, z_fl + 0.88, z_fl + 0.95, "fabric_char")
    mb.box(cu + 0.30, cu + 0.36, cv - 0.022, cv + 0.022, z_fl + 0.59, z_fl + 1.03, "chrome")
    mb.box(cu + 0.26, cu + 0.38, cv - 0.28, cv + 0.28, z_fl + 1.04, z_fl + 1.08, "mullion_dark")

def add_recessed_vanity(mb, u0, u1, v0, v1, z_fl, n_sinks=1, wall_side="+V"):
    """Carved quartz bathroom vanity w/ true 3D hollow recessed porcelain basin(s), gooseneck faucet & glossy mirror!"""
    # Base walnut cabinet w/ toe-kick
    mb.box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z_fl + 0.02, z_fl + 0.12, "mullion_dark", face_mats={"bottom": None})
    mb.box(u0, u1, v0, v1, z_fl + 0.12, z_fl + 0.82, "walnut")
    # Carved quartz top around hollow sink basin(s)
    span = u1 - u0
    pitch = span / n_sinks
    cur = u0
    for k in range(n_sinks):
        sc = u0 + (k + 0.5) * pitch
        sa, sb = sc - 0.26, sc + 0.26
        sva, svb = v0 + 0.11, v1 - 0.12
        mb.box(cur, sa, v0 - 0.02, v1, z_fl + 0.825, z_fl + 0.87, "quartz_white")
        mb.box(sa, sb, v0 - 0.02, sva, z_fl + 0.825, z_fl + 0.87, "quartz_white")
        mb.box(sa, sb, svb, v1, z_fl + 0.825, z_fl + 0.87, "quartz_white")
        # True 3D recessed hollow porcelain bowl
        mb.box(sa + 0.01, sb - 0.01, sva + 0.01, svb - 0.01, z_fl + 0.72, z_fl + 0.74, "porcelain")
        mb.box(sa + 0.01, sa + 0.03, sva + 0.01, svb - 0.01, z_fl + 0.74, z_fl + 0.865, "porcelain")
        mb.box(sb - 0.03, sb - 0.01, sva + 0.01, svb - 0.01, z_fl + 0.74, z_fl + 0.865, "porcelain")
        mb.box(sa + 0.03, sb - 0.03, sva + 0.01, sva + 0.03, z_fl + 0.74, z_fl + 0.865, "porcelain")
        mb.box(sa + 0.03, sb - 0.03, svb - 0.03, svb - 0.01, z_fl + 0.74, z_fl + 0.865, "porcelain")
        # Chrome faucet + spout
        fy = (v1 - 0.06) if wall_side == "+V" else (v0 + 0.06)
        mb.cylinder(sc, fy, z_fl + 0.87, z_fl + 1.04, 0.016, "chrome", 8)
        sp0, sp1 = (fy - 0.13, fy) if wall_side == "+V" else (fy, fy + 0.13)
        mb.box(sc - 0.014, sc + 0.014, sp0, sp1, z_fl + 1.02, z_fl + 1.05, "chrome")
        cur = sb
    if u1 > cur + 0.01:
        mb.box(cur, u1, v0 - 0.02, v1, z_fl + 0.825, z_fl + 0.87, "quartz_white")
    # Wide glossy wall mirror + linear vanity light bar
    my0, my1 = (v1 - 0.035, v1 - 0.012) if wall_side == "+V" else (v0 + 0.012, v0 + 0.035)
    mb.box(u0 + 0.08, u1 - 0.08, my0, my1, z_fl + 1.12, z_fl + 2.08, "mullion_dark")
    m_face0, m_face1 = (my0 - 0.012, my0 - 0.002) if wall_side == "+V" else (my1 + 0.002, my1 + 0.012)
    mb.box(u0 + 0.12, u1 - 0.12, m_face0, m_face1, z_fl + 1.16, z_fl + 2.04, "mirror")
    mb.box(u0 + 0.30, u1 - 0.30, my0 - 0.06 if wall_side == "+V" else my1, my0 if wall_side == "+V" else my1 + 0.06, z_fl + 2.14, z_fl + 2.22, "led_warm")

def add_switchback_stair(mb, u0, u1, v0, v1, z_levels):
    """Code-compliant concrete switchback stairwell w/ smooth sloped soffits, balustrades & top guardrails (B2..L5)."""
    um = 0.5 * (u0 + u1)
    v_f0, v_f1 = v0 + 1.25, v1 - 1.25
    for li in range(len(z_levels) - 1):
        za, zb = z_levels[li], z_levels[li + 1]
        zm = 0.5 * (za + zb)
        n_st = 9
        dv = (v_f1 - v_f0) / n_st
        dz1 = (zm - za) / n_st
        mb.ramp_v(u0 + 0.065, um - 0.075, v_f0 + 0.02, v_f1 - 0.02, za - 0.24, za - 0.03, zm - 0.24, zm - 0.03, "plaster")
        for s in range(n_st):
            vs0 = v_f0 + s * dv
            zs = za + (s + 1) * dz1
            mb.box(u0 + 0.03, um - 0.05, vs0, vs0 + dv - 0.012, zs - dz1 + 0.02, zs, "concrete")
        mb.box(u0 + 0.03, u1 - 0.03, v_f1 + 0.015, v1 - 0.03, zm - 0.18, zm, "concrete", face_mats={"bottom": "plaster"})
        dz2 = (zb - 0.028 - zm) / n_st
        mb.ramp_v(um + 0.075, u1 - 0.065, v_f1 - 0.02, v_f0 + 0.02, zm - 0.24, zm - 0.03, zb - 0.25, zb - 0.045, "plaster")
        for s in range(n_st):
            vs1 = v_f1 - s * dv
            zs = zm + (s + 1) * dz2
            mb.box(um + 0.05, u1 - 0.03, vs1 - dv + 0.012, vs1, zs - dz2 + 0.02, zs, "concrete")
        # Inner steel stair handrails & balusters (cleanly separated from concrete steps -> ZERO SAT!)
        mb.ramp_v(um - 0.042, um - 0.012, v_f0, v_f1, za + 0.92, za + 0.97, zm + 0.92, zm + 0.97, "mullion_dark")
        mb.ramp_v(um + 0.012, um + 0.042, v_f1, v_f0, zm + 0.92, zm + 0.97, zb + 0.92, zb + 0.97, "mullion_dark")
        for kp in range(6):
            fp = kp / 5.0
            vp = v_f0 + fp * (v_f1 - v_f0)
            mb.box(um - 0.038, um - 0.016, vp - 0.012, vp + 0.012, za + fp * (zm - za) + 0.02, za + fp * (zm - za) + 0.91, "mullion_dark")
            mb.box(um + 0.016, um + 0.038, vp - 0.012, vp + 0.012, zb - fp * (zb - zm) + 0.02, zb - fp * (zb - zm) + 0.91, "mullion_dark")
    # Top-level safety landing guardrail
    zt = z_levels[-1]
    mb.box(u0 + 0.04, um - 0.02, v_f0 - 0.03, v_f0 + 0.03, zt + 0.98, zt + 1.04, "mullion_dark")
    for ku in range(5):
        ux = u0 + 0.10 + ku * ((um - u0 - 0.20) / 4.0)
        mb.box(ux - 0.014, ux + 0.014, v_f0 - 0.014, v_f0 + 0.014, zt + 0.01, zt + 0.98, "mullion_dark")


# ============================================================================
# 7. COMPLETE EXTERIOR SHELL BUILDER (1:1 TO OSM, ESRI, 3DEP LIDAR & SV_01..14)
# ============================================================================
def build_exterior(ext_mb, roof_mb, glz_mb, int_mb, site_mb):
    # --- A. ICONIC SW PROJECTING 5-STORY SILVER-WHITE FUSE CORNER TOWER (sv_01 & official_01!) ---
    # Occupies U in [TW_U0, TW_U1] = [-40.45, -34.10], V in [TW_V0, TW_V1] = [-40.60, -32.70]
    # Ground floor (0.00..5.75): Recessed glazed corner retail storefront w/ double doors on West & South!
    tw_in_u = TW_U0 + 1.15
    tw_in_v = TW_V0 + 1.15
    # Corner cylindrical structural steel/silver column at SW corner
    ext_mb.cylinder(TW_U0 + 0.35, TW_V0 + 0.35, 0.00, 4.45, 0.22, "panel_silver", 16, cap_bot=False)
    # Recessed 1F corner storefronts (West & South)
    add_storefront_bay(glz_mb, "EW", tw_in_u, tw_in_v + 0.10, TW_V1 - 0.15, 0.02, 4.35, sgn_ext=-1, has_door=True, door_frac=0.45)
    add_storefront_bay(glz_mb, "NS", tw_in_v, tw_in_u + 0.10, TW_U1 - 0.15, 0.02, 4.35, sgn_ext=-1, has_door=True, door_frac=0.45)
    # Overhanging silver soffit & base band (4.35..Z_F2-0.28, cleanly below L2 slab -> ZERO SAT!)
    ext_mb.box(TW_U0, TW_U1, TW_V0, TW_V1, 4.35, Z_F2 - 0.28, "panel_silver", face_mats={"bottom": "plaster_ceil"})
    # Upper 4 stories (L2..L5, Z=5.75..19.20) + Tall Sign Crown (19.20..21.10) in crisp Silver-White Alucobond!
    for fi, zf0, zf1 in [(0, Z_F2, Z_F3), (1, Z_F3, Z_F4), (2, Z_F4, Z_F5), (3, Z_F5, Z_ROOF)]:
        zw0, zw1 = zf0 + 0.72, zf0 + 2.68
        for za, zb in [(zf0, zw0), (zw1, zf1)]:
            ext_mb.box(TW_U0, TW_U0 + WT, TW_V0, TW_V1, za, zb, "panel_silver")
            ext_mb.box(TW_U0 + WT + 0.015, TW_U1, TW_V0, TW_V0 + WT, za, zb, "panel_silver")
            iz0, iz1 = max(za + (0.018 if za == zw1 else 0.0), zf0 + 0.03), min(zb - (0.018 if zb == zw0 else 0.0), zf1 - 0.28)
            if iz1 > iz0 + 0.02:
                int_mb.box(TW_U0 + WT + 0.016, TW_U0 + WT + 0.055, TW_V0 + WT + 0.14, TW_V1 - WT - 0.14, iz0, iz1, "plaster")
                int_mb.box(TW_U0 + WT + 0.14, TW_U1 - WT - 0.14, TW_V0 + WT + 0.016, TW_V0 + WT + 0.055, iz0, iz1, "plaster")
        # Wraparound SW corner glazing (disjoint corner pier TW_U0..+WT x TW_V0..+WT -> ZERO SAT!)
        ext_mb.box(TW_U0, TW_U0 + WT, TW_V0, TW_V0 + WT, zw0, zw1, "panel_silver")
        ext_mb.box(TW_U0, TW_U0 + WT, TW_V0 + WT + 0.015, TW_V0 + 0.62, zw0, zw1, "panel_silver")
        ext_mb.box(TW_U0 + WT + 0.015, TW_U0 + 0.62, TW_V0, TW_V0 + WT, zw0, zw1, "panel_silver")
        add_punched_window(glz_mb, int_mb, "EW", TW_U0, TW_U0 + WT, TW_V0 + 0.62, TW_V0 + 3.45, zw0, zw1, is_ribbon=True)
        add_punched_window(glz_mb, int_mb, "NS", TW_V0, TW_V0 + WT, TW_U0 + 0.62, TW_U0 + 3.25, zw0, zw1, is_ribbon=True)
        ext_mb.box(TW_U0, TW_U0 + WT, TW_V0 + 3.45, TW_V0 + 4.95, zw0, zw1, "panel_silver")
        add_punched_window(glz_mb, int_mb, "EW", TW_U0, TW_U0 + WT, TW_V0 + 4.95, TW_V0 + 5.90, zw0, zw1)
        ext_mb.box(TW_U0, TW_U0 + WT, TW_V0 + 5.90, TW_V1, zw0, zw1, "panel_silver")
        ext_mb.box(TW_U0 + 3.25, TW_U0 + 4.55, TW_V0, TW_V0 + WT, zw0, zw1, "panel_silver")
        add_punched_window(glz_mb, int_mb, "NS", TW_V0, TW_V0 + WT, TW_U0 + 4.55, TW_U0 + 5.45, zw0, zw1)
        ext_mb.box(TW_U0 + 5.45, TW_U1, TW_V0, TW_V0 + WT, zw0, zw1, "panel_silver")
        int_mb.box(TW_U0 + WT + 0.016, TW_U0 + WT + 0.055, TW_V0 + 3.47, TW_V0 + 4.93, zw0 + 0.02, zw1 - 0.02, "plaster")
        int_mb.box(TW_U0 + WT + 0.016, TW_U0 + WT + 0.055, TW_V0 + 5.92, TW_V1 - WT - 0.14, zw0 + 0.02, zw1 - 0.02, "plaster")
        int_mb.box(TW_U0 + 3.27, TW_U0 + 4.53, TW_V0 + WT + 0.016, TW_V0 + WT + 0.055, zw0 + 0.02, zw1 - 0.02, "plaster")
        int_mb.box(TW_U0 + 5.47, TW_U1 - WT - 0.14, TW_V0 + WT + 0.016, TW_V0 + WT + 0.055, zw0 + 0.02, zw1 - 0.02, "plaster")
    # Tower North & East return walls ONLY along exposed exterior slot returns (L2..L5) + full crown perimeter above roof (Z_ROOF..Z_TOWER)!
    ext_mb.box(TW_U0 + WT + 0.015, -38.45, TW_V1 - WT, TW_V1 - 0.015, Z_F2, Z_ROOF, "panel_silver")
    ext_mb.box(TW_U1 - WT, TW_U1 - 0.015, TW_V0 + WT + 0.015, -38.35, Z_F2, Z_ROOF, "panel_silver")
    ext_mb.box(TW_U0 + WT + 0.015, TW_U1 - WT - 0.015, TW_V1 - WT, TW_V1 - 0.015, Z_ROOF + 0.015, Z_TOWER - 0.13, "panel_silver")
    ext_mb.box(TW_U1 - WT, TW_U1 - 0.015, TW_V0 + WT + 0.015, TW_V1 - 0.015, Z_ROOF + 0.015, Z_TOWER - 0.13, "panel_silver")
    # Tower Upper Sign Crown (19.20..21.10) + Dark Coping + TWIN Iconic Orange-Cube & FUSE Signs!
    ext_mb.box(TW_U0, TW_U0 + WT, TW_V0, TW_V1, Z_ROOF + 0.015, Z_TOWER - 0.13, "panel_silver")
    ext_mb.box(TW_U0 + WT + 0.015, TW_U1, TW_V0, TW_V0 + WT, Z_ROOF + 0.015, Z_TOWER - 0.13, "panel_silver")
    ext_mb.box(TW_U0 - 0.04, TW_U1 + 0.04, TW_V0 - 0.04, TW_V1 + 0.04, Z_TOWER - 0.12, Z_TOWER, "mullion_dark")
    roof_mb.box(TW_U0 + WT + 0.025, TW_U1 - WT - 0.025, TW_V0 + WT + 0.025, TW_V1 - WT - 0.025, Z_ROOF - 0.25, Z_ROOF - 0.015, "roof_tpo", face_mats={"bottom": "plaster_ceil"})
    # Twin Packed Crown Signs strictly 18 mm proud of silver tower face (ZERO SAT!)
    # West Face (-U facing Northwestern Ave):
    ext_mb.quad((TW_U0 - 0.018, TW_V1 - 0.55, 19.35), (TW_U0 - 0.018, TW_V0 + 0.55, 19.35),
                (TW_U0 - 0.018, TW_V0 + 0.55, 20.88), (TW_U0 - 0.018, TW_V1 - 0.55, 20.88), "sign_fuse_tower", uv=True)
    # South Face (-V facing Evergreen St & Mackey Arena!):
    ext_mb.quad((TW_U0 + 0.45, TW_V0 - 0.018, 19.35), (TW_U1 - 0.45, TW_V0 - 0.018, 19.35),
                (TW_U1 - 0.45, TW_V0 - 0.018, 20.88), (TW_U0 + 0.45, TW_V0 - 0.018, 20.88), "sign_fuse_tower", uv=True)

    # --- B. FOUR PERIMETER RESIDENTIAL ELEVATIONS (L2..L5, Z=5.75..20.05) + ALL 13 OSM RECESSED SLOTS! ---
    # 1. NORTH FACADE (V1 = +40.88, Dodge St)
    n_bays = [(U0, -26.86, 0.30, 1), (-24.26, -2.74, 0.35, 2), (-0.54, 17.50, 0.42, 3), (20.46, U1, 0.48, 4)]
    for a0, a1, rf, sd in n_bays:
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "NS", V1, V1 - WT, a0, a1, ribbon_frac=rf, seed=sd)
    for s0, s1, ps in NORTH_SLOTS:
        add_recessed_slot_bay(ext_mb, glz_mb, int_mb, "NS", V1, ps, s0, s1, sgn_ext=+1)

    # 2. EAST FACADE (U1 = +40.88, Allen St — trimmed WT+0.05 at V0/V1 corners -> ZERO coping/wall SAT!)
    e_bays = [(14.62, V1 - WT - 0.05, 0.44, 5), (-20.21, 11.36, 0.38, 6), (V0 + WT + 0.05, -23.75, 0.45, 7)]
    for a0, a1, rf, sd in e_bays:
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "EW", U1, U1 - WT, a0, a1, ribbon_frac=rf, seed=sd)
    for s0, s1, ps in EAST_SLOTS:
        add_recessed_slot_bay(ext_mb, glz_mb, int_mb, "EW", U1, ps, s0, s1, sgn_ext=+1)

    # 3. SOUTH FACADE (V0 = -40.82, Evergreen St, East of SW Tower!)
    s_bays = [(28.10, U1, 0.40, 8), (-0.64, 24.70, 0.56, 9), (-16.94, -3.45, 0.42, 10), (-32.89, -19.27, 0.45, 11)]
    for a0, a1, rf, sd in s_bays:
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "NS", V0, V0 + WT, a0, a1, ribbon_frac=rf, seed=sd)
    for s0, s1, ps in SOUTH_SLOTS:
        add_recessed_slot_bay(ext_mb, glz_mb, int_mb, "NS", V0, ps, s0, s1, sgn_ext=-1)

    # 4. WEST FACADE (U0 = -40.75, Northwestern Ave, North of SW Tower — trimmed WT+0.05 at V1 corner -> ZERO coping SAT!)
    w_bays = [(-31.24, -18.09, 0.35, 12), (-15.04, -5.45, 0.48, 13), (-2.37, 17.17, 0.36, 14), (19.83, V1 - WT - 0.05, 0.32, 15)]
    for a0, a1, rf, sd in w_bays:
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "EW", U0, U0 + WT, a0, a1, ribbon_frac=rf, seed=sd)
    for s0, s1, ps in WEST_SLOTS:
        add_recessed_slot_bay(ext_mb, glz_mb, int_mb, "EW", U0, ps, s0, s1, sgn_ext=-1)

    # --- C. GROUND-FLOOR COMMERCIAL RETAIL, LEASING & GARAGE PODIUM (Z=0.00..5.75, 1:1 TO SV_01..SV_14!) ---
    # 1. WEST PODIUM (Northwestern Ave): NW CVS Pharmacy Recessed Corner Colonnade + University Book Store + Retail!
    # Continuous weathered charcoal zinc fascia band (trimmed at V1 - WT - 0.02 to avoid NW corner SAT!)
    for ya, yb in [(-31.24, -18.09), (-15.04, -5.45), (-2.37, 17.17), (19.83, V1 - WT - 0.02)]:
        ext_mb.box(U0 - 0.02, U0 + WT, ya, yb, 4.35, Z_F2 - 0.015, "zinc_fascia")
    # NW Corner Recessed CVS Colonnade (U0+WT+0.02..U0+3.60, V=35.40..V1-WT-0.02) strictly clear of outer fascia & L2 slab!
    ext_mb.cylinder(U0 + 0.65, V1 - 0.65, 0.00, 4.33, 0.32, "cmu_tan", 16, cap_bot=False)
    ext_mb.box(U0 + WT + 0.02, U0 + 3.60, 35.40, V1 - WT - 0.02, 4.37, Z_F2 - 0.28, "concrete", face_mats={"bottom": "plaster_ceil"})
    add_storefront_bay(glz_mb, "EW", U0 + 3.45, 35.45, V1 - 3.45, 0.02, 4.34, sgn_ext=-1, has_door=True, door_frac=0.5)
    add_storefront_bay(glz_mb, "NS", V1 - 3.45, U0 + 3.55, -31.50, 0.02, 4.34, sgn_ext=+1, has_door=True, door_frac=0.5)
    # West Retail Storefronts & Warm Tan Roman-Brick Piers (South -> North along Northwestern Ave)
    w_piers = [-31.24, -18.09, -15.04, -5.45, -2.37, 17.17, 19.83, 35.40]
    for yp in w_piers:
        ext_mb.box(U0, U0 + WT, yp - 0.42, yp + 0.42, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    for ya, yb, hd, df in [
        (-30.80, -18.52, False, 0.5), (-17.65, -15.48, False, 0.5),
        (-14.60, -5.88, True, 0.5),   (-5.00, -2.80, False, 0.5),
        (-1.92, 16.72, True, 0.55),   (17.60, 19.40, False, 0.5),
        (20.26, 34.95, True, 0.65),
    ]:
        p_st = (U0 + 0.22) if (yb - ya) > 3.5 else (U0 + 1.80)
        add_storefront_bay(glz_mb, "EW", p_st, ya, yb, 0.02, 4.34, sgn_ext=-1, has_door=hd, door_frac=df)
    # Packed West Fascia Signs (CVS pharmacy at NW + University Book Store mid-West, strictly 18 mm proud!)
    ext_mb.quad((U0 - 0.038, 37.8, 4.55), (U0 - 0.038, 28.2, 4.55), (U0 - 0.038, 28.2, 5.58), (U0 - 0.038, 37.8, 5.58), "sign_cvs", uv=True)
    ext_mb.quad((U0 - 0.038, 12.2, 4.55), (U0 - 0.038, 1.8, 4.55),  (U0 - 0.038, 1.8, 5.58),  (U0 - 0.038, 12.2, 5.58), "sign_ubs", uv=True)

    # 2. NORTH PODIUM (Dodge St): CVS Corner + Glazed FUSE Leasing Lobby/Lounge + RESIDENTIAL PARKING Ramp + Roll-up Loading Doors!
    for xa, xb in [(U0, -26.86), (-24.26, -2.74), (-0.54, 17.50), (20.46, U1)]:
        ext_mb.box(xa, xb, V1 - WT, V1 + 0.02, 4.35, Z_F2 - 0.015, "zinc_fascia")
    # North CVS Sign (East -> West = left -> right when viewing North facade!)
    ext_mb.quad((-30.4, V1 + 0.038, 4.55), (-39.2, V1 + 0.038, 4.55), (-39.2, V1 + 0.038, 5.58), (-30.4, V1 + 0.038, 5.58), "sign_cvs", uv=True)
    for xp in (-31.50, -26.86, -24.26, -13.50, -2.74, -0.54):
        ext_mb.box(xp - 0.42, xp + 0.42, V1 - WT, V1, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    add_storefront_bay(glz_mb, "NS", V1 - 0.22, -31.05, -27.30, 0.02, 4.34, sgn_ext=+1, has_door=False)
    add_storefront_bay(glz_mb, "NS", V1 - 1.80, -26.42, -24.70, 0.02, 4.34, sgn_ext=+1, has_door=True, door_frac=0.5)
    add_storefront_bay(glz_mb, "NS", V1 - 0.22, -23.82, -13.94, 0.02, 4.34, sgn_ext=+1, has_door=True, door_frac=0.25)
    add_storefront_bay(glz_mb, "NS", V1 - 0.22, -13.06, -3.18, 0.02, 4.34, sgn_ext=+1, has_door=False)
    # East Half of North Facade (sv_07, sv_08): Split-face tan CMU + Roll-up service doors + RESIDENTIAL PARKING ramp portal!
    ext_mb.box(-0.10, 5.60, V1 - WT, V1, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(0.55, 4.25, V1 - 0.24, V1 + 0.03, 0.02, 3.65, "rollup_gray")  # Service roll-up door 1
    # Open RESIDENTIAL PARKING Portal (U = 5.60..13.20, V = V1-6.5..V1) w/ concrete tunnel walls, ramp down to B1 & yellow bollards!
    ext_mb.box(13.20, 14.20, V1 - WT, V1, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(5.60, 13.20, V1 - 0.35, V1, 3.35, 4.35, "mullion_dark")  # Upper ventilation louver grille over ramp
    ext_mb.quad((13.4, V1 + 0.038, 4.55), (5.0, V1 + 0.038, 4.55), (5.0, V1 + 0.038, 5.58), (13.4, V1 + 0.038, 5.58), "sign_res_park", uv=True)
    # Yellow safety bollards flanking parking ramp & roll-up doors (sv_07!)
    for bu in (0.35, 4.45, 9.20, 9.60, 13.50, 21.20):
        site_mb.cylinder(bu, V1 + 0.45, 0.00, 1.05, 0.08, "bollard_yel", 10, cap_bot=False)
    # East roll-up door + Covered NE Corner Loading Bay (U=28.0..36.0)
    ext_mb.box(14.20, 27.60, V1 - WT, V1, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(15.00, 20.60, V1 - 0.24, V1 + 0.03, 0.02, 3.80, "rollup_gray")
    ext_mb.box(22.20, 26.20, V1 - 0.14, V1 + 0.03, 2.25, 3.65, "mullion_alum")  # Mechanical intake louver
    ext_mb.box(36.20, U1, V1 - WT, V1, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(27.60, 36.20, V1 - 4.80, V1 - 4.36, 0.00, 4.35, "concrete_dk", face_mats={"bottom": None})  # Recessed NE loading wall

    # 3. EAST PODIUM (Allen St, sv_08..sv_12): Split-face tan CMU + Exit Only Portal + RETAIL PARKING Door + Cable Trellises + SE Glazed Fitness!
    for ya, yb in [(14.62, V1 - WT - 0.02), (-20.21, 11.36), (V0 + WT + 0.02, -23.75)]:
        ext_mb.box(U1 - WT, U1 + 0.02, ya, yb, 4.35, Z_F2 - 0.015, "zinc_fascia")
    # North-East split-face tan CMU + Exit Only open garage exit portal (V = 18.0..25.5, sv_09!)
    ext_mb.box(U1 - WT, U1, 25.50, V1 - WT - 0.01, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(U1 - WT, U1, 14.62, 18.00, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.quad((U1 + 0.038, 17.8, 4.55), (U1 + 0.038, 25.6, 4.55), (U1 + 0.038, 25.6, 5.58), (U1 + 0.038, 17.8, 5.58), "sign_exit_only", uv=True)
    # Mid-East: RETAIL PARKING overhead sectional door (V = 1.5..8.5, sv_10!) + CMU + Stainless Cable Trellis Frames + Service Door!
    ext_mb.box(U1 - WT, U1, -23.75, 14.62, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(U1 - 0.24, U1 + 0.03, 1.50, 8.50, 0.02, 3.85, "rollup_gray")
    ext_mb.quad((U1 + 0.038, 0.8, 4.55), (U1 + 0.038, 9.2, 4.55), (U1 + 0.038, 9.2, 5.58), (U1 + 0.038, 0.8, 5.58), "sign_ret_park", uv=True)
    # Service door + louver at South-Mid East (sv_11!)
    ext_mb.box(U1 - 0.14, U1 + 0.03, -19.20, -17.20, 0.02, 2.35, "rollup_gray")
    ext_mb.box(U1 - 0.14, U1 + 0.03, -16.80, -14.20, 2.35, 3.75, "mullion_alum")
    # Stainless steel architectural cable trellis frames mounted proud on East CMU wall (sv_09, sv_11!)
    for tv0, tv1 in [(-12.5, -2.5), (10.0, 14.0), (26.5, 34.5)]:
        ext_mb.box(U1 + 0.03, U1 + 0.07, tv0, tv1, 0.35, 0.40, "stainless")
        ext_mb.box(U1 + 0.03, U1 + 0.07, tv0, tv1, 3.90, 3.95, "stainless")
        n_c = max(4, int((tv1 - tv0) / 0.85))
        for kc in range(n_c + 1):
            yc = tv0 + kc * ((tv1 - tv0) / n_c)
            ext_mb.box(U1 + 0.04, U1 + 0.06, yc - 0.012, yc + 0.012, 0.40, 3.90, "stainless")
    # Green pad-mounted utility transformers & yellow bollards along East Allen St (sv_10!)
    for uy in (-6.8, -3.6, -0.6):
        site_mb.box(U1 + 0.85, U1 + 2.35, uy - 0.95, uy + 0.95, 0.00, 1.48, "util_green", face_mats={"bottom": None})
        site_mb.cylinder(U1 + 2.65, uy, 0.00, 1.02, 0.075, "bollard_yel", 8, cap_bot=False)
    # SE Corner Glazed 24-Hour Fitness Center Storefronts (East V=-40.2..-24.2, South U=28.5..40.2, sv_12!)
    ext_mb.box(U1 - WT, U1, -24.20, -23.75, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(U1 - 0.90, U1, V0, V0 + 0.90, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    add_storefront_bay(glz_mb, "EW", U1 - 0.22, -39.90, -24.25, 0.02, 4.34, sgn_ext=+1, has_door=False)

    # 4. SOUTH PODIUM (Evergreen St, sv_12, sv_13, sv_14, sv_01): SE Fitness + Recessed Resident Entry + JIMMY JOHN'S + SUBWAY + Retail!
    for xa, xb in [(28.10, U1), (-0.64, 24.70), (-16.94, -3.45), (-32.89, -19.27)]:
        ext_mb.box(xa, xb, V0 - 0.02, V0 + WT, 4.35, Z_F2 - 0.015, "zinc_fascia")
    for xp in (28.10, 24.70, 11.80, -0.64, -3.45, -16.94, -19.27, -32.89):
        ext_mb.box(xp - 0.42, xp + 0.42, V0, V0 + WT, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    add_storefront_bay(glz_mb, "NS", V0 + 0.22, 28.54, U1 - 0.92, 0.02, 4.34, sgn_ext=-1, has_door=False)  # SE Fitness
    add_storefront_bay(glz_mb, "NS", V0 + 1.80, 25.14, 27.66, 0.02, 4.34, sgn_ext=-1, has_door=True, door_frac=0.5)  # SE Resident Entry Vestibule!
    add_storefront_bay(glz_mb, "NS", V0 + 0.22, 12.24, 24.26, 0.02, 4.34, sgn_ext=-1, has_door=True, door_frac=0.72)  # Jimmy John's!
    add_storefront_bay(glz_mb, "NS", V0 + 0.22, -0.20, 11.36, 0.02, 4.34, sgn_ext=-1, has_door=True, door_frac=0.35)  # Subway!
    add_storefront_bay(glz_mb, "NS", V0 + 1.40, -3.00, -1.08, 0.02, 4.34, sgn_ext=-1, has_door=False)
    add_storefront_bay(glz_mb, "NS", V0 + 0.22, -16.50, -3.89, 0.02, 4.34, sgn_ext=-1, has_door=True, door_frac=0.5)
    add_storefront_bay(glz_mb, "NS", V0 + 1.40, -18.82, -17.38, 0.02, 4.34, sgn_ext=-1, has_door=False)
    add_storefront_bay(glz_mb, "NS", V0 + 0.22, -32.45, -19.71, 0.02, 4.34, sgn_ext=-1, has_door=False)
    # Packed South Fascia Signs (SUBWAY & JIMMY JOHN'S strictly 18 mm proud!)
    ext_mb.quad((1.8, V0 - 0.038, 4.55), (10.2, V0 - 0.038, 4.55), (10.2, V0 - 0.038, 5.58), (1.8, V0 - 0.038, 5.58), "sign_subway", uv=True)
    ext_mb.quad((15.2, V0 - 0.038, 4.55), (23.6, V0 - 0.038, 4.55), (23.6, V0 - 0.038, 5.58), (15.2, V0 - 0.038, 5.58), "sign_jj", uv=True)

    # --- D. DUAL PARALLEL N-S INTERIOR COURTYARDS (L2..L5 WALLS + PODIUM AMENITIES, 1:1 TO ESRI Z20 & LIDAR!) ---
    for c_name, cu0, cu1, cv0, cv1 in [("WEST_MECH", WC_U0, WC_U1, WC_V0, WC_V1), ("EAST_AMEN", EC_U0, EC_U1, EC_V0, EC_V1)]:
        # 4 inner courtyard elevations (L2..L5 punched apartment windows overlooking courtyards!)
        # Note outward normal faces INTO the courtyard!
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "EW", cu0, cu0 - WT, cv0 + WT, cv1 - WT, ribbon_frac=0.5, seed=21)
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "EW", cu1, cu1 + WT, cv0 + WT, cv1 - WT, ribbon_frac=0.5, seed=22)
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "NS", cv0, cv0 - WT, cu0, cu1, ribbon_frac=0.5, seed=23)
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "NS", cv1, cv1 + WT, cu0, cu1, ribbon_frac=0.5, seed=24)

    # 1. West Courtyard Podium Deck (Z=5.75) + Seamless L1 soffit closure under courtyard walls (ZERO ceiling slit in int_01!)
    roof_mb.box(WC_U0 + 0.04, WC_U1 - 0.04, WC_V0 + 0.04, WC_V1 - 0.04, Z_F2 - 0.25, Z_F2, "roof_tpo", face_mats={"bottom": "plaster_ceil"})
    roof_mb.box(WC_U0 - WT - 0.02, WC_U1 + WT + 0.02, WC_V0 - WT - 0.02, WC_V1 + WT + 0.02, Z_F2 - 0.30, Z_F2 - 0.27, "plaster_ceil")
    for mv0, mv1 in [(-6.50, 4.80), (8.20, 18.60)]:
        roof_mb.box(-16.80, -10.40, mv0, mv1, Z_F2 + 0.02, 8.88, "panel_silver", face_mats={"top": "roof_tpo", "bottom": None})
        roof_mb.box(-16.92, -10.28, mv0 - 0.10, mv1 + 0.10, 8.88, 9.02, "mullion_dark")
        # Louver accents on East & West sides
        for zl in (6.45, 7.25, 8.05):
            roof_mb.box(-16.85, -16.805, mv0 + 0.8, mv1 - 0.8, zl, zl + 0.42, "mullion_dark")
            roof_mb.box(-10.395, -10.35, mv0 + 0.8, mv1 - 0.8, zl, zl + 0.42, "mullion_dark")

    # 2. East Landscaped Resident Amenity Courtyard Terrace (Z=5.75 m, matched to Esri z20 aerial!)
    roof_mb.box(EC_U0 + 0.04, EC_U1 - 0.04, EC_V0 + 0.04, EC_V1 - 0.04, Z_F2 - 0.25, Z_F2, "paver_stone", face_mats={"bottom": "plaster_ceil"})
    roof_mb.box(EC_U0 - WT - 0.02, EC_U1 + WT + 0.02, EC_V0 - WT - 0.02, EC_V1 + WT + 0.02, Z_F2 - 0.30, Z_F2 - 0.27, "plaster_ceil")
    # Manicured artificial turf lawn panels
    site_mb.box(EC_U0 + 1.4, EC_U1 - 1.4, -14.5, -6.5, Z_F2 + 0.008, Z_F2 + 0.04, "turf_green", face_mats={"bottom": None})
    site_mb.box(EC_U0 + 1.4, EC_U1 - 1.4, 2.5, 11.5, Z_F2 + 0.008, Z_F2 + 0.04, "turf_green", face_mats={"bottom": None})
    # Cedar & Dark-Steel Shade Pergola Cabana Pavilion (V = -5.5..+1.5, matched to Esri z20!)
    pg_u0, pg_u1, pg_v0, pg_v1 = EC_U0 + 2.8, EC_U1 - 2.0, -5.2, 1.4
    for px in (pg_u0 + 0.16, pg_u1 - 0.16):
        for py in (pg_v0 + 0.16, pg_v1 - 0.16):
            site_mb.box(px - 0.11, px + 0.11, py - 0.11, py + 0.11, Z_F2 + 0.01, Z_F2 + 2.75, "mullion_dark", face_mats={"bottom": None})
    site_mb.box(pg_u0, pg_u1, pg_v0, pg_v1, Z_F2 + 2.75, Z_F2 + 2.95, "cedar_wood")
    # Slatted cedar shade rafters underneath + lounge sectional inside cabana
    for kr in range(8):
        ry = pg_v0 + 0.4 + kr * ((pg_v1 - pg_v0 - 0.8) / 7.0)
        site_mb.box(pg_u0 + 0.15, pg_u1 - 0.15, ry - 0.05, ry + 0.05, Z_F2 + 2.65, Z_F2 + 2.75, "cedar_wood")
    add_sofa(site_mb, 0.5*(pg_u0+pg_u1), pg_v0 + 1.1, Z_F2, length=3.2, depth=0.90, facing="+V", fab="fabric_char")
    add_table(site_mb, 0.5*(pg_u0+pg_u1), pg_v0 + 2.4, Z_F2, lu=2.0, lv=0.95, h=0.45, top_mat="cedar_wood")
    # Circular Stone Fire Pit Plaza w/ glowing ember bed & 4 lounge chairs (V = 12.0..17.5!)
    site_mb.cylinder(14.9, 14.5, Z_F2 + 0.01, Z_F2 + 0.48, 0.95, "cmu_tan", 16, cap_bot=False)
    site_mb.cylinder(14.9, 14.5, Z_F2 + 0.46, Z_F2 + 0.54, 0.62, "fire_glow", 14, cap_bot=False)
    for fx, fy, deg in [(12.8, 14.5, 0), (17.0, 14.5, 180), (14.9, 12.4, 90), (14.9, 16.6, -90)]:
        add_ergo_chair(site_mb, fx, fy, Z_F2, deg=deg, fab="fabric_gold")
    # Curved North Banquette Lounge & Planter Boxes w/ organic boxwoods (V = 18.5..22.8, Esri z20!)
    site_mb.box(EC_U0 + 2.2, EC_U1 - 2.2, 20.4, 21.8, Z_F2 + 0.01, Z_F2 + 0.48, "paver_stone", face_mats={"bottom": None})
    site_mb.box(EC_U0 + 2.4, EC_U1 - 2.4, 20.5, 21.4, Z_F2 + 0.485, Z_F2 + 0.62, "fabric_teal")
    for bu, bv in [(EC_U0 + 1.0, -16.5), (EC_U1 - 1.0, -16.5), (EC_U0 + 1.0, 5.5), (EC_U1 - 1.0, 5.5), (EC_U0 + 1.0, 19.5), (EC_U1 - 1.0, 19.5)]:
        site_mb.box(bu - 0.65, bu + 0.65, bv - 0.65, bv + 0.65, Z_F2 + 0.01, Z_F2 + 0.52, "cmu_tan", face_mats={"bottom": None})
        add_organic_shrub(site_mb, bu, bv, Z_F2 + 0.52, r=0.48, h=0.62)

    # --- E. FLAT TPO ROOF DECK (Z=19.20 m) AROUND DUAL COURTYARDS + SE PENTHOUSE (24.65 m) + ROOFTOP CURBS! ---
    # Split strictly inside recessed-slot inner envelope + disjoint pocket caps between slots (ZERO slot/wall SAT!)
    U_WI, U_EI = -37.90, 38.62
    V_SI, V_NI = -37.80, 38.22
    roof_zones = [
        (U_WI, U_EI, EC_V1 + WT + 0.04, V_NI),                                    # North roof bar
        (TW_U1 + 0.04, U_EI, V_SI, EC_V0 - WT - 0.04),                            # South roof bar (East of SW tower!)
        (U_WI, TW_U1 + 0.02, TW_V1 + 0.04, EC_V0 - WT - 0.04),                    # SW bridge between tower & West bar
        (U_WI, WC_U0 - WT - 0.04, WC_V0 - WT - 0.02, WC_V1 + WT + 0.02),          # West roof bar
        (WC_U1 + WT + 0.04, EC_U0 - WT - 0.04, WC_V0 - WT - 0.02, WC_V1 + WT + 0.02), # Center N-S roof bar
        (EC_U1 + WT + 0.04, U_EI, EC_V0 - WT - 0.02, EC_V1 + WT + 0.02),          # East roof bar
        # Disjoint outer bay pocket caps (strictly between recessed slots -> watertight roof & ZERO SAT!)
        (U0 + WT + 0.04, -26.86 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (-24.26 + WT + 0.04, -2.74 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (-0.54 + WT + 0.04, 17.50 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (20.46 + WT + 0.04, U1 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (28.10 + WT + 0.04, U1 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-0.64 + WT + 0.04, 24.70 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-16.94 + WT + 0.04, -3.45 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-32.89 + WT + 0.04, -19.27 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (U0 + WT + 0.04, U_WI - 0.02, -31.24 + WT + 0.04, -18.09 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, -15.04 + WT + 0.04, -5.45 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, -2.37 + WT + 0.04, 17.17 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, 19.83 + WT + 0.04, V_NI),
        (U_EI + 0.02, U1 - WT - 0.04, 14.62 + WT + 0.04, V_NI),
        (U_EI + 0.02, U1 - WT - 0.04, -20.21 + WT + 0.04, 11.36 - WT - 0.04),
        (U_EI + 0.02, U1 - WT - 0.04, V_SI, -23.75 - WT - 0.04),
    ]
    for ru0, ru1, rv0, rv1 in roof_zones:
        roof_mb.box(ru0, ru1, rv0, rv1, Z_ROOF - 0.28, Z_ROOF - 0.015, "roof_tpo", face_mats={"bottom": "plaster_ceil"})

    # SE Rooftop Mechanical / Elevator Overrun Penthouse (Z=19.20..24.65 m, 1:1 to Esri z20 & LiDAR 24.69-24.74 m!)
    pu0, pu1, pv0, pv1 = 23.60, 31.80, -32.20, -19.20
    roof_mb.box(pu0, pu1, pv0, pv1, Z_ROOF + 0.01, Z_PENT - 0.16, "panel_silver", face_mats={"top": "roof_tpo", "bottom": None})
    roof_mb.box(pu0 - 0.06, pu1 + 0.06, pv0 - 0.06, pv1 + 0.06, Z_PENT - 0.16, Z_PENT, "mullion_dark")
    # Rooftop exhaust fans & packaged HVAC curbs scattered across the 5 roof bars (matching Esri z20!)
    for hu, hv in [
        (-30.0, 32.0), (-12.0, 32.0), (10.0, 32.0), (28.0, 32.0),
        (-31.0, 10.0), (-31.0, -8.0), (0.5, 12.0), (0.5, -8.0),
        (31.0, 14.0), (31.0, -4.0), (-22.0, -31.0), (4.0, -31.0),
    ]:
        roof_mb.box(hu - 0.95, hu + 0.95, hv - 0.65, hv + 0.65, Z_ROOF + 0.01, Z_ROOF + 0.85, "stainless", face_mats={"bottom": None})

    # --- F. STREET-LEVEL SITE DETAILS: ORGANIC BOXWOOD PLANTING BEDS & BIKE RACKS (sv_01, sv_05, sv_12, sv_14!) ---
    # SE corner & South Evergreen St low boxwood shrub beds + bike racks
    for bu0, bu1, bv0, bv1 in [
        (29.0, 39.2, V0 - 1.95, V0 - 0.45),
        (-14.5, -5.5, V0 - 1.95, V0 - 0.45),
        (-39.5, -34.5, V0 - 1.95, V0 - 0.45),
        (U0 - 1.95, U0 - 0.45, 22.0, 34.0),
    ]:
        site_mb.box(bu0, bu1, bv0, bv1, 0.00, 0.10, "mulch_dark", face_mats={"bottom": None})
        if (bu1 - bu0) > (bv1 - bv0):
            ns = max(3, int((bu1 - bu0) / 1.45))
            for ks in range(ns):
                su = bu0 + (ks + 0.5) * ((bu1 - bu0) / ns)
                add_organic_shrub(site_mb, su, 0.5 * (bv0 + bv1), 0.10, r=0.52, h=0.64)
        else:
            ns = max(3, int((bv1 - bv0) / 1.45))
            for ks in range(ns):
                sv = bv0 + (ks + 0.5) * ((bv1 - bv0) / ns)
                add_organic_shrub(site_mb, 0.5 * (bu0 + bu1), sv, 0.10, r=0.52, h=0.64)
    # Inverted-U black steel bike racks along Northwestern Ave & Evergreen St (sv_01, sv_12, sv_14!)
    for rk_u, rk_v, along in [(-30.0, V0 - 2.3, "U"), (18.0, V0 - 2.3, "U"), (U0 - 2.3, -24.0, "V"), (U0 - 2.3, 12.0, "V")]:
        for kb in range(5):
            if along == "U":
                xu = rk_u + kb * 0.72
                site_mb.cylinder(xu, rk_v - 0.25, 0.00, 0.80, 0.025, "mullion_dark", 8, cap_bot=False)
                site_mb.cylinder(xu, rk_v + 0.25, 0.00, 0.80, 0.025, "mullion_dark", 8, cap_bot=False)
                site_mb.box(xu - 0.025, xu + 0.025, rk_v - 0.27, rk_v + 0.27, 0.78, 0.83, "mullion_dark")
            else:
                yv = rk_v + kb * 0.72
                site_mb.cylinder(rk_u - 0.25, yv, 0.00, 0.80, 0.025, "mullion_dark", 8, cap_bot=False)
                site_mb.cylinder(rk_u + 0.25, yv, 0.00, 0.80, 0.025, "mullion_dark", 8, cap_bot=False)
                site_mb.box(rk_u - 0.27, rk_u + 0.27, yv - 0.025, yv + 0.025, 0.78, 0.83, "mullion_dark")


# ============================================================================
# 8. COMPLETE 7-LEVEL WALKABLE FURNISHED INTERIOR (B2, B1, L1, L2..L5)
# ============================================================================
def add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, u0, u1, v0, v1, z_fl, z_cl, flip_u=False, flip_v=False, blanket="fabric_teal"):
    """
    Furnished modern student apartment suite (living room, quartz kitchen island + stainless appliances,
    2 private bedrooms w/ beds/desks/wardrobes, & tiled en-suite bathroom w/ 3D recessed sink & glass shower!).
    Strictly contained inside [u0..u1] x [v0..v1] (typically ~10m x 7.5m) with ZERO window blocking!
    """
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    # Warm oak LVP floor across apartment living/bedrooms
    int_mb.box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z_fl + 0.008, z_fl + 0.022, "oak_floor", face_mats={"bottom": None})
    # Interior partition dividing East/West bedroom from living/kitchen (stopping 0.20m clear of exterior glass -> ZERO blocked glass!)
    pu = cu + (-1.2 if flip_u else 1.2)
    int_mb.box(pu - 0.08, pu + 0.08, v0 + 0.35, v1 - 1.45, z_fl + 0.024, z_cl - 0.02, "plaster")
    # Partition dividing bathroom from bedroom
    bv = cv + (0.6 if flip_v else -0.6)
    bu0, bu1 = (u0 + 0.35, pu - 0.10) if flip_u else (pu + 0.10, u1 - 0.35)
    int_mb.box(bu0, bu1, bv - 0.08, bv + 0.08, z_fl + 0.024, z_cl - 0.02, "plaster")

    # 1. Living Room & Modern Kitchen (larger half)
    lu0, lu1 = (pu + 0.14, u1 - 0.30) if flip_u else (u0 + 0.30, pu - 0.14)
    lcu = 0.5 * (lu0 + lu1)
    # Area rug + sectional sofa + coffee table + media console & TV!
    furn_mb.box(lcu - 1.55, lcu + 1.55, cv - 1.85, cv + 0.55, z_fl + 0.024, z_fl + 0.036, "carpet_rug", face_mats={"bottom": None})
    add_sofa(furn_mb, lcu, cv - 1.25, z_fl + 0.024, length=2.35, depth=0.88, facing="+V", fab="fabric_char")
    add_table(furn_mb, lcu, cv - 0.10, z_fl + 0.024, lu=1.20, lv=0.65, h=0.44, top_mat="walnut")
    # Media console & glowing TV against partition wall
    tv_u = (pu + 0.38) if flip_u else (pu - 0.38)
    furn_mb.box(tv_u - 0.22, tv_u + 0.22, cv - 1.20, cv + 0.40, z_fl + 0.024, z_fl + 0.56, "walnut")
    furn_mb.box(tv_u - 0.04, tv_u + 0.04, cv - 0.98, cv + 0.18, z_fl + 0.96, z_fl + 1.72, "mullion_dark")
    tx_s = (tv_u + 0.046) if flip_u else (tv_u - 0.056)
    furn_mb.box(tx_s, tx_s + 0.010, cv - 0.92, cv + 0.12, z_fl + 1.01, z_fl + 1.67, "screen_tv")
    # Modern Kitchen Counter + Quartz Island + Stainless Fridge along interior wall (strictly clear of exterior glazing!)
    kv = (v1 - 0.72) if not flip_v else (v0 + 0.72)
    furn_mb.box(lu0 + 0.25, lu1 - 1.15, kv - 0.30, kv + 0.30, z_fl + 0.024, z_fl + 0.88, "walnut")
    furn_mb.box(lu0 + 0.22, lu1 - 1.12, kv - 0.34, kv + 0.32, z_fl + 0.885, z_fl + 0.93, "quartz_white")
    furn_mb.box(lu0 + 0.25, lu1 - 1.25, kv - 0.06, kv + 0.30, z_fl + 1.48, z_fl + 2.24, "walnut")
    furn_mb.box(lu1 - 1.02, lu1 - 0.22, kv - 0.34, kv + 0.32, z_fl + 0.024, z_fl + 1.98, "stainless")
    isl_v = (kv - 1.45) if not flip_v else (kv + 1.45)
    furn_mb.box(lcu - 1.15, lcu + 1.15, isl_v - 0.30, isl_v + 0.30, z_fl + 0.024, z_fl + 0.88, "walnut")
    furn_mb.box(lcu - 1.22, lcu + 1.22, isl_v - 0.36, isl_v + 0.36, z_fl + 0.885, z_fl + 0.93, "quartz_white")
    st_v = (isl_v - 0.58) if not flip_v else (isl_v + 0.58)
    for sx_b in (lcu - 0.55, lcu + 0.55):
        furn_mb.cylinder(sx_b, st_v, z_fl + 0.024, z_fl + 0.66, 0.024, "mullion_dark", 8, cap_bot=False)
        furn_mb.cylinder(sx_b, st_v, z_fl + 0.66, z_fl + 0.72, 0.18, "leather_cog", 12)

    # 2. Private Bedroom (cleanly furnished w/ bed oriented to guarantee >=30 cm clearance from ALL walls -> ZERO SAT!)
    bed_v = (v0 + 0.5*(bv - v0)) if not flip_v else (bv + 0.5*(v1 - bv))
    v_span_b = (bv - v0) if not flip_v else (v1 - bv)
    if v_span_b >= 2.65:
        bed_u = min(bu0 + 1.05, 0.5 * (bu0 + bu1))
        add_bed(furn_mb, bed_u, bed_v, z_fl + 0.022, axis="V", blanket=blanket)
        if (bu1 - (bed_u + 0.85)) >= 0.65:
            add_table(furn_mb, bu1 - 0.38, bed_v, z_fl + 0.022, lu=0.52, lv=1.15, h=0.75, top_mat="maple")
            add_ergo_chair(furn_mb, bu1 - 0.92, bed_v, z_fl + 0.022, deg=0, fab="fabric_char")
    else:
        add_bed(furn_mb, 0.5 * (bu0 + bu1), bed_v, z_fl + 0.022, axis="U", blanket=blanket)

    # 3. En-Suite Tiled Bathroom (subway tile floor/walls, 3D recessed quartz vanity, toilet & glass walk-in shower!)
    bath_v0, bath_v1 = (bv + 0.12, v1 - 0.20) if not flip_v else (v0 + 0.20, bv - 0.12)
    if bath_v1 - bath_v0 >= 2.10 and bu1 - bu0 >= 2.20:
        int_mb.box(bu0 + 0.04, bu1 - 0.04, bath_v0 + 0.04, bath_v1 - 0.04, z_fl + 0.024, z_fl + 0.036, "tile_bath", face_mats={"bottom": None})
        # Carved quartz vanity w/ true 3D hollow recessed porcelain sink & glossy mirror
        add_recessed_vanity(furn_mb, bu0 + 0.18, bu0 + 1.48, bath_v1 - 0.64, bath_v1 - 0.08, z_fl + 0.036, n_sinks=1, wall_side="+V")
        # Porcelain toilet
        tc_u = bu0 + 1.95
        furn_mb.box(tc_u - 0.22, tc_u + 0.22, bath_v1 - 0.34, bath_v1 - 0.10, z_fl + 0.42, z_fl + 0.84, "porcelain")
        furn_mb.cylinder(tc_u, bath_v1 - 0.48, z_fl + 0.036, z_fl + 0.42, 0.19, "porcelain", 12, cap_bot=False)
        # Walk-in glass shower enclosure w/ chrome fixture
        sh_u0, sh_u1 = bu1 - 1.15, bu1 - 0.10
        int_mb.box(sh_u0, sh_u1, bath_v0 + 0.08, bath_v0 + 1.10, z_fl + 0.038, z_fl + 0.12, "porcelain")
        glz_mb.box(sh_u0 - 0.01, sh_u0 + 0.01, bath_v0 + 0.10, bath_v0 + 1.08, z_fl + 0.12, z_fl + 2.15, "glass_int")
        furn_mb.cylinder(sh_u1 - 0.10, bath_v0 + 0.60, z_fl + 1.75, z_fl + 2.02, 0.016, "chrome", 8)


def build_interior(int_mb, furn_mb, glz_mb):
    # --- A. BELOW-GRADE HEATED PARKING GARAGE (B2 = -6.30 m, B1 = -3.15 m — PIERCE ENGINEERS 7-LEVEL PROGRAM!) ---
    # Perimeter retaining walls (-6.42 .. 0.00)
    int_mb.box(U0 + 0.10, U1 - 0.10, V0 + 0.10, V0 + 0.55, Z_B2 - 0.12, 0.00, "concrete_dk")
    int_mb.box(U0 + 0.10, U1 - 0.10, V1 - 0.55, V1 - 0.10, Z_B2 - 0.12, 0.00, "concrete_dk")
    int_mb.box(U0 + 0.10, U0 + 0.55, V0 + 0.56, V1 - 0.56, Z_B2 - 0.12, 0.00, "concrete_dk")
    int_mb.box(U1 - 0.55, U1 - 0.10, V0 + 0.56, V1 - 0.56, Z_B2 - 0.12, 0.00, "concrete_dk")
    # B2 solid slab + B1 deck (with ramp cutout U=5.6..13.2, V=22..38 for North entry ramp!)
    int_mb.box(U0 + 0.56, U1 - 0.56, V0 + 0.56, V1 - 0.56, Z_B2 - 0.12, Z_B2, "concrete_dk")
    int_mb.box(U0 + 0.56, 5.40, V0 + 0.56, V1 - 0.56, Z_B1 - 0.22, Z_B1, "concrete_dk")
    int_mb.box(13.40, U1 - 0.56, V0 + 0.56, V1 - 0.56, Z_B1 - 0.22, Z_B1, "concrete_dk")
    int_mb.box(5.42, 13.38, V0 + 0.56, 21.80, Z_B1 - 0.22, Z_B1, "concrete_dk")
    # Sloped concrete parking ramps: L1 North Portal -> B1 & B1 -> B2!
    int_mb.ramp_v(5.60, 13.20, 22.00, V1 - 0.60, Z_B1, Z_B1 + 0.20, Z_F1 - 0.20, Z_F1, "concrete")
    int_mb.ramp_v(5.60, 13.20, 4.00, 21.60, Z_B2, Z_B2 + 0.20, Z_B1 - 0.20, Z_B1, "concrete")
    # Structural concrete column grid + painted white parking stall stripes across B1 & B2!
    for zb in (Z_B2, Z_B1):
        for cu_g in (-30.0, -18.0, -6.0, 16.0, 28.0):
            for cv_g in (-28.0, -14.0, 0.0, 14.0, 28.0):
                int_mb.box(cu_g - 0.30, cu_g + 0.30, cv_g - 0.30, cv_g + 0.30, zb + 0.01, zb + 2.92, "concrete")
        for su_g in range(-34, -8, 3):
            int_mb.box(su_g - 0.05, su_g + 0.05, -36.0, -30.5, zb + 0.008, zb + 0.018, "line_white", face_mats={"bottom": None})
            int_mb.box(su_g - 0.05, su_g + 0.05, 30.5, 36.0, zb + 0.008, zb + 0.018, "line_white", face_mats={"bottom": None})

    # --- B. LEVEL 1: GROUND-FLOOR COMMERCIAL RETAIL, LEASING LOBBY, CLUBHOUSE & 24-HR FITNESS CENTER (Z=0.00..5.75) ---
    # L1 slab (disjoint from North parking ramp cutout U=5.5..13.3, V=22..40.3!)
    int_mb.box(U0 + 0.56, 5.40, V0 + 0.56, V1 - 0.56, -0.22, Z_F1, "concrete")
    int_mb.box(13.40, U1 - 0.56, V0 + 0.56, V1 - 0.56, -0.22, Z_F1, "concrete")
    int_mb.box(5.42, 13.38, V0 + 0.56, 21.80, -0.22, Z_F1, "concrete")
    # Ramp concrete enclosure walls at L1
    int_mb.box(5.20, 5.55, 21.80, V1 - 0.50, Z_F1 + 0.02, Z_F2 - 0.32, "concrete_dk")
    int_mb.box(13.25, 13.60, 21.80, V1 - 0.50, Z_F1 + 0.02, Z_F2 - 0.32, "concrete_dk")

    # 1. North FUSE Main Leasing Lobby, Resident Clubhouse, Media Lounge & Billiards Room (U=-23.6..4.9, V=14.1..40.2)
    int_mb.box(-23.60, 4.90, 14.10, V1 - 0.65, Z_F1 + 0.008, Z_F1 + 0.024, "oak_floor", face_mats={"bottom": None})
    # Dividing drywall partitions separating Leasing Lobby from NW CVS (-24.0) & South Core (V=14.0)
    int_mb.box(-24.10, -23.86, 14.10, V1 - 0.60, Z_F1 + 0.025, Z_F2 - 0.32, "plaster")
    int_mb.box(-23.82, 5.15, 13.80, 14.04, Z_F1 + 0.025, Z_F2 - 0.32, "plaster")
    # Walnut baseboards in Lobby
    int_mb.box(-23.85, -23.83, 14.15, V1 - 0.70, Z_F1 + 0.026, Z_F1 + 0.16, "walnut", face_mats={"bottom": None})
    int_mb.box(-23.80, 5.10, 14.045, 14.065, Z_F1 + 0.026, Z_F1 + 0.16, "walnut", face_mats={"bottom": None})
    # Sculpted Walnut & Quartz Leasing Reception Desk (facing North Dodge St entry, U=-16..-10, V=30.5)
    furn_mb.box(-15.8, -10.2, 30.0, 31.1, Z_F1 + 0.025, Z_F1 + 1.04, "walnut")
    furn_mb.box(-15.9, -10.1, 29.9, 31.25, Z_F1 + 1.045, Z_F1 + 1.12, "quartz_white")
    furn_mb.box(-15.6, -10.4, 31.11, 31.16, Z_F1 + 0.25, Z_F1 + 0.90, "orange_accent")  # Signature FUSE orange front accent
    for mu in (-14.2, -11.8):
        furn_mb.cylinder(mu, 30.55, Z_F1 + 1.12, Z_F1 + 1.24, 0.02, "chrome", 8)
        furn_mb.box(mu - 0.30, mu + 0.30, 30.50, 30.58, Z_F1 + 1.24, Z_F1 + 1.60, "mullion_dark")
        furn_mb.box(mu - 0.27, mu + 0.27, 30.488, 30.498, Z_F1 + 1.27, Z_F1 + 1.57, "screen_tv")
    # Lobby Enrichment: Hanging Linear Pendant over Reception Desk, Flanking Potted Planters & Framed Wall Art on West Wall!
    furn_mb.box(-15.5, -10.5, 30.40, 30.72, Z_F2 - 1.25, Z_F2 - 1.15, "mullion_dark")
    furn_mb.box(-15.3, -10.7, 30.45, 30.67, Z_F2 - 1.27, Z_F2 - 1.252, "led_warm")
    for pu_p in (-14.8, -11.2):
        furn_mb.cylinder(pu_p, 30.56, Z_F2 - 1.15, Z_F2 - 0.32, 0.014, "chrome", 8)
    for plu in (-17.4, -8.6):
        furn_mb.cylinder(plu, 30.6, Z_F1 + 0.025, Z_F1 + 0.72, 0.34, "accent_slate", 12, cap_bot=False)
        add_organic_shrub(furn_mb, plu, 30.6, Z_F1 + 0.72, r=0.40, h=0.68)
    # Framed Campus Art on Lobby West Wall (-23.84) + Lounge Seating on West Side
    furn_mb.box(-23.85, -23.76, 28.5, 31.8, Z_F1 + 1.45, Z_F1 + 3.05, "walnut")
    furn_mb.quad((-23.745, 28.60, Z_F1 + 1.52), (-23.745, 31.70, Z_F1 + 1.52),
                 (-23.745, 31.70, Z_F1 + 2.98), (-23.745, 28.60, Z_F1 + 2.98), "art_modern", uv=True)
    add_sofa(furn_mb, -21.2, 31.0, Z_F1 + 0.025, length=2.40, depth=0.88, facing="+U", fab="leather_cog")
    add_table(furn_mb, -19.8, 31.0, Z_F1 + 0.025, lu=0.72, lv=1.20, h=0.44, top_mat="walnut")
    # Feature Dark-Walnut Slatted Backdrop Wall + Backlit Packed "FUSE / 720 NORTHWESTERN AVE" Brand Plaque!
    int_mb.box(-17.0, -9.0, 26.80, 27.15, Z_F1 + 0.025, Z_F2 - 0.32, "accent_slate")
    for ks in range(15):
        su = -16.6 + ks * 0.51
        furn_mb.box(su - 0.04, su + 0.04, 27.16, 27.24, Z_F1 + 0.16, Z_F2 - 0.45, "walnut")
    furn_mb.box(-15.3, -10.7, 27.25, 27.33, Z_F1 + 1.85, Z_F1 + 3.45, "mullion_dark")
    furn_mb.quad((-10.78, 27.345, Z_F1 + 1.92), (-15.22, 27.345, Z_F1 + 1.92),
                 (-15.22, 27.345, Z_F1 + 3.38), (-10.78, 27.345, Z_F1 + 3.38), "sign_lobby", uv=True)
    # Resident Clubhouse Sofa Lounge & Giant Media Screen (U=-9.0..3.0, V=28.0..38.0 — visible from Dodge St sv_06!)
    furn_mb.box(-7.5, -1.5, 31.0, 36.8, Z_F1 + 0.025, Z_F1 + 0.036, "carpet_rug", face_mats={"bottom": None})
    add_sofa(furn_mb, -4.5, 32.0, Z_F1 + 0.036, length=2.80, depth=0.92, facing="+V", fab="leather_cog")
    add_sofa(furn_mb, -4.5, 35.8, Z_F1 + 0.036, length=2.80, depth=0.92, facing="-V", fab="fabric_teal")
    add_table(furn_mb, -4.5, 33.9, Z_F1 + 0.036, lu=1.60, lv=0.80, h=0.45, top_mat="walnut")
    # Clubhouse Billiards / Pool Table (U=-20.0..-16.5, V=17.5..24.0)
    furn_mb.box(-20.4, -17.6, 19.6, 21.2, Z_F1 + 0.72, Z_F1 + 0.84, "walnut")
    furn_mb.box(-20.25, -17.75, 19.75, 21.05, Z_F1 + 0.845, Z_F1 + 0.87, "billiard_felt")
    for lx in (-20.2, -17.8):
        for ly in (19.8, 21.0):
            furn_mb.box(lx - 0.08, lx + 0.08, ly - 0.08, ly + 0.08, Z_F1 + 0.025, Z_F1 + 0.72, "walnut", face_mats={"bottom": None})
    # Giant Clubhouse Projector Media Wall & Modern Art on South Lobby Wall (V=14.08)
    furn_mb.box(-10.5, -5.5, 14.08, 14.18, Z_F1 + 1.35, Z_F1 + 3.45, "mullion_dark")
    furn_mb.box(-10.35, -5.65, 14.19, 14.21, Z_F1 + 1.48, Z_F1 + 3.32, "screen_tv")
    furn_mb.box(-22.2, -19.2, 14.08, 14.16, Z_F1 + 1.45, Z_F1 + 3.15, "walnut")
    furn_mb.quad((-22.10, 14.175, Z_F1 + 1.52), (-19.30, 14.175, Z_F1 + 1.52),
                 (-19.30, 14.175, Z_F1 + 3.08), (-22.10, 14.175, Z_F1 + 3.08), "art_modern", uv=True)
    # Study Commons Tables & Chairs in Clubhouse
    for st_u in (-13.0, -7.5, -2.0):
        add_table(furn_mb, st_u, 20.5, Z_F1 + 0.024, lu=2.80, lv=1.05, h=0.76, top_mat="maple")
        for cu_s in (st_u - 0.75, st_u + 0.75):
            add_ergo_chair(furn_mb, cu_s, 19.55, Z_F1 + 0.024, deg=90, fab="fabric_gold")
            add_ergo_chair(furn_mb, cu_s, 21.45, Z_F1 + 0.024, deg=-90, fab="fabric_char")

    # 2. SE Corner 24-Hour Fitness Center & Yoga Studio (U=25.0..40.2, V=-40.2..-20.0, visible through SE glazing sv_12!)
    int_mb.box(25.2, U1 - 0.55, V0 + 0.55, -20.2, Z_F1 + 0.008, Z_F1 + 0.024, "gym_rubber", face_mats={"bottom": None})
    int_mb.box(24.90, 25.14, V0 + 0.55, -20.0, Z_F1 + 0.025, Z_F2 - 0.32, "plaster")
    int_mb.box(25.16, U1 - 0.55, -20.22, -20.00, Z_F1 + 0.025, Z_F2 - 0.32, "plaster")
    # Row of 5 articulated commercial treadmills along South Evergreen St glazing!
    for kt in range(5):
        add_treadmill(furn_mb, 28.2 + kt * 2.35, -36.8, Z_F1 + 0.024, facing="+U")
    # Row of 4 articulated spin bikes along East Allen St glazing!
    for kb in range(4):
        add_spin_bike(furn_mb, 37.5, -33.2 + kb * 2.25, Z_F1 + 0.024)
    # 2-Tier Free-Weight Dumbbell Rack + 2 Weight Benches + Wall Mirror along West Gym Wall (U=25.35)
    furn_mb.box(25.16, 25.24, -34.0, -25.0, Z_F1 + 0.85, Z_F1 + 2.85, "mullion_dark")
    furn_mb.box(25.25, 25.27, -33.85, -25.15, Z_F1 + 0.92, Z_F1 + 2.78, "mirror")
    furn_mb.box(25.55, 26.25, -31.5, -27.5, Z_F1 + 0.024, Z_F1 + 0.82, "mullion_dark", face_mats={"bottom": None})
    for kd in range(7):
        dy = -31.1 + kd * 0.55
        furn_mb.cylinder(25.90, dy, Z_F1 + 0.84, Z_F1 + 0.98, 0.09, "stainless", 10)
    for by_w in (-30.5, -27.5):
        furn_mb.box(28.0, 29.3, by_w - 0.22, by_w + 0.22, Z_F1 + 0.44, Z_F1 + 0.52, "fabric_char")
        furn_mb.box(28.2, 28.32, by_w - 0.16, by_w + 0.16, Z_F1 + 0.024, Z_F1 + 0.44, "mullion_dark", face_mats={"bottom": None})
        furn_mb.box(29.0, 29.12, by_w - 0.16, by_w + 0.16, Z_F1 + 0.024, Z_F1 + 0.44, "mullion_dark", face_mats={"bottom": None})

    # 3. Ground-Floor Commercial Retail Suites (CVS NW, University Book Store West, Subway & Jimmy John's South, SW Cafe!)
    # Retail tile floor across West & South retail bays
    int_mb.box(U0 + 0.65, -24.15, V0 + 0.65, V1 - 0.65, Z_F1 + 0.008, Z_F1 + 0.024, "tile_floor", face_mats={"bottom": None})
    int_mb.box(-24.10, 24.85, V0 + 0.65, -24.00, Z_F1 + 0.008, Z_F1 + 0.024, "tile_floor", face_mats={"bottom": None})
    # Retail back dividing walls
    int_mb.box(-24.10, -23.86, V0 + 0.65, 13.80, Z_F1 + 0.025, Z_F2 - 0.32, "plaster")
    int_mb.box(-23.84, 24.85, -24.10, -23.86, Z_F1 + 0.025, Z_F2 - 0.32, "plaster")
    # NW CVS Pharmacy Merchandising Aisles & Red Pharmacy Counter (U=-38..-25, V=19..35)
    for av in (21.5, 25.0, 28.5, 32.0):
        furn_mb.box(-35.5, -27.5, av - 0.42, av + 0.42, Z_F1 + 0.025, Z_F1 + 1.65, "plaster", face_mats={"bottom": None})
        furn_mb.box(-35.5, -27.5, av - 0.44, av + 0.44, Z_F1 + 1.65, Z_F1 + 1.72, "cvs_red")
    furn_mb.box(-26.2, -24.4, 20.5, 33.5, Z_F1 + 0.026, Z_F1 + 1.05, "cvs_red", face_mats={"bottom": None})
    furn_mb.box(-26.3, -24.3, 20.4, 33.6, Z_F1 + 1.055, Z_F1 + 1.12, "quartz_white")
    # West-Mid University Book Store Display Tables & Apparel Racks (U=-38..-25, V=-8..+15)
    for tv_u in (-4.0, 2.0, 8.0, 13.5):
        add_table(furn_mb, -33.5, tv_u, Z_F1 + 0.024, lu=2.60, lv=1.20, h=0.82, top_mat="maple")
        add_table(furn_mb, -28.0, tv_u, Z_F1 + 0.024, lu=2.60, lv=1.20, h=0.82, top_mat="walnut")
    # South Subway & Jimmy John's Dining Tables & Counters (U=-2..+24, V=-39..-25)
    furn_mb.box(0.5, 10.5, -28.2, -27.2, Z_F1 + 0.025, Z_F1 + 1.04, "sub_green")
    furn_mb.box(0.4, 10.6, -28.3, -27.1, Z_F1 + 1.045, Z_F1 + 1.10, "quartz_white")
    furn_mb.box(13.5, 23.0, -28.2, -27.2, Z_F1 + 0.025, Z_F1 + 1.04, "cvs_red")
    furn_mb.box(13.4, 23.1, -28.3, -27.1, Z_F1 + 1.045, Z_F1 + 1.10, "quartz_white")
    for du in (2.5, 6.0, 9.5, 15.0, 18.5, 22.0):
        add_table(furn_mb, du, -35.0, Z_F1 + 0.024, lu=1.10, lv=1.10, h=0.76, top_mat="maple")
        add_ergo_chair(furn_mb, du - 0.85, -35.0, Z_F1 + 0.024, deg=0, fab="fabric_char")
        add_ergo_chair(furn_mb, du + 0.85, -35.0, Z_F1 + 0.024, deg=180, fab="fabric_char")
    # SW Corner Cafe/Market under Silver Tower (U=-38..-25, V=-38..-18)
    furn_mb.box(-29.5, -25.0, -34.0, -25.0, Z_F1 + 0.025, Z_F1 + 1.04, "walnut")
    furn_mb.box(-29.6, -24.9, -34.1, -24.9, Z_F1 + 1.045, Z_F1 + 1.10, "quartz_white")
    for cv_sw in (-35.0, -30.5, -26.0):
        add_table(furn_mb, -34.5, cv_sw, Z_F1 + 0.024, lu=1.20, lv=1.20, h=0.76, top_mat="oak_floor")
        add_ergo_chair(furn_mb, -33.5, cv_sw, Z_F1 + 0.024, deg=180, fab="leather_cog")

    # --- C. UPPER RESIDENTIAL FLOORS (L2=5.75, L3=9.05, L4=12.35, L5=15.65 — COMPLETE FIGURE-8 CORRIDORS & FURNISHED SUITES!) ---
    floor_specs = [(2, Z_F2, Z_F3), (3, Z_F3, Z_F4), (4, Z_F4, Z_F5), (5, Z_F5, Z_ROOF)]
    # Disjoint structural slab rectangles strictly inside recessed-slot envelope + bay pockets (ZERO SAT!)
    U_WI, U_EI = -37.90, 38.62
    V_SI, V_NI = -37.80, 38.22
    slab_zones = [
        (U_WI, U_EI, EC_V1 + WT + 0.04, V_NI),
        (TW_U1 + 0.04, U_EI, V_SI, EC_V0 - WT - 0.04),
        (U_WI, TW_U1 + 0.02, TW_V1 + 0.04, EC_V0 - WT - 0.04),
        (U_WI, WC_U0 - WT - 0.04, WC_V0 - WT - 0.02, WC_V1 + WT + 0.02),
        (WC_U1 + WT + 0.04, EC_U0 - WT - 0.04, WC_V0 - WT - 0.02, WC_V1 + WT + 0.02),
        (EC_U1 + WT + 0.04, U_EI, EC_V0 - WT - 0.02, EC_V1 + WT + 0.02),
        (U0 + WT + 0.04, -26.86 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (-24.26 + WT + 0.04, -2.74 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (-0.54 + WT + 0.04, 17.50 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (20.46 + WT + 0.04, U1 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (28.10 + WT + 0.04, U1 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-0.64 + WT + 0.04, 24.70 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-16.94 + WT + 0.04, -3.45 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-32.89 + WT + 0.04, -19.27 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (U0 + WT + 0.04, U_WI - 0.02, -31.24 + WT + 0.04, -18.09 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, -15.04 + WT + 0.04, -5.45 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, -2.37 + WT + 0.04, 17.17 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, 19.83 + WT + 0.04, V_NI),
        (U_EI + 0.02, U1 - WT - 0.04, 14.62 + WT + 0.04, V_NI),
        (U_EI + 0.02, U1 - WT - 0.04, -20.21 + WT + 0.04, 11.36 - WT - 0.04),
        (U_EI + 0.02, U1 - WT - 0.04, V_SI, -23.75 - WT - 0.04),
    ]
    for fl_n, z_fl, z_nx in floor_specs:
        z_cl = z_nx - 0.28
        for su0, su1, sv0, sv1 in slab_zones:
            int_mb.box(su0, su1, sv0, sv1, z_fl - 0.26, z_fl - 0.015, "concrete", face_mats={"bottom": "plaster_ceil"})
        # SW Silver Tower interior slab extension cleanly contained inside tower walls (ZERO overlap w/ slab_zones!)
        int_mb.box(TW_U0 + WT + 0.04, TW_U1 - WT - 0.04, TW_V0 + WT + 0.04, TW_V1 - WT - 0.04, z_fl - 0.26, z_fl - 0.015, "concrete", face_mats={"bottom": "plaster_ceil"})

        # Double-Loaded Figure-8 Residential Corridor Loop + Central Spine Corridor (2.2 m wide w/ charcoal carpet & cased unit doors!)
        # Corridor loop runs at U = -29.5 (West), U = +0.4 (Center), U = +30.5 (East), V = +32.5 (North), V = -30.5 (South)
        corr_segs = [
            (-30.6, 31.6, 31.4, 33.6),   # North E-W corridor
            (-30.6, 31.6, -31.6, -29.4), # South E-W corridor
            (-30.6, -28.4, -29.38, 31.38),  # West N-S corridor
            (-0.7, 1.5, -29.38, 31.38),     # Center Bar N-S corridor
            (29.4, 31.6, -29.38, 31.38),    # East N-S corridor
        ]
        for cu0, cu1, cv0, cv1 in corr_segs:
            int_mb.box(cu0, cu1, cv0, cv1, z_fl + 0.008, z_fl + 0.022, "carpet_corr", face_mats={"bottom": None})

        # Corridor dividing walls (stopping strictly clear of exterior windows & corridor intersections -> ZERO SAT!)
        # North corridor walls (V = 31.22..31.38 & 33.62..33.78; baseboard split cleanly around elevator surround U=2.9..7.1!)
        for u_a, u_b in [(-28.3, -0.8), (1.6, 29.3)]:
            int_mb.box(u_a, u_b, 31.22, 31.38, z_fl + 0.024, z_cl - 0.01, "plaster")
        for ba, bb in [(-28.25, -0.85), (1.65, 2.95), (7.05, 29.25)]:
            int_mb.box(ba, bb, 31.382, 31.402, z_fl + 0.026, z_fl + 0.14, "walnut", face_mats={"bottom": None})
        int_mb.box(-30.5, 31.5, 33.62, 33.78, z_fl + 0.024, z_cl - 0.01, "plaster")
        int_mb.box(-30.4, 31.4, 33.598, 33.618, z_fl + 0.026, z_fl + 0.14, "walnut", face_mats={"bottom": None})
        # South corridor walls (V = -31.78 & -29.22)
        for u_a, u_b in [(-28.3, -0.8), (1.6, 29.3)]:
            int_mb.box(u_a, u_b, -29.38, -29.22, z_fl + 0.024, z_cl - 0.01, "plaster")
            int_mb.box(u_a + 0.04, u_b - 0.04, -29.402, -29.382, z_fl + 0.026, z_fl + 0.14, "walnut", face_mats={"bottom": None})
        int_mb.box(-30.5, 31.5, -31.78, -31.62, z_fl + 0.024, z_cl - 0.01, "plaster")
        int_mb.box(-30.4, 31.4, -31.618, -31.598, z_fl + 0.026, z_fl + 0.14, "walnut", face_mats={"bottom": None})
        # West, Center & East N-S corridor walls
        for wall_u in (-30.78, -28.22, -0.88, 1.52, 29.22, 31.62):
            int_mb.box(wall_u, wall_u + 0.16, -29.20, 31.20, z_fl + 0.024, z_cl - 0.01, "plaster")
        # Cased walnut apartment entry doors along North & South corridors (strictly clear of baseboard!)
        for du_dr in (-22.0, -14.0, -6.0, 6.0, 14.0, 22.0):
            for dv_dr, sgn_d in [(33.59, -1), (-31.59, +1)]:
                int_mb.box(du_dr - 0.52, du_dr + 0.52, dv_dr + sgn_d*0.02, dv_dr + sgn_d*0.06, z_fl + 0.024, z_fl + 2.18, "mullion_dark")
                int_mb.box(du_dr - 0.45, du_dr + 0.45, dv_dr + sgn_d*0.062, dv_dr + sgn_d*0.088, z_fl + 0.028, z_fl + 2.12, "walnut")
                furn_mb.box(du_dr + 0.30, du_dr + 0.40, dv_dr + sgn_d*0.092, dv_dr + sgn_d*0.125, z_fl + 0.98, z_fl + 1.03, "chrome")
        # Dual Brushed-Stainless Elevator Lobby Doors on EVERY floor (strictly >=36 mm leaf gap -> ZERO SAT!)
        for el_u in (3.8, 6.2):
            int_mb.box(el_u - 0.72, el_u + 0.72, 31.395, 31.430, z_fl + 0.024, z_fl + 2.28, "accent_slate")
            int_mb.box(el_u - 0.62, el_u - 0.025, 31.445, 31.480, z_fl + 0.024, z_fl + 2.18, "stainless")
            int_mb.box(el_u + 0.025, el_u + 0.62, 31.445, 31.480, z_fl + 0.024, z_fl + 2.18, "stainless")

        # FURNISHED SHOWCASE STUDENT APARTMENT SUITES ON L2, L3, L4 & L5!
        # 1. Iconic SW Silver-Tower Corner Penthouse Suite (panoramic SW living room + North bedroom clear of South slot!)
        add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, -39.5, -31.1, -37.5, -32.2, z_fl, z_cl, flip_u=False, flip_v=True, blanket="fabric_teal")
        # 2. South Evergreen St Showcase 2-Bed Apartment Suite (U=-16.0..-4.0, V=-40.2..-31.9!)
        add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, -16.0, -4.0, -40.2, -31.9, z_fl, z_cl, flip_u=True, flip_v=False, blanket="fabric_gold")
        # 3. North Dodge St Showcase 2-Bed Apartment Suite (U=-22.0..-10.0, V=33.9..40.2!)
        add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, -22.0, -10.0, 33.9, 40.2, z_fl, z_cl, flip_u=False, flip_v=True, blanket="fabric_teal")
        # 4. East Amenity-Courtyard-Facing Showcase Suite (U=21.9..29.1, V=-8.0..+6.0!)
        add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, 21.9, 29.1, -8.0, 6.0, z_fl, z_cl, flip_u=False, flip_v=False, blanket="fabric_gold")
        # 5. West Northwestern Ave Showcase Suite (U=-40.1..-30.9, V=2.0..14.0!)
        add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, -40.1, -30.9, 2.0, 14.0, z_fl, z_cl, flip_u=True, flip_v=True, blanket="fabric_teal")
        # 6. Center Bar Residential Unit (U=-7.0..-1.0, V=-6.0..+6.0)
        add_bed(furn_mb, -4.0, 2.5, z_fl + 0.022, axis="U", blanket="fabric_char")
        add_table(furn_mb, -4.0, -2.5, z_fl + 0.022, lu=1.60, lv=0.80, h=0.75, top_mat="maple")

        # 2F Courtyard Overlook Resident Study Lounge (immediately North of East Amenity Courtyard, U=8.6..21.2, V=25.0..31.1!)
        if fl_n == 2:
            int_mb.box(8.8, 21.0, 25.0, 31.1, z_fl + 0.008, z_fl + 0.022, "oak_floor", face_mats={"bottom": None})
            add_sofa(furn_mb, 11.8, 28.5, z_fl + 0.024, length=2.40, depth=0.88, facing="-V", fab="leather_cog")
            add_table(furn_mb, 11.8, 27.2, z_fl + 0.024, lu=1.40, lv=0.70, h=0.44, top_mat="walnut")
            add_table(furn_mb, 17.5, 28.0, z_fl + 0.024, lu=3.20, lv=1.10, h=0.76, top_mat="maple")
            for cu_2 in (16.5, 18.5):
                add_ergo_chair(furn_mb, cu_2, 27.0, z_fl + 0.024, deg=90, fab="fabric_teal")
                add_ergo_chair(furn_mb, cu_2, 29.0, z_fl + 0.024, deg=-90, fab="fabric_gold")

        # Corridor Recessed LED Ceiling Luminaires
        for tu, tv in [(-29.5, -18.0), (-29.5, 0.0), (-29.5, 18.0), (0.4, -12.0), (0.4, 12.0),
                       (30.5, -18.0), (30.5, 0.0), (30.5, 18.0), (-15.0, 32.5), (12.0, 32.5), (-15.0, -30.5), (12.0, -30.5)]:
            int_mb.box(tu - 0.65, tu + 0.65, tv - 0.16, tv + 0.16, z_cl - 0.04, z_cl - 0.008, "mullion_alum", face_mats={"top": None})
            int_mb.box(tu - 0.58, tu + 0.58, tv - 0.11, tv + 0.11, z_cl - 0.058, z_cl - 0.042, "led_warm", face_mats={"top": None})

    # --- D. 2 CODE-COMPLIANT FULL-HEIGHT ENCLOSED SWITCHBACK STAIRWELLS (B2 <-> L5, WEST & EAST CORES — CLEANLY CLEAR OF LOBBY/FITNESS!) ---
    for su0, su1, sv0, sv1 in [(-27.8, -23.9, 6.0, 12.2), (24.4, 28.4, -19.5, -13.3)]:
        int_mb.box(su0 - 0.14, su0, sv0, sv1 - 0.16, Z_B2 + 0.02, Z_ROOF - 0.30, "plaster")
        int_mb.box(su1, su1 + 0.14, sv0, sv1 - 0.16, Z_B2 + 0.02, Z_ROOF - 0.30, "plaster")
        int_mb.box(su0 - 0.14, su1 + 0.14, sv1 - 0.14, sv1, Z_B2 + 0.02, Z_ROOF - 0.30, "plaster")
        add_switchback_stair(int_mb, su0 + 0.05, su1 - 0.05, sv0 + 0.05, sv1 - 0.18, [Z_B2, Z_B1, Z_F1, Z_F2, Z_F3, Z_F4, Z_F5])

    # L1 Lobby & Fitness Recessed Ceiling LED Troffers
    for tu, tv in [(-18.0, 34.0), (-10.0, 34.0), (-3.0, 34.0), (-16.0, 22.0), (-8.0, 22.0), (-2.0, 22.0),
                   (30.0, -34.0), (36.0, -34.0), (30.0, -26.0), (36.0, -26.0), (6.0, -34.0), (18.0, -34.0), (-33.0, 27.0), (-33.0, 4.0)]:
        int_mb.box(tu - 0.85, tu + 0.85, tv - 0.22, tv + 0.22, Z_F2 - 0.345, Z_F2 - 0.308, "mullion_alum", face_mats={"top": None})
        int_mb.box(tu - 0.78, tu + 0.78, tv - 0.16, tv + 0.16, Z_F2 - 0.365, Z_F2 - 0.348, "led_warm", face_mats={"top": None})


# ============================================================================
# 9. MAIN BUILDER ORCHESTRATOR & 100% NATIVE INVISIBLE CYCLES LIGHTS
# ============================================================================
def build_fuse():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    imgs = build_packed_textures()
    mats = build_materials(imgs)

    ext_mb  = MeshBuilder("FUSE_Exterior_Brick_Panels", mats)
    roof_mb = MeshBuilder("FUSE_Roof_Courtyards_Penthouse", mats)
    glz_mb  = MeshBuilder("FUSE_Glazing_Storefronts", mats)
    int_mb  = MeshBuilder("FUSE_Interior_Slabs_Walls", mats)
    furn_mb = MeshBuilder("FUSE_Interior_Furnishings", mats)
    site_mb = MeshBuilder("FUSE_Site_Landscaping_Amenities", mats)

    build_exterior(ext_mb, roof_mb, glz_mb, int_mb, site_mb)
    build_interior(int_mb, furn_mb, glz_mb)

    for mb in (ext_mb, roof_mb, glz_mb, int_mb, furn_mb, site_mb):
        mb.finalize(coll)

    # 100% Native Invisible Cycles AREA Lights (0 bad visible lights!)
    lights = []
    def add_light(name, u, v, z, sx, sy, energy, col=(1.0, 0.96, 0.90)):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy; ld.energy = energy; ld.color = col
        lo = bpy.data.objects.new(name=name, object_data=ld)
        lo.location = W(u, v, z)
        lo.rotation_euler = (0.0, 0.0, THETA)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        coll.objects.link(lo)
        lights.append(lo)

    # 1. L1 Leasing Lobby, Clubhouse, Fitness Center & Retail Storefronts
    for tag, lu, lv, en in [
        ("Lobby_Desk",   -13.0, 32.5, 850), ("Lobby_Lounge",  -4.5, 33.8, 800),
        ("Lobby_Study",  -10.0, 21.0, 750), ("Lobby_Pool",   -19.0, 20.5, 650),
        ("Fitness_S",     32.5, -34.5, 820), ("Fitness_N",    32.5, -26.0, 780),
        ("CVS_NW",       -32.0, 28.0, 720), ("UBS_W",        -32.0, 4.0, 700),
        ("Subway_S",       5.5, -33.5, 680), ("JJ_S",         18.5, -33.5, 680),
        ("SW_Cafe",      -34.0, -32.0, 680),
    ]:
        add_light(f"L_F1_{tag}", lu, lv, Z_F2 - 0.65, 3.2, 2.4, en)

    # 2. L2, L3, L4, L5 Corridors & Furnished Showcase Apartment Suites
    for fl_n, z_fl, z_nx in [(2, Z_F2, Z_F3), (3, Z_F3, Z_F4), (4, Z_F4, Z_F5), (5, Z_F5, Z_ROOF)]:
        zl = z_nx - 0.50
        # Showcase SW Corner Penthouse Suite + South + North + East Courtyard + West Suites
        for tag, lu, lv, en in [
            ("SW_Liv",  -36.5, -36.0, 420), ("SW_Bed",  -33.0, -35.8, 300),
            ("S_Liv",   -12.5, -36.0, 420), ("S_Bed",    -6.5, -35.8, 300),
            ("N_Liv",   -18.5,  37.0, 400), ("E_Crt",    25.5,  -1.0, 400),
            ("Corr_N",    0.0,  32.5, 340), ("Corr_S",    0.0, -30.5, 340),
            ("Corr_W",  -29.5,   0.0, 340), ("Corr_E",   30.5,   0.0, 340),
        ]:
            add_light(f"L_F{fl_n}_{tag}", lu, lv, zl, 2.2, 1.8, en)
    # 2F Courtyard Study Lounge light
    add_light("L_F2_CrtLounge", 15.0, 28.0, Z_F3 - 0.50, 3.0, 2.0, 520)

    # 3. Stairwells & Below-Grade Garage B1/B2
    for z_st in (-4.2, -1.0, 2.8, 7.4, 10.7, 14.0, 17.5):
        add_light(f"L_StairSE_{int((z_st+10)*10)}", 26.4, -16.4, z_st, 1.8, 2.0, 340)
    for zb in (Z_B2 + 2.65, Z_B1 + 2.65):
        for gx, gy in [(-20.0, 0.0), (0.0, -16.0), (16.0, 16.0)]:
            add_light(f"L_Gar_{int(zb)}_{int(gx)}", gx, gy, zb, 3.2, 2.4, 480)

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
    build_fuse()
