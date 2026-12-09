"""
Second-pass museum-grade builder for R192 SAMARA (John E. and Catherine E. Christian House).
Asset ID: massing_samara_f6b8e61
Output:   modular/buildings/massing_samara_f6b8e61.blend
Sources:  Library of Congress HABS IN-247 (Sheets 1-16, 2020-2021), 2024 post-restoration
          photography (samara-house.org / Indiana Landmarks), Wikimedia/DPLA color photos,
          ESRI World Imagery z19 aerial, OSM way 1096999543.
"""
import bpy
import bmesh
import math
import os
import pathlib
import numpy as np
from mathutils import Vector, Matrix

ROOT = pathlib.Path(__file__).resolve().parents[2]
ID = "massing_samara_f6b8e61"
OUT_BLEND = ROOT / "modular" / "buildings" / f"{ID}.blend"

# Exact HABS Sheet 3 registration preserving campus-world coordinates of massing_samara_f6b8e61.blend
S = 0.04301157331136738
ANG = math.radians(-63.5)
UX, UY = math.cos(ANG), math.sin(ANG)
VX, VY = -math.sin(ANG), math.cos(ANG)
ANCHOR_X = -246.49671936035156
ANCHOR_Y = 1241.1124267578125


def px_to_x(px):
    return (px - 500.0) * S


def py_to_y(py):
    return (300.0 - py) * S


def to_world(lx, ly, z):
    return Vector((ANCHOR_X + UX * lx + VX * ly, ANCHOR_Y + UY * lx + VY * ly, z))


# Exact vertical datums (Z_min = 0.000 m; exact HABS Sheet 4-7 internal height differentials)
Z_GROUND = 0.000
Z_CARPORT = 0.060        # Brick driveway & lower entry walk
Z_LIVING = 0.100         # Sunken living room Cherokee red floor top
Z_MAIN = 0.659           # Main Entrance / Foyer / Dining / Kitchen / Bedrooms (+1'-10" = +0.559 m)
Z_LOW_SOFFIT = 2.685     # Lower roof soffit (Z_MAIN + 6'-7 3/4" = +2.026 m)
Z_LOW_TOP = 2.905        # Lower roof gravel surface
Z_UPPER_CEIL = 3.365     # Upper soaring living/dining ceiling
Z_UPPER_TOP = 3.567      # Upper roof gravel surface (Z_MAIN + 9'-6 1/2" = +2.908 m)
Z_CHIMNEY_BRICK = 5.041  # Central brick chimney top (Z_MAIN + 14'-4 1/2" = +4.382 m)
Z_CHIMNEY_CAP = 5.135    # Patinated copper chimney cap top

# Reset clean empty Blender scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = f"Building_{ID}"
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

asset_col = bpy.data.collections.new(f"Asset_{ID}")
scene.collection.children.link(asset_col)
asset_col["building_id"] = ID
asset_col["coordinate_frame"] = "Campus world geometry; identity direct-link placement retained; Z_min=0.000m"
asset_col["source"] = "HABS IN-247 Sheets 1-16 (LOC in0561); 2024 samara-house.org post-restoration photography; ESRI z19 aerial; OSM way 1096999543"


# =============================================================================
# 1. PROCEDURAL HIGH-RES RGBA TEXTURE GENERATION & PACKING (0 external paths)
# =============================================================================
def encode_png_rgba(arr_rgba):
    """Pure stdlib RGBA PNG encoder (zero external dependencies)."""
    import struct, zlib
    h, w, _ = arr_rgba.shape
    raw = b"".join(b"\x00" + arr_rgba[y].tobytes() for y in range(h))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")


def pack_np_image(name, arr_rgba, is_data=False):
    """Write RGBA PNG to temp dir, load via Blender's PNG loader so Cycles decodes 100%, pack in .blend."""
    import tempfile
    png_bytes = encode_png_rgba(arr_rgba)
    with tempfile.TemporaryDirectory() as td:
        tmp_path = os.path.join(td, f"{name}.png")
        with open(tmp_path, "wb") as f:
            f.write(png_bytes)
        img = bpy.data.images.load(tmp_path, check_existing=False)
        img.name = name
        img.colorspace_settings.name = "Non-Color" if is_data else "sRGB"
        img.pack()
        img.filepath_raw = f"//textures/{name}.png"
        for pf in img.packed_files:
            pf.filepath = f"//textures/{name}.png"
    return img


def make_textures():
    rng = np.random.default_rng(1956)
    tex = {}

    # 1. Attica Red Brick (512x512 seamless, 8 courses tall x 4 bricks wide -> 1.0m x 0.56m tile)
    W, H = 512, 512
    albedo = np.zeros((H, W, 4), dtype=np.uint8)
    bump = np.zeros((H, W, 4), dtype=np.uint8)
    courses = 8
    cols = 4
    ch = H // courses
    cw = W // cols
    # Deeply raked dark horizontal mortar (6 px), flush light-red-tan vertical mortar (3 px)
    albedo[:, :, :3] = [52, 34, 28]
    albedo[:, :, 3] = 255
    bump[:, :, :3] = 28
    bump[:, :, 3] = 255
    noise = rng.normal(0, 1.0, (H, W))
    for r in range(courses):
        y0 = r * ch + 5
        y1 = (r + 1) * ch - 3
        offset = (cw // 2) if (r % 2 == 1) else 0
        for c in range(cols + 1):
            x0 = (c * cw + offset) % W
            # subtle per-brick Attica terracotta variation
            br = int(np.clip(112 + rng.normal(0, 13), 78, 148))
            bg = int(np.clip(40 + rng.normal(0, 7), 24, 60))
            bb = int(np.clip(27 + rng.normal(0, 5), 16, 42))
            for dx in range(cw - 3):
                xx = (x0 + dx) % W
                n = noise[y0:y1, xx]
                albedo[y0:y1, xx, 0] = np.clip(br + n * 7.0, 0, 255)
                albedo[y0:y1, xx, 1] = np.clip(bg + n * 4.0, 0, 255)
                albedo[y0:y1, xx, 2] = np.clip(bb + n * 3.0, 0, 255)
                bump[y0:y1, xx, 0] = np.clip(215 + n * 14.0, 120, 255)
                bump[y0:y1, xx, 1] = bump[y0:y1, xx, 0]
                bump[y0:y1, xx, 2] = bump[y0:y1, xx, 0]
            # Flush vertical mortar (slightly raised compared to raked horizontal!)
            for dx in range(cw - 3, cw):
                xx = (x0 + dx) % W
                albedo[y0:y1, xx, :3] = [94, 52, 40]
                bump[y0:y1, xx, :3] = 178
    tex["brick_col"] = pack_np_image("samara_attica_brick_albedo", albedo, False)
    tex["brick_bmp"] = pack_np_image("samara_attica_brick_bump", bump, True)

    # 2. Philippine Mahogany (512x512 straight-grain quarter-sawn honey-amber mahogany!)
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W]
    grain = (
        np.sin(yy * 0.34 + np.sin(xx * 0.006) * 0.65) * 0.42
        + np.sin(yy * 1.15 + np.cos(xx * 0.012) * 0.35) * 0.28
        + rng.normal(0, 0.16, (H, W))
    )
    m_col = np.zeros((H, W, 4), dtype=np.uint8)
    m_col[:, :, 0] = np.clip(144 + grain * 14, 92, 188)
    m_col[:, :, 1] = np.clip(74 + grain * 9, 44, 114)
    m_col[:, :, 2] = np.clip(31 + grain * 5, 16, 56)
    m_col[:, :, 3] = 255
    m_bmp = np.zeros((H, W, 4), dtype=np.uint8)
    bv = np.clip(128 + grain * 18, 0, 255).astype(np.uint8)
    m_bmp[:, :, 0] = m_bmp[:, :, 1] = m_bmp[:, :, 2] = bv
    m_bmp[:, :, 3] = 255
    tex["mahog_col"] = pack_np_image("samara_mahogany_albedo", m_col, False)
    tex["mahog_bmp"] = pack_np_image("samara_mahogany_bump", m_bmp, True)

    # 3. Horizontal Philippine Mahogany Board-and-Batten Paneling (4 recessed horizontal grooves)
    mb_col = m_col.copy()
    mb_bmp = m_bmp.copy()
    for row_y in [0, 128, 256, 384]:
        mb_col[row_y:row_y + 10, :, :3] = (mb_col[row_y:row_y + 10, :, :3] * 0.35).astype(np.uint8)
        mb_bmp[row_y:row_y + 10, :, :3] = 22
    tex["batten_col"] = pack_np_image("samara_mahogany_batten_albedo", mb_col, False)
    tex["batten_bmp"] = pack_np_image("samara_mahogany_batten_bump", mb_bmp, True)

    # 4. Patinated Verdigris Copper Fascia (512x512 mottled sea-green + vertical streaks)
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W]
    streak = (
        np.sin(xx * 0.09) * 0.35
        + np.sin(xx * 0.27 + yy * 0.015) * 0.25
        + np.cos(yy * 0.04 + xx * 0.03) * 0.25
        + rng.normal(0, 0.22, (H, W))
    )
    c_col = np.zeros((H, W, 4), dtype=np.uint8)
    c_col[:, :, 0] = np.clip(58 + streak * 24, 28, 115)
    c_col[:, :, 1] = np.clip(124 + streak * 28, 72, 175)
    c_col[:, :, 2] = np.clip(104 + streak * 22, 60, 152)
    c_col[:, :, 3] = 255
    c_rgh = np.zeros((H, W, 4), dtype=np.uint8)
    rv = np.clip(125 - streak * 28, 75, 195).astype(np.uint8)
    c_rgh[:, :, 0] = c_rgh[:, :, 1] = c_rgh[:, :, 2] = rv
    c_rgh[:, :, 3] = 255
    tex["copper_col"] = pack_np_image("samara_copper_patina_albedo", c_col, False)
    tex["copper_rgh"] = pack_np_image("samara_copper_patina_rough", c_rgh, True)

    # 5. Cherokee Red 4'-0" Scored Concrete Floor (512x512 = 1.219m x 1.219m tile)
    W, H = 512, 512
    mottle = np.sin(xx * 0.03) * np.cos(yy * 0.03) * 8.0 + rng.normal(0, 4.0, (H, W))
    f_col = np.zeros((H, W, 4), dtype=np.uint8)
    f_col[:, :, 0] = np.clip(124 + mottle, 88, 156)
    f_col[:, :, 1] = np.clip(43 + mottle * 0.45, 26, 62)
    f_col[:, :, 2] = np.clip(29 + mottle * 0.35, 16, 46)
    f_col[:, :, 3] = 255
    f_bmp = np.full((H, W, 4), 210, dtype=np.uint8)
    f_bmp[:, :, 3] = 255
    # Crisp 4-foot grid score joints along borders
    f_col[:5, :, :3] = [66, 24, 18]
    f_col[:, :5, :3] = [66, 24, 18]
    f_bmp[:5, :, :3] = 45
    f_bmp[:, :5, :3] = 45
    tex["cherokee_col"] = pack_np_image("samara_cherokee_concrete_albedo", f_col, False)
    tex["cherokee_bmp"] = pack_np_image("samara_cherokee_concrete_bump", f_bmp, True)

    # 6. Golden-Ochre Wool Carpet (512x512)
    W, H = 512, 512
    pile = rng.normal(0, 11.0, (H, W)) + np.sin(xx * 0.9) * 3.0 + np.cos(yy * 0.9) * 3.0
    g_col = np.zeros((H, W, 4), dtype=np.uint8)
    g_col[:, :, 0] = np.clip(186 + pile, 130, 224)
    g_col[:, :, 1] = np.clip(154 + pile * 0.85, 105, 192)
    g_col[:, :, 2] = np.clip(64 + pile * 0.5, 36, 98)
    g_col[:, :, 3] = 255
    g_bmp = np.zeros((H, W, 4), dtype=np.uint8)
    gb = np.clip(128 + pile * 4.5, 0, 255).astype(np.uint8)
    g_bmp[:, :, 0] = g_bmp[:, :, 1] = g_bmp[:, :, 2] = gb
    g_bmp[:, :, 3] = 255
    tex["carpet_col"] = pack_np_image("samara_gold_carpet_albedo", g_col, False)
    tex["carpet_bmp"] = pack_np_image("samara_gold_carpet_bump", g_bmp, True)

    # 7. Chartreuse / Lime Mid-Century Woven Tweed Upholstery (256x256)
    W, H = 256, 256
    yy2, xx2 = np.mgrid[0:H, 0:W]
    weave = ((xx2 % 4 < 2).astype(np.float32) - (yy2 % 4 < 2).astype(np.float32)) * 10.0 + rng.normal(0, 6.0, (H, W))
    l_col = np.zeros((H, W, 4), dtype=np.uint8)
    l_col[:, :, 0] = np.clip(112 + weave, 72, 152)
    l_col[:, :, 1] = np.clip(144 + weave, 98, 184)
    l_col[:, :, 2] = np.clip(28 + weave * 0.4, 12, 58)
    l_col[:, :, 3] = 255
    tex["lime_col"] = pack_np_image("samara_lime_tweed_albedo", l_col, False)

    # 8. White Marble-Chip Flat Roof Gravel (512x512)
    W, H = 512, 512
    peb = rng.normal(0, 18.0, (H, W))
    r_col = np.zeros((H, W, 4), dtype=np.uint8)
    r_col[:, :, 0] = np.clip(192 + peb, 130, 238)
    r_col[:, :, 1] = np.clip(190 + peb, 128, 236)
    r_col[:, :, 2] = np.clip(178 + peb, 118, 226)
    r_col[:, :, 3] = 255
    r_bmp = np.zeros((H, W, 4), dtype=np.uint8)
    rb = np.clip(128 + peb * 4.0, 0, 255).astype(np.uint8)
    r_bmp[:, :, 0] = r_bmp[:, :, 1] = r_bmp[:, :, 2] = rb
    r_bmp[:, :, 3] = 255
    tex["gravel_col"] = pack_np_image("samara_marble_gravel_albedo", r_col, False)
    tex["gravel_bmp"] = pack_np_image("samara_marble_gravel_bump", r_bmp, True)

    # 9. Brick Driveway Pavers (512x512)
    W, H = 512, 512
    pv = np.full((H, W, 4), 255, dtype=np.uint8)
    pv[:, :, :3] = [110, 92, 82]
    for r in range(16):
        y0, y1 = r * 32 + 2, (r + 1) * 32 - 2
        off = 32 if (r % 2) else 0
        for c in range(9):
            x0 = (c * 64 + off) % W
            pr = int(np.clip(154 + rng.normal(0, 14), 115, 190))
            pg = int(np.clip(82 + rng.normal(0, 9), 58, 112))
            pb = int(np.clip(66 + rng.normal(0, 8), 44, 92))
            for dx in range(60):
                pv[y0:y1, (x0 + dx) % W, :3] = [pr, pg, pb]
    tex["paver_col"] = pack_np_image("samara_brick_paver_albedo", pv, False)

    # 10. Iconic 1994 Aris Georges Woven Samara Living Room Rug (1024x512 custom artwork!)
    W, H = 1024, 512
    rug = np.zeros((H, W, 4), dtype=np.uint8)
    rug[:, :, 0] = 204
    rug[:, :, 1] = 192
    rug[:, :, 2] = 172
    rug[:, :, 3] = 255
    # Subtle woven noise
    rn = rng.normal(0, 5.0, (H, W))
    for k in range(3):
        rug[:, :, k] = np.clip(rug[:, :, k].astype(np.float32) + rn, 0, 255).astype(np.uint8)
    # Dark outer border lines
    rug[12:18, 16:W - 16, :3] = [108, 92, 74]
    rug[H - 18:H - 12, 16:W - 16, :3] = [108, 92, 74]
    rug[12:H - 12, 16:22, :3] = [108, 92, 74]
    rug[12:H - 12, W - 22:W - 16, :3] = [108, 92, 74]
    # Repeating dynamic winged-seed Samara chevrons along center spine (matching wp_05 & Daguerre 10.24-67)
    yy_r, xx_r = np.mgrid[0:H, 0:W]
    palette = [
        (194, 142, 42),  # ochre gold
        (158, 62, 34),   # Cherokee terracotta
        (98, 134, 48),   # olive lime
        (68, 98, 118),   # slate turquoise
        (54, 46, 40),    # charcoal accent
    ]
    for k in range(8):
        cx = 110 + k * 112
        cy = H // 2 + (18 if k % 2 == 0 else -18)
        # Upper diagonal wing triangle
        u = xx_r - cx
        v = yy_r - cy
        wing1 = (u > -42) & (u < 68) & (v > -96 + 0.72 * (u + 42)) & (v < -10 + 0.18 * (u + 42))
        wing2 = (u > -34) & (u < 54) & (v > 12 - 0.15 * (u + 34)) & (v < 92 - 0.68 * (u + 34))
        c1 = palette[k % len(palette)]
        c2 = palette[(k + 2) % len(palette)]
        rug[wing1, 0], rug[wing1, 1], rug[wing1, 2] = c1
        rug[wing2, 0], rug[wing2, 1], rug[wing2, 2] = c2
        # Crisp dark geometric outline stripe
        edge1 = (u > -46) & (u < 72) & (np.abs(v - (-96 + 0.72 * (u + 42))) < 4.5)
        edge2 = (u > -38) & (u < 58) & (np.abs(v - (92 - 0.68 * (u + 34))) < 4.5)
        rug[edge1 | edge2, :3] = [44, 38, 34]
    tex["samara_rug"] = pack_np_image("samara_aris_georges_rug", rug, False)

    # 11. 4-Panel Japanese Gold-Leaf Chrysanthemum Folding Screen (Dining Room, 1024x512)
    W, H = 1024, 512
    scr = np.zeros((H, W, 4), dtype=np.uint8)
    yy_s, xx_s = np.mgrid[0:H, 0:W]
    gold_grad = np.sin(xx_s * 0.008) * 10.0 + np.cos(yy_s * 0.01) * 8.0 + rng.normal(0, 4.0, (H, W))
    scr[:, :, 0] = np.clip(164 + gold_grad, 118, 205)
    scr[:, :, 1] = np.clip(138 + gold_grad * 0.85, 96, 178)
    scr[:, :, 2] = np.clip(84 + gold_grad * 0.55, 56, 118)
    scr[:, :, 3] = 255
    # 3 vertical panel fold seams
    for px in [256, 512, 768]:
        scr[:, px - 3:px + 3, :3] = [52, 42, 30]
    # Painted foliage branches & white/cream chrysanthemum blossoms across panels 2-4
    blossoms = [
        (380, 170, 26), (430, 220, 22), (480, 145, 28), (535, 250, 24),
        (595, 200, 30), (655, 290, 22), (720, 340, 26), (800, 310, 28),
        (865, 360, 24), (620, 355, 20), (455, 310, 22), (760, 255, 20),
    ]
    for bx, by, br in blossoms:
        # Dark olive foliage cluster beneath blossom
        fol = ((xx_s - bx - 12) ** 2 + (yy_s - by - 22) ** 2) < (br * 1.35) ** 2
        scr[fol, 0], scr[fol, 1], scr[fol, 2] = 68, 72, 46
        # Cream-white flower petals
        flw = ((xx_s - bx) ** 2 + (yy_s - by) ** 2) < (br * 0.82) ** 2
        scr[flw, 0], scr[flw, 1], scr[flw, 2] = 232, 224, 200
        ctr = ((xx_s - bx) ** 2 + (yy_s - by) ** 2) < (br * 0.28) ** 2
        scr[ctr, 0], scr[ctr, 1], scr[ctr, 2] = 198, 154, 62
    tex["jp_screen"] = pack_np_image("samara_japanese_screen", scr, False)

    # 12. Frank Lloyd Wright F. Schumacher Geometric Table Runner (512x256)
    W, H = 512, 256
    run = np.zeros((H, W, 4), dtype=np.uint8)
    run[:, :, :3] = [174, 128, 92]
    run[:, :, 3] = 255
    for i in range(4):
        x0 = i * 128
        run[24:232, x0 + 14:x0 + 62, :3] = [56, 108, 152]   # cobalt blue block
        run[48:208, x0 + 62:x0 + 114, :3] = [158, 68, 48]   # terracotta red block
        run[96:160, x0 + 28:x0 + 98, :3] = [202, 162, 74]   # ochre accent
        run[18:24, x0:x0 + 128, :3] = [48, 36, 28]
        run[232:238, x0:x0 + 128, :3] = [48, 36, 28]
    tex["runner"] = pack_np_image("samara_schumacher_runner", run, False)

    return tex


