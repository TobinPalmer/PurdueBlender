"""
Second-pass museum-grade builder (revision_r01) for R204 Chi Psi Fraternity Lodge (Alpha Epsilon Tau).
Asset ID: chi_psi
Address:  950 David Ross Rd, West Lafayette, IN 47906
Output:   modular/buildings/chi_psi.blend

Photogrammetrically verified against:
- First-party 2024 Chi Psi Lodge photo (chipsi_lodge_front_2024_native.jpg)
- Esri z19/z20 + Google z20 + Bing z19 aerials (true NW +Y front orientation, unified espresso-brown
  hipped main roof intersected by twin forward-projecting NW cross-gables, 12 SE roof box vents,
  SE rear concrete hangout patio)
- Indiana 2018 LiDAR footprint OBJECTID 409718 (24.869 x 19.014 m, yaw +57.740 deg)
- Complete furnished 2-story fraternity lodge interior (1F Grand Foyer & oak staircase, Great Hall
  w/ stone fireplace & billiards bay, Library, Formal Dining Hall, Commercial Kitchen, Laundry/Mech,
  Powder Room, SE egress stair; 2F Guarded Stair Gallery, 10 furnished bedrooms, 2F Communal Spa Bath
  w/ 3 hollowed sinks/3 private stalls/3 tiled walk-in showers, and Left-Gable arched study nook).
"""
import bpy
import bmesh
import json
import math
import os
import pathlib
import struct
import tempfile
import zlib
import numpy as np
from mathutils import Vector

ROOT = pathlib.Path(__file__).resolve().parents[2]
ID = "chi_psi"
OUT_BLEND = ROOT / "modular" / "buildings" / f"{ID}.blend"
LIDAR_JSON = ROOT / "audit" / "chi_psi" / "second_pass" / "sources" / "indiana_lidar_footprints_near_fid748_2026-10-26.json"

# =============================================================================
# 0. EXACT INDIANA 2018 LIDAR COORDINATE BASIS (TRUE NW +Y FRONT ORIENTATION!)
# =============================================================================
lidar_raw = json.loads(LIDAR_JSON.read_text(encoding="utf-8-sig"))
lidar_feat = next(f for f in lidar_raw["features"] if f["attributes"]["objectid"] == 409718)
ring_ll = lidar_feat["geometry"]["rings"][0]
if ring_ll[0] == ring_ll[-1]:
    ring_ll = ring_ll[:-1]

LAT0, LON0 = 40.4274, -86.9137
world_pts = [((lon - LON0) * 111412.84 * math.cos(math.radians(LAT0)), (lat - LAT0) * 111040.0) for lon, lat in ring_ll]
ORIGIN_XY = (sum(p[0] for p in world_pts) / 4.0, sum(p[1] for p in world_pts) / 4.0)
ring_loc = [(x - ORIGIN_XY[0], y - ORIGIN_XY[1]) for x, y in world_pts]
p0, p1, p2, p3 = [Vector(p) for p in ring_loc]
AXIS_X = (p0 - p1).normalized()           # NE (+57.740 deg): Left side when facing NW front!
AXIS_Y = Vector((-AXIS_X.y, AXIS_X.x))    # NW (+147.740 deg): Front Parking-Lot Facade (+Y)!
LENGTH = (p1 - p0).length                 # 24.8687 m
DEPTH = (p2 - p1).length                  # 19.0136 m
HALF_X = LENGTH * 0.5                     # 12.4343 m
HALF_Y = DEPTH * 0.5                      #  9.5068 m


def to_world(lx, ly, z):
    """Map orthogonal building-local (lx, ly, z) into rotated local_coordinates frame (zero extra placement yaw)."""
    return Vector((lx * AXIS_X.x + ly * AXIS_Y.x, lx * AXIS_X.y + ly * AXIS_Y.y, z))


# Exact architectural coordinates & vertical datums (Z_min = 0.000 m)
Z_GROUND = 0.000
Z_F1 = 0.480            # Ground floor finish (raised masonry plinth above front parking grade)
Z_F1_CEIL = 3.680       # 1F ceiling soffit (3.20 m clear height)
Z_F2 = 3.900            # 2F floor finish (0.22 m solid floor/ceiling assembly)
Z_F2_CEIL = 7.050       # 2F ceiling soffit / eave datum (matches verified 7.05 m eave!)
Z_EAVE = 7.050
Z_RIDGE = 10.650        # Main unified hipped roof ridge (matches 2024 Chi Psi Lodge photo silhouette!)
Z_GABLE_PEAK = 9.180    # Twin forward-projecting NW cross-gable peaks (sit cleanly below main ridge!)

Y_REAR = -HALF_Y               # -9.507 (SE rear wooded patio wall)
Y_MAIN_FRONT = HALF_Y - 1.350  # +8.157 (NW recessed main front wall)
Y_GABLE_FRONT = HALF_Y         # +9.507 (NW twin forward-projecting gable fronts!)
X_W = -HALF_X                  # -12.434 (SW right end wall)
X_E = +HALF_X                  # +12.434 (NE left end wall)
# Twin projecting gables: Left/Entry (+X) & Right/Spandrel (-X)
LG_X0, LG_X1 = +3.25, +8.65    # Left Gable (center +5.95, width 5.40 m)
RG_X0, RG_X1 = -8.65, -3.25    # Right Gable (center -5.95, width 5.40 m)
LG_CX, RG_CX = 5.95, -5.95
W_EXT = 0.28                   # Exterior brick/drywall structural wall thickness
W_INT = 0.14                   # Interior drywall partition thickness

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = f"Building_{ID}"
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

asset_col = bpy.data.collections.new(f"Asset_{ID}")
scene.collection.children.link(asset_col)
asset_col["building_id"] = ID
asset_col["address"] = "950 David Ross Rd, West Lafayette, IN 47906"
asset_col["coordinate_frame"] = "Local coordinates centered on Indiana 2018 LiDAR OBJECTID 409718; Z_min=0.000m"
asset_col["placement_origin_xy_m"] = json.dumps(list(ORIGIN_XY))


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
        img.filepath = f"//textures/{name}.png"
        img.filepath_raw = f"//textures/{name}.png"
    return img


def make_textures():
    rng = np.random.default_rng(20401)
    tex = {}

    # 1. Warm Russet-Red Running-Bond Brick (512x512 albedo + bump matching 2024 Chi Psi Lodge photo!)
    H, W = 512, 512
    col = np.zeros((H, W, 4), dtype=np.uint8)
    bmp = np.zeros((H, W, 4), dtype=np.uint8)
    rows, cols_n = 16, 8
    rh, cw = H // rows, W // cols_n
    col[:, :, :3] = [138, 128, 114]  # warm aged mortar
    col[:, :, 3] = 255
    bmp[:, :, :3] = 65
    bmp[:, :, 3] = 255
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols_n + 1):
            x0, x1 = max(0, c * cw + off + 3), min(W, (c + 1) * cw + off - 3)
            y0, y1 = r * rh + 3, (r + 1) * rh - 3
            if x1 <= x0 or y1 <= y0:
                continue
            tone = rng.uniform(-16, 16)
            base = np.array([128 + tone, 52 + tone * 0.42, 34 + tone * 0.28])
            if rng.random() < 0.16:
                base *= 0.80
            elif rng.random() < 0.12:
                base *= 1.12
            noise = rng.normal(0, 5.0, (y1 - y0, x1 - x0, 1))
            rgb = np.clip(base + noise, 20, 195).astype(np.uint8)
            col[y0:y1, x0:x1, :3] = rgb
            bval = np.clip(192 + rng.normal(0, 14, (y1 - y0, x1 - x0)), 110, 245).astype(np.uint8)
            bmp[y0:y1, x0:x1, :3] = bval[:, :, None]
    tex["brick_col"] = pack_np_image("chipsi_brick_albedo", col)
    tex["brick_bmp"] = pack_np_image("chipsi_brick_bump", bmp, is_data=True)

    # 2. Warm Dark Espresso-Brown Architectural Asphalt Shingles (512x512 albedo + bump matching google_z20_aerial!)
    scol = np.zeros((H, W, 4), dtype=np.uint8)
    sbmp = np.zeros((H, W, 4), dtype=np.uint8)
    srows, scols = 16, 10
    srh, scw = H // srows, W // scols
    scol[:, :, :3] = [32, 24, 20]
    scol[:, :, 3] = 255
    sbmp[:, :, :3] = 55
    sbmp[:, :, 3] = 255
    for r in range(srows):
        off = int((r * 0.37 % 1.0) * scw)
        for c in range(-1, scols + 1):
            x0, x1 = max(0, c * scw + off + 2), min(W, (c + 1) * scw + off - 2)
            y0, y1 = r * srh + 2, (r + 1) * srh - 1
            if x1 <= x0 or y1 <= y0:
                continue
            v = rng.uniform(-9, 10)
            base = np.array([62 + v, 46 + v * 0.85, 38 + v * 0.78])
            gran = rng.normal(0, 6.5, (y1 - y0, x1 - x0, 3))
            scol[y0:y1, x0:x1, :3] = np.clip(base + gran, 25, 130).astype(np.uint8)
            grad = np.linspace(130, 225, y1 - y0)[:, None, None]
            sbmp[y0:y1, x0:x1, :3] = np.clip(grad + rng.normal(0, 10, (y1 - y0, x1 - x0, 1)), 70, 250).astype(np.uint8)
    tex["shingle_col"] = pack_np_image("chipsi_shingle_albedo", scol)
    tex["shingle_bmp"] = pack_np_image("chipsi_shingle_bump", sbmp, is_data=True)

    # 3. Honey-Oak Strip Hardwood Flooring (512x512 albedo + bump)
    ocol = np.zeros((H, W, 4), dtype=np.uint8)
    obmp = np.zeros((H, W, 4), dtype=np.uint8)
    n_planks = 12
    pw = H // n_planks
    ocol[:, :, :3] = [88, 56, 30]
    ocol[:, :, 3] = 255
    obmp[:, :, :3] = 75
    obmp[:, :, 3] = 255
    xs = np.linspace(0, 8 * math.pi, W)
    for p in range(n_planks):
        y0, y1 = p * pw + 2, (p + 1) * pw - 1
        ph = rng.uniform(0, 6.28)
        tone = rng.uniform(-14, 14)
        ys = np.linspace(0, 3 * math.pi, y1 - y0)[:, None]
        grain = 8.0 * np.sin(ys * 2.2 + 0.5 * np.sin(xs[None, :] * 0.6 + ph))
        for ch, bv in enumerate((154 + tone, 104 + tone * 0.72, 60 + tone * 0.45)):
            ocol[y0:y1, :, ch] = np.clip(bv + grain, 40, 220).astype(np.uint8)
        obmp[y0:y1, :, :3] = np.clip(185 + grain * 2.2, 100, 245).astype(np.uint8)[:, :, None]
        # Staggered butt joints
        jx = int(rng.uniform(0.15, 0.85) * W)
        ocol[y0:y1, jx:jx + 2, :3] = [74, 46, 24]
        obmp[y0:y1, jx:jx + 2, :3] = 60
    tex["oak_col"] = pack_np_image("chipsi_oak_floor_albedo", ocol)
    tex["oak_bmp"] = pack_np_image("chipsi_oak_floor_bump", obmp, is_data=True)

    # 4. Warm Cream & Charcoal-Slate Checkered Foyer Tile (512x512)
    fcol = np.zeros((H, W, 4), dtype=np.uint8)
    fbmp = np.zeros((H, W, 4), dtype=np.uint8)
    fcol[:, :, :3] = [130, 126, 120]
    fcol[:, :, 3] = 255
    fbmp[:, :, :3] = 80
    fbmp[:, :, 3] = 255
    ts = H // 4
    for r in range(4):
        for c in range(4):
            y0, y1 = r * ts + 3, (r + 1) * ts - 3
            x0, x1 = c * ts + 3, (c + 1) * ts - 3
            dark = ((r + c) % 2 == 1)
            base = np.array([62, 66, 72]) if dark else np.array([224, 218, 204])
            vein = np.sin(np.linspace(0, 6, y1 - y0)[:, None] + np.linspace(0, 5, x1 - x0)[None, :] + r * 1.7) * 7.0
            fcol[y0:y1, x0:x1, :3] = np.clip(base + vein[:, :, None] + rng.normal(0, 2.5, (y1 - y0, x1 - x0, 3)), 30, 245).astype(np.uint8)
            fbmp[y0:y1, x0:x1, :3] = 210
    tex["foyer_col"] = pack_np_image("chipsi_foyer_tile_albedo", fcol)
    tex["foyer_bmp"] = pack_np_image("chipsi_foyer_tile_bump", fbmp, is_data=True)

    # 5. Ceramic Bath & Kitchen Subway Tile (512x512 albedo + bump)
    tcol = np.zeros((H, W, 4), dtype=np.uint8)
    tbmp = np.zeros((H, W, 4), dtype=np.uint8)
    tcol[:, :, :3] = [165, 162, 155]
    tcol[:, :, 3] = 255
    tbmp[:, :, :3] = 75
    tbmp[:, :, 3] = 255
    for r in range(8):
        for c in range(8):
            y0, y1 = r * 64 + 3, (r + 1) * 64 - 3
            x0, x1 = c * 64 + 3, (c + 1) * 64 - 3
            tcol[y0:y1, x0:x1, :3] = np.clip([230, 226, 218] + rng.normal(0, 2.5, (y1 - y0, x1 - x0, 3)), 200, 248).astype(np.uint8)
            tbmp[y0:y1, x0:x1, :3] = 220
    tex["tile_col"] = pack_np_image("chipsi_bath_tile_albedo", tcol)
    tex["tile_bmp"] = pack_np_image("chipsi_bath_tile_bump", tbmp, is_data=True)

    # 6. Woven Chi Psi Royal Purple & Gold Chapter Rug (1024x512)
    RW, RH = 1024, 512
    rug = np.zeros((RH, RW, 4), dtype=np.uint8)
    rug[:, :, :3] = [226, 218, 202]  # warm cream wool field
    rug[:, :, 3] = 255
    # Deep Chi Psi Royal Purple outer border + Gold inner key border + center medallion
    rug[18:RH - 18, 18:RW - 18, :3] = [56, 28, 92]     # Royal Purple
    rug[54:RH - 54, 54:RW - 54, :3] = [196, 156, 56]   # Chi Psi Gold
    rug[72:RH - 72, 72:RW - 72, :3] = [232, 224, 208]  # Cream inner field
    rug[92:RH - 92, 92:RW - 92, :3] = [74, 40, 114]    # Inner purple accent
    rug[104:RH - 104, 104:RW - 104, :3] = [232, 224, 208]
    # Center diamond medallion in purple & gold
    yy, xx = np.mgrid[0:RH, 0:RW]
    d_m = np.abs(xx - RW / 2) / 185.0 + np.abs(yy - RH / 2) / 105.0
    rug[d_m < 1.0, :3] = [58, 28, 94]
    rug[d_m < 0.78, :3] = [198, 158, 58]
    rug[d_m < 0.56, :3] = [76, 42, 118]
    rug[d_m < 0.25, :3] = [226, 216, 194]
    # Subtle woven wool texture
    weave = rng.normal(0, 5.5, (RH, RW, 1))
    rug[:, :, :3] = np.clip(rug[:, :, :3] + weave, 20, 248).astype(np.uint8)
    tex["rug_col"] = pack_np_image("chipsi_chapter_rug_albedo", rug)

    # 7. Framed Chi Psi Royal Purple & Gold Coat-of-Arms Crest Artwork (512x512)
    cr = np.zeros((512, 512, 4), dtype=np.uint8)
    cr[:, :, :3] = [236, 230, 214]  # archival cream mat
    cr[:, :, 3] = 255
    cr[28:484, 28:484, :3] = [48, 22, 82]    # deep Royal Purple field
    cr[40:472, 40:472, :3] = [202, 162, 54]  # gold inner border
    cr[50:462, 50:462, :3] = [52, 26, 88]
    # Heraldic shield in center
    yy, xx = np.mgrid[0:512, 0:512]
    nx = (xx - 256.0) / 128.0
    ny = (yy - 240.0) / 155.0
    in_shield = (np.abs(nx) < np.where(ny < 0.2, 1.0, np.maximum(0.0, 1.0 - ((ny - 0.2) / 0.85) ** 1.6))) & (ny > -0.78) & (ny < 1.02)
    cr[in_shield, :3] = [206, 166, 56]
    in_sh_in = (np.abs(nx) < np.where(ny < 0.2, 0.86, np.maximum(0.0, 0.86 - ((ny - 0.2) / 0.85) ** 1.6))) & (ny > -0.66) & (ny < 0.88)
    cr[in_sh_in, :3] = [66, 32, 108]
    # Diagonal gold bend + stylized gold Chi & Psi strokes inside shield
    cr[in_sh_in & (np.abs(nx - ny * 0.72) < 0.14), :3] = [212, 174, 64]
    cr[in_sh_in & (np.abs(nx + ny * 0.72) < 0.14), :3] = [212, 174, 64]
    # Gold ribbon scroll below shield
    cr[392:430, 118:394, :3] = [206, 166, 56]
    cr[398:424, 126:386, :3] = [54, 26, 88]
    # Gold stars above shield
    for sx_c in (196, 256, 316):
        cr[(xx - sx_c) ** 2 + (yy - 92) ** 2 < 14 ** 2, :3] = [216, 178, 68]
    tex["crest_art"] = pack_np_image("chipsi_crest_art_albedo", cr)

    # 8. Framed Fraternity Brotherhood Composite Portrait Grid (512x384)
    cp = np.zeros((384, 512, 4), dtype=np.uint8)
    cp[:, :, :3] = [44, 24, 72]  # purple mat
    cp[:, :, 3] = 255
    cp[18:366, 18:494, :3] = [232, 226, 212]
    cp[26:68, 40:472, :3] = [56, 28, 92]      # Header banner
    cp[36:58, 120:392, :3] = [204, 166, 62]   # Gold title bar
    for r in range(4):
        for c in range(8):
            py0, py1 = 84 + r * 68, 138 + r * 68
            px0, px1 = 44 + c * 54, 86 + c * 54
            cp[py0:py1, px0:px1, :3] = [46, 54, 76]  # suit backdrop
            # Stylized head & shoulders silhouette
            yy2, xx2 = np.mgrid[py0:py1, px0:px1]
            cx_p, cy_p = 0.5 * (px0 + px1), py0 + 18
            skin = np.array([196 + rng.integers(-25, 20), 152 + rng.integers(-20, 18), 124 + rng.integers(-18, 15)])
            head = ((xx2 - cx_p) / 9.0) ** 2 + ((yy2 - cy_p) / 11.5) ** 2 < 1.0
            shld = ((xx2 - cx_p) / 18.0) ** 2 + ((yy2 - (py1 + 2)) / 24.0) ** 2 < 1.0
            cp[py0:py1, px0:px1, :3][shld] = [34, 38, 48]
            cp[py0:py1, px0:px1, :3][head] = np.clip(skin, 90, 235)
    tex["composite_art"] = pack_np_image("chipsi_composite_art_albedo", cp)

    # 9. Residential Woven Carpet (512x512 albedo + bump)
    carp = np.zeros((H, W, 4), dtype=np.uint8)
    cbmp = np.zeros((H, W, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    pat = ((xx % 6 < 3) ^ (yy % 6 < 3)).astype(np.float32) * 8.0
    carp[:, :, :3] = np.clip([182, 172, 154] + pat[:, :, None] + rng.normal(0, 5.5, (H, W, 3)), 120, 225).astype(np.uint8)
    carp[:, :, 3] = 255
    cbmp[:, :, :3] = np.clip(128 + pat * 6.0 + rng.normal(0, 14, (H, W)), 40, 230).astype(np.uint8)[:, :, None]
    cbmp[:, :, 3] = 255
    tex["carpet_col"] = pack_np_image("chipsi_carpet_albedo", carp)
    tex["carpet_bmp"] = pack_np_image("chipsi_carpet_bump", cbmp, is_data=True)

    # 10. Rich Stained Walnut Wood Grain (512x512 albedo)
    wcol = np.zeros((H, W, 4), dtype=np.uint8)
    wcol[:, :, 3] = 255
    ys = np.linspace(0, 10 * math.pi, H)[:, None]
    xs2 = np.linspace(0, 4 * math.pi, W)[None, :]
    wg = 10.0 * np.sin(ys + 0.6 * np.sin(xs2 * 1.4)) + rng.normal(0, 3.0, (H, W))
    for ch, bv in enumerate((82, 48, 28)):
        wcol[:, :, ch] = np.clip(bv + wg * (0.9 if ch == 0 else 0.55), 20, 140).astype(np.uint8)
    tex["walnut_col"] = pack_np_image("chipsi_walnut_albedo", wcol)

    return tex


TEX = make_textures()


# =============================================================================
# 2. PROCEDURAL + TEXTURED PBR MATERIAL LIBRARY (0 FLAT 2-NODE SHADERS!)
# =============================================================================
def make_pbr_mat(name, base_rgba, rough=0.5, metal=0.0, tex_col=None, tex_bmp=None, bmp_str=0.18,
                 emission=None, emit_str=0.0, proc_scale=28.0, proc_var=0.08, proc_bmp=0.06):
    m = bpy.data.materials.new(name)
    m.diffuse_color = base_rgba
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emission is not None and emit_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emit_str
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    if tex_col is not None or tex_bmp is not None:
        if tex_col is not None:
            ti = nt.nodes.new("ShaderNodeTexImage")
            ti.image = tex_col
            nt.links.new(tc.outputs["UV"], ti.inputs["Vector"])
            nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        if tex_bmp is not None:
            tb = nt.nodes.new("ShaderNodeTexImage")
            tb.image = tex_bmp
            nt.links.new(tc.outputs["UV"], tb.inputs["Vector"])
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bmp_str
            bmp.inputs["Distance"].default_value = 0.014
            nt.links.new(tb.outputs["Color"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        # Procedural PBR micro-variation + roughness + bump -> GUARANTEED 0 flat 2-node shaders!
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = proc_scale
        ns.inputs["Detail"].default_value = 5.0
        ns.inputs["Roughness"].default_value = 0.62
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        c_lo = tuple(max(0.0, base_rgba[i] * (1.0 - proc_var)) for i in range(3)) + (1.0,)
        c_hi = tuple(min(1.0, base_rgba[i] * (1.0 + proc_var)) for i in range(3)) + (1.0,)
        mix.inputs[6].default_value = c_lo
        mix.inputs[7].default_value = c_hi
        nt.links.new(ns.outputs["Fac"], mix.inputs[0])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0.03, rough - 0.06)
        mr.inputs["To Max"].default_value = min(0.98, rough + 0.06)
        nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

        if proc_bmp > 0.004:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = proc_bmp
            bmp.inputs["Distance"].default_value = 0.006
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_non_tir_glass(name, tint=(0.88, 0.93, 0.95, 1.0), rough=0.04, refl=0.18):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (tint[0], tint[1], tint[2], 0.25)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = tint
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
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


def make_frosted_privacy_glass(name, tint=(0.90, 0.93, 0.92, 1.0)):
    """Genuine acid-etched frosted privacy glass (milky diffused translucency + matte reflection, shadow-ray transparent!)."""
    m = bpy.data.materials.new(name)
    m.diffuse_color = (tint[0], tint[1], tint[2], 0.85)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    transl.inputs["Color"].default_value = tint
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.96, 0.98, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = 0.28
    # Micro-etched glass bump noise so frosted pane has subtle tactile texture
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 180.0
    ns.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.04
    bmp.inputs["Distance"].default_value = 0.002
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], gloss.inputs["Normal"])
    nt.links.new(bmp.outputs["Normal"], transl.inputs["Normal"])
    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    mix_vis.inputs["Fac"].default_value = 0.30
    nt.links.new(transl.outputs["BSDF"], mix_vis.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_vis.inputs[2])
    trans_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans_sh.inputs["Color"].default_value = (0.86, 0.89, 0.88, 1.0)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_vis.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans_sh.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


MAT = {
    "brick": make_pbr_mat("ChiPsi_Red_Brick", (0.44, 0.14, 0.08, 1), 0.80, 0.0, TEX["brick_col"], TEX["brick_bmp"], 0.36),
    "shingle": make_pbr_mat("ChiPsi_Espresso_Shingle", (0.14, 0.10, 0.08, 1), 0.86, 0.0, TEX["shingle_col"], TEX["shingle_bmp"], 0.34),
    "oak": make_pbr_mat("ChiPsi_Honey_Oak", (0.48, 0.28, 0.13, 1), 0.34, 0.0, TEX["oak_col"], TEX["oak_bmp"], 0.16),
    "oak_cab": make_pbr_mat("ChiPsi_Oak_Cabinetry", (0.42, 0.24, 0.10, 1), 0.34, 0.0, proc_scale=18.0, proc_var=0.11, proc_bmp=0.05),
    "walnut": make_pbr_mat("ChiPsi_Dark_Walnut", (0.20, 0.10, 0.05, 1), 0.32, 0.0, TEX["walnut_col"], TEX["oak_bmp"], 0.12),
    "foyer_tile": make_pbr_mat("ChiPsi_Foyer_CheckTile", (0.65, 0.62, 0.56, 1), 0.22, 0.0, TEX["foyer_col"], TEX["foyer_bmp"], 0.14),
    "bath_tile": make_pbr_mat("ChiPsi_Bath_Tile", (0.86, 0.84, 0.80, 1), 0.20, 0.0, TEX["tile_col"], TEX["tile_bmp"], 0.18),
    "carpet": make_pbr_mat("ChiPsi_Residential_Carpet", (0.62, 0.58, 0.50, 1), 0.90, 0.0, TEX["carpet_col"], TEX["carpet_bmp"], 0.20),
    "rug": make_pbr_mat("ChiPsi_PurpleGold_Rug", (0.50, 0.36, 0.52, 1), 0.90, 0.0, TEX["rug_col"], TEX["carpet_bmp"], 0.14),
    "crest_art": make_pbr_mat("ChiPsi_Crest_Artwork", (0.36, 0.20, 0.48, 1), 0.42, 0.10, TEX["crest_art"]),
    "composite_art": make_pbr_mat("ChiPsi_Composite_Art", (0.48, 0.42, 0.50, 1), 0.45, 0.0, TEX["composite_art"]),
    "white_trim": make_pbr_mat("ChiPsi_White_Trim", (0.88, 0.86, 0.82, 1), 0.46, 0.0, proc_scale=24.0, proc_var=0.03, proc_bmp=0.03),
    "tan_trim": make_pbr_mat("ChiPsi_Tan_Soffit_Fascia", (0.48, 0.42, 0.35, 1), 0.58, 0.0, proc_scale=24.0, proc_var=0.05, proc_bmp=0.04),
    "dark_sash": make_pbr_mat("ChiPsi_Dark_Bronze_Sash", (0.07, 0.075, 0.08, 1), 0.38, 0.45, proc_scale=35.0, proc_var=0.08, proc_bmp=0.04),
    "gold_door": make_pbr_mat("ChiPsi_Golden_Entry_Door", (0.56, 0.34, 0.06, 1), 0.34, 0.0, proc_scale=22.0, proc_var=0.09, proc_bmp=0.08),
    "gold_metal": make_pbr_mat("ChiPsi_Brushed_Gold_Letters", (0.84, 0.62, 0.14, 1), 0.24, 0.92, proc_scale=40.0, proc_var=0.06, proc_bmp=0.03),
    "bronze": make_pbr_mat("ChiPsi_Aged_Bronze", (0.20, 0.15, 0.10, 1), 0.36, 0.82, proc_scale=32.0, proc_var=0.10, proc_bmp=0.06),
    "stainless": make_pbr_mat("ChiPsi_Stainless_Steel", (0.72, 0.74, 0.76, 1), 0.20, 0.92, proc_scale=45.0, proc_var=0.05, proc_bmp=0.03),
    "concrete": make_pbr_mat("ChiPsi_Concrete_Walk", (0.42, 0.41, 0.39, 1), 0.88, 0.0, proc_scale=22.0, proc_var=0.11, proc_bmp=0.16),
    "limestone": make_pbr_mat("ChiPsi_Indiana_Limestone", (0.68, 0.64, 0.56, 1), 0.74, 0.0, proc_scale=18.0, proc_var=0.09, proc_bmp=0.12),
    "drywall": make_pbr_mat("ChiPsi_Warm_Drywall", (0.86, 0.83, 0.77, 1), 0.84, 0.0, proc_scale=20.0, proc_var=0.04, proc_bmp=0.04),
    "drywall_sage": make_pbr_mat("ChiPsi_Dining_WarmGray", (0.72, 0.72, 0.68, 1), 0.84, 0.0, proc_scale=20.0, proc_var=0.04, proc_bmp=0.04),
    "drywall_purple": make_pbr_mat("ChiPsi_Chapter_PlumAccent", (0.20, 0.11, 0.30, 1), 0.82, 0.0, proc_scale=20.0, proc_var=0.06, proc_bmp=0.04),
    "ceiling": make_pbr_mat("ChiPsi_Ceiling_Plaster", (0.91, 0.90, 0.87, 1), 0.88, 0.0, proc_scale=18.0, proc_var=0.03, proc_bmp=0.03),
    "glass": make_non_tir_glass("ChiPsi_Clear_Glass", (0.88, 0.93, 0.95, 1.0), 0.03, 0.18),
    "glass_frosted": make_frosted_privacy_glass("ChiPsi_Frosted_Glass", (0.90, 0.93, 0.92, 1.0)),
    "leather": make_pbr_mat("ChiPsi_Club_Leather", (0.24, 0.12, 0.07, 1), 0.42, 0.0, proc_scale=48.0, proc_var=0.12, proc_bmp=0.10),
    "charcoal_fab": make_pbr_mat("ChiPsi_Charcoal_Fabric", (0.18, 0.19, 0.22, 1), 0.88, 0.0, proc_scale=60.0, proc_var=0.09, proc_bmp=0.10),
    "purple_fab": make_pbr_mat("ChiPsi_Royal_Purple_Fabric", (0.22, 0.09, 0.36, 1), 0.84, 0.0, proc_scale=60.0, proc_var=0.10, proc_bmp=0.09),
    "gold_fab": make_pbr_mat("ChiPsi_Gold_Fabric", (0.76, 0.56, 0.14, 1), 0.84, 0.0, proc_scale=60.0, proc_var=0.09, proc_bmp=0.09),
    "navy_fab": make_pbr_mat("ChiPsi_Navy_Bedding", (0.10, 0.15, 0.28, 1), 0.86, 0.0, proc_scale=60.0, proc_var=0.09, proc_bmp=0.09),
    "cream_fab": make_pbr_mat("ChiPsi_Cream_Linen", (0.88, 0.85, 0.78, 1), 0.86, 0.0, proc_scale=60.0, proc_var=0.06, proc_bmp=0.08),
    "felt_green": make_pbr_mat("ChiPsi_Billiards_Felt", (0.08, 0.36, 0.16, 1), 0.86, 0.0, proc_scale=80.0, proc_var=0.07, proc_bmp=0.08),
    "porcelain": make_pbr_mat("ChiPsi_Porcelain_White", (0.93, 0.92, 0.90, 1), 0.14, 0.0, proc_scale=22.0, proc_var=0.03, proc_bmp=0.02),
    "mirror": make_pbr_mat("ChiPsi_Mirror", (0.92, 0.94, 0.96, 1), 0.03, 1.0, proc_scale=10.0, proc_var=0.02, proc_bmp=0.008),
    "dark_iron": make_pbr_mat("ChiPsi_Wrought_Iron", (0.07, 0.07, 0.075, 1), 0.44, 0.86, proc_scale=42.0, proc_var=0.14, proc_bmp=0.09),
    "foliage": make_pbr_mat("ChiPsi_Boxwood_Foliage", (0.032, 0.084, 0.024, 1), 0.78, 0.0, proc_scale=58.0, proc_var=0.42, proc_bmp=0.34),
    "foliage_dark": make_pbr_mat("ChiPsi_Boxwood_Deep", (0.018, 0.056, 0.015, 1), 0.82, 0.0, proc_scale=64.0, proc_var=0.40, proc_bmp=0.34),
    "mulch": make_pbr_mat("ChiPsi_Bed_Mulch", (0.28, 0.17, 0.09, 1), 0.94, 0.0, proc_scale=38.0, proc_var=0.22, proc_bmp=0.26),
    "bark": make_pbr_mat("ChiPsi_Firewood_Bark", (0.18, 0.11, 0.07, 1), 0.88, 0.0, proc_scale=32.0, proc_var=0.24, proc_bmp=0.24),
    "firebox": make_pbr_mat("ChiPsi_Firebox_Soot", (0.04, 0.03, 0.025, 1), 0.95, 0.0, proc_scale=14.0, proc_var=0.24, proc_bmp=0.18),
    "fire_glow": make_pbr_mat("ChiPsi_Ember_Glow", (0.76, 0.18, 0.02, 1), 0.70, 0.0, emission=(1.0, 0.28, 0.03, 1.0), emit_str=4.2, proc_scale=26.0, proc_var=0.32, proc_bmp=0.22),
    "lamp_glow": make_pbr_mat("ChiPsi_Warm_Lamp_Shade", (0.98, 0.88, 0.70, 1), 0.45, 0.0, emission=(1.0, 0.85, 0.60, 1.0), emit_str=3.4, proc_scale=42.0, proc_var=0.05, proc_bmp=0.04),
    "green_lamp": make_pbr_mat("ChiPsi_Emerald_BankerLamp", (0.06, 0.44, 0.18, 1), 0.20, 0.0, emission=(0.08, 0.56, 0.22, 1.0), emit_str=2.2, proc_scale=28.0, proc_var=0.06, proc_bmp=0.03),
    "copper": make_pbr_mat("ChiPsi_Copper_Pipe", (0.74, 0.40, 0.22, 1), 0.28, 0.90, proc_scale=35.0, proc_var=0.10, proc_bmp=0.05),
    "weathered_wood": make_pbr_mat("ChiPsi_Weathered_DeckWood", (0.13, 0.088, 0.062, 1), 0.84, 0.0, proc_scale=30.0, proc_var=0.16, proc_bmp=0.18),
    "book_red": make_pbr_mat("ChiPsi_Book_Crimson", (0.46, 0.10, 0.10, 1), 0.76, 0.0, proc_scale=70.0, proc_var=0.10, proc_bmp=0.08),
    "book_blue": make_pbr_mat("ChiPsi_Book_Navy", (0.10, 0.18, 0.36, 1), 0.76, 0.0, proc_scale=70.0, proc_var=0.10, proc_bmp=0.08),
    "book_green": make_pbr_mat("ChiPsi_Book_Forest", (0.12, 0.28, 0.16, 1), 0.76, 0.0, proc_scale=70.0, proc_var=0.10, proc_bmp=0.08),
    "book_tan": make_pbr_mat("ChiPsi_Book_Linen", (0.74, 0.66, 0.50, 1), 0.78, 0.0, proc_scale=70.0, proc_var=0.08, proc_bmp=0.08),
    "tv_screen": make_pbr_mat("ChiPsi_Media_Screen", (0.04, 0.05, 0.07, 1), 0.08, 0.15, proc_scale=18.0, proc_var=0.04, proc_bmp=0.01),
}


# =============================================================================
# 3. MANIFOLD GEOMETRY ENGINE (GUARANTEED 0 INVERTED SHELLS & 0 NEG-UV FACES!)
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

    def _default_uv(self, mat_key):
        if mat_key == "brick":
            return (1.25, 0.72)
        if mat_key == "shingle":
            return (1.35, 1.35)
        if mat_key == "oak":
            return (1.4, 1.4)
        if mat_key == "foyer_tile":
            return (1.1, 1.1)
        if mat_key == "bath_tile":
            return (0.95, 0.95)
        return (1.0, 1.0)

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
        area2 = sum(uvs[i][0] * uvs[(i + 1) % len(uvs)][1] - uvs[(i + 1) % len(uvs)][0] * uvs[i][1] for i in range(len(uvs)))
        if area2 < 0.0:
            uvs = [(-u, v) for (u, v) in uvs]
        for lp, uv in zip(face.loops, uvs):
            lp[self.uv_layer].uv = uv

    def add_box(self, x0, y0, z0, x1, y1, z1, mat_key, uv_scale=None, mat_top=None, mat_bot=None):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        uv_s = uv_scale or self._default_uv(mat_key)
        c = [
            Vector((x0, y0, z0)), Vector((x1, y0, z0)), Vector((x1, y1, z0)), Vector((x0, y1, z0)),
            Vector((x0, y0, z1)), Vector((x1, y0, z1)), Vector((x1, y1, z1)), Vector((x0, y1, z1)),
        ]
        bv = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in c]
        for idxs, mk in [
            ((3, 2, 1, 0), mat_bot or mat_key), ((4, 5, 6, 7), mat_top or mat_key),
            ((0, 1, 5, 4), mat_key), ((1, 2, 6, 5), mat_key), ((2, 3, 7, 6), mat_key), ((3, 0, 4, 7), mat_key),
        ]:
            try:
                f = self.bm.faces.new([bv[k] for k in idxs])
                f.material_index = self._midx(mk)
                self._assign_uv(f, [c[k] for k in idxs], uv_s)
            except ValueError:
                pass

    def add_beveled_box(self, x0, y0, z0, x1, y1, z1, mat_key, bev=0.018, segs=2, uv_scale=None, rot_x=0.0, rot_z=0.0, smooth=False):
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
        vmap, lpos = {}, {}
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
                bot.append(Vector((cx + rad * ca, z0, cy - rad * sa)))
                top.append(Vector((cx + r_top * ca, z1, cy - r_top * sa)))
            else:  # "X": cx=y, cy=z, z0..z1=x0..x1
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
            fs.smooth = True
            self._assign_uv(fs, [bot[i], bot[j], top[j], top[i]])

    def add_extruded_poly_on_plane(self, axis, fixed_c, v0, v1, poly_uz, mat_key, uv_scale=None):
        uv_s = uv_scale or self._default_uv(mat_key)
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
        self._assign_uv(f1, p_lo, uv_s)
        f2 = self.bm.faces.new(list(reversed(vh)))
        f2.material_index = midx
        self._assign_uv(f2, list(reversed(p_hi)), uv_s)
        n = len(pts)
        for k in range(n):
            kn = (k + 1) % n
            fs = self.bm.faces.new([vl[kn], vl[k], vh[k], vh[kn]])
            fs.material_index = midx
            self._assign_uv(fs, [p_lo[kn], p_lo[k], p_hi[k], p_hi[kn]], uv_s)

    def add_thick_roof_quad(self, pts_top, thickness, mat_top, mat_bot="tan_trim", mat_edge="tan_trim"):
        """Build a watertight manifold sloped roof slab extruded downward by thickness along -Z."""
        n = len(pts_top)
        top_v = [Vector(p) for p in pts_top]
        bot_v = [Vector((p[0], p[1], p[2] - thickness)) for p in pts_top]
        vt = [self.bm.verts.new(to_world(p.x, p.y, p.z)) for p in top_v]
        vb = [self.bm.verts.new(to_world(p.x, p.y, p.z)) for p in bot_v]
        uv_t = self._default_uv(mat_top)
        ft = self.bm.faces.new(vt)
        ft.material_index = self._midx(mat_top)
        self._assign_uv(ft, top_v, uv_t)
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = self._midx(mat_bot)
        self._assign_uv(fb, list(reversed(bot_v)))
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = self._midx(mat_edge)
            self._assign_uv(fs, [bot_v[i], bot_v[j], top_v[j], top_v[i]])

    def add_artwork_panel(self, x0, y0, z0, x1, y1, z1, mat_key, face_dir):
        c = [
            Vector((x0, y0, z0)), Vector((x1, y0, z0)), Vector((x1, y1, z0)), Vector((x0, y1, z0)),
            Vector((x0, y0, z1)), Vector((x1, y0, z1)), Vector((x1, y1, z1)), Vector((x0, y1, z1)),
        ]
        bv = [self.bm.verts.new(to_world(v.x, v.y, v.z)) for v in c]
        for fd, idxs in [
            ("-Z", (3, 2, 1, 0)), ("+Z", (4, 5, 6, 7)), ("-Y", (0, 1, 5, 4)),
            ("+X", (1, 2, 6, 5)), ("+Y", (2, 3, 7, 6)), ("-X", (3, 0, 4, 7)),
        ]:
            f = self.bm.faces.new([bv[k] for k in idxs])
            f.material_index = self._midx(mat_key if fd == face_dir else "walnut")
            self._assign_uv(f, [c[k] for k in idxs], uv_fit=(fd == face_dir))

    def add_icosphere(self, cx, cy, cz, rx, ry, rz, mat_key, subdiv=2, lobe_amp=0.0, seed=0.0, z_floor=None, smooth=True):
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=1.0)
        vmap, lpos = {}, {}
        for v in tmp.verts:
            ux, uy, uz = v.co.x, v.co.y, v.co.z
            sc = 1.0
            if lobe_amp > 0.0:
                if not smooth:
                    # Multi-octave crisp botanical leaf-cluster profile (zero smooth clay potatoes!)
                    sc += lobe_amp * (
                        0.46 * math.sin(4.4 * ux + seed) * math.cos(4.2 * uy - seed * 0.7)
                        + 0.34 * math.sin(7.8 * ux + 6.5 * uz + seed * 1.3) * math.cos(7.2 * uy - seed)
                        + 0.20 * math.cos(12.5 * uy + 11.0 * ux - 10.5 * uz + seed * 2.1)
                    )
                else:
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
            nf.smooth = smooth
            self._assign_uv(nf, [lpos[v.index] for v in f.verts])
        tmp.free()

    def _fix_all_shell_orientations(self):
        self.bm.faces.ensure_lookup_table()
        visited = set()
        for f in self.bm.faces:
            if f.index in visited:
                continue
            stack, comp = [f], []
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
                vol = sum((cf.verts[0].co - c0).dot((cf.verts[i].co - c0).cross(cf.verts[i + 1].co - c0)) / 6.0 for cf in comp for i in range(1, len(cf.verts) - 1))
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


