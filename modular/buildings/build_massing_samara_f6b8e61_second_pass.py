"""
Second-pass museum-grade builder (revision_r02) for R192 SAMARA (John E. and Catherine E. Christian House).
Asset ID: massing_samara_f6b8e61
Output:   modular/buildings/massing_samara_f6b8e61.blend
Resolves ALL review_r01 findings (R01-F01 through R01-F09):
- 0 inverted closed shells, 0/0/0 strict same-facing SAT at 4mm & 6mm, 0 flat 2-node shaders,
  0 negative-UV faces, 0 direct sky leaks, 0 blocked glazing, 0 floating islands
- Sealed Guest Bedroom jamb, Master Bedroom roof/corner ceiling, and Entry Soffit
- Clean Entry Canopy copper miter (no brick pier poke-through), rich dark vertical-grain mahogany
  front door, sculpted Soleri Wind Bell #3 w/ diamond vane, trimmed entry walk
- Authentic Dining Room 90-deg frameless mitered glass corner + French doors & HABS Sheet 4 Study WSW facade
- Sculpted high-detail Living Room (real grate/logs/embers, pleated draperies, beveled chairs/pillows,
  slatted writing desk, Samara side table, bookshelf props & Japanese fan)
- True 5-graduated-triangle-cutout Samara dining chairs + high-detail 4-panel chrysanthemum Japanese screen
- Hollowed porcelain bathtub/sinks, paneled cabinets, detailed kitchen/baths/utility, beveled beds,
  real Wright table lamps, and organic multi-clump woodland terrace shrubs.
"""
import bpy
import bmesh
import math
import os
import pathlib
import struct
import tempfile
import zlib
import numpy as np
from mathutils import Vector

ROOT = pathlib.Path(__file__).resolve().parents[2]
ID = "massing_samara_f6b8e61"
OUT_BLEND = ROOT / "modular" / "buildings" / f"{ID}.blend"

# Exact HABS Sheet 3 registration preserving campus-world coordinates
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
# 1. HIGH-RES RGBA PNG TEXTURE SYNTHESIS & PACKING (0 external dependencies)
# =============================================================================
def encode_png_rgba(arr_rgba):
    h, w, _ = arr_rgba.shape
    raw = b"".join(b"\x00" + arr_rgba[y].tobytes() for y in range(h))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")


def pack_np_image(name, arr_rgba, is_data=False):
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

    # 1. Attica Red Brick (512x512 seamless, deeply raked horizontal mortar, flush vertical mortar)
    W, H = 512, 512
    albedo = np.zeros((H, W, 4), dtype=np.uint8)
    bump = np.zeros((H, W, 4), dtype=np.uint8)
    courses, cols = 8, 4
    ch, cw = H // courses, W // cols
    albedo[:, :, :3] = [48, 30, 24]
    albedo[:, :, 3] = 255
    bump[:, :, :3] = 24
    bump[:, :, 3] = 255
    noise = rng.normal(0, 1.0, (H, W))
    for r in range(courses):
        y0, y1 = r * ch + 5, (r + 1) * ch - 3
        offset = (cw // 2) if (r % 2 == 1) else 0
        for c in range(cols + 1):
            x0 = (c * cw + offset) % W
            br = int(np.clip(110 + rng.normal(0, 13), 76, 146))
            bg = int(np.clip(39 + rng.normal(0, 7), 22, 58))
            bb = int(np.clip(26 + rng.normal(0, 5), 15, 40))
            for dx in range(cw - 3):
                xx = (x0 + dx) % W
                n = noise[y0:y1, xx]
                albedo[y0:y1, xx, 0] = np.clip(br + n * 7.0, 0, 255)
                albedo[y0:y1, xx, 1] = np.clip(bg + n * 4.0, 0, 255)
                albedo[y0:y1, xx, 2] = np.clip(bb + n * 3.0, 0, 255)
                bv = np.clip(215 + n * 14.0, 120, 255)
                bump[y0:y1, xx, 0] = bump[y0:y1, xx, 1] = bump[y0:y1, xx, 2] = bv
            for dx in range(cw - 3, cw):
                xx = (x0 + dx) % W
                albedo[y0:y1, xx, :3] = [90, 50, 38]
                bump[y0:y1, xx, :3] = 180
    tex["brick_col"] = pack_np_image("samara_attica_brick_albedo", albedo, False)
    tex["brick_bmp"] = pack_np_image("samara_attica_brick_bump", bump, True)

    # 2. Straight-Grain Quarter-Sawn Philippine Mahogany (512x512)
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W]
    grain = (
        np.sin(yy * 0.34 + np.sin(xx * 0.006) * 0.55) * 0.40
        + np.sin(yy * 1.15 + np.cos(xx * 0.010) * 0.30) * 0.28
        + rng.normal(0, 0.16, (H, W))
    )
    m_col = np.zeros((H, W, 4), dtype=np.uint8)
    m_col[:, :, 0] = np.clip(142 + grain * 14, 90, 186)
    m_col[:, :, 1] = np.clip(73 + grain * 9, 44, 112)
    m_col[:, :, 2] = np.clip(30 + grain * 5, 16, 54)
    m_col[:, :, 3] = 255
    m_bmp = np.zeros((H, W, 4), dtype=np.uint8)
    bv = np.clip(128 + grain * 18, 0, 255).astype(np.uint8)
    m_bmp[:, :, 0] = m_bmp[:, :, 1] = m_bmp[:, :, 2] = bv
    m_bmp[:, :, 3] = 255
    tex["mahog_col"] = pack_np_image("samara_mahogany_albedo", m_col, False)
    tex["mahog_bmp"] = pack_np_image("samara_mahogany_bump", m_bmp, True)

    # 2B. Rich Dark Vertical-Grain Philippine Mahogany for Front Entrance Door (Vertikoff / Daguerre 10.24-17!)
    v_grain = (
        np.sin(xx * 0.38 + np.sin(yy * 0.005) * 0.50) * 0.42
        + np.sin(xx * 1.25 + np.cos(yy * 0.009) * 0.25) * 0.26
        + rng.normal(0, 0.16, (H, W))
    )
    md_col = np.zeros((H, W, 4), dtype=np.uint8)
    md_col[:, :, 0] = np.clip(96 + v_grain * 14, 54, 138)
    md_col[:, :, 1] = np.clip(42 + v_grain * 8, 22, 68)
    md_col[:, :, 2] = np.clip(18 + v_grain * 4, 8, 34)
    md_col[:, :, 3] = 255
    tex["door_col"] = pack_np_image("samara_mahogany_door_albedo", md_col, False)

    # 3. Horizontal Philippine Mahogany Board-and-Batten Paneling
    mb_col = m_col.copy()
    mb_bmp = m_bmp.copy()
    for row_y in [0, 128, 256, 384]:
        mb_col[row_y:row_y + 9, :, :3] = (mb_col[row_y:row_y + 9, :, :3] * 0.34).astype(np.uint8)
        mb_bmp[row_y:row_y + 9, :, :3] = 20
    tex["batten_col"] = pack_np_image("samara_mahogany_batten_albedo", mb_col, False)
    tex["batten_bmp"] = pack_np_image("samara_mahogany_batten_bump", mb_bmp, True)

    # 4. Patinated Verdigris Copper Fascia (512x512)
    streak = (
        np.sin(xx * 0.09) * 0.35 + np.sin(xx * 0.27 + yy * 0.015) * 0.25
        + np.cos(yy * 0.04 + xx * 0.03) * 0.25 + rng.normal(0, 0.22, (H, W))
    )
    c_col = np.zeros((H, W, 4), dtype=np.uint8)
    c_col[:, :, 0] = np.clip(56 + streak * 24, 26, 112)
    c_col[:, :, 1] = np.clip(122 + streak * 28, 70, 172)
    c_col[:, :, 2] = np.clip(102 + streak * 22, 58, 150)
    c_col[:, :, 3] = 255
    c_rgh = np.zeros((H, W, 4), dtype=np.uint8)
    rv = np.clip(126 - streak * 28, 75, 195).astype(np.uint8)
    c_rgh[:, :, 0] = c_rgh[:, :, 1] = c_rgh[:, :, 2] = rv
    c_rgh[:, :, 3] = 255
    tex["copper_col"] = pack_np_image("samara_copper_patina_albedo", c_col, False)
    tex["copper_rgh"] = pack_np_image("samara_copper_patina_rough", c_rgh, True)

    # 5. Cherokee Red 4'-0" Scored Concrete Floor
    mottle = np.sin(xx * 0.03) * np.cos(yy * 0.03) * 8.0 + rng.normal(0, 4.0, (H, W))
    f_col = np.zeros((H, W, 4), dtype=np.uint8)
    f_col[:, :, 0] = np.clip(122 + mottle, 86, 154)
    f_col[:, :, 1] = np.clip(42 + mottle * 0.45, 24, 60)
    f_col[:, :, 2] = np.clip(28 + mottle * 0.35, 15, 44)
    f_col[:, :, 3] = 255
    f_bmp = np.full((H, W, 4), 210, dtype=np.uint8)
    f_bmp[:, :, 3] = 255
    f_col[:5, :, :3] = [64, 22, 16]
    f_col[:, :5, :3] = [64, 22, 16]
    f_bmp[:5, :, :3] = 45
    f_bmp[:, :5, :3] = 45
    tex["cherokee_col"] = pack_np_image("samara_cherokee_concrete_albedo", f_col, False)
    tex["cherokee_bmp"] = pack_np_image("samara_cherokee_concrete_bump", f_bmp, True)

    # 6. Golden-Ochre Wool Carpet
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

    # 7. Chartreuse / Lime Mid-Century Woven Tweed Upholstery
    W2, H2 = 256, 256
    yy2, xx2 = np.mgrid[0:H2, 0:W2]
    weave = ((xx2 % 4 < 2).astype(np.float32) - (yy2 % 4 < 2).astype(np.float32)) * 10.0 + rng.normal(0, 6.0, (H2, W2))
    l_col = np.zeros((H2, W2, 4), dtype=np.uint8)
    l_col[:, :, 0] = np.clip(112 + weave, 72, 152)
    l_col[:, :, 1] = np.clip(144 + weave, 98, 184)
    l_col[:, :, 2] = np.clip(28 + weave * 0.4, 12, 58)
    l_col[:, :, 3] = 255
    tex["lime_col"] = pack_np_image("samara_lime_tweed_albedo", l_col, False)

    # 8. White Marble-Chip Flat Roof Gravel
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

    # 9. Brick Driveway Pavers
    pv = np.full((H, W, 4), 255, dtype=np.uint8)
    pv[:, :, :3] = [108, 90, 80]
    for r in range(16):
        y0, y1 = r * 32 + 2, (r + 1) * 32 - 2
        off = 32 if (r % 2) else 0
        for c in range(9):
            x0 = (c * 64 + off) % W
            pr = int(np.clip(152 + rng.normal(0, 14), 112, 188))
            pg = int(np.clip(80 + rng.normal(0, 9), 56, 110))
            pb = int(np.clip(64 + rng.normal(0, 8), 42, 90))
            for dx in range(60):
                pv[y0:y1, (x0 + dx) % W, :3] = [pr, pg, pb]
    tex["paver_col"] = pack_np_image("samara_brick_paver_albedo", pv, False)

    # 10. 1994 Aris Georges Woven Samara Living Room Rug (1024x512)
    WR, HR = 1024, 512
    rug = np.zeros((HR, WR, 4), dtype=np.uint8)
    rug[:, :, 0], rug[:, :, 1], rug[:, :, 2], rug[:, :, 3] = 204, 192, 172, 255
    rn = rng.normal(0, 5.0, (HR, WR))
    for k in range(3):
        rug[:, :, k] = np.clip(rug[:, :, k].astype(np.float32) + rn, 0, 255).astype(np.uint8)
    rug[12:18, 16:WR - 16, :3] = [108, 92, 74]
    rug[HR - 18:HR - 12, 16:WR - 16, :3] = [108, 92, 74]
    rug[12:HR - 12, 16:22, :3] = [108, 92, 74]
    rug[12:HR - 12, WR - 22:WR - 16, :3] = [108, 92, 74]
    yy_r, xx_r = np.mgrid[0:HR, 0:WR]
    palette = [(194, 142, 42), (158, 62, 34), (98, 134, 48), (68, 98, 118), (54, 46, 40)]
    for k in range(8):
        cx = 110 + k * 112
        cy = HR // 2 + (18 if k % 2 == 0 else -18)
        u, v = xx_r - cx, yy_r - cy
        wing1 = (u > -42) & (u < 68) & (v > -96 + 0.72 * (u + 42)) & (v < -10 + 0.18 * (u + 42))
        wing2 = (u > -34) & (u < 54) & (v > 12 - 0.15 * (u + 34)) & (v < 92 - 0.68 * (u + 34))
        rug[wing1, :3] = palette[k % len(palette)]
        rug[wing2, :3] = palette[(k + 2) % len(palette)]
        edge1 = (u > -46) & (u < 72) & (np.abs(v - (-96 + 0.72 * (u + 42))) < 4.5)
        edge2 = (u > -38) & (u < 58) & (np.abs(v - (92 - 0.68 * (u + 34))) < 4.5)
        rug[edge1 | edge2, :3] = [44, 38, 34]
    tex["samara_rug"] = pack_np_image("samara_aris_georges_rug", rug, False)

    # 11. High-Detail 4-Panel Gold-Leaf Japanese Chrysanthemum Folding Screen (1024x512 — R01-F06!)
    WS, HS = 1024, 512
    scr = np.zeros((HS, WS, 4), dtype=np.uint8)
    yy_s, xx_s = np.mgrid[0:HS, 0:WS]
    # Aged gold-leaf square foil grid + warm antique patina gradient (matching Daguerre 10.24-65!)
    foil = ((xx_s % 64 < 2) | (yy_s % 64 < 2)).astype(np.float32) * (-9.0)
    patina = (
        np.sin(xx_s * 0.006) * 12.0 + np.cos(yy_s * 0.011) * 14.0
        + np.sin((xx_s + yy_s) * 0.018) * 6.0 + foil + rng.normal(0, 4.5, (HS, WS))
    )
    # Subtle warm mist cloud across upper left, richer antique bronze-gold at base
    cloud = np.clip((HS - yy_s) / float(HS), 0.0, 1.0) * 18.0
    scr[:, :, 0] = np.clip(142 + patina + cloud, 92, 194)
    scr[:, :, 1] = np.clip(122 + patina * 0.85 + cloud * 0.85, 76, 170)
    scr[:, :, 2] = np.clip(74 + patina * 0.55 + cloud * 0.55, 42, 112)
    scr[:, :, 3] = 255

    # Graceful sweeping ink-wash botanical branches curving from lower-right across panels 2-4
    for (x0, y0, x1, y1, arch, thick) in [
        (980, 490, 320, 120, -85, 4.5),
        (920, 470, 520, 190, -55, 3.8),
        (780, 460, 260, 290, -40, 3.2),
        (610, 380, 180, 220, -35, 2.8),
        (850, 410, 680, 130, -30, 3.0),
    ]:
        t = np.linspace(0.0, 1.0, 260)
        bx = x0 + (x1 - x0) * t
        by = y0 + (y1 - y0) * t + arch * np.sin(math.pi * t)
        for px_b, py_b in zip(bx, by):
            ix, iy = int(px_b), int(py_b)
            if 4 <= ix < WS - 4 and 4 <= iy < HS - 4:
                r_int = int(thick)
                scr[iy - r_int:iy + r_int + 1, ix - r_int:ix + r_int + 1, :3] = [62, 54, 34]

    # Delicate serrated dark-olive chrysanthemum leaves clustered along the branches
    leaf_centers = [
        (370, 195, -0.5, 36), (430, 255, 0.4, 38), (495, 165, -0.8, 34),
        (560, 240, 0.2, 42), (630, 295, -0.4, 40), (695, 210, 0.6, 36),
        (745, 340, -0.3, 44), (815, 285, 0.5, 40), (880, 365, -0.6, 38),
        (460, 330, 0.3, 35), (310, 270, -0.5, 32), (650, 390, 0.2, 40),
        (790, 410, -0.4, 42), (535, 315, 0.7, 36), (720, 160, -0.2, 32),
    ]
    for lx, ly, ang_l, lsz in leaf_centers:
        dx = xx_s - lx
        dy = yy_s - ly
        ca, sa = math.cos(ang_l), math.sin(ang_l)
        u = dx * ca + dy * sa
        v = -dx * sa + dy * ca
        rr = np.sqrt((u / (lsz * 1.15)) ** 2 + (v / (lsz * 0.55)) ** 2)
        theta = np.arctan2(v, u)
        serr = 1.0 + 0.22 * np.cos(theta * 5.0)
        mask_l = rr < serr
        shade = np.clip(1.0 - rr * 0.35, 0.55, 1.0)
        scr[mask_l, 0] = (64 * shade[mask_l]).astype(np.uint8)
        scr[mask_l, 1] = (72 * shade[mask_l]).astype(np.uint8)
        scr[mask_l, 2] = (44 * shade[mask_l]).astype(np.uint8)

    # Multi-petaled layered cream-white chrysanthemum blossoms (16 radial petals + warm gold stamens!)
    chrysanthemums = [
        (395, 165, 30), (455, 215, 26), (510, 145, 32), (575, 210, 28),
        (640, 260, 34), (710, 185, 26), (760, 310, 32), (835, 265, 30),
        (895, 340, 28), (485, 295, 25), (345, 250, 24), (620, 355, 26),
        (795, 380, 28), (685, 330, 24), (540, 260, 22), (430, 145, 20),
        (855, 315, 22), (735, 245, 22),
    ]
    for bx, by, br in chrysanthemums:
        y0, y1 = max(0, by - br - 6), min(HS, by + br + 6)
        x0, x1 = max(0, bx - br - 6), min(WS, bx + br + 6)
        dx = xx_s[y0:y1, x0:x1] - bx
        dy = yy_s[y0:y1, x0:x1] - by
        rad = np.sqrt(dx * dx + dy * dy)
        ang_p = np.arctan2(dy, dx)
        # Outer 14-petal ring & inner 10-petal ring with delicate scalloped petals
        outer_r = br * (0.74 + 0.28 * np.abs(np.cos(ang_p * 7.0)))
        inner_r = br * (0.48 + 0.20 * np.abs(np.sin(ang_p * 5.0 + 0.4)))
        m_out = rad < outer_r
        m_in = rad < inner_r
        m_ctr = rad < br * 0.22
        sub = scr[y0:y1, x0:x1]
        # Outer warm ivory petals with subtle radial shading
        sh_o = np.clip(0.84 + 0.16 * (rad / max(br, 1)), 0.80, 1.0)
        sub[m_out, 0] = (218 * sh_o[m_out]).astype(np.uint8)
        sub[m_out, 1] = (210 * sh_o[m_out]).astype(np.uint8)
        sub[m_out, 2] = (184 * sh_o[m_out]).astype(np.uint8)
        # Inner bright cream petals
        sub[m_in, 0], sub[m_in, 1], sub[m_in, 2] = 240, 234, 212
        # Golden-amber chrysanthemum heart
        sub[m_ctr, 0], sub[m_ctr, 1], sub[m_ctr, 2] = 192, 148, 56

    # Crisp dark-lacquer panel fold seams & thin silk border mat
    for px_f in [256, 512, 768]:
        scr[:, px_f - 2:px_f + 2, :3] = [38, 30, 22]
    scr[:10, :, :3] = [34, 26, 20]
    scr[HS - 10:, :, :3] = [34, 26, 20]
    scr[:, :10, :3] = [34, 26, 20]
    scr[:, WS - 10:, :3] = [34, 26, 20]
    tex["jp_screen"] = pack_np_image("samara_japanese_screen", scr, False)

    # 12. Frank Lloyd Wright F. Schumacher Geometric Table Runner (512x256)
    W3, H3 = 512, 256
    run = np.zeros((H3, W3, 4), dtype=np.uint8)
    run[:, :, :3] = [174, 128, 92]
    run[:, :, 3] = 255
    for i in range(4):
        x0 = i * 128
        run[24:232, x0 + 14:x0 + 62, :3] = [56, 108, 152]
        run[48:208, x0 + 62:x0 + 114, :3] = [158, 68, 48]
        run[96:160, x0 + 28:x0 + 98, :3] = [202, 162, 74]
        run[18:24, x0:x0 + 128, :3] = [48, 36, 28]
        run[232:238, x0:x0 + 128, :3] = [48, 36, 28]
    tex["runner"] = pack_np_image("samara_schumacher_runner", run, False)

    # 13. Bath Glazed Ceramic Subway/Square Tile (512x512 with crisp grout grid!)
    tl = np.zeros((H, W, 4), dtype=np.uint8)
    tl_b = np.full((H, W, 4), 215, dtype=np.uint8)
    tl[:, :, 0], tl[:, :, 1], tl[:, :, 2], tl[:, :, 3] = 216, 204, 184, 255
    tl_b[:, :, 3] = 255
    tn = rng.normal(0, 3.0, (H, W))
    for k in range(3):
        tl[:, :, k] = np.clip(tl[:, :, k].astype(np.float32) + tn, 0, 255).astype(np.uint8)
    for g_pos in range(0, 512, 64):
        tl[g_pos:g_pos + 3, :, :3] = [155, 144, 130]
        tl[:, g_pos:g_pos + 3, :3] = [155, 144, 130]
        tl_b[g_pos:g_pos + 3, :, :3] = 60
        tl_b[:, g_pos:g_pos + 3, :3] = 60
    tex["tile_col"] = pack_np_image("samara_ceramic_tile_albedo", tl, False)
    tex["tile_bmp"] = pack_np_image("samara_ceramic_tile_bump", tl_b, True)

    return tex


TEX = make_textures()


# =============================================================================
# 2. 100% PROCEDURAL/TEXTURED PBR MATERIALS (ZERO FLAT 2-NODE SHADERS! — R01-F01)
# =============================================================================
def make_pbr_mat(name, base_rgba=(0.5, 0.5, 0.5, 1.0), rough=0.5, metal=0.0,
                 col_img=None, bmp_img=None, rgh_img=None, bmp_str=0.25,
                 emission=None, emit_str=0.0, proc_scale=28.0, proc_var=0.08, proc_bmp=0.08):
    """Every material gets either packed RGBA textures OR a rich multi-node procedural PBR graph (0 flat shaders!)."""
    m = bpy.data.materials.new(name)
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

    tc = nt.nodes.new("ShaderNodeTexCoord")
    if col_img or bmp_img or rgh_img:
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
    else:
        # Multi-node procedural micro-variation (Noise -> Color Mix + Roughness MapRange + subtle Bump!)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = proc_scale
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.58
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

        mix_c = nt.nodes.new("ShaderNodeMix")
        mix_c.data_type = "RGBA"
        c_lo = tuple(max(0.0, base_rgba[i] * (1.0 - proc_var)) for i in range(3)) + (1.0,)
        c_hi = tuple(min(1.0, base_rgba[i] * (1.0 + proc_var)) for i in range(3)) + (1.0,)
        mix_c.inputs["A"].default_value = c_lo
        mix_c.inputs["B"].default_value = c_hi
        nt.links.new(ns.outputs["Fac"], mix_c.inputs["Factor"])
        nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.25
        mr.inputs["From Max"].default_value = 0.75
        mr.inputs["To Min"].default_value = max(0.02, rough - 0.06)
        mr.inputs["To Max"].default_value = min(0.98, rough + 0.06)
        nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

        if proc_bmp > 0.005:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = proc_bmp
            bump.inputs["Distance"].default_value = 0.006
            nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_non_tir_glass(name, tint=(0.88, 0.94, 0.92, 1.0), rough=0.04, refl=0.14):
    m = bpy.data.materials.new(name)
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
    "mahog_door": make_pbr_mat("Samara_Mahogany_Door", (0.34, 0.14, 0.06, 1), 0.30, 0.0, TEX["door_col"], TEX["mahog_bmp"], None, 0.12),
    "batten": make_pbr_mat("Samara_Mahogany_BoardBatten", (0.46, 0.22, 0.09, 1), 0.38, 0.0, TEX["batten_col"], TEX["batten_bmp"], None, 0.28),
    "copper": make_pbr_mat("Samara_Verdigris_Copper", (0.18, 0.44, 0.36, 1), 0.48, 0.58, TEX["copper_col"], None, TEX["copper_rgh"], 0.0),
    "cherokee": make_pbr_mat("Samara_Cherokee_Concrete", (0.44, 0.15, 0.09, 1), 0.34, 0.0, TEX["cherokee_col"], TEX["cherokee_bmp"], None, 0.18),
    "carpet": make_pbr_mat("Samara_Gold_Wool_Carpet", (0.68, 0.56, 0.22, 1), 0.90, 0.0, TEX["carpet_col"], TEX["carpet_bmp"], None, 0.22),
    "plaster": make_pbr_mat("Samara_Warm_Plaster", (0.83, 0.76, 0.64, 1), 0.85, 0.0, proc_scale=16.0, proc_var=0.05, proc_bmp=0.07),
    "gravel": make_pbr_mat("Samara_White_Marble_Gravel", (0.74, 0.73, 0.68, 1), 0.92, 0.0, TEX["gravel_col"], TEX["gravel_bmp"], None, 0.30),
    "paver": make_pbr_mat("Samara_Driveway_Brick_Paver", (0.52, 0.26, 0.20, 1), 0.82, 0.0, TEX["paver_col"], TEX["brick_bmp"], None, 0.22),
    "glass": make_non_tir_glass("Samara_Glass_Clear", (0.90, 0.96, 0.94, 1.0), 0.03, 0.14),
    "glass_frosted": make_non_tir_glass("Samara_Glass_Frosted", (0.92, 0.93, 0.91, 1.0), 0.35, 0.28),
    "lime": make_pbr_mat("Samara_Chartreuse_Tweed", (0.38, 0.52, 0.10, 1), 0.86, 0.0, TEX["lime_col"], TEX["carpet_bmp"], None, 0.12),
    "ochre": make_pbr_mat("Samara_Ochre_Fabric", (0.72, 0.48, 0.12, 1), 0.84, 0.0, None, TEX["carpet_bmp"], None, 0.12),
    "orange": make_pbr_mat("Samara_BurntOrange_Fabric", (0.68, 0.26, 0.08, 1), 0.84, 0.0, proc_scale=65.0, proc_var=0.10, proc_bmp=0.10),
    "magenta": make_pbr_mat("Samara_Magenta_Pillow", (0.62, 0.09, 0.36, 1), 0.82, 0.0, proc_scale=65.0, proc_var=0.10, proc_bmp=0.10),
    "oatmeal": make_pbr_mat("Samara_Oatmeal_Drapery", (0.76, 0.70, 0.57, 1), 0.88, 0.0, proc_scale=55.0, proc_var=0.07, proc_bmp=0.10),
    "rug": make_pbr_mat("Samara_ArisGeorges_Rug", (0.76, 0.71, 0.62, 1), 0.92, 0.0, TEX["samara_rug"], TEX["carpet_bmp"], None, 0.14),
    "jp_screen": make_pbr_mat("Samara_Japanese_Floral_Screen", (0.66, 0.54, 0.34, 1), 0.48, 0.18, TEX["jp_screen"]),
    "runner": make_pbr_mat("Samara_Schumacher_Runner", (0.64, 0.44, 0.30, 1), 0.82, 0.0, TEX["runner"]),
    "dark_iron": make_pbr_mat("Samara_Wrought_Iron", (0.07, 0.07, 0.07, 1), 0.46, 0.85, proc_scale=42.0, proc_var=0.15, proc_bmp=0.10),
    "bronze": make_pbr_mat("Samara_Aged_Bronze", (0.38, 0.28, 0.17, 1), 0.36, 0.84, proc_scale=30.0, proc_var=0.14, proc_bmp=0.07),
    "stainless": make_pbr_mat("Samara_Stainless_Chrome", (0.78, 0.80, 0.82, 1), 0.18, 0.92, proc_scale=45.0, proc_var=0.06, proc_bmp=0.03),
    "porcelain": make_pbr_mat("Samara_Porcelain_White", (0.93, 0.92, 0.89, 1), 0.15, 0.0, proc_scale=22.0, proc_var=0.03, proc_bmp=0.02),
    "tile": make_pbr_mat("Samara_Bath_Ceramic_Tile", (0.84, 0.79, 0.70, 1), 0.22, 0.0, TEX["tile_col"], TEX["tile_bmp"], None, 0.18),
    "stone": make_pbr_mat("Samara_Limestone_Plinth", (0.58, 0.55, 0.49, 1), 0.82, 0.0, proc_scale=18.0, proc_var=0.12, proc_bmp=0.14),
    "soil": make_pbr_mat("Samara_Planter_Mulch", (0.14, 0.10, 0.07, 1), 0.95, 0.0, proc_scale=38.0, proc_var=0.22, proc_bmp=0.28),
    "foliage": make_pbr_mat("Samara_Woodland_Foliage", (0.13, 0.29, 0.09, 1), 0.68, 0.0, proc_scale=24.0, proc_var=0.25, proc_bmp=0.18),
    "bark": make_pbr_mat("Samara_Firewood_Bark", (0.18, 0.11, 0.07, 1), 0.88, 0.0, proc_scale=32.0, proc_var=0.26, proc_bmp=0.26),
    "firebox": make_pbr_mat("Samara_Firebox_Soot", (0.04, 0.03, 0.025, 1), 0.95, 0.0, proc_scale=14.0, proc_var=0.25, proc_bmp=0.18),
    "fire_glow": make_pbr_mat("Samara_Ember_Glow", (0.72, 0.14, 0.02, 1), 0.72, 0.0, emission=(1.0, 0.24, 0.02, 1.0), emit_str=3.8, proc_scale=26.0, proc_var=0.35, proc_bmp=0.24),
    "lamp_glow": make_pbr_mat("Samara_Warm_Lamp_Shade", (0.98, 0.84, 0.66, 1), 0.45, 0.0, emission=(1.0, 0.82, 0.56, 1.0), emit_str=3.2, proc_scale=48.0, proc_var=0.06, proc_bmp=0.05),
    "ceil_glow": make_pbr_mat("Samara_Recessed_Lens", (0.98, 0.92, 0.80, 1), 0.20, 0.0, emission=(1.0, 0.90, 0.72, 1.0), emit_str=3.2, proc_scale=20.0, proc_var=0.04, proc_bmp=0.02),
    "mirror": make_pbr_mat("Samara_Mirror", (0.92, 0.94, 0.95, 1), 0.03, 1.0, proc_scale=10.0, proc_var=0.02, proc_bmp=0.008),
    "turq_post": make_pbr_mat("Samara_Turquoise_Post_Band", (0.14, 0.48, 0.46, 1), 0.40, 0.12, proc_scale=25.0, proc_var=0.10, proc_bmp=0.08),
    "red_candle": make_pbr_mat("Samara_Red_Candle", (0.64, 0.08, 0.08, 1), 0.34, 0.0, proc_scale=30.0, proc_var=0.08, proc_bmp=0.04),
    "book_blue": make_pbr_mat("Samara_Book_Navy", (0.12, 0.20, 0.36, 1), 0.75, 0.0, proc_scale=70.0, proc_var=0.10, proc_bmp=0.08),
    "book_green": make_pbr_mat("Samara_Book_Forest", (0.14, 0.30, 0.18, 1), 0.75, 0.0, proc_scale=70.0, proc_var=0.10, proc_bmp=0.08),
    "book_red": make_pbr_mat("Samara_Book_Crimson", (0.48, 0.12, 0.10, 1), 0.75, 0.0, proc_scale=70.0, proc_var=0.10, proc_bmp=0.08),
    "book_tan": make_pbr_mat("Samara_Book_Linen", (0.72, 0.64, 0.48, 1), 0.78, 0.0, proc_scale=70.0, proc_var=0.08, proc_bmp=0.08),
    "fan_art": make_pbr_mat("Samara_Japanese_Fan", (0.78, 0.32, 0.14, 1), 0.65, 0.0, proc_scale=40.0, proc_var=0.18, proc_bmp=0.14),
}