TEX = make_textures()


# =============================================================================
# 2. PBR MATERIALS (Packed RGBA Textures + Non-TIR Architectural Glazing)
# =============================================================================
def make_pbr_mat(name, base_rgba=(0.5, 0.5, 0.5, 1.0), rough=0.5, metal=0.0,
                 col_img=None, bmp_img=None, rgh_img=None, bmp_str=0.25, emission=None, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = base_rgba
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emit_str
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if col_img or bmp_img or rgh_img:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        if col_img:
            n_col = nt.nodes.new("ShaderNodeTexImage")
            n_col.image = col_img
            nt.links.new(tc.outputs["UV"], n_col.inputs["Vector"])
            nt.links.new(n_col.outputs["Color"], bsdf.inputs["Base Color"])
        if rgh_img:
            n_rgh = nt.nodes.new("ShaderNodeTexImage")
            n_rgh.image = rgh_img
            nt.links.new(tc.outputs["UV"], n_rgh.inputs["Vector"])
            nt.links.new(n_rgh.outputs["Color"], bsdf.inputs["Roughness"])
        if bmp_img:
            n_bmp = nt.nodes.new("ShaderNodeTexImage")
            n_bmp.image = bmp_img
            nt.links.new(tc.outputs["UV"], n_bmp.inputs["Vector"])
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bmp_str
            bump.inputs["Distance"].default_value = 0.012
            nt.links.new(n_bmp.outputs["Color"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_non_tir_glass(name, tint=(0.88, 0.94, 0.92, 1.0), rough=0.04, refl=0.14):
    """Thin-sheet non-TIR architectural glazing (Transparent + Glossy + LightPath Shadow bypass)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (tint[0], tint[1], tint[2], 0.25)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = tint
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.95, 0.98, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = rough
    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    mix_vis.inputs["Fac"].default_value = refl
    nt.links.new(trans.outputs["BSDF"], mix_vis.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_vis.inputs[2])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_vis.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


MAT = {
    "brick": make_pbr_mat("Samara_Attica_Brick", (0.42, 0.14, 0.09, 1), 0.78, 0.0, TEX["brick_col"], TEX["brick_bmp"], None, 0.35),
    "mahogany": make_pbr_mat("Samara_Philippine_Mahogany", (0.48, 0.24, 0.10, 1), 0.36, 0.0, TEX["mahog_col"], TEX["mahog_bmp"], None, 0.14),
    "batten": make_pbr_mat("Samara_Mahogany_BoardBatten", (0.46, 0.22, 0.09, 1), 0.38, 0.0, TEX["batten_col"], TEX["batten_bmp"], None, 0.28),
    "copper": make_pbr_mat("Samara_Verdigris_Copper", (0.18, 0.44, 0.36, 1), 0.48, 0.58, TEX["copper_col"], None, TEX["copper_rgh"], 0.0),
    "cherokee": make_pbr_mat("Samara_Cherokee_Concrete", (0.44, 0.15, 0.09, 1), 0.34, 0.0, TEX["cherokee_col"], TEX["cherokee_bmp"], None, 0.18),
    "carpet": make_pbr_mat("Samara_Gold_Wool_Carpet", (0.68, 0.56, 0.22, 1), 0.90, 0.0, TEX["carpet_col"], TEX["carpet_bmp"], None, 0.22),
    "plaster": make_pbr_mat("Samara_Warm_Plaster", (0.83, 0.76, 0.64, 1), 0.85, 0.0),
    "gravel": make_pbr_mat("Samara_White_Marble_Gravel", (0.74, 0.73, 0.68, 1), 0.92, 0.0, TEX["gravel_col"], TEX["gravel_bmp"], None, 0.30),
    "paver": make_pbr_mat("Samara_Driveway_Brick_Paver", (0.52, 0.26, 0.20, 1), 0.82, 0.0, TEX["paver_col"], TEX["brick_bmp"], None, 0.22),
    "glass": make_non_tir_glass("Samara_Glass_Clear", (0.90, 0.96, 0.94, 1.0), 0.03, 0.14),
    "glass_frosted": make_non_tir_glass("Samara_Glass_Frosted", (0.92, 0.93, 0.91, 1.0), 0.35, 0.28),
    "lime": make_pbr_mat("Samara_Chartreuse_Tweed", (0.38, 0.52, 0.10, 1), 0.86, 0.0, TEX["lime_col"], TEX["carpet_bmp"], None, 0.12),
    "ochre": make_pbr_mat("Samara_Ochre_Fabric", (0.72, 0.48, 0.12, 1), 0.84, 0.0, None, TEX["carpet_bmp"], None, 0.10),
    "orange": make_pbr_mat("Samara_BurntOrange_Fabric", (0.68, 0.26, 0.08, 1), 0.84, 0.0),
    "magenta": make_pbr_mat("Samara_Magenta_Pillow", (0.62, 0.09, 0.36, 1), 0.82, 0.0),
    "oatmeal": make_pbr_mat("Samara_Oatmeal_Drapery", (0.76, 0.70, 0.57, 1), 0.88, 0.0),
    "rug": make_pbr_mat("Samara_ArisGeorges_Rug", (0.76, 0.71, 0.62, 1), 0.92, 0.0, TEX["samara_rug"], TEX["carpet_bmp"], None, 0.14),
    "jp_screen": make_pbr_mat("Samara_Japanese_Floral_Screen", (0.66, 0.54, 0.34, 1), 0.52, 0.12, TEX["jp_screen"]),
    "runner": make_pbr_mat("Samara_Schumacher_Runner", (0.64, 0.44, 0.30, 1), 0.82, 0.0, TEX["runner"]),
    "dark_iron": make_pbr_mat("Samara_Wrought_Iron", (0.07, 0.07, 0.07, 1), 0.45, 0.85),
    "bronze": make_pbr_mat("Samara_Aged_Bronze", (0.36, 0.28, 0.18, 1), 0.38, 0.82),
    "stainless": make_pbr_mat("Samara_Stainless_Chrome", (0.78, 0.80, 0.82, 1), 0.18, 0.92),
    "porcelain": make_pbr_mat("Samara_Porcelain_White", (0.93, 0.92, 0.89, 1), 0.16, 0.0),
    "tile": make_pbr_mat("Samara_Bath_Ceramic_Tile", (0.84, 0.79, 0.70, 1), 0.24, 0.0),
    "stone": make_pbr_mat("Samara_Limestone_Plinth", (0.58, 0.55, 0.49, 1), 0.84, 0.0),
    "soil": make_pbr_mat("Samara_Planter_Mulch", (0.14, 0.10, 0.07, 1), 0.95, 0.0),
    "foliage": make_pbr_mat("Samara_Woodland_Foliage", (0.14, 0.30, 0.10, 1), 0.72, 0.0),
    "firebox": make_pbr_mat("Samara_Firebox_Soot", (0.04, 0.03, 0.025, 1), 0.95, 0.0),
    "fire_glow": make_pbr_mat("Samara_Ember_Glow", (0.95, 0.28, 0.06, 1), 0.6, 0.0, emission=(1.0, 0.32, 0.05, 1.0), emit_str=6.5),
    "lamp_glow": make_pbr_mat("Samara_Warm_Lamp_Shade", (0.98, 0.82, 0.66, 1), 0.4, 0.0, emission=(1.0, 0.82, 0.56, 1.0), emit_str=4.2),
    "ceil_glow": make_pbr_mat("Samara_Recessed_Lens", (0.98, 0.92, 0.80, 1), 0.2, 0.0, emission=(1.0, 0.90, 0.72, 1.0), emit_str=3.5),
    "mirror": make_pbr_mat("Samara_Mirror", (0.92, 0.94, 0.95, 1), 0.02, 1.0),
    "turq_post": make_pbr_mat("Samara_Turquoise_Post_Band", (0.14, 0.48, 0.46, 1), 0.42, 0.10),
    "red_candle": make_pbr_mat("Samara_Red_Candle", (0.64, 0.08, 0.08, 1), 0.35, 0.0),
    "book_blue": make_pbr_mat("Samara_Book_Navy", (0.12, 0.20, 0.36, 1), 0.75, 0.0),
    "book_green": make_pbr_mat("Samara_Book_Forest", (0.14, 0.30, 0.18, 1), 0.75, 0.0),
    "book_red": make_pbr_mat("Samara_Book_Crimson", (0.48, 0.12, 0.10, 1), 0.75, 0.0),
    "book_tan": make_pbr_mat("Samara_Book_Linen", (0.72, 0.64, 0.48, 1), 0.78, 0.0),
}


# =============================================================================
# 3. CLEAN SAT-SAFE GEOMETRY BUILDER WITH METRIC BOX UVS
# =============================================================================
class MeshGroup:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_idx = {}

    def _midx(self, mat_key):
        m = MAT[mat_key] if isinstance(mat_key, str) else mat_key
        if m.name not in self.mat_idx:
            self.mat_idx[m.name] = len(self.mat_list)
            self.mat_list.append(m)
        return self.mat_idx[m.name]

    def _assign_uv(self, face, local_pts, uv_scale=(1.0, 1.0), uv_fit=False):
        if uv_fit and len(local_pts) == 4:
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
            for lp, uv in zip(face.loops, uvs):
                lp[self.uv_layer].uv = uv
            return
        # Box projection in local architectural coordinates (lx, ly, z) so brick courses are always dead-horizontal!
        v0, v1, v2 = local_pts[0], local_pts[1], local_pts[2]
        n = (v1 - v0).cross(v2 - v0)
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        su, sv = uv_scale
        for lp, p in zip(face.loops, local_pts):
            if az >= ax and az >= ay:
                lp[self.uv_layer].uv = (p.x / su, p.y / sv)
            elif ax >= ay:
                lp[self.uv_layer].uv = (p.y / su, p.z / sv)
            else:
                lp[self.uv_layer].uv = (p.x / su, p.z / sv)

    def add_face_local(self, pts_local, mat_key, uv_scale=(1.0, 1.0), uv_fit=False):
        vecs = [Vector(p) for p in pts_local]
        bverts = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in vecs]
        try:
            f = self.bm.faces.new(bverts)
            f.material_index = self._midx(mat_key)
            self._assign_uv(f, vecs, uv_scale, uv_fit)
            return f
        except ValueError:
            return None

    def add_box(self, x0, y0, z0, x1, y1, z1, mat_key, uv_scale=None, mat_top=None, mat_bot=None):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        if uv_scale is None:
            if mat_key == "brick":
                uv_scale = (1.0, 0.56)
            elif mat_key == "cherokee":
                uv_scale = (1.2192, 1.2192)
            elif mat_key == "batten":
                uv_scale = (1.2, 0.85)
            elif mat_key == "copper":
                uv_scale = (0.8, 0.8)
            else:
                uv_scale = (1.0, 1.0)
        c = [
            Vector((x0, y0, z0)), Vector((x1, y0, z0)), Vector((x1, y1, z0)), Vector((x0, y1, z0)),
            Vector((x0, y0, z1)), Vector((x1, y0, z1)), Vector((x1, y1, z1)), Vector((x0, y1, z1)),
        ]
        bv = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in c]
        faces_idx = [
            ((3, 2, 1, 0), mat_bot or mat_key),
            ((4, 5, 6, 7), mat_top or mat_key),
            ((0, 1, 5, 4), mat_key),
            ((1, 2, 6, 5), mat_key),
            ((2, 3, 7, 6), mat_key),
            ((3, 0, 4, 7), mat_key),
        ]
        for idxs, mk in faces_idx:
            try:
                f = self.bm.faces.new([bv[k] for k in idxs])
                f.material_index = self._midx(mk)
                self._assign_uv(f, [c[k] for k in idxs], uv_scale)
            except ValueError:
                pass

    def add_cyl(self, cx, cy, z0, z1, rad, mat_key, segs=16, r_top=None):
        if r_top is None:
            r_top = rad
        if z1 <= z0 + 1e-5:
            return
        bot = [Vector((cx + rad * math.cos(2 * math.pi * i / segs), cy + rad * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        top = [Vector((cx + r_top * math.cos(2 * math.pi * i / segs), cy + r_top * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        vb = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in bot]
        vt = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in top]
        midx = self._midx(mat_key)
        f_bot = self.bm.faces.new(list(reversed(vb)))
        f_bot.material_index = midx
        self._assign_uv(f_bot, list(reversed(bot)))
        f_top = self.bm.faces.new(vt)
        f_top.material_index = midx
        self._assign_uv(f_top, top)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = midx
            self._assign_uv(fs, [bot[i], bot[j], top[j], top[i]])

    def add_prism(self, poly2d, z0, z1, mat_key, mat_top=None, mat_bot=None, uv_scale=(1.0, 1.0)):
        area = sum(poly2d[i][0] * poly2d[(i + 1) % len(poly2d)][1] - poly2d[(i + 1) % len(poly2d)][0] * poly2d[i][1] for i in range(len(poly2d)))
        pts = list(poly2d) if area > 0 else list(reversed(poly2d))
        bot = [Vector((p[0], p[1], z0)) for p in pts]
        top = [Vector((p[0], p[1], z1)) for p in pts]
        vb = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in bot]
        vt = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in top]
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = self._midx(mat_bot or mat_key)
        self._assign_uv(fb, list(reversed(bot)), uv_scale)
        ft = self.bm.faces.new(vt)
        ft.material_index = self._midx(mat_top or mat_key)
        self._assign_uv(ft, top, uv_scale)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = self._midx(mat_key)
            self._assign_uv(fs, [bot[i], bot[j], top[j], top[i]], uv_scale)

    def add_artwork_panel(self, x0, y0, z0, x1, y1, z1, mat_key, face_dir):
        """Add thin framed artwork/rug manifold box where the front face maps UV 0..1 cleanly."""
        c = [
            Vector((x0, y0, z0)), Vector((x1, y0, z0)), Vector((x1, y1, z0)), Vector((x0, y1, z0)),
            Vector((x0, y0, z1)), Vector((x1, y0, z1)), Vector((x1, y1, z1)), Vector((x0, y1, z1)),
        ]
        bv = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in c]
        specs = [
            ("-Z", (3, 2, 1, 0)),
            ("+Z", (4, 5, 6, 7)),
            ("-Y", (0, 1, 5, 4)),
            ("+X", (1, 2, 6, 5)),
            ("+Y", (2, 3, 7, 6)),
            ("-X", (3, 0, 4, 7)),
        ]
        for fd, idxs in specs:
            f = self.bm.faces.new([bv[k] for k in idxs])
            f.material_index = self._midx(mat_key if fd == face_dir else "mahogany")
            self._assign_uv(f, [c[k] for k in idxs], uv_fit=(fd == face_dir))

    def finalize(self):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        asset_col.objects.link(ob)
        ob["building_id"] = ID
        return ob


# Instantiate cleanly grouped architectural & furniture mesh containers
G_SLABS = MeshGroup("Samara_Foundations_Slabs_Terraces")
G_BRICK = MeshGroup("Samara_Exterior_Brick_Walls")
G_GLAZE = MeshGroup("Samara_Windows_Doors_Glazing")
G_ROOFS = MeshGroup("Samara_Roofs_Soffits_Pergola")
G_COPPER = MeshGroup("Samara_Copper_Fascia_And_Chimney")
G_CLERE = MeshGroup("Samara_Clerestory_Samara_Motif")
G_EXTACC = MeshGroup("Samara_Exterior_Accessories")
G_INT_ARCH = MeshGroup("Samara_Interior_Partitions_Woodwork")
G_INT_PUB = MeshGroup("Samara_Interior_Living_Dining_Furniture")
G_INT_KIT = MeshGroup("Samara_Interior_Kitchen_Utility")
G_INT_PRIV = MeshGroup("Samara_Interior_Bedrooms_Study_Baths")

# =============================================================================
# 4. KEY LOCAL ARCHITECTURAL COORDINATES (EXACT HABS SHEET 3 METRIC GRID)
# =============================================================================
X_GUEST_W = px_to_x(206)     # -12.645
X_GUEST_IN = px_to_x(240)    # -11.183
X_STUDY_W = px_to_x(267)     # -10.022
X_MSTR_W = px_to_x(298)      # -8.688
X_CAR_W = px_to_x(310)       # -8.172
X_CRIB_W = px_to_x(322)      # -7.656
X_BATH_W = px_to_x(382)      # -5.075
X_CRIB_E = px_to_x(417)      # -3.570
X_UP_W = px_to_x(425)        # -3.226
X_CORE_W = px_to_x(438)      # -2.667 (Dining W wall, Master/Kitchen divider, Carport E edge)
X_FIRE_W = px_to_x(500)      #  0.000
X_FIRE_BACK = px_to_x(514)   # +0.602
X_LIV_W = px_to_x(528)       # +1.204
X_ENTRY_E = px_to_x(548)     # +2.065 (Foyer east brick return -> Living 3-slot wall start)
X_DINE_E = px_to_x(582)      # +3.527 (Dining east glass wall -> Living NE glass start)
X_UP_JOG = px_to_x(594)      # +4.043
X_LIV_E = px_to_x(727)       # +9.764 (Living mitered glass corner)
X_LIV_BRK_E = px_to_x(755)   # +10.968 (Living 3-slot wall east end & SE brick return)
X_UP_E = px_to_x(768)        # +11.527 (Upper roof SE overhang)
X_TERR_E = px_to_x(813)      # +13.463 (Garden terrace outer SE brick parapet)
X_PERG_E = px_to_x(827)      # +14.065 (Lower roof / pergola outer SE overhang)

Y_CAR_S = py_to_y(584)       # -12.215 (Carport outer SW edge & Tool Crib SW wall)
Y_CRIB_N = py_to_y(550)      # -10.753 (Tool Crib NE wall w/ door)
Y_ENT_WALK = py_to_y(438)    # -5.936  (Entry terrace outer walk edge)
Y_LOW_SW = py_to_y(397)      # -4.172  (Lower roof Study/Entry SW overhang)
Y_FRONT = py_to_y(383)       # -3.570  (Study & Entry SW glass line)
Y_UP_SW = py_to_y(370)       # -3.011  (Upper roof SW overhang)
Y_LIV_SW = py_to_y(357)      # -2.452  (Living 3-slot brick wall!)
Y_SOFA_N = py_to_y(318)      # -0.774  (Upper Sofa Gallery edge -> 3 steps down to Sunken Living)
Y_GUEST_S = py_to_y(310)     # -0.430  (Guest bedroom SW wall)
Y_LIV_RET = py_to_y(281)     # +0.817  (Living SE brick return end -> glass starts)
Y_HALL_N = py_to_y(274)      # +1.118  (Hallway north wall)
Y_FIRE_N = py_to_y(241)      # +2.538  (Fireplace north return)
Y_GUEST_N = py_to_y(220)     # +3.441  (Guest bedroom NE wall)
Y_BACK = py_to_y(190)        # +4.731  (Master NE wall & Living ENE glass doors!)
Y_LOW_NE = py_to_y(177)      # +5.290  (Lower roof Master overhang & Upper roof Living NE edge)
Y_TERR_N = py_to_y(118)      # +7.828  (Garden terrace NE brick parapet)
Y_DINE_N = py_to_y(106)      # +8.344  (Dining room NE brick wall & Pergola outer edge!)
Y_UP_NE = py_to_y(94)        # +8.860  (Upper roof Dining NE overhang)

W_BRK = 0.28  # Standard Attica brick exterior wall thickness (11 in cavity brick)

# =============================================================================
# 5. FOUNDATIONS, FLOOR SLABS, EXTERIOR STEPS, CARPORT & TERRACES (Z >= 0.000)
# =============================================================================
# 5A. Carport brick-paved driveway slab (Z = 0.000..0.060)
G_SLABS.add_box(X_CAR_W, Y_CAR_S, Z_GROUND, X_CORE_W, Y_ENT_WALK, Z_CARPORT, "paver", (1.2, 1.2))
# Brick paver approach connecting carport to entry walk (terminates cleanly at step start Y_LOW_SW - 0.56!)
G_SLABS.add_box(X_STUDY_W, Y_ENT_WALK, Z_GROUND, X_CORE_W, Y_LOW_SW - 0.56, Z_CARPORT, "paver", (1.2, 1.2))
# West approach extension beside steps (X_STUDY_W..X_BATH_W+0.30, Y_LOW_SW-0.56..Y_LOW_SW+0.52)
G_SLABS.add_box(X_STUDY_W, Y_LOW_SW - 0.56, Z_GROUND, X_BATH_W + 0.30, Y_LOW_SW + 0.52, Z_CARPORT, "paver", (1.2, 1.2))
# Entry lower terrace Cherokee red concrete apron (Z = 0.000..0.100)
G_SLABS.add_box(X_CORE_W, Y_ENT_WALK, Z_GROUND, X_DINE_E + 2.2, Y_LOW_SW - 0.56, Z_LIVING, "cherokee")
# 3 crisp Cherokee red exterior entry steps rising cleanly from Z_LIVING (0.100) to Z_MAIN (0.659)
step_h = (Z_MAIN - Z_LIVING) / 3.0
for s_i in range(3):
    sy0 = Y_LOW_SW - 0.56 + s_i * 0.36
    sy1 = sy0 + 0.36
    sz1 = Z_LIVING + (s_i + 1) * step_h
    G_SLABS.add_box(X_BATH_W + 0.30, sy0, Z_GROUND, X_ENTRY_E + 1.80, sy1, sz1, "cherokee")
# Upper entry landing platform flush with Foyer (Z = 0.000..Z_MAIN)
G_SLABS.add_box(X_STUDY_W, Y_LOW_SW + 0.52, Z_GROUND, X_ENTRY_E - W_BRK, Y_FRONT, Z_MAIN, "cherokee")

# 5B. Main house structural slab at Z_MAIN (inset cleanly inside exterior brick foundation walls -> 0 SAT overlap!)
# Guest Bedroom slab
G_SLABS.add_box(X_GUEST_W + W_BRK, Y_GUEST_S, Z_GROUND, X_GUEST_IN - W_BRK, Y_GUEST_N - W_BRK, Z_MAIN, "cherokee")
# Guest east strip + Study + Hall + Master + Baths slab
G_SLABS.add_box(X_GUEST_IN - W_BRK, Y_GUEST_S, Z_GROUND, X_GUEST_IN, Y_GUEST_N - W_BRK, Z_MAIN, "cherokee")
G_SLABS.add_box(X_GUEST_IN, Y_GUEST_S, Z_GROUND, X_CORE_W, Y_BACK - W_BRK, Z_MAIN, "cherokee")
G_SLABS.add_box(X_STUDY_W, Y_FRONT, Z_GROUND, X_CORE_W, Y_GUEST_S, Z_MAIN, "cherokee")
# Foyer + Utility + Kitchen slab (Kitchen/Utility stops cleanly at X_FIRE_W = 0.000 so Fireplace firebox is fully sunken & open!)
G_SLABS.add_box(X_CORE_W, Y_FRONT, Z_GROUND, X_ENTRY_E - W_BRK, Y_SOFA_N, Z_MAIN, "cherokee")
G_SLABS.add_box(X_CORE_W, Y_SOFA_N, Z_GROUND, X_FIRE_W, Y_BACK, Z_MAIN, "cherokee")
# Sunken slab under Fireplace & Media Credenza (X_FIRE_W .. X_LIV_W, Z_GROUND .. Z_LIVING)
G_SLABS.add_box(X_FIRE_W, Y_SOFA_N, Z_GROUND, X_LIV_W, Y_BACK, Z_LIVING, "cherokee")
# Dining room projecting wing slab (strictly inside Dining exterior brick!)
G_SLABS.add_box(X_CORE_W + W_BRK, Y_BACK, Z_GROUND, X_DINE_E - W_BRK, Y_DINE_N - W_BRK, Z_MAIN, "cherokee")
# Upper Sofa Gallery platform along 3-slot living wall (strictly inside brick perimeter!)
G_SLABS.add_box(X_ENTRY_E - W_BRK, Y_LIV_SW + W_BRK, Z_GROUND, X_LIV_BRK_E - W_BRK, Y_SOFA_N, Z_MAIN, "cherokee")

# 5C. Sunken Living Room Cherokee red floor slab (Z = 0.000..Z_LIVING = 0.100 m!)
G_SLABS.add_box(X_LIV_W, Y_SOFA_N, Z_GROUND, X_LIV_E, Y_BACK, Z_LIVING, "cherokee")
# Narrow slab beneath SE brick return (inside brick walls!)
G_SLABS.add_box(X_LIV_E, Y_SOFA_N, Z_GROUND, X_LIV_BRK_E - W_BRK, Y_LIV_RET - W_BRK, Z_MAIN, "cherokee")

# 5D. Garden Terraces (NE & SE Cherokee red concrete decks at Z = 0.000..0.100, exact match to sunken living threshold!)
G_SLABS.add_box(X_DINE_E, Y_BACK, Z_GROUND, X_TERR_E, Y_TERR_N, Z_LIVING, "cherokee")
G_SLABS.add_box(X_LIV_E, Y_LIV_RET, Z_GROUND, X_TERR_E, Y_BACK, Z_LIVING, "cherokee")
G_SLABS.add_box(X_LIV_BRK_E, Y_LIV_SW, Z_GROUND, X_TERR_E, Y_LIV_RET, Z_LIVING, "cherokee")

# 5E. Continuous Attica Red Brick Terrace Parapet Wall + Built-In Planter Bed (HABS Sheet 3 & samara-footer-bg)
Z_PARA = 1.060  # 0.96 m above terrace deck
G_BRICK.add_box(X_DINE_E, Y_TERR_N - W_BRK, Z_LIVING, X_TERR_E, Y_TERR_N, Z_PARA, "brick")
G_BRICK.add_box(X_TERR_E - W_BRK, Y_LIV_SW, Z_LIVING, X_TERR_E, Y_TERR_N - W_BRK, Z_PARA, "brick")
G_BRICK.add_box(X_LIV_BRK_E, Y_LIV_SW, Z_LIVING, X_TERR_E - W_BRK, Y_LIV_SW + W_BRK, Z_PARA, "brick")
# Subtle brick header coping cap (12mm overhang, zero coplanar overlap)
G_BRICK.add_box(X_DINE_E, Y_TERR_N - W_BRK - 0.015, Z_PARA, X_TERR_E + 0.015, Y_TERR_N + 0.015, Z_PARA + 0.055, "brick")
G_BRICK.add_box(X_TERR_E - W_BRK - 0.015, Y_LIV_SW - 0.015, Z_PARA, X_TERR_E + 0.015, Y_TERR_N - W_BRK - 0.015, Z_PARA + 0.055, "brick")
G_BRICK.add_box(X_LIV_BRK_E, Y_LIV_SW - 0.015, Z_PARA, X_TERR_E - W_BRK - 0.015, Y_LIV_SW + W_BRK + 0.015, Z_PARA + 0.055, "brick")

# Built-in raised brick garden planter along the NE pergola terrace (HABS Sheet 3)
G_BRICK.add_box(X_DINE_E + 0.85, Y_TERR_N - 1.55, Z_LIVING, X_LIV_E - 0.90, Y_TERR_N - 1.33, Z_LIVING + 0.48, "brick")
G_BRICK.add_box(X_DINE_E + 0.85, Y_TERR_N - 1.33, Z_LIVING, X_DINE_E + 1.07, Y_TERR_N - W_BRK, Z_LIVING + 0.48, "brick")
G_BRICK.add_box(X_LIV_E - 1.12, Y_TERR_N - 1.33, Z_LIVING, X_LIV_E - 0.90, Y_TERR_N - W_BRK, Z_LIVING + 0.48, "brick")
G_EXTACC.add_box(X_DINE_E + 1.07, Y_TERR_N - 1.33, Z_LIVING, X_LIV_E - 1.12, Y_TERR_N - W_BRK, Z_LIVING + 0.42, "soil")

# =============================================================================
# 6. EXTERIOR ATTICA BRICK WALLS & TRUE WINDOW/DOOR APERTURES
# =============================================================================
# 6A. Carport Brick Tool Crib (HABS Sheet 3 & Sheet 4 Bottom; Z = Z_CARPORT..Z_LOW_SOFFIT)
# Hollow brick room supporting the SW cantilevered carport roof with recessed mahogany door facing NE
G_BRICK.add_box(X_CRIB_W, Y_CAR_S, Z_CARPORT, X_CRIB_E, Y_CAR_S + W_BRK, Z_LOW_SOFFIT, "brick")  # SW wall
G_BRICK.add_box(X_CRIB_W, Y_CAR_S + W_BRK, Z_CARPORT, X_CRIB_W + W_BRK, Y_CRIB_N, Z_LOW_SOFFIT, "brick")  # NW wall
G_BRICK.add_box(X_CRIB_E - W_BRK, Y_CAR_S + W_BRK, Z_CARPORT, X_CRIB_E, Y_CRIB_N, Z_LOW_SOFFIT, "brick")  # SE wall
# NE wall split for centered mahogany tool crib door (0.96m wide x 1.98m tall)
crib_cx = 0.5 * (X_CRIB_W + X_CRIB_E)
G_BRICK.add_box(X_CRIB_W + W_BRK, Y_CRIB_N - W_BRK, Z_CARPORT, crib_cx - 0.48, Y_CRIB_N, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(crib_cx + 0.48, Y_CRIB_N - W_BRK, Z_CARPORT, X_CRIB_E - W_BRK, Y_CRIB_N, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(crib_cx - 0.48, Y_CRIB_N - W_BRK, Z_CARPORT + 1.98, crib_cx + 0.48, Y_CRIB_N, Z_LOW_SOFFIT, "brick")
# Tool crib mahogany door + frame + wood pull (inset cleanly inside brick opening -> 0 SAT!)
G_GLAZE.add_box(crib_cx - 0.472, Y_CRIB_N - 0.22, Z_CARPORT, crib_cx - 0.42, Y_CRIB_N - 0.04, Z_CARPORT + 1.972, "mahogany")
G_GLAZE.add_box(crib_cx + 0.42, Y_CRIB_N - 0.22, Z_CARPORT, crib_cx + 0.472, Y_CRIB_N - 0.04, Z_CARPORT + 1.972, "mahogany")
G_GLAZE.add_box(crib_cx - 0.42, Y_CRIB_N - 0.22, Z_CARPORT + 1.92, crib_cx + 0.42, Y_CRIB_N - 0.04, Z_CARPORT + 1.972, "mahogany")
G_GLAZE.add_box(crib_cx - 0.42, Y_CRIB_N - 0.16, Z_CARPORT + 0.01, crib_cx + 0.42, Y_CRIB_N - 0.10, Z_CARPORT + 1.92, "mahogany")
G_GLAZE.add_box(crib_cx + 0.26, Y_CRIB_N - 0.10, Z_CARPORT + 0.92, crib_cx + 0.30, Y_CRIB_N - 0.06, Z_CARPORT + 1.12, "mahogany")

# 6B. Guest Bedroom Exterior Brick Walls (Z_MAIN .. Z_LOW_SOFFIT)
G_BRICK.add_box(X_GUEST_W, Y_GUEST_S, Z_MAIN, X_GUEST_W + W_BRK, Y_GUEST_N, Z_LOW_SOFFIT, "brick")  # NNW solid brick wall
G_BRICK.add_box(X_GUEST_W + W_BRK, Y_GUEST_S, Z_MAIN, X_STUDY_W, Y_GUEST_S + W_BRK, Z_LOW_SOFFIT, "brick")  # SW wall
# Guest Bedroom NE wall: brick sill up to Z_MAIN+1.06, high ribbon windows above (X_GUEST_W+W_BRK .. X_GUEST_IN)
Z_RIB_SILL = Z_MAIN + 1.06
G_BRICK.add_box(X_GUEST_W + W_BRK, Y_GUEST_N - W_BRK, Z_MAIN, X_GUEST_IN, Y_GUEST_N, Z_RIB_SILL, "brick")
G_BRICK.add_box(X_GUEST_IN - W_BRK, Y_GUEST_N, Z_MAIN, X_GUEST_IN, Y_BACK, Z_LOW_SOFFIT, "brick")  # jog return

# 6C. Master Bedroom & Master Bath NE Exterior Wall (Brick sill + continuous high ribbon casements — wp_00 & wp_03!)
G_BRICK.add_box(X_GUEST_IN, Y_BACK - W_BRK, Z_MAIN, X_CORE_W, Y_BACK, Z_RIB_SILL, "brick")

# 6D. Dining Room Exterior Brick Walls (rises to UPPER ceiling Z_UPPER_CEIL!)
# NNW solid brick wall of Dining Room (X_CORE_W .. X_CORE_W+W_BRK, Y_BACK .. Y_DINE_N) — starts cleanly at Y_BACK (0 overlap!)
G_BRICK.add_box(X_CORE_W, Y_BACK, Z_MAIN, X_CORE_W + W_BRK, Y_DINE_N, Z_UPPER_CEIL, "brick")
# NE solid brick wall behind Japanese folding screen (X_CORE_W+W_BRK .. X_DINE_E-0.90, Y_DINE_N-W_BRK .. Y_DINE_N)
G_BRICK.add_box(X_CORE_W + W_BRK, Y_DINE_N - W_BRK, Z_MAIN, X_DINE_E - 0.90, Y_DINE_N, Z_UPPER_CEIL, "brick")
# Low brick sill beneath Dining mitered glass corner (0.16 m tall)
G_BRICK.add_box(X_DINE_E - 0.90, Y_DINE_N - W_BRK, Z_MAIN, X_DINE_E, Y_DINE_N, Z_MAIN + 0.16, "brick")
G_BRICK.add_box(X_DINE_E - W_BRK, Y_BACK, Z_MAIN, X_DINE_E, Y_DINE_N - W_BRK, Z_MAIN + 0.16, "brick")

# 6E. Study & Hall Bath SW Facade (Y_FRONT)
G_BRICK.add_box(X_BATH_W, Y_FRONT, Z_MAIN, X_BATH_W + 0.72, Y_FRONT + W_BRK, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(X_BATH_W + 0.72, Y_FRONT, Z_MAIN, X_CORE_W - 0.50, Y_FRONT + W_BRK, Z_MAIN + 1.24, "brick")
G_BRICK.add_box(X_CORE_W - 0.50, Y_FRONT, Z_MAIN, X_CORE_W, Y_FRONT + W_BRK, Z_LOW_SOFFIT, "brick")

# 6F. Living Room Full-Height 3-Slot-Window Brick Wall (HABS Sheet 4 Top, Sheet 9, IMG_5982!)
# Return brick wall stepping back from Entry door line (Y_FRONT) cleanly to Y_LIV_SW (0 overlap!)
G_BRICK.add_box(X_ENTRY_E - W_BRK, Y_FRONT, Z_MAIN, X_ENTRY_E, Y_LIV_SW, Z_UPPER_CEIL, "brick")
# Exact 3 narrow vertical slot windows (0.445 m = 1'-5 1/2" wide, 0.857 m = 2'-9 3/4" brick piers between!)
slot_w = 0.445
slot_gap = 0.857
slot_start = X_ENTRY_E + 2.45
slot_xs = [slot_start + i * (slot_w + slot_gap) for i in range(3)]
Z_SLOT_SILL = Z_MAIN + 0.86
Z_SLOT_HEAD = Z_MAIN + 2.48
cur_x = X_ENTRY_E - W_BRK
for sx in slot_xs:
    G_BRICK.add_box(cur_x, Y_LIV_SW, Z_MAIN, sx, Y_LIV_SW + W_BRK, Z_UPPER_CEIL, "brick")
    G_BRICK.add_box(sx, Y_LIV_SW, Z_MAIN, sx + slot_w, Y_LIV_SW + W_BRK, Z_SLOT_SILL, "brick")
    G_BRICK.add_box(sx - 0.02, Y_LIV_SW - 0.035, Z_SLOT_SILL - 0.06, sx + slot_w + 0.02, Y_LIV_SW, Z_SLOT_SILL, "brick")
    G_BRICK.add_box(sx, Y_LIV_SW, Z_SLOT_HEAD, sx + slot_w, Y_LIV_SW + W_BRK, Z_UPPER_CEIL, "brick")
    G_GLAZE.add_box(sx, Y_LIV_SW + 0.05, Z_SLOT_SILL, sx + 0.045, Y_LIV_SW + 0.23, Z_SLOT_HEAD, "mahogany")
    G_GLAZE.add_box(sx + slot_w - 0.045, Y_LIV_SW + 0.05, Z_SLOT_SILL, sx + slot_w, Y_LIV_SW + 0.23, Z_SLOT_HEAD, "mahogany")
    G_GLAZE.add_box(sx + 0.045, Y_LIV_SW + 0.05, Z_SLOT_SILL, sx + slot_w - 0.045, Y_LIV_SW + 0.23, Z_SLOT_SILL + 0.045, "mahogany")
    G_GLAZE.add_box(sx + 0.045, Y_LIV_SW + 0.05, Z_SLOT_HEAD - 0.045, sx + slot_w - 0.045, Y_LIV_SW + 0.23, Z_SLOT_HEAD, "mahogany")
    G_GLAZE.add_box(sx + 0.045, Y_LIV_SW + 0.13, Z_SLOT_SILL + 0.045, sx + slot_w - 0.045, Y_LIV_SW + 0.15, Z_SLOT_HEAD - 0.045, "glass")
    cur_x = sx + slot_w
G_BRICK.add_box(cur_x, Y_LIV_SW, Z_MAIN, X_LIV_BRK_E, Y_LIV_SW + W_BRK, Z_UPPER_CEIL, "brick")

# 6G. Living Room SE Corner Brick Pier & Return Wall + Clean Non-Overlapping Foundation Skirts (Z_GROUND..Z_MAIN)
G_BRICK.add_box(X_LIV_BRK_E - W_BRK, Y_LIV_SW + W_BRK, Z_MAIN, X_LIV_BRK_E, Y_LIV_RET, Z_UPPER_CEIL, "brick")
G_BRICK.add_box(X_LIV_E, Y_LIV_RET - W_BRK, Z_MAIN, X_LIV_BRK_E - W_BRK, Y_LIV_RET, Z_UPPER_CEIL, "brick")
G_BRICK.add_box(X_GUEST_W, Y_GUEST_S, Z_GROUND, X_GUEST_W + W_BRK, Y_GUEST_N, Z_MAIN, "brick")
G_BRICK.add_box(X_GUEST_W + W_BRK, Y_GUEST_N - W_BRK, Z_GROUND, X_GUEST_IN - W_BRK, Y_GUEST_N, Z_MAIN, "brick")
G_BRICK.add_box(X_GUEST_IN - W_BRK, Y_GUEST_N - W_BRK, Z_GROUND, X_GUEST_IN, Y_BACK, Z_MAIN, "brick")
G_BRICK.add_box(X_GUEST_IN, Y_BACK - W_BRK, Z_GROUND, X_CORE_W, Y_BACK, Z_MAIN, "brick")
G_BRICK.add_box(X_CORE_W, Y_BACK, Z_GROUND, X_CORE_W + W_BRK, Y_DINE_N, Z_MAIN, "brick")
G_BRICK.add_box(X_CORE_W + W_BRK, Y_DINE_N - W_BRK, Z_GROUND, X_DINE_E, Y_DINE_N, Z_MAIN, "brick")
G_BRICK.add_box(X_DINE_E - W_BRK, Y_BACK, Z_GROUND, X_DINE_E, Y_DINE_N - W_BRK, Z_MAIN, "brick")
G_BRICK.add_box(X_ENTRY_E - W_BRK, Y_FRONT, Z_GROUND, X_ENTRY_E, Y_LIV_SW, Z_MAIN, "brick")
G_BRICK.add_box(X_ENTRY_E - W_BRK, Y_LIV_SW, Z_GROUND, X_LIV_BRK_E, Y_LIV_SW + W_BRK, Z_MAIN, "brick")
G_BRICK.add_box(X_LIV_BRK_E - W_BRK, Y_LIV_SW + W_BRK, Z_GROUND, X_LIV_BRK_E, Y_LIV_RET, Z_MAIN, "brick")
G_BRICK.add_box(X_LIV_E, Y_LIV_RET - W_BRK, Z_GROUND, X_LIV_BRK_E - W_BRK, Y_LIV_RET, Z_MAIN, "brick")

# =============================================================================
# 7. AUTHENTIC WINDOWS, FRENCH DOORS, MAIN ENTRANCE & MITERED CORNERS
# =============================================================================
def build_glazing_run(axis, fixed_coord, t0, t1, z0, z1, n_bays, style="fixed", mat_glass="glass"):
    """Build crisp Philippine mahogany framed glazing/French-door run with zero SAT overlaps."""
    frame_d = 0.085
    mull_w = 0.068
    rail_h = 0.075
    kick_h = 0.14 if style in ("entry", "french") else 0.065
    glass_t = 0.014

    def put_box(u0, u1, v0, v1, zz0, zz1, mk):
        if axis == "X":
            G_GLAZE.add_box(u0, fixed_coord + v0, zz0, u1, fixed_coord + v1, zz1, mk)
        else:
            G_GLAZE.add_box(fixed_coord + v0, u0, zz0, fixed_coord + v1, u1, zz1, mk)

    # Top head rail and bottom sill/kick rail spanning full run
    put_box(t0, t1, -frame_d / 2, frame_d / 2, z1 - rail_h, z1, "mahogany")
    put_box(t0, t1, -frame_d / 2, frame_d / 2, z0, z0 + kick_h, "mahogany")

    bay_len = (t1 - t0) / n_bays
    for i in range(n_bays + 1):
        mx = t0 + i * bay_len
        m0 = mx if i == 0 else (mx - mull_w if i == n_bays else mx - mull_w / 2)
        m1 = mx + mull_w if i == 0 else (mx if i == n_bays else mx + mull_w / 2)
        put_box(m0, m1, -frame_d / 2, frame_d / 2, z0 + kick_h, z1 - rail_h, "mahogany")

    # Fill each bay between mullions
    for i in range(n_bays):
        b0 = t0 + i * bay_len + (mull_w if i == 0 else mull_w / 2)
        b1 = t0 + (i + 1) * bay_len - (mull_w if i == n_bays - 1 else mull_w / 2)
        if style == "french" and (i % 2 == 0):
            # Pair of tall French doors with slender double center stiles + Wright vertical wood/bronze handles!
            mid = 0.5 * (b0 + b1)
            st = 0.042
            # Left leaf stiles + glass
            put_box(b0, b0 + st, -0.028, 0.028, z0 + kick_h, z1 - rail_h, "mahogany")
            put_box(mid - st, mid - 0.004, -0.028, 0.028, z0 + kick_h, z1 - rail_h, "mahogany")
            put_box(b0 + st, mid - st, -glass_t / 2, glass_t / 2, z0 + kick_h, z1 - rail_h, mat_glass)
            # Right leaf stiles + glass
            put_box(mid + 0.004, mid + st, -0.028, 0.028, z0 + kick_h, z1 - rail_h, "mahogany")
            put_box(b1 - st, b1, -0.028, 0.028, z0 + kick_h, z1 - rail_h, "mahogany")
            put_box(mid + st, b1 - st, -glass_t / 2, glass_t / 2, z0 + kick_h, z1 - rail_h, mat_glass)
            # Twin vertical handles at 1.0 m above floor
            put_box(mid - 0.036, mid - 0.016, 0.028, 0.052, z0 + 0.96, z0 + 1.14, "bronze")
            put_box(mid + 0.016, mid + 0.036, 0.028, 0.052, z0 + 0.96, z0 + 1.14, "bronze")
        else:
            put_box(b0, b1, -glass_t / 2, glass_t / 2, z0 + kick_h, z1 - rail_h, mat_glass)


# 7A. Main Entrance Glazing (HABS Sheet 8 Left & Vertikoff photo): 3 tall 4'-1" glass bays + solid flush mahogany entry door!
entry_door_w = 0.96
build_glazing_run("X", Y_FRONT + 0.10, X_CORE_W, X_ENTRY_E - W_BRK - entry_door_w, Z_MAIN, Z_LOW_SOFFIT, 3, style="entry")
# Solid flush Philippine mahogany front entrance door with frame + Wright geometric block pull!
ed0 = X_ENTRY_E - W_BRK - entry_door_w
ed1 = X_ENTRY_E - W_BRK
G_GLAZE.add_box(ed0, Y_FRONT + 0.05, Z_MAIN, ed0 + 0.05, Y_FRONT + 0.16, Z_LOW_SOFFIT, "mahogany")
G_GLAZE.add_box(ed1 - 0.05, Y_FRONT + 0.05, Z_MAIN, ed1, Y_FRONT + 0.16, Z_LOW_SOFFIT, "mahogany")
G_GLAZE.add_box(ed0 + 0.05, Y_FRONT + 0.05, Z_LOW_SOFFIT - 0.06, ed1 - 0.05, Y_FRONT + 0.16, Z_LOW_SOFFIT, "mahogany")
G_GLAZE.add_box(ed0 + 0.05, Y_FRONT + 0.08, Z_MAIN + 0.01, ed1 - 0.05, Y_FRONT + 0.135, Z_LOW_SOFFIT - 0.06, "mahogany")
G_GLAZE.add_box(ed0 + 0.14, Y_FRONT + 0.04, Z_MAIN + 0.94, ed0 + 0.18, Y_FRONT + 0.08, Z_MAIN + 1.12, "bronze")

# 7B. Study Garden Doors (SW & NNW) + Hall Bath Frosted High Window
build_glazing_run("X", Y_FRONT + 0.10, X_STUDY_W + 0.08, X_BATH_W, Z_MAIN, Z_LOW_SOFFIT, 4, style="french")
build_glazing_run("Y", X_STUDY_W + 0.08, Y_FRONT + 0.14, Y_GUEST_S, Z_MAIN, Z_LOW_SOFFIT, 3, style="fixed")
build_glazing_run("X", Y_FRONT + 0.14, X_BATH_W + 0.72, X_CORE_W - 0.50, Z_MAIN + 1.24, Z_LOW_SOFFIT, 2, style="fixed", mat_glass="glass_frosted")

# 7C. Guest & Master Bedroom High Ribbon Casements (NE driveway facade — wp_00 & wp_03!)
build_glazing_run("X", Y_GUEST_N - 0.14, X_GUEST_W + W_BRK, X_GUEST_IN - W_BRK, Z_RIB_SILL, Z_LOW_SOFFIT, 2, style="fixed")
build_glazing_run("X", Y_BACK - 0.14, X_GUEST_IN, X_CORE_W, Z_RIB_SILL, Z_LOW_SOFFIT, 7, style="fixed")

# 7D. Dining Room Floor-to-Ceiling French Doors + Mitered Glass Corner (Daguerre 10.24-65!)
build_glazing_run("Y", X_DINE_E - 0.10, Y_BACK + 0.06, Y_DINE_N - 0.16, Z_MAIN + 0.16, Z_UPPER_CEIL, 3, style="french")
# Mitered corner glass return along NE dining corner (terminates cleanly at X_DINE_E - 0.155 -> 0 SAT overlap!)
G_GLAZE.add_box(X_DINE_E - 0.90, Y_DINE_N - 0.14, Z_MAIN + 0.16, X_DINE_E - 0.155, Y_DINE_N - 0.06, Z_MAIN + 0.23, "mahogany")
G_GLAZE.add_box(X_DINE_E - 0.90, Y_DINE_N - 0.14, Z_UPPER_CEIL - 0.075, X_DINE_E - 0.155, Y_DINE_N - 0.06, Z_UPPER_CEIL, "mahogany")
G_GLAZE.add_box(X_DINE_E - 0.90, Y_DINE_N - 0.107, Z_MAIN + 0.23, X_DINE_E - 0.155, Y_DINE_N - 0.093, Z_UPPER_CEIL - 0.075, "glass")

# 7E. Sunken Living Room Floor-to-Ceiling French Doors & Frameless Mitered Glass Corner (HABS Sheet 8 Right & 2024 photos!)
build_glazing_run("X", Y_BACK - 0.06, X_DINE_E, X_LIV_E - 0.06, Z_LIVING, Z_LOW_SOFFIT, 5, style="french")
build_glazing_run("Y", X_LIV_E - 0.06, Y_LIV_RET, Y_BACK - 0.145, Z_LIVING, Z_LOW_SOFFIT, 3, style="french")

# =============================================================================
# 8. SPLIT TWO-LEVEL FLAT ROOFS, WRAP-AROUND PERGOLA FRAME & RECESSED SOFFITS
# =============================================================================
# 8A. Lower Cantilevered Roof Slab (Z_LOW_SOFFIT = 2.685 .. Z_LOW_TOP = 2.905)
# Built from clean non-overlapping rectangular bays with warm cream plaster underside & white marble gravel top!
X_LOW_W = px_to_x(192)  # -13.248
X_LOW_JOG = px_to_x(229)  # -11.656
# 1. Guest wing overhang + Bedroom/Study/Hall roof up to Upper Roof edge (X_UP_W)
G_ROOFS.add_box(X_LOW_W, Y_GUEST_S - 0.56, Z_LOW_SOFFIT, X_LOW_JOG, Y_GUEST_N + 0.56, Z_LOW_TOP, "plaster", mat_top="gravel", mat_bot="plaster")
G_ROOFS.add_box(X_LOW_JOG, Y_LOW_SW, Z_LOW_SOFFIT, X_UP_W, Y_LOW_NE, Z_LOW_TOP, "plaster", mat_top="gravel", mat_bot="plaster")
# 2. Entry front overhang (X_UP_W .. X_ENTRY_E + 0.56, Y_LOW_SW .. Y_UP_SW)
G_ROOFS.add_box(X_UP_W, Y_LOW_SW, Z_LOW_SOFFIT, X_ENTRY_E + 0.56, Y_UP_SW, Z_LOW_TOP, "plaster", mat_top="gravel", mat_bot="plaster")
# 3. Cantilevered Carport roof slab (X_CAR_W .. X_CORE_W, Y_CAR_S .. Y_LOW_SW)
G_ROOFS.add_box(X_CAR_W, Y_CAR_S, Z_LOW_SOFFIT, X_CORE_W, Y_LOW_SW, Z_LOW_TOP, "plaster", mat_top="gravel", mat_bot="plaster")
# 4. Wrap-around Living Room Terrace Roof + Open Pergola Frame (exact HABS Sheet 2/3 & ESRI aerial!)
PX0, PX1 = X_UP_JOG + 0.52, X_PERG_E - 0.88
PY0, PY1 = Y_LOW_NE + 0.12, Y_TERR_N - 0.52
# Outer NE pergola perimeter beam (runs continuously along Y_DINE_N!)
G_ROOFS.add_box(X_UP_JOG, PY1, Z_LOW_SOFFIT, X_PERG_E, Y_DINE_N, Z_LOW_TOP, "plaster", mat_top="gravel", mat_bot="plaster")
# West pergola return next to Dining Room
G_ROOFS.add_box(X_UP_JOG, Y_LOW_NE, Z_LOW_SOFFIT, PX0, PY1, Z_LOW_TOP, "plaster", mat_top="gravel", mat_bot="plaster")
# Inner soffit lip along Living Room ENE glass wall (supporting clerestory base)
G_ROOFS.add_box(PX0, Y_LOW_NE, Z_LOW_SOFFIT, PX1, PY0, Z_LOW_TOP, "plaster", mat_top="gravel", mat_bot="plaster")
# East terrace lower roof overhang wrapping the entire SE terrace corner!
G_ROOFS.add_box(PX1, Y_LOW_NE, Z_LOW_SOFFIT, X_PERG_E, PY1, Z_LOW_TOP, "plaster", mat_top="gravel", mat_bot="plaster")
G_ROOFS.add_box(X_UP_E, Y_LIV_SW - 0.25, Z_LOW_SOFFIT, X_PERG_E, Y_LOW_NE, Z_LOW_TOP, "plaster", mat_top="gravel", mat_bot="plaster")

# 8B. 8 Mahogany Pergola Rafters bridging cleanly inside the open cutout (NO floating tips!)
n_raf = 8
for i in range(n_raf):
    rx = PX0 + (i + 0.5) * (PX1 - PX0) / n_raf
    G_ROOFS.add_box(rx - 0.055, PY0, Z_LOW_SOFFIT + 0.02, rx + 0.055, PY1, Z_LOW_TOP - 0.02, "mahogany")
# 4 iconic dark-mahogany & turquoise-banded vertical terrace posts standing cleanly INSIDE the raised brick planter (stacked -> 0 SAT!)
for i in range(4):
    px_col = X_DINE_E + 1.45 + i * 1.48
    py_col = Y_TERR_N - 0.78
    z_stops = [Z_LIVING + 0.42, 1.15, 1.24, 1.55, 1.64, 1.95, 2.04, 2.35, 2.44, Z_LOW_SOFFIT]
    for k in range(len(z_stops) - 1):
        is_band = (k % 2 == 1)
        hw = 0.068 if is_band else 0.055
        G_ROOFS.add_box(px_col - hw, py_col - hw, z_stops[k], px_col + hw, py_col + hw, z_stops[k + 1], "turq_post" if is_band else "mahogany")

# 8C. Upper Flat Roof Slab (Z_UPPER_CEIL = 3.365 .. Z_UPPER_TOP = 3.567) over Public Core & Dining Room
G_ROOFS.add_box(X_UP_W, Y_UP_SW, Z_UPPER_CEIL, X_UP_E, Y_LOW_NE, Z_UPPER_TOP, "plaster", mat_top="gravel", mat_bot="plaster")
G_ROOFS.add_box(X_UP_W, Y_LOW_NE, Z_UPPER_CEIL, X_UP_JOG, Y_UP_NE, Z_UPPER_TOP, "plaster", mat_top="gravel", mat_bot="plaster")

# =============================================================================
# 9. PIERCED PHILIPPINE MAHOGANY SAMARA CLERESTORY RIBBON (EXACT HABS SHEET 13)
# =============================================================================
def build_samara_clerestory_run(axis, fixed_coord, t0, t1, z0, z1):
    """Build authentic 3D pierced mahogany winged-seed clerestory boards with ZERO SAT overlaps."""
    length = t1 - t0
    n_panels = max(1, round(length / 1.219))
    pw = length / n_panels

    def put_box(u0, u1, v0, v1, zz0, zz1, mk):
        if axis == "X":
            G_CLERE.add_box(u0, fixed_coord + v0, zz0, u1, fixed_coord + v1, zz1, mk)
        else:
            G_CLERE.add_box(fixed_coord + v0, u0, zz0, fixed_coord + v1, u1, zz1, mk)

    # Continuous mahogany head & sill frames
    put_box(t0, t1, -0.055, 0.055, z0, z0 + 0.045, "mahogany")
    put_box(t0, t1, -0.055, 0.055, z1 - 0.045, z1, "mahogany")

    zb = z0 + 0.045
    zt = z1 - 0.045
    for i in range(n_panels):
        p0 = t0 + i * pw
        p1 = p0 + pw
        # Panel vertical mullions (strictly between sill & head -> 0 overlap!)
        put_box(p0, p0 + 0.05, -0.055, 0.055, zb, zt, "mahogany")
        if i == n_panels - 1:
            put_box(p1 - 0.05, p1, -0.055, 0.055, zb, zt, "mahogany")
        u0 = p0 + 0.05
        u1 = p1 - (0.05 if i == n_panels - 1 else 0.0)
        # Per-bay backing clear glass (well behind mahogany frets -> 0 SAT overlap!)
        put_box(u0 + 0.008, u1 - 0.008, -0.044, -0.034, zb + 0.008, zt - 0.008, "glass")

        span = u1 - u0 - 0.044
        u_start = u0 + 0.022
        zb_f = zb + 0.022
        zt_f = zt - 0.022
        hh = zt_f - zb_f

        def add_fret_poly(poly_uz):
            if axis == "X":
                p_f = [Vector((u, fixed_coord + 0.042, z)) for (u, z) in poly_uz]
                p_b = [Vector((u, fixed_coord + 0.014, z)) for (u, z) in poly_uz]
            else:
                p_f = [Vector((fixed_coord + 0.042, u, z)) for (u, z) in poly_uz]
                p_b = [Vector((fixed_coord + 0.014, u, z)) for (u, z) in poly_uz]
            vf = [G_CLERE.bm.verts.new(to_world(v.x, v.y, v.z)) for v in p_f]
            vb = [G_CLERE.bm.verts.new(to_world(v.x, v.y, v.z)) for v in p_b]
            midx = G_CLERE._midx("mahogany")
            # Ensure outward winding on extruded prism
            f1 = G_CLERE.bm.faces.new(vf)
            f1.material_index = midx
            G_CLERE._assign_uv(f1, p_f)
            f2 = G_CLERE.bm.faces.new(list(reversed(vb)))
            f2.material_index = midx
            G_CLERE._assign_uv(f2, list(reversed(p_b)))
            n = len(poly_uz)
            for k in range(n):
                kn = (k + 1) % n
                fs = G_CLERE.bm.faces.new([vf[k], vf[kn], vb[kn], vb[k]])
                fs.material_index = midx
                G_CLERE._assign_uv(fs, [p_f[k], p_f[kn], p_b[kn], p_b[k]])

        # Bottom-right solid mahogany triangle leaving sweeping diagonal winged-seed slot above it
        add_fret_poly([
            (u_start + span * 0.20, zb_f),
            (u_start + span, zb_f),
            (u_start + span, zb_f + hh * 0.72),
            (u_start + span * 0.82, zb_f + hh * 0.45),
        ])
        # Upper-left solid mahogany notched block with Samara seed head silhouette
        add_fret_poly([
            (u_start, zb_f + hh * 0.32),
            (u_start + span * 0.36, zt_f),
            (u_start, zt_f),
        ])
        # 3 small angled vertical ribs creating the 3 iconic triangular perforations along the upper spine!
        for k in range(3):
            ux = u_start + span * (0.44 + k * 0.13)
            add_fret_poly([
                (ux, zt_f - hh * 0.34),
                (ux + 0.036, zt_f - hh * 0.34),
                (ux + 0.058, zt_f),
                (ux + 0.022, zt_f),
            ])


# True step-up clerestory ribbons (strictly non-overlapping at corners!)
build_samara_clerestory_run("X", Y_LOW_NE - 0.14, X_UP_JOG + 0.02, X_UP_E - 0.22, Z_LOW_TOP, Z_UPPER_CEIL)
build_samara_clerestory_run("Y", X_UP_E - 0.14, Y_LIV_SW + 0.22, Y_LOW_NE - 0.22, Z_LOW_TOP, Z_UPPER_CEIL)
build_samara_clerestory_run("Y", X_UP_W + 0.14, Y_UP_SW + 0.22, Y_LOW_NE - 0.22, Z_LOW_TOP, Z_UPPER_CEIL)
build_samara_clerestory_run("X", Y_UP_SW + 0.14, X_UP_W + 0.22, X_ENTRY_E - W_BRK - 0.02, Z_LOW_TOP, Z_UPPER_CEIL)
# Solid brick frieze closing upper step-up directly over Living 3-slot wall overhang (Y_UP_SW..Y_LIV_SW is open soffit!)
# Wait: Dining wing step-up above lower roof (X_UP_W .. X_UP_JOG at Y_UP_NE) sits directly on Dining brick walls (Z_UPPER_CEIL), so it's sealed!

# =============================================================================
# 10. 2'-0" FOLDED PATINATED COPPER SAMARA FASCIA (EXACT HABS SHEET 13!) & CHIMNEY
# =============================================================================
def add_folded_copper_edge(p0, p1, z_bot, z_top, out_vec, folded=True):
    """Build exact HABS Sheet 13 sculpted verdigris copper fascia along segment p0->p1 (0 corner overlap!)."""
    a_raw = Vector((p0[0], p0[1], 0.0))
    b_raw = Vector((p1[0], p1[1], 0.0))
    seg_raw = b_raw - a_raw
    if seg_raw.length < 0.08:
        return
    t = seg_raw.normalized()
    # Pull endpoints inward by 0.14 m so sloped fascia bands never collide at 90-degree corners!
    a = a_raw + t * 0.14
    b = b_raw - t * 0.14
    L = (b - a).length
    if L < 0.05:
        return
    n = Vector((out_vec[0], out_vec[1], 0.0)).normalized()
    z0 = z_bot - 0.035
    z1 = z_top + 0.055
    # Sloped outward copper fascia backing band (exact HABS Sheet 13 Section A-A profile!)
    p_a0_b = a + n * 0.008
    p_b0_b = b + n * 0.008
    p_a1_b = a + n * 0.052
    p_b1_b = b + n * 0.052
    p_a1_t = a + n * 0.115
    p_b1_t = b + n * 0.115
    c = [
        Vector((p_a0_b.x, p_a0_b.y, z0)), Vector((p_b0_b.x, p_b0_b.y, z0)),
        Vector((p_b1_b.x, p_b1_b.y, z0)), Vector((p_a1_b.x, p_a1_b.y, z0)),
        Vector((p_a0_b.x, p_a0_b.y, z1)), Vector((p_b0_b.x, p_b0_b.y, z1)),
        Vector((p_b1_t.x, p_b1_t.y, z1)), Vector((p_a1_t.x, p_a1_t.y, z1)),
    ]
    bv = [G_COPPER.bm.verts.new(to_world(v.x, v.y, v.z)) for v in c]
    midx = G_COPPER._midx("copper")
    for idxs in [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]:
        f = G_COPPER.bm.faces.new([bv[k] for k in idxs])
        f.material_index = midx
        G_COPPER._assign_uv(f, [c[k] for k in idxs], (0.7, 0.7))

    if not folded:
        return

    # 2'-0" (0.610 m) repeating folded copper Samara V-chevron fins (exact HABS Sheet 13 & samara-footer-bg!)
    n_mods = max(1, round(L / 0.610))
    step = L / n_mods
    for i in range(n_mods):
        c_mid = a + t * ((i + 0.5) * step)
        hw_top = min(0.245, step * 0.44)
        hw_bot = 0.028
        b_in_l = c_mid - t * hw_bot + n * 0.060
        b_in_r = c_mid + t * hw_bot + n * 0.060
        b_tip = c_mid + n * 0.115
        t_in_l = c_mid - t * hw_top + n * 0.123
        t_in_r = c_mid + t * hw_top + n * 0.123
        t_tip = c_mid + n * 0.255

        pts = [
            Vector((b_in_l.x, b_in_l.y, z0 - 0.025)),
            Vector((b_in_r.x, b_in_r.y, z0 - 0.025)),
            Vector((b_tip.x, b_tip.y, z0 - 0.025)),
            Vector((t_in_l.x, t_in_l.y, z1 + 0.025)),
            Vector((t_in_r.x, t_in_r.y, z1 + 0.025)),
            Vector((t_tip.x, t_tip.y, z1 + 0.025)),
        ]
        fv = [G_COPPER.bm.verts.new(to_world(v.x, v.y, v.z)) for v in pts]
        for idxs in [(0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (2, 5, 4, 1), (1, 4, 3, 0)]:
            f = G_COPPER.bm.faces.new([fv[k] for k in idxs])
            f.material_index = midx
            G_COPPER._assign_uv(f, [pts[k] for k in idxs], (0.5, 0.5))


# Exposed exterior edges of LOWER ROOF (all receive iconic 2'-0" folded copper Samara fascia!)
lower_edges = [
    # Guest & Bedroom NNW + NE
    ((X_LOW_W, Y_GUEST_S - 0.56), (X_LOW_W, Y_GUEST_N + 0.56), (-1, 0)),
    ((X_LOW_W, Y_GUEST_N + 0.56), (X_LOW_JOG, Y_GUEST_N + 0.56), (0, 1)),
    ((X_LOW_JOG, Y_GUEST_N + 0.56), (X_LOW_JOG, Y_LOW_NE), (-1, 0)),
    ((X_LOW_JOG, Y_LOW_NE), (X_UP_W, Y_LOW_NE), (0, 1)),
    # Guest SW + Study SW + Carport NW/SW/SE + Entry SW
    ((X_LOW_JOG, Y_GUEST_S - 0.56), (X_LOW_W, Y_GUEST_S - 0.56), (0, -1)),
    ((X_LOW_JOG, Y_LOW_SW), (X_LOW_JOG, Y_GUEST_S - 0.56), (-1, 0)),
    ((X_CAR_W, Y_LOW_SW), (X_LOW_JOG, Y_LOW_SW), (0, -1)),
    ((X_CAR_W, Y_CAR_S), (X_CAR_W, Y_LOW_SW), (-1, 0)),
    ((X_CORE_W, Y_CAR_S), (X_CAR_W, Y_CAR_S), (0, -1)),
    ((X_CORE_W, Y_LOW_SW), (X_CORE_W, Y_CAR_S), (1, 0)),
    ((X_ENTRY_E + 0.56, Y_LOW_SW), (X_CORE_W, Y_LOW_SW), (0, -1)),
    ((X_ENTRY_E + 0.56, Y_UP_SW), (X_ENTRY_E + 0.56, Y_LOW_SW), (1, 0)),
    # Pergola & Terrace outer wrap-around lower roof edges!
    ((X_UP_JOG, Y_DINE_N), (X_PERG_E, Y_DINE_N), (0, 1)),
    ((X_PERG_E, Y_DINE_N), (X_PERG_E, Y_LIV_SW - 0.25), (1, 0)),
    ((X_PERG_E, Y_LIV_SW - 0.25), (X_UP_E, Y_LIV_SW - 0.25), (0, -1)),
]
for p0, p1, ov in lower_edges:
    add_folded_copper_edge(p0, p1, Z_LOW_SOFFIT, Z_LOW_TOP, ov, folded=True)

# Clean verdigris copper corner caps at every convex lower-roof corner (eliminates any white plaster corner notch!)
def add_copper_corner_cap(cx, cy, sx, sy, z_bot, z_top):
    z0, z1 = z_bot - 0.035, z_top + 0.055
    x0 = cx - (0.135 if sx > 0 else 0.115)
    x1 = cx + (0.115 if sx > 0 else 0.135)
    y0 = cy - (0.135 if sy > 0 else 0.115)
    y1 = cy + (0.115 if sy > 0 else 0.135)
    # Place strictly outside the roof slab corner (0.008 m clear) without touching pulled-back edge strips!
    if sx > 0 and sy > 0:
        G_COPPER.add_box(cx - 0.132, cy + 0.008, z0, cx + 0.115, cy + 0.115, z1, "copper")
        G_COPPER.add_box(cx + 0.008, cy - 0.132, z0, cx + 0.115, cy + 0.008, z1, "copper")
    elif sx > 0 and sy < 0:
        G_COPPER.add_box(cx - 0.132, cy - 0.115, z0, cx + 0.115, cy - 0.008, z1, "copper")
        G_COPPER.add_box(cx + 0.008, cy - 0.008, z0, cx + 0.115, cy + 0.132, z1, "copper")
    elif sx < 0 and sy > 0:
        G_COPPER.add_box(cx - 0.115, cy + 0.008, z0, cx + 0.132, cy + 0.115, z1, "copper")
        G_COPPER.add_box(cx - 0.115, cy - 0.132, z0, cx - 0.008, cy + 0.008, z1, "copper")
    else:
        G_COPPER.add_box(cx - 0.115, cy - 0.115, z0, cx + 0.132, cy - 0.008, z1, "copper")
        G_COPPER.add_box(cx - 0.115, cy - 0.008, z0, cx - 0.008, cy + 0.132, z1, "copper")

for cx, cy, sx, sy in [
    (X_LOW_W, Y_GUEST_S - 0.56, -1, -1), (X_LOW_W, Y_GUEST_N + 0.56, -1, 1),
    (X_LOW_JOG, Y_LOW_NE, -1, 1), (X_LOW_JOG, Y_LOW_SW, -1, -1),
    (X_CAR_W, Y_CAR_S, -1, -1), (X_CORE_W, Y_CAR_S, 1, -1),
    (X_ENTRY_E + 0.56, Y_LOW_SW, 1, -1),
    (X_PERG_E, Y_DINE_N, 1, 1), (X_PERG_E, Y_LIV_SW - 0.25, 1, -1),
]:
    add_copper_corner_cap(cx, cy, sx, sy, Z_LOW_SOFFIT, Z_LOW_TOP)

# Exposed exterior edges of UPPER ROOF (crisp slender patinated copper coping fascia — HABS Sheets 4-5!)
upper_edges = [
    ((X_UP_W, Y_UP_SW), (X_UP_W, Y_UP_NE), (-1, 0)),
    ((X_UP_W, Y_UP_NE), (X_UP_JOG, Y_UP_NE), (0, 1)),
    ((X_UP_JOG, Y_UP_NE), (X_UP_JOG, Y_LOW_NE), (1, 0)),
    ((X_UP_JOG, Y_LOW_NE), (X_UP_E, Y_LOW_NE), (0, 1)),
    ((X_UP_E, Y_LOW_NE), (X_UP_E, Y_UP_SW), (1, 0)),
    ((X_UP_E, Y_UP_SW), (X_UP_W, Y_UP_SW), (0, -1)),
]
for p0, p1, ov in upper_edges:
    add_folded_copper_edge(p0, p1, Z_UPPER_CEIL, Z_UPPER_TOP, ov, folded=False)
for cx, cy, sx, sy in [
    (X_UP_W, Y_UP_SW, -1, -1), (X_UP_W, Y_UP_NE, -1, 1),
    (X_UP_JOG, Y_UP_NE, 1, 1), (X_UP_E, Y_LOW_NE, 1, 1), (X_UP_E, Y_UP_SW, 1, -1),
]:
    add_copper_corner_cap(cx, cy, sx, sy, Z_UPPER_CEIL, Z_UPPER_TOP)

# 10B. Central Red Attica Brick Chimney Stack & 2026 Patinated Copper Cap (HABS Sheet 4-6)
CX0, CX1 = px_to_x(497), px_to_x(528)   # -0.129 .. +1.204 (1.33 m)
CY0, CY1 = py_to_y(274), py_to_y(239)   # +1.118 .. +2.624 (1.51 m)
# Patinated copper base flashing plinth (Z_UPPER_TOP .. Z_UPPER_TOP+0.16), brick rises cleanly above it -> 0 SAT overlap!
G_COPPER.add_box(CX0 - 0.04, CY0 - 0.04, Z_UPPER_TOP, CX1 + 0.04, CY1 + 0.04, Z_UPPER_TOP + 0.16, "copper")
G_COPPER.add_box(CX0, CY0, Z_UPPER_TOP + 0.16, CX1, CY1, Z_CHIMNEY_BRICK, "brick")
# Patinated copper chimney cap with recessed dark flue reveal
G_COPPER.add_box(CX0 - 0.06, CY0 - 0.06, Z_CHIMNEY_BRICK, CX1 + 0.06, CY1 + 0.06, Z_CHIMNEY_CAP, "copper")
G_COPPER.add_box(CX0 + 0.16, CY0 + 0.16, Z_CHIMNEY_CAP, CX1 - 0.16, CY1 - 0.16, Z_CHIMNEY_CAP + 0.06, "copper")

# =============================================================================
# 11. SIGNATURE EXTERIOR ACCESSORIES (HABS SHEETS 14, 15, 16)
# =============================================================================
# 11A. Paolo Soleri Wind Bell #3 at Entry Overhang Corner (Exact HABS Sheet 16 & Daguerre 10.24-17!)
wb_x, wb_y = X_ENTRY_E + 0.28, Y_LOW_SW + 0.24
# Suspension rod from soffit (Z_LOW_SOFFIT down to 2.24m)
G_EXTACC.add_cyl(wb_x, wb_y, 2.24, Z_LOW_SOFFIT, 0.012, "dark_iron", 8)
# 7-tier finned rib spine (Sheet 16!)
for k in range(7):
    rz = 2.26 + k * 0.052
    G_EXTACC.add_box(wb_x - 0.085, wb_y - 0.012, rz, wb_x + 0.085, wb_y + 0.012, rz + 0.018, "bronze")
# Cast ribbed bronze bell cone (Z = 1.98..2.24)
G_EXTACC.add_cyl(wb_x, wb_y, 1.98, 2.24, 0.095, "bronze", 12, r_top=0.055)
# Chain & hanging diamond clapper fin (Z = 1.66..1.98)
G_EXTACC.add_cyl(wb_x, wb_y, 1.84, 1.98, 0.008, "dark_iron", 6)
G_EXTACC.add_box(wb_x - 0.065, wb_y - 0.008, 1.66, wb_x + 0.065, wb_y + 0.008, 1.84, "copper")

# 11B. Pierced Copper Samara Hanging Pendant Lights under Entry & Driveway Eaves (HABS Sheet 15 & wp_03!)
for hx, hy in [(X_CORE_W - 0.55, Y_LOW_SW + 0.28), (X_GUEST_IN + 0.65, Y_LOW_NE - 0.24)]:
    G_EXTACC.add_cyl(hx, hy, 2.48, Z_LOW_SOFFIT, 0.010, "dark_iron", 8)
    # Tapered triangular/pyramidal pierced copper lantern (Sheet 15: 2'-0" drop)
    G_EXTACC.add_cyl(hx, hy, 2.02, 2.48, 0.016, "copper", 4, r_top=0.115)
    G_EXTACC.add_cyl(hx, hy, 2.48, 2.53, 0.125, "copper", 4, r_top=0.025)

# 11C. Iconic Samara Motif Garden Bench on SE Terrace (Exact HABS Sheet 14: 8'-0" winged mahogany slab on 3 stone piers!)
bx, by = X_TERR_E - 1.45, Y_LIV_RET + 1.80
# 3 sculptural limestone base plinth blocks resting solidly on terrace (Z_LIVING..Z_LIVING+0.38)
G_EXTACC.add_box(bx - 0.30, by - 0.92, Z_LIVING, bx + 0.20, by - 0.50, Z_LIVING + 0.38, "stone")
G_EXTACC.add_box(bx - 0.42, by - 0.22, Z_LIVING, bx + 0.12, by + 0.22, Z_LIVING + 0.38, "stone")
G_EXTACC.add_box(bx - 0.30, by + 0.50, Z_LIVING, bx + 0.20, by + 0.92, Z_LIVING + 0.38, "stone")
# Chevron winged Philippine mahogany bench slab (Z_LIVING+0.38..+0.445)
bench_poly = [
    (bx - 0.38, by - 1.15), (bx + 0.18, by - 0.98), (bx + 0.26, by),
    (bx + 0.18, by + 0.98), (bx - 0.38, by + 1.15), (bx - 0.18, by),
]
G_EXTACC.add_prism(bench_poly, Z_LIVING + 0.38, Z_LIVING + 0.445, "mahogany")

# 11D. Recessed Soffit Downlight Bezels under Carport & Entry Overhang (Daguerre 10.24-17!)
for lx, ly in [
    (X_CORE_W - 2.6, Y_CAR_S + 2.8), (X_CORE_W - 2.6, Y_CAR_S + 5.8),
    (X_CORE_W + 0.8, Y_LOW_SW + 0.36), (X_CORE_W + 2.4, Y_LOW_SW + 0.36),
    (X_ENTRY_E - 0.6, Y_LOW_SW + 0.36),
]:
    G_EXTACC.add_cyl(lx, ly, Z_LOW_SOFFIT - 0.015, Z_LOW_SOFFIT, 0.085, "ceil_glow", 14)

# 11E. Architectural Shrubbery Accent inside the Built-In Brick Terrace Planter (strictly between the 4 posts -> 0 SAT!)
for gx, gy, gr in [
    (X_DINE_E + 2.19, Y_TERR_N - 0.80, 0.30),
    (X_DINE_E + 3.67, Y_TERR_N - 0.80, 0.32),
    (X_DINE_E + 5.15, Y_TERR_N - 0.80, 0.30),
]:
    G_EXTACC.add_cyl(gx, gy, Z_LIVING + 0.42, Z_LIVING + 0.72, gr, "foliage", 10, r_top=gr * 0.72)


# =============================================================================
# 12. INTERIOR ARCHITECTURE: FIREPLACE, STEPS, PARTITIONS, BOARD-AND-BATTEN, CARPETS
# =============================================================================
# 12A. Central Attica Brick Fireplace Core (HABS Sheet 3, Sheet 6 Section A-A, Sharing-Your-Love!)
# Massive brick masonry hearth breast anchored cleanly from Z_LIVING (0.100) to Z_UPPER_CEIL (3.365)
# Back brick wall behind firebox (X_FIRE_W .. X_FIRE_BACK, Y_SOFA_N .. Y_FIRE_N + 0.35)
G_INT_ARCH.add_box(X_FIRE_W, Y_SOFA_N, Z_LIVING, X_FIRE_BACK, Y_FIRE_N + 0.35, Z_UPPER_CEIL, "brick")
# South brick cheek & raised fireplace bench return (X_FIRE_BACK .. X_LIV_W + 0.25, Y_SOFA_N .. Y_SOFA_N + 0.56)
G_INT_ARCH.add_box(X_FIRE_BACK, Y_SOFA_N, Z_LIVING, X_LIV_W + 0.25, Y_SOFA_N + 0.56, Z_UPPER_CEIL, "brick")
# North brick cheek (X_FIRE_BACK .. X_LIV_W + 0.25, Y_FIRE_N - 0.15 .. Y_FIRE_N + 0.35)
G_INT_ARCH.add_box(X_FIRE_BACK, Y_FIRE_N - 0.15, Z_LIVING, X_LIV_W + 0.25, Y_FIRE_N + 0.35, Z_UPPER_CEIL, "brick")
# Cantilevered brick lintel & upper chimney breast above firebox opening (Z = 1.48 .. Z_UPPER_CEIL)
G_INT_ARCH.add_box(X_FIRE_BACK, Y_SOFA_N + 0.56, 1.48, X_LIV_W + 0.25, Y_FIRE_N - 0.15, Z_UPPER_CEIL, "brick")
# Recessed darkened firebrick back lining + raised Cherokee red hearth slab (Z = 0.100..0.28)
G_INT_ARCH.add_box(X_FIRE_BACK, Y_SOFA_N + 0.56, Z_LIVING, X_LIV_W + 0.62, Y_FIRE_N - 0.15, Z_LIVING + 0.18, "cherokee")
G_INT_ARCH.add_box(X_FIRE_BACK, Y_SOFA_N + 0.56, Z_LIVING + 0.18, X_FIRE_BACK + 0.08, Y_FIRE_N - 0.15, 1.48, "firebox")
# Wrought-iron fireplace grate, stacked hardwood logs, and warm glowing embers (Sharing-Your-Love!)
G_INT_ARCH.add_box(X_FIRE_BACK + 0.14, Y_SOFA_N + 0.85, Z_LIVING + 0.18, X_FIRE_BACK + 0.54, Y_FIRE_N - 0.45, Z_LIVING + 0.24, "dark_iron")
for ly_bar in np.linspace(Y_SOFA_N + 0.92, Y_FIRE_N - 0.52, 7):
    G_INT_ARCH.add_box(X_FIRE_BACK + 0.12, ly_bar - 0.015, Z_LIVING + 0.24, X_FIRE_BACK + 0.56, ly_bar + 0.015, Z_LIVING + 0.27, "dark_iron")
# Glowing embers + charred logs on grate
G_INT_ARCH.add_box(X_FIRE_BACK + 0.18, Y_SOFA_N + 0.98, Z_LIVING + 0.27, X_FIRE_BACK + 0.46, Y_FIRE_N - 0.58, Z_LIVING + 0.34, "fire_glow")
G_INT_ARCH.add_box(X_FIRE_BACK + 0.20, Y_SOFA_N + 1.02, Z_LIVING + 0.34, X_FIRE_BACK + 0.44, Y_FIRE_N - 0.62, Z_LIVING + 0.44, "mahogany")
# Taliesin mahogany brick-wall sconce on fireplace north cheek (wp_01!)
G_INT_ARCH.add_box(X_LIV_W + 0.25, Y_FIRE_N + 0.02, 1.85, X_LIV_W + 0.44, Y_FIRE_N + 0.24, 1.98, "mahogany")
G_INT_ARCH.add_box(X_LIV_W + 0.28, Y_FIRE_N + 0.05, 1.83, X_LIV_W + 0.41, Y_FIRE_N + 0.21, 1.85, "lamp_glow")

# 12B. Built-In Philippine Mahogany Media Credenza & Horizontal Wood Wall between Fireplace & Dining (wp_01!)
G_INT_ARCH.add_box(X_FIRE_BACK, Y_FIRE_N + 0.35, Z_LIVING, X_LIV_W + 0.05, Y_BACK - 0.35, Z_UPPER_CEIL, "batten")
G_INT_ARCH.add_box(X_LIV_W + 0.05, Y_FIRE_N + 0.38, Z_LIVING, X_LIV_W + 0.56, Y_BACK - 0.40, Z_LIVING + 0.88, "mahogany")
# Credenza countertop overhang & slender vertical mahogany pulls
G_INT_ARCH.add_box(X_LIV_W + 0.05, Y_FIRE_N + 0.35, Z_LIVING + 0.88, X_LIV_W + 0.60, Y_BACK - 0.37, Z_LIVING + 0.92, "mahogany")
for py_p in [Y_FIRE_N + 0.88, Y_FIRE_N + 1.38, Y_FIRE_N + 1.50]:
    G_INT_ARCH.add_box(X_LIV_W + 0.56, py_p - 0.01, Z_LIVING + 0.64, X_LIV_W + 0.59, py_p + 0.01, Z_LIVING + 0.78, "bronze")

# 12C. Interior Transition Steps (Golden-Ochre Carpeted — Exact 3 Treads to Sofa Gallery & 3 Treads to Dining!)
# 3 full-width steps descending from Upper Sofa Gallery (Z_MAIN) into Sunken Living Room (Z_LIVING)
tr_d = 0.34
for i in range(3):
    sy0 = Y_SOFA_N + i * tr_d
    sy1 = sy0 + tr_d
    top_z = Z_MAIN + 0.018 - (i + 1) * (Z_MAIN - Z_LIVING) / 3.0
    G_INT_ARCH.add_box(X_LIV_W + 0.62, sy0, Z_LIVING, X_LIV_E - 0.12, sy1, top_z, "carpet")
# Carpet riser nosing seamlessly covering the top edge of the Z_MAIN slab!
G_INT_ARCH.add_box(X_LIV_W + 0.62, Y_SOFA_N - 0.02, Z_MAIN + 0.018 - (Z_MAIN - Z_LIVING) / 3.0, X_LIV_E - 0.12, Y_SOFA_N, Z_MAIN + 0.018, "carpet")
# Upper Sofa Gallery golden carpet (18mm thick resting cleanly on Z_MAIN — 0 SAT overlap!)
G_INT_ARCH.add_box(X_ENTRY_E + 0.05, Y_LIV_SW + W_BRK + 0.02, Z_MAIN, X_LIV_E - 0.12, Y_SOFA_N, Z_MAIN + 0.018, "carpet")
# Sunken Living Room golden carpet (cleanly terminates before 3 dining steps at Y_BACK - 1.02 -> 0 SAT overlap!)
G_INT_ARCH.add_box(X_LIV_W + 0.65, Y_SOFA_N + 3 * tr_d, Z_LIVING, X_DINE_E - 0.14, Y_BACK - 1.02, Z_LIVING + 0.018, "carpet")
G_INT_ARCH.add_box(X_DINE_E - 0.14, Y_SOFA_N + 3 * tr_d, Z_LIVING, X_LIV_E - 0.65, Y_BACK - 0.65, Z_LIVING + 0.018, "carpet")
# 3 golden-carpeted steps rising from Sunken Living Room to Elevated Dining Room (wp_01 & Sharing-Your-Love!)
for i in range(3):
    sy0 = Y_BACK - 1.02 + i * 0.34
    sy1 = sy0 + 0.34
    top_z = Z_LIVING + (i + 1) * (Z_MAIN - Z_LIVING) / 3.0
    G_INT_ARCH.add_box(X_LIV_W + 0.60, sy0, Z_LIVING, X_DINE_E - 0.14, sy1, top_z, "carpet")
# Dining Room centered golden carpet (leaving Cherokee red concrete perimeter visible — Daguerre 10.24-65!)
G_INT_ARCH.add_box(X_CORE_W + 0.55, Y_BACK + 0.10, Z_MAIN, X_DINE_E - 0.65, Y_DINE_N - 0.65, Z_MAIN + 0.018, "carpet")

# 12D. Lowered Living Room Perimeter Cove Soffit & Recessed Square Mahogany Light Panels (Daguerre 10.24-67 & wp_05!)
Z_COVE = Z_LOW_SOFFIT  # 2.685 m
# Mahogany-trimmed perimeter ceiling soffit (clean non-overlapping corner butt -> 0 SAT!)
G_INT_ARCH.add_box(X_DINE_E, Y_BACK - 0.68, Z_COVE, X_LIV_E - 0.10, Y_BACK - 0.10, Z_COVE + 0.18, "plaster")
G_INT_ARCH.add_box(X_DINE_E, Y_BACK - 0.72, Z_COVE - 0.02, X_LIV_E - 0.72, Y_BACK - 0.68, Z_COVE + 0.18, "mahogany")
G_INT_ARCH.add_box(X_LIV_E - 0.68, Y_LIV_RET, Z_COVE, X_LIV_E - 0.10, Y_BACK - 0.68, Z_COVE + 0.18, "plaster")
G_INT_ARCH.add_box(X_LIV_E - 0.72, Y_LIV_RET, Z_COVE - 0.02, X_LIV_E - 0.68, Y_BACK - 0.68, Z_COVE + 0.18, "mahogany")
# Recessed square ceiling light panels along perimeter soffit & main upper living ceiling (wp_05!)
for lx_l in [X_DINE_E + 0.9, X_DINE_E + 2.6, X_DINE_E + 4.3, X_DINE_E + 5.7]:
    G_INT_ARCH.add_box(lx_l - 0.18, Y_BACK - 0.50, Z_COVE - 0.016, lx_l + 0.18, Y_BACK - 0.26, Z_COVE, "ceil_glow")
# Iconic mahogany-framed square recessed skylight/panel in main living ceiling (wp_05 top-left!)
G_INT_ARCH.add_box(X_LIV_W + 3.6, Y_SOFA_N + 0.6, Z_UPPER_CEIL - 0.025, X_LIV_W + 4.5, Y_SOFA_N + 1.5, Z_UPPER_CEIL, "mahogany")
G_INT_ARCH.add_box(X_LIV_W + 3.72, Y_SOFA_N + 0.72, Z_UPPER_CEIL - 0.032, X_LIV_W + 4.38, Y_SOFA_N + 1.38, Z_UPPER_CEIL - 0.016, "ceil_glow")
# Round recessed ceiling downlights in Living & Dining plaster ceiling
for dx, dy in [
    (X_LIV_W + 2.2, Y_LIV_SW + 1.2), (X_LIV_W + 5.2, Y_LIV_SW + 1.2), (X_LIV_W + 8.0, Y_LIV_SW + 1.2),
    (X_CORE_W + 1.8, Y_BACK + 1.8), (X_CORE_W + 4.2, Y_BACK + 1.8),
]:
    G_INT_ARCH.add_cyl(dx, dy, Z_UPPER_CEIL - 0.016, Z_UPPER_CEIL, 0.08, "ceil_glow", 12)

# 12E. Interior Partitions (Exact HABS Sheet 3 Room Divisions with Clean Door Openings — 0 SAT Overlaps!)
W_INT = 0.14  # Interior mahogany board-and-batten / brick partition thickness

def add_wall_with_door(axis, fixed_c, t0, t1, z0, z1, door_center, door_w=0.86, door_h=1.96, mat_key="batten", add_leaf=True):
    d0 = door_center - door_w / 2.0
    d1 = door_center + door_w / 2.0
    def put(u0, u1, v0, v1, zz0, zz1, mk):
        if axis == "X":
            G_INT_ARCH.add_box(u0, fixed_c + v0, zz0, u1, fixed_c + v1, zz1, mk)
        else:
            G_INT_ARCH.add_box(fixed_c + v0, u0, zz0, fixed_c + v1, u1, zz1, mk)
    if d0 > t0 + 0.02:
        put(t0, d0, -W_INT / 2, W_INT / 2, z0, z1, mat_key)
    if t1 > d1 + 0.02:
        put(d1, t1, -W_INT / 2, W_INT / 2, z0, z1, mat_key)
    if z1 > z0 + door_h + 0.02:
        put(d0, d1, -W_INT / 2, W_INT / 2, z0 + door_h, z1, mat_key)
    # Mahogany door jambs strictly flush inside opening thickness (0 SAT overlap with wall!)
    put(d0, d0 + 0.035, -W_INT / 2, W_INT / 2, z0, z0 + door_h, "mahogany")
    put(d1 - 0.035, d1, -W_INT / 2, W_INT / 2, z0, z0 + door_h, "mahogany")
    if add_leaf:
        # Door panel recessed cleanly in frame
        put(d0 + 0.04, d1 - 0.04, -0.022, 0.022, z0 + 0.01, z0 + door_h - 0.02, "mahogany")
        put(d1 - 0.16, d1 - 0.12, 0.022, 0.048, z0 + 0.92, z0 + 1.08, "bronze")

# Lowered ceiling soffit covering Foyer, Utility, and Kitchen (placed in G_ROOFS so architectural cutaway reveals Kitchen/Utility/Foyer!)
G_ROOFS.add_box(X_CORE_W + W_BRK, Y_UP_SW, Z_LOW_SOFFIT, X_FIRE_W, Y_BACK, Z_LOW_SOFFIT + 0.14, "plaster")
G_ROOFS.add_box(X_FIRE_W, Y_UP_SW, Z_LOW_SOFFIT, X_ENTRY_E - W_BRK, Y_SOFA_N, Z_LOW_SOFFIT + 0.14, "plaster")
# Divider between Hall Bath (X_BATH_W..X_CORE_W) & Foyer (X_CORE_W..X_ENTRY_E)
G_INT_ARCH.add_box(X_CORE_W - W_INT / 2, Y_FRONT + W_BRK, Z_MAIN, X_CORE_W + W_INT / 2, Y_GUEST_S, Z_LOW_SOFFIT, "batten")
# Divider between Study & Hall Bath (X_BATH_W)
G_INT_ARCH.add_box(X_BATH_W - W_INT / 2, Y_FRONT + W_BRK, Z_MAIN, X_BATH_W + W_INT / 2, Y_GUEST_S, Z_LOW_SOFFIT, "batten")
# Private Wing Hallway South Wall (Study & Hall Bath north wall at Y_GUEST_S, with doors to Study & Hall Bath!)
add_wall_with_door("X", Y_GUEST_S, X_MSTR_W, X_BATH_W - W_INT / 2, Z_MAIN, Z_LOW_SOFFIT, X_BATH_W - 1.25, 0.86, 1.96, "batten", False)
add_wall_with_door("X", Y_GUEST_S, X_BATH_W + W_INT / 2, X_CORE_W - W_INT / 2, Z_MAIN, Z_LOW_SOFFIT, 0.5 * (X_BATH_W + X_CORE_W), 0.78, 1.96, "batten", True)
# Private Wing Hallway North Wall (Master Bedroom & Master Bath south wall at Y_HALL_N = +1.118, with Master door + iconic flush mahogany closets — wp_04!)
add_wall_with_door("X", Y_HALL_N, X_MSTR_W, X_CORE_W, Z_MAIN, Z_LOW_SOFFIT, X_CORE_W - 0.95, 0.86, 1.96, "batten", False)
# Iconic flush floor-to-ceiling mahogany closet bank lining the hallway (wp_04!)
for ci in range(4):
    cx0 = X_MSTR_W + 0.25 + ci * 0.96
    G_INT_ARCH.add_box(cx0, Y_HALL_N - W_INT / 2 - 0.025, Z_MAIN + 0.02, cx0 + 0.92, Y_HALL_N - W_INT / 2, Z_LOW_SOFFIT - 0.02, "mahogany")
    G_INT_ARCH.add_box(cx0 + 0.78, Y_HALL_N - W_INT / 2 - 0.048, Z_MAIN + 0.92, cx0 + 0.82, Y_HALL_N - W_INT / 2 - 0.025, Z_MAIN + 1.18, "mahogany")
# Accent red brick pier punctuating the Private Wing Hallway (wp_04 right side!)
G_INT_ARCH.add_box(X_CORE_W - 0.42, Y_GUEST_S + W_INT / 2, Z_MAIN, X_CORE_W, Y_GUEST_S + W_INT / 2 + 0.28, Z_LOW_SOFFIT, "brick")
# Guest Bedroom / Hallway end wall (X_MSTR_W, with Guest Bedroom door!)
add_wall_with_door("Y", X_MSTR_W, Y_GUEST_S + W_INT / 2, Y_HALL_N - W_INT / 2, Z_MAIN, Z_LOW_SOFFIT, 0.5 * (Y_GUEST_S + Y_HALL_N), 0.84, 1.96, "batten", False)
# Guest Bedroom / Master Bath wall (X_MSTR_W, Y_HALL_N .. Y_BACK - W_BRK)
G_INT_ARCH.add_box(X_MSTR_W - W_INT / 2, Y_HALL_N + W_INT / 2, Z_MAIN, X_MSTR_W + W_INT / 2, Y_BACK - W_BRK, Z_LOW_SOFFIT, "batten")
# Master Bedroom / Master Bath divider (X = X_MSTR_W + 1.65, with ensuite bath door!)
X_MBATH_E = X_MSTR_W + 1.65
add_wall_with_door("Y", X_MBATH_E, Y_HALL_N + W_INT / 2, Y_BACK - W_BRK, Z_MAIN, Z_LOW_SOFFIT, Y_HALL_N + 0.85, 0.76, 1.96, "batten", True)
# Master Bedroom / Kitchen solid brick-and-mahogany core wall (X_CORE_W, Y_HALL_N .. Y_BACK - W_BRK)
G_INT_ARCH.add_box(X_CORE_W - W_INT / 2, Y_HALL_N + W_INT / 2, Z_MAIN, X_CORE_W + W_INT / 2, Y_BACK - W_BRK, Z_LOW_SOFFIT, "batten")
# Utility / Mechanical Room Enclosure behind Foyer & Kitchen (non-overlapping L-corner -> 0 SAT!)
add_wall_with_door("X", -0.75, -2.05, X_FIRE_W, Z_MAIN, Z_LOW_SOFFIT, -1.05, 0.80, 1.96, "batten", True)
G_INT_ARCH.add_box(-2.05 - W_INT / 2, -0.75 + W_INT / 2, Z_MAIN, -2.05 + W_INT / 2, 1.35 - W_INT / 2, Z_LOW_SOFFIT, "batten")
G_INT_ARCH.add_box(-2.05 - W_INT / 2, 1.35 - W_INT / 2, Z_MAIN, X_FIRE_W, 1.35 + W_INT / 2, Z_LOW_SOFFIT, "batten")
# Hallway, Master, Guest & Study golden-ochre carpets (16mm thick, cleanly avoiding brick pier -> 0 SAT overlap!)
G_INT_ARCH.add_box(X_MSTR_W + 0.08, Y_GUEST_S + 0.09, Z_MAIN, X_CORE_W - 0.44, Y_HALL_N - 0.10, Z_MAIN + 0.016, "carpet")
G_INT_ARCH.add_box(X_CORE_W - 0.44, Y_GUEST_S + 0.36, Z_MAIN, X_CORE_W - 0.08, Y_HALL_N - 0.10, Z_MAIN + 0.016, "carpet")
G_INT_ARCH.add_box(X_MBATH_E + 0.25, Y_HALL_N + 0.25, Z_MAIN, X_CORE_W - 0.25, Y_BACK - 0.48, Z_MAIN + 0.016, "carpet")
G_INT_ARCH.add_box(X_GUEST_W + 0.45, Y_GUEST_S + 0.45, Z_MAIN, X_MSTR_W - 0.25, Y_GUEST_N - 0.45, Z_MAIN + 0.016, "carpet")
G_INT_ARCH.add_box(X_STUDY_W + 0.45, Y_FRONT + 0.45, Z_MAIN, X_BATH_W - 0.25, Y_GUEST_S - 0.25, Z_MAIN + 0.016, "carpet")
# Recessed circular hallway ceiling lights (wp_04!)
for hx_l in [X_MSTR_W + 1.0, X_MSTR_W + 2.8, X_MSTR_W + 4.6]:
    G_INT_ARCH.add_cyl(hx_l, 0.5 * (Y_GUEST_S + Y_HALL_N), Z_LOW_SOFFIT - 0.016, Z_LOW_SOFFIT, 0.075, "ceil_glow", 12)


# =============================================================================
# 13. LIVING ROOM & DINING ROOM ICONIC WRIGHT FURNITURE (2024 RESTORATION)
# =============================================================================
# 13A. Iconic 22-Foot Built-In Chartreuse/Lime-Green Banquette along 3-Slot Brick Wall (wp_05 & Daguerre 10.24-67!)
BZ = Z_MAIN + 0.018
bx0, bx1 = X_ENTRY_E + 0.20, X_LIV_BRK_E - W_BRK - 0.04
by_back = Y_LIV_SW + W_BRK + 0.02
# Recessed mahogany plinth + mahogany seat platform (length ~8.4 m!)
G_INT_PUB.add_box(bx0 + 0.08, by_back, BZ, bx1, by_back + 0.72, BZ + 0.16, "mahogany")
G_INT_PUB.add_box(bx0, by_back, BZ + 0.16, bx1, by_back + 0.86, BZ + 0.26, "mahogany")
# 6 segmented chartreuse/lime tweed seat cushions & angled backrest cushions
n_cush = 6
cw_s = (bx1 - bx0) / n_cush
for i in range(n_cush):
    c0 = bx0 + i * cw_s + 0.012
    c1 = bx0 + (i + 1) * cw_s - 0.012
    G_INT_PUB.add_box(c0, by_back + 0.16, BZ + 0.26, c1, by_back + 0.84, BZ + 0.42, "lime")
    G_INT_PUB.add_box(c0, by_back + 0.02, BZ + 0.42, c1, by_back + 0.18, BZ + 0.86, "lime")
# Wrap-around L-return banquette along SE brick wall corner (Daguerre 10.24-67!)
G_INT_PUB.add_box(bx1 - 0.82, by_back + 0.86, BZ + 0.16, bx1, Y_LIV_RET - W_BRK - 0.04, BZ + 0.26, "mahogany")
G_INT_PUB.add_box(bx1 - 0.80, by_back + 0.88, BZ + 0.26, bx1 - 0.16, Y_LIV_RET - W_BRK - 0.06, BZ + 0.42, "lime")
G_INT_PUB.add_box(bx1 - 0.18, by_back + 0.88, BZ + 0.42, bx1 - 0.02, Y_LIV_RET - W_BRK - 0.06, BZ + 0.86, "lime")
# Vibrant Kay Christian accent pillows along the banquette (magenta, burnt-orange, golden-ochre — wp_05!)
pillow_specs = [
    (bx0 + 0.75, "orange"), (bx0 + 1.25, "magenta"), (bx0 + 2.45, "ochre"),
    (bx0 + 3.10, "magenta"), (bx0 + 4.55, "orange"), (bx0 + 5.20, "ochre"),
    (bx0 + 6.45, "magenta"), (bx0 + 7.25, "orange"),
]
for px_p, pm in pillow_specs:
    G_INT_PUB.add_box(px_p - 0.19, by_back + 0.19, BZ + 0.43, px_p + 0.19, by_back + 0.31, BZ + 0.76, pm)

# 13B. 4 Continuous Horizontal Philippine Mahogany Bookshelves spanning the 3-Slot Brick Wall (IMG_5982 & wp_05!)
book_mats = ["book_blue", "book_red", "book_green", "book_tan", "ochre"]
for si, sh_z in enumerate([BZ + 0.96, BZ + 1.30, BZ + 1.64, BZ + 1.98]):
    G_INT_PUB.add_box(bx0 - 0.10, by_back, sh_z, bx1, by_back + 0.26, sh_z + 0.036, "mahogany")
    # Wrap shelf around SE brick return wall
    G_INT_PUB.add_box(bx1 - 0.26, by_back + 0.26, sh_z, bx1, Y_LIV_RET - W_BRK - 0.04, sh_z + 0.036, "mahogany")
    # Populate bookshelves strictly between vertical slot windows (wide margin so 0 books cross glass!)
    for bi in range(14):
        bk_x = bx0 + 0.35 + bi * 0.56 + (si % 2) * 0.14
        if any(sx - 0.28 < bk_x < sx + slot_w + 0.12 for sx in slot_xs):
            continue
        if bk_x + 0.24 > bx1 - 0.30:
            continue
        for k in range(3):
            bh = 0.20 + ((bi + k + si) % 3) * 0.032
            G_INT_PUB.add_box(bk_x + k * 0.048, by_back + 0.04, sh_z + 0.036, bk_x + k * 0.048 + 0.036, by_back + 0.22, sh_z + 0.036 + bh, book_mats[(bi + k + si) % len(book_mats)])

# 13C. Wright Writing Desk on Raised Cherokee Red Corner Plinth + Taliesin Tiered Column Lamp (Daguerre 10.24-67!)
dx_p, dy_p = X_LIV_E - 0.85, Y_LIV_RET - 0.35
G_INT_PUB.add_box(dx_p - 0.65, dy_p - 0.50, Z_MAIN, dx_p + 0.55, dy_p + 0.45, Z_MAIN + 0.16, "cherokee")
# Slatted-base mahogany desk
G_INT_PUB.add_box(dx_p - 0.52, dy_p - 0.35, Z_MAIN + 0.16, dx_p + 0.42, dy_p + 0.30, Z_MAIN + 0.86, "mahogany")
G_INT_PUB.add_box(dx_p - 0.62, dy_p - 0.42, Z_MAIN + 0.86, dx_p + 0.52, dy_p + 0.38, Z_MAIN + 0.90, "mahogany")
# Iconic Taliesin tiered wood column floor lamp (cleanly stacked tiers -> 0 SAT overlap!)
def add_taliesin_lamp(lx_t, ly_t, z_base, n_tiers=5, z_start=0.44, step_z=0.28):
    G_INT_PUB.add_box(lx_t - 0.11, ly_t - 0.11, z_base, lx_t + 0.11, ly_t + 0.11, z_base + z_start, "mahogany")
    cur_z = z_base + z_start
    for _ in range(n_tiers):
        G_INT_PUB.add_box(lx_t - 0.13, ly_t - 0.13, cur_z, lx_t + 0.13, ly_t + 0.13, cur_z + 0.10, "lamp_glow")
        G_INT_PUB.add_box(lx_t - 0.22, ly_t - 0.22, cur_z + 0.10, lx_t + 0.22, ly_t + 0.22, cur_z + 0.13, "mahogany")
        G_INT_PUB.add_box(lx_t - 0.11, ly_t - 0.11, cur_z + 0.13, lx_t + 0.11, ly_t + 0.11, cur_z + step_z, "mahogany")
        cur_z += step_z

add_taliesin_lamp(X_LIV_E + 0.12, Y_LIV_RET - W_BRK - 0.22, Z_MAIN, 5, 0.44, 0.28)

# 13D. Sunken Living Room Centerpiece: Aris Georges Woven Samara Rug, Cubic Hassocks, Coffee Tables & Lounge Chairs!
LZ = Z_LIVING + 0.018  # Top of golden sunken carpet = 0.118 m
# Aris Georges Woven Samara Area Rug (4.6 m x 1.85 m, 12mm thick above carpet — 0 SAT overlap!)
RUG_X0, RUG_X1 = X_LIV_W + 1.85, X_LIV_W + 6.45
RUG_Y0, RUG_Y1 = Y_SOFA_N + 1.50, Y_SOFA_N + 3.35
G_INT_PUB.add_artwork_panel(RUG_X0, RUG_Y0, LZ, RUG_X1, RUG_Y1, LZ + 0.012, "rug", "+Z")

# 3 Iconic Wright Low Square Mahogany Coffee Tables & 6 Cubic Mahogany Hassocks/Ottomans (wp_05!)
for ti, (tx, ty) in enumerate([(RUG_X0 + 0.95, RUG_Y0 - 0.25), (RUG_X0 + 2.35, RUG_Y0 - 0.25), (RUG_X0 + 3.75, RUG_Y0 - 0.25)]):
    tz_base = LZ + (0.012 if ty > RUG_Y0 else 0.0)
    # Recessed cross pedestal + beveled square mahogany top
    G_INT_PUB.add_box(tx - 0.20, ty - 0.20, tz_base, tx + 0.20, ty + 0.20, tz_base + 0.34, "mahogany")
    G_INT_PUB.add_box(tx - 0.42, ty - 0.42, tz_base + 0.34, tx + 0.42, ty + 0.42, tz_base + 0.38, "mahogany")
# 6 Cubic Hassocks (0.42m x 0.42m mahogany cubes with alternating lime-green & ochre cushions!)
hassocks = [
    (RUG_X0 + 0.45, RUG_Y0 + 0.48, "lime"), (RUG_X0 + 1.15, RUG_Y0 + 0.48, "ochre"),
    (RUG_X0 + 1.85, RUG_Y0 + 0.48, "lime"), (RUG_X0 + 2.55, RUG_Y0 + 0.48, "ochre"),
    (RUG_X0 + 3.25, RUG_Y0 + 0.48, "lime"), (RUG_X0 + 3.95, RUG_Y0 + 0.48, "ochre"),
]
for hx, hy, hm in hassocks:
    hz = LZ + 0.012
    G_INT_PUB.add_box(hx - 0.21, hy - 0.21, hz, hx + 0.21, hy + 0.21, hz + 0.30, "mahogany")
    G_INT_PUB.add_box(hx - 0.20, hy - 0.20, hz + 0.30, hx + 0.20, hy + 0.20, hz + 0.41, hm)

# 4 Wright Mid-Century Upholstered Lounge Chairs (clean non-overlapping seat/back/arm geometry -> 0 SAT!)
def add_wright_lounge_chair(cx, cy, z_base, facing, fabric):
    G_INT_PUB.add_box(cx - 0.38, cy - 0.38, z_base, cx + 0.38, cy + 0.38, z_base + 0.10, "mahogany")
    if facing == "-Y":
        G_INT_PUB.add_box(cx - 0.24, cy - 0.38, z_base + 0.10, cx + 0.24, cy + 0.20, z_base + 0.40, fabric)  # seat
        G_INT_PUB.add_box(cx - 0.40, cy + 0.20, z_base + 0.10, cx + 0.40, cy + 0.40, z_base + 0.78, fabric)  # back
        G_INT_PUB.add_box(cx - 0.40, cy - 0.38, z_base + 0.10, cx - 0.24, cy + 0.20, z_base + 0.60, fabric)  # arm L
        G_INT_PUB.add_box(cx + 0.24, cy - 0.38, z_base + 0.10, cx + 0.40, cy + 0.20, z_base + 0.60, fabric)  # arm R
    elif facing == "-X":
        G_INT_PUB.add_box(cx - 0.38, cy - 0.24, z_base + 0.10, cx + 0.20, cy + 0.24, z_base + 0.40, fabric)
        G_INT_PUB.add_box(cx + 0.20, cy - 0.40, z_base + 0.10, cx + 0.40, cy + 0.40, z_base + 0.78, fabric)
        G_INT_PUB.add_box(cx - 0.38, cy - 0.40, z_base + 0.10, cx + 0.20, cy - 0.24, z_base + 0.60, fabric)
        G_INT_PUB.add_box(cx - 0.38, cy + 0.24, z_base + 0.10, cx + 0.20, cy + 0.40, z_base + 0.60, fabric)
    else:  # +Y
        G_INT_PUB.add_box(cx - 0.24, cy - 0.20, z_base + 0.10, cx + 0.24, cy + 0.38, z_base + 0.40, fabric)
        G_INT_PUB.add_box(cx - 0.40, cy - 0.40, z_base + 0.10, cx + 0.40, cy - 0.20, z_base + 0.78, fabric)
        G_INT_PUB.add_box(cx - 0.40, cy - 0.20, z_base + 0.10, cx - 0.24, cy + 0.38, z_base + 0.60, fabric)
        G_INT_PUB.add_box(cx + 0.24, cy - 0.20, z_base + 0.10, cx + 0.40, cy + 0.38, z_base + 0.60, fabric)

add_wright_lounge_chair(RUG_X0 + 1.15, RUG_Y1 + 0.58, LZ, "-Y", "lime")
add_wright_lounge_chair(RUG_X0 + 3.15, RUG_Y1 + 0.58, LZ, "-Y", "ochre")
add_wright_lounge_chair(RUG_X1 + 0.85, RUG_Y0 + 0.85, LZ, "-X", "ochre")
add_wright_lounge_chair(RUG_X1 + 0.85, RUG_Y1 - 0.15, LZ, "-X", "orange")
# Perforated-side mahogany end table + Taliesin mahogany standing lamp (clean 10cm separation -> 0 SAT!)
G_INT_PUB.add_box(RUG_X0 + 2.02, RUG_Y1 + 0.22, LZ, RUG_X0 + 2.48, RUG_Y1 + 0.66, LZ + 0.54, "mahogany")
fl_x, fl_y = RUG_X0 + 2.25, RUG_Y1 + 0.96
G_INT_PUB.add_box(fl_x - 0.18, fl_y - 0.18, LZ, fl_x + 0.18, fl_y + 0.18, LZ + 0.04, "mahogany")
G_INT_PUB.add_box(fl_x - 0.12, fl_y - 0.12, LZ + 0.04, fl_x + 0.12, fl_y + 0.12, LZ + 1.18, "mahogany")
G_INT_PUB.add_box(fl_x - 0.20, fl_y - 0.20, LZ + 1.18, fl_x + 0.20, fl_y + 0.20, LZ + 1.62, "lamp_glow")
G_INT_PUB.add_box(fl_x - 0.24, fl_y - 0.24, LZ + 1.62, fl_x + 0.24, fl_y + 0.24, LZ + 1.66, "mahogany")

# 13E. Full-Height Pleated Oatmeal Draperies framing Living & Dining Glass Doors (Daguerre 10.24-65 & 67!)
for dr_x in [X_DINE_E + 0.28, X_DINE_E + 2.55, X_DINE_E + 4.85]:
    G_INT_PUB.add_box(dr_x - 0.14, Y_BACK - 0.26, Z_LIVING + 0.02, dr_x + 0.14, Y_BACK - 0.16, Z_LOW_SOFFIT - 0.02, "oatmeal")
for dr_y in [Y_LIV_RET + 0.28, Y_BACK - 0.38]:
    G_INT_PUB.add_box(X_LIV_E - 0.26, dr_y - 0.14, Z_LIVING + 0.02, X_LIV_E - 0.16, dr_y + 0.14, Z_LOW_SOFFIT - 0.02, "oatmeal")

# 13F. ELEVATED DINING ROOM: Mahogany Slab Table, 6 Iconic 5-Cutout Samara High-Back Chairs & Japanese Screen!
DZ = Z_MAIN + 0.018
dt_cx = 0.5 * (X_CORE_W + X_DINE_E) + 0.15
dt_cy = 0.5 * (Y_BACK + Y_DINE_N) + 0.10
# 2.80 m x 1.04 m Philippine mahogany slab table on 3 solid vertical slab legs (Daguerre 10.24-65!)
G_INT_PUB.add_box(dt_cx - 1.40, dt_cy - 0.52, DZ + 0.72, dt_cx + 1.40, dt_cy + 0.52, DZ + 0.77, "mahogany")
for lx_leg in [dt_cx - 1.05, dt_cx, dt_cx + 1.05]:
    G_INT_PUB.add_box(lx_leg - 0.035, dt_cy - 0.36, DZ, lx_leg + 0.035, dt_cy + 0.36, DZ + 0.72, "mahogany")
# Center modesty spine split cleanly around middle leg panel (0 SAT overlap!)
G_INT_PUB.add_box(dt_cx - 1.015, dt_cy - 0.025, DZ + 0.16, dt_cx - 0.035, dt_cy + 0.025, DZ + 0.72, "mahogany")
G_INT_PUB.add_box(dt_cx + 0.035, dt_cy - 0.025, DZ + 0.16, dt_cx + 1.015, dt_cy + 0.025, DZ + 0.72, "mahogany")
# Frank Lloyd Wright Schumacher Geometric Table Runner (12mm proud of table top -> 0 SAT overlap!)
G_INT_PUB.add_artwork_panel(dt_cx - 1.32, dt_cy - 0.18, DZ + 0.77, dt_cx + 1.32, dt_cy + 0.18, DZ + 0.782, "runner", "+Z")
# Porcelain place settings & red taper candles in brass holders (wp_02 & kitchen-370!)
for px_s in [dt_cx - 0.85, dt_cx, dt_cx + 0.85]:
    for py_s in [dt_cy - 0.34, dt_cy + 0.34]:
        G_INT_PUB.add_cyl(px_s, py_s, DZ + 0.77, DZ + 0.79, 0.12, "porcelain", 14)
        G_INT_PUB.add_cyl(px_s + 0.16, py_s, DZ + 0.77, DZ + 0.88, 0.03, "glass", 10)
for cx_c in [dt_cx - 0.24, dt_cx, dt_cx + 0.24]:
    G_INT_PUB.add_cyl(cx_c, dt_cy, DZ + 0.782, DZ + 0.84, 0.028, "bronze", 10)
    G_INT_PUB.add_cyl(cx_c, dt_cy, DZ + 0.84, DZ + 1.12, 0.012, "red_candle", 8)

# 6 Iconic High-Back Samara Dining Chairs (exact T-fin tapered back with 5 graduated cutouts — 0 SAT!)
def add_samara_dining_chair(cx, cy, z_base, facing_y, cush_mat):
    fy = 1.0 if facing_y > 0 else -1.0
    yb0 = cy - fy * 0.24
    yb1 = cy - fy * 0.19
    y_lo, y_hi = min(yb0, yb1), max(yb0, yb1)
    # Seat platform strictly in front of backrest (0 overlap!)
    ys_front = cy + fy * 0.20
    ys_back = cy - fy * 0.18
    ys0, ys1 = min(ys_front, ys_back), max(ys_front, ys_back)
    G_INT_PUB.add_box(cx - 0.22, ys0, z_base + 0.38, cx + 0.22, ys1, z_base + 0.42, "mahogany")
    G_INT_PUB.add_box(cx - 0.21, ys0 + 0.01, z_base + 0.42, cx + 0.21, ys1 - 0.01, z_base + 0.54, cush_mat)
    # Front slab leg support
    yf0, yf1 = cy + fy * 0.14, cy + fy * 0.19
    G_INT_PUB.add_box(cx - 0.19, min(yf0, yf1), z_base, cx + 0.19, max(yf0, yf1), z_base + 0.38, "mahogany")
    # Tall sculptural Samara backrest (total height 1.24m) with 5 graduated cutout slots (insets -> 0 SAT!)
    G_INT_PUB.add_box(cx - 0.19, y_lo, z_base, cx - 0.075, y_hi, z_base + 1.24, "mahogany")
    G_INT_PUB.add_box(cx + 0.075, y_lo, z_base, cx + 0.19, y_hi, z_base + 1.24, "mahogany")
    G_INT_PUB.add_box(cx - 0.075, y_lo + 0.008, z_base, cx + 0.075, y_hi - 0.008, z_base + 0.72, "mahogany")
    for k, (bz, bh) in enumerate([(0.75, 0.055), (0.835, 0.050), (0.925, 0.046), (1.025, 0.042), (1.14, 0.045)]):
        G_INT_PUB.add_box(cx - 0.075, y_lo + 0.008, z_base + bz, cx + 0.075, y_hi - 0.008, z_base + bz + bh, "mahogany")
    # Rear perpendicular stabilizing fin
    y_fin0 = cy - fy * 0.36
    y_fin1 = cy - fy * 0.24
    G_INT_PUB.add_box(cx - 0.018, min(y_fin0, y_fin1), z_base, cx + 0.018, max(y_fin0, y_fin1), z_base + 0.92, "mahogany")

for idx, cx_ch in enumerate([dt_cx - 0.85, dt_cx, dt_cx + 0.85]):
    add_samara_dining_chair(cx_ch, dt_cy - 0.78, DZ, +1, "oatmeal" if idx % 2 == 0 else "lime")
    add_samara_dining_chair(cx_ch, dt_cy + 0.78, DZ, -1, "lime" if idx % 2 == 0 else "oatmeal")

# Iconic Framed 4-Panel Gold-Leaf Japanese Chrysanthemum Folding Screen on Dining NE Brick Wall (Daguerre 10.24-65!)
G_INT_PUB.add_artwork_panel(dt_cx - 1.35, Y_DINE_N - W_BRK - 0.05, Z_MAIN + 1.18, dt_cx + 1.35, Y_DINE_N - W_BRK - 0.02, Z_MAIN + 2.38, "jp_screen", "-Y")
# Taliesin red-wood tiered corner lamp in Dining Room NE-NW brick corner (strictly outside carpet -> 0 SAT!)
add_taliesin_lamp(X_CORE_W + W_BRK + 0.26, Y_DINE_N - W_BRK - 0.26, Z_MAIN, 5, 0.50, 0.30)


# =============================================================================
# 14. KITCHEN ("WORKSPACE") & UTILITY / MECHANICAL ROOM (EXACT HABS SHEET 3)
# =============================================================================
# Kitchen sits directly behind the brick fireplace (X: X_CORE_W+0.12 .. X_FIRE_W, Y: 1.48 .. Y_BACK)
KX0, KX1 = X_CORE_W + 0.12, X_FIRE_W - 0.02
KY0, KY1 = 1.48, Y_BACK - 0.08
# West counter run (refrigerator + wall oven + mahogany lower & upper cabinets)
G_INT_KIT.add_box(KX0, KY0, Z_MAIN, KX0 + 0.72, KY0 + 0.82, Z_MAIN + 1.82, "porcelain")  # Vintage 1950s fridge
G_INT_KIT.add_box(KX0 + 0.72, KY0 + 0.08, Z_MAIN + 1.05, KX0 + 0.75, KY0 + 0.13, Z_MAIN + 1.38, "stainless")
G_INT_KIT.add_box(KX0, KY0 + 0.86, Z_MAIN, KX0 + 0.64, KY1 - 0.10, Z_MAIN + 0.88, "mahogany")  # Lower cabinets
G_INT_KIT.add_box(KX0, KY0 + 0.86, Z_MAIN + 0.88, KX0 + 0.66, KY1 - 0.10, Z_MAIN + 0.92, "stone")  # Countertop
G_INT_KIT.add_box(KX0, KY0 + 0.90, Z_MAIN + 1.45, KX0 + 0.36, KY1 - 0.12, Z_LOW_SOFFIT - 0.02, "mahogany")  # Upper cabinets
# South counter run against Utility partition (starts cleanly at KX0+0.74 past fridge -> 0 SAT!)
G_INT_KIT.add_box(KX0 + 0.74, KY0, Z_MAIN, KX1 - 0.68, KY0 + 0.64, Z_MAIN + 0.88, "mahogany")
G_INT_KIT.add_box(KX0 + 0.74, KY0, Z_MAIN + 0.88, KX1 - 0.68, KY0 + 0.66, Z_MAIN + 0.92, "stone")
sink_cx = 0.5 * (KX0 + 0.74 + KX1 - 0.68)
G_INT_KIT.add_box(sink_cx - 0.36, KY0 + 0.10, Z_MAIN + 0.92, sink_cx + 0.36, KY0 + 0.54, Z_MAIN + 0.94, "stainless")
G_INT_KIT.add_cyl(sink_cx, KY0 + 0.08, Z_MAIN + 0.94, Z_MAIN + 1.18, 0.018, "stainless", 10)
# East counter run against Brick Fireplace back (with 4-burner electric range & stainless exhaust hood!)
G_INT_KIT.add_box(KX1 - 0.66, KY0, Z_MAIN, KX1, KY1 - 0.60, Z_MAIN + 0.88, "mahogany")
G_INT_KIT.add_box(KX1 - 0.68, KY0, Z_MAIN + 0.88, KX1, KY1 - 0.60, Z_MAIN + 0.92, "stone")
rcy = KY0 + 1.35
G_INT_KIT.add_box(KX1 - 0.64, rcy - 0.38, Z_MAIN + 0.92, KX1 - 0.06, rcy + 0.38, Z_MAIN + 0.945, "dark_iron")
for bx_b in [KX1 - 0.48, KX1 - 0.22]:
    for by_b in [rcy - 0.18, rcy + 0.18]:
        G_INT_KIT.add_cyl(bx_b, by_b, Z_MAIN + 0.945, Z_MAIN + 0.96, 0.085, "stainless", 12)
G_INT_KIT.add_box(KX1 - 0.54, rcy - 0.42, Z_MAIN + 1.68, KX1, rcy + 0.42, Z_MAIN + 1.98, "stainless")  # Range hood
# Folding mahogany accordion screen dividing Kitchen pass-through from Dining Room (HABS Data p.4!)
for fi in range(5):
    fx0 = KX0 + 0.72 + fi * 0.28
    G_INT_KIT.add_box(fx0, KY1 - 0.04, Z_MAIN + 0.02, fx0 + 0.22, KY1 + 0.04, Z_LOW_SOFFIT - 0.04, "mahogany")

# Utility / Mechanical Room (X: -1.95 .. -0.05, Y: -0.64 .. +1.24)
# Hydronic radiant floor boiler + copper manifold pipes (HABS Data p.7!)
G_INT_KIT.add_box(-0.78, 0.45, Z_MAIN, -0.10, 1.15, Z_MAIN + 1.55, "dark_iron")
for px_m in [-0.62, -0.44, -0.26]:
    G_INT_KIT.add_cyl(px_m, 0.42, Z_MAIN + 0.35, Z_LOW_SOFFIT - 0.04, 0.018, "copper", 8)
# Washer & Dryer units + utility sink
G_INT_KIT.add_box(-1.90, 0.42, Z_MAIN, -1.24, 1.14, Z_MAIN + 0.92, "porcelain")
G_INT_KIT.add_box(-1.90, -0.34, Z_MAIN, -1.24, 0.36, Z_MAIN + 0.92, "porcelain")


# =============================================================================
# 15. PRIVATE WING: MASTER BEDROOM, MASTER BATH, GUEST BEDROOM, STUDY, HALL BATH
# =============================================================================
# 15A. MASTER BEDROOM (X: X_MBATH_E+0.12 .. X_CORE_W-0.12, Y: Y_HALL_N+0.12 .. Y_BACK-W_BRK)
MZ = Z_MAIN + 0.016
mx_bed = 0.5 * (X_MBATH_E + X_CORE_W) + 0.25
# Built-in Philippine mahogany Queen Platform Bed against East Wall (clean 50cm walkway to vanity stool -> 0 SAT!)
G_INT_PRIV.add_box(X_CORE_W - 2.15, Y_HALL_N + 0.52, MZ, X_CORE_W - 0.24, Y_HALL_N + 2.12, MZ + 0.30, "mahogany")
G_INT_PRIV.add_box(X_CORE_W - 2.08, Y_HALL_N + 0.59, MZ + 0.30, X_CORE_W - 0.26, Y_HALL_N + 2.05, MZ + 0.54, "lime")  # Bedspread
G_INT_PRIV.add_box(X_CORE_W - 0.62, Y_HALL_N + 0.67, MZ + 0.54, X_CORE_W - 0.28, Y_HALL_N + 1.27, MZ + 0.68, "oatmeal")  # Pillow 1
G_INT_PRIV.add_box(X_CORE_W - 0.62, Y_HALL_N + 1.37, MZ + 0.54, X_CORE_W - 0.28, Y_HALL_N + 1.97, MZ + 0.68, "oatmeal")  # Pillow 2
G_INT_PRIV.add_box(X_CORE_W - 0.24, Y_HALL_N + 0.32, MZ, X_CORE_W - 0.10, Y_HALL_N + 2.38, MZ + 1.08, "mahogany")  # Headboard ledge
# Iconic Built-In Mahogany Dressing Table / Vanity (HABS Photo IN-247-17!) along Master NE Ribbon Window wall!
G_INT_PRIV.add_box(X_MBATH_E + 0.30, Y_BACK - W_BRK - 0.52, MZ + 0.68, X_CORE_W - 0.35, Y_BACK - W_BRK - 0.04, MZ + 0.76, "mahogany")
G_INT_PRIV.add_box(X_MBATH_E + 0.30, Y_BACK - W_BRK - 0.50, MZ, X_MBATH_E + 0.78, Y_BACK - W_BRK - 0.04, MZ + 0.68, "mahogany")
G_INT_PRIV.add_box(X_CORE_W - 0.83, Y_BACK - W_BRK - 0.50, MZ, X_CORE_W - 0.35, Y_BACK - W_BRK - 0.04, MZ + 0.68, "mahogany")
# Vanity mirror & cushioned Wright mahogany stool
G_INT_PRIV.add_box(mx_bed - 0.42, Y_BACK - W_BRK - 0.07, MZ + 0.76, mx_bed + 0.42, Y_BACK - W_BRK - 0.04, MZ + 1.04, "mirror")
G_INT_PRIV.add_box(mx_bed - 0.20, Y_BACK - W_BRK - 0.96, MZ, mx_bed + 0.20, Y_BACK - W_BRK - 0.56, MZ + 0.34, "mahogany")
G_INT_PRIV.add_box(mx_bed - 0.19, Y_BACK - W_BRK - 0.95, MZ + 0.34, mx_bed + 0.19, Y_BACK - W_BRK - 0.57, MZ + 0.44, "ochre")
# Bedside Wright table lamp
G_INT_PRIV.add_box(X_CORE_W - 0.56, Y_HALL_N + 0.42, MZ + 0.50, X_CORE_W - 0.30, Y_HALL_N + 0.68, MZ + 0.88, "lamp_glow")

# 15B. MASTER EN-SUITE BATHROOM (X: X_MSTR_W+0.10 .. X_MBATH_E-0.10, Y: Y_HALL_N+0.10 .. Y_BACK-W_BRK)
# Tiled walk-in shower at north end + glass door
G_INT_PRIV.add_box(X_MSTR_W + 0.10, Y_BACK - W_BRK - 1.05, Z_MAIN, X_MBATH_E - 0.10, Y_BACK - W_BRK - 0.04, Z_MAIN + 0.08, "tile")
G_INT_PRIV.add_box(X_MSTR_W + 0.10, Y_BACK - W_BRK - 1.07, Z_MAIN + 0.08, X_MBATH_E - 0.10, Y_BACK - W_BRK - 1.04, Z_MAIN + 1.92, "glass_frosted")
# Mahogany vanity w/ recessed porcelain sink, chrome faucet & wall mirror
G_INT_PRIV.add_box(X_MSTR_W + 0.10, Y_HALL_N + 0.90, Z_MAIN, X_MSTR_W + 0.62, Y_HALL_N + 1.85, Z_MAIN + 0.82, "mahogany")
G_INT_PRIV.add_box(X_MSTR_W + 0.14, Y_HALL_N + 1.12, Z_MAIN + 0.82, X_MSTR_W + 0.56, Y_HALL_N + 1.62, Z_MAIN + 0.86, "porcelain")
G_INT_PRIV.add_box(X_MSTR_W + 0.10, Y_HALL_N + 1.00, Z_MAIN + 1.02, X_MSTR_W + 0.13, Y_HALL_N + 1.75, Z_MAIN + 1.72, "mirror")
# Porcelain toilet (bowl cleanly forward of tank -> 0 SAT!)
G_INT_PRIV.add_box(X_MSTR_W + 0.12, Y_HALL_N + 0.25, Z_MAIN, X_MSTR_W + 0.34, Y_HALL_N + 0.68, Z_MAIN + 0.78, "porcelain")
G_INT_PRIV.add_cyl(X_MSTR_W + 0.54, Y_HALL_N + 0.46, Z_MAIN, Z_MAIN + 0.42, 0.18, "porcelain", 12)

# 15C. GUEST BEDROOM (X: X_GUEST_W+W_BRK .. X_MSTR_W-0.10, Y: Y_GUEST_S+W_BRK .. Y_GUEST_N-W_BRK)
# Built-in mahogany double bed against NNW brick wall
G_INT_PRIV.add_box(X_GUEST_W + W_BRK + 0.06, Y_GUEST_S + 0.65, MZ, X_GUEST_W + W_BRK + 2.05, Y_GUEST_S + 2.05, MZ + 0.30, "mahogany")
G_INT_PRIV.add_box(X_GUEST_W + W_BRK + 0.14, Y_GUEST_S + 0.72, MZ + 0.30, X_GUEST_W + W_BRK + 1.98, Y_GUEST_S + 1.98, MZ + 0.54, "ochre")
G_INT_PRIV.add_box(X_GUEST_W + W_BRK + 0.18, Y_GUEST_S + 0.82, MZ + 0.54, X_GUEST_W + W_BRK + 0.52, Y_GUEST_S + 1.32, MZ + 0.68, "oatmeal")
G_INT_PRIV.add_box(X_GUEST_W + W_BRK + 0.18, Y_GUEST_S + 1.40, MZ + 0.54, X_GUEST_W + W_BRK + 0.52, Y_GUEST_S + 1.90, MZ + 0.68, "oatmeal")
# Guest built-in mahogany desk & wardrobe closet
G_INT_PRIV.add_box(X_MSTR_W - 0.72, Y_GUEST_N - W_BRK - 1.40, MZ, X_MSTR_W - 0.12, Y_GUEST_N - W_BRK - 0.06, Z_LOW_SOFFIT - 0.04, "mahogany")
G_INT_PRIV.add_box(X_GUEST_W + W_BRK + 0.30, Y_GUEST_N - W_BRK - 0.56, MZ + 0.70, X_MSTR_W - 0.80, Y_GUEST_N - W_BRK - 0.04, MZ + 0.75, "mahogany")
G_INT_PRIV.add_box(X_GUEST_W + W_BRK + 0.30, Y_GUEST_N - W_BRK - 0.52, MZ, X_GUEST_W + W_BRK + 0.72, Y_GUEST_N - W_BRK - 0.04, MZ + 0.70, "mahogany")

# 15D. DR. CHRISTIAN'S STUDY / NURSERY (X: X_STUDY_W+0.20 .. X_BATH_W-0.10, Y: Y_FRONT+0.24 .. Y_GUEST_S-0.10)
# Built-in Philippine mahogany Professor's Desk & loaded Purdue pharmacy/chemistry bookshelves along East wall!
G_INT_PRIV.add_box(X_BATH_W - 0.82, Y_FRONT + 0.45, MZ + 0.72, X_BATH_W - 0.12, Y_GUEST_S - 0.55, MZ + 0.77, "mahogany")
G_INT_PRIV.add_box(X_BATH_W - 0.78, Y_FRONT + 0.48, MZ, X_BATH_W - 0.14, Y_FRONT + 0.98, MZ + 0.72, "mahogany")
G_INT_PRIV.add_box(X_BATH_W - 0.78, Y_GUEST_S - 1.05, MZ, X_BATH_W - 0.14, Y_GUEST_S - 0.58, MZ + 0.72, "mahogany")
# Wall-mounted bookshelves above desk with books + warm study desk lamp
for sh_z in [MZ + 1.24, MZ + 1.60]:
    G_INT_PRIV.add_box(X_BATH_W - 0.36, Y_FRONT + 0.50, sh_z, X_BATH_W - 0.10, Y_GUEST_S - 0.55, sh_z + 0.032, "mahogany")
    for k in range(10):
        by_b = Y_FRONT + 0.60 + k * 0.17
        G_INT_PRIV.add_box(X_BATH_W - 0.32, by_b, sh_z + 0.032, X_BATH_W - 0.13, by_b + 0.12, sh_z + 0.25, book_mats[k % len(book_mats)])
G_INT_PRIV.add_box(X_BATH_W - 0.62, Y_FRONT + 0.68, MZ + 0.77, X_BATH_W - 0.42, Y_FRONT + 0.88, MZ + 1.12, "lamp_glow")
# Study chair + reading armchair overlooking entry garden
G_INT_PRIV.add_box(X_BATH_W - 1.38, 0.5 * (Y_FRONT + Y_GUEST_S) - 0.24, MZ, X_BATH_W - 0.90, 0.5 * (Y_FRONT + Y_GUEST_S) + 0.24, MZ + 0.45, "mahogany")
G_INT_PRIV.add_box(X_BATH_W - 1.36, 0.5 * (Y_FRONT + Y_GUEST_S) - 0.22, MZ + 0.45, X_BATH_W - 0.92, 0.5 * (Y_FRONT + Y_GUEST_S) + 0.22, MZ + 0.54, "lime")
add_wright_lounge_chair(X_STUDY_W + 1.15, Y_GUEST_S - 0.85, MZ, "-Y", "orange")

# 15E. MAIN / HALL BATHROOM (X: X_BATH_W+0.10 .. X_CORE_W-0.10, Y: Y_FRONT+W_BRK .. Y_GUEST_S-0.10)
# Built-in porcelain alcove bathtub along East wall (X_CORE_W) with ceramic tile surround
G_INT_PRIV.add_box(X_CORE_W - 0.92, Y_FRONT + W_BRK + 0.04, Z_MAIN, X_CORE_W - 0.10, Y_FRONT + W_BRK + 1.65, Z_MAIN + 0.48, "porcelain")
G_INT_PRIV.add_box(X_CORE_W - 0.84, Y_FRONT + W_BRK + 0.14, Z_MAIN + 0.48, X_CORE_W - 0.18, Y_FRONT + W_BRK + 1.55, Z_MAIN + 0.50, "tile")
G_INT_PRIV.add_box(X_CORE_W - 0.14, Y_FRONT + W_BRK + 0.04, Z_MAIN + 0.48, X_CORE_W - 0.10, Y_FRONT + W_BRK + 1.65, Z_LOW_SOFFIT - 0.04, "tile")
# Mahogany vanity w/ recessed sink & mirror along West wall (X_BATH_W) + porcelain toilet
G_INT_PRIV.add_box(X_BATH_W + 0.10, Y_FRONT + W_BRK + 0.70, Z_MAIN, X_BATH_W + 0.64, Y_FRONT + W_BRK + 1.75, Z_MAIN + 0.82, "mahogany")
G_INT_PRIV.add_box(X_BATH_W + 0.16, Y_FRONT + W_BRK + 0.98, Z_MAIN + 0.82, X_BATH_W + 0.58, Y_FRONT + W_BRK + 1.48, Z_MAIN + 0.86, "porcelain")
G_INT_PRIV.add_box(X_BATH_W + 0.10, Y_FRONT + W_BRK + 0.82, Z_MAIN + 1.02, X_BATH_W + 0.13, Y_FRONT + W_BRK + 1.65, Z_MAIN + 1.72, "mirror")
G_INT_PRIV.add_box(X_BATH_W + 0.12, Y_FRONT + W_BRK + 0.10, Z_MAIN, X_BATH_W + 0.34, Y_FRONT + W_BRK + 0.54, Z_MAIN + 0.78, "porcelain")
G_INT_PRIV.add_cyl(X_BATH_W + 0.54, Y_FRONT + W_BRK + 0.32, Z_MAIN, Z_MAIN + 0.42, 0.18, "porcelain", 12)


# =============================================================================
# 16. NATIVE CYCLES INTERIOR & SOFFIT LIGHTING (visible_camera/glossy/trans=False)
# =============================================================================
def add_light(name, lx, ly, z, energy, color=(1.0, 0.88, 0.72), ltype="AREA", size=0.9):
    ld = bpy.data.lights.new(name=name, type=ltype)
    ld.energy = energy
    ld.color = color
    if ltype == "AREA":
        ld.shape = "SQUARE"
        ld.size = size
    else:
        ld.shadow_soft_size = 0.20
    lo = bpy.data.objects.new(name, ld)
    lo.location = to_world(lx, ly, z)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo["building_id"] = ID
    asset_col.objects.link(lo)
    return lo


# Warm Wrightian architectural lighting in every room & soffit
add_light("Samara_Light_Living_Center", X_LIV_W + 4.4, Y_SOFA_N + 2.2, Z_UPPER_CEIL - 0.18, 280.0, (1.0, 0.90, 0.74), "AREA", 1.8)
add_light("Samara_Light_Living_Banquette", X_LIV_W + 4.8, Y_LIV_SW + 1.1, Z_UPPER_CEIL - 0.18, 220.0, (1.0, 0.86, 0.68), "AREA", 1.4)
add_light("Samara_Light_Fireplace_Glow", X_FIRE_BACK + 0.55, 0.5 * (Y_SOFA_N + Y_FIRE_N), Z_LIVING + 0.55, 110.0, (1.0, 0.48, 0.14), "POINT")
add_light("Samara_Light_Dining_Table", dt_cx, dt_cy, Z_UPPER_CEIL - 0.18, 260.0, (1.0, 0.89, 0.72), "AREA", 1.6)
add_light("Samara_Light_Foyer", 0.5 * (X_CORE_W + X_ENTRY_E), 0.5 * (Y_FRONT + Y_SOFA_N), Z_LOW_SOFFIT - 0.14, 110.0, (1.0, 0.88, 0.72), "AREA", 1.0)
add_light("Samara_Light_Kitchen", 0.5 * (KX0 + KX1), 0.5 * (KY0 + KY1), Z_LOW_SOFFIT - 0.14, 140.0, (1.0, 0.93, 0.82), "AREA", 1.1)
add_light("Samara_Light_Utility", -1.0, 0.30, Z_LOW_SOFFIT - 0.14, 75.0, (1.0, 0.92, 0.82), "AREA", 0.7)
add_light("Samara_Light_Hallway_W", X_MSTR_W + 1.5, 0.5 * (Y_GUEST_S + Y_HALL_N), Z_LOW_SOFFIT - 0.12, 65.0, (1.0, 0.86, 0.66), "AREA", 0.7)
add_light("Samara_Light_Hallway_E", X_CORE_W - 1.5, 0.5 * (Y_GUEST_S + Y_HALL_N), Z_LOW_SOFFIT - 0.12, 65.0, (1.0, 0.86, 0.66), "AREA", 0.7)
add_light("Samara_Light_Master_Bed", 0.5 * (X_MBATH_E + X_CORE_W), 0.5 * (Y_HALL_N + Y_BACK), Z_LOW_SOFFIT - 0.14, 130.0, (1.0, 0.88, 0.72), "AREA", 1.2)
add_light("Samara_Light_Master_Bath", 0.5 * (X_MSTR_W + X_MBATH_E), 0.5 * (Y_HALL_N + Y_BACK), Z_LOW_SOFFIT - 0.14, 80.0, (1.0, 0.93, 0.84), "AREA", 0.7)
add_light("Samara_Light_Guest_Bed", 0.5 * (X_GUEST_W + X_MSTR_W), 0.5 * (Y_GUEST_S + Y_GUEST_N), Z_LOW_SOFFIT - 0.14, 125.0, (1.0, 0.88, 0.72), "AREA", 1.2)
add_light("Samara_Light_Study", 0.5 * (X_STUDY_W + X_BATH_W), 0.5 * (Y_FRONT + Y_GUEST_S), Z_LOW_SOFFIT - 0.14, 130.0, (1.0, 0.90, 0.76), "AREA", 1.1)
add_light("Samara_Light_Hall_Bath", 0.5 * (X_BATH_W + X_CORE_W), 0.5 * (Y_FRONT + Y_GUEST_S), Z_LOW_SOFFIT - 0.14, 85.0, (1.0, 0.93, 0.84), "AREA", 0.7)
add_light("Samara_Light_Entry_Soffit", X_CORE_W + 1.6, Y_LOW_SW + 0.35, Z_LOW_SOFFIT - 0.10, 60.0, (1.0, 0.85, 0.64), "AREA", 0.8)
add_light("Samara_Light_Carport_Soffit", X_CORE_W - 2.6, Y_CAR_S + 4.2, Z_LOW_SOFFIT - 0.10, 70.0, (1.0, 0.86, 0.66), "AREA", 1.2)


# =============================================================================
# 17. FINALIZE MESHES, VERIFY PACKED IMAGES, & SAVE CLEAN PORTABLE .BLEND
# =============================================================================
for mg in [G_SLABS, G_BRICK, G_GLAZE, G_ROOFS, G_COPPER, G_CLERE, G_EXTACC, G_INT_ARCH, G_INT_PUB, G_INT_KIT, G_INT_PRIV]:
    mg.finalize()

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

total_v = sum(len(o.data.vertices) for o in asset_col.objects if o.type == "MESH")
total_f = sum(len(o.data.polygons) for o in asset_col.objects if o.type == "MESH")
packed_imgs = [i.name for i in bpy.data.images if i.packed_file is not None]
print(f"SAMARA_R01_BUILD_OK | objects={len(asset_col.objects)} | verts={total_v} | faces={total_f} | packed_images={len(packed_imgs)}")