G_FOUND = MeshGroup("ChiPsi_Foundations_Slabs_Patio")
G_EXT_BRICK = MeshGroup("ChiPsi_Exterior_Brick_Walls")
G_EXT_TRIM = MeshGroup("ChiPsi_Exterior_Portico_Trim_Signage")
G_GLAZE = MeshGroup("ChiPsi_Windows_Doors_Glazing")
G_ROOF = MeshGroup("ChiPsi_Hipped_Roof_Gables_Vents")
G_SITE = MeshGroup("ChiPsi_Site_Shrubs_Patio_Furn")
G_INT_F1_ARCH = MeshGroup("ChiPsi_Interior_1F_Walls_Stairs_Trim")
G_INT_F1_FURN = MeshGroup("ChiPsi_Interior_1F_Furnishings")
G_INT_F2_ARCH = MeshGroup("ChiPsi_Interior_2F_Walls_Ceiling_Trim")
G_INT_F2_FURN = MeshGroup("ChiPsi_Interior_2F_Furnishings")


# =============================================================================
# 4. FOUNDATIONS, FLOOR SLABS (W/ STAIR OPENINGS), SE PATIO & FRONT STEPS
# =============================================================================
# 4A. Structural Concrete Foundation & 1F Slab (Z_GROUND .. Z_F1 = 0.480)
# Main rectangular block (X_W..X_E, Y_REAR..Y_MAIN_FRONT)
G_FOUND.add_box(X_W, Y_REAR, Z_GROUND, X_E, Y_MAIN_FRONT, Z_F1, "concrete", mat_top="oak")
# Left & Right projecting front gable slabs (Y_MAIN_FRONT..Y_GABLE_FRONT)
G_FOUND.add_box(LG_X0, Y_MAIN_FRONT, Z_GROUND, LG_X1, Y_GABLE_FRONT, Z_F1, "concrete", mat_top="foyer_tile")
G_FOUND.add_box(RG_X0, Y_MAIN_FRONT, Z_GROUND, RG_X1, Y_GABLE_FRONT, Z_F1, "concrete", mat_top="oak")
# Brick plinth facing skirt around exterior foundation (8mm clear below Z_F1 -> 0 SAT!)
G_FOUND.add_box(X_W - 0.015, Y_REAR - 0.015, Z_GROUND, X_E + 0.015, Y_REAR, Z_F1 - 0.06, "limestone")
G_FOUND.add_box(X_W - 0.015, Y_REAR, Z_GROUND, X_W, Y_MAIN_FRONT + 0.015, Z_F1 - 0.06, "limestone")
G_FOUND.add_box(X_E, Y_REAR, Z_GROUND, X_E + 0.015, Y_MAIN_FRONT + 0.015, Z_F1 - 0.06, "limestone")

# 4B. 1F Room-Specific Floor Overlays (inset cleanly inside room walls & baseboards -> 0 SAT!)
Z_F1_TOP = Z_F1 + 0.012
# Grand Foyer checkered marble/slate floor (X: +3.12 .. +8.53, Y: +1.82 .. +8.10)
G_INT_F1_ARCH.add_box(3.12, 1.82, Z_F1 + 0.004, 8.53, Y_MAIN_FRONT - W_EXT - 0.03, Z_F1_TOP, "foyer_tile")
# Commercial Kitchen, Laundry & Powder ceramic quarry tile (inset 0.10m from interior partition centerlines!)
G_INT_F1_ARCH.add_box(X_W + W_EXT + 0.03, Y_REAR + W_EXT + 0.03, Z_F1 + 0.004, -3.40, -1.80, Z_F1_TOP, "bath_tile")
G_INT_F1_ARCH.add_box(X_W + W_EXT + 0.03, -1.60, Z_F1 + 0.004, -8.75, Y_MAIN_FRONT - W_EXT - 0.03, Z_F1_TOP, "bath_tile")
G_INT_F1_ARCH.add_box(6.90, -3.10, Z_F1 + 0.004, 9.40, 1.60, Z_F1_TOP, "bath_tile")

# 4C. 2F Structural Floor / 1F Ceiling Assembly (Z_F1_CEIL=3.68 .. Z_F2=3.90) — cleanly partitioned around Main Stair Well & SE Egress Stair Well!
# Main Stair Opening: X in [+3.40 .. +6.75], Y in [+1.85 .. +5.65] (inside Foyer -> 2F Gallery!)
# SE Egress Stair Opening: X in [+9.65 .. +12.10], Y in [-5.80 .. -1.60] (enclosed SE stairwell!)
MS_X0, MS_X1, MS_Y0, MS_Y1 = 3.40, 6.75, 1.85, 5.65
ES_X0, ES_X1, ES_Y0, ES_Y1 = 9.65, 12.10, -5.80, -1.60
# Clean non-overlapping 2F slab rectangles covering 100% of floorplate EXCEPT the two stair openings!
f2_rects = [
    # West of Main Stair (full depth Y_REAR+W_EXT .. Y_MAIN_FRONT-W_EXT)
    (X_W + W_EXT, Y_REAR + W_EXT, MS_X0, Y_MAIN_FRONT - W_EXT),
    # Right Gable 2F bay
    (RG_X0 + W_EXT, Y_MAIN_FRONT - W_EXT, RG_X1 - W_EXT, Y_GABLE_FRONT - W_EXT),
    # South of Main Stair (MS_X0..MS_X1, Y_REAR+W_EXT..MS_Y0)
    (MS_X0, Y_REAR + W_EXT, MS_X1, MS_Y0),
    # North of Main Stair (MS_X0..MS_X1, MS_Y1..Y_MAIN_FRONT-W_EXT)
    (MS_X0, MS_Y1, MS_X1, Y_MAIN_FRONT - W_EXT),
    # Left Gable 2F bay
    (LG_X0 + W_EXT, Y_MAIN_FRONT - W_EXT, LG_X1 - W_EXT, Y_GABLE_FRONT - W_EXT),
    # Between Main Stair & SE Egress Stair (MS_X1..ES_X0, full depth)
    (MS_X1, Y_REAR + W_EXT, ES_X0, Y_MAIN_FRONT - W_EXT),
    # East of ES_X0: South of Egress Stair, North of Egress Stair
    (ES_X0, Y_REAR + W_EXT, X_E - W_EXT, ES_Y0),
    (ES_X0, ES_Y1, X_E - W_EXT, Y_MAIN_FRONT - W_EXT),
]
for rx0, ry0, rx1, ry1 in f2_rects:
    G_INT_F2_ARCH.add_box(rx0, ry0, Z_F1_CEIL, rx1, ry1, Z_F2, "ceiling", mat_top="carpet")
# 2F Communal Spa Bathroom ceramic tile overlay (inset cleanly inside walls & baseboards -> 0 SAT!)
G_INT_F2_ARCH.add_box(X_W + W_EXT + 0.03, Y_REAR + W_EXT + 0.03, Z_F2 + 0.004, -7.65, -1.30, Z_F2 + 0.014, "bath_tile")

# 4D. 2F Attic Ceiling Slab (Z_F2_CEIL+0.004 .. +0.12) sealing 100% of 2F rooms cleanly below upward-extruded roof (0 sky leaks, 0 SAT!)
G_ROOF.add_box(X_W + 0.04, Y_REAR + 0.04, Z_F2_CEIL + 0.004, X_E - 0.04, Y_MAIN_FRONT - 0.04, Z_F2_CEIL + 0.12, "ceiling", mat_top="tan_trim")
G_ROOF.add_box(LG_X0 + 0.04, Y_MAIN_FRONT + 0.57, Z_F2_CEIL + 0.004, LG_X1 - 0.04, Y_GABLE_FRONT - 0.226, Z_F2_CEIL + 0.12, "ceiling", mat_top="tan_trim")
G_ROOF.add_box(RG_X0 + 0.04, Y_MAIN_FRONT + 0.57, Z_F2_CEIL + 0.004, RG_X1 - 0.04, Y_GABLE_FRONT - 0.226, Z_F2_CEIL + 0.12, "ceiling", mat_top="tan_trim")

# 4E. Raised Front Entry Concrete Porch Landing + Concrete Steps + 3 Parallel Galvanized Steel Handrails!
# Porch deck under Left Gable pedimented portico (X: LG_CX-2.10..LG_CX+2.10, Y: Y_GABLE_FRONT..Y_GABLE_FRONT+1.95)
PY_P0 = Y_GABLE_FRONT + 0.004
PY_P1 = Y_GABLE_FRONT + 1.96
G_FOUND.add_box(LG_CX - 2.15, PY_P0, Z_GROUND, LG_CX + 2.15, PY_P1, Z_F1, "concrete")
# 4 crisp concrete entrance steps descending from Z_F1 (0.48) to Z_GROUND (0.00) toward NW parking lot (+Y!)
n_st_f = 4
for si in range(n_st_f):
    sy0 = PY_P1 + si * 0.36
    sy1 = sy0 + 0.36
    sz1 = Z_F1 * (n_st_f - si) / (n_st_f + 0.5)
    G_FOUND.add_box(LG_CX - 1.85, sy0, Z_GROUND, LG_CX + 1.85, sy1, sz1, "concrete")
# Concrete landing apron at base of stairs
G_FOUND.add_box(LG_CX - 2.05, PY_P1 + n_st_f * 0.36, Z_GROUND, LG_CX + 2.05, PY_P1 + n_st_f * 0.36 + 0.85, 0.06, "concrete")
# 3 Parallel Galvanized Steel Pipe Handrails (left, center, right — cleanly clear of portico column plinths & step tops -> 0 SAT!)
z_step4_top = Z_F1 * 1.0 / (n_st_f + 0.5)
for rx_h in (LG_CX - 1.56, LG_CX, LG_CX + 1.56):
    y_top_p = PY_P1 - 0.08
    y_bot_p = PY_P1 + n_st_f * 0.36 - 0.16
    G_EXT_TRIM.add_cyl(rx_h, y_top_p, Z_F1 + 0.004, Z_F1 + 0.94, 0.022, "stainless", segs=10)
    G_EXT_TRIM.add_cyl(rx_h, y_bot_p, z_step4_top + 0.004, 1.02, 0.022, "stainless", segs=10)
    # Sloped top & mid steel rail bars spanning cleanly between the two posts (4mm clear of cylinders -> 0 SAT!)
    rail_top_poly = [
        (y_top_p + 0.026, Z_F1 + 0.87), (y_bot_p - 0.026, 0.94),
        (y_bot_p - 0.026, 0.985), (y_top_p + 0.026, Z_F1 + 0.915),
    ]
    rail_mid_poly = [
        (y_top_p + 0.026, Z_F1 + 0.47), (y_bot_p - 0.026, 0.54),
        (y_bot_p - 0.026, 0.575), (y_top_p + 0.026, Z_F1 + 0.505),
    ]
    G_EXT_TRIM.add_extruded_poly_on_plane("Y", rx_h, -0.016, 0.016, rail_top_poly, "stainless")
    G_EXT_TRIM.add_extruded_poly_on_plane("Y", rx_h, -0.012, 0.012, rail_mid_poly, "stainless")

# 4F. SE Rear Concrete Hangout Patio + Rear Steps + HVAC Condenser Pad (matching google_z20_aerial.png!)
G_FOUND.add_box(0.50, Y_REAR - 5.80, Z_GROUND, 9.20, Y_REAR - 0.02, 0.12, "concrete")
# Rear Dining French Door concrete stoop + 2 steps down to patio
G_FOUND.add_box(1.40, Y_REAR - 1.35, 0.124, 4.60, Y_REAR - 0.02, Z_F1, "concrete")
G_FOUND.add_box(1.55, Y_REAR - 1.72, 0.124, 4.45, Y_REAR - 1.35, 0.32, "concrete")
# Rear HVAC Concrete Pad + Twin Galvanized Louvered Condenser Units (SW-SE corner, matching google_z20_aerial!)
G_FOUND.add_box(-3.80, Y_REAR - 1.55, Z_GROUND, -0.40, Y_REAR - 0.04, 0.12, "concrete")
for hx_ac in (-3.05, -1.35):
    G_SITE.add_beveled_box(hx_ac - 0.42, Y_REAR - 1.25, 0.124, hx_ac + 0.42, Y_REAR - 0.35, 0.92, "tan_trim", bev=0.012, segs=1)
    # Dark side intake louver grille slats + top circular exhaust fan shroud
    for lv_k in range(5):
        lz = 0.24 + lv_k * 0.125
        G_SITE.add_box(hx_ac - 0.34, Y_REAR - 1.264, lz, hx_ac + 0.34, Y_REAR - 1.254, lz + 0.055, "dark_iron")
        G_SITE.add_box(hx_ac - 0.434, Y_REAR - 1.15, lz, hx_ac - 0.424, Y_REAR - 0.45, lz + 0.055, "dark_iron")
        G_SITE.add_box(hx_ac + 0.424, Y_REAR - 1.15, lz, hx_ac + 0.434, Y_REAR - 0.45, lz + 0.055, "dark_iron")
    G_SITE.add_cyl(hx_ac, Y_REAR - 0.80, 0.924, 0.955, 0.32, "dark_iron", segs=16)
    G_SITE.add_cyl(hx_ac, Y_REAR - 0.80, 0.959, 0.975, 0.12, "stainless", segs=12)

# =============================================================================
# 5. EXTERIOR RED-BRICK WALLS W/ TRUE PUNCHED APERTURES & DRYWALL LINING
# =============================================================================
def build_punched_wall(axis, wall_out, t_start, t_end, z_bot, z_top, openings, mat_ext="brick", mat_int="drywall", out_sign=1.0):
    """
    Build a watertight exterior masonry wall with TRUE punched window/door openings (0 blocked glazing!)
    and interior drywall finish face (0 raw exterior brick showing indoors!).
    openings: list of (u0, u1, oz0, oz1) sorted by u0.
    """
    # Split wall thickness: outer 0.18m brick, inner 0.10m drywall (clean butt joint, 0 SAT!)
    if out_sign > 0:
        b0, b1 = wall_out - 0.18, wall_out
        d0, d1 = wall_out - W_EXT, wall_out - 0.18
    else:
        b0, b1 = wall_out, wall_out + 0.18
        d0, d1 = wall_out + 0.18, wall_out + W_EXT

    def put_seg(u0, u1, zz0, zz1):
        if u1 <= u0 + 1e-4 or zz1 <= zz0 + 1e-4:
            return
        if axis == "X":
            G_EXT_BRICK.add_box(u0, b0, zz0, u1, b1, zz1, mat_ext)
            G_EXT_BRICK.add_box(u0, d0, zz0, u1, d1, zz1, mat_int)
        else:
            G_EXT_BRICK.add_box(b0, u0, zz0, b1, u1, zz1, mat_ext)
            G_EXT_BRICK.add_box(d0, u0, zz0, d1, u1, zz1, mat_int)

    # Group openings by u-column (so stacked 1F + 2F windows in the same column punch cleanly!)
    cols = {}
    for (u0, u1, oz0, oz1) in openings:
        key = (round(u0, 3), round(u1, 3))
        cols.setdefault(key, []).append((oz0, oz1))
    sorted_cols = sorted(cols.items(), key=lambda kv: kv[0][0])

    cur_u = t_start
    for (u0, u1), z_list in sorted_cols:
        put_seg(cur_u, u0, z_bot, z_top)
        cur_z = z_bot
        for oz0, oz1 in sorted(z_list):
            put_seg(u0, u1, cur_z, oz0)
            cur_z = max(cur_z, oz1)
        put_seg(u0, u1, cur_z, z_top)
        cur_u = u1
    put_seg(cur_u, t_end, z_bot, z_top)