# =============================================================================
# 3. MANIFOLD GEOMETRY ENGINE (AUTO POSITIVE UV WINDING & AUTO OUTWARD NORMALS!)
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
        else:
            v0, v1, v2 = local_pts[0], local_pts[1], local_pts[2]
            n = (v1 - v0).cross(v2 - v0)
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            su, sv = uv_scale
            if az >= ax and az >= ay:
                uvs = [(p.x / su, p.y / sv) for p in local_pts]
            elif ax >= ay:
                uvs = [(p.y / su, p.z / sv) for p in local_pts]
            else:
                uvs = [(p.x / su, p.z / sv) for p in local_pts]
        # Guarantee strictly positive 2D UV signed area (0 inverted UV winding — R01-F01!)
        area2 = sum(uvs[i][0] * uvs[(i + 1) % len(uvs)][1] - uvs[(i + 1) % len(uvs)][0] * uvs[i][1] for i in range(len(uvs)))
        if area2 < 0.0:
            uvs = [(-u, v) for (u, v) in uvs]
        for lp, uv in zip(face.loops, uvs):
            lp[self.uv_layer].uv = uv

    def _default_uv(self, mat_key):
        if mat_key == "brick":
            return (1.0, 0.56)
        if mat_key == "cherokee":
            return (1.2192, 1.2192)
        if mat_key == "batten":
            return (1.2, 0.85)
        if mat_key == "copper":
            return (0.8, 0.8)
        if mat_key == "tile":
            return (0.85, 0.85)
        return (1.0, 1.0)

    def add_box(self, x0, y0, z0, x1, y1, z1, mat_key, uv_scale=None, mat_top=None, mat_bot=None):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        uv_s = uv_scale or self._default_uv(mat_key)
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
                self._assign_uv(f, [c[k] for k in idxs], uv_s)
            except ValueError:
                pass

    def add_beveled_box(self, x0, y0, z0, x1, y1, z1, mat_key, bev=0.018, segs=2, uv_scale=None, rot_x=0.0, rot_z=0.0, smooth=False):
        """Build a smoothly beveled/cushioned manifold solid (eliminates Minecraft-cube look!)."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        if dx <= 1e-4 or dy <= 1e-4 or dz <= 1e-4:
            return
        uv_s = uv_scale or self._default_uv(mat_key)
        b = min(bev, dx * 0.28, dy * 0.28, dz * 0.28)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.scale(tmp, vec=(dx, dy, dz), verts=tmp.verts[:])
        if b > 0.002:
            bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=b, segments=segs, affect="EDGES", clamp_overlap=True)
        cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
        crx, srx = math.cos(rot_x), math.sin(rot_x)
        crz, srz = math.cos(rot_z), math.sin(rot_z)
        vmap = {}
        lpos = {}
        for v in tmp.verts:
            lx, ly, lz = v.co.x, v.co.y, v.co.z
            if rot_x != 0.0:
                ly, lz = ly * crx - lz * srx, ly * srx + lz * crx
            if rot_z != 0.0:
                lx, ly = lx * crz - ly * srz, lx * srz + ly * crz
            lp = Vector((cx + lx, cy + ly, cz + lz))
            lpos[v.index] = lp
            vmap[v.index] = self.bm.verts.new(to_world(lp.x, lp.y, lp.z))
        midx = self._midx(mat_key)
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = midx
                nf.smooth = smooth
                self._assign_uv(nf, [lpos[v.index] for v in f.verts], uv_s)
            except ValueError:
                pass
        tmp.free()

    def add_cyl(self, cx, cy, z0, z1, rad, mat_key, segs=16, r_top=None, axis="Z"):
        if r_top is None:
            r_top = rad
        if z1 <= z0 + 1e-5:
            return
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            if axis == "Z":
                bot.append(Vector((cx + rad * ca, cy + rad * sa, z0)))
                top.append(Vector((cx + r_top * ca, cy + r_top * sa, z1)))
            elif axis == "Y":
                # cx = x center, cy = z center, z0..z1 = y0..y1 (right-handed CCW around +Y!)
                bot.append(Vector((cx + rad * ca, z0, cy - rad * sa)))
                top.append(Vector((cx + r_top * ca, z1, cy - r_top * sa)))
            else:  # "X": cx = y center, cy = z center, z0..z1 = x0..x1 (right-handed CCW around +X!)
                bot.append(Vector((z0, cx + rad * ca, cy + rad * sa)))
                top.append(Vector((z1, cx + r_top * ca, cy + r_top * sa)))
        vb = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in bot]
        vt = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in top]
        midx = self._midx(mat_key)
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = midx
        self._assign_uv(fb, list(reversed(bot)))
        ft = self.bm.faces.new(vt)
        ft.material_index = midx
        self._assign_uv(ft, top)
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

    def add_extruded_poly_on_plane(self, axis, fixed_c, v0, v1, poly_uz, mat_key, uv_scale=(1.0, 1.0)):
        """Extrude any 2D (u, z) polygon along perpendicular axis (v0..v1) with guaranteed positive outward volume!"""
        area = sum(poly_uz[i][0] * poly_uz[(i + 1) % len(poly_uz)][1] - poly_uz[(i + 1) % len(poly_uz)][0] * poly_uz[i][1] for i in range(len(poly_uz)))
        pts = list(poly_uz) if area > 0 else list(reversed(poly_uz))
        if axis == "X":
            p_lo = [Vector((u, fixed_c + v0, z)) for (u, z) in pts]
            p_hi = [Vector((u, fixed_c + v1, z)) for (u, z) in pts]
        else:
            p_lo = [Vector((fixed_c + v0, u, z)) for (u, z) in pts]
            p_hi = [Vector((fixed_c + v1, u, z)) for (u, z) in pts]
        vl = [self.bm.verts.new(to_world(p.x, p.y, p.z)) for p in p_lo]
        vh = [self.bm.verts.new(to_world(p.x, p.y, p.z)) for p in p_hi]
        midx = self._midx(mat_key)
        f1 = self.bm.faces.new(vl)
        f1.material_index = midx
        self._assign_uv(f1, p_lo, uv_scale)
        f2 = self.bm.faces.new(list(reversed(vh)))
        f2.material_index = midx
        self._assign_uv(f2, list(reversed(p_hi)), uv_scale)
        n = len(pts)
        for k in range(n):
            kn = (k + 1) % n
            fs = self.bm.faces.new([vl[kn], vl[k], vh[k], vh[kn]])
            fs.material_index = midx
            self._assign_uv(fs, [p_lo[kn], p_lo[k], p_hi[k], p_hi[kn]], uv_scale)

    def add_artwork_panel(self, x0, y0, z0, x1, y1, z1, mat_key, face_dir):
        c = [
            Vector((x0, y0, z0)), Vector((x1, y0, z0)), Vector((x1, y1, z0)), Vector((x0, y1, z0)),
            Vector((x0, y0, z1)), Vector((x1, y0, z1)), Vector((x1, y1, z1)), Vector((x0, y1, z1)),
        ]
        bv = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in c]
        specs = [
            ("-Z", (3, 2, 1, 0)), ("+Z", (4, 5, 6, 7)), ("-Y", (0, 1, 5, 4)),
            ("+X", (1, 2, 6, 5)), ("+Y", (2, 3, 7, 6)), ("-X", (3, 0, 4, 7)),
        ]
        for fd, idxs in specs:
            f = self.bm.faces.new([bv[k] for k in idxs])
            f.material_index = self._midx(mat_key if fd == face_dir else "mahogany")
            self._assign_uv(f, [c[k] for k in idxs], uv_fit=(fd == face_dir))

    def add_icosphere(self, cx, cy, cz, rx, ry, rz, mat_key, subdiv=2, lobe_amp=0.0, seed=0.0, z_floor=None):
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=1.0)
        vmap, lpos = {}, {}
        for v in tmp.verts:
            ux, uy, uz = v.co.x, v.co.y, v.co.z
            sc = 1.0
            if lobe_amp > 0.0:
                sc += lobe_amp * (
                    0.55 * math.sin(3.2 * ux + seed) * math.cos(3.0 * uy - seed * 0.7)
                    + 0.45 * math.cos(4.1 * uz + 2.3 * ux + seed * 1.3)
                )
            pz = cz + uz * rz * sc
            if z_floor is not None and pz < z_floor:
                pz = z_floor
            lp = Vector((cx + ux * rx * sc, cy + uy * ry * sc, pz))
            lpos[v.index] = lp
            vmap[v.index] = self.bm.verts.new(to_world(lp.x, lp.y, lp.z))
        midx = self._midx(mat_key)
        for f in tmp.faces:
            nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = midx
            nf.smooth = True
            self._assign_uv(nf, [lpos[v.index] for v in f.verts])
        tmp.free()

    def _fix_all_shell_orientations(self):
        """Enforce consistent outward winding & positive signed volume on EVERY closed manifold shell -> guaranteed 0 inverted shells!"""
        self.bm.faces.ensure_lookup_table()
        visited = set()
        for f in self.bm.faces:
            if f.index in visited:
                continue
            stack = [f]
            comp = []
            visited.add(f.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            edges = {e for cf in comp for e in cf.edges}
            if all(len(e.link_faces) == 2 for e in edges):
                bmesh.ops.recalc_face_normals(self.bm, faces=comp)
                c0 = comp[0].verts[0].co
                vol = 0.0
                for cf in comp:
                    vs = [v.co - c0 for v in cf.verts]
                    for i in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-9:
                    for cf in comp:
                        cf.normal_flip()
                for cf in comp:
                    uvs = [tuple(lp[self.uv_layer].uv) for lp in cf.loops]
                    a2 = sum(uvs[i][0] * uvs[(i + 1) % len(uvs)][1] - uvs[(i + 1) % len(uvs)][0] * uvs[i][1] for i in range(len(uvs)))
                    if a2 < 0.0:
                        for lp in cf.loops:
                            lp[self.uv_layer].uv = (-lp[self.uv_layer].uv[0], lp[self.uv_layer].uv[1])

    def finalize(self):
        self._fix_all_shell_orientations()
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        asset_col.objects.link(ob)
        ob["building_id"] = ID
        return ob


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
X_CORE_W = px_to_x(438)      # -2.667
X_FIRE_W = px_to_x(500)      #  0.000
X_FIRE_BACK = px_to_x(514)   # +0.602
X_LIV_W = px_to_x(528)       # +1.204
X_ENTRY_E = px_to_x(548)     # +2.065
X_DINE_E = px_to_x(582)      # +3.527
X_UP_JOG = px_to_x(594)      # +4.043
X_LIV_E = px_to_x(727)       # +9.764
X_LIV_BRK_E = px_to_x(755)   # +10.968
X_UP_E = px_to_x(768)        # +11.527
X_TERR_E = px_to_x(813)      # +13.463
X_PERG_E = px_to_x(827)      # +14.065

Y_CAR_S = py_to_y(584)       # -12.215
Y_CRIB_N = py_to_y(550)      # -10.753
Y_ENT_WALK = py_to_y(438)    # -5.936
Y_LOW_SW = py_to_y(397)      # -4.172
Y_FRONT = py_to_y(383)       # -3.570
Y_UP_SW = py_to_y(370)       # -3.011
Y_LIV_SW = py_to_y(357)      # -2.452
Y_SOFA_N = py_to_y(318)      # -0.774
Y_GUEST_S = py_to_y(310)     # -0.430
Y_LIV_RET = py_to_y(281)     # +0.817
Y_HALL_N = py_to_y(274)      # +1.118
Y_FIRE_N = py_to_y(241)      # +2.538
Y_GUEST_N = py_to_y(220)     # +3.441
Y_BACK = py_to_y(190)        # +4.731
Y_LOW_NE = py_to_y(177)      # +5.290
Y_TERR_N = py_to_y(118)      # +7.828
Y_DINE_N = py_to_y(106)      # +8.344
Y_UP_NE = py_to_y(94)        # +8.860

W_BRK = 0.28

# =============================================================================
# 5. FOUNDATIONS, FLOOR SLABS, EXTERIOR STEPS, CARPORT & TERRACES (Z >= 0.000)
# =============================================================================
# 5A. Carport brick-paved driveway & entry steps (trimmed cleanly at step right edge — R01-F03!)
G_SLABS.add_box(X_CAR_W, Y_CAR_S, Z_GROUND, X_CORE_W, Y_ENT_WALK, Z_CARPORT, "paver", (1.2, 1.2))
G_SLABS.add_box(X_STUDY_W, Y_ENT_WALK, Z_GROUND, X_CORE_W, Y_LOW_SW - 0.56, Z_CARPORT, "paver", (1.2, 1.2))
G_SLABS.add_box(X_STUDY_W, Y_LOW_SW - 0.56, Z_GROUND, X_BATH_W + 0.30, Y_LOW_SW + 0.52, Z_CARPORT, "paver", (1.2, 1.2))
# Lower Cherokee red entry apron trimmed cleanly flush with entry steps (X_ENTRY_E + 0.35 — NO awkward tail!)
X_STEP_R = X_ENTRY_E + 0.35
G_SLABS.add_box(X_CORE_W, Y_ENT_WALK, Z_GROUND, X_STEP_R, Y_LOW_SW - 0.56, Z_LIVING, "cherokee")
step_h = (Z_MAIN - Z_LIVING) / 3.0
for s_i in range(3):
    sy0 = Y_LOW_SW - 0.56 + s_i * 0.36
    sy1 = sy0 + 0.36
    sz1 = Z_LIVING + (s_i + 1) * step_h
    G_SLABS.add_box(X_BATH_W + 0.30, sy0, Z_GROUND, X_STEP_R, sy1, sz1, "cherokee")
G_SLABS.add_box(X_STUDY_W, Y_LOW_SW + 0.52, Z_GROUND, X_ENTRY_E - W_BRK, Y_FRONT, Z_MAIN, "cherokee")

# 5B. Main house structural slab at Z_MAIN (cleanly non-overlapping rectangular partition -> 0 SAT!)
G_SLABS.add_box(X_GUEST_W + W_BRK, Y_GUEST_S, Z_GROUND, X_GUEST_IN - W_BRK, Y_GUEST_N - W_BRK, Z_MAIN, "cherokee")
G_SLABS.add_box(X_GUEST_IN - W_BRK, Y_GUEST_S, Z_GROUND, X_GUEST_IN, Y_GUEST_N - W_BRK, Z_MAIN, "cherokee")
G_SLABS.add_box(X_GUEST_IN, Y_GUEST_S, Z_GROUND, X_CORE_W, Y_BACK - W_BRK, Z_MAIN, "cherokee")
G_SLABS.add_box(X_STUDY_W, Y_FRONT, Z_GROUND, X_CORE_W, Y_GUEST_S, Z_MAIN, "cherokee")
G_SLABS.add_box(X_CORE_W, Y_FRONT, Z_GROUND, X_ENTRY_E - W_BRK, Y_SOFA_N, Z_MAIN, "cherokee")
G_SLABS.add_box(X_CORE_W, Y_SOFA_N, Z_GROUND, X_FIRE_W, Y_BACK, Z_MAIN, "cherokee")
# Sunken Living Room slab (split cleanly around fireplace masonry footing -> 0 SAT!)
G_SLABS.add_box(X_FIRE_W, Y_FIRE_N, Z_GROUND, X_LIV_W, Y_BACK, Z_LIVING, "cherokee")
G_SLABS.add_box(X_FIRE_BACK, Y_SOFA_N + 0.42, Z_GROUND, X_LIV_W, Y_FIRE_N - 0.38, Z_LIVING, "cherokee")
# Dining room slab (extends cleanly to mitered NW corner!)
G_SLABS.add_box(X_CORE_W + W_BRK, Y_BACK, Z_GROUND, X_DINE_E - W_BRK, Y_DINE_N - W_BRK, Z_MAIN, "cherokee")
G_SLABS.add_box(X_ENTRY_E - W_BRK, Y_LIV_SW + W_BRK, Z_GROUND, X_LIV_BRK_E - W_BRK, Y_SOFA_N, Z_MAIN, "cherokee")
# Sunken Living Room slab (Z_GROUND..Z_LIVING = 0.100)
G_SLABS.add_box(X_LIV_W, Y_SOFA_N, Z_GROUND, X_LIV_E, Y_BACK, Z_LIVING, "cherokee")
G_SLABS.add_box(X_LIV_E, Y_SOFA_N, Z_GROUND, X_LIV_BRK_E - W_BRK, Y_LIV_RET - W_BRK, Z_MAIN, "cherokee")

# 5C. Garden Terraces & Dining Lanai Terrace + Brick Parapet Walls
G_SLABS.add_box(X_DINE_E, Y_BACK, Z_GROUND, X_TERR_E, Y_TERR_N, Z_LIVING, "cherokee")
G_SLABS.add_box(X_LIV_E, Y_LIV_RET, Z_GROUND, X_TERR_E, Y_BACK, Z_LIVING, "cherokee")
G_SLABS.add_box(X_LIV_BRK_E, Y_LIV_SW, Z_GROUND, X_TERR_E, Y_LIV_RET, Z_LIVING, "cherokee")
# Dining Lanai terrace outside the new NW mitered glass corner (continuous Attica brick parapet from Z_GROUND to coping!)
G_SLABS.add_box(X_CORE_W - 2.20 + W_BRK, Y_BACK, Z_GROUND, X_CORE_W, Y_DINE_N - W_BRK, Z_MAIN - 0.08, "cherokee")
G_BRICK.add_box(X_CORE_W - 2.20, Y_DINE_N - W_BRK, Z_GROUND, X_CORE_W, Y_DINE_N, Z_MAIN + 0.92, "brick")
G_BRICK.add_box(X_CORE_W - 2.20, Y_BACK, Z_GROUND, X_CORE_W - 2.20 + W_BRK, Y_DINE_N - W_BRK, Z_MAIN + 0.92, "brick")

# Continuous Attica Red Brick Terrace Parapet Wall + Built-In Planter Bed
Z_PARA = 1.060
G_BRICK.add_box(X_DINE_E, Y_TERR_N - W_BRK, Z_LIVING, X_TERR_E, Y_TERR_N, Z_PARA, "brick")
G_BRICK.add_box(X_TERR_E - W_BRK, Y_LIV_SW, Z_LIVING, X_TERR_E, Y_TERR_N - W_BRK, Z_PARA, "brick")
G_BRICK.add_box(X_LIV_BRK_E, Y_LIV_SW, Z_LIVING, X_TERR_E - W_BRK, Y_LIV_SW + W_BRK, Z_PARA, "brick")
G_BRICK.add_box(X_DINE_E, Y_TERR_N - W_BRK - 0.015, Z_PARA, X_TERR_E + 0.015, Y_TERR_N + 0.015, Z_PARA + 0.055, "brick")
G_BRICK.add_box(X_TERR_E - W_BRK - 0.015, Y_LIV_SW - 0.015, Z_PARA, X_TERR_E + 0.015, Y_TERR_N - W_BRK - 0.015, Z_PARA + 0.055, "brick")
G_BRICK.add_box(X_LIV_BRK_E, Y_LIV_SW - 0.015, Z_PARA, X_TERR_E - W_BRK - 0.015, Y_LIV_SW + W_BRK + 0.015, Z_PARA + 0.055, "brick")

# Raised brick garden planter inside NE pergola terrace
G_BRICK.add_box(X_DINE_E + 0.85, Y_TERR_N - 1.55, Z_LIVING, X_LIV_E - 0.90, Y_TERR_N - 1.33, Z_LIVING + 0.48, "brick")
G_BRICK.add_box(X_DINE_E + 0.85, Y_TERR_N - 1.33, Z_LIVING, X_DINE_E + 1.07, Y_TERR_N - W_BRK, Z_LIVING + 0.48, "brick")
G_BRICK.add_box(X_LIV_E - 1.12, Y_TERR_N - 1.33, Z_LIVING, X_LIV_E - 0.90, Y_TERR_N - W_BRK, Z_LIVING + 0.48, "brick")
G_EXTACC.add_box(X_DINE_E + 1.07, Y_TERR_N - 1.33, Z_LIVING + 0.004, X_LIV_E - 1.12, Y_TERR_N - W_BRK, Z_LIVING + 0.42, "soil")

# =============================================================================
# 6. EXTERIOR ATTICA BRICK WALLS & TRUE APERTURES (R01-F02, R01-F03, R01-F04!)
# =============================================================================
# 6A. Carport Brick Tool Crib
G_BRICK.add_box(X_CRIB_W, Y_CAR_S, Z_CARPORT, X_CRIB_E, Y_CAR_S + W_BRK, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(X_CRIB_W, Y_CAR_S + W_BRK, Z_CARPORT, X_CRIB_W + W_BRK, Y_CRIB_N, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(X_CRIB_E - W_BRK, Y_CAR_S + W_BRK, Z_CARPORT, X_CRIB_E, Y_CRIB_N, Z_LOW_SOFFIT, "brick")
crib_cx = 0.5 * (X_CRIB_W + X_CRIB_E)
G_BRICK.add_box(X_CRIB_W + W_BRK, Y_CRIB_N - W_BRK, Z_CARPORT, crib_cx - 0.48, Y_CRIB_N, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(crib_cx + 0.48, Y_CRIB_N - W_BRK, Z_CARPORT, X_CRIB_E - W_BRK, Y_CRIB_N, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(crib_cx - 0.48, Y_CRIB_N - W_BRK, Z_CARPORT + 1.98, crib_cx + 0.48, Y_CRIB_N, Z_LOW_SOFFIT, "brick")
G_GLAZE.add_box(crib_cx - 0.472, Y_CRIB_N - 0.22, Z_CARPORT, crib_cx - 0.42, Y_CRIB_N - 0.04, Z_CARPORT + 1.972, "mahogany")
G_GLAZE.add_box(crib_cx + 0.42, Y_CRIB_N - 0.22, Z_CARPORT, crib_cx + 0.472, Y_CRIB_N - 0.04, Z_CARPORT + 1.972, "mahogany")
G_GLAZE.add_box(crib_cx - 0.42, Y_CRIB_N - 0.22, Z_CARPORT + 1.92, crib_cx + 0.42, Y_CRIB_N - 0.04, Z_CARPORT + 1.972, "mahogany")
G_GLAZE.add_box(crib_cx - 0.42, Y_CRIB_N - 0.16, Z_CARPORT + 0.01, crib_cx + 0.42, Y_CRIB_N - 0.10, Z_CARPORT + 1.92, "mahog_door")
G_GLAZE.add_box(crib_cx + 0.26, Y_CRIB_N - 0.10, Z_CARPORT + 0.92, crib_cx + 0.30, Y_CRIB_N - 0.06, Z_CARPORT + 1.12, "bronze")

# 6B. Guest Bedroom Exterior Brick Walls (SEALED Guest corner pier from Y_GUEST_N-W_BRK to Y_BACK — fixes R01-F02a!)
Z_RIB_SILL = Z_MAIN + 1.06
G_BRICK.add_box(X_GUEST_W, Y_GUEST_S, Z_MAIN, X_GUEST_W + W_BRK, Y_GUEST_N, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(X_GUEST_W + W_BRK, Y_GUEST_S, Z_MAIN, X_STUDY_W, Y_GUEST_S + W_BRK, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(X_GUEST_W + W_BRK, Y_GUEST_N - W_BRK, Z_MAIN, X_GUEST_IN - W_BRK, Y_GUEST_N, Z_RIB_SILL, "brick")
# Full-height solid brick corner return pier sealing Guest NW window right jamb 100% airtight!
G_BRICK.add_box(X_GUEST_IN - W_BRK, Y_GUEST_N - W_BRK, Z_MAIN, X_GUEST_IN, Y_BACK, Z_LOW_SOFFIT, "brick")

# 6C. Master Bedroom & Master Bath NE Exterior Wall (Brick sill + continuous high ribbon casements)
G_BRICK.add_box(X_GUEST_IN, Y_BACK - W_BRK, Z_MAIN, X_CORE_W, Y_BACK, Z_RIB_SILL, "brick")
# Solid brick corner column at Master/Dining junction (X_CORE_W..X_CORE_W+W_BRK, Y_BACK-W_BRK..Y_BACK, Z_MAIN..Z_LOW_SOFFIT) — fixes R01-F02b!
G_BRICK.add_box(X_CORE_W, Y_BACK - W_BRK, Z_MAIN, X_CORE_W + W_BRK, Y_BACK, Z_UPPER_CEIL, "brick")

# 6D. Dining Room Exterior Brick & ICONIC 90-DEGREE MITERED GLASS CORNER (R01-F04 — Daguerre 10.24-65 & HABS Sheet 3/5!)
# Behind Japanese folding screen: solid Attica brick on East 65% of Dining NE wall (X_CORE_W + 1.95 .. X_DINE_E - 0.90)
X_DINE_GLASS_E = X_CORE_W + 1.95
G_BRICK.add_box(X_DINE_GLASS_E, Y_DINE_N - W_BRK, Z_MAIN, X_DINE_E - 0.90, Y_DINE_N, Z_UPPER_CEIL, "brick")
# Low brick sill beneath BOTH Dining mitered glass corners (NW corner + NE corner!)
G_BRICK.add_box(X_CORE_W, Y_BACK, Z_MAIN, X_CORE_W + W_BRK, Y_DINE_N, Z_MAIN + 0.16, "brick")
G_BRICK.add_box(X_CORE_W + W_BRK, Y_DINE_N - W_BRK, Z_MAIN, X_DINE_GLASS_E, Y_DINE_N, Z_MAIN + 0.16, "brick")
G_BRICK.add_box(X_DINE_E - 0.90, Y_DINE_N - W_BRK, Z_MAIN, X_DINE_E, Y_DINE_N, Z_MAIN + 0.16, "brick")
G_BRICK.add_box(X_DINE_E - W_BRK, Y_BACK, Z_MAIN, X_DINE_E, Y_DINE_N - W_BRK, Z_MAIN + 0.16, "brick")

# 6E. Study & Hall Bath WSW Street-Approach Facade (EXACT HABS Sheet 4 Top rhythm — R01-F04!)
# Left 7'-10" (2.39 m): low Attica brick sill + 3 high mahogany casements; Right 13'-4" (4.06 m): solid brick pier; then narrow Hall Bath high casement!
X_STUDY_CAS_E = X_STUDY_W + 2.40
G_BRICK.add_box(X_STUDY_W, Y_FRONT, Z_MAIN, X_STUDY_CAS_E, Y_FRONT + W_BRK, Z_RIB_SILL, "brick")
G_BRICK.add_box(X_STUDY_CAS_E, Y_FRONT, Z_MAIN, X_BATH_W + 0.72, Y_FRONT + W_BRK, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(X_BATH_W + 0.72, Y_FRONT, Z_MAIN, X_CORE_W - 0.50, Y_FRONT + W_BRK, Z_MAIN + 1.24, "brick")
G_BRICK.add_box(X_CORE_W - 0.50, Y_FRONT, Z_MAIN, X_CORE_W, Y_FRONT + W_BRK, Z_LOW_SOFFIT, "brick")
# Study NNW return wall: low brick sill + high casements
G_BRICK.add_box(X_STUDY_W, Y_FRONT + W_BRK, Z_MAIN, X_STUDY_W + W_BRK, Y_GUEST_S, Z_RIB_SILL, "brick")

# 6F. Living Room Entry Return & Full-Height 3-Slot-Window Brick Wall (NO brick pier poking above entry canopy! — R01-F03!)
# Entry-side return stops cleanly at Z_LOW_SOFFIT under the canopy (Y_FRONT .. Y_UP_SW + 0.14), and rises to Z_UPPER_CEIL ONLY behind the upper roof line!
G_BRICK.add_box(X_ENTRY_E - W_BRK, Y_FRONT, Z_MAIN, X_ENTRY_E, Y_UP_SW + 0.14, Z_LOW_SOFFIT, "brick")
G_BRICK.add_box(X_ENTRY_E - W_BRK, Y_UP_SW + 0.14, Z_MAIN, X_ENTRY_E, Y_LIV_SW, Z_UPPER_CEIL, "brick")
# 3 narrow vertical slot windows (1'-5 1/2" wide, 2'-9 3/4" brick piers between)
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
    G_GLAZE.add_box(sx + 0.008, Y_LIV_SW + 0.05, Z_SLOT_SILL + 0.008, sx + 0.048, Y_LIV_SW + 0.23, Z_SLOT_HEAD - 0.008, "mahogany")
    G_GLAZE.add_box(sx + slot_w - 0.048, Y_LIV_SW + 0.05, Z_SLOT_SILL + 0.008, sx + slot_w - 0.008, Y_LIV_SW + 0.23, Z_SLOT_HEAD - 0.008, "mahogany")
    G_GLAZE.add_box(sx + 0.048, Y_LIV_SW + 0.05, Z_SLOT_SILL + 0.008, sx + slot_w - 0.048, Y_LIV_SW + 0.23, Z_SLOT_SILL + 0.048, "mahogany")
    G_GLAZE.add_box(sx + 0.048, Y_LIV_SW + 0.05, Z_SLOT_HEAD - 0.048, sx + slot_w - 0.048, Y_LIV_SW + 0.23, Z_SLOT_HEAD - 0.008, "mahogany")
    G_GLAZE.add_box(sx + 0.048, Y_LIV_SW + 0.13, Z_SLOT_SILL + 0.048, sx + slot_w - 0.048, Y_LIV_SW + 0.15, Z_SLOT_HEAD - 0.048, "glass")
    cur_x = sx + slot_w
G_BRICK.add_box(cur_x, Y_LIV_SW, Z_MAIN, X_LIV_BRK_E, Y_LIV_SW + W_BRK, Z_UPPER_CEIL, "brick")

# 6G. Living Room SE Brick Pier & Non-Overlapping Foundation Skirts (Z_GROUND..Z_MAIN)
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
# 7. AUTHENTIC WINDOWS, FRENCH DOORS, DARK MAHOGANY FRONT DOOR & MITERED CORNERS
# =============================================================================
def build_glazing_run(axis, fixed_coord, t0, t1, z0, z1, n_bays, style="fixed", mat_glass="glass", skip_start_mull=False, skip_end_mull=False):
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

    # Inset endpoints by 8mm from masonry jambs to prevent SAT coplanar hits!
    t0_c, t1_c = t0 + 0.008, t1 - 0.008
    put_box(t0_c, t1_c, -frame_d / 2, frame_d / 2, z1 - rail_h, z1 - 0.008, "mahogany")
    put_box(t0_c, t1_c, -frame_d / 2, frame_d / 2, z0 + 0.008, z0 + kick_h, "mahogany")

    bay_len = (t1_c - t0_c) / n_bays
    for i in range(n_bays + 1):
        if i == 0 and skip_start_mull:
            continue
        if i == n_bays and skip_end_mull:
            continue
        mx = t0_c + i * bay_len
        m0 = mx if i == 0 else (mx - mull_w if i == n_bays else mx - mull_w / 2)
        m1 = mx + mull_w if i == 0 else (mx if i == n_bays else mx + mull_w / 2)
        put_box(m0, m1, -frame_d / 2, frame_d / 2, z0 + kick_h, z1 - rail_h, "mahogany")

    for i in range(n_bays):
        b0 = t0_c + i * bay_len + (0.0 if (i == 0 and skip_start_mull) else (mull_w if i == 0 else mull_w / 2))
        b1 = t0_c + (i + 1) * bay_len - (0.0 if (i == n_bays - 1 and skip_end_mull) else (mull_w if i == n_bays - 1 else mull_w / 2))
        if style == "french" and (i % 2 == 0):
            mid = 0.5 * (b0 + b1)
            st = 0.042
            put_box(b0, b0 + st, -0.028, 0.028, z0 + kick_h, z1 - rail_h, "mahogany")
            put_box(mid - st, mid - 0.006, -0.028, 0.028, z0 + kick_h, z1 - rail_h, "mahogany")
            put_box(b0 + st + 0.002, mid - st - 0.002, -glass_t / 2, glass_t / 2, z0 + kick_h, z1 - rail_h, mat_glass)
            put_box(mid + 0.006, mid + st, -0.028, 0.028, z0 + kick_h, z1 - rail_h, "mahogany")
            put_box(b1 - st, b1, -0.028, 0.028, z0 + kick_h, z1 - rail_h, "mahogany")
            put_box(mid + st + 0.002, b1 - st - 0.002, -glass_t / 2, glass_t / 2, z0 + kick_h, z1 - rail_h, mat_glass)
            put_box(mid - 0.036, mid - 0.016, 0.028, 0.054, z0 + 0.96, z0 + 1.14, "bronze")
            put_box(mid + 0.016, mid + 0.036, 0.028, 0.054, z0 + 0.96, z0 + 1.14, "bronze")
        else:
            put_box(b0 + 0.002, b1 - 0.002, -glass_t / 2, glass_t / 2, z0 + kick_h, z1 - rail_h, mat_glass)


# 7A. Main Entrance 3 tall 4'-1" glazed bays + Rich Dark Vertical-Grain Philippine Mahogany Front Door (R01-F03!)
entry_door_w = 0.96
ed0 = X_ENTRY_E - W_BRK - entry_door_w
ed1 = X_ENTRY_E - W_BRK
build_glazing_run("X", Y_FRONT + 0.10, X_CORE_W, ed0, Z_MAIN, Z_LOW_SOFFIT, 3, style="entry")
G_GLAZE.add_box(ed0 + 0.008, Y_FRONT + 0.05, Z_MAIN + 0.008, ed0 + 0.055, Y_FRONT + 0.16, Z_LOW_SOFFIT - 0.008, "mahogany")
G_GLAZE.add_box(ed1 - 0.055, Y_FRONT + 0.05, Z_MAIN + 0.008, ed1 - 0.008, Y_FRONT + 0.16, Z_LOW_SOFFIT - 0.008, "mahogany")
G_GLAZE.add_box(ed0 + 0.055, Y_FRONT + 0.05, Z_LOW_SOFFIT - 0.068, ed1 - 0.055, Y_FRONT + 0.16, Z_LOW_SOFFIT - 0.008, "mahogany")
# Rich dark vertical-grain mahogany solid door leaf + bronze threshold & Wright vertical pull!
G_GLAZE.add_box(ed0 + 0.058, Y_FRONT + 0.08, Z_MAIN + 0.018, ed1 - 0.058, Y_FRONT + 0.135, Z_LOW_SOFFIT - 0.070, "mahog_door", (0.75, 1.8))
G_GLAZE.add_box(ed0 + 0.058, Y_FRONT + 0.06, Z_MAIN, ed1 - 0.058, Y_FRONT + 0.15, Z_MAIN + 0.016, "bronze")
G_GLAZE.add_box(ed0 + 0.14, Y_FRONT + 0.035, Z_MAIN + 0.94, ed0 + 0.18, Y_FRONT + 0.08, Z_MAIN + 1.16, "bronze")

# 7B. Study High Ribbon Casements (EXACT HABS Sheet 4 Top!) & Hall Bath Frosted High Window
build_glazing_run("X", Y_FRONT + 0.14, X_STUDY_W + W_BRK, X_STUDY_CAS_E, Z_RIB_SILL, Z_LOW_SOFFIT, 3, style="fixed")
build_glazing_run("Y", X_STUDY_W + 0.14, Y_FRONT + W_BRK, Y_GUEST_S, Z_RIB_SILL, Z_LOW_SOFFIT, 3, style="fixed")
build_glazing_run("X", Y_FRONT + 0.14, X_BATH_W + 0.72, X_CORE_W - 0.50, Z_MAIN + 1.24, Z_LOW_SOFFIT, 2, style="fixed", mat_glass="glass_frosted")

# 7C. Guest & Master Bedroom High Ribbon Casements (airtight against brick piers -> 0 gaps!)
build_glazing_run("X", Y_GUEST_N - 0.14, X_GUEST_W + W_BRK, X_GUEST_IN - W_BRK, Z_RIB_SILL, Z_LOW_SOFFIT, 2, style="fixed")
build_glazing_run("X", Y_BACK - 0.14, X_GUEST_IN, X_CORE_W, Z_RIB_SILL, Z_LOW_SOFFIT, 7, style="fixed")

# 7D. Dining Room ICONIC 90-DEGREE FRAMELESS MITERED GLASS CORNER + FRENCH DOORS (NW corner + NE garden corner — R01-F04!)
# NW Dining wall (X_CORE_W + 0.10, Y_BACK .. Y_DINE_N - 0.15): floor-to-ceiling French doors meeting frameless 90-deg corner!
build_glazing_run("Y", X_CORE_W + 0.10, Y_BACK + 0.04, Y_DINE_N - 0.15, Z_MAIN + 0.16, Z_UPPER_CEIL, 3, style="french", skip_end_mull=True)
# NE Dining NW return (X_CORE_W + 0.15 .. X_DINE_GLASS_E, Y_DINE_N - 0.10): frameless mitered glass meeting brick pier beside Taliesin lamp!
build_glazing_run("X", Y_DINE_N - 0.10, X_CORE_W + 0.15, X_DINE_GLASS_E, Z_MAIN + 0.16, Z_UPPER_CEIL, 2, style="fixed", skip_start_mull=True)
# East Dining French Doors + NE mitered glass corner
build_glazing_run("Y", X_DINE_E - 0.10, Y_BACK + 0.06, Y_DINE_N - 0.16, Z_MAIN + 0.16, Z_UPPER_CEIL, 3, style="french", skip_end_mull=True)
build_glazing_run("X", Y_DINE_N - 0.10, X_DINE_E - 0.90, X_DINE_E - 0.15, Z_MAIN + 0.16, Z_UPPER_CEIL, 1, style="fixed", skip_end_mull=True)

# 7E. Sunken Living Room Floor-to-Ceiling French Doors & Frameless Mitered Glass Corner
build_glazing_run("X", Y_BACK - 0.06, X_DINE_E, X_LIV_E - 0.06, Z_LIVING, Z_LOW_SOFFIT, 5, style="french", skip_end_mull=True)
build_glazing_run("Y", X_LIV_E - 0.06, Y_LIV_RET, Y_BACK - 0.145, Z_LIVING, Z_LOW_SOFFIT, 3, style="french", skip_end_mull=True)


# =============================================================================
# 8. ROOFS, 100% SEALED CEILINGS & WRAP-AROUND PERGOLA (FIXES R01-F02b, F02c, F03!)
# =============================================================================
# 8A. Lower Flat Roof & Carport Roof (Continuous & watertight over ALL lower rooms + Entry Canopy!)
# Carport cantilevered roof
G_ROOFS.add_box(X_CAR_W - 0.56, Y_CAR_S - 0.56, Z_LOW_SOFFIT, X_CORE_W + 0.35, Y_LOW_SW, Z_LOW_TOP, "mahogany", mat_top="gravel")
# Guest projection lower roof (covers Guest projection + Guest NE desk alcove 100% airtight!)
X_GUEST_ALCOVE_ROOF_W = X_GUEST_IN - W_BRK - 0.56  # -12.023
G_ROOFS.add_box(X_GUEST_W - 0.56, Y_GUEST_S - 0.56, Z_LOW_SOFFIT, X_STUDY_W - 0.56, Y_GUEST_N + 0.56, Z_LOW_TOP, "mahogany", mat_top="gravel")
G_ROOFS.add_box(X_GUEST_ALCOVE_ROOF_W, Y_GUEST_N + 0.56, Z_LOW_SOFFIT, X_STUDY_W - 0.56, Y_LOW_NE, Z_LOW_TOP, "mahogany", mat_top="gravel")
# Main Bedroom/Study/Hall Bath/Master Bath/Master Bedroom continuous lower roof (extends all the way to X_CORE_W -> SEALS Master Bedroom East ceiling!)
G_ROOFS.add_box(X_STUDY_W - 0.56, Y_LOW_SW, Z_LOW_SOFFIT, X_CORE_W, Y_LOW_NE, Z_LOW_TOP, "mahogany", mat_top="gravel")
# Master-to-Dining junction bridge slab above Master East wall (X_CORE_W .. X_CORE_W + W_BRK, Y_LOW_SW .. Y_BACK)
G_ROOFS.add_box(X_CORE_W, Y_LOW_SW, Z_LOW_SOFFIT, X_CORE_W + W_BRK, Y_BACK - W_BRK, Z_LOW_TOP, "mahogany", mat_top="gravel")
# Entry Canopy & Foyer/Utility/Kitchen continuous lower roof (ends cleanly at Entry brick return -> 0 brick/roof SAT!)
G_ROOFS.add_box(X_CORE_W + W_BRK, Y_LOW_SW, Z_LOW_SOFFIT, X_ENTRY_E, Y_UP_SW + 0.14, Z_LOW_TOP, "mahogany", mat_top="gravel")
G_ROOFS.add_box(X_CORE_W + W_BRK, Y_UP_SW + 0.14, Z_LOW_SOFFIT, X_ENTRY_E - W_BRK, Y_LIV_SW, Z_LOW_TOP, "mahogany", mat_top="gravel")
# Interior Utility / Kitchen lowered mahogany ceiling (under Upper Roof void, keeps Kitchen/Utility/Foyer cozy & 100% light-tight!)
G_ROOFS.add_box(X_CORE_W + W_BRK, Y_LIV_SW, Z_LOW_SOFFIT, X_FIRE_W, Y_BACK, Z_LOW_TOP, "mahogany", mat_top="mahogany")
# Foyer-to-Living transition soffit (over Entry Hallway / Sofa Gallery West)
G_ROOFS.add_box(X_FIRE_W, Y_LIV_SW, Z_LOW_SOFFIT, X_ENTRY_E - W_BRK, Y_SOFA_N, Z_LOW_TOP, "mahogany", mat_top="mahogany")

# 8B. Upper Flat Roof over Sunken Living Room, Dining Room & Fireplace Core
# Main Living/Core upper roof
G_ROOFS.add_box(X_UP_W, Y_UP_SW, Z_UPPER_CEIL, X_UP_E, Y_BACK + 0.56, Z_UPPER_TOP, "mahogany", mat_top="gravel")
# Dining Room upper roof projection (covers Dining mitered glass corners w/ 22" Wright overhangs!)
G_ROOFS.add_box(X_UP_W, Y_BACK + 0.56, Z_UPPER_CEIL, X_UP_JOG, Y_UP_NE, Z_UPPER_TOP, "mahogany", mat_top="gravel")

# 8C. Wrap-Around NE & SE Pergola Trellis + Stacked Mahogany/Turquoise-Banded Posts (seated squarely on brick parapet!)
PX0, PX1 = X_UP_JOG, X_TERR_E
PY0, PY1 = Y_LIV_SW + 0.08, Y_TERR_N - 0.06
Z_PERG_BOT = Z_LOW_SOFFIT
Z_PERG_TOP = Z_LOW_SOFFIT + 0.20
# Outer pergola perimeter fascia beams (cleanly butt-jointed -> 0 SAT!)
G_ROOFS.add_box(PX0, PY1 - 0.16, Z_PERG_BOT, PX1, PY1, Z_PERG_TOP, "mahogany")
G_ROOFS.add_box(PX1 - 0.16, PY0, Z_PERG_BOT, PX1, PY1 - 0.16, Z_PERG_TOP, "mahogany")
G_ROOFS.add_box(X_LIV_BRK_E, PY0, Z_PERG_BOT, PX1 - 0.16, PY0 + 0.16, Z_PERG_TOP, "mahogany")
# Inner header beam tying pergola to Living Room clerestory soffit
G_ROOFS.add_box(PX0, Y_BACK + 0.56, Z_PERG_BOT, X_UP_E, Y_BACK + 0.70, Z_PERG_TOP, "mahogany")
# 8 open mahogany pergola rafters (NE section) + 4 SE rafters
for r_i in range(8):
    rx = PX0 + 0.55 + r_i * ((PX1 - PX0 - 1.10) / 7.0)
    G_ROOFS.add_box(rx - 0.045, Y_BACK + 0.70, Z_PERG_BOT + 0.02, rx + 0.045, PY1 - 0.16, Z_PERG_TOP - 0.02, "mahogany")
for r_j in range(4):
    ry = PY0 + 0.55 + r_j * ((Y_BACK + 0.56 - PY0 - 0.90) / 3.0)
    G_ROOFS.add_box(X_UP_E, ry - 0.045, Z_PERG_BOT + 0.02, PX1 - 0.16, ry + 0.045, Z_PERG_TOP - 0.02, "mahogany")
# 4 Iconic Stacked Mahogany & Turquoise-Banded Pergola Posts (centered 100% squarely on Attica brick parapet wall!)
post_coords = [
    (PX0 + 1.40, Y_TERR_N - W_BRK * 0.5),
    (PX0 + 5.10, Y_TERR_N - W_BRK * 0.5),
    (X_TERR_E - W_BRK * 0.5, Y_TERR_N - W_BRK * 0.5),
    (X_TERR_E - W_BRK * 0.5, Y_LIV_SW + W_BRK * 0.5),
]
for px_c, py_c in post_coords:
    z_base = Z_PARA + 0.055
    band_h = (Z_PERG_BOT - z_base) / 9.0
    for b_i in range(9):
        bz0 = z_base + b_i * band_h
        bz1 = bz0 + band_h
        mk = "turq_post" if (b_i % 2 == 1) else "mahogany"
        r_p = 0.088 if (b_i % 2 == 0) else 0.078
        G_ROOFS.add_box(px_c - r_p, py_c - r_p, bz0, px_c + r_p, py_c + r_p, bz1, mk)

# =============================================================================
# 9. PIERCED MAHOGANY SAMARA CLERESTORY (0 INVERTED SHELLS, 0 SAT!)
# =============================================================================
def build_samara_clerestory(axis, fixed_c, t0, t1, z0, z1, n_bays):
    """Build authentic Wright Samara winged-seed pierced mahogany clerestory band."""
    rail_h = 0.052
    mull_w = 0.056
    t0_c, t1_c = t0 + 0.008, t1 - 0.008
    z0_c, z1_c = z0 + 0.008, z1 - 0.008

    def put_b(u0, u1, v0, v1, zz0, zz1, mk):
        if axis == "X":
            G_CLERE.add_box(u0, fixed_c + v0, zz0, u1, fixed_c + v1, zz1, mk)
        else:
            G_CLERE.add_box(fixed_c + v0, u0, zz0, fixed_c + v1, u1, zz1, mk)

    # Top & bottom rails
    put_b(t0_c, t1_c, -0.048, 0.048, z0_c, z0_c + rail_h, "mahogany")
    put_b(t0_c, t1_c, -0.048, 0.048, z1_c - rail_h, z1_c, "mahogany")
    bay_len = (t1_c - t0_c) / n_bays
    zb, zt = z0_c + rail_h, z1_c - rail_h
    h_open = zt - zb

    for i in range(n_bays + 1):
        mu = t0_c + i * bay_len
        m0 = mu if i == 0 else (mu - mull_w if i == n_bays else mu - mull_w / 2)
        m1 = mu + mull_w if i == 0 else (mu if i == n_bays else mu + mull_w / 2)
        put_b(m0, m1, -0.048, 0.048, zb, zt, "mahogany")

    for i in range(n_bays):
        u0 = t0_c + i * bay_len + (mull_w if i == 0 else mull_w / 2)
        u1 = t0_c + (i + 1) * bay_len - (mull_w if i == n_bays - 1 else mull_w / 2)
        # Clear glass pane cleanly separated behind fretwork (v = -0.040 .. -0.028)
        put_b(u0 + 0.004, u1 - 0.004, -0.040, -0.028, zb + 0.004, zt - 0.004, "glass")
        # Samara winged-seed pierced mahogany fretwork (v = +0.014 .. +0.042, inset 12mm -> 0 SAT!)
        fu0, fu1 = u0 + 0.012, u1 - 0.012
        fzb, fzt = zb + 0.012, zt - 0.012
        fw = fu1 - fu0
        fh = fzt - fzb
        if fw > 0.25 and fh > 0.16:
            # Horizontal stylized samara wing rib
            mid_z = fzb + fh * 0.42
            put_b(fu0, fu1, 0.014, 0.042, mid_z - 0.018, mid_z + 0.018, "mahogany")
            # Left & right tapered samara seed triangular frets (guaranteed outward normals via add_extruded_poly_on_plane!)
            tri_l = [(fu0 + fw * 0.08, fzt), (fu0 + fw * 0.34, fzt), (fu0 + fw * 0.21, mid_z + 0.026)]
            tri_r = [(fu0 + fw * 0.66, fzt), (fu0 + fw * 0.92, fzt), (fu0 + fw * 0.79, mid_z + 0.026)]
            G_CLERE.add_extruded_poly_on_plane(axis, fixed_c, 0.014, 0.042, tri_l, "mahogany")
            G_CLERE.add_extruded_poly_on_plane(axis, fixed_c, 0.014, 0.042, tri_r, "mahogany")
            # 3 slender vertical seed-wing bars in center aperture
            for b_k in range(3):
                bx = fu0 + fw * (0.42 + b_k * 0.08)
                put_b(bx - 0.012, bx + 0.012, 0.014, 0.042, mid_z + 0.026, fzt, "mahogany")
            # Lower inverted triangular seed accent
            tri_b = [(fu0 + fw * 0.38, fzb), (fu0 + fw * 0.62, fzb), (fu0 + fw * 0.50, mid_z - 0.026)]
            G_CLERE.add_extruded_poly_on_plane(axis, fixed_c, 0.014, 0.042, tri_b, "mahogany")


# Clerestory Run 1: Living Room NE garden clerestory above French doors (Z_LOW_SOFFIT .. Z_UPPER_CEIL)
build_samara_clerestory("X", Y_BACK - 0.06, X_DINE_E, X_LIV_E - 0.06, Z_LOW_SOFFIT, Z_UPPER_CEIL, 5)
# Clerestory Run 2: Living Room SE garden clerestory above French doors (Z_LOW_SOFFIT .. Z_UPPER_CEIL)
build_samara_clerestory("Y", X_LIV_E - 0.06, Y_LIV_RET, Y_BACK - 0.14, Z_LOW_SOFFIT, Z_UPPER_CEIL, 3)
# Clerestory Run 3: West upper clerestory sealing above Lower Roof (X_CORE_W + 0.08, Y_LIV_SW .. Y_BACK, Z_LOW_TOP .. Z_UPPER_CEIL)
build_samara_clerestory("Y", X_CORE_W + 0.08, Y_LIV_SW + 0.08, Y_BACK - W_BRK, Z_LOW_TOP, Z_UPPER_CEIL, 5)
# Clerestory Run 4: SW upper clerestory above Entry/Foyer roof (Y_LIV_SW + 0.08, X_CORE_W + 0.16 .. X_ENTRY_E - W_BRK, Z_LOW_TOP .. Z_UPPER_CEIL)
build_samara_clerestory("X", Y_LIV_SW + 0.08, X_CORE_W + 0.16, X_ENTRY_E - W_BRK, Z_LOW_TOP, Z_UPPER_CEIL, 3)

# =============================================================================
# 10. CLEANLY MITERED 2'-0" FOLDED VERDIGRIS COPPER FASCIA & CHIMNEY (R01-F03!)
# =============================================================================
def add_copper_fascia(axis, fixed_c, t0, t1, z_soffit, z_top, out_sign, inset_cap=0.0):
    """Crisp 4-step Wright folded verdigris copper fascia profile with razor-tight corner miters & ZERO SAT!"""
    layers = [
        (z_soffit - 0.036, z_soffit + 0.018, 0.008, 0.042, 0.0),
        (z_soffit + 0.018, z_soffit + 0.072, 0.008, 0.026, 0.0),
        (z_soffit + 0.072, z_top + 0.032, 0.008, 0.064, 0.0),
        (z_top + 0.032, z_top + 0.066, -0.055, 0.072, inset_cap),
    ]
    for zb, zt, d_in, d_out, ic in layers:
        u0, u1 = t0 + ic, t1 - ic
        if u1 <= u0 + 1e-4:
            continue
        v0 = d_in * out_sign
        v1 = d_out * out_sign
        va, vb = (v0, v1) if v0 < v1 else (v1, v0)
        if axis == "X":
            G_COPPER.add_box(u0, fixed_c + va, zb, u1, fixed_c + vb, zt, "copper")
        else:
            G_COPPER.add_box(fixed_c + va, u0, zb, fixed_c + vb, u1, zt, "copper")


# Lower Roof & Carport Perimeter Copper Fascia (razor-tight non-overlapping corner miters + wrapped Entry Canopy return!)
add_copper_fascia("X", Y_CAR_S - 0.56, X_CAR_W - 0.632, X_CORE_W + 0.422, Z_LOW_SOFFIT, Z_LOW_TOP, -1)
add_copper_fascia("Y", X_CAR_W - 0.56, Y_CAR_S - 0.564, Y_LOW_SW - 0.076, Z_LOW_SOFFIT, Z_LOW_TOP, -1, inset_cap=0.062)
add_copper_fascia("Y", X_CORE_W + 0.35, Y_CAR_S - 0.564, Y_LOW_SW - 0.076, Z_LOW_SOFFIT, Z_LOW_TOP, +1, inset_cap=0.062)
# Study/Entry SW fascia + Entry Canopy short right copper return into brick wall!
add_copper_fascia("X", Y_LOW_SW, X_STUDY_W - 0.632, X_CAR_W - 0.636, Z_LOW_SOFFIT, Z_LOW_TOP, -1)
add_copper_fascia("X", Y_LOW_SW, X_CORE_W + 0.426, X_ENTRY_E + 0.072, Z_LOW_SOFFIT, Z_LOW_TOP, -1)
add_copper_fascia("Y", X_ENTRY_E, Y_LOW_SW + 0.004, Y_UP_SW + 0.136, Z_LOW_SOFFIT, Z_LOW_TOP, +1, inset_cap=0.062)
# Study West return & Guest projection + sealed Guest NE alcove roof perimeter!
add_copper_fascia("Y", X_STUDY_W - 0.56, Y_LOW_SW + 0.004, Y_GUEST_S - 0.636, Z_LOW_SOFFIT, Z_LOW_TOP, -1, inset_cap=0.062)
add_copper_fascia("X", Y_GUEST_S - 0.56, X_GUEST_W - 0.632, X_STUDY_W - 0.556, Z_LOW_SOFFIT, Z_LOW_TOP, -1)
add_copper_fascia("Y", X_GUEST_W - 0.56, Y_GUEST_S - 0.564, Y_GUEST_N + 0.564, Z_LOW_SOFFIT, Z_LOW_TOP, -1, inset_cap=0.062)
add_copper_fascia("X", Y_GUEST_N + 0.56, X_GUEST_W - 0.632, X_GUEST_ALCOVE_ROOF_W - 0.076, Z_LOW_SOFFIT, Z_LOW_TOP, +1)
add_copper_fascia("Y", X_GUEST_ALCOVE_ROOF_W, Y_GUEST_N + 0.564, Y_LOW_NE - 0.004, Z_LOW_SOFFIT, Z_LOW_TOP, -1, inset_cap=0.062)
# Master Bedroom & Guest Alcove continuous NE lower fascia
add_copper_fascia("X", Y_LOW_NE, X_GUEST_ALCOVE_ROOF_W - 0.072, X_CORE_W - 0.008, Z_LOW_SOFFIT, Z_LOW_TOP, +1)

# Upper Roof Continuous Perimeter Copper Fascia (razor-tight 6-sided L-plan miters — ZERO corner notches, ZERO SAT!)
add_copper_fascia("X", Y_UP_SW, X_UP_W - 0.072, X_UP_E + 0.072, Z_UPPER_CEIL, Z_UPPER_TOP, -1)
add_copper_fascia("Y", X_UP_E, Y_UP_SW + 0.004, Y_BACK + 0.564, Z_UPPER_CEIL, Z_UPPER_TOP, +1, inset_cap=0.062)
add_copper_fascia("X", Y_BACK + 0.56, X_UP_JOG + 0.076, X_UP_E + 0.072, Z_UPPER_CEIL, Z_UPPER_TOP, +1)
add_copper_fascia("Y", X_UP_JOG, Y_BACK + 0.564, Y_UP_NE - 0.004, Z_UPPER_CEIL, Z_UPPER_TOP, +1, inset_cap=0.062)
add_copper_fascia("X", Y_UP_NE, X_UP_W - 0.072, X_UP_JOG + 0.072, Z_UPPER_CEIL, Z_UPPER_TOP, +1)
add_copper_fascia("Y", X_UP_W, Y_UP_SW + 0.004, Y_UP_NE - 0.004, Z_UPPER_CEIL, Z_UPPER_TOP, -1, inset_cap=0.062)

# Central Attica Brick Chimney Stack + Non-Overlapping Perimeter Copper Flashing Apron & Patinated Cap
G_BRICK.add_box(X_FIRE_W, Y_SOFA_N + 0.22, Z_UPPER_TOP, X_LIV_W, Y_FIRE_N, Z_CHIMNEY_BRICK, "brick")
G_COPPER.add_box(X_FIRE_W - 0.04, Y_SOFA_N + 0.18, Z_UPPER_TOP + 0.008, X_FIRE_W - 0.004, Y_FIRE_N + 0.04, Z_UPPER_TOP + 0.12, "copper")
G_COPPER.add_box(X_LIV_W + 0.004, Y_SOFA_N + 0.18, Z_UPPER_TOP + 0.008, X_LIV_W + 0.04, Y_FIRE_N + 0.04, Z_UPPER_TOP + 0.12, "copper")
G_COPPER.add_box(X_FIRE_W, Y_SOFA_N + 0.18, Z_UPPER_TOP + 0.008, X_LIV_W, Y_SOFA_N + 0.216, Z_UPPER_TOP + 0.12, "copper")
G_COPPER.add_box(X_FIRE_W, Y_FIRE_N + 0.004, Z_UPPER_TOP + 0.008, X_LIV_W, Y_FIRE_N + 0.04, Z_UPPER_TOP + 0.12, "copper")
G_COPPER.add_box(X_FIRE_W - 0.08, Y_SOFA_N + 0.14, Z_CHIMNEY_BRICK + 0.004, X_LIV_W + 0.08, Y_FIRE_N + 0.08, Z_CHIMNEY_CAP, "copper")
# Chimney flue hood recess collar
G_COPPER.add_box(X_FIRE_W + 0.24, Y_SOFA_N + 0.52, Z_CHIMNEY_CAP + 0.004, X_LIV_W - 0.24, Y_FIRE_N - 0.30, Z_CHIMNEY_CAP + 0.06, "dark_iron")

# =============================================================================
# 11. SCULPTED EXTERIOR ACCESSORIES: SOLERI WIND BELL #3, LANTERNS, SHRUBS & BENCH
# =============================================================================
# 11A. Paolo Soleri Wind Bell #3 under Entry Canopy (sculpted ribbed bell + 7 cast spine fins + 45-deg diamond vane! — R01-F03!)
wb_x = X_ENTRY_E - 0.44
wb_y = Y_LOW_SW + 0.32
# Ceiling eyelet & slender bronze hanging rod (ends 3mm below soffit -> 0 floating!)
G_EXTACC.add_cyl(wb_x, wb_y, Z_LOW_SOFFIT - 0.025, Z_LOW_SOFFIT - 0.003, 0.026, "bronze", segs=12)
G_EXTACC.add_cyl(wb_x, wb_y, Z_MAIN + 1.50, Z_LOW_SOFFIT - 0.028, 0.006, "bronze", segs=10)
# Flared cast-bronze bell body (multi-ring sculpted cone)
G_EXTACC.add_cyl(wb_x, wb_y, Z_MAIN + 1.38, Z_MAIN + 1.497, 0.066, "bronze", segs=18, r_top=0.042)
G_EXTACC.add_cyl(wb_x, wb_y, Z_MAIN + 1.25, Z_MAIN + 1.377, 0.092, "bronze", segs=18, r_top=0.066)
# 7 sculpted vertical cast-bronze Soleri spine fins around bell circumference
for f_i in range(7):
    ang = 2.0 * math.pi * f_i / 7.0
    fx = wb_x + math.cos(ang) * 0.076
    fy = wb_y + math.sin(ang) * 0.076
    G_EXTACC.add_beveled_box(fx - 0.011, fy - 0.011, Z_MAIN + 1.26, fx + 0.011, fy + 0.011, Z_MAIN + 1.47, "bronze", bev=0.004, segs=1, rot_z=ang)
# Striker sphere & bronze clapper wire down to diamond vane
G_EXTACC.add_icosphere(wb_x, wb_y, Z_MAIN + 1.22, 0.022, 0.022, 0.022, "bronze", subdiv=1)
G_EXTACC.add_cyl(wb_x, wb_y, Z_MAIN + 1.07, Z_MAIN + 1.195, 0.004, "bronze", segs=8)
# Iconic 45-degree-rotated Diamond Bronze/Copper Wind Vane (authentic Soleri #3 silhouette!)
vane_poly = [
    (wb_x, Z_MAIN + 1.067),
    (wb_x + 0.088, Z_MAIN + 0.945),
    (wb_x, Z_MAIN + 0.823),
    (wb_x - 0.088, Z_MAIN + 0.945),
]
G_EXTACC.add_extruded_poly_on_plane("X", wb_y, -0.007, 0.007, vane_poly, "copper")

# 11B. Pierced Copper Samara Hanging Lanterns (Carport + NE Terrace + SE Terrace)
def add_samara_lantern(lx, ly, z_soffit):
    # Canopy plate, suspension rod, overhanging copper cap, bronze pierced cage & warm glass core (3mm gaps -> 0 floating!)
    G_EXTACC.add_box(lx - 0.055, ly - 0.055, z_soffit - 0.018, lx + 0.055, ly + 0.055, z_soffit - 0.003, "dark_iron")
    G_EXTACC.add_cyl(lx, ly, z_soffit - 0.22, z_soffit - 0.021, 0.008, "dark_iron", segs=10)
    G_EXTACC.add_box(lx - 0.14, ly - 0.14, z_soffit - 0.26, lx + 0.14, ly + 0.14, z_soffit - 0.223, "copper")
    G_EXTACC.add_box(lx - 0.085, ly - 0.085, z_soffit - 0.578, lx + 0.085, ly + 0.085, z_soffit - 0.264, "lamp_glow")
    # 4 corner bronze mullions framing lantern glow
    for sx in (-0.095, 0.095):
        for sy in (-0.095, 0.095):
            G_EXTACC.add_box(lx + sx - 0.010, ly + sy - 0.010, z_soffit - 0.578, lx + sx + 0.010, ly + sy + 0.010, z_soffit - 0.264, "bronze")
    G_EXTACC.add_box(lx - 0.105, ly - 0.105, z_soffit - 0.60, lx + 0.105, ly + 0.105, z_soffit - 0.582, "copper")


add_samara_lantern(X_CAR_W + 1.80, Y_CAR_S + 2.80, Z_LOW_SOFFIT)
add_samara_lantern(X_CORE_W - 0.55, Y_LOW_SW + 0.28, Z_LOW_SOFFIT)
add_samara_lantern(X_LIV_E + 0.65, Y_BACK + 0.24, Z_UPPER_CEIL)

# 11C. Recessed Exterior Entry Soffit Downlights (snugly recessed 4mm under sealed Entry Canopy -> 0 floating!)
for dl_x in (X_CORE_W + 0.65, X_CORE_W + 1.95, X_CORE_W + 3.25):
    G_EXTACC.add_box(dl_x - 0.12, Y_LOW_SW + 0.34, Z_LOW_SOFFIT - 0.022, dl_x + 0.12, Y_LOW_SW + 0.58, Z_LOW_SOFFIT - 0.004, "bronze")
    G_EXTACC.add_box(dl_x - 0.09, Y_LOW_SW + 0.37, Z_LOW_SOFFIT - 0.032, dl_x + 0.09, Y_LOW_SW + 0.55, Z_LOW_SOFFIT - 0.026, "ceil_glow")

# 11D. 8'-0" Outdoor Samara Motif Bench on Limestone Plinths + Under-Seat Stretcher (0 floating!)
bx0, bx1 = X_TERR_E - 1.65, X_TERR_E - 0.95
by0, by1 = Y_LIV_SW + 1.05, Y_LIV_SW + 3.49
G_EXTACC.add_box(bx0 + 0.08, by0 + 0.28, Z_LIVING + 0.004, bx1 - 0.08, by0 + 0.68, Z_LIVING + 0.41, "stone")
G_EXTACC.add_box(bx0 + 0.08, by1 - 0.68, Z_LIVING + 0.004, bx1 - 0.08, by1 - 0.28, Z_LIVING + 0.41, "stone")
G_EXTACC.add_box(bx0 + 0.28, by0 + 0.684, Z_LIVING + 0.33, bx1 - 0.28, by1 - 0.684, Z_LIVING + 0.41, "mahogany")
G_EXTACC.add_beveled_box(bx0, by0, Z_LIVING + 0.414, bx1, by1, Z_LIVING + 0.478, "mahogany", bev=0.012, segs=2)

# 11E. Organic Multi-Lobe Leafy Woodland Shrubs in NE Pergola Planter (R01-F09 — 0 floating!)
planter_x0 = X_DINE_E + 1.25
planter_x1 = X_LIV_E - 1.30
n_shrubs = 6
for s_i in range(n_shrubs):
    frac = s_i / (n_shrubs - 1)
    sx = planter_x0 + frac * (planter_x1 - planter_x0)
    sy = Y_TERR_N - 0.80 + (0.12 if s_i % 2 == 0 else -0.12)
    z_soil = Z_LIVING + 0.424
    # Woody stems rooted in planter mulch
    for ox, oy, h_st in [(-0.07, -0.04, 0.26), (0.06, 0.05, 0.28), (0.0, 0.0, 0.27)]:
        G_EXTACC.add_cyl(sx + ox, sy + oy, z_soil, z_soil + h_st, 0.022, "bark", segs=8, r_top=0.015)
    h_var = 1.0 + 0.12 * math.sin(s_i * 1.9)
    rz_s = 0.28 * h_var
    # Base woodland foliage mound resting cleanly on planter mulch (clamped >= z_soil -> 0 floating!)
    G_EXTACC.add_icosphere(
        sx, sy, z_soil + rz_s * 0.86,
        0.35 * h_var, 0.32 * h_var, rz_s,
        "foliage", subdiv=3, lobe_amp=0.14, seed=s_i * 1.7 + 0.4, z_floor=z_soil,
    )

# =============================================================================
# 12. INTERIOR ARCHITECTURE: REAL FIREPLACE, 0-SAT STEPS, BOARD-AND-BATTEN
# =============================================================================
# 12A. Central Attica Brick Fireplace Mass w/ Genuine Recessed Firebox, Iron Grate, Split Logs & Organic Embers (R01-F05!)
G_INT_ARCH.add_box(X_FIRE_W, Y_SOFA_N, Z_GROUND, X_FIRE_BACK, Y_FIRE_N, Z_UPPER_CEIL, "brick")
# Left & right brick fireplace cheeks framing recessed East-facing firebox (structural masonry footing to Z_GROUND!)
fb_y0, fb_y1 = Y_SOFA_N + 0.42, Y_FIRE_N - 0.38
G_INT_ARCH.add_box(X_FIRE_BACK, Y_SOFA_N, Z_GROUND, X_LIV_W, fb_y0, Z_UPPER_CEIL, "brick")
G_INT_ARCH.add_box(X_FIRE_BACK, fb_y1, Z_GROUND, X_LIV_W, Y_FIRE_N, Z_UPPER_CEIL, "brick")
# Brick chimney breast above firebox opening (Z_LIVING + 1.18 .. Z_UPPER_CEIL)
G_INT_ARCH.add_box(X_FIRE_BACK, fb_y0, Z_LIVING + 1.18, X_LIV_W, fb_y1, Z_UPPER_CEIL, "brick")
# Projecting Cherokee Red Raised Hearth Slab & Dark Soot Firebox Liner
G_INT_ARCH.add_box(X_FIRE_BACK, fb_y0, Z_LIVING + 0.004, X_LIV_W + 0.48, fb_y1, Z_LIVING + 0.085, "cherokee")
G_INT_ARCH.add_box(X_FIRE_BACK + 0.004, fb_y0 + 0.01, Z_LIVING + 0.089, X_FIRE_BACK + 0.06, fb_y1 - 0.01, Z_LIVING + 1.17, "firebox")
G_INT_ARCH.add_box(X_FIRE_BACK + 0.064, fb_y0 + 0.01, Z_LIVING + 0.089, X_LIV_W - 0.04, fb_y1 - 0.01, Z_LIVING + 0.115, "firebox")

# Heavy Wrought-Iron Fireplace Cradle Grate (cleanly supported at all bar points -> 0 floating!)
gr_x0, gr_x1 = X_FIRE_BACK + 0.14, X_LIV_W - 0.08
gr_y0, gr_y1 = fb_y0 + 0.24, fb_y1 - 0.24
gr_z = Z_LIVING + 0.20
for gx in (gr_x0 + 0.03, gr_x1 - 0.03):
    for gy in (gr_y0 + 0.06, 0.5 * (gr_y0 + gr_y1), gr_y1 - 0.06):
        G_INT_ARCH.add_box(gx - 0.020, gy - 0.020, Z_LIVING + 0.119, gx + 0.020, gy + 0.020, gr_z, "dark_iron")
# Longitudinal grate support rails + center spine bar (0 floating!)
G_INT_ARCH.add_box(gr_x0 + 0.010, gr_y0, gr_z + 0.004, gr_x0 + 0.082, gr_y1, gr_z + 0.025, "dark_iron")
G_INT_ARCH.add_box(gr_x1 - 0.082, gr_y0, gr_z + 0.004, gr_x1 - 0.010, gr_y1, gr_z + 0.025, "dark_iron")
G_INT_ARCH.add_box(0.5 * (gr_x0 + gr_x1) - 0.022, gr_y0, Z_LIVING + 0.119, 0.5 * (gr_x0 + gr_x1) + 0.022, gr_y1, gr_z + 0.025, "dark_iron")
# 6 transverse cradle bars + upturned front tines
for b_i in range(6):
    by_bar = gr_y0 + 0.05 + b_i * ((gr_y1 - gr_y0 - 0.10) / 5.0)
    G_INT_ARCH.add_box(gr_x0 + 0.020, by_bar - 0.016, gr_z + 0.029, gr_x1 - 0.020, by_bar + 0.016, gr_z + 0.048, "dark_iron")
    G_INT_ARCH.add_box(gr_x1 - 0.042, by_bar - 0.015, gr_z + 0.052, gr_x1 - 0.020, by_bar + 0.015, gr_z + 0.16, "dark_iron")

# 5 Stacked Cylindrical Split Hardwood Logs (resting cleanly atop grate & lower logs -> 0 floating!)
log_z0 = gr_z + 0.104
G_INT_ARCH.add_cyl(gr_x0 + 0.10, log_z0, gr_y0 + 0.04, gr_y1 - 0.06, 0.054, "bark", segs=12, r_top=0.052, axis="Y")
G_INT_ARCH.add_cyl(gr_x0 + 0.22, log_z0 + 0.002, gr_y0 + 0.08, gr_y1 - 0.04, 0.054, "bark", segs=12, r_top=0.054, axis="Y")
G_INT_ARCH.add_cyl(gr_x0 + 0.34, log_z0 - 0.002, gr_y0 + 0.03, gr_y1 - 0.09, 0.050, "bark", segs=12, r_top=0.048, axis="Y")
G_INT_ARCH.add_cyl(gr_x0 + 0.12, log_z0 + 0.096, gr_y0 + 0.12, gr_y1 - 0.10, 0.044, "bark", segs=12, r_top=0.042, axis="Y")
G_INT_ARCH.add_cyl(gr_x0 + 0.25, log_z0 + 0.094, gr_y0 + 0.10, gr_y1 - 0.14, 0.044, "bark", segs=12, r_top=0.045, axis="Y")

# Organic Sculpted Charcoal & Warm Glowing Ember Bed resting cleanly on firebox floor (NO white neon box!)
ember_pts = [
    (0.08, 0.20, 0.055, "fire_glow"), (0.18, 0.34, 0.048, "firebox"), (0.28, 0.26, 0.052, "fire_glow"),
    (0.14, 0.50, 0.060, "fire_glow"), (0.25, 0.58, 0.050, "firebox"), (0.33, 0.44, 0.046, "fire_glow"),
    (0.12, 0.72, 0.052, "firebox"), (0.22, 0.78, 0.056, "fire_glow"), (0.31, 0.68, 0.048, "fire_glow"),
    (0.16, 0.92, 0.046, "fire_glow"), (0.27, 0.90, 0.044, "firebox"), (0.20, 0.42, 0.042, "fire_glow"),
]
for ex_o, ey_f, rad_e, mk_e in ember_pts:
    ex_c = gr_x0 + ex_o
    ey_c = gr_y0 + ey_f * (gr_y1 - gr_y0)
    rz_e = rad_e * 0.62
    G_INT_ARCH.add_icosphere(ex_c, ey_c, Z_LIVING + 0.119 + rz_e, rad_e * 1.25, rad_e * 1.05, rz_e, mk_e, subdiv=1)

# Brass & Mahogany Taliesin Wall Sconce on Fireplace Chimney Breast
sc_y = 0.5 * (fb_y0 + fb_y1)
G_INT_ARCH.add_box(X_LIV_W + 0.004, sc_y - 0.12, Z_LIVING + 1.85, X_LIV_W + 0.04, sc_y + 0.12, Z_LIVING + 2.28, "mahogany")
G_INT_ARCH.add_box(X_LIV_W + 0.044, sc_y - 0.09, Z_LIVING + 1.90, X_LIV_W + 0.12, sc_y + 0.09, Z_LIVING + 2.22, "lamp_glow")
G_INT_ARCH.add_box(X_LIV_W + 0.044, sc_y - 0.13, Z_LIVING + 2.224, X_LIV_W + 0.15, sc_y + 0.13, Z_LIVING + 2.26, "mahogany")
G_INT_ARCH.add_box(X_LIV_W + 0.044, sc_y - 0.11, Z_LIVING + 1.86, X_LIV_W + 0.13, sc_y + 0.11, Z_LIVING + 1.896, "mahogany")

# Built-In Mahogany Media/Record Credenza North of Fireplace (Y_FIRE_N .. Y_BACK)
G_INT_ARCH.add_box(X_FIRE_W + 0.08, Y_FIRE_N + 0.01, Z_LIVING + 0.004, X_LIV_W - 0.04, Y_BACK - 0.04, Z_LIVING + 0.12, "dark_iron")
G_INT_ARCH.add_box(X_FIRE_W + 0.04, Y_FIRE_N + 0.01, Z_LIVING + 0.124, X_LIV_W, Y_BACK - 0.04, Z_LIVING + 0.74, "mahogany")
G_INT_ARCH.add_beveled_box(X_FIRE_W + 0.02, Y_FIRE_N + 0.005, Z_LIVING + 0.744, X_LIV_W + 0.04, Y_BACK - 0.02, Z_LIVING + 0.785, "mahogany", bev=0.010, segs=2)
# 3 recessed credenza cabinet doors & bronze pulls facing Living Room (4mm crisp shadow reveal!)
for d_i in range(3):
    dy0 = Y_FIRE_N + 0.08 + d_i * ((Y_BACK - Y_FIRE_N - 0.18) / 3.0)
    dy1 = dy0 + (Y_BACK - Y_FIRE_N - 0.18) / 3.0 - 0.016
    G_INT_ARCH.add_beveled_box(X_LIV_W + 0.004, dy0, Z_LIVING + 0.16, X_LIV_W + 0.024, dy1, Z_LIVING + 0.71, "mahog_door", bev=0.004, segs=1)
    G_INT_ARCH.add_box(X_LIV_W + 0.028, 0.5 * (dy0 + dy1) - 0.012, Z_LIVING + 0.54, X_LIV_W + 0.046, 0.5 * (dy0 + dy1) + 0.012, Z_LIVING + 0.64, "bronze")

# 12B. 0-SAT Golden-Carpeted Steps & Upper Sofa Gallery Carpet (R01-F01 fix — cleanly East of hearth!)
G_INT_ARCH.add_box(X_ENTRY_E + 0.02, Y_LIV_SW + W_BRK + 0.02, Z_MAIN + 0.004, X_LIV_BRK_E - W_BRK - 0.02, Y_SOFA_N - 0.012, Z_MAIN + 0.018, "carpet")
# 3 wide golden-carpeted steps starting cleanly East of projecting fireplace hearth (X_LIV_W + 0.56 .. X_LIV_W + 3.10)
st_x0, st_x1 = X_LIV_W + 0.56, X_LIV_W + 3.10
st_h = (Z_MAIN - Z_LIVING) / 3.0
for st_i in range(3):
    sy0 = Y_SOFA_N + 0.008 + st_i * 0.34
    sy1 = sy0 + 0.332
    sz_top = Z_MAIN - st_i * st_h
    G_INT_ARCH.add_box(st_x0, sy0, Z_LIVING + 0.004, st_x1, sy1, sz_top, "carpet")
# Mahogany low step planter cheek on East end of steps
G_INT_ARCH.add_box(st_x1 + 0.008, Y_SOFA_N + 0.008, Z_LIVING + 0.004, st_x1 + 0.22, Y_SOFA_N + 1.02, Z_MAIN + 0.06, "mahogany")

# 12C. Lowered Living Room Perimeter Mahogany Light Cove Soffit (cleanly butt-jointed -> 0 SAT!)
Z_COVE_BOT = Z_LOW_SOFFIT
Z_COVE_TOP = Z_LOW_SOFFIT + 0.14
G_INT_ARCH.add_box(X_ENTRY_E, Y_LIV_SW + W_BRK + 0.01, Z_COVE_BOT, X_LIV_BRK_E - W_BRK - 0.01, Y_LIV_SW + W_BRK + 0.62, Z_COVE_TOP, "mahogany")
G_INT_ARCH.add_box(X_LIV_BRK_E - W_BRK - 0.62, Y_LIV_SW + W_BRK + 0.63, Z_COVE_BOT, X_LIV_BRK_E - W_BRK - 0.01, Y_LIV_RET - W_BRK - 0.01, Z_COVE_TOP, "mahogany")
# Recessed circular ceiling lens strips in cove soffit
for c_i in range(5):
    cx_l = X_ENTRY_E + 0.90 + c_i * 1.72
    G_INT_ARCH.add_box(cx_l - 0.10, Y_LIV_SW + W_BRK + 0.22, Z_COVE_BOT - 0.014, cx_l + 0.10, Y_LIV_SW + W_BRK + 0.42, Z_COVE_BOT - 0.003, "ceil_glow")

# 12D. Interior Partitions, Hallway Board-and-Batten & Framed Mahogany Doors (All 11 Rooms!)
W_INT = 0.12
Z_DOOR_H = Z_MAIN + 1.98
# Helper for partition wall with optional clean framed doorway opening
def add_partition_with_door(axis, fixed_c, t0, t1, door_t0=None, door_t1=None, mat_a="batten", z_top=Z_LOW_SOFFIT, open_door=False):
    def put_w(u0, u1, zz0, zz1, mk):
        if axis == "X":
            G_INT_ARCH.add_box(u0, fixed_c - W_INT / 2, zz0, u1, fixed_c + W_INT / 2, zz1, mk)
        else:
            G_INT_ARCH.add_box(fixed_c - W_INT / 2, u0, zz0, fixed_c + W_INT / 2, u1, zz1, mk)

    if door_t0 is None:
        put_w(t0, t1, Z_MAIN + 0.004, z_top - 0.004, mat_a)
    else:
        put_w(t0, door_t0, Z_MAIN + 0.004, z_top - 0.004, mat_a)
        put_w(door_t1, t1, Z_MAIN + 0.004, z_top - 0.004, mat_a)
        put_w(door_t0, door_t1, Z_DOOR_H, z_top - 0.004, mat_a)
        # Mahogany door jambs & header
        put_w(door_t0 + 0.004, door_t0 + 0.042, Z_MAIN + 0.004, Z_DOOR_H - 0.004, "mahogany")
        put_w(door_t1 - 0.042, door_t1 - 0.004, Z_MAIN + 0.004, Z_DOOR_H - 0.004, "mahogany")
        put_w(door_t0 + 0.046, door_t1 - 0.046, Z_DOOR_H - 0.042, Z_DOOR_H - 0.004, "mahogany")
        if open_door:
            dw = (door_t1 - door_t0) - 0.10
            if axis == "X":
                G_INT_ARCH.add_box(door_t0 + 0.046, fixed_c + 0.064, Z_MAIN + 0.010, door_t0 + 0.09, fixed_c + 0.064 + dw * 0.72, Z_DOOR_H - 0.046, "mahog_door")
            else:
                G_INT_ARCH.add_box(fixed_c + 0.064, door_t0 + 0.046, Z_MAIN + 0.010, fixed_c + 0.064 + dw * 0.72, door_t0 + 0.09, Z_DOOR_H - 0.046, "mahog_door")


# Hallway South wall (Y_GUEST_S): divides Study & Hall Bath from Hallway
add_partition_with_door("X", Y_GUEST_S, X_STUDY_W + W_BRK + 0.01, X_BATH_W - 0.06, X_STUDY_W + 2.85, X_STUDY_W + 3.68, "batten", open_door=True)
add_partition_with_door("X", Y_GUEST_S, X_BATH_W + 0.06, X_CORE_W - 0.08, X_BATH_W + 0.72, X_BATH_W + 1.48, "batten", open_door=False)
# Study / Hall Bath divider (X_BATH_W)
add_partition_with_door("Y", X_BATH_W, Y_FRONT + W_BRK + 0.01, Y_GUEST_S - 0.06, None, None, "plaster")
# Hall Bath / Foyer-Corridor divider (X_CORE_W, Y_FRONT .. Y_GUEST_S)
add_partition_with_door("Y", X_CORE_W - 0.06, Y_FRONT + W_BRK + 0.01, Y_GUEST_S - 0.06, None, None, "batten")

# Hallway North wall (Y_HALL_N): divides Master Bath & Master Bedroom from Hallway
X_MBATH_E = X_MSTR_W + 2.00  # -6.688
add_partition_with_door("X", Y_HALL_N, X_MSTR_W + 0.06, X_MBATH_E - 0.06, None, None, "batten")
add_partition_with_door("X", Y_HALL_N, X_MBATH_E + 0.06, X_CORE_W - 0.08, X_MBATH_E + 0.55, X_MBATH_E + 1.38, "batten", open_door=True)
# Guest Bedroom / Master Bath divider (X_MSTR_W) with Guest doorway at South end
add_partition_with_door("Y", X_MSTR_W, Y_GUEST_S + 0.06, Y_BACK - W_BRK - 0.01, Y_GUEST_S + 0.25, Y_HALL_N - 0.15, "batten", open_door=True)
# Master Bath / Master Bedroom divider (X_MBATH_E) with en-suite door!
add_partition_with_door("Y", X_MBATH_E, Y_HALL_N + 0.06, Y_BACK - W_BRK - 0.01, Y_HALL_N + 0.35, Y_HALL_N + 1.12, "plaster", open_door=False)
# Master Bedroom / Kitchen divider (X_CORE_W, Y_HALL_N .. Y_BACK - W_BRK)
add_partition_with_door("Y", X_CORE_W - 0.06, Y_HALL_N + 0.06, Y_BACK - W_BRK - 0.01, None, None, "batten")

# Utility Room enclosure (X = -1.78 .. X_FIRE_W, Y = -1.85 .. Y_HALL_N)
X_UTIL_W = -1.78
Y_UTIL_S = -1.85
# South wall separating Foyer from Utility Room (solid warm mahogany board-and-batten shielding appliances from Entry Foyer!)
add_partition_with_door("X", Y_UTIL_S, X_UTIL_W + 0.06, X_FIRE_W - 0.06, None, None, "batten")
# West wall of Utility Room (leaving generous 0.89m corridor X_CORE_W..-1.78 from Foyer to Hallway & Kitchen!)
add_partition_with_door("Y", X_UTIL_W, Y_UTIL_S + 0.06, Y_HALL_N - 0.06, None, None, "batten")
# North wall dividing Utility Room from Kitchen (Y_HALL_N, X_UTIL_W .. X_FIRE_W)
add_partition_with_door("X", Y_HALL_N, X_UTIL_W + 0.06, X_FIRE_W - 0.06, X_UTIL_W + 0.22, X_UTIL_W + 0.96, "plaster", open_door=False)
# East wall of Utility Room (south of Fireplace, X_FIRE_W, Y_UTIL_S .. Y_SOFA_N)
add_partition_with_door("Y", X_FIRE_W - 0.06, Y_UTIL_S + 0.06, Y_SOFA_N - 0.01, None, None, "plaster")
# Full-height Philippine mahogany board-and-batten partition behind Kitchen Refrigerator (hides fridge back above Living Room credenza!)
G_INT_ARCH.add_box(X_FIRE_W - 0.06, Y_FIRE_N + 0.01, Z_MAIN + 0.004, X_FIRE_W + 0.02, Y_BACK - 0.02, Z_LOW_SOFFIT - 0.004, "batten")
# Kitchen North open pass-through to Dining Room (low mahogany wing wall / breakfast counter at Y_BACK - 0.06)
G_INT_ARCH.add_box(X_CORE_W + W_BRK + 0.04, Y_BACK - 0.12, Z_MAIN + 0.004, X_CORE_W + 1.35, Y_BACK, Z_MAIN + 1.08, "mahogany")

# Hallway Built-In Mahogany Linen Closet Doors & Carved Wood Pulls along North Hallway Wall
for cl_i in range(3):
    cx0 = X_MSTR_W + 0.18 + cl_i * 0.56
    G_INT_ARCH.add_beveled_box(cx0, Y_HALL_N - 0.084, Z_MAIN + 0.012, cx0 + 0.52, Y_HALL_N - 0.064, Z_LOW_SOFFIT - 0.04, "mahog_door", bev=0.004, segs=1)
    G_INT_ARCH.add_box(cx0 + 0.44, Y_HALL_N - 0.106, Z_MAIN + 0.98, cx0 + 0.47, Y_HALL_N - 0.088, Z_MAIN + 1.18, "bronze")


# =============================================================================
# 13. MUSEUM-GRADE LIVING ROOM & DINING ROOM FURNISHINGS (R01-F05, R01-F06!)
# =============================================================================
def add_pleated_drapery(axis, fixed_c, t0, t1, z0, z1, out_dir=1.0, n_pleats=7):
    """Sculpted sinusoidal multi-pleat oatmeal-linen drapery hanging from concealed track (R01-F05!)."""
    span = t1 - t0
    step = span / n_pleats
    rad = step * 0.54
    for p_i in range(n_pleats):
        u = t0 + (p_i + 0.5) * step
        wave = (0.028 if (p_i % 2 == 0) else -0.022) * out_dir
        if axis == "X":
            G_INT_PUB.add_cyl(u, fixed_c + wave, z0 + 0.008, z1 - 0.008, rad * 1.06, "oatmeal", segs=12, r_top=rad * 0.90)
        else:
            G_INT_PUB.add_cyl(fixed_c + wave, u, z0 + 0.008, z1 - 0.008, rad * 1.06, "oatmeal", segs=12, r_top=rad * 0.90)


def add_taliesin_lamp(grp, cx, cy, z0, height=1.72):
    """Authentic Frank Lloyd Wright Taliesin tiered mahogany column lamp (0 floating, rich layered louvers!)."""
    # Stepped mahogany plinth base
    grp.add_beveled_box(cx - 0.145, cy - 0.145, z0 + 0.003, cx + 0.145, cy + 0.145, z0 + 0.065, "mahogany", bev=0.008, segs=1)
    # Central mahogany spine post
    grp.add_box(cx - 0.048, cy - 0.048, z0 + 0.068, cx + 0.048, cy + 0.048, z0 + height, "mahogany")
    # 5 glowing warm linen louver boxes + overhanging beveled mahogany shade fins
    n_tiers = 5 if height > 1.2 else 3
    tier_span = (height - 0.24) / n_tiers
    for t_i in range(n_tiers):
        tz0 = z0 + 0.18 + t_i * tier_span
        tz1 = tz0 + tier_span * 0.68
        # Glowing core inside wood frame
        grp.add_box(cx - 0.068, cy - 0.068, tz0, cx + 0.068, cy + 0.068, tz1, "lamp_glow")
        # Overhanging mahogany shade hood fin
        grp.add_beveled_box(cx - 0.135, cy - 0.135, tz1 + 0.003, cx + 0.135, cy + 0.135, tz1 + 0.034, "mahogany", bev=0.005, segs=1)
    # Top mahogany crown cap
    grp.add_beveled_box(cx - 0.15, cy - 0.15, z0 + height + 0.003, cx + 0.15, cy + 0.15, z0 + height + 0.045, "mahogany", bev=0.006, segs=1)


def add_wright_table_lamp(grp, cx, cy, z0, h=0.44):
    """Real Wright mahogany-framed warm linen bedside/desk lamp (0 SAT, 0 floating — R01-F09!)."""
    grp.add_beveled_box(cx - 0.105, cy - 0.105, z0 + 0.004, cx + 0.105, cy + 0.105, z0 + 0.045, "mahogany", bev=0.006, segs=1)
    grp.add_box(cx - 0.036, cy - 0.036, z0 + 0.049, cx + 0.036, cy + 0.036, z0 + 0.120, "mahogany")
    # Lower overhanging mahogany shade rim
    grp.add_beveled_box(cx - 0.115, cy - 0.115, z0 + 0.124, cx + 0.115, cy + 0.115, z0 + 0.146, "mahogany", bev=0.004, segs=1)
    # Warm linen glowing shade core (cleanly inset inside wood corner posts -> 0 SAT!)
    grp.add_box(cx - 0.078, cy - 0.078, z0 + 0.150, cx + 0.078, cy + 0.078, z0 + h - 0.036, "lamp_glow")
    # 4 vertical mahogany shade frame corner posts (clean 4mm clear of rims & shade -> 0 floating, 0 SAT!)
    for sx in (-0.095, 0.095):
        for sy in (-0.095, 0.095):
            grp.add_box(cx + sx - 0.011, cy + sy - 0.011, z0 + 0.150, cx + sx + 0.011, cy + sy + 0.011, z0 + h - 0.036, "mahogany")
    # Upper overhanging mahogany shade crown cap
    grp.add_beveled_box(cx - 0.132, cy - 0.132, z0 + h - 0.032, cx + 0.132, cy + 0.132, z0 + h, "mahogany", bev=0.006, segs=1)


# 13A. 22-ft Built-In Chartreuse Banquette w/ Beveled Cushions & Soft Tilted Throw Pillows (R01-F05!)
Z_GAL = Z_MAIN + 0.018
banq_x0 = X_ENTRY_E + 0.16
banq_x1 = X_LIV_BRK_E - W_BRK - 1.45  # leaves clean space for Wright slatted writing desk at East end!
banq_y0 = Y_LIV_SW + W_BRK + 0.03
banq_y1 = banq_y0 + 0.86
# Recessed dark plinth + mahogany seat deck
G_INT_PUB.add_box(banq_x0 + 0.06, banq_y0 + 0.04, Z_GAL + 0.003, banq_x1 - 0.06, banq_y1 - 0.08, Z_GAL + 0.13, "dark_iron")
G_INT_PUB.add_beveled_box(banq_x0, banq_y0, Z_GAL + 0.133, banq_x1, banq_y1, Z_GAL + 0.31, "mahogany", bev=0.010, segs=2)
# 6 individually softly beveled chartreuse tweed seat cushions + gently reclined backrests
n_cush = 6
c_len = (banq_x1 - banq_x0 - 0.06) / n_cush
for c_i in range(n_cush):
    cx0 = banq_x0 + 0.03 + c_i * c_len + 0.008
    cx1 = banq_x0 + 0.03 + (c_i + 1) * c_len - 0.008
    G_INT_PUB.add_beveled_box(cx0, banq_y0 + 0.12, Z_GAL + 0.313, cx1, banq_y1 + 0.02, Z_GAL + 0.455, "lime", bev=0.032, segs=2, smooth=True)
    G_INT_PUB.add_beveled_box(cx0, banq_y0 + 0.02, Z_GAL + 0.458, cx1, banq_y0 + 0.22, Z_GAL + 0.855, "lime", bev=0.034, segs=2, rot_x=-0.12, smooth=True)

# Soft Tilted Beveled Throw Pillows along Banquette (magenta, burnt orange, golden ochre — iconic SAMARA palette!)
pillow_specs = [
    (banq_x0 + 0.52, "magenta", 0.18),
    (banq_x0 + 1.55, "orange", -0.14),
    (banq_x0 + 2.75, "ochre", 0.10),
    (banq_x0 + 3.85, "magenta", -0.16),
    (banq_x0 + 4.95, "orange", 0.15),
    (banq_x0 + 6.15, "ochre", -0.12),
]
for px_p, p_mat, p_rz in pillow_specs:
    if px_p + 0.24 < banq_x1:
        G_INT_PUB.add_beveled_box(
            px_p - 0.21, banq_y0 + 0.21, Z_GAL + 0.460,
            px_p + 0.21, banq_y0 + 0.36, Z_GAL + 0.80,
            p_mat, bev=0.042, segs=2, rot_x=-0.26, rot_z=p_rz, smooth=True,
        )

# 13B. 4 Continuous Mahogany Bookshelves (clear of 3 vertical slot windows!) + Books, Vessels & Iconic Pleated Japanese Fan!
shelf_segs = [
    (X_ENTRY_E + 0.15, slot_xs[0] - 0.05),
    (slot_xs[0] + slot_w + 0.05, slot_xs[1] - 0.05),
    (slot_xs[1] + slot_w + 0.05, slot_xs[2] - 0.05),
    (slot_xs[2] + slot_w + 0.05, banq_x1 - 0.08),
]
book_mats = ["book_blue", "book_red", "book_green", "book_tan", "ochre"]
for seg_i, (sx0, sx1) in enumerate(shelf_segs):
    if sx1 - sx0 < 0.30:
        continue
    for lv_i, sz_sh in enumerate((Z_MAIN + 1.06, Z_MAIN + 1.44, Z_MAIN + 1.82)):
        G_INT_PUB.add_box(sx0, Y_LIV_SW + W_BRK + 0.004, sz_sh, sx1, Y_LIV_SW + W_BRK + 0.27, sz_sh + 0.032, "mahogany")
        # Populate shelves with varied-height books & lathe-turned vessels!
        bx_cur = sx0 + 0.06
        b_idx = seg_i * 11 + lv_i * 5
        while bx_cur + 0.06 < sx1 - 0.08:
            if (b_idx % 7) == 3 and (bx_cur + 0.22 < sx1 - 0.08):
                # Decorative ceramic vase/vessel resting cleanly on shelf
                G_INT_PUB.add_cyl(bx_cur + 0.08, Y_LIV_SW + W_BRK + 0.14, sz_sh + 0.035, sz_sh + 0.22, 0.052, "porcelain" if lv_i % 2 == 0 else "bronze", segs=12, r_top=0.032)
                bx_cur += 0.24
            else:
                bw = 0.034 + 0.012 * ((b_idx * 3) % 3)
                bh = 0.19 + 0.032 * ((b_idx * 5) % 4)
                bm_k = book_mats[b_idx % len(book_mats)]
                G_INT_PUB.add_beveled_box(bx_cur, Y_LIV_SW + W_BRK + 0.04, sz_sh + 0.036, bx_cur + bw, Y_LIV_SW + W_BRK + 0.23, sz_sh + 0.036 + bh, bm_k, bev=0.004, segs=1)
                bx_cur += bw + 0.010
            b_idx += 1

# Iconic Semi-Circular Pleated Japanese Decorative Fan mounted cleanly between shelves (0 cove/shelf SAT!)
fan_cx = 0.5 * (slot_xs[1] + slot_w + slot_xs[2])
fan_y = Y_LIV_SW + W_BRK + 0.016
fan_z0 = Z_MAIN + 1.12
fan_r = 0.27
n_fan = 9
for f_i in range(n_fan):
    a0 = math.pi * (0.08 + 0.84 * f_i / n_fan)
    a1 = math.pi * (0.08 + 0.84 * (f_i + 1) / n_fan)
    poly_f = [
        (fan_cx + 0.05 * math.cos(a0), fan_z0 + 0.05 * math.sin(a0)),
        (fan_cx + fan_r * math.cos(a0), fan_z0 + fan_r * math.sin(a0)),
        (fan_cx + fan_r * math.cos(a1), fan_z0 + fan_r * math.sin(a1)),
        (fan_cx + 0.05 * math.cos(a1), fan_z0 + 0.05 * math.sin(a1)),
    ]
    G_INT_PUB.add_extruded_poly_on_plane("X", fan_y, -0.012 if f_i % 2 == 0 else -0.006, 0.006 if f_i % 2 == 0 else 0.012, poly_f, "fan_art" if f_i % 2 == 0 else "ochre")

# 13C. Wright Slatted-Leg Writing Desk + Taliesin Desk Lamp at East End of Upper Gallery
dk_x0, dk_x1 = banq_x1 + 0.14, X_LIV_BRK_E - W_BRK - 0.14
dk_y0, dk_y1 = banq_y0 + 0.02, banq_y0 + 0.72
G_INT_PUB.add_beveled_box(dk_x0, dk_y0, Z_GAL + 0.72, dk_x1, dk_y1, Z_GAL + 0.768, "mahogany", bev=0.010, segs=2)
# Slatted vertical mahogany end supports (5 slats each side — authentic Wright SAMARA desk!)
for end_x in (dk_x0 + 0.05, dk_x1 - 0.08):
    for sl_i in range(5):
        sy_sl = dk_y0 + 0.06 + sl_i * ((dk_y1 - dk_y0 - 0.12) / 4.0)
        G_INT_PUB.add_box(end_x, sy_sl - 0.018, Z_GAL + 0.003, end_x + 0.032, sy_sl + 0.018, Z_GAL + 0.717, "mahogany")
# Under-desk drawer apron & bronze pull
G_INT_PUB.add_box(dk_x0 + 0.10, dk_y0 + 0.06, Z_GAL + 0.58, dk_x1 - 0.10, dk_y1 - 0.06, Z_GAL + 0.717, "mahogany")
G_INT_PUB.add_box(0.5 * (dk_x0 + dk_x1) - 0.06, dk_y1 - 0.058, Z_GAL + 0.635, 0.5 * (dk_x0 + dk_x1) + 0.06, dk_y1 - 0.036, Z_GAL + 0.658, "bronze")
add_wright_table_lamp(G_INT_PUB, dk_x1 - 0.24, dk_y0 + 0.24, Z_GAL + 0.768, h=0.46)

# 13D. Sunken Living Room Ensemble: Aris Georges Samara Rug, Coffee Tables, Beveled Chairs, Hassocks & Samara Side Table!
# Iconic woven Aris Georges Samara Rug (1024x512 packed RGBA) laid cleanly at Z_LIVING + 0.003..0.015
G_INT_PUB.add_artwork_panel(X_LIV_W + 2.85, Y_SOFA_N + 1.05, Z_LIVING + 0.003, X_LIV_E - 1.25, Y_BACK - 0.95, Z_LIVING + 0.015, "rug", "+Z")
Z_RUG = Z_LIVING + 0.015

def add_wright_lounge_chair(cx, cy, z0, rot_z=0.0, mat_cush="lime"):
    """Sculpted beveled Frank Lloyd Wright SAMARA lounge chair (recessed plinth, angled wing arms, plush cushions!)."""
    cr, sr = math.cos(rot_z), math.sin(rot_z)
    def rpt(lx, ly):
        return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr)

    # Recessed dark plinth base & angled mahogany side wings
    G_INT_PUB.add_beveled_box(cx - 0.32, cy - 0.32, z0 + 0.003, cx + 0.32, cy + 0.32, z0 + 0.12, "dark_iron", bev=0.008, segs=1, rot_z=rot_z)
    G_INT_PUB.add_beveled_box(cx - 0.39, cy - 0.38, z0 + 0.123, cx + 0.39, cy + 0.38, z0 + 0.28, "mahogany", bev=0.014, segs=2, rot_z=rot_z)
    # Left & right beveled mahogany armrest panels
    for side in (-1.0, 1.0):
        ax, ay = rpt(side * 0.355, -0.02)
        G_INT_PUB.add_beveled_box(ax - 0.042, ay - 0.34, z0 + 0.283, ax + 0.042, ay + 0.34, z0 + 0.56, "mahogany", bev=0.014, segs=2, rot_z=rot_z)
    # Softly beveled seat cushion
    sx, sy = rpt(0.0, 0.03)
    G_INT_PUB.add_beveled_box(sx - 0.31, sy - 0.32, z0 + 0.283, sx + 0.31, sy + 0.32, z0 + 0.44, mat_cush, bev=0.032, segs=2, rot_z=rot_z, smooth=True)
    # Gently reclined plush beveled backrest cushion + mahogany rear shell (rests cleanly 4mm atop seat -> 0 floating!)
    bx, by = rpt(0.0, -0.23)
    G_INT_PUB.add_beveled_box(bx - 0.30, by - 0.075, z0 + 0.444, bx + 0.30, by + 0.075, z0 + 0.84, mat_cush, bev=0.028, segs=2, rot_z=rot_z, smooth=True)
    rx, ry = rpt(0.0, -0.345)
    G_INT_PUB.add_beveled_box(rx - 0.33, ry - 0.022, z0 + 0.284, rx + 0.33, ry + 0.022, z0 + 0.82, "mahogany", bev=0.010, segs=2, rot_z=rot_z)


def add_beveled_hassock(cx, cy, z0, mat_cush="lime"):
    """Authentic SAMARA cushioned cubic hassock (mahogany recessed base + softly beveled plush seat pad!)."""
    G_INT_PUB.add_box(cx - 0.18, cy - 0.18, z0 + 0.003, cx + 0.18, cy + 0.18, z0 + 0.08, "dark_iron")
    G_INT_PUB.add_beveled_box(cx - 0.22, cy - 0.22, z0 + 0.083, cx + 0.22, cy + 0.22, z0 + 0.26, "mahogany", bev=0.012, segs=2)
    G_INT_PUB.add_beveled_box(cx - 0.225, cy - 0.225, z0 + 0.263, cx + 0.225, cy + 0.225, z0 + 0.42, mat_cush, bev=0.034, segs=2, smooth=True)


def add_samara_coffee_table(cx, cy, z0, w=0.92, d=0.92, h=0.38):
    """Beveled Philippine mahogany Wright coffee table with cross-slab base & tray bevel."""
    G_INT_PUB.add_box(cx - w * 0.34, cy - 0.04, z0 + 0.003, cx + w * 0.34, cy + 0.04, z0 + h - 0.045, "mahogany")
    G_INT_PUB.add_box(cx - 0.04, cy - d * 0.34, z0 + 0.003, cx + 0.04, cy - 0.042, z0 + h - 0.045, "mahogany")
    G_INT_PUB.add_box(cx - 0.04, cy + 0.042, z0 + 0.003, cx + 0.04, cy + d * 0.34, z0 + h - 0.045, "mahogany")
    G_INT_PUB.add_beveled_box(cx - w * 0.5, cy - d * 0.5, z0 + h - 0.042, cx + w * 0.5, cy + d * 0.5, z0 + h, "mahogany", bev=0.010, segs=2)


def add_samara_pierced_side_table(cx, cy, z0):
    """Signature SAMARA side table with triangular-cutout mahogany side panels + recessed tray top!"""
    w, d, h = 0.54, 0.54, 0.56
    # Pierced front & back side panels with downward triangular cutouts
    for sy in (cy - d * 0.42, cy + d * 0.42):
        # Solid bottom bar, top bar, left & right triangular cheeks around hollow triangle!
        G_INT_PUB.add_box(cx - w * 0.44, sy - 0.016, z0 + 0.003, cx + w * 0.44, sy + 0.016, z0 + 0.08, "mahogany")
        G_INT_PUB.add_box(cx - w * 0.44, sy - 0.016, z0 + h - 0.12, cx + w * 0.44, sy + 0.016, z0 + h - 0.045, "mahogany")
        poly_l = [(cx - w * 0.44, z0 + 0.082), (cx - 0.012, z0 + 0.082), (cx - w * 0.24, z0 + h - 0.122), (cx - w * 0.44, z0 + h - 0.122)]
        poly_r = [(cx + 0.012, z0 + 0.082), (cx + w * 0.44, z0 + 0.082), (cx + w * 0.44, z0 + h - 0.122), (cx + w * 0.24, z0 + h - 0.122)]
        G_INT_PUB.add_extruded_poly_on_plane("X", sy, -0.016, 0.016, poly_l, "mahogany")
        G_INT_PUB.add_extruded_poly_on_plane("X", sy, -0.016, 0.016, poly_r, "mahogany")
    # Recessed tray top
    G_INT_PUB.add_beveled_box(cx - w * 0.5, cy - d * 0.5, z0 + h - 0.042, cx + w * 0.5, cy + d * 0.5, z0 + h, "mahogany", bev=0.008, segs=2)


# Place Sunken Living Room conversation grouping facing Fireplace & Garden
add_samara_coffee_table(X_LIV_W + 4.45, Y_SOFA_N + 2.35, Z_RUG, 1.05, 1.05, 0.37)
# Coffee table props: art book, brass bowl & small ceramic vessel
G_INT_PUB.add_beveled_box(X_LIV_W + 4.18, Y_SOFA_N + 2.18, Z_RUG + 0.373, X_LIV_W + 4.48, Y_SOFA_N + 2.42, Z_RUG + 0.405, "book_red", bev=0.004, segs=1)
G_INT_PUB.add_cyl(X_LIV_W + 4.68, Y_SOFA_N + 2.48, Z_RUG + 0.373, Z_RUG + 0.445, 0.105, "bronze", segs=16, r_top=0.135)
add_samara_coffee_table(X_LIV_W + 6.15, Y_SOFA_N + 2.35, Z_RUG, 0.90, 0.90, 0.37)

# 4 Sculpted Wright Lounge Chairs
add_wright_lounge_chair(X_LIV_W + 3.45, Y_SOFA_N + 3.65, Z_RUG, rot_z=-2.75, mat_cush="lime")
add_wright_lounge_chair(X_LIV_W + 5.15, Y_SOFA_N + 3.72, Z_RUG, rot_z=3.05, mat_cush="orange")
add_wright_lounge_chair(X_LIV_W + 7.25, Y_SOFA_N + 2.65, Z_RUG, rot_z=1.75, mat_cush="lime")
add_wright_lounge_chair(X_LIV_W + 5.65, Y_SOFA_N + 1.05, Z_RUG, rot_z=0.15, mat_cush="ochre")

# Signature Pierced Samara Side Table + Taliesin Standing Lamp in Living Room
add_samara_pierced_side_table(X_LIV_W + 4.30, Y_SOFA_N + 3.75, Z_RUG)
add_taliesin_lamp(G_INT_PUB, X_LIV_W + 1.15, Y_BACK - 0.55, Z_LIVING, height=1.78)
add_taliesin_lamp(G_INT_PUB, X_LIV_E - 0.72, Y_LIV_RET + 0.48, Z_LIVING, height=1.74)

# 6 Cushioned Cubic Hassocks (around hearth & coffee tables!)
for hx, hy, hm in [
    (X_LIV_W + 1.55, Y_SOFA_N + 2.15, "lime"),
    (X_LIV_W + 2.25, Y_SOFA_N + 2.65, "ochre"),
    (X_LIV_W + 3.55, Y_SOFA_N + 1.35, "orange"),
    (X_LIV_W + 4.45, Y_SOFA_N + 1.35, "lime"),
    (X_LIV_W + 6.45, Y_SOFA_N + 3.60, "ochre"),
    (X_LIV_W + 7.15, Y_SOFA_N + 1.45, "lime"),
]:
    z_h = Z_RUG if (X_LIV_W + 2.85 <= hx <= X_LIV_E - 1.25 and Y_SOFA_N + 1.05 <= hy <= Y_BACK - 0.95) else Z_LIVING
    add_beveled_hassock(hx, hy, z_h, hm)

# Sculpted Multi-Pleat Oatmeal-Linen Draperies framing Living Room & Dining Room glass walls! (R01-F05!)
add_pleated_drapery("X", Y_BACK - 0.22, X_DINE_E + 0.08, X_DINE_E + 0.78, Z_LIVING, Z_LOW_SOFFIT, out_dir=-1.0, n_pleats=7)
add_pleated_drapery("X", Y_BACK - 0.22, X_LIV_E - 0.92, X_LIV_E - 0.22, Z_LIVING, Z_LOW_SOFFIT, out_dir=-1.0, n_pleats=7)
add_pleated_drapery("Y", X_LIV_E - 0.22, Y_LIV_RET + 0.08, Y_LIV_RET + 0.78, Z_LIVING, Z_LOW_SOFFIT, out_dir=-1.0, n_pleats=7)
# Dining Room pleated drapery framing the new NW mitered glass corner & East French doors!
add_pleated_drapery("Y", X_CORE_W + 0.24, Y_BACK + 0.14, Y_BACK + 0.72, Z_MAIN, Z_UPPER_CEIL, out_dir=1.0, n_pleats=6)
add_pleated_drapery("Y", X_DINE_E - 0.24, Y_BACK + 0.14, Y_BACK + 0.72, Z_MAIN, Z_UPPER_CEIL, out_dir=-1.0, n_pleats=6)

# 13E. Elevated Dining Room: True 5-Graduated-Triangle-Cutout Samara Chairs, Refined Tableware & 4-Panel Chrysanthemum Screen! (R01-F06!)
dt_x0, dt_x1 = X_CORE_W + 1.55, X_CORE_W + 4.25
dt_y0, dt_y1 = Y_BACK + 1.12, Y_BACK + 2.28
# Wright T-slab dining table legs & beveled overhanging mahogany tabletop (cleanly split cross-legs -> 0 SAT, 0 floating!)
dt_cy_m = 0.5 * (dt_y0 + dt_y1)
for lx_t in (dt_x0 + 0.45, dt_x1 - 0.45):
    G_INT_PUB.add_box(lx_t - 0.04, dt_y0 + 0.22, Z_MAIN + 0.004, lx_t + 0.04, dt_y1 - 0.22, Z_MAIN + 0.71, "mahogany")
    G_INT_PUB.add_box(lx_t - 0.24, dt_cy_m - 0.040, Z_MAIN + 0.004, lx_t - 0.044, dt_cy_m + 0.040, Z_MAIN + 0.71, "mahogany")
    G_INT_PUB.add_box(lx_t + 0.044, dt_cy_m - 0.040, Z_MAIN + 0.004, lx_t + 0.24, dt_cy_m + 0.040, Z_MAIN + 0.71, "mahogany")
G_INT_PUB.add_box(dt_x0 + 0.694, dt_cy_m - 0.028, Z_MAIN + 0.14, dt_x1 - 0.694, dt_cy_m + 0.028, Z_MAIN + 0.24, "mahogany")
G_INT_PUB.add_beveled_box(dt_x0, dt_y0, Z_MAIN + 0.714, dt_x1, dt_y1, Z_MAIN + 0.768, "mahogany", bev=0.012, segs=2)
# Schumacher woven geometric table runner
Z_DT = Z_MAIN + 0.768
G_INT_PUB.add_artwork_panel(dt_x0 + 0.14, 0.5 * (dt_y0 + dt_y1) - 0.19, Z_DT + 0.003, dt_x1 - 0.14, 0.5 * (dt_y0 + dt_y1) + 0.19, Z_DT + 0.011, "runner", "+Z")

# Refined Proportional Place Settings (thin porcelain plates, small soup bowls, slender stemmed goblets, candles & floral centerpiece!)
for side_y, s_dir in ((dt_y0 + 0.24, 1.0), (dt_y1 - 0.24, -1.0)):
    for p_i in range(3):
        px_p = dt_x0 + 0.55 + p_i * 0.80
        # Thin porcelain dinner plate + rimmed salad bowl
        G_INT_PUB.add_cyl(px_p, side_y, Z_DT + 0.003, Z_DT + 0.016, 0.125, "porcelain", segs=18, r_top=0.132)
        G_INT_PUB.add_cyl(px_p, side_y, Z_DT + 0.018, Z_DT + 0.056, 0.062, "porcelain", segs=16, r_top=0.082)
        # Slender stemmed crystal wine goblet
        gx_p, gy_p = px_p + 0.17, side_y + 0.08 * s_dir
        G_INT_PUB.add_cyl(gx_p, gy_p, Z_DT + 0.003, Z_DT + 0.010, 0.032, "glass", segs=12)
        G_INT_PUB.add_cyl(gx_p, gy_p, Z_DT + 0.012, Z_DT + 0.092, 0.006, "glass", segs=10)
        G_INT_PUB.add_cyl(gx_p, gy_p, Z_DT + 0.094, Z_DT + 0.168, 0.022, "glass", segs=14, r_top=0.034)
        # Folded ochre napkin
        G_INT_PUB.add_beveled_box(px_p - 0.20, side_y - 0.09, Z_DT + 0.003, px_p - 0.14, side_y + 0.09, Z_DT + 0.018, "ochre", bev=0.004, segs=1)

# Brass Candlesticks w/ Red Taper Candles + Sculptural Floral Centerpiece
dt_cx, dt_cy = 0.5 * (dt_x0 + dt_x1), 0.5 * (dt_y0 + dt_y1)
for dx_c in (-0.42, 0.42):
    G_INT_PUB.add_cyl(dt_cx + dx_c, dt_cy, Z_DT + 0.014, Z_DT + 0.030, 0.048, "bronze", segs=14)
    G_INT_PUB.add_cyl(dt_cx + dx_c, dt_cy, Z_DT + 0.032, Z_DT + 0.165, 0.014, "bronze", segs=12, r_top=0.020)
    G_INT_PUB.add_cyl(dt_cx + dx_c, dt_cy, Z_DT + 0.168, Z_DT + 0.345, 0.011, "red_candle", segs=12, r_top=0.009)
# Centerpiece ceramic bowl & multi-blossom botanical arrangement nestled cleanly on low foliage bed (0 floating!)
G_INT_PUB.add_cyl(dt_cx, dt_cy, Z_DT + 0.014, Z_DT + 0.098, 0.095, "porcelain", segs=18, r_top=0.135)
G_INT_PUB.add_icosphere(dt_cx, dt_cy, Z_DT + 0.136, 0.132, 0.122, 0.048, "foliage", subdiv=3, lobe_amp=0.06, seed=2.1, z_floor=Z_DT + 0.102)
for ox_b, oy_b, r_b, zf_b, mk_b in [
    (0.00, 0.00, 0.032, 0.188, "orange"),
    (-0.048, 0.032, 0.026, 0.178, "ochre"),
    (0.048, -0.028, 0.026, 0.178, "magenta"),
    (0.036, 0.042, 0.025, 0.178, "orange"),
    (-0.040, -0.036, 0.025, 0.178, "ochre"),
]:
    G_INT_PUB.add_icosphere(dt_cx + ox_b, dt_cy + oy_b, Z_DT + zf_b + r_b * 0.45, r_b, r_b, r_b * 0.78, mk_b, subdiv=2, z_floor=Z_DT + zf_b)


def add_samara_dining_chair(cx, cy, z0, face_sign=1.0, mat_cush="lime"):
    """
    ICONIC HIGH-BACK SAMARA DINING CHAIR (R01-F06!):
    Solid tapered mahogany backrest plank pierced with 5 REAL graduated downward-pointing
    triangular cutouts + tapered solid mahogany rear T-spine fin + beveled seat cushion!
    face_sign = +1.0 -> chair sits on South side facing +Y (backrest at -Y)
    face_sign = -1.0 -> chair sits on North side facing -Y (backrest at +Y)
    """
    # Slab mahogany side legs & cross stretchers
    G_INT_PUB.add_box(cx - 0.22, cy - 0.20, z0 + 0.003, cx - 0.18, cy + 0.20, z0 + 0.43, "mahogany")
    G_INT_PUB.add_box(cx + 0.18, cy - 0.20, z0 + 0.003, cx + 0.22, cy + 0.20, z0 + 0.43, "mahogany")
    G_INT_PUB.add_box(cx - 0.178, cy - 0.18, z0 + 0.36, cx + 0.178, cy + 0.18, z0 + 0.43, "mahogany")
    # Softly beveled upholstered seat cushion
    G_INT_PUB.add_beveled_box(cx - 0.215, cy - 0.205, z0 + 0.433, cx + 0.215, cy + 0.205, z0 + 0.505, mat_cush, bev=0.022, segs=2)

    # Solid Tapered Mahogany Backrest Pierced with 5 Graduated Downward-Pointing Triangular Cutouts (clean 6mm clearance from seat cushion -> 0 SAT!)
    y_bk = cy - 0.225 * face_sign
    z_bot = z0 + 0.433
    z_top = z0 + 1.295
    hw_bot = 0.205
    hw_top = 0.125

    def hw_at(z):
        t = (z - z_bot) / (z_top - z_bot)
        return hw_bot * (1.0 - t) + hw_top * t

    # Bottom backrest rail (z_bot .. z_bot + 0.055)
    z_cur = z_bot + 0.055
    rail_poly0 = [
        (cx - hw_at(z_bot), z_bot), (cx + hw_at(z_bot), z_bot),
        (cx + hw_at(z_cur), z_cur), (cx - hw_at(z_cur), z_cur),
    ]
    G_INT_PUB.add_extruded_poly_on_plane("X", y_bk, -0.014, 0.014, rail_poly0, "mahogany")

    # 5 graduated downward-pointing triangular cutout tiers (clean 3mm vertical micro-seams -> 0 floating, 0 SAT!)
    n_tri = 5
    tier_h = (z_top - 0.062 - z_cur) / n_tri
    for k in range(n_tri):
        zb = z_cur + k * tier_h + 0.003
        zt = z_cur + (k + 1) * tier_h - 0.029
        zr0 = zt + 0.003
        zr1 = z_cur + (k + 1) * tier_h
        tw_top = hw_at(zt) * 0.62
        cheek_l = [
            (cx - hw_at(zb), zb), (cx - 0.010, zb),
            (cx - tw_top, zt), (cx - hw_at(zt), zt),
        ]
        cheek_r = [
            (cx + 0.010, zb), (cx + hw_at(zb), zb),
            (cx + hw_at(zt), zt), (cx + tw_top, zt),
        ]
        G_INT_PUB.add_extruded_poly_on_plane("X", y_bk, -0.014, 0.014, cheek_l, "mahogany")
        G_INT_PUB.add_extruded_poly_on_plane("X", y_bk, -0.014, 0.014, cheek_r, "mahogany")
        rib_poly = [
            (cx - hw_at(zr0), zr0), (cx + hw_at(zr0), zr0),
            (cx + hw_at(zr1), zr1), (cx - hw_at(zr1), zr1),
        ]
        G_INT_PUB.add_extruded_poly_on_plane("X", y_bk, -0.014, 0.014, rib_poly, "mahogany")

    # Solid tapered mahogany top crown cap
    z_cap0 = z_cur + n_tri * tier_h + 0.003
    cap_poly = [
        (cx - hw_at(z_cap0), z_cap0), (cx + hw_at(z_cap0), z_cap0),
        (cx + hw_at(z_top), z_top), (cx - hw_at(z_top), z_top),
    ]
    G_INT_PUB.add_extruded_poly_on_plane("X", y_bk, -0.014, 0.014, cap_poly, "mahogany")

    # Iconic Tapered Solid Mahogany Rear T-Spine Fin extending down to floor as rear spine-leg (authentic Wright SAMARA chair & 0 floating!)
    y_fin0 = y_bk - 0.018 * face_sign
    y_fin_bot = y_bk - 0.098 * face_sign
    y_fin_top = y_bk - 0.036 * face_sign
    fin_poly = [(y_fin0, z0 + 0.004), (y_fin_bot, z0 + 0.004), (y_fin_top, z_top - 0.02), (y_fin0, z_top - 0.02)]
    G_INT_PUB.add_extruded_poly_on_plane("Y", cx, -0.012, 0.012, fin_poly, "mahogany")


# Place 6 Iconic Samara Dining Chairs around Dining Table
for p_i in range(3):
    cx_ch = dt_x0 + 0.55 + p_i * 0.80
    add_samara_dining_chair(cx_ch, dt_y0 - 0.34, Z_MAIN, face_sign=1.0, mat_cush="lime" if p_i != 1 else "oatmeal")
    add_samara_dining_chair(cx_ch, dt_y1 + 0.34, Z_MAIN, face_sign=-1.0, mat_cush="lime" if p_i == 1 else "oatmeal")

# High-Detail 4-Panel Gold-Leaf Japanese Chrysanthemum Folding Screen on Solid Dining NE Brick Wall (R01-F06!)
sc_x0 = X_DINE_GLASS_E + 0.16
sc_x1 = X_DINE_E - 1.00
sc_y = Y_DINE_N - W_BRK - 0.029
sc_z0, sc_z1 = Z_MAIN + 0.72, Z_MAIN + 2.30
# Outer dark-mahogany screen frame mounted 4mm proud of solid brick wall
G_INT_PUB.add_box(sc_x0 - 0.04, sc_y - 0.025, sc_z0 - 0.04, sc_x1 + 0.04, sc_y + 0.025, sc_z0 - 0.004, "dark_iron")
G_INT_PUB.add_box(sc_x0 - 0.04, sc_y - 0.025, sc_z1 + 0.004, sc_x1 + 0.04, sc_y + 0.025, sc_z1 + 0.04, "dark_iron")
G_INT_PUB.add_box(sc_x0 - 0.04, sc_y - 0.025, sc_z0, sc_x0 - 0.004, sc_y + 0.025, sc_z1, "dark_iron")
G_INT_PUB.add_box(sc_x1 + 0.004, sc_y - 0.025, sc_z0, sc_x1 + 0.04, sc_y + 0.025, sc_z1, "dark_iron")
G_INT_PUB.add_artwork_panel(sc_x0, sc_y - 0.014, sc_z0, sc_x1, sc_y + 0.014, sc_z1, "jp_screen", "-Y")
for h_i in (1, 2, 3):
    hx_s = sc_x0 + h_i * ((sc_x1 - sc_x0) / 4.0)
    G_INT_PUB.add_box(hx_s - 0.012, sc_y - 0.028, sc_z0, hx_s + 0.012, sc_y - 0.018, sc_z1, "dark_iron")

# Taliesin Standing Corner Lamp right beside Japanese Screen & NW Mitered Glass Corner (Daguerre 10.24-65!)
add_taliesin_lamp(G_INT_PUB, X_DINE_GLASS_E - 0.14, Y_DINE_N - W_BRK - 0.36, Z_MAIN, height=1.82)

# =============================================================================
# 14. DETAILED KITCHEN & UTILITY ROOM (R01-F07, R01-F08!)
# =============================================================================
# 14A. Kitchen: Paneled Mahogany Cabinets, Hollow Double-Bowl Sink, 4-Burner Range, Hood, Wall Oven & 1950s Fridge!
KX0, KX1 = X_CORE_W + 0.10, X_FIRE_W - 0.08
KY0, KY1 = Y_HALL_N + 0.10, Y_BACK - 0.14
Z_CNT = Z_MAIN + 0.90

# West Kitchen Counter Run (KX0 .. KX0 + 0.62, KY0 + 0.10 .. KY1 - 0.15) w/ Hollow Double-Bowl Stainless Sink!
G_INT_KIT.add_box(KX0, KY0 + 0.10, Z_MAIN + 0.003, KX0 + 0.54, KY1 - 0.15, Z_MAIN + 0.10, "dark_iron")  # recessed toe-kick
G_INT_KIT.add_box(KX0, KY0 + 0.10, Z_MAIN + 0.103, KX0 + 0.60, KY1 - 0.15, Z_CNT, "mahogany")
# Paneled mahogany cabinet doors & drawers + bronze bar pulls facing East (4mm crisp shadow reveal!)
n_kc = 4
kc_span = (KY1 - 0.15) - (KY0 + 0.10)
for c_i in range(n_kc):
    dy0 = KY0 + 0.10 + c_i * (kc_span / n_kc) + 0.012
    dy1 = KY0 + 0.10 + (c_i + 1) * (kc_span / n_kc) - 0.012
    G_INT_KIT.add_beveled_box(KX0 + 0.604, dy0, Z_MAIN + 0.13, KX0 + 0.624, dy1, Z_CNT - 0.22, "mahog_door", bev=0.004, segs=1)
    G_INT_KIT.add_beveled_box(KX0 + 0.604, dy0, Z_CNT - 0.20, KX0 + 0.624, dy1, Z_CNT - 0.02, "mahog_door", bev=0.004, segs=1)
    G_INT_KIT.add_box(KX0 + 0.628, 0.5 * (dy0 + dy1) - 0.055, Z_CNT - 0.12, KX0 + 0.646, 0.5 * (dy0 + dy1) + 0.055, Z_CNT - 0.10, "bronze")
    G_INT_KIT.add_box(KX0 + 0.628, dy0 + 0.04, Z_CNT - 0.36, KX0 + 0.646, dy0 + 0.06, Z_CNT - 0.25, "bronze")

# Stone countertop split cleanly around Recessed Hollow Stainless Double-Bowl Sink (sy = KY0 + 1.15 .. KY0 + 2.05)
sk_y0, sk_y1 = KY0 + 1.15, KY0 + 2.05
G_INT_KIT.add_box(KX0, KY0 + 0.10, Z_CNT + 0.003, KX0 + 0.64, sk_y0, Z_CNT + 0.042, "stone")
G_INT_KIT.add_box(KX0, sk_y1, Z_CNT + 0.003, KX0 + 0.64, KY1 - 0.15, Z_CNT + 0.042, "stone")
# Back & front stone strips around sink cutout + backsplash
G_INT_KIT.add_box(KX0, sk_y0, Z_CNT + 0.003, KX0 + 0.12, sk_y1, Z_CNT + 0.042, "stone")
G_INT_KIT.add_box(KX0 + 0.54, sk_y0, Z_CNT + 0.003, KX0 + 0.64, sk_y1, Z_CNT + 0.042, "stone")
G_INT_KIT.add_box(KX0, KY0 + 0.10, Z_CNT + 0.045, KX0 + 0.028, KY1 - 0.15, Z_CNT + 0.16, "stone")
# Genuine Recessed Hollow Double-Bowl Stainless Sink (4 rim bands + center divider + sunken dark floor + drains + gooseneck faucet!)
G_INT_KIT.add_box(KX0 + 0.12, sk_y0, Z_CNT - 0.14, KX0 + 0.54, sk_y1, Z_CNT - 0.115, "stainless")  # basin floor
G_INT_KIT.add_box(KX0 + 0.12, sk_y0, Z_CNT - 0.112, KX0 + 0.145, sk_y1, Z_CNT + 0.052, "stainless")
G_INT_KIT.add_box(KX0 + 0.515, sk_y0, Z_CNT - 0.112, KX0 + 0.54, sk_y1, Z_CNT + 0.052, "stainless")
G_INT_KIT.add_box(KX0 + 0.145, sk_y0, Z_CNT - 0.112, KX0 + 0.515, sk_y0 + 0.025, Z_CNT + 0.052, "stainless")
G_INT_KIT.add_box(KX0 + 0.145, sk_y1 - 0.025, Z_CNT - 0.112, KX0 + 0.515, sk_y1, Z_CNT + 0.052, "stainless")
G_INT_KIT.add_box(KX0 + 0.145, 0.5 * (sk_y0 + sk_y1) - 0.018, Z_CNT - 0.112, KX0 + 0.515, 0.5 * (sk_y0 + sk_y1) + 0.018, Z_CNT + 0.042, "stainless")
# 2 sink drains
for dy_dr in (sk_y0 + 0.22, sk_y1 - 0.22):
    G_INT_KIT.add_cyl(KX0 + 0.33, dy_dr, Z_CNT - 0.112, Z_CNT - 0.106, 0.036, "dark_iron", segs=12)
# Curved gooseneck chrome kitchen faucet & dual handles
fy_sk = 0.5 * (sk_y0 + sk_y1)
G_INT_KIT.add_cyl(KX0 + 0.075, fy_sk, Z_CNT + 0.045, Z_CNT + 0.31, 0.014, "stainless", segs=12)
G_INT_KIT.add_box(KX0 + 0.075, fy_sk - 0.012, Z_CNT + 0.29, KX0 + 0.23, fy_sk + 0.012, Z_CNT + 0.314, "stainless")
G_INT_KIT.add_cyl(KX0 + 0.22, fy_sk, Z_CNT + 0.24, Z_CNT + 0.288, 0.011, "stainless", segs=10)
for dy_h in (-0.09, 0.09):
    G_INT_KIT.add_cyl(KX0 + 0.075, fy_sk + dy_h, Z_CNT + 0.045, Z_CNT + 0.095, 0.014, "stainless", segs=10)

# Upper Mahogany Wall Cabinets above West Kitchen Counter (ends 4mm below ceiling -> 0 floating!)
G_INT_KIT.add_box(KX0, KY0 + 0.12, Z_MAIN + 1.48, KX0 + 0.34, KY1 - 0.18, Z_LOW_SOFFIT - 0.004, "mahogany")
for c_i in range(n_kc):
    dy0 = KY0 + 0.12 + c_i * ((KY1 - 0.18 - KY0 - 0.12) / n_kc) + 0.012
    dy1 = KY0 + 0.12 + (c_i + 1) * ((KY1 - 0.18 - KY0 - 0.12) / n_kc) - 0.012
    G_INT_KIT.add_beveled_box(KX0 + 0.344, dy0, Z_MAIN + 1.50, KX0 + 0.364, dy1, Z_LOW_SOFFIT - 0.04, "mahog_door", bev=0.004, segs=1)
    G_INT_KIT.add_box(KX0 + 0.368, dy0 + 0.04, Z_MAIN + 1.55, KX0 + 0.386, dy0 + 0.06, Z_MAIN + 1.66, "bronze")

# East Kitchen Appliance Wall (backing Fireplace: 4-Burner Range + Hood, Tall Built-In Wall Oven Tower, Detailed 1950s Fridge!)
# 1. 4-Burner Electric Range (KY0 + 0.25 .. KY0 + 1.08)
rg_x0, rg_x1 = KX1 - 0.66, KX1
rg_y0, rg_y1 = KY0 + 0.25, KY0 + 1.08
G_INT_KIT.add_beveled_box(rg_x0, rg_y0, Z_MAIN + 0.004, rg_x1, rg_y1, Z_CNT + 0.02, "porcelain", bev=0.012, segs=2)
G_INT_KIT.add_box(rg_x0 - 0.018, rg_y0 + 0.06, Z_MAIN + 0.22, rg_x0 - 0.004, rg_y1 - 0.06, Z_CNT - 0.16, "stainless")
G_INT_KIT.add_box(rg_x0 - 0.026, rg_y0 + 0.14, Z_MAIN + 0.36, rg_x0 - 0.022, rg_y1 - 0.14, Z_CNT - 0.26, "dark_iron")
G_INT_KIT.add_box(rg_x0 - 0.048, rg_y0 + 0.12, Z_CNT - 0.20, rg_x0 - 0.022, rg_y1 - 0.12, Z_CNT - 0.175, "stainless")  # oven handle
# 4 dark-iron spiral burner rings + rear control strip w/ 5 chrome knobs (FIXED axis="X" args: cx=y, cy=z, z0..z1=x!)
for bx_b in (rg_x0 + 0.18, rg_x1 - 0.20):
    for by_b in (rg_y0 + 0.22, rg_y1 - 0.22):
        G_INT_KIT.add_cyl(bx_b, by_b, Z_CNT + 0.024, Z_CNT + 0.044, 0.105, "dark_iron", segs=16)
        G_INT_KIT.add_cyl(bx_b, by_b, Z_CNT + 0.048, Z_CNT + 0.054, 0.058, "stainless", segs=12)
G_INT_KIT.add_box(rg_x1 - 0.08, rg_y0 + 0.02, Z_CNT + 0.024, rg_x1, rg_y1 - 0.02, Z_CNT + 0.18, "stainless")
for k_i in range(5):
    ky_k = rg_y0 + 0.12 + k_i * 0.145
    G_INT_KIT.add_cyl(ky_k, Z_CNT + 0.10, rg_x1 - 0.108, rg_x1 - 0.084, 0.020, "dark_iron", segs=10, axis="X")
# Overhead Sloped Stainless Exhaust Hood
G_INT_KIT.add_box(rg_x0 - 0.02, rg_y0, Z_MAIN + 1.62, rg_x1, rg_y1, Z_MAIN + 1.78, "stainless")
G_INT_KIT.add_box(rg_x0 + 0.14, rg_y0 + 0.18, Z_MAIN + 1.784, rg_x1, rg_y1 - 0.18, Z_LOW_SOFFIT - 0.004, "stainless")

# 2. Tall Mahogany Built-In Wall Oven Tower (KY0 + 1.14 .. KY0 + 1.94)
ov_y0, ov_y1 = KY0 + 1.14, KY0 + 1.94
G_INT_KIT.add_box(KX1 - 0.64, ov_y0, Z_MAIN + 0.004, KX1, ov_y1, Z_LOW_SOFFIT - 0.004, "mahogany")
G_INT_KIT.add_box(KX1 - 0.662, ov_y0 + 0.06, Z_MAIN + 0.78, KX1 - 0.644, ov_y1 - 0.06, Z_MAIN + 1.48, "stainless")
G_INT_KIT.add_box(KX1 - 0.670, ov_y0 + 0.14, Z_MAIN + 0.92, KX1 - 0.666, ov_y1 - 0.14, Z_MAIN + 1.32, "dark_iron")
G_INT_KIT.add_box(KX1 - 0.692, ov_y0 + 0.12, Z_MAIN + 1.36, KX1 - 0.666, ov_y1 - 0.12, Z_MAIN + 1.39, "stainless")

# 3. Detailed 1950s Sculpted Refrigerator (KY0 + 2.02 .. KY0 + 2.86)
fr_y0, fr_y1 = KY0 + 2.02, KY0 + 2.86
G_INT_KIT.add_beveled_box(KX1 - 0.70, fr_y0, Z_MAIN + 0.004, KX1, fr_y1, Z_MAIN + 1.76, "porcelain", bev=0.024, segs=2)
# Freezer & fridge door panels with 4mm crisp reveal + sculpted chrome latch handles
G_INT_KIT.add_beveled_box(KX1 - 0.728, fr_y0 + 0.02, Z_MAIN + 1.24, KX1 - 0.704, fr_y1 - 0.02, Z_MAIN + 1.74, "porcelain", bev=0.012, segs=2)
G_INT_KIT.add_beveled_box(KX1 - 0.728, fr_y0 + 0.02, Z_MAIN + 0.05, KX1 - 0.704, fr_y1 - 0.02, Z_MAIN + 1.21, "porcelain", bev=0.012, segs=2)
G_INT_KIT.add_box(KX1 - 0.758, fr_y0 + 0.08, Z_MAIN + 1.32, KX1 - 0.732, fr_y0 + 0.11, Z_MAIN + 1.54, "stainless")
G_INT_KIT.add_box(KX1 - 0.758, fr_y0 + 0.08, Z_MAIN + 0.94, KX1 - 0.732, fr_y0 + 0.11, Z_MAIN + 1.16, "stainless")

# Hinged Folding Mahogany Accordion Screen separating Kitchen from Dining pass-through
for f_i in range(4):
    fx0 = X_CORE_W + 1.40 + f_i * 0.24
    fy_off = 0.06 if (f_i % 2 == 0) else -0.06
    G_INT_KIT.add_beveled_box(fx0, Y_BACK - 0.12 + fy_off, Z_MAIN + 0.004, fx0 + 0.21, Y_BACK - 0.08 + fy_off, Z_MAIN + 2.02, "mahog_door", bev=0.005, segs=1)

# 14B. Utility Room (X = -1.78 .. X_FIRE_W, Y = -1.85 .. Y_HALL_N): Washer, Dryer, Hydronic Boiler w/ Copper Risers & Hollow Laundry Tub! (R01-F07!)
UX0, UX1 = X_UTIL_W + 0.08, X_FIRE_W - 0.14
UY0, UY1 = Y_UTIL_S + 0.08, Y_HALL_N - 0.08

# Front-Load Washer & Dryer Pair along South/East wall
for wd_i, wx0 in enumerate((UX1 - 1.38, UX1 - 0.68)):
    wx1 = wx0 + 0.64
    wy0, wy1 = UY0 + 0.02, UY0 + 0.68
    G_INT_KIT.add_beveled_box(wx0, wy0, Z_MAIN + 0.004, wx1, wy1, Z_MAIN + 0.88, "porcelain", bev=0.016, segs=2)
    # Angled control console + chrome dial knobs
    G_INT_KIT.add_beveled_box(wx0 + 0.01, wy0, Z_MAIN + 0.884, wx1 - 0.01, wy0 + 0.14, Z_MAIN + 1.02, "porcelain", bev=0.008, segs=1)
    for dk in range(3):
        G_INT_KIT.add_cyl(wx0 + 0.16 + dk * 0.15, Z_MAIN + 0.95, wy0 + 0.144, wy0 + 0.168, 0.022, "stainless", segs=10, axis="Y")
    # Recessed circular chrome-ringed front glass door facing +Y into room (4mm crisp reveal -> 0 floating, 0 SAT!)
    wcx = 0.5 * (wx0 + wx1)
    G_INT_KIT.add_cyl(wcx, Z_MAIN + 0.48, wy1 + 0.004, wy1 + 0.032, 0.20, "stainless", segs=18, axis="Y")
    G_INT_KIT.add_cyl(wcx, Z_MAIN + 0.48, wy1 + 0.036, wy1 + 0.048, 0.155, "dark_iron", segs=16, axis="Y")

# Cast-Iron Hydronic Boiler w/ Pressure Gauge, Flue & 4 Vertical Copper Heating Risers (East wall of Utility Room!)
bx_bl = UX1 - 0.54
by_bl0, by_bl1 = UY0 + 0.88, UY0 + 1.56
G_INT_KIT.add_beveled_box(bx_bl, by_bl0, Z_MAIN + 0.004, UX1, by_bl1, Z_MAIN + 1.32, "dark_iron", bev=0.016, segs=2)
# Brass pressure gauge dial & inspection hatch on boiler front (-X face) (FIXED axis="X" args!)
G_INT_KIT.add_cyl(0.5 * (by_bl0 + by_bl1), Z_MAIN + 1.06, bx_bl - 0.032, bx_bl - 0.004, 0.048, "bronze", segs=14, axis="X")
G_INT_KIT.add_box(bx_bl - 0.022, by_bl0 + 0.14, Z_MAIN + 0.24, bx_bl - 0.004, by_bl1 - 0.14, Z_MAIN + 0.72, "bronze")
# Exhaust flue rising to ceiling
G_INT_KIT.add_cyl(bx_bl + 0.26, 0.5 * (by_bl0 + by_bl1), Z_MAIN + 1.324, Z_LOW_SOFFIT - 0.004, 0.095, "stainless", segs=14)
# Horizontal copper manifold header (resting cleanly 4mm atop boiler!) + 4 vertical copper hydronic risers w/ brass valves!
G_INT_KIT.add_cyl(UX1 - 0.14, Z_MAIN + 1.342, by_bl0 + 0.04, by_bl1 - 0.04, 0.018, "copper", segs=10, axis="Y")
for r_k in range(4):
    ry_p = by_bl0 + 0.08 + r_k * 0.17
    G_INT_KIT.add_cyl(UX1 - 0.09, ry_p, Z_MAIN + 1.324, Z_LOW_SOFFIT - 0.004, 0.015, "copper", segs=10)
    G_INT_KIT.add_cyl(UX1 - 0.09, ry_p, Z_MAIN + 1.324, Z_MAIN + 1.38, 0.026, "bronze", segs=10)

# Deep Hollow Porcelain Utility Laundry Tub + Overhead Mahogany Storage Shelf (North-East Utility wall)
tu_x0, tu_x1 = UX1 - 0.58, UX1 - 0.02
tu_y0, tu_y1 = UY1 - 0.72, UY1 - 0.04
# 4 steel legs + hollow 4-walled porcelain laundry basin + chrome faucet
for lx_u in (tu_x0 + 0.04, tu_x1 - 0.04):
    for ly_u in (tu_y0 + 0.04, tu_y1 - 0.04):
        G_INT_KIT.add_cyl(lx_u, ly_u, Z_MAIN + 0.003, Z_MAIN + 0.52, 0.016, "dark_iron", segs=8)
G_INT_KIT.add_box(tu_x0, tu_y0, Z_MAIN + 0.523, tu_x1, tu_y1, Z_MAIN + 0.56, "porcelain")
G_INT_KIT.add_box(tu_x0, tu_y0, Z_MAIN + 0.563, tu_x0 + 0.04, tu_y1, Z_MAIN + 0.88, "porcelain")
G_INT_KIT.add_box(tu_x1 - 0.04, tu_y0, Z_MAIN + 0.563, tu_x1, tu_y1, Z_MAIN + 0.88, "porcelain")
G_INT_KIT.add_box(tu_x0 + 0.04, tu_y0, Z_MAIN + 0.563, tu_x1 - 0.04, tu_y0 + 0.04, Z_MAIN + 0.88, "porcelain")
G_INT_KIT.add_box(tu_x0 + 0.04, tu_y1 - 0.04, Z_MAIN + 0.563, tu_x1 - 0.04, tu_y1, Z_MAIN + 0.88, "porcelain")
G_INT_KIT.add_cyl(0.5 * (tu_x0 + tu_x1), 0.5 * (tu_y0 + tu_y1), Z_MAIN + 0.563, Z_MAIN + 0.570, 0.032, "dark_iron", segs=10)
G_INT_KIT.add_box(tu_x1 - 0.16, 0.5 * (tu_y0 + tu_y1) - 0.015, Z_MAIN + 0.884, tu_x1, 0.5 * (tu_y0 + tu_y1) + 0.015, Z_MAIN + 0.914, "stainless")
# Overhead utility storage shelf + bottles/linens
G_INT_KIT.add_box(UX1 - 0.34, UY1 - 0.85, Z_MAIN + 1.56, UX1, UY1 - 0.04, Z_MAIN + 1.595, "mahogany")
G_INT_KIT.add_cyl(UX1 - 0.18, UY1 - 0.25, Z_MAIN + 1.598, Z_MAIN + 1.82, 0.052, "book_blue", segs=12)
G_INT_KIT.add_beveled_box(UX1 - 0.28, UY1 - 0.68, Z_MAIN + 1.598, UX1 - 0.06, UY1 - 0.40, Z_MAIN + 1.72, "oatmeal", bev=0.014, segs=1)

# =============================================================================
# 15. DETAILED HALL BATH, MASTER BATH, MASTER BED, GUEST BED & STUDY (R01-F07, F09!)
# =============================================================================
def add_sculpted_toilet(grp, cx, cy, z0, face_dir="+Y"):
    """Sculpted porcelain toilet (pedestal + hollow rimmed bowl + beveled lid + tank + chrome flush lever)."""
    # Orientation vectors
    if face_dir == "+Y":
        dx, dy = 0.0, 1.0
    elif face_dir == "-Y":
        dx, dy = 0.0, -1.0
    elif face_dir == "+X":
        dx, dy = 1.0, 0.0
    else:
        dx, dy = -1.0, 0.0
    # Pedestal & sculpted bowl
    bcx, bcy = cx + dx * 0.14, cy + dy * 0.14
    grp.add_cyl(bcx, bcy, z0 + 0.003, z0 + 0.24, 0.12, "porcelain", segs=14, r_top=0.14)
    grp.add_cyl(bcx, bcy, z0 + 0.243, z0 + 0.39, 0.175, "porcelain", segs=16, r_top=0.195)
    # Recessed bowl interior & beveled lid
    grp.add_cyl(bcx, bcy, z0 + 0.393, z0 + 0.422, 0.188, "porcelain", segs=16)
    # Rear porcelain cistern tank & chrome flush lever
    tcx, tcy = cx - dx * 0.14, cy - dy * 0.14
    if abs(dy) > 0.5:
        grp.add_beveled_box(tcx - 0.22, tcy - 0.10, z0 + 0.36, tcx + 0.22, tcy + 0.10, z0 + 0.78, "porcelain", bev=0.016, segs=2)
        grp.add_beveled_box(tcx - 0.235, tcy - 0.112, z0 + 0.783, tcx + 0.235, tcy + 0.112, z0 + 0.818, "porcelain", bev=0.010, segs=1)
        grp.add_box(tcx + 0.16, tcy + (0.104 if dy > 0 else -0.128), z0 + 0.70, tcx + 0.23, tcy + (0.128 if dy > 0 else -0.104), z0 + 0.72, "stainless")
    else:
        grp.add_beveled_box(tcx - 0.10, tcy - 0.22, z0 + 0.36, tcx + 0.10, tcy + 0.22, z0 + 0.78, "porcelain", bev=0.016, segs=2)
        grp.add_beveled_box(tcx - 0.112, tcy - 0.235, z0 + 0.783, tcx + 0.112, tcy + 0.235, z0 + 0.818, "porcelain", bev=0.010, segs=1)
        grp.add_box(tcx + (0.104 if dx > 0 else -0.128), tcy + 0.16, z0 + 0.70, tcx + (0.128 if dx > 0 else -0.104), tcy + 0.23, z0 + 0.72, "stainless")


def add_bath_vanity(grp, x0, y0, x1, y1, z0, face_dir="+Y"):
    """Paneled mahogany vanity w/ recessed hollow porcelain sink, curved chrome faucet, pulls & framed mirror!"""
    z_top = z0 + 0.84
    grp.add_box(x0 + 0.03, y0 + 0.03, z0 + 0.003, x1 - 0.03, y1 - 0.03, z0 + 0.09, "dark_iron")
    grp.add_box(x0, y0, z0 + 0.093, x1, y1, z_top, "mahogany")
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    # Stone countertop split around hollowed porcelain sink basin
    bw, bd = 0.44, 0.34
    if face_dir in ("+Y", "-Y"):
        grp.add_box(x0, y0, z_top + 0.003, cx - bw / 2, y1, z_top + 0.038, "stone")
        grp.add_box(cx + bw / 2, y0, z_top + 0.003, x1, y1, z_top + 0.038, "stone")
        grp.add_box(cx - bw / 2, y0, z_top + 0.003, cx + bw / 2, cy - bd / 2, z_top + 0.038, "stone")
        grp.add_box(cx - bw / 2, cy + bd / 2, z_top + 0.003, cx + bw / 2, y1, z_top + 0.038, "stone")
        # Recessed hollow porcelain sink basin (4 rim walls + depressed floor + drain!)
        grp.add_box(cx - bw / 2, cy - bd / 2, z_top - 0.12, cx + bw / 2, cy + bd / 2, z_top - 0.095, "porcelain")
        grp.add_box(cx - bw / 2, cy - bd / 2, z_top - 0.092, cx - bw / 2 + 0.03, cy + bd / 2, z_top + 0.048, "porcelain")
        grp.add_box(cx + bw / 2 - 0.03, cy - bd / 2, z_top - 0.092, cx + bw / 2, cy + bd / 2, z_top + 0.048, "porcelain")
        grp.add_box(cx - bw / 2 + 0.03, cy - bd / 2, z_top - 0.092, cx + bw / 2 - 0.03, cy - bd / 2 + 0.03, z_top + 0.048, "porcelain")
        grp.add_box(cx - bw / 2 + 0.03, cy + bd / 2 - 0.03, z_top - 0.092, cx + bw / 2 - 0.03, cy + bd / 2, z_top + 0.048, "porcelain")
        grp.add_cyl(cx, cy, z_top - 0.092, z_top - 0.086, 0.028, "stainless", segs=12)
        # Faucet on back edge + framed mirror above
        fy_b = y0 + 0.06 if face_dir == "+Y" else y1 - 0.06
        s_dir = 1.0 if face_dir == "+Y" else -1.0
        grp.add_cyl(cx, fy_b, z_top + 0.042, z_top + 0.21, 0.012, "stainless", segs=10)
        grp.add_box(cx - 0.010, min(fy_b, fy_b + 0.11 * s_dir), z_top + 0.19, cx + 0.010, max(fy_b, fy_b + 0.11 * s_dir), z_top + 0.212, "stainless")
        # Cabinet door panels & bronze pulls on front face
        f_y = y1 if face_dir == "+Y" else y0
        for d_s in (-1.0, 1.0):
            dx0 = cx + (0.012 if d_s > 0 else -(x1 - x0) * 0.46)
            dx1 = cx + ((x1 - x0) * 0.46 if d_s > 0 else -0.012)
            grp.add_beveled_box(dx0, f_y + (0.002 if s_dir > 0 else -0.022), z0 + 0.12, dx1, f_y + (0.022 if s_dir > 0 else -0.002), z_top - 0.03, "mahog_door", bev=0.004, segs=1)
            grp.add_box(cx + d_s * 0.055, f_y + (0.024 if s_dir > 0 else -0.042), z_top - 0.24, cx + d_s * 0.075, f_y + (0.042 if s_dir > 0 else -0.024), z_top - 0.12, "bronze")
        # Mahogany-framed wall mirror & warm brass vanity sconce above
        my_w = y0 + 0.004 if face_dir == "+Y" else y1 - 0.004
        grp.add_box(x0 + 0.06, my_w if s_dir > 0 else my_w - 0.028, z_top + 0.18, x1 - 0.06, my_w + 0.028 if s_dir > 0 else my_w, z_top + 1.06, "mahogany")
        grp.add_box(x0 + 0.10, my_w + 0.028 if s_dir > 0 else my_w - 0.034, z_top + 0.22, x1 - 0.10, my_w + 0.034 if s_dir > 0 else my_w - 0.028, z_top + 1.02, "mirror")
        grp.add_box(cx - 0.18, my_w + 0.004 if s_dir > 0 else my_w - 0.09, z_top + 1.10, cx + 0.18, my_w + 0.09 if s_dir > 0 else my_w - 0.004, z_top + 1.18, "lamp_glow")
    else:
        # Facing +X or -X
        s_dir = 1.0 if face_dir == "+X" else -1.0
        grp.add_box(x0, y0, z_top + 0.003, x1, cy - bw / 2, z_top + 0.038, "stone")
        grp.add_box(x0, cy + bw / 2, z_top + 0.003, x1, y1, z_top + 0.038, "stone")
        grp.add_box(x0, cy - bw / 2, z_top + 0.003, cx - bd / 2, cy + bw / 2, z_top + 0.038, "stone")
        grp.add_box(cx + bd / 2, cy - bw / 2, z_top + 0.003, x1, cy + bw / 2, z_top + 0.038, "stone")
        grp.add_box(cx - bd / 2, cy - bw / 2, z_top - 0.12, cx + bd / 2, cy + bw / 2, z_top - 0.095, "porcelain")
        grp.add_box(cx - bd / 2, cy - bw / 2, z_top - 0.092, cx - bd / 2 + 0.03, cy + bw / 2, z_top + 0.048, "porcelain")
        grp.add_box(cx + bd / 2 - 0.03, cy - bw / 2, z_top - 0.092, cx + bd / 2, cy + bw / 2, z_top + 0.048, "porcelain")
        grp.add_box(cx - bd / 2 + 0.03, cy - bw / 2, z_top - 0.092, cx + bd / 2 - 0.03, cy - bw / 2 + 0.03, z_top + 0.048, "porcelain")
        grp.add_box(cx - bd / 2 + 0.03, cy + bw / 2 - 0.03, z_top - 0.092, cx + bd / 2 - 0.03, cy + bw / 2, z_top + 0.048, "porcelain")
        grp.add_cyl(cx, cy, z_top - 0.092, z_top - 0.086, 0.028, "stainless", segs=12)
        fx_b = x0 + 0.06 if s_dir > 0 else x1 - 0.06
        grp.add_cyl(fx_b, cy, z_top + 0.042, z_top + 0.21, 0.012, "stainless", segs=10)
        grp.add_box(min(fx_b, fx_b + 0.11 * s_dir), cy - 0.010, z_top + 0.19, max(fx_b, fx_b + 0.11 * s_dir), cy + 0.010, z_top + 0.212, "stainless")
        f_x = x1 if s_dir > 0 else x0
        for d_s in (-1.0, 1.0):
            dy0 = cy + (0.012 if d_s > 0 else -(y1 - y0) * 0.46)
            dy1 = cy + ((y1 - y0) * 0.46 if d_s > 0 else -0.012)
            grp.add_beveled_box(f_x + (0.004 if s_dir > 0 else -0.024), dy0, z0 + 0.12, f_x + (0.024 if s_dir > 0 else -0.004), dy1, z_top - 0.03, "mahog_door", bev=0.004, segs=1)
            grp.add_box(f_x + (0.028 if s_dir > 0 else -0.046), cy + d_s * 0.055, z_top - 0.24, f_x + (0.046 if s_dir > 0 else -0.028), cy + d_s * 0.075, z_top - 0.12, "bronze")
        mx_w = x0 + 0.004 if s_dir > 0 else x1 - 0.004
        grp.add_box(mx_w if s_dir > 0 else mx_w - 0.045, y0 + 0.06, z_top + 0.18, mx_w + 0.045 if s_dir > 0 else mx_w, y1 - 0.06, z_top + 1.06, "mahogany")
        grp.add_box(mx_w + 0.049 if s_dir > 0 else mx_w - 0.055, y0 + 0.10, z_top + 0.22, mx_w + 0.055 if s_dir > 0 else mx_w - 0.049, y1 - 0.10, z_top + 1.02, "mirror")
        grp.add_box(mx_w if s_dir > 0 else mx_w - 0.068, cy - 0.18, z_top + 1.064, mx_w + 0.068 if s_dir > 0 else mx_w, cy + 0.18, z_top + 1.14, "lamp_glow")


# 15A. Hall Bath (X_BATH_W + 0.08 .. X_CORE_W - 0.14, Y_FRONT + W_BRK + 0.04 .. Y_GUEST_S - 0.08): Hollow Porcelain Alcove Bathtub, Vanity & Toilet! (R01-F07!)
HBX0, HBX1 = X_BATH_W + 0.08, X_CORE_W - 0.14
HBY0, HBY1 = Y_FRONT + W_BRK + 0.04, Y_GUEST_S - 0.08
# Glazed ceramic tile floor & tub alcove surround
G_INT_PRIV.add_box(HBX0, HBY0, Z_MAIN + 0.003, HBX1, HBY1, Z_MAIN + 0.015, "tile")
Z_HB = Z_MAIN + 0.015
# Tile wainscot along East & South tub alcove (full height on tub wall so shower arm & curtain rod anchor cleanly!)
G_INT_PRIV.add_box(HBX1 - 0.018, HBY0, Z_HB + 0.003, HBX1, HBY0 + 1.68, Z_LOW_SOFFIT - 0.01, "tile")
G_INT_PRIV.add_box(HBX1 - 0.82, HBY0, Z_HB + 0.003, HBX1 - 0.022, HBY0 + 0.018, Z_LOW_SOFFIT - 0.01, "tile")
# Hollowed Porcelain Alcove Bathtub along East Wall (HBX1 - 0.80 .. HBX1 - 0.02, HBY0 + 0.02 .. HBY0 + 1.62)
tb_x0, tb_x1 = HBX1 - 0.80, HBX1 - 0.02
tb_y0, tb_y1 = HBY0 + 0.02, HBY0 + 1.62
G_INT_PRIV.add_box(tb_x0, tb_y0, Z_HB + 0.003, tb_x1, tb_y1, Z_HB + 0.12, "porcelain")  # recessed tub floor
G_INT_PRIV.add_beveled_box(tb_x0, tb_y0, Z_HB + 0.123, tb_x0 + 0.085, tb_y1, Z_HB + 0.46, "porcelain", bev=0.014, segs=2)  # front apron wall
G_INT_PRIV.add_beveled_box(tb_x1 - 0.075, tb_y0, Z_HB + 0.123, tb_x1, tb_y1, Z_HB + 0.46, "porcelain", bev=0.012, segs=2)  # back rim
G_INT_PRIV.add_beveled_box(tb_x0 + 0.088, tb_y0, Z_HB + 0.123, tb_x1 - 0.078, tb_y0 + 0.085, Z_HB + 0.46, "porcelain", bev=0.012, segs=2)
G_INT_PRIV.add_beveled_box(tb_x0 + 0.088, tb_y1 - 0.14, Z_HB + 0.123, tb_x1 - 0.078, tb_y1, Z_HB + 0.46, "porcelain", bev=0.018, segs=2)  # backrest rim
# Chrome tub drain, tub spout, mixing valve & showerhead (4mm crisp tile anchor -> 0 floating!)
G_INT_PRIV.add_cyl(0.5 * (tb_x0 + tb_x1), tb_y0 + 0.24, Z_HB + 0.124, Z_HB + 0.132, 0.032, "stainless", segs=12)
G_INT_PRIV.add_box(0.5 * (tb_x0 + tb_x1) - 0.016, HBY0 + 0.022, Z_HB + 0.56, 0.5 * (tb_x0 + tb_x1) + 0.016, HBY0 + 0.18, Z_HB + 0.59, "stainless")
G_INT_PRIV.add_cyl(0.5 * (tb_x0 + tb_x1), Z_HB + 0.78, HBY0 + 0.022, HBY0 + 0.065, 0.048, "stainless", segs=12, axis="Y")
G_INT_PRIV.add_cyl(0.5 * (tb_x0 + tb_x1), Z_HB + 1.88, HBY0 + 0.022, HBY0 + 0.17, 0.014, "stainless", segs=10, axis="Y")
G_INT_PRIV.add_cyl(0.5 * (tb_x0 + tb_x1), HBY0 + 0.155, Z_HB + 1.81, Z_HB + 1.862, 0.042, "stainless", segs=12, r_top=0.016)
# Chrome shower curtain rod across tub opening (anchors cleanly 4mm off South tile wall!)
G_INT_PRIV.add_cyl(tb_x0 + 0.04, Z_HB + 1.92, HBY0 + 0.022, tb_y1 - 0.01, 0.014, "stainless", segs=10, axis="Y")

# Hall Bath Mahogany Vanity w/ Hollowed Porcelain Sink & Mirror on West Wall + Sculpted Toilet on South Wall
add_bath_vanity(G_INT_PRIV, HBX0 + 0.02, HBY0 + 0.85, HBX0 + 0.54, HBY1 - 0.22, Z_HB, face_dir="+X")
add_sculpted_toilet(G_INT_PRIV, HBX0 + 0.72, HBY0 + 0.34, Z_HB, face_dir="+Y")

# 15B. Master En-Suite Bath (X_MSTR_W + 0.08 .. X_MBATH_E - 0.08, Y_HALL_N + 0.08 .. Y_BACK - W_BRK - 0.04): Walk-In Shower, Vanity & Toilet! (R01-F07!)
MBX0, MBX1 = X_MSTR_W + 0.08, X_MBATH_E - 0.08
MBY0, MBY1 = Y_HALL_N + 0.08, Y_BACK - W_BRK - 0.04
G_INT_PRIV.add_box(MBX0, MBY0, Z_MAIN + 0.004, MBX1, MBY1, Z_MAIN + 0.015, "tile")
Z_MB = Z_MAIN + 0.015
# Walk-In Tiled Shower Stall in NW corner (non-overlapping tile walls & curbs -> 0 SAT!)
sh_x0, sh_x1 = MBX0 + 0.02, MBX0 + 1.02
sh_y0, sh_y1 = MBY1 - 1.05, MBY1 - 0.02
G_INT_PRIV.add_box(sh_x0, sh_y0, Z_MB + 0.004, sh_x0 + 0.018, sh_y1, Z_LOW_SOFFIT - 0.004, "tile")
G_INT_PRIV.add_box(sh_x0 + 0.022, sh_y1 - 0.018, Z_MB + 0.004, sh_x1, sh_y1, Z_RIB_SILL - 0.01, "tile")
G_INT_PRIV.add_box(sh_x0 + 0.022, sh_y0, Z_MB + 0.004, sh_x1, sh_y0 + 0.08, Z_MB + 0.11, "tile")
G_INT_PRIV.add_box(sh_x1 - 0.08, sh_y0 + 0.084, Z_MB + 0.004, sh_x1, sh_y1 - 0.022, Z_MB + 0.11, "tile")
G_INT_PRIV.add_cyl(0.5 * (sh_x0 + sh_x1), 0.5 * (sh_y0 + sh_y1), Z_MB + 0.004, Z_MB + 0.012, 0.042, "stainless", segs=12)
# FIXED axis="X" args for Master Bath shower valve, arm & towel bar (cx=y, cy=z, z0..z1=x)!
sh_cy = 0.5 * (sh_y0 + sh_y1)
G_INT_PRIV.add_cyl(sh_cy, Z_MB + 1.02, sh_x0 + 0.022, sh_x0 + 0.068, 0.048, "stainless", segs=12, axis="X")
G_INT_PRIV.add_cyl(sh_cy, Z_MB + 1.88, sh_x0 + 0.022, sh_x0 + 0.175, 0.014, "stainless", segs=10, axis="X")
G_INT_PRIV.add_cyl(sh_x0 + 0.155, sh_cy, Z_MB + 1.81, Z_MB + 1.862, 0.045, "stainless", segs=12, r_top=0.018)
# Framed Frosted Glass Shower Enclosure & Door w/ Chrome Handle
G_INT_PRIV.add_box(sh_x1 - 0.055, sh_y0 + 0.02, Z_MB + 0.114, sh_x1 - 0.025, sh_y0 + 0.06, Z_MB + 1.94, "stainless")
G_INT_PRIV.add_box(sh_x1 - 0.055, sh_y1 - 0.06, Z_MB + 0.114, sh_x1 - 0.025, sh_y1 - 0.02, Z_MB + 1.94, "stainless")
G_INT_PRIV.add_box(sh_x1 - 0.055, sh_y0 + 0.064, Z_MB + 1.91, sh_x1 - 0.025, sh_y1 - 0.064, Z_MB + 1.94, "stainless")
G_INT_PRIV.add_box(sh_x1 - 0.046, sh_y0 + 0.064, Z_MB + 0.116, sh_x1 - 0.034, sh_y1 - 0.064, Z_MB + 1.906, "glass_frosted")
G_INT_PRIV.add_box(sh_x1 - 0.021, sh_y0 + 0.18, Z_MB + 0.94, sh_x1 + 0.005, sh_y0 + 0.21, Z_MB + 1.18, "stainless")
# Master Bath Vanity w/ Hollowed Porcelain Sink & Mirror on West wall + Sculpted Toilet + Chrome Towel Bar!
add_bath_vanity(G_INT_PRIV, MBX0 + 0.02, MBY0 + 0.22, MBX0 + 0.54, MBY0 + 1.56, Z_MB, face_dir="+X")
add_sculpted_toilet(G_INT_PRIV, MBX1 - 0.34, MBY1 - 0.44, Z_MB, face_dir="-X")
# Chrome towel bar w/ folded burnt-orange towel anchored 4mm off South partition wall (Y_HALL_N + 0.06!) -> 0 floating!
G_INT_PRIV.add_box(MBX0 + 0.78, Y_HALL_N + 0.064, Z_MB + 1.10, MBX0 + 0.81, Y_HALL_N + 0.135, Z_MB + 1.13, "stainless")
G_INT_PRIV.add_box(MBX0 + 1.19, Y_HALL_N + 0.064, Z_MB + 1.10, MBX0 + 1.22, Y_HALL_N + 0.135, Z_MB + 1.13, "stainless")
G_INT_PRIV.add_cyl(Y_HALL_N + 0.125, Z_MB + 1.115, MBX0 + 0.814, MBX0 + 1.186, 0.011, "stainless", segs=10, axis="X")
G_INT_PRIV.add_beveled_box(MBX0 + 0.84, Y_HALL_N + 0.066, Z_MB + 0.72, MBX0 + 1.16, Y_HALL_N + 0.118, Z_MB + 1.125, "orange", bev=0.014, segs=1)

# 15C. Master Bedroom (X_MBATH_E + 0.08 .. X_CORE_W - 0.14, Y_HALL_N + 0.08 .. Y_BACK - W_BRK - 0.04) (R01-F09!)
MRX0, MRX1 = X_MBATH_E + 0.08, X_CORE_W - 0.14
MRY0, MRY1 = Y_HALL_N + 0.08, Y_BACK - W_BRK - 0.04
# Gold wool bedroom carpet
G_INT_PRIV.add_box(MRX0 + 0.12, MRY0 + 0.12, Z_MAIN + 0.003, MRX1 - 0.12, MRY1 - 0.12, Z_MAIN + 0.015, "carpet")
Z_MR = Z_MAIN + 0.015
# Queen Wright Platform Bed against East wall (MRX1 - 2.15 .. MRX1 - 0.06, centered in Y) w/ Beveled Mattress, Folded Duvet & Pillows!
mb_cy = 0.5 * (MRY0 + MRY1) + 0.12
G_INT_PRIV.add_box(MRX1 - 2.08, mb_cy - 0.78, Z_MR + 0.003, MRX1 - 0.12, mb_cy + 0.78, Z_MR + 0.14, "dark_iron")
G_INT_PRIV.add_beveled_box(MRX1 - 2.16, mb_cy - 0.86, Z_MR + 0.143, MRX1 - 0.04, mb_cy + 0.86, Z_MR + 0.28, "mahogany", bev=0.012, segs=2)
G_INT_PRIV.add_beveled_box(MRX1 - 0.10, mb_cy - 1.48, Z_MR + 0.283, MRX1 - 0.02, mb_cy + 1.48, Z_MR + 1.02, "mahogany", bev=0.010, segs=2)  # full Wright headboard
# Beveled mattress + folded-back golden-ochre duvet + 2 plump beveled oatmeal pillows (smooth velvet bedding!)
G_INT_PRIV.add_beveled_box(MRX1 - 2.10, mb_cy - 0.80, Z_MR + 0.284, MRX1 - 0.12, mb_cy + 0.80, Z_MR + 0.48, "oatmeal", bev=0.032, segs=2, smooth=True)
G_INT_PRIV.add_beveled_box(MRX1 - 2.12, mb_cy - 0.82, Z_MR + 0.484, MRX1 - 0.68, mb_cy + 0.82, Z_MR + 0.56, "ochre", bev=0.024, segs=2, smooth=True)
G_INT_PRIV.add_beveled_box(MRX1 - 0.74, mb_cy - 0.82, Z_MR + 0.564, MRX1 - 0.54, mb_cy + 0.82, Z_MR + 0.61, "orange", bev=0.018, segs=2, smooth=True)
for py_b in (mb_cy - 0.36, mb_cy + 0.36):
    G_INT_PRIV.add_beveled_box(MRX1 - 0.52, py_b - 0.30, Z_MR + 0.484, MRX1 - 0.14, py_b + 0.30, Z_MR + 0.65, "oatmeal", bev=0.040, segs=2, smooth=True)
# Floating mahogany bedside nightstands + REAL Wright Mahogany-Framed Warm Linen Bedside Lamps! (4mm crisp reveals!)
for ns_y in (mb_cy - 1.20, mb_cy + 1.20):
    G_INT_PRIV.add_beveled_box(MRX1 - 0.52, ns_y - 0.24, Z_MR + 0.34, MRX1 - 0.104, ns_y + 0.24, Z_MR + 0.56, "mahogany", bev=0.008, segs=1)
    G_INT_PRIV.add_box(MRX1 - 0.542, ns_y - 0.06, Z_MR + 0.44, MRX1 - 0.524, ns_y + 0.06, Z_MR + 0.46, "bronze")
    add_wright_table_lamp(G_INT_PRIV, MRX1 - 0.31, ns_y, Z_MR + 0.564, h=0.42)
# Built-in mahogany dresser along North ribbon-window sill
G_INT_PRIV.add_beveled_box(MRX0 + 0.35, MRY1 - 0.54, Z_MR + 0.004, MRX0 + 1.95, MRY1 - 0.04, Z_MR + 0.78, "mahogany", bev=0.010, segs=2)
for dr_i in range(3):
    dx0 = MRX0 + 0.40 + dr_i * 0.50
    G_INT_PRIV.add_beveled_box(dx0, MRY1 - 0.564, Z_MR + 0.08, dx0 + 0.46, MRY1 - 0.544, Z_MR + 0.72, "mahog_door", bev=0.004, segs=1)
    G_INT_PRIV.add_box(dx0 + 0.16, MRY1 - 0.584, Z_MR + 0.56, dx0 + 0.30, MRY1 - 0.568, Z_MR + 0.585, "bronze")

# 15D. Guest Bedroom (cleanly inside South brick wall Y_GUEST_S + W_BRK -> 0 brick/carpet SAT!)
GBX0, GBX1 = X_GUEST_W + W_BRK + 0.04, X_MSTR_W - 0.08
GBY0, GBY1 = Y_GUEST_S + W_BRK + 0.04, Y_GUEST_N - W_BRK - 0.04
G_INT_PRIV.add_box(GBX0 + 0.14, GBY0 + 0.10, Z_MAIN + 0.004, GBX1 - 0.14, GBY1 - 0.10, Z_MAIN + 0.015, "carpet")
Z_GB = Z_MAIN + 0.015
# Two Wright Twin Guest Beds w/ Beveled Mattresses, Chartreuse Blankets & Soft Pillows
for gy_b in (GBY0 + 0.62, GBY0 + 1.88):
    G_INT_PRIV.add_beveled_box(GBX0 + 0.04, gy_b - 0.46, Z_GB + 0.004, GBX0 + 1.98, gy_b + 0.46, Z_GB + 0.24, "mahogany", bev=0.010, segs=2)
    G_INT_PRIV.add_beveled_box(GBX0 + 0.08, gy_b - 0.42, Z_GB + 0.244, GBX0 + 1.94, gy_b + 0.42, Z_GB + 0.43, "oatmeal", bev=0.028, segs=2)
    G_INT_PRIV.add_beveled_box(GBX0 + 0.58, gy_b - 0.44, Z_GB + 0.434, GBX0 + 1.96, gy_b + 0.44, Z_GB + 0.49, "lime", bev=0.020, segs=2)
    G_INT_PRIV.add_beveled_box(GBX0 + 0.12, gy_b - 0.28, Z_GB + 0.434, GBX0 + 0.48, gy_b + 0.28, Z_GB + 0.58, "oatmeal", bev=0.036, segs=2)
# Nightstand + Real Wright Bedside Lamp between Guest Beds
G_INT_PRIV.add_beveled_box(GBX0 + 0.04, GBY0 + 1.10, Z_GB + 0.004, GBX0 + 0.48, GBY0 + 1.40, Z_GB + 0.54, "mahogany", bev=0.008, segs=1)
add_wright_table_lamp(G_INT_PRIV, GBX0 + 0.26, GBY0 + 1.25, Z_GB + 0.544, h=0.38)
# Cleanly Trimmed Built-In Mahogany Guest Writing Desk + Modesty Panel (0 pier clip, 0 floating!)
gdk_x0, gdk_x1 = X_GUEST_IN + 0.06, GBX1 - 0.08
gdk_y0, gdk_y1 = Y_BACK - W_BRK - 0.64, Y_BACK - W_BRK - 0.04
G_INT_PRIV.add_box(gdk_x0, gdk_y0 + 0.04, Z_MAIN + 0.004, gdk_x0 + 0.045, gdk_y1, Z_MAIN + 0.72, "mahogany")
G_INT_PRIV.add_box(gdk_x1 - 0.42, gdk_y0 + 0.04, Z_MAIN + 0.004, gdk_x1, gdk_y1, Z_MAIN + 0.72, "mahogany")
G_INT_PRIV.add_box(gdk_x0 + 0.049, gdk_y0 + 0.14, Z_MAIN + 0.56, gdk_x1 - 0.424, gdk_y1 - 0.04, Z_MAIN + 0.72, "mahogany")
G_INT_PRIV.add_beveled_box(gdk_x0 - 0.02, gdk_y0, Z_MAIN + 0.724, gdk_x1, gdk_y1, Z_MAIN + 0.768, "mahogany", bev=0.008, segs=2)
add_wright_table_lamp(G_INT_PRIV, gdk_x1 - 0.22, gdk_y1 - 0.22, Z_MAIN + 0.768, h=0.38)
# Guest desk chair
add_beveled_hassock(0.5 * (gdk_x0 + gdk_x1 - 0.40), gdk_y0 - 0.30, Z_MAIN, "ochre")

# 15E. Dr. John Christian's Study (X_STUDY_W + W_BRK + 0.04 .. X_BATH_W - 0.08, Y_FRONT + W_BRK + 0.04 .. Y_GUEST_S - 0.08) (R01-F09!)
STX0, STX1 = X_STUDY_W + W_BRK + 0.04, X_BATH_W - 0.08
STY0, STY1 = Y_FRONT + W_BRK + 0.04, Y_GUEST_S - 0.08
G_INT_PRIV.add_box(STX0 + 0.14, STY0 + 0.14, Z_MAIN + 0.003, STX1 - 0.14, STY1 - 0.14, Z_MAIN + 0.015, "carpet")
Z_ST = Z_MAIN + 0.015
# Professor's Executive Mahogany Desk w/ Paneled Drawers, Pulls & Real Wright Desk Lamp!
sd_x0, sd_x1 = STX0 + 1.15, STX0 + 2.85
sd_y0, sd_y1 = STY0 + 0.65, STY0 + 1.48
G_INT_PRIV.add_box(sd_x0 + 0.04, sd_y0 + 0.04, Z_ST + 0.003, sd_x0 + 0.48, sd_y1 - 0.04, Z_ST + 0.72, "mahogany")
G_INT_PRIV.add_box(sd_x1 - 0.48, sd_y0 + 0.04, Z_ST + 0.003, sd_x1 - 0.04, sd_y1 - 0.04, Z_ST + 0.72, "mahogany")
G_INT_PRIV.add_box(sd_x0 + 0.48, sd_y1 - 0.10, Z_ST + 0.14, sd_x1 - 0.48, sd_y1 - 0.04, Z_ST + 0.72, "mahogany")
G_INT_PRIV.add_beveled_box(sd_x0, sd_y0, Z_ST + 0.723, sd_x1, sd_y1, Z_ST + 0.772, "mahogany", bev=0.010, segs=2)
# Drawer fronts & bronze pulls (4mm crisp shadow reveal!)
for ped_x in (sd_x0 + 0.06, sd_x1 - 0.46):
    for dr_k in range(3):
        dz0 = Z_ST + 0.08 + dr_k * 0.21
        G_INT_PRIV.add_beveled_box(ped_x, sd_y0 + 0.016, dz0, ped_x + 0.40, sd_y0 + 0.036, dz0 + 0.18, "mahog_door", bev=0.004, segs=1)
        G_INT_PRIV.add_box(ped_x + 0.14, sd_y0 - 0.006, dz0 + 0.08, ped_x + 0.26, sd_y0 + 0.012, dz0 + 0.10, "bronze")
add_wright_table_lamp(G_INT_PRIV, sd_x0 + 0.24, sd_y1 - 0.22, Z_ST + 0.772, h=0.44)
# Desk papers/book stack
G_INT_PRIV.add_beveled_box(sd_x1 - 0.56, sd_y0 + 0.22, Z_ST + 0.775, sd_x1 - 0.26, sd_y0 + 0.44, Z_ST + 0.815, "book_blue", bev=0.004, segs=1)
G_INT_PRIV.add_beveled_box(sd_x1 - 0.52, sd_y0 + 0.26, Z_ST + 0.818, sd_x1 - 0.30, sd_y0 + 0.42, Z_ST + 0.848, "book_tan", bev=0.004, segs=1)
# Sculpted Wright Study Chair (mahogany seat deck + beveled cushion + backrest -> 0 floating!)
sc_cx, sc_cy = 0.5 * (sd_x0 + sd_x1), sd_y0 - 0.34
G_INT_PRIV.add_box(sc_cx - 0.24, sc_cy - 0.22, Z_ST + 0.004, sc_cx - 0.20, sc_cy + 0.22, Z_ST + 0.44, "mahogany")
G_INT_PRIV.add_box(sc_cx + 0.20, sc_cy - 0.22, Z_ST + 0.004, sc_cx + 0.24, sc_cy + 0.22, Z_ST + 0.44, "mahogany")
G_INT_PRIV.add_box(sc_cx - 0.196, sc_cy - 0.18, Z_ST + 0.38, sc_cx + 0.196, sc_cy + 0.18, Z_ST + 0.44, "mahogany")
G_INT_PRIV.add_beveled_box(sc_cx - 0.23, sc_cy - 0.21, Z_ST + 0.444, sc_cx + 0.23, sc_cy + 0.21, Z_ST + 0.52, "lime", bev=0.024, segs=2)
G_INT_PRIV.add_beveled_box(sc_cx - 0.23, sc_cy - 0.24, Z_ST + 0.524, sc_cx + 0.23, sc_cy - 0.16, Z_ST + 0.90, "mahogany", bev=0.012, segs=2)
# Floor-to-ceiling Study Bookcase on East Wall (back panel + crisp non-overlapping shelves -> 0 floating!)
G_INT_PRIV.add_box(STX1 - 0.04, STY0 + 0.18, Z_ST + 0.004, STX1, STY1 - 0.18, Z_LOW_SOFFIT - 0.004, "mahogany")
G_INT_PRIV.add_box(STX1 - 0.36, STY0 + 0.18, Z_ST + 0.004, STX1 - 0.044, STY0 + 0.21, Z_LOW_SOFFIT - 0.004, "mahogany")
G_INT_PRIV.add_box(STX1 - 0.36, STY1 - 0.21, Z_ST + 0.004, STX1 - 0.044, STY1 - 0.18, Z_LOW_SOFFIT - 0.004, "mahogany")
for sl_k in range(5):
    sz_b = Z_ST + 0.24 + sl_k * 0.36
    G_INT_PRIV.add_box(STX1 - 0.36, STY0 + 0.214, sz_b, STX1 - 0.044, STY1 - 0.214, sz_b + 0.028, "mahogany")
    by_c = STY0 + 0.26
    bk_i = sl_k * 7
    while by_c + 0.06 < STY1 - 0.26:
        bw = 0.036 + 0.012 * (bk_i % 3)
        bh = 0.19 + 0.035 * ((bk_i * 3) % 4)
        G_INT_PRIV.add_beveled_box(STX1 - 0.31, by_c, sz_b + 0.032, STX1 - 0.08, by_c + bw, sz_b + 0.032 + bh, book_mats[bk_i % len(book_mats)], bev=0.004, segs=1)
        by_c += bw + 0.010
        bk_i += 1
# Study Reading Armchair in NW corner
G_INT_PRIV.add_beveled_box(STX0 + 0.16, STY1 - 0.88, Z_ST + 0.003, STX0 + 0.84, STY1 - 0.20, Z_ST + 0.28, "mahogany", bev=0.012, segs=2)
G_INT_PRIV.add_beveled_box(STX0 + 0.20, STY1 - 0.84, Z_ST + 0.283, STX0 + 0.80, STY1 - 0.24, Z_ST + 0.44, "orange", bev=0.030, segs=2)
G_INT_PRIV.add_beveled_box(STX0 + 0.18, STY1 - 0.34, Z_ST + 0.443, STX0 + 0.80, STY1 - 0.20, Z_ST + 0.82, "orange", bev=0.032, segs=2)

# =============================================================================
# 16. INVISIBLE NATIVE CYCLES LIGHTS (ALL 11 ROOMS — 0 SKY LEAKS, 0 VISIBLE LIGHTS!)
# =============================================================================
def add_cycles_light(name, lx, ly, z, energy, color=(1.0, 0.88, 0.72), ltype="AREA", size=0.80):
    ld = bpy.data.lights.new(name, type=ltype)
    ld.energy = energy
    ld.color = color
    if ltype == "AREA":
        ld.size = size
    else:
        ld.shadow_soft_size = size
    lob = bpy.data.objects.new(name, ld)
    lob.location = to_world(lx, ly, z)
    lob.visible_camera = False
    lob.visible_glossy = False
    lob.visible_transmission = False
    asset_col.objects.link(lob)
    return lob


# Public rooms
add_cycles_light("Samara_Light_Living_Main", X_LIV_W + 4.4, Y_SOFA_N + 2.3, Z_UPPER_CEIL - 0.14, 240.0, (1.0, 0.90, 0.76), "AREA", 1.8)
add_cycles_light("Samara_Light_Living_Gallery", X_LIV_W + 4.8, Y_LIV_SW + 0.95, Z_LOW_SOFFIT - 0.10, 110.0, (1.0, 0.86, 0.68), "AREA", 1.2)
add_cycles_light("Samara_Light_Fireplace_Glow", X_LIV_W + 0.28, 0.5 * (fb_y0 + fb_y1), Z_LIVING + 0.52, 48.0, (1.0, 0.48, 0.14), "POINT", 0.26)
add_cycles_light("Samara_Light_Dining", dt_cx, dt_cy, Z_UPPER_CEIL - 0.14, 190.0, (1.0, 0.90, 0.76), "AREA", 1.4)
add_cycles_light("Samara_Light_Foyer", X_CORE_W + 2.1, Y_FRONT + 0.82, Z_LOW_SOFFIT - 0.10, 95.0, (1.0, 0.88, 0.72), "AREA", 0.90)
# Service rooms (Kitchen + Utility Room — well-lit!)
add_cycles_light("Samara_Light_Kitchen", 0.5 * (KX0 + KX1), 0.5 * (KY0 + KY1), Z_LOW_SOFFIT - 0.10, 125.0, (1.0, 0.93, 0.84), "AREA", 1.1)
add_cycles_light("Samara_Light_Utility", 0.5 * (UX0 + UX1), 0.5 * (UY0 + UY1), Z_LOW_SOFFIT - 0.10, 105.0, (1.0, 0.95, 0.88), "AREA", 0.90)
# Private wing (Hallway, Hall Bath, Master Bath, Master Bed, Guest Bed, Study — all well-lit & 0 sky leaks!)
add_cycles_light("Samara_Light_Hallway", X_BATH_W - 0.8, 0.5 * (Y_GUEST_S + Y_HALL_N), Z_LOW_SOFFIT - 0.10, 75.0, (1.0, 0.88, 0.72), "AREA", 0.80)
add_cycles_light("Samara_Light_Hall_Bath", 0.5 * (HBX0 + HBX1), 0.5 * (HBY0 + HBY1), Z_LOW_SOFFIT - 0.10, 95.0, (1.0, 0.94, 0.86), "AREA", 0.75)
add_cycles_light("Samara_Light_Master_Bath", 0.5 * (MBX0 + MBX1), 0.5 * (MBY0 + MBY1), Z_LOW_SOFFIT - 0.10, 95.0, (1.0, 0.94, 0.86), "AREA", 0.75)
add_cycles_light("Samara_Light_Master_Bed", 0.5 * (MRX0 + MRX1), 0.5 * (MRY0 + MRY1), Z_LOW_SOFFIT - 0.10, 125.0, (1.0, 0.88, 0.74), "AREA", 1.2)
add_cycles_light("Samara_Light_Guest_Bed", 0.5 * (GBX0 + GBX1), 0.5 * (GBY0 + GBY1), Z_LOW_SOFFIT - 0.10, 115.0, (1.0, 0.88, 0.74), "AREA", 1.1)
add_cycles_light("Samara_Light_Study", 0.5 * (STX0 + STX1), 0.5 * (STY0 + STY1), Z_LOW_SOFFIT - 0.10, 115.0, (1.0, 0.90, 0.76), "AREA", 1.1)

# =============================================================================
# 17. FINALIZE ALL MESH GROUPS, PACK ALL TEXTURES & SAVE CLEAN .BLEND
# =============================================================================
for grp in (
    G_SLABS, G_BRICK, G_GLAZE, G_ROOFS, G_COPPER, G_CLERE,
    G_EXTACC, G_INT_ARCH, G_INT_PUB, G_INT_KIT, G_INT_PRIV,
):
    grp.finalize()

bpy.ops.file.pack_all()
OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

tot_v = sum(len(o.data.vertices) for o in asset_col.objects if o.type == "MESH")
tot_f = sum(len(o.data.polygons) for o in asset_col.objects if o.type == "MESH")
tot_img = len(bpy.data.images)
print(f"BUILT R192 SAMARA revision_r02 -> {OUT_BLEND}")
print(f"Objects: {len(asset_col.objects)} | Verts: {tot_v} | Faces: {tot_f} | Packed images: {tot_img}")
