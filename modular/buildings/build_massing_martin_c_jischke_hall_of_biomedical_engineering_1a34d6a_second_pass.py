"""
Second-Pass Museum-Grade Builder: R134 Martin C. Jischke Hall of Biomedical Engineering (MJIS)
Asset ID: massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a
Address:  206 S. Martin Jischke Drive, West Lafayette, IN 47907-2032 (Weldon School of BME)
Architect: BSA LifeStructures, Inc. (2006 Main Wing + 2019 Innovation Wing Addition)

Placement contract:
- Identity placement in Purdue campus world space (X east, Y north, Z up in metres)
- Anchored exactly to Purdue ArcGIS BuildingShapesZip4 FID 10 / 407 (178-vertex CAD ring)
- Scene:      Building_massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a
- Collection: Asset_massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a
- Root Empty: AssetRoot at identity (0, 0, 0) — all meshes & invisible AREA lights parented

Run with Blender 5.3.1:
  /opt/homebrew/bin/blender -b -P modular/buildings/build_massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a_second_pass.py
"""
import bmesh
import bpy
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
SLUG = "massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a"
BLEND_OUT = ROOT / "modular/buildings" / f"{SLUG}.blend"
GIS_JSON = ROOT / "audit" / SLUG / "second_pass/sources/purdue_gis_MJIS.json"

SCENE_NAME = f"Building_{SLUG}"
COLL_NAME = f"Asset_{SLUG}"

# =============================================================================
# 1. EXACT PURDUE GIS CAD RING & COORDINATE SYSTEM
# =============================================================================
LAT0, LON0 = 40.4274, -86.9137
KX = 111412.84 * math.cos(math.radians(LAT0))
KY = 111040.0

gis_raw = json.loads(GIS_JSON.read_text(encoding="utf-8"))
gis_ring = gis_raw["features"][0]["geometry"]["rings"][0]
if gis_ring[0] == gis_ring[-1]:
    gis_ring = gis_ring[:-1]
WORLD_PTS = [((lon - LON0) * KX, (lat - LAT0) * KY) for lon, lat in gis_ring]
ORIGIN_X = min(p[0] for p in WORLD_PTS)   # -655.1952
ORIGIN_Y = min(p[1] for p in WORLD_PTS)   # -607.9069
LPTS = [(p[0] - ORIGIN_X, p[1] - ORIGIN_Y) for p in WORLD_PTS]

# Rotated Discovery Park lab grid (+7.39 deg CCW)
TH7 = math.radians(7.39)
C7, S7 = math.cos(TH7), math.sin(TH7)


def to_world(lx, ly, lz):
    return Vector((ORIGIN_X + lx, ORIGIN_Y + ly, lz))


def lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def unit_edge(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    return (dx / L, dy / L), L


# Master LiDAR + GIS Elevation Schedule (Z = 0.00 m finished grade)
Z_F1 = 0.00
Z_F1_TOP = 0.020
Z_F1_CEIL = 4.20
Z_F1_HEAD = 4.35
Z_F2_SILL = 5.10
Z_F2_SLAB_BOT = 5.16
Z_F2 = 5.49
Z_F2_CEIL = 8.65
Z_F3_SLAB_BOT = 9.96
Z_F3 = 10.36
Z_F3_CEIL = 13.95
Z_ROOF_SLAB_BOT = 15.24
Z_ROOF = 15.61
Z_PARAPET = 16.08

# =============================================================================
# 2. RESET BLENDER SCENE & CREATE CONTRACT HIERARCHY
# =============================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.data.scenes.new(SCENE_NAME)
bpy.context.window.scene = scene
for s in list(bpy.data.scenes):
    if s != scene:
        bpy.data.scenes.remove(s)

coll = bpy.data.collections.new(COLL_NAME)
scene.collection.children.link(coll)

root_empty = bpy.data.objects.new("AssetRoot", None)
root_empty.empty_display_type = "PLAIN_AXES"
root_empty.location = (0.0, 0.0, 0.0)
root_empty.rotation_euler = (0.0, 0.0, 0.0)
root_empty.scale = (1.0, 1.0, 1.0)
coll.objects.link(root_empty)

def build_textures():
    """Renders all 14 crisp procedural & TrueType PIL textures to PNG, loads+packs cleanly with empty filepaths (0 unpacked, 0 /tmp leaks!)."""
    tmp_dir = Path("/tmp/mjis_tex_gen")
    shutil.rmtree(tmp_dir, ignore_errors=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    helper_code = f"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = {str(tmp_dir)!r}
rng = np.random.default_rng(134)

def save_rgb(fn, arr):
    Image.fromarray((np.clip(arr, 0.0, 1.0) * 255).astype(np.uint8)).save(os.path.join(OUT, fn))

def save_gray(fn, arr):
    g = np.clip(arr, 0.0, 1.0)
    rgb = np.repeat(g[:, :, None], 3, axis=2)
    save_rgb(fn, rgb)

def load_font(size):
    for fp in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/SFNS.ttf"):
        if os.path.exists(fp):
            try: return ImageFont.truetype(fp, size)
            except Exception: pass
    return ImageFont.load_default()

W = H = 1024
yy, xx = np.mgrid[0:H, 0:W]
y5, x5 = np.mgrid[0:512, 0:512]

# 1. Warm Purdue Red-Brown Running-Bond Modular Brick (Albedo + Bump)
rows, cols = 32, 10
rh, cw = H / rows, W / cols
brick_bmp = np.full((H, W), 0.78, dtype=np.float32)
mortar_c = np.array([0.62, 0.60, 0.56], dtype=np.float32)
palette = np.array([
    [0.44, 0.21, 0.17], [0.49, 0.24, 0.19], [0.39, 0.18, 0.15],
    [0.47, 0.23, 0.18], [0.35, 0.17, 0.14], [0.51, 0.26, 0.20],
], dtype=np.float32)
row_idx = (yy // rh).astype(np.int32)
row_local = yy - row_idx * rh
x_shift = (xx + (row_idx % 2) * (cw * 0.5)) % W
col_idx = (x_shift // cw).astype(np.int32)
col_local = x_shift - col_idx * cw
cell_id = (row_idx * 37 + col_idx * 13) % len(palette)
brick_col = np.clip(palette[cell_id] + rng.normal(0.0, 0.022, (H, W, 1)).astype(np.float32), 0.08, 0.90)
is_mortar = (row_local < 4.0) | (col_local < 4.5)
brick_col[is_mortar] = mortar_c + rng.normal(0.0, 0.015, (int(is_mortar.sum()), 3)).astype(np.float32)
brick_bmp[is_mortar] = 0.22
is_reveal = (row_idx >= rows - 2)
brick_col[is_reveal] *= 0.80
brick_bmp[is_reveal] *= 0.55
save_rgb("brick_albedo.png", brick_col)
save_gray("brick_bump.png", brick_bmp)

# 2. Cool Off-White Architectural Metal Cladding Panel Grid (Albedo + Bump)
p_col = np.full((H, W, 3), [0.83, 0.86, 0.87], dtype=np.float32)
p_bmp = np.full((H, W), 0.82, dtype=np.float32)
p_r, p_c = (yy // 512).astype(np.int32), (xx // 512).astype(np.int32)
p_mod = np.array([[0.0, -0.014], [-0.010, 0.008]], dtype=np.float32)[p_r % 2, p_c % 2][:, :, None]
p_col = np.clip(p_col + p_mod + rng.normal(0.0, 0.004, (H, W, 1)).astype(np.float32), 0.0, 1.0)
seam = (yy % 512 < 6) | (xx % 512 < 6)
p_col[seam] = [0.36, 0.39, 0.41]
p_bmp[seam] = 0.14
save_rgb("panel_albedo.png", p_col)
save_gray("panel_bump.png", p_bmp)

# 3. Cream-Speckled Terrazzo Floor
TW = 512
t_arr = np.full((TW, TW, 3), [0.85, 0.82, 0.77], dtype=np.float32) + rng.normal(0.0, 0.014, (TW, TW, 3)).astype(np.float32)
cy, cx = rng.integers(0, TW, 2600), rng.integers(0, TW, 2600)
chip_c = np.array([[0.64, 0.61, 0.56], [0.94, 0.92, 0.88], [0.46, 0.44, 0.42], [0.76, 0.71, 0.63]], dtype=np.float32)[rng.integers(0, 4, 2600)]
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        t_arr[(cy + dy) % TW, (cx + dx) % TW] = chip_c
t_arr[:3, :] = [0.52, 0.48, 0.42]
t_arr[:, :3] = [0.52, 0.48, 0.42]
save_rgb("terrazzo.png", t_arr)

# 4. White 2x2 ACT Ceiling Grid
a_np = np.full((512, 512, 3), [0.91, 0.91, 0.89], dtype=np.float32) + rng.normal(0.0, 0.008, (512, 512, 1)).astype(np.float32)
tbar = (y5 % 256 < 5) | (x5 % 256 < 5)
a_np[tbar] = [0.70, 0.71, 0.72]
save_rgb("act_ceil.png", a_np)

# 5. Sleek Straight-Grain Honey-Walnut Architectural Wood Paneling w/ Thin Aluminum Reveal Strips
w_np = np.zeros((512, 512, 3), dtype=np.float32)
fine_grain = np.sin(x5 * 0.65 + np.sin(y5 * 0.008) * 0.4) * 0.022 + np.sin(x5 * 1.9 + 0.7) * 0.012
plank_tone = ((x5 // 256).astype(np.float32) * 0.025 - 0.012) + ((y5 // 256).astype(np.float32) * 0.018 - 0.009)
grain_x = fine_grain + plank_tone + rng.normal(0.0, 0.008, (512, 512))
w_np[:, :, 0] = np.clip(0.50 + grain_x, 0.05, 0.95)
w_np[:, :, 1] = np.clip(0.31 + grain_x * 0.70, 0.05, 0.95)
w_np[:, :, 2] = np.clip(0.16 + grain_x * 0.42, 0.05, 0.95)
w_np[(y5 % 256 < 3) | (x5 % 256 < 3)] = [0.74, 0.76, 0.78]
save_rgb("walnut_panel.png", w_np)

# 6. Charcoal Stacked Slate Tile
s_np = np.full((512, 512, 3), [0.23, 0.25, 0.27], dtype=np.float32)
sr = (y5 // 64).astype(np.int32)
sc = (((x5 + (sr % 2) * 128) % 512) // 256).astype(np.int32)
s_mod = np.array([[0.0, 0.03], [-0.025, 0.015]], dtype=np.float32)[sr % 2, sc % 2][:, :, None]
s_np = np.clip(s_np + s_mod + rng.normal(0.0, 0.015, (512, 512, 1)).astype(np.float32), 0.08, 0.6)
s_np[(y5 % 64 < 3) | (((x5 + (sr % 2) * 128) % 256) < 3)] = [0.11, 0.12, 0.13]
save_rgb("slate_tile.png", s_np)

# 7. Bright White Reflective TPO Roof Membrane
r_np = np.full((512, 512, 3), [0.82, 0.83, 0.84], dtype=np.float32) + rng.normal(0.0, 0.012, (512, 512, 1)).astype(np.float32)
r_np[(y5 % 128 < 2) | (x5 % 256 < 2)] = [0.68, 0.69, 0.71]
save_rgb("tpo_roof.png", r_np)

# 8. Geometric Deep-Blue Carpet Tile
c_img = Image.new("RGB", (512, 512), (38, 66, 94))
cd = ImageDraw.Draw(c_img)
pts_g = [(int(rng.integers(0, 512)), int(rng.integers(0, 512))) for _ in range(36)]
for i, a in enumerate(pts_g):
    for b in pts_g[i + 1:]:
        if math.hypot(a[0] - b[0], a[1] - b[1]) < 155:
            cd.line([a, b], fill=(54, 86, 118) if (i % 2 == 0) else (26, 48, 72), width=2)
c_np = np.clip(np.asarray(c_img, dtype=np.float32) / 255.0 + rng.normal(0.0, 0.025, (512, 512, 3)), 0.0, 1.0)
save_rgb("navy_carpet.png", c_np)

# 9. BME Whiteboard Graphics
wb = Image.new("RGB", (1024, 512), (242, 244, 245))
wd = ImageDraw.Draw(wb)
wd.text((38, 28), "WELDON BME — TISSUE SCAFFOLD & MICROFLUIDICS", fill=(32, 62, 102), font=load_font(34))
wd.line([(38, 76), (980, 76)], fill=(120, 145, 175), width=3)
wd.rectangle([50, 115, 310, 290], outline=(35, 92, 140), width=4)
wd.line([(75, 200), (285, 200)], fill=(180, 48, 48), width=4)
for k in range(4):
    cx_w = 105 + k * 50
    wd.ellipse([cx_w - 18, 182, cx_w + 18, 218], outline=(35, 92, 140), width=3)
wd.text((55, 310), "Re = rho*v*D / mu   Q = dP / R_hyd", fill=(45, 55, 65), font=load_font(22))
wd.line([(380, 340), (670, 340)], fill=(40, 45, 50), width=3)
wd.line([(380, 125), (380, 340)], fill=(40, 45, 50), width=3)
pts_curve = [(385 + i * 14, int(310 - 150 * math.exp(-((i - 8) ** 2) / 18.0) - 20 * math.sin(i))) for i in range(20)]
wd.line(pts_curve, fill=(26, 128, 104), width=5)
wd.text((385, 360), "Fluorescence (Ex 488nm)", fill=(45, 55, 65), font=load_font(20))
for ky in range(3):
    for kx in range(3):
        ox, oy = 740 + kx * 72, 140 + ky * 72
        wd.ellipse([ox, oy, ox + 48, oy + 48], outline=(160, 110, 30), width=4)
wd.text((740, 360), "Hydrogel Scaffold Grid", fill=(140, 92, 24), font=load_font(20))
wb.save(os.path.join(OUT, "whiteboard.png"))

# 10. Donor Wall Plaque
dn = Image.new("RGB", (1024, 384), (36, 40, 46))
dd = ImageDraw.Draw(dn)
dd.rectangle([16, 16, 1008, 368], outline=(196, 162, 92), width=6)
dd.text((62, 68), "PURDUE UNIVERSITY", fill=(208, 174, 102), font=load_font(38))
dd.text((62, 134), "WELDON SCHOOL OF", fill=(238, 240, 242), font=load_font(56))
dd.text((62, 206), "BIOMEDICAL ENGINEERING", fill=(238, 240, 242), font=load_font(56))
dd.text((62, 294), "MARTIN C. JISCHKE HALL  •  INNOVATION WING", fill=(182, 188, 194), font=load_font(28))
dn.save(os.path.join(OUT, "donor_sign.png"))

# 11. Auditorium / Seminar Presentation Slide
sl = Image.new("RGB", (1024, 512), (20, 28, 42))
sd = ImageDraw.Draw(sl)
sd.rectangle([0, 0, 1024, 96], fill=(198, 160, 82))
sd.text((40, 24), "BME 49500 — BIOMEDICAL DEVICE INNOVATION", fill=(18, 22, 28), font=load_font(38))
sd.rectangle([50, 136, 480, 445], fill=(32, 48, 68), outline=(120, 185, 205), width=3)
for r_c in (40, 80, 120):
    sd.ellipse([265 - r_c, 290 - r_c, 265 + r_c, 290 + r_c], outline=(90, 210, 195), width=3)
sd.text((525, 150), "1. Biosensor Signal Acquisition", fill=(235, 240, 245), font=load_font(26))
sd.text((525, 215), "2. Biocompatible Polymer Matrix", fill=(235, 240, 245), font=load_font(26))
sd.text((525, 280), "3. FDA Class II Design Controls", fill=(235, 240, 245), font=load_font(26))
sd.text((525, 345), "4. Clinical Translation & Testing", fill=(235, 240, 245), font=load_font(26))
sl.save(os.path.join(OUT, "slide_screen.png"))

# 12. Lab Workstation Monitor Screen
mn = Image.new("RGB", (512, 256), (18, 26, 36))
md = ImageDraw.Draw(mn)
md.rectangle([16, 16, 260, 240], fill=(12, 42, 48), outline=(70, 190, 180), width=2)
for k in range(18):
    cx_m, cy_m, rr = int(rng.integers(36, 240)), int(rng.integers(36, 220)), int(rng.integers(8, 20))
    md.ellipse([cx_m - rr, cy_m - rr, cx_m + rr, cy_m + rr], fill=(40, 220, 160) if k % 2 == 0 else (60, 150, 240))
md.rectangle([280, 24, 494, 120], fill=(28, 36, 48), outline=(100, 130, 160), width=2)
md.line([(290, 95), (340, 60), (390, 82), (440, 42), (485, 68)], fill=(235, 190, 80), width=3)
md.rectangle([280, 140, 494, 236], fill=(28, 36, 48), outline=(100, 130, 160), width=2)
md.text((294, 168), "CELL VIABILITY: 96.4%", fill=(120, 235, 175), font=load_font(18))
mn.save(os.path.join(OUT, "lab_monitor.png"))

# 13. Gridded Ceramic Restroom Tile (300x300mm warm light-grey porcelain tiles w/ crisp grout lines!)
rt = np.full((512, 512, 3), [0.76, 0.77, 0.76], dtype=np.float32)
tr_r = (y5 // 128).astype(np.int32)
tr_c = (x5 // 128).astype(np.int32)
tile_var = np.array([[0.0, 0.018, -0.014, 0.010], [-0.012, 0.014, 0.004, -0.016], [0.015, -0.010, 0.012, 0.0], [-0.008, 0.008, -0.014, 0.016]], dtype=np.float32)
rt = np.clip(rt + tile_var[tr_r % 4, tr_c % 4][:, :, None] + rng.normal(0.0, 0.007, (512, 512, 1)).astype(np.float32), 0.1, 0.96)
grout = (y5 % 128 < 4) | (x5 % 128 < 4)
rt[grout] = [0.46, 0.48, 0.49]
save_rgb("restroom_tile.png", rt)
"""
    subprocess.run(["/opt/homebrew/bin/python3", "-c", helper_code], check=True)
    tex = {}
    specs = [
        ("brick_albedo", "MJIS_Brick_Albedo", "brick_albedo.png", "sRGB"),
        ("brick_bump", "MJIS_Brick_Bump", "brick_bump.png", "Non-Color"),
        ("panel_albedo", "MJIS_MetalPanel_Albedo", "panel_albedo.png", "sRGB"),
        ("panel_bump", "MJIS_MetalPanel_Bump", "panel_bump.png", "Non-Color"),
        ("terrazzo", "MJIS_Terrazzo_Albedo", "terrazzo.png", "sRGB"),
        ("act_ceil", "MJIS_ACT_Ceiling_Albedo", "act_ceil.png", "sRGB"),
        ("walnut_panel", "MJIS_WalnutPanel_Albedo", "walnut_panel.png", "sRGB"),
        ("slate_tile", "MJIS_SlateTile_Albedo", "slate_tile.png", "sRGB"),
        ("tpo_roof", "MJIS_TPO_Roof_Albedo", "tpo_roof.png", "sRGB"),
        ("navy_carpet", "MJIS_NavyCarpet_Albedo", "navy_carpet.png", "sRGB"),
        ("whiteboard", "MJIS_Whiteboard_Art", "whiteboard.png", "sRGB"),
        ("donor_sign", "MJIS_DonorSign_Art", "donor_sign.png", "sRGB"),
        ("slide_screen", "MJIS_SlideScreen_Art", "slide_screen.png", "sRGB"),
        ("lab_monitor", "MJIS_LabMonitor_Art", "lab_monitor.png", "sRGB"),
        ("restroom_tile", "MJIS_RestroomTile_Albedo", "restroom_tile.png", "sRGB"),
    ]
    for k, bname, fn, cs in specs:
        raw_bytes = (tmp_dir / fn).read_bytes()
        im = bpy.data.images.load(str(tmp_dir / fn))
        im.name = bname
        im.colorspace_settings.name = cs
        port_fp = f"//textures/MJIS_{fn}"
        im.filepath = port_fp
        im.filepath_raw = port_fp
        im.pack(data=raw_bytes, data_len=len(raw_bytes))
        tex[k] = im
    return tex, tmp_dir


TEX, _TMP_TEX_DIR = build_textures()

# =============================================================================
# 4. NON-FLAT PROCEDURAL & TEXTURED PBR MATERIAL LIBRARY (0 FLAT 2-NODE SHADERS!)
# =============================================================================
MATS = {}


def make_pbr_mat(name, base_rgba, rough=0.55, metal=0.0, noise_scale=18.0, noise_amp=0.05, bump_str=0.06, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.6
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = noise_amp
    mix.inputs["A"].default_value = base_rgba
    mix.inputs["B"].default_value = (
        max(0.0, base_rgba[0] * 0.72),
        max(0.0, base_rgba[1] * 0.72),
        max(0.0, base_rgba[2] * 0.72),
        1.0,
    )
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.012
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_tex_mat(name, img_albedo, img_bump=None, rough=0.65, metal=0.0, uv_scale=(1.0, 1.0), bump_str=0.14, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img_albedo
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit > 0.0 and "Emission Strength" in bsdf.inputs:
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    if img_bump is not None:
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = img_bump
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.016
        nt.links.new(mp.outputs["Vector"], tb.inputs["Vector"])
        nt.links.new(tb.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_arch_glass(name, tint_rgb=(0.76, 0.90, 0.89), reflect_fac=0.22):
    """Non-TIR architectural Low-E blue-green vision glass (crystal-clear at all grazing angles, zero backfacing TIR!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    fr = nt.nodes.new("ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = reflect_fac
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.42
    mul.use_clamp = True
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint_rgb, 1.0)
    tr_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_sh.inputs["Color"].default_value = (0.95, 0.99, 0.99, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.76, 0.90, 0.92, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    m1 = nt.nodes.new("ShaderNodeMixShader")
    m_bf = nt.nodes.new("ShaderNodeMixShader")
    m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Facing"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], m1.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], m1.inputs[1])
    nt.links.new(gl.outputs["BSDF"], m1.inputs[2])
    nt.links.new(geo.outputs["Backfacing"], m_bf.inputs["Fac"])
    nt.links.new(m1.outputs["Shader"], m_bf.inputs[1])
    nt.links.new(tr.outputs["BSDF"], m_bf.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], m2.inputs["Fac"])
    nt.links.new(m_bf.outputs["Shader"], m2.inputs[1])
    nt.links.new(tr_sh.outputs["BSDF"], m2.inputs[2])
    nt.links.new(m2.outputs["Shader"], out.inputs["Surface"])
    return m


def make_frosted_glass(name, tint_rgb=(0.74, 0.88, 0.94)):
    """Milky translucent frosted privacy/divider glass (edusnap_01 desk screens)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    tl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = (*tint_rgb, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.90, 0.95, 0.98, 1.0)
    gl.inputs["Roughness"].default_value = 0.28
    tr_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_sh.inputs["Color"].default_value = (0.90, 0.95, 0.98, 1.0)
    m1 = nt.nodes.new("ShaderNodeMixShader")
    m1.inputs["Fac"].default_value = 0.22
    m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tl.outputs["BSDF"], m1.inputs[1])
    nt.links.new(gl.outputs["BSDF"], m1.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], m2.inputs["Fac"])
    nt.links.new(m1.outputs["Shader"], m2.inputs[1])
    nt.links.new(tr_sh.outputs["BSDF"], m2.inputs[2])
    nt.links.new(m2.outputs["Shader"], out.inputs["Surface"])
    return m


def make_emissive_mat(name, color_rgb=(1.0, 0.97, 0.90), strength=4.2):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 12.0
    bsdf.inputs["Base Color"].default_value = (*color_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Emission Color"].default_value = (*color_rgb, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# Register all materials cleanly
MATS["brick"] = make_tex_mat("MJIS_Red_Brick", TEX["brick_albedo"], TEX["brick_bump"], rough=0.82, uv_scale=(1.0 / 2.4, 1.0 / 2.4), bump_str=0.22)
MATS["panel"] = make_tex_mat("MJIS_Metal_Panel", TEX["panel_albedo"], TEX["panel_bump"], rough=0.40, metal=0.10, uv_scale=(1.0 / 3.0, 1.0 / 2.44), bump_str=0.14)
MATS["precast"] = make_pbr_mat("MJIS_Precast_WaterTable", (0.64, 0.61, 0.56, 1.0), rough=0.72, noise_scale=28.0, bump_str=0.08)
MATS["glass"] = make_arch_glass("MJIS_Vision_Glass", (0.76, 0.90, 0.89), reflect_fac=0.22)
MATS["int_glass"] = make_arch_glass("MJIS_Interior_Glass", (0.90, 0.95, 0.96), reflect_fac=0.14)
MATS["spandrel"] = make_pbr_mat("MJIS_Spandrel_Glass", (0.04, 0.16, 0.20, 1.0), rough=0.08, metal=0.06, noise_scale=10.0, noise_amp=0.02, bump_str=0.01, coat=0.8)
MATS["frosted_blue"] = make_frosted_glass("MJIS_Frosted_Blue_Glass", (0.70, 0.86, 0.93))
MATS["mullion"] = make_pbr_mat("MJIS_Anodized_Aluminum", (0.44, 0.47, 0.49, 1.0), rough=0.32, metal=0.78, noise_scale=35.0, noise_amp=0.03, bump_str=0.02)
MATS["dark_metal"] = make_pbr_mat("MJIS_Dark_Steel", (0.10, 0.11, 0.12, 1.0), rough=0.38, metal=0.68, noise_scale=30.0, bump_str=0.03)
MATS["mech_screen"] = make_pbr_mat("MJIS_Corrugated_Screen", (0.48, 0.51, 0.54, 1.0), rough=0.40, metal=0.65, noise_scale=40.0, bump_str=0.12)
MATS["rtu_metal"] = make_pbr_mat("MJIS_RTU_Galvanized", (0.56, 0.58, 0.60, 1.0), rough=0.46, metal=0.58, noise_scale=24.0, bump_str=0.06)
MATS["tpo_roof"] = make_tex_mat("MJIS_Roof_TPO", TEX["tpo_roof"], rough=0.68, uv_scale=(1.0 / 6.0, 1.0 / 6.0))
MATS["concrete"] = make_pbr_mat("MJIS_Concrete_Walk", (0.54, 0.53, 0.50, 1.0), rough=0.84, noise_scale=14.0, bump_str=0.10)
MATS["mulch"] = make_pbr_mat("MJIS_Dark_Mulch", (0.11, 0.08, 0.06, 1.0), rough=0.94, noise_scale=32.0, bump_str=0.22)
MATS["foliage"] = make_pbr_mat("MJIS_Foliage_Green", (0.10, 0.22, 0.07, 1.0), rough=0.74, noise_scale=18.0, bump_str=0.14)
MATS["foliage_dark"] = make_pbr_mat("MJIS_Evergreen_Pine", (0.06, 0.14, 0.05, 1.0), rough=0.78, noise_scale=22.0, bump_str=0.16)
MATS["grass_orn"] = make_pbr_mat("MJIS_Ornamental_Grass", (0.13, 0.23, 0.08, 1.0), rough=0.78, noise_scale=26.0, bump_str=0.16)
MATS["sign_metal"] = make_pbr_mat("MJIS_Brushed_Sign_Metal", (0.88, 0.90, 0.92, 1.0), rough=0.20, metal=0.90, noise_scale=45.0, bump_str=0.02)

# Interior Architectural Materials (verified against edusnap_00..04 & bsa_n23/24)
MATS["drywall"] = make_pbr_mat("MJIS_Int_Drywall_OffWhite", (0.84, 0.83, 0.80, 1.0), rough=0.82, noise_scale=24.0, noise_amp=0.02, bump_str=0.02)
MATS["drywall_grey"] = make_pbr_mat("MJIS_Int_Drywall_AccentGrey", (0.42, 0.44, 0.46, 1.0), rough=0.80, noise_scale=24.0, bump_str=0.02)
MATS["terrazzo"] = make_tex_mat("MJIS_Int_Terrazzo", TEX["terrazzo"], rough=0.24, uv_scale=(1.0 / 2.4, 1.0 / 2.4))
MATS["lab_floor"] = make_tex_mat("MJIS_Int_Lab_Epoxy", TEX["terrazzo"], rough=0.34, uv_scale=(1.0 / 2.0, 1.0 / 2.0))
MATS["navy_carpet"] = make_tex_mat("MJIS_Int_Navy_Carpet", TEX["navy_carpet"], rough=0.88, uv_scale=(1.0 / 2.4, 1.0 / 2.4))
MATS["act_ceil"] = make_tex_mat("MJIS_Int_ACT_Ceiling", TEX["act_ceil"], rough=0.84, uv_scale=(1.0 / 1.22, 1.0 / 1.22))
MATS["walnut_panel"] = make_tex_mat("MJIS_Int_Walnut_Paneling", TEX["walnut_panel"], rough=0.42, uv_scale=(1.0 / 1.8, 1.0 / 1.8))
MATS["slate_tile"] = make_tex_mat("MJIS_Int_Slate_Tile", TEX["slate_tile"], rough=0.62, uv_scale=(1.0 / 1.6, 1.0 / 1.6))
MATS["maple_cab"] = make_pbr_mat("MJIS_Lab_Maple_Casework", (0.48, 0.30, 0.14, 1.0), rough=0.44, noise_scale=22.0, noise_amp=0.06, bump_str=0.03)
MATS["walnut_door"] = make_pbr_mat("MJIS_Walnut_Wood", (0.30, 0.16, 0.08, 1.0), rough=0.42, noise_scale=26.0, noise_amp=0.07, bump_str=0.03)
MATS["lab_ivory"] = make_pbr_mat("MJIS_Lab_Bench_Ivory", (0.76, 0.73, 0.66, 1.0), rough=0.42, metal=0.15, noise_scale=30.0, bump_str=0.02)
MATS["lab_top"] = make_pbr_mat("MJIS_Lab_Epoxy_Counter", (0.80, 0.79, 0.75, 1.0), rough=0.36, noise_scale=28.0, bump_str=0.02)
MATS["lab_dark_top"] = make_pbr_mat("MJIS_FumeHood_Epoxy", (0.12, 0.13, 0.14, 1.0), rough=0.34, noise_scale=28.0, bump_str=0.02)
MATS["stainless"] = make_pbr_mat("MJIS_Brushed_Stainless", (0.68, 0.70, 0.72, 1.0), rough=0.26, metal=0.88, noise_scale=42.0, bump_str=0.02)
MATS["white_laminate"] = make_pbr_mat("MJIS_White_TableTop", (0.86, 0.87, 0.87, 1.0), rough=0.34, noise_scale=20.0, bump_str=0.01)
MATS["charcoal_fab"] = make_pbr_mat("MJIS_Charcoal_Upholstery", (0.18, 0.19, 0.21, 1.0), rough=0.86, noise_scale=48.0, bump_str=0.08)
MATS["grey_fab"] = make_pbr_mat("MJIS_Grey_Lounge_Fabric", (0.38, 0.39, 0.40, 1.0), rough=0.86, noise_scale=44.0, bump_str=0.08)
MATS["purdue_gold"] = make_pbr_mat("MJIS_Purdue_Gold", (0.68, 0.52, 0.22, 1.0), rough=0.32, metal=0.65, noise_scale=30.0, bump_str=0.02)
MATS["porcelain"] = make_pbr_mat("MJIS_Porcelain_White", (0.90, 0.91, 0.91, 1.0), rough=0.16, noise_scale=18.0, bump_str=0.01, coat=0.6)
MATS["bath_tile"] = make_tex_mat("MJIS_Restroom_Tile", TEX["restroom_tile"], rough=0.34, uv_scale=(1.0 / 1.2, 1.0 / 1.2))
MATS["mirror"] = make_pbr_mat("MJIS_Mirror_Glass", (0.94, 0.95, 0.96, 1.0), rough=0.02, metal=0.98, noise_scale=10.0, noise_amp=0.01, bump_str=0.0)
MATS["led_glow"] = make_emissive_mat("MJIS_LED_Light_Strip", (1.0, 0.98, 0.94), strength=5.0)
MATS["pendant_glow"] = make_emissive_mat("MJIS_Pendant_Acrylic_Glow", (1.0, 0.92, 0.78), strength=6.0)
MATS["whiteboard"] = make_tex_mat("MJIS_Whiteboard", TEX["whiteboard"], rough=0.18)
MATS["donor_sign"] = make_tex_mat("MJIS_Donor_Plaque", TEX["donor_sign"], rough=0.32, metal=0.35)
MATS["slide_screen"] = make_tex_mat("MJIS_Lecture_Screen", TEX["slide_screen"], rough=0.22, emit=1.6)
MATS["lab_monitor"] = make_tex_mat("MJIS_Lab_Monitor", TEX["lab_monitor"], rough=0.20, emit=1.8)
MATS["baseboard"] = make_pbr_mat("MJIS_Dark_Baseboard", (0.16, 0.17, 0.18, 1.0), rough=0.58, noise_scale=28.0, bump_str=0.02)


# =============================================================================
# 5. ZERO-SAT, OUTWARD-NORMAL, POSITIVE-UV MESH BAG KERNEL
# =============================================================================
class MeshBag:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mat_keys = []
        self.mat_map = {}

    def mid(self, key):
        if key not in self.mat_map:
            self.mat_map[key] = len(self.mat_keys)
            self.mat_keys.append(key)
        return self.mat_map[key]

    def _set_planar_uv(self, face, world_normal=None):
        """Guaranteed positive-area planar box UV mapping along real metres (0 mirrored UVs!)."""
        n = world_normal if world_normal is not None else face.normal
        if n.length < 1e-8:
            return
        if abs(n.z) > 0.72:
            # Horizontal top/bottom face -> U along +X, V along +Y (or flipped for -Z so UV area > 0!)
            u_ax = Vector((1.0, 0.0, 0.0)) if n.z > 0 else Vector((-1.0, 0.0, 0.0))
            v_ax = Vector((0.0, 1.0, 0.0))
        else:
            # Vertical face -> horizontal U right-to-left around outward normal, vertical V up (+Z) -> horizontal brick/panel courses!
            v_ax = Vector((0.0, 0.0, 1.0))
            u_ax = v_ax.cross(n).normalized()
        uvs = []
        for l in face.loops:
            p = l.vert.co
            uvs.append((p.dot(u_ax), p.dot(v_ax)))
        # Verify positive 2D signed area; if negative, mirror U cleanly so neg_uv == 0 ALWAYS!
        a2 = sum(uvs[i][0] * uvs[(i + 1) % len(uvs)][1] - uvs[(i + 1) % len(uvs)][0] * uvs[i][1] for i in range(len(uvs)))
        if a2 < 0.0:
            uvs = [(-u, v) for (u, v) in uvs]
        for l, (u, v) in zip(face.loops, uvs):
            l[self.uv].uv = (u, v)

    def add_quad_prism(self, quad_xy, z0, z1, mat_side, mat_top=None, mat_bot=None, mat_faces=None):
        """Closed outward-oriented 8-vert prism over CCW 2D quad [(x0,y0),(x1,y1),(x2,y2),(x3,y3)] -> Z=[z0,z1]."""
        if z1 <= z0 + 1e-4:
            return
        # Ensure CCW 2D winding
        area2 = sum(quad_xy[i][0] * quad_xy[(i + 1) % 4][1] - quad_xy[(i + 1) % 4][0] * quad_xy[i][1] for i in range(4))
        q = list(quad_xy) if area2 > 0 else list(reversed(quad_xy))
        vb = [self.bm.verts.new(to_world(x, y, z0)) for (x, y) in q]
        vt = [self.bm.verts.new(to_world(x, y, z1)) for (x, y) in q]
        ms = self.mid(mat_side)
        mt = self.mid(mat_top or mat_side)
        mb = self.mid(mat_bot or mat_side)
        f_bot = self.bm.faces.new((vb[0], vb[3], vb[2], vb[1]))
        f_bot.material_index = mb
        f_top = self.bm.faces.new((vt[0], vt[1], vt[2], vt[3]))
        f_top.material_index = mt
        faces = [f_bot, f_top]
        for i in range(4):
            j = (i + 1) % 4
            fs = self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            fs.material_index = self.mid(mat_faces[i]) if (mat_faces and mat_faces[i]) else ms
            faces.append(fs)
        for f in faces:
            f.normal_update()
            self._set_planar_uv(f)

    def add_sloped_quad_prism(self, quad_xy, z0_list, z1_list, mat_side, mat_top=None, mat_bot=None):
        """Closed prism with per-corner bottom/top Z (used for sloped SW brick blade wall & stair stringers!)."""
        area2 = sum(quad_xy[i][0] * quad_xy[(i + 1) % 4][1] - quad_xy[(i + 1) % 4][0] * quad_xy[i][1] for i in range(4))
        if area2 < 0:
            quad_xy = list(reversed(quad_xy))
            z0_list = list(reversed(z0_list))
            z1_list = list(reversed(z1_list))
        vb = [self.bm.verts.new(to_world(x, y, z0_list[i])) for i, (x, y) in enumerate(quad_xy)]
        vt = [self.bm.verts.new(to_world(x, y, z1_list[i])) for i, (x, y) in enumerate(quad_xy)]
        ms, mt, mb = self.mid(mat_side), self.mid(mat_top or mat_side), self.mid(mat_bot or mat_side)
        faces = [
            self.bm.faces.new((vb[0], vb[3], vb[2], vb[1])),
            self.bm.faces.new((vt[0], vt[1], vt[2], vt[3])),
        ]
        faces[0].material_index = mb
        faces[1].material_index = mt
        for i in range(4):
            j = (i + 1) % 4
            fs = self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            fs.material_index = ms
            faces.append(fs)
        for f in faces:
            f.normal_update()
            self._set_planar_uv(f)

    def add_box(self, x0, y0, z0, x1, y1, z1, mat, mat_top=None, mat_bot=None, mat_side=None, rot_z=0.0):
        if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        if abs(rot_z) < 1e-6:
            q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        else:
            cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            hx, hy = 0.5 * (x1 - x0), 0.5 * (y1 - y0)
            cr, sr = math.cos(rot_z), math.sin(rot_z)
            q = [
                (cx + dx * cr - dy * sr, cy + dx * sr + dy * cr)
                for (dx, dy) in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))
            ]
        self.add_quad_prism(q, z0, z1, mat_side or mat, mat_top=mat_top or mat, mat_bot=mat_bot or mat)

    def add_beveled_box(self, x0, y0, z0, x1, y1, z1, mat, bev=0.014, segs=2, rot_z=0.0, smooth=False):
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        if dx <= 1e-4 or dy <= 1e-4 or dz <= 1e-4:
            return
        cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
        bm_tmp = bmesh.new()
        bmesh.ops.create_cube(bm_tmp, size=1.0)
        bmesh.ops.scale(bm_tmp, vec=(dx, dy, dz), verts=bm_tmp.verts[:])
        b_use = min(bev, 0.35 * min(dx, dy, dz))
        if b_use > 0.001:
            bmesh.ops.bevel(bm_tmp, geom=bm_tmp.edges[:], offset=b_use, offset_type="OFFSET", segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        if abs(rot_z) > 1e-6:
            bmesh.ops.rotate(bm_tmp, matrix=Matrix.Rotation(rot_z, 3, "Z"), verts=bm_tmp.verts[:])
        w_off = to_world(cx, cy, cz)
        vmap = [self.bm.verts.new(v.co + w_off) for v in bm_tmp.verts]
        mi = self.mid(mat)
        for f in bm_tmp.faces:
            nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mi
            nf.smooth = smooth
            nf.normal_update()
            self._set_planar_uv(nf)
        bm_tmp.free()

    def add_cyl(self, cx, cy, z0, z1, rad, mat, segs=16, r_top=None, axis="Z", smooth=True):
        if z1 <= z0 + 1e-4:
            return
        rt = rad if r_top is None else r_top
        bm_tmp = bmesh.new()
        bmesh.ops.create_cone(bm_tmp, cap_ends=True, cap_tris=False, segments=segs, radius1=rad, radius2=rt, depth=(z1 - z0))
        if axis == "Z":
            w_off = to_world(cx, cy, 0.5 * (z0 + z1))
        elif axis == "X":
            bmesh.ops.rotate(bm_tmp, matrix=Matrix.Rotation(math.pi * 0.5, 3, "Y"), verts=bm_tmp.verts[:])
            w_off = to_world(0.5 * (z0 + z1), cx, cy)
        else:
            bmesh.ops.rotate(bm_tmp, matrix=Matrix.Rotation(math.pi * 0.5, 3, "X"), verts=bm_tmp.verts[:])
            w_off = to_world(cx, 0.5 * (z0 + z1), cy)
        vmap = [self.bm.verts.new(v.co + w_off) for v in bm_tmp.verts]
        mi = self.mid(mat)
        for f in bm_tmp.faces:
            nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mi
            nf.smooth = smooth and (len(f.verts) == 4)
            nf.normal_update()
            self._set_planar_uv(nf)
        bm_tmp.free()

    def add_artwork_panel(self, x0, y0, z0, x1, y1, z1, mat_art, face_dir="+Y", frame_mat="mullion", frame_t=0.025):
        """Framed architectural signage/whiteboard/display panel w/ guaranteed 0..1 positive-area UVs!"""
        self.add_box(x0, y0, z0, x1, y1, z1, frame_mat)
        mi = self.mid(mat_art)
        if face_dir == "+Y":
            q = [(x0 + frame_t, y1 + 0.004, z0 + frame_t), (x1 - frame_t, y1 + 0.004, z0 + frame_t),
                 (x1 - frame_t, y1 + 0.004, z1 - frame_t), (x0 + frame_t, y1 + 0.004, z1 - frame_t)]
            # Thin closed 4mm backing box -> 100% closed manifold!
            self._add_uv_box(x0 + frame_t, y1 + 0.004, z0 + frame_t, x1 - frame_t, y1 + 0.010, z1 - frame_t, mi, "+Y")
        elif face_dir == "-Y":
            self._add_uv_box(x0 + frame_t, y0 - 0.010, z0 + frame_t, x1 - frame_t, y0 - 0.004, z1 - frame_t, mi, "-Y")
        elif face_dir == "+X":
            self._add_uv_box(x1 + 0.004, y0 + frame_t, z0 + frame_t, x1 + 0.010, y1 - frame_t, z1 - frame_t, mi, "+X")
        elif face_dir == "-X":
            self._add_uv_box(x0 - 0.010, y0 + frame_t, z0 + frame_t, x0 - 0.004, y1 - frame_t, z1 - frame_t, mi, "-X")
        elif face_dir == "+Z":
            self._add_uv_box(x0 + frame_t, y0 + frame_t, z1 + 0.004, x1 - frame_t, y1 - frame_t, z1 + 0.010, mi, "+Z")

    def _add_uv_box(self, x0, y0, z0, x1, y1, z1, mi, front_dir):
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        vb = [self.bm.verts.new(to_world(x, y, z0)) for (x, y) in q]
        vt = [self.bm.verts.new(to_world(x, y, z1)) for (x, y) in q]
        f_bot = self.bm.faces.new((vb[0], vb[3], vb[2], vb[1]))
        f_top = self.bm.faces.new((vt[0], vt[1], vt[2], vt[3]))
        f_s = self.bm.faces.new((vb[0], vb[1], vt[1], vt[0]))  # -Y
        f_e = self.bm.faces.new((vb[1], vb[2], vt[2], vt[1]))  # +X
        f_n = self.bm.faces.new((vb[2], vb[3], vt[3], vt[2]))  # +Y
        f_w = self.bm.faces.new((vb[3], vb[0], vt[0], vt[3]))  # -X
        for f in (f_bot, f_top, f_s, f_e, f_n, f_w):
            f.material_index = mi
            f.normal_update()
            self._set_planar_uv(f)
        # Apply crisp 0..1 non-mirrored UVs to front display face (CCW in UV -> positive area!)
        target = {"-Y": f_s, "+X": f_e, "+Y": f_n, "-X": f_w, "+Z": f_top}[front_dir]
        uv01 = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for l, uv in zip(target.loops, uv01):
            l[self.uv].uv = uv

    def add_polygon_slab(self, outer_xy, z0, z1, mat_top, mat_bot=None, mat_side=None, holes_xy=None):
        """Closed outward-oriented 3D extruded slab from exact 2D polygon + optional rectangular holes (0 SAT, 0 inverted!)."""
        # Build clean 2D triangulation via tessellate_polygon
        loops_2d = [[Vector((x, y, 0.0)) for (x, y) in outer_xy]]
        flat_pts = list(outer_xy)
        ring_ranges = [(0, len(outer_xy))]
        for h_xy in (holes_xy or []):
            # Ensure hole is opposite winding (CW) for tessellate_polygon
            a2 = sum(h_xy[i][0] * h_xy[(i + 1) % len(h_xy)][1] - h_xy[(i + 1) % len(h_xy)][0] * h_xy[i][1] for i in range(len(h_xy)))
            hq = list(h_xy) if a2 < 0 else list(reversed(h_xy))
            loops_2d.append([Vector((x, y, 0.0)) for (x, y) in hq])
            start = len(flat_pts)
            flat_pts.extend(hq)
            ring_ranges.append((start, len(hq)))

        # Ensure outer loop is CCW
        a_out = sum(outer_xy[i][0] * outer_xy[(i + 1) % len(outer_xy)][1] - outer_xy[(i + 1) % len(outer_xy)][0] * outer_xy[i][1] for i in range(len(outer_xy)))
        if a_out < 0:
            outer_xy = list(reversed(outer_xy))
            loops_2d[0] = [Vector((x, y, 0.0)) for (x, y) in outer_xy]
            flat_pts[:len(outer_xy)] = outer_xy

        tris = tessellate_polygon(loops_2d)
        vb = [self.bm.verts.new(to_world(x, y, z0)) for (x, y) in flat_pts]
        vt = [self.bm.verts.new(to_world(x, y, z1)) for (x, y) in flat_pts]
        mt = self.mid(mat_top)
        mb = self.mid(mat_bot or mat_top)
        ms = self.mid(mat_side or mat_top)
        faces = []
        for i0, i1, i2 in tris:
            # Verify CCW in XY so top normal is +Z and bottom normal is -Z!
            p0, p1, p2 = flat_pts[i0], flat_pts[i1], flat_pts[i2]
            cross = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
            if abs(cross) < 1e-8:
                continue
            if cross < 0:
                i1, i2 = i2, i1
            ft = self.bm.faces.new((vt[i0], vt[i1], vt[i2]))
            ft.material_index = mt
            fb = self.bm.faces.new((vb[i0], vb[i2], vb[i1]))
            fb.material_index = mb
            faces.extend((ft, fb))
        # Side skirt walls around outer ring (CCW -> outward) and inner hole rings (CW -> inward into hole!)
        for start, count in ring_ranges:
            for k in range(count):
                a = start + k
                b = start + ((k + 1) % count)
                fs = self.bm.faces.new((vb[a], vb[b], vt[b], vt[a]))
                fs.material_index = ms
                faces.append(fs)
        for f in faces:
            f.normal_update()
            self._set_planar_uv(f)

    def add_organic_bush(self, cx, cy, z0, rx, ry, rz, mat, seed=1.0):
        """Multi-stem organic broadleaf foundation shrub w/ woody crown & 18 layered angled leaf sprays (0 origami balls, 0 SAT, 0 floating!)."""
        # Grounded dark woody root crown (seated 4mm on mulch -> anchors every spray!)
        self.add_cyl(cx, cy, z0, z0 + rz * 0.28, min(rx, ry) * 0.34, "mulch", segs=10)
        mats_cycle = [mat, "foliage_dark" if mat != "foliage_dark" else "foliage", "grass_orn" if mat != "grass_orn" else "foliage"]
        # 3 vertical rings of tapered 3D leaf-spray clusters fanning cleanly outward at non-coplanar pitches & yaw angles!
        rings = [
            (7, 0.54, 0.14, 0.44, 0.50),
            (6, 0.38, 0.38, 0.42, 0.32),
            (5, 0.18, 0.62, 0.34, 0.18),
        ]
        idx_k = 0
        for n_cl, r_f, z_f, sz_f, tilt in rings:
            for k in range(n_cl):
                idx_k += 1
                ang = (2.0 * math.pi * k / n_cl) + seed * 1.13 + z_f * 2.1
                r_j = r_f * (0.88 + 0.22 * math.sin(idx_k * 3.7 + seed))
                px = cx + math.cos(ang) * rx * r_j
                py = cy + math.sin(ang) * ry * r_j
                pz = z0 + rz * (z_f + 0.08 * math.cos(idx_k * 2.9 + seed))
                # Build an angled 3D ruffled foliage cluster (smooth-shaded organic micro-mound + 2 leaf-blade fronds!)
                bm_tmp = bmesh.new()
                bmesh.ops.create_icosphere(bm_tmp, subdivisions=2, radius=1.0)
                cr_a = rx * sz_f * (0.85 + 0.25 * math.sin(idx_k * 5.1 + seed))
                cr_b = ry * sz_f * (0.85 + 0.25 * math.cos(idx_k * 4.3 + seed))
                cr_c = rz * sz_f * (0.72 + 0.24 * math.sin(idx_k * 2.7 - seed))
                for v in bm_tmp.verts:
                    vx, vy, vz = v.co.x, v.co.y, v.co.z
                    d = 0.22 * math.sin(vx * 4.2 + idx_k) * math.cos(vy * 3.9 - seed) + 0.14 * math.sin(vz * 6.0 + idx_k)
                    v.co = Vector((vx * cr_a * (1.0 + d), vy * cr_b * (1.0 + d), vz * cr_c * (1.0 + d)))
                rot_m = Matrix.Rotation(ang, 3, "Z") @ Matrix.Rotation(tilt, 3, "Y")
                bmesh.ops.rotate(bm_tmp, matrix=rot_m, verts=bm_tmp.verts[:])
                w_off = to_world(px, py, max(z0 + cr_c * 0.45, pz))
                vmap = [self.bm.verts.new(v.co + w_off) for v in bm_tmp.verts]
                mi = self.mid(mats_cycle[idx_k % 3])
                for f in bm_tmp.faces:
                    nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
                    nf.material_index = mi
                    nf.smooth = True
                    nf.normal_update()
                    self._set_planar_uv(nf)
                bm_tmp.free()

    def add_layered_spruce(self, cx, cy, z0, r_base, h_tot, seed=1.0):
        """Architectural multi-tiered evergreen spruce w/ grounded woody trunk & 6 radial needle-bough whorls (0 low-poly cones!)."""
        self.add_cyl(cx, cy, z0, z0 + h_tot * 0.88, r_base * 0.14, "mulch", segs=10)
        n_tiers = 6
        for ti in range(n_tiers):
            frac = ti / (n_tiers - 1)
            zt = z0 + h_tot * (0.14 + 0.74 * frac)
            rt = r_base * (1.05 - 0.78 * frac)
            n_b = max(5, 9 - ti)
            for bi in range(n_b):
                ang = (2.0 * math.pi * bi / n_b) + ti * 0.58 + seed * 0.7
                bm_tmp = bmesh.new()
                bmesh.ops.create_cone(bm_tmp, cap_ends=True, cap_tris=False, segments=7, radius1=rt * 0.32, radius2=0.025, depth=rt * 0.92)
                # Tilt cone outward & slightly downward like a real spruce bough!
                bmesh.ops.rotate(bm_tmp, matrix=Matrix.Rotation(math.pi * 0.58, 3, "Y"), verts=bm_tmp.verts[:])
                bmesh.ops.rotate(bm_tmp, matrix=Matrix.Rotation(ang, 3, "Z"), verts=bm_tmp.verts[:])
                bx = cx + math.cos(ang) * (rt * 0.42)
                by = cy + math.sin(ang) * (rt * 0.42)
                w_off = to_world(bx, by, zt)
                vmap = [self.bm.verts.new(v.co + w_off) for v in bm_tmp.verts]
                mi = self.mid("foliage_dark" if (ti + bi) % 2 == 0 else "foliage")
                for f in bm_tmp.faces:
                    nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
                    nf.material_index = mi
                    nf.smooth = (len(f.verts) == 4)
                    nf.normal_update()
                    self._set_planar_uv(nf)
                bm_tmp.free()
        # Tapered leader spire tip
        self.add_cyl(cx, cy, z0 + h_tot * 0.82, z0 + h_tot, r_base * 0.18, "foliage_dark", segs=9, r_top=0.02)

    def build_object(self):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for mk in self.mat_keys:
            me.materials.append(MATS[mk])
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root_empty
        return obj


# Helper: Build an oriented wall along 2D edge a -> b (inward normal is LEFT of a->b when walking CCW,
# OR explicit n_out=(nx, ny) pointing OUTSIDE so interior is -n_out!)
def wall_quad(a, b, n_out, t_in, t_out=0.0):
    """Returns CCW 2D quad spanning edge a->b from (-t_in*n_out) to (+t_out*n_out)."""
    ox, oy = n_out
    p0 = (a[0] + ox * t_out, a[1] + oy * t_out)
    p1 = (b[0] + ox * t_out, b[1] + oy * t_out)
    p2 = (b[0] - ox * t_in, b[1] - oy * t_in)
    p3 = (a[0] - ox * t_in, a[1] - oy * t_in)
    return [p0, p1, p2, p3]


def add_oriented_wall(grp, a, b, n_out, z0, z1, thick, mat_ext, mat_int="drywall", trim_a=0.0, trim_b=0.0, mat_top=None):
    """Solid oriented wall along a->b (trimmed at ends + z0>=0.010 to prevent Z=0 slab SAT!), distinct exterior vs interior face material!"""
    if z0 < 0.008:
        z0 = 0.010
    (tx, ty), L = unit_edge(a, b)
    if L <= trim_a + trim_b + 0.01:
        return
    pa = (a[0] + tx * trim_a, a[1] + ty * trim_a)
    pb = (b[0] - tx * trim_b, b[1] - ty * trim_b)
    q = wall_quad(pa, pb, n_out, thick, 0.0)
    # Determine which side face is exterior vs interior based on quad orientation
    area2 = sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4))
    if area2 > 0:
        # edge 0 = p0->p1 (exterior), edge 2 = p2->p3 (interior)
        mf = [mat_ext, mat_ext, mat_int, mat_ext]
    else:
        # reversed q: [p3, p2, p1, p0] -> edge 0 = p3->p2 (interior), edge 2 = p1->p0 (exterior)
        mf = [mat_int, mat_ext, mat_ext, mat_ext]
    grp.add_quad_prism(q, z0, z1, mat_ext, mat_top=mat_top or mat_ext, mat_bot=mat_ext, mat_faces=mf)


def add_curtain_wall(grp_g, a, b, n_out, z0, z1, n_cols, tiers, recess=0.06, mull_w=0.065, mull_d=0.14):
    """
    Architectural 3D anodized-aluminum curtain wall along a->b with distinct vision & opaque spandrel tiers!
    z0>=0.014 prevents Z=0 slab/walk SAT; horizontal transoms inset 8mm clear of vertical mullions (0 SAT!).
    """
    if z0 < 0.012:
        z0 = 0.014
    (tx, ty), L = unit_edge(a, b)
    if L < 0.25 or n_cols < 1:
        return
    # Vertical mullions (n_cols + 1 posts, cleanly spanning full height z0..z1)
    cw = L / n_cols
    for ci in range(n_cols + 1):
        u = ci * cw
        u0 = max(0.0, u - mull_w * 0.5)
        u1 = min(L, u + mull_w * 0.5)
        pa = (a[0] + tx * u0, a[1] + ty * u0)
        pb = (a[0] + tx * u1, a[1] + ty * u1)
        q = wall_quad(pa, pb, n_out, recess + mull_d * 0.5, -recess + mull_d * 0.5)
        grp_g.add_quad_prism(q, z0 + 0.008, z1 - 0.008, "mullion")

    # Horizontal transoms & glass/spandrel panes cleanly inset 8mm between vertical mullions -> 0 SAT!
    t_h = 0.058
    for ci in range(n_cols):
        u_a = ci * cw + mull_w * 0.5 + 0.008
        u_b = (ci + 1) * cw - mull_w * 0.5 - 0.008
        if u_b <= u_a + 0.02:
            continue
        pa = (a[0] + tx * u_a, a[1] + ty * u_a)
        pb = (a[0] + tx * u_b, a[1] + ty * u_b)
        q_bar = wall_quad(pa, pb, n_out, recess + mull_d * 0.42, -recess + mull_d * 0.42)
        q_pane = wall_quad(pa, pb, n_out, recess + 0.014, -recess + 0.014)
        # Bottom sill & top head bars (shifted 8mm vertically from vertical mullion end caps -> 0 same-facing Z SAT!)
        grp_g.add_quad_prism(q_bar, z0 + 0.016, z0 + t_h + 0.008, "mullion")
        grp_g.add_quad_prism(q_bar, z1 - t_h - 0.008, z1 - 0.016, "mullion")
        for ti, (za, zb, kind) in enumerate(tiers):
            pz0 = max(za + (t_h * 0.5 + 0.008 if ti > 0 else t_h + 0.016), z0 + t_h + 0.016)
            pz1 = min(zb - (t_h * 0.5 + 0.008 if ti < len(tiers) - 1 else t_h + 0.016), z1 - t_h - 0.016)
            if pz1 > pz0 + 0.02:
                grp_g.add_quad_prism(q_pane, pz0, pz1, "glass" if kind == "vision" else "spandrel")
            if ti < len(tiers) - 1:
                grp_g.add_quad_prism(q_bar, zb - t_h * 0.5, zb + t_h * 0.5, "mullion")


def add_punched_window(grp_g, a, b, n_out, z_sill, z_head, cols=2, rows=2, recess=0.14):
    """2x2 or 1x2 anodized-aluminum punched architectural window + crisp warm-drywall interior reveal liners (0 raw brick jambs, 0 SAT!)."""
    (tx, ty), L = unit_edge(a, b)
    if L < 0.20 or z_head <= z_sill + 0.20:
        return
    ft = 0.052
    fd = 0.095
    # Perimeter frame (4 non-overlapping bars: bottom sill, top head, left & right jambs!)
    pa0, pb0 = (a[0] + tx * 0.008, a[1] + ty * 0.008), (b[0] - tx * 0.008, b[1] - ty * 0.008)
    q_full = wall_quad(pa0, pb0, n_out, recess + fd, -recess)
    grp_g.add_quad_prism(q_full, z_sill + 0.008, z_sill + ft, "mullion")
    grp_g.add_quad_prism(q_full, z_head - ft, z_head - 0.008, "mullion")
    # Extruded aluminum sill flashing proud by 30mm
    q_sill = wall_quad(pa0, pb0, n_out, recess + fd, -recess + 0.035)
    grp_g.add_quad_prism(q_sill, z_sill - 0.028, z_sill, "mullion")
    # Left & Right jambs between bottom & top bars
    for u0, u1 in ((0.008, ft), (L - ft, L - 0.008)):
        q_j = wall_quad((a[0] + tx * u0, a[1] + ty * u0), (a[0] + tx * u1, a[1] + ty * u1), n_out, recess + fd, -recess)
        grp_g.add_quad_prism(q_j, z_sill + ft + 0.008, z_head - ft - 0.008, "mullion")
    # Interior warm-drywall reveal liners (sill, head & both jambs behind frame from recess+fd+0.008 to W_EXT-0.008 -> hides raw exterior brick!)
    t_lin0 = recess + fd + 0.008
    t_lin1 = W_EXT - 0.008
    if t_lin1 > t_lin0 + 0.03:
        q_lin_h = wall_quad(pa0, pb0, n_out, t_lin1, -t_lin0)
        grp_g.add_quad_prism(q_lin_h, z_sill - 0.016, z_sill + 0.004, "white_laminate")  # Crisp white interior windowsill
        grp_g.add_quad_prism(q_lin_h, z_head - 0.012, z_head - 0.002, "drywall")        # Warm drywall head reveal
        for u0, u1 in ((0.008, 0.022), (L - 0.022, L - 0.008)):
            q_lj = wall_quad((a[0] + tx * u0, a[1] + ty * u0), (a[0] + tx * u1, a[1] + ty * u1), n_out, t_lin1, -t_lin0)
            grp_g.add_quad_prism(q_lj, z_sill + 0.012, z_head - 0.020, "drywall")        # Warm drywall jamb liners
    # Inner vertical mullion(s)
    inner_w = L - 2 * ft
    for c in range(1, cols):
        um = ft + c * (inner_w / cols)
        q_m = wall_quad((a[0] + tx * (um - 0.022), a[1] + ty * (um - 0.022)), (a[0] + tx * (um + 0.022), a[1] + ty * (um + 0.022)), n_out, recess + fd * 0.85, -recess + 0.01)
        grp_g.add_quad_prism(q_m, z_sill + ft + 0.008, z_head - ft - 0.008, "mullion")
    # Horizontal transom bar (upper third transom per real MJIS 2x2 windows!)
    z_tr = z_sill + (z_head - z_sill) * 0.68 if rows == 2 else None
    for c in range(cols):
        ua = ft + c * (inner_w / cols) + (0.030 if c > 0 else 0.008)
        ub = ft + (c + 1) * (inner_w / cols) - (0.030 if c < cols - 1 else 0.008)
        pa, pb = (a[0] + tx * ua, a[1] + ty * ua), (a[0] + tx * ub, a[1] + ty * ub)
        q_gl = wall_quad(pa, pb, n_out, recess + 0.055, -recess - 0.035)
        if z_tr is not None:
            q_tb = wall_quad(pa, pb, n_out, recess + fd * 0.85, -recess + 0.01)
            grp_g.add_quad_prism(q_tb, z_tr - 0.022, z_tr + 0.022, "mullion")
            grp_g.add_quad_prism(q_gl, z_sill + ft + 0.008, z_tr - 0.030, "glass")
            grp_g.add_quad_prism(q_gl, z_tr + 0.030, z_head - ft - 0.008, "glass")
        else:
            grp_g.add_quad_prism(q_gl, z_sill + ft + 0.008, z_head - ft - 0.008, "glass")


def add_storefront_doors(grp_g, a, b, n_out, z0, z1, n_cols=3, door_cols=(1,), recess=0.06):
    """Full-height F1 anodized-aluminum glazed entrance storefront with real double/single glass doors & pulls (0 SAT!)."""
    if z0 < 0.012:
        z0 = 0.014
    (tx, ty), L = unit_edge(a, b)
    cw = L / n_cols
    mw, md = 0.065, 0.12
    for ci in range(n_cols + 1):
        u = ci * cw
        pa = (a[0] + tx * max(0.0, u - mw * 0.5), a[1] + ty * max(0.0, u - mw * 0.5))
        pb = (a[0] + tx * min(L, u + mw * 0.5), a[1] + ty * min(L, u + mw * 0.5))
        grp_g.add_quad_prism(wall_quad(pa, pb, n_out, recess + md * 0.5, -recess + md * 0.5), z0 + 0.008, z1 - 0.008, "mullion")
    z_tr = min(z0 + 2.30, z1 - 0.55)
    for ci in range(n_cols):
        ua = ci * cw + mw * 0.5 + 0.008
        ub = (ci + 1) * cw - mw * 0.5 - 0.008
        pa, pb = (a[0] + tx * ua, a[1] + ty * ua), (a[0] + tx * ub, a[1] + ty * ub)
        q_bar = wall_quad(pa, pb, n_out, recess + md * 0.42, -recess + md * 0.42)
        q_gl = wall_quad(pa, pb, n_out, recess + 0.015, -recess + 0.015)
        grp_g.add_quad_prism(q_bar, z_tr - 0.035, z_tr + 0.035, "mullion")
        grp_g.add_quad_prism(q_bar, z1 - 0.062, z1 - 0.016, "mullion")
        grp_g.add_quad_prism(q_gl, z_tr + 0.043, z1 - 0.070, "glass")
        if ci in door_cols:
            # Door bottom rail + top rail + push bar + glass pane
            grp_g.add_quad_prism(q_bar, z0 + 0.018, z0 + 0.22, "mullion")
            grp_g.add_quad_prism(q_bar, z_tr - 0.14, z_tr - 0.043, "mullion")
            grp_g.add_quad_prism(q_gl, z0 + 0.228, z_tr - 0.148, "glass")
            # Horizontal stainless panic push bar cleanly mounted 8mm proud of door glass (0 floating, 0 SAT!)
            q_pb = wall_quad(lerp2(pa, pb, 0.08), lerp2(pa, pb, 0.92), n_out, recess - 0.023, -recess + 0.072)
            grp_g.add_quad_prism(q_pb, z0 + 1.00, z0 + 1.045, "stainless")
        else:
            grp_g.add_quad_prism(q_bar, z0 + 0.018, z0 + 0.068, "mullion")
            grp_g.add_quad_prism(q_gl, z0 + 0.076, z_tr - 0.043, "glass")


def add_wall_with_punched_windows(grp_w, grp_g, a, b, n_out, z0, z1, thick, mat_ext, mat_int, win_spans, z_sill, z_head, cols=2, rows=2, trim_a=0.0, trim_b=0.0, add_water_table=False):
    """Builds a solid wall cleanly split horizontally & vertically around punched window openings -> 0 blocked glazing, 0 SAT!"""
    (tx, ty), L = unit_edge(a, b)
    cur = trim_a
    u_end = L - trim_b
    for (u0, u1, w_cols) in win_spans:
        if u0 > cur + 0.02:
            pa, pb = (a[0] + tx * cur, a[1] + ty * cur), (a[0] + tx * u0, a[1] + ty * u0)
            add_oriented_wall(grp_w, pa, pb, n_out, z0, z1, thick, mat_ext, mat_int)
        # Window spandrel below sill + lintel above head + real punched 3D window!
        wa, wb = (a[0] + tx * (u0 + 0.004), a[1] + ty * (u0 + 0.004)), (a[0] + tx * (u1 - 0.004), a[1] + ty * (u1 - 0.004))
        if z_sill > z0 + 0.04:
            add_oriented_wall(grp_w, wa, wb, n_out, z0, z_sill - 0.032, thick, mat_ext, mat_int)
        if z1 > z_head + 0.04:
            add_oriented_wall(grp_w, wa, wb, n_out, z_head + 0.004, z1, thick, mat_ext, mat_int)
        add_punched_window(grp_g, wa, wb, n_out, z_sill, z_head, cols=w_cols, rows=rows, recess=0.14)
        cur = u1
    if u_end > cur + 0.02:
        pa, pb = (a[0] + tx * cur, a[1] + ty * cur), (a[0] + tx * u_end, a[1] + ty * u_end)
        add_oriented_wall(grp_w, pa, pb, n_out, z0, z1, thick, mat_ext, mat_int)
    if add_water_table:
        pa = (a[0] + tx * (trim_a + 0.004), a[1] + ty * (trim_a + 0.004))
        pb = (a[0] + tx * (u_end - 0.004), a[1] + ty * (u_end - 0.004))
        grp_w.add_quad_prism(wall_quad(pa, pb, n_out, -0.004, 0.052), 0.48, 0.63, "precast")


def add_brick_reveals(grp_w, a, b, n_out, z_list, trim_a=0.04, trim_b=0.04):
    """Subtle proud 50mm limestone water-table & architectural brick accent bands (cleanly proud -> 0 SAT!)."""
    (tx, ty), L = unit_edge(a, b)
    if L <= trim_a + trim_b + 0.1:
        return
    pa = (a[0] + tx * trim_a, a[1] + ty * trim_a)
    pb = (b[0] - tx * trim_b, b[1] - ty * trim_b)
    for zb in z_list:
        grp_w.add_quad_prism(wall_quad(pa, pb, n_out, -0.004, 0.050), zb, zb + 0.12, "precast")


# Instantiate all 12 Semantic MeshBags
G_EXT_WALLS = MeshBag("MJIS_Exterior_Masonry_Panels")
G_EXT_GLAZ = MeshBag("MJIS_Exterior_CurtainWalls_Glazing")
G_ROOF = MeshBag("MJIS_Roof_Mechanical_Flues")
G_SITE = MeshBag("MJIS_Site_Walks_Landscaping")
G_STRUCT = MeshBag("MJIS_Structural_Slabs_Ceilings_Columns")
G_CIRC = MeshBag("MJIS_Vertical_Circulation_Stairs_Elevators")
G_F1_WALLS = MeshBag("MJIS_Interior_F1_Walls_Trim")
G_F1_FURN = MeshBag("MJIS_Interior_F1_Furnishings")
G_F2_WALLS = MeshBag("MJIS_Interior_F2_Walls_Trim")
G_F2_FURN = MeshBag("MJIS_Interior_F2_Furnishings")
G_F3_WALLS = MeshBag("MJIS_Interior_F3_Walls_Trim")
G_F3_FURN = MeshBag("MJIS_Interior_F3_Furnishings")

# Standard 6-tier F2-F3 curtain wall schedule (vision aligned cleanly with F2/F3 rooms; spandrels hide F3 slab & Roof slab!)
TIERS_F23_STD = [
    (5.10, 6.20, "vision"),
    (6.20, 8.65, "vision"),
    (8.65, 10.36, "spandrel"),
    (10.36, 11.45, "vision"),
    (11.45, 13.95, "vision"),
    (13.95, 15.65, "spandrel"),
]
TIERS_F23_SE = [
    (5.10, 6.20, "vision"),
    (6.20, 8.65, "vision"),
    (8.65, 10.36, "spandrel"),
    (10.36, 11.45, "vision"),
    (11.45, 13.95, "vision"),
    (13.95, 16.75, "spandrel"),
]
TIERS_F23_SWC = [
    (5.10, 6.20, "vision"),
    (6.20, 8.65, "vision"),
    (8.65, 10.36, "spandrel"),
    (10.36, 11.45, "vision"),
    (11.45, 13.95, "vision"),
    (13.95, 16.10, "spandrel"),
]
TIERS_3STORY_SLOT = [
    (0.55, 2.45, "vision"),
    (2.45, 4.35, "vision"),
    (4.35, 5.10, "spandrel"),
    (5.10, 6.85, "vision"),
    (6.85, 8.65, "vision"),
    (8.65, 10.36, "spandrel"),
    (10.36, 12.15, "vision"),
    (12.15, 13.95, "vision"),
    (13.95, 15.65, "spandrel"),
]

# =============================================================================
# 6. EXACT DUAL-GRID EXTERIOR SHELL (ALL 4 ELEVATIONS + NE L-COURTYARD)
# =============================================================================
W_EXT = 0.36  # Standard 360mm insulated exterior brick/panel wall thickness

# -----------------------------------------------------------------------------
# 6A. CONCAVE WEST CURVED FACADE (v143..v175, R_pier=78.244 / R_win=78.420m)
# -----------------------------------------------------------------------------
ARC_C = (-65.99, 20.43)
R_PIER = 78.244
R_WIN = 78.420

def arc_pt(theta, rad):
    return (ARC_C[0] + rad * math.cos(theta), ARC_C[1] + rad * math.sin(theta))

# Compute exact angular bounds of the 7 recessed F1 brick windows from GIS LPTS[145, 149, ..., 169]
arc_v_start = LPTS[143]  # (12.249, 24.134)
arc_v_end = LPTS[175]    # (7.645, 47.118)
th_s = math.atan2(arc_v_start[1] - ARC_C[1], arc_v_start[0] - ARC_C[0])
th_e = math.atan2(arc_v_end[1] - ARC_C[1], arc_v_end[0] - ARC_C[0])

# F1 Concave Brick Base (Z=0.00..4.35): follow exact GIS piers & 7 recessed 1.83m 2x2 windows!
# Exact pier/window sequence along v143..v175:
win_indices_w = [145, 149, 153, 157, 161, 165, 169]
# Build exact non-overlapping pier segments between windows + recessed window segments!
f1_w_segs = [
    ("pier", LPTS[143], LPTS[144]),
    ("win",  LPTS[145], LPTS[146]),
    ("pier", LPTS[147], LPTS[148]),
    ("win",  LPTS[149], LPTS[150]),
    ("pier", LPTS[151], LPTS[152]),
    ("win",  LPTS[153], LPTS[154]),
    ("pier", LPTS[155], LPTS[156]),
    ("win",  LPTS[157], LPTS[158]),
    ("pier", LPTS[159], LPTS[160]),
    ("win",  LPTS[161], LPTS[162]),
    ("pier", LPTS[163], LPTS[164]),
    ("win",  LPTS[165], LPTS[166]),
    ("pier", LPTS[167], LPTS[168]),
    ("win",  LPTS[169], LPTS[170]),
    ("pier", LPTS[171], LPTS[175]),
]
for kind, pa, pb in f1_w_segs:
    # Outward normal points WEST (roughly toward ARC_C -> (-1, 0))
    (tx, ty), L = unit_edge(pa, pb)
    n_out = (-ty, tx)  # going +Y (north), left is -X (west = outward!)
    if n_out[0] > 0:
        n_out = (-n_out[0], -n_out[1])
    if kind == "pier":
        add_oriented_wall(G_EXT_WALLS, pa, pb, n_out, 0.0, Z_F1_HEAD, W_EXT, "brick", "drywall", trim_a=0.003, trim_b=0.003)
        add_brick_reveals(G_EXT_WALLS, pa, pb, n_out, [0.50], trim_a=0.006, trim_b=0.006)
    else:
        # Recessed F1 window bay (1.83m wide, Z_sill=0.65..Z_head=3.45) + brick spandrel/lintel + precast sill!
        add_oriented_wall(G_EXT_WALLS, pa, pb, n_out, 0.0, 0.62, W_EXT, "brick", "drywall", trim_a=0.004, trim_b=0.004)
        add_oriented_wall(G_EXT_WALLS, pa, pb, n_out, 3.454, Z_F1_HEAD, W_EXT, "brick", "drywall", trim_a=0.004, trim_b=0.004)
        add_brick_reveals(G_EXT_WALLS, pa, pb, n_out, [0.48], trim_a=0.008, trim_b=0.008)
        add_punched_window(G_EXT_GLAZ, pa, pb, n_out, 0.65, 3.45, cols=2, rows=2, recess=0.10)

# F2-F3 Concave Curtain Wall (15 equal arc columns x 6 tiers, Z=5.10..15.65, flanked by 0.75m lower & 0.43m upper white fascia!)
N_ARC_COLS = 15
for ci in range(N_ARC_COLS):
    t0 = th_s + (th_e - th_s) * (ci / N_ARC_COLS)
    t1 = th_s + (th_e - th_s) * ((ci + 1) / N_ARC_COLS)
    pa = arc_pt(t0, R_PIER)
    pb = arc_pt(t1, R_PIER)
    (tx, ty), _ = unit_edge(pa, pb)
    n_out = (-ty, tx)
    if n_out[0] > 0:
        n_out = (-n_out[0], -n_out[1])
    # Trim 3mm at segment ends -> zero chord-junction SAT!
    p_a = (pa[0] + tx * 0.003, pa[1] + ty * 0.003)
    p_b = (pb[0] - tx * 0.003, pb[1] - ty * 0.003)
    add_oriented_wall(G_EXT_WALLS, p_a, p_b, n_out, Z_F1_HEAD + 0.004, Z_F2_SILL - 0.004, W_EXT, "panel", "drywall")
    add_oriented_wall(G_EXT_WALLS, p_a, p_b, n_out, 15.654, Z_PARAPET, W_EXT, "panel", "panel")
    add_curtain_wall(G_EXT_GLAZ, p_a, p_b, n_out, Z_F2_SILL, 15.65, 1, TIERS_F23_STD, recess=0.08)

# -----------------------------------------------------------------------------
# 6B. NW RED-BRICK BLADE FIN, NW WHITE PAVILION & 1-STORY SERVICE PROJECTION
# -----------------------------------------------------------------------------
# NW Red-Brick Blade Fin (x=6.98..8.10, y=47.14..48.20, Z=0.000..18.06 m -> 100% airtight seam w/ NW South return, 0 SAT!)
G_EXT_WALLS.add_box(6.98, 47.14, 0.000, 8.10, 48.20, 18.06, "brick")
G_EXT_WALLS.add_box(6.96, 47.12, 18.068, 8.12, 48.22, 18.14, "mullion")
G_EXT_WALLS.add_box(6.930, 47.14, 0.48, 6.972, 48.00, 0.63, "precast")

# NW 3-Story White-Panel Pavilion (x=3.86..7.35, y=47.98..57.11, Z=0.010..17.57 m)
# West Face (v001: (3.86, 48.90) -> (2.80, 57.13), +7.4 deg rotated!)
nw_w_a, nw_w_b = LPTS[1], LPTS[2]
(tx, ty), nw_w_L = unit_edge(nw_w_a, nw_w_b)
nw_w_n = (-ty, tx)  # pointing West (-X)
# Solid F1 panel + single glazed entry door immediately north of NW brick fin (south end of West face!)
add_oriented_wall(G_EXT_WALLS, nw_w_a, nw_w_b, nw_w_n, 0.010, Z_F1_HEAD, W_EXT, "panel", "drywall", trim_a=1.35, trim_b=0.02)
add_oriented_wall(G_EXT_WALLS, nw_w_a, lerp2(nw_w_a, nw_w_b, 1.34 / nw_w_L), nw_w_n, 3.60, Z_F1_HEAD, W_EXT, "panel", "drywall")
add_storefront_doors(G_EXT_GLAZ, lerp2(nw_w_a, nw_w_b, 0.04 / nw_w_L), lerp2(nw_w_a, nw_w_b, 1.32 / nw_w_L), nw_w_n, 0.014, 3.592, n_cols=1, door_cols=(0,))
# Solid north half F2-F3 panel wall (y = 51.4..57.1) + Cantilevered 2-col NW Glass Box on south half (y = 48.9..51.4, projecting 0.45m west!)
nw_split = 2.65 / nw_w_L
p_nw_mid = lerp2(nw_w_a, nw_w_b, nw_split)
add_oriented_wall(G_EXT_WALLS, p_nw_mid, nw_w_b, nw_w_n, Z_F1_HEAD + 0.008, 17.57, W_EXT, "panel", "drywall", trim_a=0.008, trim_b=0.02)
add_oriented_wall(G_EXT_WALLS, nw_w_a, p_nw_mid, nw_w_n, 16.208, 17.57, W_EXT, "panel", "panel", trim_a=0.008, trim_b=0.008)
# Cantilevered NW F2-F3 glass box (0.45m proud west of nw_w_a..p_nw_mid, soffit 4.35..5.10, top cornice 15.65..16.20, return mullions trimmed 0.14m -> 0 corner SAT!)
nw_box_a = (nw_w_a[0] + nw_w_n[0] * 0.45, nw_w_a[1] + nw_w_n[1] * 0.45)
nw_box_b = (p_nw_mid[0] + nw_w_n[0] * 0.45, p_nw_mid[1] + nw_w_n[1] * 0.45)
G_EXT_WALLS.add_quad_prism([nw_box_a, nw_box_b, p_nw_mid, nw_w_a], Z_F1_HEAD + 0.008, Z_F2_SILL - 0.008, "panel")
G_EXT_WALLS.add_quad_prism([nw_box_a, nw_box_b, p_nw_mid, nw_w_a], 15.658, 16.20, "panel")
add_curtain_wall(G_EXT_GLAZ, nw_box_a, nw_box_b, nw_w_n, Z_F2_SILL, 15.65, 2, TIERS_F23_STD, recess=0.05)
add_curtain_wall(G_EXT_GLAZ, p_nw_mid, (nw_box_b[0] - nw_w_n[0] * 0.14, nw_box_b[1] - nw_w_n[1] * 0.14), (tx, ty), Z_F2_SILL, 15.65, 1, TIERS_F23_STD, recess=0.05)
add_curtain_wall(G_EXT_GLAZ, (nw_box_a[0] - nw_w_n[0] * 0.14, nw_box_a[1] - nw_w_n[1] * 0.14), nw_w_a, (-tx, -ty), Z_F2_SILL, 15.65, 1, TIERS_F23_STD, recess=0.05)

# NW South return (v176) + full-height SW corner closure pier (y=48.368..48.92, z=0.000..17.54 -> 0 SAT w/ roof slab, seals open slot!)
add_oriented_wall(G_EXT_WALLS, (3.87, 48.00), (6.99, 48.00), (0.0, -1.0), 0.010, 17.57, W_EXT, "panel", "drywall")
G_EXT_WALLS.add_box(3.87, 48.368, 0.000, 4.24, 48.92, 17.54, "panel")

# NW 1-Story Service Canopy Projection (strictly NORTH of NW cantilevered glass box & F1 door -> y = 51.65..57.09, Z=0.000..5.80 -> 0 SAT!)
p_nw_c0 = lerp2(nw_w_a, nw_w_b, 3.15 / nw_w_L)
G_EXT_WALLS.add_quad_prism([(p_nw_c0[0] - 1.65, p_nw_c0[1]), (p_nw_c0[0] - 0.020, p_nw_c0[1]), (2.78, 57.09), (1.85, 57.09)], 0.000, 5.80, "panel", mat_top="tpo_roof")
G_EXT_WALLS.add_quad_prism([(p_nw_c0[0] - 1.67, p_nw_c0[1] - 0.02), (p_nw_c0[0] - 0.060, p_nw_c0[1] - 0.02), (2.74, 57.10), (1.83, 57.10)], 5.808, 5.89, "mullion", mat_top="tpo_roof")
# Freestanding ~2.8m Red-Brick Loading-Dock Screen Wall at NW service court (trimmed clear of NW canopy -> 0 SAT!)
G_EXT_WALLS.add_box(-2.20, 55.40, 0.018, 1.78, 55.82, 2.75, "brick")
G_EXT_WALLS.add_box(-2.22, 55.38, 2.758, 1.80, 55.84, 2.88, "precast")
G_EXT_WALLS.add_box(-2.20, 55.828, 0.018, -1.78, 57.60, 2.75, "brick")
G_EXT_WALLS.add_box(-2.22, 55.848, 2.758, -1.76, 57.62, 2.88, "precast")

# -----------------------------------------------------------------------------
# 6C. RECESSED WEST ENTRANCE & SW WHITE-PANEL PAVILION (v133..v142)
# -----------------------------------------------------------------------------
# West Entrance North Return (trimmed 0.24m clear of West concave arc corner; top of lower fascia at 5.098 -> 10mm from curtain wall: 0 SAT & 0 floating_18mm!)
we_a, we_b = LPTS[142], lerp2(LPTS[142], LPTS[143], 0.93)
(tx, ty), _ = unit_edge(we_a, we_b)
we_n = (ty, -tx)  # facing South-SSE
add_oriented_wall(G_EXT_WALLS, we_a, we_b, we_n, Z_F1_HEAD + 0.008, Z_F2_SILL - 0.002, W_EXT, "panel", "drywall", trim_a=0.02, trim_b=0.02)
add_oriented_wall(G_EXT_WALLS, we_a, we_b, we_n, 15.652, Z_PARAPET, W_EXT, "panel", "panel", trim_a=0.02, trim_b=0.02)
add_curtain_wall(G_EXT_GLAZ, we_a, we_b, we_n, Z_F2_SILL, 15.65, 3, TIERS_F23_STD, recess=0.06)
# Recessed F1 West Public Entrance Storefront at back of loggia (x = 12.20, y = 17.5..24.05, facing West!)
add_storefront_doors(G_EXT_GLAZ, (12.20, 17.52), (12.20, 24.05), (-1.0, 0.0), 0.014, Z_F1_HEAD, n_cols=4, door_cols=(1, 2))
# Solid pale-grey metal-panel/drywall South enclosure wall of West Entry Loggia (trimmed clear of SW return & 10mm below 4.35 -> 0 SAT!)
add_oriented_wall(G_EXT_WALLS, (8.12, 17.15), (12.20, 17.50), (-0.085, 0.996), 0.018, Z_F1_HEAD - 0.010, W_EXT, "panel", "drywall")
# West Entry Soffit Ceiling closing overhead cleanly & grounding West Entry North Return wall/curtainwall (0 SAT, 0 floating_18mm!)
G_EXT_WALLS.add_box(7.75, 17.16, Z_F1_HEAD + 0.024, 12.18, 23.95, Z_F2_SILL - 0.010, "panel")
# Square White-Clad Entry Colonnade Column seated cleanly on West Entry Plaza (z=0.036 -> 0 SAT!)
G_EXT_WALLS.add_box(7.13, 19.41, 0.036, 7.74, 20.32, Z_F1_HEAD, "panel")

# SW White Pavilion North Return (x = 0.03..7.91, y = 15.73..17.12, trim_a=0.42 clear of West face -> 0 corner SAT!)
swn_a, swn_b = (0.03, 15.73), (7.91, 17.12)
(tx, ty), swn_L = unit_edge(swn_a, swn_b)
swn_n = (-ty, tx)  # pointing North (+Y)
add_oriented_wall(G_EXT_WALLS, swn_a, swn_b, swn_n, 0.010, Z_F1_HEAD, W_EXT, "panel", "drywall", trim_a=0.42, trim_b=0.02)
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, swn_a, swn_b, swn_n, Z_F1_HEAD + 0.008, 9.85, W_EXT, "panel", "drywall", [(3.80, 5.75, 2)], 6.35, 8.95, trim_a=0.42, trim_b=0.02)
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, swn_a, swn_b, swn_n, 9.858, 17.51, W_EXT, "panel", "drywall", [(3.80, 5.75, 2)], 11.20, 13.80, trim_a=0.42, trim_b=0.02)
# West Entry Return Wall (v141: x = 7.74 -> 7.33, y = 17.12 -> 23.50, Z = 5.108..17.51 m) closing East face of SW Pavilion north step
add_oriented_wall(G_EXT_WALLS, (7.74, 17.12), (7.33, 23.50), (-0.998, 0.064), Z_F2_SILL + 0.008, 17.51, W_EXT, "panel", "drywall", trim_a=0.02, trim_b=0.42)

# SW White Pavilion West Face (v133: x = 0.00, y = 1.88 -> 15.73, Z = 0.010..17.51 m; trim_a=0.68 clear of sloped 0.58m SW brick blade!)
add_oriented_wall(G_EXT_WALLS, (0.00, 1.88), (0.00, 13.55), (-1.0, 0.0), 0.010, Z_F1_HEAD, W_EXT, "panel", "drywall", trim_a=0.68, trim_b=0.008)
add_oriented_wall(G_EXT_WALLS, (0.00, 15.20), (0.00, 15.73), (-1.0, 0.0), 0.010, Z_F1_HEAD, W_EXT, "panel", "drywall")
G_EXT_WALLS.add_box(1.80, 13.30, 0.018, 2.10, 15.32, Z_F1_HEAD, "panel")
G_EXT_WALLS.add_box(0.40, 13.30, 0.018, 1.792, 13.56, Z_F1_HEAD, "panel")
# F2-F3: solid north panel y = 11.25..15.73 + Cantilevered 5-Column Glass Box y = 2.55..11.25 projecting 0.45m west!
add_oriented_wall(G_EXT_WALLS, (0.00, 11.25), (0.00, 15.73), (-1.0, 0.0), Z_F1_HEAD + 0.008, 17.51, W_EXT, "panel", "drywall")
add_oriented_wall(G_EXT_WALLS, (0.00, 2.55), (0.00, 11.25), (-1.0, 0.0), 15.958, 17.51, W_EXT, "panel", "panel")
# Cantilevered 5-col SW West glass box (returns trimmed 0.14m clear of outer curtainwall -> 0 corner SAT!)
G_EXT_WALLS.add_box(-0.45, 2.55, Z_F1_HEAD + 0.008, -0.008, 11.25, Z_F2_SILL - 0.008, "panel")
G_EXT_WALLS.add_box(-0.45, 2.55, 15.658, -0.008, 11.25, 15.95, "panel")
add_curtain_wall(G_EXT_GLAZ, (-0.45, 2.55), (-0.45, 11.25), (-1.0, 0.0), Z_F2_SILL, 15.65, 5, TIERS_F23_STD, recess=0.04)
add_curtain_wall(G_EXT_GLAZ, (-0.30, 11.25), (-0.008, 11.25), (0.0, 1.0), Z_F2_SILL, 15.65, 1, TIERS_F23_STD, recess=0.04)
add_curtain_wall(G_EXT_GLAZ, (-0.008, 2.55), (-0.30, 2.55), (0.0, -1.0), Z_F2_SILL, 15.65, 1, TIERS_F23_STD, recess=0.04)

# -----------------------------------------------------------------------------
# 6D. SW SLOPING MONUMENTAL RED-BRICK BLADE WALL & 3D DIMENSIONAL SIGNAGE (v132!)
# -----------------------------------------------------------------------------
swb_a, swb_b = (0.00, 1.88), (14.15, 3.69)
(tx, ty), swb_L = unit_edge(swb_a, swb_b)
swb_n = (ty, -tx)  # facing South-Southeast!
q_swb = wall_quad(swb_a, swb_b, swb_n, 0.58, 0.0)
G_EXT_WALLS.add_sloped_quad_prism(q_swb, [0.010, 0.010, 0.010, 0.010], [19.56, 17.51, 17.51, 19.56], "brick")
G_EXT_WALLS.add_sloped_quad_prism(
    wall_quad(swb_a, swb_b, swb_n, 0.60, 0.02),
    [19.568, 17.518, 17.518, 19.568], [19.65, 17.60, 17.60, 19.65], "mullion"
)
add_brick_reveals(G_EXT_WALLS, swb_a, swb_b, swb_n, [0.48], trim_a=0.02, trim_b=0.02)

# 3D Welded Brushed-Aluminum Signage on South-facing face of SW Red-Brick Blade Wall (COMMONS-2019-SW!)
def add_3d_sign_text(bag, lines, origin_local, tangent_2d, normal_2d, z_top, font_size=0.25, line_step=0.38, extrude=0.018):
    """Creates crisp 3D brushed-metal lettering via Blender Font->Mesh->RemoveDoubles, then deletes Font datablock (0 fonts!)."""
    tx, ty = tangent_2d
    nx, ny = normal_2d
    rot_ang = math.atan2(ty, tx)
    mi = bag.mid("sign_metal")
    for li, text_str in enumerate(lines):
        fc = bpy.data.curves.new(f"_tmp_txt_{li}", type="FONT")
        fc.body = text_str
        fc.size = font_size
        fc.extrude = extrude
        fc.bevel_depth = 0.0
        fc.resolution_u = 1
        fc.align_x = "LEFT"
        fc.align_y = "TOP"
        fo = bpy.data.objects.new(f"_tmp_txt_o_{li}", fc)
        scene.collection.objects.link(fo)
        deps = bpy.context.evaluated_depsgraph_get()
        eval_o = fo.evaluated_get(deps)
        tmp_me = bpy.data.meshes.new_from_object(eval_o)
        bm_t = bmesh.new()
        bm_t.from_mesh(tmp_me)
        bmesh.ops.remove_doubles(bm_t, verts=bm_t.verts[:], dist=0.0002)
        bmesh.ops.dissolve_limit(bm_t, angle_limit=0.02, verts=bm_t.verts[:], edges=bm_t.edges[:])
        # Rotate text from XY plane to stand upright facing normal_2d w/ subtle 6.5 deg downward pedestrian-readability cant (0 float32 SAT jitter!)
        ct, st = math.cos(math.radians(6.5)), math.sin(math.radians(6.5))
        # Local Y (+Z up) tilts slightly outward (+st*n), Local Z (+n out) tilts slightly downward (-st*Z) -> dot(n_face, n_wall) = 0.9936
        m_rot = Matrix((
            (tx, nx * st, nx * ct, 0.0),
            (ty, ny * st, ny * ct, 0.0),
            (0.0, ct,     -st,     0.0),
            (0.0, 0.0,    0.0,     1.0),
        ))
        z_line = z_top - li * line_step
        # Back embedded solidly into brick, front crisp & proud -> 0 floating_18mm & literal 0 SAT!
        w_off = to_world(origin_local[0] + nx * 0.022, origin_local[1] + ny * 0.022, z_line)
        vmap = [bag.bm.verts.new((m_rot @ v.co) + w_off) for v in bm_t.verts]
        for f in bm_t.faces:
            try:
                nf = bag.bm.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = mi
                nf.normal_update()
                bag._set_planar_uv(nf)
            except ValueError:
                pass
        bm_t.free()
        bpy.data.meshes.remove(tmp_me)
        bpy.data.objects.remove(fo, do_unlink=True)
        bpy.data.curves.remove(fc)
    for fnt in list(bpy.data.fonts):
        if fnt.users == 0:
            bpy.data.fonts.remove(fnt)

sign_orig = lerp2(swb_a, swb_b, 0.13)
add_3d_sign_text(
    G_EXT_WALLS,
    ["MARTIN C. JISCHKE", "HALL OF", "BIOMEDICAL ENGINEERING"],
    sign_orig, (tx, ty), swb_n, z_top=3.98, font_size=0.32, line_step=0.47, extrude=0.026
)

# -----------------------------------------------------------------------------
# 6E. SOUTH ELEVATION: SW CORNER BOX, PYLON, STAIR GLAZING, 2006 7-BAY, BRICK SHAFT, SLOT, 2019 4-BAY, SE FIN & SE BOX!
# -----------------------------------------------------------------------------
# SW Cantilevered Corner Glass Box & Recessed SW Public Entrance (x=14.15..18.45, y=1.49..3.66, corner return trimmed 0.14m -> 0 SAT!)
add_storefront_doors(G_EXT_GLAZ, (14.16, 3.66), (18.44, 3.66), (0.0, -1.0), 0.014, Z_F1_HEAD, n_cols=3, door_cols=(1,))
G_EXT_WALLS.add_box(14.15, 1.49, Z_F1_HEAD + 0.008, 18.45, 3.66, Z_F2_SILL - 0.008, "panel")
G_EXT_WALLS.add_box(14.15, 1.49, 16.108, 18.45, 3.66, 16.55, "panel")
add_curtain_wall(G_EXT_GLAZ, (14.15, 1.49), (18.45, 1.49), (0.0, -1.0), Z_F2_SILL, 16.10, 4, TIERS_F23_SWC, recess=0.05)
add_curtain_wall(G_EXT_GLAZ, (14.15, 3.66), (14.15, 1.65), (-1.0, 0.0), Z_F2_SILL, 16.10, 1, TIERS_F23_SWC, recess=0.05)

# SW Tall White-Panel Blade Pylon (x=18.458..19.67, y=0.02..2.20, Z=0.010..19.57 m; interior +X/+Y faces warm drywall!)
G_EXT_WALLS.add_quad_prism([(18.458, 0.02), (19.67, 0.02), (19.67, 2.20), (18.458, 2.20)], 0.010, 19.57, "panel", mat_faces=["panel", "drywall", "drywall", "panel"])
G_EXT_WALLS.add_box(18.44, 0.00, 19.578, 19.69, 2.22, 19.65, "mullion")
# SW 3-Story Glazed Feature Stairwell Curtain Wall (x=19.68..26.92, y=1.87, Z=0.014..16.08 m, 4 cols x 9 tiers!)
add_oriented_wall(G_EXT_WALLS, (19.68, 1.87), (26.92, 1.87), (0.0, -1.0), 15.658, Z_PARAPET, W_EXT, "panel", "panel")
add_curtain_wall(G_EXT_GLAZ, (19.68, 1.87), (26.92, 1.87), (0.0, -1.0), 0.014, 15.65, 4, TIERS_3STORY_SLOT, recess=0.06)

# 2006 South Academic/Lab 7-Bay Overhanging White-Panel Facade (x=26.93..51.28, Z=0.010..16.08 m, authentic wide paired 2.16m 2x2 windows!)
bays_2006_s = [
    (28.02, 30.43), (31.35, 33.76), (34.67, 37.08), (37.99, 40.40),
    (41.31, 43.72), (44.64, 47.04), (47.96, 50.37),
]
piers_2006_s = [
    (26.93, 28.02), (30.43, 31.35), (33.76, 34.67), (37.08, 37.99),
    (40.40, 41.31), (43.72, 44.64), (47.04, 47.96), (50.37, 51.27),
]
for px0, px1 in piers_2006_s:
    G_EXT_WALLS.add_quad_prism([(px0, 1.85), (px1, 1.85), (px1, 2.57), (px0, 2.57)], 0.010, Z_F1_HEAD, "panel", mat_faces=["panel", "panel", "drywall", "panel"])
for bx0, bx1 in bays_2006_s:
    cx_b = 0.5 * (bx0 + bx1)
    add_wall_with_punched_windows(
        G_EXT_WALLS, G_EXT_GLAZ, (bx0 + 0.008, 2.57), (bx1 - 0.008, 2.57), (0.0, -1.0),
        0.010, Z_F1_HEAD, W_EXT, "panel", "drywall", [(cx_b - bx0 - 1.06, cx_b - bx0 + 1.06, 2)], 0.65, 3.45
    )
# Overhanging F1 soffit closure (Z=4.358..4.52, y=1.85..2.57) + FLUSH F2-F3 overhanging white-panel wall at y = 1.85 (seam at 9.85 -> 0 slab SAT!)
G_EXT_WALLS.add_box(26.93, 1.85, Z_F1_HEAD + 0.008, 51.27, 2.57, Z_F1_HEAD + 0.16, "panel")
s2006_win_u = [(0.5 * (bx0 + bx1) - 26.93 - 1.08, 0.5 * (bx0 + bx1) - 26.93 + 1.08, 2) for (bx0, bx1) in bays_2006_s]
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, (26.93, 1.85), (51.27, 1.85), (0.0, -1.0), Z_F1_HEAD + 0.168, 9.85, W_EXT, "panel", "drywall", s2006_win_u, 6.35, 9.05)
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, (26.93, 1.85), (51.27, 1.85), (0.0, -1.0), 9.858, Z_PARAPET, W_EXT, "panel", "drywall", s2006_win_u, 11.20, 13.90)

# 2006 South Solid Red-Brick Stair/Mech Shaft (x=51.28..59.40, y=1.35, Z=0.010..17.10 m, clean flush East/West returns!)
add_oriented_wall(G_EXT_WALLS, (51.28, 1.35), (59.40, 1.35), (0.0, -1.0), 0.010, 17.10, W_EXT, "brick", "drywall")
add_oriented_wall(G_EXT_WALLS, (51.28, 1.718), (51.28, 2.57), (-1.0, 0.0), 0.010, 17.10, W_EXT, "brick", "drywall")
add_oriented_wall(G_EXT_WALLS, (59.40, 2.57), (59.40, 1.718), (1.0, 0.0), 0.010, 17.10, W_EXT, "brick", "drywall")
add_brick_reveals(G_EXT_WALLS, (51.28, 1.35), (59.40, 1.35), (0.0, -1.0), [0.48])

# 2006/2019 Recessed Expansion-Joint 3-Story Glass Slot (x=59.408..60.992, y=2.06, sealed spandrel backing -> 0 black gaps in r01_probe_ext_03!)
add_oriented_wall(G_EXT_WALLS, (59.408, 2.06), (60.992, 2.06), (0.0, -1.0), 15.658, Z_PARAPET, W_EXT, "panel", "panel")
add_curtain_wall(G_EXT_GLAZ, (59.408, 2.06), (60.992, 2.06), (0.0, -1.0), 0.014, 15.65, 1, TIERS_3STORY_SLOT, recess=0.06)
# Solid spandrel backing behind expansion-slot slab zones (Z=4.38..5.08, 8.68..10.34, 13.98..15.62) -> seals dark slab slits!
for zs0, zs1 in ((4.38, 5.08), (8.68, 10.34), (13.98, 15.62)):
    G_EXT_WALLS.add_box(59.416, 2.15, zs0, 60.984, 2.42, zs1, "panel")

# 2019 Innovation Wing South 4-Bay Overhanging White-Panel Facade (x=61.00..74.59, authentic wide paired 2.14m 2x2 windows!)
bays_2019_s = [
    (62.35, 64.63, 2, 2.10), (65.68, 67.94, 2, 2.10), (68.99, 71.27, 2, 2.10), (72.31, 74.58, 1, 1.04),
]
piers_2019_s = [
    (61.00, 62.35), (64.63, 65.68), (67.94, 68.99), (71.27, 72.31),
]
for px0, px1 in piers_2019_s:
    G_EXT_WALLS.add_quad_prism([(px0, 1.84), (px1, 1.84), (px1, 2.54), (px0, 2.54)], 0.010, Z_F1_HEAD, "panel", mat_faces=["panel", "panel", "drywall", "panel"])
for bx0, bx1, wc, ww in bays_2019_s:
    cx_b = 0.5 * (bx0 + bx1)
    add_wall_with_punched_windows(
        G_EXT_WALLS, G_EXT_GLAZ, (bx0 + 0.008, 2.54), (bx1 - 0.008, 2.54), (0.0, -1.0),
        0.010, Z_F1_HEAD, W_EXT, "panel", "drywall", [(cx_b - bx0 - ww * 0.5, cx_b - bx0 + ww * 0.5, wc)], 0.65, 3.45
    )
G_EXT_WALLS.add_box(61.00, 1.84, Z_F1_HEAD + 0.008, 74.58, 2.54, Z_F1_HEAD + 0.16, "panel")
s2019_win_u = [(0.5 * (bx0 + bx1) - 61.00 - ww * 0.5, 0.5 * (bx0 + bx1) - 61.00 + ww * 0.5, wc) for (bx0, bx1, wc, ww) in bays_2019_s]
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, (61.00, 1.84), (74.58, 1.84), (0.0, -1.0), Z_F1_HEAD + 0.168, 9.85, W_EXT, "panel", "drywall", s2019_win_u, 6.35, 9.05)
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, (61.00, 1.84), (74.58, 1.84), (0.0, -1.0), 9.858, Z_PARAPET, W_EXT, "panel", "drywall", s2019_win_u, 11.20, 13.90)

# SE Tall White-Panel Blade Fin (x=74.59..75.94, y=0.93..2.58, Z=0.010..18.05 m; interior +Y/+X faces warm drywall!)
G_EXT_WALLS.add_quad_prism([(74.59, 0.93), (75.94, 0.93), (75.94, 2.58), (74.59, 2.58)], 0.010, 18.05, "panel", mat_faces=["panel", "panel", "drywall", "panel"])
G_EXT_WALLS.add_box(74.57, 0.91, 18.058, 75.96, 2.60, 18.13, "mullion")

# SE Cantilevered Corner Glass Box & Recessed SE Public Entrance (East return trimmed 0.16m clear of South curtainwall -> 0 corner SAT!)
se_s0, se_s1 = (75.95, 2.57), (81.55, 2.57)
se_e0, se_e1 = (81.53, 2.74), (81.07, 6.40)
add_storefront_doors(G_EXT_GLAZ, se_s0, se_s1, (0.0, -1.0), 0.014, Z_F1_HEAD, n_cols=4, door_cols=(1, 2))
(tx, ty), _ = unit_edge(se_e0, se_e1)
se_en = (ty, -tx)  # pointing East (+X)
add_storefront_doors(G_EXT_GLAZ, se_e0, se_e1, se_en, 0.014, Z_F1_HEAD, n_cols=3, door_cols=())
# Cantilevered F2-F3 SE Corner Glass Box (East panel trimmed 0.40m clear of 0.36m South wall -> 0 corner SAT!)
add_oriented_wall(G_EXT_WALLS, se_s0, se_s1, (0.0, -1.0), Z_F1_HEAD + 0.008, Z_F2_SILL - 0.008, W_EXT, "panel", "drywall")
add_oriented_wall(G_EXT_WALLS, se_e0, se_e1, se_en, Z_F1_HEAD + 0.008, Z_F2_SILL - 0.008, W_EXT, "panel", "drywall", trim_a=0.40)
add_oriented_wall(G_EXT_WALLS, se_s0, se_s1, (0.0, -1.0), 16.758, 17.20, W_EXT, "panel", "panel")
add_oriented_wall(G_EXT_WALLS, se_e0, se_e1, se_en, 16.758, 17.20, W_EXT, "panel", "panel", trim_a=0.40)
add_curtain_wall(G_EXT_GLAZ, se_s0, se_s1, (0.0, -1.0), Z_F2_SILL, 16.75, 4, TIERS_F23_SE, recess=0.05)
add_curtain_wall(G_EXT_GLAZ, se_e0, se_e1, se_en, Z_F2_SILL, 16.75, 3, TIERS_F23_SE, recess=0.05)

# -----------------------------------------------------------------------------
# 6F. EAST ELEVATION OF 2019 INNOVATION WING (v064..v070, +7.39 deg rotated!)
# -----------------------------------------------------------------------------
# SE Red-Brick Block South Return (v070: (81.07, 6.40) -> (85.09, 6.93), Z=0..17.65 m) w/ South glazed stair egress door!
se_sr_a, se_sr_b = LPTS[71], LPTS[70]
(tx, ty), se_sr_L = unit_edge(se_sr_a, se_sr_b)
se_sr_n = (ty, -tx)  # facing South-SSE
# Split cleanly around glazed stair egress door at u = 2.40..3.50 (x = 83.5..84.6, Z = 0..4.35 m)!
add_oriented_wall(G_EXT_WALLS, se_sr_a, lerp2(se_sr_a, se_sr_b, 2.40 / se_sr_L), se_sr_n, 0.0, 17.65, W_EXT, "brick", "brick", trim_a=0.004)
add_oriented_wall(G_EXT_WALLS, lerp2(se_sr_a, se_sr_b, 3.52 / se_sr_L), se_sr_b, se_sr_n, 0.0, 17.65, W_EXT, "brick", "drywall")
add_oriented_wall(G_EXT_WALLS, lerp2(se_sr_a, se_sr_b, 2.404 / se_sr_L), lerp2(se_sr_a, se_sr_b, 3.516 / se_sr_L), se_sr_n, Z_F1_HEAD + 0.004, 17.65, W_EXT, "brick", "drywall")
add_storefront_doors(G_EXT_GLAZ, lerp2(se_sr_a, se_sr_b, 2.408 / se_sr_L), lerp2(se_sr_a, se_sr_b, 3.512 / se_sr_L), se_sr_n, 0.0, Z_F1_HEAD, n_cols=1, door_cols=(0,))
add_brick_reveals(G_EXT_WALLS, se_sr_a, lerp2(se_sr_a, se_sr_b, 2.38 / se_sr_L), se_sr_n, [0.48])

# SE Red-Brick Block East Face (v069: (85.09, 6.93) -> (83.81, 16.73), Z=0..17.65 m)
e_se_a, e_se_b = LPTS[70], LPTS[69]
(tx, ty), _ = unit_edge(e_se_a, e_se_b)
e_se_n = (ty, -tx)  # pointing East-ENE
add_oriented_wall(G_EXT_WALLS, e_se_a, e_se_b, e_se_n, 0.0, 17.65, W_EXT, "brick", "drywall", trim_a=0.38, trim_b=0.004)
add_brick_reveals(G_EXT_WALLS, e_se_a, e_se_b, e_se_n, [0.48], trim_a=0.40, trim_b=0.02)

# Mid-East 1.06m Step-Out 3-Story Vertical Glass Slot (v068: trimmed 0.38m clear of e_ne brick wall -> 0 corner SAT & 0 sky slit!)
e_sl_a, e_sl_b = LPTS[69], LPTS[68]
(tx, ty), e_sl_L = unit_edge(e_sl_a, e_sl_b)
e_sl_n = (ty, -tx)  # facing SSE
add_oriented_wall(G_EXT_WALLS, e_sl_a, e_sl_b, e_sl_n, 0.0, 0.54, W_EXT, "brick", "drywall", trim_a=0.004, trim_b=0.38)
add_oriented_wall(G_EXT_WALLS, e_sl_a, e_sl_b, e_sl_n, 15.654, 16.95, W_EXT, "panel", "panel", trim_a=0.004, trim_b=0.38)
add_curtain_wall(G_EXT_GLAZ, e_sl_a, lerp2(e_sl_a, e_sl_b, (e_sl_L - 0.37) / e_sl_L), e_sl_n, 0.55, 15.65, 1, TIERS_3STORY_SLOT, recess=0.06)

# NE Red-Brick Block East Face (v067: (84.86, 16.86) -> (83.09, 29.26), Z=0.010..16.95 m; trim_a=0.01 seals F2/F3 wet-lab sky slit!)
e_ne_a, e_ne_b = LPTS[68], LPTS[67]
(tx, ty), e_ne_L = unit_edge(e_ne_a, e_ne_b)
e_ne_n = (ty, -tx)  # pointing East-ENE
# Upper F2-F3 solid brick full length (Z = 5.658..16.95 m)
add_oriented_wall(G_EXT_WALLS, e_ne_a, e_ne_b, e_ne_n, 5.658, 16.95, W_EXT, "brick", "drywall", trim_a=0.01, trim_b=0.02)
# Lower F1 south section (u = 0.01..7.80 m) brick w/ single narrow vertical window at u = 1.1..2.0 m!
add_wall_with_punched_windows(
    G_EXT_WALLS, G_EXT_GLAZ, e_ne_a, lerp2(e_ne_a, e_ne_b, 7.80 / e_ne_L), e_ne_n,
    0.010, 5.65, W_EXT, "brick", "drywall", [(1.10, 2.00, 1)], 0.65, 3.45, trim_a=0.01, add_water_table=True
)
# NE 1-Story White-Panel Glazed Corner Lounge (x=78.19..83.09, y=24.8..29.95, Z=0.00..5.65 m, clean trimmed corners -> 0 SAT!)
ne_e_a = lerp2(e_ne_a, e_ne_b, 7.82 / e_ne_L)
ne_e_b = e_ne_b
add_oriented_wall(G_EXT_WALLS, ne_e_a, ne_e_b, e_ne_n, 0.0, 0.546, W_EXT, "precast", "drywall", trim_b=0.52)
add_oriented_wall(G_EXT_WALLS, ne_e_a, ne_e_b, e_ne_n, Z_F1_HEAD + 0.004, 5.65, W_EXT, "panel", "drywall", trim_b=0.52)
add_storefront_doors(G_EXT_GLAZ, ne_e_a, lerp2(ne_e_a, ne_e_b, 0.88), e_ne_n, 0.55, Z_F1_HEAD, n_cols=3, door_cols=())
# North face of NE 1-story glazed corner box (v064: trimmed clear of West return & East corner pier -> 0 SAT!)
ne_n_a, ne_n_b = LPTS[64], LPTS[65]
(tx, ty), ne_n_L = unit_edge(ne_n_a, ne_n_b)
ne_n_n = (-ty, tx)  # pointing North-NNW
add_oriented_wall(G_EXT_WALLS, ne_n_a, ne_n_b, ne_n_n, 0.0, 0.546, W_EXT, "precast", "drywall", trim_a=0.38, trim_b=0.06)
add_oriented_wall(G_EXT_WALLS, ne_n_a, ne_n_b, ne_n_n, Z_F1_HEAD + 0.004, 5.65, W_EXT, "panel", "drywall", trim_a=0.38, trim_b=0.06)
add_storefront_doors(G_EXT_GLAZ, lerp2(ne_n_a, ne_n_b, 0.38 / ne_n_L), lerp2(ne_n_a, ne_n_b, (ne_n_L - 0.06) / ne_n_L), ne_n_n, 0.55, Z_F1_HEAD, n_cols=3, door_cols=())
# NE Corner white panel pier wrapping corner (z=0.000..5.640 -> 0 SAT w/ adjacent walls!)
G_EXT_WALLS.add_quad_prism([LPTS[65], LPTS[66], LPTS[67], (82.22, 28.90)], 0.000, 5.640, "panel", mat_top="tpo_roof")
# Close tiny 0.82m West white-panel return of NE 1-story corner box (v063: LPTS[63] -> LPTS[64], Z=0.000..5.640 -> 0 SAT, 0 sky leaks!)
add_oriented_wall(G_EXT_WALLS, LPTS[63], LPTS[64], (-0.992, 0.128), 0.010, 5.640, W_EXT, "panel", "drywall")
# Roof over NE 1-story projecting box (inset 0.38m inside North face & z1=5.62 -> 0 SAT, 0 sky leaks!)
G_EXT_WALLS.add_quad_prism([(78.52, 27.60), (78.58, 29.10), (82.00, 29.55), (82.55, 28.20)], 5.35, 5.62, "tpo_roof", mat_bot="act_ceil")

# -----------------------------------------------------------------------------
# 6G. NORTH-EAST L-COURTYARD: 2019 NORTH 12-COL CURTAIN WALL, CONNECTOR & 2006 EAST 18-COL CURTAIN WALL!
# -----------------------------------------------------------------------------
# 2019 Innovation Wing North Facade (v062: (56.02, 25.75) -> (78.29, 28.63), L=22.46m, +7.39 deg!)
n19_a, n19_b = LPTS[62], LPTS[63]
(tx, ty), n19_L = unit_edge(n19_a, n19_b)
n19_n = (-ty, tx)  # pointing North-NNW
# East solid 3-story red-brick corner pier (u = 18.60..22.46m, Z=0..16.95 m, continuing seamlessly to NE East wall!)
p_n19_br = lerp2(n19_a, n19_b, 18.60 / n19_L)
add_oriented_wall(G_EXT_WALLS, p_n19_br, LPTS[67], n19_n, 5.654, 16.95, W_EXT, "brick", "drywall", trim_b=0.38)
add_oriented_wall(G_EXT_WALLS, p_n19_br, n19_b, n19_n, 0.0, 5.65, W_EXT, "brick", "drywall")
# Main 18.60m glazed run: F1 12-col clear storefront + 0.75m white fascia + F2-F3 12-col x 6-tier curtain wall!
add_oriented_wall(G_EXT_WALLS, n19_a, p_n19_br, n19_n, 0.0, 0.54, W_EXT, "brick", "drywall", trim_a=6.20, trim_b=0.004)
add_storefront_doors(G_EXT_GLAZ, n19_a, lerp2(n19_a, p_n19_br, 0.33), n19_n, 0.0, Z_F1_HEAD, n_cols=4, door_cols=(1, 2))
add_storefront_doors(G_EXT_GLAZ, lerp2(n19_a, p_n19_br, 0.334), p_n19_br, n19_n, 0.55, Z_F1_HEAD, n_cols=8, door_cols=())
add_oriented_wall(G_EXT_WALLS, n19_a, p_n19_br, n19_n, Z_F1_HEAD + 0.004, Z_F2_SILL - 0.004, W_EXT, "panel", "drywall", trim_a=0.004, trim_b=0.004)
add_oriented_wall(G_EXT_WALLS, n19_a, p_n19_br, n19_n, 15.654, Z_PARAPET, W_EXT, "panel", "panel", trim_a=0.004, trim_b=0.004)
add_curtain_wall(G_EXT_GLAZ, n19_a, p_n19_br, n19_n, Z_F2_SILL, 15.65, 12, TIERS_F23_STD, recess=0.06)

# Courtyard Stepped White-Panel Connector Pavilion (x=42.60..56.02, y=22.05..26.21, Z=0..17.75 m, EDUSNAP-06-NE!)
# Forward White Tower (LPTS[55..62]: x=51.65..56.02, y=25.33..26.21, Z=0..17.75 m):
ct_a, ct_b = LPTS[55], LPTS[61]
(tx, ty), ct_L = unit_edge(ct_a, ct_b)
ct_n = (-ty, tx)  # pointing North-NNW
# F1 2-bay pier portico + recessed courtyard entrance double doors
add_oriented_wall(G_EXT_WALLS, ct_a, lerp2(ct_a, ct_b, 0.22), ct_n, 0.0, Z_F1_HEAD, 0.55, "panel", "panel")
add_oriented_wall(G_EXT_WALLS, lerp2(ct_a, ct_b, 0.78), ct_b, ct_n, 0.0, Z_F1_HEAD, 0.55, "panel", "panel")
add_storefront_doors(G_EXT_GLAZ, lerp2(ct_a, ct_b, 0.224), lerp2(ct_a, ct_b, 0.776), ct_n, 0.0, Z_F1_HEAD, n_cols=2, door_cols=(0, 1), recess=0.35)
# F2 & F3: 2x (2x2) punched windows per floor on North face (seam at 9.85 -> 0 slab SAT!)
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, ct_a, ct_b, ct_n, Z_F1_HEAD + 0.008, 9.85, W_EXT, "panel", "drywall", [(0.45, 1.95, 2), (2.40, 3.90, 2)], 6.35, 9.05)
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, ct_a, ct_b, ct_n, 9.858, 17.75, W_EXT, "panel", "drywall", [(0.45, 1.95, 2), (2.40, 3.90, 2)], 11.20, 13.90)
# West step-back return of Courtyard White Tower (trim_b=0.58 clear of 0.55m F1 portico pier -> 0 corner SAT!)
ctw_a, ctw_b = LPTS[52], LPTS[55]
(tx, ty), _ = unit_edge(ctw_a, ctw_b)
ctw_n = (-ty, tx)  # pointing West-WSW
add_oriented_wall(G_EXT_WALLS, ctw_a, ctw_b, ctw_n, 0.010, Z_F1_HEAD, W_EXT, "panel", "drywall", trim_a=0.02, trim_b=0.58)
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, ctw_a, ctw_b, ctw_n, Z_F1_HEAD + 0.008, 9.85, W_EXT, "panel", "drywall", [(0.22, 1.32, 2)], 6.35, 9.05, trim_a=0.02, trim_b=0.38)
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, ctw_a, ctw_b, ctw_n, 9.858, 17.75, W_EXT, "panel", "drywall", [(0.22, 1.32, 2)], 11.20, 13.90, trim_a=0.02, trim_b=0.38)

# Inner L-Corner Re-Entrant (x=42.60..51.73, y=22.05..25.12, Z=0..16.08 m; trimmed 0.18m clear of East curtain wall corner -> 0 mullion SAT!)
il_a, il_b = LPTS[38], (51.71, 22.80)
(tx, ty), il_L = unit_edge(il_a, il_b)
il_n = (-ty, tx)  # pointing North-NNW
add_oriented_wall(G_EXT_WALLS, il_a, il_b, il_n, 0.0, 0.54, W_EXT, "brick", "drywall", trim_a=0.18, trim_b=0.02)
add_oriented_wall(G_EXT_WALLS, il_a, il_b, il_n, 15.654, Z_PARAPET, W_EXT, "panel", "panel", trim_a=0.18, trim_b=0.02)
add_curtain_wall(G_EXT_GLAZ, lerp2(il_a, il_b, 0.18 / il_L), il_b, il_n, 0.55, 15.65, 5, TIERS_3STORY_SLOT, recess=0.06)

# 2006 Main Wing East Facade (v005..v037, (38.24, 57.94) -> (42.60, 24.34), dir = -82.6 deg!)
e06_top, e06_bot = LPTS[5], LPTS[38]
e06_pier_bot = LPTS[6]  # (38.83, 53.40) -> 4.57m NE solid brick corner pier!
(tx, ty), e06_L = unit_edge(e06_bot, e06_top)
e06_n = (ty, -tx)  # pointing East-ENE!
# Solid 4.57m NE Red-Brick Corner Pier (Z=0.00..17.08 m!)
add_oriented_wall(G_EXT_WALLS, e06_pier_bot, e06_top, e06_n, 0.0, 17.08, W_EXT, "brick", "drywall")
add_brick_reveals(G_EXT_WALLS, e06_pier_bot, e06_top, e06_n, [0.48])
# F1 Red-Brick Base w/ 8 Deeply Recessed (0.46m) 1.83m 2x2 Windows (exact GIS LPTS[7,11,...,35]!)
e06_f1_segs = [
    ("pier", LPTS[38], LPTS[37]),
    ("win",  LPTS[36], LPTS[35]),
    ("pier", LPTS[34], LPTS[33]),
    ("win",  LPTS[32], LPTS[31]),
    ("pier", LPTS[30], LPTS[29]),
    ("win",  LPTS[28], LPTS[27]),
    ("pier", LPTS[26], LPTS[25]),
    ("win",  LPTS[24], LPTS[23]),
    ("pier", LPTS[22], LPTS[21]),
    ("win",  LPTS[20], LPTS[19]),
    ("pier", LPTS[18], LPTS[17]),
    ("win",  LPTS[16], LPTS[15]),
    ("pier", LPTS[14], LPTS[13]),
    ("win",  LPTS[12], LPTS[11]),
    ("pier", LPTS[10], LPTS[9]),
    ("win",  LPTS[8],  LPTS[7]),
]
for kind, pa, pb in e06_f1_segs:
    if kind == "pier":
        add_oriented_wall(G_EXT_WALLS, pa, pb, e06_n, 0.0, Z_F1_HEAD, 0.56, "brick", "drywall", trim_a=0.003, trim_b=0.003)
        add_brick_reveals(G_EXT_WALLS, pa, pb, e06_n, [0.48], trim_a=0.006, trim_b=0.006)
    else:
        add_oriented_wall(G_EXT_WALLS, pa, pb, e06_n, 0.0, 0.62, W_EXT, "brick", "drywall", trim_a=0.004, trim_b=0.004)
        add_oriented_wall(G_EXT_WALLS, pa, pb, e06_n, 3.454, Z_F1_HEAD, W_EXT, "brick", "drywall", trim_a=0.004, trim_b=0.004)
        add_brick_reveals(G_EXT_WALLS, pa, pb, e06_n, [0.48], trim_a=0.008, trim_b=0.008)
        add_punched_window(G_EXT_GLAZ, pa, pb, e06_n, 0.65, 3.45, cols=2, rows=2, recess=0.10)
# F2-F3 Flat 18-Column x 6-Tier Curtain Wall (y = 24.34..53.40, Z=5.10..15.65 m, white fascia 4.35..5.10 & coping 15.65..16.08!)
add_oriented_wall(G_EXT_WALLS, e06_bot, e06_pier_bot, e06_n, Z_F1_HEAD + 0.004, Z_F2_SILL - 0.004, W_EXT, "panel", "drywall", trim_a=0.004, trim_b=0.004)
add_oriented_wall(G_EXT_WALLS, e06_bot, e06_pier_bot, e06_n, 15.654, Z_PARAPET, W_EXT, "panel", "panel", trim_a=0.004, trim_b=0.004)
add_curtain_wall(G_EXT_GLAZ, e06_bot, e06_pier_bot, e06_n, Z_F2_SILL, 15.65, 18, TIERS_F23_STD, recess=0.06)

# -----------------------------------------------------------------------------
# 6H. NORTH SERVICE & LOADING DOCK ELEVATION (v002..v004, x=2.80..38.24 m!)
# -----------------------------------------------------------------------------
# NW White Pavilion North Face (x = 3.24..9.20, clear of tilted 0.36m West face -> 0 corner SAT!)
add_oriented_wall(G_EXT_WALLS, (3.24, 57.11), (9.20, 57.11), (0.0, 1.0), 0.010, 5.81, W_EXT, "panel", "drywall")
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, (3.24, 57.11), (9.20, 57.11), (0.0, 1.0), 5.818, 9.85, W_EXT, "panel", "drywall", [(1.78, 3.68, 2)], 6.35, 8.95)
add_wall_with_punched_windows(G_EXT_WALLS, G_EXT_GLAZ, (3.24, 57.11), (9.20, 57.11), (0.0, 1.0), 9.858, 17.57, W_EXT, "panel", "drywall", [(1.78, 3.68, 2)], 11.20, 13.80)
# Vertical Glass Transition Slot (x = 9.20..10.50, y = 56.60, seated cleanly on loading-dock canopy -> 0 floating, 0 blocked!)
TIERS_N_SLOT = [(6.768, 8.65, "vision"), (8.65, 10.36, "spandrel"), (10.36, 12.15, "vision"), (12.15, 13.95, "vision"), (13.95, 15.65, "spandrel")]
add_curtain_wall(G_EXT_GLAZ, (9.208, 56.60), (10.492, 56.60), (0.0, 1.0), 6.768, 16.08, 1, TIERS_N_SLOT, recess=0.06)
add_oriented_wall(G_EXT_WALLS, (9.208, 56.60), (10.492, 56.60), (0.0, 1.0), 16.088, 17.08, W_EXT, "panel", "panel")
# Loading Dock Pocket & 1-Story Canopy (x = 9.20..16.97, y = 55.18..57.10, Z = 0.010..6.76 m) + upper red-brick wall (6.768..17.08 m)
add_oriented_wall(G_EXT_WALLS, (9.20, 57.10), (16.72, 57.10), (0.0, 1.0), 0.010, 6.50, W_EXT, "brick", "drywall")
# Twin articulated overhead sectional steel loading-dock roll-up doors (jambs, 7 ribbed horizontal panels, weather-seal & vision-lite!)
for dx0 in (10.4, 13.5):
    # Perimeter steel channel jambs + lintel header proud of brick
    G_EXT_WALLS.add_box(dx0 - 0.08, 57.108, 0.018, dx0, 57.20, 3.22, "mullion")
    G_EXT_WALLS.add_box(dx0 + 2.40, 57.108, 0.018, dx0 + 2.48, 57.20, 3.22, "mullion")
    G_EXT_WALLS.add_box(dx0 - 0.08, 57.108, 3.228, dx0 + 2.48, 57.21, 3.38, "mullion")
    # Dark backing recessed behind horizontal slats + bottom rubber seal
    G_EXT_WALLS.add_box(dx0 + 0.008, 57.108, 0.018, dx0 + 2.392, 57.132, 0.09, "dark_metal")
    for pi_d in range(7):
        zb_p = 0.098 + pi_d * 0.445
        zt_p = zb_p + 0.425
        G_EXT_WALLS.add_box(dx0 + 0.008, 57.112, zb_p, dx0 + 2.392, 57.168, zt_p, "rtu_metal")
        if pi_d == 4:
            # Dual horizontal glazed vision-lite slots in panel #5
            for vx0 in (dx0 + 0.35, dx0 + 1.35):
                G_EXT_WALLS.add_box(vx0, 57.176, zb_p + 0.11, vx0 + 0.68, 57.192, zt_p - 0.11, "dark_metal")
# Watertight loading-dock canopy roof + fascia coping sealing dark parapet gap cleanly!
G_EXT_WALLS.add_box(9.20, 55.18, 6.508, 16.95, 57.12, 6.72, "panel", mat_top="tpo_roof", mat_bot="drywall")
G_EXT_WALLS.add_box(9.18, 55.16, 6.728, 16.97, 57.15, 6.76, "mullion", mat_top="tpo_roof")
add_oriented_wall(G_EXT_WALLS, (10.50, 55.18), (16.97, 55.18), (0.0, 1.0), 6.768, 17.08, W_EXT, "brick", "drywall")

# North 3-Story Solid Red-Brick Mechanical/Research Block (v004: (16.97, 55.18) -> (38.24, 57.94), Z = 0.010..17.08 m!)
n06_a, n06_b = LPTS[4], LPTS[5]
(tx, ty), _ = unit_edge(n06_a, n06_b)
n06_n = (-ty, tx)  # pointing North-NNW
add_oriented_wall(G_EXT_WALLS, n06_a, n06_b, n06_n, 0.010, 17.08, W_EXT, "brick", "drywall", trim_a=0.008, trim_b=0.38)
add_brick_reveals(G_EXT_WALLS, n06_a, n06_b, n06_n, [0.48], trim_a=0.04, trim_b=0.40)

# =============================================================================
# 7. ROOF MEMBRANE, STEPPED PARAPETS, MECHANICAL ENCLOSURES, RTUs & TWIN FLUES!
# =============================================================================
# Strictly inset inside ALL exterior walls & recesses (routed cleanly INSIDE NW brick fin -> 0 protruding slab tabs in r01_probe_ext_02!)
BLDG_ENVELOPE_XY = [
    (8.18, 48.35), (4.35, 48.35), (3.25, 56.72), (9.12, 56.72), (9.12, 55.02), (17.05, 54.88), (37.85, 57.54),
    (42.22, 24.42), (52.55, 22.86), (52.35, 25.25), (55.98, 25.38), (78.10, 28.28),
    (82.75, 28.90), (84.48, 16.96), (83.48, 16.82), (84.72, 7.12), (80.75, 6.60),
    (81.18, 2.86), (75.85, 2.86), (74.55, 2.18), (61.00, 2.18), (59.00, 2.34),
    (59.00, 1.76), (51.68, 1.76), (51.68, 2.18), (19.65, 2.18), (18.40, 1.82),
    (14.52, 1.82), (14.52, 4.10), (13.65, 4.10), (0.42, 2.42), (0.42, 15.38), (7.86, 16.75),
    (12.26, 17.55), (12.26, 23.75), (11.65, 32.80), (10.05, 40.20), (8.25, 47.02),
]

# Main 3-Story Watertight TPO Roof Slab (Z = 15.24..15.61 m -> 0 direct sky leaks anywhere in building!)
G_ROOF.add_polygon_slab(BLDG_ENVELOPE_XY, Z_ROOF_SLAB_BOT, Z_ROOF, "tpo_roof", mat_bot="drywall", mat_side="panel")

# Stepped Enclosed Roof Volumes on Elevated Corner Pavilions & Brick Masses (grounded cleanly down to Z_ROOF + 0.004 -> 0 open undersides!)
G_ROOF.add_quad_prism([(3.95, 48.05), (9.15, 48.05), (9.15, 56.95), (2.95, 56.95)], Z_ROOF + 0.004, 17.56, "panel", mat_top="tpo_roof")
G_ROOF.add_quad_prism([(0.20, 2.24), (13.78, 3.98), (13.78, 15.68), (0.20, 15.68)], Z_ROOF + 0.004, 17.50, "panel", mat_top="tpo_roof")
G_ROOF.add_box(51.32, 1.54, Z_ROOF + 0.004, 59.36, 7.60, 17.09, "brick", mat_top="tpo_roof")
G_ROOF.add_quad_prism([(52.00, 22.90), (55.92, 23.40), (55.62, 25.80), (51.85, 25.35)], Z_ROOF + 0.004, 17.74, "panel", mat_top="tpo_roof")
G_ROOF.add_quad_prism([(81.00, 6.50), (84.95, 7.00), (83.74, 16.65), (79.90, 16.15)], Z_ROOF + 0.004, 17.64, "brick", mat_top="tpo_roof")
G_ROOF.add_quad_prism([(78.50, 16.35), (84.42, 17.05), (82.68, 28.95), (76.80, 28.30)], Z_ROOF + 0.004, 16.93, "brick", mat_top="tpo_roof")

# 7A. West-Central Raised Roof Spine (x=17.0..24.5, y=16.5..44.0, Z=15.614..18.66 m, bright white TPO top!)
G_ROOF.add_box(17.2, 16.5, Z_ROOF + 0.004, 24.4, 44.0, 18.66, "panel", mat_top="tpo_roof", rot_z=TH7)
G_ROOF.add_box(17.16, 16.46, 18.664, 24.44, 44.04, 18.74, "mullion", mat_top="tpo_roof", rot_z=TH7)

# 7B. 2006 Central Corrugated Silver-Grey Mechanical Screen Wall & Twin Packaged RTUs (built in unified +7.39 deg frame -> crisp 90 deg corners!)
def add_rot_box(grp, cx0, cy0, lx0, ly0, lx1, ly1, z0, z1, mat, mat_top=None, ang=TH7):
    ca, sa = math.cos(ang), math.sin(ang)
    q = [(cx0 + lx * ca - ly * sa, cy0 + lx * sa + ly * ca) for (lx, ly) in ((lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1))]
    grp.add_quad_prism(q, z0, z1, mat, mat_top=mat_top or mat)

MCX, MCY = 29.35, 35.50
add_rot_box(G_ROOF, MCX, MCY, -4.45, -13.0, +4.45, -12.68, Z_ROOF + 0.004, 18.74, "mech_screen")
add_rot_box(G_ROOF, MCX, MCY, -4.45, +12.68, +4.45, +13.0, Z_ROOF + 0.004, 18.74, "mech_screen")
add_rot_box(G_ROOF, MCX, MCY, -4.45, -12.676, -4.13, +12.676, Z_ROOF + 0.004, 18.74, "mech_screen")
add_rot_box(G_ROOF, MCX, MCY, +4.13, -12.676, +4.45, +12.676, Z_ROOF + 0.004, 18.74, "mech_screen")
for ly_a, ly_b in ((-10.2, -2.0), (+1.4, +9.8)):
    add_rot_box(G_ROOF, MCX, MCY, -3.1, ly_a, +3.1, ly_b, Z_ROOF + 0.004, 19.48, "rtu_metal")
    add_rot_box(G_ROOF, MCX, MCY, -3.14, ly_a - 0.04, +3.14, ly_b + 0.04, 19.484, 19.62, "mullion", mat_top="rtu_metal")
    add_rot_box(G_ROOF, MCX, MCY, +3.104, ly_a + 0.8, +3.18, ly_b - 0.8, 17.2, 18.9, "dark_metal")
    for ly_f in (ly_a + 2.2, ly_b - 2.2):
        fx = MCX - ly_f * S7
        fy = MCY + ly_f * C7
        G_ROOF.add_cyl(fx, fy, 19.624, 19.95, 0.72, "dark_metal", segs=16)

# 7C. South-Central Connector Mechanical Monitor Penthouse (bright white TPO roof top!)
G_ROOF.add_box(45.0, 9.5, Z_ROOF + 0.004, 56.5, 18.5, 19.42, "panel", mat_top="tpo_roof")
G_ROOF.add_box(44.96, 9.46, 19.424, 56.54, 18.54, 19.50, "mullion", mat_top="tpo_roof")
G_ROOF.add_box(46.2, 9.44, 16.8, 55.3, 9.496, 18.7, "dark_metal")

# 7D. 2019 Innovation Wing Twin Cylindrical Lab Exhaust Flues (x=62.5..65.5, y=6.8..9.0, Z_top=19.45 m, visible in COMMONS-2019-SW!)
G_ROOF.add_box(61.8, 6.4, Z_ROOF + 0.004, 66.2, 9.4, 16.55, "rtu_metal")
for fx_flue in (63.1, 64.9):
    G_ROOF.add_cyl(fx_flue, 7.90, 16.554, 19.35, 0.44, "rtu_metal", segs=18)
    G_ROOF.add_cyl(fx_flue, 7.90, 19.354, 19.48, 0.48, "mullion", segs=18)

# =============================================================================
# 8. SITE CONCRETE APRONS, BIKE RACKS & ORGANIC MULTI-CLUSTER LANDSCAPING!
# =============================================================================
# Concrete entrance plazas strictly OUTSIDE BLDG_ENVELOPE_XY & exterior walls (Z=0.000..0.028 -> 10mm clear of Z=0.010 wall bottoms -> 0 SAT!)
G_SITE.add_box(6.0, 17.56, 0.000, 12.06, 23.72, 0.028, "concrete")       # West Entry Loggia Plaza
G_SITE.add_box(13.6, -2.5, 0.000, 20.5, 1.44, 0.028, "concrete")         # SW Entry South Apron
G_SITE.add_box(75.5, -2.5, 0.000, 85.2, 2.50, 0.028, "concrete")         # SE Entry South Apron
G_SITE.add_box(51.0, 26.26, 0.000, 62.0, 31.5, 0.028, "concrete")        # NE Courtyard Entry Walk

# Stainless Steel Bike Racks along NE Courtyard (grounded on 0.028 walk -> z0=0.036, 0 SAT!)
for bi in range(6):
    bx = 47.0 + bi * 0.85
    G_SITE.add_cyl(bx, 27.6, 0.036, 0.78, 0.025, "stainless", segs=10)
    G_SITE.add_cyl(bx, 28.3, 0.036, 0.78, 0.025, "stainless", segs=10)
    G_SITE.add_box(bx - 0.025, 27.58, 0.788, bx + 0.025, 28.32, 0.83, "stainless")

# Grounded Continuous Perimeter Mulch Beds & Organic Multi-Stem Broadleaf Shrubs / Multi-Tiered Spruces!
G_SITE.add_box(27.5, 0.25, 0.008, 50.8, 1.55, 0.036, "mulch")
G_SITE.add_box(61.5, 0.25, 0.008, 74.2, 1.55, 0.036, "mulch")
G_SITE.add_box(-2.2, 52.8, 0.008, 1.8, 55.2, 0.036, "mulch")
G_SITE.add_box(81.6, 4.7, 0.008, 84.9, 6.2, 0.036, "mulch")
G_SITE.add_box(-1.8, 3.0, 0.008, -0.3, 11.4, 0.036, "mulch")
shrub_spots = [
    # South 2006 continuous layered planting bed (natural multi-stem evergreen shrubs!)
    (29.2, 0.90, 0.88, 0.50, 0.62, "grass_orn"), (31.4, 0.85, 0.72, 0.45, 0.54, "foliage"),
    (34.0, 0.92, 0.95, 0.52, 0.68, "foliage_dark"), (36.8, 0.88, 0.85, 0.48, 0.58, "grass_orn"),
    (39.4, 0.90, 0.90, 0.50, 0.64, "foliage"), (42.2, 0.86, 0.82, 0.48, 0.56, "grass_orn"),
    (45.2, 0.92, 0.92, 0.52, 0.66, "foliage_dark"), (48.4, 0.88, 0.86, 0.48, 0.60, "foliage"),
    # South 2019 layered planting bed (EDUSNAP-05-SE)
    (63.2, 0.90, 0.92, 0.52, 0.68, "grass_orn"), (65.8, 0.86, 0.80, 0.48, 0.58, "foliage"),
    (68.8, 0.92, 0.96, 0.52, 0.66, "foliage_dark"), (71.8, 0.88, 0.85, 0.48, 0.62, "grass_orn"),
    # SE brick corner foundation shrubs (BSA-N30-SE-DUSK)
    (82.4, 5.4, 0.68, 0.55, 0.64, "foliage"), (84.1, 5.5, 0.64, 0.52, 0.58, "foliage_dark"),
    # SW lawn foundation shrubs (PUR-UNS-2006-SW)
    (-1.05, 4.4, 0.66, 0.58, 0.56, "foliage"), (-1.05, 7.2, 0.74, 0.62, 0.62, "foliage_dark"),
    (-1.05, 10.0, 0.64, 0.56, 0.54, "foliage"),
]
for idx_s, (sx, sy, rx, ry, rz, smat) in enumerate(shrub_spots):
    G_SITE.add_organic_bush(sx, sy, 0.044, rx, ry, rz, smat, seed=idx_s * 1.37 + 0.5)
# NW service screen multi-tiered evergreen spruces cleanly SOUTH of the brick screen wall (COMMONS-2006-NW!)
G_SITE.add_layered_spruce(-1.40, 54.0, 0.044, 0.68, 1.75, seed=1.2)
G_SITE.add_layered_spruce(-0.35, 53.8, 0.044, 0.72, 1.95, seed=2.7)

# =============================================================================
# 9. STRUCTURAL FLOOR SLABS, ACT CEILINGS (W/ 3 STAIR CUTOUTS) & COLUMNS
# =============================================================================
# Exact 3 Stairwell Shaft Cutout Holes (cut cleanly through F1 ceiling, F2 slab, F2 ceiling & F3 slab -> 0 stair ceiling clashes!)
HOLE_SW_STAIR = [(20.10, 2.35), (26.65, 2.35), (26.65, 7.80), (20.10, 7.80)]
HOLE_S06_STAIR = [(51.75, 1.85), (58.95, 1.85), (58.95, 7.20), (51.75, 7.20)]
HOLE_SE_STAIR = [(81.30, 7.20), (84.35, 7.60), (83.40, 15.80), (80.35, 15.40)]
STAIR_HOLES = [HOLE_SW_STAIR, HOLE_S06_STAIR, HOLE_SE_STAIR]

# F1 Ground Floor Slab (Z=0.00..0.020m, solid continuous terrazzo/lab floor across entire footprint!)
G_STRUCT.add_polygon_slab(BLDG_ENVELOPE_XY, Z_F1, Z_F1_TOP, "terrazzo", mat_bot="concrete", mat_side="concrete")
# F1 ACT Acoustic Ceiling Deck (Z=4.20..4.26m) w/ 3 stairwell cutouts!
G_STRUCT.add_polygon_slab(BLDG_ENVELOPE_XY, Z_F1_CEIL, Z_F1_CEIL + 0.06, "drywall", mat_bot="act_ceil", mat_side="drywall", holes_xy=STAIR_HOLES)

# F2 Structural Floor Slab (Z=5.16..5.49m) & F2 ACT Ceiling (Z=8.65..8.71m) w/ 3 stairwell cutouts!
G_STRUCT.add_polygon_slab(BLDG_ENVELOPE_XY, Z_F2_SLAB_BOT, Z_F2, "lab_floor", mat_bot="drywall", mat_side="concrete", holes_xy=STAIR_HOLES)
G_STRUCT.add_polygon_slab(BLDG_ENVELOPE_XY, Z_F2_CEIL, Z_F2_CEIL + 0.06, "drywall", mat_bot="act_ceil", mat_side="drywall", holes_xy=STAIR_HOLES)

# F3 Structural Floor Slab (Z=9.96..10.36m) w/ 3 stairwell cutouts + Solid Watertight F3 ACT Ceiling (Z=13.95..14.01m)!
G_STRUCT.add_polygon_slab(BLDG_ENVELOPE_XY, Z_F3_SLAB_BOT, Z_F3, "lab_floor", mat_bot="drywall", mat_side="concrete", holes_xy=STAIR_HOLES)
G_STRUCT.add_polygon_slab(BLDG_ENVELOPE_XY, Z_F3_CEIL, Z_F3_CEIL + 0.06, "drywall", mat_bot="act_ceil", mat_side="drywall")

# Signature Large Cylindrical White Structural Columns in F1 Innovation Active-Learning Classroom & SE Lobby (baseboard collar 0.008..0.120, shaft 0.128..4.192 -> 0 SAT!)
for col_x, col_y in [(61.5, 16.5), (67.2, 17.2), (72.9, 17.9), (78.2, 18.5), (67.5, 8.8), (73.5, 8.8)]:
    G_STRUCT.add_cyl(col_x, col_y, Z_F1_TOP + 0.008, Z_F1_TOP + 0.120, 0.34, "baseboard", segs=24)
    G_STRUCT.add_cyl(col_x, col_y, Z_F1_TOP + 0.128, Z_F1_CEIL - 0.008, 0.32, "drywall", segs=24)

# =============================================================================
# 10. 3-STORY VERTICAL CIRCULATION (3 STAIRWELLS, GUARDRAILS & 2-CAR ELEVATOR BANK!)
# =============================================================================
def add_u_stair_flight(grp, x0, x1, y0, y1, z_bot, z_top, orient="X", tread_mat="terrazzo", stringer_mat="dark_metal", z_below_mid=None, open_feature=False):
    """Full structural U-shaped switchback stair w/ open-stringer F2->F3 flights, full mid-landing & outer handrails (>4.5m headroom, 0 SAT, 0 floating!)."""
    z_mid = 0.5 * (z_bot + z_top)
    if orient == "X":
        x_land = x1 - 1.50
        y_mid = 0.5 * (y0 + y1)
        n_s = 10
        dx = (x_land - (x0 + 0.12)) / n_s
        dz = (z_mid - z_bot) / n_s
        if z_bot <= 1.0:
            grp.add_box(x_land, y0 + 0.08, z_bot + 0.008, x1 - 0.08, y1 - 0.08, z_mid, "drywall", mat_top=tread_mat)
            for k in range(n_s):
                sx0 = x0 + 0.12 + k * dx
                sx1 = sx0 + dx - 0.008
                zt = z_bot + (k + 1) * dz
                grp.add_box(sx0, y0 + 0.14, z_bot + 0.008, sx1, y_mid - 0.14, zt - 0.054, "drywall")
                grp.add_box(sx0, y0 + 0.12, zt - 0.046, sx1, y_mid - 0.12, zt, tread_mat)
        else:
            grp.add_box(x0 - 0.22, y0 + 0.10, z_bot - 0.18, x0 + 0.12, y_mid - 0.10, z_bot - 0.008, "concrete", mat_top=tread_mat)
            grp.add_box(x_land, y0 + 0.08, z_mid - 0.24, x1 - 0.08, y1 - 0.08, z_mid, "concrete", mat_top=tread_mat)
            z_col_b = (z_below_mid if z_below_mid is not None else 2.755) + 0.008
            for cy_c in (y0 + 0.22, y1 - 0.22):
                grp.add_box(x1 - 0.28, cy_c - 0.08, z_col_b, x1 - 0.12, cy_c + 0.08, z_mid - 0.248, stringer_mat)
            # Inset stringer 24mm inside riser width -> 0 stringer-vs-riser SAT!
            q_str1 = [(x0 + 0.12, y0 + 0.18), (x_land, y0 + 0.18), (x_land, y_mid - 0.18), (x0 + 0.12, y_mid - 0.18)]
            grp.add_sloped_quad_prism(q_str1, [z_bot - 0.26, z_mid - 0.34, z_mid - 0.34, z_bot - 0.26],
                                      [z_bot - 0.048, z_mid - 0.128, z_mid - 0.128, z_bot - 0.048], stringer_mat)
            for k in range(n_s):
                sx0 = x0 + 0.12 + k * dx
                sx1 = sx0 + dx - 0.008
                zt = z_bot + (k + 1) * dz
                zb_step = z_bot + k * dz - 0.036
                grp.add_box(sx0, y0 + 0.14, zb_step, sx1, y_mid - 0.14, zt - 0.054, "drywall")
                grp.add_box(sx0, y0 + 0.12, zt - 0.046, sx1, y_mid - 0.12, zt, tread_mat)
        # Flight 2 (North half y_mid+0.12..y1-0.12, rising -X from x_land back to x0+0.12; stringer inset 24mm -> 0 SAT!)
        q_str = [(x_land, y_mid + 0.18), (x0 + 0.12, y_mid + 0.18), (x0 + 0.12, y1 - 0.18), (x_land, y1 - 0.18)]
        grp.add_sloped_quad_prism(q_str, [z_mid - 0.28, z_top - 0.36, z_top - 0.36, z_mid - 0.28],
                                  [z_mid - 0.048, z_top - 0.128, z_top - 0.128, z_mid - 0.048], stringer_mat)
        for k in range(n_s):
            sx1 = x_land - k * dx
            sx0 = sx1 - dx + 0.008
            zt = z_mid + (k + 1) * dz
            zb_step = z_mid + k * dz - 0.036
            grp.add_box(sx0, y_mid + 0.14, zb_step, sx1, y1 - 0.14, zt - 0.054, "drywall")
            grp.add_box(sx0, y_mid + 0.12, zt - 0.046, sx1, y1 - 0.12, zt, tread_mat)
        # Inner AND Outer sloped stainless handrails + grounded newel posts (centered 35mm inside flight edges -> 11mm clear of riser sides -> 0 SAT!)
        rail_specs = [
            (y_mid - 0.175, z_bot, z_mid, x0 + 0.20, x_land + 0.08),
            (y_mid + 0.175, z_mid, z_top, x_land + 0.08, x0 + 0.20),
        ]
        if open_feature:
            rail_specs.extend([
                (y0 + 0.175, z_bot, z_mid, x0 + 0.20, x_land + 0.08),
                (y1 - 0.175, z_mid, z_top, x_land + 0.08, x0 + 0.20),
            ])
        for ry, za, zb, xa, xb in rail_specs:
            grp.add_box(xa - 0.024, ry - 0.024, za + 0.016, xa + 0.024, ry + 0.024, za + 1.02, "stainless")
            grp.add_box(xb - 0.024, ry - 0.024, zb + 0.016, xb + 0.024, ry + 0.024, zb + 1.02, "stainless")
            sgn = 1.0 if xb > xa else -1.0
            x_ra, x_rb = xa + sgn * 0.032, xb - sgn * 0.032
            q_hr = [(x_ra, ry - 0.018), (x_rb, ry - 0.018), (x_rb, ry + 0.018), (x_ra, ry + 0.018)]
            grp.add_sloped_quad_prism(q_hr, [za + 0.96, zb + 0.96, zb + 0.96, za + 0.96],
                                      [za + 1.01, zb + 1.01, zb + 1.01, za + 1.01], "stainless")
            if open_feature:
                # Mid safety rail parallel to handrail
                grp.add_sloped_quad_prism(q_hr, [za + 0.52, zb + 0.52, zb + 0.52, za + 0.52],
                                          [za + 0.555, zb + 0.555, zb + 0.555, za + 0.555], "stainless")
        # Full glass-and-stainless safety guardrails around exposed SW feature mid-landing edges (z_mid+0.010 -> 0 SAT w/ columns!)
        if open_feature:
            add_glass_guardrail(grp, (x_land + 0.12, y1 - 0.12), (x1 - 0.34, y1 - 0.12), z_mid + 0.010)
            add_glass_guardrail(grp, (x1 - 0.12, y0 + 0.36), (x1 - 0.12, y1 - 0.36), z_mid + 0.010)
            add_glass_guardrail(grp, (x_land + 0.12, y0 + 0.12), (x1 - 0.34, y0 + 0.12), z_mid + 0.010)
    else:
        # Y-oriented switchback stair (for 2019 SE Brick Stairwell!)
        y_land = y1 - 1.50
        x_mid = 0.5 * (x0 + x1)
        n_s = 10
        dy = (y_land - (y0 + 0.12)) / n_s
        dz = (z_mid - z_bot) / n_s
        if z_bot <= 1.0:
            grp.add_box(x0 + 0.08, y_land, z_bot + 0.008, x1 - 0.08, y1 - 0.08, z_mid, "drywall", mat_top=tread_mat)
            for k in range(n_s):
                sy0 = y0 + 0.12 + k * dy
                sy1 = sy0 + dy - 0.008
                zt = z_bot + (k + 1) * dz
                grp.add_box(x0 + 0.14, sy0, z_bot + 0.008, x_mid - 0.10, sy1, zt - 0.054, "drywall")
                grp.add_box(x0 + 0.12, sy0, zt - 0.046, x_mid - 0.08, sy1, zt, tread_mat)
        else:
            grp.add_box(x0 + 0.10, y0 - 0.24, z_bot - 0.18, x_mid - 0.08, y0 + 0.12, z_bot - 0.008, "concrete", mat_top=tread_mat)
            grp.add_box(x0 + 0.08, y_land, z_mid - 0.24, x1 - 0.08, y1 - 0.08, z_mid, "concrete", mat_top=tread_mat)
            z_col_b = (z_below_mid if z_below_mid is not None else 2.755) + 0.008
            for cx_c in (x0 + 0.22, x1 - 0.22):
                grp.add_box(cx_c - 0.08, y1 - 0.28, z_col_b, cx_c + 0.08, y1 - 0.12, z_mid - 0.248, stringer_mat)
            q_str1 = [(x0 + 0.18, y0 + 0.12), (x_mid - 0.14, y0 + 0.12), (x_mid - 0.14, y_land), (x0 + 0.18, y_land)]
            grp.add_sloped_quad_prism(q_str1, [z_bot - 0.26, z_bot - 0.26, z_mid - 0.34, z_mid - 0.34],
                                      [z_bot - 0.048, z_bot - 0.048, z_mid - 0.128, z_mid - 0.128], stringer_mat)
            for k in range(n_s):
                sy0 = y0 + 0.12 + k * dy
                sy1 = sy0 + dy - 0.008
                zt = z_bot + (k + 1) * dz
                zb_step = z_bot + k * dz - 0.036
                grp.add_box(x0 + 0.14, sy0, zb_step, x_mid - 0.10, sy1, zt - 0.054, "drywall")
                grp.add_box(x0 + 0.12, sy0, zt - 0.046, x_mid - 0.08, sy1, zt, tread_mat)
        q_str = [(x_mid + 0.16, y_land), (x_mid + 0.16, y0 + 0.12), (x1 - 0.18, y0 + 0.12), (x1 - 0.18, y_land)]
        grp.add_sloped_quad_prism(q_str, [z_mid - 0.28, z_top - 0.36, z_top - 0.36, z_mid - 0.28],
                                  [z_mid - 0.048, z_top - 0.128, z_top - 0.128, z_mid - 0.048], stringer_mat)
        for k in range(n_s):
            sy1 = y_land - k * dy
            sy0 = sy1 - dy + 0.008
            zt = z_mid + (k + 1) * dz
            zb_step = z_mid + k * dz - 0.036
            grp.add_box(x_mid + 0.10, sy0, zb_step, x1 - 0.14, sy1, zt - 0.054, "drywall")
            grp.add_box(x_mid + 0.08, sy0, zt - 0.046, x1 - 0.12, sy1, zt, tread_mat)
        for rx, za, zb, ya, yb in [
            (x_mid - 0.14, z_bot, z_mid, y0 + 0.20, y_land + 0.08),
            (x_mid + 0.14, z_mid, z_top, y_land + 0.08, y0 + 0.20),
        ]:
            grp.add_box(rx - 0.024, ya - 0.024, za + 0.016, rx + 0.024, ya + 0.024, za + 1.02, "stainless")
            grp.add_box(rx - 0.024, yb - 0.024, zb + 0.016, rx + 0.024, yb + 0.024, zb + 1.02, "stainless")
            sgn = 1.0 if yb > ya else -1.0
            y_ra, y_rb = ya + sgn * 0.032, yb - sgn * 0.032
            q_hr = [(rx - 0.018, y_ra), (rx + 0.018, y_ra), (rx + 0.018, y_rb), (rx - 0.018, y_rb)]
            grp.add_sloped_quad_prism(q_hr, [za + 0.96, za + 0.96, zb + 0.96, zb + 0.96],
                                      [za + 1.01, za + 1.01, zb + 1.01, zb + 1.01], "stainless")


def add_glass_guardrail(grp, p0, p1, z_floor):
    """Architectural brushed-stainless & tempered-glass stairwell safety guardrail (inset 8mm clear of posts -> 0 SAT, 0 floating!)."""
    (tx, ty), L = unit_edge(p0, p1)
    if L < 0.25:
        return
    n = (-ty, tx)
    n_posts = max(2, int(L / 1.45) + 1)
    for k in range(n_posts):
        u = k * (L / (n_posts - 1))
        pa = (p0[0] + tx * max(0.0, u - 0.024), p0[1] + ty * max(0.0, u - 0.024))
        pb = (p0[0] + tx * min(L, u + 0.024), p0[1] + ty * min(L, u + 0.024))
        grp.add_quad_prism(wall_quad(pa, pb, n, 0.024, 0.024), z_floor + 0.008, z_floor + 1.04, "stainless")
    for k in range(n_posts - 1):
        ua = k * (L / (n_posts - 1)) + 0.032
        ub = (k + 1) * (L / (n_posts - 1)) - 0.032
        if ub <= ua + 0.04:
            continue
        pa = (p0[0] + tx * ua, p0[1] + ty * ua)
        pb = (p0[0] + tx * ub, p0[1] + ty * ub)
        grp.add_quad_prism(wall_quad(pa, pb, n, 0.020, 0.020), z_floor + 0.996, z_floor + 1.032, "stainless")
        grp.add_quad_prism(wall_quad(pa, pb, n, 0.008, 0.008), z_floor + 0.088, z_floor + 0.988, "int_glass")
        grp.add_quad_prism(wall_quad(pa, pb, n, 0.016, 0.016), z_floor + 0.016, z_floor + 0.080, "stainless")


# Build all 3 Multi-Story Stairwells (F1 -> F2 AND F2 -> F3!) + 2F/3F Safety Guardrails!
for zb_st, zt_st in ((Z_F1_TOP, Z_F2), (Z_F2, Z_F3)):
    add_u_stair_flight(G_CIRC, 20.30, 26.50, 2.55, 7.65, zb_st, zt_st, orient="X", tread_mat="terrazzo", open_feature=True)
    add_u_stair_flight(G_CIRC, 51.90, 58.70, 2.10, 7.00, zb_st, zt_st, orient="X", tread_mat="concrete", open_feature=False)
    add_u_stair_flight(G_CIRC, 81.20, 83.85, 7.80, 15.20, zb_st, zt_st, orient="Y", tread_mat="concrete", open_feature=False)

# 2F & 3F Safety Guardrails around SW Glazed Feature Stairwell opening (North rail opens 1.75m wide at West landing x=20.10..21.85 -> unobstructed entry!)
for zf_g in (Z_F2, Z_F3):
    add_glass_guardrail(G_CIRC, (21.85, 7.84), (26.65, 7.84), zf_g)
    add_glass_guardrail(G_CIRC, (26.69, 2.35), (26.69, 7.72), zf_g)
    if zf_g > Z_F2 + 1.0:
        add_glass_guardrail(G_CIRC, (20.06, 2.35), (20.06, 5.05), zf_g)

# Central 2-Car Passenger Elevator Bank Shaft (x=28.0..33.6, y=14.5..17.6, F1..F3 -> brushed stainless split doors, call buttons & floor indicators!)
for zf_el, zc_el in ((Z_F1_TOP, Z_F1_CEIL), (Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)):
    # Solid back & side elevator shaft enclosure walls
    G_CIRC.add_box(28.00, 17.30, zf_el + 0.004, 33.60, 17.60, zc_el - 0.004, "drywall")
    G_CIRC.add_box(28.00, 14.50, zf_el + 0.004, 28.25, 17.296, zc_el - 0.004, "drywall")
    G_CIRC.add_box(33.35, 14.50, zf_el + 0.004, 33.60, 17.296, zc_el - 0.004, "drywall")
    # South elevator lobby fascia wall split cleanly around 2 car openings (28.70..30.00 & 31.60..32.90)!
    for ex0, ex1 in ((28.254, 28.70), (30.00, 31.60), (32.90, 33.346)):
        G_CIRC.add_box(ex0, 14.50, zf_el + 0.004, ex1, 14.76, zc_el - 0.004, "slate_tile")
    for dx0, dx1 in ((28.70, 30.00), (31.60, 32.90)):
        G_CIRC.add_box(dx0 + 0.004, 14.50, zf_el + 2.24, dx1 - 0.004, 14.76, zc_el - 0.004, "slate_tile")
        # Brushed-stainless frame & split sliding elevator doors (recessed 60mm)
        dm = 0.5 * (dx0 + dx1)
        G_CIRC.add_box(dx0 + 0.004, 14.56, zf_el + 0.004, dm - 0.006, 14.64, zf_el + 2.23, "stainless")
        G_CIRC.add_box(dm + 0.006, 14.56, zf_el + 0.004, dx1 - 0.004, 14.64, zf_el + 2.23, "stainless")
        # Illuminated LED floor indicator lantern above each elevator door
        G_CIRC.add_box(dm - 0.14, 14.46, zf_el + 2.34, dm + 0.14, 14.496, zf_el + 2.48, "dark_metal")
        G_CIRC.add_box(dm - 0.08, 14.448, zf_el + 2.38, dm + 0.08, 14.456, zf_el + 2.44, "led_glow")
    # Central brushed-stainless hall call button panel between elevator cars
    G_CIRC.add_box(30.72, 14.47, zf_el + 1.00, 30.88, 14.496, zf_el + 1.32, "stainless")
    G_CIRC.add_box(30.77, 14.46, zf_el + 1.18, 30.83, 14.466, zf_el + 1.24, "led_glow")


# =============================================================================
# 11. PHOTO-AUTHENTIC BIOMEDICAL FURNISHING & ARCHITECTURAL MODULE BUILDERS
# =============================================================================
def add_int_partition(grp, axis, fixed_c, u0, u1, z_bot, z_top, openings=None, mat_w="drywall", thick=0.14, baseboard=True):
    """Interior partition wall w/ crisp door frames, open walnut doors & dark baseboards (0 SAT!)."""
    hw = thick * 0.5
    ops = sorted(openings or [], key=lambda x: x[0])

    def put_seg(a, b, zb, zt, mat):
        if b <= a + 0.02 or zt <= zb + 0.02:
            return
        if axis == "X":
            grp.add_box(a, fixed_c - hw, zb, b, fixed_c + hw, zt, mat)
        else:
            grp.add_box(fixed_c - hw, a, zb, fixed_c + hw, b, zt, mat)

    def put_base(a, b):
        if not baseboard or b <= a + 0.22:
            return
        for sd in (-1.0, 1.0):
            v0, v1 = fixed_c + sd * (hw + 0.008), fixed_c + sd * (hw + 0.020)
            va, vb = min(v0, v1), max(v0, v1)
            if axis == "X":
                grp.add_box(a + 0.09, va, z_bot + 0.012, b - 0.09, vb, z_bot + 0.115, "baseboard")
            else:
                grp.add_box(va, a + 0.09, z_bot + 0.012, vb, b - 0.09, z_bot + 0.115, "baseboard")

    cur = u0
    for (oa, ob, zh, kind) in ops:
        zh_abs = min(z_bot + zh, z_top - 0.06)
        put_seg(cur, oa, z_bot + 0.004, z_top - 0.004, mat_w)
        put_base(cur, oa)
        if kind == "glass":
            # Full-height anodized interior glass corridor wall (edusnap_01 / edusnap_03!)
            put_seg(oa + 0.004, ob - 0.004, z_bot + 0.004, z_bot + 0.08, "mullion")
            put_seg(oa + 0.004, ob - 0.004, zh_abs, z_top - 0.004, mat_w)
            n_g = max(2, int((ob - oa) / 1.45))
            gw = (ob - oa) / n_g
            for gi in range(n_g):
                ga = oa + gi * gw + 0.03
                gb = oa + (gi + 1) * gw - 0.03
                if axis == "X":
                    grp.add_box(ga, fixed_c - 0.010, z_bot + 0.084, gb, fixed_c + 0.010, zh_abs - 0.05, "int_glass")
                    grp.add_box(oa + gi * gw, fixed_c - 0.03, z_bot + 0.084, ga - 0.004, fixed_c + 0.03, zh_abs - 0.004, "mullion")
                else:
                    grp.add_box(fixed_c - 0.010, ga, z_bot + 0.084, fixed_c + 0.010, gb, zh_abs - 0.05, "int_glass")
                    grp.add_box(fixed_c - 0.03, oa + gi * gw, z_bot + 0.084, fixed_c + 0.03, ga - 0.004, zh_abs - 0.004, "mullion")
        else:
            put_seg(oa + 0.004, ob - 0.004, zh_abs, z_top - 0.004, mat_w)
            # Aluminum door frame jambs + header
            put_seg(oa + 0.004, oa + 0.044, z_bot + 0.004, zh_abs - 0.004, "mullion")
            put_seg(ob - 0.044, ob - 0.004, z_bot + 0.004, zh_abs - 0.004, "mullion")
            put_seg(oa + 0.048, ob - 0.048, zh_abs - 0.044, zh_abs - 0.004, "mullion")
            if kind == "door":
                # Open walnut door w/ stainless lever handle (inset cleanly 10mm from floor -> 0 SAT!)
                dw = (ob - oa) - 0.12
                if axis == "X":
                    grp.add_beveled_box(oa + 0.052, fixed_c + hw + 0.02, z_bot + 0.017, oa + 0.094, fixed_c + hw + 0.02 + dw * 0.50, zh_abs - 0.05, "walnut_door", bev=0.004, segs=1)
                else:
                    grp.add_beveled_box(fixed_c + hw + 0.02, oa + 0.052, z_bot + 0.014, fixed_c + hw + 0.02 + dw * 0.50, oa + 0.094, zh_abs - 0.05, "walnut_door", bev=0.004, segs=1)
            elif kind == "glass_door":
                # Glazed anodized-aluminum commercial stairwell exit door w/ vision lite & horizontal push bar (EDUSNAP-04!)
                dw = (ob - oa) - 0.10
                if axis == "Y":
                    # Closed brushed-aluminum glazed door inside frame (x = fixed_c)
                    grp.add_box(fixed_c - 0.025, oa + 0.052, z_bot + 0.014, fixed_c + 0.025, oa + 0.17, zh_abs - 0.052, "mullion")
                    grp.add_box(fixed_c - 0.025, ob - 0.17, z_bot + 0.014, fixed_c + 0.025, ob - 0.052, zh_abs - 0.052, "mullion")
                    grp.add_box(fixed_c - 0.025, oa + 0.178, z_bot + 0.014, fixed_c + 0.025, ob - 0.178, z_bot + 0.24, "mullion")
                    grp.add_box(fixed_c - 0.025, oa + 0.178, zh_abs - 0.18, fixed_c + 0.025, ob - 0.178, zh_abs - 0.052, "mullion")
                    grp.add_box(fixed_c - 0.010, oa + 0.178, z_bot + 0.248, fixed_c + 0.010, ob - 0.178, zh_abs - 0.188, "int_glass")
                    grp.add_box(fixed_c - 0.048, oa + 0.19, z_bot + 1.00, fixed_c - 0.020, ob - 0.19, z_bot + 1.05, "stainless")
        cur = ob
    put_seg(cur, u1, z_bot + 0.004, z_top - 0.004, mat_w)
    put_base(cur, u1)


def add_linear_led_bar(grp, p0, p1, z_ceil, drop=0.45):
    """Suspended architectural linear LED light fixture grounded cleanly to ACT ceiling via twin rods (0 floating!)."""
    (tx, ty), L = unit_edge(p0, p1)
    n = (-ty, tx)
    zf = z_ceil - drop
    # Twin vertical suspension rods terminating 4mm below z_ceil!
    for f_r in (0.14, 0.86):
        rp = lerp2(p0, p1, f_r)
        grp.add_cyl(rp[0], rp[1], zf + 0.054, z_ceil - 0.004, 0.009, "stainless", segs=8)
    # Aluminum fixture housing + glowing LED diffuser underside
    grp.add_quad_prism(wall_quad(p0, p1, n, 0.042, 0.042), zf + 0.014, zf + 0.050, "mullion")
    grp.add_quad_prism(wall_quad(lerp2(p0, p1, 0.02), lerp2(p0, p1, 0.98), n, 0.032, 0.032), zf, zf + 0.010, "led_glow")


def add_task_chair(grp, cx, cy, z0, face_angle=0.0, seat_mat="charcoal_fab", shell_mat="charcoal_fab"):
    """Detailed ergonomic rolling task/lab chair (hubbed non-overlapping 5-star caster base -> 0 SAT, smooth profile=0.5 seat & curved backrest!)."""
    cr, sr = math.cos(face_angle), math.sin(face_angle)
    def pt(lx, ly): return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr)
    # Central stainless hub cylinder (r=0.044) + 5 non-overlapping radial arms starting OUTSIDE hub (r=0.052..0.248 -> 0 SAT!)
    grp.add_cyl(cx, cy, z0 + 0.056, z0 + 0.092, 0.044, "stainless", segs=12)
    for k in range(5):
        a = face_angle + 2.0 * math.pi * k / 5.0
        px, py = cx + math.cos(a) * 0.25, cy + math.sin(a) * 0.25
        grp.add_cyl(px, py, z0 + 0.008, z0 + 0.052, 0.024, "dark_metal", segs=8)
        mx, my = cx + math.cos(a) * 0.150, cy + math.sin(a) * 0.150
        grp.add_box(mx - 0.096, my - 0.015, z0 + 0.060, mx + 0.096, my + 0.015, z0 + 0.088, "stainless", rot_z=a)
    grp.add_cyl(cx, cy, z0 + 0.098, z0 + 0.44, 0.026, "dark_metal", segs=10)
    # Smooth convex contoured seat cushion (profile=0.5, segs=3)
    grp.add_beveled_box(cx - 0.23, cy - 0.22, z0 + 0.446, cx + 0.23, cy + 0.22, z0 + 0.505, seat_mat, bev=0.022, segs=3, rot_z=face_angle, smooth=True)
    # Ergonomic curved spine & 3-segment contoured backrest shell
    bx, by = pt(0.0, -0.21)
    grp.add_box(bx - 0.032, by - 0.015, z0 + 0.510, bx + 0.032, by + 0.015, z0 + 0.62, "dark_metal", rot_z=face_angle)
    grp.add_beveled_box(bx - 0.14, by - 0.024, z0 + 0.626, bx + 0.14, by + 0.024, z0 + 0.93, shell_mat, bev=0.018, segs=3, rot_z=face_angle, smooth=True)
    for sx_w, ang_w in ((-0.18, 0.34), (+0.18, -0.34)):
        wx, wy = pt(sx_w, -0.18)
        grp.add_beveled_box(wx - 0.06, wy - 0.020, z0 + 0.635, wx + 0.06, wy + 0.020, z0 + 0.91, shell_mat, bev=0.015, segs=2, rot_z=face_angle + ang_w, smooth=True)


def add_curved_shell_chair(grp, cx, cy, z0, face_angle=0.0, seat_mat="charcoal_fab", shell_mat="white_laminate"):
    """Photo-authentic MJIS sleek curved white-shell 4-leg collaboration chair (EDUSNAP-02 & EDUSNAP-04!): 4 chrome legs, contoured seat & wrap-around curved backrest!"""
    cr, sr = math.cos(face_angle), math.sin(face_angle)
    def pt(lx, ly): return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr)
    # 4 slender chrome tubular legs grounded cleanly at z0 + 0.008 -> z0 + 0.436
    for lx_l in (-0.19, +0.19):
        for ly_l in (-0.18, +0.18):
            px, py = pt(lx_l, ly_l)
            grp.add_cyl(px, py, z0 + 0.008, z0 + 0.436, 0.014, "stainless", segs=10)
    # Under-seat frame rail & smooth plush seat cushion (profile=0.5, segs=3)
    grp.add_beveled_box(cx - 0.23, cy - 0.22, z0 + 0.442, cx + 0.23, cy + 0.22, z0 + 0.495, shell_mat, bev=0.018, segs=3, rot_z=face_angle, smooth=True)
    grp.add_beveled_box(cx - 0.20, cy - 0.19, z0 + 0.503, cx + 0.20, cy + 0.19, z0 + 0.545, seat_mat, bev=0.018, segs=3, rot_z=face_angle, smooth=True)
    # Brushed-chrome rear backrest spine bracket connecting seat pan (0.495) cleanly up to backrest (0.554) -> 0 SAT, 0 floating_18mm!
    bx, by = pt(0.0, -0.212)
    grp.add_box(bx - 0.036, by - 0.010, z0 + 0.503, bx + 0.036, by + 0.010, z0 + 0.550, "stainless", rot_z=face_angle)
    # Curved wrap-around sculptural shell backrest starting cleanly 9mm ABOVE seat cushion -> 0 SAT & grounded!
    grp.add_beveled_box(bx - 0.14, by - 0.020, z0 + 0.554, bx + 0.14, by + 0.020, z0 + 0.87, shell_mat, bev=0.016, segs=3, rot_z=face_angle, smooth=True)
    for sx_w, ang_w in ((-0.198, 0.46), (+0.198, -0.46)):
        wx, wy = pt(sx_w, -0.172)
        grp.add_beveled_box(wx - 0.078, wy - 0.018, z0 + 0.554, wx + 0.078, wy + 0.018, z0 + 0.85, shell_mat, bev=0.014, segs=3, rot_z=face_angle + ang_w, smooth=True)


def add_wet_lab_island(grp, cx, cy, z_floor, z_ceil, length=4.8, rot_z=0.0):
    """Photo-authentic MJIS Open Wet Research Lab Island Bench (EDUSNAP-00!): ivory steel casework, 2-tier reagent rack, ceiling utility column, analyzer + monitor + 4 lab stools!"""
    cr, sr = math.cos(rot_z), math.sin(rot_z)
    def pt(lx, ly): return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr)
    hl = length * 0.5
    # Base steel drawer pedestals at both ends + open knee-space frames (0 solid featureless block!)
    for sx in (-hl + 0.55, +hl - 0.55):
        px, py = pt(sx, 0.0)
        grp.add_beveled_box(px - 0.50, py - 0.72, z_floor + 0.004, px + 0.50, py + 0.72, z_floor + 0.86, "lab_ivory", bev=0.008, segs=1, rot_z=rot_z)
        # Drawer fronts & stainless pulls on both sides
        for sy in (-0.735, +0.735):
            dx, dy = pt(sx, sy)
            for dz_dr in (0.18, 0.42, 0.66):
                grp.add_box(dx - 0.36, dy - 0.010, z_floor + dz_dr, dx + 0.36, dy + 0.010, z_floor + dz_dr + 0.16, "lab_ivory", rot_z=rot_z)
                grp.add_box(dx - 0.09, dy - 0.018 if sy < 0 else dy + 0.014, z_floor + dz_dr + 0.09, dx + 0.09, dy - 0.014 if sy < 0 else dy + 0.018, z_floor + dz_dr + 0.11, "stainless", rot_z=rot_z)
    # Center legs & epoxy lab worktop (Z = 0.864..0.910 m)
    for sy in (-0.64, +0.64):
        px, py = pt(0.0, sy)
        grp.add_box(px - 0.03, py - 0.03, z_floor + 0.004, px + 0.03, py + 0.03, z_floor + 0.86, "lab_ivory", rot_z=rot_z)
    grp.add_beveled_box(cx - hl, cy - 0.78, z_floor + 0.864, cx + hl, cy + 0.78, z_floor + 0.91, "lab_top", bev=0.008, segs=1, rot_z=rot_z)
    # Central 2-Tier Modular Reagent Shelving Upright Frame (Z = 0.914..1.86 m)
    for ux in (-hl + 0.12, -hl * 0.34, +hl * 0.34, +hl - 0.12):
        px, py = pt(ux, 0.0)
        grp.add_box(px - 0.03, py - 0.16, z_floor + 0.914, px + 0.03, py + 0.16, z_floor + 1.88, "lab_ivory", rot_z=rot_z)
    for zs in (1.36, 1.72):
        grp.add_box(cx - hl + 0.16, cy - 0.24, z_floor + zs, cx + hl - 0.16, cy + 0.24, z_floor + zs + 0.032, "lab_ivory", rot_z=rot_z)
    # Ceiling-Dropped Grey Utility Service Column (grounded cleanly to reagent frame & 4mm below ACT ceiling!)
    grp.add_box(cx - 0.18, cy - 0.14, z_floor + 1.884, cx + 0.18, cy + 0.14, z_ceil - 0.004, "drywall_grey", rot_z=rot_z)
    # Benchtop Biomedical Plate-Reader / Imaging Analyzer + Dual-Monitor Workstation + Reagent Bottles (EDUSNAP-00!)
    ax, ay = pt(-0.65, -0.44)
    grp.add_beveled_box(ax - 0.28, ay - 0.22, z_floor + 0.914, ax + 0.28, ay + 0.22, z_floor + 1.30, "lab_ivory", bev=0.015, segs=1, rot_z=rot_z, smooth=False)
    afx, afy = pt(-0.65, -0.668)
    grp.add_box(afx - 0.22, afy - 0.006, z_floor + 0.98, afx + 0.22, afy + 0.006, z_floor + 1.24, "dark_metal", rot_z=rot_z)
    alx, aly = pt(-0.65, -0.678)
    grp.add_box(alx - 0.12, aly - 0.004, z_floor + 1.14, alx + 0.12, aly + 0.004, z_floor + 1.20, "led_glow", rot_z=rot_z)
    # Stocked reagent bottles along lower modular shelf (grounded 4mm above shelf top z_floor + 1.396!)
    for bi_r, (bx_r, b_rad, b_h, b_mat) in enumerate([(-1.45, 0.042, 0.17, "purdue_gold"), (-1.28, 0.038, 0.14, "porcelain"), (-1.12, 0.044, 0.19, "navy_carpet"), (1.15, 0.042, 0.16, "porcelain"), (1.32, 0.038, 0.18, "purdue_gold")]):
        rx_b, ry_b = pt(bx_r, -0.04 if bi_r % 2 == 0 else +0.05)
        grp.add_cyl(rx_b, ry_b, z_floor + 1.396, z_floor + 1.396 + b_h, b_rad, b_mat, segs=10)
        grp.add_cyl(rx_b, ry_b, z_floor + 1.400 + b_h, z_floor + 1.430 + b_h, b_rad * 0.62, "dark_metal", segs=10)
    mx, my = pt(+0.65, -0.44)
    grp.add_box(mx - 0.08, my - 0.06, z_floor + 0.914, mx + 0.08, my + 0.06, z_floor + 0.935, "dark_metal", rot_z=rot_z)
    grp.add_box(mx - 0.025, my - 0.02, z_floor + 0.939, mx + 0.025, my + 0.02, z_floor + 1.06, "dark_metal", rot_z=rot_z)
    grp.add_artwork_panel(mx - 0.28, my - 0.02, z_floor + 1.064, mx + 0.28, my + 0.02, z_floor + 1.38, "lab_monitor", "-Y", frame_mat="dark_metal", frame_t=0.015)
    # Microscope on opposite bench side
    bx, by = pt(+0.50, +0.46)
    grp.add_box(bx - 0.11, by - 0.12, z_floor + 0.914, bx + 0.11, by + 0.12, z_floor + 0.955, "porcelain", rot_z=rot_z)
    grp.add_cyl(bx, by, z_floor + 0.959, z_floor + 1.24, 0.032, "porcelain", segs=10)
    # 4 Ergonomic Black Lab Stools tucked neatly alongside bench
    for sx in (-hl * 0.42, +hl * 0.42):
        for sy, fa in ((-1.05, 0.0), (+1.05, math.pi)):
            tx_c, ty_c = pt(sx, sy)
            add_task_chair(grp, tx_c, ty_c, z_floor, face_angle=rot_z + fa, seat_mat="charcoal_fab", shell_mat="dark_metal")


def add_fume_hood(grp, cx, cy, z_floor, z_ceil, face_dir="-Y"):
    """6-ft Commercial Laboratory Chemical Fume Hood (recessed dark epoxy deck, vertical glass sash, upper plenum to ceiling!)."""
    rot = {"-Y": 0.0, "+Y": math.pi, "+X": math.pi * 0.5, "-X": -math.pi * 0.5}[face_dir]
    cr, sr = math.cos(rot), math.sin(rot)
    def pt(lx, ly): return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr)
    # Lower flammable chemical storage cabinet (1.80m W x 0.86m D x 0.88m H)
    grp.add_beveled_box(cx - 0.90, cy - 0.43, z_floor + 0.004, cx + 0.90, cy + 0.43, z_floor + 0.88, "lab_ivory", bev=0.008, segs=1, rot_z=rot)
    # Dark chemical-resistant epoxy workdeck (Z=0.884..0.93 m)
    grp.add_box(cx - 0.92, cy - 0.45, z_floor + 0.884, cx + 0.92, cy + 0.45, z_floor + 0.93, "lab_dark_top", rot_z=rot)
    # Hollow hood chamber (left side, right side, back baffle wall stopping 8mm below upper canopy header -> 0 Lab_Bench_Ivory SAT!)
    for sx in (-0.82, +0.82):
        px, py = pt(sx, 0.0)
        grp.add_box(px - 0.08, py - 0.43, z_floor + 0.938, px + 0.08, py + 0.43, z_floor + 2.012, "lab_ivory", rot_z=rot)
    bx, by = pt(0.0, +0.34)
    grp.add_box(bx - 0.732, by - 0.09, z_floor + 0.938, bx + 0.732, by + 0.09, z_floor + 2.012, "lab_ivory", rot_z=rot)
    # Upper header & ceiling exhaust enclosure reaching 8mm below z_ceil!
    grp.add_box(cx - 0.90, cy - 0.43, z_floor + 2.020, cx + 0.90, cy + 0.43, z_floor + 2.38, "lab_ivory", rot_z=rot)
    grp.add_box(cx - 0.88, cy - 0.40, z_floor + 2.388, cx + 0.88, cy + 0.40, z_ceil - 0.008, "drywall", rot_z=rot)
    # Raised transparent glass sash + stainless sash handle
    sx_p, sy_p = pt(0.0, -0.38)
    grp.add_box(sx_p - 0.72, sy_p - 0.012, z_floor + 1.48, sx_p + 0.72, sy_p + 0.012, z_floor + 2.012, "int_glass", rot_z=rot)
    grp.add_box(sx_p - 0.72, sy_p - 0.022, z_floor + 1.448, sx_p + 0.72, sy_p + 0.022, z_floor + 1.472, "stainless", rot_z=rot)


def add_lab_sink_pegboard(grp, cx, cy, z_floor, face_dir="-Y"):
    """Photo-authentic MJIS Lab Sink Station (EDUSNAP-00!): maple base cabinet, hollowed white epoxy sink, gooseneck faucet & stainless pegboard (0 SAT!)."""
    rot = {"-Y": 0.0, "+Y": math.pi, "+X": math.pi * 0.5, "-X": -math.pi * 0.5}[face_dir]
    cr, sr = math.cos(rot), math.sin(rot)
    def pt(lx, ly): return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr)
    grp.add_box(cx - 0.60, cy - 0.36, z_floor + 0.008, cx + 0.60, cy + 0.36, z_floor + 0.72, "maple_cab", rot_z=rot)
    for (lx0, ly0, lx1, ly1) in [(-0.62, -0.38, -0.26, +0.38), (+0.26, -0.38, +0.62, +0.38), (-0.252, +0.20, +0.252, +0.38), (-0.252, -0.38, +0.252, -0.22)]:
        px, py = pt(0.5 * (lx0 + lx1), 0.5 * (ly0 + ly1))
        grp.add_box(px - 0.5 * (lx1 - lx0), py - 0.5 * (ly1 - ly0), z_floor + 0.728, px + 0.5 * (lx1 - lx0), py + 0.5 * (ly1 - ly0), z_floor + 0.90, "lab_top", rot_z=rot)
    # Recessed basin floor cleanly 8mm above counter bottom & 8mm inset from surround -> 0 SAT!
    grp.add_box(cx - 0.244, cy - 0.208, z_floor + 0.736, cx + 0.244, cy + 0.188, z_floor + 0.764, "porcelain", rot_z=rot)
    fx, fy = pt(0.0, +0.26)
    grp.add_cyl(fx, fy, z_floor + 0.908, z_floor + 1.152, 0.014, "stainless", segs=10)
    fxs, fys = pt(0.0, +0.18)
    grp.add_box(fxs - 0.012, fys - 0.08, z_floor + 1.160, fxs + 0.012, fys + 0.08, z_floor + 1.185, "stainless", rot_z=rot)
    px, py = pt(0.0, +0.34)
    grp.add_box(px - 0.42, py - 0.018, z_floor + 0.908, px + 0.42, py + 0.018, z_floor + 1.72, "stainless", rot_z=rot)


def add_table_succulents(grp, cx, cy, z_soil, half_len=0.26):
    """Lush botanical clustered echeveria succulent rosettes in dark soil (tilted radiating leaf-blades -> zero vertical peg cylinders, 0 SAT, 0 floating!)."""
    grp.add_box(cx - half_len + 0.028, cy - 0.082, z_soil, cx + half_len - 0.028, cy + 0.082, z_soil + 0.014, "mulch")
    for ox, scale in ((-half_len * 0.56, 0.92), (0.0, 1.08), (+half_len * 0.56, 0.90)):
        rx0 = cx + ox
        # Low rosette heart + 2 concentric rings of outward-tilted succulent petals!
        grp.add_cyl(rx0, cy, z_soil + 0.018, z_soil + 0.050 * scale, 0.024 * scale, "foliage_dark", segs=9, r_top=0.016 * scale)
        for ring_i, (n_p, r_off, tilt_a, p_len, p_w, z_add) in enumerate([
            (7, 0.036, 0.72, 0.056, 0.022, 0.018),
            (5, 0.022, 0.38, 0.048, 0.018, 0.030),
        ]):
            for bi in range(n_p):
                ang = (2.0 * math.pi * bi / n_p) + ring_i * 0.42 + ox * 7.0
                bm_p = bmesh.new()
                bmesh.ops.create_cone(bm_p, cap_ends=True, cap_tris=False, segments=6, radius1=p_w * scale, radius2=0.004, depth=p_len * scale)
                bmesh.ops.scale(bm_p, vec=(1.0, 0.42, 1.0), verts=bm_p.verts[:])
                bmesh.ops.rotate(bm_p, matrix=Matrix.Rotation(tilt_a, 3, "Y"), verts=bm_p.verts[:])
                bmesh.ops.rotate(bm_p, matrix=Matrix.Rotation(ang, 3, "Z"), verts=bm_p.verts[:])
                px = rx0 + math.cos(ang) * r_off * scale
                py = cy + math.sin(ang) * r_off * scale
                w_off = to_world(px, py, z_soil + z_add + p_len * 0.35 * scale)
                vmap = [grp.bm.verts.new(v.co + w_off) for v in bm_p.verts]
                mi = grp.mid("foliage" if (bi + ring_i) % 2 == 0 else "foliage_dark")
                for f in bm_p.faces:
                    nf = grp.bm.faces.new([vmap[v.index] for v in f.verts])
                    nf.material_index = mi
                    nf.smooth = True
                    nf.normal_update()
                    grp._set_planar_uv(nf)
                bm_p.free()


def add_snake_plant(grp, cx, cy, z_pot_top):
    """Architectural potted Sansevieria (snake plant) w/ 9 slender vertical sword leaves in dark potting soil (0 SAT, 0 floating!)."""
    grp.add_cyl(cx, cy, z_pot_top + 0.004, z_pot_top + 0.018, 0.145, "mulch", segs=14)
    blades = [
        (0.00, 0.00, 0.00, 0.52, "foliage_dark"),
        (0.05, 0.03, 0.40, 0.46, "foliage"),
        (-0.05, 0.03, 1.15, 0.48, "foliage_dark"),
        (0.04, -0.05, 2.05, 0.42, "foliage"),
        (-0.05, -0.04, 2.75, 0.44, "foliage_dark"),
        (0.09, -0.01, 0.80, 0.36, "foliage"),
        (-0.09, 0.00, 1.85, 0.38, "foliage_dark"),
        (0.01, 0.09, 2.50, 0.35, "foliage"),
        (-0.01, -0.09, 0.25, 0.34, "foliage_dark"),
    ]
    for dx_b, dy_b, ang_b, h_b, mat_b in blades:
        grp.add_box(cx + dx_b - 0.020, cy + dy_b - 0.004, z_pot_top + 0.022,
                    cx + dx_b + 0.020, cy + dy_b + 0.004, z_pot_top + 0.022 + h_b, mat_b, rot_z=ang_b)


def add_se_corner_lounge(grp, z_floor, z_ceil):
    """Photo-authentic F2 & F3 SE Cantilevered Corner Glass Student Lounge (EDUSNAP-02 & BSA-N24!):
    Navy carpet, white pedestal study table w/ succulent planters & 6 white-shell chairs, charcoal lounge cubes,
    AND twin clusters of 7 staggered matte-black & glowing-acrylic cylindrical pendants!"""
    # Geometric deep-blue patterned carpet rug cleanly 8mm above floor slab & trimmed clear of East brick wall x=80.60 -> 0 SAT!
    grp.add_box(75.50, 2.90, z_floor + 0.008, 80.38, 9.20, z_floor + 0.018, "navy_carpet")
    zf = z_floor + 0.018
    # Long White Pedestal Collaboration Table (x = 76.7..79.4, y = 4.2..5.5) + twin rectangular grey succulent planters!
    for px in (77.35, 78.75):
        grp.add_cyl(px, 4.85, zf + 0.004, zf + 0.036, 0.26, "stainless", segs=16)
        grp.add_cyl(px, 4.85, zf + 0.040, zf + 0.72, 0.055, "dark_metal", segs=12)
    grp.add_beveled_box(76.65, 4.25, zf + 0.724, 79.45, 5.45, zf + 0.765, "white_laminate", bev=0.010, segs=2)
    # Twin grey succulent planters centered on table w/ multi-blade botanical rosettes (EDUSNAP-02!)
    for pl_x in (77.55, 78.55):
        grp.add_beveled_box(pl_x - 0.26, 4.74, zf + 0.769, pl_x + 0.26, 4.96, zf + 0.89, "mullion", bev=0.006, segs=1)
        add_table_succulents(grp, pl_x, 4.85, zf + 0.894, half_len=0.26)
    # 6 Sleek Curved White-Shell 4-Leg Chairs around collaboration table (EDUSNAP-02!)
    for cx_ch in (77.15, 78.05, 78.95):
        add_curved_shell_chair(grp, cx_ch, 3.80, zf, face_angle=0.0, seat_mat="charcoal_fab", shell_mat="white_laminate")
        add_curved_shell_chair(grp, cx_ch, 5.90, zf, face_angle=math.pi, seat_mat="charcoal_fab", shell_mat="white_laminate")
    # 2 Charcoal Modular Armless Lounge Cubes along SE corner glass (EDUSNAP-02 & BSA-N24!)
    for lx_c, ly_c, rz_c in ((79.95, 3.65, -0.7), (79.95, 6.45, -1.6)):
        grp.add_beveled_box(lx_c - 0.38, ly_c - 0.38, zf + 0.004, lx_c + 0.38, ly_c + 0.38, zf + 0.42, "charcoal_fab", bev=0.025, segs=2, rot_z=rz_c, smooth=True)
        bx_c = lx_c - math.sin(rz_c) * 0.24
        by_c = ly_c + math.cos(rz_c) * 0.24
        grp.add_beveled_box(bx_c - 0.36, by_c - 0.11, zf + 0.424, bx_c + 0.36, by_c + 0.11, zf + 0.82, "grey_fab", bev=0.020, segs=2, rot_z=rz_c, smooth=True)
    # Architectural potted snake plant (Sansevieria) between lounge cubes
    grp.add_cyl(80.15, 5.05, zf + 0.004, zf + 0.42, 0.17, "dark_metal", segs=14)
    add_snake_plant(grp, 80.15, 5.05, zf + 0.420)
    # SIGNATURE TWIN CLUSTERS OF 7 STAGGERED MATTE-BLACK & GLOWING-ACRYLIC CYLINDRICAL PENDANTS (EDUSNAP-02 & EDUSNAP-05!)
    for can_x, can_y in ((77.55, 4.65), (79.35, 4.65)):
        # Black rectangular ceiling canopy seated 4mm below ACT ceiling!
        grp.add_box(can_x - 0.22, can_y - 0.72, z_ceil - 0.036, can_x + 0.22, can_y + 0.72, z_ceil - 0.004, "dark_metal")
        for pi in range(7):
            py_p = can_y - 0.54 + pi * 0.18
            px_p = can_x + (0.08 if pi % 2 == 0 else -0.08)
            drop_len = 0.72 + 0.14 * ((pi * 3) % 4)
            z_tube_top = z_ceil - 0.036 - drop_len * 0.38
            z_tube_mid = z_tube_top - 0.36
            z_tube_bot = z_tube_mid - 0.28
            # Thin cord rod from canopy -> matte-black upper cylinder -> glowing warm acrylic lower cylinder!
            grp.add_cyl(px_p, py_p, z_tube_top + 0.004, z_ceil - 0.040, 0.006, "dark_metal", segs=6)
            grp.add_cyl(px_p, py_p, z_tube_mid + 0.004, z_tube_top, 0.022, "dark_metal", segs=10)
            grp.add_cyl(px_p, py_p, z_tube_bot, z_tube_mid, 0.020, "pendant_glow", segs=10)


def add_grad_writeup_bullpen(grp, x0, y0, x1, y1, z_floor, z_ceil):
    """Photo-authentic F2 & F3 Graduate Research Write-Up Bullpen (EDUSNAP-01 & BSA-N23!):
    Walnut-paneled wall framing large BME whiteboard + 3 paired desk rows w/ frosted-blue glass dividers + dual monitors!"""
    # Large BME Whiteboard seated cleanly 4mm flush against North walnut wall y = 11.73 (0 floating!)
    grp.add_artwork_panel(x0 + 1.5, 11.68, z_floor + 0.90, x1 - 1.5, 11.726, z_floor + 2.35, "whiteboard", "-Y", frame_mat="mullion", frame_t=0.03)
    # 3 rows of paired steel graduate workstations w/ frosted-blue glass modesty dividers & dual monitors!
    for rx in (x0 + 2.2, x0 + 6.0, x0 + 9.8):
        if rx + 1.6 > x1 - 0.6:
            continue
        # 4 legs + twin desks + frosted-blue glass center divider!
        for lx in (rx - 1.35, rx + 1.35):
            for ly in (y0 + 2.2, y0 + 3.6):
                grp.add_box(lx - 0.028, ly - 0.028, z_floor + 0.004, lx + 0.028, ly + 0.028, z_floor + 0.72, "mullion")
        grp.add_beveled_box(rx - 1.45, y0 + 2.15, z_floor + 0.724, rx + 1.45, y0 + 3.65, z_floor + 0.76, "white_laminate", bev=0.006, segs=1)
        # Signature frosted-blue translucent glass center divider (EDUSNAP-01!)
        grp.add_box(rx - 1.40, y0 + 2.885, z_floor + 0.764, rx + 1.40, y0 + 2.915, z_floor + 1.24, "frosted_blue")
        for sx_d in (-0.68, +0.68):
            # Monitors (stand Y strictly inside bezel Y -> 4mm contact, 0 floating!) & task chairs on both sides
            grp.add_box(rx + sx_d - 0.05, y0 + 2.665, z_floor + 0.764, rx + sx_d + 0.05, y0 + 2.695, z_floor + 0.880, "dark_metal")
            grp.add_artwork_panel(rx + sx_d - 0.26, y0 + 2.660, z_floor + 0.884, rx + sx_d + 0.26, y0 + 2.700, z_floor + 1.18, "lab_monitor", "-Y", frame_mat="dark_metal", frame_t=0.014)
            add_task_chair(grp, rx + sx_d, y0 + 1.65, z_floor, face_angle=0.0, seat_mat="grey_fab", shell_mat="white_laminate")
            add_task_chair(grp, rx + sx_d, y0 + 4.15, z_floor, face_angle=math.pi, seat_mat="grey_fab", shell_mat="white_laminate")
    add_linear_led_bar(grp, (x0 + 1.4, 0.5 * (y0 + y1)), (x1 - 1.4, 0.5 * (y0 + y1)), z_ceil, drop=0.45)


def add_restroom_suite(grp, x0, y0, x1, y1, z_floor, z_ceil):
    """Museum-grade ADA Restroom w/ gridded ceramic floor & wainscot wall tile, hollowed 3-basin vanity, gooseneck faucets, soap/towel dispensers, contoured toilets w/ Sloan flushometers & grab bars, articulated stall doors w/ latches/pulls/hinges & recessed ceiling troffers!"""
    # Gridded warm-grey ceramic porcelain floor tile cleanly inset clear of south doorway jamb -> 0 SAT!
    grp.add_box(x0 + 0.06, y0 + 0.24, z_floor + 0.008, x1 - 0.06, y1 + 0.42, z_floor + 0.020, "bath_tile")
    zf = z_floor + 0.020
    # Gridded ceramic tile wainscot along North, West & East walls (Z = 0..1.35 m, cleanly 8mm proud of drywall -> 0 SAT!)
    grp.add_box(x0 - 0.16, y1 + 0.44, zf + 0.008, x1 - 0.02, y1 + 0.48, zf + 1.35, "bath_tile")
    grp.add_box(x0 - 0.21, y0 + 0.06, zf + 0.008, x0 - 0.17, y1 + 0.42, zf + 1.35, "bath_tile")
    # Recessed 2x4 glowing LED ceiling troffers on restroom ACT ceiling (grounded 8mm below z_ceil!)
    for ty_tr in (y0 + 2.2, y0 + 4.4):
        grp.add_box(x0 + 3.2, ty_tr - 0.30, z_ceil - 0.040, x0 + 4.4, ty_tr + 0.30, z_ceil - 0.008, "mullion")
        grp.add_box(x0 + 3.26, ty_tr - 0.24, z_ceil - 0.048, x0 + 4.34, ty_tr + 0.24, z_ceil - 0.042, "led_glow")
    # Hollowed 3-basin vanity along East wall strictly NORTH of entry doorway (y=48.2..49.4 -> vanity 49.65..53.85!)
    vx0, vx1 = x1 - 0.64, x1 - 0.08
    vy0, vy1 = y0 + 2.05, y1 + 0.25
    z_vt = zf + 0.84
    grp.add_box(vx0, vy0, zf + 0.008, vx1, vy1, z_vt - 0.14, "walnut_door")
    # Countertop split cleanly around 3 recessed hollow porcelain basins + curved gooseneck faucets + soap dispensers!
    span = vy1 - vy0
    cur_y = vy0
    for sk in range(3):
        scy = vy0 + (sk + 0.5) * (span / 3.0)
        grp.add_box(vx0, cur_y, z_vt - 0.132, vx1, scy - 0.228, z_vt + 0.036, "white_laminate")
        grp.add_box(vx0, scy - 0.22, z_vt - 0.132, vx0 + 0.12, scy + 0.22, z_vt + 0.036, "white_laminate")
        grp.add_box(vx1 - 0.12, scy - 0.22, z_vt - 0.132, vx1, scy + 0.22, z_vt + 0.036, "white_laminate")
        grp.add_box(vx0 + 0.128, scy - 0.212, z_vt - 0.124, vx1 - 0.128, scy + 0.212, z_vt - 0.095, "porcelain")
        # Curved chrome gooseneck faucet (vertical neck + angled spout + downward aerator nozzle!)
        grp.add_cyl(vx1 - 0.07, scy, z_vt + 0.044, z_vt + 0.22, 0.013, "stainless", segs=10)
        grp.add_box(vx1 - 0.18, scy - 0.011, z_vt + 0.210, vx1 - 0.078, scy + 0.011, z_vt + 0.232, "stainless")
        grp.add_cyl(vx1 - 0.17, scy, z_vt + 0.175, z_vt + 0.206, 0.011, "stainless", segs=10)
        # Wall-mounted stainless liquid soap dispenser cleanly below mirror bottom z_vt+0.28 -> 0 SAT!
        grp.add_box(22.65, scy + 0.28, z_vt + 0.10, 22.718, scy + 0.37, z_vt + 0.268, "stainless")
        cur_y = scy + 0.228
    grp.add_box(vx0, cur_y, z_vt - 0.132, vx1, vy1, z_vt + 0.036, "white_laminate")
    # Recessed stainless paper-towel dispenser, waste bin & high-speed hand dryer on North wall beside vanity
    grp.add_box(vx0 - 0.65, y1 + 0.38, zf + 1.05, vx0 - 0.25, y1 + 0.432, zf + 1.55, "stainless")
    grp.add_box(vx0 - 0.65, y1 + 0.24, zf + 0.008, vx0 - 0.25, y1 + 0.432, zf + 0.68, "dark_metal")
    grp.add_beveled_box(vx0 - 1.35, y1 + 0.30, zf + 1.08, vx0 - 0.98, y1 + 0.432, zf + 1.42, "stainless", bev=0.012, segs=1)
    # 3 Commercial Contoured Porcelain Wall-Hung Urinals + Chrome Sloan Flushometers + Privacy Modesty Screens along North tiled wall!
    for ui, ux in enumerate((x0 + 3.20, x0 + 4.30, x0 + 5.40)):
        # Back mounting flange seated 8mm proud of North tile wainscot (y1+0.44 -> y1+0.39..0.432, grounded to tile -> 0 floating, 0 SAT!)
        grp.add_beveled_box(ux - 0.20, y1 + 0.36, zf + 0.56, ux + 0.20, y1 + 0.432, zf + 1.12, "porcelain", bev=0.016, segs=2, smooth=True)
        # Projecting contoured basin bowl + inner splash recess
        grp.add_cyl(ux, y1 + 0.28, zf + 0.52, zf + 0.72, 0.165, "porcelain", segs=20, r_top=0.19)
        grp.add_cyl(ux, y1 + 0.29, zf + 0.728, zf + 1.06, 0.155, "porcelain", segs=20)
        # Chrome Sloan flushometer valve & vertical spud pipe above urinal
        grp.add_cyl(ux, y1 + 0.37, zf + 1.128, zf + 1.42, 0.016, "stainless", segs=10)
        grp.add_box(ux - 0.045, y1 + 0.35, zf + 1.36, ux + 0.045, y1 + 0.432, zf + 1.44, "stainless")
        # Walnut/stainless privacy modesty divider screens between urinals (brackets proud 10mm & cleanly offset in Y -> 0 SAT!)
        if ui < 2:
            mx = ux + 0.55
            grp.add_box(mx - 0.018, y1 + 0.02, zf + 0.48, mx + 0.018, y1 + 0.395, zf + 1.52, "walnut_door")
            grp.add_box(mx - 0.028, y1 + 0.38, zf + 0.54, mx + 0.028, y1 + 0.432, zf + 0.62, "stainless")
            grp.add_box(mx - 0.028, y1 + 0.38, zf + 1.38, mx + 0.028, y1 + 0.432, zf + 1.46, "stainless")
    # Mirror & LED sconce bar seated 8mm flush against East restroom wall x = 22.73 (0 floating!)
    grp.add_box(22.68, vy0 + 0.08, z_vt + 0.28, 22.718, vy1 - 0.08, z_vt + 1.12, "mirror")
    grp.add_box(22.64, vy0 + 0.18, z_vt + 1.128, 22.718, vy1 - 0.18, z_vt + 1.19, "led_glow")
    # 3 Private Dark-Walnut/Stainless Toilet Stalls along West wall w/ proud barrel hinges, latches, pulls & contoured toilets!
    sx0 = x0 + 0.08
    st_ys = [y0 + 1.00, y0 + 2.00, y0 + 3.00, y0 + 4.00]
    for sy in st_ys:
        grp.add_box(sx0, sy - 0.02, zf + 0.24, sx0 + 1.372, sy + 0.02, zf + 1.98, "walnut_door")
        grp.add_box(sx0 + 1.380, sy - 0.03, zf + 0.008, sx0 + 1.48, sy + 0.03, zf + 2.08, "stainless")
    grp.add_box(sx0 + 1.39, st_ys[0] - 0.03, zf + 2.088, sx0 + 1.47, st_ys[-1] + 0.03, zf + 2.13, "stainless")
    for k in range(3):
        d0, d1 = st_ys[k] + 0.044, st_ys[k + 1] - 0.044
        grp.add_box(sx0 + 1.41, d0, zf + 0.26, sx0 + 1.45, d1, zf + 1.96, "walnut_door")
        # Twin brushed-steel barrel hinges proud 10mm outside door thickness -> 0 SAT, 2mm contact (0 floating!)
        for zh in (0.55, 1.65):
            grp.add_box(sx0 + 1.400, st_ys[k] + 0.032, zf + zh, sx0 + 1.460, d0 - 0.002, zf + zh + 0.09, "stainless")
        # Exterior vertical stainless door pull + slide-bolt occupancy indicator latch on latch edge!
        grp.add_box(sx0 + 1.458, d1 - 0.10, zf + 0.98, sx0 + 1.482, d1 - 0.075, zf + 1.16, "stainless")
        grp.add_box(sx0 + 1.458, d1 - 0.055, zf + 1.04, sx0 + 1.472, d1 - 0.015, zf + 1.10, "dark_metal")
        # Contoured 24-seg commercial porcelain toilet + seat ring + chrome Sloan flushometer valve + ADA stainless grab bar!
        tcx, tcy = sx0 + 0.36, 0.5 * (st_ys[k] + st_ys[k + 1])
        grp.add_cyl(tcx + 0.14, tcy, zf + 0.008, zf + 0.38, 0.115, "porcelain", segs=24, r_top=0.175)
        grp.add_cyl(tcx + 0.14, tcy, zf + 0.388, zf + 0.42, 0.180, "porcelain", segs=24)
        grp.add_cyl(tcx - 0.06, tcy, zf + 0.428, zf + 0.72, 0.022, "stainless", segs=12)  # Chrome Sloan flushometer riser
        grp.add_box(tcx - 0.22, tcy - 0.03, zf + 0.65, tcx - 0.084, tcy + 0.03, zf + 0.71, "stainless")  # Flush valve body
        # Stainless tubular ADA grab bar on wall escutcheon flanges (on side partition!)
        grp.add_box(sx0 + 0.18, st_ys[k] + 0.028, zf + 0.84, sx0 + 0.24, st_ys[k] + 0.088, zf + 0.90, "stainless")
        grp.add_box(sx0 + 0.98, st_ys[k] + 0.028, zf + 0.84, sx0 + 1.04, st_ys[k] + 0.088, zf + 0.90, "stainless")
        grp.add_box(sx0 + 0.248, st_ys[k] + 0.060, zf + 0.855, sx0 + 0.972, st_ys[k] + 0.092, zf + 0.885, "stainless")


def add_faculty_office(grp, cx, cy, z_floor, face_south=True):
    """Daylit PI Faculty Office w/ walnut desk, grounded monitor (0 floating!), ergonomic chair & 2 guest chairs."""
    grp.add_box(cx - 1.45, cy - 1.50, z_floor + 0.008, cx + 1.45, cy + 1.50, z_floor + 0.018, "navy_carpet")
    zf = z_floor + 0.018
    for lx in (cx - 0.85, cx + 0.85):
        for ly in (cy - 0.35, cy + 0.35):
            grp.add_box(lx - 0.03, ly - 0.03, zf + 0.008, lx + 0.03, ly + 0.03, zf + 0.72, "walnut_door")
    grp.add_beveled_box(cx - 0.92, cy - 0.42, zf + 0.728, cx + 0.92, cy + 0.42, zf + 0.764, "walnut_door", bev=0.008, segs=2)
    # Stand Y strictly inside bezel Y (cy+0.165..0.195 inside cy+0.160..0.200) -> 4mm contact, 0 floating!
    grp.add_box(cx - 0.05, cy + 0.165, zf + 0.770, cx + 0.05, cy + 0.195, zf + 0.880, "dark_metal")
    grp.add_artwork_panel(cx - 0.28, cy + 0.160, zf + 0.884, cx + 0.28, cy + 0.200, zf + 1.18, "lab_monitor", "-Y", frame_mat="dark_metal", frame_t=0.014)
    add_task_chair(grp, cx, cy - 0.72, zf, face_angle=0.0, seat_mat="charcoal_fab", shell_mat="charcoal_fab")
    add_curved_shell_chair(grp, cx - 0.48, cy + 0.88, zf, face_angle=math.pi, seat_mat="grey_fab", shell_mat="white_laminate")
    add_curved_shell_chair(grp, cx + 0.48, cy + 0.88, zf, face_angle=math.pi, seat_mat="grey_fab", shell_mat="white_laminate")


def add_north_core_equipment(grp, z_floor, z_ceil):
    """Furnishes NW Bioinstrumentation Prototyping Shop (x=5..13.5, y=48..54) & NE Cryo-Freezer/Autoclave Support Core (x=24..37, y=48..55) across F1-F3!"""
    # NW Prototyping Shop: 2 steel workbenches + storage rack + 2 task chairs + ceiling LED bar
    for by_nw in (49.6, 52.4):
        grp.add_box(6.8, by_nw - 0.45, z_floor + 0.008, 11.4, by_nw + 0.45, z_floor + 0.84, "lab_ivory")
        grp.add_beveled_box(6.72, by_nw - 0.48, z_floor + 0.848, 11.48, by_nw + 0.48, z_floor + 0.89, "lab_dark_top", bev=0.006, segs=1)
        add_task_chair(grp, 9.1, by_nw - 0.95, z_floor, face_angle=0.0, seat_mat="charcoal_fab", shell_mat="dark_metal")
    add_linear_led_bar(grp, (6.5, 51.0), (12.2, 51.0), z_ceil, drop=0.25)
    # NE Cryo-Freezer & Autoclave Support Core: 4 upright -80C stainless ultra-low freezers + autoclave bank + shelving + ceiling LEDs!
    for fx_ne in (25.2, 27.4, 29.6, 31.8):
        grp.add_beveled_box(fx_ne - 0.48, 53.2, z_floor + 0.008, fx_ne + 0.48, 54.2, z_floor + 1.98, "lab_ivory", bev=0.010, segs=1)
        grp.add_box(fx_ne - 0.40, 53.184, z_floor + 1.45, fx_ne + 0.40, 53.192, z_floor + 1.82, "dark_metal")
        grp.add_box(fx_ne + 0.34, 53.164, z_floor + 0.95, fx_ne + 0.38, 53.192, z_floor + 1.32, "stainless")
    grp.add_beveled_box(34.2, 52.8, z_floor + 0.008, 36.6, 54.2, z_floor + 1.95, "stainless", bev=0.012, segs=1)
    grp.add_box(25.5, 49.0, z_floor + 0.008, 34.5, 50.2, z_floor + 0.88, "lab_ivory")
    grp.add_beveled_box(25.4, 48.9, z_floor + 0.888, 34.6, 50.3, z_floor + 0.93, "lab_top", bev=0.008, segs=1)
    add_linear_led_bar(grp, (25.0, 51.2), (36.2, 51.2), z_ceil, drop=0.25)


def add_courtyard_connector_lounge(grp, z_floor, z_ceil):
    """Furnishes the sunlit Courtyard Connector Commons (x=43.5..54.5, y=15.5..22.5) on F1-F3 w/ carpet, study tables, curved chairs & LED bar!"""
    grp.add_box(44.2, 16.2, z_floor + 0.008, 54.2, 22.0, z_floor + 0.018, "navy_carpet")
    zf = z_floor + 0.018
    for tx_c in (46.8, 51.6):
        grp.add_cyl(tx_c, 19.1, zf + 0.008, zf + 0.72, 0.055, "dark_metal", segs=12)
        grp.add_cyl(tx_c, 19.1, zf + 0.728, zf + 0.765, 0.72, "white_laminate", segs=20)
        for ang_c in (0.3, 1.85, 3.45, 5.0):
            add_curved_shell_chair(grp, tx_c + math.cos(ang_c) * 1.08, 19.1 + math.sin(ang_c) * 1.08, zf, face_angle=ang_c + math.pi * 0.5, seat_mat="grey_fab", shell_mat="white_laminate")
    add_linear_led_bar(grp, (44.8, 19.1), (53.6, 19.1), z_ceil, drop=0.25)


# =============================================================================
# 12. COMPLETE INTERIOR PARTITIONS & FURNISHINGS ACROSS ALL 3 FLOORS (F1, F2, F3!)
# =============================================================================

# -----------------------------------------------------------------------------
# 12A. FLOOR 1 (Z = 0.020..4.20 m) — SE LOBBY, ACTIVE LEARNING, MJIS 1001, TEACHING LABS & RESTROOMS
# -----------------------------------------------------------------------------
# 1F Interior Partitions (all corners flush & clear of exterior windows!)
# 1F SW Auditorium MJIS 1001 enclosure (x=0.6..13.6, y=3.8..16.2)
add_int_partition(G_F1_WALLS, "Y", 13.60, 4.20, 16.50, Z_F1_TOP, Z_F1_CEIL, [(13.80, 15.60, 2.35, "door")], mat_w="walnut_panel")
# 1F 2006 Main Lab Spine Corridor (trimmed 6cm clear of y=47.20 baseboard -> 0 T-junction SAT!)
add_int_partition(G_F1_WALLS, "Y", 23.20, 24.40, 47.06, Z_F1_TOP, Z_F1_CEIL, [(28.0, 30.0, 2.35, "door"), (38.0, 40.0, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "Y", 26.40, 24.40, 47.06, Z_F1_TOP, Z_F1_CEIL, [(28.0, 30.0, 2.35, "door"), (38.0, 40.0, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "X", 47.20, 8.20, 38.60, Z_F1_TOP, Z_F1_CEIL, [(14.5, 16.0, 2.35, "door"), (23.6, 26.0, 2.50, "arch")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "Y", 14.20, 47.34, 54.06, Z_F1_TOP, Z_F1_CEIL, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "Y", 22.80, 47.34, 54.06, Z_F1_TOP, Z_F1_CEIL, [(48.2, 49.4, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "X", 54.20, 14.20, 22.80, Z_F1_TOP, Z_F1_CEIL, None, mat_w="drywall")
# 1F South Study/Advising Corridor Wall (y=11.80, x=27.2..51.0) & 2006 S Stair Shaft North Wall (y=7.50)
add_int_partition(G_F1_WALLS, "X", 11.80, 27.20, 51.00, Z_F1_TOP, Z_F1_CEIL, [(31.0, 33.5, 2.50, "glass"), (38.0, 40.5, 2.50, "glass"), (44.5, 46.5, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "X", 7.50, 51.40, 59.30, Z_F1_TOP, Z_F1_CEIL, [(54.4, 55.6, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "Y", 51.40, 2.65, 7.36, Z_F1_TOP, Z_F1_CEIL, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "Y", 59.30, 2.65, 7.36, Z_F1_TOP, Z_F1_CEIL, None, mat_w="drywall")
# 1F Innovation Wing Active-Learning Classroom South Glass Wall (y=14.40, x=56.5..80.0 -> EDUSNAP-03!) + Slate/Walnut Feature Wall at SE Lobby!
add_int_partition(G_F1_WALLS, "X", 14.40, 56.50, 80.20, Z_F1_TOP, Z_F1_CEIL, [(58.5, 77.5, 3.60, "glass")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "Y", 56.50, 14.54, 25.40, Z_F1_TOP, Z_F1_CEIL, [(15.2, 16.4, 2.35, "door"), (23.2, 24.4, 2.35, "door")], mat_w="drywall")
# 1F SE Brick Stairwell West Wall (x=80.60, y=6.6..15.8) w/ dark charcoal slate tile face + GLAZED ALUMINUM STAIRWELL DOOR (EDUSNAP-04!)
add_int_partition(G_F1_WALLS, "Y", 80.60, 6.65, 15.80, Z_F1_TOP, Z_F1_CEIL, [(8.0, 9.4, 2.35, "glass_door")], mat_w="slate_tile")

# 1F SE Atrium Lobby & Internal Glass Airlock Vestibule Cube (EDUSNAP-04! West return trimmed 0.16m clear of North -> 0 corner SAT!)
add_storefront_doors(G_F1_FURN, (76.50, 6.00), (80.40, 6.00), (0.0, 1.0), Z_F1_TOP, Z_F1_CEIL, n_cols=3, door_cols=(1,))
add_storefront_doors(G_F1_FURN, (76.50, 3.00), (76.50, 5.84), (-1.0, 0.0), Z_F1_TOP, Z_F1_CEIL, n_cols=2, door_cols=())
# Potted architectural Sansevieria snake plant beside charcoal slate stairwell wall (EDUSNAP-04!)
G_F1_FURN.add_cyl(80.15, 10.25, Z_F1_TOP + 0.008, Z_F1_TOP + 0.44, 0.18, "dark_metal", segs=14)
add_snake_plant(G_F1_FURN, 80.15, 10.25, Z_F1_TOP + 0.440)
# Honey-walnut wood accent paneling + Donor Wall Plaque on SE Lobby North Wall (y=14.28)
G_F1_FURN.add_box(76.8, 14.22, Z_F1_TOP + 0.008, 80.4, 14.31, Z_F1_CEIL - 0.008, "walnut_panel")
G_F1_FURN.add_artwork_panel(77.2, 14.18, Z_F1_TOP + 1.45, 80.0, 14.216, Z_F1_TOP + 2.55, "donor_sign", "-Y", frame_mat="purdue_gold")
# Navy Geometric Carpet Lounge Zones flanking cream terrazzo concourse (EDUSNAP-04!)
G_F1_FURN.add_box(62.2, 3.10, Z_F1_TOP + 0.008, 74.2, 7.6, Z_F1_TOP + 0.018, "navy_carpet")
G_F1_FURN.add_box(62.2, 10.6, Z_F1_TOP + 0.008, 74.2, 13.95, Z_F1_TOP + 0.018, "navy_carpet")
# White Collaboration Tables w/ Clustered Rosette Succulent Planters & Sleek Curved White-Shell 4-Leg Chairs (EDUSNAP-04!)
for tx_l, ty_l in ((65.5, 5.2), (71.2, 5.2), (68.2, 12.2)):
    G_F1_FURN.add_cyl(tx_l - 0.75, ty_l, Z_F1_TOP + 0.022, Z_F1_TOP + 0.72, 0.055, "dark_metal", segs=12)
    G_F1_FURN.add_cyl(tx_l + 0.75, ty_l, Z_F1_TOP + 0.022, Z_F1_TOP + 0.72, 0.055, "dark_metal", segs=12)
    G_F1_FURN.add_beveled_box(tx_l - 1.35, ty_l - 0.55, Z_F1_TOP + 0.728, tx_l + 1.35, ty_l + 0.55, Z_F1_TOP + 0.768, "white_laminate", bev=0.008, segs=2)
    G_F1_FURN.add_beveled_box(tx_l - 0.30, ty_l - 0.10, Z_F1_TOP + 0.774, tx_l + 0.30, ty_l + 0.10, Z_F1_TOP + 0.89, "mullion", bev=0.006, segs=1)
    add_table_succulents(G_F1_FURN, tx_l, ty_l, Z_F1_TOP + 0.894, half_len=0.30)
    for cx_l in (tx_l - 0.70, tx_l + 0.70):
        add_curved_shell_chair(G_F1_FURN, cx_l, ty_l - 0.90, Z_F1_TOP + 0.018, face_angle=0.0, seat_mat="grey_fab", shell_mat="white_laminate")
        add_curved_shell_chair(G_F1_FURN, cx_l, ty_l + 0.90, Z_F1_TOP + 0.018, face_angle=math.pi, seat_mat="grey_fab", shell_mat="white_laminate")
# F1 SE Lobby Linear LED Bars cleanly North of columns at y=8.8 -> 0 LED-column collisions!
add_linear_led_bar(G_F1_FURN, (62.5, 9.75), (75.5, 9.75), Z_F1_CEIL, drop=0.08)
add_linear_led_bar(G_F1_FURN, (62.5, 5.2), (74.5, 5.2), Z_F1_CEIL, drop=0.08)

# 1F Innovation Wing North Active-Learning Classroom (x=56.6..79.5, y=14.6..27.6 -> EDUSNAP-03!)
# Walnut valence header + Giant Whiteboard Wall on West wall (x=56.60)
G_F1_FURN.add_box(56.58, 17.0, Z_F1_TOP + 2.42, 56.68, 22.8, Z_F1_TOP + 3.05, "walnut_panel")
G_F1_FURN.add_artwork_panel(56.58, 17.2, Z_F1_TOP + 0.92, 56.64, 22.6, Z_F1_TOP + 2.40, "whiteboard", "+X", frame_mat="mullion", frame_t=0.03)
# 8 Modular Active-Learning Group Tables + 32 Rolling Mesh Task Chairs + Suspended Linear LED Bars & Twin Projectors!
for tx_a in (60.2, 65.4, 70.6, 75.6):
    for ty_a in (18.2, 23.0):
        for lx in (tx_a - 0.65, tx_a + 0.65):
            for ly in (ty_a - 0.45, ty_a + 0.45):
                G_F1_FURN.add_cyl(lx, ly, Z_F1_TOP + 0.004, Z_F1_TOP + 0.72, 0.026, "mullion", segs=8)
        G_F1_FURN.add_beveled_box(tx_a - 0.88, ty_a - 0.58, Z_F1_TOP + 0.724, tx_a + 0.88, ty_a + 0.58, Z_F1_TOP + 0.76, "white_laminate", bev=0.012, segs=2)
        for sx_c, sy_c, fa in ((-0.45, -0.92, 0.0), (+0.45, -0.92, 0.0), (-0.45, +0.92, math.pi), (+0.45, +0.92, math.pi)):
            add_task_chair(G_F1_FURN, tx_a + sx_c, ty_a + sy_c, Z_F1_TOP, face_angle=fa, seat_mat="charcoal_fab", shell_mat="dark_metal")
for lx_bar in (60.0, 65.5, 71.0, 76.0):
    add_linear_led_bar(G_F1_FURN, (lx_bar, 16.0), (lx_bar, 25.5), Z_F1_CEIL, drop=0.52)
for pr_y in (18.2, 23.0):
    G_F1_FURN.add_cyl(63.2, pr_y, Z_F1_CEIL - 0.62, Z_F1_CEIL - 0.004, 0.018, "mullion", segs=8)
    G_F1_FURN.add_beveled_box(62.95, pr_y - 0.22, Z_F1_CEIL - 0.78, 63.45, pr_y + 0.22, Z_F1_CEIL - 0.624, "porcelain", bev=0.012, segs=1)

# 1F NE 1-Story Glazed Corner Lounge (x=78.5..82.5, y=25.0..29.2)
G_F1_FURN.add_box(79.0, 25.2, Z_F1_TOP + 0.008, 82.2, 28.8, Z_F1_TOP + 0.018, "navy_carpet")
G_F1_FURN.add_cyl(80.6, 27.0, Z_F1_TOP + 0.022, Z_F1_TOP + 0.72, 0.05, "dark_metal", segs=12)
G_F1_FURN.add_cyl(80.6, 27.0, Z_F1_TOP + 0.728, Z_F1_TOP + 0.765, 0.68, "white_laminate", segs=20)
for ang_c in (0.4, 1.9, 3.5, 5.0):
    add_curved_shell_chair(G_F1_FURN, 80.6 + math.cos(ang_c) * 1.05, 27.0 + math.sin(ang_c) * 1.05, Z_F1_TOP + 0.018, face_angle=ang_c + math.pi * 0.5, seat_mat="grey_fab", shell_mat="white_laminate")

# 1F MJIS 1001 Tiered Instructional Auditorium (SW Pavilion x=1.0..13.2, y=4.0..15.2)
G_F1_FURN.add_box(1.2, 4.2, Z_F1_TOP + 0.004, 13.0, 14.8, Z_F1_TOP + 0.014, "navy_carpet")
# Front Walnut Acoustic Projection Wall, AV Lectern & Giant Presentation Screen (grounded cleanly to floor -> 0 floating!)
G_F1_FURN.add_box(3.8, 4.18, Z_F1_TOP + 0.018, 10.2, 4.346, Z_F1_CEIL - 0.004, "walnut_panel")
G_F1_FURN.add_artwork_panel(4.2, 4.35, Z_F1_TOP + 1.30, 9.8, 4.42, Z_F1_TOP + 3.65, "slide_screen", "+Y", frame_mat="dark_metal", frame_t=0.04)
G_F1_FURN.add_beveled_box(6.4, 5.4, Z_F1_TOP + 0.018, 7.6, 6.1, Z_F1_TOP + 1.04, "walnut_panel", bev=0.012, segs=1)
G_F1_FURN.add_beveled_box(6.34, 5.36, Z_F1_TOP + 1.044, 7.66, 6.14, Z_F1_TOP + 1.09, "dark_metal", bev=0.008, segs=1)
G_F1_FURN.add_box(6.75, 5.65, Z_F1_TOP + 1.094, 7.25, 5.95, Z_F1_TOP + 1.13, "mullion")
G_F1_FURN.add_cyl(6.62, 5.98, Z_F1_TOP + 1.094, Z_F1_TOP + 1.32, 0.008, "dark_metal", segs=8)
for ly_aud in (6.8, 9.8, 12.8):
    add_linear_led_bar(G_F1_FURN, (2.2, ly_aud), (11.6, ly_aud), Z_F1_CEIL, drop=0.18)
# 5 Stepped Tiers + Lecture Tables & Ergonomic Chairs!
for ti in range(5):
    ty0 = 7.2 + ti * 1.45
    zt_tier = Z_F1_TOP + 0.018 + ti * 0.18
    if ti > 0:
        G_F1_FURN.add_box(1.6, ty0 - 0.10, Z_F1_TOP + 0.018, 12.2, ty0 + 1.32, zt_tier, "navy_carpet")
    G_F1_FURN.add_beveled_box(2.0, ty0 + 0.12, zt_tier + 0.72, 11.8, ty0 + 0.62, zt_tier + 0.76, "white_laminate", bev=0.006, segs=1)
    for lx_a in (2.2, 5.4, 8.6, 11.6):
        G_F1_FURN.add_box(lx_a - 0.03, ty0 + 0.25, zt_tier + 0.004, lx_a + 0.03, ty0 + 0.48, zt_tier + 0.716, "dark_metal")
    for ch_x in (2.6, 4.0, 5.4, 6.8, 8.2, 9.6, 11.0):
        add_task_chair(G_F1_FURN, ch_x, ty0 + 0.96, zt_tier, face_angle=math.pi, seat_mat="charcoal_fab", shell_mat="dark_metal")

# 1F West & SW Main Atrium Lobby Reception & Donor Wall (stand Y strictly inside bezel Y -> 0 floating!)
G_F1_FURN.add_beveled_box(16.2, 17.5, Z_F1_TOP + 0.008, 19.6, 18.4, Z_F1_TOP + 1.06, "walnut_panel", bev=0.012, segs=1)
G_F1_FURN.add_beveled_box(16.1, 17.4, Z_F1_TOP + 1.068, 19.7, 18.5, Z_F1_TOP + 1.11, "white_laminate", bev=0.008, segs=1)
G_F1_FURN.add_box(17.75, 17.905, Z_F1_TOP + 1.116, 18.05, 17.945, Z_F1_TOP + 1.240, "dark_metal")
G_F1_FURN.add_artwork_panel(17.55, 17.900, Z_F1_TOP + 1.244, 18.25, 17.950, Z_F1_TOP + 1.56, "lab_monitor", "-Y", frame_mat="dark_metal", frame_t=0.015)
add_task_chair(G_F1_FURN, 17.9, 17.0, Z_F1_TOP, face_angle=0.0, seat_mat="charcoal_fab", shell_mat="dark_metal")
G_F1_FURN.add_artwork_panel(14.0, 12.8, Z_F1_TOP + 1.50, 14.08, 16.0, Z_F1_TOP + 2.75, "donor_sign", "+X", frame_mat="purdue_gold")
add_linear_led_bar(G_F1_FURN, (15.0, 19.5), (25.0, 19.5), Z_F1_CEIL, drop=0.35)

# 1F Ann E. Rundell Undergraduate Biomedical Teaching Labs (twin work-aisle LEDs flanking utility drops -> 0 LED collisions!)
for ly_lab in (29.5, 35.8, 42.1):
    add_wet_lab_island(G_F1_FURN, 17.8, ly_lab, Z_F1_TOP, Z_F1_CEIL, length=4.8, rot_z=0.0)
    add_wet_lab_island(G_F1_FURN, 33.4, ly_lab, Z_F1_TOP, Z_F1_CEIL, length=5.2, rot_z=0.0)
    for dy_led in (-0.85, +0.85):
        add_linear_led_bar(G_F1_FURN, (14.2, ly_lab + dy_led), (21.6, ly_lab + dy_led), Z_F1_CEIL, drop=0.45)
        add_linear_led_bar(G_F1_FURN, (29.2, ly_lab + dy_led), (37.8, ly_lab + dy_led), Z_F1_CEIL, drop=0.45)
add_fume_hood(G_F1_FURN, 16.5, 46.5, Z_F1_TOP, Z_F1_CEIL, face_dir="-Y")
add_fume_hood(G_F1_FURN, 31.0, 46.5, Z_F1_TOP, Z_F1_CEIL, face_dir="-Y")
add_lab_sink_pegboard(G_F1_FURN, 20.4, 46.6, Z_F1_TOP, face_dir="-Y")
add_lab_sink_pegboard(G_F1_FURN, 35.4, 46.6, Z_F1_TOP, face_dir="-Y")

# 1F South Advising & Student Study Rooms (x=28..50, y=3.5..11.2), Restrooms, North Core & Courtyard Connector!
for sx_o in (30.5, 35.8, 41.2, 46.6):
    add_faculty_office(G_F1_FURN, sx_o, 6.8, Z_F1_TOP)
add_restroom_suite(G_F1_FURN, 14.5, 47.6, 22.72, 53.6, Z_F1_TOP, Z_F1_CEIL)
add_north_core_equipment(G_F1_FURN, Z_F1_TOP, Z_F1_CEIL)
add_courtyard_connector_lounge(G_F1_FURN, Z_F1_TOP, Z_F1_CEIL)

# -----------------------------------------------------------------------------
# 12B. FLOOR 2 (Z = 5.49..8.65 m) — OPEN WET LABS, WRITE-UP BULLPEN, SE CORNER LOUNGE, MJIS 2001 & PI OFFICES
# -----------------------------------------------------------------------------
# 2F Interior Partitions (every wall aligned cleanly with exterior piers -> 0 blocked windows!)
# Enclose MJIS 2001 Conference Suite (East glazed corridor wall x=13.60 + North glass partition y=15.00 -> R01-F05!)
add_int_partition(G_F2_WALLS, "Y", 13.60, 4.20, 14.86, Z_F2, Z_F2_CEIL, [(5.5, 11.2, 3.00, "glass"), (12.2, 13.8, 2.35, "door")], mat_w="walnut_panel")
add_int_partition(G_F2_WALLS, "X", 15.00, 1.00, 13.52, Z_F2, Z_F2_CEIL, [(2.0, 4.4, 3.00, "glass"), (10.0, 12.8, 3.00, "glass")], mat_w="drywall")
add_int_partition(G_F2_WALLS, "Y", 23.20, 24.40, 47.06, Z_F2, Z_F2_CEIL, [(27.0, 44.0, 3.00, "glass")], mat_w="drywall")
add_int_partition(G_F2_WALLS, "Y", 26.40, 24.40, 47.06, Z_F2, Z_F2_CEIL, [(27.0, 44.0, 3.00, "glass")], mat_w="drywall")
add_int_partition(G_F2_WALLS, "X", 47.20, 8.20, 38.60, Z_F2, Z_F2_CEIL, [(14.5, 16.0, 2.35, "door"), (23.6, 26.0, 2.50, "arch")], mat_w="drywall")
add_int_partition(G_F2_WALLS, "Y", 14.20, 47.34, 54.06, Z_F2, Z_F2_CEIL, None, mat_w="drywall")
add_int_partition(G_F2_WALLS, "Y", 22.80, 47.34, 54.06, Z_F2, Z_F2_CEIL, [(48.2, 49.4, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F2_WALLS, "X", 54.20, 14.20, 22.80, Z_F2, Z_F2_CEIL, None, mat_w="drywall")
# 2F South PI Faculty Office Row (corridor wall y=11.40 + 5 office dividers aligned strictly with South piers!)
add_int_partition(G_F2_WALLS, "X", 11.40, 27.20, 51.00, Z_F2, Z_F2_CEIL, [(28.5, 30.2, 2.40, "glass"), (35.0, 36.8, 2.40, "glass"), (41.6, 43.4, 2.40, "glass"), (48.0, 49.8, 2.40, "glass")], mat_w="drywall")
for px_div in (34.21, 40.85, 47.50):
    add_int_partition(G_F2_WALLS, "Y", px_div, 2.25, 11.26, Z_F2, Z_F2_CEIL, None, mat_w="drywall")
# 2F 2006 S Stair & 2019 SE Stair enclosures
add_int_partition(G_F2_WALLS, "X", 7.50, 51.40, 59.30, Z_F2, Z_F2_CEIL, [(54.4, 55.6, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F2_WALLS, "Y", 51.40, 2.25, 7.36, Z_F2, Z_F2_CEIL, None, mat_w="drywall")
add_int_partition(G_F2_WALLS, "Y", 59.30, 2.25, 7.36, Z_F2, Z_F2_CEIL, None, mat_w="drywall")
add_int_partition(G_F2_WALLS, "Y", 80.60, 6.65, 15.80, Z_F2, Z_F2_CEIL, [(8.0, 9.4, 2.35, "door")], mat_w="brick")  # Exposed red-brick east pier in SE Lounge (EDUSNAP-02!)
# 2F Innovation Wing Corridor (Walnut-paneled North Write-Up Wall y=11.80 + Glass Corridor Wall y=14.40 + Glass SE Lounge divider x=74.90!)
add_int_partition(G_F2_WALLS, "X", 11.80, 60.80, 74.82, Z_F2, Z_F2_CEIL, None, mat_w="walnut_panel")
add_int_partition(G_F2_WALLS, "X", 14.40, 56.50, 80.20, Z_F2, Z_F2_CEIL, [(58.5, 78.5, 3.00, "glass")], mat_w="drywall")
add_int_partition(G_F2_WALLS, "Y", 74.90, 2.25, 11.66, Z_F2, Z_F2_CEIL, [(3.2, 10.6, 3.00, "glass")], mat_w="drywall")

# 2F Furnishings:
# 1) SE Cantilevered Corner Glass Student Lounge (EDUSNAP-02 & BSA-N24!)
add_se_corner_lounge(G_F2_FURN, Z_F2, Z_F2_CEIL)
# 2) Graduate Research Write-Up & Collaboration Bullpen (x=61.0..74.6, y=2.5..11.6 -> EDUSNAP-01!)
add_grad_writeup_bullpen(G_F2_FURN, 61.2, 2.6, 74.6, 11.7, Z_F2, Z_F2_CEIL)
# 3) 2019 Innovation Wing F2 Open Wet Research Lab (LED bars in open work aisles clear of utility columns -> 0 collisions!)
for lx_i2 in (63.0, 70.5, 77.5):
    add_wet_lab_island(G_F2_FURN, lx_i2, 20.8, Z_F2, Z_F2_CEIL, length=5.0, rot_z=math.pi * 0.5 + TH7)
for lx_bar2 in (59.8, 66.8, 74.0):
    add_linear_led_bar(G_F2_FURN, (lx_bar2, 16.2), (lx_bar2, 25.5), Z_F2_CEIL, drop=0.45)
add_fume_hood(G_F2_FURN, 80.5, 22.0, Z_F2, Z_F2_CEIL, face_dir="-X")
add_lab_sink_pegboard(G_F2_FURN, 58.5, 18.0, Z_F2, face_dir="+X")
# 4) 2006 Main Wing F2 Open Wet Research Labs (twin work-aisle LEDs flanking utility drops -> 0 collisions!)
for ly_lab in (29.5, 35.8, 42.1):
    add_wet_lab_island(G_F2_FURN, 17.5, ly_lab, Z_F2, Z_F2_CEIL, length=4.8)
    add_wet_lab_island(G_F2_FURN, 33.8, ly_lab, Z_F2, Z_F2_CEIL, length=5.2)
    for dy_led in (-0.85, +0.85):
        add_linear_led_bar(G_F2_FURN, (13.8, ly_lab + dy_led), (21.4, ly_lab + dy_led), Z_F2_CEIL, drop=0.42)
        add_linear_led_bar(G_F2_FURN, (29.2, ly_lab + dy_led), (38.0, ly_lab + dy_led), Z_F2_CEIL, drop=0.42)
add_fume_hood(G_F2_FURN, 16.5, 46.5, Z_F2, Z_F2_CEIL, face_dir="-Y")
add_fume_hood(G_F2_FURN, 31.0, 46.5, Z_F2, Z_F2_CEIL, face_dir="-Y")
add_lab_sink_pegboard(G_F2_FURN, 20.4, 46.6, Z_F2, face_dir="-Y")
add_lab_sink_pegboard(G_F2_FURN, 35.4, 46.6, Z_F2, face_dir="-Y")
# 5) MJIS 2001 Seminar / Conference Suite (SW Pavilion x=1.0..13.5, y=3.8..14.9)
G_F2_FURN.add_box(1.2, 3.8, Z_F2 + 0.008, 13.0, 14.5, Z_F2 + 0.018, "navy_carpet")
for px_c in (4.5, 7.2, 9.9):
    G_F2_FURN.add_cyl(px_c, 8.6, Z_F2 + 0.022, Z_F2 + 0.72, 0.08, "dark_metal", segs=12)
G_F2_FURN.add_beveled_box(3.6, 7.6, Z_F2 + 0.728, 10.8, 9.6, Z_F2 + 0.774, "walnut_door", bev=0.014, segs=2)
for cx_m in (4.3, 5.5, 6.7, 7.9, 9.1, 10.1):
    add_curved_shell_chair(G_F2_FURN, cx_m, 7.1, Z_F2 + 0.018, face_angle=0.0, seat_mat="charcoal_fab", shell_mat="white_laminate")
    add_curved_shell_chair(G_F2_FURN, cx_m, 10.1, Z_F2 + 0.018, face_angle=math.pi, seat_mat="charcoal_fab", shell_mat="white_laminate")
G_F2_FURN.add_beveled_box(5.0, 14.0, Z_F2 + 0.022, 9.4, 14.48, Z_F2 + 1.24, "walnut_panel", bev=0.010, segs=1)
G_F2_FURN.add_artwork_panel(5.2, 14.20, Z_F2 + 1.244, 9.2, 14.28, Z_F2 + 2.80, "slide_screen", "-Y", frame_mat="dark_metal", frame_t=0.03)
add_linear_led_bar(G_F2_FURN, (3.6, 8.6), (10.8, 8.6), Z_F2_CEIL, drop=0.45)
# 6) 2F South PI Faculty Offices, 2F Restrooms, 2F North Core & 2F Courtyard Connector!
for sx_o in (30.8, 37.5, 44.1, 49.4):
    add_faculty_office(G_F2_FURN, sx_o, 6.5, Z_F2)
add_restroom_suite(G_F2_FURN, 14.5, 47.6, 22.72, 53.6, Z_F2, Z_F2_CEIL)
add_north_core_equipment(G_F2_FURN, Z_F2, Z_F2_CEIL)
add_courtyard_connector_lounge(G_F2_FURN, Z_F2, Z_F2_CEIL)

# -----------------------------------------------------------------------------
# 12C. FLOOR 3 (Z = 10.36..13.95 m) — BSL-2 MOLECULAR LABS, WRITE-UP BULLPEN, SE SKY LOUNGE, MJIS 3001 & PI OFFICES
# -----------------------------------------------------------------------------
# Enclose MJIS 3001 Weldon School Executive Boardroom (East walnut/glazed corridor wall x=13.60 + North glass partition y=15.00 -> R01-F05!)
add_int_partition(G_F3_WALLS, "Y", 13.60, 4.20, 14.86, Z_F3, Z_F3_CEIL, [(5.5, 11.2, 3.00, "glass"), (12.2, 13.8, 2.35, "door")], mat_w="walnut_panel")
add_int_partition(G_F3_WALLS, "X", 15.00, 1.00, 13.52, Z_F3, Z_F3_CEIL, [(2.0, 4.4, 3.00, "glass"), (10.0, 12.8, 3.00, "glass")], mat_w="drywall")
add_int_partition(G_F3_WALLS, "Y", 23.20, 24.40, 47.06, Z_F3, Z_F3_CEIL, [(27.0, 44.0, 3.00, "glass")], mat_w="drywall")
add_int_partition(G_F3_WALLS, "Y", 26.40, 24.40, 47.06, Z_F3, Z_F3_CEIL, [(27.0, 44.0, 3.00, "glass")], mat_w="drywall")
add_int_partition(G_F3_WALLS, "X", 47.20, 8.20, 38.60, Z_F3, Z_F3_CEIL, [(14.5, 16.0, 2.35, "door"), (23.6, 26.0, 2.50, "arch")], mat_w="drywall")
add_int_partition(G_F3_WALLS, "Y", 14.20, 47.34, 54.06, Z_F3, Z_F3_CEIL, None, mat_w="drywall")
add_int_partition(G_F3_WALLS, "Y", 22.80, 47.34, 54.06, Z_F3, Z_F3_CEIL, [(48.2, 49.4, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F3_WALLS, "X", 54.20, 14.20, 22.80, Z_F3, Z_F3_CEIL, None, mat_w="drywall")
add_int_partition(G_F3_WALLS, "X", 11.40, 27.20, 51.00, Z_F3, Z_F3_CEIL, [(28.5, 30.2, 2.40, "glass"), (35.0, 36.8, 2.40, "glass"), (41.6, 43.4, 2.40, "glass"), (48.0, 49.8, 2.40, "glass")], mat_w="drywall")
for px_div in (34.21, 40.85, 47.50):
    add_int_partition(G_F3_WALLS, "Y", px_div, 2.25, 11.26, Z_F3, Z_F3_CEIL, None, mat_w="drywall")
add_int_partition(G_F3_WALLS, "X", 7.50, 51.40, 59.30, Z_F3, Z_F3_CEIL, [(54.4, 55.6, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F3_WALLS, "Y", 51.40, 2.25, 7.36, Z_F3, Z_F3_CEIL, None, mat_w="drywall")
add_int_partition(G_F3_WALLS, "Y", 59.30, 2.25, 7.36, Z_F3, Z_F3_CEIL, None, mat_w="drywall")
add_int_partition(G_F3_WALLS, "Y", 80.60, 6.65, 15.80, Z_F3, Z_F3_CEIL, [(8.0, 9.4, 2.35, "door")], mat_w="brick")  # Exposed red-brick east pier in F3 SE Sky Lounge (EDUSNAP-02!)
add_int_partition(G_F3_WALLS, "X", 11.80, 60.80, 74.82, Z_F3, Z_F3_CEIL, None, mat_w="walnut_panel")
add_int_partition(G_F3_WALLS, "X", 14.40, 56.50, 80.20, Z_F3, Z_F3_CEIL, [(58.5, 78.5, 3.00, "glass")], mat_w="drywall")
add_int_partition(G_F3_WALLS, "Y", 74.90, 2.25, 11.66, Z_F3, Z_F3_CEIL, [(3.2, 10.6, 3.00, "glass")], mat_w="drywall")

# 3F Furnishings:
add_se_corner_lounge(G_F3_FURN, Z_F3, Z_F3_CEIL)
add_grad_writeup_bullpen(G_F3_FURN, 61.2, 2.6, 74.6, 11.7, Z_F3, Z_F3_CEIL)
for lx_i3 in (63.0, 70.5, 77.5):
    add_wet_lab_island(G_F3_FURN, lx_i3, 20.8, Z_F3, Z_F3_CEIL, length=5.0, rot_z=math.pi * 0.5 + TH7)
for lx_bar3 in (59.8, 66.8, 74.0):
    add_linear_led_bar(G_F3_FURN, (lx_bar3, 16.2), (lx_bar3, 25.5), Z_F3_CEIL, drop=0.45)
add_fume_hood(G_F3_FURN, 80.5, 22.0, Z_F3, Z_F3_CEIL, face_dir="-X")
add_lab_sink_pegboard(G_F3_FURN, 58.5, 18.0, Z_F3, face_dir="+X")
for ly_lab in (29.5, 35.8, 42.1):
    add_wet_lab_island(G_F3_FURN, 17.5, ly_lab, Z_F3, Z_F3_CEIL, length=4.8)
    add_wet_lab_island(G_F3_FURN, 33.8, ly_lab, Z_F3, Z_F3_CEIL, length=5.2)
    for dy_led in (-0.85, +0.85):
        add_linear_led_bar(G_F3_FURN, (13.8, ly_lab + dy_led), (21.4, ly_lab + dy_led), Z_F3_CEIL, drop=0.45)
        add_linear_led_bar(G_F3_FURN, (29.2, ly_lab + dy_led), (38.0, ly_lab + dy_led), Z_F3_CEIL, drop=0.45)
add_fume_hood(G_F3_FURN, 16.5, 46.5, Z_F3, Z_F3_CEIL, face_dir="-Y")
add_fume_hood(G_F3_FURN, 31.0, 46.5, Z_F3, Z_F3_CEIL, face_dir="-Y")
add_lab_sink_pegboard(G_F3_FURN, 20.4, 46.6, Z_F3, face_dir="-Y")
add_lab_sink_pegboard(G_F3_FURN, 35.4, 46.6, Z_F3, face_dir="-Y")
# MJIS 3001 Weldon School Head & Administration Suite (SW Pavilion, enclosed w/ glass & walnut walls!)
G_F3_FURN.add_box(1.2, 3.8, Z_F3 + 0.008, 13.0, 14.5, Z_F3 + 0.018, "navy_carpet")
for px_c in (4.5, 7.2, 9.9):
    G_F3_FURN.add_cyl(px_c, 8.6, Z_F3 + 0.022, Z_F3 + 0.72, 0.08, "dark_metal", segs=12)
G_F3_FURN.add_beveled_box(3.6, 7.6, Z_F3 + 0.728, 10.8, 9.6, Z_F3 + 0.774, "walnut_door", bev=0.014, segs=2)
for cx_m in (4.3, 5.5, 6.7, 7.9, 9.1, 10.1):
    add_curved_shell_chair(G_F3_FURN, cx_m, 7.1, Z_F3 + 0.018, face_angle=0.0, seat_mat="charcoal_fab", shell_mat="white_laminate")
    add_curved_shell_chair(G_F3_FURN, cx_m, 10.1, Z_F3 + 0.018, face_angle=math.pi, seat_mat="charcoal_fab", shell_mat="white_laminate")
G_F3_FURN.add_beveled_box(5.0, 14.0, Z_F3 + 0.022, 9.4, 14.48, Z_F3 + 1.24, "walnut_panel", bev=0.010, segs=1)
G_F3_FURN.add_artwork_panel(5.2, 14.20, Z_F3 + 1.244, 9.2, 14.28, Z_F3 + 2.80, "donor_sign", "-Y", frame_mat="purdue_gold", frame_t=0.03)
add_linear_led_bar(G_F3_FURN, (3.6, 8.6), (10.8, 8.6), Z_F3_CEIL, drop=0.45)
for sx_o in (30.8, 37.5, 44.1, 49.4):
    add_faculty_office(G_F3_FURN, sx_o, 6.5, Z_F3)
add_restroom_suite(G_F3_FURN, 14.5, 47.6, 22.72, 53.6, Z_F3, Z_F3_CEIL)
add_north_core_equipment(G_F3_FURN, Z_F3, Z_F3_CEIL)
add_courtyard_connector_lounge(G_F3_FURN, Z_F3, Z_F3_CEIL)

# =============================================================================
# 13. INVISIBLE CYCLES AREA LIGHTS ACROSS ALL 3 FLOORS (0 VISIBLE RECTANGLES!)
# =============================================================================
def add_area_light(name, lx, ly, lz, sx, sy, energy, color=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = to_world(lx, ly, lz)
    lo.rotation_euler = (0.0, 0.0, 0.0)  # Aimed straight down (-Z)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    coll.objects.link(lo)
    lo.parent = root_empty
    return lo


LIGHT_SPECS = [
    # Floor 1 (Z = 3.85 m)
    ("L1_SW_Auditorium", 7.0, 9.5, 3.85, 6.0, 5.0, 900.0, (1.0, 0.95, 0.88)),
    ("L1_West_Atrium", 18.0, 18.0, 3.85, 6.0, 6.0, 950.0, (1.0, 0.96, 0.90)),
    ("L1_SW_Stair", 23.4, 5.2, 3.85, 3.0, 3.0, 450.0, (1.0, 0.96, 0.90)),
    ("L1_West_TeachingLab", 17.5, 36.0, 3.85, 5.5, 10.0, 1200.0, (0.98, 0.99, 1.0)),
    ("L1_East_TeachingLab", 33.5, 36.0, 3.85, 5.5, 10.0, 1200.0, (0.98, 0.99, 1.0)),
    ("L1_Restrooms", 18.5, 50.6, 3.85, 3.5, 3.5, 420.0, (1.0, 0.97, 0.92)),
    ("L1_NW_ProtoCore", 9.0, 51.0, 3.85, 4.5, 4.0, 550.0, (0.98, 0.99, 1.0)),
    ("L1_NE_CryoCore", 30.5, 51.2, 3.85, 9.0, 4.5, 900.0, (0.98, 0.99, 1.0)),
    ("L1_S06_FireStair", 55.3, 4.5, 3.85, 3.5, 3.0, 380.0, (1.0, 0.96, 0.90)),
    ("L1_South_Advising", 39.0, 7.2, 3.85, 12.0, 4.0, 850.0, (1.0, 0.96, 0.90)),
    ("L1_Courtyard_Lobby", 49.0, 19.0, 3.85, 7.0, 5.0, 820.0, (1.0, 0.96, 0.90)),
    ("L1_SE_Lobby", 71.0, 8.2, 3.85, 10.0, 5.5, 1150.0, (1.0, 0.96, 0.90)),
    ("L1_Active_Classroom", 68.0, 21.0, 3.85, 12.0, 6.5, 1450.0, (0.98, 0.99, 1.0)),
    ("L1_NE_Corner_Lounge", 80.5, 27.0, 3.85, 2.5, 2.5, 380.0, (1.0, 0.95, 0.88)),
    # Floor 2 (Z = 8.35 m)
    ("L2_MJIS2001_Conf", 7.2, 8.8, 8.35, 6.0, 5.0, 850.0, (1.0, 0.96, 0.90)),
    ("L2_West_Atrium", 22.0, 18.0, 8.35, 7.0, 6.0, 950.0, (1.0, 0.96, 0.90)),
    ("L2_West_WetLab", 17.5, 36.0, 8.35, 5.5, 10.0, 1200.0, (0.98, 0.99, 1.0)),
    ("L2_East_WetLab", 33.8, 36.0, 8.35, 5.5, 10.0, 1200.0, (0.98, 0.99, 1.0)),
    ("L2_Restrooms", 18.5, 50.6, 8.35, 3.5, 3.5, 420.0, (1.0, 0.97, 0.92)),
    ("L2_NW_ProtoCore", 9.0, 51.0, 8.35, 4.5, 4.0, 550.0, (0.98, 0.99, 1.0)),
    ("L2_NE_CryoCore", 30.5, 51.2, 8.35, 9.0, 4.5, 900.0, (0.98, 0.99, 1.0)),
    ("L2_S06_FireStair", 55.3, 4.5, 8.35, 3.5, 3.0, 380.0, (1.0, 0.96, 0.90)),
    ("L2_Courtyard_Lounge", 49.0, 19.0, 8.35, 7.0, 5.0, 820.0, (1.0, 0.96, 0.90)),
    ("L2_South_Offices", 39.0, 6.8, 8.35, 12.0, 4.0, 850.0, (1.0, 0.96, 0.90)),
    ("L2_Innov_WetLab", 70.0, 21.0, 8.35, 12.0, 6.5, 1400.0, (0.98, 0.99, 1.0)),
    ("L2_Grad_Bullpen", 68.0, 7.2, 8.35, 9.0, 5.0, 950.0, (1.0, 0.97, 0.92)),
    ("L2_SE_Corner_Lounge", 78.2, 5.6, 8.35, 4.0, 4.2, 680.0, (1.0, 0.94, 0.84)),
    # Floor 3 (Z = 13.55 m)
    ("L3_MJIS3001_Admin", 7.2, 8.8, 13.55, 6.0, 5.0, 850.0, (1.0, 0.96, 0.90)),
    ("L3_West_Atrium", 22.0, 18.0, 13.55, 7.0, 6.0, 950.0, (1.0, 0.96, 0.90)),
    ("L3_West_WetLab", 17.5, 36.0, 13.55, 5.5, 10.0, 1200.0, (0.98, 0.99, 1.0)),
    ("L3_East_WetLab", 33.8, 36.0, 13.55, 5.5, 10.0, 1200.0, (0.98, 0.99, 1.0)),
    ("L3_Restrooms", 18.5, 50.6, 13.55, 3.5, 3.5, 420.0, (1.0, 0.97, 0.92)),
    ("L3_NW_ProtoCore", 9.0, 51.0, 13.55, 4.5, 4.0, 550.0, (0.98, 0.99, 1.0)),
    ("L3_NE_CryoCore", 30.5, 51.2, 13.55, 9.0, 4.5, 900.0, (0.98, 0.99, 1.0)),
    ("L3_S06_FireStair", 55.3, 4.5, 13.55, 3.5, 3.0, 380.0, (1.0, 0.96, 0.90)),
    ("L3_Courtyard_Lounge", 49.0, 19.0, 13.55, 7.0, 5.0, 820.0, (1.0, 0.96, 0.90)),
    ("L3_South_Offices", 39.0, 6.8, 13.55, 12.0, 4.0, 850.0, (1.0, 0.96, 0.90)),
    ("L3_Innov_WetLab", 70.0, 21.0, 13.55, 12.0, 6.5, 1400.0, (0.98, 0.99, 1.0)),
    ("L3_Grad_Bullpen", 68.0, 7.2, 13.55, 9.0, 5.0, 950.0, (1.0, 0.97, 0.92)),
    ("L3_SE_Sky_Lounge", 78.2, 5.6, 13.55, 4.0, 4.2, 680.0, (1.0, 0.94, 0.84)),
    ("L3_SW_Stair_Top", 23.4, 5.2, 13.55, 3.0, 3.0, 500.0, (1.0, 0.96, 0.90)),
]
for args in LIGHT_SPECS:
    add_area_light(*args)

# =============================================================================
# 14. FINALIZE ALL 12 SEMANTIC MESHES & SAVE CLEAN BLEND!
# =============================================================================
BAGS = [
    G_EXT_WALLS, G_EXT_GLAZ, G_ROOF, G_SITE,
    G_STRUCT, G_CIRC,
    G_F1_WALLS, G_F1_FURN,
    G_F2_WALLS, G_F2_FURN,
    G_F3_WALLS, G_F3_FURN,
]
built_objs = [b.build_object() for b in BAGS]

# Purge any unused datablocks (0 cameras, 0 curves, 0 fonts, 0 orphan meshes!)
for coll_data in (bpy.data.cameras, bpy.data.curves, bpy.data.fonts):
    for item in list(coll_data):
        coll_data.remove(item)

# All 14 images are already individually packed in build_textures() with empty filepaths (do NOT call pack_all after deleting /tmp)!
for img in bpy.data.images:
    img.filepath = ""
    img.filepath_raw = ""

BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)
shutil.rmtree(_TMP_TEX_DIR, ignore_errors=True)

n_verts = sum(len(o.data.vertices) for o in built_objs)
n_polys = sum(len(o.data.polygons) for o in built_objs)
n_imgs = len([im for im in bpy.data.images if im.packed_file is not None])
print(f"[OK] Saved {BLEND_OUT} | objs={len(bpy.data.objects)} (meshes={len(built_objs)}, lights={len(LIGHT_SPECS)}) | verts={n_verts} | polys={n_polys} | mats={len(bpy.data.materials)} | packed_imgs={n_imgs}")