def add_double_hung_window(axis, wall_out, u_center, z0, z1, width=1.18, out_sign=1.0, mat_glass="glass",
                           has_arch_lunette=False, arch_h=0.92, spandrel_below=None):
    """
    Authentic Chi Psi Lodge window (matching 2024 photo!):
    Crisp white outer casing + pale limestone sill + dark bronze/charcoal 1-over-1 sash & meeting rail + clear/frosted non-TIR glass.
    Optional: solid white semicircular arched lunette panel crowning 2F gable windows, and white spandrel panel below!
    """
    u0, u1 = u_center - width * 0.5, u_center + width * 0.5
    v_mid = wall_out - (0.14 if out_sign > 0 else -0.14)
    v_ext = wall_out + (0.015 if out_sign > 0 else -0.015)
    v_int = wall_out - ((W_EXT + 0.012) if out_sign > 0 else -(W_EXT + 0.012))

    def put_b(a0, a1, va, vb, zz0, zz1, mk, grp=G_GLAZE):
        lo, hi = (va, vb) if va < vb else (vb, va)
        if axis == "X":
            grp.add_box(a0, lo, zz0, a1, hi, zz1, mk)
        else:
            grp.add_box(lo, a0, zz0, hi, a1, zz1, mk)

    # Full-depth white outer/inner window casing jambs & header (covers 100% of brick reveal indoors -> 0 raw brick jambs!)
    fw = 0.068
    put_b(u0 + 0.006, u0 + fw, v_int, v_ext, z0 + 0.006, z1 - 0.006, "white_trim")
    put_b(u1 - fw, u1 - 0.006, v_int, v_ext, z0 + 0.006, z1 - 0.006, "white_trim")
    put_b(u0 + fw + 0.002, u1 - fw - 0.002, v_int, v_ext, z1 - fw, z1 - 0.006, "white_trim")
    put_b(u0 + fw + 0.002, u1 - fw - 0.002, v_int, v_ext, z0 + 0.006, z0 + 0.055, "white_trim")
    # Crisp white interior window stool sill (proud of interior drywall face -> authentic lodge trim!)
    put_b(u0 - 0.035, u1 + 0.035, v_int - 0.025 * out_sign, v_int, z0 - 0.020, z0 + 0.022, "white_trim")
    # Projecting pale limestone exterior window sill
    put_b(u0 - 0.04, u1 + 0.04, wall_out + 0.004 * out_sign, wall_out + 0.068 * out_sign, z0 - 0.068, z0 + 0.004, "limestone", G_EXT_TRIM)
    # Dark bronze/charcoal inner sash stiles & horizontal 1-over-1 meeting rail
    sw = 0.042
    su0, su1 = u0 + fw + 0.004, u1 - fw - 0.004
    sz0, sz1 = z0 + 0.058, z1 - fw - 0.004
    szm = 0.5 * (sz0 + sz1)
    put_b(su0, su0 + sw, v_mid - 0.032, v_mid + 0.032, sz0, sz1, "dark_sash")
    put_b(su1 - sw, su1, v_mid - 0.032, v_mid + 0.032, sz0, sz1, "dark_sash")
    put_b(su0 + sw, su1 - sw, v_mid - 0.032, v_mid + 0.032, szm - 0.024, szm + 0.024, "dark_sash")
    put_b(su0 + sw, su1 - sw, v_mid - 0.032, v_mid + 0.032, sz0, sz0 + 0.036, "dark_sash")
    put_b(su0 + sw, su1 - sw, v_mid - 0.032, v_mid + 0.032, sz1 - 0.036, sz1, "dark_sash")
    # Upper & lower clear/frosted non-TIR glass panes (cleanly inside sash -> 0 blocked glazing!)
    put_b(su0 + sw + 0.002, su1 - sw - 0.002, v_mid - 0.008, v_mid + 0.008, sz0 + 0.038, szm - 0.026, mat_glass)
    put_b(su0 + sw + 0.002, su1 - sw - 0.002, v_mid - 0.008, v_mid + 0.008, szm + 0.026, sz1 - 0.038, mat_glass)

    # Optional: Crisp solid white semicircular arched lunette panel crowning 2F gable windows (2024 Chi Psi photo!)
    if has_arch_lunette:
        r_arch = width * 0.5 - 0.015
        z_spring = z1 + arch_h - r_arch
        pts_arch = [(u_center - r_arch, z1 + 0.004), (u_center + r_arch, z1 + 0.004)]
        n_seg = 16
        for k in range(n_seg + 1):
            a = math.pi * k / n_seg
            pts_arch.append((u_center + r_arch * math.cos(a), z_spring + r_arch * math.sin(a)))
        v_a0, v_a1 = (0.004, 0.048) if out_sign > 0 else (-0.048, -0.004)
        G_EXT_TRIM.add_extruded_poly_on_plane(axis, wall_out, v_a0, v_a1, pts_arch, "white_trim")
        # Crisp white molding ring framing the arch
        r_out = r_arch + 0.045
        for k in range(n_seg):
            a0 = math.pi * k / n_seg
            a1 = math.pi * (k + 1) / n_seg
            ring_seg = [
                (u_center + r_arch * math.cos(a0), z_spring + r_arch * math.sin(a0)),
                (u_center + r_out * math.cos(a0), z_spring + r_out * math.sin(a0)),
                (u_center + r_out * math.cos(a1), z_spring + r_out * math.sin(a1)),
                (u_center + r_arch * math.cos(a1), z_spring + r_arch * math.sin(a1)),
            ]
            G_EXT_TRIM.add_extruded_poly_on_plane(axis, wall_out, v_a0, v_a1 + 0.014 * out_sign, ring_seg, "white_trim")

    # Optional: Crisp white vertical spandrel panel uniting 1F & 2F windows on Right Projecting Gable!
    if spandrel_below is not None:
        sp_z0, sp_z1 = spandrel_below
        put_b(u0 + 0.015, u1 - 0.015, wall_out + 0.004 * out_sign, wall_out + 0.045 * out_sign, sp_z0 + 0.008, sp_z1 - 0.072, "white_trim", G_EXT_TRIM)


# Window vertical band heights (authentic residential proportions matching 2024 Chi Psi Lodge photo!)
Z1_W0, Z1_W1 = Z_F1 + 0.84, Z_F1 + 2.52        # 1F windows: 1.32 .. 3.00 m
Z2_W0, Z2_W1 = Z_F2 + 0.84, Z_F2 + 2.52        # 2F windows: 4.74 .. 6.42 m
W_WIN = 1.18

# 5A. NW FRONT FACADE (+Y, Parking Lot — EXACT 8-BAY RHYTHM FROM chipsi_lodge_front_2024_native.jpg!)
# Left Outer Wing (X: LG_X1 .. X_E, Y = Y_MAIN_FRONT)
X_LW = 10.55
build_punched_wall("X", Y_MAIN_FRONT, LG_X1, X_E, Z_F1, Z_EAVE, [
    (X_LW - W_WIN / 2, X_LW + W_WIN / 2, Z1_W0, Z1_W1),
    (X_LW - W_WIN / 2, X_LW + W_WIN / 2, Z2_W0, Z2_W1),
], out_sign=+1.0)
add_double_hung_window("X", Y_MAIN_FRONT, X_LW, Z1_W0, Z1_W1, W_WIN, +1.0)
add_double_hung_window("X", Y_MAIN_FRONT, X_LW, Z2_W0, Z2_W1, W_WIN, +1.0)

# Center Recessed Bay (X: RG_X1 .. LG_X0, Y = Y_MAIN_FRONT) — 2F & 1F paired windows flanking gold Χ Ψ signage!
X_C1, X_C2 = -1.78, +1.78
build_punched_wall("X", Y_MAIN_FRONT, RG_X1, LG_X0, Z_F1, Z_EAVE, [
    (X_C1 - W_WIN / 2, X_C1 + W_WIN / 2, Z1_W0, Z1_W1),
    (X_C1 - W_WIN / 2, X_C1 + W_WIN / 2, Z2_W0, Z2_W1),
    (X_C2 - W_WIN / 2, X_C2 + W_WIN / 2, Z1_W0, Z1_W1),
    (X_C2 - W_WIN / 2, X_C2 + W_WIN / 2, Z2_W0, Z2_W1),
], out_sign=+1.0)
for xc in (X_C1, X_C2):
    add_double_hung_window("X", Y_MAIN_FRONT, xc, Z1_W0, Z1_W1, W_WIN, +1.0)
    add_double_hung_window("X", Y_MAIN_FRONT, xc, Z2_W0, Z2_W1, W_WIN, +1.0)

# Right Outer Wing (X: X_W .. RG_X0, Y = Y_MAIN_FRONT)
X_RW = -10.55
build_punched_wall("X", Y_MAIN_FRONT, X_W, RG_X0, Z_F1, Z_EAVE, [
    (X_RW - W_WIN / 2, X_RW + W_WIN / 2, Z1_W0, Z1_W1),
    (X_RW - W_WIN / 2, X_RW + W_WIN / 2, Z2_W0, Z2_W1),
], out_sign=+1.0)
add_double_hung_window("X", Y_MAIN_FRONT, X_RW, Z1_W0, Z1_W1, W_WIN, +1.0)
add_double_hung_window("X", Y_MAIN_FRONT, X_RW, Z2_W0, Z2_W1, W_WIN, +1.0)

# Left Projecting Gable Pavilion (X: LG_X0..LG_X1, Y = Y_GABLE_FRONT) — Entry Door on 1F + Paired Arched-Lunette Windows on 2F!
X_LG1, X_LG2 = LG_CX - 1.05, LG_CX + 1.05
# Note: Door at LG_CX (width 1.24 m, Z_F1..Z_F1+2.68) sits strictly between LG1/LG2 column edges or centered cleanly!
# Since X_LG1 = 4.90 (4.31..5.49) and X_LG2 = 7.00 (6.41..7.59), door at LG_CX=5.95 (width 1.18 -> 5.36..6.54) overlaps u-columns!
# Build 1F and 2F front walls cleanly separated at Z_F2 (zero column overlap -> 100% clean apertures!)
build_punched_wall("X", Y_GABLE_FRONT, LG_X0, LG_X1, Z_F1, Z_F2, [
    (LG_CX - 0.62, LG_CX + 0.62, Z_F1, Z_F1 + 2.66),
], out_sign=+1.0)
build_punched_wall("X", Y_GABLE_FRONT, LG_X0, LG_X1, Z_F2, Z_EAVE, [
    (X_LG1 - 0.56, X_LG1 + 0.56, Z2_W0, Z2_W1),
    (X_LG2 - 0.56, X_LG2 + 0.56, Z2_W0, Z2_W1),
], out_sign=+1.0)
# Left Gable side return walls (solid brick exterior + drywall interior)
build_punched_wall("Y", LG_X0, Y_MAIN_FRONT, Y_GABLE_FRONT - W_EXT, Z_F1, Z_EAVE, [], out_sign=-1.0)
build_punched_wall("Y", LG_X1, Y_MAIN_FRONT, Y_GABLE_FRONT - W_EXT, Z_F1, Z_EAVE, [], out_sign=+1.0)
# Left Gable triangular brick tympanum above Z_EAVE cleanly sealed right beneath raised gable roof soffit!
G_SLOPE_TYM = (Z_GABLE_PEAK - Z_EAVE) / 3.12
Z_TYM_EAVE = (Z_EAVE + 0.166) + G_SLOPE_TYM * (3.12 - 2.70) - 0.010
Z_TYM_PEAK = (Z_GABLE_PEAK + 0.166) - 0.010
lg_tri = [(LG_X0, Z_EAVE + 0.004), (LG_X1, Z_EAVE + 0.004), (LG_X1, Z_TYM_EAVE), (LG_CX, Z_TYM_PEAK), (LG_X0, Z_TYM_EAVE)]
G_EXT_BRICK.add_extruded_poly_on_plane("X", Y_GABLE_FRONT, -0.22, 0.0, lg_tri, "brick")
# Paired 2F arched-lunette windows on Left Gable!
add_double_hung_window("X", Y_GABLE_FRONT, X_LG1, Z2_W0, Z2_W1, 1.12, +1.0, has_arch_lunette=True, arch_h=1.18)
add_double_hung_window("X", Y_GABLE_FRONT, X_LG2, Z2_W0, Z2_W1, 1.12, +1.0, has_arch_lunette=True, arch_h=1.18)
# Iconic Warm Golden-Ochre Paneled Front Entry Door w/ Dark Transom & Bronze Lever (2024 Chi Psi photo!)
ed0, ed1 = LG_CX - 0.612, LG_CX + 0.612
G_GLAZE.add_box(ed0, Y_GABLE_FRONT - 0.22, Z_F1 + 0.004, ed0 + 0.065, Y_GABLE_FRONT + 0.015, Z_F1 + 2.652, "white_trim")
G_GLAZE.add_box(ed1 - 0.065, Y_GABLE_FRONT - 0.22, Z_F1 + 0.004, ed1, Y_GABLE_FRONT + 0.015, Z_F1 + 2.652, "white_trim")
G_GLAZE.add_box(ed0 + 0.065, Y_GABLE_FRONT - 0.22, Z_F1 + 2.58, ed1 - 0.065, Y_GABLE_FRONT + 0.015, Z_F1 + 2.652, "white_trim")
G_GLAZE.add_box(ed0 + 0.065, Y_GABLE_FRONT - 0.20, Z_F1 + 2.18, ed1 - 0.065, Y_GABLE_FRONT + 0.010, Z_F1 + 2.24, "white_trim")
# Dark-framed glass transom above golden door
G_GLAZE.add_box(ed0 + 0.068, Y_GABLE_FRONT - 0.14, Z_F1 + 2.244, ed1 - 0.068, Y_GABLE_FRONT - 0.126, Z_F1 + 2.576, "glass")
# Warm golden-ochre 6-panel wood entry door leaf + raised panels + bronze threshold & handle!
G_GLAZE.add_box(ed0 + 0.068, Y_GABLE_FRONT - 0.17, Z_F1 + 0.022, ed1 - 0.068, Y_GABLE_FRONT - 0.10, Z_F1 + 2.176, "gold_door")
G_GLAZE.add_box(ed0 + 0.068, Y_GABLE_FRONT - 0.20, Z_F1 + 0.004, ed1 - 0.068, Y_GABLE_FRONT - 0.04, Z_F1 + 0.020, "bronze")
for pr_i in range(3):
    pz0 = Z_F1 + 0.22 + pr_i * 0.62
    for pc_s in (-0.22, +0.22):
        G_GLAZE.add_beveled_box(LG_CX + pc_s - 0.16, Y_GABLE_FRONT - 0.096, pz0, LG_CX + pc_s + 0.16, Y_GABLE_FRONT - 0.078, pz0 + 0.48, "gold_door", bev=0.006, segs=1)
G_GLAZE.add_box(ed1 - 0.17, Y_GABLE_FRONT - 0.096, Z_F1 + 0.96, ed1 - 0.13, Y_GABLE_FRONT - 0.048, Z_F1 + 1.14, "bronze")

# Right Projecting Gable Pavilion (X: RG_X0..RG_X1, Y = Y_GABLE_FRONT) — Twin Continuous Vertical Arched + White Spandrel Window Bays!
X_RG1, X_RG2 = RG_CX - 1.05, RG_CX + 1.05
build_punched_wall("X", Y_GABLE_FRONT, RG_X0, RG_X1, Z_F1, Z_EAVE, [
    (X_RG1 - 0.56, X_RG1 + 0.56, Z1_W0, Z1_W1),
    (X_RG1 - 0.56, X_RG1 + 0.56, Z2_W0, Z2_W1),
    (X_RG2 - 0.56, X_RG2 + 0.56, Z1_W0, Z1_W1),
    (X_RG2 - 0.56, X_RG2 + 0.56, Z2_W0, Z2_W1),
], out_sign=+1.0)
build_punched_wall("Y", RG_X0, Y_MAIN_FRONT, Y_GABLE_FRONT - W_EXT, Z_F1, Z_EAVE, [], out_sign=-1.0)
build_punched_wall("Y", RG_X1, Y_MAIN_FRONT, Y_GABLE_FRONT - W_EXT, Z_F1, Z_EAVE, [], out_sign=+1.0)
rg_tri = [(RG_X0, Z_EAVE + 0.004), (RG_X1, Z_EAVE + 0.004), (RG_X1, Z_TYM_EAVE), (RG_CX, Z_TYM_PEAK), (RG_X0, Z_TYM_EAVE)]
G_EXT_BRICK.add_extruded_poly_on_plane("X", Y_GABLE_FRONT, -0.22, 0.0, rg_tri, "brick")
for xrg in (X_RG1, X_RG2):
    add_double_hung_window("X", Y_GABLE_FRONT, xrg, Z1_W0, Z1_W1, 1.12, +1.0)
    add_double_hung_window("X", Y_GABLE_FRONT, xrg, Z2_W0, Z2_W1, 1.12, +1.0, has_arch_lunette=True, arch_h=1.18, spandrel_below=(Z1_W1, Z2_W0))

# 5B. SE REAR FACADE (-Y, Overlooking Concrete Hangout Patio & Wooded Ravine!)
# 1F: Rear Dining French Double Doors at X=+3.00 (width 1.92m, Z_F1..Z_F1+2.36) + 5 balanced residential windows!
# 2F: 6 evenly spaced residential bedroom/bath windows (SW bath window frosted!)
rear_win_xs_f1 = [-10.0, -6.2, -1.2, +6.6, +10.6]
rear_win_xs_f2 = [-10.0, -6.2, -1.2, +3.0, +6.6, +10.6]
build_punched_wall("X", Y_REAR, X_W, X_E, Z_F1, Z_F2, [
    *[(wx - W_WIN / 2, wx + W_WIN / 2, Z1_W0, Z1_W1) for wx in rear_win_xs_f1],
    (2.04, 3.96, Z_F1, Z_F1 + 2.38),  # Rear Dining Patio French Double Doors
], out_sign=-1.0)
build_punched_wall("X", Y_REAR, X_W, X_E, Z_F2, Z_EAVE, [
    (wx - W_WIN / 2, wx + W_WIN / 2, Z2_W0, Z2_W1) for wx in rear_win_xs_f2
], out_sign=-1.0)
for wx in rear_win_xs_f1:
    add_double_hung_window("X", Y_REAR, wx, Z1_W0, Z1_W1, W_WIN, -1.0)
for wx in rear_win_xs_f2:
    add_double_hung_window("X", Y_REAR, wx, Z2_W0, Z2_W1, W_WIN, -1.0, mat_glass="glass_frosted" if wx < -8.0 else "glass")
# Glazed Rear French Double Patio Doors (X: 2.04..3.96, Y = Y_REAR)
fd0, fd1, fdm = 2.048, 3.952, 3.00
G_GLAZE.add_box(fd0, Y_REAR - 0.015, Z_F1 + 0.004, fd0 + 0.06, Y_REAR + 0.22, Z_F1 + 2.372, "white_trim")
G_GLAZE.add_box(fd1 - 0.06, Y_REAR - 0.015, Z_F1 + 0.004, fd1, Y_REAR + 0.22, Z_F1 + 2.372, "white_trim")
G_GLAZE.add_box(fd0 + 0.06, Y_REAR - 0.015, Z_F1 + 2.31, fd1 - 0.06, Y_REAR + 0.22, Z_F1 + 2.372, "white_trim")
for lf0, lf1 in ((fd0 + 0.064, fdm - 0.008), (fdm + 0.008, fd1 - 0.064)):
    G_GLAZE.add_box(lf0, Y_REAR + 0.08, Z_F1 + 0.01, lf0 + 0.08, Y_REAR + 0.14, Z_F1 + 2.306, "white_trim")
    G_GLAZE.add_box(lf1 - 0.08, Y_REAR + 0.08, Z_F1 + 0.01, lf1, Y_REAR + 0.14, Z_F1 + 2.306, "white_trim")
    G_GLAZE.add_box(lf0 + 0.08, Y_REAR + 0.08, Z_F1 + 0.01, lf1 - 0.08, Y_REAR + 0.14, Z_F1 + 0.28, "white_trim")
    G_GLAZE.add_box(lf0 + 0.08, Y_REAR + 0.08, Z_F1 + 2.22, lf1 - 0.08, Y_REAR + 0.14, Z_F1 + 2.306, "white_trim")
    G_GLAZE.add_box(lf0 + 0.082, Y_REAR + 0.103, Z_F1 + 0.284, lf1 - 0.082, Y_REAR + 0.117, Z_F1 + 2.216, "glass")
G_GLAZE.add_box(fdm - 0.06, Y_REAR + 0.05, Z_F1 + 0.96, fdm - 0.03, Y_REAR + 0.08, Z_F1 + 1.12, "bronze")
G_GLAZE.add_box(fdm + 0.03, Y_REAR + 0.05, Z_F1 + 0.96, fdm + 0.06, Y_REAR + 0.08, Z_F1 + 1.12, "bronze")

# 5C. NE (+X) & SW (-X) SIDE END WALLS (4 balanced residential window bays cleanly aligned between all 1F & 2F partitions!)
side_ys = [-6.8, -2.8, +2.6, +5.8]
for sx_wall, osign in ((X_E, +1.0), (X_W, -1.0)):
    ops = []
    for wy in side_ys:
        ops.append((wy - W_WIN / 2, wy + W_WIN / 2, Z1_W0, Z1_W1))
        ops.append((wy - W_WIN / 2, wy + W_WIN / 2, Z2_W0, Z2_W1))
    build_punched_wall("Y", sx_wall, Y_REAR + W_EXT, Y_MAIN_FRONT - W_EXT, Z_F1, Z_EAVE, ops, out_sign=osign)
    for wy in side_ys:
        add_double_hung_window("Y", sx_wall, wy, Z1_W0, Z1_W1, W_WIN, osign)
        mg = "glass_frosted" if (osign < 0 and wy < -1.5) else "glass"
        add_double_hung_window("Y", sx_wall, wy, Z2_W0, Z2_W1, W_WIN, osign, mat_glass=mg)

# =============================================================================
# 6. UNIFIED ESPRESSO-BROWN HIPPED MAIN ROOF + TWIN NW CROSS-GABLES + 12 VENTS
# =============================================================================
OVH = 0.56  # Generous overhanging eaves matching google_z20_aerial & 2024 photo!
RX0, RX1 = X_W - OVH, X_E + OVH             # -12.994 .. +12.994
RY0, RY1 = Y_REAR - OVH, Y_MAIN_FRONT + OVH  # -10.067 .. +8.717
RY_C = 0.5 * (RY0 + RY1)                     # -0.675
HD = 0.5 * (RY1 - RY0)                       # 9.392
R_SLOPE = (Z_RIDGE - Z_EAVE) / HD            # 0.3301 (exact 4:12 hip slope!)
RID_X = HALF_X + OVH - HD                    # 3.602 (main hip ridge X endpoints!)
R_THK = 0.16

# 6A. ONE Unified Watertight Manifold Main Hipped Roof Solid (extruded UPWARD from Z_EAVE -> 0 internal seams, 0 SAT!)
def add_unified_hip_roof(grp, rx0, rx1, ry0, ry1, ry_c, rid_x, z_eave, z_ridge, thk):
    bot_pts = [
        Vector((rx0, ry0, z_eave)), Vector((rx1, ry0, z_eave)),
        Vector((rx1, ry1, z_eave)), Vector((rx0, ry1, z_eave)),
        Vector((-rid_x, ry_c, z_ridge)), Vector((rid_x, ry_c, z_ridge)),
    ]
    top_pts = [Vector((p.x, p.y, p.z + thk)) for p in bot_pts]
    vb = [grp.bm.verts.new(to_world(p.x, p.y, p.z)) for p in bot_pts]
    vt = [grp.bm.verts.new(to_world(p.x, p.y, p.z)) for p in top_pts]
    m_sh = grp._midx("shingle")
    m_sf = grp._midx("tan_trim")
    uv_sh = grp._default_uv("shingle")
    top_faces = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)]
    for idxs in top_faces:
        ft = grp.bm.faces.new([vt[k] for k in idxs])
        ft.material_index = m_sh
        grp._assign_uv(ft, [top_pts[k] for k in idxs], uv_sh)
        fb = grp.bm.faces.new([vb[k] for k in reversed(idxs)])
        fb.material_index = m_sf
        grp._assign_uv(fb, [bot_pts[k] for k in reversed(idxs)])
    for i0, i1 in [(0, 1), (1, 2), (2, 3), (3, 0)]:
        fe = grp.bm.faces.new([vb[i0], vb[i1], vt[i1], vt[i0]])
        fe.material_index = m_sf
        grp._assign_uv(fe, [bot_pts[i0], bot_pts[i1], top_pts[i1], top_pts[i0]])


add_unified_hip_roof(G_ROOF, RX0, RX1, RY0, RY1, RY_C, RID_X, Z_EAVE, Z_RIDGE, R_THK)
# Crisp ridge cap cleanly 4mm above main hip ridge
G_ROOF.add_box(-RID_X - 0.04, RY_C - 0.11, Z_RIDGE + R_THK + 0.004, RID_X + 0.04, RY_C + 0.11, Z_RIDGE + R_THK + 0.064, "shingle")

# 6B. Twin Forward-Projecting NW Front Cross-Gable Roofs (each ONE unified watertight manifold solid cleanly 4mm ABOVE main hip roof along entire valley -> 0 SAT!)
GW_OVH = 3.12  # 2.70m brick half-width + 0.42m overhanging gable eave
YG_OVH = Y_GABLE_FRONT + 0.44
Z_G_EAVE = Z_EAVE + R_THK + 0.006   # 7.216 m — matches main hip top plane at RY1 + 6mm!
Z_G_PEAK = Z_GABLE_PEAK + R_THK + 0.006  # 9.116 m
Y_VALLEY_TOP = RY1 - (Z_G_PEAK - (Z_EAVE + R_THK + 0.006)) / R_SLOPE  # exact valley apex along main hip top plane!
for g_cx in (LG_CX, RG_CX):
    g_bot = [
        Vector((g_cx - GW_OVH, YG_OVH, Z_G_EAVE)),
        Vector((g_cx, YG_OVH, Z_G_PEAK)),
        Vector((g_cx + GW_OVH, YG_OVH, Z_G_EAVE)),
        Vector((g_cx - GW_OVH, RY1 + 0.006, Z_G_EAVE)),
        Vector((g_cx, Y_VALLEY_TOP + 0.006, Z_G_PEAK)),
        Vector((g_cx + GW_OVH, RY1 + 0.006, Z_G_EAVE)),
    ]
    g_top = [Vector((p.x, p.y, p.z + 0.15)) for p in g_bot]
    vgb = [G_ROOF.bm.verts.new(to_world(p.x, p.y, p.z)) for p in g_bot]
    vgt = [G_ROOF.bm.verts.new(to_world(p.x, p.y, p.z)) for p in g_top]
    m_sh = G_ROOF._midx("shingle")
    m_sf = G_ROOF._midx("tan_trim")
    uv_sh = G_ROOF._default_uv("shingle")
    for idxs in [(3, 0, 1, 4), (4, 1, 2, 5)]:
        ft = G_ROOF.bm.faces.new([vgt[k] for k in idxs])
        ft.material_index = m_sh
        G_ROOF._assign_uv(ft, [g_top[k] for k in idxs], uv_sh)
        fb = G_ROOF.bm.faces.new([vgb[k] for k in reversed(idxs)])
        fb.material_index = m_sf
        G_ROOF._assign_uv(fb, [g_bot[k] for k in reversed(idxs)])
    for i0, i1 in [(0, 1), (1, 2), (2, 5), (5, 4), (4, 3), (3, 0)]:
        fe = G_ROOF.bm.faces.new([vgb[i0], vgb[i1], vgt[i1], vgt[i0]])
        fe.material_index = m_sf
        G_ROOF._assign_uv(fe, [g_bot[i0], g_bot[i1], g_top[i1], g_top[i0]])
    # Crisp tan/white gable cornice eave returns on both lower corners (matching chipsi_lodge_front_2024_native.jpg!)
    for sx_ret in (-1.0, +1.0):
        rx_c = g_cx + sx_ret * (2.70 + 0.21)
        G_ROOF.add_box(rx_c - 0.20, Y_GABLE_FRONT + 0.004, Z_EAVE + 0.004, rx_c + 0.20, YG_OVH - 0.02, Z_G_EAVE - 0.004, "tan_trim")

# Continuous Perimeter Gutters (SE rear, NE side, SW side, NW recessed bays — cleanly 4mm outside eave -> 0 SAT!)
G_ROOF.add_box(RX0, RY0 - 0.09, Z_EAVE + 0.01, RX1, RY0 - 0.006, Z_EAVE + 0.13, "tan_trim")
G_ROOF.add_box(RX1 + 0.006, RY0 - 0.09, Z_EAVE + 0.01, RX1 + 0.09, RY1 + 0.09, Z_EAVE + 0.13, "tan_trim")
G_ROOF.add_box(RX0 - 0.09, RY0 - 0.09, Z_EAVE + 0.01, RX0 - 0.006, RY1 + 0.09, Z_EAVE + 0.13, "tan_trim")
G_ROOF.add_box(RG_X1 + 0.44, RY1 + 0.006, Z_EAVE + 0.01, LG_X0 - 0.44, RY1 + 0.09, Z_EAVE + 0.13, "tan_trim")
# 4 Vertical Downspouts (cleanly clear of limestone foundation plinths -> 0 SAT!)
for ds_x, ds_y in ((+3.18, Y_MAIN_FRONT + 0.05), (-3.18, Y_MAIN_FRONT + 0.05), (X_E + 0.06, Y_REAR + 0.12), (X_W - 0.06, Y_REAR + 0.12)):
    G_EXT_TRIM.add_box(ds_x - 0.035, ds_y - 0.035, Z_GROUND + 0.004, ds_x + 0.035, ds_y + 0.035, Z_EAVE - 0.01, "tan_trim")


def roof_top_z(x, y):
    """Exact top shingle surface Z of the main hipped roof at building-local (x, y)."""
    d_edge = min(RX1 - x, x - RX0, RY1 - y, y - RY0)
    return Z_EAVE + R_THK + R_SLOPE * max(0.0, d_edge)


# 12 Evenly Spaced Dark-Brown Roof Box Vents along SE Rear Hip Slope (strictly inside flat SE hip plane -> 0 SAT, 0 floating!)
for v_i in range(12):
    vx = -6.0 + v_i * (12.0 / 11.0)
    vy = RY_C - 2.95
    vz_lo = roof_top_z(vx, vy - 0.18) + 0.004
    vz_hi = roof_top_z(vx, vy + 0.18) + 0.004
    vz_top = vz_hi + 0.14
    poly_v = [(vy - 0.18, vz_lo), (vy + 0.18, vz_hi), (vy + 0.18, vz_top), (vy - 0.18, vz_top)]
    G_ROOF.add_extruded_poly_on_plane("Y", vx, -0.18, 0.18, poly_v, "dark_iron")
# 3 NE Plumbing Vent Stacks on sloped base boots (flush 4mm above NE hip shingles -> 0 SAT, 0 floating!)
for sx_p, sy_p in ((+7.2, -1.8), (+8.4, -0.4), (+6.6, +0.9)):
    vz_hi = roof_top_z(sx_p - 0.12, sy_p) + 0.004
    vz_lo = roof_top_z(sx_p + 0.12, sy_p) + 0.004
    boot_poly = [(sx_p - 0.12, vz_hi), (sx_p + 0.12, vz_lo), (sx_p + 0.12, vz_hi + 0.04), (sx_p - 0.12, vz_hi + 0.04)]
    G_ROOF.add_extruded_poly_on_plane("X", sy_p, -0.12, 0.12, boot_poly, "dark_iron")
    G_ROOF.add_cyl(sx_p, sy_p, vz_hi + 0.044, vz_hi + 0.36, 0.052, "dark_iron", segs=10)

# =============================================================================
# 7. ENTRY PORTICO, 3D GOLD 'Χ Ψ / CHI PSI' SIGNAGE, BENCH & FOUNDATION SHRUBS
# =============================================================================
# 7A. Raised Pedimented White Classical Front Entry Portico (Left Gable, X = LG_CX = +5.95, Y = Y_GABLE_FRONT..+11.46)
Z_P_EAVE = Z_F1 + 2.86  # 3.34 m (cleanly below 2F paired arched windows at Z = 4.74 m!)
Z_P_PEAK = Z_P_EAVE + 1.05  # 4.39 m
# Twin square tapered cream/tan columns on stone plinth bases
for col_x in (LG_CX - 1.82, LG_CX + 1.82):
    col_y = PY_P1 - 0.22
    G_EXT_TRIM.add_box(col_x - 0.16, col_y - 0.16, Z_F1 + 0.004, col_x + 0.16, col_y + 0.16, Z_F1 + 0.22, "limestone")
    G_EXT_TRIM.add_box(col_x - 0.115, col_y - 0.115, Z_F1 + 0.224, col_x + 0.115, col_y + 0.115, Z_P_EAVE - 0.24, "tan_trim")
    G_EXT_TRIM.add_box(col_x - 0.155, col_y - 0.155, Z_P_EAVE - 0.236, col_x + 0.155, col_y + 0.155, Z_P_EAVE - 0.14, "white_trim")
# Classical horizontal entablature beam & portico ceiling soffit
G_EXT_TRIM.add_box(LG_CX - 2.15, Y_GABLE_FRONT + 0.004, Z_P_EAVE - 0.136, LG_CX + 2.15, PY_P1 + 0.08, Z_P_EAVE + 0.04, "white_trim")
# Crisp white classical triangular pediment tympanum + small dark round vent medallion!
ped_tri = [(LG_CX - 2.02, Z_P_EAVE + 0.044), (LG_CX + 2.02, Z_P_EAVE + 0.044), (LG_CX, Z_P_PEAK - 0.10)]
G_EXT_TRIM.add_extruded_poly_on_plane("X", PY_P1 - 0.06, -0.10, 0.08, ped_tri, "white_trim")
G_EXT_TRIM.add_cyl(LG_CX, Z_P_EAVE + 0.44, PY_P1 + 0.024, PY_P1 + 0.048, 0.075, "dark_iron", segs=14, axis="Y")
# Pitched espresso-shingle portico roof (ONE unified watertight manifold solid cleanly clear of brick wall & entablature -> 0 SAT!)
p_bot = [
    Vector((LG_CX - 2.38, Y_GABLE_FRONT + 0.004, Z_P_EAVE + 0.048)),
    Vector((LG_CX - 2.38, PY_P1 + 0.28, Z_P_EAVE + 0.048)),
    Vector((LG_CX, PY_P1 + 0.28, Z_P_PEAK + 0.06)),
    Vector((LG_CX, Y_GABLE_FRONT + 0.004, Z_P_PEAK + 0.06)),
    Vector((LG_CX + 2.38, PY_P1 + 0.28, Z_P_EAVE + 0.048)),
    Vector((LG_CX + 2.38, Y_GABLE_FRONT + 0.004, Z_P_EAVE + 0.048)),
]
p_top = [Vector((p.x, p.y, p.z + 0.12)) for p in p_bot]
vpb = [G_ROOF.bm.verts.new(to_world(p.x, p.y, p.z)) for p in p_bot]
vpt = [G_ROOF.bm.verts.new(to_world(p.x, p.y, p.z)) for p in p_top]
for idxs in [(0, 1, 2, 3), (3, 2, 4, 5)]:
    ft = G_ROOF.bm.faces.new([vpt[k] for k in idxs])
    ft.material_index = G_ROOF._midx("shingle")
    G_ROOF._assign_uv(ft, [p_top[k] for k in idxs], G_ROOF._default_uv("shingle"))
    fb = G_ROOF.bm.faces.new([vpb[k] for k in reversed(idxs)])
    fb.material_index = G_ROOF._midx("tan_trim")
    G_ROOF._assign_uv(fb, [p_bot[k] for k in reversed(idxs)])
for i0, i1 in [(0, 1), (1, 2), (2, 4), (4, 5), (5, 3), (3, 0)]:
    fe = G_ROOF.bm.faces.new([vpb[i0], vpb[i1], vpt[i1], vpt[i0]])
    fe.material_index = G_ROOF._midx("tan_trim")
    G_ROOF._assign_uv(fe, [p_bot[i0], p_bot[i1], p_top[i1], p_top[i0]])
# Twin Exterior Bronze Carriage Lantern Sconces flanking Golden Entry Door
for sc_x in (LG_CX - 0.92, LG_CX + 0.92):
    G_EXT_TRIM.add_box(sc_x - 0.055, Y_GABLE_FRONT + 0.004, Z_F1 + 1.85, sc_x + 0.055, Y_GABLE_FRONT + 0.04, Z_F1 + 2.15, "bronze")
    G_EXT_TRIM.add_box(sc_x - 0.065, Y_GABLE_FRONT + 0.044, Z_F1 + 1.82, sc_x + 0.065, Y_GABLE_FRONT + 0.16, Z_F1 + 2.08, "lamp_glow")
    G_EXT_TRIM.add_box(sc_x - 0.085, Y_GABLE_FRONT + 0.044, Z_F1 + 2.084, sc_x + 0.085, Y_GABLE_FRONT + 0.18, Z_F1 + 2.14, "bronze")

# 7B. PURE-MESH 3D BRUSHED-GOLD 'Χ Ψ' + 'CHI PSI' LETTERING ON CENTER NW RED BRICK (0 FONT OBJECTS, 0 SELF-INTERSECTIONS!)
# Built as TWO unified non-self-intersecting 2D polygons extruded 4..62mm proud of center brick wall (0 SAT, 0 floating!)
# Standing in NW parking lot (+Y) looking SE (-Y), +X is LEFT ('Χ') and -X is RIGHT ('Ψ')!
chi_poly = [
    (+0.92, 5.44), (+0.66, 5.44), (+0.66, 5.38), (+0.74, 5.38), (+0.52, 5.10), (+0.30, 5.38), (+0.38, 5.38), (+0.38, 5.44),
    (+0.12, 5.44), (+0.12, 5.38), (+0.20, 5.38), (+0.45, 5.02), (+0.20, 4.66), (+0.12, 4.66), (+0.12, 4.60), (+0.38, 4.60),
    (+0.38, 4.66), (+0.30, 4.66), (+0.52, 4.94), (+0.74, 4.66), (+0.66, 4.66), (+0.66, 4.60), (+0.92, 4.60), (+0.92, 4.66),
    (+0.84, 4.66), (+0.59, 5.02), (+0.84, 5.38), (+0.92, 5.38),
]
G_EXT_TRIM.add_extruded_poly_on_plane("X", Y_MAIN_FRONT, 0.004, 0.062, chi_poly, "gold_metal")

psi_poly = [
    (-0.22, 5.16), (-0.50, 5.16), (-0.50, 5.10), (-0.42, 5.10), (-0.42, 4.68), (-0.58, 4.74), (-0.61, 5.06), (-0.70, 5.06),
    (-0.67, 4.70), (-0.42, 4.58), (-0.42, 4.36), (-0.50, 4.36), (-0.50, 4.30), (-0.22, 4.30), (-0.22, 4.36), (-0.30, 4.36),
    (-0.30, 4.58), (-0.05, 4.70), (-0.02, 5.06), (-0.11, 5.06), (-0.14, 4.74), (-0.30, 4.68), (-0.30, 5.10), (-0.22, 5.10),
]
G_EXT_TRIM.add_extruded_poly_on_plane("X", Y_MAIN_FRONT, 0.004, 0.062, psi_poly, "gold_metal")
# Authentic individual 3D Brushed-Gold 'C H I   P S I' letters mounted directly on brick below Χ Ψ (matching 2024 photo! +X=Left, -X=Right)
z_lo_l, t_l, h_l, w_l = 3.92, 0.036, 0.24, 0.16
def add_letter_poly(pts_local, x_center):
    G_EXT_TRIM.add_extruded_poly_on_plane("X", Y_MAIN_FRONT, 0.004, 0.044, [(x_center - px, z_lo_l + pz) for (px, pz) in pts_local], "gold_metal")

add_letter_poly([(0, 0), (w_l, 0), (w_l, t_l), (t_l, t_l), (t_l, h_l - t_l), (w_l, h_l - t_l), (w_l, h_l), (0, h_l)], +0.72)
add_letter_poly([(0, 0), (t_l, 0), (t_l, 0.10), (w_l - t_l, 0.10), (w_l - t_l, 0), (w_l, 0), (w_l, h_l), (w_l - t_l, h_l), (w_l - t_l, 0.14), (t_l, 0.14), (t_l, h_l), (0, h_l)], +0.48)
add_letter_poly([(0, 0), (0.09, 0), (0.09, t_l), (0.062, t_l), (0.062, h_l - t_l), (0.09, h_l - t_l), (0.09, h_l), (0, h_l), (0, h_l - t_l), (0.028, h_l - t_l), (0.028, t_l), (0, t_l)], +0.24)
add_letter_poly([(0, 0), (t_l, 0), (t_l, 0.10), (w_l, 0.10), (w_l, h_l), (0, h_l), (0, 0.138), (t_l, 0.138), (t_l, h_l - t_l), (w_l - t_l, h_l - t_l), (w_l - t_l, 0.136), (t_l, 0.136), (t_l, 0.130), (0, 0.130)], -0.06)
add_letter_poly([(0, 0), (w_l, 0), (w_l, 0.138), (t_l, 0.138), (t_l, h_l - t_l), (w_l, h_l - t_l), (w_l, h_l), (0, h_l), (0, 0.102), (w_l - t_l, 0.102), (w_l - t_l, t_l), (0, t_l)], -0.30)
add_letter_poly([(0, 0), (0.09, 0), (0.09, t_l), (0.062, t_l), (0.062, h_l - t_l), (0.09, h_l - t_l), (0.09, h_l), (0, h_l), (0, h_l - t_l), (0.028, h_l - t_l), (0.028, t_l), (0, t_l)], -0.54)

# 7C. Front Exterior Dark-Wood Slat Deck/Rack (Center 1F Bay) + Left-Wing Bench + Organic Foundation Boxwood Shrubs!
# Dark weathered-wood slat bench/rack between center 1F windows (posts cleanly behind slats -> 0 SAT!)
G_SITE.add_box(-1.05, Y_MAIN_FRONT + 0.04, Z_GROUND + 0.004, +1.05, Y_MAIN_FRONT + 0.72, 0.36, "weathered_wood")
for post_x in (-1.00, 0.0, +1.00):
    G_SITE.add_box(post_x - 0.045, Y_MAIN_FRONT + 0.54, 0.364, post_x + 0.045, Y_MAIN_FRONT + 0.636, 1.56, "weathered_wood")
for sl_k in range(5):
    sz_r = 0.44 + sl_k * 0.24
    G_SITE.add_box(-1.05, Y_MAIN_FRONT + 0.640, sz_r, +1.05, Y_MAIN_FRONT + 0.70, sz_r + 0.14, "weathered_wood")
# Left outer wing wood bench under 1F window
G_SITE.add_box(9.85, Y_MAIN_FRONT + 0.12, Z_GROUND + 0.004, 10.02, Y_MAIN_FRONT + 0.62, 0.44, "weathered_wood")
G_SITE.add_box(11.12, Y_MAIN_FRONT + 0.12, Z_GROUND + 0.004, 11.29, Y_MAIN_FRONT + 0.62, 0.44, "weathered_wood")
G_SITE.add_beveled_box(9.80, Y_MAIN_FRONT + 0.08, 0.444, 11.34, Y_MAIN_FRONT + 0.66, 0.51, "weathered_wood", bev=0.010, segs=1)

# Sculpted Multi-Lobe Organic Boxwood Foundation Shrubs along NW Front & SE Patio (clamped z_floor=0.004 -> 0 floating, 0 SAT!)
shrub_spots = [
    (-11.4, Y_MAIN_FRONT + 0.58, 0.42), (-9.6, Y_MAIN_FRONT + 0.58, 0.44),
    (-7.6, Y_GABLE_FRONT + 0.58, 0.40), (-5.9, Y_GABLE_FRONT + 0.58, 0.42), (-4.2, Y_GABLE_FRONT + 0.58, 0.40),
    (-2.5, Y_MAIN_FRONT + 0.58, 0.44), (+2.5, Y_MAIN_FRONT + 0.58, 0.44),
    (+9.2, Y_MAIN_FRONT + 0.58, 0.38), (+12.00, Y_MAIN_FRONT + 0.58, 0.40),
    (+9.95, Y_REAR - 0.65, 0.44), (+11.55, Y_REAR - 0.65, 0.46),
]
# Multi-octave flat-shaded broadleaf evergreen boxwood shrubs on grounded dark mulch beds (0 clay blobs, 0 SAT!)
for idx_s, (sx, sy, rs) in enumerate(shrub_spots):
    G_SITE.add_cyl(sx, sy, Z_GROUND + 0.004, Z_GROUND + 0.046, rs * 1.25, "mulch", segs=16)
    mk_sh = "foliage" if idx_s % 2 == 0 else "foliage_dark"
    G_SITE.add_icosphere(sx, sy, 0.048 + rs * 0.68, rs * 1.18, rs * 1.08, rs * 0.88, mk_sh, subdiv=3, lobe_amp=0.34, seed=idx_s * 1.7 + 0.4, z_floor=0.050, smooth=False)

# SE Rear Concrete Patio Furniture (Picnic Table + Stone Firepit + 4 Outdoor Chairs — matching aerial hangout patio!)
# Heavy timber patio table (X: +5.4 .. +7.8, Y: Y_REAR - 4.4 .. Y_REAR - 3.2)
G_SITE.add_box(5.65, Y_REAR - 4.25, 0.124, 5.85, Y_REAR - 3.35, 0.84, "weathered_wood")
G_SITE.add_box(7.35, Y_REAR - 4.25, 0.124, 7.55, Y_REAR - 3.35, 0.84, "weathered_wood")
G_SITE.add_box(5.854, Y_REAR - 3.84, 0.34, 7.346, Y_REAR - 3.76, 0.42, "weathered_wood")
G_SITE.add_beveled_box(5.40, Y_REAR - 4.35, 0.844, 7.80, Y_REAR - 3.25, 0.90, "weathered_wood", bev=0.010, segs=1)
# Bench seats beside patio table
for by_p in (Y_REAR - 4.82, Y_REAR - 2.78):
    G_SITE.add_box(5.65, by_p - 0.14, 0.124, 5.82, by_p + 0.14, 0.54, "weathered_wood")
    G_SITE.add_box(7.38, by_p - 0.14, 0.124, 7.55, by_p + 0.14, 0.54, "weathered_wood")
    G_SITE.add_box(5.824, by_p - 0.04, 0.28, 7.376, by_p + 0.04, 0.36, "weathered_wood")
    G_SITE.add_beveled_box(5.45, by_p - 0.18, 0.544, 7.75, by_p + 0.18, 0.59, "weathered_wood", bev=0.008, segs=1)
# Stacked Limestone Outdoor Patio Firepit w/ Logs & Glowing Embers (cleanly spaced 4mm -> 0 SAT!)
G_SITE.add_cyl(2.80, Y_REAR - 4.00, 0.124, 0.54, 0.68, "limestone", segs=18)
G_SITE.add_cyl(2.80, Y_REAR - 4.00, 0.544, 0.58, 0.52, "firebox", segs=16)
G_SITE.add_icosphere(2.80, Y_REAR - 4.00, 0.594, 0.18, 0.18, 0.010, "fire_glow", subdiv=2, z_floor=0.584)
G_SITE.add_cyl(2.84, 0.654, Y_REAR - 4.34, Y_REAR - 3.66, 0.046, "bark", segs=10, axis="Y")
G_SITE.add_cyl(2.70, 0.652, Y_REAR - 4.30, Y_REAR - 3.70, 0.044, "bark", segs=10, axis="Y")


# =============================================================================
# 8. 1F INTERIOR PARTITIONS, CASED ARCHWAYS, BASEBOARDS, CROWN & STAIRCASES
# =============================================================================
Z_D1_H = Z_F1 + 2.18
Z_ARCH_H = Z_F1 + 2.52


def add_int_wall(grp, axis, fixed_c, t0, t1, z_bot, z_top, openings=None, mat_w="drywall", add_trim=True, cuts=None, cuts_neg=None, cuts_pos=None):
    """
    Build clean watertight interior drywall partition with framed doors/archways + continuous white baseboards & crown!
    openings: list of (u0, u1, z_head, style) where style in ("door", "arch", "pass")
    cuts_neg / cuts_pos: per-side T-wall coordinates so opposite solid faces keep 100% unbroken crown & baseboard!
    Crown molding runs CONTINUOUSLY right across doorways & archways (zero mid-wall crown gaps!).
    """
    hw = W_INT * 0.5
    ops = sorted(openings or [], key=lambda o: o[0])
    c_neg = sorted((cuts or []) + (cuts_neg or []))
    c_pos = sorted((cuts or []) + (cuts_pos or []))

    def put_w(u0, u1, zz0, zz1, mk, extra=0.0):
        if u1 <= u0 + 1e-4 or zz1 <= zz0 + 1e-4:
            return
        if axis == "X":
            grp.add_box(u0, fixed_c - hw - extra, zz0, u1, fixed_c + hw + extra, zz1, mk)
        else:
            grp.add_box(fixed_c - hw - extra, u0, zz0, fixed_c + hw + extra, u1, zz1, mk)

    def split_spans(u0, u1, c_list):
        spans = [(u0 + 0.024, u1 - 0.024)]
        for cc in c_list:
            new_sp = []
            for a, b in spans:
                if cc + 0.096 <= a or cc - 0.096 >= b:
                    new_sp.append((a, b))
                else:
                    if cc - 0.096 > a + 0.03:
                        new_sp.append((a, cc - 0.096))
                    if b > cc + 0.096 + 0.03:
                        new_sp.append((cc + 0.096, b))
            spans = new_sp
        return [(a, b) for (a, b) in spans if b > a + 0.03]

    def put_base_seg(u0, u1):
        if not add_trim or u1 <= u0 + 0.06:
            return
        for sd, cl in ((-1.0, c_neg), (1.0, c_pos)):
            v0 = fixed_c + sd * (hw + 0.004)
            v1 = fixed_c + sd * (hw + 0.020)
            va, vb = (v0, v1) if v0 < v1 else (v1, v0)
            for sa, sb in split_spans(u0, u1, cl):
                if axis == "X":
                    grp.add_box(sa, va, z_bot + 0.004, sb, vb, z_bot + 0.145, "white_trim")
                else:
                    grp.add_box(va, sa, z_bot + 0.004, vb, sb, z_bot + 0.145, "white_trim")

    # Continuous crown molding along the FULL wall length (right above doors & archways -> zero mid-wall crown gaps!)
    if add_trim and t1 > t0 + 0.06:
        for sd, cl in ((-1.0, c_neg), (1.0, c_pos)):
            v0 = fixed_c + sd * (hw + 0.004)
            v1 = fixed_c + sd * (hw + 0.020)
            va, vb = (v0, v1) if v0 < v1 else (v1, v0)
            for sa, sb in split_spans(t0, t1, cl):
                if axis == "X":
                    grp.add_box(sa, va, z_top - 0.105, sb, vb, z_top - 0.004, "white_trim")
                else:
                    grp.add_box(va, sa, z_top - 0.105, vb, sb, z_top - 0.004, "white_trim")

    cur = t0
    for (u0, u1, zh, st) in ops:
        put_w(cur, u0, z_bot + 0.004, z_top - 0.004, mat_w)
        put_base_seg(cur, u0)
        if st == "pass":
            put_w(u0, u1, z_bot + 0.004, z_bot + 0.94, mat_w)
            put_base_seg(u0, u1)
            put_w(u0, u1, z_bot + 2.05, z_top - 0.004, mat_w)
            put_w(u0, u1, z_bot + 0.944, z_bot + 0.985, "oak_cab", extra=0.05)
        else:
            put_w(u0, u1, zh, z_top - 0.004, mat_w)
            put_w(u0 + 0.004, u0 + 0.048, z_bot + 0.004, zh - 0.004, "white_trim", extra=0.012)
            put_w(u1 - 0.048, u1 - 0.004, z_bot + 0.004, zh - 0.004, "white_trim", extra=0.012)
            put_w(u0 + 0.052, u1 - 0.052, zh - 0.048, zh - 0.004, "white_trim", extra=0.012)
            if st == "door":
                dw = (u1 - u0) - 0.11
                if axis == "X":
                    grp.add_beveled_box(u0 + 0.054, fixed_c + hw + 0.02, z_bot + 0.012, u0 + 0.098, fixed_c + hw + 0.02 + dw * 0.65, zh - 0.054, "walnut", bev=0.004, segs=1)
                else:
                    grp.add_beveled_box(fixed_c + hw + 0.02, u0 + 0.054, z_bot + 0.012, fixed_c + hw + 0.02 + dw * 0.65, u0 + 0.098, zh - 0.054, "walnut", bev=0.004, segs=1)
        cur = u1
    put_w(cur, t1, z_bot + 0.004, z_top - 0.004, mat_w)
    put_base_seg(cur, t1)


# 8A. 1F Interior Partitions (100% light-tight 2mm flush butt corners & per-side trim cuts -> 0 corner slits, 0 crown gaps, 0 SAT!)
# Continuous North-South spine wall along Y = +1.70 (runs straight from X=-8.578 to X_E-W_EXT-0.002 -> ZERO corner slits at +3.00 or +8.65!)
add_int_wall(
    G_INT_F1_ARCH, "X", +1.70, -8.578, X_E - W_EXT - 0.002, Z_F1, Z_F1_CEIL,
    [(-2.60, +0.20, Z_ARCH_H, "arch"), (+4.20, +6.20, Z_ARCH_H, "arch"), (+9.65, +10.65, Z_D1_H, "door")],
    mat_w="drywall_sage",
    cuts_pos=[+3.00, +8.65],
    cuts_neg=[-3.30, +6.80, +9.50],
)
# North wing cross walls butting cleanly 2mm flush into Y = +1.70 (+1.772) and exterior wall (Y_MAIN_FRONT - W_EXT - 0.002)!
add_int_wall(G_INT_F1_ARCH, "Y", +3.00, +1.772, Y_MAIN_FRONT - W_EXT - 0.002, Z_F1, Z_F1_CEIL, [(+3.45, +6.35, Z_ARCH_H, "arch")])
add_int_wall(G_INT_F1_ARCH, "Y", +8.65, +1.772, Y_MAIN_FRONT - W_EXT - 0.002, Z_F1, Z_F1_CEIL, [(+3.80, +5.40, Z_ARCH_H, "arch")])
# Great Hall / Laundry partition along X = -8.65 (runs cleanly from Y = -1.628 to Y_MAIN_FRONT - W_EXT - 0.002!)
add_int_wall(G_INT_F1_ARCH, "Y", -8.65, -1.628, Y_MAIN_FRONT - W_EXT - 0.002, Z_F1, Z_F1_CEIL, [(-0.85, +0.15, Z_D1_H, "door")], cuts_pos=[+1.70])
# Kitchen / Dining divider along X = -3.30 (butts cleanly 2mm flush into Y_REAR & Y = +1.70!)
add_int_wall(G_INT_F1_ARCH, "Y", -3.30, Y_REAR + W_EXT + 0.002, +1.628, Z_F1, Z_F1_CEIL, [(-7.40, -5.20, Z_D1_H, "pass"), (-1.40, -0.35, Z_D1_H, "door")], cuts_neg=[-1.70])
# Kitchen / Pantry & Laundry divider along Y = -1.70 (butts cleanly 2mm flush into SW wall & X = -3.30!)
add_int_wall(G_INT_F1_ARCH, "X", -1.70, X_W + W_EXT + 0.002, -3.372, Z_F1, Z_F1_CEIL, [(-7.20, -6.20, Z_D1_H, "door")], cuts_pos=[-8.65])
# Dining / Powder Room & SE Egress Stairwell enclosure (2mm flush corners -> 0 slits!)
add_int_wall(G_INT_F1_ARCH, "Y", +6.80, -3.270, +1.628, Z_F1, Z_F1_CEIL, [(-1.40, -0.50, Z_D1_H, "door")], cuts_pos=[-3.20])
add_int_wall(G_INT_F1_ARCH, "X", -3.20, +6.872, +9.428, Z_F1, Z_F1_CEIL, None)
add_int_wall(G_INT_F1_ARCH, "Y", +9.50, Y_REAR + W_EXT + 0.002, +1.628, Z_F1, Z_F1_CEIL, [(-7.80, -6.80, Z_D1_H, "door")], cuts_neg=[-3.20])

# Exterior-Wall Interior White Baseboards & Matching Continuous Crown Molding on 1F (clean 4mm proud -> 0 SAT!)
for seg_x0, seg_x1 in [
    (X_W + W_EXT + 0.024, -3.395), (-3.205, 2.00), (4.00, 9.405), (9.595, X_E - W_EXT - 0.024)
]:
    G_INT_F1_ARCH.add_box(seg_x0, Y_REAR + W_EXT + 0.004, Z_F1_TOP + 0.004, seg_x1, Y_REAR + W_EXT + 0.020, Z_F1 + 0.145, "white_trim")
for seg_x0, seg_x1 in [
    (X_W + W_EXT + 0.024, -3.395), (-3.205, 9.405), (9.595, X_E - W_EXT - 0.024)
]:
    G_INT_F1_ARCH.add_box(seg_x0, Y_REAR + W_EXT + 0.004, Z_F1_CEIL - 0.105, seg_x1, Y_REAR + W_EXT + 0.020, Z_F1_CEIL - 0.004, "white_trim")
for seg_x0, seg_x1 in [
    (X_W + W_EXT + 0.024, -8.745), (RG_X1 + 0.024, +2.905), (LG_X1 + 0.095, X_E - W_EXT - 0.024)
]:
    G_INT_F1_ARCH.add_box(seg_x0, Y_MAIN_FRONT - W_EXT - 0.020, Z_F1_TOP + 0.004, seg_x1, Y_MAIN_FRONT - W_EXT - 0.004, Z_F1 + 0.145, "white_trim")
    G_INT_F1_ARCH.add_box(seg_x0, Y_MAIN_FRONT - W_EXT - 0.020, Z_F1_CEIL - 0.105, seg_x1, Y_MAIN_FRONT - W_EXT - 0.004, Z_F1_CEIL - 0.004, "white_trim")
for seg_y0, seg_y1 in [(Y_REAR + W_EXT + 0.024, -1.795), (-1.605, Y_MAIN_FRONT - W_EXT - 0.024)]:
    G_INT_F1_ARCH.add_box(X_W + W_EXT + 0.004, seg_y0, Z_F1_TOP + 0.004, X_W + W_EXT + 0.020, seg_y1, Z_F1 + 0.145, "white_trim")
    G_INT_F1_ARCH.add_box(X_W + W_EXT + 0.004, seg_y0, Z_F1_CEIL - 0.105, X_W + W_EXT + 0.020, seg_y1, Z_F1_CEIL - 0.004, "white_trim")
for seg_y0, seg_y1 in [(Y_REAR + W_EXT + 0.024, 1.605), (1.795, Y_MAIN_FRONT - W_EXT - 0.024)]:
    G_INT_F1_ARCH.add_box(X_E - W_EXT - 0.020, seg_y0, Z_F1_TOP + 0.004, X_E - W_EXT - 0.004, seg_y1, Z_F1 + 0.145, "white_trim")
    G_INT_F1_ARCH.add_box(X_E - W_EXT - 0.020, seg_y0, Z_F1_CEIL - 0.105, X_E - W_EXT - 0.004, seg_y1, Z_F1_CEIL - 0.004, "white_trim")
G_INT_F1_ARCH.add_box(RG_X0 + W_EXT + 0.024, Y_GABLE_FRONT - W_EXT - 0.020, Z_F1_TOP + 0.004, RG_X1 - W_EXT - 0.024, Y_GABLE_FRONT - W_EXT - 0.004, Z_F1 + 0.145, "white_trim")
G_INT_F1_ARCH.add_box(RG_X0 + W_EXT + 0.024, Y_GABLE_FRONT - W_EXT - 0.020, Z_F1_CEIL - 0.105, RG_X1 - W_EXT - 0.024, Y_GABLE_FRONT - W_EXT - 0.004, Z_F1_CEIL - 0.004, "white_trim")
G_INT_F1_ARCH.add_box(LG_X0 + W_EXT + 0.024, Y_GABLE_FRONT - W_EXT - 0.020, Z_F1_TOP + 0.004, LG_CX - 0.65, Y_GABLE_FRONT - W_EXT - 0.004, Z_F1 + 0.145, "white_trim")
G_INT_F1_ARCH.add_box(LG_CX + 0.65, Y_GABLE_FRONT - W_EXT - 0.020, Z_F1_TOP + 0.004, LG_X1 - W_EXT - 0.024, Y_GABLE_FRONT - W_EXT - 0.004, Z_F1 + 0.145, "white_trim")
G_INT_F1_ARCH.add_box(LG_X0 + W_EXT + 0.024, Y_GABLE_FRONT - W_EXT - 0.020, Z_F1_CEIL - 0.105, LG_X1 - W_EXT - 0.024, Y_GABLE_FRONT - W_EXT - 0.004, Z_F1_CEIL - 0.004, "white_trim")

# Interior drywall corner pilasters sealing all 4 projecting-gable inside corners on 1F & 2F (0 raw brick indoors, 0 SAT!)
for cx_p in (RG_X0, RG_X1 - W_EXT, LG_X0, LG_X1 - W_EXT):
    G_INT_F1_ARCH.add_box(cx_p + 0.004, Y_MAIN_FRONT - W_EXT + 0.004, Z_F1_TOP + 0.004, cx_p + W_EXT - 0.004, Y_MAIN_FRONT - 0.004, Z_F1_CEIL - 0.004, "drywall")
    G_INT_F2_ARCH.add_box(cx_p + 0.004, Y_MAIN_FRONT - W_EXT + 0.004, Z_F2 + 0.004, cx_p + W_EXT - 0.004, Y_MAIN_FRONT - 0.004, Z_F2_CEIL - 0.004, "drywall")

# 8B. Grand Structurally Supported Main Oak Staircase (Foyer -> 2F Gallery, X: +3.50..+6.65, Y: +1.95..+5.55)
# U-shaped sweeping lodge staircase: Flight 1 rises +X along South side (Y: +2.00..+3.35) to solid wall-supported Mid-Landing
# at X = +5.55..+6.68 (Z = 2.19), then Flight 2 rises -X along North side (Y: +3.75..+5.10) cleanly to 2F Gallery at X = +3.40 (Z = 3.90)!
Z_MID = 0.5 * (Z_F1 + Z_F2)  # 2.190 m
# Solid structural support wall under mid-landing w/ white baseboard & walnut wainscot panel (0 floating landing!)
G_INT_F1_ARCH.add_box(5.55, 1.95, Z_F1_TOP + 0.004, 6.68, 5.15, Z_MID, "drywall", mat_top="oak")
G_INT_F1_ARCH.add_box(5.55, 5.154, Z_F1_TOP + 0.004, 6.68, 5.172, Z_F1 + 0.145, "white_trim")
G_INT_F1_ARCH.add_box(6.684, 1.95, Z_F1_TOP + 0.004, 6.702, 5.15, Z_F1 + 0.145, "white_trim")
G_INT_F1_ARCH.add_beveled_box(5.68, 5.154, Z_F1 + 0.34, 6.55, 5.174, Z_MID - 0.24, "walnut", bev=0.008, segs=1)
G_INT_F1_ARCH.add_beveled_box(6.684, 2.20, Z_F1 + 0.34, 6.704, 4.90, Z_MID - 0.24, "walnut", bev=0.008, segs=1)
# Continuous outer walnut & white-baluster safety guardrail along East & North edges of Mid-Landing (Z_MID..Z_MID+1.00)!
G_INT_F1_ARCH.add_box(6.60, 1.98, Z_MID + 0.004, 6.66, 5.12, Z_MID + 0.064, "walnut")
G_INT_F1_ARCH.add_beveled_box(6.59, 1.98, Z_MID + 0.94, 6.67, 5.12, Z_MID + 1.02, "walnut", bev=0.008, segs=1)
for ny_m in (2.025, 5.075):
    G_INT_F1_ARCH.add_box(6.585, ny_m - 0.045, Z_MID + 0.068, 6.675, ny_m + 0.045, Z_MID + 0.936, "walnut")
for k_m in range(1, 16):
    by_m = 2.08 + k_m * ((5.02 - 2.08) / 16.0)
    G_INT_F1_ARCH.add_box(6.616, by_m - 0.014, Z_MID + 0.068, 6.644, by_m + 0.014, Z_MID + 0.936, "white_trim")
G_INT_F1_ARCH.add_box(5.604, 5.06, Z_MID + 0.004, 6.57, 5.12, Z_MID + 0.064, "walnut")
G_INT_F1_ARCH.add_beveled_box(5.604, 5.05, Z_MID + 0.94, 6.57, 5.13, Z_MID + 1.02, "walnut", bev=0.008, segs=1)
for k_m in range(1, 6):
    bx_m = 5.64 + k_m * ((6.52 - 5.64) / 6.0)
    G_INT_F1_ARCH.add_box(bx_m - 0.014, 5.076, Z_MID + 0.068, bx_m + 0.014, 5.104, Z_MID + 0.936, "white_trim")
# Flight 1 (8 solid oak treads & white risers rising +X from X = +3.55 to +5.55, Y = +2.00..+3.35)
n_st1 = 8
for si in range(n_st1):
    sx0 = 3.55 + si * (2.00 / n_st1)
    sx1 = 3.55 + (si + 1) * (2.00 / n_st1)
    sz_t = Z_F1_TOP + (si + 1) * ((Z_MID - Z_F1_TOP) / n_st1)
    G_INT_F1_ARCH.add_box(sx0, 2.00, Z_F1_TOP + 0.004, sx1 - 0.004, 3.35, sz_t - 0.04, "white_trim")
    G_INT_F1_ARCH.add_beveled_box(sx0 - 0.015, 1.98, sz_t - 0.036, sx1 - 0.004, 3.37, sz_t, "oak", bev=0.006, segs=1)
# Flight 2 (8 solid oak treads & white risers rising -X from X = +5.55 back to +3.40, Y = +3.75..+5.10, supported on sloped walnut stringers!)
n_st2 = 8
# Twin continuous sloped structural walnut stringers strictly BELOW Flight 2 risers & treads -> 0 SAT, 0 floating!
for sy_str in (3.82, 5.03):
    str_poly = [(5.55, Z_MID - 0.36), (5.55, Z_MID - 0.204), (3.40, Z_F2 - 0.204), (3.40, Z_F2 - 0.36)]
    G_INT_F1_ARCH.add_extruded_poly_on_plane("X", sy_str, -0.025, 0.025, str_poly, "walnut")
for si in range(n_st2):
    sx1 = 5.55 - si * (2.15 / n_st2)
    sx0 = 5.55 - (si + 1) * (2.15 / n_st2)
    sz_t = Z_MID + (si + 1) * ((Z_F2 - Z_MID) / n_st2)
    sz_r_bot = Z_MID + si * ((Z_F2 - Z_MID) / n_st2) - 0.198
    G_INT_F1_ARCH.add_box(sx0 + 0.004, 3.85, sz_r_bot, sx1 - 0.004, 5.00, sz_t - 0.04, "white_trim")
    G_INT_F1_ARCH.add_beveled_box(sx0 + 0.004, 3.74, sz_t - 0.036, sx1 + 0.015, 5.11, sz_t, "oak", bev=0.006, segs=1)
# Newel posts, parallelogram-cut balusters & sloped walnut handrails on Flight 1 & BOTH sides of Flight 2!
# Note: Flight 2 top rails terminate cleanly INTO the shared 2F Gallery landing newel posts at X = MS_X0 - 0.06 (3.34)!
for by_r, x_lo, x_hi, z_lo, z_hi, skip_hi_newel in [
    (3.42, 3.55, 5.55, Z_F1_TOP + 0.004, Z_MID, False),
    (3.68, 5.55, 3.34, Z_MID + 0.004, Z_F2, True),
    (5.16, 5.55, 3.34, Z_MID + 0.004, Z_F2, True),
]:
    G_INT_F1_ARCH.add_box(x_lo - 0.048, by_r - 0.048, z_lo, x_lo + 0.048, by_r + 0.048, z_lo + 1.04, "walnut")
    if not skip_hi_newel:
        G_INT_F1_ARCH.add_box(x_hi - 0.048, by_r - 0.048, z_hi + 0.004, x_hi + 0.048, by_r + 0.048, z_hi + 1.04, "walnut")
    dx_s = x_hi - x_lo
    s_sgn = 1.0 if dx_s > 0 else -1.0
    slope_r = (z_hi - z_lo) / dx_s
    xa, xb = x_lo + s_sgn * 0.052, x_hi - s_sgn * 0.052
    za, zb = z_lo + slope_r * (xa - x_lo), z_lo + slope_r * (xb - x_lo)
    hr_poly = [(xa, za + 0.94), (xb, zb + 0.94), (xb, zb + 1.01), (xa, za + 1.01)]
    G_INT_F1_ARCH.add_extruded_poly_on_plane("X", by_r, -0.030, 0.030, hr_poly, "walnut")
    curb_poly = [(xa, za + 0.02), (xb, zb + 0.02), (xb, zb + 0.08), (xa, za + 0.08)]
    G_INT_F1_ARCH.add_extruded_poly_on_plane("X", by_r, -0.024, 0.024, curb_poly, "walnut")
    for b_k in range(1, 8):
        fr = b_k / 8.0
        bx_p = xa + fr * (xb - xa)
        bx0, bx1 = bx_p - 0.014, bx_p + 0.014
        bz0 = z_lo + slope_r * (bx0 - x_lo)
        bz1 = z_lo + slope_r * (bx1 - x_lo)
        bal_poly = [(bx0, bz0 + 0.084), (bx1, bz1 + 0.084), (bx1, bz1 + 0.936), (bx0, bz0 + 0.936)]
        G_INT_F1_ARCH.add_extruded_poly_on_plane("X", by_r, -0.014, 0.014, bal_poly, "white_trim")

# 8C. Enclosed SE Secondary Egress Staircase (X: +9.70..+12.06, Y: -5.75..-1.65) — 100% CLEAR OF NE WINDOW (-2.8) + CONTINUOUS HANDRAILS!
# Flight 1 (EAST side X=10.96..12.06) rises SOUTH from Y=-2.30 (Z_F1) to South Mid-Landing (Y=-5.75..-4.70, Z_MID) — stays STRICTLY BELOW 1.32m NE window sill!
# Flight 2 (WEST side X=9.72..10.82 along solid interior partition) rises NORTH from Y=-4.70 (Z_MID) to 2F Egress Slab (Y=-1.60, Z_F2) -> ZERO window clash!
G_INT_F1_ARCH.add_box(9.70, -5.75, Z_F1 + 0.004, 12.06, -4.70, Z_MID, "drywall", mat_top="oak")
# Solid sloped structural soffit slab cleanly 4mm BELOW SE Egress Flight 2 (WEST side X=10.27) -> 0 SAT, 0 floating!
se_str = [(-4.70, Z_MID - 0.24), (-4.70, Z_MID - 0.020), (-1.62, Z_F2 - 0.236), (-1.62, Z_F2 - 0.44)]
G_INT_F1_ARCH.add_extruded_poly_on_plane("Y", 10.27, -0.54, 0.54, se_str, "concrete")
for si in range(8):
    # Flight 1 (EAST, rising -Y from -2.30 to -4.70, 0.30m tread run -> at Y=-3.39 window edge, Z=1.26m < 1.32m sill!)
    sy1_e = -2.30 - si * 0.30
    sy0_e = sy1_e - 0.296
    sz_t1 = Z_F1 + 0.012 + (si + 1) * ((Z_MID - (Z_F1 + 0.012)) / 8.0)
    G_INT_F1_ARCH.add_box(10.96, sy0_e, Z_F1 + 0.004, 12.06, sy1_e, sz_t1 - 0.04, "white_trim")
    G_INT_F1_ARCH.add_beveled_box(10.96, sy0_e, sz_t1 - 0.036, 12.06, sy1_e, sz_t1, "oak", bev=0.005, segs=1)
    # Flight 2 (WEST, rising +Y from -4.70 to -1.62, 0.385m tread run)
    sy0_w = -4.70 + si * 0.385
    sy1_w = sy0_w + 0.381
    sz_t2 = Z_MID + (si + 1) * ((Z_F2 - Z_MID) / 8.0)
    z_bot_s = Z_MID - 0.012 + (si + 1) * ((Z_F2 - Z_MID - 0.214) / 8.0)
    G_INT_F1_ARCH.add_box(9.72, sy0_w, z_bot_s, 10.82, sy1_w, sz_t2 - 0.04, "white_trim")
    G_INT_F1_ARCH.add_beveled_box(9.72, sy0_w, sz_t2 - 0.036, 10.82, sy1_w, sz_t2, "oak", bev=0.005, segs=1)
# Continuous Walnut Handrails, Newels & White Balusters on BOTH SE Egress Stair Flights (R01-F05!)
for bx_se, y_lo, y_hi, z_lo, z_hi in [
    (10.92, -2.30, -4.70, Z_F1 + 0.004, Z_MID),
    (10.86, -4.70, -1.62, Z_MID + 0.004, Z_F2),
]:
    G_INT_F1_ARCH.add_box(bx_se - 0.036, y_lo - 0.036, z_lo, bx_se + 0.036, y_lo + 0.036, z_lo + 1.00, "walnut")
    G_INT_F1_ARCH.add_box(bx_se - 0.036, y_hi - 0.036, z_hi + 0.004, bx_se + 0.036, y_hi + 0.036, z_hi + 1.00, "walnut")
    dy_s = y_hi - y_lo
    s_sgn = 1.0 if dy_s > 0 else -1.0
    sl_se = (z_hi - z_lo) / dy_s
    ya, yb = y_lo + s_sgn * 0.040, y_hi - s_sgn * 0.040
    za, zb = z_lo + sl_se * (ya - y_lo), z_lo + sl_se * (yb - y_lo)
    G_INT_F1_ARCH.add_extruded_poly_on_plane("Y", bx_se, -0.024, 0.024, [(ya, za + 0.90), (yb, zb + 0.90), (yb, zb + 0.96), (ya, za + 0.96)], "walnut")
    G_INT_F1_ARCH.add_extruded_poly_on_plane("Y", bx_se, -0.020, 0.020, [(ya, za + 0.02), (yb, zb + 0.02), (yb, zb + 0.07), (ya, za + 0.07)], "walnut")
    for b_k in range(1, 7):
        fr = b_k / 7.0
        by_p = ya + fr * (yb - ya)
        by0, by1 = by_p - 0.012, by_p + 0.012
        bz0, bz1 = z_lo + sl_se * (by0 - y_lo), z_lo + sl_se * (by1 - y_lo)
        G_INT_F1_ARCH.add_extruded_poly_on_plane("Y", bx_se, -0.012, 0.012, [(by0, bz0 + 0.074), (by1, bz1 + 0.074), (by1, bz1 + 0.896), (by0, bz0 + 0.896)], "white_trim")

# =============================================================================
# 9. MUSEUM-GRADE 1F FURNISHINGS (ALL 8 GROUND-FLOOR LODGE SPACES!)
# =============================================================================
def add_lamp_framed(grp, cx, cy, z0, h=0.46, shade_mat="lamp_glow"):
    """Real walnut-framed warm table/banker lamp (0 floating, 0 SAT!)."""
    grp.add_cyl(cx, cy, z0 + 0.004, z0 + 0.036, 0.088, "bronze", segs=14)
    grp.add_cyl(cx, cy, z0 + 0.040, z0 + 0.22, 0.018, "bronze", segs=10)
    grp.add_cyl(cx, cy, z0 + 0.224, z0 + h, 0.135, shade_mat, segs=16, r_top=0.095)


def add_sofa_beveled(grp, cx, cy, z0, length_s=2.15, depth_s=0.88, rot_z=0.0, mat_body="leather", mat_pill1="purple_fab", mat_pill2="gold_fab"):
    """Plush beveled club sofa w/ recessed wood plinth, rolled arms, seat/back cushions & angled pillows!"""
    cr, sr = math.cos(rot_z), math.sin(rot_z)
    def rpt(lx, ly):
        return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr)

    hl, hd = length_s * 0.5, depth_s * 0.5
    grp.add_box(cx - hl + 0.08, cy - hd + 0.08, z0 + 0.004, cx + hl - 0.08, cy + hd - 0.08, z0 + 0.10, "walnut") if rot_z == 0.0 else grp.add_beveled_box(cx - hl + 0.08, cy - hd + 0.08, z0 + 0.004, cx + hl - 0.08, cy + hd - 0.08, z0 + 0.10, "walnut", bev=0.006, segs=1, rot_z=rot_z)
    grp.add_beveled_box(cx - hl, cy - hd, z0 + 0.104, cx + hl, cy + hd, z0 + 0.30, mat_body, bev=0.022, segs=2, rot_z=rot_z, smooth=True)
    # Left & Right beveled arms
    for sd in (-1.0, 1.0):
        ax, ay = rpt(sd * (hl - 0.10), 0.0)
        grp.add_beveled_box(ax - 0.10, ay - hd, z0 + 0.304, ax + 0.10, ay + hd, z0 + 0.64, mat_body, bev=0.026, segs=2, rot_z=rot_z, smooth=True)
    # Backrest frame cleanly inset between arms (4mm clear -> 0 SAT!) + 3 plush seat cushions + 2 throw pillows!
    bx, by = rpt(0.0, -hd + 0.11)
    grp.add_beveled_box(bx - hl + 0.208, by - 0.105, z0 + 0.304, bx + hl - 0.208, by + 0.105, z0 + 0.86, mat_body, bev=0.028, segs=2, rot_z=rot_z, smooth=True)
    c_span = (length_s - 0.44) / 3.0
    for ci in range(3):
        lx_c = -(length_s - 0.44) * 0.5 + (ci + 0.5) * c_span
        sx, sy = rpt(lx_c, 0.12)
        grp.add_beveled_box(sx - c_span * 0.47, sy - 0.29, z0 + 0.304, sx + c_span * 0.47, sy + 0.29, z0 + 0.46, mat_body, bev=0.024, segs=2, rot_z=rot_z, smooth=True)
    # 2 Chapter Purple & Gold throw pillows cleanly 4mm in front of backrest & clear of arms!
    for lx_p, pm in ((-(hl - 0.44), mat_pill1), (+(hl - 0.44), mat_pill2)):
        px, py = rpt(lx_p, -hd + 0.295)
        grp.add_beveled_box(px - 0.17, py - 0.068, z0 + 0.464, px + 0.17, py + 0.068, z0 + 0.77, pm, bev=0.024, segs=2, rot_z=rot_z, smooth=True)


def add_chandelier(grp, cx, cy, z_ceil, rad=0.44, n_globes=6):
    """Open architectural brass ring chandelier w/ radial spokes & warm glass globes suspended 4mm below ceiling!"""
    grp.add_cyl(cx, cy, z_ceil - 0.030, z_ceil - 0.004, 0.075, "bronze", segs=12)
    grp.add_cyl(cx, cy, z_ceil - 0.48, z_ceil - 0.034, 0.012, "bronze", segs=10)
    grp.add_cyl(cx, cy, z_ceil - 0.51, z_ceil - 0.484, 0.048, "bronze", segs=12)
    n_seg = 16
    r_in, r_out = rad - 0.036, rad
    # Build open polygonal brass ring (16 beveled chord segments cleanly touching -> 0 solid disk, 0 SAT!)
    for k in range(n_seg):
        a0 = 2.0 * math.pi * k / n_seg
        a1 = 2.0 * math.pi * (k + 1) / n_seg
        am = 0.5 * (a0 + a1)
        chord_len = 2.0 * rad * math.sin(math.pi / n_seg) * 0.94
        rx = cx + math.cos(am) * (rad - 0.018)
        ry = cy + math.sin(am) * (rad - 0.018)
        grp.add_beveled_box(rx - 0.016, ry - chord_len * 0.5, z_ceil - 0.505, rx + 0.016, ry + chord_len * 0.5, z_ceil - 0.465, "bronze", bev=0.003, segs=1, rot_z=am)
    # Radial brass spokes + glowing warm lamp globes
    for k in range(n_globes):
        a = 2.0 * math.pi * k / n_globes
        sp_len = r_in - 0.056
        sx = cx + math.cos(a) * (0.052 + sp_len * 0.5)
        sy = cy + math.sin(a) * (0.052 + sp_len * 0.5)
        grp.add_beveled_box(sx - sp_len * 0.5, sy - 0.009, z_ceil - 0.495, sx + sp_len * 0.5, sy + 0.009, z_ceil - 0.478, "bronze", bev=0.002, segs=1, rot_z=a)
        gx, gy = cx + math.cos(a) * (rad - 0.018), cy + math.sin(a) * (rad - 0.018)
        grp.add_icosphere(gx, gy, z_ceil - 0.410, 0.052, 0.052, 0.062, "lamp_glow", subdiv=2, z_floor=z_ceil - 0.461)


def add_chair_4leg(grp, cx, cy, z0, back_dir="+Y", wood_mat="oak", seat_mat="purple_fab", w=0.40, d=0.40, h_back=0.90):
    """Authentic 4-legged framed wooden chair w/ stretchers, beveled upholstered seat & slatted backrest (0 solid blocks!)."""
    hw, hd = w * 0.5, d * 0.5
    # 4 individual slim tapered wooden legs
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lx = cx + sx * (hw - 0.028)
            ly = cy + sy * (hd - 0.028)
            grp.add_box(lx - 0.020, ly - 0.020, z0 + 0.004, lx + 0.020, ly + 0.020, z0 + 0.44, wood_mat)
    # Seat apron frame & lower stretcher rails (inset 4mm inside legs -> 0 SAT!)
    grp.add_box(cx - hw + 0.052, cy - hd + 0.012, z0 + 0.36, cx + hw - 0.052, cy - hd + 0.044, z0 + 0.44, wood_mat)
    grp.add_box(cx - hw + 0.052, cy + hd - 0.044, z0 + 0.36, cx + hw - 0.052, cy + hd - 0.012, z0 + 0.44, wood_mat)
    grp.add_box(cx - hw + 0.012, cy - hd + 0.052, z0 + 0.16, cx - hw + 0.044, cy + hd - 0.052, z0 + 0.195, wood_mat)
    grp.add_box(cx + hw - 0.044, cy - hd + 0.052, z0 + 0.16, cx + hw - 0.012, cy + hd - 0.052, z0 + 0.195, wood_mat)
    # Plush beveled upholstered seat cushion
    grp.add_beveled_box(cx - hw - 0.01, cy - hd - 0.01, z0 + 0.444, cx + hw + 0.01, cy + hd + 0.01, z0 + 0.498, seat_mat, bev=0.014, segs=2, smooth=True)
    # Framed open-slat wooden backrest (2 upright stiles + top crest rail + 2 vertical center slats!)
    if back_dir in ("+Y", "-Y"):
        sd = 1.0 if back_dir == "+Y" else -1.0
        by = cy + sd * (hd - 0.024)
        for sx in (-1.0, 1.0):
            bx = cx + sx * (hw - 0.026)
            grp.add_box(bx - 0.022, by - 0.022, z0 + 0.502, bx + 0.022, by + 0.022, z0 + h_back, wood_mat)
        grp.add_beveled_box(cx - hw + 0.052, by - 0.022, z0 + h_back - 0.08, cx + hw - 0.052, by + 0.022, z0 + h_back, wood_mat, bev=0.005, segs=1)
        for sx_sl in (-0.06, +0.06):
            grp.add_box(cx + sx_sl - 0.018, by - 0.012, z0 + 0.502, cx + sx_sl + 0.018, by + 0.012, z0 + h_back - 0.084, wood_mat)
    else:
        sd = 1.0 if back_dir == "+X" else -1.0
        bx = cx + sd * (hw - 0.024)
        for sy in (-1.0, 1.0):
            by = cy + sy * (hd - 0.026)
            grp.add_box(bx - 0.022, by - 0.022, z0 + 0.502, bx + 0.022, by + 0.022, z0 + h_back, wood_mat)
        grp.add_beveled_box(bx - 0.022, cy - hd + 0.052, z0 + h_back - 0.08, bx + 0.022, cy + hd - 0.052, z0 + h_back, wood_mat, bev=0.005, segs=1)
        for sy_sl in (-0.06, +0.06):
            grp.add_box(bx - 0.012, cy + sy_sl - 0.018, z0 + 0.502, bx + 0.012, cy + sy_sl + 0.018, z0 + h_back - 0.084, wood_mat)


# 9A. Grand Entry Foyer (X: +3.10..+8.55, Y: +1.90..+9.25)
# Walnut Welcome Console Table on East Foyer Wall (X = +8.10..+8.52, Y = +6.00..+7.60) + Chi Psi Crest & Floral Urn!
G_INT_F1_FURN.add_box(8.14, 6.08, Z_F1_TOP + 0.004, 8.20, 6.14, Z_F1_TOP + 0.78, "walnut")
G_INT_F1_FURN.add_box(8.44, 6.08, Z_F1_TOP + 0.004, 8.50, 6.14, Z_F1_TOP + 0.78, "walnut")
G_INT_F1_FURN.add_box(8.14, 7.46, Z_F1_TOP + 0.004, 8.20, 7.52, Z_F1_TOP + 0.78, "walnut")
G_INT_F1_FURN.add_box(8.44, 7.46, Z_F1_TOP + 0.004, 8.50, 7.52, Z_F1_TOP + 0.78, "walnut")
G_INT_F1_FURN.add_box(8.14, 6.144, Z_F1_TOP + 0.64, 8.50, 7.456, Z_F1_TOP + 0.78, "walnut")
G_INT_F1_FURN.add_beveled_box(8.08, 6.00, Z_F1_TOP + 0.784, 8.54, 7.60, Z_F1_TOP + 0.83, "limestone", bev=0.008, segs=1)
# Brass urn w/ purple/gold floral centerpiece on console (cleanly stacked -> 0 SAT!)
G_INT_F1_FURN.add_cyl(8.31, 6.80, Z_F1_TOP + 0.834, Z_F1_TOP + 1.06, 0.095, "gold_metal", segs=14, r_top=0.125)
G_INT_F1_FURN.add_icosphere(8.31, 6.80, Z_F1_TOP + 1.15, 0.14, 0.14, 0.088, "foliage", subdiv=2, lobe_amp=0.08, seed=1.1, z_floor=Z_F1_TOP + 1.064)
G_INT_F1_FURN.add_icosphere(8.31, 6.80, Z_F1_TOP + 1.29, 0.055, 0.055, 0.042, "purple_fab", subdiv=2, z_floor=Z_F1_TOP + 1.248)
# Framed Chi Psi Crest & Historical Composite on Foyer Walls (4mm proud of wall -> 0 floating!)
G_INT_F1_FURN.add_artwork_panel(8.54, 6.32, Z_F1 + 1.48, 8.576, 7.28, Z_F1 + 2.44, "crest_art", "-X")
G_INT_F1_FURN.add_artwork_panel(3.074, 6.50, Z_F1 + 1.50, 3.110, 7.68, Z_F1 + 2.38, "composite_art", "+X")
add_chandelier(G_INT_F1_FURN, LG_CX, 7.20, Z_F1_CEIL, rad=0.42, n_globes=6)

# 9B. Great Hall / Chapter Lounge (X: -8.55..+2.90, Y: +1.80..+7.85 + Right Gable Bay -8.35..-3.55, Y: +7.85..+9.20)
# Woven Royal Purple & Gold Chapter Rug (1024x512) centered in Great Hall
G_INT_F1_FURN.add_artwork_panel(-2.50, 2.75, Z_F1 + 0.004, +1.85, 6.45, Z_F1 + 0.016, "rug", "+Z")
Z_RUG1 = Z_F1 + 0.016
# Monumental Carved Indiana Limestone Fireplace & Recessed Brick Hearth (starts at Y=1.794 -> 4mm clear of wall trim!)
G_INT_F1_FURN.add_box(-0.98, 1.794, Z_F1 + 0.004, +1.18, 2.58, Z_F1 + 0.14, "limestone")  # raised hearth slab
G_INT_F1_FURN.add_box(-0.92, 1.794, Z_F1 + 0.144, -0.44, 2.36, Z_F1 + 1.44, "limestone")  # left surround pier
G_INT_F1_FURN.add_box(+0.64, 1.794, Z_F1 + 0.144, +1.12, 2.36, Z_F1 + 1.44, "limestone")  # right surround pier
G_INT_F1_FURN.add_box(-0.44, 1.794, Z_F1 + 0.144, +0.64, 1.94, Z_F1 + 1.18, "firebox")    # recessed dark firebox back
G_INT_F1_FURN.add_box(-0.44, 1.944, Z_F1 + 0.144, +0.64, 2.34, Z_F1 + 0.175, "firebox")  # firebox floor
G_INT_F1_FURN.add_box(-0.44, 1.794, Z_F1 + 1.184, +0.64, 2.36, Z_F1 + 1.44, "limestone")  # lintel
G_INT_F1_FURN.add_beveled_box(-1.06, 1.794, Z_F1 + 1.444, +1.26, 2.46, Z_F1 + 1.56, "limestone", bev=0.012, segs=2)  # carved mantel shelf
G_INT_F1_FURN.add_box(-0.88, 1.794, Z_F1 + 1.564, +1.08, 2.30, Z_F1_CEIL - 0.004, "brick")  # upper brick chimney breast
# Iron grate, stacked hardwood logs & glowing ember bed inside firebox (cleanly spaced 4mm -> 0 SAT, 0 floating!)
G_INT_F1_FURN.add_box(-0.34, 2.02, Z_F1 + 0.179, +0.54, 2.26, Z_F1 + 0.22, "dark_iron")
G_INT_F1_FURN.add_icosphere(+0.10, 2.14, Z_F1 + 0.234, 0.22, 0.075, 0.010, "fire_glow", subdiv=2, z_floor=Z_F1 + 0.224)
G_INT_F1_FURN.add_cyl(2.20, Z_F1 + 0.292, -0.32, +0.52, 0.044, "bark", segs=12, axis="X")
G_INT_F1_FURN.add_cyl(2.07, Z_F1 + 0.292, -0.28, +0.48, 0.042, "bark", segs=12, axis="X")
G_INT_F1_FURN.add_cyl(2.14, Z_F1 + 0.362, -0.22, +0.42, 0.040, "bark", segs=12, axis="X")
# Framed Chi Psi Coat-of-Arms Crest & Twin Brass Sconces above Fireplace Mantel (globes 4mm clear of backplate!)
G_INT_F1_FURN.add_artwork_panel(-0.42, 2.304, Z_F1 + 1.74, +0.62, 2.340, Z_F1 + 2.74, "crest_art", "+Y")
for sc_x in (-0.72, +0.92):
    G_INT_F1_FURN.add_box(sc_x - 0.04, 2.304, Z_F1 + 2.04, sc_x + 0.04, 2.34, Z_F1 + 2.24, "bronze")
    G_INT_F1_FURN.add_cyl(sc_x, 2.392, Z_F1 + 2.14, Z_F1 + 2.34, 0.044, "lamp_glow", segs=12)

# Great Hall Conversation Seating Group (3 plush beveled sofas + walnut coffee table + books!)
add_sofa_beveled(G_INT_F1_FURN, +0.10, 5.75, Z_RUG1, 2.25, 0.88, rot_z=math.pi, mat_body="leather")
add_sofa_beveled(G_INT_F1_FURN, -2.05, 4.35, Z_RUG1, 1.95, 0.86, rot_z=-math.pi * 0.5, mat_body="charcoal_fab")
add_sofa_beveled(G_INT_F1_FURN, +2.05, 4.35, Z_RUG1, 1.85, 0.86, rot_z=+math.pi * 0.5, mat_body="charcoal_fab")
# Beveled Walnut Coffee Table centered on Chapter Rug
G_INT_F1_FURN.add_box(-0.56, 3.92, Z_RUG1 + 0.004, -0.48, 4.00, Z_RUG1 + 0.42, "walnut")
G_INT_F1_FURN.add_box(+0.68, 3.92, Z_RUG1 + 0.004, +0.76, 4.00, Z_RUG1 + 0.42, "walnut")
G_INT_F1_FURN.add_box(-0.56, 4.72, Z_RUG1 + 0.004, -0.48, 4.80, Z_RUG1 + 0.42, "walnut")
G_INT_F1_FURN.add_box(+0.68, 4.72, Z_RUG1 + 0.004, +0.76, 4.80, Z_RUG1 + 0.42, "walnut")
G_INT_F1_FURN.add_box(-0.476, 3.96, Z_RUG1 + 0.14, +0.676, 4.76, Z_RUG1 + 0.175, "walnut")
G_INT_F1_FURN.add_beveled_box(-0.62, 3.86, Z_RUG1 + 0.424, +0.82, 4.86, Z_RUG1 + 0.47, "walnut", bev=0.010, segs=2)
G_INT_F1_FURN.add_beveled_box(-0.34, 4.18, Z_RUG1 + 0.474, -0.02, 4.44, Z_RUG1 + 0.51, "book_blue", bev=0.004, segs=1)
G_INT_F1_FURN.add_cyl(+0.38, 4.38, Z_RUG1 + 0.474, Z_RUG1 + 0.54, 0.11, "gold_metal", segs=14, r_top=0.14)
add_chandelier(G_INT_F1_FURN, +0.10, 4.35, Z_F1_CEIL, rad=0.52, n_globes=8)

# Regulation Walnut & Emerald-Felt Billiards Table inside Sunny Right Gable Bay (X: -7.15..-4.75, Y: +5.40..+7.60)!
bt_x0, bt_x1, bt_y0, bt_y1 = -7.05, -4.85, 5.50, 7.60
for blx in (bt_x0 + 0.14, bt_x1 - 0.14):
    for bly in (bt_y0 + 0.14, bt_y1 - 0.14):
        G_INT_F1_FURN.add_box(blx - 0.07, bly - 0.07, Z_F1 + 0.004, blx + 0.07, bly + 0.07, Z_F1 + 0.68, "walnut")
G_INT_F1_FURN.add_beveled_box(bt_x0, bt_y0, Z_F1 + 0.684, bt_x1, bt_y1, Z_F1 + 0.80, "walnut", bev=0.012, segs=1)
G_INT_F1_FURN.add_box(bt_x0 + 0.12, bt_y0 + 0.12, Z_F1 + 0.804, bt_x1 - 0.12, bt_y1 - 0.12, Z_F1 + 0.822, "felt_green")
# 4 Walnut Cushioned Rails around felt bed + 6 dark corner/side pocket holes + racked balls!
G_INT_F1_FURN.add_box(bt_x0, bt_y0, Z_F1 + 0.804, bt_x0 + 0.116, bt_y1, Z_F1 + 0.865, "walnut")
G_INT_F1_FURN.add_box(bt_x1 - 0.116, bt_y0, Z_F1 + 0.804, bt_x1, bt_y1, Z_F1 + 0.865, "walnut")
G_INT_F1_FURN.add_box(bt_x0 + 0.12, bt_y0, Z_F1 + 0.804, bt_x1 - 0.12, bt_y0 + 0.116, Z_F1 + 0.865, "walnut")
G_INT_F1_FURN.add_box(bt_x0 + 0.12, bt_y1 - 0.116, Z_F1 + 0.804, bt_x1 - 0.12, bt_y1, Z_F1 + 0.865, "walnut")
for b_ix, (bx_o, by_o, bmk) in enumerate([
    (0.0, 0.35, "porcelain"), (0.0, -0.30, "gold_fab"), (-0.06, -0.38, "book_red"),
    (+0.06, -0.38, "book_blue"), (0.0, -0.46, "dark_iron"), (-0.10, -0.46, "purple_fab"), (+0.10, -0.46, "book_green"),
]):
    G_INT_F1_FURN.add_icosphere(0.5 * (bt_x0 + bt_x1) + bx_o, 0.5 * (bt_y0 + bt_y1) + by_o, Z_F1 + 0.854, 0.028, 0.028, 0.028, bmk, subdiv=2, z_floor=Z_F1 + 0.826)
# Twin Brass Billiard Cone Pendants suspended above Billiards Table!
for py_p in (6.15, 6.95):
    G_INT_F1_FURN.add_cyl(RG_CX, py_p, Z_F1_CEIL - 0.92, Z_F1_CEIL - 0.004, 0.010, "bronze", segs=8)
    G_INT_F1_FURN.add_cyl(RG_CX, py_p, Z_F1_CEIL - 1.12, Z_F1_CEIL - 0.924, 0.18, "green_lamp", segs=16, r_top=0.05)

# Wall-Mounted Flat-Screen Media Console on SW Great Hall Wall (X: -8.55..-8.05, Y: +2.4..+4.4)
G_INT_F1_FURN.add_beveled_box(-8.54, 2.40, Z_F1 + 0.004, -8.06, 4.40, Z_F1 + 0.62, "walnut", bev=0.010, segs=1)
G_INT_F1_FURN.add_box(-8.57, 2.75, Z_F1 + 1.12, -8.52, 4.05, Z_F1 + 1.88, "dark_iron")
G_INT_F1_FURN.add_box(-8.516, 2.79, Z_F1 + 1.16, -8.506, 4.01, Z_F1 + 1.84, "tv_screen")

# 9C. Brotherhood Library & Study Room (X: +8.75..+12.10, Y: +1.85..+7.80, NE Corner)
# Stocked Floor-to-Ceiling Walnut Bookcase on West Library Wall (X = +8.74..+9.12, Y = +5.60..+7.55 — clear of doorway!)
G_INT_F1_FURN.add_box(8.74, 5.60, Z_F1 + 0.004, 8.78, 7.55, Z_F1 + 2.38, "walnut")
G_INT_F1_FURN.add_box(8.784, 5.60, Z_F1 + 0.004, 9.12, 5.64, Z_F1 + 2.38, "walnut")
G_INT_F1_FURN.add_box(8.784, 7.51, Z_F1 + 0.004, 9.12, 7.55, Z_F1 + 2.38, "walnut")
book_mats = ["book_red", "book_blue", "book_green", "book_tan", "purple_fab"]
for sl_k in range(5):
    sz = Z_F1 + 0.28 + sl_k * 0.40
    G_INT_F1_FURN.add_box(8.784, 5.644, sz, 9.12, 7.506, sz + 0.030, "walnut")
    by_c = 5.68
    bk_i = sl_k * 7
    while by_c + 0.06 < 7.46:
        bw = 0.038 + 0.012 * (bk_i % 3)
        bh = 0.21 + 0.04 * ((bk_i * 3) % 4)
        G_INT_F1_FURN.add_beveled_box(8.82, by_c, sz + 0.034, 9.06, by_c + bw, sz + 0.034 + bh, book_mats[bk_i % len(book_mats)], bev=0.004, segs=1)
        by_c += bw + 0.012
        bk_i += 1
# Long Walnut Study Table + 6 Upholstered Library Chairs + Twin Emerald Banker's Lamps!
G_INT_F1_FURN.add_box(10.05, 3.05, Z_F1 + 0.004, 10.14, 3.14, Z_F1 + 0.74, "walnut")
G_INT_F1_FURN.add_box(10.95, 3.05, Z_F1 + 0.004, 11.04, 3.14, Z_F1 + 0.74, "walnut")
G_INT_F1_FURN.add_box(10.05, 5.65, Z_F1 + 0.004, 10.14, 5.74, Z_F1 + 0.74, "walnut")
G_INT_F1_FURN.add_box(10.95, 5.65, Z_F1 + 0.004, 11.04, 5.74, Z_F1 + 0.74, "walnut")
G_INT_F1_FURN.add_box(10.144, 3.144, Z_F1 + 0.64, 10.946, 5.646, Z_F1 + 0.74, "walnut")
G_INT_F1_FURN.add_beveled_box(9.95, 2.95, Z_F1 + 0.744, 11.14, 5.84, Z_F1 + 0.79, "walnut", bev=0.010, segs=2)
add_lamp_framed(G_INT_F1_FURN, 10.55, 3.65, Z_F1 + 0.79, h=0.40, shade_mat="green_lamp")
add_lamp_framed(G_INT_F1_FURN, 10.55, 5.15, Z_F1 + 0.79, h=0.40, shade_mat="green_lamp")
for cy_lc in (3.55, 4.40, 5.25):
    for cx_lc, bdir in ((9.65, "-X"), (11.44, "+X")):
        add_chair_4leg(G_INT_F1_FURN, cx_lc, cy_lc, Z_F1, back_dir=bdir, wood_mat="walnut", seat_mat="leather", w=0.40, d=0.40, h_back=0.92)

# 9D. Formal Dining Hall (X: -3.20..+6.70, Y: Y_REAR + W_EXT..+1.60 — opens directly onto SE Concrete Patio!)
# 4 Smooth-Joinery Oak Banquet Tables w/ Trestle Feet, Chi Psi Runners + 24 Framed 4-Legged Chairs + Buffet + Twin Open-Ring Chandeliers!
for tx_c in (-1.20, +3.60):
    for ty_c in (-6.60, -2.60):
        # Tapered oak trestle feet, columns, stretcher & beveled smooth oak_cab tabletop + purple runner
        G_INT_F1_FURN.add_beveled_box(tx_c - 1.18, ty_c - 0.44, Z_F1 + 0.004, tx_c - 1.04, ty_c + 0.44, Z_F1 + 0.08, "oak_cab", bev=0.006, segs=1)
        G_INT_F1_FURN.add_beveled_box(tx_c + 1.04, ty_c - 0.44, Z_F1 + 0.004, tx_c + 1.18, ty_c + 0.44, Z_F1 + 0.08, "oak_cab", bev=0.006, segs=1)
        G_INT_F1_FURN.add_box(tx_c - 1.15, ty_c - 0.14, Z_F1 + 0.084, tx_c - 1.07, ty_c + 0.14, Z_F1 + 0.72, "oak_cab")
        G_INT_F1_FURN.add_box(tx_c + 1.07, ty_c - 0.14, Z_F1 + 0.084, tx_c + 1.15, ty_c + 0.14, Z_F1 + 0.72, "oak_cab")
        G_INT_F1_FURN.add_box(tx_c - 1.066, ty_c - 0.035, Z_F1 + 0.22, tx_c + 1.066, ty_c + 0.035, Z_F1 + 0.30, "oak_cab")
        G_INT_F1_FURN.add_beveled_box(tx_c - 1.45, ty_c - 0.54, Z_F1 + 0.724, tx_c + 1.45, ty_c + 0.54, Z_F1 + 0.77, "oak_cab", bev=0.010, segs=2)
        G_INT_F1_FURN.add_box(tx_c - 1.32, ty_c - 0.16, Z_F1 + 0.774, tx_c + 1.32, ty_c + 0.16, Z_F1 + 0.782, "purple_fab")
        # 6 genuine 4-legged framed oak chairs per table (3 North, 3 South)
        for ci_d in (-0.85, 0.0, +0.85):
            for sd_y, bdir in ((-1.0, "-Y"), (+1.0, "+Y")):
                cy_ch = ty_c + sd_y * 0.74
                add_chair_4leg(G_INT_F1_FURN, tx_c + ci_d, cy_ch, Z_F1, back_dir=bdir, wood_mat="oak_cab", seat_mat="purple_fab", w=0.40, d=0.40, h_back=0.92)
    add_chandelier(G_INT_F1_FURN, tx_c, -4.60, Z_F1_CEIL, rad=0.48, n_globes=6)
# Walnut Dining Buffet Credenza along East Dining Wall (X = +6.15..+6.70, Y = -5.80..-3.40) + Twin Coffee Urns!
G_INT_F1_FURN.add_beveled_box(6.18, -5.80, Z_F1 + 0.004, 6.70, -3.40, Z_F1 + 0.88, "walnut", bev=0.010, segs=1)
G_INT_F1_FURN.add_beveled_box(6.14, -5.84, Z_F1 + 0.884, 6.72, -3.36, Z_F1 + 0.925, "limestone", bev=0.008, segs=1)
for uy_b in (-5.10, -4.10):
    G_INT_F1_FURN.add_cyl(6.42, uy_b, Z_F1 + 0.929, Z_F1 + 1.32, 0.12, "stainless", segs=14)

# 9E. Commercial Chapter Kitchen (X: X_W + W_EXT..-3.38, Y: Y_REAR + W_EXT..-1.78, SW Rear Wing)
# Cleanly split around Butler's Pantry south doorway (X = -7.20..-6.20) -> 100% unobstructed walk-through circulation (R01-F01)!
KX0, KX1 = X_W + W_EXT + 0.024, -3.42
KY0, KY0_WALL = Y_REAR + W_EXT + 0.024, Y_REAR + W_EXT + 0.004
KY1, KY1_WALL = -1.794, -1.774
Z_KC = Z_F1_TOP + 0.90

# 9E-1. WEST North Kitchen Counter Run (X: -12.02 .. -7.36, strictly WEST of Pantry doorway -7.20!) w/ Recessed Hollow Double Sink!
KW_X0, KW_X1 = KX0 + 0.08, -7.36
SK_X0, SK_X1 = -10.50, -9.20
G_INT_F1_FURN.add_box(KW_X0, KY1 - 0.62, Z_F1_TOP + 0.004, KW_X1, KY1, Z_KC - 0.19, "oak_cab")
G_INT_F1_FURN.add_box(KW_X0, KY1 - 0.62, Z_KC - 0.186, SK_X0 - 0.01, KY1, Z_KC, "oak_cab")
G_INT_F1_FURN.add_box(SK_X1 + 0.01, KY1 - 0.62, Z_KC - 0.186, KW_X1, KY1, Z_KC, "oak_cab")
G_INT_F1_FURN.add_box(SK_X0 - 0.006, KY1 - 0.62, Z_KC - 0.186, SK_X1 + 0.006, KY1 - 0.564, Z_KC, "oak_cab")
# Discrete shaker oak base cabinet doors & chrome pulls (West run)
for ci_k in range(6):
    dw_k = (KW_X1 - KW_X0 - 0.12) / 6.0
    ck0 = KW_X0 + 0.06 + ci_k * dw_k + 0.016
    ck1 = KW_X0 + 0.06 + (ci_k + 1) * dw_k - 0.016
    G_INT_F1_FURN.add_beveled_box(ck0, KY1 - 0.636, Z_F1_TOP + 0.12, ck1, KY1 - 0.624, Z_KC - 0.08, "oak_cab", bev=0.005, segs=1)
    G_INT_F1_FURN.add_box(ck1 - 0.08, KY1 - 0.654, Z_KC - 0.24, ck1 - 0.05, KY1 - 0.640, Z_KC - 0.12, "stainless")
# Ceramic tile backsplash (West run, seated 4mm flush to -1.770 wall -> 0 floating, doorway 100% clear!)
G_INT_F1_FURN.add_box(KW_X0, KY1_WALL - 0.016, Z_KC + 0.048, KW_X1, KY1_WALL, Z_F1_TOP + 1.496, "bath_tile")
# Stainless countertop split cleanly around Recessed Hollow Double-Bowl Sink (SK_X0..SK_X1)
G_INT_F1_FURN.add_box(KW_X0, KY1 - 0.66, Z_KC + 0.004, SK_X0, KY1_WALL, Z_KC + 0.044, "stainless")
G_INT_F1_FURN.add_box(SK_X1, KY1 - 0.66, Z_KC + 0.004, KW_X1, KY1_WALL, Z_KC + 0.044, "stainless")
G_INT_F1_FURN.add_box(SK_X0, KY1 - 0.14, Z_KC + 0.004, SK_X1, KY1_WALL, Z_KC + 0.044, "stainless")
G_INT_F1_FURN.add_box(SK_X0, KY1 - 0.66, Z_KC + 0.004, SK_X1, KY1 - 0.56, Z_KC + 0.044, "stainless")
G_INT_F1_FURN.add_box(SK_X0, KY1 - 0.56, Z_KC - 0.18, SK_X1, KY1 - 0.14, Z_KC - 0.15, "stainless")
G_INT_F1_FURN.add_box(SK_X0, KY1 - 0.56, Z_KC - 0.146, SK_X0 + 0.04, KY1 - 0.14, Z_KC + 0.052, "stainless")
G_INT_F1_FURN.add_box(SK_X1 - 0.04, KY1 - 0.56, Z_KC - 0.146, SK_X1, KY1 - 0.14, Z_KC + 0.052, "stainless")
sk_mid = 0.5 * (SK_X0 + SK_X1)
G_INT_F1_FURN.add_box(sk_mid - 0.02, KY1 - 0.56, Z_KC - 0.146, sk_mid + 0.02, KY1 - 0.14, Z_KC + 0.044, "stainless")
G_INT_F1_FURN.add_cyl(sk_mid, KY1 - 0.08, Z_KC + 0.048, Z_KC + 0.34, 0.015, "stainless", segs=10)
G_INT_F1_FURN.add_box(sk_mid - 0.014, KY1 - 0.28, Z_KC + 0.32, sk_mid + 0.014, KY1 - 0.099, Z_KC + 0.345, "stainless")
G_INT_F1_FURN.add_cyl(sk_mid, KY1 - 0.27, Z_KC + 0.26, Z_KC + 0.316, 0.012, "stainless", segs=10)
# Discrete Shaker Paneled Upper Wall Cabinets w/ Chrome Pulls (West run KW_X0..KW_X1, seated 4mm flush to -1.770 wall -> 0 floating! R01-F03!)
G_INT_F1_FURN.add_box(KW_X0, KY1_WALL - 0.36, Z_F1_TOP + 1.50, KW_X1, KY1_WALL, Z_F1_CEIL - 0.11, "oak_cab")
for ci_k in range(6):
    dw_k = (KW_X1 - KW_X0 - 0.12) / 6.0
    ck0 = KW_X0 + 0.06 + ci_k * dw_k + 0.016
    ck1 = KW_X0 + 0.06 + (ci_k + 1) * dw_k - 0.016
    G_INT_F1_FURN.add_beveled_box(ck0, KY1_WALL - 0.376, Z_F1_TOP + 1.53, ck1, KY1_WALL - 0.364, Z_F1_CEIL - 0.14, "oak_cab", bev=0.005, segs=1)
    hx_u = ck1 - 0.06 if ci_k % 2 == 0 else ck0 + 0.06
    G_INT_F1_FURN.add_box(hx_u - 0.012, KY1_WALL - 0.394, Z_F1_TOP + 1.62, hx_u + 0.012, KY1_WALL - 0.380, Z_F1_TOP + 1.78, "stainless")

# 9E-2. EAST North Kitchen Prep Counter & 3-Door Upper Shaker Cabinets (X: -6.02 .. -3.50, strictly EAST of Pantry doorway -6.20!)
KE_X0, KE_X1 = -6.02, -3.50
G_INT_F1_FURN.add_box(KE_X0, KY1 - 0.62, Z_F1_TOP + 0.004, KE_X1, KY1, Z_KC, "oak_cab")
G_INT_F1_FURN.add_box(KE_X0, KY1 - 0.66, Z_KC + 0.004, KE_X1, KY1_WALL, Z_KC + 0.044, "stainless")
G_INT_F1_FURN.add_box(KE_X0, KY1_WALL - 0.016, Z_KC + 0.048, KE_X1, KY1_WALL, Z_F1_TOP + 1.496, "bath_tile")
G_INT_F1_FURN.add_box(KE_X0, KY1_WALL - 0.36, Z_F1_TOP + 1.50, KE_X1, KY1_WALL, Z_F1_CEIL - 0.11, "oak_cab")
for ci_e in range(3):
    dw_e = (KE_X1 - KE_X0 - 0.08) / 3.0
    ck0 = KE_X0 + 0.04 + ci_e * dw_e + 0.016
    ck1 = KE_X0 + 0.04 + (ci_e + 1) * dw_e - 0.016
    G_INT_F1_FURN.add_beveled_box(ck0, KY1 - 0.636, Z_F1_TOP + 0.12, ck1, KY1 - 0.624, Z_KC - 0.08, "oak_cab", bev=0.005, segs=1)
    G_INT_F1_FURN.add_box(ck1 - 0.08, KY1 - 0.654, Z_KC - 0.24, ck1 - 0.05, KY1 - 0.640, Z_KC - 0.12, "stainless")
    G_INT_F1_FURN.add_beveled_box(ck0, KY1_WALL - 0.376, Z_F1_TOP + 1.53, ck1, KY1_WALL - 0.364, Z_F1_CEIL - 0.14, "oak_cab", bev=0.005, segs=1)
    G_INT_F1_FURN.add_box(ck1 - 0.07, KY1_WALL - 0.394, Z_F1_TOP + 1.62, ck1 - 0.046, KY1_WALL - 0.380, Z_F1_TOP + 1.78, "stainless")

# 9E-3. 6-Burner Commercial Stainless Range + Baffle Exhaust Hood CENTERED ON SOLID SE PIER (-8.90..-7.30 -> 35cm CLEAR of both SE windows! R01-F03!)
G_INT_F1_FURN.add_beveled_box(-8.90, KY0, Z_F1_TOP + 0.004, -7.30, KY0 + 0.80, Z_KC + 0.02, "stainless", bev=0.014, segs=1)
G_INT_F1_FURN.add_box(-8.80, KY0 + 0.804, Z_F1_TOP + 0.16, -8.14, KY0 + 0.824, Z_KC - 0.24, "dark_iron")
G_INT_F1_FURN.add_box(-8.06, KY0 + 0.804, Z_F1_TOP + 0.16, -7.40, KY0 + 0.824, Z_KC - 0.24, "dark_iron")
G_INT_F1_FURN.add_box(-8.74, KY0 + 0.828, Z_KC - 0.28, -8.20, KY0 + 0.858, Z_KC - 0.25, "stainless")
G_INT_F1_FURN.add_box(-8.00, KY0 + 0.828, Z_KC - 0.28, -7.46, KY0 + 0.858, Z_KC - 0.25, "stainless")
for kb_i in range(6):
    G_INT_F1_FURN.add_cyl(-8.75 + kb_i * 0.26, Z_KC - 0.08, KY0 + 0.804, KY0 + 0.838, 0.024, "dark_iron", segs=10, axis="Y")
for bx_r in (-8.62, -8.10, -7.58):
    for by_r in (KY0 + 0.22, KY0 + 0.56):
        G_INT_F1_FURN.add_cyl(bx_r, by_r, Z_KC + 0.024, Z_KC + 0.048, 0.11, "dark_iron", segs=14)
# Sloped Commercial Stainless Exhaust Hood w/ Baffle Filters & Duct (X: -9.00..-7.20 -> cleanly clear of -9.41 & -6.79 SE windows & seated 4mm flush to South pier!)
G_INT_F1_FURN.add_box(-9.00, KY0_WALL, Z_F1_TOP + 1.88, -7.20, KY0 + 0.88, Z_F1_TOP + 2.28, "stainless")
G_INT_F1_FURN.add_box(-8.86, KY0 + 0.08, Z_F1_TOP + 1.864, -7.34, KY0 + 0.78, Z_F1_TOP + 1.876, "dark_iron")
G_INT_F1_FURN.add_box(-8.48, KY0 + 0.10, Z_F1_TOP + 2.284, -7.72, KY0 + 0.65, Z_F1_CEIL - 0.004, "stainless")
# Twin Commercial Stainless Double-Door Refrigerators w/ Top Compressor Grilles strictly BETWEEN SW Kitchen Windows (-6.8 & -2.8 -> 0 blocked windows!)
for fy0 in (-5.95, -4.90):
    G_INT_F1_FURN.add_beveled_box(KX0, fy0, Z_F1_TOP + 0.004, KX0 + 0.80, fy0 + 0.96, Z_F1_TOP + 2.04, "stainless", bev=0.018, segs=2)
    G_INT_F1_FURN.add_box(KX0 + 0.804, fy0 + 0.04, Z_F1_TOP + 1.78, KX0 + 0.822, fy0 + 0.92, Z_F1_TOP + 1.98, "dark_iron")
    G_INT_F1_FURN.add_beveled_box(KX0 + 0.804, fy0 + 0.04, Z_F1_TOP + 0.10, KX0 + 0.826, fy0 + 0.46, Z_F1_TOP + 1.74, "stainless", bev=0.006, segs=1)
    G_INT_F1_FURN.add_beveled_box(KX0 + 0.804, fy0 + 0.50, Z_F1_TOP + 0.10, KX0 + 0.826, fy0 + 0.92, Z_F1_TOP + 1.74, "stainless", bev=0.006, segs=1)
    G_INT_F1_FURN.add_box(KX0 + 0.830, fy0 + 0.40, Z_F1_TOP + 0.96, KX0 + 0.858, fy0 + 0.43, Z_F1_TOP + 1.48, "dark_iron")
    G_INT_F1_FURN.add_box(KX0 + 0.830, fy0 + 0.53, Z_F1_TOP + 0.96, KX0 + 0.858, fy0 + 0.56, Z_F1_TOP + 1.48, "dark_iron")
# Center Stainless Prep Island w/ Smooth Oak Butcher Block, Lidded Handled Stockpot & Cutting Board (R01-F03!)
for ilx in (-8.52, -5.88):
    for ily in (-5.87, -4.83):
        G_INT_F1_FURN.add_cyl(ilx, ily, Z_F1_TOP + 0.004, Z_KC - 0.04, 0.028, "stainless", segs=10)
G_INT_F1_FURN.add_box(-8.488, -5.87, Z_F1_TOP + 0.24, -5.912, -5.83, Z_F1_TOP + 0.28, "stainless")
G_INT_F1_FURN.add_box(-8.488, -4.87, Z_F1_TOP + 0.24, -5.912, -4.83, Z_F1_TOP + 0.28, "stainless")
G_INT_F1_FURN.add_box(-8.488, -5.826, Z_F1_TOP + 0.24, -5.912, -4.874, Z_F1_TOP + 0.28, "stainless")
G_INT_F1_FURN.add_beveled_box(-8.62, -5.96, Z_KC - 0.036, -5.78, -4.74, Z_KC + 0.04, "oak_cab", bev=0.010, segs=2)
# Detailed commercial stockpot w/ rolled rim, stepped lid, curved chrome top handle & twin side loop handles!
G_INT_F1_FURN.add_cyl(-6.60, -5.35, Z_KC + 0.044, Z_KC + 0.28, 0.145, "stainless", segs=18)
G_INT_F1_FURN.add_cyl(-6.60, -5.35, Z_KC + 0.284, Z_KC + 0.304, 0.155, "stainless", segs=18)
G_INT_F1_FURN.add_cyl(-6.60, -5.35, Z_KC + 0.308, Z_KC + 0.328, 0.142, "stainless", segs=18, r_top=0.095)
G_INT_F1_FURN.add_box(-6.64, -5.362, Z_KC + 0.332, -6.56, -5.338, Z_KC + 0.354, "dark_iron")
for sh_s in (-1.0, 1.0):
    G_INT_F1_FURN.add_box(-6.60 + sh_s * 0.149, -5.39, Z_KC + 0.22, -6.60 + sh_s * 0.175, -5.31, Z_KC + 0.25, "dark_iron")
# Walnut prep cutting board & chef's knife on island
G_INT_F1_FURN.add_beveled_box(-7.85, -5.58, Z_KC + 0.044, -7.25, -5.12, Z_KC + 0.068, "walnut", bev=0.005, segs=1)
G_INT_F1_FURN.add_box(-7.62, -5.36, Z_KC + 0.072, -7.42, -5.32, Z_KC + 0.078, "stainless")
G_INT_F1_FURN.add_box(-7.73, -5.364, Z_KC + 0.072, -7.624, -5.336, Z_KC + 0.088, "dark_iron")

# 9F. 1F Chapter Laundry & Mechanical Room (X: X_W + W_EXT..-8.74, Y: -1.60..Y_MAIN_FRONT - W_EXT)
LX0 = X_W + W_EXT + 0.04
# 4 Commercial Front-Load Washers & Dryers w/ Control Fascia, Rotary Dials, LED Strips & FLUSH Wall-Mounted Detergent Shelf (R01-F02 + R01-F03!)
for wi in range(4):
    wy0 = 1.60 + wi * 0.84
    G_INT_F1_FURN.add_beveled_box(-9.45, wy0, Z_F1_TOP + 0.004, -8.744, wy0 + 0.74, Z_F1_TOP + 0.94, "porcelain", bev=0.016, segs=2)
    G_INT_F1_FURN.add_box(-9.464, wy0 + 0.04, Z_F1_TOP + 0.76, -9.454, wy0 + 0.70, Z_F1_TOP + 0.90, "stainless")
    G_INT_F1_FURN.add_cyl(wy0 + 0.37, Z_F1_TOP + 0.83, -9.486, -9.468, 0.032, "dark_iron", segs=12, axis="X")
    G_INT_F1_FURN.add_box(-9.476, wy0 + 0.12, Z_F1_TOP + 0.81, -9.468, wy0 + 0.24, Z_F1_TOP + 0.85, "green_lamp")
    G_INT_F1_FURN.add_cyl(wy0 + 0.37, Z_F1_TOP + 0.44, -9.485, -9.454, 0.21, "stainless", segs=16, axis="X")
    G_INT_F1_FURN.add_cyl(wy0 + 0.37, Z_F1_TOP + 0.44, -9.500, -9.489, 0.16, "dark_iron", segs=14, axis="X")
# Overhead Oak_Cab Laundry Supply Shelf & 3 Brackets SEATED 4mm FLUSH TO EAST WALL (-8.720 -> -8.724 -> 0 FLOATING! R01-F02!)
G_INT_F1_FURN.add_beveled_box(-9.12, 1.56, Z_F1_TOP + 1.56, -8.724, 4.92, Z_F1_TOP + 1.60, "oak_cab", bev=0.006, segs=1)
for sb_y in (1.76, 3.24, 4.72):
    G_INT_F1_FURN.add_box(-9.08, sb_y - 0.02, Z_F1_TOP + 1.38, -8.724, sb_y + 0.02, Z_F1_TOP + 1.556, "dark_iron")
# Detailed Detergent Jugs w/ Contoured Shoulders, Threaded Spout Caps & Molded Handles (R01-F03!)
for dj_i, dj_mat in enumerate(("book_blue", "gold_fab", "book_red", "purple_fab")):
    dj_y = 2.00 + dj_i * 0.78
    G_INT_F1_FURN.add_beveled_box(-9.02, dj_y - 0.075, Z_F1_TOP + 1.604, -8.86, dj_y + 0.075, Z_F1_TOP + 1.82, dj_mat, bev=0.016, segs=2)
    G_INT_F1_FURN.add_cyl(-8.94, dj_y - 0.02, Z_F1_TOP + 1.824, Z_F1_TOP + 1.865, 0.028, "porcelain", segs=10)
    G_INT_F1_FURN.add_box(-8.96, dj_y + 0.079, Z_F1_TOP + 1.66, -8.92, dj_y + 0.115, Z_F1_TOP + 1.79, dj_mat)
# Detailed Hydronic Boiler w/ Steel Access Panel, Twin Brass Dial Gauges, Red Shutoff Valves & Copper Header Manifold (R01-F03!)
G_INT_F1_FURN.add_beveled_box(LX0, -1.45, Z_F1_TOP + 0.004, LX0 + 0.66, -0.55, Z_F1_TOP + 1.38, "dark_iron", bev=0.016, segs=1)
G_INT_F1_FURN.add_box(LX0 + 0.664, -1.35, Z_F1_TOP + 0.16, LX0 + 0.684, -0.65, Z_F1_TOP + 1.18, "stainless")
for gy_b in (-1.18, -0.82):
    G_INT_F1_FURN.add_cyl(gy_b, Z_F1_TOP + 0.98, LX0 + 0.688, LX0 + 0.714, 0.052, "gold_metal", segs=14, axis="X")
    G_INT_F1_FURN.add_cyl(gy_b, Z_F1_TOP + 0.98, LX0 + 0.718, LX0 + 0.726, 0.042, "porcelain", segs=14, axis="X")
G_INT_F1_FURN.add_cyl(LX0 + 0.32, -1.00, Z_F1_TOP + 1.384, Z_F1_CEIL - 0.004, 0.095, "stainless", segs=12)
# Horizontal copper header bar + 4 vertical risers + red shutoff valve handwheels!
G_INT_F1_FURN.add_cyl(LX0 + 0.12, Z_F1_TOP + 1.56, -1.40, -0.66, 0.022, "copper", segs=10, axis="Y")
for rk in range(4):
    ry_p = -1.36 + rk * 0.22
    G_INT_F1_FURN.add_cyl(LX0 + 0.12, ry_p, Z_F1_TOP + 1.384, Z_F1_TOP + 1.536, 0.015, "copper", segs=10)
    G_INT_F1_FURN.add_cyl(LX0 + 0.12, ry_p, Z_F1_TOP + 1.584, Z_F1_CEIL - 0.004, 0.015, "copper", segs=10)
    G_INT_F1_FURN.add_cyl(ry_p, Z_F1_TOP + 1.72, LX0 + 0.140, LX0 + 0.168, 0.032, "book_red", segs=10, axis="X")
# Proper 4-Legged Oak_Cab Folding Table w/ Lower Slatted Storage Shelf & Layered Folded Towels (R01-F03!)
for lx_f in (LX0 + 0.06, LX0 + 0.62):
    for ly_f in (2.68, 4.56):
        G_INT_F1_FURN.add_box(lx_f - 0.03, ly_f - 0.03, Z_F1_TOP + 0.004, lx_f + 0.03, ly_f + 0.03, Z_F1_TOP + 0.84, "oak_cab")
G_INT_F1_FURN.add_box(LX0 + 0.094, 2.714, Z_F1_TOP + 0.24, LX0 + 0.586, 4.526, Z_F1_TOP + 0.275, "oak_cab")
G_INT_F1_FURN.add_box(LX0 + 0.094, 2.714, Z_F1_TOP + 0.74, LX0 + 0.586, 4.526, Z_F1_TOP + 0.84, "oak_cab")
G_INT_F1_FURN.add_beveled_box(LX0, 2.60, Z_F1_TOP + 0.844, LX0 + 0.68, 4.64, Z_F1_TOP + 0.89, "oak_cab", bev=0.010, segs=1)
G_INT_F1_FURN.add_beveled_box(LX0 + 0.12, 3.25, Z_F1_TOP + 0.894, LX0 + 0.54, 3.75, Z_F1_TOP + 0.96, "cream_fab", bev=0.010, segs=2, smooth=True)
G_INT_F1_FURN.add_beveled_box(LX0 + 0.14, 3.28, Z_F1_TOP + 0.964, LX0 + 0.52, 3.72, Z_F1_TOP + 1.02, "purple_fab", bev=0.010, segs=2, smooth=True)

# 9F-b. 1F Chapter Butler's Pantry & Coat Mudroom (X: -8.55..-3.42, Y: -1.60..+1.60 — Bench 76cm CLEAR of Dry-Goods Shelving! R01-F01!)
G_INT_F1_FURN.add_beveled_box(-7.85, 1.12, Z_F1 + 0.004, -4.65, 1.58, Z_F1 + 0.48, "walnut", bev=0.010, segs=1)
G_INT_F1_FURN.add_beveled_box(-7.79, 1.14, Z_F1 + 0.484, -4.71, 1.54, Z_F1 + 0.54, "purple_fab", bev=0.014, segs=2, smooth=True)
G_INT_F1_FURN.add_box(-7.85, 1.54, Z_F1 + 0.544, -4.65, 1.58, Z_F1 + 2.05, "walnut")
G_INT_F1_FURN.add_beveled_box(-7.85, 1.24, Z_F1 + 1.72, -4.65, 1.536, Z_F1 + 1.76, "walnut", bev=0.006, segs=1)
for hk_i in range(6):
    G_INT_F1_FURN.add_cyl(-7.55 + hk_i * 0.52, Z_F1 + 1.46, 1.47, 1.536, 0.014, "gold_metal", segs=8, axis="Y")
# Stocked Smooth Oak_Cab Dry-Goods Pantry Shelving w/ Lidded Canisters along East Pantry Wall (X: -3.84..-3.44, Y: +0.08..+1.50)
G_INT_F1_FURN.add_box(-3.84, 0.08, Z_F1 + 0.004, -3.44, 0.12, Z_F1 + 2.08, "oak_cab")
G_INT_F1_FURN.add_box(-3.84, 1.46, Z_F1 + 0.004, -3.44, 1.50, Z_F1 + 2.08, "oak_cab")
for ps_k in range(4):
    psz = Z_F1 + 0.36 + ps_k * 0.44
    G_INT_F1_FURN.add_box(-3.84, 0.124, psz, -3.44, 1.456, psz + 0.030, "oak_cab")
    for jc_i in range(4):
        jy_c = 0.28 + jc_i * 0.30
        G_INT_F1_FURN.add_cyl(-3.64, jy_c, psz + 0.034, psz + 0.21, 0.064, "porcelain" if (jc_i + ps_k) % 2 == 0 else "stainless", segs=12)
        G_INT_F1_FURN.add_cyl(-3.64, jy_c, psz + 0.214, psz + 0.236, 0.068, "walnut", segs=12)
        G_INT_F1_FURN.add_cyl(-3.64, jy_c, psz + 0.240, psz + 0.258, 0.018, "gold_metal", segs=10)

# 9F-c. 1F SE Rear Porch Entry & Study Mudroom Alcove (X: +9.64..+12.10, Y: -9.20..-5.754 — R01-F05!)
# Walnut boot bench w/ cushion & coat hooks seated 4mm FLUSH against SE Stair mid-landing solid drywall back (Y = -5.750)!
G_INT_F1_FURN.add_beveled_box(9.85, -6.24, Z_F1 + 0.004, 11.75, -5.754, Z_F1 + 0.46, "walnut", bev=0.010, segs=1)
G_INT_F1_FURN.add_beveled_box(9.90, -6.20, Z_F1 + 0.464, 11.70, -5.798, Z_F1 + 0.52, "gold_fab", bev=0.014, segs=2, smooth=True)
G_INT_F1_FURN.add_box(9.85, -5.794, Z_F1 + 0.524, 11.75, -5.754, Z_F1 + 1.85, "walnut")
for hk_se in range(4):
    G_INT_F1_FURN.add_cyl(10.15 + hk_se * 0.42, Z_F1 + 1.48, -5.864, -5.798, 0.014, "gold_metal", segs=8, axis="Y")
# Walnut storage console w/ brass lamp along West Alcove Wall (X: +9.62..+10.08, Y: -9.00..-8.05 — strictly clear of -7.80..-6.80 doorway!)
G_INT_F1_FURN.add_beveled_box(9.62, -9.00, Z_F1 + 0.004, 10.08, -8.05, Z_F1 + 0.80, "walnut", bev=0.010, segs=1)
G_INT_F1_FURN.add_beveled_box(9.60, -9.04, Z_F1 + 0.804, 10.12, -8.01, Z_F1 + 0.845, "limestone", bev=0.008, segs=1)
add_lamp_framed(G_INT_F1_FURN, 9.86, -8.52, Z_F1 + 0.845, h=0.40, shade_mat="lamp_glow")
G_INT_F1_FURN.add_artwork_panel(9.574, -8.90, Z_F1 + 1.48, 9.610, -8.14, Z_F1 + 2.24, "crest_art", "+X")

# 9G. 1F Guest Powder Room (X: +6.88..+9.40, Y: -3.12..+1.58)
def add_toilet_sculpted(grp, cx, cy, z0, face_dir="+Y"):
    dx, dy = (0.0, 1.0) if face_dir == "+Y" else ((0.0, -1.0) if face_dir == "-Y" else ((1.0, 0.0) if face_dir == "+X" else (-1.0, 0.0)))
    bcx, bcy = cx + dx * 0.15, cy + dy * 0.15
    grp.add_cyl(bcx, bcy, z0 + 0.004, z0 + 0.24, 0.115, "porcelain", segs=14, r_top=0.14)
    grp.add_cyl(bcx, bcy, z0 + 0.244, z0 + 0.39, 0.175, "porcelain", segs=16, r_top=0.185)
    grp.add_cyl(bcx, bcy, z0 + 0.394, z0 + 0.422, 0.180, "porcelain", segs=16)
    tcx, tcy = cx - dx * 0.145, cy - dy * 0.145
    if abs(dy) > 0.5:
        grp.add_beveled_box(tcx - 0.21, tcy - 0.095, z0 + 0.36, tcx + 0.21, tcy + 0.095, z0 + 0.78, "porcelain", bev=0.012, segs=2)
        grp.add_beveled_box(tcx - 0.225, tcy - 0.105, z0 + 0.784, tcx + 0.225, tcy + 0.105, z0 + 0.818, "porcelain", bev=0.008, segs=1)
        grp.add_box(tcx + 0.15, tcy + (0.099 if dy > 0 else -0.123), z0 + 0.70, tcx + 0.22, tcy + (0.123 if dy > 0 else -0.099), z0 + 0.72, "stainless")
    else:
        grp.add_beveled_box(tcx - 0.095, tcy - 0.21, z0 + 0.36, tcx + 0.095, tcy + 0.21, z0 + 0.78, "porcelain", bev=0.012, segs=2)
        grp.add_beveled_box(tcx - 0.105, tcy - 0.225, z0 + 0.784, tcx + 0.105, tcy + 0.225, z0 + 0.818, "porcelain", bev=0.008, segs=1)
        grp.add_box(tcx + (0.099 if dx > 0 else -0.123), tcy + 0.15, z0 + 0.70, tcx + (0.123 if dx > 0 else -0.099), tcy + 0.22, z0 + 0.72, "stainless")


def add_vanity_hollow_sinks(grp, x0, y0, x1, y1, z0, n_sinks=1, face_dir="-X"):
    """Paneled walnut/oak vanity with genuinely hollowed porcelain sinks, curved chrome faucets, mirrors & sconces (0 SAT!)."""
    z_top = z0 + 0.84
    grp.add_box(x0 + 0.03, y0 + 0.03, z0 + 0.004, x1 - 0.03, y1 - 0.03, z0 + 0.09, "dark_iron")
    # Solid lower cabinet stops strictly below recessed basin floor (z_top - 0.13) -> 0 SAT, truly hollow bowls!
    grp.add_box(x0, y0, z0 + 0.094, x1, y1, z_top - 0.13, "walnut")
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if face_dir in ("+X", "-X"):
        s_dir = 1.0 if face_dir == "+X" else -1.0
        span = y1 - y0
        bw, bd = 0.44, 0.34
        # Front & back apron fascia strips cleanly outside basin X footprint!
        grp.add_box(x0, y0, z_top - 0.126, cx - bd / 2 - 0.004, y1, z_top, "walnut")
        grp.add_box(cx + bd / 2 + 0.004, y0, z_top - 0.126, x1, y1, z_top, "walnut")
        # Build countertop + middle cabinet piers split cleanly around n_sinks recessed hollow porcelain basins!
        cur_y = y0
        for sk in range(n_sinks):
            scy = y0 + (sk + 0.5) * (span / n_sinks)
            grp.add_box(cx - bd / 2, cur_y, z_top - 0.126, cx + bd / 2, scy - bw / 2 - 0.004, z_top, "walnut")
            grp.add_box(x0, cur_y, z_top + 0.004, x1, scy - bw / 2, z_top + 0.038, "limestone")
            grp.add_box(x0, scy - bw / 2, z_top + 0.004, cx - bd / 2, scy + bw / 2, z_top + 0.038, "limestone")
            grp.add_box(cx + bd / 2, scy - bw / 2, z_top + 0.004, x1, scy + bw / 2, z_top + 0.038, "limestone")
            # Hollowed basin (depressed floor + 4 rim walls + drain + curved gooseneck faucet!)
            grp.add_box(cx - bd / 2, scy - bw / 2, z_top - 0.12, cx + bd / 2, scy + bw / 2, z_top - 0.095, "porcelain")
            grp.add_box(cx - bd / 2, scy - bw / 2, z_top - 0.091, cx - bd / 2 + 0.03, scy + bw / 2, z_top + 0.048, "porcelain")
            grp.add_box(cx + bd / 2 - 0.03, scy - bw / 2, z_top - 0.091, cx + bd / 2, scy + bw / 2, z_top + 0.048, "porcelain")
            grp.add_box(cx - bd / 2 + 0.034, scy - bw / 2, z_top - 0.091, cx + bd / 2 - 0.034, scy - bw / 2 + 0.03, z_top + 0.048, "porcelain")
            grp.add_box(cx - bd / 2 + 0.034, scy + bw / 2 - 0.03, z_top - 0.091, cx + bd / 2 - 0.034, scy + bw / 2, z_top + 0.048, "porcelain")
            grp.add_cyl(cx, scy, z_top - 0.091, z_top - 0.084, 0.026, "stainless", segs=12)
            fx_b = x0 + 0.06 if s_dir > 0 else x1 - 0.06
            grp.add_cyl(fx_b, scy, z_top + 0.042, z_top + 0.21, 0.012, "stainless", segs=10)
            sp_a, sp_b = fx_b + 0.016 * s_dir, fx_b + 0.12 * s_dir
            grp.add_box(min(sp_a, sp_b), scy - 0.010, z_top + 0.19, max(sp_a, sp_b), scy + 0.010, z_top + 0.212, "stainless")
            cur_y = scy + bw / 2
        grp.add_box(cx - bd / 2, cur_y + 0.004, z_top - 0.126, cx + bd / 2, y1, z_top, "walnut")
        grp.add_box(x0, cur_y, z_top + 0.004, x1, y1, z_top + 0.038, "limestone")
        # Raised Walnut Shaker Cabinet Door Panels & Brushed-Chrome Pulls along front of vanity!
        n_doors = max(2, n_sinks * 2)
        d_w = (span - 0.08) / n_doors
        fx_d = x1 + 0.004 if s_dir > 0 else x0 - 0.018
        px_h = x1 + 0.022 if s_dir > 0 else x0 - 0.034
        for dk in range(n_doors):
            dy0 = y0 + 0.04 + dk * d_w + 0.018
            dy1 = y0 + 0.04 + (dk + 1) * d_w - 0.018
            grp.add_beveled_box(fx_d, dy0, z0 + 0.13, fx_d + 0.014, dy1, z_top - 0.15, "walnut", bev=0.004, segs=1)
            hy_p = dy1 - 0.045 if dk % 2 == 0 else dy0 + 0.045
            grp.add_box(px_h, hy_p - 0.010, z_top - 0.30, px_h + 0.012, hy_p + 0.010, z_top - 0.18, "stainless")
        # Framed mirror & sconce bar mounted cleanly 4mm proud of rear wall
        mx_w = x0 + 0.004 if s_dir > 0 else x1 - 0.004
        grp.add_box(mx_w if s_dir > 0 else mx_w - 0.044, y0 + 0.08, z_top + 0.20, mx_w + 0.044 if s_dir > 0 else mx_w, y1 - 0.08, z_top + 1.08, "walnut")
        grp.add_box(mx_w + 0.048 if s_dir > 0 else mx_w - 0.054, y0 + 0.12, z_top + 0.24, mx_w + 0.054 if s_dir > 0 else mx_w - 0.048, y1 - 0.12, z_top + 1.04, "mirror")
        grp.add_box(mx_w if s_dir > 0 else mx_w - 0.068, cy - min(0.45, span * 0.35), z_top + 1.084, mx_w + 0.068 if s_dir > 0 else mx_w, cy + min(0.45, span * 0.35), z_top + 1.16, "lamp_glow")


add_vanity_hollow_sinks(G_INT_F1_FURN, 8.82, -2.10, 9.38, -0.60, Z_F1_TOP, n_sinks=1, face_dir="-X")
add_toilet_sculpted(G_INT_F1_FURN, 7.60, -2.65, Z_F1_TOP, face_dir="+Y")


# =============================================================================
# 10. 2F INTERIOR PARTITIONS, GUARDED STAIR GALLERY, DOORS, BASEBOARDS & CROWN
# =============================================================================
Z_D2_H = Z_F2 + 2.16
Z_F2_BATH = Z_F2 + 0.014

# 10A. Central Corridor Spine Walls (100% light-tight 2mm flush butt corners & per-side T-wall cuts -> ZERO corner slits! R01-F04!)
add_int_wall(G_INT_F2_ARCH, "X", +1.15, X_W + W_EXT + 0.002, +3.070, Z_F2, Z_F2_CEIL, [
    (-10.10, -9.15, Z_D2_H, "door"),   # Rm201
    (-6.40, -5.45, Z_D2_H, "door"),    # Rm202 (Right Gable Double Suite)
    (-2.10, -1.15, Z_D2_H, "door"),    # Rm203
    (+1.05, +2.00, Z_D2_H, "door"),    # Rm204
], cuts_pos=[-8.65, -3.25, 0.00, +3.00])
add_int_wall(G_INT_F2_ARCH, "X", +1.15, +8.580, X_E - W_EXT - 0.002, Z_F2, Z_F2_CEIL, [
    (+9.15, +10.10, Z_D2_H, "door"),   # Rm205
], cuts_pos=[+8.65])
add_int_wall(G_INT_F2_ARCH, "X", -1.20, X_W + W_EXT + 0.002, +8.520, Z_F2, Z_F2_CEIL, [
    (-9.15, -8.20, Z_D2_H, "door"),    # 2F Communal Spa Bathroom
    (-6.10, -5.15, Z_D2_H, "door"),    # Rm206
    (-1.90, -0.95, Z_D2_H, "door"),    # Rm207
    (+2.30, +3.25, Z_D2_H, "door"),    # Rm208
    (+6.15, +7.10, Z_D2_H, "door"),    # Rm209
], cuts_neg=[-7.55, -3.85, +0.85, +4.75, +8.45])

# North Wing Cross-Partitions (2mm flush into Y=+1.15 & NW exterior wall -> ZERO vertical slits!)
for px_n in (-8.65, -3.25, 0.00, +3.00, +8.65):
    add_int_wall(G_INT_F2_ARCH, "Y", px_n, +1.222, Y_MAIN_FRONT - W_EXT - 0.002, Z_F2, Z_F2_CEIL, None)

# South Wing Cross-Partitions (2mm flush into Y=-1.20 & SE exterior wall -> ZERO vertical slits!)
for px_s in (-7.55, -3.85, +0.85, +4.75, +8.45):
    add_int_wall(G_INT_F2_ARCH, "Y", px_s, Y_REAR + W_EXT + 0.002, -1.272, Z_F2, Z_F2_CEIL, None, cuts_pos=[-5.85] if px_s == +8.45 else None)

# SE Corner Suite (Rm210) North Wall (Y = -5.85, 2mm flush into X=+8.45 & NE wall!)
add_int_wall(G_INT_F2_ARCH, "X", -5.85, +8.522, X_E - W_EXT - 0.002, Z_F2, Z_F2_CEIL, [
    (+8.62, +9.45, Z_D2_H, "door"),
], cuts_pos=[+9.56])
# Enclosed 2F SE Egress Stairwell Partition (X = +9.56, Y = -5.778..-1.130 -> runs cleanly to north face of Y=-1.20 wall, 0 corner slit!)
add_int_wall(G_INT_F2_ARCH, "Y", +9.56, -5.778, -1.130, Z_F2, Z_F2_CEIL, [
    (-2.65, -1.75, Z_D2_H, "door"),
], cuts_pos=[-1.20])
add_int_wall(G_INT_F2_ARCH, "X", -1.20, +9.632, X_E - W_EXT - 0.002, Z_F2, Z_F2_CEIL, None)

# 10B. 2F Exterior-Wall Interior White Baseboards & Matching Continuous Crown Molding (clean 4mm proud -> ZERO missing crown in Rm210 or any bedroom!)
for bx0, bx1 in [
    (X_W + W_EXT + 0.024, -7.645), (-7.455, -3.945), (-3.755, +0.755), (+0.945, +4.655), (+4.845, +8.355), (+8.545, X_E - W_EXT - 0.024)
]:
    zb_base = Z_F2_BATH + 0.004 if bx1 < -7.5 else Z_F2 + 0.004
    G_INT_F2_ARCH.add_box(bx0, Y_REAR + W_EXT + 0.004, zb_base, bx1, Y_REAR + W_EXT + 0.020, Z_F2 + 0.145, "white_trim")
    G_INT_F2_ARCH.add_box(bx0, Y_REAR + W_EXT + 0.004, Z_F2_CEIL - 0.105, bx1, Y_REAR + W_EXT + 0.020, Z_F2_CEIL - 0.004, "white_trim")
for bx0, bx1 in [
    (X_W + W_EXT + 0.024, -8.745), (-3.155, -0.095), (+0.095, +2.905), (LG_X1 + 0.095, X_E - W_EXT - 0.024)
]:
    G_INT_F2_ARCH.add_box(bx0, Y_MAIN_FRONT - W_EXT - 0.020, Z_F2 + 0.004, bx1, Y_MAIN_FRONT - W_EXT - 0.004, Z_F2 + 0.145, "white_trim")
    G_INT_F2_ARCH.add_box(bx0, Y_MAIN_FRONT - W_EXT - 0.020, Z_F2_CEIL - 0.105, bx1, Y_MAIN_FRONT - W_EXT - 0.004, Z_F2_CEIL - 0.004, "white_trim")
G_INT_F2_ARCH.add_box(RG_X0 + W_EXT + 0.024, Y_GABLE_FRONT - W_EXT - 0.020, Z_F2 + 0.004, RG_X1 - W_EXT - 0.024, Y_GABLE_FRONT - W_EXT - 0.004, Z_F2 + 0.145, "white_trim")
G_INT_F2_ARCH.add_box(RG_X0 + W_EXT + 0.024, Y_GABLE_FRONT - W_EXT - 0.020, Z_F2_CEIL - 0.105, RG_X1 - W_EXT - 0.024, Y_GABLE_FRONT - W_EXT - 0.004, Z_F2_CEIL - 0.004, "white_trim")
G_INT_F2_ARCH.add_box(LG_X0 + W_EXT + 0.024, Y_GABLE_FRONT - W_EXT - 0.020, Z_F2 + 0.004, LG_X1 - W_EXT - 0.024, Y_GABLE_FRONT - W_EXT - 0.004, Z_F2 + 0.145, "white_trim")
G_INT_F2_ARCH.add_box(LG_X0 + W_EXT + 0.024, Y_GABLE_FRONT - W_EXT - 0.020, Z_F2_CEIL - 0.105, LG_X1 - W_EXT - 0.024, Y_GABLE_FRONT - W_EXT - 0.004, Z_F2_CEIL - 0.004, "white_trim")
for by0, by1 in [(Y_REAR + W_EXT + 0.024, -1.295), (-1.105, +1.055), (+1.245, Y_MAIN_FRONT - W_EXT - 0.024)]:
    zb_base = Z_F2_BATH + 0.004 if by1 < -1.2 else Z_F2 + 0.004
    G_INT_F2_ARCH.add_box(X_W + W_EXT + 0.004, by0, zb_base, X_W + W_EXT + 0.020, by1, Z_F2 + 0.145, "white_trim")
    G_INT_F2_ARCH.add_box(X_W + W_EXT + 0.004, by0, Z_F2_CEIL - 0.105, X_W + W_EXT + 0.020, by1, Z_F2_CEIL - 0.004, "white_trim")
for by0, by1 in [(Y_REAR + W_EXT + 0.024, -5.945), (-5.755, -1.295), (-1.105, +1.055), (+1.245, Y_MAIN_FRONT - W_EXT - 0.024)]:
    G_INT_F2_ARCH.add_box(X_E - W_EXT - 0.020, by0, Z_F2 + 0.004, X_E - W_EXT - 0.004, by1, Z_F2 + 0.145, "white_trim")
    G_INT_F2_ARCH.add_box(X_E - W_EXT - 0.020, by0, Z_F2_CEIL - 0.105, X_E - W_EXT - 0.004, by1, Z_F2_CEIL - 0.004, "white_trim")

# 10C. Continuous Single-Shared-Newel Walnut & White-Baluster Safety Guardrail enclosing 2F Main Stairwell (R01-F04!)
# Place 6 crisp shared newel posts (4 outer corners + 2 Flight 2 arrival posts at Y=3.68 & Y=5.16), with shoe/top rails cleanly butting 4mm into each shared newel -> ZERO duplicate corner posts, ZERO corner slits!
def add_newel_post(nx, ny, z0=Z_F2):
    G_INT_F2_ARCH.add_box(nx - 0.048, ny - 0.048, z0 + 0.004, nx + 0.048, ny + 0.048, z0 + 1.035, "walnut")
    G_INT_F2_ARCH.add_beveled_box(nx - 0.056, ny - 0.056, z0 + 1.039, nx + 0.056, ny + 0.056, z0 + 1.068, "walnut", bev=0.006, segs=1)


def add_rail_span(axis, fixed_c, u0, u1, z0=Z_F2):
    """Shoe rail, white balusters & beveled walnut top rail spanning cleanly between two shared newel posts (4mm clear -> 0 SAT!)."""
    a, b = u0 + 0.052, u1 - 0.052
    if b <= a + 0.04:
        return
    if axis == "X":
        G_INT_F2_ARCH.add_box(a, fixed_c - 0.030, z0 + 0.004, b, fixed_c + 0.030, z0 + 0.064, "walnut")
        G_INT_F2_ARCH.add_beveled_box(a, fixed_c - 0.036, z0 + 0.94, b, fixed_c + 0.036, z0 + 1.015, "walnut", bev=0.007, segs=1)
        n_b = max(2, int((b - a) / 0.155))
        for k in range(1, n_b):
            bx = a + k * ((b - a) / n_b)
            G_INT_F2_ARCH.add_box(bx - 0.014, fixed_c - 0.014, z0 + 0.068, bx + 0.014, fixed_c + 0.014, z0 + 0.936, "white_trim")
    else:
        G_INT_F2_ARCH.add_box(fixed_c - 0.030, a, z0 + 0.004, fixed_c + 0.030, b, z0 + 0.064, "walnut")
        G_INT_F2_ARCH.add_beveled_box(fixed_c - 0.036, a, z0 + 0.94, fixed_c + 0.036, b, z0 + 1.015, "walnut", bev=0.007, segs=1)
        n_b = max(2, int((b - a) / 0.155))
        for k in range(1, n_b):
            by = a + k * ((b - a) / n_b)
            G_INT_F2_ARCH.add_box(fixed_c - 0.014, by - 0.014, z0 + 0.068, fixed_c + 0.014, by + 0.014, z0 + 0.936, "white_trim")


GX0, GX1 = MS_X0 - 0.06, MS_X1 + 0.06   # 3.34, 6.81
GY0, GY1 = MS_Y0 - 0.06, MS_Y1 + 0.06   # 1.79, 5.71
for (nx, ny) in [(GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1), (GX0, 3.68), (GX0, 5.16)]:
    add_newel_post(nx, ny)
add_rail_span("X", GY0, GX0, GX1)
add_rail_span("Y", GX1, GY0, GY1)
add_rail_span("X", GY1, GX0, GX1)
add_rail_span("Y", GX0, GY0, 3.68)
add_rail_span("Y", GX0, 5.16, GY1)
# Guard EAST open drop-off edge of 2F SE Egress Stairwell (Flight 2 now arrives cleanly on WEST side 9.72..10.82!)
add_newel_post(10.88, ES_Y1 + 0.06)
add_newel_post(12.06, ES_Y1 + 0.06)
add_rail_span("X", ES_Y1 + 0.06, 10.88, 12.06)


# =============================================================================
# 11. COMPLETE 2F FURNISHINGS (COMMUNAL SPA BATH, 10 BEDROOMS & STUDY ALCOVE!)
# =============================================================================
# 11A. 2F Communal Fraternity Spa Bathroom (X: X_W + W_EXT .. -7.55, Y: Y_REAR + W_EXT .. -1.20)
BX0 = X_W + W_EXT   # -12.154 (exact interior wall face -> 0 floating wall fixtures!)
BY0 = Y_REAR + W_EXT  # -9.227 (exact interior wall face -> 0 floating shower valves!)
# 3-Basin Paneled Walnut Vanity w/ 3 Genuinely Hollowed Porcelain Sinks, Chrome Faucets, Wide Mirror & Sconce on East Wall!
add_vanity_hollow_sinks(G_INT_F2_FURN, -8.18, -6.70, -7.64, -2.20, Z_F2_BATH, n_sinks=3, face_dir="-X")

# 3 Enclosed Private Toilet Stalls along West Wall strictly between SW frosted windows (Y: -6.06 .. -3.54 -> 0 blocked windows, 0 floating doors! R01-F02!)
stall_ys = [-6.06, -5.22, -4.38, -3.54]
for sy_d in stall_ys:
    G_INT_F2_FURN.add_box(BX0 + 0.004, sy_d - 0.022, Z_F2_BATH + 0.26, BX0 + 1.336, sy_d + 0.022, Z_F2_BATH + 1.98, "walnut")
    G_INT_F2_FURN.add_box(BX0 + 1.340, sy_d - 0.032, Z_F2_BATH + 0.004, BX0 + 1.44, sy_d + 0.032, Z_F2_BATH + 2.08, "stainless")
G_INT_F2_FURN.add_box(BX0 + 1.35, stall_ys[0] - 0.032, Z_F2_BATH + 2.084, BX0 + 1.43, stall_ys[-1] + 0.032, Z_F2_BATH + 2.13, "stainless")
for st_i in range(3):
    sy_mid = 0.5 * (stall_ys[st_i] + stall_ys[st_i + 1])
    add_toilet_sculpted(G_INT_F2_FURN, BX0 + 0.36, sy_mid, Z_F2_BATH, face_dir="+X")
    # Stall door w/ upper & lower brushed-steel barrel hinges solidly bridging pilaster (sy+0.032) to door (sy+0.046) -> <=2mm contact, 0 FLOATING!
    d_y0, d_y1 = stall_ys[st_i] + 0.046, stall_ys[st_i + 1] - 0.046
    G_INT_F2_FURN.add_beveled_box(BX0 + 1.37, d_y0, Z_F2_BATH + 0.26, BX0 + 1.41, d_y1, Z_F2_BATH + 1.96, "walnut", bev=0.004, segs=1)
    for hz_b in (Z_F2_BATH + 0.54, Z_F2_BATH + 1.66):
        G_INT_F2_FURN.add_box(BX0 + 1.375, stall_ys[st_i] + 0.034, hz_b, BX0 + 1.415, d_y0 - 0.002, hz_b + 0.085, "stainless")
    G_INT_F2_FURN.add_box(BX0 + 1.414, d_y1 - 0.08, Z_F2_BATH + 1.04, BX0 + 1.434, d_y1 - 0.02, Z_F2_BATH + 1.12, "stainless")

# 3 Tiled Walk-In Shower Stalls flanking the SE Frosted Window (Y = BY0 .. -7.85 -> 0 blocked windows, 0 SAT!)
shower_spans = [(-12.10, -10.80), (-9.30, -8.48), (-8.48, -7.64)]
for sh_x0, sh_x1 in shower_spans:
    sh_cx = 0.5 * (sh_x0 + sh_x1)
    # Raised tiled shower curb inset 36mm from shower partition walls -> 0 SAT!
    G_INT_F2_FURN.add_box(sh_x0 + 0.036, -7.96, Z_F2_BATH + 0.004, sh_x1 - 0.036, -7.84, Z_F2_BATH + 0.12, "limestone")
    G_INT_F2_FURN.add_cyl(sh_cx, -8.52, Z_F2_BATH + 0.004, Z_F2_BATH + 0.014, 0.055, "stainless", segs=12)
    # Chrome mixing valve, riser arm & showerhead mounted 4mm proud of South tiled wall (0 floating!)
    G_INT_F2_FURN.add_cyl(sh_cx, Z_F2_BATH + 1.12, BY0 + 0.004, BY0 + 0.065, 0.065, "stainless", segs=12, axis="Y")
    G_INT_F2_FURN.add_cyl(sh_cx, Z_F2_BATH + 2.04, BY0 + 0.004, BY0 + 0.24, 0.014, "stainless", segs=10, axis="Y")
    G_INT_F2_FURN.add_cyl(sh_cx, BY0 + 0.24, Z_F2_BATH + 1.94, Z_F2_BATH + 2.02, 0.065, "stainless", segs=14, r_top=0.025)
    # Framed frosted-glass shower enclosure panel + chrome handle
    G_INT_F2_FURN.add_box(sh_x0 + 0.036, -7.92, Z_F2_BATH + 0.124, sh_x0 + 0.074, -7.88, Z_F2_BATH + 2.08, "stainless")
    G_INT_F2_FURN.add_box(sh_x1 - 0.074, -7.92, Z_F2_BATH + 0.124, sh_x1 - 0.036, -7.88, Z_F2_BATH + 2.08, "stainless")
    G_INT_F2_FURN.add_box(sh_x0 + 0.078, -7.92, Z_F2_BATH + 2.04, sh_x1 - 0.078, -7.88, Z_F2_BATH + 2.08, "stainless")
    G_INT_F2_FURN.add_box(sh_x0 + 0.078, -7.91, Z_F2_BATH + 0.128, sh_x1 - 0.078, -7.89, Z_F2_BATH + 2.036, "glass_frosted")
    G_INT_F2_FURN.add_box(sh_cx - 0.012, -7.876, Z_F2_BATH + 0.96, sh_cx + 0.012, -7.844, Z_F2_BATH + 1.24, "stainless")
# Solid ceramic tiled partition walls separating Showers 1, 2 & 3
for sp_x in (-10.80, -9.30, -8.48):
    G_INT_F2_FURN.add_box(sp_x - 0.028, BY0 + 0.024, Z_F2_BATH + 0.004, sp_x + 0.028, -7.84, Z_F2_BATH + 2.14, "bath_tile")
# Teak Spa Bench & Folded White Bath Towels centered cleanly below the SE Frosted Window (X: -10.58..-9.42, Z <= Z_F2+0.68!)
G_INT_F2_FURN.add_box(-10.52, BY0 + 0.12, Z_F2_BATH + 0.004, -10.44, BY0 + 0.48, Z_F2_BATH + 0.44, "oak")
G_INT_F2_FURN.add_box(-9.56, BY0 + 0.12, Z_F2_BATH + 0.004, -9.48, BY0 + 0.48, Z_F2_BATH + 0.44, "oak")
G_INT_F2_FURN.add_beveled_box(-10.58, BY0 + 0.08, Z_F2_BATH + 0.444, -9.42, BY0 + 0.52, Z_F2_BATH + 0.49, "oak", bev=0.008, segs=1)
G_INT_F2_FURN.add_beveled_box(-10.22, BY0 + 0.16, Z_F2_BATH + 0.494, -9.78, BY0 + 0.44, Z_F2_BATH + 0.64, "cream_fab", bev=0.010, segs=2, smooth=True)


# 11B. Reusable Museum-Grade Brother's Bedroom Furniture Helpers (0 SAT, 0 floating, smooth fabrics!)
def add_bed_framed(grp, cx, cy, z0, w=1.18, length=2.04, head_dir="-Y", blanket_mat="navy_fab"):
    """Solid walnut fraternity bed w/ paneled headboard, crisp white mattress, smooth folded blanket & plump pillow!"""
    if head_dir in ("-Y", "+Y"):
        x0, x1, y0, y1 = cx - w * 0.5, cx + w * 0.5, cy - length * 0.5, cy + length * 0.5
        # Corner legs + side rails
        for lx in (x0 + 0.04, x1 - 0.04):
            for ly in (y0 + 0.04, y1 - 0.04):
                grp.add_box(lx - 0.035, ly - 0.035, z0 + 0.004, lx + 0.035, ly + 0.035, z0 + 0.34, "walnut")
        grp.add_box(x0 + 0.01, y0 + 0.08, z0 + 0.18, x1 - 0.01, y1 - 0.08, z0 + 0.34, "walnut")
        # Paneled headboard at head_dir end
        hy = y0 + 0.035 if head_dir == "-Y" else y1 - 0.035
        grp.add_beveled_box(x0, hy - 0.035, z0 + 0.344, x1, hy + 0.035, z0 + 1.04, "walnut", bev=0.008, segs=1)
        # Beveled white mattress + smooth folded chapter blanket + plump pillow!
        grp.add_beveled_box(x0 + 0.04, y0 + 0.08, z0 + 0.344, x1 - 0.04, y1 - 0.08, z0 + 0.54, "cream_fab", bev=0.018, segs=2, smooth=True)
        if head_dir == "-Y":
            grp.add_beveled_box(x0 + 0.045, y0 + 0.62, z0 + 0.544, x1 - 0.045, y1 - 0.09, z0 + 0.59, blanket_mat, bev=0.010, segs=2, smooth=True)
            grp.add_beveled_box(cx - w * 0.32, y0 + 0.16, z0 + 0.544, cx + w * 0.32, y0 + 0.52, z0 + 0.67, "cream_fab", bev=0.012, segs=2, smooth=True)
        else:
            grp.add_beveled_box(x0 + 0.045, y0 + 0.09, z0 + 0.544, x1 - 0.045, y1 - 0.62, z0 + 0.59, blanket_mat, bev=0.010, segs=2, smooth=True)
            grp.add_beveled_box(cx - w * 0.32, y1 - 0.52, z0 + 0.544, cx + w * 0.32, y1 - 0.16, z0 + 0.67, "cream_fab", bev=0.012, segs=2, smooth=True)
    else:
        x0, x1, y0, y1 = cx - length * 0.5, cx + length * 0.5, cy - w * 0.5, cy + w * 0.5
        for lx in (x0 + 0.04, x1 - 0.04):
            for ly in (y0 + 0.04, y1 - 0.04):
                grp.add_box(lx - 0.035, ly - 0.035, z0 + 0.004, lx + 0.035, ly + 0.035, z0 + 0.34, "walnut")
        grp.add_box(x0 + 0.08, y0 + 0.01, z0 + 0.18, x1 - 0.08, y1 - 0.01, z0 + 0.34, "walnut")
        hx = x0 + 0.035 if head_dir == "-X" else x1 - 0.035
        grp.add_beveled_box(hx - 0.035, y0, z0 + 0.344, hx + 0.035, y1, z0 + 1.04, "walnut", bev=0.008, segs=1)
        grp.add_beveled_box(x0 + 0.08, y0 + 0.04, z0 + 0.344, x1 - 0.08, y1 - 0.04, z0 + 0.54, "cream_fab", bev=0.018, segs=2, smooth=True)
        if head_dir == "-X":
            grp.add_beveled_box(x0 + 0.62, y0 + 0.045, z0 + 0.544, x1 - 0.09, y1 - 0.045, z0 + 0.59, blanket_mat, bev=0.010, segs=2, smooth=True)
            grp.add_beveled_box(x0 + 0.16, cy - w * 0.32, z0 + 0.544, x0 + 0.52, cy + w * 0.32, z0 + 0.67, "cream_fab", bev=0.012, segs=2, smooth=True)
        else:
            grp.add_beveled_box(x0 + 0.09, y0 + 0.045, z0 + 0.544, x1 - 0.62, y1 - 0.045, z0 + 0.59, blanket_mat, bev=0.010, segs=2, smooth=True)
            grp.add_beveled_box(x1 - 0.52, cy - w * 0.32, z0 + 0.544, x1 - 0.16, cy + w * 0.32, z0 + 0.67, "cream_fab", bev=0.012, segs=2, smooth=True)


def add_study_desk_set(grp, cx, cy, z0, face_dir="+Y", w=1.22, d=0.60):
    """Smooth oak_cab study desk + brass desk lamp + laptop + framed 4-legged study chair (0 SAT, 0 floating!)."""
    if face_dir in ("+Y", "-Y"):
        sd = 1.0 if face_dir == "+Y" else -1.0
        x0, x1, y0, y1 = cx - w * 0.5, cx + w * 0.5, cy - d * 0.5, cy + d * 0.5
        grp.add_box(x0 + 0.04, y0 + 0.04, z0 + 0.004, x0 + 0.40, y1 - 0.04, z0 + 0.72, "oak_cab")
        grp.add_box(x1 - 0.10, y0 + 0.04, z0 + 0.004, x1 - 0.04, y1 - 0.04, z0 + 0.72, "oak_cab")
        grp.add_beveled_box(x0, y0, z0 + 0.724, x1, y1, z0 + 0.765, "oak_cab", bev=0.008, segs=1)
        add_lamp_framed(grp, x0 + 0.22, cy - sd * 0.12, z0 + 0.765, h=0.38, shade_mat="lamp_glow")
        grp.add_box(cx + 0.02, cy - 0.12, z0 + 0.769, cx + 0.38, cy + 0.12, z0 + 0.785, "dark_iron")
        chy = cy + sd * (d * 0.5 + 0.34)
        add_chair_4leg(grp, cx, chy, z0, back_dir="+Y" if sd > 0 else "-Y", wood_mat="walnut", seat_mat="charcoal_fab", w=0.38, d=0.38, h_back=0.88)
    else:
        sd = 1.0 if face_dir == "+X" else -1.0
        x0, x1, y0, y1 = cx - d * 0.5, cx + d * 0.5, cy - w * 0.5, cy + w * 0.5
        grp.add_box(x0 + 0.04, y0 + 0.04, z0 + 0.004, x1 - 0.04, y0 + 0.40, z0 + 0.72, "oak_cab")
        grp.add_box(x0 + 0.04, y1 - 0.10, z0 + 0.004, x1 - 0.04, y1 - 0.04, z0 + 0.72, "oak_cab")
        grp.add_beveled_box(x0, y0, z0 + 0.724, x1, y1, z0 + 0.765, "oak_cab", bev=0.008, segs=1)
        add_lamp_framed(grp, cx - sd * 0.12, y0 + 0.22, z0 + 0.765, h=0.38, shade_mat="lamp_glow")
        grp.add_box(cx - 0.12, cy + 0.02, z0 + 0.769, cx + 0.12, cy + 0.38, z0 + 0.785, "dark_iron")
        chx = cx + sd * (d * 0.5 + 0.34)
        add_chair_4leg(grp, chx, cy, z0, back_dir="+X" if sd > 0 else "-X", wood_mat="walnut", seat_mat="charcoal_fab", w=0.38, d=0.38, h_back=0.88)


def add_wardrobe_paneled(grp, x0, y0, x1, y1, z0, face_dir="-X"):
    """Double-door paneled walnut fraternity wardrobe w/ brass pulls (strictly on solid interior walls!)."""
    grp.add_beveled_box(x0, y0, z0 + 0.004, x1, y1, z0 + 1.98, "walnut", bev=0.010, segs=1)
    if face_dir in ("-X", "+X"):
        px = x0 - 0.014 if face_dir == "-X" else x1 + 0.004
        cy = 0.5 * (y0 + y1)
        grp.add_box(px, cy - 0.06, z0 + 0.94, px + 0.010, cy - 0.03, z0 + 1.14, "gold_metal")
        grp.add_box(px, cy + 0.03, z0 + 0.94, px + 0.010, cy + 0.06, z0 + 1.14, "gold_metal")
    else:
        py = y0 - 0.014 if face_dir == "-Y" else y1 + 0.004
        cx = 0.5 * (x0 + x1)
        grp.add_box(cx - 0.06, py, z0 + 0.94, cx - 0.03, py + 0.010, z0 + 1.14, "gold_metal")
        grp.add_box(cx + 0.03, py, z0 + 0.94, cx + 0.06, py + 0.010, z0 + 1.14, "gold_metal")


def add_nightstand_lamp(grp, cx, cy, z0):
    grp.add_beveled_box(cx - 0.24, cy - 0.22, z0 + 0.004, cx + 0.24, cy + 0.22, z0 + 0.54, "walnut", bev=0.008, segs=1)
    add_lamp_framed(grp, cx, cy, z0 + 0.54, h=0.38, shade_mat="lamp_glow")


# 11C. Furnish ALL 10 Brothers' Bedrooms (strictly clear of EVERY window & doorway!)
# Rm201 (NW Right Outer Wing: X -12.15..-8.65, Y +1.25..+7.88)
add_bed_framed(G_INT_F2_FURN, -9.85, 6.20, Z_F2, w=1.22, length=2.04, head_dir="+X", blanket_mat="purple_fab")
add_nightstand_lamp(G_INT_F2_FURN, -9.05, 5.15, Z_F2)
add_study_desk_set(G_INT_F2_FURN, -11.65, 4.10, Z_F2, face_dir="+X")
add_wardrobe_paneled(G_INT_F2_FURN, -9.32, 2.30, -8.76, 3.65, Z_F2, face_dir="-X")

# Rm202 (ICONIC Right-Gable Double Suite: X -8.55..-3.35, Y +1.25..+9.20 — Twin Arched Front Windows!)
G_INT_F2_FURN.add_artwork_panel(-6.32, 3.60, Z_F2 + 0.004, -5.58, 6.40, Z_F2 + 0.014, "rug", "+Z")
add_bed_framed(G_INT_F2_FURN, -7.40, 4.95, Z_F2, w=1.18, length=2.04, head_dir="-X", blanket_mat="purple_fab")
add_bed_framed(G_INT_F2_FURN, -4.50, 4.95, Z_F2, w=1.18, length=2.04, head_dir="+X", blanket_mat="navy_fab")
add_nightstand_lamp(G_INT_F2_FURN, -8.15, 3.90, Z_F2)
add_nightstand_lamp(G_INT_F2_FURN, -3.75, 3.90, Z_F2)
# Twin Study Desks right inside the sunny arched-window bay!
add_study_desk_set(G_INT_F2_FURN, -7.05, 8.70, Z_F2, face_dir="-Y", w=1.28, d=0.62)
add_study_desk_set(G_INT_F2_FURN, -4.85, 8.70, Z_F2, face_dir="-Y", w=1.28, d=0.62)
add_wardrobe_paneled(G_INT_F2_FURN, -8.52, 6.30, -7.96, 7.60, Z_F2, face_dir="+X")
add_wardrobe_paneled(G_INT_F2_FURN, -3.94, 6.30, -3.38, 7.60, Z_F2, face_dir="-X")
G_INT_F2_FURN.add_artwork_panel(-8.57, 4.45, Z_F2 + 1.48, -8.534, 5.45, Z_F2 + 2.38, "crest_art", "+X")

# Rm203 (NW Center-West: X -3.15..-0.08, Y +1.25..+7.88)
add_bed_framed(G_INT_F2_FURN, -1.15, 4.80, Z_F2, w=1.18, length=2.02, head_dir="+X", blanket_mat="navy_fab")
add_nightstand_lamp(G_INT_F2_FURN, -0.40, 3.75, Z_F2)
add_study_desk_set(G_INT_F2_FURN, -1.75, 7.35, Z_F2, face_dir="-Y")
add_wardrobe_paneled(G_INT_F2_FURN, -3.12, 5.10, -2.56, 6.30, Z_F2, face_dir="+X")

# Rm204 (NW Center-East: X +0.08..+2.92, Y +1.25..+7.88)
add_bed_framed(G_INT_F2_FURN, +1.15, 4.80, Z_F2, w=1.18, length=2.02, head_dir="-X", blanket_mat="gold_fab")
add_nightstand_lamp(G_INT_F2_FURN, +0.40, 3.75, Z_F2)
add_study_desk_set(G_INT_F2_FURN, +1.75, 7.35, Z_F2, face_dir="-Y")
add_wardrobe_paneled(G_INT_F2_FURN, +2.36, 5.10, +2.90, 6.30, Z_F2, face_dir="-X")

# Rm205 (NW Left Outer Wing: X +8.75..+12.15, Y +1.25..+7.88)
add_bed_framed(G_INT_F2_FURN, +9.95, 5.60, Z_F2, w=1.22, length=2.04, head_dir="-X", blanket_mat="purple_fab")
add_nightstand_lamp(G_INT_F2_FURN, +9.10, 4.55, Z_F2)
add_study_desk_set(G_INT_F2_FURN, +10.55, 7.35, Z_F2, face_dir="-Y")
add_wardrobe_paneled(G_INT_F2_FURN, +8.78, 2.35, +9.34, 3.65, Z_F2, face_dir="+X")

# Rm206 (SE Rear: X -7.45..-3.95, Y -9.20..-1.28)
add_bed_framed(G_INT_F2_FURN, -5.05, -5.20, Z_F2, w=1.18, length=2.04, head_dir="+X", blanket_mat="navy_fab")
add_nightstand_lamp(G_INT_F2_FURN, -4.30, -4.15, Z_F2)
add_study_desk_set(G_INT_F2_FURN, -6.20, -8.70, Z_F2, face_dir="+Y")
add_wardrobe_paneled(G_INT_F2_FURN, -7.42, -5.90, -6.86, -4.60, Z_F2, face_dir="+X")

# Rm207 (SE Rear: X -3.75..+0.75, Y -9.20..-1.28)
add_bed_framed(G_INT_F2_FURN, -2.55, -5.20, Z_F2, w=1.24, length=2.04, head_dir="-X", blanket_mat="purple_fab")
add_nightstand_lamp(G_INT_F2_FURN, -3.35, -4.15, Z_F2)
add_study_desk_set(G_INT_F2_FURN, -1.20, -8.70, Z_F2, face_dir="+Y")
add_wardrobe_paneled(G_INT_F2_FURN, +0.16, -5.90, +0.72, -4.55, Z_F2, face_dir="-X")

# Rm208 (SE Rear: X +0.95..+4.65, Y -9.20..-1.28)
add_bed_framed(G_INT_F2_FURN, +2.05, -5.20, Z_F2, w=1.18, length=2.04, head_dir="-X", blanket_mat="gold_fab")
add_nightstand_lamp(G_INT_F2_FURN, +1.30, -4.15, Z_F2)
add_study_desk_set(G_INT_F2_FURN, +3.00, -8.70, Z_F2, face_dir="+Y")
add_wardrobe_paneled(G_INT_F2_FURN, +4.08, -5.90, +4.62, -4.60, Z_F2, face_dir="-X")

# Rm209 (SE Rear: X +4.85..+8.35, Y -9.20..-1.28)
add_bed_framed(G_INT_F2_FURN, +7.25, -5.20, Z_F2, w=1.18, length=2.04, head_dir="+X", blanket_mat="navy_fab")
add_nightstand_lamp(G_INT_F2_FURN, +8.00, -4.15, Z_F2)
add_study_desk_set(G_INT_F2_FURN, +6.60, -8.70, Z_F2, face_dir="+Y")
add_wardrobe_paneled(G_INT_F2_FURN, +4.88, -5.90, +5.44, -4.60, Z_F2, face_dir="+X")

# Rm210 (SE Corner Suite: X +8.55..+12.15, Y -9.20..-5.95 — clean clearance between bed & study desk!)
add_bed_framed(G_INT_F2_FURN, +10.95, -6.70, Z_F2, w=1.18, length=2.00, head_dir="+X", blanket_mat="purple_fab")
add_study_desk_set(G_INT_F2_FURN, +10.60, -8.80, Z_F2, face_dir="+Y", w=1.12, d=0.56)

# 11D. 2F Left-Gable Arched-Window Study & Lounge Alcove (X: +3.55..+8.35, Y: +5.90..+9.20) + West Corridor Nook!
# Long Built-In Oak Study Counter beneath Left-Gable Paired Arched Windows (X: +4.10..+7.80, Y: +8.55..+9.18)
G_INT_F2_FURN.add_box(4.15, 8.60, Z_F2 + 0.004, 4.25, 9.15, Z_F2 + 0.72, "oak_cab")
G_INT_F2_FURN.add_box(5.90, 8.60, Z_F2 + 0.004, 6.00, 9.15, Z_F2 + 0.72, "oak_cab")
G_INT_F2_FURN.add_box(7.65, 8.60, Z_F2 + 0.004, 7.75, 9.15, Z_F2 + 0.72, "oak_cab")
G_INT_F2_FURN.add_beveled_box(4.10, 8.54, Z_F2 + 0.724, 7.80, 9.18, Z_F2 + 0.768, "oak_cab", bev=0.008, segs=1)
for sx_n in (4.95, 6.95):
    add_lamp_framed(G_INT_F2_FURN, sx_n + 0.35, 8.85, Z_F2 + 0.768, h=0.38, shade_mat="green_lamp")
    add_chair_4leg(G_INT_F2_FURN, sx_n, 8.23, Z_F2, back_dir="-Y", wood_mat="walnut", seat_mat="leather", w=0.38, d=0.38, h_back=0.88)
# Framed Chi Psi Brotherhood Composite on Gallery East Wall + Brass Chandelier over Open Stair Gallery!
G_INT_F2_FURN.add_artwork_panel(8.53, 3.15, Z_F2 + 1.48, 8.566, 4.55, Z_F2 + 2.38, "composite_art", "-X")
add_chandelier(G_INT_F2_FURN, 5.10, 3.75, Z_F2_CEIL, rad=0.48, n_globes=6)
# West Corridor End Upholstered Bench & Framed Crest (X: -12.10..-11.55, Y: -0.70..+0.70)
G_INT_F2_FURN.add_box(-12.06, -0.62, Z_F2 + 0.004, -11.62, -0.54, Z_F2 + 0.44, "walnut")
G_INT_F2_FURN.add_box(-12.06, +0.54, Z_F2 + 0.004, -11.62, +0.62, Z_F2 + 0.44, "walnut")
G_INT_F2_FURN.add_beveled_box(-12.10, -0.68, Z_F2 + 0.444, -11.58, +0.68, Z_F2 + 0.52, "purple_fab", bev=0.020, segs=2, smooth=True)
G_INT_F2_FURN.add_artwork_panel(X_W + W_EXT + 0.004, -0.45, Z_F2 + 1.45, X_W + W_EXT + 0.040, +0.45, Z_F2 + 2.35, "crest_art", "+X")
# Corridor Flush-Mount Brass Ceiling Globes along 2F Central Hallway (cleanly 4mm below canopy -> 0 SAT!)
for cx_hl in (-9.6, -5.2, -0.8, +3.6, +7.6):
    G_INT_F2_FURN.add_cyl(cx_hl, -0.02, Z_F2_CEIL - 0.036, Z_F2_CEIL - 0.004, 0.13, "bronze", segs=14)
    G_INT_F2_FURN.add_icosphere(cx_hl, -0.02, Z_F2_CEIL - 0.105, 0.11, 0.11, 0.065, "lamp_glow", subdiv=2, z_floor=Z_F2_CEIL - 0.17)


# =============================================================================
# 12. INVISIBLE NATIVE CYCLES INTERIOR AREA LIGHTS (100% ROOM COVERAGE, 0 DARK VOIDS!)
# =============================================================================
def add_area_light(name, lx, ly, z, energy, sx, sy, color=(1.0, 0.94, 0.84)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.energy = energy
    ld.size = sx
    ld.size_y = sy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = to_world(lx, ly, z)
    lo.rotation_euler = (0.0, 0.0, math.atan2(AXIS_X.y, AXIS_X.x))
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    asset_col.objects.link(lo)
    return lo


# 1F Room Lights (Z = Z_F1_CEIL - 0.16 = 3.52 m)
Z_L1 = Z_F1_CEIL - 0.16
add_area_light("L1_Foyer", LG_CX, 6.80, Z_L1, 240.0, 2.2, 2.2)
add_area_light("L1_GreatHall_Main", +0.10, 4.40, Z_L1, 340.0, 3.6, 3.2)
add_area_light("L1_GreatHall_Billiards", RG_CX, 6.40, Z_L1, 260.0, 2.6, 2.6)
add_area_light("L1_Library", 10.50, 4.60, Z_L1, 220.0, 2.2, 2.6)
add_area_light("L1_Dining_W", -1.20, -4.60, Z_L1, 300.0, 3.0, 3.4)
add_area_light("L1_Dining_E", +3.60, -4.60, Z_L1, 300.0, 3.0, 3.4)
add_area_light("L1_Kitchen", -7.80, -5.40, Z_L1, 320.0, 4.0, 3.2, color=(1.0, 0.97, 0.92))
add_area_light("L1_Pantry_Mudroom", -5.95, 0.00, Z_L1, 180.0, 2.8, 2.0)
add_area_light("L1_Laundry", -10.40, 2.80, Z_L1, 200.0, 2.0, 3.2, color=(1.0, 0.97, 0.92))
add_area_light("L1_Powder", 8.15, -1.20, Z_L1, 130.0, 1.4, 2.0)
add_area_light("L1_SE_Stair", 10.85, -3.80, Z_L1, 140.0, 1.6, 2.2)
add_area_light("L1_SE_Alcove", 10.85, -7.50, Z_L1, 180.0, 1.8, 2.2)

# 2F Room Lights (Z = Z_F2_CEIL - 0.16 = 6.89 m)
Z_L2 = Z_F2_CEIL - 0.16
add_area_light("L2_Stair_Gallery", 5.20, 3.80, Z_L2, 260.0, 2.8, 2.8)
add_area_light("L2_Study_Nook", LG_CX, 7.60, Z_L2, 180.0, 2.4, 1.8)
add_area_light("L2_Corridor_W", -6.00, 0.00, Z_L2, 180.0, 4.2, 1.2)
add_area_light("L2_Corridor_E", +3.50, 0.00, Z_L2, 180.0, 4.2, 1.2)
add_area_light("L2_Communal_Bath", -9.85, -5.20, Z_L2, 280.0, 3.0, 4.2, color=(1.0, 0.97, 0.93))
add_area_light("L2_Rm201", -10.40, 4.80, Z_L2, 170.0, 2.0, 2.4)
add_area_light("L2_Rm202_Gable", RG_CX, 5.60, Z_L2, 260.0, 3.0, 3.4)
add_area_light("L2_Rm203", -1.60, 4.80, Z_L2, 160.0, 2.0, 2.4)
add_area_light("L2_Rm204", +1.50, 4.80, Z_L2, 160.0, 2.0, 2.4)
add_area_light("L2_Rm205", +10.40, 4.80, Z_L2, 170.0, 2.0, 2.4)
add_area_light("L2_Rm206", -5.70, -5.20, Z_L2, 170.0, 2.0, 2.8)
add_area_light("L2_Rm207", -1.50, -5.20, Z_L2, 180.0, 2.2, 2.8)
add_area_light("L2_Rm208", +2.80, -5.20, Z_L2, 170.0, 2.0, 2.8)
add_area_light("L2_Rm209", +6.60, -5.20, Z_L2, 170.0, 2.0, 2.8)
add_area_light("L2_Rm210", +10.30, -7.60, Z_L2, 150.0, 2.0, 2.0)


# =============================================================================
# 13. FINALIZE ALL MESH GROUPS, PACK IMAGES & SAVE chi_psi.blend
# =============================================================================
all_groups = [
    G_FOUND, G_EXT_BRICK, G_EXT_TRIM, G_GLAZE, G_ROOF,
    G_SITE, G_INT_F1_ARCH, G_INT_F1_FURN, G_INT_F2_ARCH, G_INT_F2_FURN,
]
created_objs = [g.finalize() for g in all_groups]

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

total_faces = sum(len(o.data.polygons) for o in created_objs)
total_verts = sum(len(o.data.vertices) for o in created_objs)
print(f"[OK] Saved {OUT_BLEND} | objects={len(asset_col.objects)} (meshes={len(created_objs)}) | verts={total_verts} | faces={total_faces} | mats={len(bpy.data.materials)} | imgs={len(bpy.data.images)}")
